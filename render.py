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
  padding:9px 12px;margin-bottom:14px;
}}
.bar .lbl{{font-size:11px;color:var(--tx3);letter-spacing:.5px;text-transform:uppercase}}
.seg{{display:flex;background:#f0f2f5;border-radius:7px;padding:2px;gap:2px}}
.seg button{{
  border:0;background:transparent;font:inherit;font-size:12px;color:var(--tx2);
  padding:5px 11px;border-radius:5px;cursor:pointer;transition:.12s;white-space:nowrap;
}}
.seg button:hover{{color:var(--tx)}}
.seg button.on{{background:#fff;color:var(--tx);font-weight:600;box-shadow:0 1px 2px rgba(16,24,40,.1)}}
.grow{{flex:1}}
.legend{{display:flex;gap:14px;font-size:11px;color:var(--tx3);align-items:center}}
.legend i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:middle}}

/* ---------- grid ---------- */
.grid{{display:grid;grid-template-columns:minmax(0,1fr) 372px;gap:14px;align-items:start}}
@media(max-width:1180px){{.grid{{grid-template-columns:minmax(0,1fr)}}}}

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
    <div class="stat"><i>数据源</i><b style="font-size:12px;font-weight:600" id="s-src">内嵌快照</b></div>
  </div>
</header>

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
  <div class="legend">
    <span><i style="background:var(--up)"></i>涨 / 正柱</span>
    <span><i style="background:var(--down)"></i>跌 / 负柱</span>
  </div>
</div>

<div class="grid">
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

  <div class="card">
    <div class="card-h">
      <h2>自选框</h2>
      <span class="tag neg" id="wtag">MACD 柱 &lt; 0</span>
      <span class="note" id="wcount"></span>
    </div>
    <div id="wlist"></div>
  </div>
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
    <div class="tip" id="tip"></div>
  </div>
  <div class="foot">
    数据源：通达信本地 5 分钟数据（cb_5m），不使用任何网络行情接口。MACD 参数 12/26/9，柱 =（DIF − DEA）× 2，与通达信显示一致。<br>
    单根负柱/正柱仅为技术状态提示，不构成买卖建议。
  </div>
</div>

</div>

<script async src="https://cdn.jsdelivr.net/npm/@tencent-ai/workbuddy-cloud-sdk@dev/lib/index.global.js"></script>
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
function negatives() {{
  const f = RULES[rule];
  return T.filter(f).sort((a,b)=> b.amount - a.amount);
}}

function renderWatch() {{
  const list = negatives();
  $('#wtag').textContent = RLBL[rule];
  $('#wcount').textContent = list.length + ' / ' + T.length + ' 只';
  $('#s-neg').textContent = list.length;
  const box = $('#wlist');
  if (!list.length) {{ box.innerHTML = '<div class="empty">当前口径下没有标的</div>'; return; }}
  box.innerHTML = list.map((r,i)=>{{
    const p = r.hist >= 0 ? '+' : '';
    const badge = r.phase === '刚刚转负' ? '<span class="bdg new">新翻负</span>'
                : r.phase === '持续为负' ? '<span class="bdg neg">持续负</span>'
                : '<span class="bdg pos">' + r.phase + '</span>';
    return `<div class="wrow${{selected===r.symbol?' sel':''}}" data-sym="${{r.symbol}}">
      <div class="no">${{i+1}}</div>
      <div>
        <div class="t1">${{r.name||'—'}} ${{badge}}</div>
        <div class="t2">成交 ${{(r.amount/1e8).toFixed(2)}}亿${{r.chg!==null?' · '+sgn(r.chg)+'%':''}}</div>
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
  const HP = 172, HM = 132, GAP = 20, PADL = 52, PADR = 12, PADT = 10;

  // ---------- 价格图 ----------
  const cl = r.spark_close, tp = r.spark_time;
  const n = cl.length;
  const pw = W - PADL - PADR;
  const pmin = Math.min(...cl), pmax = Math.max(...cl);
  const prange = (pmax - pmin) || 1;
  const px = i => PADL + (n<=1?0:(i/(n-1))*pw);
  const py = v => PADT + (1-(v-pmin)/prange) * (HP-PADT-8);

  const sP = $('#svg-p');
  sP.setAttribute('viewBox', `0 0 ${{W}} ${{HP}}`);
  sP.setAttribute('height', HP);

  const lastUp = cl[n-1] >= cl[0];
  const stroke = lastUp ? 'var(--up)' : 'var(--down)';
  let g = `<defs><linearGradient id="gp" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="${{lastUp?'#e03131':'#0ca678'}}" stop-opacity=".16"/>
    <stop offset="100%" stop-color="${{lastUp?'#e03131':'#0ca678'}}" stop-opacity="0"/></linearGradient></defs>`;

  // 网格 + y 轴
  for (let k=0;k<=3;k++){{
    const v = pmin + prange*(3-k)/3;
    const y = py(v);
    g += `<line x1="${{PADL}}" y1="${{y.toFixed(1)}}" x2="${{W-PADR}}" y2="${{y.toFixed(1)}}" stroke="var(--line2)" stroke-width="1"/>`;
    g += `<text x="${{PADL-8}}" y="${{(y+3.5).toFixed(1)}}" text-anchor="end" font-size="10" fill="var(--tx3)" font-family="var(--mono)">${{v.toFixed(2)}}</text>`;
  }}
  // 面积 + 线
  const pts = cl.map((v,i)=>[px(i),py(v)]);
  g += `<path d="${{path(pts)}} L ${{px(n-1).toFixed(1)}} ${{HP}} L ${{PADL}} ${{HP}} Z" fill="url(#gp)"/>`;
  g += `<path d="${{path(pts)}}" fill="none" stroke="${{stroke}}" stroke-width="1.6" stroke-linejoin="round"/>`;
  // 最后一点
  const lx = px(n-1), ly = py(cl[n-1]);
  g += `<circle cx="${{lx.toFixed(1)}}" cy="${{ly.toFixed(1)}}" r="3" fill="${{stroke}}"/>`;
  g += `<text x="${{(lx-6).toFixed(1)}}" y="${{(ly-7).toFixed(1)}}" text-anchor="end" font-size="10.5" fill="${{stroke}}" font-family="var(--mono)" font-weight="600">${{cl[n-1].toFixed(3)}}</text>`;
  // 十字线层
  g += `<g id="cross-p" style="display:none">
    <line y1="${{PADT}}" y2="${{HP}}" stroke="#98a2b3" stroke-width="1" stroke-dasharray="3 3"/>
    <circle r="3.2" fill="none" stroke="${{stroke}}" stroke-width="1.6"/>
  </g>`;
  g += `<rect x="${{PADL}}" y="${{PADT}}" width="${{pw}}" height="${{HP-PADT}}" fill="transparent" id="hit-p"/>`;
  sP.innerHTML = g;

  // ---------- MACD 图 ----------
  const dif = r.spark_dif, dea = r.spark_dea, hist = r.spark_hist;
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
  // 柱
  const bw = pw / Math.max(n,1);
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

  // ---------- 交互 ----------
  const tip = $('#tip');
  const hitP = sP.querySelector('#hit-p');
  const hitM = sM.querySelector('#hit-m');
  const cp = sP.querySelector('#cross-p');
  const cm = sM.querySelector('#cross-m');

  function move(ev) {{
    const rect = (ev.currentTarget.ownerSVGElement || ev.currentTarget).getBoundingClientRect();
    const scale = W / rect.width;
    const x = (ev.clientX - rect.left) * scale;
    let i = Math.round((x - PADL) / pw * (n-1));
    i = Math.max(0, Math.min(n-1, i));
    const cx = mx(i);

    cp.style.display = 'block';
    cp.querySelector('line').setAttribute('x1', cx);
    cp.querySelector('line').setAttribute('x2', cx);
    const c1 = cp.querySelector('circle');
    c1.setAttribute('cx', cx); c1.setAttribute('cy', py(cl[i]));

    cm.style.display = 'block';
    cm.querySelector('line').setAttribute('x1', cx);
    cm.querySelector('line').setAttribute('x2', cx);
    const cs = cm.querySelectorAll('circle');
    cs[0].setAttribute('cx', cx); cs[0].setAttribute('cy', my(dif[i]));
    cs[1].setAttribute('cx', cx); cs[1].setAttribute('cy', my(dea[i]));

    const tm = (tp[i]||'').replace(' ', ' · ');
    const hv = hist[i];
    tip.innerHTML = tm + '<br>价格 ' + cl[i].toFixed(3)
      + '<br>DIF ' + dif[i].toFixed(3) + '　DEA ' + dea[i].toFixed(3)
      + '<br>柱 ' + (hv>=0?'+':'') + hv.toFixed(3);
    tip.classList.add('on');
    const box = cw.getBoundingClientRect();
    let left = (cx/scale) + 12;
    if (left > box.width - 150) left = (cx/scale) - 150;
    tip.style.left = Math.max(4, left) + 'px';
    tip.style.top = (ev.clientY - box.top + 12) + 'px';
  }}
  function leave() {{
    cp.style.display = 'none'; cm.style.display = 'none'; tip.classList.remove('on');
  }}
  [hitP, hitM].forEach(h=>{{ h.onmousemove = move; h.onmouseleave = leave; }});
}}

function select(sym) {{
  const r = T.find(x=>x.symbol===sym); if (!r) return;
  const same = (selected === sym);
  selected = same ? null : sym;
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
  setTimeout(()=>d.scrollIntoView({{behavior:'smooth', block:'nearest'}}), 40);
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
bootCloud();

/* ---------- 云服务：读取最新快照 ---------- */
const PUBLIC_CONFIG = {{
  endpoint: "https://cb-macd-monitor.app.workbuddy.host",
  oauthRelayBaseUrl: "https://www.workbuddy.cn/v2/as/genie-baas/oauth",
  publishableKey: "wbpk_oDC8SLOYk6VdSgwD8Ca8im_k3ySjb0wipFRmLJtA2xXQCxIQsOx9OxM"
}};

function setSrc(label, ok) {{
  const el = document.getElementById('s-src');
  if (!el) return;
  el.textContent = label;
  el.style.color = ok ? 'var(--down)' : 'var(--tx2)';
}}

function applyCloud(p) {{
  if (!p || !Array.isArray(p.r) || !p.r.length) return false;
  const keys = p.k || [];
  const old = {{}};
  (DATA.top || []).forEach(r => {{ old[r.symbol] = r; }});

  T = p.r.map(row => {{
    const o = {{}};
    keys.forEach((k, i) => {{ o[k] = row[i]; }});
    const base = old[o.symbol] || {{}};
    o.hist_neg = o.hist < 0;
    o.dif_neg = o.dif < 0;
    o.both_neg = o.hist_neg && o.dif_neg;
    o.phase = o.phase || '';
    o.spark_hist = base.spark_hist || [];
    o.spark_dif = base.spark_dif || [];
    o.spark_dea = base.spark_dea || [];
    o.spark_close = base.spark_close || [];
    o.spark_time = base.spark_time || [];
    return o;
  }});

  if (p.d) {{
    const dEl = document.getElementById('s-date');
    if (dEl) dEl.textContent = p.d;
  }}
  if (p.g) {{
    const gEl = document.getElementById('s-gen');
    if (gEl) gEl.textContent = p.g;
  }}
  selected = null;
  const det = document.getElementById('detail');
  if (det) det.style.display = 'none';
  renderTable();
  renderWatch();
  return true;
}}

async function syncFromCloud() {{
  try {{
    if (typeof WorkBuddyCloud === 'undefined') {{ setSrc('内嵌快照', false); return; }}
    const c = WorkBuddyCloud.createWorkBuddyCloud({{
      endpoint: PUBLIC_CONFIG.endpoint,
      oauthRelayBaseUrl: PUBLIC_CONFIG.oauthRelayBaseUrl,
      publishableKey: PUBLIC_CONFIG.publishableKey
    }});
    const res = await c.database
      .from('cb_snapshots')
      .select('trade_date,payload')
      .order('trade_date', {{ ascending: false }})
      .limit(1)
      .maybeSingle();
    if (res.error) {{ setSrc('云端不可用', false); return; }}
    if (!res.data || !res.data.payload) {{ setSrc('云端无数据', false); return; }}
    if (applyCloud(res.data.payload)) setSrc('云端 · ' + (res.data.payload.d || ''), true);
  }} catch (e) {{
    setSrc('云端不可用', false);
  }}
}}

function bootCloud() {{
  if (typeof WorkBuddyCloud === 'undefined') {{
    bootCloud.n = (bootCloud.n || 0) + 1;
    if (bootCloud.n < 20) {{ setTimeout(bootCloud, 300); return; }}
    setSrc('内嵌快照', false);
    return;
  }}
  syncFromCloud();
}}
</script>
</body>
</html>
"""
