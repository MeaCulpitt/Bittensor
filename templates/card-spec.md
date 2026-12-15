# Subnet flash-card standard (v1.8 — 15 Dec 2026; v1.1 mcap; v1.2 size + centered footer; v1.3 status first; v1.4 no third-party links; v1.6 tagline gap; v1.7 sections centred between header and footer; v1.8 density band; v1.9 workforce rule; v1.10 plain language; v1.12 no github on cards)

One card per live subnet, built from the same field set and source hierarchy.
Template: `site/cards/card-44.html` (approved). Card = what the subnet OFFERS.

## Fields (card) and where each comes from

| # | Field | Source (priority order) | Rule |
|---|-------|------------------------|------|
| 1 | **Name** | Chain identity `subnetName`, then operator's own branding | Use the name the operator publishes (e.g. **Macrocosmos**, not registry "MacroCosm"). Verify on their site/X before writing. |
| 2 | **SN number** | netuid (chain) | `SN<N>` chip. |
| 3 | **Logo** | Chain identity `logoUrl` / TMC table `logo_url` | Fetch + contrast-check on dark `#12161d` (vision). Black-on-white marks get a light tile; broken URL → letter fallback tile. |
| 4 | **Category** | `research/categories.json` | One word, lowercase. Reclassify only with verified evidence (site/repo), update the JSON by round-trip, never text-patch. |
| 5 | **Tagline** | Chain identity `description` (owner-published) | In quotes, on its own italic line. Owner's wording preferred; if it carries unexplained jargon or names the workforce, use a short plain-language rendering of the same claim (v1.10). |
| 6 | **WHAT IT DOES** | Operator's official site (primary) | One statement of the service/product, in plain language a non-specialist understands (v1.10): translate mechanism jargon into what it delivers — "abliterated" → "with its built-in refusals removed", "TEE-attested" → "hardware-encrypted, independently verified". Proper nouns (model, GPU, benchmark names) may stay; unexplained mechanism jargon may not. Miners/validators are the workforce producing the service — never name them in body copy; describe what the service produces and how quality is judged. Only exception: scale metrics ("N active miners · M validators (chain, date)"). Not registry prose. |
| 7 | **PRODUCTS** | Operator site / docs / X / repo | 2–3 bullets, "Name — what it does", official product names, user-observed order. Drop products that are company-adjacent but not the subnet (note them in the profile instead). |
| 8 | **Traction** | Dated, verifiable items | 2–3 bullets: live runs, named partners/deployments, protocol milestones, research, notable people. Every bullet traceable to a source in the profile. Heading is "Traction" (singular) — shipped convention across all cards. |
| 9 | **Facts line** | see below | `Status · Start · Operator · X% of emissions · $Y mcap` — status FIRST (top of footer), v1.3 |
| 10 | **Links** | Official surfaces | site · X · docs/paper (if any). **No github links on cards (v1.12, user ruling)** — the repo stays in the profile/research notes only. No paid/promo links. No third-party explorers or data sites (taostats, bittensor.ai, taomarketcap…) — those are profile SOURCES, not card links (v1.4, user ruling). |

### Standard size (v1.2)
Every card is exactly **460 × 660 px** (border-box): `.card{height:660px;display:flex;flex-direction:column}`. The header (logo/name/chip, category, tagline) stays pinned at the top; the **sections (What it does / Products / Traction) are wrapped in `.body{flex:1;display:flex;flex-direction:column;justify-content:center}` so they are vertically centred in the space between header and footer** (v1.7). `.meta{margin-top:auto}` keeps the facts line + links pinned to the bottom. Content must FIT — trim bullets, never change the size. There is a **25px gap** between the tagline and the first section (tagline `margin-bottom:12px` + section `margin-top:13px`, v1.6). The footer (facts line + links) is **centered** (`text-align:center` / `justify-content:center`). The facts line may wrap to two balanced lines (`text-wrap:balance`); no orphaned single word.

**Density band (v1.8, user ruling):** body content height must stay in **~290–360 px** with ≥ ~25 px clearance above the footer. A card whose sections run taller than the band "looks longer vertically" than its peers — trim copy (shorter bullets, drop parentheticals), never the frame or the font. Measured on the shipped 13 cards after the v1.8 trim: 293–358 px.

### Facts line, field by field
- **Start**: month+year from TMC detail `registered_at` (secondary source; exact date goes in profile). No block numbers on the card. If the subnet was rebranded or re-incarnated, Start = the current incarnation's verified launch date (operator site/X or launch coverage), NOT the slot registration — and the previous name/business is never referenced on the card (v1.11).
- **Operator**: the operator's published name (verified on site/X), not the coldkey, not the GitHub org unless that IS the published name.
- **Emissions %**: chain snapshot value (e.g. `live_token_flow_2026-12-14.json`), 2 decimals. TMC % is a cross-check only; if they diverge >0.3pp, re-pull chain.
- **Mcap**: USD market cap = TMC table `marketcap` (τ) × recorded TAO/USD rate ($148.6565, 14 Dec 2026 snapshot), abbreviated (`$19.8M`). Cross-check `price × circulating_supply` — must match to the τ. TMC harvest date + rate stamped in the profile; mcap is time-bound, re-harvest with the table refresh.
- **Status**: `active` / `dereg-risk` / `emissions-off` / `startup`. TMC flag is a LEAD — chain-verify via taostats MCP before printing anything but `active`.

## Profile (research/net<N>.md) — same data, deeper
Header: netuid, chain name, symbol, owner coldkey+hotkey, operator published name, GitHub org, registered_at (full timestamp).
Sections: One-liner → Product/service (dated, verified) → How it works (mechanics from repo/paper/docs) → Customers & revenue (if tracked) → Token flow (chain snapshot: price, pools, emission %, TAO/day, volume) → Maturity signals → Sources & confidence (numbered, source strength labelled).
Card bullets must be traceable to profile sources; owner claims stay labelled in the profile, never on the card.

## Source hierarchy (all subnets)
1. **Chain** (taostats MCP, live payload) — controls name, symbol, emissions, neurons, owner keys, registration, status.
2. **Operator primary** — their site, docs, X, repo — controls product names, offerings, traction, operator name.
3. **TMC detail endpoint** — registered_at, identity v3, mechanisms — secondary, labelled.
4. **Third-party explorers/media** (bittensor.ai, taoscale, subnetalpha, taodaily, tao.media) — corroborating only, always labelled.
5. **Owner claims** — recorded with date + label; never upgraded to fact without independent evidence.

X access: no xurl on this host — use web_search (indexes x.com well, incl. owner accounts); record post handles/dates in the profile.

## BANNED on cards (user rulings)
price / volume / momentum · coldkey or any key address · block numbers · disclaimer blocks or "claims unverified" fine print (a short inline "(owner claim)" qualifier is the maximum allowed on a benchmark/performance claim) · miner/validator mechanics · bottom stamp/fine print. (Market cap IS allowed on the facts line — v1.1 user ruling.)

## Per-subnet collection recipe (repeatable)
1. Chain: `getSubnets([netuid])` → name, symbol, emission %, neurons, active, snapshot time.
2. TMC `GET /internal/v1/subnets/<netuid>/` (pace ≥1.5 s) → registered_at, identity v3 (description/url/github/logo), mechanisms, dereg flag.
3. Operator site + repo README (+ X via web_search) → products, traction, operator name, X handles.
4. Logo contrast check (vision_analyze).
5. Write `site/cards/card-<netuid>.html` from the template; update profile + categories.json if needed.
6. Verify: browser DOM probe (height, sections, overflow, logo loaded) + screenshot + vision audit at ≥820px viewport.

## Edge cases
- **No verifiable product** (no live site/product evidence): do NOT invent a card. List the netuid in this file's appendix with what chain data shows; card deferred until product evidence exists.
- **Identity fields blank**: tagline falls back to the operator site's own headline, labelled as such in the profile.
- **Multiple names** (rebrand): card uses current published name; profile records "formerly X" with the dated change.

## Appendix — deferred (no verified product yet)
_(empty at v1)_