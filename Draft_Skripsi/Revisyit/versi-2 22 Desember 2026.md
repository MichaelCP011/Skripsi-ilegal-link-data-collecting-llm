# Catatan Revisi dan Pelacakan Versi: `versi-2 22 Desember 2026`

- **Berkas FINAL Acuan:**
  - `Draft_Skripsi/FINAL/versi-2 22 Desember 2026.md`
  - `Draft_Skripsi/FINAL/versi-2 22 Desember 2026.docx`
  - `Draft_Skripsi/FINAL/versi-2 22 Desember 2026.pdf` (**93 halaman total**: Sampul + 9 halaman bagian awal Romawi `i`–`ix` + 76 halaman isi & Daftar Pustaka + 7 halaman Lampiran A–D)
- **Berkas Per-Bab Tersinkronisasi Versi 2 (Seluruh `versi-1` Tetap Dipertahankan Utuh):**
  - `Draft_Skripsi/BAB I/BAB_I_2026-12-22_v2.{md,docx,pdf}` (13 halaman)
  - `Draft_Skripsi/BAB II/BAB_II_2026-12-22_v2.{md,docx,pdf}` (13 halaman)
  - `Draft_Skripsi/BAB III/BAB_III_2026-12-22_v2.{md,docx,pdf}` (33 halaman)
  - `Draft_Skripsi/BAB IV/BAB_IV_2026-12-22_v2.{md,docx,pdf}` (25 halaman)
  - `Draft_Skripsi/BAB V/BAB_V_2026-12-22_v2.{md,docx,pdf}` (5 halaman)
- **Judul Skripsi (15 kata):** *Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Acuan:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025

---

## 1. Sumber Poin Revisi Menuju `versi-2` (Tindak Lanjut `versi-1` + Tinjauan Mandiri 3 Penelaah)

Versi 2 ini menggabungkan dua sumber agenda perbaikan utama:
1. **Poin tertunda dari `Revisyit/versi-1 22 Desember 2026.md`:** penambahan Abstrak (ID & EN), Daftar Notasi, Daftar Lampiran, Lampiran reproduksibilitas, sinkronisasi BAB III dengan BAB IV (metode *Breadth-First* & *Depth-Limited Crawling*, 4 komponen *preprocessing*, protokol aktual evaluasi, dan *baseline* pembelajaran mesin), serta pemindahan berkas non-primer dari folder `Referensi/PDF/`.
2. **Hasil tinjauan kritis mandiri berbasis PDF dari 3 penelaah sejawat (Teman 1, Teman 2, dan Teman 3)** yang sebelumnya telah diverifikasi silang terhadap basis data PostgreSQL 16 (`skripsi_warehouse`) dan PDF asli `versi-1`:
   - **Kritik tervalidasi yang langsung diperbaiki di `versi-2`:** (a) klaim *confounded* `C vs D` -> diselesaikan dengan menjalankan **Konfigurasi E** (`3.1-FL + v1`) sehingga membentuk desain faktorial $2 \times 2$ bersih; (b) ketiadaan *baseline* non-LLM *apple-to-apple* -> ditambahkan 3 *baseline* (`M0 Majority`, `M1 Rule-Based Keyword`, `M2 TF-IDF + Linear SVM`); (c) perbandingan tidak setara Siswipraptini 33,5% ("hampir dua kali lipat") -> dihapus; (d) kebocoran data `dev 1.000` vs `Gold 250` -> diaudit resmi (`7 id_situs / 9 domain`, sensitivitas $N=241$); (e) ketidaksinkronan `TP=83` vs `TP=79` -> dijelaskan lewat pemisahan eksplisit biner-dari-kategori vs biner-dari-status LLM serta **Tingkat Konsistensi Internal**; (f) sorotan model utama vs model terbaik -> dialihkan penuh ke **Model Terbaik C (`gemini-3.1-flash-lite`)**; (g) ketiadaan koreksi *multiple testing* & ketidakpastian -> ditambahkan **Holm-Bonferroni** + **Paired Bootstrap 95% CI (2.000 ulangan)**; (h) ketiadaan uji `batch=1` vs `batch=10` -> dijalankan 30 sampel (`83,33%`, $\kappa=0{,}7875$); (i) ketiadaan kalibrasi keyakinan -> ditambahkan 4 rentang + **ECE (`30,17%`)**; (j) ketidaktepatan teknis Sub-bab 3.4 (Transformer kanonis vs RoPE/Pre-RMSNorm, sifat *proprietary* Gemini API) & penyelesaian konflik label; (k) penumpukan dua dimensi di `Tabel 4.1` -> dipecah menjadi **Tabel 4.1** & **Tabel 4.2** + penjelasan kebetulan numerik `22.979`; (l) pengujian *black-box* formal (`BB-01`..`BB-08`, termasuk anti-SSRF) + proyeksi biaya & durasi API; (m) pembersihan nada defensif pada *Error Analysis*, penghapusan klaim absolut & akurasi *post-hoc* `66,80%`, perubahan seluruh sudut pandang `"saya"` menjadi bahasa ilmiah impersonal; serta (n) penyertaan **Lampiran A–D** (pedoman anotasi, teks utuh *prompt* `v1`/`v2`, skema Pydantic, dan 25 sampel *error* teranonimisasi).
   - **Temuan verifikasi palsu (artefak OCR pembaca PDF Teman 1, bukan kesalahan naskah):** `ttention`, `lltiHead`, `-08`, `"sangat ngat khas"`, `Fl`, `10/101`, `a=0,05`, dan artefak karakter non-Latin pada sampul terkonfirmasi **0 kejadian** pada Markdown dan PDF asli `versi-1`.
   - **Kritik krusial yang sengaja ditahan untuk konsultasi dosen pembimbing sebelum `versi-3` (menjaga integritas anti-bias konfirmasi):** koreksi label `pinjol_ilegal` (10 situs *fintech* OJK) dan 16 kasus *temporal drift* pada *Gold Standard* **tidak** disunting sepihak oleh AI setelah melihat prediksi LLM, melainkan dilaporkan secara jujur dan objektif sebagai keterbatasan validitas untuk dimintakan persetujuan protokol pelabelan ulang *blind* multi-anotator (*Cohen's Kappa*) bersama Dr. Efy Yosrita.

---

## 2. Ringkasan Isi `FINAL / versi-2 22 Desember 2026` dan Rincian Perubahan per Bab

### 2.1 Struktur dan Komposisi Naskah `versi-2`

| Bagian Dokumen | Cakupan & Peningkatan Utama pada `versi-2` | Jumlah Halaman |
| --- | --- | --: |
| **Sampul & Bagian Awal (`i`–`ix`)** | Halaman Sampul resmi (piramida terbalik 3 baris), **Abstrak (ID) & *Abstract* (EN)** 1 halaman, Daftar Isi, Daftar Tabel (**21 tabel** `PAGEREF`), Daftar Gambar (**11 gambar** `PAGEREF`), **Daftar Notasi**, dan **Daftar Lampiran (`PAGEREF`)**. | 10 hlm |
| **BAB I — Pendahuluan (`BAB_I_2026-12-22_v2`)** | Rincian Satgas PASTI dikoreksi (`1.199 + 250 + 61 + 2 = 1.512`), ruang lingkup multibahasa (9,92% ID) dan cakupan sampel inferensi diperjelas, 1.6 Kebaharuan dipertajam menjadi 3 kontribusi empiris, perbandingan angka Siswipraptini dihapus, bahasa impersonal penuh (0 `"saya"`). | 13 hlm (mandiri) |
| **BAB II — Tinjauan Pustaka (`BAB_II_2026-12-22_v2`)** | Ditambahkan **Tabel 2.2 Matriks Kesenjangan Penelitian (*Research Gap Matrix*)**, perluasan padat Sub-bab 2.2.5 mencakup *rule-guided prompting*, *data leakage*, *temporal drift*, kalibrasi ECE, *Cohen's Kappa*, *Holm-Bonferroni*, dan *Bootstrap*. | 13 hlm (mandiri) |
| **BAB III — Metodologi (`BAB_III_2026-12-22_v2`)** | Ditambahkan **Sub-bab 3.2.4 Mekanisme Penyelesaian Konflik Antar-Kategori**, terminologi eksplisit *Breadth-First & Depth-Limited Web Crawling* + 4 komponen *preprocessing*, koreksi teknis Sub-bab 3.4 (kanonis vs RoPE/Pre-RMSNorm & sifat *proprietary* Gemini API), **Persamaan `(3.14)` *Cohen's Kappa*** OMML, **Tabel 3.7** tersinkron (3 *baseline* + 5 LLM + audit), **Tabel 3.8 Spesifikasi Lingkungan & Reproduksibilitas**, serta rancangan *Black-Box* pada 3.5.2. | 33 hlm (mandiri) |
| **BAB IV — Hasil & Pembahasan (`BAB_IV_2026-12-22_v2`)** | **Tabel 4.1 & 4.2** dipisah 100%, catatan kebetulan numerik `22.979`, durasi *crawl* 65 menit, audit *overlap* (`7 id_situs / 9 domain`, $N=241$), **Tabel 4.5** 8 model (`M0, M1, M2, A–E`) + 95% *Bootstrap CI* + Konsistensi Internal + Med/Mean/P95 latensi, **Tabel 4.6** & *Confusion Matrix* menyoroti **Model Terbaik C**, **Tabel 4.7** McNemar 1-variabel + *Holm-Bonferroni*, uji `batch=1` vs `batch=10`, **Tabel 4.8 & Gambar 4.5** kalibrasi ECE, **Tabel 4.9** proyeksi biaya 29.873 situs (USD 4,29), **Tabel 4.10** *Black-Box* formal (`BB-01`..`BB-08`), serta **Tabel 4.11** *Error Analysis* 85 kasus Model C secara objektif dan ter-*defang*. | 25 hlm (mandiri) |
| **BAB V — Penutup (`BAB_V_2026-12-22_v2`)** | Kesimpulan terkalibrasi penuh terhadap desain faktorial, *baseline* non-LLM, Holm-Bonferroni, konsistensi `batch`, kalibrasi ECE, dan posisi sistem sebagai alat bantu penyaringan awal; 5 saran lanjutan terukur. | 5 hlm (mandiri) |
| **Daftar Pustaka & Lampiran A–D** | **54 pustaka IEEE** sekuensial `[1]`–`[54]` (0 lompatan, 7 karya dosen ITPLN), ditambah **Lampiran A** (Pedoman Anotasi & Prioritas Konflik), **Lampiran B** (Teks utuh *System Prompt* `v1` & `v2`), **Lampiran C** (Kode Skema Pydantic), dan **Lampiran D** (25 sampel *error* Model C teranonimisasi). | 12 hlm |

### 2.2 Ringkasan Hasil Eksperimen Baru di `versi-2` (`ringkasan_evaluasi_gold_v2.json`)

- **3 *Baseline* Non-LLM ($N = 250$):** `M0` (*Majority*) Acc 36,00%, Macro-F1 5,88%; `M1` (*Rule-Based Keyword*) Acc 56,40%, Macro-F1 37,06%, F1-Ilegal 57,14%; `M2` (*TF-IDF + Linear SVM*, 3-Fold CV terawasi) Acc 69,60%, Macro-F1 47,77%, W-F1 65,80%, F1-Ilegal 77,50%.
- **Konfigurasi Baru E (`gemini-3.1-flash-lite + v1_baseline`):** Acc 63,60%, Macro-F1 44,61%, W-F1 60,84%, F1-Ilegal 71,05% (kat) / 71,86% (LLM), Konsistensi 94,0%, Latensi rata-rata 5.699 ms.
- **Konfigurasi Terbaik C (`gemini-3.1-flash-lite + v2_lengkap`):** Acc 66,00% (95% CI `60,8–71,6%`), **Macro-F1 52,27%** (`42,1–60,5%`, unggul +4,50 poin% atas SVM terawasi tanpa satu pun data latih!), W-F1 63,89%, F1-Ilegal 71,62% (kat) / 73,04% (LLM), Konsistensi 96,8%, Latensi median/rata-rata 5.528 / 7.119 ms.
- **Uji McNemar + *Holm-Bonferroni* (9 pasangan 1-variabel):** Dua perbandingan lolos ambang ketat Holm: `C vs M1` pada 9 kategori ($p = 0{,}00150 < 0{,}00556$) dan `A vs D` pada Biner Ilegal kolom LLM ($p = 0{,}00418 < 0{,}00625$).
- **Uji Konsistensi `batch = 1` vs `batch = 10` ($N = 30$):** Kesepakatan 9-kategori **83,33%**, ***Cohen's Kappa* $\kappa = 0{,}7875$**, kesepakatan legalitas **80,00%**.
- **Kalibrasi `tingkat_keyakinan`:** `ECE Model C = 30,17%`, `ECE Model A = 30,90%` (*overconfident* namun monotonik: akurasi 73,80% pada rentang `0,91–1,00` vs 47,37% pada `0,71–0,90` dan 0,00% pada `0,51–0,70`).
- **Pengujian *Black-Box* Live (`http://localhost:3005`):** 7/8 skenario lulus penuh (termasuk Anti-SSRF `127.0.0.1` dan `169.254.169.254`), plus 1 temuan minor teridentifikasi jujur pada `BB-06` (*auto-prefix* `https://` pada string non-domain).
- **Kebersihan Repositori:** Berkas non-primer `Cari_25_Jurnal_Utama_20192026_Terbagi_ke_6_kl.pdf` telah dipindahkan dari `Referensi/PDF/` ke `Pedoman dan panduan/`.

---

## 3. Daftar Poin Revisi yang Belum Terlaksana & Agenda Konsultasi Dosen Pembimbing (Target `versi-3`)

Bagian ini merangkum daftar hal yang sengaja ditunda atau memerlukan keputusan bersama **Dr. Efy Yosrita, S.Si., M.Kom** sebelum menyusun `versi-3`:

### 3.1 Lima Pertanyaan Kunci untuk Bimbingan Dr. Efy Yosrita
1. **Audit Ulang *Gold Standard* & Anotator Kedua (*Cohen's Kappa*):** Apakah dosen pembimbing menyarankan pelabelan ulang *blind* menyeluruh terhadap 250 sampel (berbasis arsip HTML 11 Desember agar bebas *temporal drift* + perbaikan 10 situs *fintech* OJK di `pinjol_ilegal`) bersama 1 rekan mahasiswa sebagai anotator kedua untuk melaporkan *inter-annotator Cohen's Kappa*?
2. **Penambahan Sampel Kelas Minoritas:** Apakah diperlukan penambahan 50–100 sampel terverifikasi khusus kelas minoritas (`pinjol_ilegal` murni dari daftar penindakan Satgas PASTI OJK, `malware`, `pornografi`) agar total *Gold Standard* menjadi 300–350 situs ($n \ge 15$ per kelas), atau cukup 250 situs yang dibersihkan?
3. **Pembaruan Sampel Produksi 1.000 Situs & Ablasi 4-Arah:** Apakah 1.000 sampel eksplorasi (Tabel 4.3) perlu dijalankan ulang menggunakan model pemenang `gemini-3.1-flash-lite + v2_lengkap`, dan apakah uji ablasi perlu diperluas menjadi 4 kombinasi (URL saja, konten saja, URL+konten, lengkap) serta 2–3 kali pengulangan?
4. **Pengetatan Validasi Input Portal (`BB-06`) & Tangkapan Layar UI:** Penambahan 3–4 tangkapan layar resolusi tinggi antarmuka portal web Next.js (`http://localhost:3005`) pada Sub-bab 4.1.6 (tertunda di `versi-2` karena *remote debugging* Chrome lokal belum aktif) sekaligus perbaikan regex validasi domain untuk menutup temuan minor `BB-06`.
5. **Kelengkapan Waktu/Jadwal Penelitian & Format Administratif:** Konfirmasi apakah jadwal penelitian 6 bulan (matriks Gantt/tabel di BAB III) perlu ditambahkan sebelum seminar proposal/hasil.

### 3.2 Checklist Administratif Pra-Sidang (Target `versi-3` / Final Sidang)
- [ ] Menambahkan 3–4 *screenshot* resolusi tinggi antarmuka portal web Next.js pada Sub-bab 4.1.6 dan memperbaiki validasi regex hostname (`BB-06`).
- [ ] Menambahkan **Halaman Judul Dalam**, **Lembar Pernyataan Keaslian**, **Lembar Pengesahan Pembimbing & Penguji**, **Ucapan Terima Kasih**, **Pernyataan Persetujuan Publikasi**, dan **Riwayat Hidup** (maks. 1 halaman).
- [ ] Menambahkan **URL dan tanggal akses** pada entri Siaran Pers/Laporan Komdigi dan OJK serta memperbarui status publikasi resmi (bila ada) untuk *preprint* arXiv di Daftar Pustaka.
- [ ] Menghubungkan seluruh sitasi `[1]`–`[54]` dengan *plugin* **Mendeley Cite** menggunakan `Draft_Skripsi/Referensi/referensi_skripsi.bib`.
- [ ] Menyusun **Draft Artikel Publikasi (Lampiran 33 Pedoman ITPLN 2025)** maks. 10 halaman (TNR 11 pt, spasi 1,15, gaya IEEE min. 15 kutipan).
- [ ] Menjalankan pengecekan kemiripan **Turnitin (< 30%)** sebelum pendaftaran sidang.
