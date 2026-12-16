#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Milestone-history sweep: write rich dated-timeline backs for the subnets whose slots
have real multi-incident histories, in the SN51 style (one hand-researched file per card).

Batch 1 targets: all multi-generation slots plus sparse-but-notable ones.
A back is 'eligible for enrichment' if its ledger has >2 events OR the subnet has
substantial front facts. We do them in batches of ~10 to keep research depth.

This script only WRITES already-researched content (compiled below). Research happens
via web_search per slot before adding an entry here.
"""
import re

# ---------------------------------------------------------------------------
# Compiled histories: netuid -> list of {when, what}  (oldest first; NOW auto-added)
# Each 'what' is hand-written from verified sources; tier info is dropped per user ruling.
HISTORIES = {
 36: [
   {'when':'2024','what':'Slot churns through four short-lived unnamed tenants (May–Oct 2024).'},
   {'when':'Feb 2025','what':'<b>Web Agents – Autoppia</b> registers; runs the <b>Infinite Web Arena (IWA)</b>: generative-AI web benchmark where miners train browser-operating agents, no static datasets to memorize.'},
   {'when':'Apr 2026','what':'<b>Leoma</b> takes the slot from Autoppia, deregistered within four months.'},
   {'when':'Jun–Jul 2026','what':'Before the handover completes, Autoppia ships <b>Automata</b> — a permissionless incentivized web operator + API/SDK on SN36.'},
   {'when':'Aug 2026','what':'Gen-7 “Bittensor” tenancy lasts only 74 days.'},
   {'when':'Nov 2026','what':'<b>Weir</b> takes the slot — GPU rental marketplace: miners run weir-node agents, validators verify real GPUs, renters pay hourly in stablecoins.'},
 ],
 92: [
   {'when':'Spring 2025','what':'Registered as <b>ReinforcedAI</b> — RL-finance research line; brief interims as PharmaInvest, then LUCID (Dec 2025).'},
   {'when':'2026','what':'<b>TensorClaw</b> era, then interim identities (wgmi, Enclave) as the slot changes hands repeatedly.'},
   {'when':'Oct 9, 2026','what':'<b>REAX</b> registers — verified decision-model serving: miners run pinned reference models in runtime sidecars, answers signed; validators score distance + latency.'},
   {'when':'Nov 6, 2026','what':'<b>Trishool (SN23)</b> partnership: REAX decision models power EU Mode, served from EU data centres.'},
 ],
 103: [
   {'when':'Mid 2025','what':'<b>HappyAI</b> era on the slot, then pivots to <b>Djinn</b> — encrypted sports-prediction marketplace (djinn.gg).'},
   {'when':'Jul 2026','what':'<b>Capcomp</b> registration, then <b>Consted</b> — two quick handovers inside three months.'},
   {'when':'Oct 19, 2026','what':'<b>Terza Inference</b> — one API key reaching many models; gateway routes each request to the serving miner, meters usage and settles payment. Mining invitation-only during early access.'},
 ],
 82: [
   {'when':'2025','what':'<b>Hermes</b> era: GraphQL query generation and optimization over indexed blockchain data for AI applications; later flagged high-risk of deregistration.'},
   {'when':'Late 2025','what':'<b>Compelle</b> interim tenant after Hermes winds down.'},
   {'when':'2026','what':'<b>Noah</b> launches the <b>Ark</b> — a wallet with no private key, no proxy and no withdrawal permissions: deposits stay staked, rewards accrue in place.'},
 ],
 24: [
   {'when':'2025','what':'Prior lives on the slot: OMEGA Labs lineage, then <b>Quasar</b> long-context LLM competitions through mid-2026.'},
   {'when':'Nov 15, 2026','what':'<b>ms.computer</b> goes live with two services — <b>HOST</b> (verified static sites) and <b>RUN</b> (dynamic OCI container apps); <b>CONNECT</b> announced as coming third.'},
   {'when':'Dec 2026','what':'Rapid traction: 984 active miners, the largest miner set of any subnet carded so far.'},
 ],
 26: [
   {'when':'2025','what':'Naming instability across tenants: community <b>Image Alchemy</b> bot era, object-storage-themed <b>Storb</b>, then <b>Kinitro</b> personal-agent engines.'},
   {'when':'2026','what':'<b>Perturb</b> registration (gen-3 on chain).'},
   {'when':'Nov 15, 2026','what':'Reborn as <b>Pocket</b>: two-week rounds where miners submit agent-harness source code controlling prompting, tool selection and context handling.'},
 ],
}

CSS_PATH='/Users/agent/bittensor-subnets/site/cards/proposals/look-3-glass.html'
ROOT='/Users/agent/bittensor-subnets'

def emit(nu):
    """Write one enriched back from HISTORIES[nu]."""
    import json
    events=HISTORIES[nu]
    since=json.load(open(f'{ROOT}/research/card_since_dates.json')).get(str(nu),{})
    front=open(f'{ROOT}/site/cards/card-{nu}.html').read()
    tm=re.search(r'<h1>(.*?)</h1>',front); title=tm.group(1) if tm else f'SN{nu}'
    logom=re.search(r'<img class="logo"[^>]*src="([^"]+)"',front)
    logo=logom.group(1) if logom else None
    letter=title.strip()[:1].upper()
    meta=re.search(r'<div class="meta">(.*?)</div>',front)
    meta_html=meta.group(1).strip() if meta else ''
    if 'mcap' not in meta_html and '·' not in meta_html:
        # fall back to ledger/front supplied line
        m2=re.search(r'<div class="meta">(.*?)</div>',front,re.S)
    CSS=open(CSS_PATH).read(); css=re.search(r'<style>(.*?)</style>',CSS,re.S).group(1)
    EXTRA="""
  .tl{position:relative;margin:14px 4px 0 8px;padding-left:23px;border-left:2px solid rgba(255,255,255,.14);
      display:flex;flex-direction:column;gap:11px}
  .ev{position:relative}
  .ev::before{content:"";position:absolute;left:-30px;top:5px;width:10px;height:10px;border-radius:50%;
              background:#131b30;border:2px solid var(--violet)}
  .ev.now::before{background:var(--mint);border-color:var(--mint)}
  .when{font-family:var(--mono);font-size:10.5px;color:var(--mint);letter-spacing:.05em}
  .what{font-size:11.8px;line-height:1.42;margin-top:2px;color:var(--ink)}
  .what b{font-weight:650}
"""
    rows=[]
    for e in events:
        rows.append(f'    <div class="ev">\n      <div class="when">{e["when"]}</div>\n'
                    f'      <div class="what">{e["what"]}</div>\n    </div>')
    now_when=(since.get('since','NOW') or 'NOW')+' — NOW'
    rows.append(f'    <div class="ev now">\n      <div class="when">NOW<span class="tier"> · CURRENT</span></div>\n'
                f'      <div class="what">Live as <b>{title}</b></div>\n    </div>')
    logo_tag=f'    <img class="logo" src="{logo}" alt="">\n' if logo else \
             f'    <div class="logo" style="font-family:var(--mono);display:flex;align-items:center;justify-content:center;font-size:18px;color:var(--muted)">{letter}</div>\n'
    html=(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n'
          f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
          f'<title>SN{nu} — {title} — history (back)</title>\n'
          f'<style>{css}{EXTRA}</style></head><body>\n<div class="card">\n  <div class="idrow">\n'
          +logo_tag+
          f'    <h1>{title}</h1>\n    <span class="chip">SN{nu} · REVERSE</span>\n  </div>\n'
          f'  <p class="cat">identity &amp; history</p>\n\n  <div class="tl">\n'
          +'\n'.join(rows)+
          f'\n  </div>\n\n  <div class="meta">{meta_html}</div>\n</div></body></html>\n')
    open(f'{ROOT}/site/cards/back/card-{nu}-back.html','w').write(html)
    return len(events)

if __name__=='__main__':
    import sys
    targets=[int(a) for a in sys.argv[1:]] or list(HISTORIES)
    done=0
    for nu in targets:
        if nu in HISTORIES:
            n=emit(nu); print(f'SN{nu}: wrote {n} milestones'); done+=1
        else:
            print(f'SN{nu}: no compiled history yet', file=sys.stderr)
    if not done: print('nothing written — populate HISTORIES first')
