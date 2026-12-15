# Category taxonomy — DRAFT for review (14 Dec 2026)

Purpose: group all 139 subnets by type so the future investor site can compare within categories. Basis: live on-chain identity descriptions (126/138 non-empty) + names + prior research. Confidence: **high** = description states it plainly; **mod** = inferred from description with adjacent options; **low** = vague description, guess; **-** = no description, unclassified.

**User rule (14 Dec, v2): do not force subnets into categories.** Categories are loose descriptive tags for browsing/filtering only. Investor comparisons happen ONLY within explicit direct-competitor groups below; subnets outside a group are not ranked against anything. Every assignment is a judgment call — correct me per row. Machine-readable copy: `research/categories.json`.

## Proposed categories

- **compute-infra** (16) — GPU/CPU/cloud marketplaces, tokenized or rented compute, chips, physical infrastructure
- **inference** (12) — Model serving, inference marketplaces/gateways, inference optimization & routing
- **training** (15) — Training, pretraining, fine-tuning, RL, model compression & dataset improvement
- **agents-apps** (13) — AI agents and consumer/enterprise apps (coding, sales, companions, research agents)
- **data-retrieval** (5) — Data collection, search, RAG/memory, tagging & structured data
- **finance** (15) — Trading, forecasting, prediction, market intelligence, DeFi/liquidity
- **science** (6) — Scientific research: weather, math, drug discovery, genomics, simulation. Rule (user, 14 Dec): forecasting/prediction of markets or events is **finance**, not science; domain-science modeling (e.g. SN18 Zeus weather) stays science.
- **security-verification** (8) — Cybersecurity, AI detection, attestation/TEE, verified execution
- **media-gen** (8) — Generative media: video, audio, 3D, CAD, creator content
- **robotics** (5) — Robotics & physical AI (models, datasets, challenges)
- **internet-infra** (4) — Decentralized internet: privacy, comms, bandwidth, browsers
- **education-social** (2) — Education, social, media/PR
- **general-ai** (13) — Foundation/general intelligence research, alignment, NLP, evaluation, solvers
- **unclassified** (16) — Not enough verified information — needs research pass

## Assignments

| SN | Name | Category | Conf | Basis / flag |
|---:|---|---|---|---|
| 0 | Root | root | - | Root network — excluded from categories |
| 1 | Apex | general-ai | low | Competition/marketplace for algorithmic problem-solving; 'general intelligence platform' |
| 2 | DaniLabs | general-ai | low | Vague description ('Distributed Accelerated Neural intelligence') |
| 3 | Teutonic | general-ai | low | 'Coordinated Learning' — vague |
| 4 | Targon | compute-infra | high | Incentivized compute marketplace (TVM) |
| 5 | Hone | training | mod | RLVR: miners solve SWE tasks as verifiable-reward environments |
| 6 | Numinous | finance | high | Forecasting protocol — prediction = finance per user rule |
| 7 | Tensorader | finance | high | AI trading intelligence |
| 8 | Vanta | finance | high | Liquidity & execution engine |
| 9 | iota | training | high | 'Liquid training' |
| 10 | Pareton | inference | high | Intelligence layer for AI inference |
| 11 | TrajectoryRL | training | mod | Agentic RL as a Service |
| 12 | Horde | compute-infra | mod | Dual mechanism: ComputeHorde (validation compute) + FactoryHorde (AI software factories) |
| 13 | Data Universe | data-retrieval | high | Social media scraping |
| 14 | Cacheon | inference | high | Kernel competition for inference speed |
| 15 | ORO | agents-apps | high | AI commerce agents |
| 16 | Unknown | unclassified | - | No description |
| 17 | 404—GEN | media-gen | high | 3D content generation |
| 18 | Zeus | science | high | Weather forecasting |
| 19 | blockmachine | compute-infra | low | 'Self-optimizing infrastructure' — vague |
| 20 | Witness | general-ai | low | Video understanding models — media-adjacent |
| 21 | AdTAO | finance | mod | Ad-impact prediction |
| 22 | Desearch | data-retrieval | high | Decentralized search |
| 23 | Trishool | general-ai | high | AI alignment protocol |
| 24 | ms.computer | compute-infra | low | 'The internet's computer' — vague |
| 25 | UR | internet-infra | high | Privacy protocol |
| 26 | Pocket | agents-apps | high | Personal AI agents with own cloud computer |
| 27 | Komms | internet-infra | high | Communication layer |
| 28 | SayGM | inference | high | Gateway to Claude/GPT/Gemini |
| 29 | hoτfloaτ | inference | high | Inference optimization |
| 30 | Endure Network | finance | mod | Risk intelligence network |
| 31 | rec4ll | data-retrieval | high | RAG & memory API |
| 32 | ItsAI | security-verification | mod | AI text detection |
| 33 | SN33 | unclassified | - | No description |
| 34 | Yugos | inference | mod | Fast decision models for inference |
| 35 | TTedu | education-social | high | Teaching/tutor incentive layer |
| 36 | Weir | compute-infra | high | GPU marketplace with root SSH |
| 37 | Aurelius | general-ai | high | Decentralized AI alignment |
| 38 | ChronoLLM | training | high | Chronologically consistent LLM training |
| 39 | Kokoah | finance | high | Hyperliquid trading |
| 40 | Ralph | training | mod | Model compression to GGUF for phones |
| 41 | Almanac | finance | high | Prediction market research |
| 42 | CADmind | media-gen | mod | Text-to-CAD functional design |
| 43 | Graphite | unclassified | - | No description |
| 44 | Score | general-ai | low | 'Making every camera intelligent' — CV, vague |
| 45 | AlphaRidge.ai | finance | high | Real-time market intelligence |
| 46 | Instant | inference | high | Fast uncensored inference |
| 47 | Optia | unclassified | - | No description |
| 48 | Quantum Compute | compute-infra | high | Quantum computing |
| 49 | Nepher Robotics | robotics | high | Simulation-first robotics |
| 50 | Synth | finance | high | Financial market predictive intelligence |
| 51 | lium.io | compute-infra | high | Agent-first GPU cloud |
| 52 | Dojo | unclassified | - | No description |
| 53 | engy | inference | high | Verified inference for frontier OPEN models on consumer GPUs; in llm-inference-serving group |
| 54 | Yanez | security-verification | mod | Humanhood/presence detection |
| 55 | NIOME | science | high | Synthetic genomics |
| 56 | Gradients | training | mod | AutoML platform |
| 57 | Roa | agents-apps | low | 'Utopian Republic State of AI agents' — vague |
| 58 | Attune | robotics | high | Adaptive robot intelligence |
| 59 | Unknown | unclassified | - | No description |
| 60 | Bitsec.ai | security-verification | high | Exploit finding in codebases |
| 61 | RedTeam | security-verification | high | Cybersecurity competitions |
| 62 | Ridges | agents-apps | high | Software engineering agents |
| 63 | Enigma | unclassified | low | 'Breaking today to build tomorrow' — vague |
| 64 | Chutes | compute-infra | high | Serverless AI compute + confidential compute: inference API, container/VM deployment, TEE enclaves; partners incl. SayGM, bitts |
| 65 | True Performance Network | training | mod | Model compression & optimization |
| 66 | conjectures | science | high | Mathematical conjectures |
| 67 | Harnyx | agents-apps | mod | Deep research swarm — data-adjacent |
| 68 | NOVA | science | high | Drug discovery |
| 69 | Herald | education-social | mod | Mainstream media via PR firms |
| 70 | Fugal | inference | mod | LLM router competition |
| 71 | Leadpoet | agents-apps | high | AI for sales teams |
| 72 | coldev | agents-apps | mod | Collaborative development — vague |
| 73 | Elenost | general-ai | low | Evaluating visual AI — verification-adjacent |
| 74 | Gittensor | agents-apps | high | Autonomous software development |
| 75 | Hippius | compute-infra | mod | Blockchain-backed cloud: storage/VMs/apps |
| 76 | Ormas | agents-apps | mod | Outcomes API for coding work |
| 77 | Liquidity | finance | high | External-chain liquidity provision |
| 78 | Sentinel | security-verification | high | TEE-attested MCP servers |
| 79 | MVTRX | finance | high | dTAO exchange |
| 80 | OpenRoboto | robotics | high | Robotics models + egocentric data |
| 81 | Reliquary | training | mod | 'The RL layer of Bittensor' — vague |
| 82 | Noah | unclassified | - | No description |
| 83 | CliqueAI | general-ai | low | Maximum clique solver — optimization |
| 84 | Soren | media-gen | high | Audio AI: speech, music |
| 85 | Vidaio | media-gen | high | Video processing |
| 86 | OnSale | unclassified | - | Listed for sale on-chain |
| 87 | Provenonce | security-verification | mod | Verified agentic execution / Proof of Assurance |
| 88 | Investing | finance | high | Decentralized AUM |
| 89 | InfiniteQuant | finance | high | Trading signals |
| 90 | KubeTEE | security-verification | mod | Confidential computing TEE K8s |
| 91 | cascade | general-ai | low | Time-series foundation models — finance-adjacent |
| 92 | REAX | inference | mod | Verified decision-model inference |
| 93 | Bitcast | media-gen | mod | Creators economy — social-adjacent |
| 94 | Cathedral | compute-infra | mod | CPU sandboxes for RL — training-adjacent |
| 95 | Actual | compute-infra | high | Decentralized inference network: miners run machines (scored on latency/hardware/geo); consumers buy inference via api.actual.inc; grouped with compute-networks |
| 96 | Verathos | security-verification | mod | Verified AI inference & training |
| 97 | Ingot | training | mod | Small open models — compression-adjacent |
| 98 | NeverPlayAlone | agents-apps | high | AI companions |
| 99 | Axonry | training | high | Decentralized training |
| 100 | Cortex | general-ai | high | Open frontier AI / autonomous research |
| 101 | Tag101 | data-retrieval | mod | Social post tagging — data-labeling |
| 102 | ConnitoAI | training | mod | Expert modules aggregated into systems |
| 103 | Terza Inference | inference | high | Inference marketplace |
| 104 | TAOstatus | finance | mod | Predictive intelligence for Bittensor |
| 105 | Beam | internet-infra | high | Decentralized bandwidth |
| 106 | Nodexo | compute-infra | high | Tokenized AI compute |
| 107 | Minos | science | high | Genomics foundation layer |
| 108 | ChipForge | compute-infra | high | Decentralized chip design |
| 109 | Unknown | unclassified | - | No description |
| 110 | Green Compute | compute-infra | mod | Inference hardware, green energy |
| 111 | Claims | data-retrieval | mod | Scientific literature claim-evidence graph — science-adjacent |
| 112 | THOR | robotics | high | Open source robotics |
| 113 | Elo | internet-infra | mod | Browser for AI agents — agents-adjacent |
| 114 | bitts.io | agents-apps | high | bitts personal AI agent team (researched 14 Dec) |
| 115 | MoirAI | media-gen | high | AIGC harness for creators |
| 116 | Carbon | science | high | ML for engineering simulations |
| 117 | everyframe.studio | media-gen | high | Frame-level video craft |
| 118 | HeyDitto | agents-apps | high | One agent that runs everything |
| 119 | CapabilityForge Next | training | high | Traceable training-data improvements |
| 120 | Affine | unclassified | low | 'Reason Mining' — vague |
| 121 | sundae_bar | agents-apps | mod | Enterprise AI solutions platform |
| 122 | CookingTAO | unclassified | low | 'Democratizing Bittensor Mining' — meta/tooling |
| 123 | MANTIS | finance | high | Prediction/signals: price direction, volatility, quantile paths, funding ranking (bittensor.ai) |
| 124 | Swarm | unclassified | - | No description |
| 125 | Refinery | training | high | Pretraining algorithm improvement |
| 126 | Attelier | media-gen | high | Generative video platform |
| 127 | Zils | training | mod | Small decision models — inference-adjacent |
| 128 | ByteLeap | compute-infra | low | 'Cloud & Blockchain' — vague |
| 129 | Microtensor | training | mod | Task-specific fine-tuned models — inference-adjacent |
| 130 | Atlas | compute-infra | high | Dedicated-core CPU servers |
| 131 | Unidroid | robotics | high | Robotics datasets + post-training challenges |
| 132 | kitani | general-ai | mod | Uncensored language models |
| 133 | signet | general-ai | mod | Translation with nuance — NLP app |
| 134 | Unknown | unclassified | - | No description |
| 135 | Layer 1 | compute-infra | low | 'Physical layer of Bittensor' — vague |
| 136 | Unknown | unclassified | - | No description |
| 137 | Prexon AI | inference | mod | Draft heads for speculative decoding — training-adjacent |
| 138 | Unknown | unclassified | - | No description |

## Direct-competitor comparison groups (proposed — the only comparisons the site should make)

- **compute-networks**: SN4 Targon, SN36 Weir, SN51 lium, SN95 Actual, SN64 Chutes. Two-sided compute businesses — miners provide capacity, consumers buy service. Targon/Weir/lium rent GPU compute; Actual sells inference service (tokens) from miners' machines (validators score miners on latency/hardware/geo — SubnetEdge). Chutes (SN64, Rayon Labs) is the broadest: inference API + serverless container deployment + confidential compute (ChutesVMs in Intel TDX/AMD SEV-SNP enclaves, attestation, encrypted TEE inference); partners incl. SayGM and bitts — integration-graph edges. Straddles security-verification.
- **llm-inference-serving**: SN28 SayGM, SN53 engy, SN46 Instant, SN103 Terza. Competing routes to LLM inference via miners — SayGM routes to closed frontier models (Claude/GPT/Gemini); engy serves verified frontier OPEN models on consumer GPUs (cryptographic proof the model you paid for produced the output); Instant = fast uncensored inference; Terza = inference marketplace. Same customer need, different trust models. SN95 Actual moved to compute-networks per user decision (14 Dec). SN10 Pareton still a candidate pending verification.
- **inference-efficiency-research**: SN14 Cacheon, SN29 hoτfloaτ, SN137 Prexon AI, SN65 True Performance Network, SN40 Ralph. Cacheon (kernels), hoτfloaτ (inference optimization), Prexon (speculative decoding), True Performance (compression), Ralph (GGUF compression) — competing approaches to cheaper/faster inference.
- **small-efficient-models**: SN34 Yugos, SN127 Zils, SN129 Microtensor. Yugos, Zils, Microtensor — all train small/fast models to replace expensive LLM calls. SN97 Ingot adjacent (vague).
- **trading-signals**: SN7 Tensorader, SN45 AlphaRidge.ai, SN50 Synth, SN89 InfiniteQuant, SN123 MANTIS. Tensorader, AlphaRidge, Synth, InfiniteQuant, MANTIS — trading intelligence/signals for markets.
- **prediction-forecasting**: SN6 Numinous, SN41 Almanac, SN104 TAOstatus. Numinous, Almanac, TAOstatus — forecasting/prediction protocols (finance per user rule).
- **generative-video**: SN85 Vidaio, SN126 Attelier, SN117 everyframe.studio. Vidaio, Attelier, everyframe — generative video platforms.
- **genomics**: SN55 NIOME, SN107 Minos. NIOME (synthetic genomics), Minos (genomics foundation layer).
- **ai-alignment**: SN23 Trishool, SN37 Aurelius. Trishool, Aurelius — both decentralized AI alignment protocols.
- **coding-agents**: SN62 Ridges, SN74 Gittensor, SN76 Ormas. Ridges, Gittensor, Ormas — software-engineering agents / coding-work APIs. SN5 Hone adjacent (RLVR training environments).

Deliberately NOT grouped: robotics (49,58,80,112,131): different angles (simulation, datasets, open hw) — not direct competitors; search/data (13,22,31): no two do the same thing; security (60,61,78,54,87,90,96): exploit-finding vs red-team comps vs TEE attestation — different products; everything in 'unclassified': left as-is.

## Open questions for you

1. **Category granularity** — 14 top-level categories. Too many/few? Merge `internet-infra` into `compute-infra`? Split `general-ai` (it's a grab-bag: alignment, CV, solvers, translation)?
2. **Multi-category subnets** — several straddle two types (SN12 Horde, SN64 Chutes, SN94 Cathedral, SN113 Elo, SN137 Prexon). Keep single primary category + note, or allow tags?
3. **The 16 unclassified** — SN16, 33, 43, 47, 52, 59, 82, 86 (for sale), 109, 120, 122, 124, 134, 136, 138 + low-conf guesses SN63, 128, 135. Want a research pass (repos/AskLinus) on these, or leave as 'unclassified' on the site?
4. **Root (SN0)** — excluded from categories; confirm.
5. Once you approve/adjust, I'll fold categories into every profile + the JSON data layer, then we can talk site build.
