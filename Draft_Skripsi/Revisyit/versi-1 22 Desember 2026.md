# Catatan Revisi dan Pelacakan Versi — `versi-1 22 Desember 2026`

- **Berkas FINAL Acuan:**
  - `Draft_Skripsi/FINAL/versi-1 22 Desember 2026.md`
  - `Draft_Skripsi/FINAL/versi-1 22 Desember 2026.docx`
  - `Draft_Skripsi/FINAL/versi-1 22 Desember 2026.pdf`
- **Judul Skripsi (15 kata):** *Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Acuan:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025 (Gaya Sitasi IEEE, A4, margin 3,5/4,0/2,0/3,5 cm, Times New Roman 12 pt, spasi 1,5).

---

## 1. Daftar Poin Revisi Sebelumnya (Arahan Bimbingan & Pedoman ITPLN 2025)

Bagian ini mencatat seluruh masukan dosen pembimbing dari sesi bimbingan awal hingga bimbingan tanggal 17 Desember 2026 serta standar wajib Pedoman Tugas Akhir ITPLN 2025 yang menjadi target pengerjaan hingga `versi-1`:

1. **Definisi Operasional Situs Web (Bimbingan Awal):** Menetapkan terlebih dahulu definisi dan kriteria yang jelas untuk situs legal, ilegal, aman, dan tidak aman beserta kategorinya berdasarkan rujukan sah.
2. **Kerangka Metodologi CRISP-DM (Bimbingan Awal):** Menggambarkan alur penelitian menggunakan enam fase CRISP-DM (*Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, *Deployment*) serta menyesuaikan *flowchart* agar persis mencerminkan program yang dibangun.
3. **Pergeseran Paradigma dari *Clustering* ke Klasifikasi:** Mengubah arah pemodelan dari *clustering* tanpa label menjadi klasifikasi multi-kategori berlabel tegas menggunakan *Large Language Model* (LLM).
4. **Pendalaman Arsitektur dan Formulasi Matematis LLM:** Membahas secara mendalam cara kerja internal LLM mulai dari masukan URL dan konten halaman hingga menghasilkan keluaran kategori tertentu lengkap dengan persamaan matematisnya.
5. **Penguatan Sitasi Akademik Standar S1:** Setiap pernyataan, teori, dan angka statistik wajib berlandaskan jurnal ilmiah atau dokumen otoritas terverifikasi dengan kalimat pengantar/penghubung sebelum nomor sitasi IEEE, minimal 20 pustaka, dan wajib memuat minimal 5 karya ilmiah dosen Institut Teknologi PLN (ITPLN).
6. **Gaya Penulisan Natural (Anti AI-Slop):** Menggunakan Bahasa Indonesia akademik yang jernih, natural, tanpa penggunaan tanda kurung terjemahan Inggris berlebihan dan tanpa tanda pisah panjang (*em-dash*).
7. **Penurunan Rumusan Masalah dari Tahap CRISP-DM (Bimbingan 17 Des 2026):** Menurunkan rumusan masalah secara eksplisit untuk tahap akuisisi data (*crawling*, *searching*, *scraping* dengan *Breadth-First* dan *Depth-Limited Web Crawling*), tahap *preprocessing* (penanganan *missing value*, *noise*, duplikasi dan *hashing* SHA-256), tahap *modeling* LLM, dan tahap *evaluation* + *deployment*, sehingga BAB III dan BAB IV menjawab langsung tiap rumusan masalah.
8. **Target Utama Akhir Tahun (Bimbingan 17 Des 2026):** Menuntaskan model LLM dan evaluasi kuantitatif terhadap *Gold Standard* terlebih dahulu, lalu segera merampungkan tulisan penuh hingga BAB IV dan BAB V (komparasi SVM bersifat opsional bila waktu masih tersedia).

---

## 2. Ringkasan Isi `FINAL / versi-1 22 Desember 2026` dan Poin yang Sudah Direvisi

Versi pertama ini merupakan **draf gabungan utuh pertama** yang menyatukan seluruh lima bab inti skripsi beserta Daftar Pustaka terpadu dalam satu berkas `.md`, `.docx`, dan `.pdf` yang siap ditinjau menyeluruh oleh dosen pembimbing.

### 2.1 Struktur dan Komposisi Naskah `versi-1`

| Bagian Dokumen | Cakupan Utama pada `versi-1` | Status Kelengkapan |
| --- | --- | --- |
| **Halaman Sampul** | Format resmi ITPLN 2025 (judul 15 kata piramida terbalik 3 baris, dilengkapi identitas resmi penyusun `MICHAEL CHRISTIA PUTRA / 202331203` dan dosen pembimbing `Dr. Efy Yosrita, S.Si., M.Kom`). | Selesai |
| **Bagian Awal (Romawi `i`–`iv`)** | Daftar Isi, Daftar Tabel (16 tabel), dan Daftar Gambar (10 gambar) terbarui otomatis via Microsoft Word. | Selesai |
| **BAB I — Pendahuluan** | 1.1 Latar Belakang (data resmi Komdigi 2025–2026 & Satgas PASTI OJK Des 2026), 1.2 Rumusan Masalah (4 pertanyaan turunan CRISP-DM), 1.3 Tujuan (kata kerja terukur tanpa *mengetahui/melihat/memahami*), 1.4 Manfaat, 1.5 Ruang Lingkup Masalah, 1.6 Kebaharuan. | Selesai |
| **BAB II — Tinjauan Pustaka** | 2.1 Penelitian Relevan + **Tabel 2.1** (12 studi pembanding), 2.2 Landasan Teori (2.2.1–2.2.5 padat ±8 halaman isi, sesuai aturan maks. 10% halaman isi ITPLN), 2.3 Kerangka Pemikiran + **Gambar 2.1** (300 DPI). | Selesai |
| **BAB III — Metodologi Penelitian** | 3.1 Metodologi CRISP-DM (**Gambar 3.1** & **Gambar 3.2** simbol baku Tabel 7 ITPLN), 3.2 Definisi Operasional Legal/Ilegal/Aman/Tidak Aman, 9 Kategori & Aturan `R1`–`R5` (**Tabel 3.1–3.3**), 3.3 Pengumpulan Data Go & *Data Warehouse* PostgreSQL SHA-256 (**Gambar 3.3**, **Tabel 3.4–3.5**), 3.4 Bedah Arsitektur & 13 Persamaan Matematis Native OMML `(3.1)`–`(3.13)` (**Gambar 3.4**, **Tabel 3.6**), 3.5 Rancangan Evaluasi & *Deployment* (**Tabel 3.7**). | Selesai |
| **BAB IV — Hasil dan Pembahasan** | 4.1 Hasil akuisisi 107.830 rekaman mentah -> *Data Mart* 31.955 situs (29.873 unik SHA-256), 1.000 sampel produksi, evaluasi kuantitatif 4 konfigurasi LLM pada 250 *Gold Standard*, uji signifikansi McNemar, dan pengujian portal web Next.js (**Tabel 4.1–4.7**, **Gambar 4.1–4.5**); 4.2 Pembahasan 3 kedalaman ITPLN (*event*, *pattern*, *structure*), *error analysis* 89 kasus (**Tabel 4.8**), dan keterbatasan penelitian. | Selesai |
| **BAB V — Penutup** | 5.1 Kesimpulan (menjawab 4 tujuan secara kuantitatif), 5.2 Saran (5 rekomendasi teknis & riset lanjutan berbasis temuan struktural BAB IV). | Selesai |
| **Daftar Pustaka Terpadu** | **54 pustaka IEEE terverifikasi** bernomor sekuensial utuh `[1]`–`[54]` tanpa lompatan nomor, mencakup **7 karya ilmiah dosen ITPLN** (melampaui syarat minimal 5), 4 UU RI, 5 dokumen resmi Komdigi & Satgas PASTI OJK, NIST FIPS 180-4, dan 38 artikel ilmiah internasional/nasional. | Selesai |

### 2.2 Daftar Poin Revisi yang Sudah Terlaksana di `versi-1`

- [x] Seluruh definisi operasional **Legal, Ilegal, Aman, Tidak Aman** dan **9 kategori situs web** berbasis regulasi Indonesia (`UU ITE 1/2024`, `UU P2SK 4/2023`, `UU Hak Cipta 28/2014`, `UU Pornografi 44/2008`) telah dituliskan dan dikodifikasikan langsung menjadi instruksi sistem LLM `v2_lengkap` (`R1`–`R5`).
- [x] Metodologi **CRISP-DM** 6 fase dan *flowchart* simbol baku Tabel 7 ITPLN sudah selaras 100% dengan sistem aktual.
- [x] Seluruh 4 **Rumusan Masalah** dan **Tujuan** di BAB I sudah diturunkan langsung dari fase CRISP-DM (Akuisisi, *Preprocessing*/SHA-256, *Modeling* LLM, *Evaluation* & *Deployment*) sesuai arahan bimbingan 17 Desember 2026.
- [x] **13 persamaan matematis** arsitektur LLM dan metrik evaluasi telah dirender menggunakan *native Microsoft Word Equation Editor (OMML)* `(3.1)`–`(3.13)`.
- [x] **250 situs *Gold Standard*** telah dilabeli secara *blind* oleh peneliti berbantuan triangulasi 3 bukti non-LLM (250/250 PNG *sandbox*, 198/198 terjemahan non-LLM, 243/250 VirusTotal API v3).
- [x] **Evaluasi kuantitatif 4 konfigurasi LLM** (1.000 prediksi total, 100% patuh skema JSON Pydantic) telah dieksekusi dan dilaporkan lengkap pada BAB IV:
  - Konfigurasi terbaik **`gemini-3.1-flash-lite` (`v2_lengkap`)**: *Accuracy* 9-kelas **66,00%**, *Macro-F1* **52,27%**, *Weighted-F1* **63,89%**, *Accuracy* Legalitas **69,60%**, *F1-Ilegal* **73,04%**, latensi **7,1 detik/*batch***.
  - Konfigurasi utama **`gemini-3.5-flash-lite` (`v2_lengkap`)**: *Accuracy* 9-kelas **64,40%**, *Macro-F1* **45,62%**, *Weighted-F1* **61,74%**, *F1-Ilegal* **70,54%**.
  - **Uji McNemar:** kodifikasi aturan `v2_lengkap` vs `v1_baseline` terbukti **signifikan secara statistik** pada Legalitas 3-Kelas ($p = 0{,}0192$) dan Deteksi Biner Ilegal ($p = 0{,}0042$; serta $p = 0{,}00028$ dan $p = 0{,}00154$ pada `gemini-3.1-flash-lite`).
  - **Uji Ablasi URL+Metadata:** menaikkan *F1* `bajakan` sebesar **+8,6 poin%** dan `phishing_scam` sebesar **+5,6 poin%**.
  - ***Error Analysis*:** mengungkap faktor *temporal drift* (16 kasus), ketepatan disambiguasi `R1`/`R2` pada *fintech* OJK (10 kasus), serta batas konten statis pada situs terinfeksi VirusTotal (9 kasus).
- [x] Seluruh **54 pustaka IEEE** disatukan secara sekuensial `[1]`–`[54]` lintas BAB I hingga BAB V (0 lompatan nomor, 0 *em-dash* di BAB I/II/IV/V, seluruh 16 tabel berformat 3 garis horizontal tanpa garis vertikal, dan total halaman isi melampaui batas minimal 60 halaman Pedoman ITPLN 2025).

---

## 3. Daftar Poin Revisi & Kelengkapan yang Belum Terlaksana (Target `versi-2`)

Bagian ini mencatat seluruh kelengkapan administratif, sinkronisasi minor, maupun pengembangan opsional yang **belum dimasukkan** pada `versi-1` dan menjadi agenda revisi pada `versi-2` berikutnya:

1. **Kelengkapan Bagian Awal Resmi ITPLN 2025:**
   - [x] Mengisi identitas asli pada **Halaman Sampul** (`MICHAEL CHRISTIA PUTRA`, NIM `202331203`, Pembimbing `Dr. Efy Yosrita, S.Si., M.Kom`).
   - [ ] Menambahkan **Halaman Judul Dalam**, **Lembar Pernyataan Keaslian**, **Lembar Pengesahan Pembimbing & Penguji**, **Ucapan Terima Kasih**, dan **Pernyataan Persetujuan Publikasi**.
   - [ ] Menulis **Abstrak (Bahasa Indonesia)** dan ***Abstract* (Bahasa Inggris)** dalam 1 halaman (1 paragraf 150–250 kata, spasi 1, maksimal 5 kata kunci urut abjad, tanpa sitasi/gambar/tabel) setelah angka evaluasi disetujui dosen pembimbing.
   - [ ] Menambahkan **Daftar Notasi** (simbol matematis Persamaan `(3.1)`–`(3.13)` dan simbol statistik uji McNemar) serta **Daftar Lampiran**.
2. **Sinkronisasi Minor Isi BAB III terhadap Eksekusi Aktual BAB IV:**
   - [ ] Menambahkan penjelasan eksplisit pada **Sub-bab 3.3.1** mengenai terminologi *Breadth-First* dan *Depth-Limited Web Crawling* serta rincian empat komponen *preprocessing* (*missing value*, *noise*, inkonsistensi, deduplikasi SHA-256) agar mencerminkan persis catatan bimbingan 17 Desember 2026.
   - [ ] Memperbarui **Sub-bab 3.5.1** dan **Tabel 3.7** pada BAB III agar menyebutkan protokol aktual triangulasi tiga bukti independen non-LLM (tangkapan layar PNG *sandbox*, VirusTotal API v3, dan terjemahan literal non-LLM) serta keempat konfigurasi eksperimen (`v2_lengkap`, `v2_tanpa_metadata`, `gemini-3.1-flash-lite`, dan `v1_baseline`).
   - [ ] Mengisi **Sub-bab Waktu/Jadwal Penelitian** (matriks 6 bulan) apabila dosen pembimbing meminta kelengkapan penuh format jadwal Pedoman ITPLN 2025.
3. **Pengayaan Bukti Visual *Deployment* Portal Web pada BAB IV:**
   - [ ] Menyisipkan 2 tangkapan layar resolusi tinggi antarmuka portal web Next.js (`http://localhost:3005`) pada **Sub-bab 4.1.5** (tampilan inspeksi langsung satu URL dengan grafik alur kerja 6 tahap serta tampilan visualisasi *Data Mart* / Anotasi *Gold Standard*).
4. **Opsi Peningkatan Eksperimen (Jika Diminta Dosen Pembimbing / Masih Tersedia Waktu):**
   - [ ] Meninjau ulang dan merapikan 2 inkonsistensi status kecil (`#1 antivirkeys.okis.ru` dan `#3 www.aktpl.com`) serta 10 kasus batas `pinjol_ilegal` vs *fintech* OJK bila ingin membuat sub-analisis sensitivitas *Gold Standard* terkoreksi (*cleaned sensitivity test*) sebagai lampiran tambahan.
   - [ ] Menambahkan eksperimen komparasi algoritma pembelajaran mesin tradisional (**SVM + TF-IDF** pada *Data Mart* 31.955 situs) sebagaimana sempat didiskusikan pada bimbingan 17 Desember 2026 sebagai *benchmark* opsional bila masih ada waktu.
5. **Kelengkapan Bagian Akhir, Sitasi Mendeley & Uji Turnitin:**
   - [ ] Menghubungkan seluruh sitasi `[1]`–`[54]` dengan *plugin* **Mendeley Cite** memakai berkas `Draft_Skripsi/Referensi/referensi_skripsi.bib` pada naskah akhir sebelum sidang.
   - [ ] Menambahkan **Riwayat Hidup** (maksimal 1 halaman) dan **Lampiran** (cuplikan kode inti, skema SQL, dan sampel 25 kasus *error analysis*).
   - [ ] Menyusun **Draft Artikel Publikasi (Lampiran 33 Pedoman ITPLN 2025)** maksimal 10 halaman (TNR 11 pt, spasi 1,15, gaya IEEE minimal 15 kutipan).
   - [ ] Memindahkan file non-primer `Referensi/PDF/Cari_25_Jurnal_Utama_20192026_Terbagi_ke_6_kl.pdf` ke `Pedoman dan panduan/` agar folder referensi murni berisi pustaka primer.
   - [ ] Menjalankan pengecekan kemiripan **Turnitin (< 30%)** sebelum pendaftaran sidang.
