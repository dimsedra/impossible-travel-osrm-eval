---
title: "Rencana Pemisahan Data (Data Split Plan) dan Protokol Eksperimen Anti-Bocor"
type: evaluation
status: active
date: 2026-12-14
aligned_with:
  - thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
  - thesis/evaluation/falsifiable_claims_and_metrics.md
  - thesis/evaluation/dstl_audit_and_osrm_baseline.md
---

# Rencana Pemisahan Data (*Data Split Plan*) & Protokol Eksperimen Anti-Bocor

Dokumen ini mengunci **Langkah 3** dari arahan dosen pembimbing (Pak Juri Pebrianto, 10 Desember 2026): pembagian dataset DSTL Scotland 2019 menjadi **Kelompok A (*Lembar Belajar / Kalibrasi*)** dan **Kelompok B (*Lembar Ujian / Test Set Steril*)**, pelaporan lintas pita jarak, resep gangguan `ExifTool` yang deterministik (bebas *cherry-picking*), serta prosedur ***Rule Freeze***.

> **Ringkasan 1 Menit:**
> 1. **Split 50/50 per hari & koridor perjalanan (0% bocor rute):** **Hari 1** (`2019-03-19`, 368 foto, koridor Barat/Highlands) = **Kelompok A (*Lembar Belajar*)**; **Hari 2** (`2019-03-20`, 368 foto, koridor Timur/Pesisir) = **Kelompok B (*Lembar Ujian*)**. Pasangan lintas-hari (`365.jpg → 366.jpg`) dikeluarkan.
> 2. **Evaluasi transparan lintas pita jarak (*distance strata*):** Melaporkan performa kedua metode pada seluruh pasangan apa adanya (`Semua`, termasuk `< 200 m`) sekaligus memecah akurasi per pita jarak (`< 200 m`, `200 m – 1 km`, `1 – 5 km`, `>= 5 km`, plus irisan gabungan `>= 200 m` dan `>= 1 km`). Temuan kegagalan *road snapping* pada `< 200 m` dibahas sebagai bukti empiris dan rekomendasi praktis di Bab IV.
> 3. **Gangguan `ExifTool` 100% mekanis (anti *cherry-picking*):** Fokus pada pemotongan jeda waktu `DateTimeOriginal` secara seragam pada seluruh pasangan di *working copy* terpisah dalam **6 tingkat kesulitan** (`75%`, `60%`, `50%`, `40%`, `25%`, `10%` dari jeda asli — dari sangat halus hingga ekstrem) tanpa mengubah geometri jalan asli DSTL.
> 4. **Kalibrasi setara & *Rule Freeze*:** Baik Wasit Lama (`X km/jam`) maupun Wasit Baru (`Y kali`) sama-sama dikalibrasi di Kelompok A pada target **`FPR <= 5%`**, dibekukan (*Rule Freeze*), lalu diuji sekali di Kelompok B.

---

## 1. Struktur Pemisahan Data (Kelompok A vs Kelompok B)

Berdasarkan hasil audit empiris pada [Laporan Audit DSTL & OSRM Baseline](./dstl_audit_and_osrm_baseline.md), arsip induk `/home/eds/Pictures/archive` (736 foto, 100% lolos Pilar 1) terbagi alami menjadi 2 hari perjalanan darat yang seimbang persis 50/50 tanpa tumpang tindih rute:

| Atribut | Kelompok A — **Lembar Belajar (*Calibration / Dev*)** | Kelompok B — **Lembar Ujian (*Held-Out Test*)** |
| :--- | :--- | :--- |
| **Tanggal Perjalanan** | `2019-03-19` (Hari 1, `10:35–22:04`) | `2019-03-20` (Hari 2, `05:58–17:06`) |
| **Koridor Rute** | Barat / Highlands (Glasgow → Loch Lomond → Highlands → Inverness) | Timur / Pesisir (Inverness → Aberdeen → pesisir timur → Edinburgh) |
| **Jumlah Foto Asli** | **368 foto** | **368 foto** |
| **Jumlah Pasangan Berurutan** | **367 pasang** (`366` dengan `dt > 0`, `1` dengan `dt = 0`) | **367 pasang** (`367` dengan `dt > 0`) |
| **Pasangan `d_Haversine < 200 m`** | **230 pasang** (`dt > 0`) | **229 pasang** (`dt > 0`) |
| **Pasangan `d_Haversine >= 200 m`** | **136 pasang** (`dt > 0`) | **138 pasang** (`dt > 0`) |
| **Pasangan `d_Haversine >= 1,0 km`** | **79 pasang** (`dt > 0`) | **68 pasang** (`dt > 0`) |
| **Pasangan `d_Haversine >= 5,0 km`** | **14 pasang** (`dt > 0`) | **19 pasang** (`dt > 0`) |
| **Peran Metodologis** | Eksplorasi, penyetelan *edge case*, validasi level gangguan, dan **kalibrasi batas `X` & `Y`** | **Steril** selama kalibrasi; dipakai **sekali** untuk hasil final ROC, AUC, dan *Detection Rate* Bab IV |

### Aturan Isolasi & Tata Kelola Berkas
- **Pasangan lintas-hari (`365.jpg → 366.jpg`, jeda menginap `474,8 menit` di Inverness):** dikeluarkan dari kedua kelompok agar tidak ada jembatan data antara Kelompok A dan Kelompok B (`367 + 367 = 734` pasangan dalam-hari; `1` pasangan lintas-hari di-drop).
- **Pengurutan wajib berbasis `DateTimeOriginal`:** pasangan berurutan (`foto[i] → foto[i+1]`) selalu dibentuk setelah pengurutan kronologis `DateTimeOriginal` (dengan nama berkas hanya sebagai *tie-breaker* bila `Delta_t = 0`), sehingga 5 berkas `731–735.jpg` otomatis berada pada posisi waktunya yang benar.
- **Arsip induk 100% *Read-Only*:** `/home/eds/Pictures/archive` tidak pernah diubah. Seluruh salinan data anomali `ExifTool` dibuat pada direktori *working copy* terpisah di luar repositori produk utama (dan di luar `/home/eds/Pictures/archive`), dengan verifikasi hash SHA-256 pada arsip asli.

---

## 2. Aturan *Edge Case* & Pelaporan Transparan Lintas Pita Jarak

Agar perbandingan **Wasit Lama (Haversine)** vs **Wasit Baru (OSRM)** adil dan bebas tuduhan *cherry-picking*, kedua metode dievaluasi menggunakan *engine* ekstraksi EXIF & kalkulasi jarak/rute yang dipinjam dari ExifSense dengan perlakuan *edge case* yang identik:

### 2.1 Penanganan *Edge Case* Identik (Kedua Metode)
- **`Delta_t <= 0 detik` (misal `082.jpg → 083.jpg` di Kelompok A):** dicatat sebagai skor `∞` (indikasi konflik waktu ekstrem) pada kedua metode.

### 2.2 Evaluasi Menyeluruh & Rincian per Pita Jarak (*Distance Strata*)
Alih-alih membuang atau menyembunyikan pasangan jarak mikro sejak awal, evaluasi Bab IV melaporkan **seluruh data apa adanya** sekaligus memecahnya per pita jarak agar terlihat jelas di rentang jarak mana masing-masing metode unggul atau gagal:
1. **Evaluasi Penuh (Seluruh 367 pasangan per kelompok, termasuk `< 200 m`):** memperlihatkan secara jujur dampak *road snapping* OSRM pada jarak mikro.
2. **Rincian Akurasi per Pita Jarak (*Distance Strata*):**
   - **Pita 1 (`< 200 m`):** zona mikro / pejalan kaki (`230` pasang di A, `229` di B — menjadi bukti empiris efek *road snapping* untuk pembahasan rekomendasi *minimum displacement guard* di Bab IV).
   - **Pita 2 (`200 m – 1,0 km`):** perpindahan jarak pendek dalam kota/desa (`57` pasang di A, `70` di B).
   - **Pita 3 (`1,0 – 5,0 km`):** perjalanan darat pendek–menengah (`65` pasang di A, `49` di B).
   - **Pita 4 (`>= 5,0 km`):** perjalanan antar-kota (`14` pasang di A, `19` di B — *detour* paling terasa).
   - **Irisan Gabungan Perjalanan Darat:** dilaporkan pada **`>= 200 m`** (`n = 136` di A, `138` di B) dan **`>= 1,0 km`** (`n = 79` di A, `68` di B) yang memiliki kecukupan sampel statistik sekaligus berada di domain perpindahan antar-lokasi.

---

## 3. Resep Gangguan `ExifTool` Deterministik (*Perturbation Sweep*)

Untuk menghindari bias pemilihan titik (*cherry-picking*) pada koordinat GPS, eksperimen inti menggunakan **manipulasi `DateTimeOriginal` secara mekanis dan seragam** pada seluruh pasangan yang dievaluasi (geometri jalan asli DSTL tidak diubah sama sekali). Manipulasi koordinat GPS ditangguhkan agar seluruh kenaikan performa murni diuji pada jaringan jalan asli DSTL.

### 3.1 Mekanisme Pemotongan Jeda Waktu Bertingkat (6 Tingkat Kesulitan)
Untuk setiap pasangan asli `(foto_i, foto_j)` yang memiliki jeda waktu asli `Delta_t_asli > 0`, dibuat salinan kerja pasangan anomali menggunakan `ExifTool` (`-DateTimeOriginal=...`) dengan **memotong jeda waktunya** menjadi sisa persentase tertentu dari waktu asli (minimal `1 detik`).

*Contoh sederhana:* Jika dua foto asli berjarak `10 km` memiliki jeda asli **10 menit** (kecepatan normal `60 km/jam`), maka pemotongan jeda waktu menjadi **50%** mengubah jedanya menjadi **5 menit** (kecepatan seolah `120 km/jam`), dan pemotongan menjadi **10%** mengubah jedanya menjadi **1 menit** (`600 km/jam`).

| Tingkat Gangguan | Sisa Jeda Waktu | Efek Kecepatan | Contoh pada Jeda Asli 10 Menit (`60 km/jam`) | Analogi Tes Mata |
| :--- | :---: | :---: | :--- | :--- |
| **Level 1 — Sangat Halus** | **`75%`** | `1,33×` lebih cepat | Jadi `7,5 menit` (`~80 km/jam`) | Huruf paling kecil (nyaris menyatu dengan data asli) |
| **Level 2 — Halus** | **`60%`** | `1,67×` lebih cepat | Jadi `6 menit` (`~100 km/jam`) | Huruf kecil (zona abu-abu utama) |
| **Level 3 — Ringan** | **`50%`** | `2,0×` lebih cepat | Jadi `5 menit` (`~120 km/jam`) | Huruf kecil–sedang |
| **Level 4 — Sedang** | **`40%`** | `2,5×` lebih cepat | Jadi `4 menit` (`~150 km/jam`) | Huruf sedang |
| **Level 5 — Kuat** | **`25%`** | `4,0×` lebih cepat | Jadi `2,5 menit` (`~240 km/jam`) | Huruf besar |
| **Level 6 — Ekstrem** | **`10%`** | `10,0×` lebih cepat | Jadi `1 menit` (`~600 km/jam`) | Huruf paling besar (*sanity check*) |

*Catatan disiplin:*
- **Cakupan 100% (rasio 1 : 1 Asli vs Anomali per level):** Seluruh pasangan dalam-hari dengan `dt > 0` pada masing-masing kelompok (**366 pasang** di Kelompok A dan **367 pasang** di Kelompok B) dibuatkan versi anomalinya untuk setiap level (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`) — bukan memilih sebagian sampel — sehingga kelas selalu seimbang `50% : 50%` di setiap level maupun setiap pita jarak (`>= 1 km`: `79:79` di A, `68:68` di B; `>= 200 m`: `136:136` di A, `138:138` di B) dan 100% bebas *cherry-picking*.
- **Konsistensi A → B:** Keenam tingkat pemotongan waktu yang **persis sama** diterapkan secara terpisah ke salinan Kelompok A (*Lembar Belajar*) dan salinan Kelompok B (*Lembar Ujian*).
- **Independen per pasang & hemat disk:** Setiap pasangan anomali `(foto_i, foto_j)` dimanipulasi secara independen per pasang (menyalin dan mengedit `DateTimeOriginal` pada berkas `foto_j` menggunakan `ExifTool` di direktori *working copy* terpisah agar tidak merusak pasangan tetangga), dan dapat diproses bergiliran per level agar pemakaian disk tetap ringan sementara arsip induk tetap 100% utuh.

---

## 4. Protokol Kalibrasi Setara & *Rule Freeze*

Untuk menjaga kesetaraan antara **Wasit Lama (Haversine)** dan **Wasit Baru (OSRM)** sekaligus mencegah *data leakage*:

1. **Tahap 1 — Eksplorasi & Kalibrasi (Hanya Kelompok A):**
   - Hitung skor `v_Haversine = d_Haversine / Delta_t_EXIF` (Wasit Lama) dan `r_OSRM = t_OSRM / Delta_t_EXIF` (Wasit Baru) pada `Asli A` + `Anomali A` (6 tingkat: `75%`, `60%`, `50%`, `40%`, `25%`, `10%`).
   - Lakukan *threshold sweep* pada **kedua wasit** untuk menghasilkan kurva ROC dan skor AUC di Kelompok A.
   - Tentukan **batas vonis empiris (*operating point*)** yang setara bagi kedua wasit menggunakan aturan objektif yang sama: **ambang terketat dengan *False Alarm Rate* `FPR <= 5%` pada `Asli A`**:
     - Wasit Lama (Haversine) → **`X km/jam`**
     - Wasit Baru (OSRM) → **`Y kali`**
   - *(Opsional pembanding konteks industri: batas pesawat ~`800 km/jam` dapat diplot sebagai titik referensi tambahan, tetapi lawan utama OSRM tetap Wasit Lama versi terkalibrasi `X km/jam`.)*
2. **Tahap 2 — *Rule Freeze*:**
   - Bekukan seluruh parameter (`X km/jam`, `Y kali`, serta 6 tingkat pemotongan waktu `75%–10%`) ke dalam catatan hasil kalibrasi sebelum menyentuh Kelompok B.
   - Setelah *Rule Freeze*, **dilarang mengubah threshold atau resep gangguan** berdasarkan hasil Kelompok B.
3. **Tahap 3 — Pengujian Final Steril (Hanya Kelompok B):**
   - Terapkan resep gangguan yang sudah beku ke salinan Kelompok B (`Asli B` + `Anomali B` pada 6 tingkat: `75%`, `60%`, `50%`, `40%`, `25%`, `10%`).
   - Evaluasi **kedua wasit** pada Kelompok B untuk menghasilkan angka resmi Bab IV:
     - Kurva ROC & skor **AUC** (gabungan dan per tingkat gangguan `75%–10%`, serta per pita jarak).
     - ***Detection Rate* (TPR)** dan ***False Alarm Rate* (FPR)** aktual pada batas beku **`X km/jam`** dan **`Y kali`**.
     - Metrik **Dimensi 2** (latensi `ms`: median/p95/total, *Coverage*, ukuran disk `.osrm*`, dan pemakaian RAM container Docker).
   - Terapkan syarat gagal (*falsification condition*) sesuai [Kerangka Klaim Falsifiable](./falsifiable_claims_and_metrics.md).
