# Staking and pools (/docs/concepts/staking-pools)

Staking on a subnet is not a deposit — it is a **swap**. Every subnet has a
liquidity pool holding TAO and the subnet's alpha; staking sells TAO into
that pool for alpha, unstaking sells alpha back for TAO. Everything that
follows — price impact, swap fees, limit orders, MEV — falls out of that one
fact. This page explains the machinery; the
[staking guide](/docs/guides/staking) covers the commands, and
[how money moves](/docs/concepts/money) covers units and valuation.

## The pool [#the-pool]

Each subnet's pool is a **weighted balancer pool** (a generalization of the
constant-product AMM): two reserves, TAO ([`SubnetTAO`](/code/pallets/subtensor/src/lib.rs#L1377)) and alpha
([`SubnetAlphaIn`](/code/pallets/subtensor/src/lib.rs#L1419)), plus a pair of weights $w_1 + w_2 = 1$. The spot price
([`calculate_price`](/code/pallets/swap/src/pallet/balancer.rs#L220-L228)) is

$$
p = \frac{w_1 \cdot \text{TAO reserve}}{w_2 \cdot \text{alpha reserve}}
$$

With the default equal weights $w_1 = w_2 = 0.5$ this reduces to the
familiar reserve ratio `TAO / alpha`. Unlike Uniswap-style pools, the weights
let the protocol add liquidity *disproportionally* to price without moving
the price — the weights absorb the imbalance instead (they are re-solved on
every injection and bounded so they stay near 0.5 in practice). Only the
protocol adds liquidity this way; user staking always trades against the
pool.

A swap moves along the weighted invariant
$L = x^{w_1} \cdot y^{w_2}$. Selling TAO into the pool (staking), the alpha
you receive for `Δy` TAO is

$$
\Delta x = x \cdot \left(1 - \left(\tfrac{y}{y+\Delta y}\right)^{w_2/w_1}\right)
$$

which is why the execution price curves away from spot as the trade grows —
each slice of your order fills at a slightly worse price than the last.

<StakingPoolSwapDemo />

The math lives in [`pallets/swap/src/pallet/balancer.rs`](/code/pallets/swap/src/pallet/balancer.rs); quotes over RPC use
exactly the same path ([`quote-stake`](/docs/query/quote-stake),
[`quote-unstake`](/docs/query/quote-unstake)), so a quote is a faithful
simulation, not an estimate.

## What a stake operation does [#what-a-stake-operation-does]

[`add-stake`](/docs/tx/add-stake&#x29; is a coldkey-signed extrinsic that moves
TAO out of your free balance, swaps it through the subnet's pool, and
credits the resulting alpha to the &#x2A;(hotkey, coldkey, netuid)* stake
position. Step through it:

<StakingFlowDiagram />

Points worth pinning down:

* **The fee comes off the input side first.** Amount × [`FeeRate`](/code/pallets/swap/src/pallet/mod.rs#L96)/65535
  (default 33 ≈ 0.05%, per-subnet) is deducted before the swap and paid to
  the block author — TAO when staking, alpha when unstaking.
* **The swap updates both reserves.** Your TAO enters `SubnetTAO`, alpha
  leaves the pool's side (`SubnetAlphaIn`) and joins the staked total
  ([`SubnetAlphaOut`](/code/pallets/subtensor/src/lib.rs#L1424)). The price after your trade is the new reserve ratio —
  your own trade moved it.
* **The position is alpha, not TAO.** From the moment the swap settles, the
  position's TAO value floats with the pool price, and it earns the
  validator's staking emissions (minus its take) every epoch.
* **Unstaking is the mirror image** ([`remove-stake`](/docs/tx/remove-stake)):
  alpha leaves the position, the fee is taken in alpha, the swap pays out
  TAO. There is no unbonding period — the TAO is spendable immediately.

Moving a position between hotkeys on the same subnet
([`move-stake`](/docs/tx/move-stake)) is *not* a swap — no fee, no price
impact. Cross-subnet moves run two swaps (alpha → TAO → alpha) and pay the
fee once.

## Price impact, slippage, and limit orders [#price-impact-slippage-and-limit-orders]

Two different things eat your execution price, and they have different
defenses:

* **Price impact** — self-inflicted: your own order consumes reserves as it
  fills. Deterministic, included in every quote.
* **Slippage** — external: other transactions land before yours and move the
  price between quote and execution. Not knowable in advance.

The limit variants ([`add-stake-limit`](/docs/tx/add-stake-limit),
[`remove-stake-limit`](/docs/tx/remove-stake-limit)) defend against both by
bounding the execution price itself: the chain computes exactly how much can
fill before the pool price reaches your limit, fills up to that point, and
either stops there (`allow_partial=true`) or rejects the whole order
(`allow_partial=false`).

<StakingSlippageLimit />

To turn a tolerance into a `limit_price`: staking, ceiling = spot × (1 +
tolerance); unstaking, floor = spot × (1 − tolerance). Read spot with
[`alpha-price`](/docs/query/alpha-price).

## MEV and shielded submission [#mev-and-shielded-submission]

A large stake order sitting in the public mempool is legible to everyone —
including a front-runner who can buy alpha before your order executes, let
your price impact reprice the pool, and sell back after. The sandwich's
profit is carved out of your execution price.

[MEV-shielded submission](/docs/concepts/advanced#mev-shielded-submission)
closes the window: the SDK signs your call as a complete inner extrinsic,
encrypts it to the chain's rotating ML-KEM-768 key, and submits only the
ciphertext. The mempool sees an opaque blob; the block author decrypts it at
block-build time and includes the inner extrinsic in the block it builds.
There is no interval where the order is both public and pending.

<MevShieldTimeline />

```python
await client.submit_shielded(
    bt.AddStakeLimit(hotkey_ss58="5F...", netuid=1, amount_tao=5_000,
                      limit_price_rao=int(spot["price_rao"] * 1.01),
                      allow_partial=False),
    wallet,
)
```

Shield *and* bound the price — they protect against different things.
Shielding hides the order from front-runners; the limit caps damage from
whatever moves the price anyway. What is worth shielding follows the same
economics as price impact: a large swap with a loose limit is the prime
target, while small swaps (well under \~1 TAO) and root-network staking (no
pool, nothing to front-run) gain nothing from it.

## Root staking: the exception [#root-staking-the-exception]

Staking on the root network (netuid 0) is not a pool swap. TAO stays
TAO-denominated and converts 1:1 — no swap fee, no price impact, no MEV
exposure. The `limit_price` machinery degenerates accordingly: any limit ≥
1 TAO/TAO fills fully, anything lower fills nothing. See
[root stake and dividends](/docs/guides/staking#root-stake-and-dividends)
for how root positions earn.

## Where the liquidity comes from [#where-the-liquidity-comes-from]

Nobody LPs these pools. Every block, the coinbase injects each subnet's
share of TAO emission into its pool's TAO reserve, alongside newly issued
alpha into the alpha reserve (`alpha_in ≈ tao_in / price`, capped by the
subnet's root proportion) — see
[emissions](/docs/concepts/emissions). Because the protocol may inject the
two sides disproportionally to price, the balancer weights absorb the
imbalance; this is the reason the pools are weighted at all. Reserves only
grow through injection and trading — stake swaps in TAO, unstake swaps it
back out — and the pool refuses trades that would drain a reserve below a
minimum, and rejects single swaps larger than 1,000× the TAO reserve
([`InsufficientLiquidity`](/code/pallets/swap/src/pallet/mod.rs#L151)).

## Reading the pool [#reading-the-pool]

```bash
btcli query alpha-price --netuid 1 --json      # spot price now
btcli query quote-stake --netuid 1 --amount-tao 100 --json    # simulate entry
btcli query quote-unstake --netuid 1 --amount-alpha 50 --json # simulate exit
```

Spot valuation of a position (`alpha × price`,
[`stake-value-for-coldkey`](/docs/query/stake-value-for-coldkey)) marks to
the current reserve ratio and ignores what your own exit would do to it. For
what you would actually receive, quote the exit — the quote runs the real
swap math against the real reserves.


# The transaction model (/docs/concepts/transactions)

Every state change goes through one shape, whether you drive it from Python,
the CLI, or an agent tool call:

1. Describe **what** you want as an **intent** — a small serializable dataclass.
2. **`plan`** it — fee, predicted effects, warnings, policy verdict. Nothing is
   submitted.
3. **`execute`** it — sign and submit through a single policy-gated choke
   point, and get a typed result back.

## Intents [#intents]

An intent's fields are JSON-native, so it round-trips to and from a dict
without custom encoders. Each intent knows its chain call, its signer
(coldkey or hotkey), and its JSON schema. All 70+ of them are cataloged under
[Transactions](/docs/tx), one page each.

```python
import bittensor as bt
from bittensor.wallet import Wallet

wallet = Wallet(name="my_coldkey", hotkey="my_hotkey")
intent = bt.AddStake(hotkey_ss58="5F...validator", netuid=1, amount_tao=10)
```

Or build one by op name from a plain dict — how agents and tools do it:

```python
intent = bt.intents.build("add_stake", {"hotkey_ss58": "5F...", "netuid": 1, "amount_tao": 10})
```

## Plan: preview everything [#plan-preview-everything]

```python
async with bt.Subtensor() as client:
    plan = await client.plan(intent, wallet)
    plan.fee         # estimated fee (Balance)
    plan.effects     # ["stake 10 TAO to 5F... on subnet 1", ...]
    plan.warnings    # non-fatal cautions
    plan.violations  # policy violations that would block execute
    plan.ok          # no violations?
```

On the CLI, `--dry-run` on any `tx` command prints the same plan and submits
nothing.

## Execute: one choke point [#execute-one-choke-point]

```python
result = await client.execute(intent, wallet)
result.success       # bool
result.block_hash    # where it landed
```

`execute` re-plans, enforces the policy, signs with the correct key (the
intent declares whether it needs the coldkey or hotkey), submits, and decodes
the receipt. `client.execute_tool(op, args, wallet)` is the by-name variant.

## Policy: hard guardrails [#policy-hard-guardrails]

A `Policy` bounds what any execution may do. Violations raise `PolicyError` at
execute time and appear in every plan:

```python
policy = bt.Policy(
    max_fee_tao=0.1,
    max_spend_tao=5.0,
    allowed_netuids=[1, 2],
    allow_raw_calls=False,   # default: raw submit_call is refused
)
async with bt.Subtensor("finney", policy=policy) as client:
    ...
```

Intents whose spend cannot be bounded ahead of time (subnet registration,
`transfer_all`, ...) report an infinite spend, so a spend cap blocks them until
deliberately raised.

## Typed results and errors [#typed-results-and-errors]

Failures come back as data, not prose. The `error` on a failed
`ExtrinsicResult` carries the exact chain error name, a semantic
[`ErrorCode`](/docs/errors) to branch on, and a remediation hint:

```python
result = await client.execute(bt.BurnedRegister(netuid=999), wallet)
if not result.success:
    print(result.error.name)         # "SubnetNotExists"
    print(result.error.code)         # ErrorCode.SUBNET_NOT_EXISTS
    print(result.error.remediation)  # what to try next
```

Every chain error name is deliberately classified — a CI gate keeps the mapping
complete in both directions — so a failure never degrades to "unknown" without
a reason.

### Pool-level rejections [#pool-level-rejections]

Besides dispatch errors, a transaction can be rejected before it enters the
pool — the node's pre-checks fail it with `Custom error: N` instead of a
named error, surfaced over RPC as error 1010 `Invalid Transaction`. The
codes:

| Code | Name                             | Meaning                                            |
| ---- | -------------------------------- | -------------------------------------------------- |
| 0    | ColdkeyInSwapSchedule            | Coldkey has an announced swap pending (deprecated) |
| 1    | StakeAmountTooLow                | Amount below the minimum stake                     |
| 2    | BalanceTooLow                    | Not enough free balance                            |
| 3    | SubnetNotExists                  | Target subnet does not exist                       |
| 4    | HotkeyAccountDoesntExist         | Hotkey account not found                           |
| 5    | NotEnoughStakeToWithdraw         | Unstake exceeds the stake held                     |
| 6    | RateLimitExceeded                | Weight-setting or transaction rate limit hit       |
| 7    | InsufficientLiquidity            | Pool cannot absorb the trade                       |
| 8    | SlippageTooHigh                  | Execution price outside the limit                  |
| 9    | TransferDisallowed               | Transfers disabled for this operation              |
| 10   | HotKeyNotRegisteredInNetwork     | Hotkey not registered anywhere                     |
| 11   | InvalidIpAddress                 | Axon/prometheus IP invalid                         |
| 12   | ServingRateLimitExceeded         | Axon/prometheus serving rate limit hit             |
| 13   | InvalidPort                      | Axon/prometheus port invalid                       |
| 14   | ZeroMaxAmount                    | Computed max amount is zero                        |
| 15   | InvalidRevealRound               | Wrong reveal round for timelocked weights          |
| 16   | CommitNotFound                   | No matching weight commit                          |
| 17   | CommitBlockNotInRevealRange      | Reveal outside its window                          |
| 18   | InputLengthsUnequal              | Paired input vectors differ in length              |
| 19   | UidNotFound                      | Hotkey not registered on this subnet               |
| 20   | EvmKeyAssociateRateLimitExceeded | EVM key association rate limit hit                 |
| 21   | ColdkeySwapDisputed              | Coldkey swap under dispute                         |
| 22   | InvalidRealAccount               | Proxy real account invalid                         |
| 23   | FailedShieldedTxParsing          | Shielded payload failed to decode                  |
| 24   | InvalidShieldedTxPubKeyHash      | Shielded payload key hash mismatch                 |
| 25   | NonAssociatedColdKey             | Coldkey does not own this hotkey                   |
| 26   | DelegateTakeTooLow               | Take below the allowed minimum                     |
| 27   | DelegateTakeTooHigh              | Take above the allowed maximum                     |
| 255  | BadRequest                       | Catch-all for anything else                        |

Code 6 covers weight-setting and general transaction rate limits; axon
serving has its own code 12.

## Fees [#fees]

A fee-bearing extrinsic normally pays two components in TAO from the signer's
free balance: a **weight fee**, linear in the call's dispatch weight, and a
**length fee** of 1 rao per byte of the encoded extrinsic. The estimated fee is
withdrawn before the call runs — insufficient balance rejects the transaction
outright. After execution, TAO fees are corrected for actual dispatch weight
where the call reports it; a failed call still pays its resulting fee. The
final fee and any tip are **recycled** by reducing total issuance instead of
being paid to the block author. `plan.fee` (and the `--dry-run` output) is the
chain's estimate before anything is signed.

EVM base and priority fees follow the same recycling path. For a small set of
unstake-side calls (`remove_stake` and friends), a signer with no TAO can have
the fee taken in alpha instead. The alpha is sold for TAO and the resulting TAO
is recycled atomically; alpha-paid transaction fees are final rather than
post-dispatch adjusted.

The validator hot path is free: [`set-weights`](/docs/tx/set-weights),
[`commit-weights`](/docs/tx/commit-weights),
[`reveal-weights`](/docs/tx/reveal-weights) and their batch and timelocked
variants pay no transaction fee, as do [`serve-axon`](/docs/tx/serve-axon)
and take changes. Calls outside the alpha-fee fallback set require TAO.

Staking, unstaking, and stake moves additionally pay a pool swap fee on the
amount transacted — a property of the swap, not the extrinsic; see
[swap fees](/docs/concepts/money#swap-fees).

## Rate limits [#rate-limits]

Chain rate limits are block-based cooldowns armed only by **successful**
operations — a failed call can be retried immediately. Notable defaults
(governance-settable):

* Delegate-take changes ([`increase-take`](/docs/tx/increase-take) /
  [`decrease-take`](/docs/tx/decrease-take)): once per 216,000 blocks
  (\~30 days). Childkey-take changes
  ([`set-childkey-take`](/docs/tx/set-childkey-take)) have the same limit.
* [`set-children`](/docs/tx/set-children): once per 150 blocks (\~30 minutes)
  per subnet.
* [`swap-hotkey`](/docs/tx/swap-hotkey): a global cooldown (live value:
  [`tx-rate-limit`](/docs/query/tx-rate-limit)) plus a per-subnet interval of
  7,200 blocks (\~1 day).

## Mortality [#mortality]

Extrinsics are signed with a mortal era: valid for 128 blocks (\~25 minutes)
by default, after which an unincluded transaction lapses instead of lingering
in the pool indefinitely. `execute` and `submit_call` take a `period=`
argument to change it (`period=None` signs an immortal transaction);
MEV-shielded inner extrinsics use a shorter 8-block era — the chain rejects
shielded wrappers (top-level or
[proxied](/docs/concepts/advanced#proxied-carriers)) signed with anything
longer.

## The CLI is the same machinery [#the-cli-is-the-same-machinery]

Every intent is `btcli tx <op-name>`; the command's options are generated
from the intent's fields, so the CLI and SDK can't diverge. Interactive
sessions prompt for missing required options and confirm before submitting;
`--yes` skips confirmation, and a non-interactive session without `--yes` is
declined rather than left hanging.

