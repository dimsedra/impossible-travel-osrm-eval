---
title: "ADR-004: Pemfokusan Inti Skripsi ke Deteksi Impossible Travel Berbasis Durasi Rute Jalan OSRM vs Garis Lurus Haversine Lintas Threshold"
type: adr
status: Accepted
date: 2026-12-08
last_updated: 2026-12-11
deciders: [Eds, Pak Juri Pebrianto, Antigravity]
tags: [architecture, research-focus, impossible-travel, osrm, haversine, roc, evaluation, forensics, data-split]
parent_intent: thesis/decisions/adr_002_timeline_coherence_referee.md
supersedes: thesis/decisions/adr_003_pillar2_st_dbscan_event_coherence.md
superseded_by: null
---

# ADR-004: Pemfokusan Inti Skripsi ke Deteksi Impossible Travel Berbasis Durasi Rute Jalan OSRM vs Garis Lurus Haversine Lintas Threshold

## Ringkasan 1 Menit (Pegangan Anti Cold-Context)

> **Status dari Pembimbing (Pak Juri Pebrianto, 10 Des 2026):** *"Dokumennya oke, boleh lanjut. Arahnya sudah okeh."*

Kalau membuka proyek ini lagi dari nol, cukup ingat **4 hal inti** ini:

1. **Apa inti skripsinya?**
   Membuktikan satu pertanyaan ilmiah secara mendalam: untuk mendeteksi perpindahan antar-foto yang tidak masuk akal (*impossible travel*) pada **perjalanan darat**, apakah **Wasit Baru (rasio durasi rute jalan OSRM)** lebih akurat daripada **Wasit Lama (kecepatan garis lurus Haversine)**?
2. **Bagaimana posisi fitur ExifSense lainnya? (Analogi Pak Juri)**
   - **Wasit** = Mesin deteksi *impossible travel* (OSRM vs Haversine). **Ini fokus utama naskah skripsi.**
   - **Pengeras Suara** = *Template-based NLG* di ExifSense Web/CLI. **Tetap dipakai** supaya pengguna awam paham putusan wasitnya, tapi bukan inti pembuktian kebaruan riset.
   - **Uji Penonton** = *User testing* (partisipan / NASA-TLX). **Statusnya opsional**: hanya dikerjakan setelah wasit terbukti *dan* waktu masih cukup. Jika waktu mepet, dibuang.
3. **Bagaimana cara mengujinya biar adil dan tidak curang?**
   - **Dua sumbu uji (*2 sweeps*):** (a) menggeser ambang batas vonis (*threshold sweep* → kurva ROC & AUC), **dan** (b) memvariasikan **besaran gangguan** editan ExifTool dari ringan sampai berat (analogi tes mata: kalau semua huruf besar, semua wasit lulus; bedanya baru terlihat di huruf kecil/gangguan halus).
   - **Pemisahan data anti-bocor (*Lembar Belajar vs Lembar Ujian*):** Foto asli DSTL dipisah dulu per rute/sesi perjalanan menjadi **Kelompok A** dan **Kelompok B**, lalu masing-masing dibuatkan salinan anomali ExifTool secara terpisah. Mencari angka batas vonis (**kalibrasi**) hanya boleh dilakukan di Lembar Belajar, dibekukan (*Rule Freeze*), lalu diuji final di Lembar Ujian.
4. **Realita saat ini & 3 langkah terdekat dari Pak Juri:**
   - Di kode sekarang (`src/`), **Pilar 1** (gerbang wajib waktu EXIF + GPS) dan **Haversine** sudah berjalan, sedangkan **`routes[0].duration` OSRM**, endpoint OSRM lokal Docker, dan skrip eksperimen **belum dibuat**.
   - **3 target langsung sebelum masuk eksperimen penuh:** (1) hasil audit `exiftool` pada dataset DSTL di `/home/eds/Pictures/archive` (*read-only*), (2) rasio jarak/durasi rute jalan OSRM dibanding garis lurus Haversine pada data asli DSTL, dan (3) rencana pemisahan data (*data split*) berdasarkan struktur rute/sesi nyata di DSTL.

---

## Context

Setelah meninjau rencana 4 pilar wasit pada ADR-002 dan rancangan Pilar 2 berbasis ST-DBSCAN pada ADR-003, dosen pembimbing (Pak Juri Pebrianto) memberikan koreksi metodologis yang mendasar:

1. Skripsi harus menjawab **satu pertanyaan penelitian secara mendalam**, bukan memamerkan sistem dengan empat fitur sekaligus yang masing-masing dangkal.
2. Pengelompokan foto menjadi peristiwa (Pilar 2 / *event clustering*) lemah sebagai inti kebaruan penelitian karena sudah diselesaikan sejak 2002-2003 (misalnya *PhotoTOC*, Platt et al., 2002) dan sudah tersedia harian di galeri ponsel pintar.
3. Ambang batas deteksi tidak boleh berupa angka tebakan (*magic number* seperti `100 km`, `24 jam`, atau kecepatan pesawat `800 km/jam`), dan tidak boleh memakai rata-rata data normal (karena rata-rata memotong separuh distribusi data asli dan menghasilkan *False Alarm* tinggi).

Di sisi lain, pembimbing mengidentifikasi celah riset (*research gap*) yang lebih tajam dan langsung mengangkat kekuatan arsitektur ExifSense: konsep *impossible travel* di industri selama ini didominasi sistem autentikasi login menggunakan jarak garis lurus dan ambang tetap sekelas kecepatan pesawat. Belum banyak studi *peer-reviewed* yang (a) mengukur *detection rate* dan *false alarm* lintas rentang threshold dan lintas besaran gangguan, (b) memakai **durasi rute jalan nyata (OSRM)** sebagai basis penilaiannya, dan (c) menerapkannya pada **forensik metadata foto (EXIF + GPS)**.

Pada tinjauan 10 Desember 2026, pembimbing menyetujui arah ini untuk dilanjutkan dengan empat syarat penyempurnaan metodologi:
1. Menambahkan variasi **besaran gangguan (*perturbation magnitude*)** selain *threshold sweep*.
2. Menerapkan **pemisahan data (*data split*)** agar kalibrasi dan pengujian tidak memakai lembar data yang sama.
3. Memisahkan jelas bukti praktik industri (blog/paten) dari **landasan riset *peer-reviewed*** (daftar paper rujukan pembimbing + identifikasi penulis paper Konstanz).
4. Membuktikan karakteristik dataset DSTL terlebih dahulu lewat **hasil audit `exiftool` dan rasio rute vs garis lurus** sebelum mengklaim kesesuaiannya dengan domain perjalanan darat.

---

## Decision

Kita memfokuskan inti pembuktian ilmiah skripsi ExifSense pada **satu kontribusi utama**: deteksi kewajaran perpindahan antar-foto (*impossible travel*) berbasis **durasi rute jalan OSRM** yang diadu langsung melawan pendekatan baseline **jarak garis lurus Haversine** lintas rentang threshold dan lintas tingkat kesulitan gangguan.

Ketentuan arsitektur dan metodologi yang ditetapkan:

### 1. Peran Sistem Utuh, Pilar 1, NLG, dan User Testing
- **Produk ExifSense (Pengeras Suara & Wadah Sistem):** Tetap dipertahankan utuh (Web *client-side zero-upload*, ekstraksi EXIF, peta rute, template NLG Indonesia/Inggris agar pengguna awam paham putusan wasit, ekspor laporan, dan CLI), namun naskah skripsi berfokus pada pembuktian **wasitnya**, bukan pada NLG.
- **Pilar 1 (Prasyarat Masuk):** Gerbang kelengkapan bukti yang sudah selesai diimplementasikan (wajib `DateTimeOriginal`/`CreateDate`/`DateTime` valid tanpa cadangan `fileDate`, serta `GPSLatitude`/`GPSLongitude` valid) dipertahankan sebagai **filter wajib (*precondition*)** sebelum evaluasi perpindahan dijalankan.
- **Pilar 2 & Pilar 4:** Ditangguhkan dari ruang lingkup pembuktian utama skripsi agar penelitian fokus penuh.
- **User Testing (Uji Penonton):** Bersifat **opsional** — hanya dijalankan setelah pembuktian wasit selesai dan jika sisa waktu memungkinkan; jika tidak, ditiadakan.

### 2. Adu Wasit Baru vs Wasit Lama
- **Wasit Lama (Baseline):** Menghitung kecepatan garis lurus Haversine (`d_Haversine / Delta_t_EXIF` dalam `km/jam`) dari `GPSLatitude`, `GPSLongitude`, dan selisih `DateTimeOriginal` antar-foto berurutan.
- **Wasit Baru (Usulan ExifSense):** Menghitung **rasio durasi rute jalan OSRM** (`t_OSRM / Delta_t_EXIF`, tanpa satuan / *multiplier*), menggunakan `routes[0].duration` dari OSRM terhadap selisih `DateTimeOriginal`. Nilai `<= 1,0x` menandakan waktu di EXIF setara atau lebih lama dari durasi rute jalan (wajar), sedangkan nilai `> 1,0x` menandakan waktu di EXIF lebih singkat daripada waktu tempuh jalan raya.
- **Pembanding Tengah (Opsional):** Kecepatan jarak rute jalan OSRM (`d_OSRM / Delta_t_EXIF` dalam `km/jam`) untuk memisahkan kontribusi faktor jalan memutar vs faktor kelas/kecepatan jalan.

### 3. Batasan Domain Perjalanan Darat (*Road/Terrestrial Travel*)
- Evaluasi dibatasi secara eksplisit pada skenario **perjalanan darat** menggunakan profil kendaraan jalan raya OSRM (*driving*).
- Moda transportasi udara (pesawat/helikopter) dan laut (kapal/feri) berada di luar ruang lingkup pembuktian; batasan ini sekaligus menjelaskan mengapa ambang kecepatan pesawat (~800 km/jam) dari praktik login *impossible travel* terlalu longgar untuk forensik foto perjalanan darat.
- **Klaim atas dataset DSTL Scotland 2019 tidak diasumsikan di muka:** Karakteristik isi DSTL (kelengkapan EXIF/GPS, ada-tidaknya perjalanan non-darat, dan besaran rasio rute memutar vs garis lurus) **wajib dibuktikan dulu lewat audit `exiftool` dan pengukuran OSRM** di environment lokal.

### 4. Protokol Evaluasi Dua Sumbu & Pemisahan Data Anti-Bocor
- **Sumbu Uji 1 — *Threshold Sweep* (Ambang Batas Wasit):** Menyapu rentang nilai threshold dari ketat hingga longgar untuk menghasilkan **kurva ROC** (*Detection Rate* vs *False Alarm Rate*), skor **AUC**, serta perbandingan *Detection Rate* pada *False Alarm* rendah (misalnya FPR `<= 5%`).
- **Sumbu Uji 2 — *Perturbation Sweep* (Besaran Gangguan / Tingkat Kesulitan):** Data anomali hasil manipulasi `DateTimeOriginal` atau GPS via `ExifTool` dirancang bertingkat (misalnya gangguan **ringan/halus**, **sedang**, dan **ekstrem**), bukan hanya manipulasi ekstrem. Tujuannya agar pengujian benar-benar membedakan ketajaman kedua wasit pada kasus sulit (bukan sekadar "huruf besar di tes mata" di mana semua wasit lulus).
- **Pemisahan Data (*Lembar Belajar vs Lembar Ujian*) & Arti "Kalibrasi":**
  Meskipun peneliti mengetahui label kunci jawaban (*ground truth*: asli vs editan ExifTool), **wasit tetap membutuhkan angka batas vonis (`X km/jam` dan `Y kali`) yang dicari secara empiris dari data** (bukan tebakan). Proses mencari angka batas dan menyetel penanganan *edge case* inilah yang disebut **kalibrasi**, dan **tidak boleh memakai data yang sama dengan data ujian akhir**:

```text
Arsip Induk DSTL Asli (/home/eds/Pictures/archive — 100% Read-Only)
 ├── Kelompok A (Sebagian rute/sesi perjalanan)
 │    └── Asli A + Salinan Edit ExifTool A  ──► LEMBAR BELAJAR (Kalibrasi)
 │                                              • Eksplorasi & atur edge case
 │                                              • Sapu ROC & cari batas X, Y (misal FPR <= 5%)
 │                                              • Bekukan batas (Rule Freeze)
 │
 └── Kelompok B (Sisa rute/sesi perjalanan, terpisah penuh)
      └── Asli B + Salinan Edit ExifTool B  ──► LEMBAR UJIAN (Test Set Steril)
                                                • Pakai resep gangguan yang sama
                                                • Uji final dengan batas X, Y yang sudah beku
                                                • Hasil akhir Bab IV (ROC, AUC, Detection Rate)
```

- **Biaya Praktis dan *Trade-Off* (*Efisiensi / "Murah Mahal"*):** Selain efektivitas deteksi (*"enak tidak"*), evaluasi turut melaporkan **latensi per pasangan foto** (`ms`: median, p95, total), **tingkat cakupan / kegagalan rute** (*Coverage / Routing Failure Rate*, `%`), serta **kebutuhan sumber daya** (*Resource Footprint*: ukuran berkas peta `.osrm`, pemakaian RAM container Docker lokal, dan ketergantungan jaringan dibanding Haversine yang 100% *offline*).

---

## Alternatives Considered

1. **Meneruskan Rencana 4 Pilar Sekaligus (ADR-002 Awal):**
   Kelebihannya cakupan sistem terasa lengkap. Ditolak karena memecah fokus skripsi menjadi empat pembuktian terpisah yang rawan dangkal dan terlalu berorientasi *show-off* fitur sistem daripada pembuktian satu pertanyaan ilmiah.
2. **Menjadikan Pilar 2 (ST-DBSCAN Event Clustering, ADR-003) sebagai Inti Skripsi:**
   Kelebihannya mudah dihubungkan dengan narasi foto nyasar. Ditolak karena *photo event clustering* sudah mapan sejak 2002-2003 (Platt et al., 2002) dan telah menjadi fitur standar galeri ponsel, sehingga kontribusi kebaruannya lemah untuk skripsi.
3. **Memakai Ambang Tetap Tunggal (Kecepatan Pesawat ~800 km/jam atau Magic Number) Tanpa Split Data:**
   Kelebihannya sederhana tanpa eksperimen kurva ROC atau pemisahan data. Ditolak karena batas kecepatan pesawat terlalu longgar untuk perjalanan darat, angka tebakan tidak punya pijakan empiris, dan memilih batas dari data yang sama dengan data uji menimbulkan kebocoran (*data leakage*).

---

## Consequences

Konsekuensi positif:
- Pertanyaan penelitian tajam, terfokus, dan sudah mendapat persetujuan arah (*go-ahead*) dari dosen pembimbing.
- Fitur ExifSense yang sudah dibangun (Haversine + OSRM + NLG ramah awam + Pilar 1) tetap terpakai dengan peran yang jelas (wasit vs pengeras suara).
- Beban riset lebih realistis karena *user testing* tidak lagi menjadi syarat wajib kelulusan (opsional jika waktu cukup).
- Desain eksperimen tahan kritik metodologis (dua sumbu *sweep* + pemisahan *calibration/test split* per rute/sesi).

Konsekuensi dan pekerjaan lanjutan yang perlu diselesaikan:
1. **Audit DSTL & Cek Kelayakan (Prioritas 1 — Diminta Pembimbing):**
   - Menjalankan audit `exiftool` *read-only* terhadap `/home/eds/Pictures/archive`.
   - Mengukur rasio rute OSRM vs garis lurus Haversine pada pasangan asli DSTL.
   - Menyusun rencana konkret pembagian Kelompok A (Lembar Belajar) vs Kelompok B (Lembar Ujian) berdasarkan struktur rute/sesi nyata di DSTL.
2. **Pembaruan Kode & Skrip Eksperimen (Prioritas 2):**
   - Menambahkan ekstraksi `duration` (`routes[0].duration` / `legs[].duration`) dan opsi endpoint OSRM lokal Docker di [mapHelpers.ts](file:///home/eds/Code/ExifSense/src/services/mapHelpers.ts).
   - Membangun modul skor wasit dan skrip eksperimen *2-sweep* (ambang × besaran gangguan).
3. **Pembaruan Referensi & Naskah Proposal (Prioritas 3):**
   - Melengkapi daftar pustaka *peer-reviewed* dari daftar paper pembimbing (termasuk identifikasi lengkap penulis/judul/tahun paper Universitas Konstanz).
   - Menyelaraskan `proposal/proposal_penelitian.md` dan `contracts/master_scope_contract.md` agar fokus pada wasit *impossible travel* dan menandai *user testing* sebagai opsional.

---

## Verification & Related Context

### Pemisahan Jenis Rujukan (Sesuai Koreksi Pembimbing)

**A. Landasan Riset *Peer-Reviewed* (Untuk Bab II — Wajib Dilengkapi):**
- Platt, J. C., Czerwinski, M., & Field, B. A. (2002). *PhotoTOC: Automatic Clustering for Browsing Personal Photographs*. Microsoft Research Technical Report `MSR-TR-2002-17` (`https://www.microsoft.com/en-us/research/wp-content/uploads/2002/02/tr-2002-17.pdf`).
- **[PR — Lengkapi Sitasi]** Publikasi spasio-temporal Universitas Konstanz (`https://kops.uni-konstanz.de/entities/publication/a886e796-2e86-4025-ac20-d2bc444fadc1`) — *nama penulis, tahun, dan judul lengkap wajib diverifikasi dan dicantumkan.*
- **[PR — Masukkan ke Naskah]** Daftar paper *peer-reviewed* tambahan yang diberikan Pak Juri Pebrianto (belum tercantum di dokumen ini karena fokus awal masih pada *alignment* arah).

**B. Konteks Praktik Industri (Bukan Landasan Riset Utama):**
- Paten USPTO `US10333944` (`https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10333944`) — bukti praktik deteksi *impossible travel* pada login berbasis jarak lurus.
- Paten `US20130022282A1` (`https://patents.google.com/patent/US20130022282A1/en`).
- WorkOS Engineering Blog: *Impossible Travel* (`https://workos.com/blog/impossible-travel`) — ilustrasi praktik industri batas kecepatan pesawat (~500 mph / 800 km/jam).

### Dokumen Terkait
- [Kerangka Klaim Falsifiable dan Metrik Evaluasi](../evaluation/falsifiable_claims_and_metrics.md)
- [ADR-002: Reposisi ExifSense Menjadi Wasit Koherensi Kronologi Spasio-Temporal](./adr_002_timeline_coherence_referee.md)
- [ADR-003: Adaptasi ST-DBSCAN dan Parameter Operasional untuk Pilar 2 (Superseded)](./adr_003_pillar2_st_dbscan_event_coherence.md)
- [Lab Visual Interaktif: Adu Wasit Haversine vs Durasi Rute Jalan OSRM](../report/20261203_impossible_travel_haversine_vs_osrm.html)
