# PROPOSAL PENELITIAN

**Penerapan Template-Based NLG dan Rekonstruksi Timeline Spasio-Temporal Berbasis Web Client-Side untuk Analisis Metadata Citra Digital**

## BAB I PENDAHULUAN

### 1.1 Latar Belakang Masalah

Perkembangan perangkat akuisisi citra digital seperti ponsel pintar dan kamera portabel menjadikan foto digital bukan sekadar kumpulan piksel visual, melainkan juga wadah data terstruktur yang melekat pada berkas gambar itu sendiri. Pada berkas foto primer yang berasal langsung dari kamera, ponsel, kartu memori, dokumentasi lapangan, arsip riset, maupun pengiriman dokumen tanpa kompresi, citra menyimpan metadata *Exchangeable Image File Format* (EXIF) yang merekam konteks perekaman secara otomatis, mulai dari waktu pengambilan (`DateTimeOriginal`), koordinat lokasi satelit (GPS), hingga identitas perangkat keras dan parameter optik kamera (Zheng et al., 2023; `[placeholder rujukan: karakteristik dan pemanfaatan metadata EXIF pada berkas foto primer]`). Penelitian ini secara khusus berfokus pada pemrosesan berkas foto primer yang masih menyimpan metadata tersebut, di luar skenario foto yang diunduh ulang dari media sosial atau aplikasi pesan yang telah menghapus blok EXIF secara otomatis.

Walaupun data di dalam gambar tersebut sangat kaya untuk menelusuri konteks dokumentasi, sebagian besar alat pemroses dan penampil metadata EXIF berbasis web yang tersedia saat ini masih berhenti pada tahap ekstraksi mentah dengan tiga keterbatasan mendasar. Pertama, banyak layanan web mengharuskan pengguna mengunggah berkas foto ke peladen eksternal untuk diproses, sehingga menimbulkan risiko kebocoran privasi apabila citra mengandung koordinat lokasi sensitif atau dokumentasi yang belum dipublikasikan (`[placeholder rujukan: perbandingan arsitektur unggah server vs pemrosesan client-side pada alat penampil EXIF web]`). Kedua, mayoritas alat eksisting dirancang untuk memproses satu citra secara terpisah tanpa menghubungkan keterkaitan antar-berkas dalam satu rangkaian kejadian. Ketiga, hasil ekstraksi umumnya berhenti pada daftar tabel kode tag teknis dan angka numerik mentah tanpa pengolahan kontekstual.

Keterbatasan penyajian tersebut bukan sekadar persoalan tampilan antarmuka, melainkan kesenjangan antara representasi data mesin dan penalaran manusia (*semantic gap*) yang berulang saat pengguna non-spesialis berhadapan dengan keluaran teknis mentah (Näslund, 2024; `[placeholder rujukan: studi HCI atau beban pemahaman pengguna non-spesialis terhadap data teknis/metadata mentah]`). Merujuk pada teori beban kognitif (*Cognitive Load Theory*), penyajian puluhan baris atribut teknis mentah tanpa pengelompokan dan sintesis memaksa kapasitas memori kerja pembaca habis untuk menerjemahkan arti setiap tag secara manual sebelum sempat memahami pola inti dari gambar yang diperiksa (Sweller, 1988; Borges et al., 2022). Gejala beban penyajian ini juga tercermin secara empiris dalam studi pengguna terhadap alat penelaahan artefak digital oleh Hibshi et al. (2011), di mana 45 persen responden tidak menguasai bahasa pemrograman dan 26 persen berasal dari disiplin non-komputasi; pengguna yang sebenarnya mencari jawaban tingkat tinggi justru mengalami kepadatan informasi berlebih (*information overload*) hingga 69 persen membutuhkan setidaknya dua monitor dan sebagian besar masih harus mencatat ulang secara manual saat menyusun ringkasan.

Celah pemrosesan tersebut semakin nyata ketika pengguna harus menelaah sekumpulan citra digital yang berasal dari satu rangkaian peristiwa. Karena alat eksisting hanya membaca berkas satu per satu secara terisolasi, pengguna tidak dapat langsung melihat urutan kronologis lintas berkas, mendeteksi pergantian perangkat di tengah rangkaian, ataupun menangkap konteks geografis dari setiap titik pemotretan. Di sisi lain, koordinat lintang dan bujur dalam bentuk angka desimal mentah belum memberi gambaran nama wilayah atau jalan yang bermakna bagi manusia. Selain itu, menghitung perpindahan antar-titik foto melalui garis lurus geometris saja berisiko menimbulkan kesalahan penafsiran apabila pembaca menyamakan jarak lurus antar-koordinat di permukaan bumi dengan jarak tempuh fisik pada jaringan jalan raya saat menilai kewajaran waktu perpindahan (`[placeholder rujukan: selisih jarak garis lurus Haversine dibanding jarak jaringan jalan raya]`).

Untuk mengatasi celah tersebut, dibutuhkan metode pemrosesan metadata baru yang tidak berhenti pada pembacaan tag, melainkan menyintesis isi metadata tunggal maupun rangkaian lintas foto menjadi keluaran bahasa manusia yang terstruktur, jujur melaporkan kelengkapan maupun kekosongan data (*completeness disclosure*), serta tetap menjaga keutuhan berkas asli secara baca-saja (*read-only*). Pemanfaatan model bahasa generatif probabilistik seperti *Large Language Model* (LLM) untuk menerjemahkan metadata berisiko memunculkan karangan fakta yang tidak bersumber dari data (*hallucination*) (Breitinger et al., 2025) serta menghasilkan kalimat yang berubah-ubah untuk masukan yang sama. Sebaliknya, pendekatan pembangkitan teks berbasis templat aturan tetap (*template-based Natural Language Generation* / NLG) memetakan hasil pemrosesan logika dan perhitungan langsung ke dalam struktur kalimat yang terkendali, netral, dapat ditelusuri kembali ke tag sumbernya, dan selalu menghasilkan keluaran identik untuk masukan yang sama (*deterministic*) (Reiter & Dale, 2000). Karena sifatnya yang ringan dan tidak membutuhkan komputasi model berskala besar, seluruh alur pemrosesan ini dapat berjalan sepenuhnya secara lokal di peramban pengguna (*client-side*) tanpa mengunggah gambar ke peladen pihak ketiga.

Berdasarkan celah pada alat eksisting tersebut, penelitian ini mengajukan pendekatan metodologis baru dalam memproses dan menyintesis metadata yang tertanam di dalam citra digital secara *client-side* dengan menggabungkan ekstraksi baca-saja, *template-based NLG* deterministik, rekonstruksi timeline spasio-temporal lintas berkas, serta pemodelan jarak ganda (garis lurus dan estimasi rute jalan). Fokus utama penelitian terletak pada perancangan alur pemrosesan tersebut beserta evaluasi empiris keandalan teknis dan efektivitas pemahamannya ketika dibandingkan secara langsung dengan keluaran alat penampil EXIF web konvensional.

### 1.2 Rumusan Masalah

Berdasarkan latar belakang masalah di atas, rumusan masalah dalam penelitian ini disusun sebagai berikut:

1. Bagaimana merancang dan menerapkan metode pemrosesan metadata berbasis *template-based NLG* secara lokal di lingkungan web *client-side* untuk menyintesis isi dan kelengkapan metadata citra digital menjadi narasi deskriptif tanpa pengunggahan berkas ke peladen eksternal?
2. Bagaimana memodelkan rekonstruksi timeline spasio-temporal dari sekumpulan citra digital agar mampu menyusun urutan kronologi lintas berkas beserta konteks lokasi geografis dan pemisahan antara jarak perpindahan garis lurus dan estimasi rute jalan?
3. Bagaimana tingkat keandalan dan efektivitas metode pemrosesan yang diusulkan ketika dievaluasi secara empiris ditinjau dari aspek pemrosesan baca-saja tanpa mengubah berkas asli, ketepatan komputasi dan kebenaran fakta narasi, serta kemudahan pemahaman dan beban kognitif pengguna dibandingkan keluaran penampil EXIF web konvensional?

### 1.3 Tujuan Penelitian

Selaras dengan rumusan masalah yang telah ditetapkan, tujuan yang ingin dicapai melalui penelitian ini adalah sebagai berikut:

1. Merancang dan menerapkan pendekatan *template-based NLG* yang berjalan secara lokal di peramban pengguna (*client-side*) tanpa pengunggahan berkas ke peladen eksternal untuk menerjemahkan metadata dan kelengkapan informasinya ke dalam laporan naratif terstruktur.
2. Mengembangkan model rekonstruksi timeline spasio-temporal multi-citra untuk mengurutkan kronologi lintas berkas, menghadirkan konteks lokasi geografis, serta memisahkan jarak perpindahan garis lurus dari perkiraan jarak rute jalan raya secara transparan.
3. Mengevaluasi secara empiris keandalan dan efektivitas metode pemrosesan yang dikembangkan mencakup keamanan pemrosesan baca-saja terhadap berkas asli, ketepatan komponen perhitungan dan fakta narasi beserta kondisi luring, serta perbandingan pemahaman dan beban kognitif pengguna terhadap keluaran penampil EXIF web konvensional.

### 1.4 Batasan Masalah

Agar kajian penelitian tetap terarah dan terukur, ruang lingkup penelitian dibatasi oleh ketentuan-ketentuan berikut:

1. Objek pemrosesan dibatasi pada berkas citra digital primer yang masih menyimpan metadata EXIF (di luar citra hasil kompresi ulang media sosial atau aplikasi pesan yang telah menghapus blok EXIF). Ruang lingkup berfokus pada ekstraksi, korelasi, dan sintesis metadata serta properti berkas, dan tidak mencakup teknik forensik tingkat piksel (seperti *Error Level Analysis*, analisis derau sensor, watermarking, atau deteksi pemalsuan visual *deepfake*).
2. Sistem dirancang beroperasi secara baca-saja (*read-only*) tanpa mengubah berkas gambar asli, dengan pemrosesan aset berjalan secara lokal di perangkat pengguna dan pengayaan layanan peta daring sebagai komponen opsional yang dapat turun secara deterministik ke data numerik apabila koneksi atau akses jalan tidak tersedia.
3. Pembentukan teks laporan mengandalkan templat aturan tetap yang bersifat deterministik tanpa kecerdasan buatan generatif probabilistik, serta hanya menyajikan fakta isi dan kelengkapan metadata secara objektif tanpa mengeluarkan vonis keaslian citra secara mutlak.
4. Evaluasi pemrosesan baca-saja, akurasi komponen komputasi, dan kebenaran fakta narasi dilaksanakan pada himpunan data citra ber-EXIF terkendali melalui salinan kerja, sedangkan evaluasi pemahaman pengguna dilakukan melalui perbandingan langsung terhadap keluaran penampil EXIF web konvensional; rincian format citra, batas pemrosesan sesi, instrumen uji, dan protokol evaluasi diuraikan secara terperinci pada Bab III.

### 1.5 Manfaat Penelitian

Penelitian ini diharapkan memberikan kontribusi teoretis maupun praktis sebagai berikut:

1. Manfaat Teoritis: Memberikan kontribusi metodologis pada bidang pemrosesan metadata citra digital dan interaksi manusia-komputer melalui penggabungan *template-based NLG* yang deterministik dengan pemodelan timeline spasio-temporal berjarak ganda untuk menjembatani kesenjangan pemahaman data teknis mentah serta menekan beban kognitif pembaca.
2. Manfaat Praktis: Menghasilkan rancangan dan implementasi alat pemroses metadata citra berbasis web *client-side* yang menjaga privasi berkas pengguna tanpa unggahan ke server luar, serta membantu jurnalis data, pemeriksa laporan lapangan, dan pengguna non-spesialis menelaah kelengkapan data, riwayat penyuntingan, maupun kronologi perjalanan sekumpulan foto secara lebih cepat dan informatif dibandingkan penampil EXIF web konvensional.

## BAB II LANDASAN TEORI DAN TINJAUAN PUSTAKA

### 2.1 Pemrosesan Metadata Citra Digital dan Integritas Berkas

#### 2.1.1 Konsep Dasar Pemrosesan Metadata dan Pembacaan Baca-Saja

Setiap citra digital yang direkam oleh kamera maupun ponsel pintar tidak hanya menyimpan susunan piksel visual, melainkan juga data terstruktur pelengkap yang melekat pada berkas gambar itu sendiri (metadata citra digital). Pada berkas foto primer, pencatatan waktu pengambilan, merek dan tipe perangkat, parameter optik, hingga koordinat lokasi membentuk informasi kontekstual (*metadata as data intelligence*) yang menjelaskan kapan, di mana, dan dengan perangkat apa suatu citra dihasilkan (Greenberg et al., 2023). Agar hasil pemrosesan atas data pelengkap ini dapat dipercaya secara metodologis, tahapan pembacaan berkas wajib dijalankan secara baca-saja (*read-only*) tanpa menulis ulang atau mengubah satu bit pun dari berkas asli selama proses berjalan (Kent et al., 2006).

Penerapan prinsip pemrosesan baca-saja tersebut diverifikasi melalui perhitungan sidik jari matematis yang unik terhadap keseluruhan isi bita berkas menggunakan fungsi ringkas satu arah (*cryptographic hashing*) seperti algoritma SHA-256 dan SHA-1. Apabila satu bit saja di dalam gambar atau metadatanya berubah selama pemrosesan, nilai sidik jari matematis yang dihasilkan akan berubah secara total sehingga keutuhan berkas sebelum dan sesudah pembacaan dapat dibuktikan secara objektif (Kent et al., 2006). Selain menjaga keutuhan bita berkas, aspek privasi pengguna juga menuntut agar seluruh pembacaan metadata dan perhitungan sidik jari dijalankan secara lokal langsung di peramban pengguna (*client-side zero-upload*), sehingga berkas citra primer tidak perlu dikirim ke peladen eksternal yang berisiko menyimpan salinan maupun membocorkan informasi sensitif pengguna (Kumar et al., 2025).

#### 2.1.2 Struktur Metadata EXIF dan Deteksi Tipe Berkas

Standar Exchangeable Image File Format (*EXIF*) menetapkan spesifikasi penyimpanan metadata terstruktur yang disematkan ke dalam berkas gambar oleh kamera digital maupun ponsel pintar (Zheng et al., 2023; `[rujukan standar resmi EXIF perlu ditambahkan — Web: "CIPA DC-008 Exif specification PDF"]`). Informasi tersebut tertanam di bagian header berkas citra dan mencakup kelompok data identitas berkas (*Image*), parameter perangkat keras serta pengaturan optik kamera (*Camera*), penanda waktu perekaman (*DateTime*), hingga informasi geografis (*GPS*). Ekstraksi fitur metadata terstruktur ini membantu pemetaan profil perangkat keras kamera yang menghasilkan sebuah citra, meskipun keandalannya sangat bergantung pada kelengkapan tag yang masih tersimpan di dalam berkas (Bahreisy et al., 2025; Yang et al., 2026).

Dalam analisis berkas lintas format, mengandalkan akhiran nama berkas (*file extension*) seperti `.jpg` atau `.png` semata sering kali menyesatkan karena nama berkas dapat diganti secara manual oleh pengguna atau diubah saat pengiriman pesan. Oleh karena itu, pemeriksaan keabsahan tipe berkas dilakukan melalui pembacaan susunan bita tetap pada awal isi berkas (*magic-byte signature*) yang mencerminkan struktur biner sesungguhnya sebelum proses penguraian metadata dijalankan (`[rujukan magic-byte berkas citra perlu ditambahkan — Consensus: "Is file signature magic byte verification more reliable than file extension for digital forensics image identification?" | Elicit: "file signature magic number detection digital forensics JPEG PNG file header"]`). Dengan memvalidasi pola biner awal tersebut secara konsisten pada tujuh format citra umum, yakni JPEG, PNG, GIF, WEBP, TIFF, Canon RAW CR2, dan HEIC/HEIF, sistem analisis mampu mendeteksi ketidaksesuaian antara ekstensi nama berkas dengan isi binernya sekaligus mencegah kegagalan penguraian pada berkas yang rusak.

#### 2.1.3 Mutabilitas Metadata, Anomali Kronologis, dan Batas Interpretasi

Karakteristik mendasar dari metadata EXIF adalah sifatnya yang mudah diubah, ditulis ulang, maupun dihapus seluruhnya (*metadata mutability*). Berbagai platform media sosial dan aplikasi pesan instan secara rutin menghapus blok EXIF untuk menghemat lebar pita jaringan serta melindungi privasi pengguna, sementara perangkat lunak penyunting gambar maupun alat penghapus metadata sengaja mengizinkan pemangkasan atau penulisan ulang tag (Böhme & Kirchner, 2013; Bahreisy et al., 2025). Di samping intervensi penyuntingan, ketidakakuratan waktu juga kerap muncul secara tidak disengaja akibat jam sistem kamera yang tidak tersinkronisasi dengan zona waktu lokal maupun penyetelan waktu perangkat yang tertinggal (Thomee et al., 2014).

Karena adanya faktor mutabilitas dan kesalahan konfigurasi jam perangkat tersebut, ketidaksesuaian antarpenanda waktu seperti perbedaan antara waktu pengambilan gambar asli (*DateTimeOriginal*), waktu pemodifikasian (*ModifyDate*), dan waktu berkas sistem tidak dapat langsung divonis sebagai bukti pemalsuan yang disengaja. Temuan seperti lompatan waktu mundur atau ketidakcocokan antarcap waktu diperlakukan sebagai sinyal penanda yang memerlukan peninjauan lanjutan secara manusiawi, bukan putusan keaslian hukum (Prasoon et al., 2025; Vanini et al., 2025). Hal ini diperkuat oleh pemetaan tantangan rekonstruksi garis waktu oleh Breitinger et al. (2025), yang menegaskan bahwa ketiadaan artefak maupun ketidaksesuaian stempel waktu sering sulit dibedakan penyebabnya antara pengaturan sistem, gangguan lingkungan, penghapusan disengaja, atau sekadar berjalannya waktu, sehingga antarmuka alat wajib memisahkan secara tegas nilai cap waktu sebagai fakta terekstrak dari kesimpulan peristiwa sebagai hipotesis kerja. Pendekatan pencatatan deskriptif yang hanya memaparkan fakta isi tag dan ketidaksesuaian yang teramati tanpa mengeluarkan vonis keaslian ini menjaga kejujuran analitis sistem tanpa melebih-lebihkan kepastian bukti yang hanya bersumber dari lapisan metadata (Böhme & Kirchner, 2013; Breitinger et al., 2025).

### 2.2 Kesenjangan Semantik, Teori Beban Kognitif, dan Template-Based NLG

#### 2.2.1 Kesenjangan Semantik pada Representasi Data Mentah

Sebagian besar perangkat lunak penampil metadata mengekspresikan hasil pembacaan berkas dalam bentuk tabel pasangan kunci dan nilai mentah (*raw key-value pairs*), misalnya `ExposureTime: 0.008`, `FNumber: 1.8`, atau `GPSLatitude: 55.953251`. Bagi pembaca non-spesialis seperti jurnalis data, pemeriksa laporan lapangan, maupun pengguna umum, angka teknis tersebut memicu kesenjangan pemaknaan (*semantic gap*) karena nilai teknis yang terpisah-pisah belum menjelaskan peristiwa, kondisi pencahayaan, ataupun konteks pergerakan di balik pengambilan gambar (Näslund, 2024). Penyajian data yang berhenti pada daftar atribut terisolasi memaksa pembaca menerjemahkan arti setiap tag secara manual sebelum dapat menarik makna utuh dari sekumpulan foto (Borges et al., 2022). Kondisi ini sejalan dengan temuan studi pengguna oleh Hibshi et al. (2011) terhadap 115 praktisi alat forensik, di mana 45 persen responden tidak memiliki latar belakang pemrograman dan 26 persen berasal dari disiplin non-komputasi, sehingga pengguna kerap mengalami kepadatan informasi berlebih (*information overload*), kesulitan menjembatani rincian teknis ke pertanyaan kasus tingkat tinggi, serta beban pelaporan manual.

Upaya menjembatani kesenjangan pemaknaan antara sinyal visual atau teknis kamera dan bahasa manusia juga dikaji pada riset pemodelan asosiasi lintas modal yang menghubungkan metadata kamera dengan deskripsi kontekstual (Zheng et al., 2023). Namun, untuk kebutuhan inspeksi berkas yang menuntut transparansi dan ketertelusuran nilai sumber secara langsung, pembaca perlu melihat keterkaitan antara angka EXIF asli dan penafsiran bahasa alami yang konsisten agar tidak terjadi salah tafsir atas makna setiap tag (Näslund, 2024). Pemetaan pengetahuan rekonstruksi garis waktu oleh Breitinger et al. (2025) juga menyoroti bahwa keluaran lini masa yang masih berupa daftar teks kronologis datar membebani pemeriksa, sekaligus menegaskan pentingnya menjaga agar ringkasan tingkat tinggi tetap dapat ditelusuri kembali ke entri data mentah tingkat rendah (*provenance*). Oleh karena itu, perancangan lapisan penerjemahan dari tabel data terstruktur menuju paparan kalimat kontekstual yang tetap berdampingan dengan tabel tag mentah serta mengakomodasi tingkat keahlian pengguna pemula maupun lanjut menjadi komponen penting dalam analisis metadata berorientasi pengguna (Hibshi et al., 2011; Breitinger et al., 2025).

#### 2.2.2 Pondasi Cognitive Load Theory dan Dual-Coding

Dari sudut pandang psikologi kognitif, kapasitas memori kerja manusia dalam mengolah potongan informasi baru dalam satu waktu sangatlah terbatas. Teori beban kognitif (*Cognitive Load Theory*) membedakan beban pemrosesan informasi menjadi beban bawaan materi yang dipelajari (*intrinsic load*), beban tambahan yang muncul akibat cara penyajian yang rumit (*extraneous load*), serta beban produktif untuk membentuk pemahaman utuh (*germane load*) (Sweller, 1988). Ketika penampil EXIF melempar puluhan baris atribut mentah beserta koordinat desimal tanpa pengelompokan maupun ringkasan kontekstual, memori kerja pengguna habis terserap oleh beban penyajian yang tidak perlu sebelum sempat memahami pola kronologi atau anomali di dalam gambar (Fox & Rey, 2024).

Untuk menekan beban penyajian tambahan tersebut, teori pengkodean ganda (*Dual-Coding Theory*) menjelaskan bahwa memori manusia memproses informasi melalui dua saluran kognitif terpisah namun saling melengkapi, yakni saluran verbal untuk kata atau narasi dan saluran visual untuk citra atau peta spasial (Paivio, 1971; Clark & Paivio, 1991). Ketika penjelasan kalimat terstruktur (*narrative text*) mengenai kronologi perjalanan disajikan berdampingan dengan pemetaan titik koordinat interaktif (*spatial map*), pengguna tidak perlu melakukan konversi mental antara angka desimal lintang-bujur dan lokasi geografis secara terpisah. Penggabungan saluran verbal dan visual secara bersamaan terbukti mendukung keterbacaan informasi kompleks sekaligus mempercepat pemahaman pola (Borges et al., 2022; Clark & Paivio, 1991).

#### 2.2.3 Template-Based NLG Berbasis Aturan vs Model Generatif Probabilistik

Pembangkitan bahasa alami (*Natural Language Generation* / NLG) secara klasik disusun melalui arsitektur tiga tahap yang meliputi penentuan isi dan urutan pesan (*document planning*), penggabungan konsep dan pemilihan kata (*microplanning*), serta penyusunan kalimat akhir yang gramatikal (*realization*) (Reiter & Dale, 2000). Dalam pendekatan pembangkitan teks berbasis templat dan aturan deterministik (*rule-based template-based NLG*), setiap fragmen kalimat dipetakan secara eksplisit ke bidang data terverifikasi dan kondisi logika tertentu sehingga masukan metadata yang identik selalu menghasilkan uraian kalimat yang sama persis (*deterministic and reproducible*) serta bebas dari risiko karangan fiktif (*zero hallucination*).

Sebaliknya, pendekatan model bahasa besar generatif berbasis peluang (*probabilistic Large Language Models*) menghasilkan kalimat dengan memprediksi kemunculan kata berikutnya secara statistik. Walaupun luwes dalam gaya bahasa, penggunaan model generatif probabilistik berisiko menyisipkan karangan fakta yang tidak bersumber langsung dari data bukti ketika menjawab pertanyaan analisis (*hallucination*), sementara cara kerja alat yang tertutup (*black-box*) dapat mengaburkan bagaimana artefak ditangani dan memicu salah tafsir (Breitinger et al., 2025), di samping membutuhkan sumber daya komputasi eksternal yang mengorbankan privasi lokal berkas. Untuk aplikasi analisis metadata yang menuntut ketepatan faktual tinggi dan eksekusi murni di peramban pengguna, *template-based NLG* berbasis aturan menawarkan keseimbangan paling aman antara keterbacaan manusia dan akuntabilitas data sumber (Reiter & Dale, 2000).

### 2.3 Rekonstruksi Timeline Spasio-Temporal dan Komputasi Geospasial

#### 2.3.1 Pemodelan Kronologi Lintas Berkas dan Kompleksitas Linear

Pemeriksaan foto secara individual satu per satu tidak memadai ketika pengguna menghadapi sekumpulan dokumentasi dari suatu perjalanan atau peristiwa lapangan karena relasi urutan waktu antarberkas menjadi terputus. Analisis data berbasis waktu lintas berkas (*time-based cross-reference analysis*) menuntut penyusunan ulang jejak waktu seluruh foto menjadi satu garis waktu terurut (*chronological timeline*) agar hubungan antarperistiwa, selang waktu henti, maupun ketidakkonsistenan urutan dapat terlihat dalam satu pandangan utuh (Ding & Zou, 2011; Vanini et al., 2025). Merujuk pada pemodelan rekonstruksi garis waktu oleh Breitinger et al. (2025), setiap entri garis waktu direpresentasikan sebagai kombinasi cap waktu ternormalisasi, lokasi sumber data, dan konteks arti kolomnya `(t, S, C)` agar tidak dicampuradukkan langsung dengan kesimpulan peristiwa, sekaligus menormalisasi perbedaan waktu lokal terhadap UTC. Dalam penyusunan garis waktu foto pada penelitian ini, setiap foto direpresentasikan sebagai simpul peristiwa yang memiliki cap waktu primer terverifikasi beserta posisi geografis apabila tersedia.

Dari sisi efisiensi algoritma di lingkungan peramban yang memiliki batas memori per tab, pemrosesan peristiwa dan selang waktu lintas foto dirancang berjalan melalui pengurutan awal cap waktu yang diikuti oleh satu lintasan pembacaan berurutan dengan kompleksitas waktu linear terhadap jumlah berkas (*O(N) single-pass traversal*). Pada lintasan tunggal ini, sistem menghitung selang waktu antarberkas bersebelahan, mencatat jarak perpindahan antar-titik koordinat, serta mengenali pergantian perangkat di sepanjang garis waktu secara ringan tanpa memerlukan operasi perbandingan berpasangan kuadratik yang memberatkan pemrosesan batch di sisi klien.

#### 2.3.2 Formula Haversine sebagai Pengukur Jarak Garis Lurus

Ketika sepasang foto dalam garis waktu sama-sama menyimpan tag koordinat lintang dan bujur, perpindahan spasial paling dasar diukur sebagai jarak garis lurus di permukaan bola bumi menggunakan formula Haversine. Secara matematis, formula Haversine menghitung jarak lengkung lingkaran besar (*great-circle distance*) antara dua titik koordinat geografis $(\phi_1, \lambda_1)$ dan $(\phi_2, \lambda_2)$ pada radius rata-rata bumi $R$ (sekitar 6.371 km) melalui persamaan berikut:

$$
d = 2 R \arcsin\left(\sqrt{\sin^2\left(\frac{\phi_2 - \phi_1}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\lambda_2 - \lambda_1}{2}\right)}\right)
$$

Formula Haversine menghindari kehilangan presisi numerik pada jarak pendek yang sering terjadi pada rumus kosinus bola standar, sehingga tetap akurat sekaligus ringan dijalankan secara deterministik di peramban sebagai acuan jarak garis lurus (*as-the-crow-flies*) tanpa ketergantungan jaringan (`[rujukan formula Haversine perlu ditambahkan — Consensus: "Is the Haversine formula numerically more stable than spherical law of cosines for short distances?" | Elicit: "Haversine formula great circle distance numerical stability short distance"]`). Karena fungsi perhitungan Haversine pada penelitian ini ditulis langsung di dalam mesin inti tanpa memakai pustaka geospasial tambahan pada aplikasi produksi, kebenaran implementasi matematisnya diverifikasi terhadap skrip referensi independen pada tahap pengujian sistem.

#### 2.3.3 Reverse Geocoding OpenStreetMap, Mesin Perutean OSRM, dan Paradigma Jarak Ganda

Koordinat desimal seperti `-6.3065, 106.7564` belum memberi informasi nama wilayah bagi pengguna tanpa proses pembalikan koordinat menjadi nama tempat (*reverse geocoding*). Layanan geocoding terbuka berbasis peta OpenStreetMap seperti Nominatim menerjemahkan pasangan lintang dan bujur menjadi nama jalan, kota, dan negara secara terbaca manusia. Pemetaan semantik lokasi ini melengkapi uraian narasi sehingga pengguna langsung mengenali lokasi pengambilan gambar tanpa menebak angka koordinat.

Di sisi lain, jarak garis lurus Haversine tidak mencerminkan jarak tempuh nyata karena perjalanan darat manusia mengikuti lekukan jaringan jalan raya yang sering terhalang sungai, bukit, atau rute satu arah. Untuk memperoleh estimasi jarak tempuh jalan sebenarnya, mesin perutean sumber terbuka Open Source Routing Machine (*OSRM*) menghitung jarak rute pada graf jalan OpenStreetMap secara efisien (`[rujukan OpenStreetMap/Nominatim dan OSRM perlu ditambahkan — Elicit: "Open Source Routing Machine OSRM road network routing OpenStreetMap" dan "Nominatim OpenStreetMap reverse geocoding"]`).

Dengan memadukan jarak garis lurus Haversine dan jarak rute jalan OSRM secara berdampingan (*dual-distance paradigm*), sistem dapat memberikan konteks perbandingan antara jarak udara dan jarak lintasan darat (`[rujukan selisih jarak garis lurus vs jarak rute jalan perlu ditambahkan — Consensus: "How much does straight-line Haversine distance differ from road network routing distance?" | Elicit: "circuity factor road network distance vs Euclidean Haversine distance"]`), sekaligus menyediakan mekanisme mundur otomatis ke topologi garis lurus Haversine (*graceful topological fallback*) apabila koneksi jaringan terputus atau peladen perutean publik membatasi laju permintaan (*rate-limiting*). Di samping itu, pemisahan arsitektur akses OSRM melalui parameter konfigurasi endpoint memungkinkan penggunaan instans OSRM lokal berbasis kontainer pada pengujian berskala besar agar hasil pengukuran bebas dari hambatan pembatasan akses peladen publik.

### 2.4 Tinjauan Penelitian Terkait dan Penampil EXIF Web Eksisting

#### 2.4.1 Analisis dan Matriks Perbandingan Penelitian Akademik Terkait

Sejumlah penelitian terdahulu telah membahas kebergunaan perangkat lunak analisis bukti digital, ekstraksi metadata EXIF untuk identifikasi keaslian atau sumber kamera, pemeriksaan serta pemodelan garis waktu peristiwa, maupun penerapan aplikasi penampil metadata berbasis web. Dari sudut pandang interaksi pengguna, Hibshi et al. (2011) menyurvei 115 praktisi alat forensik serta mewawancarai delapan pakar dan menemukan bahwa kepadatan informasi berlebih, kesenjangan antara tampilan teknis rendah dengan pertanyaan kasus tingkat tinggi, serta beban pelaporan manual menjadi kendala utama bagi pengguna dari beragam tingkat keahlian, meski kajian tersebut berfokus pada perangkat lunak forensik disk tradisional tanpa menyentuh metadata citra EXIF ataupun uji tugas terkendali. Pada ranah metadata citra, Apriliani et al. (2020) menelaah keaslian citra melalui ekstraksi metadata EXIF berbasis Python menggunakan pustaka Pillow (*PIL*) dan membuktikan adanya jejak aplikasi penyunting pada tag `Software`, namun pemeriksaannya dilakukan secara manual pada berkas tunggal tanpa korelasi lintas berkas ataupun narasi pengguna. Pada ranah identifikasi perangkat, Yang et al. (2026) mengajukan kerangka berbasis pengodean fitur EXIF dan pohon keputusan (*decision tree* CART) menggunakan ExifTool untuk mengklasifikasikan merek dan model kamera serta mendiagnosis anomali sidik jari sensor (*PRNU*). Karena berfokus pada klasifikasi sumber kamera di skenario metadata utuh, pendekatan tersebut mengecualikan penanda waktu serta koordinat GPS pada tahap seleksi fitur dan menghasilkan visualisasi cabang keputusan kelas, bukan uraian naratif atas isi metadata maupun rekonstruksi kronologi spasio-temporal.

Pada aspek temporal dan linguistik, Vanini et al. (2025) memetakan strategi dan tantangan pemalsuan cap waktu untuk perbaikan rekonstruksi peristiwa forensik digital secara konseptual, sedangkan Breitinger et al. (2025) menyusun pemetaan pengetahuan (*Systematization of Knowledge* / SoK) empat kuadran `TER-Model` yang merumuskan tujuh celah riset terbuka termasuk kebutuhan memisahkan fakta terekstrak dari hipotesis peristiwa, keterbatasan garis waktu teks datar, pengungkapan ketiadaan data, serta risiko halusinasi LLM—namun keduanya bersifat kerangka konseptual umum dan belum memodelkan analisis metadata foto EXIF ataupun rute geospasial. Selanjutnya, Zheng et al. (2023) mempelajari asosiasi lintas modal antara citra visual dan metadata kamera (*EXIF as Language*) pada tingkat model representasi. Di sisi aplikasi peramban, Kumar et al. (2025) membangun alat analisis metadata EXIF berbasis web lokal menggunakan *Exif.js*, *Chart.js*, dan *Leaflet.js* untuk menjaga privasi klien, tetapi penyajiannya bertumpu pada grafik statistik kuantitatif serta klaster peta tanpa verifikasi *magic-byte*, pembangkitan narasi *template-based NLG*, pengurutan kronologi spasio-temporal, maupun rekonstruksi rute jalan ganda. Ringkasan perbandingan penelitian akademik terdahulu dengan rancangan penelitian ini disajikan pada Tabel 2.1.

**Tabel 2.1 Perbandingan Penelitian Akademik Terkait**

| Peneliti & Tahun | Fokus Utama & Metode | Analisis Multi-Berkas & Timeline | Komputasi Geospasial | Pendekatan Bahasa / Interpretasi | Celah yang Belum Teratasi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hibshi et al. (2011) | Studi kebergunaan alat forensik melalui wawancara 8 pakar dan survei 115 praktisi | Menyoroti kebutuhan pelaporan langkah dan ringkasan tingkat tinggi | Tidak ada | Rekomendasi desain antarmuka bertingkat dan pelaporan lebih jelas | Berfokus pada alat forensik disk tradisional; belum ada implementasi EXIF web ataupun uji beban kognitif terkendali |
| Apriliani et al. (2020) | Ekstraksi tag EXIF `Software` dengan Python Pillow (*PIL*) untuk deteksi jejak suntingan | Tidak ada (berfokus per berkas secara manual) | Tidak ada | Cetak keluaran teks tag teknis | Belum otomatis, tidak mengkorelasikan antartag, tanpa batch dan tanpa narasi |
| Zheng et al. (2023) | Pembelajaran representasi lintas modal antara citra dan metadata kamera (*EXIF as Language*) | Tidak ada | Tidak ada | Pemodelan asosiasi multimodal | Berfokus pada representasi model pembelajaran mendalam, bukan alat inspeksi privasi klien |
| Breitinger et al. (2025) | Pemetaan pengetahuan (`SoK`) rekonstruksi peristiwa berbasis garis waktu (`TER-Model`) dan 7 celah riset | Kerangka teoretis garis waktu `(t, S, C)` & kritik lini masa datar | Tidak ada | Peringatan halusinasi LLM serta keharusan pemisahan fakta dan tafsir | Bersifat konseptual lintas artefak sistem umum; belum berwujud sistem EXIF web client-side maupun rute geografis |
| Kumar et al. (2025) | Alat analisis metadata EXIF berbasis peramban (*Exif.js*, *Chart.js*, *Leaflet.js*) | Fokus statistik agregat tanpa penyusunan cerita kronologis `O(N)` | Klaster pin peta dasar (*Leaflet.js*) | Grafik statistik dan tabel teknis | Belum memiliki *template-based NLG*, validasi *magic-byte*, serta perhitungan jarak ganda |
| Vanini et al. (2025) | Studi strategi dan tantangan manipulasi cap waktu untuk rekonstruksi peristiwa digital | Konseptual (rekonstruksi peristiwa) | Tidak ada | Kerangka analisis teknis forensik | Bersifat kajian konseptual; belum berwujud sistem web client-side interaktif |
| Yang et al. (2026) | Klasifikasi sumber kamera & diagnosis anomali PRNU dari fitur EXIF via pohon keputusan CART | Tidak ada (berfokus identifikasi perangkat) | Tidak ada (atribut GPS & waktu dieksklusi) | Pohon keputusan CART dan aturan pemisah fitur | Mengasumsikan metadata utuh pada lingkungan luring (*offline*); tidak mencakup narasi deskriptif maupun timeline spasio-temporal |
| Penelitian Ini (ExifSense) | Ekstraksi 7 format berbasis *magic-byte*, *template-based NLG*, dan rekonstruksi timeline spasio-temporal | Ya (batch hingga 50 berkas dalam lintasan `O(N)`) | Ya (Haversine vs OSRM + Nominatim + *fallback*) | *Template-based NLG* deterministik tanpa halusinasi | Terbatas pada lapisan metadata (tidak melakukan forensik piksel seperti ELA atau PRNU) |

#### 2.4.2 Analisis dan Matriks Perbandingan Penampil EXIF Web Eksisting

Selain tinjauan literatur ilmiah, posisi sistem yang dikembangkan juga dibandingkan secara langsung dengan perangkat lunak penampil metadata berbasis web yang saat ini aktif digunakan publik. Penelusuran lapangan menunjukkan bahwa layanan perintis lama seperti *Jeffrey's Image Metadata Viewer* telah dihentikan operasionalnya secara publik, sehingga perbandingan difokuskan pada empat aplikasi web yang masih aktif beroperasi: *Jimpl*, *Metadata2Go*, *Pic2Map*, dan *Forensically*.

Sebagian besar alat populer seperti *Jimpl*, *Metadata2Go*, dan *Pic2Map* mengadopsi arsitektur unggah ke peladen (*server-side upload*) yang mengharuskan berkas dikirim keluar dari perangkat pengguna sebelum metadatanya dapat dibaca. Meskipun beberapa layanan tersebut mendukung pemrosesan antrean multi-berkas dasar (*Metadata2Go*) atau menyematkan satu titik lokasi di peta (*Pic2Map*), keseluruhannya menyajikan metadata dalam tabel mentah per berkas tanpa narasi kontekstual maupun rekonstruksi urutan perjalanan antarberkas. Sebaliknya, *Forensically* telah berjalan murni di sisi peramban (*client-side*) sehingga menjaga privasi berkas dan unggul dalam analisis tingkat piksel seperti *Error Level Analysis* (ELA) dan deteksi duplikasi klon, namun alat tersebut hanya memproses satu gambar per sesi serta belum menyediakan narasi otomatis ataupun pengurutan timeline spasio-temporal. Perbandingan fungsional selengkapnya dirangkum pada Tabel 2.2 (`[rujukan URL resmi dan tanggal observasi situs Jimpl, Metadata2Go, Pic2Map, serta Forensically perlu ditambahkan — Web: cek halaman dokumentasi dan kebijakan privasi masing-masing alat]`).

**Tabel 2.2 Perbandingan Fungsional Penampil EXIF Berbasis Web Aktif**

| Dimensi Perbandingan | Jimpl | Metadata2Go | Pic2Map | Forensically | ExifSense Web (Usulan) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Arsitektur Pemrosesan | Server-side (berkas diunggah, diklaim dihapus dalam 24 jam) | Server-side (berkas diunggah untuk pemrosesan peladen) | Server-side (berkas diunggah ke peladen web) | Client-side murni (diproses di peramban pengguna) | Client-side murni tanpa unggah berkas (*zero-upload*) |
| Dukungan Batch & Batas Berkas | Berkas tunggal; batas ukuran 50 MB | Antrean multi-berkas dasar; batas ~75 MB (tingkat gratis) | Berkas tunggal | Berkas tunggal per sesi | Batch hingga 50 berkas sekaligus; batas 100 MB per berkas |
| Validasi Format & Magic-Byte | Penguraian EXIF standar berbasis ekstensi | Dukungan multi-format luas (gambar, audio, video, dokumen) | JPEG/EXIF umum berbasis unggahan | Citra standar yang didukung kanvas peramban | Validasi *magic-byte* pada 7 format (JPEG, PNG, GIF, WEBP, TIFF, CR2, HEIC/HEIF) |
| Narasi Template-Based NLG | Tidak ada (tabel tag mentah) | Tidak ada (daftar tag mentah) | Tidak ada (tabel parameter kamera dasar) | Tidak ada (fokus inspeksi piksel & tag mentah) | 7 kategori narasi tunggal + 8 kelompok tag terstruktur |
| Timeline & Konsistensi Batch | Tidak ada | Tidak ada | Tidak ada | Tidak ada | Ya (`O(N)` pengurutan kronologi, selang waktu, adaptasi tag hilang) |
| Pemetaan & Jarak Ganda | Koordinat teks tanpa peta rute | Tidak ada | Peta pin lokasi tunggal per foto | Peta lokasi tunggal bila tersedia | Peta Leaflet multi-titik + jarak ganda (Haversine vs OSRM) + Nominatim |
| Pelestarian Berkas & Hash Lokal | Berkas diunggah ke server eksternal | Berkas diunggah ke server eksternal | Berkas diunggah ke server eksternal | Analisis kanvas lokal pasif tanpa hash bukti | Baca-saja (*read-only*) + verifikasi hash SHA-256/SHA-1 lokal |
| Keterbatasan Utama | Privasi bergantung server; tanpa batch/timeline | Privasi bergantung server; tanpa NLG dan timeline spasial | Privasi bergantung server; hanya foto tunggal | Tanpa batch, tanpa NLG, dan tanpa rekonstruksi rute | Tidak mencakup analisis forensik piksel (ELA/klon); RAW terbatas pada Canon CR2 |

#### 2.4.3 Penegasan Posisi dan Batasan Ilmiah Penelitian

Berdasarkan sintesis Tabel 2.1 dan Tabel 2.2, celah penelitian yang diisi oleh rancangan ini terletak pada integrasi metode *template-based NLG* deterministik, pengungkapan kelengkapan metadata serta penyusunan kronologi lintas berkas berurutan, dan perbandingan jarak ganda spasio-temporal ke dalam arsitektur web *client-side* yang dapat diukur efektivitasnya. Alih-alih bersaing pada ranah klasifikasi identifikasi kamera berbasis pohon keputusan seperti pada studi Yang et al. (2026) maupun inspeksi manipulasi piksel seperti *Forensically*, kontribusi penelitian ini secara eksplisit dibatasi pada lapisan semantik metadata untuk menurunkan beban kognitif pembaca dan menjaga privasi berkas secara penuh tanpa mengklaim validitas pembuktian hukum atas keaslian citra.

### 2.5 Kerangka Pemikiran

Kerangka pemikiran penelitian ini menghubungkan permasalahan empiris pada keterbacaan tabel EXIF konvensional dengan rancangan metode terstruktur yang akan diimplementasikan dan diuji secara terukur. Agar keterkaitan konseptual dan alur teknis pemrosesan tetap ringkas dan mudah dibaca pada lebar dokumen standar, kerangka pemikiran dibagi menjadi dua bagan vertikal yang saling melengkapi: Bagan 2.1 memetakan fondasi masalah hingga keluaran penelitian, sedangkan Bagan 2.2 merinci alur pemrosesan dua jalur pada mesin analisis *client-side*.

```mermaid
flowchart TD
    P["Masalah: Tabel EXIF Mentah, Risiko Privasi Server, Timeline Terputus"]
    T1["Teori 1: Cognitive Load & Dual-Coding (Verbal + Spasial)"]
    T2["Teori 2: Template-Based NLG Deterministik (Tanpa Halusinasi)"]
    T3["Teori 3: Analisis Kronologis O(N) & Jarak Ganda (Haversine vs OSRM)"]
    S["Pendekatan Usulan: Mesin ExifSense & Antarmuka Web Client-Side"]
    E["Evaluasi 5 Pilar: Kinerja Batch, Geospasial, Akurasi NLG, Privasi, Kognitif"]

    P --> T1
    P --> T2
    P --> T3
    T1 --> S
    T2 --> S
    T3 --> S
    S --> E
```

**Bagan 2.1 Kerangka Pemikiran Masalah, Landasan Teori, dan Evaluasi Penelitian**

Pada Bagan 2.1, tiga tantangan utama analisis metadata pengguna non-spesialis ditangani melalui kombinasi teori kognitif, pembangkitan kalimat berbasis aturan, dan komputasi rute ganda sebelum dievaluasi melalui lima pilar pengujian. Selanjutnya, alur kerja operasional dari teori tersebut saat menerima masukan berkas pengguna dijelaskan dalam dua jalur pemrosesan paralel pada Bagan 2.2.

```mermaid
flowchart TD
    IN["Masukan Pengguna: 1 hingga 50 Citra (Maks 100 MB/Berkas)"]
    VAL["Validasi Magic-Byte (7 Format) & Hash SHA-256/SHA-1 Lokal"]
    SINGLE["Jalur Berkas Tunggal: 8 Kelompok EXIF & 7 Narasi Templat"]
    BATCH["Jalur Multi-Berkas: Pengurutan Waktu & Adaptasi Data Hilang O(N)"]
    GEO["Komputasi Spasial: Haversine vs OSRM & Nominatim"]
    FB{"OSRM / Jaringan Tersedia?"}
    OK["Tampilkan Rute Jalan + Nama Wilayah"]
    OFF["Fallback Topologi: Garis Lurus Haversine"]
    OUT["Keluaran Terpadu: Narasi Kontekstual & Peta Interaktif"]

    IN --> VAL
    VAL --> SINGLE
    VAL --> BATCH
    BATCH --> GEO
    GEO --> FB
    FB -- "Ya" --> OK
    FB -- "Tidak" --> OFF
    SINGLE --> OUT
    OK --> OUT
    OFF --> OUT
```

**Bagan 2.2 Alur Konseptual Pemrosesan Client-Side Dua Jalur pada ExifSense**

Secara keseluruhan, rancangan dua jalur pada Bagan 2.2 memastikan bahwa setiap berkas tunggal tetap memperoleh deskripsi naratif yang utuh di sisi klien, sementara sekumpulan berkas (hingga batas kapasitas antarmuka web sebesar 50 berkas) diproses menjadi satu garis waktu spasio-temporal dengan jaminan degradasi topologis yang aman apabila layanan perutean eksternal tidak tersedia. Rancangan metodologi pengujian kuantitatif untuk mengukur kelima pilar tersebut akan diuraikan secara rinci pada Bab III.

## BAB III METODOLOGI PENELITIAN

Metodologi penelitian ini menjelaskan tahapan sistematis dalam merancang, membangun, dan mengevaluasi penerapan pembangkitan bahasa alami berbasis templat (*template-based NLG*) serta rekonstruksi timeline spasio-temporal pada aplikasi web *client-side* (`ExifSense Web`) beserta mesin analisis intinya. Seluruh rancangan sistem dan penyiapan data uji disusun untuk mendukung analisis deskriptif metadata citra bagi pembaca non-spesialis tanpa menyentuh ranah pendeteksian manipulasi piksel maupun klaim keaslian hukum.

### 3.1 Alur Penelitian

Penelitian ini dilaksanakan dalam lima tahapan berurutan yang menghubungkan penyiapan himpunan citra uji, perancangan mesin inti deterministik, hingga evaluasi teknis dan uji pemahaman pengguna. Alur kerja penelitian secara ringkas digambarkan pada Bagan 3.1.

```mermaid
flowchart TD
    S1["1. Akuisisi Dataset & Penyiapan Salinan Kerja"]
    S2["2. Perancangan Mesin Inti (Client-Side Web & CLI Harness)"]
    S3["3. Implementasi Template-Based NLG & Timeline Jarak Ganda"]
    S4["4. Perancangan Protokol Evaluasi Teknis & Uji Pengguna"]
    S5["5. Analisis Hasil Empiris & Penarikan Kesimpulan"]

    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

**Bagan 3.1 Alur Pelaksanaan Penelitian**

Pada tahap pertama, arsip citra geospasial diperoleh dari dataset publik terverifikasi dan diduplikasi ke dalam salinan kerja (*working copies*) dengan variasi kelengkapan metadata. Pada tahap kedua dan ketiga, peneliti membangun arsitektur mesin inti bersama yang dapat dijalankan langsung oleh antarmuka web peramban maupun oleh pelari uji baris perintah (*CLI Harness*), lengkap dengan komponen pengungkapan metadata hilang, templat narasi dwibahasa, serta perhitungan jarak ganda spasio-temporal. Tahap keempat dan kelima berfokus pada penyusunan serta eksekusi protokol pengujian empiris guna membuktikan keandalan sistem dan efektivitas pemahaman penggunanya.

### 3.2 Akuisisi Data dan Tata Kelola Salinan Kerja

Sumber data uji utama dalam penelitian ini menggunakan *Geolocated Imagery Dataset (Scotland)* yang diterbitkan oleh *Defence Science and Technology Laboratory* (DSTL), Inggris. Dataset tersebut berisi dokumentasi fotografi perangkat seluler di lapangan yang masih mempertahankan metadata EXIF standar bawaan kamera, khususnya penanda waktu perekaman (`DateTimeOriginal`) serta koordinat lintang dan bujur GPS tervalidasi yang merepresentasikan rangkaian rute perjalanan geografis nyata.

Untuk menjaga prinsip pelestarian keutuhan berkas sepanjang seluruh siklus eksperimen (Kent et al., 2006), himpunan arsip asli disimpan terisolasi dalam kondisi baca-saja (*Golden Master Read-Only*) dan tidak pernah dimodifikasi ataupun diproses secara langsung selama pengujian berlangsung. Seluruh percobaan dijalankan pada folder salinan kerja (*Working Copies*) yang diduplikasi secara terkendali dari arsip induk tersebut. Di samping menggunakan citra bermetadata lengkap apa adanya sebagai kondisi dasar, peneliti juga menurunkan variasi salinan kerja dengan bagian metadata yang dihilangkan maupun keberadaan jejak aplikasi penyunting gambar pada tag `Software`, guna mencerminkan kenyataan lapangan ketika berkas melewati platform pesan instan, media sosial, atau perangkat lunak pengolah foto:

1. Skenario Metadata Utuh (*Complete EXIF*): Berkas uji mempertahankan keseluruhan tag bawaan kamera mencakup waktu perekaman, koordinat GPS, identitas perangkat keras, serta parameter optik dan eksposur.
2. Skenario Metadata Hilang Total (*Fully Stripped*): Seluruh segmen metadata EXIF pada salinan kerja dikosongkan untuk mensimulasikan foto yang telah terkompresi oleh platform pengiriman pesan daring.
3. Skenario Metadata Hilang Sebagian (*Partial Missing Metadata*): Kelompok tag tertentu dihapus secara terpisah pada salinan kerja, yakni kondisi hilangnya koordinat GPS saja, hilangnya penanda waktu perekaman saja, atau hilangnya identitas perangkat dan lensa sementara kelompok metadata lainnya tetap tersedia.
4. Skenario Rangkaian Campuran dan Jejak Perangkat Lunak Penyunting (*Mixed Sequence & Editing Software*): Satu kelompok berkas berurutan memadukan foto bermetadata utuh, foto yang kehilangan sebagian tag GPS atau waktu, foto dari beberapa model kamera berbeda, serta foto dengan jejak aplikasi penyunting pada tag `Software` (seperti *Adobe Photoshop*, *Lightroom*, *GIMP*, atau aplikasi sejenis) guna menguji adaptasi templat narasi terhadap pelaporan riwayat penyuntingan dan konsistensi penyusunan garis waktu lintas berkas.

### 3.3 Rancangan Sistem, Template-Based NLG, dan Rekonstruksi Spasio-Temporal

#### 3.3.1 Arsitektur Pemrosesan Lokal dan Mesin Inti Bersama

Sistem dirancang memusatkan seluruh logika analisis di dalam satu modul mesin inti bersama (*shared core engine*) agar perilaku komputasi yang dijalankan oleh antarmuka pengguna `ExifSense Web` di peramban identik dengan yang dijalankan pada pelari uji otomatis berbasis baris perintah (*CLI Harness*). Pemisahan lapisan antarmuka dan mesin inti ini memastikan pengujian ketepatan perhitungan maupun stabilitas pemrosesan massal dapat diukur secara murni tanpa bias proses penggambaran elemen visual peramban (*browser rendering overhead*).

Pada sisi `ExifSense Web`, seluruh berkas masukan diproses langsung di memori lokal peramban (*client-side zero-upload*) tanpa pernah mengirimkan bita gambar mentah ke peladen pihak ketiga. Tahapan pemrosesan awal (*ingestion pipeline*) beroperasi mengikuti langkah berurutan sebagai berikut:

1. Pembatasan Kapasitas Sesi: Antarmuka web membatasi analisis satu sesi maksimal 50 berkas dengan ukuran per berkas hingga 100 MB untuk menjaga kestabilan alokasi memori per tab peramban.
2. Validasi Susunan Bita Awal (*Magic-Byte Verification*): Sebelum penguraian metadata dijalankan, sistem membaca 16 bita pertama isi berkas untuk mencocokkan tanda pengenal format biner sesungguhnya terhadap tujuh tipe citra yang didukung, yakni JPEG, PNG, GIF, WEBP, TIFF, Canon RAW CR2, dan HEIC/HEIF, serta menolak berkas yang tidak valid meskipun ekstensi namanya diubah.
3. Pelestarian dan Sidik Jari Berkas (*Read-Only Hashing*): Berkas dibaca secara baca-saja untuk menghitung nilai sidik jari matematis kriptografi SHA-256 dan SHA-1 sebagai bukti bahwa isi biner berkas tidak berubah selama proses analisis (Kent et al., 2006).
4. Penguraian dan Pengelompokan Metadata: Tag EXIF diekstrak secara asinkron dan dipetakan ke dalam delapan kelompok atribut terstruktur, yaitu *Device Hardware*, *Exposure Settings*, *Optics & Lens*, *Image Quality*, *Timeline & Date*, *Geospatial*, *Standards & Info*, serta *Miscellaneous*.

Keseluruhan alur pemrosesan awal yang menghubungkan lapisan antarmuka web maupun pelari uji CLI ke satu mesin inti yang sama dirangkum pada Bagan 3.2.

```mermaid
flowchart TD
    IN["Masukan: 1-50 Berkas (Maks 100 MB/Berkas)"]
    MB["Validasi Magic-Byte 16 Bita (7 Format Citra)"]
    HASH["Hitung Hash Baca-Saja (SHA-256 & SHA-1)"]
    PARSE["Ekstraksi EXIF & Pemetaan 8 Kelompok Tag"]
    CORE["Mesin Inti Bersama (NLG & Timeline)"]
    WEB["ExifSense Web (Antarmuka Client-Side)"]
    CLI["CLI Harness (Pelari Uji Otomatis)"]

    IN --> MB --> HASH --> PARSE --> CORE
    CORE --> WEB
    CORE --> CLI
```

**Bagan 3.2 Arsitektur Pipa Pemrosesan Lokal dan Mesin Inti Bersama**

#### 3.3.2 Arsitektur Template-Based NLG Deterministik

Penerjemahan data teknis hasil penguraian EXIF menuju kalimat bahasa alami dirancang mengikuti arsitektur *template-based NLG* berbasis aturan tetap dengan kamus templat dwibahasa Indonesia dan Inggris. Setiap templat disusun secara deterministik sehingga masukan metadata yang sama selalu menghasilkan keluaran kalimat yang identik dan bebas dari risiko penambahan fakta karangan (*zero hallucination*) (Reiter & Dale, 2000). Rancangan kalimat juga diatur menggunakan ragam bahasa deskriptif-netral yang sekadar melaporkan fakta isi tag dan ketersediaan data, tanpa menjatuhkan vonis mengenai keaslian dokumen.

Mesin narasi bekerja pada dua tingkatan keluaran yang saling melengkapi sesuai kebutuhan pembaca:

1. Narasi Aset Tunggal (*Single-Asset Narrative*): Menyintesis profil satu foto ke dalam tujuh bagian deskriptif, meliputi informasi perangkat keras dan jejak perangkat lunak penyunting pada tag `Software` (*Hardware*), status kelengkapan metadata (*Metadata Completeness Disclosure*), kondisi pencahayaan dan eksposur (*Exposure*), optik dan panjang fokus lensa (*Optics*), resolusi serta ruang warna (*Quality*), kronologi waktu dalam format lokal maupun UTC (*Timeline*), serta ringkasan lokasi geografis (*Geospatial*). Ketika foto mengalami kondisi metadata hilang total atau hilang sebagian (seperti ketiadaan GPS, penanda waktu, atau detail perangkat) maupun ketika tag `Software` mencatat pemakaian aplikasi penyunting gambar, templat secara eksplisit mengungkapkan fakta tersebut dalam bahasa yang deskriptif serta menjelaskan kemungkinan penyebab operasionalnya tanpa menjatuhkan vonis manipulasi.
2. Narasi Kolektif dan Kronologis Batch (*Collective & Chronological Batch Narrative*): Saat pengguna memproses dua hingga 50 berkas dalam satu sesi, mesin narasi menyusun paragraf ringkasan makro (*baseline summary*) yang merangkum konsistensi perangkat keras, rentang waktu total, dan akumulasi jarak perpindahan, diikuti oleh uraian langkah demi langkah untuk foto pertama hingga foto terakhir. Cabang logika templat secara otomatis beradaptasi apabila ada foto di tengah rangkaian yang tidak memiliki koordinat GPS atau penanda waktu, maupun ketika terjadi pergantian tipe perangkat dan lensa antar-langkah, dengan melaporkan perubahan perangkat tersebut secara objektif tanpa membuat dugaan subjektif.

Logika seleksi templat yang menangani kondisi metadata hilang total, hilang sebagian, serta keberadaan aplikasi penyunting pada aset tunggal ditunjukkan secara ringkas pada Pseudocode 3.1.

```text
FUNGSI BangunNarasiAsetTunggal(exif, locale)
  SIAPKAN statusGps, statusWaktu, statusPerangkat <- periksaKeberadaanTag(exif)

  JIKA semuaTagExifKosong(exif) MAKA
    kembalikan TerjemahTemplat("fully_stripped", locale)
  AKHIR JIKA

  narasiStatus <- []
  JIKA TIDAK statusGps MAKA
    tambah(narasiStatus, TerjemahTemplat("missing_gps", locale))
  JIKA TIDAK statusWaktu MAKA
    tambah(narasiStatus, TerjemahTemplat("missing_datetime", locale))
  JIKA TIDAK statusPerangkat MAKA
    tambah(narasiStatus, TerjemahTemplat("missing_device", locale))

  JIKA exif.Software mengandungKataKunciPenyunting MAKA
    narasiPerangkat <- TerjemahTemplat("hardware_mod", {make, model, exif.Software}, locale)
  SELAINNYA
    narasiPerangkat <- TerjemahTemplat("hardware", {make, model, lens}, locale)
  AKHIR JIKA

  kembalikan GabungNarasiTujuhKategori(narasiStatus, narasiPerangkat, exif, locale)
AKHIR FUNGSI
```

**Pseudocode 3.1 Seleksi Templat Deterministik Aset Tunggal terhadap Metadata Hilang dan Jejak Penyunting**

#### 3.3.3 Rekonstruksi Timeline Spasio-Temporal dan Paradigma Jarak Ganda

Untuk merangkai urutan kejadian lintas berkas (Ding & Zou, 2011), setiap citra di dalam sesi batch diubah menjadi simpul peristiwa yang menyimpan cap waktu primer dari tag `DateTimeOriginal` (dengan cadangan terstruktur ke `CreateDate`, `DateTime`, atau cap waktu berkas sistem apabila tag waktu EXIF tidak tersedia). Seluruh simpul peristiwa kemudian diurutkan secara kronologis dari waktu paling awal hingga paling akhir, lalu dipindai dalam satu lintasan berurutan dengan kompleksitas waktu linier (`O(N)`) untuk menghitung selang waktu antar-foto yang berturutan.

Pada pasangan foto berurutan yang sama-sama menyimpan tag koordinat lintang dan bujur valid, sistem menerapkan paradigma jarak ganda (*dual-distance paradigm*) untuk memisahkan perpindahan geometris dan jarak tempuh darat secara transparan:

1. Jarak Perpindahan Garis Lurus (*Straight-Line Displacement*): Dihitung langsung secara lokal di sisi klien menggunakan formula Haversine pada radius rata-rata bumi $R = 6.371\text{ km}$ guna mendapatkan jarak antar-titik di permukaan bola bumi tanpa ketergantungan jaringan.
2. Estimasi Rute Jalan Darat (*Estimated Road Route*) dan Penamaan Lokasi: Apabila koneksi jaringan tersedia, koordinat titik foto diperkaya dengan nama jalan atau wilayah melalui layanan *reverse geocoding* Nominatim OpenStreetMap (dengan mekanisme *caching* koordinat dan pembatasan jeda permintaan), sedangkan jarak tempuh jalan darat antara dua titik berurutan dikueri melalui mesin perutean OSRM dan ditampilkan berdampingan sebagai estimasi rute jalan yang terpisah labelnya dari jarak Haversine.
3. Mekanisme Degradasi Aman (*Graceful Offline & Topological Fallback*): Ketika pengguna bekerja dalam kondisi luring, layanan eksternal tidak dapat dijangkau, atau kondisi geografis di antara dua titik tidak terhubung jaringan jalan raya fisik (misalnya menyeberangi perairan atau wilayah terpencil), sistem turun secara deterministik untuk hanya menampilkan angka koordinat desimal dan jarak perpindahan garis lurus Haversine tanpa mengalami kegagalan sistem dan tanpa mengarang nama wilayah maupun jarak rute. Khusus untuk kebutuhan pengujian otomatis berulang melalui *CLI Harness*, arsitektur layanan rute mendukung penimpaan alamat endpoint OSRM menuju instans lokal berbasis kontainer agar terhindar dari pembatasan frekuensi permintaan peladen publik.

Alur keputusan penyusunan timeline spasio-temporal dan mekanisme cadangan luring tersebut digambarkan pada Bagan 3.3, sedangkan logika inti perhitungan jarak Haversine dan sintesis langkah kronologis berjarak ganda dirinci pada Pseudocode 3.2.

```mermaid
flowchart TD
    NODE["Simpul Citra (DateTimeOriginal -> CreateDate -> fileDate)"]
    SORT["Urutkan Kronologis & Lintasan O(N)"]
    HAV["Hitung Jarak Lurus Haversine Lokal"]
    NET{"OSRM & Nominatim Tersedia?"}
    ROAD["Ambil Rute Jalan OSRM & Nama Lokasi"]
    FALL["Fallback Luring: Koordinat & Garis Lurus Saja"]
    STORY["Sintesis Langkah Cerita & Perubahan Perangkat"]

    NODE --> SORT --> HAV --> NET
    NET -- "Ya" --> ROAD --> STORY
    NET -- "Tidak" --> FALL --> STORY
```

**Bagan 3.3 Alur Rekonstruksi Timeline dan Mekanisme Cadangan Topologis Jarak Ganda**

```text
FUNGSI HitungJarakHaversineKm(lat1, lon1, lat2, lon2)
  R <- 6371
  dLat <- KeRadian(lat2 - lat1)
  dLon <- KeRadian(lon2 - lon1)
  a <- sin(dLat / 2)^2 + cos(KeRadian(lat1)) * cos(KeRadian(lat2)) * sin(dLon / 2)^2
  c <- 2 * atan2(akar(min(1, a)), akar(maks(0, 1 - a)))
  kembalikan R * c
AKHIR FUNGSI

FUNGSI BangunLangkahKronologis(asetTerurut, jarakJalanOsrm, locale)
  UNTUK i <- 1 SAMPAI panjang(asetTerurut) - 1 LAKUKAN
    sebelumnya <- asetTerurut[i - 1]
    sekarang <- asetTerurut[i]
    selangWaktu <- sekarang.waktu - sebelumnya.waktu

    JIKA sebelumnya.adaGps DAN sekarang.adaGps MAKA
      jarakLurusKm <- HitungJarakHaversineKm(sebelumnya.lat, sebelumnya.lng, sekarang.lat, sekarang.lng)
      jarakJalanM <- jarakJalanOsrm[i]
      teksJarak <- FormatJarakGanda(jarakLurusKm, jarakJalanM, locale)
      tulisLangkahDenganLokasiAtauKoordinat(sekarang, selangWaktu, teksJarak)
    SELAINNYA JIKA sekarang.adaGps MAKA
      tulisLangkahTanpaJarakSebelumnya(sekarang, selangWaktu)
    SELAINNYA
      tulisLangkahTanpaGps(sekarang, selangWaktu)
    AKHIR JIKA

    JIKA perangkatBerubah(sebelumnya, sekarang) MAKA
      sisipkanKlausaPerubahanPerangkat(sebelumnya.perangkat, sekarang.perangkat)
    AKHIR JIKA
  AKHIR UNTUK
AKHIR FUNGSI
```

**Pseudocode 3.2 Perhitungan Haversine Lokal dan Penyusunan Langkah Kronologis Berjarak Ganda**

### 3.4 Skenario Pengujian dan Evaluasi

Evaluasi sistem dirancang dalam dua jalur eksekusi agar setiap komponen terukur secara terpisah dan bebas dari bias pengujian. Pengujian teknis berfokus pada mesin analisis inti melalui pelari baris perintah (*CLI Harness*), sedangkan pengujian pemahaman manusia memanfaatkan keluaran dokumen ekspor agar tidak terpengaruh perbedaan tampilan antarmuka situs web.

#### 3.4.1 Pengujian Integritas Pelestarian Berkas (*Preservation Integrity*)

Pengujian ini bertujuan membuktikan bahwa seluruh alur pemrosesan sistem bekerja secara baca-saja (*read-only*) tanpa mengubah, merusak, ataupun menulis ulang berkas uji beserta seluruh metadata di dalamnya. Evaluasi dijalankan menggunakan kriteria lulus atau gagal (*Pass/Fail*) melalui tiga pemeriksaan berurutan pada himpunan salinan kerja:

1. Verifikasi Sidik Jari Biner (*Hash Preservation*): Menghitung nilai SHA-256 dan SHA-1 setiap citra uji sebelum berkas masuk ke pipa pemrosesan, lalu menghitung ulang nilai keduanya sesudah analisis selesai untuk memastikan kecocokan bita sebesar 100 persen.
2. Validasi Pengenalan Format Pra dan Pasca-Proses (*Magic-Byte Verification*): Menguji gerbang pembacaan 16 bita awal berkas terhadap tujuh format citra yang didukung (JPEG, PNG, GIF, WEBP, TIFF, Canon RAW CR2, dan HEIC/HEIF), baik sebelum maupun sesudah berkas melewati pipa pemrosesan, sekaligus menguji berkas dengan ekstensi nama yang disamarkan maupun berkas non-citra untuk memastikan keutuhan struktur biner berkas tetap terjaga dan hanya format sah yang diloloskan.
3. Pemeriksaan Konsistensi Metadata Pra dan Pasca-Proses: Membandingkan salinan seluruh tag metadata EXIF yang diekstrak melalui skrip uji sebelum dan sesudah berkas melewati mesin analisis guna memastikan tidak ada satu pun tag yang terhapus, bergeser nilainya, ataupun tertimpa oleh sistem.

#### 3.4.2 Pengujian Akurasi Komponen Komputasi

Karena perhitungan jarak garis lurus Haversine dan selang waktu kronologis ditulis langsung di dalam mesin inti tanpa bergantung pada pustaka geospasial pihak ketiga pada aplikasi produksi, pengujian ini bertujuan memverifikasi ketepatan matematis implementasi mandiri tersebut melalui skrip uji pembanding independen serta memeriksa konsistensi logis hasil integrasi jarak ganda melalui tiga langkah berikut:

1. Verifikasi Implementasi Haversine melalui Skrip Referensi: Membandingkan hasil perhitungan jarak garis lurus antar-pasangan titik koordinat uji yang dihasilkan mesin inti terhadap skrip perhitungan referensi Haversine independen guna memastikan konversi derajat ke radian, penerapan radius bumi $R = 6.371\text{ km}$, serta pembulatan satuan jarak bebas dari galat implementasi.
2. Verifikasi Hitungan Selang Waktu dan Urutan Kronologis: Membandingkan urutan peristiwa dan perhitungan selisih waktu antar-foto (`delta`) yang dihasilkan mesin inti terhadap hasil perhitungan ulang langsung pada skrip uji independen berdasarkan nilai stempel waktu yang terekam pada metadata berkas.
3. Pemeriksaan Konsistensi Logis Jarak Ganda (Haversine dan OSRM): Memastikan pada setiap segmen pasangan koordinat yang berhasil mendapatkan rute jalan dari OSRM bahwa jarak rute jalan memenuhi syarat fisik minimal sama dengan atau lebih besar daripada jarak garis lurus Haversine, serta memastikan nilai jarak udara dan jarak jalan tidak tertukar saat diteruskan ke modul narasi.

#### 3.4.3 Pengujian Kebenaran Narasi *Template-Based NLG* (`Single` dan `Batch`)

Pengujian ini memastikan bahwa pembangkitan narasi berbasis templat deterministik menghasilkan kalimat yang faktual dan konsisten pada seluruh variasi skenario ketersediaan data dari Subbab 3.2 (metadata utuh, metadata hilang total, metadata hilang sebagian, dan keberadaan tag `Software` aplikasi penyunting), serta skenario kondisi luring atau ketiadaan rute jalan raya. Nilai kebenaran acuan (*ground truth*) tiap berkas diekstrak secara independen menggunakan `ExifTool` dan pencatatan manual, kemudian tiap skenario diuji terpisah pada dua jalur:

1. Jalur Analisis Tunggal (`Single` dengan 1 citra per kasus uji): Memverifikasi bahwa seluruh bagian narasi aset tunggal (*Hardware*, *Completeness Disclosure*, *Exposure*, *Optics*, *Quality*, *Timeline*, dan *Geospatial*) merefleksikan nilai tag sebenarnya, mengungkapkan secara jujur bagian data yang kosong, serta melaporkan jejak tag `Software` penyunting tanpa mengarang rincian tambahan (*zero hallucination*).
2. Jalur Analisis Kelompok Berurutan (`Batch` dengan 2 citra berurutan per skenario): Menggunakan pasangan dua citra pada tiap skenario spesifik *batch* untuk mengisolasi relasi antar-foto secara jelas, meliputi pemeriksaan ringkasan makro, ketepatan pengurutan waktu, adaptasi templat saat salah satu atau kedua foto kehilangan GPS atau cap waktu, pelaporan perubahan perangkat keras maupun tag `Software` antar-foto, pemisahan label antara jarak garis lurus Haversine dan rute OSRM, serta kelancaran mekanisme cadangan luring ketika layanan rute eksternal dimatikan.

#### 3.4.4 Pengujian Pemahaman Pengguna dan Beban Kognitif melalui Berkas Ekspor

Pengujian ini mengukur efektivitas pendekatan *template-based NLG* dan rekonstruksi timeline dalam meningkatkan kemampuan inferensi pengguna serta menurunkan beban kerja mental dibandingkan keluaran penampil EXIF web konvensional (seperti *Jimpl*, *Metadata2Go*, atau *Pic2Map*). Berangkat dari temuan Hibshi et al. (2011) bahwa pengguna non-teknis berfokus menjawab pertanyaan kasus tingkat tinggi dan sangat membutuhkan hasil pelaporan yang mudah ditelaah tanpa terkendala kerumitan teknis, evaluasi ini menilai langsung kualitas pemahaman melalui dokumen laporan yang dihasilkan. Guna menghilangkan bias perbedaan tata letak visual, kecepatan muat halaman, iklan, maupun estetika situs web (*UI/UX website bias*), bahan uji yang diberikan kepada partisipan bukanlah halaman antarmuka web secara langsung, melainkan **berkas hasil ekspor (*export file*)** yang dihasilkan oleh kedua alat untuk himpunan foto kasus yang sama.

Eksperimen menggunakan desain pengukuran berulang pada subjek yang sama (*Repeated Measures Within-Subject Design*) dengan melibatkan 10 orang partisipan non-spesialis. Pemilihan ukuran sampel 10 responden merujuk pada kajian empiris pengujian kebergunaan yang menunjukkan bahwa kelompok ukuran tersebut sudah cukup andal untuk menyingkap sebagian besar hambatan pemahaman pengguna secara mendalam (Faulkner, 2003). Kriteria pemilihan partisipan ditetapkan sebagai berikut:

1. Kriteria Inklusi: Mahasiswa aktif berusia 18 sampai 25 tahun yang bukan berasal dari bidang studi Teknologi Informasi, Ilmu Komputer, atau Rekayasa Perangkat Lunak guna menjaga profil pengguna non-spesialis.
2. Kriteria Eksklusi: Tidak pernah mengikuti pelatihan, sertifikasi, ataupun mata kuliah forensik digital dan keamanan siber, serta tidak memiliki gangguan penglihatan yang belum dikoreksi.

Untuk mencegah bias efek belajar (*carry-over effect*) akibat partisipan sudah mengenali isi foto pada percobaan pertama, penelitian ini menerapkan penyeimbangan silang (*AB/BA Counterbalancing*) memakai dua set berkas uji paralel yang berbeda gambar namun setara kompleksitas metadatanya (Set A dan Set B). Sebanyak 5 partisipan pertama mengerjakan Kondisi I (berkas ekspor penampil EXIF web konvensional) dengan Set A lalu Kondisi II (berkas ekspor `ExifSense`) dengan Set B, sedangkan 5 partisipan berikutnya mengerjakan Kondisi II dengan Set A terlebih dahulu lalu Kondisi I dengan Set B. Alur eksperimen berpasangan dan uji hipotesis dua tahap ini diringkas pada Bagan 3.4.

```mermaid
flowchart TD
    PART["10 Partisipan Non-Spesialis (Inklusi & Eksklusi)"]
    G1["Kelompok 1 (5 Orang): Ekspor Konvensional Set A -> Ekspor ExifSense Set B"]
    G2["Kelompok 2 (5 Orang): Ekspor ExifSense Set A -> Ekspor Konvensional Set B"]
    MET["Ukur Time-on-Task, Akurasi Inferensi, NASA-TLX, & Kuesioner UX"]
    NORM["Uji Normalitas Shapiro-Wilk atas Selisih Skor"]
    TEST{"Data Normal (p > 0,05)?"}
    PAR["Paired Samples t-Test"]
    NON["Wilcoxon Signed-Rank Test"]

    PART --> G1
    PART --> G2
    G1 --> MET
    G2 --> MET
    MET --> NORM --> TEST
    TEST -- "Ya" --> PAR
    TEST -- "Tidak" --> NON
```

**Bagan 3.4 Skema Eksperimen AB/BA melalui Berkas Ekspor dan Uji Statistik Dua Tahap**

Selama tiap sesi pengujian, setiap partisipan menjawab **10 pertanyaan berjenjang per kondisi** yang terdiri atas 5 pertanyaan analisis berkas tunggal (*single*) dan 5 pertanyaan analisis rangkaian *batch*—sehingga total setiap partisipan mengerjakan **20 soal** di sepanjang dua kondisi (10 soal pada Kondisi I dan 10 soal pada Kondisi II). Pertanyaan tersebut menguji kemampuan inferensi dan penarikan simpulan, meliputi pengenalan identitas perangkat dan kondisi pemotretan, penentuan waktu dan lokasi, pengungkapan informasi yang hilang, identifikasi serta batas interpretasi jejak aplikasi penyunting, rekonstruksi urutan kronologis, hingga penafsiran jarak perpindahan dan rute jalan (dengan izin membuka *Google Maps* atau *Google Earth* untuk membantu penelusuran koordinat pada berkas ekspor konvensional). Parameter dan prosedur analisis statistik yang dijalankan mengikuti tahapan berikut:

1. Metrik Kinerja Tugas: Mencatat lama waktu penyelesaian seluruh tugas dalam satuan detik (*Time-on-Task*) dan persentase ketepatan jawaban inferensi pengguna (*Analytical Accuracy*).
2. Instrumen Beban Kognitif dan Kuesioner UX Pembanding: Setelah menyelesaikan masing-masing kondisi, partisipan mengisi kuesioner enam dimensi beban kerja mental *NASA Task Load Index* (NASA-TLX) untuk memperoleh skor beban kerja berbobot (*Weighted Workload* / $WW$) melalui persamaan $WW = \frac{\sum_{i=1}^{6} (\text{Rating}_i \times \text{Bobot}_i)}{15}$ (`[rujukan baku instrumen NASA-TLX perlu ditambahkan — Consensus: "Is NASA-TLX a valid and reliable measure of cognitive workload in human-computer interaction tasks?" | Elicit: "Hart Staveland 1988 Development of NASA-TLX Task Load Index"]`). Di akhir keseluruhan sesi, partisipan juga mengisi kuesioner pengalaman pengguna (*UX*) singkat guna menilai perbandingan kejelasan struktur, keterbacaan laporan, dan kenyamanan penelusuran antara berkas ekspor kedua alat.
3. Uji Statistik Berpasangan Dua Tahap: Selisih skor berpasangan antara Kondisi I dan Kondisi II terlebih dahulu diuji kenormalannya menggunakan uji *Shapiro-Wilk*. Apabila data selisih berdistribusi normal ($p > 0{,}05$), pengujian hipotesis dilanjutkan menggunakan uji parametrik *Paired Samples t-Test*, sedangkan apabila data tidak berdistribusi normal ($p \le 0{,}05$), digunakan uji non-parametrik *Wilcoxon Signed-Rank Test*.

#### 3.4.5 Pengujian Pendukung Kinerja Mesin Inti (*Supplementary Performance Benchmark*)

Sebagai informasi pendukung untuk memperkaya hasil dan pembahasan pada Bab IV, kinerja komputasi mesin analisis inti diukur secara bertingkat melalui *CLI Harness* hingga mencapai batas atas kapasitas antarmuka web sebesar 50 berkas dalam satu sesi. Pengujian ini mencatat total waktu eksekusi, laju pemrosesan berkas per detik (*throughput*), konsumsi memori puncak, dan stabilitas penyelesaian proses tanpa gangguan latensi jaringan publik maupun tampilan visual peramban.

## DAFTAR PUSTAKA

Apriliani, A., Hijjayanti, K., & Suhairoh, S. (2020). Analisis Keaslian Citra Dengan Menggunakan Exif Metadata. *CESS (Journal of Computer Engineering, System and Science)*, *5*(1), 84. https://doi.org/10.24114/cess.v5i1.15600

Bahreisy, M. N., Pratama, A. R., Munzi, G. G., & Wicaksana, Y. E. (2025). EXIF Metadata Feature Extraction to Improve Source Device Identification Accuracy in Digital Images within a Digital Forensics Approach. *JURNAL SISFOTEK GLOBAL*, *15*(2), 57. https://doi.org/10.38101/sisfotek.v15i2.15998

Böhme, R., & Kirchner, M. (2013). Counter-Forensics: Attacking Image Forensics. In H. T. Sencar & N. Memon (Eds.), *Digital Image Forensics* (pp. 327–366). Springer New York. https://doi.org/10.1007/978-1-4614-0757-7_12

Borges, M., Correa, C. M., & Silveira, M. S. (2022). Fundamental elements and characteristics for telling stories using data. *Journal on Interactive Systems*, *13*(1), 77–86. https://doi.org/10.5753/jis.2022.2330

Breitinger, F., Studiawan, H., & Hargreaves, C. (2025). SoK: Timeline based event reconstruction for digital forensics: Terminology, methodology, and current challenges. *Forensic Science International: Digital Investigation*, *53*, 301932. https://doi.org/10.1016/j.fsidi.2025.301932

Clark, J. M., & Paivio, A. (1991). Dual coding theory and education. *Educational Psychology Review*, *3*(3), 149–210. https://doi.org/10.1007/BF01320076

Ding, X., & Zou, H. (2011). Time based data forensic and cross-reference analysis. *Proceedings of the 2011 ACM Symposium on Applied Computing*, 185–190. https://doi.org/10.1145/1982185.1982227

Faulkner, L. (2003). Beyond the five-user assumption: Benefits of increased sample sizes in usability testing. *Behavior Research Methods, Instruments, & Computers*, *35*(3), 379–383. https://doi.org/10.3758/BF03195514

Fox, S., & Rey, V. F. (2024). A Cognitive Load Theory (CLT) Analysis of Machine Learning Explainability, Transparency, Interpretability, and Shared Interpretability. *Machine Learning and Knowledge Extraction*, *6*(3), 1494–1509. https://doi.org/10.3390/make6030071

Greenberg, J., Wu, M., Liu, W., & Liu, F. (2023). Metadata as Data Intelligence. *Data Intelligence*, *5*(1), 1–5. https://doi.org/10.1162/dint_e_00212

Hibshi, H., Vidas, T., & Cranor, L. (2011). Usability of Forensics Tools: A User Study. *2011 Sixth International Conference on IT Security Incident Management and IT Forensics*, 81–91. https://doi.org/10.1109/IMF.2011.19

Kent, K., Chevalier, S., Grance, T., & Dang, H. (2006). *Guide to integrating forensic techniques into incident response* (NIST SP 800-86). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-86

Kumar, H., Benjamin, K., & Kumar, S. (2025). Browser based EXIF metadata analysis tool for digital image investigation. *International Journal of Research Publication and Reviews*, *6*(5), 1525–1529. https://doi.org/10.55248/gengpi.6.0525.1635

Näslund, A. (2024). Image metadata. From information management to interpretative practice. *Museum Management and Curatorship*, *39*(4), 398–418. https://doi.org/10.1080/09647775.2022.2073562

Paivio, A. (1971). *Imagery and Verbal Processes*. Holt, Rinehart and Winston.

Prasoon, P., Maheswari, Arshad, M., & Yadav, A. K. (2025). FORENSIC ANALYSIS OF TEMPORAL INCONSISTENCIES AND METADATA DISCREPANCIES IN CCTV FOOTAGE: A CASE STUDY. *Quantum Journal of Engineering, Science and Technology*, *6*(4), 45–52. https://doi.org/10.55197/qjoest.v6i4.267

Reiter, E., & Dale, R. (2000). *Building natural language generation systems*. Cambridge University Press. https://doi.org/10.1017/CBO9780511519857

Sweller, J. (1988). Cognitive Load During Problem Solving: Effects on Learning. *Cognitive Science*, *12*(2), 257–285. https://doi.org/10.1207/s15516709cog1202_4

Thomee, B., Moreno, J. G., & Shamma, D. A. (2014). Who’s Time Is It Anyway?: Investigating the Accuracy of Camera Timestamps. *Proceedings of the 22nd ACM International Conference on Multimedia*, 909–912. https://doi.org/10.1145/2647868.2655066

Vanini, C., Gruber, J., Hargreaves, C., Benenson, Z., Freiling, F., & Breitinger, F. (2025). Understanding Strategies and Challenges of Timestamp Tampering for Improved Digital Forensic Event Reconstruction. *Proceedings of the Digital Forensics Doctoral Symposium*, 1–8. https://doi.org/10.1145/3712716.3712727

Yang, P., Zhou, C., Baracchi, D., Shullani, D., Zou, Y., & Piva, A. (2026). Forensic Analysis for Source Camera Identification from EXIF Metadata. *Journal of Imaging*, *12*(3), 110. https://doi.org/10.3390/jimaging12030110

Zheng, C., Shrivastava, A., & Owens, A. (2023). EXIF as Language: Learning Cross-Modal Associations between Images and Camera Metadata. *2023 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 6945–6956. https://doi.org/10.1109/CVPR52729.2023.00671

*(Rujukan baru untuk bagian geospasial, magic-byte, serta instrumen NASA-TLX pada Bab III akan dilengkapi oleh penulis sesuai ketersediaan akses unduhan)*
