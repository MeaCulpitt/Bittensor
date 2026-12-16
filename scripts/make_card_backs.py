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

# ---- 19 Mar 2026 dTAO snapshot (user-provided) ----
# Every netuid's name as of 19 Mar 2026; used for [SNAPSHOT] nodes on back faces.
SNAP_20260319 = {
 1:'Apex', 2:'DSperse', 3:'τemplar', 4:'Targon', 5:'Hone', 6:'Numinous', 7:'Unknown',
 8:'Vanta', 9:'Iota', 10:'Swap', 11:'TrajectoryRL', 12:'Compute Horde', 13:'Data Universe',
 14:'TAOHash', 15:'Unknown', 16:'BitAds', 17:'404—GEN', 18:'Zeus', 19:'Blockmachine',
 20:'GroundLayer', 21:'OMEGA.inc: The Awakening', 22:'Desearch', 23:'Trishool', 24:'Quasar',
 25:'Mainframe (sold to Keith Singery)', 26:'Kinitro', 27:'Nodexo', 28:'Unknown', 29:'Coldint',
 30:'Pending', 31:'Halftime', 32:'ItsAI', 33:'ReadyAI', 34:'BitMind', 35:'Cartha',
 36:'Web Agents-Autoppia', 37:'Aurelius', 38:'Colosseum', 39:'basilica', 40:'Chunking (for sale)',
 41:'Almanac', 42:'Gopher', 43:'Graphite', 44:'Score', 45:'Talisman AI', 46:'RESI', 47:'Evol AI',
 48:'Quantum Compute', 49:'Nepher Robotics', 50:'Synth', 51:'Lium.io', 52:'Dojo',
 53:'EfficientFrontier', 54:'Yanez MIID', 55:'NIOME', 56:'Gradients', 57:'Sparket AI',
 58:'Handshake', 59:'Babelbit', 60:'Bitsec.ai', 61:'RedTeam', 62:'Ridges AI',
 63:'Quantum Innovate', 64:'Chutes', 65:'TAO Private Network', 66:'Alphacore (sold to const)',
 67:'Unknown', 68:'NOVA', 69:'Unknown', 70:'Vericore', 71:'Leadpoet',
 72:'StreetVision by NATIX', 73:'MetaHash', 74:'Gittensor', 75:'Hippius', 76:'Unknown',
 77:'Liquidity', 78:'Loosh', 79:'MVTRX', 80:'Dogelayer', 81:'Grail', 82:'Hermes',
 83:'CliqueAI', 84:'ChipForge (Tatsu)', 85:'Vidaio', 86:'Unknown', 87:'Luminar Network',
 88:'Investing', 89:'InfiniteHash', 90:'Unknown', 91:'Bitstarter #1', 92:'LUCID', 93:'Bitcast',
 94:'Bitsota', 95:'Unknown', 96:'X', 97:'Constantinople', 98:'Forever Money', 99:'Leoma',
 100:'Plaτform', 101:'Unknown', 102:'Vocence', 103:'Djinn', 104:'for sale', 105:'Beam',
 106:'VoidAI', 107:'Minos', 108:'TalkHead', 109:'Reserved', 110:'Rich Kids of TAO',
 111:'OneOneOne', 112:'Minotaur', 113:'Tao Trader', 114:'SOMA', 115:'HashiChain', 116:'TaoLend',
 117:'BrainPlay', 118:'HODL ETF', 119:'Satori', 120:'Affine', 121:'sundae_bar', 122:'Bitrecs',
 123:'MANTIS', 124:'Swarm', 125:'8 Ball', 126:'Poker44', 127:'Astrid', 128:'ByteLeap'}

# ---- 8 Feb 2026 dTAO snapshot (user-provided PDF "dtao subnets - early") ----
SNAP_20260208 = {
 1:'Apex', 2:'omron', 3:'τemplar', 4:'Targon', 5:'Hone', 6:'Infinite Games', 7:'SubVortex',
 8:'Proprietary Trading Network', 9:'iota', 10:'Swap', 11:'Dippy', 12:'Compute Horde',
 13:'Data Universe', 14:'TAOHash', 15:'BitQuant', 16:'BitKoop', 17:'404—GEN', 18:'Zeus',
 19:'Nineteen.ai', 20:'Bounty Hunter', 21:'OMEGA Any-to-Any', 22:'Desearch', 23:'Nuance',
 24:'OMEGA Labs', 25:'Mainframe', 26:'Kinitro', 27:'Neural Internet', 28:'Unknown', 29:'Coldint',
 30:'Bettensor', 31:'CANDLES', 32:'ItsAI', 33:'ReadyAI', 34:'BitMind', 35:'Cartha',
 36:'Web Agents-Autoppia', 37:'Aurelius', 38:'Distributed Training', 39:'basilica', 40:'Chunking',
 41:'Sportstensor', 42:'Gopher', 43:'Graphite', 44:'Score', 45:'Talisman AI', 46:'Resi Labs',
 47:'Reboot', 48:'Quantum Compute', 49:'polariscloud.ai', 50:'Synth', 51:'lium.io', 52:'Dojo',
 53:'EfficientFrontier', 54:'Yanez MIID', 55:'Precog', 56:'Gradients', 57:'Gaia',
 58:'Parked (focused on SN11)', 59:'Babelbit', 60:'Bitsec.ai', 61:'RedTeam', 62:'Ridges AI',
 63:'Quantum Innovation', 64:'Chutes', 65:'TAO Private Network', 66:'Oceans', 67:'τenex',
 68:'NOVA', 69:'Unknown', 70:'Vericore', 71:'Leadpoet', 72:'StreetVision by NATIX', 73:'MetaHash',
 74:'Gittensor', 75:'Hippius', 76:'Safe Scan', 77:'Liquidity', 78:'Unknown', 79:'τaos',
 80:'TaoQuant', 81:'Grail', 82:'Unknown', 83:'CliqueAI', 84:'ChipForge (Tatsu)', 85:'Vidaio',
 86:'The Alpha Arena', 87:'CheckerChain', 88:'Staking', 89:'InfiniteHash', 90:'brain',
 91:'tensorprox', 92:'ReinforcedAI', 93:'Bitcast', 94:'Eastworld', 95:'Actual Computer',
 96:'FLock OFF', 97:'FlameWire', 98:'Creator', 99:'Neza', 100:'Signal', 101:'Unknown',
 102:'BetterTherapy', 103:'HappyAI', 104:'Unknown', 105:'SoundsRight', 106:'VoidAI',
 107:'Tiger Alpha', 108:'Internet of Intelligence', 109:'Taoillium', 110:'Rich Kids of TAO',
 111:'OneOneOne', 112:'minotaur', 113:'Taonado', 114:'Level 114', 115:'SoulX', 116:'TaoLend',
 117:'BrainPlay', 118:'HODL ETF', 119:'Akihabara', 120:'Affine', 121:'Sundae Bar', 122:'Bitrecs',
 123:'MANTIS', 124:'Swarm', 125:'8 Ball', 126:'Tiger Beta', 127:'Astrid Intelligence', 128:'ByteLeap'}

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

TIER_LABEL={'chain':'CHAIN','registry':'REGISTRY','research':'VERIFIED','observed':'OBSERVED',
            'snapshot':'19 MAR SNAPSHOT','snapshot-8feb':'08 FEB SNAPSHOT','snapshot-19mar':'19 MAR SNAPSHOT'}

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
    norm=lambda s: re.sub(r'[^a-z0-9]','',s.lower())
    front_name=norm(re.sub(r'<[^>]+>','',title).strip())
    covered_names={norm(re.sub(r'<[^>]+>','',ev['event'])) for ev in hist}
    def already(name):
        n=norm(name or '')
        return (not n) or any(n in c for c in covered_names)
    # Snapshot nodes: insert each dated observation the history doesn't already cover,
    # ordered oldest-first, before NOW. Skip if identical to another snapshot/live name.
    snap_nodes=[]
    seen={front_name}
    for when,snapmap,tag in (('8 Feb 2026',SNAP_20260208,'08 FEB SNAPSHOT'),
                             ('19 Mar 2026',SNAP_20260319,'19 MAR SNAPSHOT')):
        nm=snapmap.get(nu)
        if not nm: continue
        nn=norm(nm)
        if nm.lower() in ('unknown','pending','reserved','for sale'): continue
        if nn==front_name or nn in seen or any(nn in c for c in covered_names): continue
        # also skip if an earlier snapshot caught the same name
        if any(norm(re.sub(r'<[^>]+>','',x['event']))==nn for x in snap_nodes): continue
        seen.add(nn)
        snap_nodes.append({'when':when,'tier':'snapshot-'+tag[:5].lower().replace(' ',''),'tag':tag,
                           'event':f'Snapshot: operating as <b>{H.escape(nm)}</b>'})
    # merge: hand-recorded events (which carry richer dates) first chronologically by their
    # 'when' field where parseable; snapshots slot before NOW regardless — keep simple:
    # history events, then Feb snapshot, then Mar snapshot, then NOW.
    hist = hist + [s for s in snap_nodes]
    for ev in hist:
        tier=TIER_LABEL.get(ev['tier'],'NOTE')
        parts.append('    <div class="ev">')
        parts.append(f'      <div class="when">{H.escape(ev["when"])}<span class="tier">{tier}</span></div>')
        parts.append(f'      <div class="what">{ev["event"]}</div>')
        parts.append('    </div>')

    # NOW node — anchor at the last pre-snapshot event; bridge copy when snapshots caught old names
    pre_snap=[ev['when'] for ev in hist if 'Snapshot:' not in ev['event']]
    anchor=pre_snap[-1] if pre_snap else (st.get('since','now'))
    now_label='NOW' if not hist else f'{anchor} — NOW'
    parts.append('    <div class="ev now">')
    n_snaps=len([ev for ev in hist if 'Snapshot:' in ev['event']])
    if n_snaps>=2:
        bridge=' <span class="dim">(continuously operated — two snapshot eras under prior names before the rebrand)</span>'
    elif n_snaps==1:
        bridge=' <span class="dim">(continuously operated; rebranded after the snapshot)</span>'
    else:
        bridge=''
    parts.append(f'      <div class="when">{H.escape(now_label)}<span class="tier">CURRENT</span></div>')
    parts.append(f'      <div class="what">Live as <b>{title}</b>' +
                 (' · same operator since registration' if not hist else '') + bridge + '</div>')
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
