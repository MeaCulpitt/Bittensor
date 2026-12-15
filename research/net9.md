# Subnet 9: iota


> Chain repo update (14 Dec 2026): chain-registered github repo is now `https://github.com/macrocosm-os/iota` (profile body below still analyses an earlier generation / older repo). live_names.json unaffected.
> Registry name was `Pretraining` — updated to live chain name `iota`.
> Operator: **Macrocosmos** (macrocosmos.ai; company X @MacrocosmosAI, subnet X @IOTA_SN9) — not "MacroCosm".

## One-liner
Owner describes it as: Bringing liquid training to the world [1]
## Product / service
(from https://github.com/macrocosm-os/pretraining README):
Bittensor Pretrain Subnet <!-- omit in toc -- !Discord Chathttps://img.shields.io/discord/308323056592486420.svghttps://discord.gg/bittensor !License: MIThttps://img.shields.io/badge/License-MIT-yellow.svghttps://opensource.org/licenses/MIT --- Leaderboardhttps://www.macrocosmos.ai/sn9 • Discordhttps://discord.gg/bittensor • Networkhttps://taostats.io/subnets/netuid-9/ • Researchhttps://bittensor.com/whitepaper </div --- Introduction The following documentation assumes you are familiar with basi

> **Owner-published live identity description:** Bringing liquid training to the world [1]

## Product / service (verified 15 Dec 2026) [3][4]
**IOTA** (Incentivized Orchestrated Training Architecture) — disaggregated pretraining infrastructure ("liquid training"): pools scattered, underused compute into unified training capacity. Registered 2023-10-14 (TMC detail endpoint) [5].
- **IOTA SDK** — self-directed training on the pooled network; drop-in replacement for your distributed backend (`backend="iota"`) [6]
- **Train with IOTA** — managed training service ("Plan the run with our research team") [6]
- **Training at Home (TAH)** — community program built on IOTA; contribute everyday devices [7]
- **IOTA Dashboard** — live training-run tracking + leaderboard (macrocosmos.ai/sn9) [6]
- Company stack also includes **Liquid Compute** (preemptible GPU cloud, idle GPUs at 0.2× reserved rate) — adjacent product, not the subnet itself [6]
- Current live run: **Orion-16B** ("Project Orion") — 16B-parameter model training since 27 Jul 2026 across three continents on RTX 4090/5090s, with Green Compute and Targon support [8]. Repo README still says "1.5B / 3 layers" — stale relative to the live run [4]
- **Dec 8, 2026**: NVIDIA Confidential Computing (TEE) support added to the IOTA platform for pre-training + upcoming product release [5]
- **ResBM** — architecture purpose-built for distributed low-bandwidth pipeline-parallel training, "powering IOTA and Training at Home since its inception"; full paper published [5]
- Technical paper: arXiv 2507.17766 / macrocosmos.ai/research/iota_primer.pdf [4]

## How it works (from repo README + paper [4])
- Orchestrator distributes model layers across heterogeneous miners and streams activations between them; shared S3 bucket stores activations and layer weights
- Miners compete to process activations; periodically upload local weights and merge via a Butterfly All-Reduce variant
- Validators spot-check miners to ensure work was performed as required

## Token flow
(emissions, registration cost — needs taostats key)
- **Market cap (TMC table, 15 Dec 2026 harvest, block 9,725,627):** 133,491 τ ≈ $19.84M at TAO/USD $148.6565; price × circulating-supply cross-check matches to the τ. [9]


- **Live snapshot (Taostats, 2026-12-14 04:24:48 UTC; block 9718165):** iota price 0.02587137 TAO/ι; market cap ≈144,708.97 TAO (≈$21,511,928, using TAO/USD $148.6565); pool reserves 56,497.49 TAO + 2,183,784.01 α; 24h volume 6,501.51 TAO; emission share 2.8968% (≈104.286 TAO/day). [1][2]

## Maturity signals
- Live chain entry confirmed (taostats page payload, 13 Dec 2026)


## Socials & governance (Magellan mindmap (source map updated 20261129))
- Owner: doxxed
- Github
- github.com/macrocosm-os/IOTA
- www.linkedin.com/company/macrocosmosai/
- Metagraph
- taostats.io/subnets/9/metagraph
- Linkedin
- www.linkedin.com/company/macrocosmosai/
- website
- X account
- Discord Macrocosmos
- discord.com/channels/1238450997848707082/1238453047848599562
- Discord Bittensor SN9
- discord.com/channels/799672011265015819/1162768567821930597
- Telegram Macrocosmos


## Links (chain-registered via taostats)
- GitHub: https://github.com/macrocosm-os/iota
- Website: https://iota.macrocosmos.ai/
- Discord: https://discord.gg/adsQPnFRY

## Sources & confidence
- live_names.json (chain-derived) | registry: yes
- Live market/emission snapshot: Taostats subnet table at 2026-12-14 04:24:48 UTC, block 9718165; USD value is an estimate using the contemporaneous TAO spot reference.[1][2]
- Owner-published live identity description is a project claim, not independent proof of service performance.[1]

## Sources

[1] https://taostats.io/subnets — Taostats live subnet table and on-chain payload
[2] https://taostats.io — Taostats TAO/USD market snapshot
[3] https://iota.macrocosmos.ai/ — product site, fetched 15 Dec 2026
[4] https://github.com/macrocosm-os/iota — repo README; paper arXiv 2507.17766
[5] https://api.taomarketcap.com/internal/v1/subnets/9/ — registered_at 2023-10-14T15:06:24Z (secondary source); NVIDIA TEE + ResBM posts via https://x.com/IOTA_SN9 and https://x.com/MacrocosmosAI (web_search, 15 Dec 2026)
[6] https://www.macrocosmos.ai/ — company site + product stack (Liquid Compute, IOTA SDK, managed runs), fetched 15 Dec 2026
[7] https://docs.macrocosmos.ai/product-and-services/tah — Training at Home
[8] https://www.tao.media/macrocosmos-test-iota-with-16b-parameter-internet-training-run/ — Orion-16B run, 29 Jul 2026; founding engineer Brian McCrindle quoted
[9] https://api.taomarketcap.com/internal/v1/subnets/table/ — 15 Dec 2026 harvest (block 9,725,627): marketcap field (secondary source)