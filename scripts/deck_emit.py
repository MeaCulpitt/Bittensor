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
body{margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;
  font-family:var(--sans);color:var(--ink);gap:14px;padding:24px 12px;
  background:radial-gradient(60% 40% at 85% -10%, rgba(167,139,250,.25) 0%, transparent 55%),
             radial-gradient(50% 35% at 0% 100%, rgba(126,240,201,.15) 0%, transparent 50%),
             var(--bg)}
.top{display:flex;align-items:center;gap:14px}
.navbtn{font-family:var(--mono);font-size:12px;color:var(--ink);background:var(--glass);
        border:1px solid var(--line);border-radius:10px;padding:7px 16px;cursor:pointer}
.navbtn:hover{border-color:var(--mint);color:var(--mint)}
.dpos{font-family:var(--mono);font-size:12px;color:var(--muted);min-width:210px;text-align:center}
.dpos b{color:var(--ink)}
.scene{perspective:1800px;width:min(460px,94vw)}
.inner{position:relative;width:100%;transition:transform .6s cubic-bezier(.35,.1,.2,1);transform-style:preserve-3d}
.face{backface-visibility:hidden;-webkit-backface-visibility:hidden;width:100%}
.face.back{position:absolute;top:0;left:0;transform:rotateY(180deg)}
.cardwrap{width:100%;display:flex;justify-content:center}
.hint{font-family:var(--mono);font-size:10px;color:var(--muted);text-align:center;line-height:1.9}
.hint b{color:var(--ink)}
.flipbtn{font-family:var(--mono);font-size:11px;color:var(--mint);background:rgba(126,240,201,.08);
         border:1px solid rgba(126,240,201,.3);border-radius:999px;padding:5px 14px;cursor:pointer}
.searchrow{display:flex;gap:8px;margin-top:4px}
#jump{width:220px;background:var(--glass);border:1px solid var(--line);color:var(--ink);
      border-radius:10px;padding:7px 11px;font-size:12px;outline:none;font-family:var(--sans)}
#jump:focus{border-color:var(--mint)}
@media(max-height:800px){.face .card{height:auto;min-height:600px}}
</style></head><body>

<div class="top">
  <button class="navbtn" onclick="show(-1)">‹ prev</button>
  <span class="dpos" id="pos"></span>
  <button class="navbtn" onclick="show(1)">next ›</button>
</div>
<div class="searchrow">
  <input id="jump" placeholder="Jump to name or SN#…" onkeydown="if(event.key==='Enter')doJump()">
  <button class="navbtn" onclick="doJump()">go</button>
</div>
<div class="scene"><div class="inner" id="inner"></div></div>
<button class="flipbtn" onclick="flip()" style="margin-top:-2px">↻ flip card</button>
<div class="hint">click card to flip · <b>←</b> prev · <b>→</b> next · jump by subnet number (2) or partial name (targ)</div>

<script>
const DATA=__BLOB__;
const ORDER=__ORDER__;
let idx=0, flipped=false;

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
function show(d){idx=(idx+d+ORDER.length)%ORDER.length;flipped=false;render()}
function doJump(){
  const q=document.getElementById('jump').value.trim().toLowerCase();
  if(!q)return;
  let i=-1;
  // exact SN number ("14", "sn14")
  const num=q.replace(/^sn/,'');
  if(/^\d+$/.test(num)) i=ORDER.findIndex(n=>String(n)===num);
  // partial name match
  if(i<0) i=DATA.subs.findIndex(s=>ORDER.includes(s.netuid)&&s.name.toLowerCase().includes(q));
  if(i>=0){idx=i;flipped=false;render();settleHeight();setTimeout(settleHeight,350)}
}
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT')return;
  if(e.key==='ArrowRight')show(1);
  else if(e.key==='ArrowLeft')show(-1);
});
/* boot: default order = mcap rank from DATA.subs */
render();
</script></body></html>
"""

order=[s['netuid'] for s in blob['subs']]
out=TEMPLATE.replace('__BLOB__', json.dumps(blob, ensure_ascii=False)) \
            .replace('__ORDER__', json.dumps(order))
open('/Users/agent/bittensor-subnets/site/deck.html','w').write(out)
import os
print(f'deck.html written: {os.path.getsize("/Users/agent/bittensor-subnets/site/deck.html")/1024:.0f} KB')
