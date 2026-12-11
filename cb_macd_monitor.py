#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可转债 MACD 监控 —— 数据引擎

数据来源：
  1) 5 分钟 K 线 / MACD / 主力 —— 读本地 CSV（由 cb_5m_sync.py 同步）
  2) 当日成交额 —— 优先用腾讯实时行情（准确），失败则回落到 CSV 累加值

产出：data/latest.json + index.html（本地/线上共用）
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ---------- 默认配置 ----------
# 数据目录通过以下优先级解析（不在代码里硬编码任何绝对路径）：
#   1) 命令行 --csv-dir / --name-src
#   2) 环境变量 CB_5M_DIR / CB_NAME_SRC
#   3) 同目录 config.json 里的 csv_dir / name_src
#   4) 同目录 data_raw/ （把 CSV 放这里即可）
HERE = Path(__file__).resolve().parent


def _load_cfg() -> dict:
    cfg_path = HERE / "config.json"
    if cfg_path.exists():
        try:
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


_CFG = _load_cfg()

DEFAULT_CSV_DIR = Path(
    os.environ.get("CB_5M_DIR") or _CFG.get("csv_dir") or (HERE / "data_raw")
)
DEFAULT_NAME_SRC = Path(
    os.environ.get("CB_NAME_SRC") or _CFG.get("name_src") or (HERE / "data" / "names.json")
)

MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9
TZ_CN = timezone(timedelta(hours=8))

# 成交额单位换算系数。
# 通达信 5 分钟导出的「成交额」按「手」计价（手数 × 价格），1 手 = 10 张，
# 因此需 ×10 才是真实成交金额（元）。
# 交叉验证（2026-12-09，数据源：东财日线）：
#   福新转债 210,640,315.7 × 10 = 2,106,403,157 vs 实际 2,106,405,256（差 0.0001%）
#   茂莱转债 419,845,303.8 × 10 = 4,198,453,038 vs 实际 4,195,936,251（差 0.06%）
AMOUNT_UNIT = 10

# ---------- 腾讯实时行情（当日成交额）----------
# qt.gtimg.cn 批量接口，字段 37 = 当日成交额（万元），实测与东财一致：
#   茂莱转债 419594 万 = 41.96 亿（东财同日 41.96 亿）
LIVE_URL = "https://qt.gtimg.cn/q={codes}"
LIVE_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
LIVE_TTL = 10          # 缓存秒数，避免页面 3 秒刷新时高频打接口
LIVE_BATCH = 50
_LIVE_CACHE = {"ts": 0.0, "data": {}}


def fetch_live_amounts(symbols: list[str]) -> dict:
    """返回 {symbol(如 sh118061): 当日成交额(元)}，失败返回上次缓存或空"""
    now = time.time()
    if _LIVE_CACHE["data"] and (now - _LIVE_CACHE["ts"]) < LIVE_TTL:
        return _LIVE_CACHE["data"]

    out = {}
    # 强制直连：绕开系统代理（HTTP_PROXY），腾讯行情域名直连更快也更稳
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for i in range(0, len(symbols), LIVE_BATCH):
        batch = symbols[i:i + LIVE_BATCH]
        url = LIVE_URL.format(codes=",".join(batch))
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": LIVE_UA, "Referer": "https://gu.qq.com/"})
            raw = opener.open(req, timeout=8).read().decode("gbk", "ignore")
        except Exception:
            return _LIVE_CACHE["data"] or {}
        for m in re.finditer(r'v_(\w+)="([^"]*)"', raw):
            f = m.group(2).split("~")
            if len(f) > 37:
                try:
                    out[m.group(1)] = float(f[37]) * 1e4
                except (ValueError, TypeError):
                    pass

    if out:
        _LIVE_CACHE["ts"] = now
        _LIVE_CACHE["data"] = out
    return out


# ---------- 数据读取 ----------
def load_names(src: Path) -> dict:
    """返回 {code(6位): name}。兼容两种格式：
       - 扁平映射 {"118061": "茂莱转债", ...}
       - 对象列表 [{"SECURITY_CODE":..., "SECURITY_NAME_ABBR":...}, ...]
    """
    names = {}
    if not src.exists():
        return names
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
    except Exception:
        return names

    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, str):
                names[str(k).strip()] = v.strip()
            elif isinstance(v, dict):
                code = str(v.get("SECURITY_CODE") or v.get("code") or k).strip()
                name = v.get("SECURITY_NAME_ABBR") or v.get("name") or ""
                if code and name:
                    names[code] = name
        return names

    for it in data:
        if not isinstance(it, dict):
            continue
        code = str(it.get("SECURITY_CODE") or it.get("code") or "").strip()
        name = it.get("SECURITY_NAME_ABBR") or it.get("name") or ""
        if code and name:
            names[code] = name
    return names


# EMA 是递推的，需要前置历史收敛。960 根 ≈ 20 个交易日：
# 最长周期 34 的 28 倍，收敛已足够；再长只是白读白算。
HIST_KEEP = 960


def _tail_lines(fp: Path, want: int, chunk: int = 128 * 1024) -> list[str]:
    """从文件末尾倒着读，只取最后 want 行，避免整文件 IO"""
    with fp.open("rb") as f:
        f.seek(0, 2)
        size = f.tell()
        pos = size
        buf = b""
        while pos > 0 and buf.count(b"\n") <= want:
            step = min(chunk, pos)
            pos -= step
            f.seek(pos)
            buf = f.read(step) + buf
    txt = buf.decode("utf-8-sig", "ignore")
    lines = txt.splitlines()
    return lines[-want:] if len(lines) > want else lines


def read_csv(fp: Path, keep: int = HIST_KEEP):
    """读 5m CSV -> (times[], opens[], highs[], lows[], closes[], amounts[])

    只读文件末尾 keep 行。CSV 存了多年历史（单文件上万行、全库 328MB），
    而监控只用最近几百根；全量解析实测占了整轮生成的 80% 时间。
    """
    t, o, h, l, c, a = [], [], [], [], [], []
    try:
        lines = _tail_lines(fp, keep)
    except Exception:
        return t, o, h, l, c, a
    for ln in lines:
        p = ln.split(",")
        if len(p) < 6:
            continue
        # 先全部解析成功再写入：否则中途字段失败会导致各数组长度不一致
        try:
            rec = (p[0].strip(), float(p[1]), float(p[2]),
                   float(p[3]), float(p[4]), float(p[5]))
        except (ValueError, IndexError):
            continue          # 表头行、截断的半行都会走到这里
        t.append(rec[0]); o.append(rec[1]); h.append(rec[2])
        l.append(rec[3]); c.append(rec[4]); a.append(rec[5])
    return t, o, h, l, c, a


# ---------- 指标 ----------
def ema_series(vals, n):
    """标准 EMA，首值用第一根价格初始化（与通达信一致）"""
    if not vals:
        return []
    k = 2.0 / (n + 1.0)
    out = [vals[0]]
    prev = vals[0]
    for v in vals[1:]:
        prev = v * k + prev * (1 - k)
        out.append(prev)
    return out


def macd_series(closes, fast=MACD_FAST, slow=MACD_SLOW, sig=MACD_SIGNAL):
    """返回 (dif[], dea[], hist[])，hist = (dif-dea)*2，与通达信 MACD 柱一致"""
    if not closes:
        return [], [], []
    ef = ema_series(closes, fast)
    es = ema_series(closes, slow)
    dif = [f - s for f, s in zip(ef, es)]
    dea = ema_series(dif, sig)
    hist = [(d - e) * 2.0 for d, e in zip(dif, dea)]
    return dif, dea, hist


def zhuli_series(highs, lows, closes):
    """通达信「主力」副图指标：
        VAR1:=(CLOSE*2+HIGH+LOW)/4*10;
        VAR2:=EMA(VAR1,13)-EMA(VAR1,34);
        VAR3:=EMA(VAR2,5);
        VAR4:=2*(VAR2-VAR3)*5.5;
    """
    var1 = [(c * 2.0 + h + l) / 4.0 * 10.0 for h, l, c in zip(highs, lows, closes)]
    e13 = ema_series(var1, 13)
    e34 = ema_series(var1, 34)
    var2 = [a - b for a, b in zip(e13, e34)]
    var3 = ema_series(var2, 5)
    return [2.0 * (a - b) * 5.5 for a, b in zip(var2, var3)]


# ---------- 主流程 ----------
def build(csv_dir: Path, name_src: Path, top_n: int = 20, tail_n: int = 480, min_bars: int = 40):
    names = load_names(name_src)

    files = sorted(csv_dir.glob("*.csv"))
    if not files:
        raise SystemExit(f"[ERR] 未找到 CSV：{csv_dir}")

    # 第一步：确定最新交易日（全库取最大日期）
    latest_date = ""
    for fp in files:
        try:
            with fp.open("r", encoding="utf-8-sig", newline="") as f:
                last = None
                for line in f:
                    if line.strip():
                        last = line
                if last:
                    d = last.split(",", 1)[0][:10]
                    if d > latest_date:
                        latest_date = d
        except Exception:
            continue

    if not latest_date:
        raise SystemExit("[ERR] 无法识别最新交易日")

    rows = []
    for fp in files:
        code6 = fp.stem[2:] if fp.stem[:2] in ("sh", "sz") else fp.stem
        times, op, hi, lo, cl, amt = read_csv(fp)
        if len(cl) < min_bars:
            continue

        # 当天区间
        day_idx = [i for i, t in enumerate(times) if t[:10] == latest_date]
        if not day_idx:
            continue
        i0, i1 = day_idx[0], day_idx[-1]

        day_amt = sum(amt[i0:i1 + 1]) * AMOUNT_UNIT
        if day_amt <= 0:
            continue
        close = cl[i1]
        prev_close = cl[i0 - 1] if i0 > 0 else None
        chg = (close / prev_close - 1.0) * 100.0 if prev_close else None

        dif, dea, hist = macd_series(cl)
        zl = zhuli_series(hi, lo, cl)
        dif_n, dea_n, h_n = dif[-1], dea[-1], hist[-1]
        h_prev = hist[-2] if len(hist) >= 2 else None
        dif_prev = dif[-2] if len(dif) >= 2 else None

        # 状态判定
        is_neg = h_n < 0
        if h_prev is not None and h_prev >= 0 and h_n < 0:
            phase = "刚刚转负"      # 死叉翻绿
        elif h_prev is not None and h_prev < 0 <= h_n:
            phase = "刚刚转正"      # 金叉翻红
        elif is_neg:
            phase = "持续为负"
        else:
            phase = "持续为正"

        # 连续负柱根数
        neg_streak = 0
        for hv in reversed(hist):
            if hv < 0:
                neg_streak += 1
            else:
                break

        rows.append({
            "symbol": fp.stem,                       # sh110072 / sz123237
            "code": code6,
            "name": names.get(code6, ""),
            "amount": round(day_amt, 2),
            "close": round(close, 3),
            "zl": round(zl[-1], 3),                  # 主力 VAR4 当前值（自选框门槛用到）
            "chg": None if chg is None else round(chg, 2),
            "dif": round(dif_n, 4),
            "dea": round(dea_n, 4),
            "hist": round(h_n, 4),
            "hist_prev": None if h_prev is None else round(h_prev, 4),
            "phase": phase,
            "hist_neg": bool(is_neg),
            "dif_neg": bool(dif_n < 0),
            "both_neg": bool(is_neg and dif_n < 0),
            "neg_streak": neg_streak,
            "dif_rising": None if dif_prev is None else bool(dif_n > dif_prev),
            "bars": len(cl),
            "day_bars": len(day_idx),
            "last_time": times[-1],
            # 迷你图数据（最近 tail_n 根）。时间压成 "MMDD HHMM" 以控制体积
            "spark_time": [t[5:10].replace("-", "") + " " + t[11:16] for t in times[-tail_n:]],
            "spark_o": [round(x, 3) for x in op[-tail_n:]],
            "spark_h": [round(x, 3) for x in hi[-tail_n:]],
            "spark_l": [round(x, 3) for x in lo[-tail_n:]],
            # 成交额按「万元」存，数值小一半字符，前端再换算
            "spark_amt": [round(x * AMOUNT_UNIT / 1e4, 1) for x in amt[-tail_n:]],
            "spark_hist": [round(x, 4) for x in hist[-tail_n:]],
            "spark_dif": [round(x, 4) for x in dif[-tail_n:]],
            "spark_dea": [round(x, 4) for x in dea[-tail_n:]],
            "spark_zl": [round(x, 3) for x in zl[-tail_n:]],
            "spark_close": [round(x, 3) for x in cl[-tail_n:]],
        })

    # ---------- 当日成交额：优先腾讯实时行情（准确），失败回落 CSV 累加 ----------
    live = fetch_live_amounts([r["symbol"] for r in rows])
    live_hit = 0
    if live:
        for r in rows:
            v = live.get(r["symbol"])
            if v and v > 0:
                r["amount"] = round(v, 2)
                live_hit += 1

    rows.sort(key=lambda r: r["amount"], reverse=True)
    top = rows[:top_n]

    # 自选框：成交额前 top_n 里 MACD 柱为负的
    watch = [r for r in top if r["hist_neg"]]
    # 排前面：刚转负 > 转正 pending > 持续为负
    order = {"刚刚转负": 0, "持续为负": 1}
    watch.sort(key=lambda r: (order.get(r["phase"], 9), -r["amount"]))

    now = datetime.now(TZ_CN)
    if live_hit:
        amt_src = f"腾讯实时行情（{live_hit}/{len(rows)} 只命中）"
    else:
        amt_src = "本地 CSV 累加（腾讯不可用）"
    return {
        "trade_date": latest_date,
        "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "generated_ts": int(now.timestamp()),
        "source": "5 分钟 K 线来自本地 CSV；当日成交额来自" + amt_src,
        "amount_source": amt_src,
        "params": {
            "fast": MACD_FAST, "slow": MACD_SLOW, "signal": MACD_SIGNAL,
            "top_n": top_n, "rule": "MACD柱(DIF-DEA)×2 < 0",
        },
        "stats": {
            "universe": len(rows),
            "top_n": len(top),
            "watch_count": len(watch),
            "neg_in_top": len(watch),
        },
        "top": top,
        "watch": watch,
        "all_neg_codes": [r["symbol"] for r in sorted(rows, key=lambda x: -x["amount"]) if r["hist_neg"]],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv-dir", default=str(DEFAULT_CSV_DIR))
    ap.add_argument("--name-src", default=str(DEFAULT_NAME_SRC))
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--out", default=str(HERE / "data" / "latest.json"))
    ap.add_argument("--html", default=str(HERE / "index.html"))
    args = ap.parse_args()

    data = build(Path(args.csv_dir), Path(args.name_src), top_n=args.top)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"[OK] {data['trade_date']} | 全库 {data['stats']['universe']} 只 | "
          f"成交额前{args.top} | 其中 MACD 柱为负 {data['stats']['watch_count']} 只")
    print(f"[OK] 数据 -> {out}")

    if args.html:
        from render import render_html
        html = render_html(data)
        Path(args.html).write_text(html, encoding="utf-8")
        print(f"[OK] 页面 -> {args.html}")


if __name__ == "__main__":
    main()
