---
title: "Telaah Kritis Paper: SoK: Timeline based event reconstruction for digital forensics (Breitinger et al., 2025)"
type: literature-review
status: active
date: 2026-11-19
related_proposal: ../proposal/proposal_penelitian.md
---

# Telaah Paper Breitinger dkk. (2025) dan Implikasinya untuk ExifSense

Dokumen ini merekam hasil telaah atas artikel ilmiah pemetaan pengetahuan (*Systematization of Knowledge* atau `SoK`) karya Frank Breitinger, Hudan Studiawan, dan Chris Hargreaves berjudul *SoK: Timeline based event reconstruction for digital forensics: Terminology, methodology, and current challenges* (*Forensic Science International: Digital Investigation*, 2025, Vol. 53, 301932, `https://doi.org/10.1016/j.fsidi.2025.301932`). Catatan ini disusun sebagai landasan konseptual untuk menyelaraskan batasan interpretasi, pelaporan data hilang, serta argumen penolakan ketergantungan pada model bahasa generatif di dalam naskah proposal ExifSense.

## 1. Ringkasan Inti Penelitian Breitinger dkk. (2025)

Penelitian ini memetakan ulang istilah, metodologi, dan tantangan terbuka pada rekonstruksi peristiwa berbasis garis waktu (*timeline-based event reconstruction* atau `TER`) dalam forensik digital. Penulis menyoroti bahwa riset terdahulu sering terpecah ke topik sempit seperti pembuatan lini masa super atau pendeteksian manipulasi stempel waktu tanpa kerangka pemersatu yang konsisten. Untuk menyatukan istilah dan mengorganisasi tantangan tersebut, penulis menyusun model konseptual empat kuadran bernama `TER-Model` yang membagi proses menjadi ruang realitas (*Reality space*) pada kuadran Q1 dan Q2 serta ruang rekonstruksi (*Reconstruction space*) pada kuadran Q3 dan Q4, lalu melakukan tinjauan pustaka terstruktur dari sekitar 200 kandidat artikel ilmiah.

Pada ruang realitas, kuadran Q1 mencakup rentang waktu terjadinya peristiwa utama beserta sub-peristiwanya, sedangkan kuadran Q2 mencakup selang pasca-peristiwa ketika jejak digital dapat bercampur, tertimpa, atau hilang sebelum sempat diamankan. Pada ruang rekonstruksi, kuadran Q3 memodelkan penyusunan garis waktu di mana setiap entri didefinisikan secara formal sebagai rangkap tiga `(t, S, C)`, yaitu cap waktu ternormalisasi (`t`), lokasi sumber data (`S`), dan konteks arti kolom waktu tersebut (`C`). Penulis menegaskan bahwa entri garis waktu merupakan data mentah hasil penguraian artefak dan tidak boleh disamakan begitu saja dengan peristiwa sesungguhnya (*inferred event*), sebab penyimpulan peristiwa beserta pengujian hipotesisnya berada pada kuadran Q4 yang selalu mengandung ketidakpastian.

Dari pemetaan literatur tersebut, penulis merumuskan tujuh celah penelitian terbuka (*Research Gap 1* hingga *Research Gap 7*). Beberapa celah yang paling krusial meliputi minimnya riset untuk menentukan apakah ketiadaan data terjadi akibat konfigurasi perangkat, manipulasi, atau sekadar berjalannya waktu (`Research Gap 3`), dominasi tampilan garis waktu berupa daftar teks kronologis datar yang membebani pemeriksa saat volume data membesar (`Research Gap 5` serta Subbab 9.3), dan belum adanya pemisahan tegas antara nilai cap waktu sebagai fakta terekstrak dengan kesimpulan peristiwa sebagai hipotesis kerja (`Research Gap 7`). Selain itu, pada Subbab 6.3.2 dan Subbab 9.4, penulis mengingatkan bahwa alat yang bekerja seperti kotak hitam (*black-box*) maupun penggunaan model bahasa besar generatif (*Large Language Models* atau `LLMs`) berisiko mengaburkan batas fakta dan tafsir serta menimbulkan karangan fakta (*hallucination*) ketika menjawab pertanyaan pemeriksa.

## 2. Titik Temu yang Relevan dengan Skripsi ExifSense

Pemetaan tantangan pada makalah Breitinger dkk. (2025) bersentuhan langsung dengan hampir seluruh keputusan desain ExifSense di Bab I, Bab II, dan Bab III proposal:

1. Pemisahan tegas antara fakta data dan kesimpulan tafsir (`Research Gap 7` dan Subbab 6.3.2): Penulis secara eksplisit meminta kolaborasi ilmuwan forensik dan perancang pengalaman pengguna (`UX experts`) agar antarmuka alat tidak mencampuradukkan fakta cap waktu yang terekstrak dengan tafsir kesimpulan atau melebih-lebihkan kepastian bukti. Prinsip ini mendasari komitmen ExifSense untuk menjaga kalimat narasi tetap deskriptif-netral tanpa menjatuhkan vonis manipulasi atau keaslian hukum.
2. Pengungkapan jujur atas metadata yang hilang (`Research Gap 3` dan Subbab 7.1): Breitinger dkk. mengakui bahwa ketidakadaan artefak atau ketidaksesuaian waktu sulit dipastikan penyebab tunggalnya antara salah konfigurasi sistem, gangguan lingkungan, penghapusan disengaja, atau berjalannya waktu. Temuan ini menjadi pijakan ilmiah bagi ExifSense untuk melaporkan kekosongan GPS, waktu, perangkat, maupun keberadaan tag `Software` penyunting secara netral dan faktual.
3. Keterbatasan garis waktu datar dan keharusan penelusuran balik ke bukti mentah (Subbab 9.3, Subbab 9.4, dan `Research Gap 5`): Lini masa yang hanya berupa deretan teks kronologis datar membebani pembaca, sementara peringkasan tingkat tinggi tetap wajib menyediakan jalur balik menuju entri data mentah demi menjaga keterlacakan sumber (*provenance*). Pola ini selaras dengan rancangan dua lapisan ExifSense yang menggabungkan narasi kronologis di atas dengan tabel delapan kelompok tag EXIF mentah di bawahnya.
4. Risiko kotak hitam dan halusinasi `LLM` pada analisis bukti (Subbab 6.3.2 dan Subbab 9.4): Peringatan bahwa model bahasa generatif berisiko berhalusinasi saat menjawab pertanyaan penyidik serta bahwa alat yang tertutup (*black-box*) merusak kepercayaan terhadap proses penanganan artefak memperkuat alasan ExifSense memilih pembangkitan teks berbasis templat aturan tetap (*template-based NLG*) yang deterministik dan transparan.
5. Normalisasi waktu dan representasi `(t, S, C)` lintas berkas (Subbab 4.3.1 dan Subbab 6.3.1): Penekanan pada perbedaan zona waktu lokal terhadap `UTC` serta pentingnya menyertakan konteks sumber tag mendukung rancangan ExifSense yang menormalisasi penanda waktu lokal/`UTC` dan membedakan sumber tag `DateTimeOriginal`, `CreateDate`, hingga waktu berkas sistem pada rekonstruksi kronologi `O(N)`.

## 3. Batas Pembeda untuk Menghindari Penyempitan Sudut Pandang (*Tunnel Vision*)

Meskipun sangat kuat sebagai payung kerangka garis waktu forensik digital, batas cakupan makalah Breitinger dkk. (2025) perlu dijaga agar tetap proporsional dalam naskah skripsi:

1. Cakupan umum sistem komputer, bukan metadata citra EXIF: Artikel `SoK` ini membahas artefak forensik digital secara luas seperti log sistem operasi, registri Windows, sistem berkas, dan layanan awan, sehingga tidak membahas spesifikasi struktur biner EXIF, validasi *magic-byte* 7 format foto, maupun pemrosesan peramban tanpa unggah (*client-side zero-upload*).
2. Fokus teoretis tanpa komputasi geospasial dan perutean jalan: Kerangka `TER-Model` memusatkan perhatian pada dimensi waktu (`t`), sumber (`S`), dan konteks (`C`), tetapi tidak memodelkan perpindahan spasial antar-koordinat GPS ataupun pemisahan jarak garis lurus Haversine terhadap rute jalan raya `OSRM`.
3. Tidak melakukan eksperimen perbandingan kebergunaan terhadap pengguna non-spesialis: Karya ini berupa pemetaan pengetahuan dan agenda riset teoretis sehingga belum menguji secara empiris efek penyajian narasi terhadap akurasi inferensi dan beban kognitif pembaca, yakni celah evaluasi yang justru diuji oleh ExifSense pada Subbab 3.4.4.
