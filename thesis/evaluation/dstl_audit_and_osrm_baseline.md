---
title: "Laporan Audit Dataset DSTL Scotland 2019 (ExifTool) dan Pengukuran Awal Rasio Rute OSRM vs Haversine"
type: evaluation
status: completed
date: 2026-12-14
aligned_with:
  - thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
  - thesis/evaluation/falsifiable_claims_and_metrics.md
---

# Laporan Audit Dataset DSTL Scotland 2019 & Pengukuran Awal OSRM vs Haversine

Dokumen ini mencatat hasil **Langkah 1** (audit `exiftool` *read-only*) dan **Langkah 2** (pengukuran rasio rute jalan OSRM vs garis lurus Haversine pada pasangan asli) terhadap dataset induk DSTL Scotland 2019 di `/home/eds/Pictures/archive` sesuai arahan dosen pembimbing (Pak Juri Pebrianto, 10 Desember 2026).

> **Ringkasan 1 Menit:**
> 1. **Dataset bersih & 100% lolos Pilar 1:** 736 foto JPEG dari 1 perangkat (`LGE Nexus 5X`), seluruhnya memiliki `DateTimeOriginal` valid dan GPS valid di wilayah darat Skotlandia (0 foto luar negeri/non-darat).
> 2. **Struktur perjalanan sangat seimbang (50/50):** 2 hari perjalanan darat berturut-turut — **Hari 1 (`2019-03-19`, 368 foto)** koridor Barat/Highlands (Glasgow → Inverness) dan **Hari 2 (`2019-03-20`, 368 foto)** koridor Timur/Pesisir (Inverness → Aberdeen → Edinburgh).
> 3. **Jalan darat DSTL terbukti memutar (*detour*):** Pada OSRM lokal Docker Skotlandia (*coverage* **100%** dari 735 pasangan, median latensi **0,41 ms**), pasangan berurutan `>= 1 km` (`n = 147`) memiliki median *detour* `1,08x` (p90 `1,32x`, max `2,24x`), pasangan `>= 5 km` (`n = 33`) memiliki median `1,14x` (max `1,53x`), dan pasangan lintas-stop (tiap 10 foto) mencapai median `1,13x–1,23x` (max `2,63x`).
> 4. **Dua temuan *edge case* nyata yang langsung membuktikan perlunya kalibrasi empiris:** (a) kecepatan default `car.lua` OSRM sedikit lebih konservatif dari pengemudi asli (`t_OSRM / Delta_t` p95 = `1,41x` pada `>= 1 km`), sehingga batas vonis tidak boleh dipatok buta di `1,0x`; (b) ada 4 lonjakan kecepatan ekstrem bawaan pada data asli (`> 140 km/jam` atau `Delta_t = 0s`) serta *detour* semu pada pasangan jarak super mikro (`< 200 m`).

---

## 1. Lingkungan & Prinsip Integritas (*Read-Only*)

- **Arsip Induk:** `/home/eds/Pictures/archive` (8 subdirektori: `000-099` s.d. `700-735`). Diperlakukan **100% *read-only*** (tidak ada berkas yang diubah atau dipindahkan).
- **Alat Audit EXIF:** `exiftool` v12.76 (`-r -j -n`).
- **Mesin Rute Lokal (OSRM Docker):**
  - Image: `ghcr.io/project-osrm/osrm-backend:latest`
  - Peta mentah: `scotland-latest.osm.pbf` dari Geofabrik (`316 MB`, timestamp OSM `2026-12-13T21:20:59Z`)
  - Profil & algoritma: `car.lua` (*driving*), *Multi-Level Dijkstra* (`MLD`)
  - Endpoint lokal: `http://127.0.0.1:5000` (container `exifsense-osrm-scotland`)

---

## 2. Hasil Langkah 1 — Audit `exiftool` *Read-Only*

### 2.1 Inventaris & Kelolosan Gerbang Pilar 1

| Parameter Audit | Hasil Pengukuran | Catatan |
| :--- | :--- | :--- |
| Total berkas pada arsip | **736 berkas** | 100% JPEG (`.jpg`), 0 berkas non-citra |
| Lolos Pilar 1 (waktu EXIF + GPS valid) | **736 / 736 (100,00%)** | 0 waktu kosong, 0 GPS kosong, 0 koordinat `(0, 0)` |
| Tag waktu yang tersedia | `DateTimeOriginal` (**736/736**) | Tidak perlu *fallback* ke `CreateDate`/`ModifyDate` |
| Tag zona waktu (`OffsetTime*`) | Kosong (`0/736`) | Selaras dengan `GPSTimeStamp` (GMT/UTC+0, Maret di Skotlandia) |
| Perangkat (*Make \| Model*) | **1 perangkat:** `LGE \| Nexus 5X` (**736/736**) | Homogen lintas seluruh arsip |
| Rentang geografis (*bounding box*) | Lat `55,84994°` – `57,49062°`<br>Lon `-5,22034°` – `-2,08804°` | 100% di wilayah darat Skotlandia (`0` *outlier* di luar Skotlandia) |
| Rentang elevasi (`GPSAltitude`) | `-33,0 m` s.d. `687,0 m` (`n = 684`) | Konsisten dengan topografi pesisir hingga dataran tinggi Skotlandia |

### 2.2 Struktur Kronologis, Hari, dan Sesi Perjalanan

- **Rentang waktu keseluruhan:** `2019-03-19 10:35:48` s.d. `2019-03-20 17:06:04` (2 hari kalender).
- **Temuan pengurutan nama berkas:** Berkas `000.jpg` s.d. `730.jpg` berurutan secara kronologis, namun **5 berkas terakhir (`731.jpg`–`735.jpg`)** berada di luar urutan nama berkas dan menyelip di 5 titik terpisah (`301→731→302`, `327→732→328`, `411→733→412`, `500→734→501`, `556→735→557`). Oleh karena itu, pengurutan dan pembentukan pasangan berurutan (`foto[i] → foto[i+1]`) wajib selalu berdasarkan `DateTimeOriginal`, bukan nama berkas.

| Hari Perjalanan | Rentang Jam | Jumlah Foto | Jarak Berurutan (Haversine) | Koridor Rute Nyata |
| :--- | :---: | :---: | :---: | :--- |
| **Hari 1 (`2019-03-19`)** | `10:35 – 22:04` | **368** | `311,0 km` | Barat / Highlands (Glasgow Airport → Loch Lomond → Highlands → Inverness) |
| **Hari 2 (`2019-03-20`)** | `05:58 – 17:06` | **368** | `356,5 km` | Timur / Pesisir (Inverness → Aberdeen → pesisir timur → Edinburgh Airport) |
| **Total** | 2 hari | **736** | `667,5 km` | 100% perjalanan darat (*road-trip*) |

Jika dipecah berdasarkan jeda waktu `>= 15 menit`, arsip terbagi menjadi **11 sesi** (dengan jeda menginap terpanjang `474,8 menit` / ~7,9 jam antara `365.jpg` dan `366.jpg` di Inverness pada koordinat yang sama, jarak `0,01 km`).

### 2.3 Distribusi Pasangan Berurutan (`n = 735`)

- **Distribusi selisih waktu (`Delta_t_EXIF`):**
  - `0 detik`: 1 pasang
  - `1–10 detik`: 236 pasang (`32,1%`)
  - `11–60 detik`: 221 pasang (`30,1%`)
  - `1–5 menit`: 212 pasang (`28,8%`)
  - `5–15 menit`: 55 pasang (`7,5%`)
  - `15–60 menit`: 8 pasang (`1,1%`)
  - `> 60 menit`: 2 pasang (`0,3%`)
- **Distribusi jarak garis lurus (`d_Haversine`):**
  - `< 50 m`: 257 pasang (`35,0%`)
  - `50–200 m`: 203 pasang (`27,6%`)
  - `200 m – 1 km`: 127 pasang (`17,3%`)
  - `1–5 km`: 115 pasang (`15,6%`)
  - `5–20 km`: 32 pasang (`4,4%`)
  - `> 20 km`: 1 pasang (`0,1%`)

### 2.4 Anomali Bawaan pada Data Asli

Ditemukan **4 pasangan berurutan** pada data asli (belum dimanipulasi) yang memiliki lonjakan kecepatan ekstrem (`> 140 km/jam` pada `d > 0,5 km`) atau selisih waktu `Delta_t = 0 detik`:

| Pasangan Foto | Hari | Ruas Jalan (OSM) | `d_Haversine` | `Delta_t` | `v_Haversine` | `t_OSRM / Delta_t` | Fakta Metadata EXIF |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `082.jpg → 083.jpg` | Hari 1 | A818 | `1,47 km` | `0 dtk` | `∞` | `∞` | `DateTimeOriginal` identik (`13:23:08`), sedangkan `GPSTimeStamp` berselisih `75 dtk` (`13:21:37` vs `13:22:52`) |
| `328.jpg → 329.jpg` | Hari 1 | B852 | `3,23 km` | `6 dtk` | `1.936,2 km/jam` | `25,80x` | `DateTimeOriginal` berselisih `6 dtk` (`18:43:36` vs `18:43:42`), `GPSTimeStamp` berselisih `3 dtk` (`18:43:32` vs `18:43:35`) |
| `169.jpg → 170.jpg` | Hari 1 | B8074 | `0,57 km` | `9 dtk` | `226,1 km/jam` | `3,02x` | Pada `169.jpg`, `GPSTimeStamp` (`15:13:20`) lebih awal `69 dtk` dari `DateTimeOriginal` (`15:14:29`) |
| `666.jpg → 667.jpg` | Hari 2 | A92 | `0,78 km` | `19 dtk` | `147,5 km/jam` | `1,92x` | `DateTimeOriginal` berselisih `19 dtk`, `GPSTimeStamp` berselisih `20 dtk` (`14:42:34` vs `14:42:54`) |

Secara umum, selisih `DateTimeOriginal - GPSTimeStamp` pada seluruh 736 foto memiliki median **`7 detik`**, p95 **`22 detik`**, dan terdapat **19 foto** dengan selisih `> 60 detik` (maksimal `633 detik` / `10,6 menit` pada `000.jpg`). Temuan ini menjadi fakta empiris mengenai *noise* alami metadata kamera ponsel pada data asli.

---

## 3. Hasil Langkah 2 — Rasio Rute OSRM vs Garis Lurus Haversine

### 3.1 Cakupan, Latensi, dan Jejak Sumber Daya (Bukti Awal Dimensi 2)

| Metrik Biaya Praktis | OSRM Lokal (Docker Skotlandia) | Haversine (Lokal) |
| :--- | :---: | :---: |
| **Cakupan Rute (*Coverage*)** | **735 / 735 (100,00%)**, 0 gagal rute | **735 / 735 (100,00%)** |
| **Latensi Median per Pasang** | `0,41 ms` | `0,0032 ms` |
| **Latensi p95 per Pasang** | `0,60 ms` | `0,0046 ms` |
| **Total Waktu (735 pasang)** | `319 ms` (`0,32 detik`) | `2,47 ms` |
| **Ukuran Disk Peta** | `595 MB` (`.osrm*`) + `316 MB` (`.osm.pbf`) | `0 MB` |
| **Pemakaian RAM Container** | `383,5 MiB` (`2,42%` dari 15,45 GiB) | `0 MB` |

### 3.2 Faktor Jalan Memutar (*Detour*) & Rasio Durasi pada Pasangan Asli

| Irisan Pasangan Asli (`Delta_t > 0`) | `n` | Detour (`d_OSRM / d_Hav`)<br>Median / Mean / p90 / Max | Rasio Durasi (`t_OSRM / Delta_t`)<br>Median / p90 / p95 / `>1,5x` | Kecepatan Haversine (`km/jam`)<br>Median / p90 / p95 |
| :--- | :---: | :---: | :---: | :---: |
| **Semua pasangan** | 734 | `1,03x` / `4,64x` / `2,16x` / `1.295,97x`* | `0,70x` / `1,53x` / `2,07x` / `10,2%` | `22,6` / `71,2` / `88,2` |
| **`d_Haversine >= 200 m`** | 274 | `1,06x` / `1,21x` / `1,44x` / `6,74x` | `0,93x` / `1,34x` / `1,68x` / `6,6%` | `46,3` / `81,6` / `100,8` |
| **`d_Haversine >= 1,0 km`** | 147 | **`1,08x` / `1,15x` / `1,32x` / `2,24x`** | **`0,96x` / `1,21x` / `1,41x` / `3,4%`** | **`51,5` / `81,6` / `88,3`** |
| **`d_Haversine >= 5,0 km`** | 33 | **`1,14x` / `1,16x` / `1,32x` / `1,53x`** | **`1,10x` / `1,26x` / `1,45x` / `3,0%`** | **`64,5` / `80,4` / `86,7`** |

*\*Catatan pada "Semua pasangan": nilai maksimum `1.295,97x` berasal dari pasangan jarak super mikro (`< 50 m`) di jalan satu arah/bundaran tempat OSRM harus memutar blok untuk mencapai titik kedua yang hanya berjarak beberapa meter.*

**Contoh pasangan asli dengan *detour* jalan darat tinggi (`d_Haversine >= 1 km`):**
- `728.jpg → 729.jpg` (Hari 2): garis lurus `2,01 km` vs jalan raya `4,50 km` (**detour `2,24x`**), `Delta_t = 168 dtk` vs `t_OSRM = 180 dtk` (`ratio = 1,07x`).
- `597.jpg → 598.jpg` (Hari 2): garis lurus `1,85 km` vs jalan raya `3,70 km` (**detour `2,00x`**).
- `131.jpg → 132.jpg` (Hari 1): garis lurus `2,14 km` vs jalan raya `4,14 km` (**detour `1,93x`**).
- `129.jpg → 130.jpg` (Hari 1): garis lurus `10,36 km` vs jalan raya `15,80 km` (**detour `1,53x`**), `Delta_t = 640 dtk` vs `t_OSRM = 737 dtk` (`ratio = 1,15x`).
- `519.jpg → 520.jpg` (Hari 2): garis lurus `13,97 km` vs jalan raya `20,68 km` (**detour `1,48x`**), `Delta_t = 886 dtk` vs `t_OSRM = 1.283 dtk` (`ratio = 1,45x`).

**Pengukuran tambahan lintas-stop (pasangan non-berurutan tiap 10 foto di hari yang sama):**
- **Hari 1 (`n = 29`):** detour median **`1,13x`**, mean `1,21x`, p90 `1,68x`, max **`2,00x`**; `t_ratio` median `0,71x`, p90 `1,08x`, max `1,13x`.
- **Hari 2 (`n = 26`):** detour median **`1,23x`**, mean `1,32x`, p90 `1,63x`, max **`2,63x`**; `t_ratio` median `0,83x`, p90 `1,11x`, max `1,32x`.

### 3.3 Perbandingan Profil Hari 1 vs Hari 2 (`d_Haversine >= 1,0 km`)

| Metrik (`d_Haversine >= 1,0 km`) | Hari 1 (`2019-03-19`, Barat/Highlands) | Hari 2 (`2019-03-20`, Timur/Pesisir) |
| :--- | :---: | :---: |
| Jumlah pasangan `>= 1,0 km` | **79** | **68** |
| Detour median / mean / p90 / max | `1,07x` / `1,13x` / `1,30x` / `1,93x` | `1,11x` / `1,18x` / `1,34x` / `2,24x` |
| Proporsi detour `>= 1,2x` | `15,2%` (`12/79`) | `30,9%` (`21/68`) |
| `t_OSRM / Delta_t` median / p90 / p95 | `0,91x` / `1,19x` / `1,21x` | `1,05x` / `1,40x` / `1,57x` |
| `v_Haversine` median / p90 / p95 | `51,5` / `83,7` / `88,4 km/jam` | `51,2` / `81,6` / `88,3 km/jam` |

---

## 4. Batasan Riil OSRM yang Terbukti Secara Empiris

Dari pengujian langsung pada dataset DSTL dan pembandingan OSRM lokal Docker melawan OSRM publik (`router.project-osrm.org`), tercatat **6 batasan nyata** pendekatan OSRM yang wajib diperhitungkan dalam desain wasit dan dibahas secara objektif di Bab III–V:

1. **Sensitivitas tinggi pada jarak super mikro akibat *road snapping* profil mobil (`< 200 m`):**
   - Terdapat **41 pasangan asli `< 200 m`** yang mengalami *detour* semu `> 5x` karena OSRM profil `driving` menarik koordinat pejalan kaki/parkir ke ruas jalan mobil satu arah atau jalur terpisah, lalu memaksa putar blok.
   - Contoh nyata: `545.jpg → 546.jpg` (`d_Hav = 0,4 m`, `Delta_t = 4 dtk` → `d_OSRM = 455 m`, `t_ratio = 13,1x`), `409.jpg → 410.jpg` (`d_Hav = 10,8 m`, `Delta_t = 10 dtk` → `d_OSRM = 1.135 m`, `t_ratio = 11,9x`), dan `560.jpg → 561.jpg` (`d_Hav = 19,2 m`, `Delta_t = 29 dtk` → `d_OSRM = 2.305 m`, `t_ratio = 11,6x`).
   - Implikasi: Menjadi bukti empiris penting untuk Bab IV mengenai keterbatasan profil `driving` pada perpindahan jarak mikro (dan dasar rekomendasi *minimum displacement guard* `< 200 m` pada implementasi praktis).
2. **Sensitivitas terhadap kesenjangan versi peta OSM vs waktu pengambilan foto:**
   - Pada pasangan `560.jpg → 561.jpg` (diambil tahun **2019** di Correction Wynd, area pejalan kaki pusat kota Aberdeen), **OSRM publik** (snapshot OSM lebih lama) menarik kedua titik ke ruas *Back Wynd* (`~79 m`) sehingga menghasilkan rute **`5,5 m` (`0,8 dtk`)**, sedangkan **OSRM lokal Docker** (peta OSM Skotlandia **Des 2026**) menarik `560.jpg` ke *Union Street / Market Street* (`~100 m` ke timur) dan `561.jpg` ke jalan sisi barat sehingga menghasilkan rute **`2.305 m` (`335,9 dtk`)**.
   - Implikasi: Perubahan tata lalu lintas/zona pedestrian antara waktu foto dan waktu peta dapat menggeser hasil rute (terutama di jarak mikro).
3. **Model kecepatan `car.lua` bersifat statis dan cenderung lebih konservatif dari pengemudi asli:**
   - Pada pasangan asli `>= 1 km`, `45,6%` memiliki `t_OSRM / Delta_t > 1,0x` (dengan p95 = `1,41x`). OSRM tidak mengetahui kondisi lalu lintas aktual, cuaca, atau variasi kecepatan nyata di jalan raya.
   - Implikasi: Angka `1,0x` tidak boleh dipakai langsung sebagai ambang vonis tanpa kalibrasi empiris pada Lembar Belajar.
4. **Terikat ketat pada domain perjalanan darat dan ketersediaan jaringan jalan raya:**
   - Profil `driving` hanya valid untuk kendaraan jalan raya — tidak berlaku untuk pesawat, helikopter, kapal/feri, kereta api, maupun jalur *off-road* tanpa jaringan jalan (rawan `NoRoute` atau *snapping* terlalu jauh).
5. **Tidak kebal terhadap *noise* bawaan metadata ponsel (`Delta_t = 0` / lonjakan koordinat ekstrem):**
   - Pasangan asli seperti `082.jpg → 083.jpg` (`Delta_t = 0 dtk`, `1,47 km`) dan `328.jpg → 329.jpg` (`6 dtk`, `3,23 km`) tetap menghasilkan skor ekstrem pada OSRM maupun Haversine karena keterbatasan hulu data EXIF kamera ponsel.
6. **Biaya infrastruktur, latensi, dan ketergantungan layanan (*Trade-Off* Dimensi 2):**
   - Dibanding Haversine (`0 MB`, `0,0032 ms` median, 100% *offline*), OSRM lokal hanya untuk wilayah Skotlandia membutuhkan **`595 MB`** berkas `.osrm*` (+ `316 MB` `.osm.pbf`), **`383,5 MiB`** RAM container, dan latensi `~128×` lebih lama per pasang (`0,41 ms` median). Pada skenario Web publik tanpa server mandiri, OSRM bergantung pada koneksi internet, batas kueri (*rate-limit*), dan pengiriman koordinat GPS ke layanan pihak ketiga.

---

## 5. Implikasi Langsung untuk Desain Eksperimen (Langkah 3)

1. **Kelayakan domain perjalanan darat terverifikasi:** DSTL Scotland 2019 terbukti 100% perjalanan darat dengan *coverage* OSRM 100% dan faktor *detour* jalan raya nyata (`1,08x–1,23x` median, hingga `2,24x–2,63x` pada segmen berliku).
2. **Validasi perlunya kalibrasi batas vonis (bukan patokan kaku `1,0x`):** Estimasi kecepatan default `car.lua` OSRM sedikit lebih konservatif dibanding kecepatan pengemudi nyata di Skotlandia (`t_OSRM / Delta_t` p95 berada di `1,41x` untuk `>= 1 km`). Maka ambang vonis OSRM maupun Haversine wajib dikalibrasi secara empiris pada **Lembar Belajar** sebelum dibekukan (*Rule Freeze*).
3. **Evaluasi transparan lintas pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`) & penanganan `Delta_t = 0`:** Alih-alih membuang data jarak mikro sejak awal, evaluasi melaporkan performa per pita jarak apa adanya (sehingga dampak *road snapping* `< 200 m` terlihat jujur dan rekomendasi *minimum displacement guard* lahir secara alami sebagai temuan Bab IV), serta `Delta_t = 0 detik` ditangani seragam pada kedua metode.
4. **Siap masuk ke Langkah 3 (*Data Split Plan*):** Keseimbangan persis 368 vs 368 foto antara **Hari 1 (Barat/Highlands)** dan **Hari 2 (Timur/Pesisir)** menjadi kandidat alami untuk pemisahan **Kelompok A (Lembar Belajar)** vs **Kelompok B (Lembar Ujian)** *(menunggu finalisasi dan penguncian rencana split bersama Eds)*.
