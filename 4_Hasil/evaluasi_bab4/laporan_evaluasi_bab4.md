# Laporan Evaluasi Kuantitatif Model LLM terhadap 250 Situs Gold Standard

- **Waktu Evaluasi:** 2026-12-22T11:58:20.551608+00:00
- **Jumlah Sampel Gold Standard ($N$):** 250 situs (seluruh 9 kategori terwakili)
- **Metode Verifikasi Gold Standard:** Pelabelan *blind* manual dengan triangulasi 3 bukti independen non-LLM (tangkapan layar PNG sandbox, reputasi multi-engine VirusTotal v3, dan terjemahan literal non-LLM).

## 1. Distribusi Kelas Gold Standard (N = 250)

| No | Kode Kategori | Nama Kategori | Status Legalitas Baku | Jumlah Situs | Proporsi (%) |
| :-: | --- | --- | --- | --: | --: |
| 1 | `judi_online` | Judi Online | `ilegal` | 46 | 18.40% |
| 2 | `pinjol_ilegal` | Pinjol Ilegal | `ilegal` | 11 | 4.40% |
| 3 | `phishing_scam` | Phishing/Scam | `ilegal` | 35 | 14.00% |
| 4 | `bajakan` | Bajakan | `ilegal` | 30 | 12.00% |
| 5 | `malware` | Malware | `ilegal` | 3 | 1.20% |
| 6 | `pornografi` | Pornografi | `ilegal` | 4 | 1.60% |
| 7 | `legal_aman` | Legal/Aman | `legal` | 90 | 36.00% |
| 8 | `parkir_mati` | Parkir/Mati | `tidak_pasti` | 24 | 9.60% |
| 9 | `lainnya` | Lainnya | `tidak_pasti` | 7 | 2.80% |

## 2. Perbandingan Kinerja 4 Konfigurasi Eksperimen LLM

| Konfigurasi | Model & Prompt | Acc 9-Kls | Macro-F1 | Weighted-F1 | Acc Legalitas (3-Kls) | F1 Ilegal (Biner) | Latensi Batch (ms) | Rata Token In/Out |
| --- | --- | --: | --: | --: | --: | --: | --: | --: |
| **A_utama** | `gemini-3.5-flash-lite` / `v2_lengkap` | 64.40% | **45.62%** | 61.74% | 66.80% | 70.54% | 27109 ms | 713 / 188 |
| **B_ablasi** | `gemini-3.5-flash-lite` / `v2_tanpa_metadata` | 63.60% | **44.30%** | 60.19% | 66.80% | 70.27% | 46747 ms | 599 / 185 |
| **C_model31** | `gemini-3.1-flash-lite` / `v2_lengkap` | 66.00% | **52.27%** | 63.89% | 69.60% | 73.04% | 7119 ms | 713 / 181 |
| **D_baseline** | `gemini-3.5-flash-lite` / `v1_baseline` | 63.60% | **45.16%** | 61.29% | 62.40% | 62.86% | 23446 ms | 603 / 182 |

## 3. Metrik Rinci per Kategori — Model Utama (Konfigurasi A)

| Kode Kategori | Support | Prediksi | TP | FP | FN | Precision | Recall | F1-Score |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| `judi_online` | 46 | 50 | 40 | 10 | 6 | 80.00% | 86.96% | **83.33%** |
| `pinjol_ilegal` | 11 | 1 | 1 | 0 | 10 | 100.00% | 9.09% | **16.67%** |
| `phishing_scam` | 35 | 17 | 11 | 6 | 24 | 64.71% | 31.43% | **42.31%** |
| `bajakan` | 30 | 25 | 20 | 5 | 10 | 80.00% | 66.67% | **72.73%** |
| `malware` | 3 | 2 | 0 | 2 | 3 | 0.00% | 0.00% | **0.00%** |
| `pornografi` | 4 | 5 | 4 | 1 | 0 | 80.00% | 100.00% | **88.89%** |
| `legal_aman` | 90 | 120 | 77 | 43 | 13 | 64.17% | 85.56% | **73.33%** |
| `parkir_mati` | 24 | 24 | 8 | 16 | 16 | 33.33% | 33.33% | **33.33%** |
| `lainnya` | 7 | 6 | 0 | 6 | 7 | 0.00% | 0.00% | **0.00%** |
| **Macro Average** | **250** | **250** | — | — | — | **55.80%** | **45.89%** | **45.62%** |
| **Weighted Average** | **250** | **250** | — | — | — | **65.36%** | **64.40%** | **61.74%** |

## 4. Evaluasi Level 2 (Status Legalitas 3 Kelas) & Level 3 (Deteksi Biner Situs Ilegal) — Model Utama

- **Level 2 (3 Status Legalitas Baku):** Accuracy = **66.80%**, Macro-F1 = **58.46%**, Weighted-F1 = **66.76%**
- **Level 3 (Deteksi Biner Ilegal vs Non-Ilegal):** Accuracy = **73.60%**, Precision = **83.16%**, Recall (Sensitivity) = **61.24%**, Specificity = **86.78%**, F1-Ilegal = **70.54%** (TP=79, FP=16, FN=50, TN=105)

## 5. Uji Signifikansi Statistik McNemar (Berpasangan pada N = 250)

| Pembandingan | A Benar & Pembanding Salah | A Salah & Pembanding Benar | Chi-Square (Edwards) | Exact p-value | Signifikan (alpha=0.05) |
| --- | --: | --: | --: | --: | :-: |
| A (v2 Lengkap) vs B (v2 Tanpa Metadata / Uji Ablasi) | 5 | 3 | 0.1250 | 0.72656 | Tidak |
| A (Gemini 3.5 Flash-Lite) vs C (Gemini 3.1 Flash-Lite) | 4 | 8 | 0.7500 | 0.38770 | Tidak |
| A (v2 Aturan BAB III) vs D (v1 Prompt Baseline) | 4 | 2 | 0.1667 | 0.68750 | Tidak |

## 6. Analisis Kesalahan (*Error Analysis*) Model Utama (89 dari 250 situs)

| Akar Penyebab Kesalahan | Jumlah | Proporsi dari Total Error |
| --- | --: | --: |
| Ambiguitas Halaman Parkir, Error HTTP, atau Konten Sangat Minim | 32 | 36.0% |
| Perbedaan Interpretasi Lainnya | 12 | 13.5% |
| Nuansa Konteks Bahasa Asing / Situs Non-Indonesia | 10 | 11.2% |
| Disambiguasi Pelaku Ilegal vs Edukasi/Fintech Resmi (R1/R2) | 10 | 11.2% |
| Wilayah Abu-Abu Kategori Lainnya vs Kategori Spesifik | 9 | 10.1% |
| Situs Terinfeksi/Tersamar (Terdeteksi VirusTotal, Konten Statis Tampak Wajar) | 9 | 10.1% |
| Tumpang Tindih Batas Kategori Ilegal (mis. Bajakan/Malware/Phishing/Judi) | 7 | 7.9% |

> **Catatan Kritis BAB IV:** Sebanyak **9 situs** kesalahan berasal dari situs bisnis/umum yang diretas atau tersamar (*compromised/cloaked sites*, VirusTotal >= 3 mesin berbahaya namun halaman HTML statisnya tampak wajar tanpa indikator teks phishing). Di luar 9 situs terinfeksi yang memang di luar jangkauan analisis teks statis, akurasi efektif model utama pada konten yang dapat diamati mencapai **66.80%** (161/241).

### Daftar Sampel Kesalahan Utama (Maks. 25 Kasus Teratas)

| #Uji | Domain | Gold | Prediksi LLM | VT (Mal/Susp) | Akar Penyebab | Ringkasan LLM |
| --: | --- | --- | --- | :-: | --- | --- |
| #1 | `antivirkeys.okis.ru` | `malware` | `bajakan` | 1/0 | Tumpang Tindih Batas Kategori Ilegal (mi | Situs web ini menyediakan kode aktivasi, lisensi ilegal, dan cara mem-bypass proteksi dari berb |
| #2 | `ellington.fund` | `legal_aman` | `phishing_scam` | 0/0 | Nuansa Konteks Bahasa Asing / Situs Non- | Situs menampilkan halaman masuk anggota eksklusif tanpa informasi latar belakang yang jelas, me |
| #3 | `www.aktpl.com` | `parkir_mati` | `legal_aman` | 11/1 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs web resmi perusahaan manufaktur dan layanan perbaikan trafo listrik AK Transcharger Pvt.  |
| #8 | `panda-antivirus.it.softmany.com` | `bajakan` | `legal_aman` | 0/0 | Perbedaan Interpretasi Lainnya | Situs penyedia informasi dan tautan unduhan untuk perangkat lunak antivirus legal Panda Securit |
| #9 | `adopisoft.org` | `lainnya` | `legal_aman` | 1/1 | Wilayah Abu-Abu Kategori Lainnya vs Kate | Situs resmi pengembang perangkat lunak manajemen hotspot dan sistem WiFi berbayar komersial Ado |
| #11 | `shizuku.id.softmany.com` | `bajakan` | `legal_aman` | 0/0 | Perbedaan Interpretasi Lainnya | Situs resmi penyedia informasi dan unduhan utilitas sistem Shizuku untuk perangkat Android yang |
| #12 | `mediakey.dk` | `legal_aman` | `parkir_mati` | 0/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs menampilkan teks acak mengenai fitur keamanan kartu kredit dengan sertifikat SSL yang tid |
| #13 | `1thiruttumovies.site` | `legal_aman` | `bajakan` | 1/0 | Perbedaan Interpretasi Lainnya | Situs ini merupakan bagian dari jaringan unduhan dan streaming film bajakan ilegal yang melangg |
| #14 | `windows-11.nl.softmany.com` | `bajakan` | `legal_aman` | 0/0 | Perbedaan Interpretasi Lainnya | Situs penyedia informasi dan berkas instalasi sistem operasi Windows 11 yang aman dan terpercay |
| #23 | `727yc-z2w-nsnc-gljka-09122026-aa.pages.dev` | `parkir_mati` | `phishing_scam` | 5/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs menampilkan peringatan keamanan Cloudflare karena terdeteksi melakukan aktivitas phishing |
| #24 | `flin.co.id` | `pinjol_ilegal` | `legal_aman` | 0/0 | Disambiguasi Pelaku Ilegal vs Edukasi/Fi | Situs resmi perusahaan keuangan yang menyajikan artikel edukasi untuk waspada terhadap penipuan |
| #28 | `deepsiek.com.cn` | `legal_aman` | `lainnya` | 7/3 | Wilayah Abu-Abu Kategori Lainnya vs Kate | Situs menampilkan konten campuran berbahasa asing yang memerlukan peninjauan lanjutan untuk mem |
| #30 | `anydesk.com` | `legal_aman` | `parkir_mati` | 0/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Halaman memuat tantangan verifikasi anti-bot standar tanpa indikasi aktivitas ilegal yang pasti |
| #31 | `365018.net` | `parkir_mati` | `judi_online` | 16/1 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs ini menggunakan teknik spam SEO untuk mempromosikan platform perjudian daring dan tautan  |
| #33 | `www-icici-bank-in.translate.goog` | `pinjol_ilegal` | `legal_aman` | 0/0 | Nuansa Konteks Bahasa Asing / Situs Non- | Situs artikel perbankan resmi dari ICICI Bank yang mengulas panduan pengajuan pinjaman secara s |
| #34 | `3919-queen.mp3.pm` | `parkir_mati` | `bajakan` | 0/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs web yang memfasilitasi pengunduhan lagu atau berkas audio berhak cipta secara ilegal tanp |
| #35 | `tabataramen.com` | `parkir_mati` | `judi_online` | 0/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs ini secara terang-terangan bertindak sebagai pintu gerbang alternatif untuk platform perj |
| #36 | `algoritmaarastirma.com.tr` | `phishing_scam` | `legal_aman` | 13/0 | Situs Terinfeksi/Tersamar (Terdeteksi Vi | Situs perusahaan riset pasar dan opini publik independen yang sah di Turki. |
| #37 | `0122n.com` | `parkir_mati` | `judi_online` | 12/2 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs terkompromi yang disusupi skrip dan konten promosi judi daring melalui manipulasi SEO. |
| #38 | `www.adweek.com` | `parkir_mati` | `legal_aman` | 0/0 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs media berita resmi ADWEEK yang menyajikan informasi seputar periklanan, media, dan teknol |
| #41 | `365oko.com` | `judi_online` | `legal_aman` | 14/0 | Nuansa Konteks Bahasa Asing / Situs Non- | Situs web resmi perusahaan konstruksi stan pameran dan desain interior yang beroperasi secara s |
| #42 | `www.lenteradana.co.id` | `pinjol_ilegal` | `legal_aman` | 0/0 | Disambiguasi Pelaku Ilegal vs Edukasi/Fi | Situs blog keuangan resmi yang menyajikan artikel edukatif tentang risiko menggunakan jasa joki |
| #44 | `123b.asia` | `parkir_mati` | `judi_online` | 16/1 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs web perjudian daring asing yang secara aktif menawarkan permainan kasino dan taruhan deng |
| #45 | `weblinks.ru` | `lainnya` | `legal_aman` | 0/0 | Wilayah Abu-Abu Kategori Lainnya vs Kate | Situs portal konten dan artikel informatif umum yang memuat berbagai topik hiburan serta ulasan |
| #46 | `baxterbetcasino.co.uk` | `parkir_mati` | `judi_online` | 0/1 | Ambiguitas Halaman Parkir, Error HTTP, a | Situs kasino daring dan taruhan olahraga internasional yang menyediakan ribuan permainan slot s |
