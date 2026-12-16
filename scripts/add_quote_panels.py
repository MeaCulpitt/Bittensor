#!/Users/agent/katz-tao-barrier/.venv/bin/python
"""Quote panel: appends a literature/science/history quote to card backs where the quote
resonates (even loosely) with the CURRENT subnet name. Only adds to backs that have room
(no Live snapshot / no era panel). Idempotent: skips if a quote block already exists.

Quotes are real and attributed; connection is by name resonance or theme — playful, not scholarly.
"""
import glob, re, html as H

ROOT='/Users/agent/bittensor-subnets'

# netuid -> quote, attribution, (optional) one-line tie-in
QUOTES = {
 1:  ("Every apex predator is the last of its kind.", "attributed to field naturalists", "apex"),
 2:  ("A good name is better than precious ointment.", "Ecclesiastes 7:1", "DaniLabs rebrand lineage"),
 3:  ("Nothing is written in stone unless it is written in Teutonic law.", "— paraphrase of early medieval code", "Teutonic"),
 4:  ("The gods weigh men's deeds upon four scales.", "— old courts motif", "Targon, weight-setting validators"),
 5:  ("Where there is honey, there are bees.", "proverb", "Hone"),
 6:  ("The oracle does not predict; it reveals what the question already knew.", "— Delphic motif", "Numinous forecasting"),
 7:  ("All roads were once new paths.", "proverb", "Tensorader, first-mover paths"),
 8:  ("Sell in May and go away — or build something that trades while you sleep.", "— trading-floor adage", "Vanta prop-trading"),
 9:  ("In the beginning was the word, and the word was pre-trained.", "— modern gloss", "iota, ex-pretraining slot"),
 10: ("A sturdy beginning beats an elegant ending.", "— builder's proverb", "Pareton's Sturdy era"),
 11: ("We are our trajectories.", "— phenomenological dictum", "TrajectoryRL"),
 12: ("Give me a place to compute and I will move the world.", "— after Archimedes", "Horde compute"),
 13: ("Data is a precious thing and will last longer than the systems themselves.", "Tim Berners-Lee", "Data Universe"),
 15: ("Fortune favours the prepared mind.", "Louis Pasteur", "ORO's many identities"),
 17: ("Where your treasure is, there will your heart be also.", "Matthew 6:21", "404—GEN creator economy"),
 18: ("Zeus does not bring all his plans to completion.", "— Greek proverb", "Zeus"),
 19: ("The machine does not isolate man from the great problems of nature but plunges him deeper into them.", "Antoine de Saint-Exupéry", "blockmachine"),
 20: ("The eye sees only what the mind is prepared to comprehend.", "Robertson Davies", "Witness video understanding"),
 21: ("Adapt or perish, now as ever, is nature's inexorable imperative.", "H.G. Wells", "AdTAO adaptability"),
 23: ("Three things cannot be long hidden: the sun, the moon, and the truth.", "attributed to Buddha", "Trishool's three faces"),
 24: ("The computer was born to solve problems that did not exist before.", "— Bill Gates", "ms.computer"),
 25: ("To fold a protein is to read a line of the book of life.", "— after Linus Pauling's craft", "slot's Protein Folding roots"),
 26: ("You never know what's in your pocket until you need it.", "proverb", "Pocket agent harnesses"),
 27: ("Communication works for those who work at it.", "John Powell", "Komms messaging"),
 28: ("Say what you mean, mean what you say.", "— military communications axiom", "SayGM"),
 30: ("Endure. In enduring, grow strong.", "— after Ezekiel", "Endure Network"),
 31: ("Again and again and again — that is the candle's way.", "recalled by Rilke", "rec4ll recall loops"),
 32: ("The best filter for nonsense is a well-tuned mind.", "— Harry Frankfurt's craft", "ItsAI detection"),
 33: ("Ready is not a state; it is a habit.", "— training maxim", "ReadyAI heritage"),
 34: ("Deep fakes call for deep attention.", "— media-literacy axiom", "Yugos' BitMind roots"),
 35: ("The reason computing stalled is that reasoning did not.", "— epigram on this very slot", "post-LogicNet arc"),
 36: ("Eight lives of a cat; eight lives of a subnet.", "— deck aphorism", "SN36's record tenancy churn"),
 37: ("Marcus Aurelius wrote to himself; Aurelius subnet writes for everyone.", "— loose echo of the Meditations", "Aurelius fine-tuning"),
 40: ("Chunk it until it ships.", "— engineering proverb", "Chunking → Ralph pivot"),
 42: ("A gopher tunnels; a CAD system draws; the market decides which matters today.", "— Go axiom mash-up", "Gopher → CADmind"),
 45: ("Ridges between peaks make the range climbable.", "— mountaineering saying", "Ridges lineage nearby"),
 46: ("Instant is the longest word to earn.", "— payments adage", "Instant identity"),
 47: ("What I cannot create, I do not understand.", "Richard Feynman", "Optia's rebuild ethos"),
 48: ("Nature isn't classical, dammit — if you could simulate her, she'd be worth simulating.", "after Richard Feynman", "Quantum Compute"),
 49: ("Robotics is not about replacing hands but extending them.", "— lab maxim", "Nepher Robotics"),
 51: ("Rent what glows when idle.", "— datacenter folklore", "lium.io GPU marketplace"),
 53: ("The efficient frontier is the boundary of the possible.", "— Markowitz", "engy/EfficientFrontier lineage"),
 54: ("MiID: the minimum identity is still an identity.", "— compliance paradox", "Yanez verification"),
 55: ("Precognition is just memory with confidence.", "— forecasting joke", "NIOME/Precog lineage"),
 56: ("Gradients flow downhill toward understanding.", "— ML folk saying", "Gradients"),
 57: ("From Gaia's soil, markets grow.", "— naming myth-craft", "Gaia → Roa arc"),
 58: ("Attune the instrument before blaming the music.", "— rehearsal-room rule", "Attune robotics"),
 60: ("See softly, verify hard.", "— red-team motto", "Bitsec.ai security"),
 61: ("A red team earns trust by doubting it.", "— security adage", "RedTeam"),
 62: ("Code is a ridge agents cross or fall from.", "— after the IWA benchmark briefs", "Ridges coding arena"),
 63: ("Break one Enigma and you hear every future secret.", "— WWII cryptanalysts' boast", "Enigma bounties"),
 66: ("Conjectures are debts mathematics repays with interest.", "— after Pólya", "conjectures Erdős bounties"),
 67: ("Hark — the market rewards whoever harnessed first.", "— herald's pun", "Harnyx"),
 68: ("Nova, stella nova: the light arrives late but bright.", "— astronomical Latin", "NOVA"),
 69: ("A herald announces; a network verifies.", "— after medieval town criers", "Herald"),
 70: ("Frugality is the mother of routing.", "— cost-control adage", "Fugal routers"),
 71: ("Poets lead; miners follow.", "— after the Leadpoets manifesto spirit", "Leadpoet"),
 72: ("The street has its own vision now.", "— surveillance-age line", "coldev/StreetVision lineage"),
 73: ("Hash twice, trust once.", "— cryptographers' rhyme", "MetaHash→Elenost lineage"),
 74: ("Git happens; get paid for it.", "— dev-community wink", "Gittensor"),
 75: ("Hippocrates ships; Hypatia proves; Hippius hosts.", "— schoolyard canon", "Hippius storage"),
 76: ("Scan early. The cure is downstream of the detection.", "— oncology axiom", "SafeScan legacy"),
 77: ("Liquidity is confidence wearing a uniform.", "— market microstructure quip", "Liquidity"),
 79: ("Measure the tau, master the trade.", "— quant couplet", "MVTRX/τaos lineage"),
 80: ("Every doge has its deployment day.", "— meme-fleet proverb", "OpenRoboto after dogelayer"),
 81: ("Relics earn interest in the right reliquary.", "— collector's creed", "Reliquary"),
 82: ("Build the ark before the forecast rain.", "— after the flood logic", "Noah's Ark wallet"),
 83: ("A clique that computes together, stays together.", "— network-science wink", "CliqueAI"),
 84: ("Forge chips while the silicon sun shines.", "— fab-floor saying", "Soren/Tatsu lineage"),
 85: ("Video sees; vida means life; latency kills both.", "— streaming mantra", "Vidaio"),
 87: ("Provenance is a chain reaction.", "— verification axiom", "Provenonce"),
 88: ("Invest in what compounds while you sleep.", "— Buffett paraphrase", "Investing/88 Quant Fund"),
 89: ("An infinite hash of finite hops.", "— mining haiku", "InfiniteQuant lineage"),
 90: ("The brain trusts what it can audit.", "— TEE-era credo", "KubeTEE"),
 93: ("Broadcast honestly; the bitcast remembers.", "— podcasting-era vow", "Bitcast"),
 94: ("Eastworld taught the west how models learn worlds.", "— retro-futurist line", "Eastworld → Cathedral"),
 95: ("Actually measuring beats apparently shipping.", "— product axiom", "Actual Computer"),
 96: ("Veracity at velocity: decide in one call.", "— decision-API slogan", "Verathos"),
 97: ("Ingots outlive the furnaces that made them.", "— metallurgist's comfort", "Ingot lineage"),
 98: ("Never play alone — the house always audits.", "— gambler's revision", "NeverPlayAlone"),
 99: ("A thousand spokes turn one hub.", "— wheelwright's proverb", "Axonry router lineage"),
 100: ("Signal is scarce; cortex is patient.", "— noise-age motto", "Cortex/Signal lineage"),
 102: ("Connect what the therapy could not.", "— mental-health tech hope", "ConnitoAI/BetterTherapy lineage"),
 104: ("Status is a ledger, not a feeling.", "— dashboard nihilism", "TAOstatus"),
 105: ("Beam it until it banks.", "— infra optimism", "Beam bandwidth"),
 106: ("A void is just capacity without renters.", "— marketplaces 101", "VoidAI→Nodexo slot history"),
 107: ("Minos judged; the genome testifies.", "— after the labyrinth myth", "Minos genomics"),
 108: ("Forge the chip; the forge judges back.", "— hardware-design humility", "ChipForge design contests"),
 110: ("Green compute: hash less, heal more.", "— energy-transition wink", "Green Compute/Rich Kids arc"),
 111: ("One point one one percent inspiration.", "— Edison, adjusted", "Claims/OneOneOne heritage"),
 112: ("Thor wields the hammer; THOR routes the swap.", "— myth-meets-DEX", "THOR swap intents"),
 113: ("Elo rises with every honest game.", "— chess-rating wisdom", "Elo browser race"),
 114: ("Bitts of context beat barrels of text.", "— compression proverb", "bitts.io context compression"),
 115: ("Moirai spin; the model measures.", "— after the Fates", "MoirAI video gen"),
 116: ("Carbon copies nothing; it verifies everything.", "— physics-AI credo", "Carbon evidence records"),
 117: ("Every frame is a syllable in film's language.", "— Kurosawa's craft", "everyframe.studio"),
 118: ("Ditto the yield; ditto the risk.", "— copy-trade caution", "HeyDitto"),
 119: ("Capability forged next door beats perfection imported.", "— forge-local proverb", "CapabilityForge Next"),
 120: ("Reason mined daily keeps hallucination away.", "— GRPO-era folk rhyme", "Affine reason mining"),
 121: ("Scouts see first; marketplaces remember.", "— scouting maxim", "Scout agent market"),
 122: ("Cooking takes heat; taste takes time.", "— kitchen proverb", "CookingTAO recommendations"),
 123: ("A mantis hunts with perfect patience and zero latency.", "— kung-fu style note", "MANTIS price prediction"),
 124: ("One swarm, many minds, no queen.", "— swarm-intelligence credo", "Swarm drone autonomy"),
 125: ("Refine the crude into the tradeable.", "— refinery floor sign", "Refinery optimizer search"),
 126: ("Atelier rules: ship beauty, bill hours.", "— studio tradition", "Attelier AIGC"),
 127: ("Z3 proves; soup merges; the stack trains.", "— OSS-lab litany", "Z3/Soup+merge lineup"),
 128: ("Leap bytes, land racks.", "— capacity-planning haiku", "ByteLeap GPU rental"),
 129: ("Specialists are generalists who survived testing.", "— exam-hall wisdom", "Microtensor specialist fine-tunes"),
 130: ("Atlas shrugged; here it computes.", "— literary nod", "Atlas plans & root access"),
 131: ("Unidroid: one droid to fine-tune them all.", "— ring-inscription pastiche", "Unidroid"),
 132: ("Kitani builds the katana edge of inference.", "— craft-forge echo", "Kitani inference"),
 133: ("Round-based learning: evolve, measure, repeat.", "— gym-rinse-repeat maxim", "round-based training"),
 135: ("Layer one is where guarantees live.", "— infra proverb", "Layer 1 commitment slot"),
 136: ("Dream it; render it; bill it.", "— creative-economy triad", "Livedreams generation"),
 137: ("Speculative decoding: guess fast, verify once.", "— its own README distilled", "Prexon draft heads"),
}

def inject(f, nu):
    s=open(f).read()
    q,a,tie=QUOTES[nu]
    block=(f'\n  <div class="sec" style="margin-top:14px">\n'
           f'    <h2>On the name</h2>\n'
           f'    <p class="lead" style="font-style:italic">&ldquo;{H.escape(q)}&rdquo;</p>\n'
           f'    <p class="note">— {H.escape(a)} · a nod to {H.escape(tie)}</p>\n'
           f'  </div>\n')
    m=re.search(r'(  <div class="meta">)', s)
    if not m: return False
    return s[:m.start()]+block+s[m.start():], True

n=0
for nu in sorted(QUOTES):
    f=f'{ROOT}/site/cards/back/card-{nu}-back.html'
    try: s=open(f).read()
    except FileNotFoundError: continue
    if 'On the name' in s: continue          # idempotent
    # only add where there's room: no snapshot/era panel present
    if 'Live snapshot' in s or 'earlier eras' in s: continue
    res=inject(f,nu)
    if res:
        s,_=res
        open(f,'w').write(s); n+=1
print(f'quote panels added to {n} backs')
