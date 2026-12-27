# LOGBOOK REVISI DAN PROGRES PENYUSUNAN SKRIPSI

- **Judul Skripsi Aktif (`versi-3`, 13 kata):** *Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web*
- **Judul Arsip (`versi-1` & `versi-2`, 15 kata):** *Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Program Studi:** Sarjana Teknik Informatika — Fakultas Telematika Energi, Institut Teknologi PLN (ITPLN)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Pedoman:** `PD-A03-2-003-03` Pedoman Tugas Akhir ITPLN 2025

---

## Tabel Indeks Kronologis Versi dan Revisi

| Versi / Tahap | Tanggal | Sumber Masukan | Ringkasan Perubahan Utama | Dokumen Luaran | Status |
| :---: | :---: | --- | --- | --- | :-: |
| **Tahap 0** | 11–12 Des 2026 | Eksplorasi awal & bimbingan konsep | Pengumpulan 107.830 rekaman mentah via Go *crawler* di VPS Azure Singapura, perancangan *Data Warehouse* PostgreSQL 16 (31.955 *Data Mart*, 29.873 unik SHA-256), serta draf awal BAB III non-pedoman (`BAB_III_2026-12-12`). | `BAB III/BAB_III_2026-12-12.{md,docx,pdf}` | Arsip |
| **Tahap 1** | 15–16 Des 2026 | Bimbingan definisi operasional, CRISP-DM, & pedoman ITPLN | Perubahan paradigma *clustering* -> klasifikasi 9 kategori; pengumpulan & verifikasi 54 pustaka IEEE (7 karya dosen ITPLN); penulisan ulang penuh BAB III berbasis CRISP-DM + 13 persamaan OMML + 4 diagram 300 DPI. | `BAB III/BAB_III_2026-12-16.{md,docx,pdf}` | Arsip |
| **Tahap 2** | 17–22 Des 2026 | Bimbingan 17 Des 2026 (Dr. Efy Yosrita) | Rumusan masalah diturunkan per fase CRISP-DM; pelabelan *blind* 250 *Gold Standard* berbantuan 3 bukti non-LLM (PNG *sandbox*, VirusTotal v3, terjemahan literal); eksekusi evaluasi 4 konfigurasi LLM (`A–D`); pembangunan portal web Next.js. | `4_Hasil/evaluasi_bab4/ringkasan_evaluasi_gold.json` | Selesai |
| **`versi-1`** | 22 Des 2026 (19:30 WIB) | Integrasi draf lengkap pertama (BAB I–V) | Penulisan perdana BAB I, II, IV, V; penggabungan utuh perdana `FINAL / versi-1 22 Desember 2026` (76 halaman, 54 pustaka IEEE terpadu, 16 tabel, 10 gambar); pengisian identitas sampul resmi. | `FINAL/versi-1 22 Desember 2026.{md,docx,pdf}`, `Revisyit/versi-1 22 Desember 2026.md` | Tersimpan |
| **Audit Mandiri** | 22 Des 2026 (19:45 WIB) | 3 penelaah sejawat (Teman 1, 2, 3) berbasis PDF `versi-1` | Identifikasi celah validitas (*confounding* `C vs D`, ketiadaan *baseline* non-LLM, audit *overlap*, konsistensi `batch=1 vs 10`, kalibrasi ECE, ketepatan teknis 3.4, nada defensif *error analysis*, dan bukti *black-box*) serta verifikasi silang terhadap DB & PDF asli. | Dipetakan & ditindaklanjuti ke `versi-2` & agenda `versi-3` | Selesai |
| **`versi-2`** | 22 Des 2026 (20:40 WIB) | Tindak lanjut poin tertunda `versi-1` + revisi krusial 3 penelaah | Eksekusi Konfigurasi E (`3.1+v1`), 3 *baseline* non-LLM (`M0, M1, M2`), uji `batch=1 vs 10`, kalibrasi ECE, Bootstrap 95% CI, Holm-Bonferroni, audit *overlap* ($N=241$), uji *Black-Box* live (`BB-01`..`BB-08`), pembaruan 5 grafik 300 DPI, sinkronisasi **seluruh BAB I–V v2**, penambahan Abstrak ID/EN, Daftar Notasi, serta Lampiran A–D (`93 halaman`). | `BAB I–V/*_2026-12-22_v2.*`, `FINAL/versi-2 22 Desember 2026.{md,docx,pdf}`, `Revisyit/versi-2 22 Desember 2026.md` | Tersimpan |
| **`versi-3`** | 27 Des 2026 | Telaah bimbingan `versi-2` & transformasi jalur *Data Engineering* | Perubahan judul 13 kata fokus perbandingan 6 metode tanpa data latih (`M1`–`M6`: *Clustering*, *Cosine*, LLM Lokal Ollama `qwen3:4b` di RTX 3050 & LLM *Cloud* `gemini-3.1-flash-lite`); skema 2 kelas `Berisiko`/`Tidak Berisiko`; penghapusan 100% label subjektif via *Silver Standard* 300 situs + `dev_100` (VirusTotal v3 & Tranco); uji skala penuh 29.883 konten unik + RAM/VRAM; penambahan 9 jurnal OpenAlex (60 sitasi terpadu); 11 gambar v3 & 14 persamaan OMML baru; perbaikan `BB-06` (**8/8 Lulus**); penyederhanaan gaya bahasa BAB I–V (`70 halaman`). | `BAB I–V/*_2026-12-27_v3.*`, `FINAL/versi-3 27 Desember 2026.{md,docx,pdf}`, `Revisyit/versi-3 27 Desember 2026.md` | **Aktif** |

---

## Matriks Keterlacakan Perubahan per Bab (`versi-1` -> `versi-2`)

| Bab / Komponen | Berkas `versi-1` | Berkas `versi-2` | Perubahan Spesifik yang Dilakukan |
| --- | --- | --- | --- |
| **Bagian Awal** | Sampul + Daftar Isi/Tabel/Gambar | + **Abstrak (ID/EN)**, **Daftar Notasi**, **Daftar Lampiran** | Melengkapi abstrak 2 bahasa (1 paragraf, spasi 1, 5 kata kunci abjad), tabel simbol matematis, dan penomoran `PAGEREF` aktif. |
| **BAB I** | `BAB_I_2026-12-22.{md,docx,pdf}` (12 hlm) | `BAB_I_2026-12-22_v2.{md,docx,pdf}` (13 hlm) | Koreksi angka Satgas PASTI (`1.199+250+61+2=1.512`), ruang lingkup multibahasa (9,92% ID) & skala inferensi diperjelas, 1.6 Kebaharuan dipertajam, perbandingan angka Siswipraptini dihapus, seluruh kata `"saya"` diubah menjadi impersonal. |
| **BAB II** | `BAB_II_2026-12-22.{md,docx,pdf}` (13 hlm) | `BAB_II_2026-12-22_v2.{md,docx,pdf}` (13 hlm) | Penambahan **Tabel 2.2 Matriks Kesenjangan Penelitian** dan perluasan ringkas teori evaluasi (*data leakage*, *temporal drift*, ECE, *Cohen's Kappa*, *Holm-Bonferroni*, *Bootstrap*). |
| **BAB III** | `BAB_III_2026-12-16.{md,docx,pdf}` (34 hlm) | `BAB_III_2026-12-22_v2.{md,docx,pdf}` (33 hlm) | Penambahan **3.2.4 Prioritas Konflik**, terminologi *Breadth-First/Depth-Limited* & 4 komponen *preprocessing*, koreksi teknis Transformer kanonis vs RoPE/Pre-RMSNorm & sifat *proprietary* API Gemini, **Persamaan `(3.14)` *Cohen's Kappa***, sinkronisasi **Tabel 3.7** (8 model + audit), penambahan **Tabel 3.8 Lingkungan Reproduksibilitas**, serta rancangan *Black-Box* 3.5.2. |
| **BAB IV** | `BAB_IV_2026-12-22.{md,docx,pdf}` (20 hlm) | `BAB_IV_2026-12-22_v2.{md,docx,pdf}` (25 hlm) | Pemisahan **Tabel 4.1 & 4.2** (masing-masing 100%), catatan kebetulan `22.979`, durasi *crawl* 65 mnt, audit *overlap* ($N=241$), **Tabel 4.5** 8 model (`M0–M2, A–E`) + 95% CI + Konsistensi Internal + Med/Mean/P95, **Model Terbaik C** sebagai sorotan utama *Confusion Matrix* & *Error Analysis* (85 kasus, ter-*defang*, objektif), **Tabel 4.7** McNemar 1-variabel + *Holm-Bonferroni*, uji `batch=1 vs 10`, **Tabel 4.8 & Gambar 4.5** kalibrasi ECE, **Tabel 4.9** proyeksi biaya 29.873 situs, dan **Tabel 4.10** *Black-Box* formal (`BB-01`..`BB-08`). |
| **BAB V** | `BAB_V_2026-12-22.{md,docx,pdf}` (5 hlm) | `BAB_V_2026-12-22_v2.{md,docx,pdf}` (5 hlm) | Penyelerasan penuh angka faktorial, *baseline* non-LLM, Holm-Bonferroni, konsistensi `batch`, ECE, dan posisi sistem sebagai alat bantu penyaringan awal; pembaruan 5 saran teknis. |
| **Lampiran** | Belum ada | **Lampiran A, B, C, D** (hlm. 77–83 isi) | Penambahan Pedoman Anotasi & Prioritas Konflik, teks utuh *System Prompt* `v1` & `v2`, kode penuh skema Pydantic, serta 25 sampel *error* Model C teranonimisasi. |

---

## Catatan Pengendalian Integritas Ilmiah

1. **Anti-Bias Konfirmasi pada *Gold Standard*:** Label pada tabel `tabel_evaluasi_gold` PostgreSQL **tidak diubah secara otomatis maupun selektif** setelah evaluasi LLM dijalankan. Temuan kekeliruan 10 sampel *fintech* OJK dan 16 kasus *temporal drift* dicatat secara terbuka di BAB IV dan BAB V, menunggu arahan dosen pembimbing untuk protokol audit ulang *blind* multi-anotator.
2. **Keutuhan Jejak Versi:** Seluruh berkas `versi-1` pada `BAB I`–`BAB V`, `FINAL/`, dan `Revisyit/` tetap dipertahankan berdampingan dengan `versi-2` sehingga setiap perubahan angka, argumen, maupun tata letak dapat dibandingkan langsung.
3. **Kepatuhan Format & Pustaka:** Seluruh naskah `versi-2` dan `versi-3` telah melewati audit otomatis: **0 *em-dash* (`—`)**, **0 kata ganti `"saya"`**, penomoran pustaka IEEE sekuensial tanpa lompatan (`54/54` pada `versi-2` dan `60/60` pada `versi-3`, termasuk **7 karya dosen ITPLN**), **14 persamaan native Word OMML `(3.1)`–`(3.14)`**, serta seluruh tabel berformat 3 garis horizontal resmi ITPLN 2025.
4. **Penghapusan Label Subjektif pada `versi-3`:** Seluruh acuan uji `versi-3` (`silver_standard_v3` di PostgreSQL) dibangun 100% secara otomatis lewat konsensus daftar sumber terkurasi dan VirusTotal API v3 tanpa penyuntingan manual peneliti, dan seluruh anomali (1 *timeout* lokal `M5`, 1 blokir `prohibited_content` *cloud* `M6`, serta situs populer berisiko pada Tranco) dilaporkan transparan pada BAB IV.
