# Catatan Revisi dan Pelacakan Versi: `versi-4 29 Desember 2026`

- **Berkas FINAL Acuan:**
  - `Draft_Skripsi/FINAL/versi-4 29 Desember 2026.md`
  - `Draft_Skripsi/FINAL/versi-4 29 Desember 2026.docx`
  - `Draft_Skripsi/FINAL/versi-4 29 Desember 2026.pdf` (**67 halaman total**: Sampul + 8 halaman bagian awal Romawi `i`–`viii` + 58 halaman isi, Daftar Pustaka, dan Lampiran A–E; **63 pustaka IEEE terpadu** termasuk 7 karya ilmiah dosen ITPLN + 3 studi peer-reviewed VirusTotal ACM/USENIX)
- **Berkas Per-Bab Tersinkronisasi Versi 4 (Seluruh `versi-1`, `versi-2`, dan `versi-3` Tetap Dipertahankan Utuh):**
  - `Draft_Skripsi/BAB I/BAB_I_2026-12-29_v4.{md,docx,pdf}` (11 halaman)
  - `Draft_Skripsi/BAB II/BAB_II_2026-12-29_v4.{md,docx,pdf}` (13 halaman)
  - `Draft_Skripsi/BAB III/BAB_III_2026-12-29_v4.{md,docx,pdf}` (21 halaman)
  - `Draft_Skripsi/BAB IV/BAB_IV_2026-12-29_v4.{md,docx,pdf}` (18 halaman)
  - `Draft_Skripsi/BAB V/BAB_V_2026-12-29_v4.{md,docx,pdf}` (4 halaman)
- **Judul Skripsi (13 kata):** *Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Acuan:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025

---

## 1. Pelacakan Tuntas Seluruh 17 Poin Revisi Dr. Efy Yosrita

| No | Poin Masukan Dosen Pembimbing | Tindakan Perbaikan pada `versi-4` | Status |
| :-: | --- | --- | :-: |
| 1 | `Kata Kunci` & `Keywords` pada Abstrak dibuat *justify* | Paragraf `Kata Kunci` (ID, 206 kata) dan `Keywords` (EN, 210 kata) diatur `WD_ALIGN_PARAGRAPH.JUSTIFY` di `_buat_final_skripsi_v4_itpln.py`. | **Selesai** |
| 2 | Persingkat sub-judul & judul tabel agar Daftar Isi / Daftar Tabel rapi 1 baris | Seluruh sub-bab BAB I–V, seluruh 19 judul tabel, dan seluruh 15 judul gambar dipersingkat sehingga tampil 1 baris rapi lengkap dengan *dot leader*. | **Selesai** |
| 3 | Daftar Tabel & Daftar Gambar bisa di-klik langsung ke halaman tujuan | Implementasi `<w:hyperlink w:anchor="bm_...">` + `PAGEREF \h` pada Daftar Tabel (19 link aktif), Daftar Gambar (15 link aktif), dan Daftar Lampiran (5 link aktif), terverifikasi di PDF via `pypdf`. | **Selesai** |
| 4 | Daftar Notasi kolom simbol dibuat rata tengah (*center*) | `TABLE_CONFIG_V4["Daftar Simbol"]` memakai perataan `["C", "J"]` sehingga seluruh simbol matematis terpusat rapi. | **Selesai** |
| 5 | Alasan ilmiah mengapa Tranco dan VirusTotal layak dijadikan acuan | Penambahan 3 jurnal *peer-reviewed* terverifikasi OpenAlex (`Peng et al.` ACM IMC 2019, `Zhu et al.` USENIX Security 2020, `Choo et al.` ACM POMACS 2023) mendampingi `Le Pochat et al.` (NDSS 2019) pada BAB II.2.5, III.5.2, dan IV.1.2. | **Selesai** |
| 6 | Tabel 2.2 Matriks Kesenjangan memakai tanda centang (`✓` / `–`) | `Tabel 2.2` didesain ulang ringkas 8 kolom berbasis centang `✓` dan `–` rata tengah. | **Selesai** |
| 7 | Tambahkan ilustrasi visual pada BAB I–V agar tidak statis | Ditambahkan `Gambar 1.1` (grafik resmi Komdigi 2025 & Satgas PASTI OJK 2026), `Gambar 2.1` (ilustrasi konseptual 3 paradigma), `Gambar 3.3` (*Star Schema ERD*), dan `Gambar 4.7` (*screenshot* live portal web Next.js). | **Selesai** |
| 8 | Diagram/flowchart terlalu kecil dan padat | Seluruh 8 diagram v4 (`Draft_Skripsi/Gambar/v4/`) digambar ulang lebih ringkas dengan ukuran font diperbesar (9,5–11 pt) dan diverifikasi visualnya. | **Selesai** |
| 9 | Buat diagram khusus *Star Schema Data Warehouse* | Ditambahkan Sub-bab `3.3.2` dan `Gambar 3.3` khusus menampilkan 2 tabel fakta pusat (`fakta_crawl_situs`, `fakta_hasil_analisis_llm`), 5 tabel dimensi (`dim_situs`, `dim_konten`, `dim_sumber`, `dim_waktu`, `dim_kategori`), PK/FK, kardinalitas `1 : N`, dan lapisan *Data Mart*. | **Selesai** |
| 10 | Seragamkan perataan header & isi setiap kolom tabel | `tambah_tabel_resmi_v4()` menyinkronkan perataan header dan isi per kolom (`CENTER` untuk kode/angka/centang/pendek; `LEFT`/`JUSTIFY` untuk teks panjang; perataan vertikal rapi). | **Selesai** |
| 11 | *Silver Standard* dibuat dari Big Data sendiri (bukan URL luar) | Ditegaskan di Abstrak, BAB I.5, BAB III.5.2, BAB IV.1.2, dan Lampiran A bahwa 100% dari 300 situs uji + 100 `dev_100` adalah *subset* murni dari 29.883 `mart_situs_siap_model` hasil *crawling* sendiri. | **Selesai** |
| 12 | Contoh nyata deduplikasi SHA-256 + tahapan formulasi rumusnya | Sub-bab `3.3.3` memuat 4 tahap baku NIST FIPS PUB 180-4 (*Padding*, *Message Schedule*, 64 putaran kompresi, *Digest* 256-bit) beserta 3 gugus duplikat nyata PostgreSQL (47 *mirror* lotere, 57 domain kedaluwarsa, 63 halaman *anti-bot*). | **Selesai** |
| 13 | Tabel 4.4 kolom *Accuracy* dibuat satu nilai bersih (`61,67%`, dst.) | Kolom `Accuracy (%)` di `Tabel 4.4` dibersihkan menjadi satu angka persentase tanpa dua baris; 95% CI *Bootstrap* dicantumkan pada catatan kaki tabel dan batang galat `Gambar 4.2`. | **Selesai** |
| 14 | Bukti studi kasus perbandingan jawaban `M1`–`M6` pada data uji nyata | Ditambahkan Sub-bab `4.3.1` dan **`Tabel 4.9`** membedah 6 situs uji nyata (*defanged*) dari `hasil_komparasi_v4` (`#70`, `#126`, `#20`, `#2`, `#254`, `#51`) dengan masukan identik dan analisis sebab menang/kalah setiap paradigma. | **Selesai** |
| 15 | Kejelasan cakupan 29.883 situs vs sebagian untuk `M1`–`M6` | Ditegaskan pada BAB I.5, III.5.3, dan IV.2.1 bahwa `M1`–`M4` dijalankan penuh pada **seluruh 29.883 konten unik** (beserta jumlah prediksi absolutnya), sedangkan `M5` & `M6` pada 300 *Silver Standard* + 50 uji stabilitas dengan proyeksi linear ke 29.883. | **Selesai** |
| 16 | Periksa silang anomali *Silver Standard* secara objektif | Audit objektif non-LLM memakai 7 daftar blokir publik + kategori penuh VirusTotal (`bangun_silver_standard_v4.py`) menyingkirkan 12 domain Tranco terkontaminasi, menggantinya dari Big Data 29.883, dan menaikkan akurasi **seluruh 6 metode serentak** (`evaluasi_komparasi_v4.py`). | **Selesai** |
| 17 | Lampirkan formulasi perhitungan langkah demi langkah di Lampiran | Ditambahkan **`LAMPIRAN E: Contoh Perhitungan Langkah demi Langkah`** mencakup SHA-256, TF-IDF & Cosine Similarity, MiniBatch K-Means (`dev_100`), Self-Attention & Constrained JSON Softmax, Silhouette Score, dan Uji McNemar aktual `M6` vs `M5`. | **Selesai** |

---

## 2. Perbandingan Dampak Audit *Silver Standard* (`versi-3` -> `versi-4`, `N = 300`)

| Metode | Accuracy v3 | Accuracy v4 | F1 Risiko v4 | Precision v4 | Specificity v4 | Valid JSON v4 |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 50,00% | **61,67%** (+11,67) | 59,65% | 62,96% | 66,67% | 100,00% |
| `M2` SBERT + K-Means | 62,33% | **67,67%** (+5,34) | 56,11% | 87,32% | 94,00% | 100,00% |
| `M3` TF-IDF + Cosine | 65,67% | **68,33%** (+2,66) | 68,65% | 67,97% | 67,33% | 100,00% |
| `M4` SBERT + Cosine | 60,33% | **63,00%** (+2,67) | 69,08% | 59,33% | 43,33% | 100,00% |
| `M5` LLM Lokal Qwen3 4B | 71,33% | **74,33%** (+3,00) | 68,31% | 89,25% | 93,33% | 99,67% |
| **`M6` LLM Cloud Gemini 3.1** | 79,33% | **82,67%** (+3,34) | **80,15%** | **93,75%** | **95,33%** | **100,00%** |

- **Signifikansi Statistik (*McNemar* + *Holm-Bonferroni*, $\alpha = 0{,}05$):** `M6` tetap unggul sangat signifikan atas seluruh 5 metode lain (`M5`: $n_{10}=31, n_{01}=6, \chi^2=15{,}57, p=0{,}00004$; `M3`: $p=0{,}00001$; `M1/M2/M4`: $p<0{,}00001$).
- **Kestabilan:** `M5` ulangan 50 situs = **100,0%** (`ARI = 1,0000`); `M6` `batch = 1` vs `batch = 10` (50 situs) = **100,0%** (`ARI = 1,0000`).
- **Hibrida Dua Tahap:** `M4 -> M6` menghemat **30,3%** biaya API dengan *Accuracy* **`80,33%`** dan *Precision* **`93,33%`**; `M3 -> M6` menghemat **49,0%** biaya API dengan *Accuracy* **`75,67%`** dan *Precision* **`94,25%`**.

---

## 3. Sisa Agenda Administratif Menjelang Sidang

Seluruh 17 poin revisi isi, metodologi, eksperimen, tata letak, dan lampiran dari Dr. Efy Yosrita telah diselesaikan 100% pada `versi-4`. Sisa tugas tinggal aspek administratif kampus menjelang sidang:

- [ ] Menambahkan lembar administratif kampus (**Halaman Judul Dalam**, **Lembar Pernyataan Keaslian**, **Lembar Pengesahan Pembimbing & Penguji**, **Ucapan Terima Kasih**, **Pernyataan Persetujuan Publikasi**, dan **Daftar Riwayat Hidup** maks. 1 halaman).
- [ ] Menghubungkan 63 sitasi terpadu ke *plugin* **Mendeley Cite** menggunakan `Draft_Skripsi/Referensi/referensi_skripsi.bib` (memuat 66 entri BibTeX terverifikasi).
- [ ] Menyusun **Draft Artikel Publikasi (Lampiran 33 Pedoman ITPLN 2025)** maks. 10 halaman (TNR 11 pt, spasi 1,15, IEEE min. 15 sitasi) berbasis hasil `versi-4`.
- [ ] Menjalankan pemeriksaan kemiripan **Turnitin (< 30%)** sebelum pendaftaran sidang.
