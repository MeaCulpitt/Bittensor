#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Build site/atlas.html — the Subnet Atlas (single self-contained file).

Pipeline:
1. Load chain tables (live metrics), categories.json, card fronts, back faces,
   identity_ledger (incarnation counts), since-dates.
2. Emit a compact JSON data blob into one HTML template with inline CSS/JS.
3. Fronts/back faces are embedded as sanitized full-HTML strings shown in the drawer.

Card content is embedded verbatim (hand-verified). Chain numbers appear only as
'live badges' on mini-cards (mcap/emission/miners), never replacing card copy.
"""
import json, glob, re, html as H

ROOT='/Users/agent/bittensor-subnets'

# ---------- load chain truth ----------
rows={}
for f in sorted(glob.glob(f'{ROOT}/research/chain_table_*.json')):
    d=json.load(open(f))
    for r in d.get('rows',[]):
        rows[r['netuid']]=r   # later tables win

# ---------- categories ----------
cats=json.load(open(f'{ROOT}/research/categories.json'))
assign=cats.get('assignments',[])
cat_of={a['netuid']: a['category'] for a in assign}
CAT_LABEL={
 'compute-infra':'Compute & Infra','training':'Training','finance':'Finance / Trading',
 'inference':'Inference','agents-apps':'Agents & Apps','general-ai':'General AI',
 'media-gen':'Media Gen','security-verification':'Security','science':'Science',
 'robotics':'Robotics','data-retrieval':'Data','internet-infra':'Internet Infra',
 'education-social':'Education & Social','gaming':'Gaming','storage':'Storage',
 'unclassified':'Unclassified'}
CAT_COLOR={
 'compute-infra':'#7dd3fc','training':'#fca5a5','finance':'#fcd34d','inference':'#c4b5fd',
 'agents-apps':'#86efac','general-ai':'#a5b4fc','media-gen':'#f9a8d4',
 'security-verification':'#5eead4','science':'#bef264','robotics':'#fdba74',
 'data-retrieval':'#93c5fd','internet-infra':'#d8b4fe','education-social':'#fecaca',
 'gaming':'#fde68a','storage':'#99f6e4','unclassified':'#94a3b8'}

# ---------- identity ledger: incarnation counts ----------
ledger=json.load(open(f'{ROOT}/research/identity_ledger.json'))
reinc={int(k): len(v['events']) for k,v in ledger.items()}

# ---------- cards ----------
fronts={}; backs={}
for f in sorted(glob.glob(f'{ROOT}/site/cards/card-*.html'),
                key=lambda p:int(re.search(r'card-(\d+)',p).group(1))):
    nu=int(re.search(r'card-(\d+)',f).group(1))
    fronts[nu]=open(f).read()
import os
for f in sorted(glob.glob(f'{ROOT}/site/cards/back/card-*-back.html')):
    nu=int(re.search(r'card-(\d+)',f).group(1))
    backs[nu]=open(f).read()

# ---------- assemble subnet records ----------
subs=[]
for nu, front in fronts.items():
    r=rows.get(nu,{})
    title_m=re.search(r'<h1>(.*?)</h1>', front)
    name=H.unescape(title_m.group(1)) if title_m else f'SN{nu}'
    meta=re.search(r'<div class="meta">(.*?)</div>', front)
    meta_txt=re.sub(r'<[^>]+>','',meta.group(1)) if meta else ''
    st=re.search(r'<b>(active|immune|dormant|inactive)</b>', meta_txt)
    status=(st.group(1) if st else 'unknown')
    mcap=r.get('market_cap_usd') or 0
    em=r.get('emission_tao_per_day') or 0
    empct=r.get('emission_share_percent') or 0
    miners=r.get('active_miners') or 0
    vals=r.get('active_validators') or 0
    reg=r.get('registered_at') or ''
    c=cat_of.get(nu,'unclassified')
    subs.append({
        'netuid':nu,'name':name,'cat':c,'status':status,'mcap':mcap,'em':em,'empct':empct,
        'miners':miners,'vals':vals,'reg':reg[:10],'inc':reinc.get(nu,0),
        'has_back': nu in backs,
    })
subs.sort(key=lambda s:-s['mcap'])
data={'subs':subs,
      'catLabel':{k:v for k,v in CAT_LABEL.items()},
      'catColor':{k:v for k,v in CAT_COLOR.items()},
      'fronts':{str(k):v for k,v in fronts.items()},
      'backs':{str(k):v for k,v in backs.items()}}

blob=json.dumps(data, ensure_ascii=False)
print(f'subnets: {len(subs)}; blob size: {len(blob)/1024:.0f} KB')
open('/tmp/atlas_blob.json','w').write(blob)
