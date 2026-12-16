# Almanac Fusion UMA + Flare — Benchmark dan Proposal POV Juri

## Jawaban sederhana

Paham. Almanac bukan satu sungai, bukan oracle harga, dan bukan prediction market baru.

**Almanac adalah mesin data + mesin sengketa untuk Gno.land.**

- Dari **Flare** kita ambil mesin datanya: banyak provider mengambil data luar, menyepakati hasilnya, lalu aplikasi memakai bukti itu.
- Dari **UMA** kita ambil mesin sengketanya: jawaban dianggap benar dulu dengan bond, orang bisa challenge, dan hanya kasus sengketa yang naik ke jury.
- Dari **pengalaman Delphi** kita tambah yang dua-duanya kurang: cara mencari data asli untuk pertanyaan aneh, exact-time, sumber publik, koreksi data, dan receipt yang bisa diaudit.

Build kemarin **kepakai sebagai fondasi, bukan produk final**. Yang kepakai: realm Almanac/Riverwatch, keeper WSV exact-time fail-closed, first-print immutable, anotasi koreksi, receipt pin root, deploy Onyx/mainnet, repo, website, video. Yang belum cukup: katalog luas aktif, provider jamak, bond/challenge/jury, API assertion umum, dan consumer prediction yang settle dari mesin fusion.

## Problem nyata

Prediction market tetap jalan tanpa Almanac. Masalahnya ada di settlement:

1. Creator market sering resolve marketnya sendiri.
2. Oracle harga hanya menjawab harga terbaru, bukan pertanyaan seperti level sungai, suhu, hujan, kualitas udara, atau data publik lain pada jam persis.
3. Sumber bisa mengoreksi data setelah settlement. Tanpa first-print dan receipt, tidak ada bukti data mana yang dipakai.
4. Delphi menunjukkan skalanya: 100+ market berarti 100+ kebutuhan data spesifik. Kalau tiap market cari data dan bikin resolver sendiri, kerja dan biaya berulang.
5. Data rutin tidak perlu jury mahal. Data sengketa tidak cukup hanya percaya keeper.

Jadi problemnya bukan “tidak ada oracle”. Problemnya: **belum ada mesin bersama yang mengambil data dunia nyata, membuktikan datanya, dan menyelesaikan sengketa hanya saat perlu.**

## Benchmark

| Produk | Mesin utamanya | Kuatnya | Kekurangannya | Celah Almanac |
|---|---|---|---|---|
| UMA | Assertion + bond + challenge window; sengketa naik ke DVM token vote | Fleksibel untuk pertanyaan apa pun; kasus normal murah karena tidak voting | Tidak mencari data; proposer bisa asal jawab selama tidak ada yang challenge; sengketa lambat dan bergantung token holder; sumber dan exact-time mudah ambigu | Almanac mulai dari data sumber bernama dan bukti exact-time, bond/challenge hanya lapisan sengketa |
| Flare FTSO | Provider independen submit feed, agregasi weighted median, feed enshrined di L1 | Banyak provider, feed cepat, skala sampai 1.000 feed | Fokus feed harga/time-series yang sudah ditentukan; bukan database pertanyaan prediction umum; butuh jaringan provider dan insentif besar | Almanac pakai pola provider + median/kuorum untuk series non-harga yang aktif on-demand |
| Flare FDC | Provider attest event chain lain/Web2 API, Merkle root, proof diverifikasi contract | Bukti eksternal kuat, request-based | Attestation membuktikan fakta yang diminta, bukan katalog data prediction, first-print, koreksi, atau receipt settlement | Almanac simpan katalog, first-print, anotasi, dan receipt di atas attestation |
| Waag | Median GNOT/USD dari 3 sumber, menolak stale/kurang quorum | Sederhana, fail-closed, live | Satu pasangan harga; sumber terdaftar; bukan multi-series, bukan dispute, bukan exact-time archive | Almanac multi-series non-harga + archive + dispute |
| Tapster | Reporter staking submit harga, round, reward/slash, API Latest/PriceFresh | Insentif reporter dan API consumer | Harga saja; jawaban terbaru; tidak menyelesaikan pertanyaan event/data aneh | Almanac pakai staking provider untuk data pengukuran dan assertion |
| Clarion | Attester submit harga, outlier rejection, raw submissions bisa dicek | Transparan, agregasi bisa direcompute | Tetap oracle harga; admin attester; bukan katalog data dunia nyata | Almanac buka katalog series dan bukti sumber, bukan hanya raw price |
| Seerhall | Report outcome + deposit, challenge deposit sama, jury forecaster akurat | Mirip UMA versi Gno, jury berbasis reputasi | Jury memutuskan outcome tanpa mesin data; kualitas tergantung pemain/juror; tidak supply data ke market lain | Almanac beri jury bukti data, bukan suruh jury cari kebenaran dari nol |
| Meridian | Prediction market dengan resolusi optimistic/bond di dalam produknya | Market dan resolusi satu paket | Resolusi terikat satu market; tidak jadi database bersama untuk market lain. Catatan: status realm Gno Meridian tidak terverifikasi ulang di benchmark ini, jadi jangan klaim detail live tanpa cek path | Almanac berada di bawah banyak market sebagai shared layer |

## Mesin fusion Almanac

### 1. Katalog data — bagian Flare

Setiap series punya: nama, sumber publik, satuan, cadence, rentang wajar, aturan timestamp, dan dana series.

Katalog siap register yang sudah disiapkan: **800 series** dari 788 stasiun WSV Pegelonline + 12 METAR suhu. Itu katalog, bukan klaim 800 aktif on-chain.

Seed aktif awal: Kaub, Mainz, Koeln, Bonn, suhu Warsaw, Berlin, Munich. Series lain aktif saat ada market/sponsor. Ini anti-boros: katalog luas, gas hanya untuk data yang dipakai.

### 2. Provider/keeper — bagian Flare

Keeper mengambil API publik pada timestamp persis. Ia posting nilai, waktu observasi, sumber, dan SHA-256 digest payload sumber. Kalau timestamp persis tidak ada, keeper gagal tertutup; tidak pakai nilai terdekat.

Untuk series penting, minimal dua keeper/sumber independen. Hasil canonical memakai aturan series: median untuk nilai numerik, kuorum untuk fakta, dan penolakan outlier. Provider yang posting data salah kena slash/bond.

Pengalaman Delphi masuk di sini: sebelum series aktif, keeper harus membuktikan sumbernya hidup, timestamp-nya jelas, timezone-nya benar, unit-nya benar, dan koreksi sumber ditangani. Banyak market gagal bukan karena blockchain, tapi karena pertanyaan dan sumbernya ambigu.

### 3. First-print dan koreksi — bagian yang rival belum punya

Untuk satu series dan satu waktu, first-print menjadi canonical. Koreksi sumber masuk sebagai anotasi terhubung. Sejarah tidak diedit diam-diam.

Receipt settlement mem-pin record ID, nilai, sumber, digest, dan hasil threshold. Market lain membaca record yang sama.

### 4. Assertion, bond, challenge — bagian UMA

Untuk pertanyaan yang tidak ada di katalog, siapa pun bisa assert jawaban dengan bond dan bukti sumber. Challenge window dibuka. Kalau tidak ada challenge, jawaban final. Kalau ada challenge dengan bond sama, kasus naik ke jury.

Jury tidak voting buta. Jury melihat paket bukti: pertanyaan, aturan resolusi, sumber, timestamp, payload digest, first-print, anotasi koreksi, dan argumen challenger. Yang kalah kehilangan bond; sebagian untuk pemenang, sebagian untuk jury/provider yang benar.

### 5. API untuk prediction dan aplikasi lain

Consumer memilih series, waktu, threshold. Contoh: “Kaub 03:15 >= 200 cm?” atau “Warsaw 06:00 < 0°C?” Almanac mengembalikan nilai canonical + record ID. Consumer menyimpan receipt.

Untuk pertanyaan bebas: consumer membuat assertion request, proposer menjawab dengan bond, challenge window berjalan, lalu hasil final dibaca contract.

## Cost dan sustainability

Data awal dari API publik: lisensi nol. Keeper cron kecil di VPS yang ada: marginal cost kecil. Biaya nyata adalah gas + storage per reading, bond provider, dan jury saat sengketa.

Model dana per series:

`dana = deposit registrasi + sponsor market + fee settlement`

`biaya = reading x (gas + storage) + stipend keeper + biaya sengketa`

Angka desain awal: deposit 5 GNOT, fee settlement 0,02 GNOT, stipend keeper 0,1 GNOT/reading. Jujur: satu reading butuh lima settlement berbayar untuk menutup stipend dari fee saja, atau deposit menutup 50 reading. Karena itu cadence harus sesuai permintaan: hourly hanya series aktif, daily/on-demand untuk long-tail, series tanpa dana berhenti posting. Arsip lama tetap hidup di chain.

Bond assertion/challenge harus lebih besar dari nilai yang bisa dimenangkan dengan jawaban palsu. Jury hanya dibayar saat sengketa, jadi kasus normal tetap murah seperti UMA.

## Kenapa harus ada padahal rival sudah ada?

Karena rival membagi masalahnya:

- Waag/Tapster/Clarion menjawab harga.
- Seerhall/Meridian menyelesaikan sengketa di dalam game/marketnya.
- UMA menyelesaikan assertion, tapi tidak mencari dan mengarsipkan data.
- Flare membuktikan data/feed, tapi bukan mesin settlement prediction Gno dengan katalog pertanyaan dan receipt.

Almanac menyatukan: **cari data asli → buktikan exact-time → arsipkan first-print → settle banyak market → challenge hanya saat sengketa.**

## POV juri

### Technical quality 40%
Bukti yang harus live: katalog multi-series, keeper fail-closed, provider kuorum/median, first-print, anotasi, assertion bond/challenge, jury evidence packet, API consumer, receipt, test hijau, Onyx + mainnet.

### User appeal 20%
Creator market tidak bikin resolver sendiri. User membuka receipt dan paham kenapa hasil keluar: series, waktu, nilai, sumber, digest, threshold, status challenge.

### Creativity 20%
Bukan oracle harga lagi, bukan market lagi. Ini shared measurement + dispute layer: Flare-style data engine, UMA-style optimistic dispute, dibentuk dari pengalaman mencari data Delphi.

### Docs/demo 20%
Demo satu alur: pilih series → buka watch masa depan → keeper ambil data asli → Almanac posting → market resolve → receipt terbuka → tunjukkan challenge path untuk assertion yang salah.

## Syarat menang / syarat skip

Layak menang hanya kalau sebelum submit terbukti:

1. Versi luas live, bukan Kaub saja.
2. Katalog + seed series terlihat.
3. Minimal satu consumer prediction/watch resolve dari Almanac luas.
4. Bond/challenge path terbukti, minimal di testnet dan test.
5. Mainnet link aktif + receipt mainnet bisa dibuka.
6. Repo, website, video memakai status terbaru.

Kalau yang live tetap satu sungai tanpa katalog, provider, dan challenge, juri layak skip. Kalau mesin fusion itu live, Almanac punya alasan ada: ia membuat settlement banyak market bisa diaudit, bukan sekadar percaya resolver.

## Nilai build kemarin

**Kepakai, tapi baru fondasi.**

Kepakai: Almanac/Riverwatch realm, keeper exact-time, first-print, anotasi, receipt, deploy Onyx/mainnet, repo publik, website, video gate pass.

Belum kepakai sebagai produk final: positioning satu sungai, katalog belum aktif luas, belum ada provider kuorum, belum ada bond/challenge/jury, belum ada assertion umum.

Jadi bukan buang build kemarin. Build kemarin adalah mesin receipt-nya. Fusion UMA+Flare adalah mesin lengkap di atasnya.
