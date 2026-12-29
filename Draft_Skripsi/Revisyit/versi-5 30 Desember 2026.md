# Catatan Revisi dan Pelacakan Versi: `versi-5 30 Desember 2026`

- **Berkas FINAL Acuan:**
  - `Draft_Skripsi/FINAL/versi-5 30 Desember 2026.md`
  - `Draft_Skripsi/FINAL/versi-5 30 Desember 2026.docx`
  - `Draft_Skripsi/FINAL/versi-5 30 Desember 2026.pdf` (**67 halaman total**: Sampul + 8 halaman bagian awal Romawi `i`–`viii` + 58 halaman isi, Daftar Pustaka, dan Lampiran A–E; **63 pustaka IEEE terpadu** termasuk 7 karya ilmiah dosen ITPLN + 3 studi *peer-reviewed* VirusTotal ACM/USENIX)
- **Berkas Per-Bab Tersinkronisasi Versi 5 (Seluruh `versi-1`, `versi-2`, `versi-3`, dan `versi-4` Tetap Dipertahankan Utuh):**
  - `Draft_Skripsi/BAB I/BAB_I_2026-12-30_v5.{md,docx,pdf}` (10 halaman)
  - `Draft_Skripsi/BAB II/BAB_II_2026-12-30_v5.{md,docx,pdf}` (13 halaman)
  - `Draft_Skripsi/BAB III/BAB_III_2026-12-30_v5.{md,docx,pdf}` (21 halaman)
  - `Draft_Skripsi/BAB IV/BAB_IV_2026-12-30_v5.{md,docx,pdf}` (18 halaman)
  - `Draft_Skripsi/BAB V/BAB_V_2026-12-30_v5.{md,docx,pdf}` (4 halaman)
- **Judul Skripsi (13 kata):** *Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web*
- **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. `202331203`)
- **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom
- **Standar Acuan:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025

---

## 1. Pelacakan Tuntas Koreksi Kritis & Penajaman Menuju `versi-5` (Pra-Bimbingan Akhir)

Seluruh temuan kritis hasil tinjauan mandiri atas `versi-4` telah diverifikasi terhadap kode, basis data, *tokenizer* SBERT, dan halaman tarif resmi Google AI Studio (`ai.google.dev`), lalu diselesaikan tanpa menambah eksperimen besar sambil tetap menjaga arahan eksplisit Dr. Efy Yosrita (formulasi Transformer BAB III dan implementasi *Data Warehouse* tetap utuh):

| No | Aspek Revisi Kritis & Substansi | Tindakan Perbaikan pada `versi-5` | Status |
| :-: | --- | --- | :-: |
| 1 | Klaim keliru perubahan `M1` (+35) & `M2` (+16) serta riwayat "Versi 3/4" di isi skripsi | Menghapus narasi pembandingan riwayat revisi dan klaim keliru penyebab kenaikan `M1/M2`; menjelaskan secara jujur kepekaan *fitting* `MiniBatchKMeans` terhadap komposisi korpus & *centroid*; seluruh isi naskah & 15 gambar `v5` bersih dari istilah `Versi 3`/`Versi 4`. | **Selesai** |
| 2 | Perlakuan 1 kasus *timeout* `M5` (`#56 ebayi[.]org`) di Confusion Matrix `N = 300` | Dijelaskan transparan pada BAB IV.2.1 bahwa 1 *read timeout* dialihkan ke *fallback* `Tidak Berisiko` (`TN=140`, akurasi `74,33%`), disertai analisis sensitivitas: `N = 299` (`74,25%`, `Spec 93,29%`) dan bila dihitung salah (`74,00%`), tanpa mengubah peringkat maupun uji *McNemar*. | **Selesai** |
| 3 | Batas panjang 128 token pada SBERT (`M2` & `M4`) | Diverifikasi langsung pada *tokenizer* `paraphrase-multilingual-MiniLM-L12-v2` (`max_seq_length = 128` token; 296/300 atau `98,7%` situs uji terpotong pada 128 token awal) dan dicatat eksplisit pada BAB II, BAB III.4.1, Gambar 3.5, serta Keterbatasan BAB IV.3.3. | **Selesai** |
| 4 | Koreksi tarif resmi Google AI Studio bagi `gemini-3.1-flash-lite` | Diperbarui ke tarif resmi *Standard Paid Tier* **\$0,25 / 1M token masukan** dan **\$1,50 / 1M token keluaran**: estimasi per 1.000 situs menjadi **USD 0,2476 (~Rp3.960)**, proyeksi penuh 29.883 situs **USD 7,40 (~Rp118.400)**, dan penghematan SHA-256 **USD 0,52**; metode lokal dicatat tegas **"Biaya API Rp0"** (listrik & perangkat keras tidak dihitung). | **Selesai** |
| 5 | Penonjolan temuan `M3` vs `M6` (pengurangan *false positive* `49 -> 7`) | Ditambahkan **`Tabel 4.4`** khusus dan pembahasan tajam pada Abstrak, BAB IV.2.1, dan BAB V bahwa keunggulan terbesar `M6` atas `M3` bukan selisih temuan berisiko (`105` vs `104`, 82 sama), melainkan pengurangan salah tanda situs tidak berisiko sebesar **85,7%** (`49 -> 7`). | **Selesai** |
| 6 | Pemisahan pengukuran aktual vs proyeksi, hibrida, & koreksi `Tabel 4.12` | `Tabel 4.8` menambah kolom `Jenis Pengukuran` (`Aktual Penuh` vs `Proyeksi 300`); `Gambar 4.4` memisahkan visual zona aktual (solid) & proyeksi (putus); `Tabel 4.11` meringkas simulasi hibrida dengan istilah akurat **"pengurangan jumlah dokumen diteruskan ke LLM (`30,3%` / `49,0%`)"**; `Tabel 4.12` memperbaiki `M2` menjadi ***Precision* keseluruhan kelas Berisiko (`87,32%`)**. | **Selesai** |
| 7 | Pengerucutan Rumusan Masalah, BAB II, Objektivitas Bahasa, & BAB V | Rumusan Masalah & Tujuan dikerucutkan menjadi **3 poin tajam** (Implementasi Data Warehouse/SHA-256, Ketepatan `M1`–`M6`, dan Efisiensi + Portal Web) dengan tetap menghormati arahan Bu Efy; ditambah **`Tabel 2.3`** perbandingan 3 paradigma; dihilangkan seluruh kata hiperbola/absolut (`100% objektif`, `zero leakage`, `melonjak`, `menyapu bersih`, `ratusan ribu teks`); istilah diperbaiki ke **"tanpa pelatihan terawasi khusus"**; BAB V diringkas menjadi **3 Kesimpulan langsung & 3 Saran tajam**. | **Selesai** |
| 8 | Revisi mikro `Peta-Revisi-Skripsi-V5.md` (11 poin + 6 perapian) & portal 6 metode | Seluruh 11 poin mikro diterapkan pada `BAB II`–`BAB V`, `FINAL`, dan Lampiran: kronologi audit 12 domain (§3.5.1 & §4.1.2); kasus `#51` (§4.3.3); pembuka §5.1; koreksi selisih mentah `Tabel 4.4` (`+14,33` & `+11,51` poin%); pengurutan nilai *p* eksak dua sisi & perbaikan peringkat ambang Holm 10 uji (`Tabel 4.6`, §4.2.1, §5.1, Lampiran E.5); penggantian klaim kausal setelah `Tabel 4.4`; koreksi faktual `#20 marksandspencer` (`Tabel 4.7`); batasan 45 FN pada `M6` (`Tabel 4.12`); `+ 1` (`smooth_idf=True`) pada Persamaan `(3.2)` OMML & Lampiran E.2 (`cos = 0,9707`); kejelasan *Silhouette* `N = 29.883` (`Tabel 4.10`) vs `N = 300` (`Gambar 4.6`); kode `B`/`T` di Lampiran D; URL tarif Google AI Studio + kurs Rp16.000/USD (`Tabel 4.9`); format `2.347 MiB`; pembaruan `Gambar 2.1`, urutan sitasi `Tabel 3.1`, dan tangkapan layar baru **`Gambar 4.7`** portal web Next.js yang kini mengintegrasikan seluruh **6 model riset (`M1`–`M6`)** secara langsung. | **Selesai** |

---

## 2. Ringkasan Angka Final Terverifikasi (`versi-5 30 Desember 2026`)

| Metode | Accuracy (%) | F1 Risiko (%) | TP / FP / FN / TN | Waktu 29.883 Situs | Jenis Waktu | Puncak VRAM | Estimasi Biaya API (29.883) |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 61,67% | 59,65% | 85 / 50 / 65 / 100 | 20,12 dtk | Aktual | 0 MiB | Rp0 (lokal) |
| `M2` SBERT + K-Means | 67,67% | 56,11% | 62 / 9 / 88 / 141 | 63,47 dtk | Aktual | 977 MiB | Rp0 (lokal) |
| `M3` TF-IDF + Cosine | 68,33% | 68,65% | 104 / 49 / 46 / 101 | **18,37 dtk** | Aktual | 0 MiB | Rp0 (lokal) |
| `M4` SBERT + Cosine | 63,00% | 69,08% | 124 / 85 / 26 / 65 | 62,87 dtk | Aktual | 977 MiB | Rp0 (lokal) |
| `M5` Ollama Qwen3 4B | 74,33%* | 68,31% | 83 / 10 / 67 / 140 | 34,93 jam | Proyeksi | 2.347 MiB | Rp0 (lokal) |
| **`M6` Gemini 3.1** | **82,67%** | **80,15%** | **105 / 7 / 45 / 143** | 2,32 jam | Proyeksi | 0 MiB | **USD 7,40 (~Rp118.400)** |

*\*Sensitivitas 1 timeout `M5` (`#56 ebayi[.]org`): `74,25%` (`N=299`) atau `74,00%` (jika dihitung salah).*

---

## 3. Sisa Agenda Administratif Menjelang Sidang

- [ ] Menambahkan lembar administratif kampus (**Halaman Judul Dalam**, **Lembar Pernyataan Keaslian**, **Lembar Pengesahan**, **Ucapan Terima Kasih**, **Persetujuan Publikasi**, dan **Daftar Riwayat Hidup** maks. 1 halaman).
- [ ] Menghubungkan 63 sitasi terpadu ke *plugin* **Mendeley Cite** via `Draft_Skripsi/Referensi/referensi_skripsi.bib`.
- [ ] Menyusun **Draft Artikel Publikasi (Lampiran 33 ITPLN 2025)** maks. 10 halaman berbasis hasil `versi-5`.
- [ ] Menjalankan pengecekan kemiripan **Turnitin (< 30%)** sebelum sidang.
