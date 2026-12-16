#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Generate card BACK faces: identity-history timeline per subnet.

Back of card = same 460x660 glass style, showing:
- slot registration on chain (if different from current incarnation start)
- prior incarnations / previous business names with dates where evidence exists
- ownership changes noted in research
- current incarnation launch + status

Evidence tiers are labeled per entry: [chain] registered_at, [registry] name change recorded,
[research] verified secondary source, [observed] TMC logo change (undated).
Cards with no history beyond "registered then live" get a compact two-node timeline.
"""
import glob, re, json, html as H

ROOT='/Users/agent/bittensor-subnets'
since=json.load(open(f'{ROOT}/research/card_since_dates.json'))

# ---- identity-history ledger (hand-verified from profiles; TMC registry deltas) ----
# format: nu -> [ {'when': '...', 'event': '...', 'tier': 'registry|research|chain'} ]
HIST = {
 2:[{'when':'Apr 2024','event':'Slot registered as <b>Omron</b> — Inference Labs’ proof-of-inference subnet','tier':'research'},
    {'when':'2026','event':'Ownership passes to <b>DaniLabs</b>; rebrand to DANI inference API','tier':'registry'}],
 3:[{'when':'—','event':'Prior incarnation: <b>Templar</b>','tier':'registry'}],
 5:[{'when':'—','event':'Prior incarnation: <b>Open Kaito</b>','tier':'registry'}],
 6:[{'when':'Jun 2024','event':'Slot registered as <b>Infinite Games</b> (Yuma AI accelerator)','tier':'chain'},
    {'when':'Late 2025','event':'Same team (Marc Graczyk, Bruno Camargo) relaunches as <b>Numinous</b> — forecasting arena','tier':'research'}],
 7:[{'when':'—','event':'Prior incarnation: <b>Subvortex</b>','tier':'registry'}],
 8:[{'when':'—','event':'Prior incarnation: <b>Proprietary Trading Network</b>','tier':'registry'}],
 9:[{'when':'—','event':'Prior incarnation: <b>Pretraining</b> → iota (Macrocosmos)','tier':'registry'}],
 10:[{'when':'—','event':'Prior incarnation: <b>Sturdy</b> (SN10 Swap liquidity design survives)','tier':'registry'},
     {'when':'2026','event':'Rebranded <b>Pareton</b>; repo moves to Pareton-ai org','tier':'registry'}],
 11:[{'when':'—','event':'Prior incarnation: <b>Dippy Roleplay</b> (same Dippy team)','tier':'registry'}],
 14:[{'when':'—','event':'Prior incarnation: <b>VectorStore</b> → taohash lineage → <b>Cacheon</b>','tier':'registry'}],
 15:[{'when':'Jan 2026','event':'Current incarnation (<b>ORO</b>) registered on chain; prior slot name not established','tier':'chain'}],
 16:[{'when':'—','event':'Slot previously <b>BitAds</b>; now unnamed','tier':'registry'}],
 17:[{'when':'—','event':'Prior incarnation: <b>Three Gen</b> → <b>404—GEN</b>','tier':'registry'}],
 18:[{'when':'—','event':'Prior incarnation: <b>Cortex.t</b> → <b>Zeus</b>','tier':'registry'}],
 19:[{'when':'—','event':'Prior incarnation: <b>Nineteen</b> → <b>blockmachine</b>','tier':'registry'}],
 20:[{'when':'—','event':'Prior incarnation: <b>BitAgent – Rizzo</b> → <b>Witness</b>','tier':'registry'}],
 21:[{'when':'—','event':'Prior incarnation: <b>Omega Any-to-any</b> → <b>AdTAO</b>','tier':'registry'}],
 23:[{'when':'—','event':'Prior incarnation: <b>SocialTensor</b> → <b>Trishool</b>','tier':'registry'}],
 24:[{'when':'—','event':'Prior incarnation: <b>Omega</b> → <b>ms.computer</b>','tier':'registry'}],
 25:[{'when':'—','event':'Slot previously hosted <b>Protein Folding</b>; relaunched as <b>UR</b>','tier':'registry'}],
 26:[{'when':'Nov 2026','event':'Current incarnation (<b>Pocket</b>) registered on chain','tier':'chain'}],
 27:[{'when':'—','event':'Prior incarnation: <b>NI Compute</b> → <b>Komms</b>','tier':'registry'}],
 28:[{'when':'—','event':'Prior incarnation: <b>LOL</b> → <b>SayGM</b>','tier':'registry'}],
 29:[{'when':'—','event':'Prior incarnation: <b>Coldint</b> → hoτfloaτ (now dormant)','tier':'registry'}],
 30:[{'when':'—','event':'Prior incarnation: <b>Bettensor</b> → <b>Endure Network</b>','tier':'registry'}],
 31:[{'when':'—','event':'Prior incarnation: <b>NAS Chain</b> → <b>rec4ll</b>','tier':'registry'}],
 32:[{'when':'—','event':'Name normalization: It’s AI → <b>ItsAI</b> (same project)','tier':'registry'}],
 33:[{'when':'—','event':'Slot previously <b>ReadyAI</b>; now unnamed','tier':'registry'}],
 34:[{'when':'—','event':'Prior incarnation: <b>BitMind</b> (deepfake detection) → <b>Yugos</b>','tier':'registry'}],
 35:[{'when':'—','event':'Prior incarnation: <b>LogicNet</b> → <b>TTedu</b> (Telureo)','tier':'registry'}],
 36:[{'when':'—','event':'Prior incarnation: <b>Web Agents – Autoppia</b> → <b>Weir</b> compute','tier':'registry'}],
 37:[{'when':'—','event':'Prior incarnation: <b>Finetuning</b> slot → <b>Aurelius</b>','tier':'registry'}],
 38:[{'when':'Feb 2026','event':'Prior TMC logo era: <b>Colosseum</b> branding observed','tier':'observed'},
     {'when':'Jul 2026','event':'<b>ChronoLLM</b> (CrunchDAO) takes the slot; “Distributed Training Subnet” before that','tier':'registry'}],
 39:[{'when':'—','event':'Prior incarnation: <b>EdgeMaxxing</b> → <b>Kokoah</b> (Basilica before both, per earlier logos)','tier':'registry'}],
 40:[{'when':'—','event':'Prior incarnation: <b>Chunking</b> → <b>Ralph</b> (Ralph Labs)','tier':'registry'}],
 41:[{'when':'—','event':'Prior incarnation: <b>Sportstensor</b> → <b>Almanac</b>','tier':'registry'}],
 42:[{'when':'—','event':'Prior incarnation: <b>Real-Time Data by Masa</b> → <b>CADmind</b>','tier':'registry'}],
 45:[{'when':'—','event':'Prior incarnation: <b>SWE – Rizzo</b> → <b>AlphaRidge.ai</b>','tier':'registry'}],
 46:[{'when':'—','event':'Prior incarnation: <b>Neural3D</b> → <b>Instant</b>','tier':'registry'}],
 47:[{'when':'—','event':'Prior incarnation: <b>Condense AI</b> → <b>Optia</b>','tier':'registry'}],
 48:[{'when':'—','event':'Prior incarnation: <b>Nextplace AI</b> → qBitTensor Labs’ <b>Quantum Compute</b> / Enigma','tier':'registry'}],
 49:[{'when':'Dec 2025','event':'Prior logo era: Hivetrain lineage (<b>Hivetrain AutoML</b>)','tier':'observed'},
     {'when':'Jul 2026','event':'<b>Nepher Robotics</b> takes over the slot','tier':'registry'}],
 51:[{'when':'Aug 2025','event':'Celium branding era (prior incarnation of the GPU-market slot)','tier':'observed'},
     {'when':'—','event':'Registry rename → <b>lium.io</b>','tier':'registry'}],
 53:[{'when':'2025','event':'Slot previously <b>EfficientFrontier</b> (different team)','tier':'registry'},
     {'when':'Jul 2026','event':'<b>engy</b> launches — separate effort, own team & code','tier':'registry'}],
 54:[{'when':'—','event':'Prior incarnation: <b>WebGenieAI</b> → <b>Yanez</b> compliance','tier':'registry'}],
 57:[{'when':'—','event':'Prior incarnation: <b>Gaia</b> → <b>Roa</b> agent-job marketplace','tier':'registry'}],
 58:[{'when':'—','event':'Prior incarnation: <b>Dippy Speech</b> → <b>Attune</b> (Robotensor)','tier':'registry'}],
 59:[{'when':'—','event':'Slot previously <b>Agent Arena by Masa</b>; now unnamed','tier':'registry'}],
 60:[{'when':'—','event':'Rename within same project: Bitsec → <b>Bitsec.ai</b>','tier':'registry'}],
 61:[{'when':'—','event':'Rename within same project: Red Team → <b>RedTeam</b>','tier':'registry'}],
 62:[{'when':'—','event':'Prior incarnation: <b>AgenTao</b> → <b>Ridges</b>','tier':'registry'}],
 63:[{'when':'Mar 2026','event':'New TMC logo era as <b>Enigma</b> (qBitTensor Labs); slot previously unnamed','tier':'registry'}],
 65:[{'when':'—','event':'Prior incarnation: <b>TAO Private Network</b> → True Performance Network','tier':'registry'}],
 66:[{'when':'—','event':'Prior incarnation: <b>FakeNews</b> → <b>conjectures</b>','tier':'registry'}],
 67:[{'when':'—','event':'Slot previously unnamed → <b>Harnyx</b>','tier':'registry'}],
 68:[{'when':'Aug 2025','event':'Nova-era logo on record','tier':'observed'},
     {'when':'Mar 2026','event':'Rebrand to <b>NOVA</b> (MetaNova Labs)','tier':'registry'}],
 69:[{'when':'—','event':'Slot previously unnamed → <b>Herald</b> media network','tier':'registry'}],
 70:[{'when':'—','event':'Slot previously unnamed → <b>Fugal</b>','tier':'registry'}],
}

GLASS = open('/Users/agent/bittensor-subnets/site/cards/proposals/look-3-glass.html').read()
CSS = re.search(r'<style>(.*?)</style>', GLASS, re.S).group(1)

BACK_CSS = CSS + """
  /* back-face additions */
  .tl{position:relative;margin:16px 4px 0 8px;padding-left:24px;border-left:2px solid rgba(255,255,255,.14);
      display:flex;flex-direction:column;gap:14px}
  .ev{position:relative}
  .ev::before{content:"";position:absolute;left:-31px;top:5px;width:11px;height:11px;border-radius:50%;
              background:#131b30;border:2px solid var(--violet)}
  .ev.now::before{background:var(--mint);border-color:var(--mint)}
  .when{font-family:var(--mono);font-size:10.5px;color:var(--mint);letter-spacing:.06em}
  .what{font-size:12.5px;line-height:1.5;margin-top:3px;color:var(--ink)}
  .tier{font-family:var(--mono);font-size:9px;color:var(--muted);border:1px solid var(--glass-line);
        border-radius:4px;padding:1px 6px;margin-left:7px;vertical-align:1px}
"""

TIER_LABEL={'chain':'CHAIN','registry':'REGISTRY','research':'VERIFIED','observed':'OBSERVED'}

def build_back(nu):
    s=f'{ROOT}/site/cards/card-{nu}.html'
    front=open(s).read()
    title=re.search(r'<h1>(.*?)</h1>', front)
    title=title.group(1) if title else f'SN{nu}'
    logom=re.search(r'<img class="logo" src="([^"]+)"', front) or re.search(r'class="logo"[^>]*\n?\s*src="([^"]+)"', front)
    logo=logom.group(1) if logom else None
    letter=(re.sub(r'<[^>]+>','',title).strip()[:1].upper() or '·')
    meta=re.search(r'<div class="meta">(.*?)</div>', front)
    meta_html=meta.group(1) if meta else ''
    st=since.get(str(nu)) or since.get(nu) or {}
    now_when=st.get('since','now')

    parts=[f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">',
           f'<title>SN{nu} — {title} — history (back)</title>',
           f'<style>{BACK_CSS}</style></head><body>',
           '<div class="card">',
           '  <div class="idrow">']
    parts.append(f'    <img class="logo" src="{logo}" alt="">' if logo else
                 f'    <div class="logo" style="font-family:var(--mono);display:flex;align-items:center;justify-content:center;font-size:18px;color:var(--muted)">{letter}</div>')
    parts.append(f'    <h1>{title}</h1>')
    parts.append(f'    <span class="chip">SN{nu} · REVERSE</span>')
    parts.append('  </div>')
    parts.append('  <p class="cat">identity &amp; ownership history · as verified Dec 2026</p>')
    parts.append('')
    parts.append('  <div class="tl">')

    hist=HIST.get(nu,[])
    for ev in hist:
        tier=TIER_LABEL.get(ev['tier'],'NOTE')
        parts.append('    <div class="ev">')
        parts.append(f'      <div class="when">{H.escape(ev["when"])}<span class="tier">{tier}</span></div>')
        parts.append(f'      <div class="what">{ev["event"]}</div>')
        parts.append('    </div>')

    # NOW node — anchor the range at the LAST history event's date when one exists,
    # so "X — NOW" states when the current incarnation began, not slot registration.
    last_when = hist[-1]['when'] if hist else (st.get('since','now'))
    now_label = 'NOW' if not hist else f'{last_when} — NOW'
    parts.append('    <div class="ev now">')
    parts.append(f'      <div class="when">{H.escape(now_label)}<span class="tier">CURRENT</span></div>')
    parts.append(f'      <div class="what">Live as <b>{title}</b>' +
                 (' · same operator since registration' if not hist else '') + '</div>')
    parts.append('    </div>')
    parts.append('  </div>')
    parts.append('')
    parts.append(f'  <div class="meta">{meta_html.strip()}</div>')
    parts.append('</div></body></html>')
    return '\n'.join(parts)+'\n'

made=0
for f in sorted(glob.glob(f'{ROOT}/site/cards/card-*.html'),
                key=lambda p:int(re.search(r'card-(\d+)',p).group(1))):
    nu=int(re.search(r'card-(\d+)',f).group(1))
    open(f'{ROOT}/site/cards/back/card-{nu}-back.html','w').write(build_back(nu))
    made+=1
print(f'{made} back faces written to site/cards/back/')
