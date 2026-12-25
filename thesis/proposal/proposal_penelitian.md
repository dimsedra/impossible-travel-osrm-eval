---
title: "Proposal Penelitian: Evaluasi Empiris Deteksi Impossible Travel Berbasis Rasio Durasi Rute Jalan OSRM Dibandingkan Kecepatan Garis Lurus Haversine pada Forensik Metadata Citra Perjalanan Darat"
type: proposal
status: draft-v2
date: 2026-12-14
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

1. **Mengabaikan topografi dan jaringan jalan raya:** Jarak garis lurus Haversine mengasumsikan perpindahan dapat menembus gunung, danau, lembah, maupun jalan berliku secara lurus, serta tidak membedakan kelas jalan (jalan tol antar-kota dibanding jalan sempit pedesaan). Akibatnya, manipulasi waktu berskala halus hingga menengah pada perjalanan darat sering tetap menghasilkan kecepatan garis lurus yang tampak "wajar", padahal secara waktu tempuh jalan raya sebenarnya mustahil.
2. **Ketergantungan pada ambang tebakan (*magic number*):** Mematok batas tetap seperti `800 km/jam` terlalu longgar untuk perjalanan darat, sementara memakai angka rata-rata data normal secara naif akan memotong separuh distribusi perjalanan asli dan memicu *False Alarm* yang tinggi.
3. **Minimnya evaluasi empiris lintas ambang batas dan lintas tingkat kesulitan gangguan:** Sebagian besar pembahasan praktis hanya menguji anomali ekstrem (lompatan ratusan hingga ribuan km/jam) tanpa menguji daya pisah metode pada gangguan halus hingga sedang, serta belum mengukur *trade-off* biaya praktis (latensi, cakupan rute, dan kebutuhan infrastruktur) secara objektif.

Untuk menjawab celah tersebut, penelitian ini mengajukan dan mengevaluasi secara empiris pendekatan deteksi *impossible travel* berbasis **rasio durasi rute jalan raya** menggunakan *Open Source Routing Machine* (OSRM), yakni `t_OSRM / Delta_t_EXIF`, yang diadu langsung melawan *baseline* **kecepatan garis lurus Haversine** (`d_Haversine / Delta_t_EXIF`) pada domain **perjalanan darat**. Evaluasi dirancang mengikuti protokol **dua sumbu (*2 sweeps*)**—menyapu seluruh rentang ambang batas (*threshold sweep* → kurva ROC & AUC) lintas **6 tingkat pemotongan jeda waktu** (`75%`, `60%`, `50%`, `40%`, `25%`, `10%` via `ExifTool`)—dengan **pemisahan data anti-bocor** (*Lembar Belajar / Kalibrasi* pada Hari 1 vs *Lembar Ujian / Test Set Steril* pada Hari 2 dataset DSTL Scotland 2019) serta pelaporan transparan lintas pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`).

Penelitian ini berfokus murni pada pembuktian empiris kedua metode deteksi tersebut melalui *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`) yang deterministik dan mudah diaudit (menggunakan `ExifTool` baca-saja, `scikit-learn` untuk kurva ROC/AUC, `pandas`, dan `matplotlib`), tanpa menjadikan antarmuka web, pembangkitan teks (*template-based NLG*), maupun pengujian pengguna (*user testing*) sebagai inti kontribusi ilmiah penelitian.

---

### 1.2 Rumusan Masalah

Berdasarkan latar belakang di atas, rumusan masalah penelitian ini ditetapkan sebagai berikut:

1. **Dimensi Efektivitas Deteksi:** Sejauh mana pendekatan **rasio durasi rute jalan OSRM (`t_OSRM / Delta_t_EXIF`)** mengungguli *baseline* **kecepatan garis lurus Haversine (`d_Haversine / Delta_t_EXIF`)** dalam membedakan pasangan perjalanan darat asli dan pasangan hasil manipulasi `DateTimeOriginal` pada *Held-Out Test Set*, ditinjau dari kurva ROC, skor AUC, dan *Detection Rate* pada *False Alarm* rendah (`FPR <= 5%`) lintas 6 tingkat kesulitan gangguan (`75%–10%`) serta lintas pita jarak?
2. **Dimensi Biaya Praktis dan *Trade-Off*:** Bagaimana konsekuensi biaya komputasi dan batasan riil pendekatan OSRM dibandingkan Haversine, ditinjau dari latensi per pasang (`ms`: median, p95, total), tingkat cakupan rute (*coverage*), kebutuhan sumber daya (ukuran berkas peta `.osrm` dan konsumsi RAM container Docker), serta perilaku profil jalan raya pada jarak mikro (`< 200 m`) dan perbedaan versi peta?

---

### 1.3 Tujuan Penelitian

Selaras dengan rumusan masalah, tujuan penelitian ini adalah:

1. Mengukur dan membandingkan secara empiris efektivitas deteksi *impossible travel* antara **rasio durasi rute jalan OSRM** dan **kecepatan garis lurus Haversine** melalui eksperimen dua sumbu (*threshold sweep* ROC/AUC × 6 tingkat pemotongan waktu `ExifTool`) dengan pemisahan data anti-bocor (*calibration/test split* per hari dan koridor perjalanan) serta pelaporan lintas pita jarak.
2. Mengukur secara objektif biaya praktis dan mengidentifikasi batasan riil pendekatan OSRM dibandingkan Haversine (latensi, *coverage*, jejak disk/RAM, efek *road snapping* jarak mikro, dan sensitivitas versi peta) sebagai dasar analisis *trade-off* yang seimbang.

---

### 1.4 Batasan Masalah

Agar pembuktian ilmiah tetap tajam, terukur, dan dapat diuji benar-salahnya (*falsifiable*), ruang lingkup penelitian dibatasi pada ketentuan berikut:

1. **Objek & Prasyarat Metadata (Pilar 1):** Penelitian berfokus pada lapisan metadata EXIF berkas foto primer yang lolos gerbang kelengkapan bukti wajib (*Pilar 1*): memiliki `DateTimeOriginal` (atau `CreateDate`/`DateTime` valid tanpa *fallback* ke `fileDate` sistem operasi) serta koordinat `GPSLatitude`/`GPSLongitude` valid. Penelitian tidak mencakup forensik tingkat piksel (seperti *Error Level Analysis*, PRNU, atau deteksi *deepfake*).
2. **Domain Perjalanan Darat (*Road/Terrestrial Travel*):** Evaluasi dibatasi pada perpindahan kendaraan jalan raya menggunakan profil `car.lua` (*driving*) OSRM. Moda transportasi udara (pesawat/helikopter), laut (kapal/feri), kereta api, dan jalur *off-road* berada di luar cakupan pembuktian.
3. **Karakteristik Dataset:** Data dasar menggunakan arsip DSTL Scotland 2019 (`/home/eds/Pictures/archive`, 736 foto JPEG dari 1 perangkat `LGE Nexus 5X` lintas 2 hari perjalanan darat) yang diperlakukan **100% *read-only***. Seluruh manipulasi `ExifTool` dijalankan pada direktori *working copy* terpisah.
4. **Jenis Manipulasi Anti *Cherry-Picking*:** Pembentukan data anomali difokuskan pada pemotongan jeda waktu `DateTimeOriginal` secara mekanis dan seragam (rasio 1 : 1 pada seluruh pasangan dalam-hari `dt > 0`) dalam 6 tingkat kesulitan (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`). Manipulasi koordinat GPS ditangguhkan agar geometri jalan asli DSTL tidak dipilih-pilih secara subjektif.
5. **Posisi Perangkat Lunak Pendukung:** Eksperimen dijalankan pada *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`) yang mengimplementasikan ekstraksi EXIF baca-saja (Pilar 1), kalkulasi Haversine, integrasi OSRM lokal Docker, dan perhitungan ROC/AUC secara transparan dan dapat direproduksi. Evaluasi antarmuka web, pembangkitan narasi *template-based NLG*, serta pengujian pengguna (*user testing* / NASA-TLX) tidak menjadi syarat pembuktian utama skripsi.

---

### 1.5 Manfaat Penelitian

1. **Manfaat Teoretis:** Memberikan bukti empiris yang *reproducible* dan *falsifiable* mengenai perbandingan efektivitas serta batasan rasio durasi rute jalan OSRM melawan kecepatan garis lurus Haversine untuk deteksi *impossible travel* pada forensik metadata citra perjalanan darat lintas ambang batas, tingkat gangguan, dan pita jarak.
2. **Manfaat Praktis:** Menyediakan acuan metodologis bagi pengembang alat forensik digital dan pemeriksa bukti foto dalam memilih dan mengkalibrasi metode deteksi *impossible travel* (termasuk pemahaman *trade-off* infrastruktur OSRM serta temuan empiris batasan jarak mikro `< 200 m`).

---

## BAB II LANDASAN TEORI DAN TINJAUAN PUSTAKA

### 2.1 Metadata EXIF, Mutabilitas, dan Gerbang Kelayakan Bukti

Berkas foto primer yang dihasilkan kamera digital maupun ponsel pintar menyematkan blok metadata *Exchangeable Image File Format* (EXIF) di bagian header berkas, meliputi penanda waktu perekaman (`DateTimeOriginal`), koordinat geografis (`GPSLatitude`, `GPSLongitude`, `GPSTimeStamp`), serta informasi perangkat keras. Dalam prosedur forensik digital, setiap tahapan ekstraksi dan pembacaan metadata wajib dilakukan secara baca-saja (*read-only*) tanpa mengubah satu bit pun dari berkas asli, yang dibuktikan melalui perbandingan nilai *cryptographic hash* (SHA-256) sebelum dan sesudah proses analisis.

Karakteristik penting metadata EXIF adalah sifatnya yang mudah diubah (*metadata mutability*) oleh perangkat lunak penyunting atau alat baris perintah seperti `ExifTool`, serta rentan terhadap ketidakakuratan jam sistem kamera maupun keterlambatan sinyal GPS perangkat. Merujuk pada pemetaan pengetahuan rekonstruksi garis waktu (*TER-Model*) oleh Breitinger et al. (2025), alat analisis wajib memisahkan secara tegas cap waktu terekstrak dari tafsir peristiwa, serta melaporkan secara jujur ketiadaan atau ketidakabsahan data. Sejalan dengan prinsip tersebut, penelitian ini menerapkan gerbang kelayakan bukti wajib (**Pilar 1**): pasangan foto hanya dapat masuk ke evaluasi perpindahan apabila memiliki cap waktu EXIF valid (tanpa jatuh ke *fallback* `fileDate` sistem berkas yang mudah berubah saat penyalinan) dan koordinat GPS valid.

---

### 2.2 Deteksi *Impossible Travel*: Praktik Industri vs Landasan Riset *Peer-Reviewed*

Sesuai koreksi metodologis dalam pemisahan sumber rujukan, kajian mengenai *impossible travel* dibedakan secara tegas antara praktik industri dan literatur ilmiah *peer-reviewed*:

#### 2.2.1 Konteks Praktik Industri (Bukan Landasan Riset Utama)
Dalam industri keamanan identitas dan autentikasi jaringan, konsep *impossible travel* populer digunakan untuk mendeteksi pengambilalihan akun dengan membandingkan lokasi IP dua kejadian login berurutan menggunakan jarak garis lurus dan batas kecepatan tetap sekelas pesawat komersial (~`500 mph` atau `800 km/jam`) (USPTO `US10333944`; `US20130022282A1`; WorkOS Engineering Blog). Praktik ini menjadi konteks komparatif mengapa ambang kecepatan udara tidak memadai untuk mendeteksi manipulasi metadata foto pada perjalanan darat, namun tidak dijadikan sandaran ilmiah utama.

#### 2.2.2 Landasan Riset *Peer-Reviewed*
Pada ranah ilmiah forensik digital dan analisis garis waktu:
- **Rekonstruksi Garis Waktu Forensik:** Breitinger et al. (2025) merumuskan pemetaan pengetahuan (*Systematization of Knowledge* / `TER-Model`) yang memetakan celah riset terbuka dalam evaluasi garis waktu forensik, termasuk pemisahan fakta cap waktu terekstrak dari tafsir peristiwa serta pelaporan netral atas ketiadaan data.
- **Batas Kebaruan Klastering Peristiwa Foto:** Pengelompokan foto otomatis ke dalam peristiwa berbasis jeda waktu/lokasi (*photo event clustering*) telah mapan sejak awal 2000-an, antara lain melalui *PhotoTOC* (Platt et al., 2002), sehingga tidak lagi menjadi celah kebaruan utama dalam penelitian ini.

*(Catatan: Tinjauan pustaka peer-reviewed tambahan mengenai deteksi impossible travel, manipulasi cap waktu EXIF, dan faktor kelokan rute jaringan jalan akan ditambahkan langsung oleh penulis setelah membaca dan memverifikasi paper primer terkait.)*

---

### 2.3 Komputasi Spasio-Temporal: Garis Lurus Haversine vs Durasi Rute Jalan OSRM

#### 2.3.1 Baseline — Kecepatan Garis Lurus Haversine
Jarak garis lurus di permukaan bola bumi (*great-circle distance*) antara dua titik koordinat $(\phi_1, \lambda_1)$ dan $(\phi_2, \lambda_2)$ pada radius rata-rata bumi $R = 6.371\text{ km}$ dihitung dengan formula Haversine:

$$
d_{\text{Haversine}} = 2 R \arcsin\left(\sqrt{\sin^2\left(\frac{\phi_2 - \phi_1}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\lambda_2 - \lambda_1}{2}\right)}\right)
$$

Dari jarak tersebut dan selisih waktu $\Delta t_{\text{EXIF}} = t_2 - t_1$ (dalam jam), metode *baseline* (**Wasit Lama**) menghitung kecepatan garis lurus:

$$
v_{\text{Haversine}} = \frac{d_{\text{Haversine}}}{\Delta t_{\text{EXIF}}} \quad (\text{km/jam})
$$

Keunggulan utama Haversine adalah komputasinya yang sangat ringan, deterministik, 100% *offline*, tanpa berkas peta, dan tanpa ketergantungan layanan eksternal. Namun, jarak garis lurus selalu menjadi batas bawah (*lower bound*) terhadap jarak tempuh jalan raya karena mengabaikan kelokan jalan (*circuity / detour*) serta kelas kecepatan jalan.

#### 2.3.2 Usulan — Rasio Durasi Rute Jalan OSRM
*Open Source Routing Machine* (OSRM) menghitung rute terpendek/tercepat di atas graf jaringan jalan OpenStreetMap menggunakan profil kendaraan tertentu (dalam penelitian ini `car.lua` dengan algoritma *Multi-Level Dijkstra* / MLD). Selain mengembalikan jarak tempuh jalan raya $d_{\text{OSRM}}$, OSRM mengembalikan estimasi durasi tempuh jalan raya $t_{\text{OSRM}}$ (`routes[0].duration` dalam detik) yang sudah memperhitungkan kelokan jalan, arah lalu lintas, persimpangan, dan kelas kecepatan ruas jalan.

Metode usulan (**Wasit Baru**) merumuskan skor **rasio durasi rute jalan** tanpa satuan (*multiplier*):

$$
r_{\text{OSRM}} = \frac{t_{\text{OSRM}}}{\Delta t_{\text{EXIF}}}
$$

- Nilai $r_{\text{OSRM}} \le 1{,}0\times$ menandakan selisih waktu EXIF sama dengan atau lebih lama daripada estimasi waktu tempuh jalan raya OSRM.
- Nilai $r_{\text{OSRM}} > 1{,}0\times$ menandakan selisih waktu EXIF lebih singkat daripada estimasi waktu tempuh OSRM (semakin besar nilainya, semakin kuat indikasi *impossible travel*). Karena kecepatan profil statis `car.lua` dapat sedikit lebih konservatif dibanding pengemudi nyata di jalan raya, ambang vonis optimal $Y$ tidak dipatok secara kaku di `1,0x`, melainkan dikalibrasi secara empiris pada *Lembar Belajar*.

Sebagai pembanding tengah opsional untuk memisahkan kontribusi faktor kelokan jalan (*detour*) dari faktor kelas kecepatan jalan, dapat pula dihitung kecepatan jarak rute jalan $v_{\text{OSRM}} = d_{\text{OSRM}} / \Delta t_{\text{EXIF}}$ (`km/jam`).

---

### 2.4 Evaluasi Deteksi Anomali Tanpa *Magic Number*

Untuk menghindari bias pemilihan ambang batas tunggal dan kebocoran data (*data leakage*), evaluasi deteksi *impossible travel* mengadopsi tiga prinsip:

1. ***Threshold Sweep* (Kurva ROC & AUC):** Menggeser nilai ambang batas dari ketat hingga longgar pada masing-masing metode untuk memetakan *True Positive Rate* (*Detection Rate*) terhadap *False Positive Rate* (*False Alarm Rate*). *Area Under the ROC Curve* (AUC, rentang `0,0`–`1,0`) merangkum daya pisah menyeluruh tanpa bergantung pada satu angka tebakan.
2. ***Perturbation Sweep* (Tingkat Kesulitan Gangguan):** Seperti pengujian ketajaman mata dari huruf besar hingga huruf kecil, evaluasi dilakukan lintas beberapa tingkat besaran manipulasi agar perbedaan daya tangkap kedua metode terlihat jelas pada gangguan halus hingga sedang, bukan sekadar kasus ekstrem.
3. **Pemisahan Data Anti-Bocor (*Calibration / Test Split*) & *Rule Freeze*:** Pencarian ambang batas vonis empiris (*operating point*, misal pada target `FPR <= 5%`) untuk kedua metode wajib dilakukan hanya pada data kalibrasi (*Lembar Belajar*), dibekukan (*Rule Freeze*), lalu diuji sekali pada data terpisah (*Lembar Ujian*) yang berbeda hari dan koridor rute.

---

### 2.5 Tinjauan Penelitian Terkait dan Posisi Penelitian

| Rujukan | Fokus Utama | Analisis Kronologi / GPS Foto | Rute Jalan (OSRM) vs Garis Lurus | Evaluasi ROC Lintas Gangguan & Split Anti-Bocor | Posisi / Pembeda Penelitian Ini |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Platt et al. (2002) | *PhotoTOC* — klastering peristiwa foto otomatis | Ya (klastering waktu) | Tidak | Tidak | Fokus pengelompokan galeri, bukan deteksi manipulasi *impossible travel* |
| Breitinger et al. (2025) | `SoK` `TER-Model` & celah rekonstruksi garis waktu | Kerangka teoretis | Tidak | Tidak | Fondasi pemisahan fakta/tafsir & gerbang kelayakan bukti (Pilar 1) |
| Praktik Industri (`US10333944`, WorkOS) | *Impossible travel* autentikasi login | Lokasi IP login | Garis lurus + ambang tetap ~800 km/jam | Tidak | Terlalu longgar untuk perjalanan darat & mengandalkan *magic number* |
| **Penelitian Ini** | **Deteksi *impossible travel* metadata foto perjalanan darat** | **Ya (EXIF `DateTimeOriginal` + GPS, Pilar 1)** | **Ya (Adu `t_OSRM / Delta_t` vs `d_Hav / Delta_t`)** | **Ya (2-Sweep ROC/AUC × 6 tingkat gangguan + Split 50/50 *Rule Freeze*)** | **Evaluasi empiris *falsifiable* mencakup efektivitas lintas pita jarak & *trade-off* biaya praktis** |

*(Baris perbandingan penelitian peer-reviewed tambahan akan dilengkapi penulis setelah tinjauan paper primer terkait impossible travel dan jaringan jalan selesai diverifikasi.)*

---

## BAB III METODOLOGI PENELITIAN

### 3.1 Alur Penelitian

```mermaid
flowchart TD
    A["Arsip Induk DSTL Scotland 2019 (736 foto, 100% Read-Only)"] --> B["Langkah 1 & 2: Audit ExifTool (Pilar 1) & Baseline OSRM Docker"]
    B --> C["Pemisahan Data Anti-Bocor 50/50 (Urutan DateTimeOriginal)"]
    C --> D["Kelompok A: Lembar Belajar (Hari 1, 368 foto, koridor Barat/Highlands)"]
    C --> E["Kelompok B: Lembar Ujian Steril (Hari 2, 368 foto, koridor Timur/Pesisir)"]
    D --> F["Working Copy ExifTool A (6 tingkat: 75%, 60%, 50%, 40%, 25%, 10% | 1:1)"]
    F --> G["Kalibrasi Setara di A: Threshold Sweep -> Cari Batas X (Hav) & Y (OSRM) @ FPR <= 5%"]
    G --> H["RULE FREEZE (Bekukan X, Y, dan resep gangguan)"]
    H --> I["Working Copy ExifTool B (Resep 6 tingkat identik | 1:1)"]
    E --> I
    I --> J["Uji Final Steril di Kelompok B: ROC, AUC, TPR/FPR per Level & Pita Jarak + Biaya Praktis"]
    J --> K["Verifikasi Syarat Gagal (Falsification Condition) & Analisis Trade-Off"]
```

---

### 3.2 Dataset DSTL Scotland 2019 dan Hasil Audit Awal

Audit *read-only* menggunakan `exiftool` v12.76 dan pengukuran awal pada OSRM lokal Docker (`ghcr.io/project-osrm/osrm-backend:latest`, peta `scotland-latest.osm.pbf` timestamp `2026-12-13T21:20:59Z`, profil `car.lua`, algoritma MLD) terhadap arsip `/home/eds/Pictures/archive` telah dilakukan terlebih dahulu untuk memverifikasi kelayakan domain perjalanan darat sebelum memasuki tahap eksperimen (rincian lengkap tercatat pada [dstl_audit_and_osrm_baseline.md](../evaluation/dstl_audit_and_osrm_baseline.md)):

- **Kelengkapan & Pilar 1:** Total **736 berkas JPEG** (`.jpg`), **100% (736/736) lolos Pilar 1** (seluruhnya memiliki `DateTimeOriginal` valid dan koordinat GPS valid tanpa koordinat `(0,0)`), berasal dari 1 perangkat (`LGE Nexus 5X`), seluruhnya berada di wilayah darat Skotlandia (Lat `55,85°–57,49°`, Lon `-5,22°– -2,09°`, elevasi `-33 m` s.d. `687 m`).
- **Pengurutan Kronologis:** Berkas `000.jpg`–`730.jpg` berurutan waktu, sedangkan 5 berkas terakhir (`731.jpg`–`735.jpg`) menyelip di 5 titik berbeda di tengah perjalanan. Oleh karena itu, pembentukan pasangan berurutan (`foto[i] → foto[i+1]`) selalu didasarkan pada `DateTimeOriginal`, bukan nama berkas.
- **Anomali Bawaan Data Asli:** Terdapat **4 pasangan asli** dengan lonjakan ekstrem bawaan (`082→083` dengan `Delta_t = 0 dtk` dan `d = 1,47 km`; `328→329` dengan `6 dtk` dan `3,23 km`; `169→170` dengan `9 dtk` dan `0,57 km`; `666→667` dengan `19 dtk` dan `0,78 km`).
- **Bukti *Detour* & Kebutuhan Kalibrasi:** Cakupan OSRM mencapai **100% (735/735 pasangan)** dengan latensi median `0,41 ms` (RAM container `383,5 MiB`, berkas `.osrm*` `595 MB`). Pada pasangan `>= 1,0 km` (`n = 147`), median *detour* (`d_OSRM / d_Hav`) adalah `1,08x` (mean `1,15x`, p90 `1,32x`, max `2,24x`), pada `>= 5,0 km` (`n = 33`) median *detour* naik ke `1,14x` (max `1,53x`), dan pada pasangan lintas-stop (tiap 10 foto) mencapai median `1,13x–1,23x` (max `2,63x`). Sementara itu, `t_OSRM / Delta_t` pada `>= 1,0 km` memiliki median `0,96x` dan p95 `1,41x`, membuktikan bahwa batas vonis OSRM tidak dapat dipatok kaku di `1,0x` melainkan wajib dikalibrasi secara empiris.
- **Temuan *Road Snapping* Jarak Mikro:** Pada `< 200 m`, ditemukan 41 pasangan asli mengalami *detour* semu `> 5x` (misalnya `560→561` berjarak `19,2 m` di zona pejalan kaki Aberdeen yang ditarik ke dua ruas jalan mobil berbeda sehingga rute OSRM menjadi `2.305 m`). Temuan ini menjadi dasar evaluasi transparan lintas pita jarak pada Bab III dan pembahasan rekomendasi *minimum displacement guard* pada Bab IV.

---

### 3.3 Pemisahan Data Anti-Bocor dan Pemotongan Jeda Waktu (`ExifTool`)

#### 3.3.1 Pemisahan 50/50 Per Hari & Koridor Perjalanan
Untuk mencegah *data leakage*, dataset dipisah penuh berdasarkan hari dan koridor perjalanan (1 pasangan lintas-hari `365.jpg → 366.jpg` saat menginap di Inverness dikeluarkan dari kedua kelompok):

| Atribut | Kelompok A — **Lembar Belajar (*Calibration*)** | Kelompok B — **Lembar Ujian (*Held-Out Test*)** |
| :--- | :--- | :--- |
| **Tanggal & Koridor** | `2019-03-19` (Hari 1 — Barat/Highlands: Glasgow → Inverness) | `2019-03-20` (Hari 2 — Timur/Pesisir: Inverness → Aberdeen → Edinburgh) |
| **Foto Asli** | **368 foto** | **368 foto** |
| **Pasangan Dalam-Hari** | **367 pasang** (`366` dengan `dt > 0`, `1` dengan `dt = 0`) | **367 pasang** (`367` dengan `dt > 0`) |
| **Pita `< 200 m`** | `230` pasang (`dt > 0`) | `229` pasang (`dt > 0`) |
| **Pita `200 m – 1,0 km`** | `57` pasang (`dt > 0`) | `70` pasang (`dt > 0`) |
| **Pita `1,0 – 5,0 km`** | `65` pasang (`dt > 0`) | `49` pasang (`dt > 0`) |
| **Pita `>= 5,0 km`** | `14` pasang (`dt > 0`) | `19` pasang (`dt > 0`) |
| **Gabungan `>= 200 m` / `>= 1,0 km`** | `136` / `79` pasang | `138` / `68` pasang |

#### 3.3.2 Pembuatan Data Anomali Bertingkat (6 Tingkat Kesulitan, Rasio 1 : 1)
Pada direktori *working copy* terpisah, untuk **100% pasangan dalam-hari dengan `dt > 0`** (`366` pasang di A dan `367` pasang di B — rasio seimbang **1 : 1 Asli vs Anomali** di setiap level dan setiap pita jarak agar bebas *cherry-picking*), berkas kedua (`foto_j`) pada tiap pasangan disalin dan dimodifikasi tag `DateTimeOriginal`-nya menggunakan `ExifTool` dengan memotong jeda waktu aslinya menjadi 6 tingkat kesulitan:

| Tingkat Gangguan | Sisa Jeda Waktu | Efek Kecepatan | Contoh pada Jeda Asli 10 Menit (`60 km/jam`) | Analogi Tes Mata |
| :--- | :---: | :---: | :--- | :--- |
| **Level 1 — Sangat Halus** | **`75%`** | `1,33×` lebih cepat | Jadi `7,5 menit` (`~80 km/jam`) | Huruf paling kecil |
| **Level 2 — Halus** | **`60%`** | `1,67×` lebih cepat | Jadi `6 menit` (`~100 km/jam`) | Huruf kecil |
| **Level 3 — Ringan** | **`50%`** | `2,0×` lebih cepat | Jadi `5 menit` (`~120 km/jam`) | Huruf kecil–sedang |
| **Level 4 — Sedang** | **`40%`** | `2,5×` lebih cepat | Jadi `4 menit` (`~150 km/jam`) | Huruf sedang |
| **Level 5 — Kuat** | **`25%`** | `4,0×` lebih cepat | Jadi `2,5 menit` (`~240 km/jam`) | Huruf besar |
| **Level 6 — Ekstrem** | **`10%`** | `10,0×` lebih cepat | Jadi `1 menit` (`~600 km/jam`) | Huruf paling besar |

---

### 3.4 Perumusan Metode dan Lingkungan Pengujian

Eksperimen dijalankan pada *evaluation harness* Python mandiri (`impossible-travel-osrm-eval`) yang mengimplementasikan ekstraksi EXIF baca-saja (Pilar 1 via `ExifTool`), fungsi jarak Haversine, ekstraksi `routes[0].duration` dari endpoint OSRM lokal Docker (`http://127.0.0.1:5000`) untuk meniadakan *rate-limiting* dan variasi latensi internet, serta perhitungan ROC/AUC menggunakan `scikit-learn`.

| Peran | Metode | Rumus Skor | Satuan |
| :--- | :--- | :--- | :--- |
| **Baseline (Wasit Lama)** | Kecepatan Garis Lurus Haversine | `d_Haversine / Delta_t_EXIF` | `km/jam` |
| **Usulan (Wasit Baru)** | Rasio Durasi Rute Jalan OSRM | `t_OSRM / Delta_t_EXIF` | Tanpa satuan (*multiplier*) |
| **Pembanding Tengah (Opsional)** | Kecepatan Jarak Rute Jalan OSRM | `d_OSRM / Delta_t_EXIF` | `km/jam` |

Kasus `Delta_t <= 0 detik` ditangani seragam pada kedua metode (`skor = ∞`). Seluruh pasangan dievaluasi apa adanya dan dilaporkan baik secara menyeluruh (`Semua`) maupun dirinci per pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km`, serta gabungan `>= 200 m` dan `>= 1 km`).

---

### 3.5 Protokol Kalibrasi Setara, *Rule Freeze*, dan Evaluasi Multi-Kriteria

1. **Kalibrasi Setara di Kelompok A → *Rule Freeze*:** Kedua metode sama-sama disapu ambangnya pada `Asli A` + `Anomali A` (6 tingkat) untuk menentukan batas vonis paling tajam pada target salah tuduh rendah **`FPR <= 5%`**: menghasilkan **`X km/jam`** (Haversine) dan **`Y kali`** (OSRM). Seluruh parameter kemudian dibekukan (*Rule Freeze*) dan tidak boleh diubah setelah melihat Kelompok B.
2. **Evaluasi Dimensi 1 — Efektivitas Deteksi (pada Kelompok B Steril):**
   - Kurva ROC dan skor **AUC** (gabungan dan per tingkat gangguan `75%–10%`, serta per pita jarak).
   - ***Detection Rate* (TPR)** dan ***False Alarm Rate* (FPR)** aktual ketika batas beku `X km/jam` dan `Y kali` diterapkan pada Kelompok B.
   - **Syarat Gagal (*Falsification Condition*):** Jika pada **Kelompok B (*Held-Out Test Set*)** skor AUC rasio durasi OSRM `<=` AUC kecepatan garis lurus Haversine, atau OSRM tidak menunjukkan peningkatan *Detection Rate* pada tingkat *False Alarm* rendah dibanding Haversine (khususnya pada tingkat gangguan halus–menengah di domain perjalanan darat), maka klaim keunggulan efektivitas deteksi dinyatakan **tidak terbukti**.
3. **Evaluasi Dimensi 2 — Biaya Praktis dan *Trade-Off*:**
   - Latensi eksekusi per pasang (`ms`: median, p95, total), tingkat cakupan / kegagalan rute (*Coverage / Failure Rate*, `%`), serta jejak sumber daya (ukuran berkas `.osrm*`, RAM container Docker, ketergantungan jaringan vs Haversine *offline*).
4. **Prasyarat Integritas Sistem Pendukung (*Sanity Check*):**
   - Verifikasi hash SHA-256 100% identik pada berkas arsip asli (0 bit berubah), kepatuhan gerbang Pilar 1 (100% menolak berkas tanpa waktu EXIF valid atau GPS valid), serta pelaporan kegagalan rute eksplisit tanpa mengarang durasi/jarak.

---

## DAFTAR PUSTAKA

### A. Landasan Riset *Peer-Reviewed* Terverifikasi

Breitinger, F., Studiawan, H., & Hargreaves, C. (2025). SoK: Timeline based event reconstruction for digital forensics: Terminology, methodology, and current challenges. *Forensic Science International: Digital Investigation*, *53*, 301932. https://doi.org/10.1016/j.fsidi.2025.301932

Platt, J. C., Czerwinski, M., & Field, B. A. (2002). *PhotoTOC: Automatic Clustering for Browsing Personal Photographs* (Microsoft Research Technical Report MSR-TR-2002-17). https://www.microsoft.com/en-us/research/wp-content/uploads/2002/02/tr-2002-17.pdf

*(Daftar pustaka peer-reviewed tambahan akan ditambahkan sendiri oleh penulis setelah membaca dan memverifikasi paper primer yang relevan.)*

### B. Referensi Praktik Industri (Konteks Komparatif, Bukan Landasan Riset Utama)

United States Patent and Trademark Office. (2019). *Patent US10333944* (Deteksi *impossible travel* pada autentikasi login berbasis jarak garis lurus). https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10333944

United States Patent Application Publication. (2013). *US20130022282A1*. https://patents.google.com/patent/US20130022282A1/en

WorkOS Engineering Blog. *Impossible Travel*. https://workos.com/blog/impossible-travel
