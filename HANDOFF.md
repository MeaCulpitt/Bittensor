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
- `research/net{0..138}.md` — 139 profiles rebuilt on live names. Fields still open per profile:
  Product/service (9 top nets have README excerpts), How it works (empty), Token flow (empty),
  Maturity signals (partial), Socials & governance (SN0–13 filled from Magellan map).
- `research/live_names.json` — canonical netuid→name (chain truth).
- `research/live_descs.json` — description extraction FAILED first pass (regex); needs re-parse.
- `research/taodaily_profiles.json` — **85/139** netuids with live market data harvested from
  taodaily.io subnet-profile pages (alpha price USD/τ, mcap, 24h change, net flow, volume, burn rate,
  earning miners, validators w/ permits, root proportion, sentiment score, liquidity rank).
  Remaining ~54 retryable in small batches (browser session drops frames → 'no close frame' errors;
  sleep 7s between pages and reconnect session every ~15 pages).
- `research/sources-xmind.txt`, `research/xmind-outliner-full.txt` — Magellan mindmap dump
  (deep dossiers SN0–13 only: owner-doxxed status + full social matrix; all maps updated 2026-11-29).
- `research/asklinus-sn1-answer.txt` — sample AskLinus research output for SN1 Apex.
- `notes/findings-2026-12-14.md`, `notes/source-recon.md` — method + source assessments.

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
-_subnet_description_ fields exist in taostats RSC payload but my regex failed — re-parse with wider window.

## NEXT STEPS (priority order)
1. Pull remaining getSubnets pages (limit 50 × 3 calls covers 139) → merge emission_share, mcap_usd,
   pool depth into every profile's Token flow section (use taostats MCP directly).
2. Re-parse live_descs properly from taostats RSC payload (or use MCP subnet params/description fields).
3. Finish taodaily harvest (~54 remaining) to cross-validate mcap/sentiment.
4. Fill 'How it works' per subnet: README pass (66 pending) using pace-limited GitHub fetching;
   AskLinus for gaps (free chat, proven on SN1).
5. Iterate template once first 25 full profiles exist — user wants to iron out standard info fields.
6. Optional: watchlist/monitoring later (cron in this profile).

## KATZ-TAO SEPARATION
Do NOT touch /Users/agent/katz-tao-barrier — that project lives in the default profile and has its
own watcher/session. Any reference here is incidental only.
