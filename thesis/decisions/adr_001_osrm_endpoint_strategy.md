---
title: "ADR-001: Hybrid OSRM Endpoint Strategy (Public Demo Default with Local Self-Hosted Override)"
type: adr
status: Accepted
date: 2026-11-03
deciders: [Eds, Antigravity]
tags: [geospatial, routing, osrm, forensics, cli]
parent_prd: null
parent_srs: null
supersedes: null
superseded_by: null
---

# ADR-001: Hybrid OSRM Endpoint Strategy (Public Demo Default with Local Self-Hosted Override)

## Context

Dalam rekonstruksi kronologi forensik citra digital (batch analysis), ExifSense menerapkan paradigma dual-distance untuk menjaga transparansi bukti: memisahkan fakta perpindahan koordinat garis lurus (dihitung secara matematis via formula Haversine) dari estimasi jarak rute fisik di jalan raya (diperkirakan via Open Source Routing Machine / OSRM).

Saat ini, modul `src/services/mapHelpers.ts` menggunakan alamat server demo publik `https://router.project-osrm.org` dengan batas waktu respons (timeout) 3 detik dan in-memory cache lokal. 

Namun, dalam metodologi pengujian skripsi (khususnya Pilar 5: Skalabilitas), sistem akan diuji memproses batch bertingkat dari 10 hingga 1000 citra digital. Server demo publik OSRM menerapkan pembatasan frekuensi yang ketat (rate limiting) berupa galat HTTP 429 (Too Many Requests), pembatasan kuota per IP, dan batas maksimal 100 titik koordinat (waypoints) per permintaan. Menjalankan pengujian massal ratusan hingga ribuan foto ke server publik pasti akan memicu pemblokiran koneksi, sehingga pengukuran throughput (citra per detik) dan latensi komputasi menjadi tidak valid.

Di sisi lain, jika sistem mewajibkan server lokal (self-hosted OSRM) sebagai satu-satunya cara menjalankan ExifSense, pengguna umum dan penguji akademis akan terbebani keharusan memasang Docker dan mengunduh berkas peta berukuran ratusan megabyte hanya untuk mencoba aplikasi.

## Decision

Kita menetapkan strategi endpoint OSRM hibrida:
1. Menjadikan server demo publik OSRM (`https://router.project-osrm.org`) sebagai endpoint bawaan (default). Pengguna yang menjalankan ExifSense untuk kebutuhan harian atau demonstrasi langsung mendapatkan estimasi rute jalan tanpa konfigurasi tambahan (zero setup).
2. Menyediakan opsi override endpoint melalui argumen CLI (misal: `--osrm-url <url>`) dan variabel lingkungan (environment variable `OSRM_URL`).
3. Untuk kebutuhan pengujian empiris skripsi (Pilar 5: Skalabilitas), pengujian diarahkan ke instans OSRM lokal berbasis Docker (`http://localhost:5000`) menggunakan potongan peta regional Geofabrik Skotlandia (`scotland-latest.osm.pbf`, ~314 MB) yang sesuai dengan cakupan dataset DSTL Scotland 2019.
4. Menjaga mekanisme degradasi anggun (graceful degradation) dan batas waktu 3 detik: jika endpoint OSRM (baik publik maupun lokal) tidak merespons atau mati, sistem secara otomatis mengembalikan nilai null untuk rute jalan dan tetap menyajikan perpindahan garis lurus Haversine tanpa memicu kegagalan (crash).

## Alternatives Considered

1. Server Demo Publik Penuh (Exclusively Public Demo Server):
   - Kelebihan: Tanpa instalasi lokal, tidak membutuhkan ruang disk penyimpanan.
   - Alasan Ditolak: Batasan rate limiting (HTTP 429) dan limitasi 100 titik membuat pengujian skalabilitas skala ratusan/ribuan citra di Pilar 5 mustahil dieksekusi secara valid.

2. Mewajibkan OSRM Lokal (Mandatory Local Self-Hosted OSRM):
   - Kelebihan: Bebas ketergantungan internet eksternal dan latensi query mendekati nol.
   - Alasan Ditolak: Membebani pengguna umum dengan hambatan awal (barrier to entry) yang tinggi karena harus memasang Docker dan mengunduh dataset OpenStreetMap regional.

3. Mocking / Data Rute Tiruan Statis (Static Route Mocking):
   - Kelebihan: Cepat, deterministik, tanpa server atau koneksi jaringan.
   - Alasan Ditolak: Tidak memenuhi tuntutan pengujian empiris ilmiah. Pilar 2 (Akurasi Komponen) dan Pilar 5 (Skalabilitas) menuntut pengukuran performa nyata dari latensi jaringan, throughput foto per detik, dan responsivitas parser OSRM terhadap koordinat GPS riil.

## Consequences

- Positif:
  - Kemudahan penggunaan langsung (out-of-the-box): Pengguna biasa dapat langsung menjalankan analisis batch tanpa repot mengonfigurasi Docker atau peta lokal.
  - Imunitas dari pembatasan kuota (rate-limit immunity): Pengujian batch besar pada riset skripsi dapat berjalan tanpa hambatan dengan menembak OSRM lokal pada `http://localhost:5000`.
  - Transparansi dan reproduksibilitas riset: Peneliti lain dapat mereproduksi hasil pengujian skalabilitas secara mandiri dengan kontainer Docker dan dataset Skotlandia yang tercatat jelas.
- Biaya Operasional / Konsekuensi Negatif:
  - Membutuhkan parameter konfigurasi tambahan pada modul loader dan runner CLI (`--osrm-url` / `OSRM_URL`).
  - Menjalankan OSRM lokal membutuhkan ruang penyimpanan ~1,5 GB untuk data peta Skotlandia dan RAM ~800 MB saat kontainer Docker aktif (meskipun telah diverifikasi sangat aman untuk komputer pengujian).

## Verification & Related Context

- Pengujian unit pada parser argumen CLI memastikan flag `--osrm-url` dan variabel `OSRM_URL` dapat dibaca dan menimpa URL bawaan dengan benar.
- Pengujian toleransi kesalahan (fault tolerance) memastikan sistem tetap berfungsi normal ketika URL OSRM yang dimasukkan tidak dapat dijangkau.
- Keputusan ini dicatat dan diindeks pada `thesis/README.md` sebagai bagian dari tata kelola arsitektur pengujian skripsi.
