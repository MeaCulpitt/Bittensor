#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Emit site/atlas.html: three-pane Atlas UI + inline SVG graphs, reading /tmp/atlas_blob.json."""
import json, math, html as H

blob=json.load(open('/tmp/atlas_blob.json'))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bittensor Subnet Atlas</title>
<style>
:root{--bg:#0d1220;--panel:#131b30;--glass:rgba(255,255,255,.07);--line:rgba(255,255,255,.14);
  --ink:#eef2fb;--muted:#96a0b5;--mint:#7ef0c9;--violet:#a78bfa;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"SF Pro Display","Segoe UI",Helvetica,Arial,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:
  radial-gradient(60% 40% at 85% -10%, rgba(167,139,250,.25) 0%, transparent 55%),
  radial-gradient(50% 35% at 0% 100%, rgba(126,240,201,.15) 0%, transparent 50%),
  var(--bg);color:var(--ink);font-family:var(--sans)}
#app{display:grid;grid-template-columns:250px 1fr auto;height:100vh}

/* left sidebar */
#side{border-right:1px solid var(--line);padding:16px 14px;overflow-y:auto}
#side h1{font-size:19px;margin:2px 0 2px;font-weight:750;letter-spacing:-.01em}
#side .sub{font-family:var(--mono);font-size:10px;color:var(--muted);margin-bottom:14px}
#q{width:100%;background:var(--glass);border:1px solid var(--line);color:var(--ink);
   border-radius:10px;padding:8px 11px;font-size:13px;outline:none;font-family:var(--sans)}
#q:focus{border-color:var(--mint)}
.flabel{font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.12em;
        color:var(--muted);margin:16px 0 7px}
.catrow{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:8px;cursor:pointer;
        font-size:12.5px;color:var(--muted)}
.catrow:hover{background:var(--glass);color:var(--ink)}
.catrow.on{background:rgba(126,240,201,.1);color:var(--ink);outline:1px solid rgba(126,240,201,.3)}
.dot{width:8px;height:8px;border-radius:3px;flex:none}
.cnt{margin-left:auto;font-family:var(--mono);font-size:10px;color:var(--muted)}

/* center */
#main{overflow-y:auto;padding:18px 20px}
.viewbar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
.vbtn{font-family:var(--mono);font-size:10.5px;color:var(--muted);background:var(--glass);
      border:1px solid var(--line);border-radius:999px;padding:5px 13px;cursor:pointer}
.vbtn.on{color:#05233d;background:var(--mint);border-color:var(--mint);font-weight:600}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:10px}
.mini{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:14px;
      padding:12px 12px 10px;cursor:pointer;transition:transform .08s ease, border-color .08s}
.mini:hover{transform:translateY(-2px);border-color:var(--mint)}
.edge{position:absolute;left:0;top:10px;bottom:10px;width:3px;border-radius:0 3px 3px 0}
.mhead{display:flex;align-items:center;gap:8px;margin-bottom:9px}
.mlogo{width:30px;height:30px;border-radius:8px;background:var(--glass);object-fit:cover;border:1px solid var(--line)}
.mname{font-weight:700;font-size:13.5px;line-height:1.15;letter-spacing:-.01em;
       overflow:hidden;text-overflow:ellipsis;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.msn{font-family:var(--mono);font-size:9px;color:var(--muted);margin-top:2px}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.chip{font-family:var(--mono);font-size:9px;border:1px solid var(--line);border-radius:5px;
      padding:2px 6px;color:var(--muted)}
.chip b{color:var(--ink);font-weight:650}
.chip.hot{border-color:rgba(126,240,201,.4);color:var(--mint)}

/* right drawer */
#drawer{width:min(500px,46vw);border-left:1px solid var(--line);overflow-y:auto;display:none;
        background:rgba(13,18,32,.82);backdrop-filter:blur(8px);padding:14px}
#drawer.open{display:block}
#dclose{float:right;background:none;border:1px solid var(--line);color:var(--muted);
        border-radius:8px;padding:4px 10px;cursor:pointer;font-family:var(--mono);font-size:11px;z-index:5;position:relative}
.flipscene{perspective:1600px;width:100%}
.flipinner{position:relative;width:100%;transition:transform .55s cubic-bezier(.4,.1,.2,1);
           transform-style:preserve-3d}
.face{backface-visibility:hidden;-webkit-backface-visibility:hidden}
.face.back{position:absolute;top:0;left:0;width:100%;transform:rotateY(180deg)}
.cardwrap{width:100%;display:flex;justify-content:center;transform:none}
.cardwrap .card,.cardwrap > div{transform-origin:top center}
.flipbtn{font-family:var(--mono);font-size:11px;color:var(--mint);background:rgba(126,240,201,.08);
         border:1px solid rgba(126,240,201,.3);border-radius:999px;padding:5px 14px;cursor:pointer;margin:0 auto}

/* deck pager */
.dnav{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;
      position:relative;z-index:5}
.navbtn{font-family:var(--mono);font-size:11px;color:var(--ink);background:var(--glass);
        border:1px solid var(--line);border-radius:8px;padding:5px 12px;cursor:pointer}
.navbtn:hover{border-color:var(--mint);color:var(--mint)}
.dpos{font-family:var(--mono);font-size:10.5px;color:var(--ink);font-weight:600}

/* graphs */
#gwrap{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:18px}
.gcard{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:13px}
.gtitle{font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.13em;
        color:var(--accent,#7ef0c9);margin-bottom:9px;display:flex;align-items:center;gap:6px}
.gtitle::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--violet)}
svg{display:block;width:100%;height:auto}
.legend{display:flex;flex-wrap:wrap;gap:5px 12px;margin-top:8px;font-size:10.5px;color:var(--muted)}
.lg{display:flex;align-items:center;gap:5px;cursor:pointer}
.lg .dot{width:9px;height:9px}
.tip{position:fixed;background:#1b2438;border:1px solid var(--line);border-radius:8px;padding:6px 9px;
     font-size:11px;pointer-events:none;z-index:99;display:none;max-width:240px}
.bar{height:9px;border-radius:5px;background:var(--mint)}
@media(max-width:1100px){#app{grid-template-columns:220px 1fr}#drawer.open{position:fixed;right:0;top:0;bottom:0;z-index:10}}
</style></head><body>
<div id="app">
  <aside id="side">
    <h1>Subnet Atlas</h1>
    <div class="sub">128 cards · live chain badges · Dec 2026</div>
    <input id="q" placeholder="Search name or SN#…">
    <div class="flabel">Categories</div><div id="cats"></div>
    <div class="flabel">Status</div><div id="stats"></div>
    <div class="flabel">Sort</div><div id="sorts"></div>
  </aside>
  <main id="main">
    <div id="gwrap"></div>
    <div class="viewbar" id="viewbar"></div>
    <div id="grid"></div>
  </main>
  <aside id="drawer">
    <button id="dclose" onclick="closeDrawer()">close ×</button>
    <div id="dbody"></div>
  </aside>
</div>
<div class="tip" id="tip"></div>

<script>
const DATA=__BLOB__;
const SUBS=DATA.subs, CL=DATA.catLabel, CC=DATA.catColor;
let state={q:'',cat:null,status:null,sort:'em'};

const fmtM=v=>v>=1e6?'$'+(v/1e6).toFixed(1)+'M':v>=1e3?'$'+Math.round(v/1e3)+'K':'$'+v;
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');

/* ---------- sidebar ---------- */
function buildSidebar(){
  const counts={}; SUBS.forEach(s=>counts[s.cat]=(counts[s.cat]||0)+1);
  const cats=[...new Set(SUBS.map(s=>s.cat))].sort((a,b)=>(counts[b]||0)-(counts[a]||0));
  document.getElementById('cats').innerHTML=cats.map(c=>{
    const n=counts[c]||0;
    return `<div class="catrow ${state.cat===c?'on':''}" onclick="pickCat('${c}')">
      <span class="dot" style="background:${CC[c]||'#94a3b8'}"></span>${CL[c]||c}<span class="cnt">${n}</span></div>`;
  }).join('');
  const sts=['active','immune','dormant','inactive','unknown'];
  const sc={}; SUBS.forEach(s=>sc[s.status]=(sc[s.status]||0)+1);
  document.getElementById('stats').innerHTML=sts.filter(x=>sc[x]).map(x=>
    `<div class="catrow ${state.status===x?'on':''}" onclick="pickStatus('${x}')">${x}<span class="cnt">${sc[x]}</span></div>`).join('');
  const sorts=[['em','Top emissions'],['mcap','Top mcap'],['age','Oldest'],['new','Newest'],['inc','Most reincarnated'],['az','A–Z']];
  document.getElementById('sorts').innerHTML=sorts.map(([k,l])=>
    `<div class="catrow ${state.sort===k?'on':''}" onclick="setSort('${k}')">${l}</div>`).join('');
}
function pickCat(c){state.cat=state.cat===c?null:c;buildSidebar();render()}
function pickStatus(s){state.status=state.status===s?null:s;buildSidebar();render()}
function setSort(k){state.sort=k;buildSidebar();render()}
document.getElementById('q').addEventListener('input',e=>{state.q=e.target.value.toLowerCase();render()});

/* ---------- filtering + grid ---------- */
function filtered(){
  let L=SUBS.filter(s=>
    (!state.cat||s.cat===state.cat)&&
    (!state.status||s.status===state.status)&&
    (!state.q||s.name.toLowerCase().includes(state.q)||('sn'+s.netuid).includes(state.q)));
  const key={em:s=>-s.em,mcap:s=>-s.mcap,age:s=>s.reg,new:s=>-s.reg,inc:s=>-s.inc,az:s=>s.name}[state.sort];
  return L.slice().sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0);
}
function render(){
  const L=filtered();
  document.getElementById('grid').innerHTML=L.map(s=>`
    <div class="mini" onclick="openCard(${s.netuid})">
      <div class="edge" style="background:${CC[s.cat]||'#94a3b8'}"></div>
      <div class="mhead"><img class="mlogo" src="${frontLogo(s.netuid)}" onerror="this.style.visibility='hidden'">
        <div><div class="mname">${esc(s.name)}</div><div class="msn">SN${s.netuid} · ${CL[s.cat]||s.cat}</div></div></div>
      <div class="chips">
        ${s.mcap?`<span class="chip"><b>${fmtM(s.mcap)}</b> mcap</span>`:''}
        ${s.empct?`<span class="chip hot"><b>${s.empct.toFixed(2)}%</b> em</span>`:'<span class="chip">0% em</span>'}
        ${s.miners?`<span class="chip"><b>${s.miners}</b> mn · <b>${s.vals}</b> va</span>`:''}
        ${s.inc>1?`<span class="chip">↻${s.inc} eras</span>`:''}
        <span class="chip">${esc(s.reg||'?')}</span>
      </div>
    </div>`).join('');
}
function frontLogo(nu){
  const m=(DATA.fronts[nu]||'').match(/<img class="logo"[^>]*src="([^"]+)"/)
        || (DATA.fronts[nu]||'').match(/class="logo"[^>]*>\s*src="([^"]+)"/);
  return m?m[1]:'';
}

/* ---------- drawer: 3D flip + deck pager ---------- */
let flipped=false, curNu=null;
function openCard(nu){
  curNu=nu;flipped=false;drawBody();
  document.getElementById('drawer').classList.add('open');
}
function deckList(){
  // current filtered+sorted order defines next/prev navigation
  const L=filtered();
  const i=L.findIndex(s=>s.netuid===curNu);
  return {L,i:i<0?0:i};
}
function showOffset(d){
  const {L,i}=deckList();
  const j=(i+d+L.length)%L.length;
  curNu=L[j].netuid;flipped=false;drawBody();
}
function drawBody(){
  const hasBack=!!DATA.backs[curNu];
  function face(src){
    const style=(src.match(/<style>([\s\S]*?)<\/style>/)||[])[1]||'';
    const body=(src.match(/<body[^>]*>([\s\S]*)<\/body>/)||[])[1]||'';
    return `<style>${style.replace(/body\{[^}]*\}/,'').replace(/\.card\{width:460px/g,'.card{width:min(460px,100%)')}</style>
      <div class="cardwrap">${body}</div>`;
  }
  const front=DATA.fronts[curNu]||'';
  const back=DATA.backs[curNu]||'';
  const {L,i}=deckList();
  const s=SUBS.find(x=>x.netuid===curNu)||{};
  document.getElementById('dbody').innerHTML=
    `<div class="dnav">
       <button class="navbtn" onclick="showOffset(-1)" title="previous">‹ prev</button>
       <span class="dpos">${esc(s.name)} · SN${curNu} <span style="color:var(--muted)">· ${i+1}/${L.length}</span></span>
       <button class="navbtn" onclick="showOffset(1)" title="next">next ›</button>
     </div>`
    +(hasBack?`<div style="text-align:center;margin-bottom:8px"><button class="flipbtn" id="flipper" onclick="toggleFlip()">↻ flip to ${flipped?'front':'history'}</button></div>`:'')
    +`<div class="flipscene"><div class="flipinner" style="transform:${flipped?'rotateY(180deg)':'none'}">
        <div class="face front">${face(front)}</div>
        <div class="face back">${hasBack?face(back):'<p style="color:var(--muted)">No history page.</p>'}</div>
      </div></div>`;
}
function toggleFlip(){
  flipped=!flipped;
  document.querySelector('#dbody .flipinner').style.transform=
    flipped?'rotateY(180deg)':'rotateY(0)';
  document.getElementById('flipper').textContent='↻ flip to '+(flipped?'front':'history');
}
function closeDrawer(){document.getElementById('drawer').classList.remove('open')}
document.addEventListener('keydown',e=>{
  if(!document.getElementById('drawer').classList.contains('open'))return;
  if(e.key==='ArrowRight')showOffset(1);
  else if(e.key==='ArrowLeft')showOffset(-1);
});

/* ---------- graphs (inline SVG) ---------- */
function agg(fn){const m={};SUBS.forEach(s=>m[s.cat]=(m[s.cat]||0)+fn(s));return m}
function treemap(){
  const m=agg(s=>s.mcap), tot=Object.values(m).reduce((a,b)=>a+b,0)||1;
  const items=Object.entries(m).sort((a,b)=>b[1]-a[1]);
  // simple squarify-ish rows
  let x=0,y=0,w=100,h=58,out='',rows=[],i=0;
  // split into two rows by share
  let acc=0, cut=0;
  for(let k=0;k<items.length;k++){acc+=items[k][1];if(acc>=tot*0.42){cut=k;break}}
  cut=cut||1;
  const rowH=[30,26]; let ry=0;
  [[items.slice(0,cut+1),tot*0.42],[items.slice(cut+1),tot*0.58]].forEach((R,ri)=>{
    const rw=R[1]/tot*100*1.55; let rx=0; const hh=rowH[ri]||(ri?26:30);
    R[0].forEach(([c,v])=>{
      const ww=v/R[1]*rw;
      out+=`<rect x="${rx}%" y="${ry}" width="${ww-.25}" height="${hh}" rx="3"
             fill="${CC[c]||'#94a3b8'}" fill-opacity=".78" style="cursor:pointer"
             onclick="pickCat('${c}')" onmousemove="tip(event,'${CL[c]}: ${fmtM(v)}')" onmouseout="hideTip()"/>`;
      if(ww>7)out+=`<text x="${rx+.8}%" y="${ry+hh/2+3}" font-size="${ww>14?7.5:5.5}" fill="#0b1220"
             font-family="var(--mono)" style="pointer-events:none">${(CL[c]||c).split(/[ &/]/)[0].slice(0,9)}</text>`;
      rx+=ww;});
    ry+=hh+2;});
  document.getElementById('treemap').innerHTML=out;
}
function scatter(){
  const W=100,Hh=56,pad=6;
  const pts=SUBS.filter(s=>s.mcap>0);
  const t0=Math.min(...pts.map(s=>new Date(s.reg||'2026-01-01'))),
        t1=Math.max(...pts.map(s=>new Date(s.reg||'2026-01-01')));
  const lmin=Math.log10(Math.min(...pts.map(s=>s.mcap))), lmax=Math.log10(Math.max(...pts.map(s=>s.mcap)));
  const X=s=>pad+(t1-new Date(s.reg||'2026-01-01'))/((t1-t0)||1)*(W-pad*2);
  const Y=s=>Hh-pad-((Math.log10(s.mcap)-lmin)/((lmax-lmin)||1))*(Hh-pad*2);
  const R=s=>2+Math.min(6,Math.sqrt(s.empct)*1.8);
  let out=`<rect width="${W}" height="${Hh}" fill="none"/>`;
  [20,200,2000,20000,74443].forEach(g=>{});
  out+=`<text x="4" y="9" font-size="6.5" fill="var(--muted)" font-family="var(--mono)">older ← age → newer · log $mcap · bubble = emission%</text>`;
  pts.forEach(s=>{
    out+=`<circle cx="${X(s)}" cy="${Y(s)}" r="${R(s)}" fill="${CC[s.cat]||'#94a3b8'}" fill-opacity=".75"
      stroke="${CC[s.cat]}" stroke-width=".4" style="cursor:pointer"
      onclick="openCard(${s.netuid})"
      onmousemove="tip(event,'SN${s.netuid} ${esc(s.name)}\\n${fmtM(s.mcap)} · ${s.empct.toFixed(2)}% em · ${s.reg}')"
      onmouseout="hideTip()"/>`});
  document.getElementById('scatter').innerHTML=out;
}
function emissionBars(){
  const top=SUBS.filter(s=>s.em>0).sort((a,b)=>b.em-a.em).slice(0,14);
  const mx=Math.max(...top.map(s=>s.em))||1;
  document.getElementById('embars').innerHTML=top.map(s=>{
    const w=s.em/mx*62;
    return `<div style="display:flex;align-items:center;gap:6px;margin:3px 0;cursor:pointer" onclick="openCard(${s.netuid})">
      <span style="width:52px;font-family:var(--mono);font-size:9px;color:var(--muted);text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(s.name)}</span>
      <span style="flex:1"><span class="bar" style="width:${w}%;opacity:.85;background:${CC[s.cat]||'#7ef0c9'}"></span></span>
      <span style="width:46px;font-family:var(--mono);font-size:9px"><b>${s.em.toFixed(1)}</b> τ/d</span></div>`}).join('');
}
function reincStrip(){
  const L=SUBS.filter(s=>s.inc>1).sort((a,b)=>b.inc-a.inc).slice(0,10);
  document.getElementById('reinc').innerHTML=L.map(s=>{
    const w=s.inc/9*70;
    return `<div style="display:flex;align-items:center;gap:6px;margin:3px 0;cursor:pointer" onclick="openCard(${s.netuid})">
      <span style="width:76px;font-family:var(--mono);font-size:9px;color:var(--muted);text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(s.name)}</span>
      <span style="flex:1"><span class="bar" style="width:${w}%;background:${CC[s.cat]||'#a78bfa'};opacity:.8"></span></span>
      <span style="font-family:var(--mono);font-size:9px"><b>${s.inc}</b> eras</span></div>`}).join('')
    ||'<p style="color:var(--muted);font-size:11px">No multi-era slots found.</p>';
}
function catBars(){
  const m=agg(s=>s.mcap);
  const items=Object.entries(m).sort((a,b)=>b[1]-a[1]);
  const mx=Math.max(...Object.values(m))||1;
  document.getElementById('catbars').innerHTML=items.map(([c,v])=>
    `<div style="display:flex;align-items:center;gap:6px;margin:3px 0;cursor:pointer" onclick="pickCat('${c}')">
      <span style="width:84px;font-family:var(--mono);font-size:9px;color:var(--muted);text-align:right">${CL[c]||c}</span>
      <span style="flex:1"><span class="bar" style="width:${v/mx*66}%;background:${CC[c]||'#94a3b8'};opacity:.8"></span></span>
      <span style="width:48px;font-family:var(--mono);font-size:9px"><b>${fmtM(v)}</b></span></div>`).join('');
}
function tip(e,t){const el=document.getElementById('tip');el.style.display='block';el.textContent=t;
  el.style.left=e.clientX+12+'px';el.style.top=e.clientY+12+'px'}
function hideTip(){document.getElementById('tip').style.display='none'}

/* ---------- boot ---------- */
document.getElementById('gwrap').innerHTML=`
  <div class="gcard"><div class="gtitle">Market cap by category — click to filter</div>
    <svg viewBox="0 0 100 60" preserveAspectRatio="none" id="treemap"></svg></div>
  <div class="gcard"><div class="gtitle">Age vs market cap</div>
    <svg viewBox="0 0 100 56" preserveAspectRatio="none" id="scatter"></svg>
    <div class="legend">${[...new Set(SUBS.map(s=>s.cat))].filter(c=>SUBS.filter(s=>s.cat===c&&s.mcap>0).length>1)
      .map(c=>`<span class="lg" onclick="pickCat('${c}')"><span class="dot" style="background:${CC[c]}"></span>${CL[c]||c}</span>`).join('')}</div></div>
  <div class="gcard"><div class="gtitle">Emission leaders (τ / day)</div><div id="embars"></div></div>
  <div class="gcard"><div class="gtitle">Total mcap by category</div><div id="catbars"></div></div>
  <div class="gcard" style="grid-column:1/-1"><div class="gtitle">Most reincarnated slots</div><div id="reinc"></div></div>`;
buildSidebar(); render(); treemap(); scatter(); emissionBars(); catBars(); reincStrip();
</script>
</body></html>
"""

blob=json.dumps(blob, ensure_ascii=False)

html_out = TEMPLATE.replace('__BLOB__', blob)
open('/Users/agent/bittensor-subnets/site/atlas.html','w').write(html_out)
import os
print(f'atlas.html written: {os.path.getsize("/Users/agent/bittensor-subnets/site/atlas.html")/1024:.0f} KB')
