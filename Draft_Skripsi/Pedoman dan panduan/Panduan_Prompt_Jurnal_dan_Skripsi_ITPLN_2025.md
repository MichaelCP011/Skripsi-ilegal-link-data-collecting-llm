# Panduan Ringkas Pedoman TA ITPLN 2025 & Paket Prompt Pencarian Jurnal / Skripsi

Dokumen ini disusun berdasarkan **PD-A03-2-003-03 Pedoman Tugas Akhir Institut Teknologi PLN (Revisi ke-3, 10 Februari 2025)** serta catatan revisi dosen pembimbing.

---

## 1. Poin Wajib Pedoman TA ITPLN 2025 (Wajib Dicek Sebelum Menulis)

| Aspek | Ketentuan Resmi ITPLN 2025 | Referensi Halaman Pedoman |
| --- | --- | --- |
| **Jumlah Referensi** | Minimal **20 pustaka** untuk Skripsi/TA (dan minimal **15 kutipan** untuk draft artikel jurnal syarat yudisium) | Hal. 33 & Lampiran 33 (Hal. 106) |
| **Referensi Dosen ITPLN** | **WAJIB minimal 5 karya ilmiah dosen ITPLN** tercantum di Daftar Pustaka | **Lampiran 25 No. 10 (Hal. 95)** |
| **Kemutakhiran Jurnal** | Terbit dalam **1–10 tahun terakhir** (prioritaskan 2020–2026) | Hal. 34 |
| **Kredibilitas Sumber** | Jurnal ilmiah bereputasi, prosiding, buku, paten, regulasi pemerintah (`.go.id`/`.gov`/`.ac.id`). **Dilarang**: Wikipedia, forum, blog/situs `.com`/`.org`/`.net` perorangan | Hal. 34, 57–58 |
| **Manajemen Sitasi** | **Wajib Mendeley** (*automatic citation*, tidak manual). Gaya **IEEE** (nomor `[1]`, `[2]`, berurut kemunculan) atau **APA** (Lampiran 33 artikel jurnal wajib IEEE) | Hal. 22, 34, 57–58, 106 |
| **Batas Plagiasi** | Turnitin maksimal **< 30%** (S1) | Hal. 22 & Lampiran 25 (Hal. 95) |
| **Format Halaman** | A4, **Times New Roman 12 pt**, spasi **1,5**, margin **Atas 3,5 cm, Kiri 4 cm, Kanan 2,0 cm, Bawah 3,5 cm**, nomor halaman tengah bawah (1,5 cm) | Hal. 42–43 |
| **Panjang Naskah** | Minimal **60 halaman** isi (5.000–20.000 kata, di luar daftar pustaka & lampiran). **BAB II maks 10% total halaman** dan tidak melebihi BAB IV | Hal. 29, 43 |
| **Judul & Abstrak** | Judul maks **15–20 kata** (piramida terbalik). Abstrak ID + EN dalam 1 halaman, 1 paragraf spasi 1, **150–250 kata**, maks **5 kata kunci** urut abjad, tanpa sitasi/gambar/tabel | Hal. 23, 25, Lampiran 4, 7, 8 |
| **Aturan Tujuan (BAB I)** | Pakai kata kerja terukur (*mengidentifikasi, menganalisis, merancang, membangun, menguji*). **Hindari** kata *mengetahui, melihat, memahami* | Hal. 27 |
| **Tabel & Bagan Alir** | Tabel tanpa garis vertikal (3 garis horizontal utama), judul tabel di atas, judul gambar di bawah. Flowchart memakai simbol standar (Terminator, I/O, Process, Decision, Connector, Document) | Hal. 46–56 |

### Susunan Resmi Skripsi (Tabel 3 No. 1, Hal. 35–36)
- **BAB I PENDAHULUAN:** 1.1 Latar Belakang · 1.2 Rumusan Masalah · 1.3 Tujuan · 1.4 Manfaat · 1.5 Ruang Lingkup Masalah · 1.6 Kebaharuan · 1.7 Hipotesis *(jika ada)*
- **BAB II TINJAUAN PUSTAKA:** 2.1 Penelitian yang Relevan · 2.2 Landasan Teori · 2.3 Kerangka Pemikiran *(opsional)*
- **BAB III METODOLOGI PENELITIAN:** 3.1 Tempat dan Waktu Penelitian · 3.2 Desain Penelitian *(CRISP-DM + Definisi Operasional + Flowchart)* · 3.3 Metode Pengumpulan Data · 3.4 Metode Analisis Data · 3.5 Jadwal Penelitian *(6 bulan)*
- **BAB IV HASIL DAN PEMBAHASAN:** 4.1 Hasil · 4.2 Pembahasan *(tingkat event, pattern, structure + dukungan pustaka)*
- **BAB V PENUTUP:** 5.1 Kesimpulan · 5.2 Saran

---

## 2. Pemetaan 4 Revisi Dosen Pembimbing ke Rancangan Penelitian

### A. Definisi Operasional Kriteria Situs (Matriks 2 Dimensi)
Pedoman ITPLN (Hal. 30 poin g) mensyaratkan **Definisi Operasional Variabel** di BAB III. Pisahkan secara tegas antara **Legalitas (aspek hukum/regulasi)** dan **Keamanan (aspek teknis keamanan siber)**:

| Dimensi | Kategori | Kriteria Operasional | Dasar Rujukan |
| --- | --- | --- | --- |
| **Legalitas** | **Legal** | Layanan/konten sesuai hukum Indonesia, memiliki izin otoritas bila teregulasi (OJK, Komdigi, lembaga pemerintah/pendidikan, media/bisnis resmi). | UU ITE, POJK, daftar PSE resmi |
| **Legalitas** | **Ilegal** | Menyelenggarakan/menyebarkan konten terlarang hukum: perjudian daring, pinjol tanpa izin OJK, pembajakan hak cipta, pornografi, penipuan, jasa/barang terlarang. | UU No. 1 Tahun 2024 (UU ITE), UU Hak Cipta, Satgas PASTI OJK |
| **Keamanan** | **Aman** | Tidak ditemukan indikasi ancaman siber teknis (bukan phishing/malware), tidak melakukan redirect mencurigakan/spoofing, sertifikat TLS/SSL valid, tidak terdaftar pada feed ancaman aktif. | Standar keamanan web (OWASP / Threat Intelligence) |
| **Keamanan** | **Tidak Aman** | Mengandung ancaman teknis bagi pengguna: pencurian kredensial/OTP (phishing), distribusi malware/APK berbahaya, skrip penipuan, domain spoofing, SSL tidak valid/HTTP berisiko, atau tercatat pada daftar ancaman (URLhaus/OpenPhish). | Threat Intelligence (OpenPhish, URLhaus, PhishTank) |

> **Catatan penting:** Situs *legal* tetap bisa berstatus *tidak aman* jika diretas (*defaced/compromised*), dan situs *ilegal* bisa menggunakan HTTPS/SSL valid. Oleh karena itu klasifikasi dilakukan pada dua sumbu terpisah ditambah 9 kategori spesifik.

### B. Pemetaan Sistem ke 6 Fase CRISP-DM
1. **Business Understanding:** Masalah maraknya situs ilegal di Indonesia, definisi operasional Legal/Ilegal/Aman/Tidak Aman, penetapan 9 kategori dan tujuan evaluasi.
2. **Data Understanding:** Pengumpulan data multi-sumber di VPS (`1_Data_Collecting`: 107.830 rekaman dari YouTube, Serper, & 6 feed publik) serta audit kondisi data (~70% mati/blokir vs ~30% aktif, ketimpangan kelas).
3. **Data Preparation:** ETL ke *Star Schema* PostgreSQL (`2_Data_Warehouse`), normalisasi URL, deduplikasi SHA-256, pembentukan Data Mart bersih (`mart_situs_siap_model`: 31.955 situs aktif >= 20 kata), penandaan data kosong, dan *proportional stratified sampling*.
4. **Modeling:** Pengelompokan data tak berlabel (*unsupervised clustering*, mis. TF-IDF/Embedding + K-Means/HDBSCAN untuk eksplorasi 31.955 situs) dan/atau klasifikasi semantik berbasis LLM (`3_Modelling`: Gemini API dengan keluaran JSON terstruktur 9 kategori).
5. **Evaluation:** Evaluasi kuantitatif (Silhouette Score / Davies-Bouldin untuk *clustering*; Accuracy, Precision, Recall, Macro-F1, Confusion Matrix, dan uji banding metadata untuk klasifikasi LLM pada *gold standard*).
6. **Deployment:** Penulisan balik hasil ke `fakta_hasil_analisis_llm` dan penyajian portal web interaktif (`4_Hasil/aplikasi_web`).

---

## 3. Paket Prompt Siap Pakai

### PROMPT 1 — Cari 20+ Jurnal Utama (Internasional & Nasional Bereputasi)
*Cocok dipakai di Perplexity, Gemini Deep Research, Elicit, Consensus, atau ChatGPT dengan Web Search.*

```text
Saya mahasiswa S1 Institut Teknologi PLN (ITPLN) yang sedang menyusun skripsi bertopik:
"Pengembangan Data Warehouse dan Pemodelan Klasifikasi/Clustering Situs Web Ilegal dan Tidak Aman (Judi Online, Pinjol Ilegal, Phishing, Malware, Bajakan) Menggunakan Web Crawling Multi-Sumber dan Large Language Model (LLM) dengan Kerangka CRISP-DM".

Tolong carikan minimal 25 referensi ilmiah ASLI dan TERVERIFIKASI (jangan pernah mengarang judul, penulis, atau DOI) yang memenuhi syarat Pedoman Tugas Akhir ITPLN 2025:
1. Rentang tahun terbit: 2019–2026 (prioritaskan 2021–2026).
2. Jenis sumber: HANYA jurnal ilmiah bereputasi (Scopus Q1–Q4, IEEE, ACM, Springer, Elsevier, MDPI, atau SINTA 1–3), prosiding konferensi ilmiah (IEEE/ACM/Springer), buku teks rujukan (khusus CRISP-DM & Data Warehouse), atau regulasi resmi pemerintah Indonesia (UU ITE, POJK, Komdigi). DILARANG mengambil Wikipedia, blog, Medium, Dicoding, atau forum.
3. Bagi ke dalam 6 kelompok topik berikut (minimal 3–5 referensi per kelompok):
   a. Deteksi & klasifikasi situs web berbahaya/ilegal (malicious website, phishing, online gambling/judi online, ilegal lending/pinjol, malware URL).
   b. Web crawling, scraping, threat intelligence feeds (URLhaus, OpenPhish), dan perancangan Data Warehouse (Star Schema, ETL, deduplikasi konten).
   c. Unsupervised learning & text/web clustering (K-Means, HDBSCAN, TF-IDF, document embeddings) untuk mengelompokkan dokumen/situs web tanpa label.
   d. Pemanfaatan Large Language Model (LLM) untuk klasifikasi teks/halaman web, zero-shot classification, dan structured JSON output.
   e. Metodologi CRISP-DM pada penelitian data mining / big data / keamanan siber.
   f. Definisi dan landasan regulasi situs ilegal & keamanan siber di Indonesia (UU ITE, Komdigi, OJK/Satgas PASTI).

Untuk SETIAP referensi, sajikan secara wajib:
- Nomor & kelompok topik
- Sitasi format IEEE lengkap (termasuk volume, nomor, halaman, tahun, dan DOI aktif / tautan resmi penerbit)
- Entri BibTeX siap impor ke Mendeley
- Ringkasan 3 poin (Tujuan, Metode/Dataset, Hasil Utama)
- Relevansi langsungnya untuk BAB I, BAB II, atau BAB III skripsi saya.
```

---

### PROMPT 2 — Cari Minimal 5 Karya Ilmiah Dosen ITPLN (Syarat Wajib Lampiran 25!)
*Jalankan di Google Scholar / Perplexity / SINTA untuk memenuhi syarat wajib 5 sitasi dosen ITPLN.*

```text
Saya mahasiswa S1 Institut Teknologi PLN (ITPLN) yang wajib menyertakan minimal 5 referensi karya ilmiah dari dosen Institut Teknologi PLN (ITPLN / dulu STT-PLN) ke dalam Daftar Pustaka skripsi saya (syarat resmi Lampiran 25 Pedoman Tugas Akhir ITPLN 2025).

Topik skripsi saya meliputi:
- Data Warehouse / Big Data / ETL / PostgreSQL
- Data Mining dengan metodologi CRISP-DM
- Web Scraping / Web Crawling
- Text Mining, Clustering (K-Means/unsupervised), atau Klasifikasi Teks / Machine Learning / LLM
- Keamanan Siber / Deteksi Phishing / Situs Berbahaya / Konten Ilegal

Tolong carikan minimal 8–10 artikel jurnal atau prosiding ASLI yang ditulis oleh dosen berafiliasi "Institut Teknologi PLN" (ITPLN) atau terbit di jurnal terakreditasi ITPLN (seperti Jurnal PETIR, Jurnal KILAT, atau prosiding IEEE/Scopus dengan penulis afiliasi Institut Teknologi PLN), terbit tahun 2019–2026.

Aturan wajib:
1. Pastikan minimal salah satu penulis benar-benar berafiliasi Institut Teknologi PLN (ITPLN).
2. Jangan pernah mengarang judul, nama dosen, atau DOI — hanya tampilkan artikel yang benar-benar ditemukan dan memiliki tautan/DOI valid.
3. Sajikan dalam format:
   - Sitasi IEEE lengkap + DOI/URL resmi
   - Nama dosen ITPLN & jurnal/prosidingnya
   - Ringkasan metode & hasil (2–3 kalimat)
   - Di sub-bab mana artikel ini paling cocok disitasi pada skripsi saya (misal BAB II Penelitian Relevan, Landasan Teori CRISP-DM/Clustering/Klasifikasi, atau BAB III Metodologi)
   - Format BibTeX siap impor ke Mendeley.
```

---

### PROMPT 3 — Olah Kumpulan Jurnal Menjadi Tabel Penelitian Terdahulu & Gap (BAB II.1)
*Pakai setelah kamu punya 10–15 judul/abstrak jurnal hasil dari Prompt 1 & 2.*

```text
Berikut adalah daftar artikel ilmiah asli yang sudah saya kumpulkan beserta abstrak/ringkasannya:
[TEMPEL DAFTAR JURNAL + ABSTRAK DI SINI]

Tolong bantu saya menyusun bahan Sub-bab 2.1 "Penelitian yang Relevan" sesuai Pedoman Tugas Akhir ITPLN 2025:
1. Buat Tabel Perbandingan Penelitian Terdahulu (format 3 garis horizontal tanpa garis vertikal) dengan kolom: No, Penulis & Tahun [Sitasi IEEE], Fokus Masalah & Dataset, Metode (Crawling / Warehouse / Clustering / Klasifikasi), Hasil Utama, serta Keterbatasan / Celah (Gap).
2. Buat sintesis naratif (2–3 paragraf, bahasa Indonesia akademik yang natural ala mahasiswa, tidak kaku seperti AI, dan bebas plagiasi) yang membandingkan penelitian-penelitian tersebut dan menunjukkan celah penelitian (research gap).
3. Rumuskan 3 poin "Kebaruan Penelitian" untuk Sub-bab 1.6 BAB I berdasarkan celah tersebut (penggabungan multi-sumber crawling + Data Warehouse Star Schema + pemodelan data tak berlabel via Clustering/LLM + matriks definisi Legal/Ilegal × Aman/Tidak Aman).
4. Pastikan panjang ringkasan padat dan proporsional karena Pedoman ITPLN membatasi BAB II maksimal 10% dari total halaman skripsi.
```

---

### PROMPT 4 — Master Prompt Penyusunan Naskah Skripsi (Patuh Pedoman ITPLN 2025)
*Pakai setiap kali mulai menyusun atau merevisi BAB I, II, III, IV, atau V.*

```text
Bantu saya menyusun/merevisi [SEBUTKAN BAB / SUB-BAB, misal: BAB I Pendahuluan / BAB III Metodologi Penelitian] untuk Skripsi S1 di Institut Teknologi PLN (ITPLN) dengan mematuhi seluruh aturan berikut secara ketat:

1. KEPATUHAN PEDOMAN TA ITPLN 2025 (PD-A03-2-003-03):
   - Ikuti struktur sub-bab Skripsi resmi Tabel 3 Pedoman ITPLN 2025:
     * BAB I: 1.1 Latar Belakang, 1.2 Rumusan Masalah, 1.3 Tujuan (WAJIB kata kerja terukur seperti mengidentifikasi, menganalisis, merancang, membangun, menguji — DILARANG memakai kata mengetahui, melihat, memahami), 1.4 Manfaat, 1.5 Ruang Lingkup Masalah, 1.6 Kebaharuan.
     * BAB II: 2.1 Penelitian yang Relevan, 2.2 Landasan Teori, 2.3 Kerangka Pemikiran (padat, total BAB II maks 10% halaman skripsi).
     * BAB III: 3.1 Tempat dan Waktu Penelitian, 3.2 Desain Penelitian (WAJIB memakai kerangka CRISP-DM + Definisi Operasional kriteria situs Legal/Ilegal/Aman/Tidak Aman + Flowchart simbol baku Tabel 7 Pedoman ITPLN), 3.3 Metode Pengumpulan Data, 3.4 Metode Analisis Data, 3.5 Jadwal Penelitian (6 bulan).
     * BAB IV: 4.1 Hasil, 4.2 Pembahasan (kedalaman event, pattern, dan structure didukung pustaka).
     * BAB V: 5.1 Kesimpulan (menjawab tujuan, bukan ringkasan ulang), 5.2 Saran.
   - Format kutipan: gaya IEEE [1], [2] konsisten dan HANYA mengutip dari daftar pustaka yang saya berikan di bawah (jangan pernah mengarang referensi baru).
   - Penulisan angka sesuai aturan ITPLN: koma untuk desimal (0,85), titik untuk ribuan >4 digit (107.830), istilah asing dicetak miring (italic).
   - Setiap paragraf harus utuh, mengalir, dan dirancang agar lolos cek plagiasi Turnitin (< 30%).

2. GAYA PENULISAN NATURAL (ANTI AI-SLOP):
   - Tulis dengan Bahasa Indonesia baku yang natural, lugas, dan mudah dipahami dosen pembimbing.
   - Hindari terjemahan bahasa Inggris berulang di dalam tanda kurung, hindari simbol em-dash (—), dan hindari format daftar kaku berulang.
   - Jangan melebih-lebihkan klaim atau mengarang angka eksperimen di luar fakta proyek saya.

3. KONTEKS FAKTUAL PENELITIAN SAYA:
   - Definisi operasional situs dibagi pada dua dimensi: Legal vs Ilegal (aspek regulasi/hukum) dan Aman vs Tidak Aman (aspek teknis keamanan siber), dengan 9 kategori klasifikasi.
   - Alur penelitian memakai 6 fase CRISP-DM yang diimplementasikan ke 4 modul nyata: 1_Data_Collecting (Go di VPS Azure, 107.830 rekaman crawl), 2_Data_Warehouse (PostgreSQL 16 Star Schema + Data Mart bersih 31.955 situs aktif >=20 kata), 3_Modelling (clustering data tak berlabel & klasifikasi LLM Gemini API berformat JSON), dan 4_Hasil (tabel fakta, evaluasi BAB IV, dan portal web interaktif).

4. DAFTAR REFERENSI YANG BOLEH DISITASI:
   [TEMPEL DAFTAR REFERENSI ASLI HASIL PROMPT 1 & 2 DI SINI]
```
