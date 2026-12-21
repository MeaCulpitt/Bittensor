#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Emit site/deck.html — standalone flash-card deck: ONE card, 3D flip, prev/next.
No atlas chrome. Keyboard arrows + buttons + click-the-card-to-flip.
Reuses /tmp/atlas_blob.json (fronts + backs + order data)."""
import json

blob=json.load(open('/tmp/atlas_blob.json'))

TEMPLATE=r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Subnet Deck</title>
<style>
:root{--bg:#0d1220;--glass:rgba(255,255,255,.07);--line:rgba(255,255,255,.14);
  --ink:#eef2fb;--muted:#96a0b5;--mint:#7ef0c9;--violet:#a78bfa;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
  font-family:var(--sans);color:var(--ink);padding:14px 12px;
  background:radial-gradient(60% 40% at 85% -10%, rgba(167,139,250,.25) 0%, transparent 55%),
             radial-gradient(50% 35% at 0% 100%, rgba(126,240,201,.15) 0%, transparent 50%),
             var(--bg)}
/* three-column deck: arrows pinned far left/right of the card */
.deck{display:grid;grid-template-columns:auto auto auto;align-items:center;gap:18px}
.navbtn{font-family:var(--mono);font-size:26px;line-height:1;color:var(--muted);
        background:none;border:none;cursor:pointer;padding:10px 8px;
        transition:color .12s ease, transform .12s ease;user-select:none}
.navbtn:hover{color:var(--mint);transform:scale(1.15)}
.navbtn:active{transform:scale(.95)}
.dpos{font-family:var(--mono);font-size:11px;color:var(--muted);text-align:center;height:16px;margin-top:-6px}
.dpos b{color:var(--ink)}
.scene{perspective:1800px;width:min(460px,94vw)}
.inner{position:relative;width:100%;transition:transform .6s cubic-bezier(.35,.1,.2,1);transform-style:preserve-3d}
.face{backface-visibility:hidden;-webkit-backface-visibility:hidden;width:100%}
.face.back{position:absolute;top:0;left:0;transform:rotateY(180deg)}
.cardwrap{width:100%;display:flex;justify-content:center}
.flipbtn{display:block;margin:10px auto 0;font-family:var(--mono);font-size:11px;color:var(--mint);
         background:rgba(126,240,201,.08);border:1px solid rgba(126,240,201,.3);
         border-radius:999px;padding:5px 14px;cursor:pointer}
.searchrow{margin-top:4px;display:flex;justify-content:center}
#jump{width:min(300px,58vw);background:var(--glass);border:1px solid var(--line);color:var(--ink);
      border-radius:10px;padding:7px 12px;font-size:12.5px;outline:none;font-family:var(--mono);
      text-align:center}
.ordbtn{font-family:var(--mono);font-size:12.5px;letter-spacing:.04em;color:var(--muted);
        background:var(--glass);border:1px solid var(--line);border-radius:10px;padding:7px 13px;
        cursor:pointer;height:auto}
.ordbtn.on{color:var(--mint);border-color:rgba(126,240,201,.45);background:rgba(126,240,201,.08)}
#jump::placeholder{color:var(--muted);opacity:.7}
#jump:focus{border-color:var(--mint)}
@media(max-height:800px){.face .card{height:auto;min-height:740px}}
.mobile-nav{display:none}
.navrow{display:flex;gap:26vw;justify-content:center;align-items:center;margin-top:10px}
@media(max-width:560px){
  .deck{display:block}
  .desktop-nav{display:none}
  body{padding:10px 6px}
  .scene{margin:0 auto}
  .cardwrap{margin:0 auto;justify-content:center}
  .inner{width:100%}
  /* arrows overlay card edges, vertically centered */
  .navrow{position:absolute;left:-6px;right:-6px;top:50%;transform:translateY(-50%);
          display:flex;justify-content:space-between;pointer-events:none;z-index:7}
  .navrow .mobile-nav{pointer-events:auto;display:inline-block;width:46px;height:46px;
                      font-size:30px;line-height:46px;padding:0;text-align:center;
                      color:var(--ink);background:rgba(13,18,32,.72);border:1px solid var(--line);
                      border-radius:50%;backdrop-filter:blur(6px)}
  .navrow .dpos{display:none}
  .face{position:relative}
  .face .card{height:auto;min-height:640px;padding:22px 18px 16px}
  .face .card h1{font-size:22px}
  .face .card .chip{font-size:17px;padding:5px 10px}
  .face .card .what{font-size:11px}
  .face .card .lead{font-size:12px}
}
</style></head><body>

<div class="deck">
  <button class="navbtn desktop-nav" onclick="show(-1)" title="previous (←)">‹</button>
  <div>
    <div style="margin-bottom:12px;display:flex;gap:8px;align-items:center">
      <input id="jump" placeholder="Jump to name or SN#…"
             onkeydown="if(event.key==='Enter'||event.keyCode===13||event.which===13){doJump();return false}"
             onchange="doJump()" style="flex:1">
      <button class="ordbtn on" id="ord-rm" onclick="setOrder('rm')" title="random order">RM</button><button class="ordbtn" id="ord-sn" onclick="setOrder('sn')" title="subnet number">SN</button><button class="ordbtn" id="ord-mc" onclick="setOrder('mc')" title="market cap">MC</button>
    </div>
    <div class="scene" style="position:relative">
      <div class="inner" id="inner"></div>
      <div class="navrow">
        <button class="navbtn mobile-nav" onclick="show(-1)" aria-label="previous">‹</button>
        <div class="dpos" id="pos" style="margin:0"></div>
        <button class="navbtn mobile-nav" onclick="show(1)" aria-label="next">›</button>
      </div>
    </div>
  </div>
  <button class="navbtn desktop-nav" onclick="show(1)" title="next (→)">›</button>
</div>

<script>
const DATA=__BLOB__;
let ORDER=__ORDER__;
let idx=0, flipped=false;

let mode='rm';
const ORDER0=[...ORDER];   // mcap-ordered master
function buildOrder(m){
  const ids=[...ORDER0];
  if(m==='sn') return ids.sort((a,b)=>a-b);
  for(let i=ids.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[ids[i],ids[j]]=[ids[j],ids[i]]}
  return ids;  // rm default
}
ORDER=buildOrder('rm');   // boot: random order

function setOrder(m){
  if(m===mode) return;
  const keep=ORDER[idx];
  mode=m; ORDER=buildOrder(m);
  idx=Math.max(0,ORDER.indexOf(keep));
  ['rm','sn','mc'].forEach(x=>document.getElementById('ord-'+x).classList.toggle('on',x===m));
  render(); settleHeight(); setTimeout(settleHeight,350);
}
function cur(){return ORDER[idx]}
function render(){
  const nu=cur();
  const s=DATA.subs.find(x=>x.netuid===nu)||{};
  document.getElementById('pos').innerHTML=`<b>${s.name}</b> · SN${nu} &nbsp;·&nbsp; ${idx+1} / ${ORDER.length}`;
  const front=DATA.fronts[nu]||'', back=DATA.backs[nu]||'';
  function face(src){
    const style=(src.match(/<style>([\s\S]*?)<\/style>/)||[])[1]||'';
    const body=(src.match(/<body[^>]*>([\s\S]*)<\/body>/)||[])[1]||'';
    return `<style>${style.replace(/body\{[^}]*\}/,'').replace(/\.card\{width:460px/g,'.card{width:min(460px,94vw)')}</style>`
         + `<div class="cardwrap" onclick="flip()">${body}</div>`;
  }
  inner_set(face(front), back?face(back):'<p style="color:var(--muted)">No history page for this card.</p>');
  // explicit reset of the flip transform on every card render (jump/prev/next)
  document.getElementById('inner').style.transform=flipped?'rotateY(180deg)':'rotateY(0deg)';
}
function settleHeight(){
  requestAnimationFrame(()=>{
    const fc=document.querySelector('.face.front .card'),
          bc=document.querySelector('.face.back .card');
    const h=Math.max(fc?.getBoundingClientRect().height||660, bc?.getBoundingClientRect().height||660);
    document.getElementById('inner').style.height=h+'px';
  });
}
function inner_set(f,b){
  const inner=document.getElementById('inner');
  // remove old inline <style> scoping from previous card to avoid drift
  inner.innerHTML=`<div class="face front">${f}</div><div class="face back">${b}</div>`;
  settleHeight(); setTimeout(settleHeight, 350);  // after webfonts/images load
}
function flip(){
  flipped=!flipped;
  document.getElementById('inner').style.transform=
    flipped?'rotateY(180deg)':'rotateY(0deg)';
}
function hasBack(){return !!DATA.backs[cur()]}
function show(d){idx=(idx+d+ORDER.length)%ORDER.length;render()}
function jumpTo(i){idx=(i+ORDER.length)%ORDER.length;render()}
function doJump(){
  const q=document.getElementById('jump').value.trim().toLowerCase();
  if(!q)return;
  let i=-1;
  // exact SN number ("14", "sn14")
  const num=q.replace(/^sn/,'');
  if(/^\d+$/.test(num)) i=ORDER.findIndex(n=>String(n)===num);
  // partial name match — map to the card's position in the (shuffled) display order
  if(i<0){
    const sub=DATA.subs.find(s=>ORDER.includes(s.netuid)&&s.name.toLowerCase().includes(q));
    if(sub) i=ORDER.indexOf(sub.netuid);
  }
  if(i>=0){jumpTo(i);settleHeight();setTimeout(settleHeight,350)}
}
let wheelLock=0;
document.addEventListener('wheel',e=>{
  const now=Date.now();
  if(now-wheelLock<650) return;
  if(Math.abs(e.deltaY)<24 && Math.abs(e.deltaX)<24) return;
  wheelLock=now;
  show(e.deltaY>0||e.deltaX>0?1:-1);
},{passive:true});
let touchX=null,touchY=null,touchedCard=false;
document.addEventListener('touchstart',e=>{touchedCard=!!e.target.closest('.cardwrap');touchX=e.touches[0].clientX;touchY=e.touches[0].clientY},{passive:true});
document.addEventListener('touchend',e=>{
  if(!touchedCard||touchX===null) return;
  const dx=e.changedTouches[0].clientX-touchX, dy=e.changedTouches[0].clientY-touchY;
  if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.4){show(dx<0?1:-1)}
  touchedCard=false;touchX=touchY=null;
},{passive:true});
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT'){
    if(e.key==='Enter'||e.keyCode===13){doJump();e.preventDefault()}
    return;
  }
  if(e.key==='Enter'){doJump();return}   // global Enter jumps using whatever's typed
  if(e.key==='ArrowRight')show(1);
  else if(e.key==='ArrowLeft')show(-1);
});
/* boot: default order = mcap rank from DATA.subs */
render();
</script></body></html>
"""

order=[s['netuid'] for s in blob['subs']]   # mcap-ordered master; JS shuffles for 'rm' mode
out=TEMPLATE.replace('__BLOB__', json.dumps(blob, ensure_ascii=False)) \
            .replace('__ORDER__', json.dumps(order))
open('/Users/agent/bittensor-subnets/site/deck.html','w').write(out)
import os
print(f'deck.html written: {os.path.getsize("/Users/agent/bittensor-subnets/site/deck.html")/1024:.0f} KB')
