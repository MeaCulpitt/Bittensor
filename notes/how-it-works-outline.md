# Website section outline: "How Bittensor Works"

Draft outline for the investor-facing explainer section (user request, 15 Dec 2026).
Purpose: teach a newcomer the machine well enough that every price/emission/pool number
on the rest of the site becomes readable. Tone: plain structural language — who provides,
who pays, what's sold. No hype, no "your vs someone else's" framing.

All facts below are from the official Bittensor docs (full corpus saved at
`notes/llms-full.txt`; key pages extracted to `notes/docs-sections/*.md`).
Live numbers cross-checked against `research/live_token_flow_2026-12-14.json`.

---

## 1. The one-paragraph version

Bittensor is a blockchain (the **subtensor** chain, one block every ~12 seconds) that
coordinates and pays for useful work done off-chain. Each **subnet** is an independent
incentive market: an owner defines what miners must produce and how validators score it;
the chain mints **TAO** and pays participants in proportion to measured value. Every
subnet has its own token (**alpha**) traded against TAO in a protocol-owned pool.

- Diagram: chain → subnet → {owner, miners, validators, stakers} → consumer. One loop.
- Site hook: link to the subnet directory ("pick a subnet to see its numbers").

## 2. The actors (and the two keys)

- **Owner** — coldkey that registered the subnet; defines the incentive mechanism
  (off-chain code) and sets hyperparameters on chain.
- **Miners** — registered hotkeys that produce the subnet's commodity (inference, GPU
  hours, predictions, compression, whatever the mechanism demands).
- **Validators** — hotkeys with enough stake behind them to hold a permit; they score
  miners by setting weights.
- **Stakers** — back validators (or the root network) with TAO/alpha; earn a share of
  dividends minus the validator's take.
- **Consumers** — outside the chain: they buy the subnet's service (compute, inference,
  data…) and their payments are the subnet's real revenue, when it has any.
- Two keys per account: **coldkey** owns funds and subnet ownership; **hotkey** operates
  on subnets (serving, scoring). One hotkey can register on many subnets.

## 3. TAO: supply, halvings, recycling

- Hard cap **21M TAO**; base emission was 1 TAO/block, halving at total-issuance
  thresholds (10.5M, 15.75M, …), not block counts.
- **First halving: December 2025** → current emission **0.5 TAO/block ≈ 3,600 TAO/day**.
  (Verification hook: our 14 Dec snapshot sums to 3,599.9994888 TAO/day across subnets.)
- **Recycled** TAO (registration burns, fees) is subtracted from issuance and can be
  re-emitted — recycling pushes halvings out. Burned tokens stay counted in issuance.
- Each subnet's alpha has its own 21M cap and the same halving curve, starting from that
  subnet's launch. Subnet tokens date from the **dTAO upgrade** (Feb 2025, first dTAO
  block 4,920,351).

## 4. Subnets as markets

- A subnet = netuid + owner + mechanism + neuron slots (**max_allowed_uids** default
  256, never below 64).
- Registering on a full subnet **evicts the lowest-ranked non-immune neuron**; new
  neurons get an **immunity period** before they can be pruned.
- Two-step launch: register (pay the lock) → activate (`start-call`). Until active, it
  earns nothing. (Our SN138 profile is exactly this state: startup mode, 11 neurons.)
- Subnet registration cost **doubles** per registration, decays back over ~2 weeks
  (100,800 blocks), network rate-limited to ~1/day; the entire lock is injected into the
  new subnet's pool as its initial TAO reserve — it is not recycled. Live reference:
  registration cost 321.49 TAO at our snapshot; SN138's registration paid 181.64 TAO.
  (Docs quote a 1,000 TAO default floor — the live floor is governance-adjusted; quote
  the live query value on the site, not the docs default.)

## 5. The money flow: two stages

**Stage 1 — per block (chain → subnets):** minted TAO is split across subnets by a
**price-EMA demand share** (each subnet's EMA price ÷ total), passed through an
**emission gate** (sigmoid around the 32nd-highest share, recalculated every 360 blocks)
that shrinks weak-demand shares. The subnet's TAO goes into its pool as liquidity; a
matching alpha (`tao_in / price`) is injected price-neutrally. Young subnets' EMAs start
near zero — this blunts launch pumps and flash attacks on emission shares.

**Stage 2 — per tempo (subnet → participants):** each subnet runs on an **epoch**
(default **tempo 360 blocks ≈ 72 min**, owner-settable 360 blocks–~7 days). At the epoch
boundary, **Yuma Consensus** turns validator weights into per-neuron shares, and the
subnet's accumulated alpha is split by the owner-set **emission weight vector**, default
**18% owner / 41% miners / 41% validators+stakers** (miner slot ≥33%, validator ≤50%).
Payout lands on whoever holds the UID at epoch end — a pruned neuron gets nothing for a
partial tempo.

- **Root dividends:** netuid 0 has no miners and no alpha; root TAO stake counts toward
  every validator's stake weight (global `tao_weight` = 0.18) and earns a baseline share
  taken off the top of each subnet's validator slot. Root TAO is priced at 1.0 in all
  site sums.
- Site hook: animated flow diagram (block → gate → pool → epoch → slots). We already
  have per-subnet `emission_share_percent` and TAO/day for every netuid.

## 6. Yuma Consensus in plain English

- Validators publish weights over miners each epoch; only **permitted** validators
  (top-K by stake weight, default K=128, stake ≥ ~1,000 tokens' worth) count.
- Consensus per miner = **stake-weighted median** of validator weights (kappa ≈ 0.5);
  weights above consensus are **clipped down** — no single validator can inflate a miner.
- Rank = stake-weighted sum of clipped weights → normalized into **incentive** (the
  miner's share of the miner slot).
- **Bonds**: validators who recognized good miners early earn more when consensus catches
  up (EMA-smoothed bonds × incentive = dividends). Rewards early, correct scoring.
- Inactive validators (no weight update in 5,000 blocks) are excluded; if no valid
  weights exist, emission falls back to stake proportions.

## 7. Pools and the alpha price

- Each subnet's pool is a **weighted Balancer-style pool** (TAO ↔ alpha), weights start
  0.5/0.5, bounded [0.01, 0.99]. Spot price = weighted reserve ratio.
- Liquidity is **protocol-owned** by default — there are no user LP positions unless the
  subnet enables user liquidity.
- **Staking is a swap**: staking TAO into a subnet sells TAO into the pool for alpha at
  the pool price; the position is alpha-denominated (floats with price) and earns the
  validator's staking emissions minus take. Unstaking swaps back; **no unbonding period**.
  Swap fee default ≈ 0.05%. Limit orders and MEV-shielded submission exist.
- **Mature-subnet buyback:** pool injection is capped at `root_proportion × alpha
  emission`; as a subnet ages the cap falls and the un-injectable TAO is swapped for alpha
  **on the subnet's own pool** — a chain-driven buyback accumulating protocol-owned alpha.
- The reflexive loop to explain: price (EMA) → emission share → TAO/alpha inflow →
  pool depth & buyback → price. This is why "emission share" and "alpha price" are the
  two numbers that matter most on this site.

## 8. Miner registration economics

- Every subnet charges a single floating **registration price**: decays with a half-life
  of 360 blocks, **×1.26 per registration**, clamped between `min_burn` (default
  0.0005 TAO) and `max_burn` (default 100 TAO). Price discovery: it settles where the
  marginal registrant's expected return meets supply; an idle subnet rests at min_burn.
- The burned share is swapped into the pool and the alpha **removed from supply** (a true
  burn). A `collateral_lock_share` can lock part of the payment instead — earnable back
  by mining.
- Purpose: spam throttle + prices the registration event; collateral prices post-
  registration behavior. Site hook: show each subnet's current registration cost and
  active neuron counts from the live snapshot.

## 9. Where a subnet's value comes from (the investor lens)

Three distinct revenue/value channels — most subnets mix them, some have only the first:

1. **Emissions** (guaranteed flow, dilutive): the subnet's share of 3,600 TAO/day, paid
   as alpha. Value to holders depends on demand absorbing that supply.
2. **Real customer revenue** (the differentiator): consumers pay for the service — GPU
   hours (lium, Targon), inference (Chutes, Actual, engy), data, signals. Whether this
   revenue is real, who pays, and what it funds (buybacks? owner take?) is per-subnet
   research — the census's core job.
3. **Protocol mechanics**: pool reserves grow with emissions; mature subnets get chain
   buybacks; owner take (default 18%) is owner-dependent — some owners burn/recycle.

- Site hook: per-subnet "value channels" card (emissions share, pool depth, documented
  revenue, buyback status), fed by the census profiles.

## 10. What an investor is actually buying (and the risks)

- **Alpha exposure**: buy/hold the subnet token — pure price bet on the loop in §7.
- **Staking**: delegate to a validator — earn emission share minus take; stake weight
  also decides validator permits, so staking concentrates influence.
- **Root TAO staking**: dividends across every subnet (tao_weight 0.18 scaling).
- Risks to state plainly: **pruning/deregistration** (eviction at capacity, EMA-zero
  shares), **emission gate** shrinkage, **owner-set parameters** (tempo, splits, take),
  **halvings** (supply-side), miner sell pressure from emissions, pool depth vs order
  size (price impact), and the gap between owner claims and verified usage.
- Metrics the site should surface per subnet (all already in the snapshot): alpha price,
  mcap, pool TAO/alpha reserves, 24h volume, emission share & TAO/day, active keys vs
  max, registration cost, tempo, immunity/startup state.

## 11. Glossary (quick-reference sidebar)

netuid · TAO · alpha · dTAO · root network (netuid 0) · owner/miner/validator/staker ·
coldkey/hotkey · tempo/epoch · Yuma Consensus · weights · permits · bonds · incentive ·
take · emission share · EMA price · emission gate · pool (weighted Balancer) ·
registration burn · collateral · recycling vs burning · immunity · pruning · buyback.

---

## Build notes (for the site, later)

- Sections 1–8 are mechanism (same for every subnet); 9–10 are the investor lens that
  the per-subnet pages feed into. Write 1–8 once; generate 9–10 content from census JSON.
- Every numeric claim above carries a docs source; live values must be re-queried at
  build time (docs defaults ≠ live governance-set values — see §4 registration floor).
- Diagrams needed: actor loop (§2), two-stage flow (§5), reflexive price loop (§7),
  registration price decay/bump (§8).
- Sources: docs.learnbittensor.org / www.bittensor.com docs corpus (llms-full.txt),
  saved locally; pages used: concepts/network, concepts/emissions, concepts/staking-pools,
  concepts/money, guides/subnets, guides/mining/burn, guides/mining/collateral,
  internals/consensus.
