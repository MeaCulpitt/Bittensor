# Source reconnaissance (14 Dec 2026)

| source | status | what it gives | access |
|---|---|---|---|
| app.xmind.com/share/aDEFBhk7 ("Magellan") | ✅ LIVE, rich | Per-subnet dossiers SN0-64: Github / Dashboard / **Owner doxxed or not** / Metagraph / Website / Linkedin / X accounts / Discords / Telegram / Update date. Text dump in research/sources-xmind.txt | public, no login |
| subnetradar.com | ⚠️ partial-free | Homepage console: 138 subnets live, TAO price $148.54, Fear&Greed 37, breadth 44%, zero-miner count 23, avg burn 27%. Deep instruments (/radar/score etc) FORBIDDEN w/o account | homepage free |
| asklinus.ai | ✅ WORKS | AI chat that answers structured subnet questions with sourced detail (tested SN1 Apex: product, miners/validators roles, hardware reqs). Full answer archived research/asklinus-sn1-answer.txt | public chat, no login yet |
| taoemissions.com | ⚠️ paywalled data | Marketing + one free research article (selling-vs-stacking, 21 Nov); credibility scores/daily news = paid product; read-only claims | article free |
| taodaily.io | ℹ️ news site | WordPress Bittensor news mag; CoinGecko price widget only - no structured subnet data | public |
| tao.app | ❌ Cloudflare-blocked from this browser | n/a | blocked |

## Integration plan
1. Xmind map covers SN0-64 with owner-doxxed + social links → merge into profiles as "Socials & governance" fields.
2. AskLinus usable as an on-demand researcher for per-subnet product/mechanics fills (rate-limit unknown; keep casual).
3. SubnetRadar numbers good for cross-checking live totals; per-subnet depth needs account (decide later).

## Magellan mindmap (xmind) — confirmed scope
Renders deep dossiers for SN0-SN13 only (net27 partial): owner-doxxed status, full social matrix
(Github/Dashboard/Metagraph/Website/LinkedIn/X/Discords/Telegram), update stamps (all 2026-11-29).
Outliner mode + click-expand extraction archived to research/xmind-outliner-full.txt.
14 profiles enriched with "Socials & governance" sections.

## AskLinus — first research chat archived
SN1 Apex answer (~2.8KB): product description, miner/validator roles, hardware needs.
research/asklinus-sn1-answer.txt; merged into net1.md as "Deep-dive" section.
Usable as on-demand per-subnet researcher — free chat, no login required for answers.

## taodaily.io TOOLS SUITE — the real find (14 Dec)
Nav: News | Research | **Subnets Pulse** | **Whale Tracker** | Watchlist | **Subnet Explorer** |
Historical Price | Leaderboard History | Market Calendar | TAO Calculator + per-subnet profile pages.
`https://taodaily.io/subnet-profile/?sn=<netuid>` works for ANY netuid, FREE, live chain data.

### Profile fields harvested (per netuid)
ALPHA PRICE (USD/τ) · MARKET CAP · 24H CHANGE · NET FLOW 24H · VOLUME 24H · BURN RATE ·
EARNING MINERS · VALIDATORS (permits) · ROOT PROPORTION · SENTIMENT score · liquidity rank ·
7D range + high/low deltas · neighbours-by-mcap

### Harvest status
39/139 netuids captured (2 waves; browser session drops frames intermittently → 'no close frame' errors).
Clean data: research/taodaily_profiles.json (+ incremental .jsonl). Remaining 100 to retry in smaller
batches with longer sleeps. Homepage movers list gives a free sanity check (SN26 +310% top mover).

### Sample datapoints (from harvest)
- SN64 Chutes: $9.13 α, $58.7M mcap, 15 miners, burn 0.0%
- SN3 Teutonic: $2.89 α, $17.2M, 7 miners
- SN1 Apex: $0.88 α, $4.7M, burn 56.3%, sentiment 43
- SN26 Unknown: $0.0168 τ, +310% 24h, ZERO earning miners, burn 100% (pure speculation proxy)
