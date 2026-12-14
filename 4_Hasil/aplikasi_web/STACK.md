# STACK.md — Visualisasi Tumpukan Arsitektur Sistem Isometrik 5 Lapis

Referensi komponen: **Syntra Isometric Ceramic Stack** (tumpukan pelat isometrik 2:1 berbasis SVG + `motion/react` yang mekar secara mulus saat di-hover/tap dengan garis penghubung hairline, titik cahaya animasi, kartu melayang di kiri-kanan, dan lantai grid isometrik dengan spotlight kursor).

## Adaptasi untuk Proyek Skripsi (`src/components/ui/SystemStackHero.tsx`)

Komponen diintegrasikan di `src/components/ui/SystemStackHero.tsx` dengan dependensi `motion`, `lucide-react`, dan utilitas `cn` (`src/lib/cn.ts`), diselaraskan dengan token **Warm Editorial Intelligence (`DESIGN-CLAUDE.md`)** (`#FAF9F5`, `#141413`, `#DEDCD1`, aksen Terracotta `#D97757`) serta memetakan 5 lapis nyata sistem penelitian dari bawah ke atas:

1. **Lapis 01 (Bawah) — Pengumpulan Data (`1_Data_Collecting`)**
   - Komponen: Go Worker Pool · YouTube API · Search API · 6 Feed Publik
   - Data masuk dari dasar tumpukan (`107.830` rekaman crawl).
2. **Lapis 02 — Data Warehouse (`2_Data_Warehouse`)**
   - Komponen: PostgreSQL 16 · Staging · ETL · Deduplikasi SHA-256
   - Merapikan dan menghapus duplikasi menjadi `101.109` situs unik.
3. **Lapis 03 (MAIN LAYER — Celah Cahaya Terracotta `#D97757`) — Pemodelan LLM (`3_Modelling`)**
   - Komponen: Gemini 3.5 & 3.1 Flash Lite · Analisis Semantik · Skema JSON 9 Kategori
   - Lapisan inti dengan cincin orbital dan pendaran terracotta terkendali.
4. **Lapis 04 — Data Mart Bersih (`mart_situs_siap_model`)**
   - Komponen: `31.955` Situs Aktif · Konten Unik SHA-256 · Audit Data Imputation
   - Lapisan data terkurasi (~30%) siap untuk LLM maupun ML tradisional.
5. **Lapis 05 (Atas) — Hasil & Penyajian (`4_Hasil`)**
   - Komponen: `fakta_hasil_analisis_llm` · Statistik BAB IV · Portal Web Interaktif
   - Keluaran akhir yang dapat diaudit dosen pembimbing dan penguji.

## Interaksi & Aksesibilitas
- **Desktop:** arahkan kursor (*hover*) pada inti isometrik atau kartu lapisan untuk memekarkan 5 pelat dengan fisika pegas (`stiffness: 105, damping: 25`), memunculkan garis penghubung dan titik aliran data terracotta, serta paralaks lembut mengikuti kursor.
- **Mobile / Keyboard:** klik atau tekan `Enter`/`Space` pada tombol inti untuk membuka/menutup tumpukan, dengan daftar kartu rapi di bawah visual pada layar kecil.
- Seluruh gerakan otomatis berhenti bila `prefers-reduced-motion: reduce` aktif atau tab browser tidak terlihat.
