# taomarketcap.com recon — 15 Dec 2026

User pointer: "taomarketcap.com might also have useful info/data". It is on the OFFICIAL
endorsed list (www.bittensor.com/explore), so it is a sanctioned third-party source —
still NOT official, still secondary to chain data per census rules.

## What it is

Third-party subnet/validator explorer + analytics site (Next.js). Unique angle vs taostats:
attention analytics (views/visitors per subnet, trending) and momentum deltas (1h/24h/7d/30d
price change). Underlying data is chain-derived (it shows block numbers matching the chain).

## JSON API discovered (public, no auth)

Base: `https://api.taomarketcap.com` (NOT www.taomarketcap.com — that host 404s on /internal/*).
Sending `Origin: https://taomarketcap.com` + `Referer` headers worked; plain GET also returned 200
for most paths once the correct host was used. Endpoints found via browser resource timing:

| Endpoint | Content |
|---|---|
| `/internal/v1/subnets/table/` | **all 139 subnets**: price, mcap, rank, circulating supply, volume, price_difference_hour/day/week/month, emission %, emission_enabled, is_active, immune, deregistration_risk, subnet_owner (coldkey), miners_tao_per_day, root_prop, adr, chain_buys_per_block, tao_liquidity, alpha_liquidity, fdv, excess_tao, subnet_ema_tao_flow, logo_url, subsidized flag |
| `/internal/v1/subnets/decentralisation/` | netuid → name, symbol, logo image_url, **logo_source_url** (often points at the owner's own site — identity corroboration) |
| `/internal/v1/subnets/:netuid/` | **per-subnet detail**: exact `registered_at` date, `first_emission_block_number`, owner coldkey + hotkey, full on-chain identity v3 (name, description, contact email, GitHub, logo), mechanism/emission split, params (tempo, kappa, burn, max uids/validators). Verified SN44: registered 2024-08-06T19:54:12Z, first emission block 5,228,683, contact hello@wearescore.com. Block time 12.00s re-verified from two chain anchors (15 Dec). |
| `/internal/v1/market/market-data/` | TAO spot, mcap, network_lock_cost (registration cost, live), volume |
| `/internal/v1/subnets/weights/:netuid/` | validator weights per subnet (uid → weight), with block height |
| `/internal/v1/subnets/neurons/` + `/:netuid/` | registration blocks, emission-enabled flags, snapshot data |
| `/internal/v1/validators/full-compact/`, `/validators/root-baskets/allocations/` | validator lists + dTAO basket allocations |
| `/internal/v1/extrinsics/staking-activity/` | live staking activity feed (extrinsic-level, timestamps in real time) |
| `/internal/v1/analytics/trending/` | **views/visitors per subnet entity** — unique attention data |
| `/internal/v1/subnets/:netuid/candle-chart-compact/` | OHLC price history (`?from_timestamp=&period=1h&to_timestamp=`) |
| `/internal/v1/general/staking-constants/` | DefaultFeeRate 33, DefaultMinStake 500000 rao |
| `/internal/v1/blocks/?limit=1` | current block (9,725,626 at harvest) |

Harvested 15 Dec 2026 ~05:17 UTC (block ~9,725,627) into:
- `research/taomarketcap_table_2026-12-15.json`
- `research/taomarketcap_identities_2026-12-15.json`
- `research/taomarketcap_market_2026-12-15.json`

## Quality check vs our chain snapshot (14 Dec, block 9,718,165)

- **Names: 137/139 agree** with taostats live names. The two "mismatches" are quirks, not errors:
  SN0 Root shows as "Unknown" (root isn't a normal subnet), SN136 "Unknown"→their name matches our
  renamed record (Livedreams).
- **Emission shares sum to exactly 100.0%** — internally consistent with the 3,600 TAO/day network emission.
- **Price drift 14→15 Dec: median −0.41%/day** — sane. Outliers: SN137 +144% (tiny, illiquid),
  SN49 +22%, SN132 −20%.
- **miners_tao_per_day ranking matches our emission-share ranking** (lium 410.6 > chutes 167.6 >
  targon 147.1) — independent cross-validation of both sources.
- Fields present: subnet_owner coldkey 139/139 (new identity data we lack), logo_url 119/139.

## Notable events found (act on these)

1. **SN35 TTedu: emissions DISABLED overnight — CHAIN-VERIFIED.** Our 14 Dec snapshot: 3.8742% share (139.47 TAO/day).
   TMC 15 Dec: emission 0.0, emission_enabled=false, is_active=true, immune=true, root_prop 76.51%.
   taostats MCP 15 Dec 05:19 UTC (block 9,725,610) confirms: emission_share_percent 0, emission_tao_per_day 0,
   price 0.030341458 — **identical to TMC's 0.03034145814136069 to 8 decimals**; price_change_1_day −8.45
   (TMC −8.4485); root_prop 0.765094 (TMC 76.51). → net35.md updated, chain-verified.
   Registration burn on SN35 at floor: 0.1 TAO (min 0.1 / max 100 / half-life 1.2 h).
2. **deregistration_risk=true: SN40, SN49, SN55** — matches our taostats pruning-rank warnings
   (SN49 4.7M, SN40 5.1M, SN55 5.5M). Third-party flag; consistent with chain signals.
3. **is_active=false: SN109, SN134, SN138** — SN138 is the new Dec-13 subnet (startup mode, plausible);
   SN109/SN134 were on our pruning-rank-0 list. Consistent.
4. **Registration cost fell: network_lock_cost 226.71 TAO (15 Dec)** vs our snapshot 321.49 TAO (14 Dec).
   Registration cost is dynamic (decays/bumps with demand) — profiles quoting 321.49 should note it's
   snapshot-bound.

## What we adopt / don't

ADOPT (secondary source, labelled): momentum deltas, deregistration-risk/immune/is_active flags,
owner coldkeys, logos, attention analytics, candle history. Registration-cost decay note.
DON'T: replace chain snapshot numbers with theirs (chain-first rule); treat `adr` or
`miners_tao_per_day` definitions as fact — SN51's 410.6 TAO/day doesn't match our miner_share
(0.60) × emission (443.7) = ~266 math; their definition is unverified. Ask chain or docs.
Courtesy: pace ≥1.5 s between calls, cache responses, don't hammer the internal API.

## Unresolved

- Exact definition of `adr`, `root_prop`, `subnet_moving_price`, `chain_buys_per_block` — guess-free
  labels until docs/chain confirm.
- Whether /internal/* is stable API or may break (it's their internal service proxied publicly —
  the staking-activity response literally contains `http://backend-service.backend/...` URLs).