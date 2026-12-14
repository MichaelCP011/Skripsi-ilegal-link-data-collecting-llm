# Panduan Membuat DESIGN.md yang Tidak Menghasilkan Desain AI-Slop

Dokumen ini merangkum cara kerja `DESIGN.md` sebagai standar sistem desain untuk agen AI, struktur 9 bagian resminya, serta prinsip teknis agar antarmuka yang dihasilkan tidak terlihat generik (AI-Slop).

## 1. Apa Itu DESIGN.md?

`DESIGN.md` adalah dokumen sistem desain berbasis teks (plain-text Markdown) yang berpasangan dengan `AGENTS.md`:
- `AGENTS.md` mengatur cara membangun kode (arsitektur, konvensi git, pengujian).
- `DESIGN.md` mengatur bagaimana antarmuka harus terlihat dan terasa (warna, tipografi, ritme spasi, perilaku komponen, dan batasan selera).

### Alur Kerja Pembuatan
1. **Mulai dari Referensi Nyata, Bukan Kata Sifat Abstrak:** Ekstrak token nyata (hex warna, skala tipografi, ketebalan border, radius sudut) dari referensi visual yang diinginkan.
2. **Deklarasikan Token Terstruktur (YAML Front Matter):** Muat blok YAML front matter berisi token bertipe (`colors`, `typography`, `spacing`, `rounded`, `motion`) di bagian paling atas.
3. **Susun 9 Bagian Standar Panduan Desain:** Ubah angka mentah menjadi aturan fungsional tentang di mana warna dipakai, bagaimana hover state bekerja, dan pola visual apa yang dilarang.
4. **Hubungkan ke Agen & Terapkan Taste Memory:** Letakkan `DESIGN.md` di root proyek web dan tautkan dari `AGENTS.md`. Setiap koreksi detail UI saat review diperbarui kembali ke dokumen ini.

## 2. Anatomi Struktur 9 Bagian Standar DESIGN.md

| No | Bagian | Isi & Fungsinya |
| :---: | :--- | :--- |
| 0 | YAML Front Matter | Token desain terstruktur (`colors`, `typography`, `spacing`, `rounded`, `motion`). |
| 1 | Visual Theme & Atmosphere | Mood, filosofi desain, kepadatan informasi, dan karakter visual utama. |
| 2 | Color Palette & Roles | Pengelompokan semantik (Surfaces, Accents, Text Hierarchy, Hairlines, Dark Bands) dengan hex eksak & batas kontras. |
| 3 | Typography Rules | Pasangan font, tabel hierarki lengkap (`px` dan `rem`), bobot numerik (`400`, `500`), `line-height`, dan `letter-spacing`. |
| 4 | Component Stylings | Kosakata komponen bernama (`btn-primary`, `btn-clay`, `editorial-card`, `prompt-input`, `oat-pill`, `top-nav`, `dark-showcase-band`) beserta state-nya. |
| 5 | Layout Principles | Skala spasi berbasis 4px/8px, lebar kontainer maksimal, filosofi whitespace, dan ritme antar-seksi. |
| 6 | Depth & Elevation | Tangga kedalaman permukaan (tonal stepping + hairline 1px, bukan drop-shadow berat). |
| 7 | Do's and Don'ts | Pagar pembatas yang secara eksplisit melarang pola visual generik AI-Slop. |
| 8 | Responsive Behavior | Breakpoint, ukuran minimal touch target (44px), strategi collapsing, dan perilaku media. |
| 9 | Agent Prompt Guide | CSS custom properties siap pakai, contoh prompt komponen, serta daftar periksa mandiri (7-point self-audit). |

## 3. Enam Prinsip Kunci Pencegah AI-Slop

1. **Nilai Eksak Mengalahkan Kata Sifat:** Tulis `#F5F4EF`, `1px solid #DEDCD1`, `radius 12px`, `padding 28px`, `box-shadow: none` alih-alih kata abstrak seperti "elegan" atau "bersih".
2. **Bagian Don'ts Lebih Bertenaga daripada Do's:** Larang secara eksplisit drop-shadow besar, sudut terlalu bulat, gradasi ungu/biru neon, emoji sebagai ikon, dan heading Serif terlalu tebal (700/800).
3. **Gunakan Elevasi Tonal (Tonal Stepping), Bukan Drop Shadow Berat:** Bangun kedalaman lewat pergeseran warna kertas hangat (`#FAF9F5` → `#F5F4EF` → `#F0EEE6` → `#FFFFFF`) dan garis `1px solid #DEDCD1`.
4. **Terapkan Aturan 80/20:** Pertahankan 80% ergonomi familiar dan kunci 20% karakter unik (Judul Serif ringan 400–500, lantai Warm Parchment `#FAF9F5`, aksen Terracotta `#D97757` hemat ≤10%).
5. **Ciptakan Kosakata Komponen Bernama:** Gunakan nama konsisten (`editorial-card`, `oat-pill`, `dark-showcase-band`, `prompt-input`).
6. **Paksa Ritme Layout Asimetris & Konten Nyata:** Variasikan kepadatan antar seksi (hero lega → split asimetris 5/7 → pita gelap `#141413` → daftar hairline) dengan ikon SVG monoline tipis (`1.5px–1.75px`) dan data nyata dari PostgreSQL.

## Referensi Proyek Ini

- Sistem desain utama (warna, font, komponen, guardrails): lihat [DESIGN-CLAUDE.md](./DESIGN-CLAUDE.md)
- Visualisasi tumpukan arsitektur isometrik 5 lapis: lihat [STACK.md](./STACK.md)
- Kotak input URL & pemilih model (Gemini 3.5 / 3.1 / SVM): lihat [SEARCH-LINK.md](./SEARCH-LINK.md)
- Grafik alur kerja (Workflow Pipeline Graph): lihat [PIPELINE.md](./PIPELINE.md)
