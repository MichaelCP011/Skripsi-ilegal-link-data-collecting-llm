---
name: "Warm Editorial Intelligence (Claude-Inspired)"
version: "1.0.0"
theme: "warm-editorial-minimal"
colors:
  light:
    canvas: "#FAF9F5"
    surface-soft: "#F5F4EF"
    surface-card: "#F0EEE6"
    surface-strong: "#E8E6DC"
    surface-elevated: "#FFFFFF"
    ink: "#141413"
    ink-secondary: "#30302E"
    ink-muted: "#5E5D59"
    ink-subtle: "#87867F"
    hairline: "#DEDCD1"
    hairline-strong: "#C2C0B6"
  dark:
    canvas: "#141413"
    surface-elevated: "#1F1E1C"
    surface-control: "#2A2926"
    ink: "#FAF9F5"
    ink-muted: "#A8A69E"
    ink-subtle: "#78766E"
    hairline: "#353431"
  brand:
    primary: "#D97757"
    primary-hover: "#C6613F"
    primary-soft: "#EBC9B7"
    on-primary: "#FAF9F5"
    accent-slate: "#6A9BCC"
    accent-sage: "#788C5D"
    accent-ochre: "#D4A259"
    error: "#B84A39"
typography:
  display-xl:
    fontFamily: "'Newsreader', 'Source Serif 4', Georgia, serif"
    fontSize: "3.5rem"
    fontWeight: 400
    lineHeight: 1.08
    letterSpacing: "-0.025em"
  display-lg:
    fontFamily: "'Newsreader', 'Source Serif 4', Georgia, serif"
    fontSize: "2.5rem"
    fontWeight: 400
    lineHeight: 1.12
    letterSpacing: "-0.02em"
  body-md:
    fontFamily: "'Plus Jakarta Sans', 'DM Sans', -apple-system, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  code:
    fontFamily: "'JetBrains Mono', 'IBM Plex Mono', monospace"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.6
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "64px"
  3xl: "96px"
rounded:
  none: "0px"
  sm: "6px"
  md: "8px"
  lg: "12px"
  xl: "16px"
  2xl: "24px"
  full: "9999px"
motion:
  state-change:
    duration: "150ms"
    easing: "cubic-bezier(0.2, 0, 0, 1)"
  surface-enter:
    duration: "240ms"
    easing: "cubic-bezier(0.16, 1, 0.3, 1)"
---

# DESIGN-CLAUDE.md — Warm Editorial Intelligence (Tema Terinspirasi Claude)

Dokumen ini adalah satu-satunya sumber kebenaran visual (*Single Source of Truth*) untuk seluruh pengembangan antarmuka proyek ini.

## 1. Visual Theme & Atmosphere

Estetika **Warm Editorial Intelligence**: tenang, hangat, intelektual, seperti publikasi riset bermutu tinggi di atas kertas gading hangat, dipadukan dengan interaktivitas perangkat lunak presisi.

- **Lantai Kertas Hangat:** Latar belakang utama halaman selalu `#FAF9F5`, bukan `#FFFFFF`.
- **Tipografi Serif Tenang:** Judul utama memakai `Newsreader` dengan bobot `400` atau `500` dan tracking rapat (`-0.02em` hingga `-0.025em`), tidak pernah `700`/`800`.
- **Kedalaman Tonal Tanpa Bayangan Berat:** Hierarki permukaan dibangun dari tangga warna `#FAF9F5` → `#F5F4EF` → `#F0EEE6` → `#FFFFFF` dan garis `1px solid #DEDCD1`.
- **Disiplin Aksen Terracotta:** `#D97757` dipakai hemat (≤ 5–10% layar) untuk CTA utama, fokus, indikator aktif, atau satu sorotan kunci per seksi.
- **Kontras Pita Gelap:** Seksi demonstrasi pipeline, terminal langsung, dan inspektor JSON memakai pita arang hangat `#141413` (`dark-showcase-band`) dengan kartu `#1F1E1C` dan garis `#353431`.
- **Kontrol Ringkas & Taktil:** Tombol utama sudut `8px` (`#141413` atau `#D97757`), tab/filter kecil menggunakan `oat-pill` (`#F0EEE6`, radius `9999px`).

## 2. Color Palette & Roles

### Light Mode Surfaces
- `--bg-canvas`: `#FAF9F5` (Warm Parchment — latar utama)
- `--bg-soft`: `#F5F4EF` (Soft Oat — pita sekunder, kontainer tabel lembut)
- `--bg-card`: `#F0EEE6` (Oat Card — kartu editorial, pil tidak aktif)
- `--bg-strong`: `#E8E6DC` (Oat Strong — tombol sekunder, chip kode, hover)
- `--bg-elevated`: `#FFFFFF` (Crisp Paper — input, prompt box, kartu interaktif terangkat, modal)

### Dark Mode & Contrast Bands
- `#141413` (Deep Warm Charcoal — pita showcase gelap, footer, tombol primary ink)
- `#1F1E1C` (Elevated Charcoal — kartu & panel di atas latar gelap)
- `#2A2926` (Control Dark — pil navigasi gelap, input gelap)
- `#353431` (Dark Hairline — garis tepi 1px mode gelap)

### Brand & Editorial Accents
- `--brand-primary`: `#D97757` (Terracotta Clay) · hover `#C6613F` · soft `#EBC9B7`
- `--accent-slate`: `#6A9BCC` (Editorial Slate Blue — visualisasi data & info)
- `--accent-sage`: `#788C5D` (Olive Sage — status sukses / legal aman)
- `--accent-ochre`: `#D4A259` (Warm Ochre — peringatan / kandidat imputasi)
- `--semantic-error`: `#B84A39` (Brick Red — status ilegal / galat / risiko tinggi)

### Text Hierarchy
- `#141413` (Charcoal Ink — judul & teks utama, kontras ~17.5:1)
- `#30302E` (Graphite — paragraf body panjang, kontras ~12.4:1)
- `#5E5D59` (Warm Slate — metadata, label, sub-deskripsi, kontras ~6.2:1)
- `#87867F` (Warm Gray — hanya untuk placeholder & catatan kaki kecil, dilarang untuk body text)
- `#FAF9F5` & `#A8A69E` (Ivory & Muted Ivory di atas pita gelap `#141413`)

## 3. Typography Rules

- **Editorial Serif:** `'Newsreader', 'Source Serif 4', Georgia, serif` (bobot `400` & `500` saja)
- **Functional Sans:** `'Plus Jakarta Sans', 'DM Sans', -apple-system, sans-serif` (hindari `Inter`)
- **Monospace:** `'JetBrains Mono', 'IBM Plex Mono', monospace`
- **Lebar baca editorial:** maksimal `62ch–68ch` (`680px`).

## 4. Component Stylings (Kosakata Bernama)

- `btn-primary`: bg `#141413`, teks `#FAF9F5`, hover `#30302E`, radius `8px`, padding `11px 20px`.
- `btn-clay`: bg `#D97757`, teks `#FAF9F5`, hover `#C6613F`, radius `8px`, maksimal 1 per layar.
- `btn-secondary`: bg `#E8E6DC` atau transparan + border `1px solid #DEDCD1`, teks `#141413`, radius `8px`.
- `oat-pill`: bg `#F0EEE6`, teks `#5E5D59`, radius `9999px`; aktif: `#141413` teks `#FAF9F5` (light) / `#FAF9F5` teks `#141413` (dark).
- `editorial-card`: bg `#F5F4EF` (atau `#FFFFFF` jika interaktif), border `1px solid #DEDCD1`, radius `12px`, padding `28px`, `box-shadow: none`.
- `prompt-input`: bg `#FFFFFF`, border `1px solid #DEDCD1`, radius `16px`, `focus-within` border `#D97757` + ring `0 0 0 3px rgba(217, 119, 87, 0.20)`.
- `dark-showcase-band`: bg `#141413`, teks `#FAF9F5`, panel dalam `#1F1E1C`, border `1px solid #353431`.
- `top-nav`: tinggi `64px`, sticky, `rgba(250, 249, 245, 0.92)`, `backdrop-filter: blur(8px)`, border bawah `1px solid #DEDCD1`.

## 5. Layout Principles & 6. Depth

- Basis spasi kelipatan `4px`, kontainer maksimal `1180px`, ritme kepadatan bergantian (*alternating density*).
- Elevasi menggunakan tangga warna permukaan dan `1px solid #DEDCD1`, bayangan ultra-halus hanya pada input fokus (`rgba(20,20,19,0.04)`) dan modal (`rgba(20,20,19,0.09)`).

## 7. Do's and Don'ts (Guardrails Anti-AI-Slop)

- **DO:** Gunakan `#FAF9F5`, judul Serif bobot 400/500, aksen `#D97757` ≤ 10%, ikon SVG monoline tipis (`1.5–1.75px`), hairline `1px solid #DEDCD1`, microcopy spesifik, detail craft (`01 / 02 / 03`, indikator status, shortcut).
- **DON'T:** Nol `#FFFFFF` untuk dasar seluruh halaman, nol `#000000` untuk mode gelap, nol warna ungu/indigo `#6366F1` atau gradasi neon, nol emoji sebagai ikon UI, nol `border-left` tebal warna-warni pada kartu, nol `shadow-lg`/`shadow-2xl`, nol `Inter` sebagai font utama, nol metrik palsu, nol animasi memantul (`bounce`).

## 8. Responsive Behavior & 9. Self-Audit

- Breakpoints: `<640px` (1 kolom, 20px), `640–1023px` (2 kolom, 32px), `1024–1279px` (12 kolom, 40px), `≥1280px` (maks 1180px).
- Touch target minimal `44px` di layar `<768px`.
- Wajib lolos 7 poin self-audit: `#FAF9F5` / `#141413`, nol emoji, Serif 400/500, nol gradasi ungu/shadow tebal, `#D97757` ≤ 10%, `#87867F` bukan body text, ritme layout bervariasi.


---

## 10. Taste Memory — Keputusan Desain Khusus Proyek Ini

- **Urutan Halaman Utama (Search-Engine First):**
  1. **Kotak Tempel URL (`UrlComposer`)** paling atas dengan ruang napas lega (`py-20` s.d. `py-28`) seperti search engine / Claude; dropdown mode & model membuka ke bawah.
  2. **Alur Eksekusi (`PipelineGraph`)** dengan jarak vertikal lapang (`py-20` s.d. `py-28`), pola U / serpentine (`01 → 02 → 03 ↓ 04 → 05 → 06`), dan panel hasil gelap (`dark-showcase-band`) hanya tampil saat ada eksekusi aktif agar tampilan awal tidak sesak.
  3. **Arsitektur (`SystemStackHero`)** di bagian bawah sebagai visualisasi 3D interaktif 5 lapisan sistem.
- **Tanpa Jejak Audit Langsung:** Bagian riwayat audit di halaman depan dihapus; riwayat uji web cukup diakses lewat tab **Database → Uji Web**.
- **Disiplin Teks Ringkas (Anti Pemborosan Kata):** Hindari judul bertele-tele atau imbuhan kurung berlebihan (misal gunakan **`Alur Eksekusi`**, bukan `"Alur Eksekusi Langsung (Workflow Graph)"`; gunakan **`Database`**, **`Visualisasi`**, **`Arsitektur`**).
