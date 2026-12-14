# SEARCH-LINK.md — Desain Kotak Input URL & Pemilih Model (AI Composer)

Referensi komponen: **AI Prompt Composer with Model Selector** (kartu komposer fokus melengkung lembut dengan pemilih mode, pemilih model ber-popover dengan tab `Favorit / Semua`, kolom pencarian model, tombol bintang favorit, serta tombol aksi bulat/persegi).

## Adaptasi untuk Portal Analisis URL (`src/components/ui/UrlComposer.tsx`)

Diintegrasikan ke dalam aplikasi web dengan token **Warm Editorial Intelligence (`DESIGN-CLAUDE.md`)** (`#FFFFFF` di atas `#FAF9F5`, border `1px solid #DEDCD1`, focus ring `#D97757`, tombol kirim `btn-clay` `#D97757`) serta fungsionalitas **asli** ke backend `/api/analisis-url`:

### 1. Pilihan Mode Analisis (Mode Selector Popover)
- **Analisis Penuh** *(default)* — mengirim teks bersih halaman ditambah metadata teknis (domain, TLD, status HTTP, validitas SSL, redirect) ke LLM.
- **Tanpa Metadata (Uji Banding)** — mengirim potongan teks konten saja tanpa informasi teknis URL/SSL, lalu menyimpannya sebagai `v1_web_tanpa_metadata` agar dosen/penguji dapat melihat langsung perbandingan ablasi BAB IV.

### 2. Pilihan Model Klasifikasi (Model Selector Popover + Tab Favorit/Semua + Pencarian)
- **`gemini-3.5-flash-lite`** *(Gemini 3.5 Flash Lite — Aktif, Free Tier 500 RPD, default favorit)*
- **`gemini-3.1-flash-lite`** *(Gemini 3.1 Flash Lite — Aktif, Free Tier 500 RPD, favorit)*
- **`svm-tfidf`** *(SVM + TF-IDF Baseline — Tahap Penelitian Berikutnya / Rencana ML Tradisional, ditampilkan transparan sebagai non-aktif agar tidak memalsukan hasil klasifikasi)*

### 3. Validasi & Interaksi
- Validasi URL pasca-interaksi (`:user-invalid` sesuai *Modern Web Guidance*) dengan petunjuk format di atas input.
- Mendukung `Enter` untuk langsung menjalankan pipeline asli serta tombol *quick-fill* (`oat-pill`) contoh situs resmi (`kompas.com`, `ojk.go.id`, `itb.ac.id`) untuk demo cepat.
