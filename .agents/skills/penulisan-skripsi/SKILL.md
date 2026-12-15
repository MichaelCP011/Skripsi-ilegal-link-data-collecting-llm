---
name: penulisan-skripsi
description: >-
  Panduan penulisan skripsi S1 Institut Teknologi PLN (ITPLN) sesuai PD-A03-2-003-03
  Pedoman Tugas Akhir ITPLN 2025, bergaya Bahasa Indonesia akademik yang natural
  (anti AI-slop), wajib sitasi berpengantar berbasis jurnal terverifikasi,
  metodologi CRISP-DM, analisis mendalam arsitektur LLM, flowchart standar Tabel 7
  ITPLN, serta format Word/PDF resmi. Gunakan skill ini setiap kali menulis,
  merevisi, atau memformat draf BAB I–V, abstrak, atau diagram di folder Draft_Skripsi.
---

# Panduan Penulisan Skripsi ITPLN 2025 (Natural, Berbasis Jurnal & Anti AI-Slop)

Skill ini memastikan seluruh naskah skripsi di `D:\SKRIPSI\Draft_Skripsi\` mematuhi **PD-A03-2-003-03 Pedoman Tugas Akhir ITPLN 2025**, standar akademik S1 (setiap pernyataan berbasis pustaka dengan kalimat pengantar sitasi), sekaligus tetap terbaca alami tanpa gaya klise AI.

## 1. Identitas & Ruang Lingkup Penelitian
- **Judul Sementara (15 kata — batas maks 15 kata sampul ITPLN):**
  *Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman*
- **Paradigma Pemodelan:** **Klasifikasi** multi-kategori (bukan *clustering*, karena sistem menghasilkan label kategori, status legalitas, status keamanan, dan skor risiko secara eksplisit).
- **Kerangka Metodologi (BAB III):** **CRISP-DM** (*Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, *Deployment*) mengacu pada Schröer et al. (2021), Brzozowska et al. (2023), dan Chapman et al. (2000).
- **Pendalaman Teknis Wajib:** Penjelasan mendalam **arsitektur dan formulasi matematis LLM** (tokenisasi, *embedding*, *positional encoding*, *scaled dot-product self-attention*, *multi-head attention*, *feed-forward network*, *autoregressive softmax decoding*, serta *structured JSON output*), ditambah definisi operasional situs **Legal, Ilegal, Aman, dan Tidak Aman**.

## 2. Struktur Folder `D:\SKRIPSI\Draft_Skripsi\`
- `BAB I/`, `BAB II/`, `BAB III/`, `BAB IV/`, `BAB V/` — naskah per bab (`.md`, `.docx`, `.pdf`).
- `Gambar/` — seluruh gambar diagram/grafik beresolusi 300 DPI (`.png`).
- `Program/` — skrip pembangkit diagram, Word/PDF, dan konverter PDF→MD (`konversi_pdf_ke_md.py`).
- `Referensi/` — `PDF/` (file PDF jurnal asli), `Markdown/` (hasil konversi teks hemat token), `Daftar_Jurnal_Terverifikasi.md`, dan `referensi_skripsi.bib` (siap impor Mendeley).
- `Pedoman dan panduan/` — Pedoman resmi ITPLN 2025, `Pedoman_ITPLN_2025_Ringkas.md`, dan panduan prompt.

> **Hemat Token:** Jangan membaca ulang file PDF panjang secara berulang. Selalu jalankan `.\.venv\Scripts\python.exe Draft_Skripsi\Program\konversi_pdf_ke_md.py` sekali untuk PDF baru, lalu rujuk berkas Markdown di `Referensi/Markdown/` atau `Pedoman dan panduan/Pedoman_ITPLN_2025_Ringkas.md`.

## 3. Aturan Wajib Sitasi & Pustaka (Standar S1 + ITPLN 2025)
1. **Setiap Klaim Harus Berbasis Jurnal:** Setiap definisi, teori, fakta/statistik, metode, maupun pembenaran arsitektur **wajib merujuk pustaka asli dan terverifikasi** di `Draft_Skripsi/Referensi/`. Dilarang keras mengarang penulis, judul, tahun, atau DOI.
2. **Wajib Menggunakan Kata Pengantar / Penghubung Sitasi:** Jangan menempelkan nomor sitasi `[1]` secara mentah di ujung kalimat tanpa pengantar. Gunakan kalimat penghubung akademik yang mengalir, misalnya:
   - *"Menurut Schröer et al. [1], CRISP-DM tetap menjadi standar utama dalam proyek data mining..."*
   - *"Berdasarkan kajian Brzozowska et al. [2], tahap persiapan data merupakan fase yang paling memakan waktu..."*
   - *"Sejalan dengan penelitian Vaswani et al. [3], mekanisme self-attention memungkinkan model menangkap hubungan antar-token..."*
   - *"Hasil ini selaras dengan temuan [penulis] et al. [X] yang menunjukkan bahwa..."*
3. **Syarat Kuantitas & Kredibilitas ITPLN 2025:**
   - Minimal **20 pustaka** untuk Skripsi (minimal 15 kutipan pada draft artikel publikasi Lampiran 33).
   - **WAJIB minimal 5 karya ilmiah dosen Institut Teknologi PLN (ITPLN)** (Lampiran 25 No. 10).
   - Utamakan terbitan **1–10 tahun terakhir** (2017–2026) dari jurnal bereputasi, prosiding konferensi, buku teks, atau dokumen resmi `.go.id`/`.gov`/`.ac.id`. **Dilarang** mengutip Wikipedia, forum, atau blog `.com`/`.org`/`.net` perorangan.
   - Format sitasi: **IEEE** `[1]`, `[2]` secara berurutan (kelola via **Mendeley** memakai `referensi_skripsi.bib`).
   - Target kemiripan **Turnitin < 30%**: wajib parafrase penuh dengan kalimat sendiri, bukan salin-tempel terjemahan mentah.

## 4. Gaya Bahasa Natural (Anti AI-Slop)
- Gunakan Bahasa Indonesia akademik yang baku, jernih, dan enak dibaca (boleh memakai sudut pandang orang pertama *"saya"* secara wajar dan bervariasi saat menjelaskan langkah/keputusan rancangan penelitian, sesuai gaya penulisan yang disepakati).
- **Hindari tanda kurung terjemahan Inggris berlebihan** (cukup tulis istilah asing yang sudah umum dalam huruf miring *italic* sesuai PUEBI/ITPLN, misalnya *Data Warehouse*, *crawling*, *tokenization*, *self-attention*).
- **Hindari tanda pisah panjang (`—`)** di tengah kalimat dan hindari pola daftar kaku `**Judul Tebal:** penjelasan panjang` secara berulang; utamakan paragraf naratif yang mengalir.
- Pada **BAB I.3 Tujuan**, wajib memakai kata kerja terukur (*mengidentifikasi, menganalisis, merancang, membangun, menguji*) dan **hindari** kata *mengetahui, melihat, memahami*.
- Penulisan angka mengikuti ITPLN: koma untuk desimal (`0,85`), titik untuk ribuan lebih dari 4 digit (`107.830`).

## 5. Standar Diagram & Flowchart (Tabel 7 Pedoman ITPLN, Hal. 54)
- **Gambar CRISP-DM:** Menampilkan 6 fase siklus CRISP-DM beserta pemetaan konkretnya pada penelitian ini.
- **Flowchart Formal (Simbol Baku Tabel 7 ITPLN):** Terminator (kapsul), Data I/O (jajar genjang), Process (persegi panjang), Predefined Process (kotak bergaris ganda), Decision (belah ketupat), Penyimpanan basis data (silinder), Connector (lingkaran), Document, dan panah rapi disertai legenda.
- **Diagram Alur Rinci:** Menjabarkan arsitektur sistem, aliran data, dan mekanisme kerja LLM secara visual dan jelas.

## 6. Format Dokumen Resmi Word/PDF ITPLN 2025 (Hal. 42–56)
- **Kertas & Margin:** A4 (21 × 29,7 cm) · **Atas 3,5 cm, Kiri 4 cm, Kanan 2,0 cm, Bawah 3,5 cm**.
- **Font & Paragraf:** Times New Roman **12 pt** (isi) dan **10 pt** (tabel), spasi **1,5**, rata kanan-kiri (*justify*), indentasi awal paragraf.
- **Judul & Sub-bab:** Judul BAB **14 pt Bold KAPITAL center** (jarak 3 baris ke awal paragraf); Sub-bab **12 pt Bold Title Case**; Sub-sub-sub bab **12 pt Italic Title Case** (tidak bold).
- **Penomoran Halaman:** Tengah bawah (1,5 cm dari tepi bawah); Romawi kecil untuk bagian awal, Arab untuk isi & akhir.
- **Tabel & Gambar:** Tabel memakai **3 garis horizontal tanpa garis vertikal** (judul di atas tabel); gambar dengan judul di bawah tengah; aktifkan `keep_with_next` pada judul & header tabel.
- **Panjang Naskah:** Minimal 60 halaman isi (5.000–20.000 kata), dengan **BAB II maksimal 10% total halaman** dan tidak melebihi BAB IV.
- **Verifikasi Wajib:** Periksa seluruh gambar `.png` dan setiap halaman PDF hasil ekspor secara visual sebelum diserahkan.
