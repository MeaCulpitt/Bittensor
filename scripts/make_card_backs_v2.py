#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Regenerate card BACK faces from the merged identity ledger.

Front-matter kept identical to before (glass style, REVERSE chip).
Timeline nodes now come from research/identity_ledger.json:
  CHAIN    = bittensor.ai generation boundary (exact dates + blocks)
  WAYBACK  = rename observed between archive crawls (window 'from -> to')
Plus a CURRENT node anchored at the card's own since-date.
"""
import glob, re, json, html as H

ROOT='/Users/agent/bittensor-subnets'
LEDGER=json.load(open(f'{ROOT}/research/identity_ledger.json'))
SINCE=json.load(open(f'{ROOT}/research/card_since_dates.json'))

GLASS=open(f'{ROOT}/site/cards/proposals/look-3-glass.html').read()
CSS=re.search(r'<style>(.*?)</style>', GLASS, re.S).group(1)
BACK_CSS=CSS + """
  .tl{position:relative;margin:12px 4px 0 8px;padding-left:22px;border-left:2px solid rgba(255,255,255,.14);
      display:flex;flex-direction:column;gap:6px}
  .ev{position:relative}
  .ev::before{content:"";position:absolute;left:-29px;top:4px;width:9px;height:9px;border-radius:50%;
              background:#131b30;border:2px solid var(--violet)}
  .ev.now::before{background:var(--mint);border-color:var(--mint)}
  .when{font-family:var(--mono);font-size:10px;color:var(--mint);letter-spacing:.04em}
  .what{font-size:11.5px;line-height:1.35;margin-top:1px;color:var(--ink)}
  .rowline{display:flex;gap:7px;align-items:baseline;flex-wrap:wrap}
  .tier{font-family:var(--mono);font-size:8.5px;color:var(--muted);border:1px solid var(--glass-line);
        border-radius:4px;padding:0 5px;margin-left:6px;vertical-align:1px}
"""
TIER={'CHAIN':'CHAIN','WAYBACK':'WAYBACK'}

def build(nu):
    nu_s=str(nu)
    front=open(f'{ROOT}/site/cards/card-{nu}.html').read()
    tm=re.search(r'<h1>(.*?)</h1>', front)
    title=tm.group(1) if tm else f'SN{nu}'
    logom=re.search(r'<img class="logo"[^>]*src="([^"]+)"', front)
    logo=logom.group(1) if logom else None
    letter=title.strip()[:1].upper() or '·'
    meta=re.search(r'<div class="meta">(.*?)</div>', front)
    meta_html=meta.group(1) if meta else ''
    st=SINCE.get(nu_s) or SINCE.get(nu) or {}
    since=st.get('since','')

    evs=LEDGER.get(nu_s,{}).get('events',[])
    # chronological ordering where possible: sort by (start/end/when presence) — keep CHAIN gens ordered by gen
    chain=[e for e in evs if e['tier']=='CHAIN']
    wayb=[e for e in evs if e['tier']=='WAYBACK']

    parts=['<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           f'<title>SN{nu} — {title} — history (back)</title>',
           f'<style>{BACK_CSS}</style></head><body>',
           '<div class="card">','  <div class="idrow">']
    parts.append(f'    <img class="logo" src="{logo}" alt="">' if logo else
                 f'    <div class="logo" style="font-family:var(--mono);display:flex;align-items:center;justify-content:center;font-size:18px;color:var(--muted)">{letter}</div>')
    parts.append(f'    <h1>{title}</h1>')
    parts.append(f'    <span class="chip">SN{nu} · REVERSE</span>')
    parts.append('  </div>')
    parts.append('  <p class="cat">identity &amp; ownership history · block- and archive-verified Dec 2026</p>')
    parts.append('  <div class="tl">')

    def node(cls, when, tier, what):
        return (f'    <div class="ev {cls}">\n'
                f'      <div class="rowline"><span class="when">{H.escape(str(when))}</span><span class="tier">{tier}</span></div>\n'
                f'      <div class="what">{what}</div>\n'
                f'    </div>')

    for e in sorted(chain, key=lambda x:x.get('gen',0)):
        # compact single-line: "Name  · dates · blk" (DEREGISTERED folded into tier pill)
        nm=H.escape(e['name'])
        rng=f"{e['start']} – {e['end']}"
        blk=f" · blk {e['start_block']}–{e.get('end_block') or '…'}" if e.get('start_block') else ''
        status=' DEREG' if e.get('status')=='Deregistered' else ''
        parts.append(node('', rng, 'CHAIN'+status, f"<b>{nm}</b> held the slot{blk}"))
    for w in wayb:
        # single-line rename
        when=w['when']
        frm=w.get('from') or '(first observed)'
        parts.append(f'    <div class="ev">'
                     f'<div class="rowline"><span class="when">{H.escape(when)}</span><span class="tier">WAYBACK</span>'
                     f'<span class="what" style="margin-top:0"><b>{H.escape(frm)}</b> → <b>{H.escape(w["to"])}</b></span></div>'
                     f'</div>')
    if not evs:
        parts.append(node('', since or '—', 'NO PRIOR CHANGES ON RECORD',
                          'Same identity registered on chain since slot registration'))
    now_when=f"{since} — NOW" if since else 'NOW'
    bridge=''
    n_ev=len([e for e in evs if e['kind']=='slot-generation' and e.get('status')=='Deregistered'])
    if n_ev:
        bridge=' <span class="dim">(current incarnation)</span>'
    elif wayb:
        bridge=' <span class="dim">(renamed in place)</span>'
    parts.append(node('now', now_when, 'CURRENT', f'Live as <b>{H.escape(title)}</b>{bridge}'))
    parts.append('  </div>')
    parts.append('')
    parts.append(f'  <div class="meta">{meta_html.strip()}</div>')
    parts.append('</div></body></html>')
    return '\n'.join(parts)+'\n'

import os
os.makedirs(f'{ROOT}/site/cards/back', exist_ok=True)
n=0
for f in sorted(glob.glob(f'{ROOT}/site/cards/card-*.html'),
                key=lambda p:int(re.search(r'card-(\d+)',p).group(1))):
    nu=int(re.search(r'card-(\d+)',f).group(1))
    open(f'{ROOT}/site/cards/back/card-{nu}-back.html','w').write(build(nu))
    n+=1
print(f'{n} back faces regenerated from identity_ledger.json')
