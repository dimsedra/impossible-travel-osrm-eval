---
title: "Kerangka Klaim Falsifiable dan Metrik Evaluasi (Fokus Impossible Travel OSRM vs Haversine)"
type: evaluation
status: active
last_updated: 2026-12-11
aligned_with: thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
---

# Kerangka Klaim Falsifiable dan Metrik Evaluasi

Dokumen ini merumuskan klaim inti, skema pemisahan data, desain eksperimen dua sumbu (*threshold sweep* × *perturbation sweep*), metrik objektif, serta syarat gagal (*falsification condition*) untuk pembuktian ilmiah skripsi ExifSense sesuai [ADR-004](../decisions/adr_004_focus_impossible_travel_osrm_duration.md) dan catatan dosen pembimbing (Pak Juri Pebrianto, 10 Desember 2026).

Prinsip evaluasi mengikuti pendekatan **multi-kriteria**: membandingkan pendekatan usulan (durasi rute jalan OSRM) melawan *baseline* (jarak garis lurus Haversine) secara adil dari dua sisi yang saling melengkapi — **efektivitas deteksi** (*kualitas / "enak tidak"*) dan **biaya praktis / *trade-off*** (*efisiensi / "murah mahal"*).

---

## 1. Ruang Lingkup, Prasyarat, dan Tata Kelola Data Uji

- **Domain Perjalanan Darat (*Road/Terrestrial Travel*):** Evaluasi dibatasi secara eksplisit pada skenario perjalanan darat menggunakan profil kendaraan jalan raya OSRM (*driving*). Moda transportasi udara (pesawat/helikopter) dan laut (kapal/feri) berada di luar ruang lingkup penelitian.
- **Prasyarat Audit Dataset DSTL (Belum Diasumsikan di Muka):** Arsip induk DSTL Scotland 2019 (`/home/eds/Pictures/archive`, 100% *read-only*) **wajib diaudit terlebih dahulu dengan `exiftool`** dan diukur **rasio rute OSRM dibanding garis lurus Haversine**-nya sebelum mengklaim keselarasan dataset dengan skenario perjalanan darat.
- **Prasyarat Masukan (Pilar 1):** Setiap pasangan foto wajib lolos gerbang kelengkapan bukti Pilar 1 (`DateTimeOriginal`/`CreateDate`/`DateTime` valid tanpa cadangan `fileDate`, serta `GPSLatitude`/`GPSLongitude` valid) sebelum masuk ke tahap penilaian perpindahan.
- **Posisi NLG & User Testing:** *Template-based NLG* tetap dipertahankan sebagai lapisan penyampai hasil wasit (*pengeras suara*), sedangkan pengujian pengguna (*user testing* / NASA-TLX) berstatus **opsional** — hanya dijalankan setelah pembuktian wasit selesai dan jika waktu memungkinkan.

---

## 2. Pemisahan Data Anti-Bocor (*Lembar Belajar vs Lembar Ujian*)

Untuk mencegah kebocoran data (*data leakage* — "belajar dan ujian dari lembar yang sama"), foto asli DSTL dipisah terlebih dahulu **berdasarkan rute/sesi/hari perjalanan** (bukan diacak per pasangan foto dari perjalanan yang sama), lalu masing-masing dibuatkan salinan kerja anomali via `ExifTool` secara terpisah:

| Bagian Data | Isi Pasangan Uji | Tujuan | Aturan Ketat |
| :--- | :--- | :--- | :--- |
| **Lembar Belajar (*Calibration / Dev Set*)** | Pasangan **Asli** dari Kelompok A + pasangan **Anomali** hasil edit `ExifTool` dari salinan Kelompok A | Eksplorasi data, penetapan penanganan *edge case*, penyusunan level gangguan, dan **kalibrasi batas vonis** (`X km/jam` & `Y kali`, misal pada target FPR `<= 5%`) | Setelah batas vonis dan aturan final ditetapkan, lakukan **Rule Freeze** (dibekukan) |
| **Lembar Ujian (*Held-Out Test Set*)** | Pasangan **Asli** dari Kelompok B + pasangan **Anomali** hasil edit `ExifTool` dari salinan Kelompok B (memakai resep/level gangguan yang sama) | Menghasilkan **angka evaluasi final Bab IV** (kurva ROC, AUC, dan *Detection Rate* pada batas yang sudah dibekukan) | **Steril / tidak diintip** selama tahap eksplorasi dan kalibrasi |

*(Rincian persentase dan daftar rute/sesi Kelompok A vs Kelompok B akan dikunci segera setelah audit `exiftool` terhadap `/home/eds/Pictures/archive` selesai.)*

---

## 3. Subjek Perbandingan

| Peran | Metode | Rumus Skor | Satuan |
| :--- | :--- | :--- | :--- |
| **Baseline (Wasit Lama)** | Kecepatan Garis Lurus Haversine | `d_Haversine / Delta_t_EXIF` | `km/jam` |
| **Usulan (Wasit Baru)** | Rasio Durasi Rute Jalan OSRM | `t_OSRM / Delta_t_EXIF` | Tanpa satuan (*multiplier*) |
| **Pembanding Tengah (Opsional)** | Kecepatan Jarak Rute Jalan OSRM | `d_OSRM / Delta_t_EXIF` | `km/jam` |

Interpretasi skor rasio durasi OSRM:
- Nilai `<= 1,0x`: selisih waktu EXIF sama dengan atau lebih lama dari durasi rute jalan OSRM (perpindahan wajar).
- Nilai `> 1,0x`: selisih waktu EXIF lebih singkat daripada durasi tempuh jalan raya OSRM (indikasi semakin tidak wajar seiring membesarnya rasio).

---

## 4. Dimensi 1 — Efektivitas Deteksi (Kualitas / "Enak Tidak")

**Klaim Inti:** Untuk forensik metadata foto perjalanan darat, deteksi *impossible travel* berbasis **rasio durasi rute jalan OSRM** membedakan pasangan perjalanan asli vs manipulasi EXIF/GPS secara lebih akurat dibandingkan *baseline* **kecepatan garis lurus Haversine**, terutama pada tingkat gangguan halus hingga menengah.

Eksperimen dilakukan pada **dua sumbu (*2 sweeps*)**:
1. **Sumbu 1 — *Threshold Sweep* (Ambang Batas Wasit):**
   - **Kurva ROC:** Menyapu rentang nilai threshold dari ketat hingga longgar untuk memetakan *Detection Rate* (TPR) terhadap *False Alarm Rate* (FPR) tanpa bergantung pada satu angka tebakan (*magic number*) atau rata-rata data normal.
   - **Skor AUC (*Area Under the ROC Curve*):** Ringkasan objektif kemampuan pemisahan kelas (rentang `0,0`–`1,0`) antara OSRM dan Haversine pada pasangan uji yang sama di Lembar Ujian.
   - ***Detection Rate* pada *False Alarm* Rendah:** Menguji performa batas vonis (`X km/jam` dan `Y kali`) yang sudah dikalibrasi di Lembar Belajar (misalnya target FPR `<= 5%`) ketika diterapkan langsung pada Lembar Ujian.
2. **Sumbu 2 — *Perturbation Sweep* (Besaran Gangguan / Tingkat Kesulitan):**
   - Pasangan anomali buatan `ExifTool` tidak hanya dibuat ekstrem, melainkan dibagi ke beberapa tingkat besaran gangguan (misalnya **ringan/halus**, **sedang**, dan **ekstrem** — seperti huruf kecil hingga besar pada tes mata).
   - Evaluasi ROC/AUC dan *Detection Rate* dilaporkan **per tingkat gangguan** serta secara gabungan, agar terlihat jelas di mana Haversine mulai gagal sementara OSRM masih mampu menangkap anomali.

**Syarat Gagal (*Falsification Condition*):**
Jika pada **Lembar Ujian (*Test Set*)** skor AUC rasio durasi OSRM `<=` AUC kecepatan garis lurus Haversine, atau OSRM tidak menunjukkan peningkatan *Detection Rate* pada tingkat *False Alarm* rendah dibandingkan Haversine (khususnya pada level gangguan halus–menengah), maka klaim keunggulan efektivitas deteksi dinyatakan **tidak terbukti**.

---

## 5. Dimensi 2 — Biaya Praktis dan *Trade-Off* (Efisiensi / "Murah Mahal")

**Klaim Pendamping:** Peningkatan efektivitas deteksi oleh OSRM memiliki biaya komputasi, cakupan rute, dan kebutuhan sumber daya yang terukur dibandingkan Haversine yang ringan dan berjalan lokal. Dimensi ini dilaporkan secara objektif sebagai *trade-off* nyata (bukan syarat menggugurkan klaim akurasi).

Metrik yang diukur:
- **Latensi per Pasangan Foto (`ms`):** Waktu eksekusi perhitungan skor per pasangan foto menggunakan timer presisi di skrip eksperimen, dilaporkan dalam **median**, **p95**, dan **total durasi** untuk seluruh pasangan uji (OSRM lokal Docker vs Haversine lokal).
- **Tingkat Cakupan dan Kegagalan Rute (*Coverage / Routing Failure Rate*, `%`):** Persentase pasangan foto valid Pilar 1 yang berhasil memperoleh skor vs gagal mendapat rute (`NoRoute` / di luar jaringan jalan / di luar cakupan peta).
- **Kebutuhan Sumber Daya (*Resource Footprint*):** Catatan fakta objektif lingkungan uji:
  - **Haversine:** `0 MB` berkas peta, `0` layanan eksternal, `100%` *offline*.
  - **OSRM:** ukuran berkas peta (`.osrm`) di disk, pemakaian RAM container Docker OSRM lokal, serta ketergantungan jaringan bila memakai server publik.

---

## 6. Prasyarat Integritas Sistem Pendukung (*Sanity Check*)

Sebagai fondasi artefak sistem ExifSense (bukan fokus pembuktian kebaruan utama):
- **Integritas *Read-Only*:** Hash SHA-256 berkas foto uji sebelum dan sesudah proses analisis harus 100% identik (0 bit berubah), dan arsip induk `/home/eds/Pictures/archive` tidak pernah dimodifikasi.
- **Kepatuhan Gerbang Pilar 1:** Pasangan foto dengan `DateTimeOriginal`/waktu valid kosong atau GPS kosong wajib ditolak/dilewati sebelum evaluasi perpindahan, tanpa jatuh ke `fileDate`.
- **Degradasi Bersih saat Gagal Rute / Luring:** Jika OSRM gagal mengembalikan rute atau koneksi terputus, sistem wajib melaporkan kegagalan rute secara eksplisit tanpa mengarang durasi atau jarak jalan.

---

## 7. Matriks Ringkas Evaluasi

| Dimensi | Metrik Objektif | Metode Dibandingkan | Tujuan / Interpretasi |
| :--- | :--- | :--- | :--- |
| **Efektivitas Deteksi** (*Enak Tidak*) | Kurva ROC, AUC, *Detection Rate* @ batas kalibrasi FPR rendah (`<= 5%`), dipecah per **level gangguan** (ringan/sedang/ekstrem) pada **Test Set terpisah** | OSRM Duration Ratio vs Haversine Speed (+ opsional OSRM Distance Speed) | Membuktikan keunggulan daya pisah OSRM tanpa *magic number* dan tanpa *data leakage*; gugur jika AUC OSRM `<=` Haversine di Test Set |
| **Biaya Praktis** (*Murah Mahal*) | Latensi (`ms`: median, p95, total), *Coverage / Failure Rate* (`%`), *Resource Footprint* (disk, RAM, *offline/online*) | OSRM (Docker lokal) vs Haversine (rumus lokal) | Mengukur *trade-off* waktu, cakupan rute, dan infrastruktur di balik peningkatan akurasi |
| **Integritas Dasar** (*Prasyarat*) | Kecocokan SHA-256 (`100%`), filter Pilar 1 (`100%`), *fallback* gagal rute bersih (`0` rute karangan) | Artefak ExifSense (CLI & Web) | Memastikan eksperimen berjalan di atas bukti forensik yang utuh dan deterministik |
