#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Diff BOTH user-provided snapshots (8 Feb 2026 + 19 Mar 2026) against live names.
Produces research/identity_history_snapshots.json: per-netuid ordered chains
[Feb-name -> Mar-name -> live-name] with transition kinds."""
import json, re

LIVE = json.load(open('/Users/agent/bittensor-subnets/research/live_names.json'))

FEB = {
1:'Apex',2:'omron',3:'τemplar',4:'Targon',5:'Hone',6:'Infinite Games',7:'SubVortex',
8:'Proprietary Trading Network',9:'iota',10:'Swap',11:'Dippy',12:'Compute Horde',13:'Data Universe',
14:'TAOHash',15:'BitQuant',16:'BitKoop',17:'404—GEN',18:'Zeus',19:'Nineteen.ai',20:'Bounty Hunter',
21:'OMEGA Any-to-Any',22:'Desearch',23:'Nuance',24:'OMEGA Labs',25:'Mainframe',26:'Kinitro',
27:'Neural Internet',28:'Unknown',29:'Coldint',30:'Bettensor',31:'CANDLES',32:'ItsAI',33:'ReadyAI',
34:'BitMind',35:'Cartha',36:'Web Agents-Autoppia',37:'Aurelius',38:'Distributed Training',
39:'basilica',40:'Chunking',41:'Sportstensor',42:'Gopher',43:'Graphite',44:'Score',45:'Talisman AI',
46:'Resi Labs',47:'Reboot',48:'Quantum Compute',49:'polariscloud.ai',50:'Synth',51:'lium.io',
52:'Dojo',53:'EfficientFrontier',54:'Yanez MIID',55:'Precog',56:'Gradients',57:'Gaia',
58:'Parked (focused on SN11)',59:'Babelbit',60:'Bitsec.ai',61:'RedTeam',62:'Ridges AI',
63:'Quantum Innovation',64:'Chutes',65:'TAO Private Network',66:'Oceans',67:'τenex',68:'NOVA',
69:'Unknown',70:'Vericore',71:'Leadpoet',72:'StreetVision by NATIX',73:'MetaHash',74:'Gittensor',
75:'Hippius',76:'Safe Scan',77:'Liquidity',78:'Unknown',79:'τaos',80:'TaoQuant',81:'Grail',
82:'Unknown',83:'CliqueAI',84:'ChipForge (Tatsu)',85:'Vidaio',86:'The Alpha Arena',87:'CheckerChain',
88:'Staking',89:'InfiniteHash',90:'brain',91:'tensorprox',92:'ReinforcedAI',93:'Bitcast',
94:'Eastworld',95:'Actual Computer',96:'FLock OFF',97:'FlameWire',98:'Creator',99:'Neza',
100:'Signal',101:'Unknown',102:'BetterTherapy',103:'HappyAI',104:'Unknown',105:'SoundsRight',
106:'VoidAI',107:'Tiger Alpha',108:'Internet of Intelligence',109:'Taoillium',110:'Rich Kids of TAO',
111:'OneOneOne',112:'minotaur',113:'Taonado',114:'Level 114',115:'SoulX',116:'TaoLend',
117:'BrainPlay',118:'HODL ETF',119:'Akihabara',120:'Affine',121:'Sundae Bar',122:'Bitrecs',
123:'MANTIS',124:'Swarm',125:'8 Ball',126:'Tiger Beta',127:'Astrid Intelligence',128:'ByteLeap'}

MAR = json.load(open('/Users/agent/bittensor-subnets/scripts/snapshot_mar_names.json')) if False else None
# March names from the earlier script (re-declare minimal)
MAR = {1:'Apex',2:'DSperse',3:'τemplar',4:'Targon',5:'Hone',6:'Numinous',7:'Unknown',8:'Vanta',
9:'Iota',10:'Swap',11:'TrajectoryRL',12:'Compute Horde',13:'Data Universe',14:'TAOHash',15:'Unknown',
16:'BitAds',17:'404—GEN',18:'Zeus',19:'Blockmachine',20:'GroundLayer',21:'OMEGA.inc: The Awakening',
22:'Desearch',23:'Trishool',24:'Quasar',25:'Mainframe (sold to Keith Singery)',26:'Kinitro',
27:'Nodexo',28:'Unknown',29:'Coldint',30:'Pending',31:'Halftime',32:'ItsAI',33:'ReadyAI',34:'BitMind',
35:'Cartha',36:'Web Agents-Autoppia',37:'Aurelius',38:'Colosseum',39:'basilica',
40:'Chunking (for sale)',41:'Almanac',42:'Gopher',43:'Graphite',44:'Score',45:'Talisman AI',46:'RESI',
47:'Evol AI',48:'Quantum Compute',49:'Nepher Robotics',50:'Synth',51:'Lium.io',52:'Dojo',
53:'EfficientFrontier',54:'Yanez MIID',55:'NIOME',56:'Gradients',57:'Sparket AI',58:'Handshake',
59:'Babelbit',60:'Bitsec.ai',61:'RedTeam',62:'Ridges AI',63:'Quantum Innovate',64:'Chutes',
65:'TAO Private Network',66:'Alphacore (sold to const)',67:'Unknown',68:'NOVA',69:'Unknown',
70:'Vericore',71:'Leadpoet',72:'StreetVision by NATIX',73:'MetaHash',74:'Gittensor',75:'Hippius',
76:'Unknown',77:'Liquidity',78:'Loosh',79:'MVTRX',80:'Dogelayer',81:'Grail',82:'Hermes',83:'CliqueAI',
84:'ChipForge (Tatsu)',85:'Vidaio',86:'Unknown',87:'Luminar Network',88:'Investing',89:'InfiniteHash',
90:'Unknown',91:'Bitstarter #1',92:'LUCID',93:'Bitcast',94:'Bitsota',95:'Unknown',96:'X',
97:'Constantinople',98:'Forever Money',99:'Leoma',100:'Plaτform',101:'Unknown',102:'Vocence',
103:'Djinn',104:'for sale',105:'Beam',106:'VoidAI',107:'Minos',108:'TalkHead',109:'Reserved',
110:'Rich Kids of TAO',111:'OneOneOne',112:'Minotaur',113:'Tao Trader',114:'SOMA',115:'HashiChain',
116:'TaoLend',117:'BrainPlay',118:'HODL ETF',119:'Satori',120:'Affine',121:'sundae_bar',122:'Bitrecs',
123:'MANTIS',124:'Swarm',125:'8 Ball',126:'Poker44',127:'Astrid',128:'ByteLeap'}

norm = lambda s: re.sub(r'[^a-z0-9]','',s.lower())
SKIP = {'unknown','pending','reserved','for sale','parked (focused on sn11)'}

chains={}
for nu in range(0,139):
    feb=MAR_FEB=FEB.get(nu); mar=MAR.get(nu)
    now=LIVE.get(str(nu), LIVE.get(nu,''))
    seq=[]
    for when,name,src in (('2026-02-08',feb,'SNAPSHOT-8FEB'),('2026-03-19',mar,'SNAPSHOT-19MAR'),('live',now,'LIVE')):
        if not name or name.lower() in SKIP: continue
        n=norm(name)
        if seq and seq[-1]['norm']==n: continue
        seq.append({'when':when,'name':name,'src':src,'norm':n})
    if len(seq)>=2:
        chains[nu]=seq

json.dump(chains, open('/Users/agent/bittensor-subnets/research/identity_history_snapshots.json','w'), indent=1)
multi=[nu for nu,c in chains.items() if len(c)>=3]
print(f'{len(chains)} subnets with >=1 identity change; {len(multi)} with a full Feb->Mar->live chain:')
for nu in sorted(multi):
    c=chains[nu]
    print(f"  SN{nu:>3}: " + ' -> '.join(f"{x['name']} [{x['src'][9:]}]" for x in c))
