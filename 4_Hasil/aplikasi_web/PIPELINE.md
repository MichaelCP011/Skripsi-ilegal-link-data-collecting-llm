# PIPELINE.md — Desain Alur Kerja Pipeline Beranimasi

Referensi pola komponen: **Workflow Pipeline Graph** (terinspirasi React Bits Pro `Pipeline` — grafik alur kerja di mana tiap langkah berjalan secara bertahap seiring aliran paket data antar node).

> Catatan: Registry resmi `@reactbits-starter/pipeline-tw` memerlukan lisensi berbayar React Bits Pro, sehingga dalam aplikasi web skripsi ini dibangun implementasi kustom berstandar produksi di `src/components/ui/PipelineGraph.tsx` menggunakan `motion/react` + jalur SVG presisi tanpa ketergantungan lisensi eksternal, dengan palet **Warm Editorial Intelligence (`DESIGN-CLAUDE.md`)**.

## Arsitektur Node Alur Penelitian (6 Node + Umpan Balik PostgreSQL)

1. **01 · Input URL Target** — menerima URL nyata dari `UrlComposer` beserta pilihan model (`gemini-3.5-flash-lite` / `gemini-3.1-flash-lite`) dan mode analisis (`Analisis Penuh` / `Tanpa Metadata`).
2. **02 · Crawling & Passive Scan** — eksekusi HTTP GET aman (non-JS), cek DNS/IP, validitas sertifikat SSL/TLS, dan pelacakan rantai redirect.
3. **03 · Data Warehouse (PostgreSQL)** — ETL normalisasi URL, ekstraksi TLD, sidik jari SHA-256, dan penulisan nyata ke `stg_hasil_crawl`, `dim_situs`, `dim_konten`, `fakta_crawl_situs`, serta `mart_situs_siap_model`.
4. **04 · Hasil Data Collecting** — pratinjau judul, deskripsi meta, bahasa, jumlah kata, tautan keluar, dan potongan teks bersih siap kirim.
5. **05 · Pemodelan LLM (Gemini API)** — pengiriman 1 panggilan asli Gemini API dengan *Structured Output JSON* 9 kategori.
6. **06 · Output & Tabel Fakta** — keluaran skor risiko `0–100`, legalitas, indikator temuan, ringkasan Bahasa Indonesia, serta **garis umpan balik putus-putus** kembali ke Node 03 (`fakta_hasil_analisis_llm` JSONB).

## Perilaku Animasi & Tata Letak Serpentine (Selaras `DESIGN-CLAUDE.md` & `prefers-reduced-motion`)

- **Tata letak desktop pola U / ular (*serpentine*) 5-kolom × 3-baris:** Baris atas mengalir kiri-ke-kanan (**Tahap 01 → 02 → 03**), kemudian **turun lurus ke bawah** dari Tahap 03 ke **Tahap 04**, lalu baris bawah mengalir kanan-ke-kiri (**Tahap 04 → 05 → 06**) tanpa garis menyilang panjang.
- **Jalur umpan balik ortogonal tanpa tabrakan:** Dari bagian atas Tahap 06 (kiri bawah), garis putus-putus berbelok rapi di koridor tengah berlabel `Simpan balik JSONB ke Data Warehouse` dan masuk ke sisi kiri bawah Tahap 03 tanpa memotong jalur lurus 03 ↓ 04.
- Saat setiap tahap aktif (berdasarkan stream NDJSON nyata dari `/api/analisis-url`), **paket cahaya terracotta (`#D97757`)** mengalir di sepanjang jalur penghubung SVG menuju node aktif.
- Node yang selesai berubah batasnya ke Olive Sage (`#788C5D`) dengan tanda centang monoline dan metrik nyata (ms, `id_situs`, `id_analisis`).
- Seluruh animasi menghormati `useReducedMotion()` agar tetap nyaman bagi pengguna dengan preferensi gerak minimal.
