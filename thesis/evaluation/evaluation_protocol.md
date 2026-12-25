---
title: "Protokol Evaluasi, Pemisahan Data Anti-Bocor, dan Kerangka Klaim Falsifiable"
type: evaluation
status: active
date: 2026-12-25
aligned_with:
  - thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
  - thesis/evaluation/dstl_audit_and_osrm_baseline.md
---

# Protokol Evaluasi, Pemisahan Data Anti-Bocor & Kerangka Klaim *Falsifiable*

Dokumen tunggal ini menyatukan rancangan klaim *falsifiable*, metrik multi-kriteria (efektivitas deteksi vs biaya praktis), pemisahan data **Hari 1 (*Lembar Belajar*) vs Hari 2 (*Lembar Ujian*)**, resep gangguan `ExifTool` 6 tingkat, serta prosedur ***Rule Freeze*** sesuai [ADR-004](../decisions/adr_004_focus_impossible_travel_osrm_duration.md) dan hasil audit empiris pada [dstl_audit_and_osrm_baseline.md](./dstl_audit_and_osrm_baseline.md).

---

## 1. Subjek Perbandingan & Prasyarat Masuk (Pilar 1)

Evaluasi dibatasi pada domain **perjalanan darat** (*road/terrestrial travel*, profil `car.lua` OSRM lokal Docker). Setiap berkas wajib lolos gerbang kelengkapan bukti **Pilar 1** (memiliki `DateTimeOriginal`/`CreateDate`/`DateTime` valid tanpa *fallback* ke `fileDate`, serta koordinat `GPSLatitude`/`GPSLongitude` valid bukan `(0,0)`).

| Peran | Metode | Rumus Skor | Satuan |
| :--- | :--- | :--- | :--- |
| **Baseline (Wasit Lama)** | Kecepatan Garis Lurus Haversine | `v_Haversine = d_Haversine / Delta_t_EXIF` | `km/jam` |
| **Usulan (Wasit Baru)** | Rasio Durasi Rute Jalan OSRM | `r_OSRM = t_OSRM / Delta_t_EXIF` | Tanpa satuan (*multiplier*) |

- **Penanganan *edge case* identik:** Kasus `Delta_t <= 0 detik` (misal `082.jpg → 083.jpg`) dicatat sebagai skor `+∞` pada kedua metode.
- **Prasyarat integritas (*sanity check*):** Arsip induk `/home/eds/Pictures/archive` dijaga **100% *read-only*** (verifikasi hash SHA-256 0 bit berubah sebelum dan sesudah proses), dan kegagalan rute OSRM wajib dilaporkan eksplisit tanpa mengarang durasi/jarak.

---

## 2. Pemisahan Data Anti-Bocor (50/50 per Hari & Koridor)

Pengurutan foto wajib berdasarkan `DateTimeOriginal` (nama berkas hanya sebagai *tie-breaker* saat `dt = 0`, sehingga `731.jpg–735.jpg` berada di urutan kronologis sebenarnya). Pasangan lintas-hari (`365.jpg → 366.jpg`) dikeluarkan.

| Atribut | Kelompok A — **Lembar Belajar (*Calibration*)** | Kelompok B — **Lembar Ujian (*Held-Out Test*)** |
| :--- | :--- | :--- |
| **Tanggal & Koridor** | `2019-03-19` (Hari 1 — Barat/Highlands: Glasgow → Inverness) | `2019-03-20` (Hari 2 — Timur/Pesisir: Inverness → Aberdeen → Edinburgh) |
| **Foto Asli** | **368 foto** | **368 foto** |
| **Pasangan Dalam-Hari** | **367 pasang** (`366` `dt > 0`, `1` `dt = 0`) | **367 pasang** (`367` `dt > 0`) |
| **Pita `< 200 m`** | `230` pasang (`dt > 0`) | `229` pasang (`dt > 0`) |
| **Pita `200 m – 1,0 km`** | `57` pasang (`dt > 0`) | `70` pasang (`dt > 0`) |
| **Pita `1,0 – 5,0 km`** | `65` pasang (`dt > 0`) | `49` pasang (`dt > 0`) |
| **Pita `>= 5,0 km`** | `14` pasang (`dt > 0`) | `19` pasang (`dt > 0`) |
| **Irisan `>= 200 m` / `>= 1,0 km`** | `136` / `79` pasang | `138` / `68` pasang |
| **Peran Metodologis** | Kalibrasi batas vonis `X` & `Y` (`FPR <= 5%`) → ***Rule Freeze*** | **Steril** saat kalibrasi; dipakai sekali untuk hasil final Bab IV |

Evaluasi melaporkan performa pada **seluruh data (`Semua`)** sekaligus merincinya per pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`, serta irisan `>= 200 m` dan `>= 1 km`) agar efek *road snapping* `< 200 m` terlihat transparan.

---

## 3. Protokol Dua Sumbu (*2 Sweeps*) & Resep Gangguan `ExifTool`

### 3.1 Sumbu 1 — *Threshold Sweep*, Kalibrasi per Irisan Utama & *Rule Freeze*
- Menyapu seluruh rentang ambang batas untuk menghasilkan kurva **ROC** dan skor **AUC** tanpa bergantung pada *magic number*.
- Pada **Kelompok A (Hari 1)**, kedua wasit dikalibrasi secara setara pada target salah tuduh rendah **`FPR <= 5%`** (memilih batas konservatif terkecil dari distribusi asli A) untuk **3 irisan utama**: **`all` (`Semua`)**, **`>= 200 m`**, dan **`>= 1 km`**.
- Seluruh batas vonis (`X km/jam` dan `Y kali`) dibekukan ke berkas `outputs/rule_freeze.json` (**Rule Freeze**) sebelum menyentuh Kelompok B.

### 3.2 Sumbu 2 — *Perturbation Sweep* (6 Tingkat Kesulitan, Mekanis 1 : 1)
Pada direktori salinan kerja terpisah (`data/working/`), untuk **100%** pasangan dalam-hari dengan `dt > 0` (`366` pasang di A, `367` pasang di B — seimbang `1 : 1` Asli vs Anomali, tanpa mengubah koordinat GPS), `ExifTool` memotong `DateTimeOriginal` berkas kedua (`foto_j`) memakai `max(1, floor(dt_asli * rasio))`:

| Tingkat Gangguan | Sisa Jeda Waktu | Efek Kecepatan | Analogi Tes Mata |
| :--- | :---: | :---: | :--- |
| **L1 — Sangat Halus** | **`75%`** | `1,33×` lebih cepat | Huruf paling kecil |
| **L2 — Halus** | **`60%`** | `1,67×` lebih cepat | Huruf kecil |
| **L3 — Ringan** | **`50%`** | `2,0×` lebih cepat | Huruf kecil–sedang |
| **L4 — Sedang** | **`40%`** | `2,5×` lebih cepat | Huruf sedang |
| **L5 — Kuat** | **`25%`** | `4,0×` lebih cepat | Huruf besar |
| **L6 — Ekstrem** | **`10%`** | `10,0×` lebih cepat | Huruf paling besar (*sanity check*) |

*Catatan transparansi:* Pasangan dengan `dt_asli = 1 detik` (15 pasang di Hari 1, 8 pasang di Hari 2 — seluruhnya berada di pita `< 200 m`, 0 pada `>= 200 m`/`>= 1 km`) tidak dapat dipendekkan lebih lanjut pada resolusi 1 detik EXIF dan dicatat jumlahnya secara eksplisit di ringkasan eksperimen.

---

## 4. Evaluasi Multi-Kriteria & Syarat Gagal (*Falsification Condition*)

### 4.1 Dimensi 1 — Efektivitas Deteksi (pada Kelompok B Steril)
- **Kurva ROC & skor AUC** (gabungan dan per tingkat gangguan `L1`–`L6`, lintas pita jarak).
- ***Detection Rate* (TPR) & *False Alarm* (FPR) pada batas beku Hari 1:** Mengukur generalisasi batas vonis beku lintas koridor (termasuk mencatat secara eksplisit jika terjadi *FPR drift* `fpr_osrm > 5%` akibat perbedaan koridor Highlands vs Pesisir).
- ***Matched Low-FPR* TPR (`TPR @ FPR <= 5%` langsung dari kurva ROC Hari 2):** Metrik *threshold-free* pendamping untuk membandingkan ketajaman kedua wasit pada titik salah tuduh 5% yang sama persis, sehingga *FPR drift* tidak pernah menghasilkan keunggulan TPR semu.
- **Syarat Gagal (*Falsification Condition*):** Jika pada **Kelompok B (*Held-Out Test Set*)** skor AUC rasio durasi OSRM `<=` AUC kecepatan garis lurus Haversine, atau OSRM tidak menunjukkan peningkatan *Detection Rate* pada *False Alarm* rendah yang setara (`matched FPR <= 5%`) dibandingkan Haversine (termasuk rincian pada level halus–sedang `L1`–`L4`), maka klaim keunggulan efektivitas deteksi dinyatakan **tidak terbukti**.

### 4.2 Dimensi 2 — Biaya Praktis & *Trade-Off*
- **Latensi per pasang (`ms`):** median, p95, dan total (OSRM Docker lokal vs Haversine lokal).
- **Cakupan & kegagalan rute (*Coverage / Failure Rate*, `%`).**
- **Jejak sumber daya (*Resource Footprint*):** ukuran berkas peta `.osrm*` (`595 MB`) + `.osm.pbf` (`316 MB`), RAM container Docker (`~383,5 MiB`), dan ketergantungan layanan vs Haversine (`0 MB`, 100% *offline*).
