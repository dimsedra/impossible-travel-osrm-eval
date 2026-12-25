# Repositori Riset Skripsi ExifSense

Katalog dokumen riset, kontrak perancangan, dan keputusan arsitektur untuk skripsi:
> **Penerapan Template-Based NLG dan Rekonstruksi Timeline Spasio-Temporal Berbasis Web Client-Side untuk Analisis Metadata Citra Digital**

---

## Kontrak Acuan (Contracts)

- [Kontrak Rencana Induk Skripsi](./contracts/master_scope_contract.md): Sumber acuan tunggal (Single Source of Truth) cakupan penelitian, arsitektur ExifSense Web client-side dan mesin inti uji CLI, batasan format serta batas 50 berkas, tata kelola working copy dari dataset DSTL 2019, protokol 5 pilar pengujian empiris, dan pemetaan bab skripsi.

---

## Rancangan Evaluasi (Evaluation)

- [Kerangka Klaim Falsifiable dan Metrik Evaluasi (Fokus Impossible Travel OSRM vs Haversine)](./evaluation/falsifiable_claims_and_metrics.md): Rancangan evaluasi aktif selaras ADR-004 dan masukan pembimbing (10 Des 2026) untuk domain perjalanan darat, mencakup pemisahan data anti-bocor (*Lembar Belajar / Kalibrasi* vs *Lembar Ujian / Test*), evaluasi dua sumbu (*threshold sweep* ROC/AUC × *perturbation sweep* tingkat kesulitan gangguan), dimensi biaya praktis (latensi `ms`, *Coverage / Routing Failure Rate*, dan *Resource Footprint*), prasyarat audit `exiftool` DSTL, serta *sanity check* integritas Pilar 1.
- [Laporan Audit Dataset DSTL Scotland 2019 & Pengukuran Awal OSRM vs Haversine](./evaluation/dstl_audit_and_osrm_baseline.md): Hasil empiris Langkah 1 (audit `exiftool` *read-only* 736 foto DSTL: 100% lolos Pilar 1, 1 perangkat Nexus 5X, 2 hari perjalanan darat 368 vs 368 foto, dan 4 anomali bawaan data asli) serta Langkah 2 (pengukuran OSRM lokal Docker Skotlandia: 100% *coverage*, median latensi `0,41 ms`, *detour* hingga `2,24x–2,63x`, 6 batasan riil OSRM, dan bukti perlunya kalibrasi empiris batas vonis serta evaluasi lintas pita jarak).
- [Rencana Pemisahan Data (Data Split Plan) & Protokol Eksperimen Anti-Bocor](./evaluation/data_split_plan.md): Rancangan terkunci Langkah 3 mengenai pemisahan 50/50 per hari & koridor perjalanan (**Hari 1 = Kelompok A / Lembar Belajar**, **Hari 2 = Kelompok B / Lembar Ujian**), evaluasi transparan seluruh pasangan & rincian akurasi per pita jarak (`< 200 m`, `200 m–1 km`, `1–5 km`, `>= 5 km` — meminjam *engine* ExifSense tanpa mencampuradukkan desain produk ke protokol uji), resep pemotongan jeda waktu `DateTimeOriginal` via `ExifTool` dalam 6 tingkat kesulitan (`75%`, `60%`, `50%`, `40%`, `25%`, `10%`, rasio 1:1 bebas *cherry-picking*), serta prosedur kalibrasi setara (`FPR <= 5%`) dan *Rule Freeze*.

---

## Naskah Proposal

- [Proposal Penelitian (Versi Baru — Fokus Impossible Travel OSRM vs Haversine)](./proposal/proposal_penelitian.md): Naskah proposal baru hasil perombakan penuh selaras ADR-004, hasil audit DSTL (Langkah 1 & 2), dan *Data Split Plan* (Langkah 3) — mencakup Bab I Pendahuluan, Bab II Landasan Teori (dengan pemisahan tegas praktik industri vs *peer-reviewed*), Bab III Metodologi 2-Sweep + *Rule Freeze*, serta Daftar Pustaka.
- [Arsip Proposal Lama (NLG & Timeline Web Client-Side — Legacy)](./proposal/archive/20261202_proposal_nlg_timeline_legacy.md): Arsip historis naskah proposal versi sebelumnya sebelum pemfokusan ADR-004.

---

## Keputusan Arsitektur (Architectural Decisions)

- [ADR-001: Hybrid OSRM Endpoint Strategy](./decisions/adr_001_osrm_endpoint_strategy.md): Menjaga server demo publik OSRM sebagai konfigurasi bawaan (default) dan menyediakan opsi penimpaan (override) ke OSRM lokal berbasis Docker untuk pengujian skalabilitas riset.
- [ADR-002: Reposisi ExifSense Menjadi Wasit Koherensi Kronologi Spasio-Temporal](./decisions/adr_002_timeline_coherence_referee.md): Keputusan (*Accepted*) perubahan peran ExifSense dari komentator pasif menjadi wasit koherensi kronologi deterministik (kelayakan jangkar bukti waktu/GPS/perangkat, deteksi *outlier* peristiwa, kewajaran kecepatan dan konflik lokasi bersamaan, serta konsistensi metadata internal) yang ditangani bertahap satu per satu agar sistem memiliki putusan yang dapat diuji benar-salahnya secara objektif.
- [ADR-003: Adaptasi ST-DBSCAN dan Parameter Operasional untuk Pilar 2](./decisions/adr_003_pillar2_st_dbscan_event_coherence.md): Catatan keputusan (*Superseded* oleh ADR-004) mengenai adaptasi ST-DBSCAN (Birant & Kut, 2007) untuk Pilar 2 yang ditangguhkan setelah masukan pembimbing agar skripsi fokus pada satu pertanyaan penelitian yang memiliki kebaruan lebih kuat.
- [ADR-004: Pemfokusan Inti Skripsi ke Deteksi Impossible Travel Berbasis Durasi Rute Jalan OSRM vs Garis Lurus Haversine Lintas Threshold](./decisions/adr_004_focus_impossible_travel_osrm_duration.md): Keputusan (*Accepted*, disetujui lanjut oleh pembimbing 10 Des 2026) pegangan utama anti *cold-context* yang memfokuskan inti skripsi pada adu Wasit Baru (rasio durasi rute jalan OSRM `t_OSRM / Delta_t_EXIF`) vs Wasit Lama (kecepatan garis lurus Haversine) dengan dua sumbu uji (*threshold sweep* × besaran gangguan), pemisahan *Lembar Belajar vs Lembar Ujian*, posisi NLG sebagai penyampai hasil dan *user testing* sebagai opsional, serta 3 target audit DSTL berikutnya.

---

## Telaah Pustaka dan Catatan Riset (Literature Reviews)

- [Telaah Paper Yang dkk. (2026)](./literature/review_yang_et_al_2026.md): Ringkasan objektif penelitian identifikasi sumber kamera berbasis EXIF dan pohon keputusan CART, titik temu dan batas pembeda terhadap ExifSense, serta catatan audit transparansi narasi dan sinkronisasi kamus untuk ditindaklanjuti nanti.
- [Telaah Paper Breitinger dkk. (2025)](./literature/review_breitinger_et_al_2025.md): Ringkasan kerangka `TER-Model` dan tujuh celah riset terbuka (*Research Gaps*) pada rekonstruksi garis waktu forensik digital, mencakup pemisahan fakta dan tafsir, pelaporan netral atas data hilang, keterlacakan ke data mentah, serta risiko halusinasi LLM.
- [Telaah Paper Hibshi dkk. (2011)](./literature/review_hibshi_et_al_2011.md): Ringkasan studi wawancara dan survei kebergunaan alat forensik digital (115 responden), mencakup heterogenitas latar belakang teknis pengguna, kepadatan informasi (*information overload*), beban pelaporan manual, serta perlunya desain bertingkat bagi pengguna non-spesialis.

---

## Laporan Visual (Reports)

- [ST-DBSCAN untuk Pilar 2 ExifSense (Penjelasan Visual & Simulator)](./report/20261202_st_dbscan_pillar2_explainer.html): Laporan HTML interaktif yang membedah cara kerja ST-DBSCAN (Birant & Kut, 2007), adaptasinya ke Haversine + waktu EXIF, perbandingan metode pada data nyata DSTL 2019, serta simulator interaktif dengan slider `Eps1`/`Eps2` untuk 4 skenario uji.
- [Adu Wasit ExifSense: Garis Lurus (Haversine) vs Durasi Rute Jalan (OSRM)](./report/20261203_impossible_travel_haversine_vs_osrm.html): Lab visual interaktif yang menjelaskan arahan pembimbing mengenai *impossible travel* berbasis durasi rute jalan OSRM vs garis lurus Haversine, slider "tes mata" (threshold sweep), peta sebaran titik tumpang tindih vs celah bersih, dan kurva ROC live.
