# Almanac — a data machine and a dispute machine for Gno.land

**In one sentence:** Almanac stores real-world measurements on Gno.land
(river levels, temperatures, and more) so any app can ask *"what was the
value at exactly this time?"* — and when people disagree about an answer,
a bond-and-jury system settles the dispute.

Think of it as two machines joined together:

- **A data machine, in the style of Flare.** Many providers fetch data
  from named public sources. Their reports are combined (median of a
  quorum), bad outliers are punished, and the result is stored forever
  with its evidence.
- **A dispute machine, in the style of UMA.** Anyone can assert an
  answer by putting up a bond. If nobody challenges it, it becomes
  final. If someone challenges with an equal bond, a jury of bonded
  providers votes, and the loser pays.

## The problem

Prediction markets and settlement apps need answers about the real
world: *was the Rhine at Kaub at least 200 cm at 03:15? Was Warsaw
below freezing at 06:00?* Today on Gno.land:

1. Price oracles answer "price now" — not river levels, temperatures,
   or any value at an exact past time.
2. Market creators often resolve their own markets. You must trust them.
3. Public sources sometimes correct their data later. Without a saved
   first version, nobody can prove which value a settlement used.
4. With 100+ markets, every market team searching for data and building
   its own resolver repeats the same work 100+ times.

Almanac is the shared layer underneath: register a data series once,
providers keep it fed, every app reads the same record, and disputes
are settled only when someone actually disagrees.

## How it works

### 1. Series and the 800-series catalog (the Flare-style part)

A **series** is one measurable thing: a name, a named public source, a
unit, a reporting period, and a sane value range. Example:
`rhine-kaub` = Rhine water level at Kaub, in centimetres, from WSV
Pegelonline, every 15 minutes.

We generated a catalog from the live public APIs: **800 series ready to
register** — 788 WSV Pegelonline river gauges across Germany + 12 METAR
airport temperature stations (`keeper/catalog.py` regenerates it).
"Ready to register" is the honest wording: the catalog exists and is
verified against the live APIs, but the 800 are **not** all registered
on-chain. A series goes on-chain when someone needs it and funds it.
That keeps gas costs proportional to real use, not to catalog size.

The first **seed of 7 series**: `rhine-kaub`, `rhine-mainz`,
`rhine-koeln`, `rhine-bonn` (cm), `temp-warsaw`, `temp-berlin`,
`temp-munich` (tenths of °C). See "Status" below for exactly how far
the seed has got on each network — we do not claim more than is proven.

### 2. Readings: first print wins, corrections are linked

A keeper (anyone can run one; `keeper/keeper_wide.py`) fetches the
reading for an exact observation time from the public source and posts
the value, the time, a source reference, and a SHA-256 digest of the
source bytes. If the exact timestamp is missing, the keeper fails
closed — it never substitutes a nearby value.

The first reading posted for a (series, time) becomes the **canonical**
record and can never be edited or deleted. If the source later
corrects the value, the correction is stored as a linked record next
to the original. History is never silently rewritten, so a settlement
receipt always points at the exact record it used.

### 3. Providers, quorum, median, slashing (in `r/arena`)

Providers register with a bond (minimum 1 GNOT). For a given series and
time, providers report values; once 3 reports exist, the **median**
becomes final. A report far from the median is an outlier: its
provider loses 10% of their bond to a slash pool. This is the
Flare-style aggregation, applied to non-price measurements.

### 4. Assertions, challenge, jury (the UMA-style part, also `r/arena`)

For questions that are not in the catalog, anyone can **assert** an
answer with evidence and a bond (minimum 1 GNOT). Then:

- No challenge within 1 hour → the assertion is final, bond returned.
- A challenger posts an **equal bond** within the hour → the case goes
  to a jury. Jurors are providers with a bond of at least 5 GNOT;
  they vote during the following hour, looking at the evidence both
  sides posted.
- After the jury window, anyone can finalize. The winner gets their
  bond back plus 90% of the loser's bond; the remaining 10% is split
  among jurors who voted with the winner.

Normal cases stay cheap (no voting at all). Only real disputes pay for
a jury.

### 5. Consumers settle against receipts (`r/watchtower`)

Watchtower is the reference consumer, the pattern any market can copy:
open a threshold watch on any series at a future exact time
("Kaub ≥ 200 cm at 03:15"), then anyone resolves it. Resolution reads
the canonical Almanac record once and stores a **receipt** — record ID,
value, threshold, result — forever. Later corrections cannot change
the receipt, so anyone can replay and audit the decision.

## Status — honest, as of 16 Dec 2026

Deployer namespace: `g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9`

- **Website:** https://arrijalu.github.io/almanac/
- **Demo video (96s):** https://arrijalu.github.io/almanac/almanac-fusion-demo-96s.mp4

### Onyx testnet (onyx-1) — full seed proof landed 16 Dec

| Realm | Link | Status |
|---|---|---|
| almanacdb | https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanacdb | live; 7 seed series registered (heights 1901381–1901387), real keeper samples submitted for all 7 (heights 1901394–1901400) |
| watchtower | https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/watchtower | live; watch #1 watch #1 opened (height 1901401, tx `UDOjfnUCz0B9peh3VIvau+mY9TzOGxoFfPYmCMKy9Uc=`, `rhine-kaub` obs 1797426900 >= 190), resolution pending that exact-time sample |
| arena2 | https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/arena2 | live; jury cycle (register provider / assert / challenge / vote) running on Onyx 16 Dec evening; finalize only after the 2-hour challenge+jury window via a scheduled finisher — **not** claimed finalized yet |

Seed series: `rhine-kaub`, `rhine-mainz`, `rhine-koeln`, `rhine-bonn`
(cm, WSV Pegelonline, 900s period) and `temp-warsaw`, `temp-berlin`,
`temp-munich` (deciC, aviationweather METAR, native observation
timestamps — METAR reports are not aligned to a fixed period grid, so
these series register `periodSec=0`, the realm's native-timestamp mode).
Every height and tx hash: [docs/evidence-onyx-proof-16dec.md](docs/evidence-onyx-proof-16dec.md).

### Gno.land mainnet (gnoland-1)

Fusion realms are GPAS-enabled and live (HTTP 200):

| Realm | Link | Status |
|---|---|---|
| almanacdb | https://gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanacdb | live; `rhine-kaub` registered. Fusion `Submit` has **not** landed yet: its storage charge is 688300ugnot and the deployer balance after the narrow proof below is 73300ugnot, so the sample cannot be paid for without a top-up. Disclosed, not claimed. |
| watchtower | https://gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/watchtower | live; watch #1 (`rhine-kaub` obs 1797415200 >= 190) is **pending** until the almanacdb sample above lands |
| arena2 | https://gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/arena2 | live, empty (0 providers/assertions). Mainnet arena round **skipped** — bond funding does not fit the remaining balance; the arena jury cycle is proven on Onyx instead (above). `temp-warsaw` mainnet registration likewise skipped for balance. |

Narrow version (single Kaub series, `r/almanac` + `r/riverwatch`) —
mainnet end-to-end proof landed 16 Dec:

- `almanac` Post, Kaub **199 cm** at 2026-12-16 07:30 UTC — height
  **2326148**, tx `Q++j2/lhwlqlIuJzyrIFWBgRIDnJa4z0jvOPQZ74UMg=`
  (https://gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac)
- `riverwatch` Resolve, watch #1 threshold 190 cm, **met=true** —
  height **2326151**, tx `4JL/fAO+J+L7mBNZOgibqesul0VSzJP/rboTK+BREJo=`
  (https://gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/riverwatch)

Earlier deployment heights/tx hashes:
[docs/evidence-fusion-16dec.md](docs/evidence-fusion-16dec.md) and
[docs/evidence-mainnet-16dec.md](docs/evidence-mainnet-16dec.md).

### The deposit math, plainly

Registering a series locks a **5 GNOT deposit** that funds its
keepers. The full seed of 7 locks 7 × 5 = **35 GNOT** — done on Onyx
testnet above. On mainnet the deployer funded what it could:
`rhine-kaub` registered, watch opened, narrow proof resolved; the
remaining 73300ugnot does not cover the fusion sample's 688300ugnot
storage charge, a Warsaw registration, or arena bonds, and no top-up
was made. Anyone can register and fund any catalog series themselves —
registration is permissionless.

## Money model

- Series deposit (5 GNOT) + funding from sponsors/markets pays keeper
  stipends (0.1 GNOT per inserted reading) from that series' own
  reserves only. A series with no funds stops getting new readings;
  its history stays readable forever.
- Provider and assertion bonds make lying expensive: outliers are
  slashed 10%, a losing assertion/challenge bond pays the winner and
  the jury.
- Data sources are public APIs (WSV Pegelonline, aviationweather
  METAR) — no licence cost. Keepers are replaceable couriers; if we
  stop running ours, anyone else can run one.

## How to integrate

Read a canonical value from your realm:

```go
import almanac "gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanacdb"

value, anchor, recordID, ok := almanac.GetCanonical("rhine-kaub", obsUnix)
obs, value, anchor, recordID, ok := almanac.GetLatest("temp-warsaw")
```

Store `recordID` in your receipt — that pins the exact evidence your
settlement used. For threshold settlement, copy the watchtower pattern
(`Open` → `Resolve` → `ReceiptOf`). For questions outside the catalog,
use the arena: `Assert` with a bond, wait out the challenge window,
then read `AssertionResult(id)`; for provider-aggregated values read
`GetFinal(series, obs)`.

Note on paths: sources in this repo use the development paths
(`gno.land/r/dev/almanac_v1`, `gno.land/r/dev/watchtower_v1`,
`gno.land/r/dev/arena`) that the deploy step renames into the deployer
namespace above.

## Repository layout

- `r/almanacdb/` — multi-series database: `Register`, `Submit` /
  `SubmitVolunteer`, `GetCanonical`, `GetLatest`, `Corrections`,
  `Fund`, `GetSeriesRules`.
- `r/watchtower/` — threshold-watch consumer with immutable receipts.
- `r/arena/` — provider bonds, quorum/median reports with outlier
  slashing, assert/challenge/jury/finalize.
- `r/almanac/`, `r/riverwatch/` — the earlier narrow single-series
  version, kept as the proven reference loop.
- `keeper/` — `catalog.py` (regenerates the 800-series catalog from
  live APIs), `keeper_wide.py` (fetches the 7 seed series, fail-closed,
  dry-run JSON), plus the narrow keeper.
- `docs/` — deployment evidence and the UMA/Flare benchmark analysis.

Known gap: `almanacdb` imports the shared types package
`gno.land/p/dev/almanactypes_v1`. It is deployed on Onyx and mainnet
(height 2320377), but its source snapshot was not in the fusion source
bundle used for this repo update; adding it is the next repo task.

## Tests

On the builder host (16 Dec): `gno fmt`/lint clean; `gno test` passes
for `r/arena`, `p/almanactypes`, `r/watchtower`, `r/almanac`; keeper
unit tests 4/4. This repo-update machine has no `gno` toolchain,
so tests were not re-run here — run them with:

```
gno test ./r/...
python3 -m unittest discover -s keeper -p 'test_*.py'
```

## How this maps to the Gnome Tavern rubric

- **Technical quality (40%)** — multi-series registry with first-print
  and linked corrections, exact-time fail-closed keeper with source
  digests, provider quorum/median with slashing, bond/challenge/jury
  disputes, consumer receipts, Onyx live + mainnet broadcast.
- **User appeal (20%)** — a market creator no longer builds a resolver
  or resolves their own market; a user opens a receipt and sees the
  series, time, value, source, digest, and threshold behind a result.
- **Creativity (20%)** — not another price oracle and not another
  market: a shared measurement + dispute layer under many markets,
  Flare-style data with UMA-style optimistic disputes, shaped by the
  exact-time/source-ambiguity lessons of running 100+ Delphi markets.
- **Docs/demo (20%)** — this README, evidence docs with heights and tx
  hashes, and one demo flow: pick a series → open a watch → keeper
  posts real data → watch resolves → receipt opens → challenge path
  shown for a wrong assertion.

## Trust limits — read this

Almanac proves **attribution and reproducibility, not truth**. A
reading is only as honest as its named public source and the keeper
who posted it; the digest lets anyone check the claim against the
source bytes, corrections and challenges make disagreement public and
expensive, but nothing forces a first writer to be honest. River
gauge level is not river depth, and nothing here is a navigation or
safety advisory.
