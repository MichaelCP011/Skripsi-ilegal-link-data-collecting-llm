# Catatan Revisi dan Pelacakan Versi: `versi-3 27 Desember 2026`

- **Berkas FINAL Acuan:**
  - `Draft_Skripsi/FINAL/versi-3 27 Desember 2026.md`
  - `Draft_Skripsi/FINAL/versi-3 27 Desember 2026.docx`
  - `Draft_Skripsi/FINAL/versi-3 27 Desember 2026.pdf` (**70 halaman total**: Sampul + 8 halaman bagian awal Romawi `i`–`viii` + 57 halaman isi & Daftar Pustaka + 4 halaman Lampiran A–D; 60 pustaka IEEE terpadu termasuk 7 karya dosen ITPLN)
- **Berkas Per-Bab Tersinkronisasi Versi 3 (Seluruh `versi-1` dan `versi-2` Tetap Dipertahankan Utuh):**
  - `Draft_Skripsi/BAB I/BAB_I_2026-12-27_v3.{md,docx,pdf}` (11 halaman)
  - `Draft_Skripsi/BAB II/BAB_II_2026-12-27_v3.{md,docx,pdf}` (13 halaman)
  - `Draft_Skripsi/BAB III/BAB_III_2026-12-27_v3.{md,docx,pdf}` (25 halaman)
  - `Draft_Skripsi/BAB IV/BAB_IV_2026-12-27_v3.{md,docx,pdf}` (18 halaman)
  - `Draft_Skripsi/BAB V/BAB_V_2026-12-27_v3.{md,docx,pdf}` (4 halaman)
- **Judul Skripsi Baru (13 kata — mematuhi batas maks. 15 kata ITPLN 2025):** *Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Acuan:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025

---

## 1. Sumber Poin Revisi Menuju `versi-3` (Evaluasi Bimbingan & Transformasi Strategis)

Berdasarkan hasil telaah bimbingan terhadap `versi-2` (skor indikatif 82–85/100) yang menyoroti kelemahan utama pada validitas *Gold Standard* 9 kelas beranotator tunggal (bias label `pinjol_ilegal`, minimnya sampel minoritas, serta risiko tudingan subjektivitas pelabelan mahasiswa S1), dilakukan penyelarasan arah penelitian ke jalur ***Data Engineering* Kategorisasi Teks Tanpa Data Latih Berlabel (*Zero-Training*)**:

1. **Perubahan Judul dan Fokus Ilmiah:** Berubah dari deteksi keamanan 9 kelas menjadi *Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web* (13 kata), membandingkan enam metode tanpa data latih (`M1`–`M6`) lintas tiga paradigma dengan masukan teks 100% seragam.
2. **Skema Dua Kelas yang Lebih Jujur (`Berisiko` vs `Tidak Berisiko`):** Menggantikan *Legal/Ilegal* dan *Aman/Tidak Aman* disertai argumentasi konseptual di BAB I dan BAB III bahwa teks statis tidak dapat menetapkan status hukum regulator maupun menjamin keamanan teknis absolut.
3. **Penghapusan 100% Label Subjektif Mahasiswa (Protokol *Silver Standard* Konsensus Ganda):** Menggantikan pelabelan manual tunggal dengan dua lapis evaluasi objektif:
   - Evaluasi internal *unsupervised* dan uji skalabilitas nyata (`100` hingga `29.883` konten unik SHA-256) di dua ruang representasi (`SBERT 384-d` dan `TF-IDF SVD 100-d`).
   - Acuan eksternal ***Silver Standard* 300 situs seimbang** (`150 Berisiko` + `150 Tidak Berisiko`) hasil konsensus ganda daftar terkurasi (Tranco Top 1M, OpenPhish, Phishing.Database, HaGeZi TIF, HaGeZi Gambling, BlocklistProject Piracy) dan VirusTotal API v3, disertai `dev_100` terpisah penuh (*zero leakage*) khusus penamaan kelompok *K-Means*.
4. **Penambahan 6 Metode Tanpa Data Latih Lintas 3 Paradigma + Infrastruktur GPU Lokal:**
   - Pemasangan PyTorch CUDA, *Multilingual Sentence-BERT* (`paraphrase-multilingual-MiniLM-L12-v2`), dan **Ollama (`qwen3:4b`)** pada laptop RTX 3050 4 GB VRAM (`OLLAMA_MODELS=D:\ollama_models`, `HF_HOME=D:\SKRIPSI\.hf_cache`).
   - Penambahan **9 pustaka ilmiah terverifikasi OpenAlex** (`reimers2019sbert`, `reimers2020multilingual`, `sculley2010minibatch`, `lepochat2019tranco`, `yin2019zeroshot`, `qwen2025qwen3`, `rousseeuw1987silhouette`, `davies1979dbi`, `hubert1985ari`) sehingga total repositori menjadi **63 pustaka** (60 tersitasi aktif berurutan pada `FINAL versi-3`, termasuk 7 karya dosen ITPLN).
5. **Penyederhanaan Gaya Bahasa & Perbaikan Portal Web (`BB-06`):** Seluruh BAB I–V ditulis ulang dengan Bahasa Indonesia akademik yang lugas, ringkas, mudah dipahami dan dipertahankan lisan saat sidang, sekaligus menutup temuan minor `BB-06` pada `4_Hasil/aplikasi_web/src/lib/crawler.ts` sehingga uji *Black-Box* naik dari 7/8 menjadi **8/8 Lulus (100%)**.

---

## 2. Ringkasan Hasil Eksperimen Utama `versi-3` (`ringkasan_komparasi_v3.json` & `skalabilitas_29873.json`)

| Metode | Accuracy (95% CI) | Precision | Recall | F1 Risiko | Macro-F1 | ARI | Waktu 29.883 Situs | VRAM GPU | Biaya 29.883 |
| --- | :-: | --: | --: | --: | --: | --: | --: | --: | --: |
| `M1` TF-IDF + K-Means | 50,00% (44,3–55,7) | 50,00% | 3,33% | 6,25% | 36,08% | -0,0004 | 20,12 dtk | 0 MiB | Rp0 |
| `M2` SBERT + K-Means | 62,33% (56,7–67,7) | **87,76%** | 28,67% | 43,22% | 57,52% | 0,0591 | 63,47 dtk | 977 MiB | Rp0 |
| `M3` TF-IDF + Cosine | 65,67% (60,0–71,0) | 64,60% | 69,33% | 66,88% | 65,62% | 0,0952 | **18,37 dtk** | 0 MiB | Rp0 |
| `M4` SBERT + Cosine | 60,33% (54,7–66,0) | 57,14% | **82,67%** | 67,57% | 58,25% | 0,0401 | 62,87 dtk | 977 MiB | Rp0 |
| `M5` LLM Lokal Qwen3 4B | 71,33% (66,3–76,3) | 81,37% | 55,33% | 65,87% | 70,58% | 0,1796 | 44,85 jam* | 2.347 MiB | Rp0 |
| **`M6` LLM Cloud Gemini 3.1** | **79,33% (74,7–83,7)** | 86,07% | 70,00% | **77,21%** | **79,15%** | **0,3421** | 2,01 jam* | 0 MiB | USD 2,49 |

- **Uji *McNemar* + *Holm-Bonferroni* (10 pasangan, $\alpha = 0{,}05$):** `M6` unggul signifikan atas seluruh 5 metode lain ($p \le 0{,}00012$); `M5` unggul signifikan atas `M4` ($p = 0{,}00318$); `M2` unggul signifikan atas `M1` ($p < 0{,}00001$).
- **Stabilitas & Kepatuhan JSON:** `M5` mencapai kesepakatan ulang 50 situs **100,0%** (`ARI = 1,0000`), kepatuhan JSON `99,67%` (1 *read timeout* `#103356 ebayi[.]org`, **0 blokir kebijakan**); `M6` mencapai kesepakatan `batch=1` vs `batch=10` **98,0%** (`ARI = 0,9200`), kepatuhan JSON `99,67%` (1 penolakan filter *cloud* `prohibited_content` pada `#48959 www[.]arbada[.]com`).
- **Simulasi Alur Hibrida Dua Tahap:** `M4 -> M6` memangkas `27,7%` panggilan API *cloud* sambil menjaga *Accuracy* **`77,00%`** dan *Precision* **`85,22%`**; `M3 -> M6` memangkas `46,3%` panggilan API pada CPU dengan *Accuracy* **`72,33%`**.
- **Pengujian *Black-Box* Portal Web (`http://localhost:3005`):** **8/8 Lulus (100%)** (`BB-01` s.d. `BB-08`, termasuk perbaikan validasi domain `BB-06` dan proteksi anti-SSRF).

---

## 3. Daftar Poin yang Belum Terlaksana (Checklist Administratif Pra-Sidang)

Poin teknis dan metodologis utama seluruhnya telah terselesaikan pada `versi-3`. Sisa pekerjaan berikut bersifat administratif kampus menjelang pendaftaran sidang bersama **Dr. Efy Yosrita, S.Si., M.Kom**:

- [ ] Meminta persetujuan resmi **Dr. Efy Yosrita** atas judul baru 13 kata dan skema evaluasi *Silver Standard* dua kelas `versi-3`.
- [ ] Menambahkan 3–4 tangkapan layar (*screenshot*) antarmuka portal web Next.js (`http://localhost:3005`) apabila dosen pembimbing menghendaki bukti visual UI tambahan di Sub-bab 4.2.4.
- [ ] Menambahkan lembar administratif kampus (**Halaman Judul Dalam**, **Lembar Pernyataan Keaslian**, **Lembar Pengesahan Pembimbing & Penguji**, **Ucapan Terima Kasih**, **Pernyataan Persetujuan Publikasi**, dan **Daftar Riwayat Hidup** maks. 1 halaman).
- [ ] Menghubungkan seluruh 60 sitasi terpadu ke *plugin* **Mendeley Cite** menggunakan `Draft_Skripsi/Referensi/referensi_skripsi.bib` (sudah memuat seluruh 63 entri BibTeX terverifikasi).
- [ ] Menyusun **Draft Artikel Publikasi (Lampiran 33 Pedoman ITPLN 2025)** maks. 10 halaman (TNR 11 pt, spasi 1,15, IEEE min. 15 sitasi) berbasis hasil komparasi `versi-3`.
- [ ] Menjalankan pemeriksaan kemiripan **Turnitin (< 30%)** dan mencetak dokumen akhir.
