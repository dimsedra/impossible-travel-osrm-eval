# Dokumentasi Riset Skripsi

Katalog dokumen riset aktif untuk skripsi:
> **Evaluasi Empiris Deteksi *Impossible Travel* Berbasis Rasio Durasi Rute Jalan OSRM Dibandingkan Kecepatan Garis Lurus Haversine pada Forensik Metadata Citra Perjalanan Darat**

---

## Naskah Proposal
- [Proposal Penelitian (Bab I–III)](./proposal/proposal_penelitian.md): Latar belakang, rumusan masalah, landasan teori (*peer-reviewed* vs praktik industri), metodologi 2-sweep + *Rule Freeze*, dan daftar pustaka.

## Keputusan Arsitektur Utama
- [ADR-004: Pemfokusan Inti Skripsi ke Impossible Travel OSRM vs Haversine](./decisions/adr_004_focus_impossible_travel_osrm_duration.md): Pegangan utama arah riset yang telah disetujui dosen pembimbing (Pak Juri Pebrianto, 10 Des 2026).

## Rancangan & Audit Evaluasi
- [Laporan Audit Dataset DSTL Scotland 2019 & Baseline OSRM](./evaluation/dstl_audit_and_osrm_baseline.md): Hasil empiris Langkah 1 (audit `exiftool` *read-only* 736 foto) dan Langkah 2 (pengukuran awal OSRM Docker lokal vs Haversine, rasio *detour*, dan 6 batasan riil OSRM).
- [Protokol Evaluasi, Pemisahan Data Anti-Bocor & Klaim Falsifiable](./evaluation/evaluation_protocol.md): Pemisahan 50/50 Hari 1 vs Hari 2, resep gangguan `ExifTool` 6 tingkat (`75%`–`10%`), kalibrasi `FPR <= 5%` per irisan utama + *Rule Freeze*, syarat gagal (*falsification condition*), dan metrik biaya praktis.

## Telaah Pustaka & Visualisasi
- [Telaah Paper Breitinger dkk. (2025)](./literature/review_breitinger_et_al_2025.md): Ringkasan kerangka `TER-Model` dan celah riset terbuka pada rekonstruksi garis waktu forensik digital.
- [Lab Visual Interaktif: Haversine vs Durasi Rute Jalan OSRM](./report/20261203_impossible_travel_haversine_vs_osrm.html): Simulator interaktif *threshold sweep* dan kurva ROC live untuk ilustrasi konsep perbandingan kedua wasit.
