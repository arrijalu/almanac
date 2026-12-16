# Almanac Fusion UMA+Flare — Evidence 16 Dec 2026

Routing: Astra direct via ByKitsune connector (1 call, gpt-6.2-astra, 9,719 token total), Hermes #1 executor deterministik saja (test/deploy). Chain Hermes Astra/Luna dihentikan sebelum burn.

## Build
- Fondasi wide (sudah ada): r/almanac multi-series (register/submit/settle/credit/getters), r/watchtower consumer receipt, keeper/catalog 800 series siap register (788 WSV + 12 METAR, terverifikasi live), seed 7 series.
- Baru: r/arena (Astra) — provider bond, Report quorum 3 median finalize, outlier slash 10%, Assert/Challenge bond sama, jury provider bond>=5 GNOT vote, Finalize payout winner 90% loser bond + 10% jury, GetFinal/AssertionResult API, Render bounded.
- Fix deterministik: package arena, unsafe.OriginSend, banker.NewBanker(BankerTypeRealmSend).

## Test (Hermes executor)
- gno fmt/lint bersih; gno test ok: r/arena, p/almanactypes, r/watchtower, r/almanac.
- keeper unittest 4/4 OK.
- Filetest arena: 3 provider, median 101, outlier bond 1,000,000->900,000, slashPool 100,000.

## Deploy Onyx
- almanacdb + watchtower live HTTP 200: https://onyx.testnets.gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanacdb , /watchtower. Seed 7 series submitted, watch Kaub obs 1797403500 finisher menunggu resolve.
- arena addpkg height 1895234, tx fjy1YomQD8/+4rJn8ze7KpHwdUzOlgp1kJe4uKwv0+E=, gas used 12,282,436. Link masih 404 = GPAS inert sampai enable (pola sama mainnet almanac enabling ~1 jam). Belum klaim arena live-render.

## Mainnet preview (belum deploy, tunggu ACC)
- Path: gno.land/r/g188r9satdtuxv3e80s388nl8qkrtuarc78p23m9/almanacdb + /watchtower + /arena (almanac/riverwatch narrow sudah broadcast GPAS).
- Estimasi dari Onyx gas: arena ~12.3M gas; total 3 realm + seed + watch/resolve perkiraan <6 GNOT gas+storage (narrow 2 realm terbukti 5.56 di Onyx, mainnet baru 0.20 sebelum enable). Saldo mainnet deployer 31.50 GNOT cukup.
- Urutan: GPAS enable arena Onyx -> bukti bond/assert live -> ACC -> deploy mainnet 3 realm -> seed -> watch/resolve -> update repo/website/video -> submit ACC.

## Mainnet deploy (ACC Jallu 13:37 WIB 16 Dec)
- Executor deterministik Hermes #1, simulate-only sebelum tiap addpkg, tanpa model credit.
- Saldo sebelum 29.38 GNOT (storage almanac narrow tertagih saat GPAS enable; link narrow almanac kini HTTP 200, riverwatch masih 404 antre).
- p/almanactypes height 2320377 tx bGZNu3iesVdiRlUvTG+jBk/nmiIXc74Uri1QsTKwCPE= gas 34,834,147
- r/almanacdb height 2320381 tx tqACxuqWzTnOZSIExmW+180+we1gTDbVy12WV5r1rVo= gas 77,457,750 (wanted dinaikkan 60M->150M setelah sim out-of-gas)
- r/watchtower height 2320383 tx hkKWwM1unmVniR6DCuZJT86aE1tI12xH7Wbd9+q9jHs= gas 13,651,259
- r/arena height 2320385 tx pM8ZTlK/WQd0MgZQ255dUwL/Dgb95eGkP4YRUJ7iTcg= gas 12,282,539
- Saldo sesudah 25.3806 GNOT (terpakai ~4.0, dalam preview <6; storage GPAS enable menyusul).
- Link 3 realm masih 404 = GPAS inert, pola enable ~1 jam+review.
- Finisher systemd almanac-fusion-finish.service aktif di .102: tunggu enable -> Register rhine-kaub (deposit 5 GNOT terkunci; seed 7 butuh 35 > saldo, jadi 1 series dulu) -> Open watch -> Submit sample asli -> Resolve -> arena RegisterProvider 5 + Assert 1 + Challenge 1 (key kedua didanai 2) + Vote -> Finalize setelah jury window 2 jam. Log evidence/mainnet-fusion-finish.log di .102.
- PENDING verifikasi: GPAS enable, link 200, tx seed/watch/resolve, arena finalize, saldo akhir. Jangan klaim live sebelum itu.

## Contract safety + live check (16 Dec ~13:52 WIB)
- Onyx HTTP 200: almanac, riverwatch, almanacdb, watchtower, arena (arena now enabled).
- Mainnet HTTP 200: almanac only. riverwatch/almanacdb/watchtower/arena 404 = GPAS inert; qfile arena mainnet "not available" confirms.
- On-chain source verified renamed: arenaAddr=PackageAddress(gno.land/r/g188.../arena), almanacdb imports p/g188.../almanactypes. Repo dev/... paths are pre-rename templates.
- Balances: Onyx deployer 279.4823 GNOT, mainnet 25.3806 GNOT.
- Onyx renders: almanacdb "No series registered yet", watchtower "No watches yet", arena providers/reports/assertions 0. Seed/watch proof NOT yet on fusion realms.
- Safety findings (fix before scaling real money): permissionless Submit first-print poisoning; WithdrawBond anytime (slash evasion, jury exit); jury no-show tie -> proposer wins; proposer/challenger can vote; slashPool + series deposits locked no exit; arena Report no obs/digest validation, finalizes at exactly 3 reports.
- Video v2 96s app demo gate PASS frozen 19.7%.
- Docs/whitepaper v0.2: sustainability, roadmap $10k + 10k settlements, tokenization possibility only (no token promised), exit liquidity limits, risks/dead-end costs.
