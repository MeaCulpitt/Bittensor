# Bittensor Subnet Census

One structured profile per live Bittensor subnet: product/service, mechanics, token flow, maturity signals, and source confidence. Profiles live at `research/net<N>.md` and follow `templates/subnet-template.md`.

## Status — 15 Dec 2026
- **140/140 live netuids (0–139)** have profile files. SN139 registered 15 Dec 2026.
- Card deck: **128 cards** at `site/cards/` — every live subnet except root (SN0) and the 11 deferred (zero-identity or no product evidence): SN16, SN29, SN33, SN43, SN59, SN72, SN73, SN109, SN134, SN138, SN139 — see `research/deferred.md`. Spec v1.11, 460×660.
- Latest chain pull: block **9,728,603** (2026-12-15), TAO/USD **144.43**. Batch artifacts: `research/chain_table_91_110_2026-12-15.json`, `research/chain_table_111_139_2026-12-15.json`.
- A Taostats live snapshot was added to all profiles at **2026-12-14 04:24:48 UTC, block 9,718,165**: alpha price, TAO/USD-estimated market cap, pool reserves, 24-hour volume, emission share, and estimated TAO/day.
- The row-level snapshot and calculation notes are in `research/live_token_flow_2026-12-14.json`.
- Re-parsed live on-chain identity descriptions: **126 of 138 non-root subnets** had a description. Missing descriptions remain explicitly unknown; present descriptions are marked owner-published, not independently validated. The map is `research/live_descs.json`.
- Existing richer product research was preserved; 126 placeholder product sections and owner-description one-liners were filled from live identity text where available. Missing live descriptions remain explicitly unknown. This does not replace implementation/documentation review.
- Mechanics, maturity and historical token-flow research remain incomplete for many profiles. A current snapshot is not a time series or proof of service quality.

## Sources and method
- Taostats live subnet page payload: names, identity text, alpha price, pool reserves, emissions, and trading data. Chain/live payloads take precedence over registries.
- TAO/USD reference for the approximate USD market caps: **$148.6565** near the snapshot. USD figures are estimates derived from TAO-denominated market cap.
- Daily emission estimate: `(subnet emission + excess TAO) × 7,200 blocks/day ÷ 1e9`; emission share is calculated over non-root subnets. Raw and derived fields are retained in the JSON snapshot.
- Owner-published identity descriptions are claims, not independently verified performance evidence.

## Next work
1. Enrich miner/validator mechanics from current official repositories and documentation, beginning with high-emission subnets and then unresolved profiles.
2. Add emissions splits, registration costs and reward mechanics from current chain parameters where useful; distinguish live TAO flows from alpha-denominated rewards.
3. Add maturity and product validation evidence; record contradictions or missing documentation rather than inferring.
4. Refresh live snapshots periodically and preserve retrieval timestamps.
