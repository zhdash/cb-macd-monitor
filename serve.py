#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地监控服务：定时重算数据 + 提供 HTTP 访问

为什么需要它：
  页面是纯静态的，浏览器出于安全限制无法读取本地文件（file:// 下 fetch 直接失败）。
  所以要让页面"自动刷新"，必须有一个本地进程：
    1) 定时重新扫描 cb_5m CSV，重算 MACD，输出 data/latest.json
    2) 用 HTTP 把 index.html 和 data/ 一起提供出去

用法：
  python serve.py                 # 默认 8765 端口，每 5 秒重算一次
  python serve.py --port 9000     # 换端口
  python serve.py --interval 10   # 每 10 秒重算
  python serve.py --no-regen      # 只起服务，不重算（数据由别的进程维护）
然后浏览器打开 http://127.0.0.1:8765/index.html
"""
from __future__ import annotations

import argparse
import http.server
import json
import socketserver
import subprocess
import sys
import threading
import time
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent


def csv_dir() -> Path | None:
    """从 config.json 读数据目录，用于判断 CSV 有没有更新"""
    cfg = HERE / "config.json"
    if not cfg.exists():
        return None
    try:
        d = json.loads(cfg.read_text(encoding="utf-8"))
        p = d.get("csv_dir")
        return Path(p) if p else None
    except Exception:
        return None


def newest_mtime(d: Path | None) -> float:
    if not d or not d.exists():
        return 0.0
    mx = 0.0
    for f in d.glob("*.csv"):
        try:
            m = f.stat().st_mtime
            if m > mx:
                mx = m
        except OSError:
            pass
    return mx


def regen() -> bool:
    try:
        r = subprocess.run(
            [sys.executable, str(HERE / "cb_macd_monitor.py")],
            cwd=str(HERE), capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            msg = (r.stderr or r.stdout or "").strip().splitlines()
            print("[regen] 失败:", msg[-1] if msg else "unknown", flush=True)
            return False
        return True
    except Exception as e:
        print("[regen] 异常:", e, flush=True)
        return False


def loop(interval: int, cdir: Path | None) -> None:
    last = newest_mtime(cdir)
    while True:
        time.sleep(interval)
        cur = newest_mtime(cdir)
        # 数据没更新就不重算，收盘后几乎零开销
        if cur != last:
            last = cur
            regen()


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 数据文件一律不缓存，保证刷新能拿到最新
        if self.path.startswith("/data/"):
            self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # 静音，避免每 3 秒刷屏


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--interval", type=int, default=5, help="重算间隔（秒）")
    ap.add_argument("--no-regen", action="store_true", help="只起 HTTP 服务")
    a = ap.parse_args()

    if not a.no_regen:
        print("[1/2] 首次生成数据…", flush=True)
        regen()
        cdir = csv_dir()
        if cdir:
            print(f"      数据目录 {cdir}", flush=True)
            print(f"      CSV 有更新才重算，每 {a.interval} 秒检查一次", flush=True)
        else:
            print(f"      未配置数据目录，每 {a.interval} 秒强制重算", flush=True)
        threading.Thread(target=loop, args=(a.interval, cdir), daemon=True).start()
    else:
        print("[1/2] 跳过重算（--no-regen）", flush=True)

    handler = partial(Handler, directory=str(HERE))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", a.port), handler) as httpd:
        print(f"[2/2] 打开  http://127.0.0.1:{a.port}/index.html", flush=True)
        print("      Ctrl+C 停止", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止", flush=True)


if __name__ == "__main__":
    main()
