# Live census refresh — 14 Dec 2026

## What changed
- Queried the public Taostats subnet page's embedded live payload. Snapshot: **2026-12-14 04:24:48 UTC, block 9,718,165**.
- Extracted and validated **139 unique rows**, netuids 0–138, into `research/live_token_flow_2026-12-14.json`.
- Added the same timestamped finance/emission snapshot to every `research/net<N>.md` profile. It records price, TAO-denominated market cap, an approximate USD cap, pool reserves, 24-hour TAO volume, emission share, and estimated TAO/day. Root (netuid 0) is called out separately because it is not an Alpha subnet.
- Market-cap USD estimates use a nearby Taostats TAO/USD reference of **$148.6565**. They are estimates, not an independently observed USD cap.
- Re-parsed the live identity description field into `research/live_descs.json`: **126/138 non-root subnets** have non-empty descriptions; 12 do not. Product/service and one-liner placeholders were filled from those owner-published descriptions where available. Existing richer profile text was preserved.

## Calculation and confidence
- Raw TAO-denominated chain quantities are converted from rao by dividing by 1e9.
- Estimated daily subnet emissions use `(emission + excess_tao) × 7,200 / 1e9`; emission share is each non-root subnet's part of the non-root total. The snapshot's sum is about 3,599.9995 TAO/day.
- The description field is an owner-published project identity, not independent validation of a working product.
- Citation blocks were rendered and strict citation verification passed for all **139/139** profiles. `git diff --check` also passed.

## Remaining work
- Profile-level miner/validator mechanics and independent product validation are still the main gaps.
- Treat the snapshot as time-specific; price, reserves, emissions and trading change continuously.
