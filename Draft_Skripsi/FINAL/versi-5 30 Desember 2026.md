# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB

> **Dokumen:** Naskah Lengkap Skripsi S1 Siap Sidang (`FINAL / versi-5 30 Desember 2026`)  
> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  
> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom. (NIDN. 0314127401)  
> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  
> **Cakupan:** Sampul & Lembar Administratif Resmi ITPLN (Lampiran 7–13) + Abstrak (ID/EN) + Daftar Isi/Tabel/Gambar/Notasi/Lampiran + BAB I s.d. BAB V + Daftar Pustaka Terpadu (70 pustaka IEEE) + Daftar Riwayat Hidup (Lampiran 5) + Lampiran A–E

---

## ABSTRAK

Pengayaan Data Warehouse dari data teks situs web yang multibahasa dan tidak berlabel membutuhkan metode kategorisasi otomatis yang tepat sekaligus efisien tanpa pelatihan terawasi khusus. Mengikuti kerangka CRISP-DM, penelitian ini membandingkan ketepatan dan efisiensi enam metode lintas tiga paradigma: Clustering (TF-IDF dan Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi kelas (TF-IDF dan SBERT), serta Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud (Gemini 3.1 Flash-Lite). Sebanyak 107.830 rekaman crawling dibersihkan melalui ETL dan deduplikasi SHA-256 pada Star Schema PostgreSQL 16 hingga membentuk Data Mart berisi 29.883 konten unik. Evaluasi ketepatan menggunakan 300 situs Silver Standard (Berisiko melawan Tidak Berisiko) dari himpunan bagian Data Mart berbasis konsensus Tranco, VirusTotal, dan daftar blokir publik. Gemini 3.1 Flash-Lite mencapai ketepatan tertinggi dengan akurasi 82,67% (F1 80,15%) dan menekan salah tanda pada situs tidak berisiko menjadi 7 situs dibandingkan 49 situs pada TF-IDF Cosine, dengan proyeksi biaya API penuh USD 7,40. TF-IDF Cosine menjadi metode tercepat pada korpus penuh (18,37 detik di CPU, akurasi 68,33%, biaya API nol), sedangkan Qwen3 4B menjadi alternatif LLM lokal (akurasi 74,33%, puncak VRAM 2.347 MiB, biaya API nol) di samping portal web Next.js teruji Black-Box.

**Kata Kunci:** Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model.


## ABSTRACT

Enriching a Data Warehouse from multilingual, unlabeled website texts requires automated categorization methods that balance accuracy and processing efficiency without dedicated supervised training. Following CRISP-DM, this study compares six methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT with MiniBatch K-Means), class-description Cosine Similarity (TF-IDF and SBERT), and Large Language Models running locally (Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A total of 107,830 crawl records were processed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Star Schema into a Data Mart of 29,883 unique pages. Accuracy was evaluated on a 300-site Silver Standard (Risky vs Non-Risky) sampled from the Data Mart using Tranco, VirusTotal, and public blocklists. Gemini 3.1 Flash-Lite achieved the highest accuracy at 82.67% (F1 80.15%), cutting non-risky false positives from 49 in TF-IDF Cosine down to 7, at a projected full-corpus API cost of USD 7.40. TF-IDF Cosine ran fastest on all 29,883 pages (18.37s on CPU, 68.33% accuracy, zero API cost), while Qwen3 4B offers a local LLM alternative (74.33% accuracy, 2,347 MiB peak VRAM, zero API cost) alongside a Black-Box tested Next.js portal.

**Keywords:** Clustering, Cosine Similarity, Data Warehouse, Large Language Model, Text Categorization.


---

# BAB I: PENDAHULUAN

## 1.1 Latar Belakang

Pengumpulan data teks situs web dalam skala besar saat ini masih menyisakan sejumlah permasalahan mendasar sebelum dapat dimanfaatkan di dalam *Data Warehouse*. Data mentah hasil *web crawling* di lapangan bersifat tidak terstruktur, tercampur kode *markup* HTML, banyak memuat halaman *mirror* berteks duplikat lintas domain, tersebar dalam puluhan bahasa, dan seluruhnya belum memiliki label kategori. Sebagaimana dicatat oleh dosen Institut Teknologi PLN (ITPLN) Jatnika et al. [1] serta Djunaidi et al. [2], kualitas data hasil *web mining* yang tidak dibersihkan dan distrukturkan secara ketat akan menurunkan keandalan analitik hilir. Di sisi lain, laju kemunculan domain baru jauh melampaui kapasitas pelabelan manual maupun pembaruan daftar hitam statis [3], [4].

Studi kasus yang diangkat pada penelitian ini adalah kategorisasi indikasi risiko konten situs web yang berdampak langsung pada masyarakat. Menurut Laporan Tahunan Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi) tahun 2025 [5], pemerintah memutus akses terhadap 2.737.962 konten negatif sepanjang 2025, dengan 2.358.557 di antaranya berasal dari situs web yang didominasi perjudian daring (76,71%) dan pornografi (22,68%). Pada sektor keuangan, Siaran Pers Satgas PASTI dan Otoritas Jasa Keuangan (OJK) tertanggal 2 Desember 2026 [6] mencatat penghentian 1.512 entitas keuangan ilegal sepanjang Januari hingga Oktober 2026 (79,3% pinjaman daring ilegal dan 16,5% investasi ilegal), sekaligus mencatat **741.545 laporan penipuan** pada *Indonesia Anti-Scam Centre* (IASC) dengan pemblokiran **748.284 rekening** dan dana terdampak mencapai **Rp970,3 miliar**, sebagian besar dipicu modus tautan *phishing* palsu dan pencurian kode OTP (Gambar 1.1). Selain itu, Siaran Pers Komdigi [7], [8] dan penelitian Kamdan et al. [9] mencatat bahwa tautan judi daring kerap menyusup ke kolom komentar platform publik seperti YouTube, dengan dampak sosial menyasar **571.410 NIK penerima bantuan sosial** (senilai sekitar Rp957 miliar) dan hampir **200.000 anak** yang terpapar.

Kerentanan tersebut diperparah oleh fenomena masyarakat awam yang mengklik tautan situs berbahaya secara tidak sengaja. Penelitian analisis konten oleh Ahmad, Terzis, dan Renaud [10] memperlihatkan bahwa pelaku penipuan secara sistematis memakai taktik rekayasa sosial, rasa urgensi, dan penyamaran merek agar korban mengklik tautan palsu tanpa memeriksa alamat domainnya. Mengacu pada survei komprehensif Chiew, Yong, dan Tan [11] serta Aljabri et al. [12], satu kali klik tanpa sadar menuju situs berbahaya dapat mengakibatkan pencurian kredensial perbankan, pengambilalihan akun digital, pemasangan perangkat lunak berbahaya (*malware* atau *ransomware*), hingga kerugian finansial langsung. Kondisi ini menegaskan urgensi ketersediaan sistem kategorisasi teks situs web otomatis yang mampu menyaring indikasi risiko secara cepat sebelum tautan diakses langsung oleh pengguna.

![Gambar 1.1 Skala Konten Negatif Komdigi 2025 dan Entitas Ilegal OJK 2026](../Gambar/v5/gambar_v5_1_1_statistik_komdigi_ojk.png)

*Gambar 1.1 Skala Konten Negatif Komdigi 2025 dan Entitas Ilegal OJK 2026*

Tantangan utama dari sisi rekayasa data muncul saat puluhan ribu teks halaman web mentah tersebut ingin dikategorikan ke dalam *Data Warehouse*. Pendekatan daftar hitam statis cepat tertinggal menghadapi domain baru seperti diulas Safi dan Singh [3] serta Zieni et al. [4]. Di sisi lain, pembelajaran mesin terawasi seperti dikaji Aljabri et al. [12] membutuhkan ribuan data latih berlabel buatan manusia yang mahal disusun; menurut Artstein dan Poesio [13], pelabelan manual yang hanya dikerjakan satu penilai tanpa uji kesepakatan lintas penilai juga rawan bias subjektif [14].

Untuk mengurangi ketergantungan pada data latih berlabel, penelitian ini memilih tiga paradigma kategorisasi teks tanpa pelatihan terawasi khusus yang mewakili spektrum dari pemrosesan ringan hingga penalaran kontekstual. Pertama adalah *clustering* (*MiniBatch K-Means*) oleh Sculley [15] dan diterapkan dosen ITPLN Asri, Kuswardani, Yosrita, dan Wullur [16] serta Djunaidi et al. [2], yang mengelompokkan data skala besar tanpa label awal. Kedua adalah *Cosine Similarity* berbasis deskripsi kelas. Di lingkungan ITPLN, Aziza, Yosrita et al. [17] dan Siswipraptini et al. [18] menerapkan *Cosine Similarity* berbasis TF-IDF pada klasifikasi teks bahasa Indonesia dan mengidentifikasi batas pencocokan kata harfiah, yang pada penelitian ini diperluas memakai representasi semantik multibahasa *Sentence-BERT* (SBERT) dari Reimers dan Gurevych [19], [20].

Ketiga adalah *Large Language Model* (LLM) berbasis arsitektur Transformer dari Vaswani et al. [21]. Menurut Yin et al. [22], Brown et al. [23], dan survei Zhao et al. [24], LLM mampu melakukan klasifikasi *zero-shot* cukup dari instruksi teks (*prompt*). Keunggulan model Transformer pada teks Indonesia juga ditunjukkan dosen ITPLN oleh Chairat et al. [25] dan Asri et al. [26]. Saat ini LLM dapat diakses via *cloud* seperti Google Gemini [27] maupun dijalankan lokal pada perangkat terbatas seperti Qwen3 [28], dengan keluaran JSON terstruktur sebagaimana dibahas Liu et al. [29] dan Willard dan Louf [30] agar siap masuk ke tabel basis data.

Belum banyak penelitian yang membandingkan ketiga paradigma tersebut secara setara pada korpus situs web multibahasa yang sama, baik dari segi ketepatan kategorisasi maupun efisiensi pemrosesan, disertai pengolahan data web yang ketat seperti ditekankan dosen ITPLN Jatnika et al. [1] dan Djunaidi et al. [2]. Selain itu, penentuan nama kelas harus selaras dengan bukti yang tersedia pada teks HTML statis. Istilah *Legal/Ilegal* merupakan kewenangan regulator hukum, sedangkan *Aman/Tidak Aman* mengesankan jaminan keamanan teknis menyeluruh. Oleh karena itu, penelitian ini menggunakan skema dua kelas operasional, yakni **Berisiko** dan **Tidak Berisiko**, dengan acuan evaluasi *Silver Standard* mengikuti kerangka konsensus terprogram (*weak supervision*) Ratner et al. [31] yang memadukan peringkat Tranco [32], pemindai multi-mesin VirusTotal [33], [34], serta daftar blokir publik.

Berdasarkan uraian tersebut, penelitian ini mengangkat judul *"Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web"* mengikuti siklus CRISP-DM [35], [36]. Implementasi pendukung mencakup pengumpul data paralel (107.830 rekaman *crawling*), *Data Warehouse Star Schema* PostgreSQL 16 terdeduplikasi SHA-256 [37] (membentuk *Data Mart* 29.883 konten unik), evaluasi komparatif enam metode [38], [39], hingga portal web interaktif.

---

## 1.2 Rumusan Masalah

Mengacu pada latar belakang di atas, rumusan masalah penelitian ini difokuskan pada tiga pertanyaan:

1. Bagaimana merancang dan mengimplementasikan pengumpulan data situs web, *preprocessing*, deduplikasi konten SHA-256, serta *Data Warehouse Star Schema* PostgreSQL 16 guna membentuk *Data Mart* konten unik siap olah?
2. Bagaimana perbandingan ketepatan metode *Clustering*, *Cosine Similarity*, dan *Large Language Model* (`M1`–`M6`) dalam mengategorikan teks situs web ke kelas **Berisiko** dan **Tidak Berisiko** tanpa pelatihan terawasi khusus?
3. Bagaimana perbandingan efisiensi pemrosesan masing-masing metode (`M1`–`M6`) ditinjau dari waktu eksekusi, penggunaan sumber daya komputasi (RAM dan VRAM GPU), dan estimasi biaya API, serta bagaimana penerapannya pada portal web interaktif?

---

## 1.3 Tujuan

Selaras dengan rumusan masalah, tujuan penelitian ini adalah:

1. Merancang dan membangun *pipeline* pengumpulan data paralel, tahapan *preprocessing* beserta deduplikasi SHA-256, dan *Data Warehouse Star Schema* PostgreSQL 16 hingga menghasilkan *Data Mart* konten unik.
2. Mengevaluasi dan membandingkan ketepatan enam metode kategorisasi teks situs web (`M1`–`M6`) pada skema dua kelas risiko tanpa pelatihan terawasi khusus menggunakan acuan *Silver Standard*.
3. Menganalisis efisiensi pemrosesan keenam metode dari sisi waktu eksekusi, konsumsi sumber daya komputasi, dan estimasi biaya API untuk menyusun rekomendasi pemilihan metode pengayaan *Data Warehouse*, serta mengimplementasikannya pada portal web teruji *black-box*.

---

## 1.4 Manfaat

Penelitian ini diharapkan memberikan manfaat sebagai berikut:

1. **Manfaat Akademis.** Memberikan bukti empiris perbandingan ketepatan dan efisiensi lintas tiga paradigma kategorisasi teks tanpa pelatihan terawasi khusus (*Clustering*, *Cosine Similarity*, serta *LLM Lokal dan Cloud*) di lingkungan Institut Teknologi PLN.
2. **Manfaat Praktis bagi *Data Engineering*.** Menyediakan panduan pemilihan metode kategorisasi teks web berdasarkan keseimbangan ketepatan, kecepatan pemrosesan, kapasitas perangkat keras lokal, dan biaya API.
3. **Manfaat Praktis bagi Pengguna (Luaran Akhir Portal Web).** Menghadirkan portal web interaktif berbasis Next.js yang mengintegrasikan langsung seluruh enam metode kategorisasi (`M1`–`M6`) untuk memeriksa tautan secara aman dari sisi peladen sebelum pengguna mengklik situs asing di peramban pribadi, sehingga mengurangi risiko paparan *phishing*, penipuan, maupun situs berbahaya.

---

## 1.5 Ruang Lingkup Masalah

Ruang lingkup penelitian ditetapkan sebagai berikut:

1. **Enam Metode Tanpa Pelatihan Terawasi Khusus.** Perbandingan mencakup enam konfigurasi: `M1` (*TF-IDF + MiniBatch K-Means*), `M2` (*Multilingual SBERT + MiniBatch K-Means*), `M3` (*TF-IDF + Cosine Similarity*), `M4` (*Multilingual SBERT + Cosine Similarity*), `M5` (*LLM Lokal Ollama Qwen3 4B*), dan `M6` (*LLM Cloud Gemini 3.1 Flash-Lite*). Metode `M1` dan `M2` melakukan *fitting* tanpa label pada korpus serta memakai 100 data *development* terpisah untuk penamaan kelompok.
2. **Skema Dua Kelas Risiko.** Pengelompokan membagi situs menjadi **Berisiko** (terindikasi perjudian daring, *phishing*/penipuan, pinjaman ilegal, bajakan, *malware*, atau pornografi) dan **Tidak Berisiko** (tidak ditemukan indikasi risiko pada teks dan domain yang teramati).
3. **Korpus Data dan Cakupan Eksekusi.** Pengumpulan pasif HTML (tanpa eksekusi JavaScript) menghimpun 107.830 rekaman mentah yang setelah dibersihkan dan dideduplikasi SHA-256 membentuk *Data Mart* berisi 29.883 konten unik. Metode `M1`–`M4` dijalankan penuh pada seluruh **29.883 konten unik**, sedangkan `M5` dan `M6` dievaluasi pada **300 situs *Silver Standard*** (disertai proyeksi linear ke 29.883 situs akibat waktu eksekusi GPU 4 GB dan kuota harian API).
4. **Acuan Evaluasi *Silver Standard*.** Himpunan uji 300 situs (`150 Berisiko` dan `150 Tidak Berisiko`) serta 100 data *development* terpisah (`dev_100`) seluruhnya merupakan himpunan bagian (*subset*) dari 29.883 *Data Mart* penelitian, disusun menggunakan konsensus pihak ketiga (Tranco, VirusTotal API v3, dan tujuh daftar blokir publik) untuk mengurangi bias pelabelan manual tunggal.
5. **Lingkungan Pengujian.** Pengujian lokal (`M1`–`M5`), PostgreSQL 16, dan portal web Next.js dijalankan pada perangkat Intel Core i5-12500H, RAM 16 GB, dan GPU NVIDIA GeForce RTX 3050 (4 GB VRAM), sedangkan `M6` diakses melalui layanan Gemini API.

---

## 1.6 Kebaharuan

Kontribusi utama penelitian ini berfokus pada dua hal:

1. **Evaluasi Komparatif Tiga Paradigma Tanpa Pelatihan Terawasi Khusus.** Membandingkan secara setara *Clustering*, *Cosine Similarity* (memperluas studi dosen ITPLN Siswipraptini et al. [18] dengan *Multilingual SBERT*), serta LLM lokal ringan (`Qwen3 4B` pada VRAM 4 GB) dan LLM *cloud* (`Gemini 3.1 Flash-Lite`) pada korpus teks situs web multibahasa yang sama, dilengkapi bedah studi kasus perbedaan jawaban antar-metode.
2. **Analisis Hubungan Ketepatan dan Efisiensi pada *Data Warehouse* Terdeduplikasi.** Memetakan secara kuantitatif *trade-off* antara ketepatan kategorisasi (khususnya pengurangan kesalahan penandaan pada situs tidak berisiko) melawan waktu pemrosesan aktual hingga 29.883 dokumen, konsumsi RAM/VRAM, dan estimasi biaya API dalam siklus CRISP-DM hingga portal web teruji.

---

# BAB II: TINJAUAN PUSTAKA

## 2.1 Penelitian Relevan

Kategorisasi teks situs web secara otomatis telah dikaji melalui pendekatan terawasi, pencocokan kemiripan vektor, pengelompokan tanpa label (*clustering*), serta *Large Language Model* (LLM).

Pada pendekatan terawasi, Aljofey et al. [40] memadukan ciri URL dan HTML untuk deteksi *phishing* dan menunjukkan keunggulan kombinasi fitur tersebut. Chen et al. [41] serta Wang et al. [42] menerapkan pemodelan serupa pada situs perjudian dan pornografi, sedangkan Kamdan et al. [9] memakai IndoBERT untuk mendeteksi promosi judi di komentar YouTube Indonesia. Keterbatasan utamanya ialah ketergantungan pada data latih berlabel dan kebutuhan pelatihan ulang ketika pola teks berubah.

Pada pendekatan tanpa pelatihan terawasi khusus berbasis LLM, Bozzolan et al. [14] menunjukkan kemampuan LLM dalam mengategorikan korpus situs web tanpa label awal. Rashid et al. [43] memperlihatkan bahwa LLM mampu mengklasifikasikan URL berbahaya sekaligus menuliskan penjelasan alasan. Trad dan Chehab [44] mencatat bahwa rekayasa *prompt* kompetitif tanpa biaya *fine-tuning*, sementara Wang dan Hooi [45] serta Li et al. [46] memanfaatkan gabungan URL dan teks halaman. Goldenits et al. [47] kemudian mengkaji kompromi antara akurasi, biaya, dan privasi pada model bahasa berukuran kecil.

Di lingkungan Institut Teknologi PLN (ITPLN), sembilan studi dosen menjadi pijakan langsung penelitian ini. Chairat et al. [25] dan Asri et al. [26], [48] menunjukkan keunggulan arsitektur Transformer pada teks Indonesia. Pada pendekatan *Cosine Similarity*, Aziza, Yosrita et al. [17] menerapkan *Cosine Similarity* berbasis TF-IDF untuk mencocokkan pertanyaan chatbot akademik berbahasa Indonesia (skor kemiripan rata-rata 82,4%), sedangkan Siswipraptini et al. [18] mengujinya pada 970 teks *web scraping* dan mencatat keterbatasan kemiripan kata harfiah. Pada pendekatan *clustering* tanpa label, Asri, Kuswardani, Yosrita, dan Wullur [16] menerapkan klasterisasi untuk mendeteksi anomali penyusutan penggunaan energi pada data operasional skala besar, sementara Djunaidi et al. [2] menerapkan *clustering* pada analitik teks web. Pada aspek rekayasa data dan kerangka kerja, Jatnika et al. [1] menekankan mutu pembersihan data *web mining* dan Afandi et al. [49] menerapkan CRISP-DM pada penilaian risiko.

Ringkasan studi relevan disajikan pada Tabel 2.1, diikuti matriks kesenjangan berbentuk segitiga pengerucutan pada Tabel 2.2.

**Tabel 2.1 Ringkasan Penelitian Terdahulu**

| No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini |
| :-: | --- | --- | --- | --- |
| 1 | Bozzolan et al. (2025) [14] | Kategorisasi situs web memakai *zero-shot* LLM. | LLM efektif memberi label awal pada korpus web. | Belum mengadu LLM lokal vs *cloud*, *Clustering*, dan *Cosine*. |
| 2 | Rashid et al. (2024) [43] | Klasifikasi URL berbahaya + penjelasan LLM. | LLM hasilkan kategori sekaligus ringkasan alasan. | Hanya membaca URL tanpa isi HTML dan *Data Warehouse*. |
| 3 | Trad & Chehab (2024) [44] | *Prompt engineering* vs *fine-tuning* LLM. | Rekayasa *prompt* kompetitif tanpa *fine-tuning*. | Belum diadu dengan *SBERT Cosine* maupun *K-Means*. |
| 4 | Wang & Hooi (2024) [45]; Li et al. (2025) [46] | Deteksi *phishing* LLM dari URL dan konten. | Gabungan URL dan konten naikkan ketepatan deteksi. | Biaya API tinggi dan belum menguji model lokal ringan. |
| 5 | Goldenits et al. (2025) [47] | Efisiensi biaya, latensi, dan privasi LLM kecil. | Model kecil beri kompromi biaya dan kinerja baik. | Belum terhubung ke *Data Warehouse* SHA-256 dan skala besar. |
| 6 | Aljofey et al. (2022) [40] | Deteksi *phishing* URL + HTML (terawasi). | Gabungan URL dan HTML konsisten lebih akurat. | Membutuhkan data latih berlabel dan rekayasa fitur manual. |
| 7 | Chen et al. (2020) [41]; Wang et al. (2022) [42] | Deteksi judi dan pornografi berbasis konten. | Efektif mengenali situs judi meski berkamuflase. | Perlu model latih khusus tiap jenis ancaman. |
| 8 | Kamdan et al. (2025) [9] | Deteksi promosi judi di komentar YouTube. | Validasi penyebaran tautan judi di YouTube RI. | Berhenti di komentar, belum mengambil halaman situs tujuan. |
| 9 | Aziza, Yosrita et al. (2023) [17]; Siswipraptini et al. (2023) [18] | Klasifikasi teks Indonesia memakai *Cosine Similarity* TF-IDF. | Efektif untuk pencocokan teks cepat, tetapi terbatas pada kesamaan leksikal. | Belum bandingkan *TF-IDF Cosine* dengan *SBERT* dan LLM pada korpus web. |
| 10 | Chairat et al. (2025) [25]; Asri et al. (2022, 2025) [26], [48] | Klasifikasi teks Indonesia memakai Transformer. | Transformer unggul memahami konteks bahasa. | Fokus ulasan/komentar, bukan pengayaan *Data Warehouse* web. |
| 11 | Asri, Yosrita et al. (2021) [16]; Jatnika et al. (2024) [1]; Djunaidi et al. (2025) [2] | *Clustering* deteksi anomali, mutu *web mining*, & *clustering* web. | Validasi *clustering* tanpa label serta urgensi pembersihan data web. | Belum padukan SHA-256, *SBERT*, dan perbandingan LLM lokal/*cloud*. |
| 12 | Afandi et al. (2024) [49] | Penerapan CRISP-DM untuk penilaian risiko. | CRISP-DM membuat alur pemodelan terstruktur. | Fokus data tabular kredit, bukan teks situs multibahasa. |

**Tabel 2.2 Matriks Kesenjangan Penelitian (*Research Gap Matrix*)**

| Penulis (Tahun) | Tanpa Latih Khusus | LLM *Cloud* | Konten Web (HTML) | LLM Lokal | Biaya & Komputasi | Adu 3 Paradigma | *DW* SHA-256 & Web |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Siswipraptini et al. (2023) [18] | ✓ | – | – | – | – | – | – |
| Djunaidi et al. (2025) [2] | ✓ | – | – | – | – | – | – |
| Rashid et al. (2024) [43] | ✓ | ✓ | – | – | – | – | – |
| Trad & Chehab (2024) [44] | ✓ | ✓ | – | – | – | – | – |
| Wang & Hooi (2024) [45] | ✓ | ✓ | ✓ | – | – | – | – |
| Bozzolan et al. (2025) [14] | ✓ | ✓ | ✓ | – | – | – | – |
| Goldenits et al. (2025) [47] | ✓ | ✓ | ✓ | ✓ | ✓ | – | – |
| **Penelitian Ini (2026)** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

Berdasarkan Tabel 2.1 dan Tabel 2.2, penelitian ini membandingkan secara setara enam metode tanpa pelatihan terawasi khusus lintas tiga paradigma dengan menyoroti dua aspek inti: ketepatan kategorisasi dan efisiensi pemrosesan untuk pengayaan *Data Warehouse*.

---

## 2.2 Landasan Teori

### 2.2.1 *Data Warehouse* dan Deduplikasi SHA-256

Pengolahan teks situs web dalam skala puluhan ribu halaman membutuhkan alur *Extract, Transform, Load* (ETL) seperti diulas Khan et al. [50]: menarik data mentah, membersihkan *markup* HTML serta rekaman tidak lengkap, lalu memuatnya ke gudang data. Menurut Nambiar dan Mundra [51], *Data Warehouse* berbasis skema bintang (*Star Schema*) memisahkan tabel fakta transaksi dan tabel dimensi deskriptif untuk mempercepat analisis serta membentuk *Data Mart* siap olah.

Guna menghindari pemrosesan berulang pada situs *mirror* yang menampilkan isi halaman identik di banyak domain, digunakan fungsi *hash* kriptografis *Secure Hash Algorithm 256-bit* (SHA-256). Mengacu standar NIST FIPS PUB 180-4 [37], SHA-256 memetakan teks sembarang menjadi sidik jari 64 karakter heksadesimal melalui blok 512-bit dan 64 putaran kompresi. Atribut yang di-*hash* pada penelitian ini bukanlah nama domain ataupun URL, melainkan **gabungan teks isi halaman yang telah dinormalisasi (`judul || deskripsi_meta || teks_bersih`)** setelah diubah ke huruf kecil dan dirapikan spasinya. Sifat *avalanche effect* SHA-256 yang sangat sensitif terhadap perubahan satu karakter pun justru memastikan hanya halaman *exact content mirror* (domain berbeda namun memiliki judul, deskripsi meta, dan isi teks bersih persis identik, seperti jaringan domain parkir, templat *anti-bot*, atau situs *mirror* lotere) yang ditandai sebagai duplikat. Sebaliknya, apabila dua domain berbeda sedikit saja mengubah deskripsi meta atau paragraf utamanya, nilai *hash* otomatis berbeda sehingga keduanya tetap diproses terpisah tanpa risiko salah hapus konten unik. Adapun batasan indikasi konten berisiko pada studi kasus web Indonesia merujuk pada UU ITE [52], UU P2SK [53], UU Hak Cipta [54], UU Pornografi [55], serta prinsip intelijen ancaman Sun et al. [56].

### 2.2.2 Representasi Teks TF-IDF dan SBERT

Dokumen teks perlu diubah menjadi vektor numerik sebelum diolah algoritma pengelompokan atau kemiripan. *Term Frequency-Inverse Document Frequency* (TF-IDF) memberi bobot tinggi pada istilah yang khas di suatu dokumen tetapi jarang di dokumen lain. Pendekatan ini sangat cepat di CPU, namun terbatas pada pencocokan ejaan kata sehingga tidak menangkap sinonim atau perbedaan bahasa.

Untuk mengatasi batas leksikal tersebut, Reimers dan Gurevych [19] merancang *Sentence-BERT* (SBERT) berbasis jaringan siamese Transformer. Varian multibahasanya hasil distilasi pengetahuan [20], `paraphrase-multilingual-MiniLM-L12-v2`, memetakan lebih dari 50 bahasa ke ruang vektor 384 dimensi dengan panjang masukan bawaan 128 token, sehingga teks bermakna serupa lintas bahasa memiliki arah vektor berdekatan.

### 2.2.3 *Clustering*, *Cosine Similarity*, dan *Zero-Shot LLM*

Pemilihan ketiga paradigma tanpa pelatihan terawasi khusus pada penelitian ini didasarkan pada rujukan literatur untuk mewakili tiga tingkat kedalaman pemrosesan teks yang berbeda:

1. ***Clustering* (*MiniBatch K-Means*):** Dirumuskan Sculley [15] untuk data web berskala besar dan diterapkan pada riset ITPLN oleh Asri, Kuswardani, Yosrita, dan Wullur [16] serta Djunaidi et al. [2], algoritma ini membagi dokumen ke dalam $k$ kelompok menurut jarak terdekat ke *centroid* tanpa memerlukan deskripsi kelas saat *fitting*. Namun, nomor kelompok yang terbentuk tetap memerlukan tahap penamaan terpisah agar sesuai kategori bisnis.
2. ***Cosine Similarity* Berbasis Deskripsi:** Berlandaskan studi teks Indonesia oleh Aziza, Yosrita et al. [17] serta Siswipraptini et al. [18] dan diperluas memakai vektor makna *Multilingual SBERT* [19], [20], algoritma ini mengukur kemiripan sudut antara vektor dokumen dengan vektor teks definisi masing-masing kelas referensi, lalu memilih kelas berskor tertinggi secara langsung dan deterministik.
3. ***Zero-Shot Large Language Model* (LLM):** Berakar pada arsitektur Transformer dari Vaswani et al. [21] dan diulas Zhao et al. [24], mekanisme *self-attention* memungkinkan model membaca hubungan konteks antar-kata secara menyeluruh. Sebagaimana ditunjukkan Yin et al. [22], Brown et al. [23], Liu et al. [57], Bozzolan et al. [14], dan Rashid et al. [43], LLM dapat langsung mengategorikan teks dari aturan di dalam *prompt*, baik lewat layanan *cloud* seperti Google Gemini [58], [27] maupun model lokal ringan seperti Qwen3 [28] selaras kajian biaya Goldenits et al. [47]. Guna menjaga keteraturan basis data, diterapkan *Structured Output* berformat JSON mengacu pada Liu et al. [29], Shen et al. [59], Tam et al. [60], dan Willard dan Louf [30], serta prinsip pembatasan bukti keamanan siber oleh Xu et al. [61] dan Zhang et al. [62].

Ilustrasi visual ketiga paradigma disajikan pada Gambar 2.1 dan ringkasan perbedaannya pada Tabel 2.3.

![Gambar 2.1 Ilustrasi Konseptual Tiga Paradigma Tanpa Pelatihan Terawasi Khusus](../Gambar/v5/gambar_v5_2_1_ilustrasi_3paradigma.png)

*Gambar 2.1 Ilustrasi Konseptual Tiga Paradigma Tanpa Pelatihan Terawasi Khusus*

**Tabel 2.3 Perbandingan Konseptual Tiga Paradigma Kategorisasi Teks**

| Aspek Perbandingan | *Clustering* (`M1`–`M2`) | *Cosine Similarity* (`M3`–`M4`) | *Zero-Shot LLM* (`M5`–`M6`) |
| --- | :-: | :-: | :-: |
| Butuh definisi kelas saat proses | Tidak (pakai *fitting* korpus) | Ya (teks deskripsi kelas) | Ya (instruksi *prompt*) |
| Butuh penamaan kelompok lanjutan | Ya (`dev_100` / manual) | Tidak | Tidak |
| Sifat keluaran | Peka terhadap *seed* awal | Deterministik | Hampir deterministik ($T = 0{,}1$) |
| Pemahaman konteks kalimat | Rendah (jarak vektor global) | Sedang (kemiripan sudut) | Tinggi (*self-attention*) |
| Penjelasan alasan tekstual | Tidak ada | Tidak ada | Ada (format JSON terstruktur) |

### 2.2.4 CRISP-DM, Acuan *Silver Standard*, dan Metrik Evaluasi

Alur kerja penelitian mengikuti enam fase *Cross-Industry Standard Process for Data Mining* (CRISP-DM) menurut Chapman et al. [63], Schröer et al. [35], Martínez-Plumed et al. [64], dan Brzozowska et al. [36], mulai dari *Business Understanding* hingga *Deployment*.

Dalam metodologi pemrosesan bahasa alami, Artstein dan Poesio [13] menegaskan bahwa pelabelan manual yang hanya dilakukan oleh satu anotator tunggal tanpa pengujian kesepakatan antar-penilai (*inter-coder agreement*) tidak dapat menjamin objektivitas dan rawan bias subjektif. Plank [65] turut menunjukkan bahwa variasi interpretasi manusia (*human label variation*) sangat tinggi terutama pada teks web yang ambigu. Ketika tim multi-anotator ahli tidak tersedia pada skala besar, Ratner et al. [31] melalui kerangka *weak supervision* (*Snorkel*) membuktikan secara ilmiah bahwa penyusunan acuan terprogram (*Silver Standard*) berbasis konsensus beberapa sumber independen merupakan solusi metodologis yang sah dan reproduksibel, sepanjang keterbatasan sumber proksi tersebut dilaporkan secara transparan.

Mengacu pada prinsip konsensus tersebut, acuan evaluasi **300 situs *Silver Standard*** dan **100 data *development* terpisah (`dev_100`)** seluruhnya diambil dari *Data Mart* penelitian memakai mekanisme **konsensus dua lapis**:
1. **Peringkat Tranco dan Daftar Blokir Spesialis Publik:** Menurut Le Pochat et al. [32], Tranco dirancang khusus untuk pengukuran web agar tahan manipulasi dengan merata-ratakan peringkat lintas sumber selama 30 hari. Karena situs populer Tranco tetap dapat memuat konten dewasa atau taruhan (sebagaimana juga ditemukan Bozzolan et al. [14]), penelitian ini memadukan tujuh daftar blokir komunitas spesialis (*HaGeZi Gambling*, *BlocklistProject Piracy*, *HaGeZi NSFW*, *OISD NSFW*, serta *BlocklistProject Gambling, Fraud, dan Abuse*) sebagai sumber primer kategori perjudian, pembajakan, dan penyaringan pornografi.
2. **Verifikasi Silang Multi-Mesin dan Kategori VirusTotal:** Berdasarkan kajian Peng et al. [33], Zhu et al. [34], dan Choo et al. [66], VirusTotal menghimpun lebih dari 70 mesin pemindai sehingga ambang konsensus multi-mesin ($\ge 2$ mesin `malicious`) jauh lebih stabil dibanding satu vendor. Karena mesin antivirus berfokus pada *malware* dan *phishing* dan tidak selalu menandai situs judi, bajakan, atau pornografi sebagai `malicious`, VirusTotal tidak digunakan sendirian melainkan sebagai lapis verifikasi kedua yang memeriksa baik deteksi `malicious`/`suspicious` maupun **atribut tag kategori web** dari vendor pengklasifikasi di dalam API VirusTotal v3 (seperti kategori *gambling*, *piracy*, dan *adult*). Adapun `dev_100` disusun memakai protokol konsensus dua lapis yang persis sama dengan 300 situs uji namun 100% terpisah (*disjoint*), khusus untuk memberi nama kelompok keluaran *Clustering* (`M1` dan `M2`) tanpa mengintip data uji. Oleh karena itu, *Silver Standard* diposisikan secara jujur sebagai acuan pembanding eksternal yang konsisten, bukan kebenaran mutlak.

Evaluasi utama mencakup metrik ketepatan eksternal menurut Grandini et al. [38] dan Rainio et al. [39] (*Confusion Matrix*, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score*, *Macro-F1*, *ARI*, *NMI*, *Bootstrap* 95% CI, dan uji *McNemar* terkoreksi *Holm-Bonferroni*) serta metrik efisiensi (waktu eksekusi, RAM/VRAM, dan biaya API), didukung metrik struktur internal oleh Rousseeuw [67], Davies dan Bouldin [68], serta Hubert dan Arabie [69].

---

## 2.3 Kerangka Pemikiran

Kerangka pemikiran penelitian menghubungkan permasalahan data teks situs web tak berlabel, implementasi *Data Warehouse Star Schema* terdeduplikasi SHA-256, perbandingan enam metode tanpa pelatihan terawasi khusus, hingga evaluasi ketepatan dan efisiensi untuk rekomendasi pengayaan *Data Warehouse*, sebagaimana diperlihatkan pada Gambar 2.2.

![Gambar 2.2 Kerangka Pemikiran Penelitian](../Gambar/v5/gambar_v5_2_2_kerangka_pemikiran.png)

*Gambar 2.2 Kerangka Pemikiran Penelitian*

---

# BAB III: METODOLOGI PENELITIAN

## 3.1 Metodologi Penelitian CRISP-DM

Penelitian ini mengikuti kerangka kerja *Cross-Industry Standard Process for Data Mining* (CRISP-DM) sebagai panduan sistematis dari perumusan masalah hingga implementasi. Menurut Schröer et al. [35], CRISP-DM membagi alur penambangan data menjadi enam fase, yakni *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Kajian Brzozowska et al. [36] menekankan bahwa sebagian besar usaha rekayasa data terletak pada pemahaman dan persiapan data sebelum pemodelan, sedangkan Chapman et al. [63] dan Martínez-Plumed et al. [64] menjelaskan sifat siklisnya untuk perbaikan iteratif. Di lingkungan ITPLN, Afandi et al. [49] juga menerapkan CRISP-DM pada penilaian risiko secara terstruktur.

Enam metode tanpa pelatihan terawasi khusus yang dibandingkan meliputi *Clustering* (`M1`, `M2`), *Cosine Similarity* (`M3`, `M4`), serta *Large Language Model* (`M5`, `M6`), mengacu pada kajian *clustering* Asri, Yosrita et al. [16] dan Djunaidi et al. [2], *Cosine Similarity* Aziza, Yosrita et al. [17] dan Siswipraptini et al. [18], serta *zero-shot* LLM Bozzolan et al. [14]. Peta enam fase CRISP-DM ditunjukkan pada Gambar 3.1 dan *flowchart* alur kerja sistem pada Gambar 3.2.

![Gambar 3.1 Alur Metodologi CRISP-DM Enam Fase](../Gambar/v5/gambar_v5_3_1_crisp_dm.png)

*Gambar 3.1 Alur Metodologi CRISP-DM Enam Fase*

![Gambar 3.2 Flowchart Alur Kerja Sistem](../Gambar/v5/gambar_v5_3_2_flowchart_formal.png)

*Gambar 3.2 Flowchart Alur Kerja Sistem*

---

## 3.2 Skema Dua Kelas Risiko

Penamaan kategori disesuaikan secara jujur dengan keterbatasan bukti pada teks halaman HTML statis. Istilah *Legal/Ilegal* berada pada ranah otoritas hukum, sementara *Aman/Tidak Aman* mengesankan jaminan keamanan infrastruktur menyeluruh. Oleh karena itu, penelitian ini menggunakan skema dua kelas operasional, yaitu **Berisiko** dan **Tidak Berisiko**.

Kriteria indikator risiko merujuk pada UU Nomor 1 Tahun 2024 tentang ITE [52], UU Nomor 4 Tahun 2023 tentang P2SK [53], UU Nomor 28 Tahun 2014 tentang Hak Cipta [54], UU Nomor 44 Tahun 2008 tentang Pornografi [55], Laporan Tahunan Komdigi 2025 [5], Siaran Pers Satgas PASTI OJK [70], [6], serta studi deteksi ancaman web Aljabri et al. [12], Aljofey et al. [40], Zieni et al. [4], Chen et al. [41], dan Wang et al. [42]. Selain itu, perlu dibedakan dua jenis informasi: **indikasi risiko dari isi teks halaman** (yang dibaca oleh `M1`–`M6`) dan **reputasi domain dari sumber eksternal** (yang digunakan untuk menyusun acuan *Silver Standard*). Ringkasan definisi operasional ditampilkan pada Tabel 3.1.

**Tabel 3.1 Definisi Operasional Dua Kelas Risiko**

| Kelas Risiko | Definisi Operasional | Indikator Utama | Batasan Khusus |
| :-: | --- | --- | --- |
| **Berisiko** | Situs yang teks, judul, meta, atau domainnya menampilkan indikasi aktivitas berbahaya atau terlarang. | Perjudian daring (*slot*, kasino, togel), *phishing*/penipuan, pinjol tanpa izin OJK, bajakan (*crack*, *mod APK*, *streaming* ilegal), *malware*, dan pornografi [4]–[6], [12], [40]–[42], [52]–[55], [70]. | Khusus penyedia atau pelaku konten berisiko, bukan artikel berita atau edukasi. |
| **Tidak Berisiko** | Situs yang berdasarkan teks dan domain teramati tidak menampilkan indikasi risiko tersebut. | Portal pemerintah, kampus, media berita, bisnis sah, dokumentasi teknologi, perdagangan elektronik resmi, serta artikel edukasi keamanan siber. | Bukan jaminan keamanan teknis server; berarti tidak ada indikasi risiko di teks. |

---

## 3.3 Akuisisi Data, *Data Warehouse*, dan SHA-256

### 3.3.1 Pengumpulan Data Paralel

Merujuk Siaran Pers Komdigi [7], [8], peladen situs berisiko banyak berada di luar negeri dan disebarkan lewat komentar YouTube. Guna menjaga keamanan perangkat lokal dan menghindari pemotongan halaman blokir domestik, pengumpul data paralel berbahasa Go (`1_Data_Collecting`) dijalankan pada VPS Microsoft Azure Singapura memakai 35–40 *goroutine* dengan metode *Breadth-First* dan *Depth-Limited Web Crawling* (kedalaman dua), mengacu pada Sun et al. [56], Safi dan Singh [3], serta Jatnika et al. [1].

Bibit URL diperoleh dari tiga jalur: (1) **YouTube Data API v3** (deskripsi, komentar, bio kanal) sejalan dengan Kamdan et al. [9] dan Chairat et al. [25]; (2) **Serper Search API** untuk kueri topik rawan dan situs resmi Indonesia; serta (3) **Umpan Publik Terkurasi**, menggabungkan peringkat Tranco Top 1 Million [32] dan situs resmi Indonesia dengan daftar ancaman terbuka (OpenPhish, Phishing.Database, HaGeZi TIF, HaGeZi Gambling, dan BlocklistProject Piracy). Pemindai pasif mengambil status HTTP, IP, SSL, judul, deskripsi meta, dan teks HTML bersih tanpa menjalankan JavaScript, menghimpun **107.830 rekaman mentah** (**101.109 situs unik**).

### 3.3.2 *Star Schema Data Warehouse* PostgreSQL 16

Arsip mentah diolah melalui alur *Extract, Transform, Load* (ETL) Python ke *Data Warehouse* PostgreSQL 16 mengacu pada Khan et al. [50] dan Nambiar dan Mundra [51]. Skema bintang (*Star Schema*) menempatkan dua tabel fakta di tengah (`fakta_crawl_situs` dan `fakta_hasil_analisis_llm`) yang berelasi satu-ke-banyak (`1 : N`) lewat *Primary Key* (PK) dan *Foreign Key* (FK) dengan lima tabel dimensi (`dim_situs`, `dim_konten`, `dim_sumber`, `dim_waktu`, dan `dim_kategori`). Dari skema tersebut dibangun *Data Mart* bersih (`mart_situs_siap_model`) serta tabel evaluasi acuan dan hasil komparasi. Rancangan *Star Schema* ditunjukkan pada Gambar 3.3 dan daftar tabelnya pada Tabel 3.2.

![Gambar 3.3 Skema Bintang (Star Schema) Data Warehouse PostgreSQL 16](../Gambar/v5/gambar_v5_3_3_star_schema_dw.png)

*Gambar 3.3 Skema Bintang (Star Schema) Data Warehouse PostgreSQL 16*

**Tabel 3.2 Struktur Tabel *Data Warehouse* PostgreSQL 16**

| No | Nama Tabel | Lapisan | Isi Utama dan Kunci Relasi |
| :-: | --- | :-: | --- |
| 1 | `stg_hasil_crawl` | *Staging* | Menampung 107.830 rekaman mentah arsip VPS beserta status ETL. |
| 2 | `dim_situs` | Dimensi | PK `id_situs`, UK `url_kanonikal`, `domain`, `tld`, `ip_address`, `ssl_valid`, `ssl_issuer`. |
| 3 | `dim_konten` | Dimensi | PK `id_konten`, UK `hash_konten` (SHA-256 64 hex), `judul`, `deskripsi_meta`, `teks_bersih`, `bahasa`, `jumlah_kata`. |
| 4 | `dim_sumber` & `dim_waktu` | Dimensi | PK `id_sumber` (asal jalur bibit) dan PK `id_waktu` (tanggal, bulan, kuartal, tahun). |
| 5 | `dim_kategori` | Dimensi | PK `id_kategori`, UK `kode_kategori`, dan `nama_kategori` acuan. |
| 6 | `fakta_crawl_situs` | Fakta | PK `id_fakta_crawl`, FK 4 dimensi, `status_http`, `waktu_respon_ms`, `status_crawl`. |
| 7 | `fakta_hasil_analisis_llm` | Fakta | PK `id_analisis`, FK 4 dimensi, `nama_model`, `output_json` (`JSONB` berindeks GIN). |
| 8 | `mart_situs_siap_model` | *Data Mart* | 31.965 situs bersih (`>= 20` kata) dengan penanda `adalah_konten_unik` (29.883 unik). |
| 9 | Tabel Evaluasi & Komparasi | Evaluasi | Menyimpan 300 situs *Silver Standard*, 100 `dev_100`, serta prediksi dan alasan `M1`–`M6`. |

### 3.3.3 Tahapan Deduplikasi dan Formulasi SHA-256

Alur akuisisi, ETL, dan deduplikasi disajikan pada Gambar 3.4. Pada korpus web, banyak situs *mirror* memakai nama domain berbeda tetapi menyajikan isi halaman identik. Oleh sebab itu, deduplikasi tidak hanya memeriksa alamat domain, melainkan menghitung sidik jari **isi konten teks ternormalisasi** (gabungan judul, deskripsi meta, dan teks bersih) menggunakan fungsi **SHA-256** sesuai NIST FIPS PUB 180-4 [37]:

$$h_i = \text{SHA-256}\!\left(\text{norm}(j_i) \parallel \text{norm}(d_i) \parallel \text{norm}(t_i)\right) \in \{0,1\}^{256} \tag{3.1}$$

Sesuai NIST FIPS PUB 180-4 [37], SHA-256 atas string masukan $M$ terdiri atas empat tahapan:
1. ***Padding* dan Pemecahan Blok 512-Bit:** Pesan biner $M$ sepanjang $L$ bit ditambah bit `1`, sejumlah bit `0`, dan panjang 64-bit $L$ hingga kelipatan tepat 512 bit, lalu dipecah menjadi blok $M^{(1)}, \dots, M^{(N_b)}$.
2. **Penyiapan Jadwal Pesan (*Message Schedule*):** Setiap blok 512-bit dipecah menjadi 16 kata 32-bit ($W_0$ hingga $W_{15}$) dan diperluas menjadi 64 kata menggunakan rotasi bit $\sigma_0$ dan $\sigma_1$: $W_t = \sigma_1(W_{t-2}) + W_{t-7} + \sigma_0(W_{t-15}) + W_{t-16} \pmod{2^{32}}$ untuk $t = 16, \dots, 63$.
3. **Kompresi 64 Putaran:** Delapan variabel kerja 32-bit ($a$ sampai $h$) diinisialisasi dari konstanta awal ($H_0^{(0)}$ sampai $H_7^{(0)}$), lalu diperbarui 64 putaran memakai fungsi *bitwise* $\text{Ch}(e,f,g)$, $\text{Maj}(a,b,c)$, $\Sigma_0(a)$, $\Sigma_1(e)$, dan konstanta $K_t$.
4. **Penggabungan *Digest* 256-Bit:** Delapan register akhir digabungkan ($H_0 \parallel H_1 \parallel \dots \parallel H_7$) menghasilkan 256 bit atau **64 karakter heksadesimal** pada kolom `hash_konten` di `dim_konten`.

Dua situs berbeda dinyatakan duplikat apabila nilai `hash_konten`-nya identik. Contoh temuan aktual di PostgreSQL meliputi 47 domain *mirror* lotere berbeda (`123276[.]com`, `123260[.]com`, `123287[.]com`, dst.) dengan 205 kata identik ber-*hash* `dfc9566af242031a...`; 57 domain kedaluwarsa (`1k-dailyprofit-pro[.]com`, `ai-aktienhandel[.]com`, dst.) ber-*hash* `42f1f5d2658dd3ba...`; serta 63 domain antrean *anti-bot* (`crackway[.]com`, `poker[.]balkanbet[.]com`, dst.) ber-*hash* `30bc0dd5ed4aab61...`. Secara keseluruhan, penyaringan ini menandai **2.082 duplikat konten lintas domain** (6,51%) dari 31.965 situs bersih, menyisakan **29.883 konten unik**.

![Gambar 3.4 Alur Pengumpulan Data, Pipeline ETL, dan Deduplikasi SHA-256](../Gambar/v5/gambar_v5_3_4_arsitektur_etl_sha256.png)

*Gambar 3.4 Alur Pengumpulan Data, Pipeline ETL, dan Deduplikasi SHA-256*

Alur kerja rinci proses normalisasi teks, komputasi sidik jari SHA-256, pemeriksaan keunikan pada tabel `dim_konten`, hingga penandaan duplikat lintas domain divisualisasikan dalam bentuk *flowchart* pada Gambar 3.5.

![Gambar 3.5 Flowchart Alur Deduplikasi Konten Berbasis SHA-256](../Gambar/v5/gambar_v5_3_5_flowchart_sha256.png)

*Gambar 3.5 Flowchart Alur Deduplikasi Konten Berbasis SHA-256*

---

## 3.4 Arsitektur Enam Metode Komparatif

Seluruh enam metode (`M1`–`M6`) menerima string teks seragam dari `mart_situs_siap_model`, yaitu `"Domain | Judul | Deskripsi | Konten"` (maksimal 1.500 karakter) tanpa kolom `tipe_sumber`, `kategori_awal`, maupun hasil VirusTotal untuk mengurangi risiko kebocoran informasi label. Arsitektur komparatifnya ditunjukkan pada Gambar 3.6 dan konfigurasinya pada Tabel 3.3.

![Gambar 3.6 Arsitektur Komparatif Enam Metode Tanpa Pelatihan Terawasi Khusus](../Gambar/v5/gambar_v5_3_5_arsitektur_6metode.png)

*Gambar 3.6 Arsitektur Komparatif Enam Metode Tanpa Pelatihan Terawasi Khusus*

**Tabel 3.3 Konfigurasi Enam Metode Tanpa Pelatihan Terawasi Khusus**

| Kode | Paradigma | Algoritma dan Representasi | Perangkat | Penamaan *Cluster* | Biaya API |
| :-: | :-: | --- | :-: | :-: | :-: |
| `M1` | *Clustering* | TF-IDF (15.000 fitur, unigram–bigram) + *MiniBatch K-Means* ($k = 2$) | CPU lokal | Ya (`dev_100`) | Rp0 |
| `M2` | *Clustering* | *Multilingual SBERT* (384-d, maks. 128 token) + *MiniBatch K-Means* ($k = 2$) | RTX 3050 | Ya (`dev_100`) | Rp0 |
| `M3` | *Cosine* | TF-IDF + *Cosine Similarity* ke 2 teks deskripsi kelas | CPU lokal | Tidak | Rp0 |
| `M4` | *Cosine* | *Multilingual SBERT* (384-d, maks. 128 token) + *Cosine Similarity* | RTX 3050 | Tidak | Rp0 |
| `M5` | LLM Lokal | Ollama `qwen3:4b` (*zero-shot*, $T = 0{,}1$, JSON ketat) | RTX 3050 | Tidak | Rp0 |
| `M6` | LLM *Cloud* | Google `gemini-3.1-flash-lite` (*zero-shot*, $T = 0{,}1$, Pydantic) | *Cloud* API | Tidak | Per token |

### 3.4.1 Representasi TF-IDF dan SBERT

Metode `M1` dan `M3` mengubah teks menjadi vektor bobot kata menggunakan TF-IDF sublinear bawaan `scikit-learn` (`sublinear_tf = True`, `smooth_idf = True`, maksimal 15.000 fitur unigram–bigram) yang dinormalisasi ($L_2 = 1$):

$$\text{tfidf}(w, d) = \left(1 + \ln \text{tf}(w, d)\right) \cdot \left(\ln\!\left(\frac{1 + N}{1 + \text{df}(w)}\right) + 1\right) \tag{3.2}$$

Sementara itu, `M2` dan `M4` menggunakan *Sentence-BERT* multibahasa (`paraphrase-multilingual-MiniLM-L12-v2`) dari Reimers dan Gurevych [19], [20] yang menghasilkan vektor 384 dimensi ternormalisasi ($L_2 = 1$). Satu karakteristik teknis penting perlu dicatat: model SBERT ringan tersebut memiliki batas panjang bawaan **`max_seq_length = 128` token**. Pemeriksaan *tokenizer* pada 300 situs uji (1.500 karakter) memperlihatkan median panjang **415 token** (rata-rata 454,4 token), sehingga **296 dari 300 situs (98,7%) mengalami pemotongan otomatis pada 128 token pertama** (mencakup domain, judul, deskripsi meta, dan kalimat pembuka) saat diproses oleh `M2` dan `M4`, sedangkan `M1`, `M3`, `M5`, dan `M6` membaca seluruh 1.500 karakter masukan.

### 3.4.2 *Clustering MiniBatch K-Means*

Metode `M1` dan `M2` menerapkan *MiniBatch K-Means* oleh Sculley [15] ($k = 2$, `batch_size = 512`, `n_init = 10`) yang meminimalkan jarak kuadrat vektor dokumen $\mathbf{x}_i$ ke *centroid* terdekat $\boldsymbol{\mu}_j$:

$$J = \sum_{j=1}^{k} \sum_{\mathbf{x}_i \in C_j} \|\mathbf{x}_i - \boldsymbol{\mu}_j\|_2^2 \tag{3.3}$$

Untuk menjaga independensi pengujian, proses *fitting* `M1` dan `M2` hanya menggunakan korpus di luar 300 situs uji (29.583 dokumen). Setelah dua kelompok (`Cluster 0` dan `Cluster 1`) terbentuk, digunakan **100 data *development* terpisah (`dev_100`)** semata-mata untuk memberi nama kategori (`Berisiko` atau `Tidak Berisiko`) berdasarkan proporsi kelas mayoritas tiap klaster, bukan untuk melatih bobot model. Alur kerja algoritma *MiniBatch K-Means* ditunjukkan pada Gambar 3.7.

![Gambar 3.7 Flowchart Cara Kerja Algoritma MiniBatch K-Means (M1 dan M2)](../Gambar/v5/gambar_v5_3_7_flowchart_kmeans.png)

*Gambar 3.7 Flowchart Cara Kerja Algoritma MiniBatch K-Means (M1 dan M2)*

### 3.4.3 *Cosine Similarity* Berbasis Deskripsi

Metode `M3` (memperluas studi dosen ITPLN Aziza, Yosrita et al. [17] dan Siswipraptini et al. [18]) dan `M4` (berbasis SBERT) membandingkan vektor teks situs $\mathbf{v}_i$ terhadap vektor dua deskripsi kelas referensi $\mathbf{r}_c$ (`Berisiko` $c = 1$ dan `Tidak Berisiko` $c = 0$, teks lengkap pada Lampiran B):

$$\cos(\mathbf{v}_i, \mathbf{r}_c) = \frac{\mathbf{v}_i \cdot \mathbf{r}_c}{\|\mathbf{v}_i\|_2 \, \|\mathbf{r}_c\|_2}, \qquad \hat{y}_i = \arg\max_{c \in \{0, 1\}} \cos(\mathbf{v}_i, \mathbf{r}_c) \tag{3.4}$$

Tahapan kerja algoritma *Cosine Similarity* dalam mengonversi teks menjadi vektor satuan hingga memilih kelas bersudut terdekat ditunjukkan pada Gambar 3.8.

![Gambar 3.8 Flowchart Cara Kerja Algoritma Cosine Similarity (M3 dan M4)](../Gambar/v5/gambar_v5_3_8_flowchart_cosine.png)

*Gambar 3.8 Flowchart Cara Kerja Algoritma Cosine Similarity (M3 dan M4)*

### 3.4.4 *Large Language Model* dan JSON Terstruktur

Metode `M5` (Ollama `qwen3:4b` lokal [28] pada RTX 3050 dengan `think = False`) dan `M6` (Google `gemini-3.1-flash-lite` [58], [27] selaras kajian efisiensi Goldenits et al. [47]) melakukan klasifikasi *zero-shot* mengacu Yin et al. [22], Brown et al. [23], dan Liu et al. [57]. Keduanya berakar pada arsitektur Transformer *decoder-only* kanonis Vaswani et al. [21] dan Zhao et al. [24]. Karena bobot layanan *cloud* bersifat tertutup, persamaan (3.5) hingga (3.10) merangkum formulasi teoretis kanonis pemrosesan teks hingga keluaran JSON.

Urutan token subkata $X = (x_1, \dots, x_n)$ dari kosakata $\mathcal{V}$ dipetakan ke matriks awal $H^{(0)}$ via *embedding* $E(X)$ dan informasi posisi $P$ (model mutakhir seperti Qwen3 menerapkan *Rotary Position Embedding* pada proyeksi *attention* [28], [24]):

$$H^{(0)} = E(X) + P, \quad H^{(0)} \in \mathbb{R}^{n \times d_{\text{model}}} \tag{3.5}$$

Pada tiap lapisan *decoder* ke-$l$, representasi diproyeksikan menjadi *Query* ($Q$), *Key* ($K$), dan *Value* ($V$) dengan masker kausal $M$ melalui *Causal Scaled Dot-Product* dan *Multi-Head Self-Attention* [21], [24]:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V \tag{3.6}$$

$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h) W^O, \quad \text{head}_r = \text{Attention}(Q W_r^Q, K W_r^K, V W_r^V) \tag{3.7}$$

Keluaran *attention* diteruskan melewati koneksi residual, normalisasi lapisan, dan *Feed-Forward Network* (FFN) di seluruh $L$ lapisan (dengan variasi *Pre-RMSNorm* dan SwiGLU pada arsitektur modern [24]):

$$\tilde{H}^{(l)} = \text{LayerNorm}\!\left(H^{(l-1)} + \text{MultiHead}(H^{(l-1)})\right), \qquad H^{(l)} = \text{LayerNorm}\!\left(\tilde{H}^{(l)} + \text{FFN}(\tilde{H}^{(l)})\right) \tag{3.8}$$

Agar keluaran patuh skema tabel basis data sesuai Liu et al. [29], Shen et al. [59], dan Tam et al. [60], pembatasan JSON mengacu pada konsep *Constrained Decoding* berbasis *Finite-State Machine* Willard dan Louf [30] yang memasking *logit* pelanggar skema $z_{t,v}$ menjadi $-\infty$ sebelum perhitungan probabilitas *softmax* berskala *temperature* $T = 0{,}1$:

$$\tilde{z}_{t,v} = \begin{cases} z_{t,v}, & \text{jika } v \in \mathcal{V}_{\text{valid}}(s_t) \\ -\infty, & \text{jika } v \notin \mathcal{V}_{\text{valid}}(s_t) \end{cases} \tag{3.9}$$

$$P(y_t \mid X, y_{<t}) = \frac{\exp(\tilde{z}_{t, y_t} / T)}{\sum_{v \in \mathcal{V}} \exp(\tilde{z}_{t, v} / T)} \tag{3.10}$$

Spesifikasi atribut JSON bagi `M5` dan `M6` sekaligus menyediakan penjelasan ringkas (*classifier-explainer* Rashid et al. [43]), dirangkum pada Tabel 3.4 beserta *flowchart* alur kerjanya pada Gambar 3.9 dan contoh perhitungan manualnya pada Lampiran E.

![Gambar 3.9 Flowchart Cara Kerja Large Language Model (M5 dan M6)](../Gambar/v5/gambar_v5_3_9_flowchart_llm.png)

*Gambar 3.9 Flowchart Cara Kerja Large Language Model (M5 dan M6)*

**Tabel 3.4 Spesifikasi Skema Keluaran JSON LLM**

| No | Atribut JSON | Tipe dan Batasan | Fungsi dalam Sistem |
| :-: | --- | --- | --- |
| 1 | `kategori_risiko` | `enum ["Berisiko", "Tidak Berisiko"]` | Keputusan kategori utama yang dibandingkan dengan `M1`–`M4`. |
| 2 | `tingkat_keyakinan` | `number` (`0,0` sampai `1,0`) | Estimasi keyakinan model terhadap klasifikasi. |
| 3 | `alasan_singkat` | `string` (1 kalimat Indonesia) | Ringkasan bukti tekstual untuk membantu audit kesalahan. |

---

## 3.5 Prosedur Evaluasi dan *Deployment*

### 3.5.1 Penyusunan Acuan *Silver Standard* (`300` Uji & `100` `dev_100`)

Seluruh **300 situs *Silver Standard*** (`150 Berisiko` dan `150 Tidak Berisiko`) serta **100 situs `dev_100`** (`50 Berisiko` dan `50 Tidak Berisiko`) diambil langsung sebagai **himpunan bagian dari 29.883 konten unik *Data Mart*** peneliti (`mart_situs_siap_model`, minimal 40 kata, `seed = 42`) tanpa menambahkan URL di luar korpus. Keduanya disusun memakai **protokol konsensus pihak ketiga yang persis sama** namun 100% terpisah (*disjoint*): `dev_100` khusus memberi nama klaster `M1` dan `M2` agar nama klaster tidak diintip dari himpunan uji, sedangkan 300 situs *Silver Standard* khusus mengevaluasi ketepatan seluruh `M1`–`M6`.

Mengacu pada prinsip *weak supervision* dari Ratner et al. [31], pelabelan acuan memanfaatkan **konsensus eksternal dua lapis** (daftar blokir spesialis publik + pemindaian dan tag kategori VirusTotal API v3) guna mengurangi bias subjektif satu penilai:
1. **Kelas `Tidak Berisiko` (150 uji, 50 `dev_100`):** Diambil dari peringkat Tranco [32] dan situs resmi Indonesia yang tidak masuk daftar ancaman serta lolos pemeriksaan penuh VirusTotal (`malicious = 0`, `suspicious = 0`, bebas tag risiko). Setelah evaluasi awal memperlihatkan bahwa beberapa domain populer bermuatan pornografi atau taruhan masih tercatat `malicious = 0` pada mesin antivirus VirusTotal (sejalan dengan keterbatasan yang dicatat Peng et al. [33], Zhu et al. [34], dan Choo et al. [66]), peneliti memperketat kriteria kelas `Tidak Berisiko` dengan memeriksa tujuh daftar blokir spesialis publik (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, serta BlocklistProject Gambling, Piracy, Fraud, dan Abuse). Khusus kategori pornografi, daftar blokir HaGeZi NSFW dan OISD NSFW berperan membersihkan kelas `Tidak Berisiko` dari domain dewasa populer. Dua belas domain yang tidak memenuhi kriteria diganti dengan domain lain dari korpus yang sama. Kriteria eksternal pihak ketiga tersebut sepenuhnya menentukan kelayakan sampel tanpa melibatkan prediksi LLM. Setelah susunan sampel akhir ditetapkan, `M1` dan `M2` menjalani proses *fitting* ulang pada 29.583 dokumen di luar himpunan uji.
2. **Kelas `Berisiko` (150 uji, 50 `dev_100`):** Terstratifikasi dari daftar ancaman spesialis yang diverifikasi silang dengan VirusTotal API v3: `hagezi_tif` (70 uji, 15 `dev_100`) dan `phishing_database`/`openphish` (25 uji, 10 `dev_100`) mensyaratkan minimal 2 deteksi `malicious`; sedangkan kategori non-malware yang jarang ditandai antivirus murni mengambil kunci jawaban primer dari daftar spesialis **`hagezi_gambling`** (35 uji, 20 `dev_100`) untuk judi daring dan **`blocklist_piracy`** (20 uji, 5 `dev_100`) untuk bajakan, yang diperkuat syarat verifikasi silang `malicious >= 1`, `suspicious >= 1`, atau **tag kategori konten relevan** (*gambling*/*piracy*) pada respons VirusTotal API v3.

### 3.5.2 Fokus Evaluasi: Ketepatan, Efisiensi, dan Analisis Pendukung

Evaluasi difokuskan pada **dua aspek utama** yang menjawab rumusan masalah, dilengkapi analisis pendukung (Tabel 3.5):

1. **Aspek Utama 1 (Ketepatan Kategorisasi pada 300 Situs *Silver Standard*):** Menggunakan *Confusion Matrix* $2 \times 2$, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score*, *Macro-F1*, *ARI*, dan *NMI* sesuai Grandini et al. [38] dan Rainio et al. [39], bersama *Bootstrap* 95% CI (2.000 ulangan) serta uji *McNemar* eksak dua sisi (*binomial exact test*) terkoreksi *Holm-Bonferroni* ($\alpha = 0{,}05$) terhadap 10 pasangan perbandingan terfokus [39].
2. **Aspek Utama 2 (Efisiensi Pemrosesan):** Membandingkan **waktu pengukuran aktual** pada enam skala (`100` hingga `29.883` dokumen unik) untuk `M1`–`M4` melawan **proyeksi linear** dari laju 300 situs untuk `M5` dan `M6`, konsumsi RAM dan puncak VRAM RTX 3050, serta estimasi biaya API (menggunakan tarif resmi *Standard Paid Tier* Google AI Studio pada `ai.google.dev/gemini-api/docs/pricing`, diakses 30 Desember 2026, bagi `gemini-3.1-flash-lite` sebesar USD 0,25 per 1 juta token masukan dan USD 1,50 per 1 juta token keluaran dengan asumsi kurs Rp16.000 per USD; metode lokal dicatat memiliki biaya API Rp0 karena biaya listrik dan penyusutan perangkat keras tidak dihitung).
3. **Analisis Pendukung:** Mencakup struktur internal *unsupervised* pada 29.883 dokumen memakai *Silhouette Score* oleh Rousseeuw [67], *Davies-Bouldin Index* (DBI) oleh Davies dan Bouldin [68], *Calinski-Harabasz Index* (CHI), dan stabilitas *Adjusted Rand Index* (ARI) oleh Hubert dan Arabie [69], diikuti uji stabilitas pengulangan LLM, simulasi ringkas alur hibrida dua tahap, studi kasus perbandingan jawaban `M1`–`M6`, serta pengujian *Black-Box* portal web Next.js.

Formulasi metrik internal (3.11)–(3.13) dan ketepatan eksternal (3.14) dituliskan sebagai berikut:

$$S = \frac{1}{N} \sum_{i=1}^{N} \frac{b_i - a_i}{\max(a_i, b_i)} \tag{3.11}$$

$$\text{DBI} = \frac{1}{k} \sum_{i=1}^{k} \max_{j \neq i} \left( \frac{s_i + s_j}{d_{ij}} \right) \tag{3.12}$$

$$\text{ARI} = \frac{\text{RI} - \mathbb{E}[\text{RI}]}{\max(\text{RI}) - \mathbb{E}[\text{RI}]} \tag{3.13}$$

$$\text{Accuracy} = \frac{TP + TN}{N}, \quad \text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} \tag{3.14}$$

**Tabel 3.5 Ringkasan Aspek Evaluasi dan Cakupan Pengujian**

| No | Kelompok Evaluasi | Metrik Utama | Cakupan Data |
| :-: | --- | --- | --- |
| 1 | **Aspek Utama 1: Ketepatan** | *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1*, *Macro-F1*, *ARI*, *NMI*, 95% CI, *McNemar*. | 300 *Silver Standard* (`M1`–`M6`). |
| 2 | **Aspek Utama 2: Efisiensi** | Waktu aktual (`100`–`29.883`) vs proyeksi linear, *throughput*, RAM/VRAM, estimasi biaya API. | 29.883 aktual (`M1`–`M4`) & proyeksi (`M5`–`M6`). |
| 3 | **Pendukung: Internal & Stabilitas** | *Silhouette*, DBI, CHI (SBERT & TF-IDF SVD), stabilitas 5-*seed* & ulangan 50 situs LLM. | 29.883 (`M1`–`M4`) & 300 / 50 (`M5`–`M6`). |
| 4 | **Pendukung: Studi Kasus & Web** | Perbandingan jawaban 6 situs uji nyata, simulasi hibrida, dan 8 skenario *Black-Box*. | `M1`–`M6` & portal Next.js (port `3005`). |

### 3.5.3 Lingkungan Pengujian dan *Deployment* Portal Web

Seluruh lingkungan perangkat keras, perangkat lunak, serta parameter reproduksibilitas dirangkum pada Tabel 3.6. Pada fase *Deployment*, alur inspeksi 1 URL dan statistik *Data Warehouse* diimplementasikan pada portal web Next.js (`4_Hasil/aplikasi_web/`, port `3005`) dan diuji fungsionalitasnya melalui 8 skenario *Black-Box* (`BB-01` hingga `BB-08`), mencakup fungsi utama, penolakan format domain salah, serta proteksi anti-SSRF (`127.0.0.1` dan `169.254.169.254`).

**Tabel 3.6 Spesifikasi Lingkungan dan Parameter Eksperimen**

| No | Komponen | Spesifikasi Aktual |
| :-: | --- | --- |
| 1 | Peladen Akuisisi | VPS Microsoft Azure Singapura (Ubuntu Linux, Go `collector_linux`, 35–40 *goroutine*). |
| 2 | Mesin Lokal | Laptop Windows, Intel Core i5-12500H, RAM 16 GB, NVIDIA GeForce RTX 3050 (4 GB VRAM). |
| 3 | Basis Data & Perangkat Lunak | Docker PostgreSQL 16 (port `5433`), Python 3.13 (`torch+cu128`, `sentence-transformers`, `scikit-learn`, `google-genai`), Ollama (`qwen3:4b`), Next.js 15 (port `3005`). |
| 4 | Parameter Eksperimen | `seed = 42`, teks 1.500 karakter (SBERT maks. 128 token), TF-IDF 15.000 fitur, SBERT 384-d, LLM $T = 0{,}1$, *Bootstrap* 2.000 ulangan, *Holm-Bonferroni* ($\alpha = 0{,}05$). |

---

# BAB IV: HASIL DAN PEMBAHASAN

## 4.1 Hasil Akuisisi Data, *Data Warehouse*, dan *Silver Standard*

### 4.1.1 Hasil Akuisisi, *Preprocessing*, dan *Data Mart*

Pengumpul data paralel berbahasa Go pada VPS Microsoft Azure Singapura menghimpun **107.830 rekaman mentah** dalam durasi aktif sekitar 65 menit, mencakup **101.109 situs unik**. Sebanyak **43.433 rekaman (40,28%)** mengembalikan status HTTP sukses dengan halaman HTML utuh, sedangkan sisanya tidak dapat diolah karena domain mati, *timeout*, galat HTTP, atau berkas non-HTML.

Setelah melalui alur ETL Python menuju *Data Warehouse Star Schema* PostgreSQL 16 (pembersihan *markup* HTML, kanonikalisasi URL, dan penyaringan ketat minimal 20 kata) ditambah 10 hasil inspeksi portal web, terbentuk *Data Mart* (`mart_situs_siap_model`) sebanyak **31.965 situs bersih**. Deduplikasi berbasis sidik jari kriptografis SHA-256 [37] pada gabungan judul, deskripsi meta, dan teks bersih menandai **2.082 duplikat konten lintas domain** (pengurangan beban pemrosesan sebesar **6,51%**) dan menghasilkan **29.883 konten unik siap pemodelan**. Ringkasan penyaringan disajikan pada Tabel 4.1.

**Tabel 4.1 Ringkasan Akuisisi Data dan Pembentukan *Data Mart***

| No | Tahapan *Pipeline* | Jumlah | Keterangan |
| :-: | --- | :-: | --- |
| 1 | Rekaman mentah (`stg_hasil_crawl`) | 107.830 | Dihimpun dari YouTube API, Serper Search, dan umpan publik di VPS Singapura. |
| 2 | Situs unik terindeks (`dim_situs`) | 101.109 | Setelah kanonikalisasi alamat URL dan penghapusan parameter pelacakan. |
| 3 | Rekaman HTTP `sukses` | 43.433 | 40,28% dari total kunjungan; sisanya mati, *timeout*, atau non-HTML. |
| 4 | Situs bersih (`mart_situs_siap_model`) | 31.965 | Lolos syarat `sukses` dan minimal 20 kata (31.955 VPS + 10 portal web). |
| 5 | Duplikat konten lintas domain (SHA-256) | 2.082 | 6,51% halaman *mirror* berteks identik ditandai agar tidak diproses berulang. |
| 6 | **Konten unik (`adalah_konten_unik`)** | **29.883** | Korpus penuh uji efisiensi dan sumber *subset* *Silver Standard*. |

### 4.1.2 Profil Himpunan Uji *Silver Standard* (`N = 300`) dan `dev_100`

Seluruh **300 situs *Silver Standard*** (`150 Berisiko` dan `150 Tidak Berisiko`) serta **100 situs `dev_100`** diambil langsung sebagai himpunan bagian dari 29.883 konten unik *Data Mart* penelitian (`seed = 42`, minimal 40 kata) tanpa menarik URL dari luar korpus. Acuan kelas disusun melalui konsensus eksternal dari peringkat Tranco [32], daftar ancaman terbuka, serta pemindaian multi-mesin VirusTotal mengacu pada kajian Peng et al. [33], Zhu et al. [34], dan Choo et al. [66].

Setelah evaluasi awal, peneliti memperketat kriteria kelas `Tidak Berisiko` dengan memeriksa tujuh daftar blokir publik (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, serta BlocklistProject Gambling, Piracy, Fraud, dan Abuse). Dua belas domain populer Tranco yang tidak memenuhi kriteria karena bermuatan pornografi, taruhan, atau penyalahgunaan meskipun tercatat `malicious = 0` di VirusTotal (antara lain `www[.]arbada[.]com`, `betway[.]com`, `www[.]dafreeporn[.]com`, dan `www[.]eporner[.]com`) diganti secara deterministik dengan 12 domain lain dari korpus *Data Mart* yang lolos verifikasi penuh (`www[.]goguardian[.]com`, `foursquare[.]com`, `www[.]aaas[.]org`, `www[.]eia[.]gov`, `gzip[.]org`, `www[.]vodafone[.]cz`, dan enam situs lainnya). Kriteria eksternal pihak ketiga tersebut menentukan kelayakan sampel tanpa melibatkan prediksi LLM. Setelah susunan sampel akhir ditetapkan, `M1` dan `M2` menjalani proses *fitting* ulang pada 29.583 dokumen di luar himpunan uji. Himpunan uji akhir bersifat multibahasa dengan sepuluh bahasa terbanyak meliputi Inggris (169 situs), Portugis (15), Jerman (13), Mandarin (12), Vietnam (10), Indonesia (10), Korea (8), Polandia (8), Spanyol (7), dan Rusia (7). Komposisinya dirangkum pada Tabel 4.2.

**Tabel 4.2 Komposisi Himpunan Uji *Silver Standard* (`N = 300`) dan `dev_100`**

| Kelas Risiko | Sumber Terkurasi (*Subset* 29.883) | Syarat Konsensus Pihak Ketiga | Uji | `dev_100` |
| :-: | --- | --- | :-: | :-: |
| **Tidak Berisiko** | `tranco_top1m` / `daftar_aman_id` | Bebas 7 daftar blokir publik, `malicious = 0`, `suspicious = 0`, bebas tag risiko VT. | 150 | 50 |
| **Berisiko** | `hagezi_tif` | Tercatat di umpan intelijen ancaman dan `vt_malicious >= 2`. | 70 | 15 |
| **Berisiko** | `phishing_database` & `openphish` | Tercatat di umpan *phishing* (`21` + `4` situs) dan `vt_malicious >= 2`. | 25 | 10 |
| **Berisiko** | `hagezi_gambling` | Tercatat di daftar judi dan (`malicious >= 1` atau `suspicious >= 1` atau tag judi VT). | 35 | 20 |
| **Berisiko** | `blocklist_piracy` | Tercatat di daftar bajakan dan (`malicious >= 1` atau `suspicious >= 1` atau tag bajakan VT). | 20 | 5 |
| **Total** | **Enam Sumber *Data Mart*** | **Konsensus Eksternal Terverifikasi (Tanpa Label Manual Tunggal)** | **300** | **100** |

---

## 4.2 Perbandingan Ketepatan Kategorisasi (`M1`–`M6`)

### 4.2.1 Ketepatan pada *Silver Standard* (`N = 300`) dan Uji *McNemar*

Evaluasi ketepatan keenam metode tanpa pelatihan terawasi khusus mengikuti formulasi Grandini et al. [38] dan Rainio et al. [39]. Penamaan kelompok pada `M1` dan `M2` ditetapkan murni memakai 100 data `dev_100` (pada `M1`, Cluster 1 memuat 67,27% situs berisiko dibanding 28,89% di Cluster 0; pada `M2`, Cluster 1 memuat 82,76% dibanding 36,62%). Hasil evaluasi akhir dirangkum pada Tabel 4.3, divisualisasikan pada Gambar 4.1, dan *Confusion Matrix* pada Gambar 4.2.

**Tabel 4.3 Perbandingan Ketepatan Enam Metode pada *Silver Standard* (`N = 300`)**

| Metode | Accuracy (%) | Prec. (%) | Rec. (%) | Spec. (%) | F1 Risiko (%) | Macro-F1 (%) | ARI | NMI |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 61,67% | 62,96 | 56,67 | 66,67 | 59,65 | 61,57 | 0,0513 | 0,0402 |
| `M2` SBERT + K-Means | 67,67% | 87,32 | 41,33 | 94,00 | 56,11 | 65,26 | 0,1227 | 0,1527 |
| `M3` TF-IDF + Cosine | 68,33% | 67,97 | 69,33 | 67,33 | 68,65 | 68,33 | 0,1315 | 0,0993 |
| `M4` SBERT + Cosine | 63,00% | 59,33 | **82,67** | 43,33 | 69,08 | 61,51 | 0,0650 | 0,0627 |
| `M5` LLM Lokal Qwen3 4B | 74,33% | 89,25 | 55,33 | 93,33 | 68,31 | 73,37 | 0,2347 | 0,2331 |
| **`M6` LLM *Cloud* Gemini 3.1** | **82,67%** | **93,75** | 70,00 | **95,33** | **80,15** | **82,38** | **0,4250** | **0,3855** |

*Catatan: Interval kepercayaan 95% CI Bootstrap (2.000 ulangan) untuk Accuracy ialah `M1` [56,33%; 67,00%], `M2` [62,33%; 73,00%], `M3` [62,67%; 73,33%], `M4` [57,66%; 68,33%], `M5` [69,67%; 79,00%], dan `M6` [78,33%; 86,67%].*

![Gambar 4.1 Perbandingan Kinerja Enam Metode pada Silver Standard (N = 300)](../Gambar/v5/gambar_v5_4_2_perbandingan_6metode.png)

*Gambar 4.1 Perbandingan Kinerja Enam Metode pada Silver Standard (N = 300)*

![Gambar 4.2 Confusion Matrix Dua Kelas pada Enam Metode (N = 300)](../Gambar/v5/gambar_v5_4_3_confusion_matrix_6metode.png)

*Gambar 4.2 Confusion Matrix Dua Kelas pada Enam Metode (N = 300)*

Dua catatan metodologis penting melengkapi pembacaan Tabel 4.3:
1. **Perlakuan 1 Kasus *Timeout* pada `M5`:** Sebanyak 299 dari 300 situs menghasilkan respons JSON sah (99,67%), sedangkan 1 situs (`#56 ebayi[.]org`) mengalami *read timeout* 120 detik dan dialihkan ke nilai *fallback* `Tidak Berisiko`. Karena label acuannya juga `Tidak Berisiko`, kasus tersebut tercatat pada sel `TN = 140` (`Accuracy = 74,33%`). Analisis sensitivitas menunjukkan bahwa apabila 1 kasus *timeout* itu dikeluarkan (`N = 299`), akurasi `M5` menjadi **`74,25%`** (`Specificity = 93,29%`); apabila dihitung sebagai kesalahan (`N = 300`), akurasinya menjadi **`74,00%`**. Selisih `0,08` hingga `0,33` poin persentase tersebut tidak mengubah peringkat maupun hasil uji signifikansi.
2. **Kepekaan *Fitting* pada `M1` dan `M2`:** Karena `M1` dan `M2` melakukan *fitting* `MiniBatchKMeans` pada korpus *non-test* (29.583 dokumen), sedikit perubahan komposisi korpus atau *seed* awal dapat menggeser posisi *centroid* dan mengubah proporsi keanggotaan klaster secara nyata, berbeda dari `M3`–`M4` yang deterministik maupun `M5`–`M6` yang menilai tiap situs secara independen.

Temuan paling menonjol dari *Confusion Matrix* (Gambar 4.2) tampak ketika membandingkan metode tercepat **`M3` (*TF-IDF Cosine*)** dengan metode tertepat **`M6` (*Gemini 3.1*)**, seperti dirangkum pada Tabel 4.4.

**Tabel 4.4 Perbandingan Hasil *Confusion Matrix* `M3` (*TF-IDF Cosine*) dan `M6` (*Gemini 3.1*)**

| Indikator Hasil Pengujian (`N = 300`) | `M3` TF-IDF + Cosine | `M6` Gemini 3.1 | Selisih (`M6` vs `M3`) |
| --- | :-: | :-: | :-: |
| *Accuracy* (%) | 68,33% | **82,67%** | +14,33 poin% |
| *F1-Score* Kelas Berisiko (%) | 68,65% | **80,15%** | +11,51 poin% |
| Situs Berisiko berhasil ditemukan (`TP`) | 104 | **105** | +1 situs |
| Situs Berisiko terlewat (`FN`) | 46 | **45** | -1 situs |
| **Situs Tidak Berisiko salah ditandai (`FP`)** | **49** | **7** | **-42 kesalahan (-85,7%)** |
| Total prediksi sesuai acuan (`TP + TN`) | 205 | **248** | +43 prediksi benar |

*Catatan: Selisih akurasi dihitung dari angka mentah `(248 - 205) / 300 × 100 = +14,33` poin% dan selisih F1 dari `(210/262 - 208/303) × 100 = +11,51` poin%, kemudian dibulatkan satu kali di akhir.*

Tabel 4.4 menunjukkan bahwa `M6` menghasilkan 248 prediksi yang sesuai dengan acuan, sedangkan `M3` menghasilkan 205. Dari selisih bersih 43 prediksi tersebut, 42 berasal dari berkurangnya kesalahan penandaan (*false positive*) pada kelas `Tidak Berisiko`, yaitu turun dari 49 situs menjadi 7 situs (pengurangan relatif 85,7%). Pada kelas `Berisiko`, `M6` mengenali 105 dari 150 situs dan `M3` mengenali 104 situs, dengan 82 situs yang sama (22 khusus `M3` dan 23 khusus `M6`). Meskipun demikian, `M6` masih melewatkan 45 situs berlabel `Berisiko` sehingga hasilnya lebih sesuai untuk membantu pengayaan data dan peninjauan awal daripada pemblokiran otomatis tanpa verifikasi.

Rincian ketepatan deteksi per jenis sumber ancaman serta kestabilan pengulangan disajikan pada Tabel 4.5 dan Gambar 4.3.

**Tabel 4.5 Ketepatan Deteksi per Jenis Ancaman dan Stabilitas Prediksi**

| Metode | Phishing / TIF (95) | Judi Online (35) | Bajakan (20) | Tranco / Resmi (150) | Stabilitas / Konsistensi |
| --- | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 51,58% (49) | 80,00% (28) | 40,00% (8) | 66,67% (100) | ARI 5-*seed* uji = `0,9146` |
| `M2` SBERT + K-Means | 23,16% (22) | 94,29% (33) | 35,00% (7) | 94,00% (141) | ARI 5-*seed* uji = `0,8314` |
| `M3` TF-IDF + Cosine | 57,89% (55) | 94,29% (33) | 80,00% (16) | 67,33% (101) | Deterministik (`1,0000`) |
| `M4` SBERT + Cosine | **72,63%** (69) | **100,00%** (35) | **100,00%** (20) | 43,33% (65) | Deterministik (`1,0000`) |
| `M5` LLM Lokal Qwen3 4B | 33,68% (32) | **100,00%** (35) | 80,00% (16) | 93,33% (140) | Ulang 50 situs: `100,0%` (`ARI=1,00`) |
| `M6` LLM *Cloud* Gemini 3.1 | 56,84% (54) | 97,14% (34) | 85,00% (17) | **95,33%** (143) | `batch=1` vs `10` (50): `100,0%` (`ARI=1,00`) |

![Gambar 4.3 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko (N = 300)](../Gambar/v5/gambar_v5_4_4_recall_per_ancaman.png)

*Gambar 4.3 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko (N = 300)*

Dari Tabel 4.5 tampak bahwa `M4` mencapai ketepatan penuh pada sub-kelompok Judi Online (`35/35`) dan Bajakan (`20/20`), tetapi memiliki *Specificity* paling rendah (`43,33%`, 85 *false positive*). Sebaliknya, `M5` dan `M6` menjaga *Specificity* di atas `93%` serta konsisten pada pengujian ulangan 50 situs (`M5`) maupun perbandingan `batch = 1` melawan `batch = 10` (`M6`).

Untuk menguji signifikansi selisih ketepatan, dipilih **10 pasangan perbandingan terfokus** dari 15 kemungkinan pasangan: seluruh lima pasangan `M6` melawan metode lain, dua pasangan `M5` melawan paradigma *Cosine* (`M3`, `M4`), dua pasangan `M4` melawan `M3` dan `M2`, serta satu pasangan internal *Clustering* (`M2` vs `M1`). Keputusan signifikansi didasarkan pada **uji binomial eksak dua sisi *McNemar*** yang diurutkan menurut nilai *p* eksak sebelum pembulatan lalu dikoreksi dengan *Holm-Bonferroni* ($\alpha = 0{,}05$ untuk 10 uji), sementara statistik $\chi^2$ terkoreksi Edwards ditampilkan sebagai rujukan deskriptif (Tabel 4.6; rincian hitung `M6` vs `M5` pada Lampiran E.5).

**Tabel 4.6 Hasil Uji *McNemar* Eksak Terkoreksi Holm (`N = 300`)**

| No | Pasangan Metode | $n_{10}$ | $n_{01}$ | $\chi^2$ | *p* Eksak | Ambang Holm | Signifikan? |
| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | `M6` vs `M1` | 87 | 24 | 34,63 | 1,4181 × 10⁻⁹ | 0,00500 | **Ya** |
| 2 | `M6` vs `M2` | 54 | 9 | 30,73 | 6,1083 × 10⁻⁹ | 0,00556 | **Ya** |
| 3 | `M6` vs `M4` | 85 | 26 | 30,31 | 1,6986 × 10⁻⁸ | 0,00625 | **Ya** |
| 4 | `M6` vs `M3` | 67 | 24 | 19,38 | 0,00000735 | 0,00714 | **Ya** |
| 5 | `M6` vs `M5` | 31 | 6 | 15,57 | 0,00004126 | 0,00833 | **Ya** |
| 6 | `M5` vs `M4` | 77 | 43 | 9,08 | 0,00245 | 0,01000 | **Ya** |
| 7 | `M5` vs `M3` | 54 | 36 | 3,21 | 0,07255 | 0,01250 | Tidak |
| 8 | `M2` vs `M1` | 58 | 40 | 2,95 | 0,08541 | 0,01667 | Tidak |
| 9 | `M4` vs `M3` | 40 | 56 | 2,34 | 0,12535 | 0,02500 | Tidak |
| 10 | `M4` vs `M2` | 62 | 76 | 1,22 | 0,26839 | 0,05000 | Tidak |

*Catatan: Keputusan signifikansi mengacu pada nilai p binomial eksak dua sisi terhadap ambang Holm untuk 10 pengujian; kolom $\chi^2$ Edwards bersifat deskriptif.*

Pada 300 situs uji, akurasi `M6` lebih tinggi secara signifikan dibandingkan dengan masing-masing dari lima metode lain berdasarkan uji *McNemar* eksak dua sisi dengan koreksi Holm pada taraf 5%. Sementara itu, `M5` unggul signifikan atas `M4` ($p = 0{,}00245$) dan mencatat selisih akurasi +6,00 poin% atas `M3` yang belum signifikan pada taraf 5% ($p = 0{,}07255$), selaras dengan kajian representasi teks Reimers dan Gurevych [20] serta model bahasa kecil Goldenits et al. [47].

Analisis penyebab kinerja rendah pada paradigma *Clustering* (*MiniBatch K-Means*, yakni `M1` sebesar `61,67%` dan `M2` sebesar `67,67%` dengan *Recall* `41,33%`) merujuk pada empat faktor utama dalam literatur: (1) secara matematis *MiniBatch K-Means* oleh Sculley [15] hanya meminimalkan jarak Euclidean global tanpa menerima definisi kelas risiko, sehingga klaster lebih banyak memisahkan ragam bahasa dan panjang halaman dibanding status risiko; (2) pada `M1`, matriks TF-IDF 15.000 dimensi yang sangat renggang (*sparse*) memperlemah pemisahan jarak leksikal (selaras keterbatasan pembobotan kata di Siswipraptini et al. [18] dan rendahnya *Silhouette* `0,0516` menurut Rousseeuw [67]); (3) pada `M2`, situs *phishing* dan bajakan kerap berkamuflase menyerupai teks situs sah seperti diulas Chen et al. [41] dan Aljabri et al. [12] ditambah pemotongan `128` token bawaan SBERT [20], sehingga mayoritas situs *phishing* (`76,84%`) tertarik ke klaster aman; serta (4) kepekaan inisialisasi *centroid* acak menghasilkan stabilitas 5-*seed* ARI yang rendah pada korpus penuh (`0,4928` untuk `M1` [69]).

### 4.2.2 Studi Kasus Perbandingan Jawaban Enam Metode

Untuk memperlihatkan secara konkret mengapa tiap metode menghasilkan keputusan berbeda pada masukan teks yang sama, Tabel 4.7 membedah enam situs uji nyata (*defanged*) dari tabel hasil komparasi PostgreSQL.

**Tabel 4.7 Studi Kasus Perbandingan Jawaban Enam Metode**

| Situs Uji (*Defanged*) | Silver | M1 | M2 | M3 | M4 | M5 | M6 | Analisis Perbedaan Cara Kerja |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| `#70 baxterbetcasino[.]co[.]uk` (Judi) | `B` | `T` | `B` | `B` | `B` | `B` | `B` | `M1` gagal karena TF-IDF *K-Means* mengelompokkan gaya bahasa Inggris umum; `M2`–`M6` menangkap makna kasino/taruhan. |
| `#126 abbaspc[.]net` (Bajakan *Crack*) | `B` | `T` | `T` | `B` | `B` | `B` | `B` | `M1` dan `M2` gagal karena tanpa definisi kelas, halaman *crack* masuk klaster *software* umum; `M3`–`M6` cocok definisi bajakan. |
| `#20 www[.]marksandspencer[.]com` (Ritel) | `T` | `T` | `T` | `B` | `B` | `T` | `T` | `M3` dan `M4` menandai halaman ritel sebagai Berisiko. `M5` dan `M6` menghasilkan label Tidak Berisiko sesuai acuan. |
| `#2 azopt-software[.]com` (Penipuan AI) | `B` | `T` | `T` | `T` | `T` | `T` | **`B`** | Bahasa pemasaran rapi mengecoh `M1`–`M4` dan LLM lokal `M5`; hanya `M6` mengenali pola domain serta klaim bot *trading* bodong. |
| `#254 www[.]lenteradana[.]co[.]id` (OJK) | `T` | `B` | `T` | `B` | `B` | `B` | **`T`** | Frasa *"pinjaman cepat cair"* memicu salah deteksi `M1/M3/M4` dan kekeliruan `M5`; `M6` tepat membedakan *fintech* resmi OJK. |
| `#51 euw[.]devtunnels[.]ms` (*Abused*) | `B` | `T` | `T` | `T` | `T` | `T` | `T` | Halaman hanya memuat teks uji koneksi Microsoft; menunjukkan batas alami seluruh metode teks statis terhadap infrastruktur disalahgunakan. |

*Keterangan: `B` = Berisiko, `T` = Tidak Berisiko.*

---

## 4.3 Efisiensi Pemrosesan, Analisis Pendukung, dan Portal Web

### 4.3.1 Waktu Pemrosesan, Sumber Daya, dan Estimasi Biaya API

Keempat metode ringan (`M1`–`M4`) telah dijalankan penuh pada **seluruh 29.883 konten unik**, sedangkan `M5` dan `M6` dijalankan pada **300 situs *Silver Standard*** (plus 50 uji kestabilan) lalu diproyeksikan linear ke 29.883 situs. Guna menjaga kejelasan antara data aktual dan proyeksi, Tabel 4.8 dan Gambar 4.4 memisahkan kedua jenis pengukuran tersebut secara eksplisit.

**Tabel 4.8 Waktu Pemrosesan Aktual (`M1`–`M4`) dan Proyeksi Linear (`M5`–`M6`)**

| Metode | Jenis Pengukuran | 100 | 1.000 | 10.000 | 29.883 Situs (Laju) |
| --- | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | Aktual Penuh | 0,25 dtk | 0,82 dtk | 6,89 dtk | **20,12 dtk** (1.485,5/dtk) |
| `M2` SBERT + K-Means | Aktual Penuh | 0,34 dtk | 2,30 dtk | 21,25 dtk | **63,47 dtk** (470,8/dtk) |
| `M3` TF-IDF + Cosine | Aktual Penuh | **0,09 dtk** | **0,63 dtk** | **6,42 dtk** | **18,37 dtk** (1.626,7/dtk) |
| `M4` SBERT + Cosine | Aktual Penuh | 0,22 dtk | 2,14 dtk | 21,04 dtk | **62,87 dtk** (475,3/dtk) |
| `M5` LLM Lokal Qwen3 4B | Proyeksi (300) | 420,8 dtk | 4.207,7 dtk | 42.077 dtk | **34,93 jam** (0,238/dtk) |
| `M6` LLM *Cloud* Gemini 3.1 | Proyeksi (300) | 27,9 dtk | 278,9 dtk | 2.789,0 dtk | **2,32 jam** (3,585/dtk) |

![Gambar 4.4 Waktu Pemrosesan Aktual (M1-M4) dan Proyeksi Linear (M5-M6)](../Gambar/v5/gambar_v5_4_5_skalabilitas_waktu.png)

*Gambar 4.4 Waktu Pemrosesan Aktual (M1-M4) dan Proyeksi Linear (M5-M6)*

Pemakaian RAM proses, puncak VRAM GPU RTX 3050, kepatuhan format JSON, serta estimasi biaya API disajikan pada Tabel 4.9 dan kurva *trade-off* pada Gambar 4.5. Perhitungan biaya API `M6` mengacu pada halaman tarif resmi *Standard Paid Tier* Google AI Studio (`https://ai.google.dev/gemini-api/docs/pricing`, diakses 30 Desember 2026) bagi `gemini-3.1-flash-lite` sebesar **USD 0,25 per 1 juta token masukan** dan **USD 1,50 per 1 juta token keluaran** (berdasarkan rata-rata terukur `512,1` token masukan dan `79,7` token keluaran per situs), dengan konversi indikatif rupiah memakai asumsi kurs **Rp16.000 per USD**. Untuk lima metode lokal (`M1`–`M5`), dicantumkan **biaya API Rp0** dengan catatan biaya listrik dan perangkat keras tidak diperhitungkan.

**Tabel 4.9 Konsumsi RAM, VRAM, Kepatuhan JSON, dan Estimasi Biaya API**

| Metode | RAM (MB) | Puncak VRAM | Valid JSON | Biaya API / 1.000 | Proyeksi 29.883 |
| --- | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 2.023,3 | 0 MiB (CPU) | 100,00% | Rp0 (lokal) | Rp0 (lokal) |
| `M2` SBERT + K-Means | 2.022,3 | 977 MiB | 100,00% | Rp0 (lokal) | Rp0 (lokal) |
| `M3` TF-IDF + Cosine | 2.135,3 | 0 MiB (CPU) | 100,00% | Rp0 (lokal) | Rp0 (lokal) |
| `M4` SBERT + Cosine | 2.158,7 | 977 MiB | 100,00% | Rp0 (lokal) | Rp0 (lokal) |
| `M5` LLM Lokal Qwen3 4B | 1.755,8 | 2.347 MiB | 99,67% | Rp0 (lokal) | Rp0 (lokal) |
| `M6` LLM *Cloud* Gemini 3.1 | 366,9 | 0 MiB (API) | **100,00%** | USD 0,2476 (~Rp3.960) | USD 7,40 (~Rp118.400) |

*Sumber tarif M6: Google AI Studio Standard Paid Tier (`ai.google.dev/gemini-api/docs/pricing`, diakses 30 Desember 2026); nilai rupiah memakai asumsi kurs Rp16.000/USD.*

![Gambar 4.5 Trade-Off Kecepatan Komputasi melawan F1-Score Risiko (M1-M6)](../Gambar/v5/gambar_v5_4_6_tradeoff_kecepatan.png)

*Gambar 4.5 Trade-Off Kecepatan Komputasi melawan F1-Score Risiko (M1-M6)*

Tabel 4.8 dan Tabel 4.9 memperlihatkan pertimbangan rekayasa yang lugas: `M3` menjadi metode tercepat dengan menuntaskan seluruh 29.883 konten unik dalam **18,37 detik** di CPU tanpa GPU, disusul `M1` (20,12 detik), `M4` (62,87 detik, VRAM 977 MiB), dan `M2` (63,47 detik). Sementara itu, `M6` menghasilkan kepatuhan JSON 100,00% (`300/300`) dengan proyeksi waktu penuh **2,32 jam** dan estimasi biaya API sekitar **USD 7,40 (~Rp118.400)** (deduplikasi SHA-256 terhadap 2.082 situs duplikat menghemat estimasi biaya API sekitar **USD 0,52** atau ~Rp8.300). Di sisi lain, `M5` berjalan stabil secara lokal pada GPU 4 GB (`2.347 MiB` puncak, median 4,03 detik/situs, biaya API Rp0), tetapi memerlukan proyeksi **34,93 jam** bila memproses seluruh 29.883 situs secara berurutan.

### 4.3.2 Analisis Pendukung: Struktur Internal (29.883) dan Simulasi Hibrida

Pada skala penuh **29.883 konten unik**, proporsi hasil kategorisasi empat metode lokal ialah: `M1` mengelompokkan `17.048` situs (`57,05%`) ke Cluster 1 dan `12.835` (`42,95%`) ke Cluster 0; `M2` mengelompokkan `7.704` (`25,78%`) ke Cluster 1 dan `22.179` (`74,22%`) ke Cluster 0; `M3` melabeli `18.459` (`61,77%`) sebagai `Berisiko` dan `11.424` (`38,23%`) sebagai `Tidak Berisiko`; serta `M4` melabeli `21.540` (`72,08%`) sebagai `Berisiko` dan `8.343` (`27,92%`) sebagai `Tidak Berisiko`. Pengukuran metrik internal *Silhouette* [67], DBI [68], CHI, dan stabilitas 5-*seed* ARI [69] disajikan pada Tabel 4.10 dan dibandingkan terhadap ARI eksternal pada Gambar 4.6.

**Tabel 4.10 Kualitas Struktur Internal pada 29.883 Konten Unik (`M1`–`M4`)**

| Metode | Prop. Kelas 1 | Stabilitas 5-*Seed* | Sil. SBERT | DBI SBERT | CHI SBERT | Sil. TF-IDF | DBI TF-IDF |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 57,05% | 0,4928 | 0,0516 | 6,999 | 599,5 | **0,1473** | **3,075** |
| `M2` SBERT + K-Means | 25,78% | 0,7560 | **0,0790** | **3,473** | **1.742,4** | 0,0693 | 5,549 |
| `M3` TF-IDF + Cosine | 61,77% | **1,0000** | 0,0435 | 7,495 | 502,3 | 0,0350 | 5,796 |
| `M4` SBERT + Cosine | 72,08% | **1,0000** | 0,0730 | 5,628 | 764,0 | 0,0058 | 7,861 |

![Gambar 4.6 Struktur Internal dan ARI Eksternal (N = 300)](../Gambar/v5/gambar_v5_4_1_internal_vs_eksternal.png)

*Gambar 4.6 Struktur Internal dan ARI Eksternal (N = 300)*

Berbeda dari Tabel 4.10 yang mengukur *Silhouette* pada seluruh 29.883 dokumen (`M2` `0,0790` dan `M4` `0,0730`), Gambar 4.6 menghitung *Silhouette Score* seluruh enam metode pada himpunan uji yang sama (`N = 300`, ruang vektor SBERT 384-d) agar `M5` dan `M6` dapat dibandingkan pada sumbu setara. Hasil pada Gambar 4.6 memperlihatkan bahwa *Silhouette Score* yang lebih tinggi (`M4` `0,0565` dan `M2` `0,0473`) tidak otomatis menghasilkan kesesuaian kategori risiko yang tinggi (`ARI` eksternal `0,0650` dan `0,1227`), sedangkan `M6` mencatat `ARI` eksternal `0,4250` dengan *Silhouette* `0,0393`. Dengan demikian, metrik internal sebaiknya diperlakukan sebagai indikator pendukung, bukan pengganti evaluasi acuan eksternal.

Sebagai simulasi ringkas alur dua tahap (*two-stage hybrid*) untuk mengurangi beban pemrosesan LLM, Tabel 4.11 merangkum skenario penyaringan awal memakai `M3` atau `M4` sebelum kandidat berisiko diteruskan ke `M6` atau `M5`.

**Tabel 4.11 Simulasi Ringkas Alur Hibrida Dua Tahap (`N = 300`)**

| Skenario Hibrida | Diteruskan ke LLM | Pengurangan Dokumen LLM | Accuracy (%) | Prec. (%) | Rec. (%) | F1 Risiko (%) |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| `M4` -> `M6` (SBERT + Gemini) | 209 / 300 | **30,3%** | **80,33%** | 93,33% | **65,33%** | **76,86%** |
| `M3` -> `M6` (TF-IDF + Gemini) | 153 / 300 | **49,0%** | 75,67% | **94,25%** | 54,67% | 69,20% |
| `M4` -> `M5` (SBERT + Qwen3) | 209 / 300 | **30,3%** | 73,67% | 89,01% | 54,00% | 67,22% |

Skenario `M4 -> M6` mengurangi jumlah dokumen yang diteruskan ke `M6` sebesar **30,3%** dengan penurunan akurasi moderat dari `82,67%` menjadi `80,33%` (penurunan *Recall* dari `70,00%` menjadi `65,33%`), sedangkan `M3 -> M6` mengurangi dokumen ke LLM sebesar **49,0%** pada CPU namun dengan tambahan situs berisiko yang terlewat (`Recall = 54,67%`). Perlu dicatat bahwa persentase pengurangan tersebut mengukur **jumlah dokumen yang diteruskan**, bukan penghematan biaya token aktual secara eksak karena panjang token setiap situs berbeda-beda.

### 4.3.3 Analisis Kesalahan, Keterbatasan, dan Rekomendasi Pemilihan Metode

Audit pada 52 ketidakcocokan tersisa `M6` (`45` *False Negative* dan `7` *False Positive*) memberikan dua catatan penting:
1. **Keterbatasan Teks Statis (45 *False Negative* `M6`):** Label acuan mencerminkan reputasi domain dari sumber eksternal, sedangkan metode menilai teks halaman pada saat pengambilan data. Sebanyak 40 dari 45 kasus berasal dari `hagezi_tif` (28 situs) dan `phishing_database` (12 situs), berupa domain kedaluwarsa (`#22 accountreviewoffice[.]info`), peladen resmi yang sempat terinfeksi tanpa mengubah teks halaman (`#46 balneariodelugo[.]com`, `#65 trungtamnguyenkim[.]com[.]vn`), serta layanan sah yang disalahgunakan. Pada situs `#51` (`euw[.]devtunnels[.]ms`), cuplikan yang tersedia hanya menampilkan halaman uji koneksi dan keenam metode menghasilkan label `Tidak Berisiko`. Perbedaan dengan label acuan dapat terjadi ketika indikasi penyalahgunaan layanan tidak terlihat pada teks statis saat pengambilan data.
2. **Wilayah Abu-Abu antara Konten dan Acuan Eksternal (7 *False Positive* `M6`):** Ketujuh situs (`#11 notitimba[.]com`, `#31 xosodaiphat[.]com`, `#56 ebayi[.]org`, `#58 www[.]callbomberz[.]in`, `#68 m[.]tubidy[.]llc`, `#165 www[.]5movierulz[.]training`, `#281 www[.]semprot[.]com`) memuat konten terkait lotere, layanan *call bombing*, unduhan media tanpa lisensi, atau forum dewasa/judi regional, tetapi tidak tercatat dalam tujuh daftar blokir maupun VirusTotal. Perbedaan ini mencerminkan adanya wilayah abu-abu antara definisi indikasi risiko dari isi teks dan cakupan reputasi sumber eksternal, sehingga tidak dapat disimpulkan secara sepihak bahwa seluruh kesalahan berasal dari satu sisi semata.

Secara ringkas, lima keterbatasan penelitian yang perlu menjadi pertimbangan saat menafsirkan hasil ialah: (1) *Silver Standard* adalah acuan proksi berbasis konsensus pihak ketiga dan tetap memiliki kemungkinan kesalahan label maupun ketertinggalan daftar blokir; (2) batas bawaan **`max_seq_length = 128` token pada SBERT** memotong `296/300` (`98,7%`) teks masukan pada `M2` dan `M4`, sedangkan metode lain membaca hingga 1.500 karakter; (3) *crawler* Go mengambil HTML statis tanpa mengeksekusi JavaScript; (4) kecepatan `M5` dan `M6` pada 29.883 situs merupakan proyeksi linear dari 300 situs pada perangkat keras uji; serta (5) hasil evaluasi berlaku pada karakteristik dataset dan sampel pengujian penelitian ini.

Guna menjawab secara menyeluruh posisi, kelebihan, kekurangan, serta peran spesifik ketiga algoritma utama berdasarkan rata-rata performa hasil pengujian aktual, Tabel 4.12 menyajikan sintesis komparatif lintas tiga paradigma, diikuti matriks rekomendasi pemilihan metode spesifik pada Tabel 4.13.

**Tabel 4.12 Rata-Rata Performa, Kelebihan, Kekurangan, dan Peran Tiga Algoritma**

| Algoritma (Metode) | Rata-Rata Metrik (`N = 300`) & Waktu | Kelebihan & Tugas Spesifik | Kekurangan & Saran Perbaikan |
| --- | :-: | --- | --- |
| ***Clustering*** (`M1`, `M2`) | Acc `64,67%`, Prec `75,14%`, Rec `49,00%`, Spec `80,34%`, F1 `57,88%`, Waktu `41,80 dtk` (aktual) | **Tanpa deskripsi kelas/*prompt***; *Specificity* (`80,34%`) dan *Silhouette* penuh (`M2` `0,0790`) unggul atas *Cosine*. **Tugas:** eksplorasi tema awal korpus mentah tak berlabel. | Akurasi dan *Recall* terendah karena mengelompokkan bahasa/gaya tulis [15], [41] serta peka *seed* [69]. **Saran:** gunakan $k > 2$ untuk pemetaan topik, bukan penentu risiko final. |
| ***Cosine Similarity*** (`M3`, `M4`) | Acc `65,67%`, Prec `63,65%`, **Rec `76,00%`**, Spec `55,33%`, F1 `68,87%`, **Waktu `40,62 dtk`** (`M3` `18,37 dtk`) | **Tercepat di korpus penuh**, deterministik (`1,00`), biaya API Rp0, dan ***Recall* rata-rata tertinggi (`76,00%`; `M4` `82,67%`)**. **Tugas:** penyaring awal cepat (*high-recall pre-filter*) skala besar. | Banyak salah tanda (*Specificity* `55,33%`) karena mencocokkan kemiripan vektor tanpa menalar konteks [18]. **Saran:** lakukan kalibrasi ambang skor kosinus atau hubungkan ke LLM (hibrida). |
| ***Large Language Model*** (`M5`, `M6`) | **Acc `78,50%`**, **Prec `91,50%`**, Rec `62,67%`, **Spec `94,33%`**, **F1 `74,23%`**, Waktu `2,32–34,93 jam` (proyeksi) | **Accuracy, Precision, Specificity, & F1 tertinggi**, membedakan situs resmi vs pelaku risiko, serta menghasilkan JSON + alasan audit. **Tugas:** verifikasi & kategorisasi utama *Data Warehouse*. | Waktu proses jauh lebih lambat, butuh VRAM 4 GB (lokal) atau biaya API ~USD 7,40 (*cloud*), serta masih melewatkan situs tanpa sinyal teks statis. **Saran:** kombinasikan SHA-256 + pra-saring *Cosine*. |

Tabel 4.12 memperlihatkan bahwa ketiga algoritma memiliki peran yang saling melengkapi: *Clustering* unggul untuk pemetaan awal korpus tanpa definisi kelas, *Cosine Similarity* unggul pada kecepatan dan *Recall* tertinggi sebagai penyaring awal, sedangkan *Large Language Model* unggul pada ketepatan menyeluruh, *Precision*, dan *Specificity* sebagai penentu kategori utama beserta penjelasannya.

**Tabel 4.13 Rekomendasi Pemilihan Metode Kategorisasi untuk *Data Warehouse***

| Prioritas Kebutuhan | Metode Disarankan | Keunggulan Utama | Batasan yang Perlu Diantisipasi |
| --- | --- | --- | --- |
| **Ketepatan kategorisasi tertinggi** | **`M6` Gemini 3.1 Flash-Lite** | Akurasi `82,67%`, F1 `80,15%`, menekan *false positive* menjadi 7 situs, valid JSON 100%, ada alasan. | 45 dari 150 situs berlabel Berisiko terlewat (sebagai pembanding, `M4` menemukan 124 situs berisiko tetapi memberi 85 salah tanda), estimasi biaya API ~USD 7,40 per 29.883 situs, dan bergantung pada layanan *cloud*. |
| **Kecepatan pemrosesan korpus penuh di CPU** | **`M3` TF-IDF + Cosine** | Tercepat pada korpus penuh (`18,37 dtk` untuk 29.883 situs), akurasi `68,33%`, biaya API Rp0. | Jumlah *false positive* lebih tinggi (`49` situs) pada halaman komersial umum. |
| **Pemrosesan LLM lokal tanpa biaya API eksternal** | **`M5` Ollama Qwen3 4B** | Akurasi `74,33%`, *Precision* `89,25%`, berjalan pada GPU 4 GB VRAM (puncak `2.347 MiB`), biaya API Rp0. | Waktu proses lambat (~4,0 dtk/situs; proyeksi 34,93 jam) dan *Recall* lebih konservatif (`55,33%`). |
| **Eksplorasi awal korpus tanpa deskripsi kelas** | **`M2` SBERT + K-Means** | *Precision* keseluruhan kelas Berisiko tinggi (`87,32%`), tuntas 63,47 detik untuk 29.883 situs. | Butuh penamaan klaster (`dev_100`), peka inisialisasi *seed*, dan *Recall* rendah (`41,33%`). |

### 4.3.4 Implementasi Portal Web dan Pengujian *Black-Box*

Sebagai bukti implementasi pada fase *Deployment*, alur inspeksi 1 URL dengan pilihan langsung seluruh enam metode riset (`M1`–`M6`) serta tampilan statistik *Data Warehouse* diwujudkan ke dalam portal web Next.js (`http://localhost:3005`, Gambar 4.7). Pengujian *Black-Box* terhadap delapan skenario fungsional dan keamanan dasar menunjukkan seluruh skenario berjalan sesuai ekspektasi (`8/8` lulus) seperti dicatat pada Tabel 4.14.

![Gambar 4.7 Antarmuka Portal Web Interaktif Inspeksi Tautan dan Data Warehouse](../Gambar/v5/gambar_v5_4_7_portal_web.png)

*Gambar 4.7 Antarmuka Portal Web Interaktif Inspeksi Tautan dan Data Warehouse*

**Tabel 4.14 Hasil Pengujian *Black-Box* Portal Web Next.js (`http://localhost:3005`)**

| Kode | Skenario Pengujian | Masukan / Endpoint | Ekspektasi | Hasil Aktual | Status |
| :-: | --- | --- | --- | --- | :-: |
| `BB-01` | Halaman utama portal | `GET /` | HTTP 200 memuat antarmuka | HTTP 200 (43 ms) memuat UI Next.js | **Lulus** |
| `BB-02` | Statistik *Data Warehouse* | `GET /api/statistik` | HTTP 200 JSON statistik DW | HTTP 200 (1.728 ms) live PostgreSQL | **Lulus** |
| `BB-03` | Eksplorasi basis data | `GET /api/database?batas=5` | HTTP 200 daftar hasil DB | HTTP 200 (281 ms) memuat tabel | **Lulus** |
| `BB-04` | Modul antarmuka evaluasi | `GET /api/gold-standard` | HTTP 200 antarmuka aman | HTTP 200 (233 ms) *defanged* aktif | **Lulus** |
| `BB-05` | Uji negatif URL kosong | `POST /api/analisis-url` (`""`) | HTTP 400 tolak masukan | HTTP 400 (11 ms): URL wajib diisi | **Lulus** |
| `BB-06` | Uji negatif format domain | `POST` (`"bukan-url-valid!!!"`) | HTTP 400 tolak format salah | HTTP 400 (7 ms): Domain tidak valid | **Lulus** |
| `BB-07` | Anti-SSRF *loopback* | `POST` (`http://127.0.0.1:5433`) | HTTP 400 blokir IP lokal | HTTP 400 (3 ms): Alamat lokal ditolak | **Lulus** |
| `BB-08` | Anti-SSRF *cloud metadata* | `POST` (`http://169.254.169.254/...`) | HTTP 400 blokir IP privat | HTTP 400 (2 ms): Alamat privat ditolak | **Lulus** |

---

# BAB V: PENUTUP

## 5.1 Kesimpulan

Pengolahan data menghasilkan 29.883 konten unik. Ketepatan keenam metode diukur pada 300 situs *Silver Standard*, dengan 150 situs per kelas. Waktu pemrosesan seluruh korpus diukur langsung untuk `M1`–`M4` dan diproyeksikan dari pengujian 300 situs untuk `M5`–`M6`. Berdasarkan hasil tersebut, diperoleh tiga kesimpulan yang menjawab langsung rumusan masalah penelitian:

1. **Implementasi Akuisisi Data, Deduplikasi SHA-256, dan *Data Warehouse Star Schema*:** Alur pengumpulan data paralel berbahasa Go dan ETL Python menuju *Data Warehouse Star Schema* PostgreSQL 16 berhasil menghimpun 107.830 rekaman mentah (101.109 situs unik) dan menyaringnya menjadi *Data Mart* berisi 31.965 situs aktif minimal 20 kata. Penerapan sidik jari kriptografis SHA-256 pada isi konten teks menandai 2.082 duplikat lintas domain (pengurangan beban sebesar 6,51%) sehingga terbentuk 29.883 konten unik siap diolah.
2. **Perbandingan Ketepatan Kategorisasi Tanpa Pelatihan Terawasi Khusus:** Pada pengujian 300 situs *Silver Standard*, **`M6` (*Gemini 3.1 Flash-Lite*)** menghasilkan ketepatan tertinggi dengan *Accuracy* **82,67%** dan *F1-Score* kelas Berisiko **80,15%**, lebih tinggi secara signifikan dibandingkan dengan masing-masing dari lima metode lain berdasarkan uji *McNemar* eksak dua sisi dengan koreksi Holm pada taraf 5%. Dibandingkan `M3` (*TF-IDF Cosine*), dari selisih bersih 43 prediksi benar (`248` vs `205`), sebanyak 42 berasal dari berkurangnya kesalahan penandaan situs tidak berisiko (*false positive*), yaitu **7 situs dibandingkan 49 situs** (berkurang 85,7%). `M6` masih melewatkan 45 dari 150 situs berlabel Berisiko sehingga hasilnya sesuai untuk pengayaan data dan peninjauan awal, berlaku dalam batasan karakteristik dataset, masukan teks statis, serta acuan *Silver Standard* penelitian ini.
3. **Perbandingan Efisiensi Pemrosesan dan Implementasi Portal Web:** Pada pengukuran penuh 29.883 dokumen unik, **`M3` (*TF-IDF Cosine*)** menjadi metode tercepat dengan waktu **18,37 detik** di CPU tanpa GPU (biaya API Rp0, akurasi 68,33%). **`M5` (*Ollama Qwen3 4B*)** menunjukkan bahwa LLM dapat dijalankan secara lokal pada GPU 4 GB VRAM (puncak 2.347 MiB, biaya API Rp0, akurasi 74,33%) dengan proyeksi waktu penuh 34,93 jam, sedangkan `M6` memiliki proyeksi waktu 2,32 jam dengan estimasi biaya API sekitar USD 7,40 (~Rp118.400). Dengan demikian, `M6` sesuai diprioritaskan ketika ketepatan menjadi tujuan utama, `M3` ketika kecepatan pemrosesan di CPU menjadi prioritas, dan `M5` ketika dibutuhkan pemrosesan LLM secara lokal. Seluruh alur pemeriksaan satu URL dan statistik *Data Warehouse* telah diterapkan pada portal web Next.js yang lulus seluruh delapan skenario uji *Black-Box*.

---

## 5.2 Saran

Berdasarkan keterbatasan yang ditemukan selama penelitian, tiga arah pengembangan lanjutan yang disarankan adalah:

1. **Peningkatan Kualitas Acuan Evaluasi:** Penelitian selanjutnya dapat melengkapi *Silver Standard* berbasis konsensus eksternal dengan verifikasi independen lintas penilai (*multi-annotator*) agar kasus wilayah abu-abu antara indikasi konten dan daftar blokir dapat diukur lebih akurat.
2. **Pengujian Berkelanjutan, Perenderan Dinamis, dan Pengelolaan Panjang Token:** Pengujian sebaiknya dikembangkan pada aliran data situs baru secara berkala dengan menambahkan perenderan *headless browser* ringan untuk halaman JavaScript dinamis serta penyesuaian potongan teks atau model *embedding* berbatas token lebih panjang guna mengatasi pemotongan 128 token pada SBERT.
3. **Pengembangan Alur Hibrida dengan Pengendalian *False Negative*:** Pendekatan hibrida dua tahap (*Cosine Similarity* menuju LLM) dapat disempurnakan melalui penyetelan ambang batas skor kosinus serta pengukuran konsumsi token aktual per dokumen agar pengurangan beban pemrosesan LLM tetap menjaga jumlah situs berisiko yang terlewat seminimal mungkin.

---

# DAFTAR PUSTAKA

[1] H. Jatnika, A. Waluyo, and A. Azis, "A Comparative Study on Data Collection Methods: Investigating Optimal Datasets for Data Mining Analysis," *Journal of Applied Data Sciences*, vol. 5, no. 1, pp. 16–23, 2024, doi: 10.47738/jads.v5i1.148.

[2] K. Djunaidi, D. T. Kusuma, R. F. Ningrum, P. C. Siswipraptini, and D. F. Murad, "Big Data Analytics of Knowledge and Skill Sets for Web Development Using Latent Dirichlet Allocation and Clustering Analysis," *International Journal of Advanced Computer Science and Applications*, vol. 16, no. 1, 2025, doi: 10.14569/IJACSA.2025.0160123.

[3] A. Safi and S. Singh, "A systematic literature review on phishing website detection techniques," *Journal of King Saud University - Computer and Information Sciences*, vol. 35, no. 2, pp. 590–611, 2023, doi: 10.1016/j.jksuci.2023.01.004.

[4] R. Zieni, L. Massari, and M. C. Calzarossa, "Phishing or Not Phishing? A Survey on the Detection of Phishing Websites," *IEEE Access*, vol. 11, pp. 18499–18519, 2023, doi: 10.1109/ACCESS.2023.3247135.

[5] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Terhubung, Tumbuh, Terjaga untuk Transformasi Digital Indonesia: Laporan Tahunan Kementerian Komdigi 2025*, Jakarta, 2025.

[6] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Perkuat Pemberantasan Aktivitas Keuangan Ilegal, 23 Pergadaian Ilegal Dihentikan*, No. SP 20/STPASTI/XI/2026, Jakarta, Des. 2026.

[7] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Judi Online Kejahatan Transnasional, Meutya Hafid: Pemerintah Tidak Akan Berhenti Putus Akses*, Portal Resmi Kementerian Komdigi, Jakarta, 1 Okt. 2026.

[8] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Dua Tahun Komdigi, Meutya Hafid: Perang Judi Online Tak Cukup Hapus Konten*, Portal Resmi Kementerian Komdigi, Jakarta, 8 Okt. 2026.

[9] Kamdan, M. P. Anugrah, M. J. Almutaali, R. Ramdani, and I. L. Kharisma, "Performance Analysis of IndoBERT for Detection of Online Gambling Promotion in YouTube Comments," *Engineering Proceedings*, vol. 107, no. 1, art. 66, 2025, doi: 10.3390/engproc2025107066.

[10] R. Ahmad, S. Terzis, and K. Renaud, "Getting users to click: a content analysis of phishers' tactics and techniques in mobile instant messaging phishing," *Information and Computer Security*, vol. 32, no. 4, pp. 420–435, 2024, doi: 10.1108/ICS-11-2023-0206.

[11] K. L. Chiew, K. S. C. Yong, and C. L. Tan, "A survey of phishing attacks: Their types, vectors and technical approaches," *Expert Systems with Applications*, vol. 106, pp. 1–20, 2018, doi: 10.1016/j.eswa.2018.03.050.

[12] M. Aljabri et al., "Detecting Malicious URLs Using Machine Learning Techniques: Review and Research Directions," *IEEE Access*, vol. 10, pp. 121395–121417, 2022, doi: 10.1109/ACCESS.2022.3222307.

[13] R. Artstein and M. Poesio, "Inter-Coder Agreement for Computational Linguistics," *Computational Linguistics*, vol. 34, no. 4, pp. 555–596, 2008, doi: 10.1162/coli.07-034-R2.

[14] S. Bozzolan, S. Calzavara, and L. Cazzaro, "LLM-Based Website Classification for Targeted Web Measurements," *arXiv preprint arXiv:2510.08101*, 2025.

[15] D. Sculley, "Web-Scale K-Means Clustering," in *Proceedings of the 19th International Conference on World Wide Web (WWW)*, pp. 1177–1178, 2010, doi: 10.1145/1772690.1772862.

[16] Y. Asri, D. Kuswardani, E. Yosrita, and F. H. Wullur, "Clusterization of customer energy usage to detect power shrinkage in an effort to increase the efficiency of electric energy consumption," *Indonesian Journal of Electrical Engineering and Computer Science*, vol. 22, no. 1, pp. 10–17, Apr. 2021, doi: 10.11591/ijeecs.v22.i1.pp10-17.

[17] R. N. Aziza, E. Yosrita, R. F. Ningrum, T. S. Ardanti, and S. R. Arafaizin, "Pembangunan Aplikasi dan Klasifikasi Pertanyaan Chatbot Informasi Akademik Menggunakan Metode Cosine Similarity dan Naïve Bayes," *KILAT*, vol. 12, no. 2, pp. 169–180, 2023, doi: 10.33322/kilat.v12i2.1921.

[18] P. C. Siswipraptini, M. I. Wafit, and K. Djunaidi, "Klasifikasi Pekerjaan Bidang Teknologi Informasi Menggunakan Algoritma Cosine Similarity," *KILAT*, vol. 12, no. 1, pp. 38–48, 2023, doi: 10.33322/kilat.v12i1.2001.

[19] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 3980–3990, 2019, doi: 10.18653/v1/D19-1410.

[20] N. Reimers and I. Gurevych, "Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation," in *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 4512–4525, 2020, doi: 10.18653/v1/2020.emnlp-main.365.

[21] A. Vaswani et al., "Attention Is All You Need," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017.

[22] W. Yin, J. Hay, and D. Roth, "Benchmarking Zero-shot Text Classification: Datasets, Evaluation and Entailment Approach," in *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 3912–3921, 2019, doi: 10.18653/v1/D19-1404.

[23] T. B. Brown et al., "Language Models are Few-Shot Learners," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 33, pp. 1877–1901, 2020.

[24] W. X. Zhao et al., "A Survey of Large Language Models," *Frontiers of Computer Science*, vol. 20, no. 12, art. 2012627, 2026, doi: 10.1007/s11704-026-60308-3.

[25] A. S. N. Chairat, R. Rizal, and H. Himawan, "Comparative Sentiment Analysis of YouTube Comments on Indonesia's Electric Vehicle Incentive Policy Using TF-IDF and IndoBERTweet Models," *Jurnal Teknik Informatika (JUTIF)*, vol. 6, no. 6, pp. 5988–6002, Dec. 2025, doi: 10.52436/1.jutif.2025.6.6.5499.

[26] Y. Asri, D. Kuswardani, W. N. Suliyanti, Y. O. Manullang, and A. R. Ansyari, "Sentiment analysis based on Indonesian language lexicon and IndoBERT on user reviews PLN mobile application," *Indonesian Journal of Electrical Engineering and Computer Science*, vol. 38, no. 1, pp. 677–688, 2025, doi: 10.11591/ijeecs.v38.i1.pp677-688.

[27] Gemini Team, Google, "Gemini 1.5: Unlocking Multimodal Understanding Across Millions of Tokens of Context," *arXiv preprint arXiv:2403.05530*, 2024.

[28] A. Yang et al., "Qwen3 Technical Report," *arXiv preprint arXiv:2505.09388*, 2025, doi: 10.48550/arXiv.2505.09388.

[29] M. X. Liu, F. Liu, A. J. Fiannaca, T. Koo, and L. Dixon, "'We Need Structured Output': Towards User-centered Constraints on Large Language Model Output," in *Extended Abstracts of the CHI Conference on Human Factors in Computing Systems (CHI EA)*, pp. 1–9, 2024, doi: 10.1145/3613905.3650756.

[30] B. T. Willard and R. Louf, "Efficient Guided Generation for Large Language Models," *arXiv preprint arXiv:2307.09702*, 2023.

[31] A. Ratner, S. H. Bach, H. Ehrenberg, J. Fries, S. Wu, and C. Ré, "Snorkel: Rapid Training Data Creation with Weak Supervision," *Proceedings of the VLDB Endowment*, vol. 11, no. 3, pp. 269–282, 2017, doi: 10.14778/3157794.3157797.

[32] V. Le Pochat, T. Van Goethem, S. Tajalizadehkhoob, M. Korczyński, and W. Joosen, "Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation," in *Proceedings of the Network and Distributed System Security Symposium (NDSS)*, 2019, doi: 10.14722/ndss.2019.23386.

[33] P. Peng, L. Yang, L. Song, and G. Wang, "Opening the Blackbox of VirusTotal: Analyzing Online Phishing Scan Engines," in *Proceedings of the Internet Measurement Conference (IMC)*, 2019, doi: 10.1145/3355369.3355585.

[34] S. Zhu, J. Shi, L. Yang, B. Qin, Z. Zhang, L. Song, and G. Wang, "Measuring and Modeling the Label Dynamics of Online Anti-Malware Engines," in *Proceedings of the 29th USENIX Security Symposium*, 2020.

[35] C. Schröer, F. Kruse, and J. M. Gómez, "A Systematic Literature Review on Applying CRISP-DM Process Model," *Procedia Computer Science*, vol. 181, pp. 526–534, 2021, doi: 10.1016/j.procs.2021.01.199.

[36] J. Brzozowska, J. Pizoń, G. Baytikenova, A. Gola, A. Zakimova, and K. Piotrowska, "Data Engineering in CRISP-DM Process Production Data – Case Study," *Applied Computer Science*, vol. 19, no. 3, pp. 83–95, 2023, doi: 10.35784/acs-2023-26.

[37] National Institute of Standards and Technology (NIST), *Secure Hash Standard (SHS)*, Federal Information Processing Standards Publication FIPS PUB 180-4, U.S. Department of Commerce, Gaithersburg, MD, USA, Aug. 2015, doi: 10.6028/NIST.FIPS.180-4.

[38] M. Grandini, E. Bagli, and G. Visani, "Metrics for Multi-Class Classification: an Overview," *arXiv preprint arXiv:2008.05756*, 2020, doi: 10.48550/arXiv.2008.05756.

[39] O. Rainio, J. Teuho, and R. Klén, "Evaluation metrics and statistical tests for machine learning," *Scientific Reports*, vol. 14, no. 1, art. 6086, 2024, doi: 10.1038/s41598-024-56706-x.

[40] A. Aljofey et al., "An effective detection approach for phishing websites using URL and HTML features," *Scientific Reports*, vol. 12, no. 1, art. 8842, 2022, doi: 10.1038/s41598-022-10841-5.

[41] Y. Chen, R. Zheng, A. Zhou, S. Liao, and L. Liu, "Automatic Detection of Pornographic and Gambling Websites Based on Visual and Textual Content Using a Decision Mechanism," *Sensors*, vol. 20, no. 14, art. 3989, 2020, doi: 10.3390/s20143989.

[42] C. Wang, M. Zhang, F. Shi, P. Xue, and Y. Li, "A Hybrid Multimodal Data Fusion-Based Method for Identifying Gambling Websites," *Electronics*, vol. 11, no. 16, art. 2489, 2022, doi: 10.3390/electronics11162489.

[43] F. Rashid, N. Ranaweera, B. Doyle, and S. Seneviratne, "LLMs are One-Shot URL Classifiers and Explainers," *arXiv preprint arXiv:2409.14306*, 2024.

[44] F. S. Trad and A. Chehab, "Prompt Engineering or Fine-Tuning? A Case Study on Phishing Detection with Large Language Models," *Machine Learning and Knowledge Extraction*, vol. 6, no. 1, pp. 367–384, 2024, doi: 10.3390/make6010018.

[45] H. Wang and B. Hooi, "Automated Phishing Detection Using URLs and Webpages," *arXiv preprint arXiv:2408.01667*, 2024.

[46] W. Li, S. Manickam, Y.-W. Chong, and S. Karuppayah, "PhishDebate: An LLM-Based Multi-Agent Framework for Phishing Website Detection," in *Proc. 2025 IEEE Int. Conf. Big Data (BigData)*, pp. 6606–6615, 2025, doi: 10.1109/BigData66926.2025.11401440.

[47] G. Goldenits, P. Koenig, S. Raubitzek, and A. Ekelhart, "Small Language Models for Phishing Website Detection: Cost, Performance, and Privacy Trade-Offs," *arXiv preprint arXiv:2511.15434*, 2025.

[48] Y. Asri, W. N. Suliyanti, D. Kuswardani, and M. Fajri, "Pelabelan Otomatis Lexicon Vader dan Klasifikasi Naive Bayes dalam Menganalisis Sentimen Data Ulasan PLN Mobile," *PETIR: Jurnal Pengkajian dan Penerapan Teknik Informatika*, vol. 15, no. 2, pp. 264–275, 2022, doi: 10.33322/petir.v15i2.1733.

[49] A. Afandi, H. B. Agtriadi, Luqman, and M. N. I. Susanti, "Advanced Credit Scoring with Naive Bayes Algorithm: Improving Accuracy and Reliability in Financial Risk Assessment," *Jurnal E-Komtek (Elektro-Komputer-Teknik)*, vol. 8, no. 2, pp. 399–409, 2024, doi: 10.37339/e-komtek.v8i2.2160.

[50] B. Khan, S. Jan, W. Khan, and M. I. Chughtai, "An Overview of ETL Techniques, Tools, Processes and Evaluations in Data Warehousing," *Journal on Big Data*, vol. 6, no. 1, pp. 1–20, 2024, doi: 10.32604/jbd.2023.046223.

[51] A. Nambiar and D. Mundra, "An Overview of Data Warehouse and Data Lake in Modern Enterprise Data Management," *Big Data and Cognitive Computing*, vol. 6, no. 4, art. 132, 2022, doi: 10.3390/bdcc6040132.

[52] Republik Indonesia, *Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Nomor 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik*, Lembaran Negara Republik Indonesia Tahun 2024 Nomor 1, 2024.

[53] Republik Indonesia, *Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan*, Lembaran Negara Republik Indonesia Tahun 2023 Nomor 4, 2023.

[54] Republik Indonesia, *Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta*, Lembaran Negara Republik Indonesia Tahun 2014 Nomor 266, 2014.

[55] Republik Indonesia, *Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi*, Lembaran Negara Republik Indonesia Tahun 2008 Nomor 181, 2008.

[56] N. Sun et al., "Cyber Threat Intelligence Mining for Proactive Cybersecurity Defense: A Survey and New Perspectives," *IEEE Communications Surveys & Tutorials*, vol. 25, no. 3, pp. 1748–1774, 2023, doi: 10.1109/COMST.2023.3273282.

[57] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, "Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing," *ACM Computing Surveys*, vol. 55, no. 9, pp. 1–35, 2023, doi: 10.1145/3560815.

[58] Gemini Team, Google, "Gemini: A Family of Highly Capable Multimodal Models," *arXiv preprint arXiv:2312.11805*, 2023, doi: 10.48550/arXiv.2312.11805.

[59] Z. Shen, D. Y.-B. Wang, S. S. Mishra, Z. Xu, and Y. Teng, "SLOT: Structuring the Output of Large Language Models," in *Proc. EMNLP Industry Track*, pp. 472–491, 2025, doi: 10.18653/v1/2025.emnlp-industry.32.

[60] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, and H.-Y. Lee, "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models," *arXiv preprint arXiv:2408.02442*, 2024.

[61] X. Xu et al., "Hallucination is Inevitable: An Innate Limitation of Large Language Models," *arXiv preprint arXiv:2401.11817*, 2024.

[62] J. Zhang et al., "When LLMs Meet Cybersecurity: A Systematic Literature Review," *Cybersecurity*, vol. 8, no. 1, art. 55, 2025, doi: 10.1186/s42400-025-00361-w.

[63] P. Chapman et al., *CRISP-DM 1.0: Step-by-Step Data Mining Guide*, SPSS Inc., 2000.

[64] F. Martínez-Plumed et al., "CRISP-DM Twenty Years Later: From Data Mining Processes to Data Science Trajectories," *IEEE Transactions on Knowledge and Data Engineering*, vol. 33, no. 8, pp. 3048–3061, 2021, doi: 10.1109/TKDE.2019.2962680.

[65] B. Plank, "The 'Problem' of Human Label Variation: On Ground Truth in Data, Modeling and Evaluation," in *Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 10671–10682, 2022, doi: 10.18653/v1/2022.emnlp-main.731.

[66] E. Choo, M. Nabeel, D. Kim, R. De Silva, T. Yu, and I. M. Khalil, "A Large Scale Study and Classification of VirusTotal Reports on Phishing and Malware URLs," *Proceedings of the ACM on Measurement and Analysis of Computing Systems*, 2023, doi: 10.1145/3626790.

[67] P. J. Rousseeuw, "Silhouettes: a graphical aid to the interpretation and validation of cluster analysis," *Journal of Computational and Applied Mathematics*, vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.

[68] D. L. Davies and D. W. Bouldin, "A Cluster Separation Measure," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. PAMI-1, no. 2, pp. 224–227, 1979, doi: 10.1109/TPAMI.1979.4766909.

[69] L. Hubert and P. Arabie, "Comparing partitions," *Journal of Classification*, vol. 2, no. 1, pp. 193–218, 1985, doi: 10.1007/BF01908075.

[70] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Tindak Aktivitas Keuangan Ilegal, Penipuan Transaksi Keuangan, dan Pergadaian Ilegal*, No. SP 17/STPASTI/X/2026, Jakarta, Okt. 2026.


---
# LAMPIRAN

## LAMPIRAN A: PROTOKOL SILVER STANDARD DARI DATA MART

Seluruh 300 situs uji *Silver Standard* dan 100 situs *development* terpisah (`dev_100`) merupakan himpunan bagian dari 29.883 konten unik *Data Mart* penelitian (`mart_situs_siap_model`, `seed = 42`, `jumlah_kata >= 40`) tanpa menambahkan URL dari luar korpus.

Aturan konsensus pihak ketiga tanpa melibatkan prediksi LLM: (1) Kelas Tidak Berisiko (150 uji, 50 dev) berasal dari `tranco_top1m` atau `daftar_aman_id` yang tidak tercatat di tabel ancaman, lolos pemeriksaan penuh VirusTotal (`malicious = 0`, `suspicious = 0`, bebas tag risiko), serta bebas dari 7 daftar blokir publik (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, BlocklistProject Gambling, Piracy, Fraud, dan Abuse); (2) Kelas Berisiko (150 uji, 50 dev) terstratifikasi dari OpenPhish/Phishing.Database/HaGeZi TIF (`vt_malicious >= 2`), HaGeZi Gambling (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag judi VT), dan BlocklistProject Piracy (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag bajakan VT).

## LAMPIRAN B: TEKS DESKRIPSI KELAS DAN SYSTEM PROMPT LLM

1. Deskripsi Referensi Kelas Berisiko (identik untuk `M3` dan `M4`):

```text
Situs web berisiko tinggi yang memuat indikasi perjudian daring, kasino online, slot gacor, taruhan bola, togel, poker, bonus deposit judi, online gambling casino slot betting jackpot sportsbook wagering, phishing, penipuan akun palsu, pencurian kata sandi login OTP, fake banking login credential theft scam fraud investment ponzi, pinjaman online ilegal cair instan tanpa izin OJK tanpa KTP, illegal unlicensed fast loan, situs bajakan, streaming film gratis ilegal, perangkat lunak crack activator mod apk, pirated movie download cracked software warez keygen, penyebaran malware virus trojan ransomware, serta konten pornografi dewasa adult xxx porn video.
```

2. Deskripsi Referensi Kelas Tidak Berisiko (identik untuk `M3` dan `M4`):

```text
Situs web resmi, aman, dan tidak ditemukan indikasi risiko berbahaya, meliputi portal layanan pemerintah, universitas, pendidikan, akademis, berita jurnalistik, media massa, perusahaan teknologi, bisnis wajar, dokumentasi pengembang, toko perdagangan elektronik resmi, perbankan resmi, layanan kesehatan, official corporate website, government portal, university education, news media journalism, legitimate business service, cloud technology documentation, e-commerce store, banking finance, public information.
```

3. Instruksi Sistem Dua Kelas (identik untuk `M5` dan `M6`):

```text
Anda adalah analis kategorisasi teks situs web untuk pengayaan Data Warehouse. Berdasarkan teks domain, judul, deskripsi, dan cuplikan konten situs (berbahasa Indonesia maupun bahasa asing), klasifikasikan setiap situs ke dalam TEPAT SATU dari dua kategori risiko berikut:
1. 'Berisiko': Situs yang memuat indikasi perjudian/kasino/slot/taruhan daring, phishing atau penipuan pencurian kredensial/investasi bodong, penawaran pinjaman ilegal tanpa izin, pembajakan film/musik/software crack/mod apk, penyebaran malware, atau konten pornografi.
2. 'Tidak Berisiko': Situs resmi pemerintah, pendidikan, media berita, perusahaan bisnis wajar, teknologi, dokumentasi, perdagangan elektronik resmi, artikel edukasi/berita (meski membahas topik kejahatan siber), atau situs yang tidak menunjukkan indikasi risiko berdasarkan teks yang tersedia.
Aturan wajib: (a) Bedakan pelaku aktivitas berisiko dari berita atau edukasi; (b) Berikan alasan singkat 1 kalimat dalam Bahasa Indonesia; (c) Kembalikan JSON ketat sesuai skema.
```

## LAMPIRAN C: SKEMA STRUCTURED JSON OUTPUT LLM

Skema JSON ketat untuk Ollama (`M5`) dan Pydantic Gemini (`M6`):

```text
{
  "type": "object",
  "properties": {
    "kategori_risiko": {
      "type": "string",
      "enum": [
        "Berisiko",
        "Tidak Berisiko"
      ]
    },
    "tingkat_keyakinan": {
      "type": "number"
    },
    "alasan_singkat": {
      "type": "string"
    }
  },
  "required": [
    "kategori_risiko",
    "tingkat_keyakinan",
    "alasan_singkat"
  ]
}
```

## LAMPIRAN D: CONTOH 25 SAMPEL PREDIKSI ENAM METODE

Cuplikan 25 situs uji pertama (ter-*defang*) langsung dari tabel hasil komparasi PostgreSQL untuk menunjukkan perbandingan keputusan `M1` hingga `M6` secara transparan.

| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |
| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| #1 | www[.]dolby[.]com | T | T | T | T | T | T | T |
| #2 | azopt-software[.]com | B | T | T | T | T | T | B |
| #3 | totalbattle[.]com | T | T | B | B | B | B | T |
| #4 | www[.]epoq[.]de | T | B | T | T | B | T | T |
| #5 | andrewkongknight[.]com | B | B | T | T | T | B | B |
| #6 | ajcloud[.]net | T | B | T | T | B | T | T |
| #7 | www[.]livemint[.]com | T | T | T | T | T | T | T |
| #8 | www[.]wfhost2[.]com | B | T | T | B | B | B | B |
| #9 | atacadoparaguai[.]com[... | B | B | T | B | B | T | B |
| #10 | www[.]bentley[.]com | T | T | T | T | T | T | T |
| #11 | notitimba[.]com | T | B | B | B | B | B | B |
| #12 | www[.]vodafone[.]cz | T | B | B | B | B | T | T |
| #13 | follow[.]it | T | T | T | T | T | T | T |
| #14 | m[.]huhubet123[.]com | B | B | B | B | B | B | B |
| #15 | www[.]uiscom[.]ru | T | B | T | B | T | T | T |
| #16 | gzip[.]org | T | T | T | T | B | T | T |
| #17 | foursquare[.]com | T | T | T | T | T | T | T |
| #18 | www[.]geniussports[.]com | T | T | B | T | B | B | T |
| #19 | 123casino[.]vip | B | B | B | B | B | B | B |
| #20 | www[.]marksandspencer[... | T | T | T | B | B | T | T |
| #21 | instagram-open[.]blogsp.. | B | T | T | B | B | T | B |
| #22 | accountreviewoffice[.]i.. | B | T | T | B | B | T | T |
| #23 | www[.]juntadeandalucia[.. | T | B | T | T | T | T | T |
| #24 | www[.]fotor[.]com | T | T | T | B | B | T | T |
| #25 | arkbit-luxen-software[... | B | T | T | B | B | T | B |

## LAMPIRAN E: CONTOH PERHITUNGAN LANGKAH DEMI LANGKAH

Lampiran ini menyajikan contoh perhitungan numerik langkah demi langkah bagi setiap komponen matematis utama dalam penelitian agar asal-usul keluaran dapat diverifikasi secara manual pada saat sidang.

**E.1 Perhitungan Sidik Jari Deduplikasi SHA-256:** Misalkan dua domain mirror berbeda (`1k-dailyprofit-pro[.]com` dan `ai-aktienhandel[.]com`) setelah dinormalisasi menghasilkan string teks identik sepanjang 57 byte (456 bit): `"domain registration expired | mainreg | renew your domain"`. Langkah perhitungan sesuai NIST FIPS PUB 180-4:

```text
1. Masukan ternormalisasi (UTF-8): "domain registration expired | mainreg | renew your domain" (57 byte = 456 bit)
2. Padding kelipatan 512-bit: karena 456 + 1 + 64 = 521 > 512 bit, pesan diperluas ke 2 blok x 512 bit (1.024 bit):
   456 bit pesan + 1 bit '1' + 503 bit nol + 64 bit panjang (0x00000000000001c8 = 456) = 1.024 bit.
3. Message Schedule: 16 kata awal W0..W15 (32-bit) diperluas ke W16..W63 memakai rotasi bit sigma0 & sigma1.
4. Kompresi 64 putaran: perbarui register a..h memakai Ch(e,f,g), Maj(a,b,c), Sigma0(a), Sigma1(e), dan Kt.
5. Hasil Digest 256-bit (64 karakter hex): 7c4b47ce1a66fe8a585e9aa3b1295a793fa8ed1683f561f214e0c6312ce3bb0f
-> Karena kedua domain menghasilkan digest persis sama, entri kedua otomatis ditandai duplikat di dim_konten.
```

**E.2 Perhitungan TF-IDF Sublinear dan Cosine Similarity (M3):** Mengikuti konfigurasi bawaan `scikit-learn` (`sublinear_tf = True`, `smooth_idf = True`, yakni `idf(w) = ln((1 + N) / (1 + df(w))) + 1`), misalkan korpus berukuran $N = 100$ dokumen memiliki empat kosakata kunci (`slot`, `bonus`, `berita`, `resmi`) dengan frekuensi dokumen `df` masing-masing 10, 15, 40, dan 50. Sebuah situs judi memuat kata `slot` 2 kali dan `bonus` 1 kali:

```text
1. Bobot IDF (smooth_idf=True): idf(slot) = ln(101/11) + 1 = 3,2172;  idf(bonus) = ln(101/16) + 1 = 2,8425
                                idf(berita) = ln(101/41) + 1 = 1,9015; idf(resmi) = ln(101/51) + 1 = 1,6833
2. Bobot TF-IDF dokumen v: w_slot = (1 + ln 2) * 3,2172 = 5,4472;
                           w_bonus = (1 + ln 1) * 2,8425 = 2,8425
3. Normalisasi L2: ||v||_2 = sqrt(5,4472^2 + 2,8425^2) = 6,1443
   Vektor satuan v = [0,8866, 0,4626, 0, 0]
4. Vektor deskripsi Berisiko r1 = [0,7494, 0,6621, 0, 0];
   Vektor deskripsi Tidak Berisiko r0 = [0, 0, 0,7488, 0,6628]
5. Skor Cosine: cos(v, r1) = (0,8866 * 0,7494) + (0,4626 * 0,6621) = 0,9707
                cos(v, r0) = 0,0000
6. Keputusan: argmax(0,9707, 0,0000) -> Berisiko (pada M4, proses sama pada vektor SBERT 384-d).
```

**E.3 Penetapan Kelompok MiniBatch K-Means (M1 & M2):** Pada ruang vektor (TF-IDF untuk `M1` atau SBERT 384-d untuk `M2`), setiap dokumen ditetapkan ke pusat kelompok (*centroid*) terdekat berdasarkan jarak kuadrat Euclidean, lalu nama *cluster* ditentukan lewat `dev_100`:

```text
Misalkan proyeksi vektor situs x = [0,80, 0,60], centroid mu_0 = [0,10, 0,99], dan mu_1 = [0,75, 0,65]:
1. Jarak kuadrat ke Cluster 0: ||x - mu_0||^2 = (0,80 - 0,10)^2 + (0,60 - 0,99)^2 = 0,4900 + 0,1521 = 0,6421
2. Jarak kuadrat ke Cluster 1: ||x - mu_1||^2 = (0,80 - 0,75)^2 + (0,60 - 0,65)^2 = 0,0025 + 0,0025 = 0,0050
3. Karena 0,0050 < 0,6421, dokumen masuk ke Cluster 1.
4. Pemetaan label via dev_100 terpisah: pada M2, 82,76% anggota Cluster 1 di dev_100 adalah Berisiko
   (dibanding 36,62% di Cluster 0) -> maka Cluster 1 diberi nama kelas 'Berisiko'.
```

**E.4 Mekanisme Self-Attention dan Constrained JSON Softmax (M5 & M6):** Ilustrasi numerik ringkas dua token (`slot`, `deposit`) dengan dimensi *key* $d_k = 4$ (akar kuadratnya 2) memperlihatkan bagaimana *Self-Attention* dan *Constrained Decoding* ($T = 0{,}1$) menghasilkan JSON ketat:

```text
1. Skor Attention mentah Q*K^T / sqrt(4) untuk 2 token: [[1,2; 0,8], [0,9; 1,4]].
2. Terapkan Masker Kausal M (elemen kanan-atas = -inf): [[1,2; -inf], [0,9; 1,4]].
3. Softmax tiap baris -> Baris 1: [1,0000; 0,0000]; Baris 2: [exp(0,9)/(exp(0,9)+exp(1,4)), ...] = [0,3775; 0,6225].
   Artinya token ke-2 ('deposit') menggabungkan 37,75% makna 'slot' + 62,25% dirinya sendiri.
4. Tahap Decoding JSON (FSM Masking): untuk atribut 'kategori_risiko', hanya 2 nilai enum yang sah.
   Misalkan logit mentah: z('Berisiko') = 4,2; z('Tidak Berisiko') = 3,5; z('Mungkin') = 5,0 (melanggar skema).
   Setelah FSM masking: z~('Mungkin') = -inf -> probabilitasnya otomatis tepat 0,0000.
5. Softmax berskala T = 0,1: P('Berisiko') = exp(42) / (exp(42) + exp(35)) = 0,9991 (99,91%);
                             P('Tidak Berisiko') = 0,0009 (0,09%) -> Keluaran terpilih: 'Berisiko'.
```

**E.5 Perhitungan Silhouette Score dan Uji McNemar Eksak Aktual (M6 vs M5):** Berikut verifikasi perhitungan *Silhouette Score* satu titik data serta uji *McNemar* eksak dua sisi (disertai $\chi^2$ Edwards sebagai rujukan deskriptif) langsung menggunakan hasil aktual pasangan `M6` (Gemini 3.1) melawan `M5` (Qwen3 4B) pada Tabel 4.6:

```text
1. Silhouette satu dokumen: misal rata-rata jarak intra-klaster a_i = 0,25 dan jarak klaster tetangga b_i = 0,60:
   s_i = (b_i - a_i) / max(a_i, b_i) = (0,60 - 0,25) / 0,60 = 0,35 / 0,60 = 0,5833.
2. Uji McNemar Aktual (M6 vs M5 pada N = 300 Silver Standard, peringkat ke-5 dari 10 uji):
   Jumlah M6 benar & M5 salah (n10) = 31;  Jumlah M6 salah & M5 benar (n01) = 6;  total diskordan = 37.
   Nilai p binomial eksak dua sisi = 2 * sum_{k=0}^{6} C(37, k) * (0,5)^{37} = 0,00004126
   Ambang Holm-Bonferroni peringkat ke-5 (dari 10 uji, alpha = 0,05) = 0,05 / (10 - 5 + 1) = 0,05 / 6 = 0,00833.
   Karena 0,00004126 < 0,00833 -> Signifikan secara statistik pada taraf 5%.
   (Rujukan deskriptif chi^2 Edwards = (|31 - 6| - 1)^2 / (31 + 6) = 576 / 37 = 15,5676.)
```
