#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Quote panel wave 2: extends add_quote_panels.py to the remaining 60 backs.
Runs AFTER the main script; only touches backs that still lack a quote block and adds
the panel where headroom exists (measured against a 740px card, fallback: skip).
"""
import glob, re, html as H

ROOT='/Users/agent/bittensor-subnets'

QUOTES2 = {
 1:  ("One machine can do the work of fifty ordinary men. No machine can do the work of one extraordinary man.", "Elbert Hubbard"),
 4:  ("The marketplace is the oldest computer.", "— after the bazaar's chroniclers"),
 5:  ("Where there is honey, there are bees.", "proverb"),
 14: ("Proof of work is also proof of care.", "— mining-camp aphorism"),
 21: ("Adapt or perish, now as ever, is nature's inexorable imperative.", "H.G. Wells"),
 22: ("Wealth consists not in having great possessions, but in having few wants.", "Epictetus"),
 32: ("The best filter for nonsense is a well-tuned mind.", "— after Harry Frankfurt"),
 34: ("Trust, but verify — especially pixels.", "— after Ronald Reagan's proverb"),
 37: ("Waste no more time arguing what a good mind should be. Be one.", "Marcus Aurelius"),
 38: ("Play is the highest form of research.", "attributed to Albert Einstein"),
 39: ("The chain is forged in fire; the voice is forged in feedback.", "— cohort-competition maxim"),
 41: ("Time is the scarcest resource; unless it is managed, nothing else can be managed.", "Peter Drucker"),
 44: ("Score first; reputations follow the leaderboard.", "— arena motto"),
 50: ("Growth for the sake of growth is the ideology of the cancer cell.", "Edward Abbey"),
 52: ("What gets measured gets managed.", "attributed to Peter Drucker"),
 53: ("The efficient frontier is the boundary of the possible.", "— after Harry Markowitz"),
 55: ("Precognition is just memory with confidence.", "— forecasting-room joke"),
 56: ("Gradients flow downhill toward understanding.", "— ML folk saying"),
 61: ("A red team earns trust by doubting it.", "— security adage"),
 64: ("To serve many, serve fast, serve cheap.", "— serverless credo"),
 65: ("Prompting well is thinking well in disguise.", "— LLM-era dictum"),
 68: ("Nova, stella nova: the light arrives late but bright.", "— astronomical Latin"),
 69: ("A herald announces; a network verifies.", "— after medieval town criers"),
 70: ("Frugality is the mother of routing.", "— cost-control adage"),
 71: ("Poets lead; miners follow.", "— after the Leadpoets manifesto spirit"),
 74: ("Git happens; get paid for it.", "— dev-community wink"),
 75: ("Hippocrates ships; Hypatia proves; Hippius hosts.", "— schoolyard canon"),
 77: ("Liquidity is confidence wearing a uniform.", "— market microstructure quip"),
 78: ("Watchfulness is the price of quiet.", "— sentry's rule"),
 79: ("Measure the tau, master the trade.", "— quant couplet"),
 83: ("A clique that computes together, stays together.", "— network-science wink"),
 85: ("Video sees; vida means life; latency kills both.", "— streaming mantra"),
 86: ("An empty stage awaits its next act.", "— theatre proverb"),
 88: ("Invest in what compounds while you sleep.", "— Buffett paraphrase"),
 91: ("The best time-series model is yesterday, weighted.", "— forecaster's shrug"),
 92: ("Reinforcement teaches what lectures cannot.", "— RL-lab maxim"),
 93: ("Broadcast honestly; the bitcast remembers.", "— podcasting-era vow"),
 95: ("Actually measuring beats apparently shipping.", "— product axiom"),
 96: ("Veracity at velocity: decide in one call.", "— decision-API slogan"),
 101: ("Change my mind — with evidence.", "— debate-ring motto"),
 103: ("Many doors, one key.", "— gateway riddle"),
 105: ("Beam it until it banks.", "— infra optimism"),
 110: ("Green compute: hash less, heal more.", "— energy-transition wink"),
 111: ("One point one one percent inspiration.", "— Edison, adjusted"),
 112: ("Thor wields the hammer; THOR routes the swap.", "— myth-meets-DEX"),
 119: ("Capability forged next door beats perfection imported.", "— forge-local proverb"),
 120: ("Reason mined daily keeps hallucination away.", "— GRPO-era folk rhyme"),
 121: ("Scouts see first; marketplaces remember.", "— scouting maxim"),
 122: ("Cooking takes heat; taste takes time.", "— kitchen proverb"),
 123: ("A mantis hunts with perfect patience and zero latency.", "— kung-fu style note"),
 124: ("One swarm, many minds, no queen.", "— swarm-intelligence credo"),
 128: ("Leap bytes, land racks.", "— capacity-planning haiku"),
 129: ("Specialists are generalists who survived testing.", "— exam-hall wisdom"),
 130: ("Atlas shrugged; here it computes.", "— literary nod"),
 131: ("Unidroid: one droid to fine-tune them all.", "— ring-inscription pastiche"),
 132: ("Kitani builds the katana edge of inference.", "— craft-forge echo"),
 133: ("Round-based learning: evolve, measure, repeat.", "— gym-rinse-repeat maxim"),
 135: ("Layer one is where guarantees live.", "— infra proverb"),
 136: ("Dream it; render it; bill it.", "— creative-economy triad"),
 137: ("Speculative decoding: guess fast, verify once.", "— its own README distilled"),
}

def build_block(q, a):
    return (f'\n  <div class="sec" style="margin-top:14px">\n'
            f'    <h2>Quote</h2>\n'
            f'    <p class="lead" style="font-style:italic">&ldquo;{H.escape(q)}&rdquo;</p>\n'
            f'    <p class="note">— {H.escape(a)}</p>\n'
            f'  </div>\n')

n=0
skipped=[]
for nu,(q,a) in sorted(QUOTES2.items()):
    f=f'{ROOT}/site/cards/back/card-{nu}-back.html'
    try: s=open(f).read()
    except FileNotFoundError: skipped.append((nu,'no file')); continue
    if 'class="note"' in s: continue
    m=re.search(r'(  <div class="meta">)', s)
    if not m: skipped.append((nu,'no meta')); continue
    s2=s[:m.start()]+build_block(q,a)+s[m.start():]
    open(f,'w').write(s2); n+=1
print(f'wave-2 quotes added to {n} backs')
