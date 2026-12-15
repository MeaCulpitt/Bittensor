# Subnet 53: engy

> Registry name was `Efficient Frontier` — updated to live chain name `engy`.
> Operator: **hanlin.ai** (engy.ai; repo org `hanlinai`; contact ning@engy.ai / support@engy.ai; no X account published on the site). Company name per taoscale + subnetradar (secondary); engy.ai itself publishes no company name.
> Note (taoscale, secondary): netuid 53 previously hosted a different project, EfficientFrontier; engy is a separate effort with its own team and code (repo created Jul 2026).

## One-liner
Owner describes it as: Verified inference for frontier open models. [1]
Site slogan: “The energy grid for an AI-native world.” [6]
## Product / service (verified 15 Dec 2026)
> **Owner-published live identity description:** Verified inference for frontier open models. [1]

- **Gateway API** (api.engy.ai) — speaks OpenAI Chat Completions AND Anthropic Messages; drop-in base-URL change so SDKs, agents, tools and streaming keep working; prepaid balance; zero data retention; prompt-prefix-affinity routing. Cursor, Codex, Claude Code, Hermes and OpenClaw connect directly with no adapter. [4][6][8]
- **Verified inference** — every response carries a TOPLOC activation fingerprint (compact locality-sensitive commitment, zero extra GPU cost, no TTFT/throughput overhead); a sampled GEMM-recompute audit (auditor re-derives challenged matmuls against pinned weights on CPU) is rolling out on top. Model weights + quantization pinned by published Merkle roots, recomputable from public checkpoints. No TEEs/trusted hardware — “the proof pins the math, not the machine”. Audits return pass / cheat / unproven; only `cheat` costs a miner. [3][5][7]
- **Open GPU network** — SOTA open models served on consumer GPUs (reference setup: Qwen3.6-35B-A3B in FP8 on 4× RTX 4090) by a permissionless miner fleet beside engy's first-party cluster; DeepSeek V4.1 Flash 1214 live per site banner (Dec 2026). [6][7]
- **Pricing stance** — “well below the model developers' own API prices” (owner claim, no published figures on the homepage). [6][7]
- **Buyer experience** — buyers never see the subnet: gateway handles auth, billing, routing, and admits only miners that passed probe traffic. [8]

## How it works
- Miners do: run an sglang serve with the pinned checkpoint on local disk plus a small client that dials OUT to engy's gateway (no inbound port); declare max concurrency (min 8); post collateral to register. New miners first receive synthetic "probe" requests — reliability, latency limits and TOPLOC fingerprint match against the official model — before any paid traffic; degraded servers are pulled within ~1 min and must re-qualify. Every completion carries the TOPLOC proof, teed off the response path and verified out-of-band. [3][7][8]
- Validators score by: "weightless" CPU-only validators fetch engy's master-signed epoch result, recompute sha256(result_json), check it equals the payload digest and verify the sr25519 signature over `engy-sn53:epoch:v1:<netuid>:<epoch>:<digest>`, then set that weight vector on chain (never the display-only `weights` field). Raw per-miner aggregates behind every digest are public, so any operator can recompute a closed epoch and falsify a bad result. [3][5]
- Scoring: weekly epochs. 80% baseline pool pays enrolled servers in chosen hardware classes for uptime sampled every 5 min; 20% rewards paid buyer traffic at engy-set per-model rates, gated on ≥99% success, first-token + per-token latency limits, and cheat rate ≤1%. A budget with nothing billed goes entirely to the owner hotkey — only paid work scores. [7][8]
- On-chain params (TMC detail, block 9,726,382): 1 mechanism, tempo 360, commit-reveal weights on, max 256 uids / 64 validators, burn 0.25 τ/block (×1.26 increase mult, half-life 360 blocks). [9]

## Token flow
(emissions, registration cost — needs taostats key)
- **Market cap (TMC table, 15 Dec 2026 harvest, block 9,725,627):** 176,602 τ ≈ $26.25M at TAO/USD $148.6565; price × circulating-supply cross-check matches to the τ. Newer TMC detail (block 9,726,382, same day): 179,935 τ ≈ $26.75M — price moved within the day; card carries the table harvest for set consistency. Emission: chain snapshot 14 Dec 3.6868% vs TMC 15 Dec 3.901% (Δ0.21pp, within the 0.3pp tolerance). [9][10]


- **Live snapshot (Taostats, 2026-12-14 04:24:48 UTC; block 9718165):** engy price 0.03121930 TAO/ب; market cap ≈191,667.15 TAO (≈$28,492,568, using TAO/USD $148.6565); pool reserves 38,546.16 TAO + 1,234,690.24 α; 24h volume 3,506.27 TAO; emission share 3.6868% (≈132.725 TAO/day). [1][2]

## Maturity signals
- Live chain entry confirmed (taostats page payload, 13 Dec 2026)
- Registered 6 Nov 2024 (block 4,203,869); first emission block 5,228,683 ≈ 27 Mar 2025 [9]
- Repo created Jul 2026; owner states it is a live product with paying buyers, and only paid traffic scores (owner claim) [4]
- Chain scale (taostats MCP, 15 Dec 2026, block 9,726,377): 256 registered neurons; 12 miners earning incentives; 14 validators earning dividends; 0 immune; 95.05 τ/day total miner earnings; top miner 27.54 τ/day [11]
- Development activity: 41 commits/30d, 62/90d (TMC) [10]
- Market-cap rank #5 network-wide (TMC, 15 Dec 2026) [9]
- ~661.75 TAO buyback + permanent burn reported 21 Nov 2026 — third-party account, "reportedly", unverified [12]
- Price momentum (TMC 15 Dec): +1.1% 24h, +2.9% 7d, +11.8% 30d; no deregistration risk flag [10]


## Links (chain-registered via taostats)
- GitHub: https://github.com/hanlinai/engy
- Website: https://engy.ai
- Docs: https://engy.ai/docs · Gateway: https://api.engy.ai · Chat: https://chat.engy.ai
- Discord: https://discord.com/invite/ZgjS3XyRMB (linked from engy.ai footer)
- Contact: ning@engy.ai (chain identity) · support@engy.ai (site)

## Sources & confidence
- live_names.json (chain-derived) | registry: yes
- Live market/emission snapshot: Taostats subnet table at 2026-12-14 04:24:48 UTC, block 9718165; USD value is an estimate using the contemporaneous TAO spot reference.[1][2]
- Owner-published live identity description is a project claim, not independent proof of service performance.[1]

## Sources

[1] https://taostats.io/subnets — Taostats live subnet table and on-chain payload
[2] https://taostats.io — Taostats TAO/USD market snapshot
[3] https://github.com/hanlinai/engy — README (fetched 15 Dec 2026): verification design, digest/signature checks
[4] https://github.com/hanlinai/engy/blob/main/docs/ANNOUNCEMENT.md — "live inference product with paying buyers", "only paid work scores", gateway API surfaces
[5] https://github.com/hanlinai/engy/blob/main/docs/SN53_ONE_PAGER.md — players, proof, scoring, emissions, gateway routing
[6] https://engy.ai/ — homepage, slogan, product claims, DeepSeek banner (fetched 15 Dec 2026)
[7] https://taoscale.com/blog/subnets/engy-sn53 — secondary; company hanlin.ai; netuid-53 history (formerly EfficientFrontier); epoch/hardware-class design; FP8-vs-INT4 catch test
[8] https://subnetradar.com/research/subnets/53 — secondary; gateway auth/billing/routing, probe traffic, epoch gates
[9] https://api.taomarketcap.com/internal/v1/subnets/53/ — fetched 15 Dec 2026 (block 9,726,382): registered_at 2024-11-06T03:34:48Z, identity v3, market-cap rank 5, on-chain params
[10] https://api.taomarketcap.com/internal/v1/subnets/table/ — 15 Dec 2026 harvest (block 9,725,627): marketcap 176,602 τ, emission 3.901%, commits, momentum
[11] taostats MCP getSubnetNeurons(53), block 9,726,377, 15 Dec 2026
[12] https://x.com/BittensorIntern/status/2124224368301539774 — ~661.75 TAO buyback+burn 21 Nov 2026 (third-party, "reportedly")