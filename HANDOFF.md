# HANDOFF — Bittensor Subnet Census

Paste this into a NEW chat started with profile `bittensor`. It contains everything found so far.

---

## MISSION
Build one verified profile per live Bittensor subnet (product/service minimum, then mechanics,
token flow, maturity). Standard template: `templates/subnet-template.md`. One file per netuid:
`research/net<N>.md`. Findings go in `notes/`.

## INFRASTRUCTURE (already set up, do not rebuild)
- **Profile**: you run as Hermes profile `bittensor` with own `.env`, config.yaml, SOUL.md.
- **Workspace**: `/Users/agent/bittensor-subnets` (git repo, 5 commits, symlinked from profile workspace).
- **taostats MCP is CONNECTED** (15 tools): getSubnets (paginated via nextCursor), getSubnetHistory,
  getSubnetFlows, getSubnetNeurons, getSubnetHolders, findValidators, getValidator, getWallet,
  getWalletActivity, estimateTrade, resolveName, searchDocs, getNetwork, getSubnetParams, getGammaServices.
- API key lives in profile `.env` as TAOSTATS_API_KEY.

## DATA TRUTH RULES (learned the hard way)
1. **Chain/live payload FIRST.** Third-party registries are stale by default:
   taostat/subnets-infos GitHub registry had 127/139 names WRONG and missed 64 netuids entirely.
2. Canonical live netuid→name map: `research/live_names.json` (139 entries, scraped from taostats.io
   page RSC payload 13 Dec 2026; confirmed identical to MCP getSubnets count).
3. Old registry descriptions + github links remain useful for history: original saved at /tmp/subnets.json
   (re-fetchable: raw.githubusercontent.com/taostat/subnets-infos/main/subnets.json).
4. **Renames are massive** — 127 of 139. Examples: net2 Omron→DaniLabs, net3 Templar→Teutonic,
   net5 OpenKaito→Hone, net9 Pretraining→iota, net10 Sturdy→Pareton, net11 Dippy→TrajectoryRL,
   net18 Cortex.t→Zeus, net41 Sportstensor→Almanac. Old name preserved in each profile header.

## CURRENT STATE OF FILES
- `research/net{0..138}.md` — all 139 live netuids have structured profiles. All contain a timestamped live token-flow snapshot (price, market cap, pool reserves, 24h volume, emission share and estimated TAO/day).
- Live identity descriptions were re-parsed from the Taostats page payload: 126/138 non-root descriptions are non-empty. Product/service placeholders and one-liner placeholders were filled from those owner-published descriptions where available; missing descriptions remain explicitly unknown. Existing deeper research was preserved.
- `research/live_token_flow_2026-12-14.json` — 139 validated rows, snapshot 14 Dec 2026 04:24:48 UTC / block 9,718,165, including unit and calculation notes.
- `research/live_descs.json` — refreshed description map for netuids 1–138.
- `research/live_names.json` — canonical live netuid→name map.
- `research/taodaily_profiles.json` — 85/139 netuids harvested previously; remaining ~54 are still retryable in small batches (browser session drops frames; sleep 7s between pages and reconnect every ~15 pages).
- `research/sources-xmind.txt`, `research/xmind-outliner-full.txt` — Magellan mindmap dump (deep dossiers SN0–13 only; map updated 2026-11-29).
- `research/asklinus-sn1-answer.txt` — sample AskLinus research output for SN1 Apex.
- `notes/live-refresh-2026-12-14.md` — latest refresh methodology and results; older notes remain useful for source reconnaissance.
- **Main remaining gap:** miner/validator mechanics, independent product validation, and deeper maturity/token-split research for most subnets.

## SOURCE MAP (assessed)
| source | gives | access |
|---|---|---|
| taostats MCP | LIVE emissions/mcap/stake/history/neurons/validators — best field data | connected |
| taodaily.io `/subnet-profile/?sn=N` | alpha price USD+τ, mcap, net flow, burn, miners, sentiment, buy/sell pressure | free, no key, ~7s/page |
| app.xmind.com/share/aDEFBhk7 ("Magellan") | owner doxxed?, socials matrix, update stamps (SN0–13) | public |
| asklinus.ai chat | on-demand structured subnet research (tested SN1: product/miners/hardware) | free chat |
| subnetradar.com | network pulse: fear&greed, breadth %, zero-miner count, avg burn | homepage free; instruments gated |
| taoemissions.com | staking-tax product + 1 free research article | rest paywalled |
| taodaily.io news | per-subnet news articles (e.g. Ormas SN76 launch, UR SN25 latency cut) | public |

## NETWORK SNAPSHOT (14 Dec 2026, block ~9.718M)
TAO $148.66 · 139 subnets · 7.55M τ staked (75% root) · registration cost 321.5 τ · sentiment 55 Neutral
Top emission shares: lium.io (51) 12.3% · Chutes (64) 6.7% · Targon (4) 6.0% · Vanta (8) 4.3%
Top mcap: Root $1.03B · lium.io $81M · Chutes $56M · Targon $47M · Vanta $32M

## KEY GOTCHAS
- taostats MCP URL format: `https://mcp.taostats.io?apikey=${TAOSTATS_API_KEY}` — angle brackets or
  missing env var break discovery. Key: dash.taostats.io/api-keys.
- taodaily harvest: browser fetch must come from their page context; sessions drop frames after
  ~15 loads — batch ≤15 with fresh navigation + 7s sleeps, resume tolerant (JSONL append, dedupe by netuid).
- The xmind mindmap share renders only SN0–13 in both canvas and outliner view despite "SUBNETS 0-64"
  section headers; deeper sections don't render without login.
- Subnet identity descriptions were extracted from the Taostats RSC payload on 14 Dec; see `research/live_descs.json`. Descriptions are owner-published claims and may be absent or stale.

## NEXT STEPS (priority order)
0. **Website plan (user's grand plan, 14 Dec):** static site explaining what each subnet does, prices, and category-based comparison for investors. User decisions: data layer first, scoring model to be defined by user later, category taxonomy drafted for review first. **User rule (v2): do not force subnets into categories — categories are loose descriptive tags; investor comparisons ONLY within explicit direct-competitor groups** (10 groups proposed in `research/categories.json` → `comparison_groups`; forecasting = finance, not science). Draft: `research/category-taxonomy-draft.md`. Awaiting user review of the competitor groups before folding into profiles and building. **Ecosystem explainer section outlined 15 Dec: `notes/how-it-works-outline.md`** (11 sections: actors → TAO/halvings → subnet markets → two-stage emission flow → Yuma → pools/alpha price → registration economics → investor value channels → risks → glossary; all mechanics sourced from the official docs corpus saved at `notes/llms-full.txt`, key pages in `notes/docs-sections/`). **Site v0 built 15 Dec: `site/build.py` → `site/dist/` (index, how-it-works, subnets directory, comparison groups) — static, no backend, generated from the census JSON. Repo pushed 15 Dec: github.com/MeaCulpitt/Bittensor @ `4ee4ce1` (user decision: census + website in one repo); remote verified via API.** Groups updated per user challenges: compute-networks = SN4/36/51/95/64 (Actual regrouped from inference, Chutes added); llm-inference-serving = SN28/53/46/103.
1. Fill miner/validator mechanics from current official subnet repositories and docs; start with high-emission networks, then cover profiles with blank or very terse owner descriptions. Pace-limit GitHub fetching.
2. Add current chain parameters, owner/miner/validator emission splits, neuron-registration burns, and subnet registration-cost context where relevant; distinguish Alpha rewards from TAO-equivalent estimates.
3. Validate products independently (working endpoints, current docs, customer-facing service); label owner descriptions as claims and report missing/conflicting evidence.
4. Finish taodaily harvest (~54/139 remaining) to cross-validate mcap, flow, miners and sentiment; use batches ≤15 with 7s waits and JSONL dedupe.
5. Add maturity signals and compare emissions/liquidity across time using history tools; refresh the live snapshot periodically with timestamps.
6. Revisit the template once the first 25 profiles have substantive mechanics, and consider monitoring only after the research fields are stable.

## KATZ-TAO SEPARATION
Do NOT touch /Users/agent/katz-tao-barrier — that project lives in the default profile and has its
own watcher/session. Any reference here is incidental only.
