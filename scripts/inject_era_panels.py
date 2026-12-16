#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Inject era-description blocks into the thin multi-event back faces (v2 generator output).

For each netuid in era_descriptions.ERAS: insert a NOTABLE ERAS glass panel before the
.meta strip of that card's back. Idempotent: skips cards already carrying the block.
"""
import re, sys
sys.path.insert(0,'/Users/agent/bittensor-subnets/scripts')
from era_descriptions import ERAS

ROOT='/Users/agent/bittensor-subnets'
PANEL_HDR='  <div class="sec">\n    <h2>What the earlier eras did</h2>'

injected=0; skipped=[]
for nu, eras in ERAS.items():
    if not eras: continue
    f=f'{ROOT}/site/cards/back/card-{nu}-back.html'
    try:
        s=open(f).read()
    except FileNotFoundError:
        skipped.append((nu,'no card')); continue
    if 'What the earlier eras did' in s:
        skipped.append((nu,'already')); continue
    rows='\n'.join(f'      <div class="what"><b>{e["name"]}</b> — {e["era"]}</div>' for e in eras)
    panel=PANEL_HDR+'\n'+rows+'\n  </div>\n'
    if '  <div class="meta">' in s:
        s=s.replace('  <div class="meta">', panel+'  <div class="meta">',1)
    else:
        s=s.replace('</div></body></html>', panel+'</div></body></html>')
    open(f,'w').write(s); injected+=1
print(f'injected era panels: {injected}; skipped: {skipped}')
