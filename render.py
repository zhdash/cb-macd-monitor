#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把计算好的数据渲染成自包含 HTML（本地/线上共用同一份文件）"""
from __future__ import annotations

import json


def _fmt_yi(v: float) -> str:
    return f"{v / 1e8:.2f}"


def render_html(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    trade_date = data.get("trade_date", "")
    gen = data.get("generated_at", "")
    st = data.get("stats", {})

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>可转债 MACD 监控 · {trade_date}</title>
<script async src="https://cdn.jsdelivr.net/npm/@tencent-ai/workbuddy-analytics@latest/lib/analytics.global.js"></script>
<style>
:root{{
  --bg:#f5f6f8; --panel:#ffffff; --line:#e6e8ec; --line2:#eff1f4;
  --tx:#1a1d24; --tx2:#5b6270; --tx3:#8d94a1;
  --up:#e03131; --down:#0ca678; --flat:#8d94a1;
  --accent:#2f6feb; --accent-soft:#eaf1ff;
  --warn:#f08c00; --warn-soft:#fff4e0;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{
  background:var(--bg); color:var(--tx); font-size:13px; line-height:1.5;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei","PingFang SC",sans-serif;
  -webkit-font-smoothing:antialiased;
}}
.wrap{{max-width:1560px;margin:0 auto;padding:18px 20px 60px}}

/* ---------- header ---------- */
header{{display:flex;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:14px}}
h1{{font-size:19px;font-weight:650;letter-spacing:-.2px}}
h1 span{{color:var(--tx3);font-weight:400;font-size:13px;margin-left:8px}}
.meta{{margin-left:auto;display:flex;gap:22px;align-items:flex-end}}
.stat{{text-align:right}}
.stat b{{display:block;font-size:19px;font-weight:650;font-variant-numeric:tabular-nums;line-height:1.2}}
.stat i{{font-style:normal;font-size:11px;color:var(--tx3);letter-spacing:.4px}}
.stat.hi b{{color:var(--up)}}
.stat.lo b{{color:var(--down)}}

/* ---------- toolbar ---------- */
.bar{{
  display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  background:var(--panel);border:1px solid var(--line);border-radius:10px;
  padding:9px 12px;
}}
.bar .lbl{{font-size:11px;color:var(--tx3);letter-spacing:.5px;text-transform:uppercase}}
.seg{{display:flex;background:#f0f2f5;border-radius:7px;padding:2px;gap:2px}}
.seg button{{
  border:0;background:transparent;font:inherit;font-size:12px;color:var(--tx2);
  padding:5px 11px;border-radius:5px;cursor:pointer;transition:.12s;white-space:nowrap;
}}
.seg button:hover{{color:var(--tx)}}
.seg button.on{{background:#fff;color:var(--tx);font-weight:600;box-shadow:0 1px 2px rgba(16,24,40,.1)}}
.sel{{
  border:1px solid var(--line);background:#fff;color:var(--tx2);font:inherit;font-size:12px;
  padding:4px 8px;border-radius:6px;cursor:pointer;
}}
.grow{{flex:1}}
.legend{{display:flex;gap:14px;font-size:11px;color:var(--tx3);align-items:center}}
.legend i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:middle}}

/* ---------- 布局：第一行表格通栏，第二行自选框 + 图 ---------- */
.stack{{display:flex;flex-direction:column;gap:14px}}
.row2{{display:grid;grid-template-columns:354px minmax(0,1fr);gap:14px;align-items:start}}
@media(max-width:1180px){{.row2{{grid-template-columns:minmax(0,1fr)}}}}

.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
.card-h{{
  display:flex;align-items:center;gap:9px;padding:11px 14px;border-bottom:1px solid var(--line);
}}
.card-h h2{{font-size:13px;font-weight:650;letter-spacing:-.1px}}
.card-h .tag{{
  font-size:10px;font-weight:600;padding:2px 7px;border-radius:20px;
  background:var(--accent-soft);color:var(--accent);letter-spacing:.3px;
}}
.card-h .tag.neg{{background:#e7f7f1;color:var(--down)}}
.card-h .note{{margin-left:auto;font-size:11px;color:var(--tx3)}}

/* ---------- table ---------- */
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
th{{
  font-size:10.5px;font-weight:600;color:var(--tx3);text-transform:uppercase;letter-spacing:.5px;
  padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);background:#fbfbfc;
  position:sticky;top:0;cursor:pointer;user-select:none;white-space:nowrap;
}}
th:first-child,th.l{{text-align:left}}
th:hover{{color:var(--tx)}}
th .arrow{{opacity:.45;font-size:9px}}
td{{padding:7px 10px;text-align:right;border-bottom:1px solid var(--line2);font-size:12.5px;white-space:nowrap}}
tbody tr{{cursor:pointer;transition:background .1s}}
tbody tr:hover{{background:#f7f9fc}}
tbody tr.sel{{background:var(--accent-soft)}}
tbody tr.sel td{{border-bottom-color:#dbe6ff}}
td.l{{text-align:left}}
.rk{{color:var(--tx3);font-size:11px;font-variant-numeric:tabular-nums;width:30px}}
.nm{{font-weight:600;font-size:13px;letter-spacing:.1px}}
.cd{{font-family:var(--mono);font-size:11px;color:var(--tx3);margin-left:5px;letter-spacing:-.2px}}
.up{{color:var(--up)}} .down{{color:var(--down)}} .flat{{color:var(--flat)}}
.mono{{font-family:var(--mono);font-size:11.5px}}
.sparkcell{{width:96px;padding-right:12px}}
.sparkcell svg{{display:block;width:96px;height:22px;overflow:visible}}

/* ---------- badges ---------- */
.bdg{{display:inline-block;font-size:10.5px;font-weight:600;padding:2px 7px;border-radius:5px;letter-spacing:.2px}}
.bdg.new{{background:#ffe8e8;color:#c92a2a}}
.bdg.neg{{background:#e7f7f1;color:#0a7f5c}}
.bdg.pos{{background:#f2f4f7;color:var(--tx3)}}
.bdg.warnb{{background:var(--warn-soft);color:#b35c00}}

/* ---------- watch list ---------- */
.watch{{max-height:none}}
.wrow{{
  display:grid;grid-template-columns:26px minmax(0,1fr) 74px 62px;gap:8px;align-items:center;
  padding:9px 14px;border-bottom:1px solid var(--line2);cursor:pointer;transition:background .1s;
}}
.wrow:hover{{background:#f7f9fc}}
.wrow.sel{{background:var(--accent-soft)}}
.wrow .no{{font-size:11px;color:var(--tx3);font-variant-numeric:tabular-nums}}
.wrow .t1{{font-size:12.5px;font-weight:600;display:flex;align-items:center;gap:6px}}
.wrow .t2{{font-size:10.5px;color:var(--tx3);font-family:var(--mono);margin-top:1px}}
.wrow .h{{text-align:right;font-family:var(--mono);font-size:12px}}
.wrow .h small{{display:block;font-size:10px;color:var(--tx3);font-family:inherit}}
.empty{{padding:34px 16px;text-align:center;color:var(--tx3);font-size:12px}}

/* ---------- detail ---------- */
.detail{{margin-top:14px}}
.dhead{{display:flex;align-items:center;gap:14px;padding:12px 16px;border-bottom:1px solid var(--line);flex-wrap:wrap}}
.dhead .dn{{font-size:16px;font-weight:650}}
.dhead .dc{{font-family:var(--mono);font-size:11.5px;color:var(--tx3)}}
.dhead .dp{{font-size:20px;font-weight:650;font-variant-numeric:tabular-nums;margin-left:6px}}
.dhead .kv{{display:flex;gap:18px;margin-left:auto;flex-wrap:wrap}}
.dhead .kv div{{text-align:right}}
.dhead .kv b{{display:block;font-family:var(--mono);font-size:12.5px;font-weight:600}}
.dhead .kv i{{font-style:normal;font-size:10px;color:var(--tx3);letter-spacing:.3px}}
.chartwrap{{padding:10px 8px 6px;position:relative}}
.chartwrap svg{{display:block;width:100%}}
.chartwrap svg#svg-p{{cursor:grab}}
.chartwrap svg#svg-p:active{{cursor:grabbing}}
.chartwrap svg#svg-z{{cursor:crosshair}}
.vrange{{padding:0 16px 10px;font-size:11px;color:var(--tx3);display:flex;gap:16px;align-items:center;flex-wrap:wrap}}
.vrange b{{color:var(--tx2);font-family:var(--mono);font-weight:500}}
.vrange .rst{{cursor:pointer;color:var(--accent);border-bottom:1px dashed currentColor}}
.tip{{
  position:absolute;pointer-events:none;background:rgba(26,29,36,.94);color:#fff;
  font-size:11px;font-family:var(--mono);padding:6px 9px;border-radius:6px;line-height:1.65;
  white-space:nowrap;opacity:0;transition:opacity .1s;z-index:20;
}}
.tip.on{{opacity:1}}
.foot{{padding:10px 16px;font-size:11px;color:var(--tx3);border-top:1px solid var(--line2);line-height:1.7}}
</style>
</head>
<body>
<div class="wrap">

<header>
  <h1>可转债 MACD 监控<span>5 分钟周期 · MACD(12,26,9)</span></h1>
  <div class="meta">
    <div class="stat"><i>交易日</i><b style="font-size:15px" id="s-date">{trade_date}</b></div>
    <div class="stat"><i>成交额前</i><b id="s-top">{st.get('top_n', 0)}</b></div>
    <div class="stat lo"><i>MACD 为负</i><b id="s-neg">{st.get('watch_count', 0)}</b></div>
    <div class="stat"><i>生成于</i><b style="font-size:12px;font-weight:500;color:var(--tx2)" id="s-gen">{gen}</b></div>
  </div>
</header>

<div class="stack">
  <div class="row2">
  <div class="card">
    <div class="card-h">
      <h2>自选框</h2>
      <span class="tag neg" id="wtag">MACD 柱 &lt; 0</span>
      <span class="note" id="wcount"></span>
    </div>
    <div id="wlist"></div>
  </div>

<div class="card detail" id="detail" style="display:none">
  <div class="dhead">
    <span class="dn" id="d-name">—</span>
    <span class="dc" id="d-code"></span>
    <span class="dp" id="d-price">—</span>
    <span id="d-chg"></span>
    <div class="kv">
      <div><b id="d-dif">—</b><i>DIF</i></div>
      <div><b id="d-dea">—</b><i>DEA</i></div>
      <div><b id="d-hist">—</b><i>MACD 柱</i></div>
      <div><b id="d-streak">—</b><i>负柱连续</i></div>
    </div>
  </div>
  <div class="chartwrap" id="cw">
    <svg id="svg-p"></svg>
    <svg id="svg-m"></svg>
    <svg id="svg-z"></svg>
    <div class="tip" id="tip"></div>
  </div>
  <div class="vrange">
    <span>视窗 <b id="vrange">—</b></span>
    <span>共 <b id="vtotal">—</b> 根</span>
    <span style="color:var(--tx3)">按住拖动平移 · 滚轮缩放 · 双击复位</span>
    <span class="rst" id="vreset">回到最近 2 天</span>
  </div>
  <div class="foot">
    数据源：通达信本地 5 分钟数据（cb_5m），不使用任何网络行情接口。MACD 参数 12/26/9，柱 =（DIF − DEA）× 2，与通达信显示一致。<br>
    单根负柱/正柱仅为技术状态提示，不构成买卖建议。
  </div>
</div>
  </div>
  <div class="bar">
    <span class="lbl">自选口径</span>
    <div class="seg" id="seg-rule">
      <button data-rule="hist" class="on">MACD 柱 &lt; 0</button>
      <button data-rule="dif">DIF &lt; 0</button>
      <button data-rule="both">柱与 DIF 双负</button>
    </div>
    <span class="lbl" style="margin-left:8px">排序</span>
    <div class="seg" id="seg-sort">
      <button data-sort="amount" class="on">成交额</button>
      <button data-sort="chg">涨幅</button>
      <button data-sort="hist">柱值</button>
      <button data-sort="streak">负柱连续</button>
    </div>
    <div class="grow"></div>
    <span class="lbl">刷新</span>
    <select id="sel-refresh" class="sel">
      <option value="0">关闭</option>
      <option value="3000" selected>3 秒</option>
      <option value="10000">10 秒</option>
      <option value="30000">30 秒</option>
      <option value="60000">60 秒</option>
    </select>
    <span id="refresh-state" style="font-size:11px;color:var(--tx3);min-width:96px">—</span>
    <div class="legend">
      <span><i style="background:var(--up)"></i>涨 / 正柱</span>
      <span><i style="background:var(--down)"></i>跌 / 负柱</span>
    </div>
  </div>

  <div class="card">
    <div class="card-h">
      <h2>当日成交额前 20</h2>
      <span class="tag">D1 池</span>
      <span class="note">点行查看 5 分钟 MACD 明细</span>
    </div>
    <table>
      <thead>
        <tr>
          <th class="l" style="width:30px">#</th>
          <th class="l">转债</th>
          <th data-k="amount">成交额<span class="arrow">▼</span></th>
          <th data-k="chg" class="l">涨幅</th>
          <th data-k="close">收盘价</th>
          <th data-k="dif">DIF</th>
          <th data-k="dea">DEA</th>
          <th data-k="hist">MACD 柱</th>
          <th class="l" style="width:96px">柱走势</th>
          <th class="l" style="width:82px">状态</th>
        </tr>
      </thead>
      <tbody id="tb"></tbody>
    </table>
  </div>
</div>
</div>

<script>
const DATA = {payload};
let T = DATA.top || [];
const RULES = {{
  hist: r => r.hist < 0,
  dif:  r => r.dif < 0,
  both: r => r.hist < 0 && r.dif < 0
}};
const RLBL = {{hist:'MACD 柱 < 0', dif:'DIF < 0', both:'柱与 DIF 双负'}};

let rule = 'hist';
let sortKey = 'amount';
let sortDesc = true;
let selected = null;
const VIEW = {{ sym: null, start: 0, count: 96, total: 0 }};
let DRAG = null;
let LOCK = null;
let DRAGGED = false;

const $ = s => document.querySelector(s);
const fmt = (v,n=3) => (v===null||v===undefined) ? '—' : Number(v).toFixed(n);
const cls = v => v>0 ? 'up' : (v<0 ? 'down' : 'flat');
const sgn = v => (v>0?'+':'') + Number(v).toFixed(2);

/* ---------- 微柱图 ---------- */
function spark(hist) {{
  const W=96,H=22,n=hist.length; if(!n) return '';
  let mx=Math.max(...hist.map(Math.abs), 1e-6);
  const bw = W/n;
  const zero = H/2;
  let s = '';
  hist.forEach((v,i)=>{{
    const h = Math.abs(v)/mx * (H/2-1);
    const x = i*bw, y = v>=0 ? zero-h : zero;
    s += `<rect x="${{x.toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{Math.max(bw-0.5,0.6).toFixed(1)}}" height="${{Math.max(h,0.5).toFixed(1)}}" fill="${{v>=0?'var(--up)':'var(--down)'}}" opacity="${{0.35+0.65*Math.min(1,Math.abs(v)/mx)}}"/>`;
  }});
  s += `<line x1="0" y1="${{zero}}" x2="${{W}}" y2="${{zero}}" stroke="var(--line)" stroke-width="1"/>`;
  return `<svg viewBox="0 0 ${{W}} ${{H}}" preserveAspectRatio="none">${{s}}</svg>`;
}}

/* ---------- 自选框 ---------- */
// 两个条件必须同时满足（AND）：
//   ① 口径条件（默认 MACD 柱 < 0）  ② 主力 VAR4 < -90（转负且跌得够深）
// 另外仍限定在成交额前 20 内（T 本身只有 20 只）
const ZL_MAX = -90;

function negatives() {{
  const f = RULES[rule];
  return T.filter(r => f(r) && r.zl != null && r.zl < ZL_MAX)
          .sort((a,b)=> b.amount - a.amount);
}}

function renderWatch() {{
  const list = negatives();
  $('#wtag').textContent = '前20内 · ' + RLBL[rule] + ' 且 主力 < ' + ZL_MAX;
  $('#wcount').textContent = list.length + ' / ' + T.length + ' 只';
  // 顶部统计只反映口径本身
  $('#s-neg').textContent = T.filter(RULES[rule]).length;
  const box = $('#wlist');
  if (!list.length) {{
    const neg = T.filter(RULES[rule]);
    const deepest = neg.length ? Math.min.apply(null, neg.map(r => r.zl == null ? 0 : r.zl)) : null;
    const extra = (deepest !== null) ? '（这些标的主力最深仅 ' + deepest.toFixed(1) + '）' : '';
    box.innerHTML = '<div class="empty">成交额前 20 中没有同时满足条件的标的<br><span style="font-size:11px;color:var(--tx3)">需 ' + RLBL[rule] + ' 且 主力 < ' + ZL_MAX + extra + '</span></div>';
    return;
  }}
  box.innerHTML = list.map((r,i)=>{{
    const p = r.hist >= 0 ? '+' : '';
    const badge = r.phase === '刚刚转负' ? '<span class="bdg new">新翻负</span>'
                : r.phase === '持续为负' ? '<span class="bdg neg">持续负</span>'
                : '<span class="bdg pos">' + r.phase + '</span>';
    return `<div class="wrow${{selected===r.symbol?' sel':''}}" data-sym="${{r.symbol}}">
      <div class="no">${{i+1}}</div>
      <div>
        <div class="t1">${{r.name||'—'}} ${{badge}}</div>
        <div class="t2">成交 ${{(r.amount/1e8).toFixed(2)}}亿${{r.chg!==null?' · '+sgn(r.chg)+'%':''}} · <span style="color:${{(r.zl||0)<0?'var(--down)':'var(--up)'}};font-weight:600">主力 ${{r.zl!=null?r.zl.toFixed(1):'—'}}</span></div>
      </div>
      <div class="h">${{p}}${{fmt(r.hist,3)}}<small>柱 ${{r.neg_streak}}根</small></div>
      <div>${{spark(r.spark_hist.slice(-24))}}</div>
    </div>`;
  }}).join('');
  box.querySelectorAll('.wrow').forEach(el=>el.onclick=()=>select(el.dataset.sym));
}}

/* ---------- 主表 ---------- */
function renderTable() {{
  const rows = [...T].sort((a,b)=>{{
    let x,y;
    if (sortKey==='streak') {{ x=a.neg_streak; y=b.neg_streak; }}
    else {{ x=a[sortKey]; y=b[sortKey]; }}
    x = (x===null||x===undefined) ? -1e9 : x;
    y = (y===null||y===undefined) ? -1e9 : y;
    return sortDesc ? y-x : x-y;
  }});
  $('#tb').innerHTML = rows.map((r,i)=>{{
    let badge, bcls;
    if (r.phase==='刚刚转负') {{ badge='新翻负'; bcls='new'; }}
    else if (r.phase==='刚刚转正') {{ badge='新翻正'; bcls='warnb'; }}
    else if (r.phase==='持续为负') {{ badge='持续负'; bcls='neg'; }}
    else {{ badge='持续正'; bcls='pos'; }}
    return `<tr data-sym="${{r.symbol}}" class="${{selected===r.symbol?'sel':''}}">
      <td class="l rk">${{i+1}}</td>
      <td class="l"><span class="nm">${{r.name||'—'}}</span></td>
      <td class="mono">${{(r.amount/1e8).toFixed(2)}}<span style="color:var(--tx3);font-size:10px">亿</span></td>
      <td class="l ${{cls(r.chg)}}" style="font-weight:600">${{r.chg===null?'—':sgn(r.chg)+'%'}}</td>
      <td class="mono">${{fmt(r.close,3)}}</td>
      <td class="mono ${{cls(r.dif)}}">${{fmt(r.dif,3)}}</td>
      <td class="mono ${{cls(r.dea)}}">${{fmt(r.dea,3)}}</td>
      <td class="mono ${{cls(r.hist)}}" style="font-weight:600">${{sgn(r.hist)}}</td>
      <td class="l sparkcell">${{spark(r.spark_hist.slice(-30))}}</td>
      <td class="l"><span class="bdg ${{bcls}}">${{badge}}</span></td>
    </tr>`;
  }}).join('');
  $('#tb').querySelectorAll('tr').forEach(el=>el.onclick=()=>select(el.dataset.sym));
}}

/* ---------- 详情图 ---------- */
function path(pts) {{
  return pts.map((p,i)=> (i?'L':'M') + p[0].toFixed(2) + ' ' + p[1].toFixed(2)).join(' ');
}}

function drawDetail(r) {{
  const cw = $('#cw');
  const W = Math.max(cw.clientWidth - 16, 320);
  const HP = 172, HM = 132, HZ = 96, GAP = 20, PADL = 52, PADR = 12, PADT = 10;

  // ---------- 视窗切片（默认最近 2 天 = 96 根）----------
  const total = (r.spark_close || []).length;
  if (VIEW.sym !== r.symbol) {{
    VIEW.sym = r.symbol;
    VIEW.count = 96;
    VIEW.start = Math.max(0, total - VIEW.count);
  }}
  VIEW.total = total;
  VIEW.count = Math.max(24, Math.min(VIEW.count, total || 24));
  VIEW.start = Math.max(0, Math.min(VIEW.start, Math.max(0, total - VIEW.count)));
  const s0 = VIEW.start, s1 = Math.min(total, s0 + VIEW.count);
  if (LOCK !== null && (LOCK < s0 || LOCK >= s1)) LOCK = null;

  // ---------- 5 分钟 K 线 ----------
  const op = (r.spark_o || []).slice(s0, s1);
  const hi = (r.spark_h || []).slice(s0, s1);
  const lo = (r.spark_l || []).slice(s0, s1);
  const cl = (r.spark_close || []).slice(s0, s1);
  const tp = (r.spark_time || []).slice(s0, s1);
  const amtv = (r.spark_amt || []).slice(s0, s1);
  const prevC = s0 > 0 ? (r.spark_close[s0-1] || null) : null;
  const n = cl.length;
  const pw = W - PADL - PADR;
  const pmin = Math.min(...lo, ...cl), pmax = Math.max(...hi, ...cl);
  const prange = (pmax - pmin) || 1;
  const px = i => PADL + (n<=1?0:(i/(n-1))*pw);
  const py = v => PADT + (1-(v-pmin)/prange) * (HP-PADT-8);
  const bw = pw / Math.max(n,1);
  const bodyW = Math.max(Math.min(bw*0.68, 6), 0.9);

  const sP = $('#svg-p');
  sP.setAttribute('viewBox', `0 0 ${{W}} ${{HP}}`);
  sP.setAttribute('height', HP);

  let g = '';
  for (let k=0;k<=3;k++){{
    const v = pmin + prange*(3-k)/3;
    const y = py(v);
    g += `<line x1="${{PADL}}" y1="${{y.toFixed(1)}}" x2="${{W-PADR}}" y2="${{y.toFixed(1)}}" stroke="var(--line2)" stroke-width="1"/>`;
    g += `<text x="${{PADL-8}}" y="${{(y+3.5).toFixed(1)}}" text-anchor="end" font-size="10" fill="var(--tx3)" font-family="var(--mono)">${{v.toFixed(2)}}</text>`;
  }}

  for (let i=0;i<n;i++){{
    const up = cl[i] >= op[i];
    const col = up ? 'var(--up)' : 'var(--down)';
    const x = px(i);
    const yH = py(hi[i]), yL = py(lo[i]);
    const yO = py(op[i]), yC = py(cl[i]);
    const top = Math.min(yO, yC), bot = Math.max(yO, yC);
    g += `<line x1="${{x.toFixed(1)}}" y1="${{yH.toFixed(1)}}" x2="${{x.toFixed(1)}}" y2="${{yL.toFixed(1)}}" stroke="${{col}}" stroke-width="1"/>`;
    g += `<rect x="${{(x-bodyW/2).toFixed(1)}}" y="${{top.toFixed(1)}}" width="${{bodyW.toFixed(1)}}" height="${{Math.max(bot-top,0.9).toFixed(1)}}" fill="${{col}}"/>`;
  }}

  const lastC = cl[n-1];
  const lastY = py(lastC);
  g += `<line x1="${{PADL}}" y1="${{lastY.toFixed(1)}}" x2="${{W-PADR}}" y2="${{lastY.toFixed(1)}}" stroke="var(--tx3)" stroke-width="1" stroke-dasharray="2 3" opacity=".45"/>`;
  g += `<text x="${{W-PADR}}" y="${{(lastY-5).toFixed(1)}}" text-anchor="end" font-size="10.5" fill="var(--tx2)" font-family="var(--mono)" font-weight="600">${{lastC.toFixed(3)}}</text>`;

  g += `<g id="cross-p" style="display:none">
    <line y1="${{PADT}}" y2="${{HP}}" stroke="#98a2b3" stroke-width="1" stroke-dasharray="3 3"/>
  </g>`;
  g += `<rect x="${{PADL}}" y="${{PADT}}" width="${{pw}}" height="${{HP-PADT}}" fill="transparent" id="hit-p"/>`;
  sP.innerHTML = g;

  // ---------- MACD 图 ----------
  const dif = (r.spark_dif || []).slice(s0, s1);
  const dea = (r.spark_dea || []).slice(s0, s1);
  const hist = (r.spark_hist || []).slice(s0, s1);
  const sM = $('#svg-m');
  sM.setAttribute('viewBox', `0 0 ${{W}} ${{HM}}`);
  sM.setAttribute('height', HM);

  const all = [...dif, ...dea, 0];
  let mmax = Math.max(...all), mmin = Math.min(...all);
  const span = Math.max(Math.abs(mmax), Math.abs(mmin)) || 1;
  mmax = span * 1.15; mmin = -span * 1.15;
  const mr = mmax - mmin;
  const mx = i => PADL + (n<=1?0:(i/(n-1))*pw);
  const my = v => (1-(v-mmin)/mr) * (HM-14) + 6;
  const zeroY = my(0);

  let gm = '';
  // 与上方 K 线图的分隔
  gm += `<line x1="0" y1="0.5" x2="${{W}}" y2="0.5" stroke="var(--line)" stroke-width="1"/>`;
  gm += `<text x="${{W-PADR}}" y="14" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)" letter-spacing=".5">MACD(12,26,9)</text>`;
  // 柱
  hist.forEach((v,i)=>{{
    const y = v>=0 ? my(v) : zeroY;
    const h = Math.max(Math.abs(my(v)-zeroY), 0.6);
    gm += `<rect x="${{(mx(i)-bw*0.35).toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{Math.max(bw*0.7,0.7).toFixed(1)}}" height="${{h.toFixed(1)}}" fill="${{v>=0?'var(--up)':'var(--down)'}}" opacity=".55"/>`;
  }});
  // 零轴
  gm += `<line x1="${{PADL}}" y1="${{zeroY.toFixed(1)}}" x2="${{W-PADR}}" y2="${{zeroY.toFixed(1)}}" stroke="var(--line)" stroke-width="1"/>`;
  // DIF / DEA
  gm += `<path d="${{path(dif.map((v,i)=>[mx(i),my(v)]))}}" fill="none" stroke="var(--accent)" stroke-width="1.5"/>`;
  gm += `<path d="${{path(dea.map((v,i)=>[mx(i),my(v)]))}}" fill="none" stroke="#f08c00" stroke-width="1.3" opacity=".9"/>`;
  // 轴标
  gm += `<text x="${{PADL-8}}" y="${{(my(mmax*0.85)+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">${{(mmax*0.85).toFixed(2)}}</text>`;
  gm += `<text x="${{PADL-8}}" y="${{(my(0)+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">0</text>`;
  gm += `<text x="${{PADL-8}}" y="${{(my(mmin*0.85)+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">${{(mmin*0.85).toFixed(2)}}</text>`;
  // 图例
  gm += `<g font-size="10" fill="var(--tx2)" font-family="var(--mono)">
    <rect x="${{PADL+4}}" y="2" width="0" height="0"/>
    <circle cx="${{PADL+7}}" cy="8" r="3" fill="var(--accent)"/>
    <text x="${{PADL+14}}" y="11.5" fill="var(--tx2)">DIF</text>
    <circle cx="${{PADL+50}}" cy="8" r="3" fill="#f08c00"/>
    <text x="${{PADL+57}}" y="11.5" fill="var(--tx2)">DEA</text>
  </g>`;
  gm += `<g id="cross-m" style="display:none">
    <line y1="0" y2="${{HM}}" stroke="#98a2b3" stroke-width="1" stroke-dasharray="3 3"/>
    <circle r="3" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
    <circle r="3" fill="none" stroke="#f08c00" stroke-width="1.5"/>
  </g>`;
  gm += `<rect x="${{PADL}}" y="0" width="${{pw}}" height="${{HM}}" fill="transparent" id="hit-m"/>`;
  sM.innerHTML = gm;

  // ---------- 主力副图 ----------
  const zl = (r.spark_zl || []).slice(s0, s1);
  const sZ = $('#svg-z');
  sZ.setAttribute('viewBox', `0 0 ${{W}} ${{HZ}}`);
  sZ.setAttribute('height', HZ);

  const zabs = Math.max(...zl.map(Math.abs), 1e-6) * 1.18;
  const zy = v => (1 - (v + zabs) / (2 * zabs)) * (HZ - 18) + 9;
  const z0 = zy(0);

  let gz = '';
  gz += `<line x1="0" y1="0.5" x2="${{W}}" y2="0.5" stroke="var(--line)" stroke-width="1"/>`;
  gz += `<text x="${{W-PADR}}" y="14" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)" letter-spacing=".5">主力 VAR4</text>`;

  zl.forEach((v, i) => {{
    const x = mx(i);
    const yTop = v >= 0 ? zy(v) : z0;
    const hh = Math.max(Math.abs(zy(v) - z0), 0.6);
    gz += `<rect x="${{(x - bw*0.35).toFixed(1)}}" y="${{yTop.toFixed(1)}}" width="${{Math.max(bw*0.7,0.7).toFixed(1)}}" height="${{hh.toFixed(1)}}" fill="${{v>=0?'var(--up)':'var(--down)'}}" opacity=".45"/>`;
  }});

  gz += `<line x1="${{PADL}}" y1="${{z0.toFixed(1)}}" x2="${{W-PADR}}" y2="${{z0.toFixed(1)}}" stroke="var(--line)" stroke-width="1"/>`;
  gz += `<path d="${{path(zl.map((v,i)=>[mx(i), zy(v)]))}}" fill="none" stroke="var(--up)" stroke-width="1.5" stroke-linejoin="round"/>`;

  gz += `<text x="${{PADL-8}}" y="${{(zy(zabs*0.75)+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">${{(zabs*0.75).toFixed(1)}}</text>`;
  gz += `<text x="${{PADL-8}}" y="${{(z0+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">0</text>`;
  gz += `<text x="${{PADL-8}}" y="${{(zy(-zabs*0.75)+3).toFixed(1)}}" text-anchor="end" font-size="9.5" fill="var(--tx3)" font-family="var(--mono)">${{(-zabs*0.75).toFixed(1)}}</text>`;

  gz += `<g id="cross-z" style="display:none">
    <line y1="0" y2="${{HZ}}" stroke="#98a2b3" stroke-width="1" stroke-dasharray="3 3"/>
  </g>`;
  gz += `<rect x="${{PADL}}" y="0" width="${{pw}}" height="${{HZ}}" fill="transparent" id="hit-z"/>`;
  sZ.innerHTML = gz;

  // ---------- 交互 ----------
  const tip = $('#tip');
  const hitP = sP.querySelector('#hit-p');
  const hitM = sM.querySelector('#hit-m');
  const cp = sP.querySelector('#cross-p');
  const cm = sM.querySelector('#cross-m');
  const hitZ = sZ.querySelector('#hit-z');
  const cz = sZ.querySelector('#cross-z');

  function showAt(i, ev) {{
    const cx = mx(i);
    cp.style.display = 'block';
    cp.querySelector('line').setAttribute('x1', cx);
    cp.querySelector('line').setAttribute('x2', cx);

    cm.style.display = 'block';
    cm.querySelector('line').setAttribute('x1', cx);
    cm.querySelector('line').setAttribute('x2', cx);
    const cs = cm.querySelectorAll('circle');
    cs[0].setAttribute('cx', cx); cs[0].setAttribute('cy', my(dif[i]));
    cs[1].setAttribute('cx', cx); cs[1].setAttribute('cy', my(dea[i]));

    cz.style.display = 'block';
    cz.querySelector('line').setAttribute('x1', cx);
    cz.querySelector('line').setAttribute('x2', cx);

    // 相对前一根的涨跌幅
    const base = i > 0 ? cl[i-1] : prevC;
    const pct = (base && base !== 0) ? (cl[i] / base - 1) * 100 : null;
    const pctTxt = pct === null ? '—' : (pct >= 0 ? '+' : '') + pct.toFixed(2) + '%';
    const pcCol = pct === null ? '#c9ced8' : (pct >= 0 ? '#ff9a9a' : '#5fd6a8');

    // 成交额（万元 => 亿/万）
    const wv = amtv[i];
    const amtTxt = (wv === undefined || wv === null) ? '—'
      : (wv >= 10000 ? (wv / 10000).toFixed(2) + ' 亿' : wv.toFixed(1) + ' 万');

    const tm = (tp[i]||'').replace(' ', ' · ');
    const hv = hist[i];
    const dir = cl[i] >= (op[i] === undefined ? cl[i] : op[i]) ? '涨' : '跌';
    tip.innerHTML = tm + '　' + dir + '　<span style="color:' + pcCol + ';font-weight:600">' + pctTxt + '</span>'
      + '<br>开 ' + (op[i]||0).toFixed(3) + '　高 ' + (hi[i]||0).toFixed(3)
      + '<br>低 ' + (lo[i]||0).toFixed(3) + '　收 ' + cl[i].toFixed(3)
      + '<br>成交额 ' + amtTxt
      + '<br>DIF ' + dif[i].toFixed(3) + '　DEA ' + dea[i].toFixed(3)
      + '<br>柱 <span style="color:' + (hv>=0?'#ff9a9a':'#5fd6a8') + ';font-weight:600">' + (hv>=0?'+':'') + hv.toFixed(3) + '</span>'
      + '<br>主力 <span style="color:' + ((zl[i]||0)>=0?'#ff9a9a':'#5fd6a8') + ';font-weight:600">' + ((zl[i]||0)>=0?'+':'') + (zl[i]||0).toFixed(3) + '</span>';
    tip.classList.add('on');

    const sRect = sP.getBoundingClientRect();
    const sc = W / Math.max(sRect.width, 1);
    const box = cw.getBoundingClientRect();
    let left = (cx/sc) + 14;
    if (left > box.width - 170) left = (cx/sc) - 170;
    tip.style.left = Math.max(4, left) + 'px';
    if (ev) tip.style.top = (ev.clientY - box.top + 14) + 'px';
    else if (!tip.style.top) tip.style.top = '40px';
  }}

  function idxFromEvent(ev) {{
    const rect = (ev.currentTarget.ownerSVGElement || ev.currentTarget).getBoundingClientRect();
    const scale = W / rect.width;
    const x = (ev.clientX - rect.left) * scale;
    let i = Math.round((x - PADL) / pw * (n-1));
    return Math.max(0, Math.min(n-1, i));
  }}

  function move(ev) {{
    if (LOCK !== null) return;
    showAt(idxFromEvent(ev), ev);
  }}

  function leave() {{
    if (LOCK !== null) {{
      const li = LOCK - s0;
      if (li >= 0 && li < n) {{ showAt(li, null); return; }}
    }}
    cp.style.display = 'none'; cm.style.display = 'none'; cz.style.display = 'none'; tip.classList.remove('on');
  }}

  hitP.onclick = (ev) => {{
    if (DRAGGED) return;
    const i = idxFromEvent(ev);
    if (LOCK === s0 + i) {{ LOCK = null; leave(); }}
    else {{ LOCK = s0 + i; showAt(i, ev); }}
  }};
  [hitP, hitM, hitZ].forEach(h=>{{ h.onmousemove = move; h.onmouseleave = leave; }});

  // 拖动平移
  hitP.onmousedown = (ev) => {{
    DRAG = {{ x0: ev.clientX, start: VIEW.start, pw: pw, n: total, W: W }};
    DRAGGED = false;
    LOCK = null;
    ev.preventDefault();
    document.body.style.cursor = 'grabbing';
  }};
  // 滚轮缩放（以鼠标位置为锚点）
  hitP.onwheel = (ev) => {{
    ev.preventDefault();
    if (total <= 24) return;
    const old = VIEW.count;
    const next = Math.max(24, Math.min(total, Math.round(old * (ev.deltaY > 0 ? 1.25 : 0.8))));
    if (next === old) return;
    const rr = sP.getBoundingClientRect();
    const sc = W / rr.width;
    const mxv = (ev.clientX - rr.left) * sc;
    const ratio = Math.max(0, Math.min(1, (mxv - PADL) / pw));
    const anchor = VIEW.start + ratio * old;
    VIEW.count = next;
    VIEW.start = Math.max(0, Math.min(Math.max(0, total - next), Math.round(anchor - ratio * next)));
    drawDetail(r);
  }};
  // 双击复位到最近 2 天
  hitP.ondblclick = () => {{
    VIEW.count = 96;
    VIEW.start = Math.max(0, total - 96);
    drawDetail(r);
  }};

  const vr = document.getElementById('vrange');
  const vt = document.getElementById('vtotal');
  if (vr) vr.textContent = (tp[0] || '') + ' → ' + (tp[n-1] || '');
  if (vt) vt.textContent = String(total);
}}

function select(sym, doScroll) {{
  const r = T.find(x=>x.symbol===sym); if (!r) return;
  const same = (selected === sym);
  selected = same ? null : sym;
  LOCK = null;
  renderTable(); renderWatch();
  const d = $('#detail');
  if (!selected) {{ d.style.display='none'; return; }}
  d.style.display = 'block';
  $('#d-name').textContent = r.name || '—';
  $('#d-code').textContent = '5 分钟 · MACD(12,26,9)';
  $('#d-price').textContent = fmt(r.close,3);
  $('#d-price').className = 'dp ' + cls(r.chg);
  $('#d-chg').innerHTML = r.chg===null ? '' :
    `<span class="bdg ${{r.chg>=0?'new':'neg'}}">${{sgn(r.chg)}}%</span>`;
  $('#d-dif').textContent = fmt(r.dif,3);
  $('#d-dif').className = cls(r.dif);
  $('#d-dea').textContent = fmt(r.dea,3);
  $('#d-dea').className = cls(r.dea);
  $('#d-hist').textContent = sgn(r.hist);
  $('#d-hist').className = cls(r.hist);
  $('#d-streak').textContent = r.neg_streak + ' 根';
  drawDetail(r);
  if (doScroll !== false) setTimeout(()=>d.scrollIntoView({{behavior:'smooth', block:'nearest'}}), 40);
}}

/* ---------- 事件 ---------- */
$('#seg-rule').querySelectorAll('button').forEach(b=>b.onclick=()=>{{
  $('#seg-rule').querySelectorAll('button').forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); rule = b.dataset.rule; renderWatch();
}});
$('#seg-sort').querySelectorAll('button').forEach(b=>b.onclick=()=>{{
  $('#seg-sort').querySelectorAll('button').forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); sortKey = b.dataset.sort; sortDesc = true; renderTable();
}});
document.querySelectorAll('th[data-k]').forEach(th=>th.onclick=()=>{{
  const k = th.dataset.k;
  if (sortKey===k) sortDesc = !sortDesc; else {{ sortKey=k; sortDesc=true; }}
  renderTable();
}});
let rz;
window.addEventListener('resize', ()=>{{
  clearTimeout(rz);
  rz = setTimeout(()=>{{ if (selected) {{ const r=T.find(x=>x.symbol===selected); if(r) drawDetail(r); }} }}, 160);
}});

renderTable();
renderWatch();
if (T.length) select(T[0].symbol, false);

/* ---------- 图表拖动 / 缩放 ---------- */
window.addEventListener('mousemove', (ev) => {{
  if (!DRAG) return;
  if (Math.abs(ev.clientX - DRAG.x0) > 3) DRAGGED = true;
  const sP = document.getElementById('svg-p');
  if (!sP) return;
  const rect = sP.getBoundingClientRect();
  const scale = DRAG.W / rect.width;
  const dx = (ev.clientX - DRAG.x0) * scale;
  const perBar = DRAG.pw / Math.max(VIEW.count - 1, 1);
  let ns = DRAG.start - Math.round(dx / perBar);
  ns = Math.max(0, Math.min(Math.max(0, DRAG.n - VIEW.count), ns));
  if (ns !== VIEW.start) {{
    VIEW.start = ns;
    const r = T.find(x => x.symbol === VIEW.sym);
    if (r) drawDetail(r);
  }}
}});
window.addEventListener('mouseup', () => {{
  if (DRAG) {{ DRAG = null; document.body.style.cursor = ''; }}
}});
const vresetBtn = document.getElementById('vreset');
if (vresetBtn) vresetBtn.onclick = () => {{
  VIEW.count = 96;
  VIEW.start = Math.max(0, VIEW.total - 96);
  const r = T.find(x => x.symbol === VIEW.sym);
  if (r) drawDetail(r);
}};

/* ---------- 定时刷新：读取同目录 data/latest.json ---------- */
let RT = null;
let RF = 0;

function setRState(txt, ok) {{
  const el = document.getElementById('refresh-state');
  if (!el) return;
  el.textContent = txt;
  el.style.color = ok ? 'var(--down)' : 'var(--tx3)';
}}

function applyData(d) {{
  if (!d || !Array.isArray(d.top) || !d.top.length) return false;
  const keep = selected;
  T = d.top;
  if (d.stats) DATA.stats = d.stats;
  const de = document.getElementById('s-date');
  if (de && d.trade_date) de.textContent = d.trade_date;
  const ge = document.getElementById('s-gen');
  if (ge && d.generated_at) ge.textContent = d.generated_at;
  selected = null;
  renderTable();
  renderWatch();
  if (keep && T.some(x => x.symbol === keep)) select(keep, false);
  return true;
}}

function pullLatest() {{
  fetch('data/latest.json?t=' + Date.now(), {{ cache: 'no-store' }})
    .then(res => {{ if (!res.ok) throw new Error('HTTP ' + res.status); return res.json(); }})
    .then(d => {{
      if (!applyData(d)) throw new Error('empty');
      RF = 0;
      const t = new Date();
      const p = n => String(n).padStart(2, '0');
      setRState('已更新 ' + p(t.getHours()) + ':' + p(t.getMinutes()) + ':' + p(t.getSeconds()), true);
    }})
    .catch(() => {{
      RF++;
      setRState('无数据源 · 用 serve.py 启动', false);
      // 连续失败就停掉轮询，避免对静态托管每 3 秒空发请求
      if (RF >= 3 && RT) {{ clearInterval(RT); RT = null; }}
    }});
}}

function setRefresh(ms) {{
  if (RT) {{ clearInterval(RT); RT = null; }}
  if (!ms) {{ setRState('已关闭', false); return; }}
  RT = setInterval(pullLatest, ms);
  pullLatest();
}}

const selR = document.getElementById('sel-refresh');
if (selR) {{
  selR.onchange = () => setRefresh(Number(selR.value) || 0);
  setRefresh(Number(selR.value) || 0);
}}
</script>
</body>
</html>
"""
