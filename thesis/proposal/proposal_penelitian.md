---
title: "Proposal Penelitian: Evaluasi Empiris Deteksi Impossible Travel Berbasis Rasio Durasi Rute Jalan OSRM Dibandingkan Kecepatan Garis Lurus Haversine pada Forensik Metadata Citra Perjalanan Darat"
type: proposal
status: draft-v3
date: 2026-12-25
aligned_with:
  - thesis/decisions/adr_004_focus_impossible_travel_osrm_duration.md
  - thesis/evaluation/dstl_audit_and_osrm_baseline.md
  - thesis/evaluation/evaluation_protocol.md
---

# PROPOSAL PENELITIAN

**Evaluasi Empiris Deteksi *Impossible Travel* Berbasis Rasio Durasi Rute Jalan OSRM Dibandingkan Kecepatan Garis Lurus Haversine pada Forensik Metadata Citra Perjalanan Darat**

---

## BAB I PENDAHULUAN

### 1.1 Latar Belakang Masalah

Dalam verifikasi bukti digital dan analisis kronologi perpindahan antar-lokasi, pemeriksaan kewajaran waktu tempuh bersifat **satu arah (asimetris)**: perjalanan yang berlangsung lebih lambat daripada estimasi selalu tergolong wajar (misalnya karena kemacetan, berhenti istirahat, atau berkendara santai), sedangkan persoalan utamanya terletak pada arah sebaliknya—yakni bagaimana menilai secara objektif apakah sebuah perpindahan yang tercatat **lebih cepat daripada waktu tempuh seharusnya** masih masuk akal atau sudah mustahil secara fisik (*impossible travel*). Pada praktik industri keamanan siber saat ini—khususnya sistem autentikasi login—deteksi *impossible travel* umumnya hanya ditangani menggunakan **kecepatan garis lurus (*great-circle / Haversine*)** (`d_Haversine / Delta_t`) yang dibandingkan terhadap satu aturan kaku (*magic number*) sekelas kecepatan pesawat komersial, yakni sekitar `500 mph` atau `800 km/jam` (USPTO `US10333944`; WorkOS Engineering Blog). Untuk konteks perjalanan darat, batas sekelas kecepatan pesawat sedari awal sudah mustahil dicapai kendaraan jalan raya, sehingga menyisakan celah (*gap*) yang nyata di seluruh **zona abu-abu perjalanan darat**: belum tersedia tolok ukur yang sadar jaringan jalan dan terkalibrasi secara empiris untuk memisahkan perjalanan darat yang wajar dari anomali kecepatan yang halus hingga sedang.

Pada ranah investigasi forensik digital dan verifikasi dokumentasi lapangan, **metadata EXIF (*Exchangeable Image File Format*)** pada berkas foto primer menjadi salah satu petunjuk (*clue*) utama untuk melacak jejak perjalanan seseorang atau suatu perangkat. Setiap berkas foto tidak hanya menyimpan susunan piksel visual, melainkan juga merekam titik jangkar waktu (`DateTimeOriginal`), koordinat lokasi satelit (`GPSLatitude`, `GPSLongitude`), serta identitas perangkat. Ketika sekumpulan foto disusun berurutan, rangkaian titik jangkar tersebut membentuk kronologi perpindahan spasio-temporal yang **dapat dihitung dan diuji secara matematis**—baik jarak perpindahannya maupun selisih waktunya (Breitinger et al., 2025). Namun, sifat mendasar metadata EXIF adalah kemudahannya untuk diubah, ditulis ulang, maupun dipalsukan menggunakan perangkat lunak umum seperti `ExifTool` (*metadata mutability*). Ketika cap waktu `DateTimeOriginal` pada sebagian foto dimanipulasi, akan muncul ketidakkonsistenan fisik yang semestinya dapat dideteksi sebagai *impossible travel*.

Apabila pendekatan praktik industri (jarak garis lurus Haversine dengan batas kaku) diterapkan langsung pada forensik metadata foto perjalanan darat, terdapat tiga kelemahan mendasar:

1. **Mengabaikan topografi dan jaringan jalan raya:** Jarak garis lurus Haversine mengasumsikan perpindahan dapat menembus gunung, danau, lembah, maupun jalan berliku secara lurus, serta tidak membedakan kelas jalan (jalan tol antar-kota dibanding jalan sempit pedesaan). Akibatnya, manipulasi waktu berskala halus hingga sedang pada perjalanan darat sering tetap menghasilkan kecepatan garis lurus yang tampak wajar, padahal secara waktu tempuh jalan raya sebenarnya mustahil.
2. **Ketergantungan pada ambang tebakan (*magic number*):** Mematok batas tetap seperti `800 km/jam` terlalu longgar untuk perjalanan darat, sementara memakai angka rata-rata data normal secara naif akan memotong separuh distribusi perjalanan asli dan memicu *False Alarm* yang tinggi.
3. **Minimnya evaluasi empiris lintas ambang batas dan lintas tingkat kesulitan gangguan:** Sebagian besar pembahasan praktis hanya menguji anomali ekstrem (lompatan ratusan hingga ribuan km/jam) tanpa menguji daya pisah metode pada gangguan halus hingga sedang, serta belum mengukur *trade-off* biaya praktis (latensi, cakupan rute, dan kebutuhan infrastruktur) secara objektif.

Untuk menjawab celah tersebut, penelitian ini mengajukan dan mengevaluasi secara empiris pendekatan deteksi *impossible travel* berbasis **rasio durasi rute jalan raya** menggunakan *Open Source Routing Machine* (OSRM), yakni `t_OSRM / Delta_t_EXIF`, yang dibandingkan langsung melawan *baseline* **kecepatan garis lurus Haversine** (`d_Haversine / Delta_t_EXIF`) pada domain **perjalanan darat**. Evaluasi dirancang mengikuti protokol **dua sumbu (*2 sweeps*)**—menyapu seluruh rentang ambang batas (*threshold sweep* → kurva ROC & AUC) lintas **6 tingkat pemotongan jeda waktu** (`75%`, `60%`, `50%`, `40%`, `25%`, `10%` via `ExifTool`)—dengan **pemisahan data anti-bocor** (*Calibration Set* Hari 1 vs *Held-Out Test Set* Hari 2 pada dataset DSTL Scotland 2019), pelaporan transparan lintas pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`), serta dijalankan pada *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`) yang deterministik dan dapat diaudit.

---

### 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah penelitian ini ditetapkan sebagai berikut:

1. **Dimensi Efektivitas Deteksi:** Sejauh mana pendekatan **rasio durasi rute jalan OSRM (`t_OSRM / Delta_t_EXIF`)** mengungguli *baseline* **kecepatan garis lurus Haversine (`d_Haversine / Delta_t_EXIF`)** dalam membedakan pasangan perjalanan darat asli dan pasangan hasil manipulasi `DateTimeOriginal` pada *Held-Out Test Set*, ditinjau dari kurva ROC, skor AUC, *Detection Rate* (TPR) pada batas beku kalibrasi serta pada tingkat *False Alarm* rendah yang setara (`matched FPR <= 5%`), dan ketahanan terhadap pergeseran *False Alarm* (*FPR drift*) lintas 6 tingkat kesulitan gangguan (`75%–10%`) serta lintas pita jarak?
2. **Dimensi Biaya Praktis dan *Trade-Off*:** Bagaimana konsekuensi biaya komputasi dan batasan riil pendekatan OSRM dibandingkan Haversine, ditinjau dari latensi per pasang (`ms`: median, p95, total), tingkat cakupan rute (*coverage*), kebutuhan sumber daya (ukuran berkas peta `.osrm*` / `.osm.pbf` dan konsumsi RAM container Docker), serta perilaku profil jalan raya pada jarak mikro (`< 200 m`) dan perbedaan versi peta?

---

### 1.3 Tujuan Penelitian

Selaras dengan rumusan masalah, tujuan penelitian ini adalah:

1. Mengukur dan membandingkan secara empiris efektivitas deteksi *impossible travel* antara **rasio durasi rute jalan OSRM** dan **kecepatan garis lurus Haversine** melalui eksperimen dua sumbu (*threshold sweep* ROC/AUC × 6 tingkat pemotongan waktu `ExifTool`) dengan pemisahan data anti-bocor (*calibration/test split* per hari dan koridor perjalanan) serta pelaporan lintas pita jarak.
2. Mengukur secara objektif biaya praktis dan mengidentifikasi batasan riil pendekatan OSRM dibandingkan Haversine (latensi, *coverage*, jejak disk/RAM, efek *road snapping* jarak mikro, dan sensitivitas versi peta) sebagai dasar analisis *trade-off* yang seimbang.

---

### 1.4 Batasan Masalah

Agar pembuktian ilmiah tetap tajam, terukur, dan dapat diuji benar-salahnya (*falsifiable*), ruang lingkup penelitian dibatasi pada ketentuan berikut:

1. **Objek & Gerbang Kelengkapan Bukti:** Penelitian berfokus pada lapisan metadata EXIF berkas foto primer yang lolos gerbang kelengkapan bukti wajib (*evidence completeness gate*): memiliki `DateTimeOriginal` (atau `CreateDate`/`DateTime` valid tanpa *fallback* ke `fileDate` sistem operasi) serta koordinat `GPSLatitude`/`GPSLongitude` valid bukan `(0,0)`. Penelitian tidak mencakup forensik tingkat piksel (seperti *Error Level Analysis*, PRNU, atau deteksi *deepfake*).
2. **Domain Perjalanan Darat (*Road/Terrestrial Travel*):** Evaluasi dibatasi pada perpindahan kendaraan jalan raya menggunakan profil `car.lua` (*driving*) OSRM. Moda transportasi udara (pesawat/helikopter), laut (kapal/feri), kereta api, dan jalur *off-road* berada di luar cakupan pembuktian.
3. **Karakteristik Dataset & Prinsip Baca-Saja:** Data dasar menggunakan arsip DSTL Scotland 2019 (736 foto JPEG dari 1 perangkat `LGE Nexus 5X` lintas 2 hari perjalanan darat) yang diperlakukan **100% *read-only***. Seluruh manipulasi `ExifTool` dijalankan pada direktori salinan kerja (*working copy*) terpisah.
4. **Jenis Manipulasi Anti *Cherry-Picking*:** Pembentukan data anomali difokuskan pada pemotongan jeda waktu `DateTimeOriginal` secara mekanis dan seragam (`max(1, floor(dt_asli * rasio))`, rasio 1 : 1 pada seluruh pasangan dalam-hari `dt > 0`) dalam 6 tingkat kesulitan (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`). Manipulasi koordinat GPS ditangguhkan agar geometri jalan asli DSTL tidak dipilih-pilih secara subjektif.
5. **Lingkup Perangkat Lunak Pendukung:** Eksperimen dijalankan pada *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`) yang mengimplementasikan ekstraksi EXIF baca-saja, kalkulasi Haversine, integrasi OSRM lokal Docker, dan perhitungan ROC/AUC secara transparan dan dapat direproduksi. Evaluasi antarmuka web, pembangkitan narasi *template-based NLG*, serta pengujian pengguna (*user testing* / NASA-TLX) berada di luar ruang lingkup pembuktian penelitian ini.

---

### 1.5 Manfaat Penelitian

1. **Manfaat Teoretis:** Memberikan bukti empiris yang *reproducible* dan *falsifiable* mengenai perbandingan efektivitas serta batasan rasio durasi rute jalan OSRM melawan kecepatan garis lurus Haversine untuk deteksi *impossible travel* pada forensik metadata citra perjalanan darat lintas ambang batas, tingkat gangguan, dan pita jarak.
2. **Manfaat Praktis:** Menyediakan acuan metodologis bagi pengembang alat forensik digital dan pemeriksa bukti foto dalam memilih dan mengkalibrasi metode deteksi *impossible travel* (termasuk pemahaman *trade-off* infrastruktur OSRM serta temuan empiris batasan jarak mikro `< 200 m`).

---

## BAB II LANDASAN TEORI DAN TINJAUAN PUSTAKA

### 2.1 Deteksi *Impossible Travel* dan Celah pada Perjalanan Darat

Konsep *impossible travel* merujuk pada ketidakkonsistenan fisik ketika dua peristiwa yang tercatat pada lokasi geografis berbeda dipisahkan oleh selisih waktu yang terlalu singkat untuk ditempuh secara wajar. Sebagaimana ditekankan pada Bab I, persoalan deteksi ini bersifat **asimetris**: perpindahan yang lebih lambat daripada estimasi waktu tempuh selalu dapat dijelaskan oleh faktor normal seperti kemacetan atau jeda istirahat, sedangkan tantangan analitisnya adalah menentukan secara objektif kapan suatu perpindahan yang tercatat lebih cepat daripada waktu tempuh wajar sudah masuk kategori mustahil.

Dalam literatur dan praktik, kajian *impossible travel* terbagi ke dalam dua ranah yang berbeda secara mendasar:

1. **Praktik Industri Keamanan Siber (Konteks Komparatif):** Pada sistem autentikasi jaringan dan keamanan identitas, deteksi *impossible travel* banyak diterapkan untuk menandai pengambilalihan akun dengan membandingkan lokasi IP dua kejadian login berurutan menggunakan jarak garis lurus dan ambang kecepatan tetap sekelas pesawat komersial (~`500 mph` atau `800 km/jam`) (USPTO `US10333944`; `US20130022282A1`; WorkOS Engineering Blog). Pendekatan ini memadai untuk menyaring perpindahan antar-benua pada log autentikasi, tetapi menyisakan celah besar pada **zona abu-abu perjalanan darat** karena batas kecepatan udara sedari awal mustahil dicapai kendaraan darat dan mengabaikan struktur jaringan jalan.
2. **Ranah Forensik Digital *Peer-Reviewed*:** Pada rekonstruksi kronologi bukti digital, literatur ilmiah menyoroti perlunya verifikasi koherensi spasio-temporal yang objektif, terukur, dan transparan terhadap ketidakpastian data (Breitinger et al., 2025). *(Catatan: Tinjauan pustaka peer-reviewed tambahan mengenai deteksi impossible travel, manipulasi cap waktu EXIF, dan faktor kelokan jaringan jalan akan dilengkapi oleh penulis setelah verifikasi paper primer terkait.)*

---

### 2.2 Metadata EXIF sebagai Jejak Perjalanan, Mutabilitas, dan Gerbang Kelengkapan Bukti

Dalam forensik citra digital, jejak perpindahan darat tersebut terekam secara terstruktur di dalam blok metadata *Exchangeable Image File Format* (EXIF) pada bagian header berkas foto primer. Satu berkas foto menyediakan titik jangkar berupa waktu perekaman (`DateTimeOriginal`), koordinat geografis (`GPSLatitude`, `GPSLongitude`, `GPSTimeStamp`), serta identitas perangkat (`Make`, `Model`). Ketika sekumpulan foto disusun berurutan secara kronologis, rangkaian titik jangkar ini membentuk **lintasan spasio-temporal (*spatio-temporal trajectory*)** yang memungkinkan perhitungan matematis atas jarak perpindahan dan selisih waktu antar-foto.

Namun, dua prinsip forensik digital harus dipenuhi sebelum perhitungan perpindahan dilakukan:

- **Integritas Baca-Saja (*Read-Only*):** Ekstraksi metadata wajib dilakukan tanpa mengubah satu bit pun dari berkas asli, yang dibuktikan melalui perbandingan nilai *cryptographic hash* (SHA-256) sebelum dan sesudah proses analisis.
- **Mutabilitas Metadata & Gerbang Kelengkapan Bukti:** Metadata EXIF bersifat mudah diubah (*metadata mutability*) melalui alat umum seperti `ExifTool`, serta rentan terhadap jam kamera yang meleset atau keterlambatan penguncian sinyal GPS. Merujuk pada kerangka *TER-Model* dari Breitinger et al. (2025), perangkat analisis garis waktu wajib memisahkan fakta cap waktu terekstrak dari tafsir peristiwa dan melaporkan ketiadaan data secara netral. Oleh karena itu, penelitian ini menerapkan **gerbang kelengkapan bukti wajib (*evidence completeness gate*)**: sebuah foto hanya dapat masuk ke evaluasi perpindahan apabila memiliki cap waktu EXIF valid (`DateTimeOriginal`/`CreateDate`/`DateTime`, tanpa jatuh ke *fallback* `fileDate` sistem berkas yang berubah saat penyalinan) dan koordinat GPS valid bukan `(0,0)`.

---

### 2.3 Pemodelan Spasio-Temporal: Kecepatan Garis Lurus Haversine vs Rasio Durasi Rute Jalan OSRM

Setelah pasangan foto berurutan lolos gerbang kelengkapan bukti, kewajaran perpindahannya diuji melalui dua formulasi skor yang merepresentasikan metode *baseline* dan metode usulan.

#### 2.3.1 *Baseline* — Kecepatan Garis Lurus Haversine
Jarak garis lurus di permukaan bola bumi (*great-circle distance*) antara dua koordinat $(\phi_1, \lambda_1)$ dan $(\phi_2, \lambda_2)$ dengan radius rata-rata bumi $R = 6.371\text{ km}$ dihitung menggunakan formula Haversine:

$$
d_{\text{Haversine}} = 2 R \arcsin\left(\sqrt{\sin^2\left(\frac{\phi_2 - \phi_1}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\lambda_2 - \lambda_1}{2}\right)}\right)
$$

Dengan selisih waktu EXIF $\Delta t_{\text{EXIF}} = t_2 - t_1$ (dalam jam), metode *baseline* menghitung kecepatan garis lurus:

$$
v_{\text{Haversine}} = \frac{d_{\text{Haversine}}}{\Delta t_{\text{EXIF}}} \quad (\text{km/jam})
$$

Keunggulan utama Haversine adalah sifatnya yang sangat cepat, deterministik, 100% *offline*, dan tanpa kebutuhan berkas peta. Namun, jarak garis lurus selalu menjadi batas bawah (*lower bound*) terhadap jarak tempuh jalan raya karena mengabaikan kelokan jalan (*circuity / detour*) serta perbedaan kelas kecepatan jalan.

#### 2.3.2 Metode Usulan — Rasio Durasi Rute Jalan OSRM
*Open Source Routing Machine* (OSRM) menghitung rute tercepat di atas graf jaringan jalan OpenStreetMap menggunakan profil kendaraan tertentu (dalam penelitian ini `car.lua` dengan algoritma *Multi-Level Dijkstra* / MLD). Dari hasil rute tersebut diambil estimasi durasi tempuh jalan raya $t_{\text{OSRM}}$ (`routes[0].duration` dalam detik) yang telah memperhitungkan kelokan jalan, arah lalu lintas, persimpangan, serta kelas kecepatan tiap ruas jalan.

Metode usulan merumuskan skor **rasio durasi rute jalan** tanpa satuan (*multiplier*) dengan $\Delta t_{\text{EXIF}}$ dinyatakan dalam satuan detik yang sama dengan $t_{\text{OSRM}}$:

$$
r_{\text{OSRM}} = \frac{t_{\text{OSRM}}}{\Delta t_{\text{EXIF}}}
$$

- Nilai $r_{\text{OSRM}} \le 1{,}0\times$ menandakan selisih waktu EXIF sama dengan atau lebih lama daripada estimasi waktu tempuh jalan raya OSRM (perpindahan wajar).
- Nilai $r_{\text{OSRM}} > 1{,}0\times$ menandakan selisih waktu EXIF lebih singkat daripada estimasi waktu tempuh OSRM (indikasi semakin kuat seiring membesarnya rasio).

Karena model kecepatan profil statis `car.lua` dapat lebih konservatif dibanding kecepatan pengemudi nyata di jalan raya, angka `1,0x` tidak boleh dipatok kaku sebagai batas vonis; ambang batas optimal bagi kedua metode harus dicari melalui kalibrasi empiris.

---

### 2.4 Evaluasi Deteksi Anomali Empiris tanpa *Magic Number*

Untuk membandingkan kedua formulasi di atas secara adil tanpa mengandalkan angka tebakan dan tanpa kebocoran data (*data leakage*), kerangka evaluasi mengadopsi tiga prinsip metodologis:

1. ***Threshold Sweep* (Kurva ROC, AUC, dan *Matched Low-FPR TPR*):** Menyapu seluruh rentang ambang batas dari ketat hingga longgar untuk memetakan *True Positive Rate* (*Detection Rate*) terhadap *False Positive Rate* (*False Alarm Rate*). Skor *Area Under the ROC Curve* (AUC, rentang `0,0`–`1,0`) merangkum daya pisah menyeluruh, sedangkan `TPR @ matched FPR <= 5%` mengukur ketajaman deteksi pada titik salah tuduh rendah yang persis setara bagi kedua metode.
2. ***Perturbation Sweep* (Variasi Tingkat Kesulitan Gangguan):** Data anomali dirancang bertingkat dari gangguan sangat halus hingga ekstrem. Pengujian lintas tingkat kesulitan memastikan perbedaan ketajaman kedua metode benar-benar diuji pada zona abu-abu (gangguan halus–sedang), bukan sekadar anomali ekstrem yang mudah ditangkap metode apa pun.
3. **Pemisahan Data Anti-Bocor, *Rule Freeze*, dan Pemantauan *FPR Drift*:** Pencarian batas vonis empiris pada target `FPR <= 5%` hanya boleh dilakukan pada *Calibration Set*, lalu dibekukan (*Rule Freeze*) sebelum diuji sekali pada *Held-Out Test Set* yang berbeda hari dan koridor perjalanan. Apabila karakteristik ruas jalan antar-koridor bergeser sehingga memicu kenaikan salah tuduh pada batas beku (*FPR drift*), pergeseran tersebut wajib dilaporkan secara eksplisit dan didampingi metrik *matched FPR <= 5%* agar perbandingan tetap adil.

---

### 2.5 Tinjauan Penelitian Terkait dan Posisi Penelitian

| Rujukan | Fokus Utama | Analisis Kronologi / GPS Foto | Rute Jalan (OSRM) vs Garis Lurus | Evaluasi ROC Lintas Gangguan & Split Anti-Bocor | Posisi / Pembeda Penelitian Ini |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Breitinger et al. (2025) | `SoK` `TER-Model` & celah rekonstruksi garis waktu | Kerangka teoretis | Tidak | Tidak | Fondasi pemisahan fakta/tafsir & gerbang kelengkapan bukti EXIF |
| Praktik Industri (`US10333944`, `US20130022282A1`, WorkOS) | *Impossible travel* autentikasi login | Lokasi IP login | Garis lurus + batas tetap ~800 km/jam | Tidak | Terlalu longgar untuk zona abu-abu perjalanan darat & memakai *magic number* |
| **Penelitian Ini** | **Deteksi *impossible travel* metadata foto perjalanan darat** | **Ya (EXIF `DateTimeOriginal` + GPS, baca-saja)** | **Ya (Adu `t_OSRM / Delta_t` vs `d_Hav / Delta_t`)** | **Ya (2-Sweep ROC/AUC × 6 tingkat gangguan + Split 50/50 *Rule Freeze* + *FPR Drift*)** | **Evaluasi empiris *falsifiable* mencakup efektivitas lintas pita jarak & *trade-off* biaya praktis** |

*(Baris perbandingan penelitian peer-reviewed tambahan akan dilengkapi penulis setelah tinjauan paper primer terkait impossible travel dan jaringan jalan selesai diverifikasi.)*

---

## BAB III METODOLOGI PENELITIAN

### 3.1 Alur Penelitian

Penelitian dilaksanakan secara bertahap dan deterministik: dimulai dari perumusan metode serta lingkungan pengujian lokal, audit awal dataset DSTL Scotland 2019 untuk memverifikasi kelayakan domain darat, pemisahan data anti-bocor (Hari 1 vs Hari 2) disertai pembentukan 6 tingkat anomali mekanis via `ExifTool`, hingga kalibrasi per irisan utama (*Rule Freeze*) di Hari 1 yang kemudian diuji sekali secara steril pada Hari 2. Alur lengkap penelitian divisualisasikan pada diagram berikut.

```mermaid
flowchart TD
    A["Arsip DSTL Scotland 2019 (736 foto, 100% Read-Only)"] --> B["Ekstraksi EXIF (SHA-256 + Gerbang Kelengkapan Bukti) & Audit Awal OSRM"]
    B --> C["Pemisahan Data Anti-Bocor 50/50 (Urutan DateTimeOriginal)"]
    C --> D["Kelompok A — Calibration Set (Hari 1, 368 foto, koridor Barat/Highlands)"]
    C --> E["Kelompok B — Held-Out Test Set (Hari 2, 368 foto, koridor Timur/Pesisir)"]
    D --> F["Working Copy ExifTool A (6 tingkat: 75%, 60%, 50%, 40%, 25%, 10% | 1:1)"]
    F --> G["Kalibrasi Setara di A: Threshold Sweep -> Batas FPR <= 5% per Irisan (All, >=200m, >=1km)"]
    G --> H["RULE FREEZE (Simpan ke outputs/rule_freeze.json)"]
    H --> I["Working Copy ExifTool B (Resep 6 tingkat identik | 1:1)"]
    E --> I
    I --> J["Uji Final Steril di B: ROC, AUC, Batas Beku (+ Cek FPR Drift), Matched FPR <= 5% & Biaya Praktis"]
    J --> K["Verifikasi Syarat Gagal (Falsification Condition) & Analisis Trade-Off"]
```

---

### 3.2 Formulasi Metode Pembanding dan Lingkungan Pengujian

Eksperimen dijalankan pada *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`, Python 3.12, `scikit-learn`, `pandas`, `matplotlib`) yang membaca metadata secara baca-saja melalui `exiftool` (v12.76, mode `-r -j -n`) dan mengkueri instans OSRM lokal berbasis Docker (`ghcr.io/project-osrm/osrm-backend:latest`, peta `scotland-latest.osm.pbf` dari Geofabrik bertanda waktu `2026-12-13T21:20:59Z`, profil `car.lua`, algoritma *Multi-Level Dijkstra* / MLD pada `http://127.0.0.1:5000`). Penggunaan OSRM lokal meniadakan pembatasan frekuensi permintaan (*rate-limiting*) serta variasi latensi jaringan internet.

| Peran | Metode | Rumus Skor | Satuan |
| :--- | :--- | :--- | :--- |
| ***Baseline*** | Kecepatan Garis Lurus Haversine | `v_Haversine = d_Haversine / Delta_t_EXIF` | `km/jam` |
| **Metode Usulan** | Rasio Durasi Rute Jalan OSRM | `r_OSRM = t_OSRM / Delta_t_EXIF` | Tanpa satuan (*multiplier*) |

Kedua metode menerapkan aturan *edge case* yang identik: pasangan dengan `Delta_t <= 0 detik` diberi skor `+∞` (indikasi konflik waktu ekstrem), dan setiap kegagalan rute OSRM wajib dilaporkan secara eksplisit tanpa mengarang durasi atau jarak.

---

### 3.3 Dataset DSTL Scotland 2019 dan Hasil Audit Awal

Sebelum memasuki tahap eksperimen penuh, dilakukan audit baca-saja `exiftool` dan pengukuran baseline OSRM terhadap arsip DSTL Scotland 2019 untuk memastikan kesesuaian domain perjalanan darat. Ringkasan temuan empiris audit awal disajikan pada tabel berikut:

| Aspek Audit | Hasil Pengukuran Empiris | Implikasi terhadap Desain Eksperimen |
| :--- | :--- | :--- |
| **Kelengkapan Bukti** | **736 / 736 foto JPEG (100%)** lolos gerbang kelengkapan bukti (`DateTimeOriginal` & GPS valid, 0 koordinat `(0,0)`), 1 perangkat homogen (`LGE Nexus 5X`), seluruhnya di darat Skotlandia (Lat `55,85°–57,49°`, Lon `-5,22°– -2,09°`). | Valid untuk domain perjalanan darat tanpa bias perbedaan perangkat. |
| **Struktur Hari & Urutan** | Terbagi tepat 50/50 menjadi **Hari 1** (`2019-03-19`, 368 foto, Barat/Highlands) dan **Hari 2** (`2019-03-20`, 368 foto, Timur/Pesisir). Lima berkas (`731–735.jpg`) menyelip di luar urutan nama berkas; terdapat 4 anomali lonjakan alami (termasuk `082→083` dengan `Delta_t = 0 dtk`). | Menjadi dasar **split 50/50 per hari & koridor** (Subbab 3.4) serta pengurutan wajib berdasarkan `DateTimeOriginal` (nama berkas hanya sebagai *tie-breaker* bila `Delta_t = 0`). |
| **Cakupan & Kelokan Jalan** | Cakupan OSRM **100% (735/735 pasangan)**, latensi median `0,41 ms` (`.osrm*` `595 MB` + `.osm.pbf` `316 MB`, RAM container `383,5 MiB`). Pada `>= 1,0 km` (`n = 147`), median *detour* `1,08x` (p90 `1,32x`, max `2,24x`); pada `>= 5,0 km` (`n = 33`), median `1,14x`. | Membuktikan adanya faktor jalan memutar nyata di DSTL dan memberi data awal Dimensi 2 (biaya praktis). |
| **Kalibrasi & Pergeseran Koridor** | Pada `>= 1,0 km`, `r_OSRM` asli memiliki median `0,96x` dan p95 `1,41x` (Hari 1 p95 = `1,21x`, Hari 2 p95 = `1,57x`). | Membuktikan batas `1,0x` tidak boleh dipatok kaku—kalibrasi empiris wajib dilakukan di Hari 1, dan potensi *FPR drift* lintas koridor wajib dipantau di Hari 2. |
| **Efek *Road Snapping* (`< 200 m`) & Versi Peta** | Ditemukan **41 pasangan asli `< 200 m`** dengan *detour* semu `> 5x` karena `car.lua` menarik koordinat pejalan kaki ke ruas jalan mobil terpisah (misal `560→561` berjarak `19,2 m` menjadi rute `2.305 m` pada peta OSM Des 2026 vs `5,5 m` pada snapshot OSRM publik yang lebih lama). | Alih-alih dibuang di awal, seluruh data dilaporkan apa adanya **sekaligus dirinci lintas pita jarak** (Subbab 3.4–3.5), dan sensitivitas versi peta dicatat secara kualitatif sebagai bagian dari analisis *trade-off* Dimensi 2. |

---

### 3.4 Pemisahan Data Anti-Bocor dan Pembentukan Anomali (`ExifTool`)

#### 3.4.1 Pemisahan 50/50 per Hari dan Koridor Perjalanan
Menindaklanjuti temuan audit pada Subbab 3.3, arsip dipisah berdasarkan hari dan koridor perjalanan sehingga tidak ada ruas rute yang tumpang tindih antara data kalibrasi dan data uji. Satu pasangan menginap lintas-hari (`365.jpg → 366.jpg`) dikeluarkan dari kedua kelompok.

| Atribut | Kelompok A — ***Calibration Set* (Hari 1)** | Kelompok B — ***Held-Out Test Set* (Hari 2)** |
| :--- | :--- | :--- |
| **Tanggal & Koridor** | `2019-03-19` (Barat/Highlands: Glasgow → Inverness) | `2019-03-20` (Timur/Pesisir: Inverness → Aberdeen → Edinburgh) |
| **Foto Asli** | **368 foto** | **368 foto** |
| **Pasangan Dalam-Hari** | **367 pasang** (`366` dengan `dt > 0`, `1` dengan `dt = 0`) | **367 pasang** (`367` dengan `dt > 0`, `0` dengan `dt = 0`) |
| **Pita `< 200 m`** | `230` pasang (`dt > 0`) | `229` pasang (`dt > 0`) |
| **Pita `200 m – 1,0 km`** | `57` pasang (`dt > 0`) | `70` pasang (`dt > 0`) |
| **Pita `1,0 – 5,0 km`** | `65` pasang (`dt > 0`) | `49` pasang (`dt > 0`) |
| **Pita `>= 5,0 km`** | `14` pasang (`dt > 0`) | `19` pasang (`dt > 0`) |
| **Irisan Gabungan `>= 200 m` / `>= 1,0 km`** | `136` / `79` pasang | `138` / `68` pasang |

#### 3.4.2 Pembentukan Data Anomali Bertingkat (6 Tingkat Kesulitan, Rasio 1 : 1)
Untuk mencegah bias pemilihan titik (*cherry-picking*), pada direktori salinan kerja terpisah (*working copy*, arsip induk tetap 100% *read-only*), seluruh pasangan dalam-hari dengan `dt > 0` (`366` pasang di Kelompok A dan `367` pasang di Kelompok B—rasio **1 : 1** untuk seluruh pasangan `dt > 0`, sementara 1 pasangan `dt = 0` di Kelompok A tetap dipertahankan pada kelas asli dengan skor `+∞`) dibuatkan salinan anomalinya dengan memotong jeda `DateTimeOriginal` berkas kedua (`foto_j`) melalui `ExifTool` menggunakan formula deterministik $\Delta t_{\text{baru}} = \max(1, \lfloor \Delta t_{\text{asli}} \times \text{rasio} \rfloor)$ tanpa mengubah koordinat GPS. Penggunaan fungsi lantai (*floor*) memastikan jeda `2 detik` pada tingkat `75%` benar-benar menyusut menjadi `1 detik`.

| Tingkat Gangguan | Sisa Jeda Waktu | Faktor Percepatan | Contoh pada Jeda Asli 10 Menit (`60 km/jam`) |
| :--- | :---: | :---: | :--- |
| **L1 — Sangat Halus** | **`75%`** | `1,33×` | Menjadi `7,5 menit` (`~80 km/jam`) |
| **L2 — Halus** | **`60%`** | `1,67×` | Menjadi `6 menit` (`~100 km/jam`) |
| **L3 — Ringan** | **`50%`** | `2,0×` | Menjadi `5 menit` (`~120 km/jam`) |
| **L4 — Sedang** | **`40%`** | `2,5×` | Menjadi `4 menit` (`~150 km/jam`) |
| **L5 — Kuat** | **`25%`** | `4,0×` | Menjadi `2,5 menit` (`~240 km/jam`) |
| **L6 — Ekstrem** | **`10%`** | `10,0×` | Menjadi `1 menit` (`~600 km/jam`) |

*Catatan transparansi resolusi EXIF:* Karena `DateTimeOriginal` beresolusi 1 detik, pasangan asli dengan `dt = 1 detik` (`15` pasang di Kelompok A dan `8` pasang di Kelompok B—seluruhnya berada di pita `< 200 m`, dan `0` pasang pada irisan `>= 200 m` maupun `>= 1,0 km`) tidak dapat dipendekkan lebih lanjut di bawah 1 detik; jumlahnya dicatat secara eksplisit dalam laporan hasil eksperimen. Setiap berkas hasil manipulasi juga dibaca ulang melalui `ExifTool` untuk memverifikasi kesesuaian cap waktu sebelum skor dihitung.

---

### 3.5 Protokol Kalibrasi (*Rule Freeze*), Metrik Evaluasi, dan Syarat Gagal

1. **Kalibrasi Setara per Irisan Utama di Kelompok A → *Rule Freeze*:**
   - Pada Kelompok A (`Asli A` + `Anomali A` 6 tingkat), kedua metode disapu ambang batasnya untuk menghasilkan kurva ROC dan AUC kalibrasi.
   - Karena lonjakan *road snapping* pada `< 200 m` dapat melonggarkan ambang global OSRM secara ekstrem, batas vonis pada target salah tuduh rendah **`FPR <= 5%`** dikalibrasi secara terpisah untuk **3 irisan utama**: **`all` (`Semua`)**, **`>= 200 m`**, dan **`>= 1,0 km`**. Untuk masing-masing irisan dan metode, dipilih nilai ambang konservatif terkecil `T` (aturan vonis `score >= T`) yang berasal eksklusif dari distribusi skor asli Kelompok A sehingga `FPR <= 5%`.
   - Seluruh batas beku (`X km/jam` dan `Y kali` per irisan) disimpan ke `outputs/rule_freeze.json` (**Rule Freeze**) dan tidak boleh diubah setelah melihat Kelompok B. Pada pelaporan pita jarak halus, pita `< 200 m` dievaluasi memakai batas beku `all`, pita `200 m–1,0 km` memakai batas `>= 200 m`, sedangkan pita `1,0–5,0 km` dan `>= 5,0 km` memakai batas `>= 1,0 km`.
2. **Evaluasi Dimensi 1 — Efektivitas Deteksi (pada Kelompok B Steril):**
   - **Kurva ROC & skor AUC** (gabungan `all_levels` dan per tingkat gangguan `L1`–`L6`, lintas seluruh pita jarak).
   - **Performa Batas Beku Hari 1 (`TPR`, `FPR`) & Pemantauan *FPR Drift*:** Menerapkan batas dari `rule_freeze.json` secara langsung ke Kelompok B untuk mengukur generalisasi lintas koridor, sekaligus menandai secara eksplisit bila terjadi pergeseran salah tuduh (`FPR > 5%`).
   - ***Matched Low-FPR* TPR (`TPR @ matched FPR <= 5%`):** Dihitung langsung dari kurva ROC Kelompok B (*threshold-free* dengan `drop_intermediate=False` agar tidak ada titik operasi di batas 5% yang hilang) sebagai pembanding adil pada titik salah tuduh 5% yang persis setara bagi kedua metode.
   - **Syarat Gagal (*Falsification Condition*):** Jika pada **Kelompok B (*Held-Out Test Set*)** skor AUC rasio durasi OSRM `<=` AUC kecepatan garis lurus Haversine, atau OSRM gagal meningkatkan *Detection Rate* pada *False Alarm* rendah yang setara (`TPR @ matched FPR <= 5%`) dibandingkan Haversine (termasuk rincian diagnostik pada level gangguan halus–sedang `L1`–`L4`), maka klaim keunggulan efektivitas deteksi dinyatakan **tidak terbukti**.
3. **Evaluasi Dimensi 2 — Biaya Praktis dan *Trade-Off*:**
   - Latensi eksekusi per pasang (`ms`: median, p95, total), tingkat cakupan / kegagalan rute (*Coverage / Failure Rate*, `%`), serta jejak sumber daya (ukuran berkas `.osrm*` `595 MB` + `.osm.pbf` `316 MB`, RAM container Docker `383,5 MiB`, dan ketergantungan layanan vs Haversine 100% *offline*).
4. **Prasyarat Integritas Sistem (*Sanity Check*):**
   - Verifikasi hash SHA-256 100% identik pada seluruh 736 berkas arsip asli sebelum dan sesudah proses (0 bit berubah), kepatuhan gerbang kelengkapan bukti (100% menolak berkas tanpa waktu EXIF valid atau GPS valid), serta pelaporan kegagalan rute eksplisit tanpa mengarang durasi atau jarak.

---

## DAFTAR PUSTAKA

### A. Landasan Riset *Peer-Reviewed* Terverifikasi

Breitinger, F., Studiawan, H., & Hargreaves, C. (2025). SoK: Timeline based event reconstruction for digital forensics: Terminology, methodology, and current challenges. *Forensic Science International: Digital Investigation*, *53*, 301932. https://doi.org/10.1016/j.fsidi.2025.301932

*(Daftar pustaka peer-reviewed tambahan akan ditambahkan sendiri oleh penulis setelah membaca dan memverifikasi paper primer yang relevan.)*

### B. Referensi Praktik Industri (Konteks Komparatif, Bukan Landasan Riset Utama)

United States Patent and Trademark Office. (2019). *Patent US10333944* (Deteksi *impossible travel* pada autentikasi login berbasis jarak garis lurus). https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10333944

United States Patent Application Publication. (2013). *US20130022282A1*. https://patents.google.com/patent/US20130022282A1/en

WorkOS Engineering Blog. *Impossible Travel*. https://workos.com/blog/impossible-travel
