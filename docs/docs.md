# Almanac docs

Version 0.2, 16 December 2026. Realms: almanacdb (database), watchtower (reference consumer), arena (disputes). API: Register/Fund/Submit/GetCanonical/GetLatest/Corrections, Open/Resolve/ReceiptOf, RegisterProvider/Report/GetFinal/Assert/Challenge/Vote/Finalize/AssertionResult.

Live links (checked 16 Dec 2026): Onyx almanacdb/watchtower/arena HTTP 200; mainnet almanac HTTP 200; mainnet almanacdb/watchtower/arena broadcast, GPAS enable pending (404 until enabled). Deployer g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9, mainnet balance 25.3806 GNOT at check time.

## Abstract
Prediction markets settle badly when the creator is also the resolver, when
price oracles cannot answer non-price questions, and when public sources
correct data after settlement. Almanac is a shared database of exact-time
real-world measurements with bonded providers, first-print records,
correction annotations, settlement receipts, and an assertion/challenge
arena for questions outside the catalog. Markets read one public record
instead of trusting private resolvers.

## 1. Problem
Markets run without Almanac; settlement is the weak point. At Delphi scale
(100+ markets) each market needed specific data at a specific time. Repeating
keeper and resolver work per market wastes money and creates private truths.

## 2. Design
Fusion of two proven machines:
- Flare-style data engine: independent bonded providers fetch named public
  sources, quorum of 3, median wins, outliers slashed 10% of bond.
- UMA-style dispute engine: assertions stand behind a bond, equal-bond
  challenges escalate to a jury of bonded providers (>=5 GNOT) who see an
  evidence packet. Winner takes 90% of the loser bond, jurors split 10%.
- Almanac's own layer: 800-series catalog (788 WSV Pegelonline river gauges,
  12 METAR temperatures), 7 seed series, exact-time first-print records,
  corrections as annotations, receipts that pin the record used.

Realms: almanacdb (database), watchtower (reference consumer), arena
(disputes). Keeper rule: no exact timestamp, no post. Never the nearest value.

## 3. Economics
Reading public APIs is free; gas and storage per reading are the real cost.
Activating a series locks a 5 GNOT deposit funding its keeper. Catalog
series activate on demand, so gas follows demand. Series without funds stop
posting; history stays readable on-chain. Anyone can run a keeper.

## 4. Why not existing oracles
Waag/Tapster/Clarion answer prices. Seerhall juries without a data engine.
UMA settles assertions without finding or archiving data. Flare proves
feeds/attestations, not Gno settlement receipts. Almanac supplies the shared
measurement layer underneath many markets.

## 5. Status and limits
Onyx: almanacdb, watchtower and arena live (HTTP 200, rechecked 16 Dec 2026 ~14:00 WIB). Mainnet: all three broadcast (heights 2320381/2320383/2320385),
GPAS pending, nothing mainnet-live claimed. Source truth still matters: a
wrong source yields a well-audited wrong record until a correction lands.

## 6. Sustainability: who pays, in plain numbers
Almanac has no token and no emissions. Every reading is paid by somebody
specific, or it does not happen.

- **Series deposit.** Registering a series locks 5 GNOT. That deposit funds
  keeper stipends (design rate 0.1 GNOT per accepted original reading), so
  one deposit covers about 50 readings before refills.
- **Settlement fee.** Design rate 0.02 GNOT per paid settlement read, credited
  to the series fund. Honest math: five paid settlements cover one keeper
  stipend. Fees alone do not sustain a series nobody settles against.
- **Sponsor.** The market creator who needs a series, or anyone who wants it
  alive, tops up the series fund. This is the main refill path for the long
  tail, not fees.
- **Bonds.** Providers bond at least 1 GNOT to report; jurors need at least
  5 GNOT bonded. Outlier reports lose 10% of bond to the slash pool.
  Assertion and challenge bonds are equal (minimum 1 GNOT); winner takes the
  loser bond minus 10%, jurors split that 10%. Disputes pay for themselves.
- **Cadence discipline.** Hourly only for series with live markets. Daily or
  on-demand for the catalog long tail. A series with an empty fund stops
  posting; its history stays readable forever. No firehose, no gas bonfire.

Worked example at GNOT ~$0.042 (16 Dec 2026): one hourly series costs about
720 readings/month = 72 GNOT of stipends (~$3) plus gas/storage. One daily
series costs about 3 GNOT/month of stipends. The expensive part is never the
public API (free) — it is on-chain storage per reading, which is exactly why
cadence follows demand.

Break-even rule: a series is sustainable when
`deposit refills + sponsor top-ups + settlement fees >= readings x (stipend + gas/storage)`.
If that inequality fails, the series pauses instead of silently draining a
treasury. Graceful degradation is a feature, not a failure mode.

## 7. Roadmap: the $10k scenario and 10k settlements
Two different "10k" targets, kept separate on purpose.

**If $10,000 of runway arrives** (prize, retention, or grant — none is
guaranteed): roughly 40% keeper/provider incentives for seed series,
25% security review and the contract fixes in section 9, 20% catalog
expansion beyond rivers/temperature (air quality, rainfall, local commodity
prices from named public APIs), 15% consumer integrations and docs.
No token launch is funded by this budget.

**10,000 settlements** is the usage milestone that would make fees real:
at 0.02 GNOT per settlement that is 200 GNOT of series-fund inflow, enough
for about 2,000 keeper stipends. Until then, deposits and sponsors carry
the system and fees are a refill trickle, not the business model.

Phases:
1. **Now:** Onyx realms live; mainnet fusion broadcast, GPAS enable pending;
   three series activated first, ~10 GNOT kept for transactions.
2. **Next:** mainnet receipts from real samples; first external consumer
   realm settling from Almanac; provider set beyond the founding keeper.
3. **Then:** catalog tiers in the app, sponsor top-up flow, assertion
   evidence packets, public keeper dashboard.
4. **Later, only if usage demands it:** the tokenization question in
   section 8, decided in the open with legal review.

## 8. Tokenization and exit liquidity: possibility, not a promise
**There is no Almanac token. None is promised, pre-sold, or implied.**
GNOT is the only money in the system today: deposits, bonds, fees, stipends.

Tokenization is listed here only because judges and users ask. If it were
ever explored, the honest version would need: proven settlement volume
(section 7), a legal opinion, a governance or fee-sharing purpose that GNOT
cannot serve, and a public decision process. A token issued before usage
would be speculation stapled to a database, and it would not make a single
reading more true.

Exit liquidity, honestly:
- **Provider bonds** are withdrawable from the arena (`WithdrawBond`).
  Known weakness: withdrawal is currently possible while reports or votes
  are pending; locking bonds until finalization is a listed fix (section 9).
- **Series deposits** are locked in the current realm design with no refund
  path. That is a real dead-end cost for sponsors today; a refund-after-
  dormancy rule is a listed fix, not a shipped feature.
- **Slash pool** accumulates slashed bond and jury-fee remainders with no
  withdrawal path in the current code. It is locked by design accident, not
  by policy, and must be governed explicitly in the next version.
- No buyback, no liquidity pool, no secondary market is promised for any
  Almanac position. Anyone funding a series should assume the deposit is
  spent on readings, not invested.

## 9. Risks and dead-end costs (cost buntu)
- **First-print poisoning.** `Submit` is permissionless: anyone can race the
  keeper and pin a wrong first print for a series/time. Corrections annotate
  but never replace it. Mitigation path: provider-quorum canonicalization
  from the arena before a reading becomes settlement-grade.
- **Bond-withdrawal evasion.** A provider can report an outlier and withdraw
  before the third report finalizes and slashes. Fix: withdrawal lock while
  reports/assertions/votes are open.
- **Jury no-show.** With zero votes, a challenged assertion resolves for the
  proposer by tie rule. Fix: minimum jury quorum or bond refund on no-show.
- **Interested jurors.** Proposer/challenger are not excluded from voting if
  they hold jury bond. Fix: party exclusion.
- **Locked funds.** Series deposits and the slash pool have no exit in the
  current code (section 8). Money in can become money stuck; amounts are
  small by design until fixes ship.
- **GPAS and platform risk.** Broadcast realms stay inert until GPAS
  enables them; review can delay or reject. Mainnet storage deposits are
  charged at enable and are not refundable.
- **Source risk.** A named public source can be wrong, late, or change its
  API. Almanac proves what the source said and when; it cannot make the
  source right.
- **Thin demand risk.** If no market settles from Almanac, fees stay near
  zero and only sponsored series live. The catalog then remains a menu,
  not a network. That outcome is survivable but it is not victory.

## 10. What we will not claim
No token. No promised yield. No 800 live feeds (800 ready to register).
No mainnet-live claim before GPAS enable answers. No "trustless" claim for
source data. Almanac sells auditability and shared settlement, nothing else.
