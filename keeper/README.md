# Keeper

The keeper is the off-chain half of Almanac. For a target observation time it:

1. Fetches the WSV PEGELONLINE Kaub W sample for that **exact** timestamp
   (no rounding, no nearest-sample substitution).
2. Saves the raw response bytes and computes their SHA-256 digest.
3. Posts `(t, cm, digest)` to the almanac realm.
4. Fails closed: missing exact-time sample, malformed payload, or digest
   mismatch means no post, ever.

The digest stored on-chain is what lets anyone later check a root against
the exact source bytes the keeper saw.

`keeper.py` is preview-only (no signer or broadcast path); posting is done
by the deploy executor with the realm `Post` call. Run its tests with:

```
cd keeper && python3 -m unittest test_keeper -v
```
