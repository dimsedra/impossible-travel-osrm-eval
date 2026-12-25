---
title: "ADR-003: Adaptasi ST-DBSCAN dan Parameter Operasional untuk Pilar 2 (Koherensi Peristiwa dan Deteksi Outlier)"
type: adr
status: Superseded
date: 2026-12-02
deciders: [Eds, Antigravity]
tags: [architecture, pillar-2, st-dbscan, clustering, outlier, timeline, forensics]
parent_intent: thesis/decisions/adr_002_timeline_coherence_referee.md
supersedes: null
superseded_by: thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
---

# ADR-003: Adaptasi ST-DBSCAN dan Parameter Operasional untuk Pilar 2 (Koherensi Peristiwa dan Deteksi Outlier)

## Context

Melanjutkan reposisi ExifSense sebagai wasit koherensi kronologi spasio-temporal di ADR-002 dan selesainya Pilar 1 (kelengkapan jangkar waktu EXIF dan GPS), sistem saat ini masih merangkai seluruh foto yang lolos Pilar 1 menjadi satu cerita kronologis tunggal tanpa menilai apakah foto-foto tersebut berasal dari peristiwa yang sama. Akibatnya, jika 5 foto kegiatan hari ini di Yogyakarta tercampur dengan 1 foto lawas dari 2 tahun lalu di Jakarta, sistem tetap menghitung total durasi dan rute jalan OSRM lintas tahun dan lintas kota.

Telaah literatur (Birant & Kut, 2007; Platt et al., 2002; Graham et al., 2002; Cooper et al., 2005; Méger & Rigotti, 2004; serta empat pencarian terarah pada Elicit) menunjukkan bahwa tidak ada satu angka ambang batas universal di literatur *photo event clustering* maupun forensik timeline karena ambang batas selalu bergantung pada skala dan domain. Di sisi lain, karakteristik nyata batch ExifSense adalah ukuran kecil hingga sedang (2 sampai 50 foto) dengan pola pemotretan alami yang *bursty*. Sampel nyata DSTL 2019 kita (`000.jpg` sampai `004.jpg`) berdurasi 24 menit tetapi memiliki jeda terpendek 6 detik dan jeda terpanjang 15 menit 45 detik (rasio 157 kali lipat). Metode statistik atau rasio adaptif murni tidak stabil pada batch kecil dan rentan menghasilkan *False Positive* pada pola *burst* alami tersebut.

Selain itu, muncul irisan arsitektur antara Pilar 2 (keterkaitan peristiwa) dan Pilar 3 (kewajaran fisik perpindahan): apabila sebuah foto melompat ratusan kilometer hanya dalam hitungan menit, foto tersebut secara fisik adalah anomali *impossible travel* (Pilar 3), bukan sekadar foto nyasar dari peristiwa hari lain (Pilar 2).

## Decision

Kita menggunakan **adaptasi deterministik dari algoritma ST-DBSCAN** (Birant & Kut, 2007) pada foto-foto yang lolos Pilar 1 (memiliki waktu pemotretan EXIF valid dan koordinat GPS valid) dengan ketentuan berikut:

1. Metrik dan parameter operasional yang dibekukan:
   - `Eps1 = 100 km` berbasis jarak geografis permukaan bumi **Haversine** (menggantikan jarak Euclidean datar pada paper asli).
   - `Eps2 = 24 jam` berbasis selisih absolut stempel waktu pemotretan EXIF (menggantikan atribut non-spasial suhu/gelombang pada paper asli).
   - `MinPts = 2` (minimal 2 foto yang saling terhubung dalam radius `Eps1` dan `Eps2`, termasuk dirinya sendiri, sudah cukup membentuk satu rangkaian kronologi).
   - Parameter keempat paper asli (`Delta_eps` / perbandingan terhadap rata-rata klaster) tidak dipakai pada tahap ini agar aturan tetap sederhana, deterministik, dan mudah dipertanggungjawabkan untuk ukuran batch 2 sampai 50 foto.

2. Aturan penentuan kelompok utama dan putusan wasit:
   - Jika seluruh foto menyatu ke dalam 1 klaster tanpa *noise*, batch berstatus **Koheren** dan seluruh foto masuk kronologi utama.
   - Jika terdapat tepat 1 klaster pemenang tunggal (jumlah anggota terbanyak, minimal 2 foto, tidak seri), klaster tersebut menjadi **kronologi utama** (dipakai untuk langkah narasi, durasi, jarak Haversine, dan rute jalan OSRM). Seluruh foto di luar klaster pemenang (baik *noise* maupun klaster minoritas) yang terpisah secara waktu (`> 24 jam`) dikeluarkan ke bagian **"Foto di Luar Kronologi Utama"** yang sama dengan Pilar 1, lengkap dengan alasan pengeluaran (outlier temporal atau spasio-temporal) serta fakta waktu, perangkat, dan lokasi yang masih tercatat.
   - Jika tidak ada satu klaster pemenang tunggal (misalnya klaster seri 2 vs 2 yang terpaut lebih dari 24 jam, atau seluruh foto berdiri sendiri sebagai *noise* dengan jeda lebih dari 24 jam), wasit tidak menebak sepihak dan menyatakan batch **Terpecah (Tidak Membentuk Satu Peristiwa Tunggal)**.

3. Batas tegas dengan Pilar 3 (Opsi 2):
   - Foto yang terpisah jauh secara spasial (`> 100 km`) tetapi masih berada dalam jendela waktu peristiwa yang sama (`<= 24 jam` terhadap klaster utama atau antar-foto pada batch berwaktu rapat) **tidak** dikeluarkan sebagai outlier peristiwa oleh Pilar 2. Foto tersebut tetap dipertahankan di rangkaian utama (dengan penanda internal untuk pemeriksaan fisik) agar Pilar 3 dapat menilainya sebagai *impossible travel* atau konflik lokasi bersamaan tanpa tertelan oleh Pilar 2.

## Alternatives Considered

1. Rasio Adaptif Berbasis Logaritma Jeda Waktu (PhotoTOC, Platt et al., 2002):
   Kelebihannya adalah tidak memakai ambang jam tetap. Ditolak karena membutuhkan jendela lebar (`d = 10` foto sebelum dan sesudah) yang tidak tersedia pada batch kecil (3-10 foto), dan batas rasio `17x` langsung menghasilkan *False Positive* pada data normal DSTL 2019 yang memiliki rasio jeda 157x (6 detik vs 15 menit 45 detik).

2. Deteksi Outlier Statistik (IQR / Persentil / k-Standar Deviasi):
   Kelebihannya bersifat *parameter-free*. Ditolak karena tidak bermakna secara matematis pada batch kecil (batch 3 foto hanya punya 2 jeda waktu), rentan bias pada pola *burst*, dan sulit dijelaskan secara intuitif kepada pengguna non-spesialis.

3. Klastering Berbasis Titik Tengah (K-Means / Median Batch):
   Kelebihannya sederhana tanpa ekspansi berantai. Ditolak karena memaksa penentuan jumlah klaster `K` di awal, tidak punya konsep *noise* bawaan, salah menilai perjalanan memanjang (*trail*), dan gagal saat batch terbelah dua seimbang (titik median jatuh di ruang kosong antara kedua kota).

4. ST-DBSCAN Murni Memutus Semua Lompatan `> 100 km` Tanpa Melihat Waktu Sempit (Opsi 1):
   Kelebihannya mengikuti ST-DBSCAN murni tanpa aturan jembatan ke Pilar 3. Ditolak karena kasus uji paling representatif untuk Pilar 3 (misalnya foto dari kamera yang sama terpaut 5 menit di dua kota berjarak 300-550 km) akan keburu dikeluarkan di Pilar 2 sebagai outlier spasial sehingga tidak pernah tercatat sebagai *impossible travel* pada evaluasi Pilar 3.

## Consequences

Konsekuensi positif:
- Stabil dan 100% deterministik mulai dari batch 2-3 foto hingga 50 foto, ringan dijalankan secara *client-side zero-upload*, dan kebal terhadap *False Positive* dari pola *burst* pemotretan normal.
- Mendukung perjalanan darat bertahap (*trail*) melalui mekanisme ekspansi berantai ST-DBSCAN meskipun jarak total dari titik awal ke akhir melebihi 100 km (selama antar-tahapnya masih `<= 100 km` dan `<= 24 jam`).
- Pemisahan tanggung jawab antara Pilar 2 dan Pilar 3 bersih untuk pengujian *Confusion Matrix* di Bab III dan Bab IV.

Konsekuensi dan risiko yang perlu dikelola:
- Parameter `Eps1 = 100 km` dan `Eps2 = 24 jam` adalah asumsi operasional aktivitas manusia, bukan konstanta universal. Keduanya wajib dijelaskan secara jujur di Bab III, dibekukan sebelum pengujian (*rule freeze*), dan dianalisis batas kesalahannya (*error analysis*) di Bab IV.
- Dua peristiwa berbeda yang kebetulan terjadi pada hari berurutan dalam radius 100 km (selisih `< 24 jam`) akan tetap menyatu dalam satu rangkaian, sementara perjalanan multi-hari dengan jeda pemotretan lebih dari 24 jam tanpa foto perantara akan terpisah sebagai klaster berbeda.

## Verification & Related Context

Kepatuhan implementasi dikunci melalui pengujian otomatis (TDD) di modul forensik kolektif, helper rute OSRM, dan generator narasi (`en` dan `id`) untuk 6 skenario kunci: batch normal DSTL 2019 (rasio jeda 157x), foto lawas nyasar (5+1), ekspansi berantai perjalanan darat (> 100 km total), dua klaster dengan pemenang (4 vs 2), dua klaster seri (2 vs 2), serta lompatan spasial dalam waktu sempit (`<= 24 jam`) yang diteruskan ke Pilar 3.

Dokumen terkait:
- [ADR-002: Reposisi ExifSense Menjadi Wasit Koherensi Kronologi Spasio-Temporal](./adr_002_timeline_coherence_referee.md)
- [ST-DBSCAN untuk Pilar 2 ExifSense (Penjelasan Visual & Simulator)](../report/20261202_st_dbscan_pillar2_explainer.html)
- Birant, D., & Kut, A. (2007). ST-DBSCAN: An algorithm for clustering spatial-temporal data. *Data & Knowledge Engineering*, 60(1), 208-221.
