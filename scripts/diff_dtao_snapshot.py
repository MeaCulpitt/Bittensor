#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Diff the 19 Mar 2026 dTAO subnet snapshot (user-provided PDF) against today's live deck
to extract identity-history events: renames, ownership/slot handovers, defunct projects.

Output: research/identity_history_20260319.json — per-netuid list of transitions with dates.
The card-back generator consumes this to add [SNAPSHOT-19 MAR] nodes.
"""
import re, json

PDF_TXT = """netuid|name (19 Mar 2026)
1 Apex; 2 DSperse; 3 τemplar; 4 Targon; 5 Hone; 6 Numinous; 7 Unknown; 8 Vanta; 9 Iota;
10 Swap; 11 TrajectoryRL; 12 Compute Horde; 13 Data Universe; 14 TAOHash; 15 Unknown;
16 BitAds; 17 404—GEN; 18 Zeus; 19 Blockmachine; 20 GroundLayer;
21 OMEGA.inc: The Awakening; 22 Desearch; 23 Trishool; 24 Quasar; 25 Mainframe (sold to Keith Singery);
26 Kinitro; 27 Nodexo; 28 Unknown; 29 Coldint; 30 Pending; 31 Halftime; 32 ItsAI; 33 ReadyAI;
34 BitMind; 35 Cartha; 36 Web Agents-Autoppia; 37 Aurelius; 38 Colosseum; 39 basilica;
40 Chunking (for sale); 41 Almanac; 42 Gopher; 43 Graphite; 44 Score; 45 Talisman AI; 46 RESI;
47 Evol AI; 48 Quantum Compute; 49 Nepher Robotics; 50 Synth; 51 Lium.io; 52 Dojo;
53 EfficientFrontier; 54 Yanez MIID; 55 NIOME; 56 Gradients; 57 Sparket AI; 58 Handshake;
59 Babelbit; 60 Bitsec.ai; 61 RedTeam; 62 Ridges AI; 63 Quantum Innovate; 64 Chutes;
65 TAO Private Network; 66 Alphacore (sold to const); 67 Unknown; 68 NOVA; 69 Unknown;
70 Vericore; 71 Leadpoet; 72 StreetVision by NATIX; 73 MetaHash; 74 Gittensor; 75 Hippius;
76 Unknown; 77 Liquidity; 78 Loosh; 79 MVTRX; 80 Dogelayer; 81 Grail; 82 Hermes; 83 CliqueAI;
84 ChipForge (Tatsu); 85 Vidaio; 86 Unknown; 87 Luminar Network; 88 Investing; 89 InfiniteHash;
90 Unknown; 91 Bitstarter #1; 92 LUCID; 93 Bitcast; 94 Bitsota; 95 Unknown; 96 X;
97 Constantinople; 98 Forever Money; 99 Leoma; 100 Plaτform; 101 Unknown; 102 Vocence;
103 Djinn; 104 for sale; 105 Beam; 106 VoidAI; 107 Minos; 108 TalkHead; 109 Reserved;
110 Rich Kids of TAO; 111 OneOneOne; 112 Minotaur; 113 Tao Trader; 114 SOMA; 115 HashiChain;
116 TaoLend; 117 BrainPlay; 118 HODL ETF; 119 Satori; 120 Affine; 121 sundae_bar; 122 Bitrecs;
123 MANTIS; 124 Swarm; 125 8 Ball; 126 Poker44; 127 Astrid; 128 ByteLeap"""

# live names from the current research state
live = json.load(open('/Users/agent/bittensor-subnets/research/live_names.json'))

snap = {}
for part in PDF_TXT.split(';'):
    m = re.match(r'\s*(\d+)\s+(.*)', part.strip())
    if m:
        snap[int(m.group(1))] = m.group(2).strip()

events = {}
for nu, old in sorted(snap.items()):
    now = live.get(str(nu), live.get(nu, ''))
    if not now or now == 'Unknown':
        continue
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    if norm(old) != norm(now):
        events.setdefault(nu, []).append({
            'as_of': '2026-03-19',
            'was': old,
            'now': now,
            'kind': 'rename-or-handover',
        })

json.dump(events, open('/Users/agent/bittensor-subnets/research/identity_history_20260319.json','w'), indent=1)
print(f'{len(snap)} rows in snapshot; {len(events)} subnets changed identity since 19 Mar 2026:')
for nu in sorted(events):
    e = events[nu][0]
    print(f"  SN{nu:>3}: {e['was']!r} -> {e['now']!r}")
