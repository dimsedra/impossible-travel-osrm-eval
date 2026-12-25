---
title: "ADR-002: Reposisi ExifSense dari Komentator Menjadi Wasit Koherensi Kronologi Spasio-Temporal"
type: adr
status: Accepted
date: 2026-11-30
deciders: [Eds, Antigravity]
tags: [architecture, timeline, coherence, evaluation, forensics, nlg]
parent_intent: null
supersedes: null
superseded_by: null
---

# ADR-002: Reposisi ExifSense dari Komentator Menjadi Wasit Koherensi Kronologi Spasio-Temporal

## Context

Berdasarkan masukan dosen pembimbing skripsi, sebuah penelitian perlu memiliki pembuktian (*proof*) di mana sistem menghasilkan klaim atau putusan yang dapat diuji benar dan salahnya secara objektif. Sistem tidak cukup berperan sebagai komentator yang sekadar membacakan data apa adanya.

Pada kondisi saat ini (`src/core/forensics/collective.ts`, `src/core/forensics/integrity.ts`, dan `src/core/narratives/chronological.ts`), ExifSense masih bekerja murni sebagai komentator pasif. Pipeline analisis batch saat ini selalu mengurutkan seluruh foto yang masuk berdasarkan `DateTimeOriginal` dan merangkainya secara paksa menjadi satu cerita kronologis tunggal, tanpa pernah mengevaluasi apakah rangkaian foto tersebut memang membentuk satu kronologi yang masuk akal.

Sebagai contoh konkret, apabila pengguna memasukkan 5 foto kegiatan hari ini di Yogyakarta bersama 1 foto lawas dari beberapa tahun lalu di kota lain, sistem saat ini tetap menyambungkannya secara polos menjadi satu narasi kronologis ("beberapa tahun kemudian..."), padahal manusia segera melihat bahwa foto lawas tersebut tidak memiliki keterkaitan dengan peristiwa utama. Demikian pula ketika dua foto berurutan terpaut jarak ratusan kilometer dalam hitungan menit, sistem hanya menuliskan angka jarak dan selisih waktu tanpa menandai kemustahilan fisiknya. Selain itu, audit kode pada `src/core/narratives/chronological.ts` menunjukkan bahwa jika stempel waktu EXIF hilang pada suatu foto, sistem diam-diam menggantinya dengan tanggal modifikasi file OS (`asset.fileDate`) atau `1 Januari 1970` (`new Date(0)`) dan tetap memaksanya masuk ke urutan kronologi tanpa peringatan, padahal kehilangan jangkar waktu, lokasi GPS, maupun identitas perangkat secara langsung membatasi kemampuan memastikan keterkaitan foto dengan peristiwa yang sama.

Konsekuensi metodologis dari peran komentator tersebut adalah tidak adanya keputusan analitis di level sistem yang bisa diuji benar atau salahnya terhadap *ground truth*. Akibatnya, pembuktian efektivitas di skripsi terlalu bertumpu pada *user testing* dan pemeriksaan teknis dasar (hash dan format), bukan pembuktian ketepatan algoritma penilaian sistem itu sendiri.

## Decision

Kita merencanakan reposisi arsitektur logika ExifSense dari narator pasif (komentator) menjadi **wasit koherensi kronologi spasio-temporal** (*timeline coherence referee*) yang deterministik. Alur pemrosesan batch tidak lagi langsung mengurutkan lalu menceritakan seluruh berkas, melainkan berjalan dalam dua tahap berurutan: mengevaluasi koherensi dan konsistensi rangkaian foto terlebih dahulu, kemudian membangkitkan narasi berbasis templat berdasarkan hasil putusan tersebut.

Batasan peran wasit ini ditetapkan secara tegas agar tetap selaras dengan landasan teori mutabilitas metadata (Böhme & Kirchner, 2013; Breitinger et al., 2025). ExifSense **tidak** menjadi hakim yang memvonis niat pemalsuan atau keaslian hukum citra, melainkan wasit yang memutus secara objektif dan matematis apakah sekumpulan metadata konsisten atau kontradiktif secara logis dan fisik, lengkap dengan angka bukti dan penjelasan penyebab yang mungkin (seperti jam perangkat tidak sinkron, perbedaan zona waktu, beda unit kamera, atau perubahan metadata).

Empat pilar penilaian yang dicakup oleh peran wasit ini:

1. Kelayakan rekonstruksi dan kelengkapan jangkar bukti (*Evidence Sufficiency*): memastikan sebuah foto memiliki jangkar spasio-temporal yang sah untuk masuk ke urutan kronologi utama, yaitu jangkar waktu pemotretan EXIF (kapan) **dan** jangkar spasial GPS (di mana), serta memeriksa jangkar identitas perangkat (oleh kamera apa). Jika waktu EXIF hilang, koordinat GPS hilang, atau keduanya hilang, foto wajib dikeluarkan dari langkah kronologi utama (tidak boleh ditambal diam-diam dengan `fileDate`) dan ditempatkan pada daftar terpisah beserta alasan pengeluaran dan bukti lain yang masih tercatat; jika kurang dari 2 foto memiliki waktu EXIF sekaligus GPS, kronologi spasio-temporal berstatus **Tidak Dapat Direkonstruksi (Bukti Tidak Cukup)**. Foto yang memiliki waktu EXIF dan GPS tetapi kehilangan identitas perangkat tetap masuk ke langkah kronologi utama, dengan kewajiban menyebutkan perangkat pada setiap langkah dan menandai tegas bahwa keterkaitan sumber perangkat tidak dapat diverifikasi pada langkah terkait maupun ringkasan perangkat.
2. Keterkaitan peristiwa dan deteksi *outlier* kronologi: mengelompokkan foto yang lolos Pilar 1 menggunakan adaptasi deterministik ST-DBSCAN (Birant & Kut, 2007) berbasis jarak Haversine (`Eps1 = 100 km`), selisih waktu EXIF (`Eps2 = 24 jam`), dan `MinPts = 2` (rincian rasional dan alternatif tercatat pada ADR-003). Jika seluruh foto menyatu dalam satu klaster, kronologi dinyatakan **Koheren**; jika terdapat satu klaster pemenang tunggal (anggota terbanyak dan tidak seri), klaster tersebut menjadi kronologi utama beserta hitungan durasi dan rute OSRM, sedangkan foto *noise* atau klaster minoritas yang terpaut lebih dari `24 jam` dikeluarkan ke bagian **Foto di Luar Kronologi Utama** beserta alasan dan sisa buktinya; jika tidak ada pemenang tunggal (misalnya klaster seri atau semuanya *noise* beda hari), wasit tidak menebak sepihak dan menyatakan batch **Terpecah (Tidak Membentuk Satu Peristiwa Tunggal)**. Foto yang berjarak lebih dari `100 km` tetapi masih berada dalam rentang waktu `<= 24 jam` tetap diteruskan dalam rangkaian utama agar dinilai kewajaran fisiknya oleh Pilar 3.
3. Kewajaran fisik perpindahan dan koordinat spasio-temporal: menghitung kecepatan tempuh minimum dari rasio jarak ganda (garis lurus Haversine dan estimasi rute jalan OSRM) terhadap selisih waktu antar-foto berurutan untuk menandai perpindahan mustahil (*impossible travel*), mendeteksi konflik lokasi bersamaan (*simultaneous conflict*) ketika perangkat yang sama tercatat berada di dua titik berjauhan pada waktu nyaris identik, serta menyaring koordinat GPS yang secara format sah namun tidak wajar secara geografis atau presisi (seperti *Null Island* `(0, 0)` atau koordinat yang terlalu bulat).
4. Konsistensi logika metadata internal per berkas: memeriksa kontradiksi antar-tag di dalam berkas itu sendiri yang merusak dasar kronologi, mencakup urutan stempel waktu (`ModifyDate` lebih awal dari `DateTimeOriginal` atau waktu masa depan), selisih jam kamera lokal terhadap jam satelit UTC (`GPSDateStamp` dan `GPSTimeStamp`), serta ketidaksesuaian ekstensi nama berkas terhadap *magic-byte* biner aslinya.

Penggunaan jarak ganda (Haversine dan OSRM) di pilar ketiga juga mengangkat peran OSRM dari sekadar informasi tambahan menjadi komponen analitis aktif, misalnya untuk menangkap kasus di mana jarak lurus tampak masih wajar tetapi rute jalan raya sebenarnya melampaui batas kewajaran perjalanan darat.

## Alternatives Considered

1. Tetap sebagai Komentator Deskriptif (Status Quo):
   Kelebihannya adalah risiko *false positive* nol karena sistem tidak pernah mengambil sikap, dan tidak ada perubahan kode. Opsi ini ditolak karena gagal memenuhi tuntutan pembimbing akan pembuktian benar-salah di level sistem dan membiarkan sistem menghasilkan kronologi yang jelas tidak masuk akal saat menerima foto *outlier* atau anomali.

2. Menjadi Hakim Keaslian / Detektor Manipulasi (Authenticity Judge):
   Kelebihannya adalah vonis terasa tegas bagi pengguna awam ("Asli" atau "Palsu"). Opsi ini ditolak karena secara ilmiah tidak dapat dipertanggungjawabkan hanya dari lapisan metadata EXIF yang bersifat *mutable*, dan bertentangan dengan batasan riset di `proposal/proposal_penelitian.md` serta `literature/review_breitinger_et_al_2025.md`.

3. Menggunakan LLM atau Model Probabilistik untuk Menilai Kewajaran Kronologi:
   Kelebihannya adalah fleksibel memahami konteks bebas. Opsi ini ditolak karena melanggar prinsip deterministik, berisiko halusinasi, serta tidak dapat dijalankan sepenuhnya secara *client-side zero-upload* tanpa beban komputasi berat.

## Consequences

Konsekuensi positif dari arah ini:
- Pembuktian skripsi (*proof*) menjadi jauh lebih kuat karena keputusan wasit dapat diuji secara objektif terhadap dataset normal dan skenario anomali terkendali (misalnya disuntik via `ExifTool`) menggunakan metrik klasifikasi standar (*Confusion Matrix*: *Precision*, *Recall*, *F1-Score*, dan *False Positive Rate*), melengkapi *user testing*.
- Keluaran narasi menjadi lebih cerdas dan melindungi pengguna non-spesialis dari jebakan kronologi palsu akibat foto lawas atau metadata rusak.
- Fitur jarak ganda Haversine dan OSRM memiliki justifikasi analitis langsung di dalam logika penilaian kewajaran perpindahan.

Konsekuensi biaya dan risiko yang perlu dikelola saat implementasi nanti:
- Membutuhkan perancangan dan kalibrasi ambang batas (*threshold*) yang transparan dan beralasan kuat (misalnya batas jarak minimum untuk menghindari *GPS jitter*, batas kecepatan darat vs udara, dan batas jeda waktu/klaster untuk memisahkan *outlier* peristiwa).
- Muncul risiko *false positive* pada kasus tepi yang sah, seperti dua fotografer berbeda memakai tipe kamera identik tanpa `BodySerialNumber`, atau kamera yang lupa diatur zona waktunya saat bepergian. Sistem wajib membedakan identitas perangkat dan menjaga bahasa narasi tetap jujur melaporkan alternatif penyebab.
- Membutuhkan pembaruan pada modul inti (`src/core/forensics/` dan `src/core/narratives/`), kontrak ruang lingkup (`contracts/master_scope_contract.md`), naskah proposal (`proposal/proposal_penelitian.md`), serta kerangka evaluasi (`evaluation/falsifiable_claims_and_metrics.md`) saat keputusan ini diaktifkan dari status `Proposed` ke `Accepted`.

## Verification & Related Context

Keputusan ini berstatus `Accepted` dan dikerjakan secara bertahap satu per satu. Butir desain berikut disepakati dan ditangani secara berurutan sebelum implementasi masing-masing bagian dimulai:

- Penentuan cakupan final pilar penilaian (apakah seluruh 4 pilar diterapkan sekaligus atau bertahap).
- Penentuan definisi formal dan ambang batas numerik untuk *outlier* peristiwa, kecepatan perjalanan darat/udara, konflik lokasi bersamaan, serta toleransi *GPS jitter*.
- Penentuan taksonomi status putusan wasit (misalnya: Konsisten, Tidak Dapat Diverifikasi / Bukti Tidak Cukup, Terputus / *Outlier*, Inkonsisten Spasio-Temporal, dan Kontradiksi Metadata) beserta format penyajiannya di narasi Web, CLI, dan berkas ekspor.
- Perancangan skenario uji berlabel (*ground truth*) untuk mengukur *Precision*, *Recall*, dan *False Positive Rate* pada Bab III dan Bab IV.

Protokol anti-bias saat evaluasi nanti (wajib dijaga agar hasil pengujian deterministik tidak menjadi sirkular atau semu):

- Pembekuan aturan (*rule freeze*): kode aturan wasit beserta seluruh ambang batasnya wajib dibekukan pada satu *commit hash* sebelum pengujian dijalankan, tanpa penambahan atau penyesuaian aturan setelah hasil uji terlihat.
- Penyusunan skenario uji secara independen dari kode: gunakan foto asli dataset DSTL 2019 apa adanya sebagai kelompok normal untuk menguji *False Positive*, dan rancang skenario anomali berbasis kasus lapangan nyata (seperti pergeseran zona waktu, jam kamera meleset, foto lawas terselip, dua pengguna dengan model perangkat identik, hingga penghapusan atau perubahan metadata realistis) tanpa melihat apakah aturan yang sudah ditulis menanganinya atau tidak.
- Pengakuan eksplisit ancaman validitas (*Threats to Validity*) dan analisis kesalahan: akui secara transparan di Bab III dan Bab IV adanya potensi *experimenter bias* karena pembuat sistem juga menyusun korpus uji sintetisnya, serta laporkan seluruh *False Positive* dan *False Negative* yang muncul secara jujur sebagai bahan *error analysis*.

Dokumen terkait:
- `decisions/adr_003_pillar2_st_dbscan_event_coherence.md`
- `evaluation/falsifiable_claims_and_metrics.md`
- `proposal/proposal_penelitian.md`
- `literature/review_breitinger_et_al_2025.md`
