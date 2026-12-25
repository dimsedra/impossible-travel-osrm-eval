---
title: "Telaah Kritis Paper: Usability of Forensics Tools: A User Study (Hibshi et al., 2011)"
type: literature-review
status: active
date: 2026-11-19
related_proposal: ../proposal/proposal_penelitian.md
---

# Telaah Paper Hibshi dkk. (2011) dan Implikasinya untuk ExifSense

Dokumen ini merekam hasil telaah atas artikel ilmiah karya Hanan Hibshi, Timothy Vidas, dan Lorrie Cranor berjudul *Usability of Forensics Tools: A User Study* yang terbit pada prosiding *2011 Sixth International Conference on IT Security Incident Management and IT Forensics* (`IMF`), halaman 81–91 (`https://doi.org/10.1109/IMF.2011.19`). Catatan ini mendokumentasikan bukti empiris mengenai masalah kebergunaan, beban informasi, serta kebutuhan pelaporan bagi pengguna alat forensik dengan latar belakang teknis yang beragam.

## 1. Ringkasan Inti Penelitian Hibshi dkk. (2011)

Penelitian ini menyelidiki hambatan kebergunaan (*usability*) pada perangkat lunak forensik digital melalui pendekatan gabungan wawancara pakar dan survei praktisi. Penulis terlebih dahulu melaksanakan 2 wawancara awal dan 8 wawancara terstruktur berdurasi 45–90 menit bersama pakar forensik dari kalangan penegak hukum maupun industri swasta, kemudian menguji draf kuesioner kepada 5 mahasiswa pascasarjana forensik digital sebelum menyebarkan survei utama pada konferensi internasional *High Technology Crime Investigation Association* (HTCIA) 2010 yang menghasilkan 115 tanggapan lengkap.

Hasil survei membuktikan bahwa profil pengguna alat forensik sangat heterogen dan tidak selalu berlatar belakang pemrogram. Dari 115 responden, 43% bekerja di penegakan hukum, 29% di sektor swasta, 19% di instansi pemerintah lain, dan 10% di bidang lain seperti akademisi atau konsultan. Sebanyak 26% responden memiliki latar belakang pendidikan di luar ilmu komputer, forensik komputer, maupun peradilan pidana (seperti bisnis, akuntansi, hukum, biologi, atau sejarah), 45% menyatakan tidak menguasai bahasa pemrograman apa pun, dan hanya 13% yang rutin memakai antarmuka baris perintah (*command line*) secara terus-menerus sementara 45% lainnya jarang atau tidak pernah memakainya.

Pada aspek kurva belajar, pelaporan, dan beban antarmuka, ditemukan tiga kendala mendasar. Pertama, 68% responden memilih pelatihan intensif agar mampu memakai alat yang ada dan keseluruhan responden bersikap netral cenderung tidak setuju terhadap pernyataan bahwa kurva belajar alat forensik semudah perangkat lunak perkantoran umum, sementara 24% secara eksplisit menginginkan antarmuka yang lebih mudah dipahami dengan pelatihan minimal. Kedua, dari sisi antarmuka pengguna, pakar dan responden menyoroti masalah kepadatan informasi berlebih (*information overload*) sehingga 69% responden merasa membutuhkan setidaknya dua monitor berukuran minimal 17 inci agar dapat menelaah banyak tampilan teknis sekaligus. Ketiga, proses dokumentasi dan pelaporan dinilai melelahkan oleh para pakar karena pemeriksa harus mengingat kembali langkah analisis setelah selesai menelusuri data; akibatnya 75,4% responden menandai titik penting di dalam program, 51,8% mencatat manual dengan pena dan kertas, 48,2% membuka pengolah kata di layar kedua, serta 55% menilai alat bantu perekam langkah pelaporan akan sangat berguna.

Di bagian simpulan, Hibshi dkk. menekankan bahwa praktisi lapangan umumnya berfokus mencari jawaban atas pertanyaan kasus tingkat tinggi, sedangkan alat yang ada memaksa pengguna berhadapan dengan rincian teknis tingkat rendah yang membebani. Oleh karena itu, penulis merekomendasikan rancangan perangkat lunak bertingkat yang mampu melayani pengguna pemula maupun pengguna mahir sekaligus agar kesalahpahaman akibat buruknya kebergunaan tidak memicu kesalahan penafsiran dalam kasus nyata.

## 2. Titik Temu yang Relevan dengan Skripsi ExifSense

Temuan empiris Hibshi dkk. (2011) memberikan dukungan kuat bagi perumusan masalah dan metode evaluasi ExifSense di Bab I, Bab II, dan Bab III:

1. Keragaman latar belakang teknis pembaca: Fakta bahwa hampir separuh praktisi survei (45%) tidak memahami bahasa pemrograman dan seperempat lebih (26%) berasal dari disiplin non-komputasi menegaskan bahwa alat analisis bukti digital tidak boleh mengasumsikan pengguna mampu menafsirkan kode mentah atau mengoperasikan skrip baris perintah secara mandiri. Profil ini sejalan dengan sasaran ExifSense bagi jurnalis data, pemeriksa laporan lapangan, dan pengguna non-spesialis.
2. Kepadatan informasi berlebih (*information overload*) dan kesenjangan menuju pertanyaan tingkat tinggi: Keluhan mengenai tampilan data teknis yang terlalu padat dan sulitnya menjawab pertanyaan kasus inti secara langsung mendukung argumen Bab I dan Subbab 2.2.1 mengenai beban kognitif saat membaca tabel pasangan kunci-nilai EXIF mentah.
3. Kebutuhan pelaporan terstruktur yang mudah diekspor: Temuan bahwa mayoritas pengguna masih harus mencatat manual dengan pena, kertas, atau membuka dokumen terpisah saat menyusun kesimpulan menjadi pembenaran langsung bagi fitur narasi otomatis dan berkas ekspor terstruktur pada ExifSense, sekaligus memperkuat rancangan pengujian berbasis berkas ekspor di Subbab 3.4.4.
4. Prinsip rancangan bertingkat untuk pemula dan ahli: Saran Hibshi dkk. untuk memisahkan kemudahan pakai tingkat dasar dari fitur inspeksi mendalam tercermin pada arsitektur tampilan ExifSense yang menempatkan narasi deskriptif dan peta kronologis di bagian atas serta tabel 8 kelompok tag EXIF mentah di bagian bawah.

## 3. Batas Pembeda untuk Menghindari Penyempitan Sudut Pandang (*Tunnel Vision*)

Tiga batasan utama membedakan studi Hibshi dkk. (2011) dari kontribusi yang dijalankan pada skripsi ExifSense:

1. Ranah perangkat lunak dan tahun kajian: Studi ini mengevaluasi perangkat lunak forensik disk dan sistem komputer tradisional pada tahun 2011 (seperti *FTK*, *EnCase*, *The Sleuth Kit*, dan *Autopsy*), bukan penampil metadata foto *EXIF* berbasis web peramban maupun rekonstruksi rute geospasial.
2. Metode riset deskriptif berbasis persepsi tanpa eksperimen uji tugas terkendali: Hibshi dkk. mengumpulkan data opini melalui wawancara dan survei konferensi, sehingga belum mengukur secara kuantitatif dampak perbaikan penyajian laporan terhadap waktu penyelesaian tugas (*Time-on-Task*), ketepatan inferensi (*Analytical Accuracy*), dan skor beban kognitif (`NASA-TLX`).
3. Tidak merancang mekanisme pembangkitan teks atau algoritma garis waktu: Makalah ini mengidentifikasi kebutuhan perbaikan antarmuka dan pelaporan secara umum, sedangkan ExifSense merancang dan menguji implementasi konkret berupa *template-based NLG* dwibahasa dan rekonstruksi timeline spasio-temporal berjarak ganda.
