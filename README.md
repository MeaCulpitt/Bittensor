# Bittensor Subnet Census

Goal: one structured profile per Bittensor subnet — what it does (product/service minimum),
how value flows, maturity signals.

## Status
- 75/75 first-pass skeletons from the official taostat/subnets-infos registry (names, owners,
  GitHub links, descriptions)
- 9 leading subnets enriched from their repo READMEs (1,2,3,4,5,8,9,10,11,13,15,16,17 — partial set)
- Pending enrichment: net11,14,18,19 (+ all not-yet-README'd)

## Sources
- taostat/subnets-infos registry (public GitHub, no key): names + descriptions + github links
- Repo READMEs via raw.githubusercontent / GitHub API (unauthenticated, rate-limited 60/hr)
- taostats.io API v1: requires key (user will supply) → unlocks live emissions/stake/price data

## Next
- fill Product/service for remaining 66 (README pass)
- add token-flow from docs once emissions source available
- template iteration per user's standard-info decisions
