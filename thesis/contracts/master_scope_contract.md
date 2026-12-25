---
title: "Kontrak Rencana Induk Penelitian"
type: reference
status: active
last_updated: 2026-11-15
---

# Kontrak Rencana Induk Penelitian

## Informasi Penelitian

- Judul: Penerapan Template-Based NLG dan Rekonstruksi Timeline Spasio-Temporal Berbasis Web Client-Side untuk Analisis Metadata Citra Digital
- Subjek Teknis: Aplikasi Web ExifSense (Client-Side) dengan Mesin Inti Analisis Bersama (`src/core/`) dan pelari uji otomatis (`CLI Harness`)
- Status Dokumen: Sumber Acuan Tunggal (Single Source of Truth) untuk perancangan penelitian, penyusunan proposal, dan protokol pengujian empiris

---

## 1. Latar Belakang dan Rumusan Masalah

### Latar Belakang Masalah

Pengguna non-spesialis (seperti jurnalis data, pemeriksa laporan lapangan, dan peneliti independen) semakin sering perlu menelaah isi serta kronologi dari sekumpulan foto digital yang masih menyimpan metadata EXIF (*Exchangeable Image File Format*). Penampil EXIF berbasis web yang umum dipakai saat ini umumnya mewajibkan pengunggahan berkas ke server eksternal yang berisiko terhadap privasi, hanya memproses satu foto secara terisolasi, dan menyajikan daftar tag teknis mentah sehingga menimbulkan kesenjangan pemahaman antara representasi mesin dan penalaran manusia (*semantic gap*) serta beban kognitif berlebih. Pada analisis rangkaian banyak foto (*batch*), penyajian tabel mentah menyulitkan penyusunan kronologi peristiwa dan sering menimbulkan kerancuan antara jarak perpindahan garis lurus dengan jarak tempuh fisik di jaringan jalan raya. Sementara itu, pemakaian kecerdasan buatan generatif (*Large Language Model* / LLM) untuk merangkum metadata membawa risiko karangan fakta (*hallucination*) dan keluaran kalimat yang berubah-ubah, sehingga tidak memenuhi syarat keterulangan.

### Rumusan Masalah

1. Bagaimana merancang dan menerapkan metode pembuatan teks berbasis templat aturan tetap (*template-based NLG*) di lingkungan web *client-side* untuk menyajikan isi dan kelengkapan metadata citra digital secara deskriptif tanpa pengunggahan berkas ke peladen eksternal?
2. Bagaimana memodelkan rekonstruksi timeline spasio-temporal dari sekumpulan citra digital agar mampu menyusun urutan kronologi lintas berkas beserta konteks lokasi geografis dan pemisahan antara jarak perpindahan garis lurus dan estimasi rute jalan?
3. Bagaimana tingkat keandalan dan efektivitas metode yang diusulkan ketika dievaluasi secara empiris ditinjau dari aspek keutuhan pelestarian berkas, ketepatan komputasi dan kebenaran fakta narasi, serta kemudahan pemahaman dan beban kognitif pengguna dibandingkan keluaran penampil EXIF web konvensional?

---

## 2. Batasan Sistem dan Prinsip Integritas Berkas

1. Integritas Berkas Baca-Saja (*Read-Only Guarantee*): Sistem tidak pernah melakukan modifikasi, penulisan ulang, atau manipulasi terhadap berkas citra digital yang dianalisis. Verifikasi integritas dibuktikan melalui pencocokan nilai hash SHA-256 dan SHA-1 sebelum dan sesudah pemrosesan, validasi *magic-byte* 16 bita awal sebelum dan sesudah proses, serta perbandingan seluruh tag EXIF pra dan pasca-proses melalui skrip uji.
2. Lingkup Analisis dan Batas Sesi: Sistem tidak melakukan deteksi manipulasi piksel gambar (*image tampering detection*) atau pemalsuan visual (*deepfake*), serta tidak menjalankan modul penghapusan metadata pengguna. Analisis difokuskan pada ekstraksi, pengungkapan kelengkapan metadata, pelaporan netral tag `Software` penyunting tanpa vonis keaslian, dan rekonstruksi timeline spasio-temporal. Gerbang deteksi biner (*magic-byte*) mendukung 7 format citra (JPEG, PNG, GIF, WEBP, TIFF, Canon RAW CR2, dan HEIC/HEIF), sedangkan antarmuka web menerapkan batas sesi 1 sampai 50 berkas (maksimum 100 MB per berkas).
3. Paradigma Jarak Ganda (*Dual-Distance Paradigm*): Jarak perpindahan garis lurus (*straight-line displacement*) dihitung secara mandiri di sisi klien menggunakan formula Haversine pada radius bumi rata-rata `6.371 km` tanpa ketergantungan pustaka geospasial pihak ketiga di kode produksi. Estimasi rute jalan darat (*estimated road route*) dikueri melalui mesin perutean OSRM dan diperkaya nama lokasi lewat Nominatim OpenStreetMap ketika koneksi jaringan dan akses jalan tersedia. Sistem memisahkan label keduanya secara eksplisit agar jarak garis lurus tidak pernah disamakan dengan jarak tempuh jalan darat.
4. Pemrosesan Lokal dan Degradasi Aman (*Local-First & Graceful Fallback*): Pembacaan berkas, pemeriksaan *magic-byte*, hashing, ekstraksi EXIF, kalkulasi Haversine, dan sintesis narasi berjalan penuh di peramban pengguna tanpa unggahan gambar ke peladen eksternal. Ketika kondisi luring, layanan peta tidak dapat dijangkau, atau dua titik tidak terhubung jaringan jalan raya (misalnya menyeberangi perairan atau wilayah terpencil), sistem turun secara deterministik untuk hanya menyajikan koordinat desimal dan jarak garis lurus Haversine tanpa gagal dan tanpa mengarang estimasi rute maupun nama wilayah. Untuk kebutuhan pengujian berulang di *CLI Harness*, layanan rute menyediakan penimpaan endpoint ke instans OSRM lokal agar bebas dari pembatasan frekuensi permintaan peladen publik.
5. Narasi Deterministik dan Kompleksitas Linier: Seluruh narasi aset tunggal (7 bagian deskriptif) maupun kelompok berurutan disusun dengan templat aturan tetap dwibahasa Indonesia dan Inggris yang menghasilkan keluaran identik untuk masukan sama (*zero hallucination*). Pemrosesan urutan kronologis berjalan dalam satu lintasan berurutan atas pasangan foto yang bersebelahan dengan kompleksitas waktu linier `O(N)`.

---

## 3. Tata Kelola Data Uji (*Working Copy Governance*)

1. Arsip Induk (*Master Archive / Golden Master*): Sumber foto ber-EXIF disimpan dalam keadaan 100 persen baca-saja (*read-only*) di jalur asal (`/home/eds/Downloads/archive` dari korpus DSTL Scotland 2019), terisolasi penuh dan tidak pernah disentuh ataupun dimodifikasi oleh skrip pengujian.
2. Salinan Kerja (*Working Copies*): Seluruh proses pengujian dijalankan pada folder duplikat terpisah dari arsip induk tanpa menetapkan angka jumlah citra baku di luar batas kapasitas antarmuka sesi (1 sampai 50 berkas). Salinan kerja disusun ke dalam empat skenario ketersediaan data, yaitu metadata lengkap dan utuh, metadata hilang total (*stripped EXIF* sebagai bahan uji saja), metadata hilang sebagian (tanpa GPS, tanpa penanda waktu, atau tanpa identitas perangkat), serta citra berjejak tag `Software` aplikasi penyunting maupun pengujian skenario luring atau tanpa rute jalan.

---

## 4. Protokol Evaluasi Lima Bagian (Bab III Subbab 3.4)

Evaluasi memisahkan pengujian teknis mesin analisis inti bersama (`src/core/`) melalui pelari *CLI Harness* dari pengujian pemahaman manusia yang memakai berkas hasil ekspor agar terbebas dari bias antarmuka situs web (*UI/UX website bias*).

### 3.4.1 Pengujian Integritas Pelestarian Berkas (*Preservation Integrity*)

- Sifat dan Alat: Skrip pengujian dan pemeriksaan otomatis murni pada *CLI Harness* terhadap salinan kerja, tanpa melibatkan perangkat lunak eksternal seperti `ExifTool` maupun pustaka luar.
- Kriteria (*Pass/Fail*): Kecocokan 100 persen nilai hash SHA-256 dan SHA-1 sebelum dan sesudah proses; validasi pengenalan 16 bita *magic-byte* 7 format citra beserta penolakan ekstensi tersamar dan berkas non-citra baik sebelum maupun sesudah proses; serta konsistensi identik 100 persen seluruh salinan tag metadata EXIF pra dan pasca-proses melalui skrip uji.

### 3.4.2 Pengujian Akurasi Komponen Komputasi

- Sifat dan Alat: Verifikasi matematis dan logis atas kode implementasi mandiri langsung menggunakan skrip referensi dan skrip pemeriksaan otomatis tanpa ketergantungan `ExifTool` ataupun pustaka geospasial pihak ketiga.
- Cakupan: Verifikasi hasil perhitungan jarak Haversine lokal terhadap skrip referensi independen (konversi radian, radius `6.371 km`, pembulatan satuan), verifikasi pengurutan waktu dan selang waktu (`delta`) antar-foto terhadap perhitungan ulang pada skrip independen, serta pemeriksaan konsistensi logis bahwa jarak rute jalan OSRM minimal sama dengan atau lebih besar daripada jarak garis lurus Haversine dan label keduanya tidak tertukar di modul narasi.

### 3.4.3 Pengujian Kebenaran Narasi *Template-Based NLG* (`Single` dan `Batch`)

- Acuan Kebenaran (*Ground Truth*): Diekstrak secara independen menggunakan `ExifTool` dan pencatatan manual atas berkas uji pada keempat skenario salinan kerja serta skenario luring.
- Cakupan Jalur Uji: Jalur `Single` (1 citra per kasus uji) memeriksa ketujuh bagian narasi aset tunggal (*Hardware*, *Completeness Disclosure*, *Exposure*, *Optics*, *Quality*, *Timeline*, dan *Geospatial*) termasuk pengungkapan tag kosong dan laporan netral tag `Software`. Jalur `Batch` (pasangan 2 citra berurutan per skenario spesifik) memeriksa ringkasan makro, urutan kronologis, adaptasi saat GPS atau cap waktu hilang di tengah rangkaian, perubahan perangkat atau tag `Software`, pemisahan label Haversine dan OSRM, serta cadangan luring saat layanan eksternal dimatikan, tanpa adanya fakta karangan (*zero hallucination*).

### 3.4.4 Pengujian Pemahaman Pengguna dan Beban Kognitif melalui Berkas Ekspor

- Rancangan dan Subjek: Eksperimen pengukuran berulang pada subjek yang sama (*Repeated Measures Within-Subject Design*) melibatkan 10 orang partisipan non-spesialis (mahasiswa aktif usia 18 sampai 25 tahun di luar bidang TI/Ilmu Komputer/RPL dan belum pernah mengikuti pelatihan atau mata kuliah forensik digital).
- Kontrol Bias: Bahan uji berupa berkas hasil ekspor (*export file*) dari penampil EXIF web konvensional dan dari `ExifSense` untuk menghilangkan *UI/UX website bias*, diterapkan dengan penyeimbangan silang *AB/BA Counterbalancing* atas dua set kasus paralel yang setara (Set A dan Set B; 5 orang mengerjakan Kondisi I Set A lalu Kondisi II Set B, dan 5 orang mengerjakan sebaliknya).
- Instrumen dan Uji Statistik: Mengukur *Time-on-Task* (detik), *Analytical Accuracy* (%), beban kognitif enam dimensi *NASA-TLX* (*Weighted Workload*), serta kuesioner *UX* pembanding atas kualitas laporan ekspor. Selisih skor berpasangan diuji kenormalannya terlebih dahulu dengan uji *Shapiro-Wilk*: apabila normal ($p > 0{,}05$) digunakan uji parametrik *Paired Samples t-Test*, dan apabila tidak normal ($p \le 0{,}05$) digunakan uji non-parametrik *Wilcoxon Signed-Rank Test*.

### 3.4.5 Pengujian Pendukung Kinerja Mesin Inti (*Supplementary Performance Benchmark*)

- Tujuan dan Cakupan: Berfungsi sebagai data pendukung pengaya Bab IV dengan menjalankan pengukuran bertingkat lewat *CLI Harness* sampai batas atas kapasitas antarmuka web sebesar 50 berkas dalam satu sesi, mencatat durasi eksekusi total, laju pemrosesan berkas per detik (*throughput*), konsumsi memori puncak, dan kestabilan eksekusi.

---

## 5. Pemetaan Struktur Proposal (`thesis/proposal/proposal_penelitian.md`)

- Bab I Pendahuluan: Latar belakang masalah tanpa ketergantungan LLM maupun klaim deteksi pemalsuan, rumusan masalah berbasis *template-based NLG* dan rekonstruksi timeline spasio-temporal, tujuan, batasan, dan manfaat penelitian.
- Bab II Landasan Teori dan Tinjauan Pustaka: Dasar metadata EXIF dan prinsip pelestarian berkas (*magic-byte* dan *hash*), mutabilitas metadata dan batas interpretasi deskriptif, kesenjangan semantik dan *Cognitive Load* serta *Dual-Coding*, *template-based NLG* deterministik vs model generatif, timeline kompleksitas `O(N)`, formula Haversine sebagai jarak garis lurus, Nominatim dan OSRM berjarak ganda, tinjauan pustaka (Tabel 2.1) dan penampil web eksisting (Tabel 2.2), serta kerangka pemikiran (Bagan 2.1 dan Bagan 2.2).
- Bab III Metodologi Penelitian: Alur penelitian (Bagan 3.1), tata kelola salinan kerja 4 skenario tanpa angka sampel tetap, arsitektur pipa lokal dan mesin inti bersama (Bagan 3.2), arsitektur NLG deterministik (Pseudocode 3.1), rekonstruksi timeline dan cadangan luring (Bagan 3.3 dan Pseudocode 3.2), serta lima protokol pengujian (`3.4.1`–`3.4.5` termasuk Bagan 3.4).
- Daftar Pustaka: 20 entri terverifikasi selaras sitasi badan naskah disertai 5 catatan rujukan yang ditandai untuk dilengkapi sendiri ketersediaan berkasnya oleh penulis.
