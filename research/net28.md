# Subnet 28: SayGM

> Registry name was `LOL` — updated to live chain name `SayGM`.

## One-liner
Owner describes it as: Drop-in access to Claude, GPT, and Gemini. [1]
## Product / service
> **Owner-published live identity description:** Drop-in access to Claude, GPT, and Gemini. [1]

## Product / service (verified 15 Dec 2026) [3][4][5]
**SayGM** — privacy-first inference gateway: one API key for frontier (Claude/GPT/Gemini), open and confidential (TEE-served) models, priced at or below maker list. Registered 2025-02-07 (TMC detail endpoint) [8].
- **Gateway API** — OpenAI / Anthropic / Gemini compatible; change base URL + key, no code changes [3][5]
- **Confidential tier** — open-weight models served inside Intel TDX TEEs end-to-end [3][4]
- **Integrations** — Claude Code, Codex CLI, Cursor, Cline, opencode, Hermes Agent, n8n, Open WebUI, LibreChat [3]
- Site stats (23 Oct – 22 Nov 2026 window): 78 models, ~50% average best discount, prices capped at list [3]

## How it works (from gm-miner README [4] + bittensor.ai [6])
- Buyers send requests through the gateway, which runs inside an Intel TDX TEE; attestation is Intel-signed and publicly verifiable
- Miners run the gm-miner image in confidential VMs (Phala Cloud), bringing their own upstream provider API keys (Anthropic/OpenAI/Google/Chutes/Z.ai/Moonshot/DeepInfra/Bedrock etc.)
- Miners declare a discount off buyer retail and earn the spread on served tokens; the gateway routes each request to eligible workers

## Token flow
(emissions, registration cost — needs taostats key)
- **Market cap (TMC table, 15 Dec 2026 harvest, block 9,725,627):** 102,229 τ ≈ $15.20M at TAO/USD $148.6565; price × circulating-supply cross-check matches to the τ. [9]


- **Live snapshot (Taostats, 2026-12-14 04:24:48 UTC; block 9718165):** SayGM price 0.02105153 TAO/ד; market cap ≈112,766.93 TAO (≈$16,763,536, using TAO/USD $148.6565); pool reserves 24,246.60 TAO + 1,151,774.32 α; 24h volume 1,674.16 TAO; emission share 2.4451% (≈88.023 TAO/day). [1][2]

## Maturity signals
- Live chain entry confirmed (taostats page payload, 13 Dec 2026)


## Links (chain-registered via taostats)
- GitHub: https://github.com/taostat/gm-miner
- Website: https://saygm.com/

## Sources & confidence
- live_names.json (chain-derived) | registry: yes
- Live market/emission snapshot: Taostats subnet table at 2026-12-14 04:24:48 UTC, block 9718165; USD value is an estimate using the contemporaneous TAO spot reference.[1][2]
- Owner-published live identity description is a project claim, not independent proof of service performance.[1]

## Sources

[1] https://taostats.io/subnets — Taostats live subnet table and on-chain payload
[2] https://taostats.io — Taostats TAO/USD market snapshot
[3] https://saygm.com/ — product site + pricing page, fetched 15 Dec 2026
[4] https://github.com/taostat/gm-miner — repo README (TEE miner image, provider list)
[5] https://saygm.com/llms.txt + https://docs.saygm.com/api/overview — API surfaces
[6] https://bittensor.ai/subnets/28 — tertiary; 124 miners / 10 validators as of 8 Dec 2026
[7] https://taodaily.io/score-sn44-launches-yubot-an-ai-assistant-powered-by-bittensor-subnets/ — SayGM named as yuBot inference subnet (26 Nov 2026)
[8] https://api.taomarketcap.com/internal/v1/subnets/28/ — registered_at 2025-02-07T22:36:48Z (secondary source)
[9] https://api.taomarketcap.com/internal/v1/subnets/table/ — 15 Dec 2026 harvest (block 9,725,627): marketcap field (secondary source)