# Almanac — exact-time river evidence on Gno.land

Ask why a river watch triggered at noon, and Almanac shows the exact gauge
reading the rule used — even after someone files a correction.

Almanac is a public, append-only archive of exact-time water-level readings
for one station: WSV PEGELONLINE station **KAUB** on the Rhine (station
25700100, timeseries W, centimetres relative to gauge datum, one sample every
15 minutes). The first post for an observation time becomes the canonical
**root** for that time and can never be edited or deleted. Later claims about
the same reading are annotations — an equal value corroborates, a different
value proposes a correction — and annotations never change the root.

**Riverwatch** is the demonstration consumer: anyone opens a threshold watch
on a future exact observation time; anyone later resolves it. Resolution
reads only `almanac.RootAt(t)` and persists the receipt (root id, observed
time, value, threshold, result) exactly once. A later correction cannot
rewrite the receipt, so the decision can be replayed and audited forever.

## Live deployments

Deployer namespace: `g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9`

| Network | Realm | Path | Status |
|---|---|---|---|
| Gno.land mainnet (gnoland-1) | almanac | `gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac` | addpkg height 2319050; GPAS passed, enabling 2026-12-16 13:12 WIB |
| Gno.land mainnet (gnoland-1) | riverwatch | `gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/riverwatch` | addpkg height 2319052; GPAS review pending at time of writing |
| Onyx testnet | almanac | https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanac | live, HTTP 200 |
| Onyx testnet | riverwatch | https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/riverwatch | live, HTTP 200 |

Mainnet realms are inert until GPAS enables them; the mainnet watch/post/
resolve proof lands after enable. Full tx hashes and heights:
[docs/evidence-mainnet-16dec.md](docs/evidence-mainnet-16dec.md) and
[docs/evidence-onyx-16dec.md](docs/evidence-onyx-16dec.md).

On Onyx the full loop already ran with real data: watch #1 (threshold
200 cm) resolved `met=true` against the exact 2026-12-16T03:15:00+01:00 Kaub
sample (200 cm), pinning root #1.

## Verify in 3 steps

1. Open a resolved watch on riverwatch; note the pinned rootID, observed
   time, and cm value in the receipt.
2. Open that observation on almanac; compare value, time, poster, digest.
3. Fetch the WSV PEGELONLINE Kaub W sample for that exact timestamp and
   compare it — and the saved-bytes digest — against the root. Annotations
   may disagree; the root and the receipt do not move.

## Layout

- `r/almanac/` — first-print archive: `Post`, `Annotate`, scalar reads
  (`RootAt`, `ValueOf`, `DigestOf`, …), bounded `Render`.
- `r/riverwatch/` — threshold watch: `Open`, `Resolve`, immutable receipt
  reads (`PinnedRoot`, `ReceiptOf`, …), bounded `Render`.
- `keeper/` — off-chain keeper that fetches the exact-timestamp WSV sample,
  digests the saved bytes, and posts; fails closed on any mismatch
  (see [keeper/README.md](keeper/README.md)).
- `docs/` — deployment evidence (heights, tx hashes, GPAS state).

## Tests

```
gno test ./r/...
```

Both realm suites pass (duplicate-race first-wins, invalid writes leave no
partial index, annotate never changes root, missing exact time stays
pending, pagination beyond ten, lifecycle receipt immutable, threshold
equality, below-threshold, no backdating). Keeper unit tests: 6/6.

## Trust limits — read this

Almanac proves **attribution and reproducibility, not truth**. If the first
post for a time is false, consumers of that root will be wrong forever; the
digest lets anyone check the claim against the saved source bytes, and
annotations make disagreement public, but nothing here can force the first
writer to be honest. Riverwatch is a demonstration, not an official
navigation or safety advisory. Gauge level is not river depth.
