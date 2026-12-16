# Almanac Onyx proof — 16 Dec 2026 (onyx-1)

Deployer `g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9`. Every call was
simulate-only checked before broadcast. Gas-fee 10000ugnot where the
chain minimum (1ugnot/1000gas on gas-wanted) allowed; `Submit` calls
needed 11227–16427ugnot because their gas-wanted exceeds 10M.

## Register 7 seed series (5 GNOT deposit each)

| Series | Height | Tx |
|---|---|---|
| rhine-kaub | 1901381 | `4rE6kGm50zTAB/vImeTne/6Mk2X6CevdQRg28BENt0M=` |
| rhine-mainz | 1901382 | `j/Uwd/uMHW95lnpZlVUs8EKtef4lw9C65Ek65PZ575g=` |
| rhine-koeln | 1901383 | `cLSwG4Jbg7aYg26Mvm90IDhahWHhNC0kKDk7Rmh3hks=` |
| rhine-bonn | 1901384 | `y1YolRCWY5hH2P8Y4Jz8Wvo5YOxABoqW3YaktyRh8Zg=` |
| temp-warsaw | 1901385 | `liKNidXXvegvvRHR3zz+ma9/h179J6YI83LY0iSwQxo=` |
| temp-berlin | 1901386 | `kUE7SQgCnEc+9hHgbbJHMyjeHk4LZdl0onAzoPIsRLo=` |
| temp-munich | 1901387 | `oC81DnmKz4CM/GFO77J6ApUxhlx+GV/sEa/GlFYdefw=` |

Temp series register `periodSec=0` (native METAR timestamps): real
METAR observation times (e.g. Berlin :50) are not aligned to a
900/1800s grid and `Submit` would panic on period violation otherwise.

## Submit real keeper samples (keeper/keeper_wide.py, live sources)

| Series | Obs (unix) | Value | Height | Tx |
|---|---|---|---|---|
| rhine-kaub | 1797425100 | 198 cm | 1901394 | `7TP/JNld+RnfTHVEsjcHCPsdmFJxgggcFUFHMAQMilM=` |
| rhine-mainz | 1797425100 | 281 cm | 1901395 | `XWfR2ZlJQF3kCqqCo37WuLJbuPaymsAG9gN1w9t5gKo=` |
| rhine-koeln | 1797425100 | 306 cm | 1901396 | `cLzQ34VCx5QPPBtmQ8MaUZbmncIwNZDG1AtQzfJW+xg=` |
| rhine-bonn | 1797425100 | 293 cm | 1901397 | `y3v8Peg6oQNt3j4YHwxYKzhqW9P6UzroHA2B/6KSxJg=` |
| temp-warsaw | 1797424200 | 70 deciC | 1901398 | `EChhTBtxpucNzgLmoeUlGaYGQ5cowHsMm62z8YNtau0=` |
| temp-berlin | 1797425400 | 100 deciC | 1901399 | `1030Q62p/uIYEkndGQSMk9ETeFZ8PYtWHNJjAXKi1cw=` |
| temp-munich | 1797425400 | 90 deciC | 1901400 | `zEcQ8dxuRUqP+8tmy0BSrb0zvCdQrX0yEda0qtlqisw=` |

## Watchtower

- Open watch #1: `rhine-kaub` obs 1797426900 (2026-12-16 13:15 UTC)
  >= 190 — height 1901401, tx `UDOjfnUCz0B9peh3VIvau+mY9TzOGxoFfPYmCMKy9Uc=`.
  Resolve follows once the exact-time Kaub sample is posted by the keeper.

## Arena2

Jury cycle (fund jury/challenger, RegisterProvider 5 GNOT, Assert
1 GNOT, Challenge 1 GNOT, jury Vote) runs after the watch resolves;
Finalize is scheduled after the 2-hour challenge+jury window. Heights
for those steps are appended here once landed — not claimed before.
