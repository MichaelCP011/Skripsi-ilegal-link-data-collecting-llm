# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB

> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-4 29 Desember 2026`)  
> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  
> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  
> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  
> **Cakupan:** Abstrak (ID/EN) + Daftar Notasi + BAB I s.d. BAB V + Daftar Pustaka Terpadu (63 pustaka IEEE) + Lampiran A-E

---

## ABSTRAK

Pengayaan Data Warehouse dari ratusan ribu teks situs web mentah yang multibahasa dan tidak berlabel merupakan tantangan penting dalam rekayasa data, karena daftar hitam statis cepat tertinggal sedangkan pembelajaran terawasi membutuhkan pelabelan manual yang mahal dan rawan bias subjektif. Mengikuti siklus CRISP-DM, penelitian ini membandingkan secara setara enam metode tanpa data latih berlabel lintas tiga paradigma: Clustering (TF-IDF dan Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi kelas (TF-IDF dan SBERT), serta Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud (Gemini 3.1 Flash-Lite) berformat JSON ketat. Pengumpul data paralel berbahasa Go di VPS Singapura menghimpun 107.830 rekaman mentah yang melalui ETL dan deduplikasi SHA-256 pada Star Schema PostgreSQL 16 membentuk Data Mart berisi 29.883 konten unik. Evaluasi menggunakan metrik internal unsupervised skala penuh serta Silver Standard objektif 300 situs (Berisiko melawan Tidak Berisiko) yang merupakan subset Big Data peneliti sendiri terverifikasi Tranco, VirusTotal, dan daftar blokir publik. Gemini 3.1 Flash-Lite meraih Accuracy tertinggi 82,67% (F1 80,15%), diikuti Ollama Qwen3 4B lokal 74,33% (VRAM 2347 MiB, biaya API nol), TF-IDF Cosine 68,33% (18,37 detik), SBERT K-Means 67,67%, SBERT Cosine 63,00% (62,87 detik), dan TF-IDF K-Means 61,67%, dengan portal web Next.js lulus 100% uji Black-Box dan proyeksi biaya penuh cloud USD 2,48.

**Kata Kunci:** Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model.


## ABSTRACT

Enriching a Data Warehouse from hundreds of thousands of raw, multilingual, and unlabeled website texts poses a key data engineering challenge, as static blacklists degrade rapidly while supervised learning requires costly manual labeling prone to subjective bias. Following the CRISP-DM lifecycle, this study conducts a fair comparison of six zero-training methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT with MiniBatch K-Means), class-description Cosine Similarity (TF-IDF and SBERT), and structured-JSON Large Language Models running locally (Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A concurrent Go crawler on a Singapore VPS collected 107,830 raw records, transformed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Star Schema into a Data Mart of 29,883 unique pages. Evaluation combined full-scale unsupervised metrics with an audited 300-site objective Silver Standard (Risky vs Non-Risky) sampled strictly from the crawled Data Mart and verified via Tranco, VirusTotal, and public blocklists. Gemini 3.1 Flash-Lite achieves 82.67% accuracy (F1 80.15%), followed by local Ollama Qwen3 4B at 74.33% (2347 MiB VRAM, zero API cost), TF-IDF Cosine at 68.33% (18.37s), SBERT K-Means at 67.67%, SBERT Cosine at 63.00% (62.87s), and TF-IDF K-Means at 61.67%, alongside a Next.js portal passing all 8 Black-Box tests and an estimated USD 2.48 cloud cost.

**Keywords:** Clustering, Cosine Similarity, Data Warehouse, Large Language Model, Text Categorization.


---

# BAB I: PENDAHULUAN

## 1.1 Latar Belakang

Pertumbuhan layanan digital mendorong lonjakan data teks situs web dari berbagai sumber seperti portal berita, media sosial, hingga daftar pelaporan ancaman siber. Sebagian besar data tersebut berbentuk teks bebas, multibahasa, dan tidak seragam kualitasnya. Organisasi membutuhkan alur rekayasa data yang rapi untuk mengubah data mentah tersebut menjadi tabel terstruktur di dalam *Data Warehouse* guna mendukung analisis dan pengambilan keputusan.

Studi kasus yang relevan di Indonesia adalah pengawasan konten situs web berisiko. Berdasarkan Laporan Tahunan Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi) tahun 2025 [1], pemerintah memutus akses terhadap 2.737.962 konten negatif sepanjang 2025, dengan 2.358.557 di antaranya berada pada situs web. Sebaran konten tersebut didominasi perjudian daring sebesar 1.809.358 situs (76,71%) dan pornografi sebesar 534.836 situs (22,68%), diikuti penipuan, pelanggaran hak cipta, dan gangguan keamanan informasi [1]. Pada sektor keuangan, Siaran Pers Satgas PASTI dan Otoritas Jasa Keuangan (OJK) tertanggal 2 Desember 2026 [2] mencatat penghentian 1.512 entitas keuangan ilegal sepanjang Januari hingga Oktober 2026, terdiri atas 1.199 pinjaman daring ilegal (79,3%), 250 investasi ilegal (16,5%), 61 pergadaian ilegal, dan 2 aktivitas ilegal lainnya. Gambaran skala konten berisiko di Indonesia tersebut diperlihatkan pada Gambar 1.1.

![Gambar 1.1 Skala Konten Negatif Komdigi 2025 dan Entitas Ilegal OJK 2026](../Gambar/v4/gambar_v4_1_1_statistik_komdigi_ojk.png)

*Gambar 1.1 Skala Konten Negatif Komdigi 2025 dan Entitas Ilegal OJK 2026*

Dalam Siaran Pers Komdigi tanggal 1 dan 8 Oktober 2026 [3], [4], pemerintah juga menegaskan bahwa alamat situs berbahaya cepat berganti, banyak memakai peladen luar negeri, serta menyebar melalui kolom komentar YouTube. Pola promosi judi daring pada komentar YouTube Indonesia tersebut turut dibuktikan oleh penelitian Kamdan et al. [5].

Dari sudut pandang *Data Engineering*, tantangan utama muncul ketika ratusan ribu halaman web mentah tersebut ingin dikategorikan secara otomatis ke dalam *Data Warehouse*. Metode daftar hitam statis (*blacklist*) cepat tertinggal menghadapi kemunculan domain baru, sebagaimana diulas Safi dan Singh [6] serta Zieni et al. [7]. Sementara itu, pembelajaran mesin terawasi (*supervised learning*) seperti diulas Aljabri et al. [8] membutuhkan ribuan contoh data latih berlabel buatan manusia. Menyusun label manual pada teks multibahasa memakan tenaga besar serta rawan bias subjektif apabila hanya dikerjakan oleh satu anotator [9].

Untuk mengatasi ketergantungan pada data latih berlabel, terdapat tiga paradigma yang mampu mengkategorikan teks tanpa proses pelatihan terawasi. Paradigma pertama adalah *clustering*, misalnya *MiniBatch K-Means* oleh Sculley [10], yang mengelompokkan teks secara otomatis namun masih memerlukan penamaan kelompok. Paradigma kedua adalah *Cosine Similarity* berbasis deskripsi kelas. Di lingkungan Institut Teknologi PLN (ITPLN), Siswipraptini et al. [11] menerapkan *Cosine Similarity* pada teks hasil *web scraping* menggunakan bobot kata, dan mencatat batas kemiripan kosakata harfiah. Keterbatasan kosakata tersebut dapat diperluas dengan vektor makna multibahasa *Sentence-BERT* (SBERT) dari Reimers dan Gurevych [12], [13].

Paradigma ketiga adalah *Large Language Model* (LLM) berbasis arsitektur Transformer dari Vaswani et al. [14]. Sebagaimana ditunjukkan Yin et al. [15], Brown et al. [16], dan survei Zhao et al. [17], LLM mampu melakukan klasifikasi *zero-shot* cukup dengan membaca definisi kelas di dalam instruksi (*prompt*). Keunggulan model Transformer pada teks Indonesia juga terbukti pada penelitian dosen ITPLN oleh Chairat et al. [18] dan Asri et al. [19]. Saat ini LLM dapat dijalankan lewat *cloud* seperti Google Gemini [20] maupun secara lokal di komputer pribadi seperti Qwen3 [21], dengan keluaran JSON terstruktur sebagaimana dibahas Liu et al. [22] dan Willard dan Louf [23] agar langsung masuk ke basis data.

Belum banyak penelitian yang membandingkan ketiga paradigma tersebut secara adil pada korpus situs web multibahasa yang sama beserta pembersihan data web yang ketat seperti ditekankan penelitian dosen ITPLN Jatnika et al. [24] dan Djunaidi et al. [25]. Selain itu, penentuan nama kelas perlu jujur terhadap batas teks statis. Istilah *Legal/Ilegal* merupakan kewenangan hukum regulator, sedangkan *Aman/Tidak Aman* mengesankan jaminan keamanan teknis menyeluruh. Oleh sebab itu, penelitian ini menetapkan dua kelas operasional, yakni **Berisiko** dan **Tidak Berisiko**, dengan acuan uji objektif (*Silver Standard*) yang diambil langsung dari *subset* Big Data peneliti sendiri dan diverifikasi secara independen melalui peringkat Tranco [26], konsensus multi-mesin VirusTotal [27], [28], serta daftar blokir publik terbuka.

Berdasarkan uraian tersebut, penelitian ini mengangkat judul *"Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web"* mengikuti enam fase CRISP-DM [29], [30]. Sistem ini memadukan pengumpul data paralel berbahasa Go, *Data Warehouse Star Schema* PostgreSQL 16 terdeduplikasi SHA-256 [31], perbandingan enam metode tanpa data latih lintas lima dimensi *Data Engineering* [32], [33], hingga portal web interaktif.

---

## 1.2 Rumusan Masalah

Mengacu pada latar belakang di atas, rumusan masalah dalam penelitian ini meliputi empat pertanyaan:

1. Bagaimana merancang pengumpulan data situs web multi-sumber, pembersihan teks, deduplikasi konten memakai algoritma SHA-256, serta penyimpanannya ke dalam *Data Warehouse Star Schema* PostgreSQL 16?
2. Bagaimana menerapkan dan membandingkan ketepatan kategorisasi teks situs web ke dalam kelas **Berisiko** dan **Tidak Berisiko** menggunakan enam metode tanpa data latih (`TF-IDF + K-Means`, `SBERT + K-Means`, `TF-IDF + Cosine`, `SBERT + Cosine`, LLM Lokal `Qwen3 4B`, dan LLM *Cloud* `Gemini 3.1 Flash-Lite`) pada masukan teks yang sama?
3. Bagaimana perbandingan keenam metode tersebut ditinjau dari kualitas internal tanpa label, ketepatan eksternal *Silver Standard*, kecepatan dan skalabilitas, pemakaian RAM dan VRAM GPU, estimasi biaya, serta kebutuhan tenaga manusia?
4. Bagaimana menerapkan alur kategorisasi otomatis dan hasil pengayaan *Data Warehouse* ke dalam portal web interaktif yang teruji secara *black-box*?

---

## 1.3 Tujuan

Selaras dengan rumusan masalah, tujuan penelitian ini adalah:

1. Merancang dan membangun pengumpul data situs web paralel berbahasa Go, tahapan *preprocessing* beserta deduplikasi SHA-256, dan *Data Warehouse Star Schema* PostgreSQL 16 hingga membentuk *Data Mart* konten unik.
2. Menerapkan enam metode kategorisasi teks tanpa data latih berlabel dari keluarga *Clustering*, *Cosine Similarity*, dan *Large Language Model* (lokal dan *cloud*) pada format teks masukan yang identik untuk kelas **Berisiko** dan **Tidak Berisiko**.
3. Mengevaluasi dan membandingkan keenam metode tersebut melalui metrik internal *unsupervised*, ketepatan eksternal *Silver Standard* (*Accuracy*, *Precision*, *Recall*, *F1-Score*, *ARI*, *NMI*, *Bootstrap* 95% CI, dan uji *McNemar* terkoreksi *Holm-Bonferroni*), uji skalabilitas hingga 29.883 situs, konsumsi RAM/VRAM, estimasi biaya, studi kasus perbandingan jawaban, dan audit anomali.
4. Mengimplementasikan alur pemeriksaan otomatis dan tampilan pengayaan *Data Warehouse* pada portal web Next.js yang diuji fungsionalitas dan keamanannya secara *black-box*.

---

## 1.4 Manfaat

Penelitian ini diharapkan memberikan manfaat sebagai berikut:

1. **Manfaat Akademis.** Menyediakan bukti empiris yang objektif mengenai keunggulan, kelemahan, dan cara kerja tiga paradigma kategorisasi teks tanpa data latih (*Clustering*, *Cosine Similarity*, dan *LLM Lokal maupun Cloud*) di lingkungan Institut Teknologi PLN.
2. **Manfaat Praktis bagi Tim *Data Engineering*.** Menyajikan panduan konkret pemilihan metode berdasarkan akurasi, kecepatan komputasi, kapasitas GPU lokal, biaya API, serta skema hibrida dua tahap untuk mengolah ribuan teks web mentah.
3. **Manfaat Praktis bagi Pengguna Umum.** Menyediakan portal web pemeriksaan tautan dari sisi peladen sehingga pengguna dapat memeriksa indikasi risiko suatu situs tanpa harus membukanya langsung di peramban pribadi.

---

## 1.5 Ruang Lingkup Masalah

Ruang lingkup penelitian ditetapkan sebagai berikut:

1. **Enam Metode Tanpa Data Latih Berlabel.** Penelitian membandingkan enam konfigurasi tanpa pelatihan terawasi: `M1` (*TF-IDF + MiniBatch K-Means*), `M2` (*Multilingual SBERT + MiniBatch K-Means*), `M3` (*TF-IDF + Cosine Similarity*), `M4` (*Multilingual SBERT + Cosine Similarity*), `M5` (*LLM Lokal Ollama Qwen3 4B*), dan `M6` (*LLM Cloud Gemini 3.1 Flash-Lite*).
2. **Skema Dua Kelas Risiko.** Evaluasi membagi situs menjadi **Berisiko** (terindikasi judi daring, *phishing*/penipuan, pinjaman ilegal, bajakan, *malware*, atau pornografi) dan **Tidak Berisiko** (tidak ditemukan indikasi risiko dari teks dan domain yang teramati).
3. **Korpus Big Data dan Cakupan Eksekusi Metode.** Pengumpulan data pasif HTML berbahasa Go (tanpa eksekusi JavaScript) di VPS Singapura menghasilkan 107.830 rekaman mentah yang setelah dibersihkan dan dideduplikasi SHA-256 membentuk *Data Mart* sebanyak 29.883 konten unik. Metode lokal ringan (`M1`–`M4`) dijalankan penuh pada seluruh **29.883 situs unik**, sedangkan kedua LLM (`M5` dan `M6`) dievaluasi pada **300 situs *Silver Standard*** (beserta proyeksi terukur ke 29.883 situs karena batasan waktu komputasi GPU 4 GB dan kuota harian API).
4. **Protokol *Silver Standard* dari Big Data Sendiri.** Seluruh 300 situs *Silver Standard* (`150 Berisiko` + `150 Tidak Berisiko`) beserta 100 situs *development* terpisah (`dev_100`) merupakan **himpunan bagian murni dari 29.883 *Data Mart* peneliti sendiri** tanpa mengambil URL dari luar korpus, dengan pelabelan objektif berbasis konsensus pihak ketiga (Tranco, VirusTotal API v3, dan daftar blokir publik) tanpa label subjektif mahasiswa.
5. **Lingkungan Eksekusi.** Pengujian lokal (`M1`–`M5`) dijalankan pada laptop Intel Core i5-12500H, RAM 16 GB, dan GPU NVIDIA GeForce RTX 3050 4 GB VRAM bersama PostgreSQL 16 dan portal web Next.js, sedangkan `M6` diakses melalui Gemini API.

---

## 1.6 Kebaharuan

Kontribusi utama penelitian ini meliputi tiga aspek:

1. **Komparasi Adil Enam Metode Tanpa Data Latih Lintas Tiga Paradigma.** Membandingkan secara langsung *Clustering*, *Cosine Similarity* (pengembangan studi dosen ITPLN Siswipraptini et al. [11] bersama *Multilingual SBERT*), LLM lokal ringan (`Qwen3 4B` pada GPU 4 GB), serta LLM *cloud* (`Gemini 3.1 Flash-Lite`) menggunakan teks masukan yang persis sama, disertai bedah studi kasus jawaban antar-metode.
2. **Evaluasi Lima Dimensi *Data Engineering* dan Audit *Silver Standard* Multi-Sumber.** Tidak hanya mengukur akurasi, penelitian menilai kualitas struktur internal, kurva skalabilitas hingga 29.883 dokumen, konsumsi RAM/VRAM, estimasi biaya, simulasi alur hibrida dua tahap, serta audit anomali objektif pada *Silver Standard* dari Big Data peneliti sendiri.
3. **Integrasi Utuh Siklus CRISP-DM hingga Portal Web Teruji.** Mewujudkan seluruh siklus dari *crawling* Go paralel, *Star Schema Data Warehouse* terdeduplikasi SHA-256, hingga portal web Next.js yang lulus 100% pengujian *Black-Box*.

---

# BAB II: TINJAUAN PUSTAKA

## 2.1 Penelitian Relevan

Kategorisasi teks situs web secara otomatis telah dikembangkan melalui berbagai pendekatan, mulai dari pembelajaran terawasi, pencocokan kemiripan kosakata, pengelompokan tanpa label (*clustering*), hingga *Large Language Model* (LLM).

Pada pendekatan terawasi, Aljofey et al. [34] menggabungkan ciri URL dan struktur HTML untuk mendeteksi situs *phishing* serta membuktikan bahwa kombinasi keduanya melampaui fitur tunggal. Chen et al. [35] dan Wang et al. [36] menerapkan pendekatan serupa untuk situs perjudian dan pornografi, sedangkan Kamdan et al. [5] memakai IndoBERT untuk mendeteksi promosi judi daring pada komentar YouTube Indonesia. Namun, seluruh model terawasi tersebut menuntut data latih berlabel yang mahal dibuat dan perlu dilatih ulang ketika pola situs berubah.

Pada pendekatan *zero-shot* berbasis LLM, Bozzolan et al. [9] menguji LLM guna mengelompokkan daftar situs web tanpa label awal dan menyimpulkan bahwa LLM mampu menggantikan pelabelan manual yang lambat. Rashid et al. [37] menunjukkan bahwa LLM dapat mengklasifikasikan URL berbahaya sekaligus menuliskan penjelasan alasan keputusan. Trad dan Chehab [38] menemukan bahwa rekayasa *prompt* terstruktur cukup bersaing tanpa biaya *fine-tuning*. Wang dan Hooi [39] serta Li et al. [40] turut menegaskan manfaat penggabungan URL dan konten halaman, sementara Goldenits et al. [41] mengevaluasi keseimbangan akurasi, biaya, dan privasi pada model bahasa berukuran kecil.

Di lingkungan Institut Teknologi PLN (ITPLN), sejumlah karya dosen menjadi landasan langsung bagi penelitian ini. Chairat et al. [18] serta Asri et al. [19], [42] menunjukkan keunggulan arsitektur Transformer pada teks Indonesia dibanding metode klasik. Khusus pada metode tanpa pelatihan terawasi yang kompleks, Siswipraptini et al. [11] menguji algoritma *Cosine Similarity* pada 970 teks hasil *web scraping* dan mencatat keterbatasan kemiripan kosakata harfiah. Pada aspek rekayasa data, Jatnika et al. [24] menekankan mutu pembersihan data hasil *web mining*, Djunaidi et al. [25] menerapkan analitik *big data* teks dan *clustering* pada domain web, serta Afandi et al. [43] menerapkan CRISP-DM untuk penilaian risiko.

Ringkasan 12 penelitian terdahulu disajikan pada Tabel 2.1, diikuti matriks kesenjangan berbasis tanda centang pada Tabel 2.2 agar perbedaan kontribusi penelitian langsung terlihat.

**Tabel 2.1 Ringkasan Penelitian Terdahulu**

| No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini |
| :-: | --- | --- | --- | --- |
| 1 | Bozzolan et al. (2025) [9] | Klasifikasi situs web tanpa label memakai LLM. | LLM efektif memberi label awal pada korpus web. | Belum mengadu LLM lokal vs *cloud*, *Clustering*, dan *Cosine*. |
| 2 | Rashid et al. (2024) [37] | Klasifikasi URL berbahaya + penjelasan LLM. | LLM hasilkan kategori sekaligus ringkasan alasan. | Hanya membaca URL tanpa isi HTML dan *Data Warehouse*. |
| 3 | Trad & Chehab (2024) [38] | *Prompt engineering* vs *fine-tuning* LLM. | Rekayasa *prompt* kompetitif tanpa *fine-tuning*. | Belum diadu dengan *SBERT Cosine* maupun *K-Means*. |
| 4 | Wang & Hooi (2024) [39]; Li et al. (2025) [40] | Deteksi *phishing* LLM dari URL dan konten. | Gabungan URL dan konten naikkan ketepatan deteksi. | Biaya API tinggi dan belum menguji model lokal ringan. |
| 5 | Goldenits et al. (2025) [41] | Efisiensi biaya, latensi, dan privasi LLM kecil. | Model kecil beri kompromi biaya dan kinerja baik. | Belum terhubung ke *Data Warehouse* SHA-256 dan skala besar. |
| 6 | Aljofey et al. (2022) [34] | Deteksi *phishing* URL + HTML (terawasi). | Gabungan URL dan HTML konsisten lebih akurat. | Membutuhkan data latih berlabel dan rekayasa fitur manual. |
| 7 | Chen et al. (2020) [35]; Wang et al. (2022) [36] | Deteksi judi dan pornografi berbasis konten. | Efektif mengenali situs judi meski berkamuflase. | Perlu model latih khusus tiap jenis ancaman. |
| 8 | Kamdan et al. (2025) [5] | Deteksi promosi judi di komentar YouTube. | Validasi penyebaran tautan judi di YouTube RI. | Berhenti di komentar, belum mengambil halaman situs tujuan. |
| 9 | Siswipraptini et al. (2023) [11] | Klasifikasi teks *scraping* memakai *Cosine*. | Tunjukkan batas kemiripan kosakata murni. | Belum bandingkan *TF-IDF Cosine* dengan *SBERT* dan LLM. |
| 10 | Chairat et al. (2025) [18]; Asri et al. (2022, 2025) [19], [42] | Klasifikasi teks Indonesia memakai Transformer. | Transformer unggul memahami konteks bahasa. | Fokus ulasan/komentar, bukan pengayaan *Data Warehouse* web. |
| 11 | Jatnika et al. (2024) [24]; Djunaidi et al. (2025) [25] | Kualitas data *web mining* dan *clustering* web. | Kebersihan data menentukan mutu analitik teks. | Belum padukan SHA-256, *SBERT*, dan LLM lokal/*cloud*. |
| 12 | Afandi et al. (2024) [43] | Penerapan CRISP-DM untuk penilaian risiko. | CRISP-DM membuat alur pemodelan terstruktur. | Fokus data tabular kredit, bukan teks situs multibahasa. |

**Tabel 2.2 Matriks Kesenjangan Penelitian (*Research Gap Matrix*)**

| Penulis (Tahun) | Tanpa Data Latih | *Clustering* | *Cosine* | LLM Lokal | LLM *Cloud* | Skala & VRAM | *Data Warehouse* & Web |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Siswipraptini et al. (2023) [11] | ✓ | – | ✓ | – | – | – | – |
| Djunaidi et al. (2025) [25] | ✓ | ✓ | – | – | – | – | – |
| Trad & Chehab (2024) [38] | ✓ | – | – | – | ✓ | – | – |
| Bozzolan et al. (2025) [9] | ✓ | – | – | – | ✓ | – | – |
| Goldenits et al. (2025) [41] | ✓ | – | – | ✓ | ✓ | – | – |
| **Penelitian Ini (2026)** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

Berdasarkan Tabel 2.1 dan Tabel 2.2, penelitian ini menutup celah dengan membandingkan secara setara enam metode tanpa data latih lintas tiga paradigma (*Clustering*, *Cosine Similarity*, serta *LLM Lokal dan Cloud*) pada masukan teks yang sama, dilengkapi uji skalabilitas penuh, pemakaian RAM/VRAM, *Data Warehouse Star Schema* SHA-256, dan portal web teruji.

---

## 2.2 Landasan Teori

### 2.2.1 *Data Warehouse* dan Deduplikasi SHA-256

Pengolahan data teks situs web skala besar memerlukan alur *Extract, Transform, Load* (ETL) yang tertib. Sebagaimana diulas Khan et al. [44], tahap *Extract* menarik data mentah multi-sumber, *Transform* membersihkan *markup* HTML, teks kosong, dan kesalahan format, lalu *Load* menyimpannya ke gudang data. Menurut Nambiar dan Mundra [45], *Data Warehouse* mengandalkan skema bintang (*Star Schema*) yang menempatkan tabel fakta di pusat dan tabel dimensi di sekelilingnya guna mempercepat kueri analitik serta membentuk *Data Mart* bersih siap olah.

Untuk mencegah pemborosan komputasi akibat banyak situs *mirror* berteks identik, diterapkan sidik jari digital *Secure Hash Algorithm 256-bit* (SHA-256). Merujuk standar *National Institute of Standards and Technology* (NIST) FIPS PUB 180-4 [31], SHA-256 mengubah teks panjang sembarang menjadi kode unik 64 karakter heksadesimal melalui proses *padding* blok 512-bit dan 64 putaran kompresi *bitwise* yang tahan benturan. Pada studi kasus konten web di Indonesia, batasan ciri konten berisiko merujuk pada UU Nomor 1 Tahun 2024 tentang ITE [46], UU Nomor 4 Tahun 2023 tentang P2SK [47], UU Nomor 28 Tahun 2014 tentang Hak Cipta [48], UU Nomor 44 Tahun 2008 tentang Pornografi [49], serta prinsip intelijen ancaman Sun et al. [50].

### 2.2.2 Representasi Teks TF-IDF dan SBERT

Agar dokumen teks dapat diproses secara matematis, teks diubah menjadi vektor angka. Pendekatan leksikal paling cepat adalah *Term Frequency-Inverse Document Frequency* (TF-IDF), yang memberi bobot tinggi pada istilah spesifik dalam satu halaman namun jarang muncul di korpus lain. Kelemahannya, TF-IDF hanya mencocokkan ejaan kata sehingga sinonim atau bahasa berbeda dianggap tidak berhubungan.

Untuk menangkap kesamaan makna lintas bahasa, Reimers dan Gurevych [12] memperkenalkan *Sentence-BERT* (SBERT) berbasis jaringan siamese Transformer. Pengembangan multibahasanya melalui distilasi pengetahuan oleh Reimers dan Gurevych [13] melahirkan model ringan `paraphrase-multilingual-MiniLM-L12-v2` yang memetakan lebih dari 50 bahasa ke dalam ruang vektor 384 dimensi yang sama. Dengan representasi ini, teks promosi judi berbahasa Indonesia, Inggris, maupun Vietnam berada pada arah vektor yang berdekatan.

### 2.2.3 *Clustering* dan *Cosine Similarity*

Terdapat dua cara utama memanfaatkan vektor teks tanpa data latih. Pertama adalah *clustering* menggunakan *MiniBatch K-Means* yang dirumuskan Sculley [10] untuk data web skala besar. Algoritma ini membagi dokumen ke dalam $k$ kelompok menurut jarak terdekat ke pusat kelompok (*centroid*) memakai potongan data kecil. Karena tidak mengenal definisi bisnis, kelompok yang dihasilkan (`Cluster 0` dan `Cluster 1`) tetap membutuhkan tahap penamaan agar berubah menjadi kategori siap pakai.

Kedua adalah *Cosine Similarity* berbasis deskripsi kelas. Metode ini mengukur sudut kemiripan antara vektor teks sebuah situs dengan vektor teks definisi kelas referensi (*Berisiko* dan *Tidak Berisiko*), lalu memilih kelas berskor tertinggi secara langsung dan deterministik.

### 2.2.4 *Large Language Model* dan *Structured Output*

*Large Language Model* (LLM) dibangun di atas arsitektur Transformer yang diperkenalkan Vaswani et al. [14] dan diulas Zhao et al. [17]. Melalui *self-attention*, model membaca hubungan makna antar-kata di seluruh paragraf sekaligus. Sebagaimana ditunjukkan Yin et al. [15], Brown et al. [16], dan survei Liu et al. [51], kapabilitas ini memungkinkan klasifikasi *zero-shot* cukup dengan menuliskan kriteria kategori di dalam instruksi (*prompt*).

LLM kini tersedia melalui layanan *cloud* seperti keluarga Google Gemini [52], [20] serta model terbuka lokal seperti Qwen3 [21] lewat Ollama yang menjaga privasi data tanpa biaya token API. Guna menjamin hasil dapat langsung disimpan ke basis data tanpa galat format, diterapkan *Structured Output* berformat JSON mengikuti konsep pembatasan token yang dibahas Liu et al. [22], Shen et al. [53], Tam et al. [54], dan Willard dan Louf [23], disertai aturan pembatasan bukti keamanan siber oleh Xu et al. [55] dan Zhang et al. [56]. Perbedaan cara kerja konseptual ketiga paradigma tanpa data latih tersebut divisualisasikan pada Gambar 2.1.

![Gambar 2.1 Ilustrasi Konseptual Tiga Paradigma Kategorisasi Tanpa Data Latih](../Gambar/v4/gambar_v4_2_1_ilustrasi_3paradigma.png)

*Gambar 2.1 Ilustrasi Konseptual Tiga Paradigma Kategorisasi Tanpa Data Latih*

### 2.2.5 CRISP-DM, Acuan Evaluasi, dan Metrik

Alur penelitian mengacu pada enam fase *Cross-Industry Standard Process for Data Mining* (CRISP-DM) menurut Chapman et al. [57], Schröer et al. [29], Martínez-Plumed et al. [58], dan Brzozowska et al. [30], yakni *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*.

Agar evaluasi bebas dari bias subjektif pelabelan manual satu peneliti, acuan eksternal (*Silver Standard*) disusun secara objektif dari *subset* Big Data peneliti sendiri dengan mengandalkan konsensus dua standar riset internasional:
1. **Peringkat Tranco sebagai Acuan Non-Ancaman:** Merujuk pada studi Le Pochat et al. [26] di konferensi NDSS, Tranco dirancang secara khusus bagi riset pengukuran web agar tahan terhadap manipulasi daftar situs populer (seperti kelemahan Alexa/Umbrella) dengan merata-ratakan peringkat lintas daftar selama 30 hari.
2. **Konsensus Multi-Mesin VirusTotal sebagai Verifikator Ancaman:** Mengacu pada studi pengukuran VirusTotal oleh Peng et al. [27] di ACM IMC, Zhu et al. [28] di USENIX Security, serta Choo et al. [59] di ACM POMACS, VirusTotal mengagregasi lebih dari 70 mesin pemindai keamanan independen. Ketiga studi tersebut menunjukkan bahwa ambang konsensus multi-mesin (misalnya $\ge 2$ mesin mendeteksi berbahaya) secara signifikan menekan kesalahan pelabelan dibanding mengandalkan satu vendor tunggal, sekaligus mencatat bahwa mesin antivirus cenderung fokus pada *malware*/*phishing* sehingga perlu dilengkapi daftar blokir publik kategori konten (pornografi, judi, bajakan) untuk menyaring situs non-malware yang populer.

Pengukuran kinerja dilakukan melalui dua lapis metrik: (1) metrik internal *unsupervised* meliputi *Silhouette Score* oleh Rousseeuw [60], *Davies-Bouldin Index* (DBI) oleh Davies dan Bouldin [61], *Calinski-Harabasz Index* (CHI), serta stabilitas *Adjusted Rand Index* (ARI) oleh Hubert dan Arabie [62]; dan (2) metrik eksternal mengikuti Grandini et al. [32] serta Rainio et al. [33], yakni *Confusion Matrix*, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score*, *Macro-F1*, *ARI*, *NMI*, interval kepercayaan *Bootstrap* 95%, serta uji *McNemar* terkoreksi *Holm-Bonferroni*.

---

## 2.3 Kerangka Pemikiran

Kerangka pemikiran penelitian merangkum keterkaitan antara permasalahan teks web tak berlabel, pembangunan *Data Warehouse Star Schema* terdeduplikasi SHA-256, eksperimen komparatif enam metode tanpa data latih, evaluasi lima dimensi, hingga *deployment* portal web, sebagaimana ditunjukkan pada Gambar 2.2.

![Gambar 2.2 Kerangka Pemikiran Penelitian](../Gambar/v4/gambar_v4_2_2_kerangka_pemikiran.png)

*Gambar 2.2 Kerangka Pemikiran Penelitian*

---

# BAB III: METODOLOGI PENELITIAN

## 3.1 Metodologi Penelitian CRISP-DM

Penelitian ini mengikuti kerangka kerja *Cross-Industry Standard Process for Data Mining* (CRISP-DM) sebagai pedoman rekayasa data, pemodelan, evaluasi, hingga *deployment*. Menurut Schröer et al. [29], CRISP-DM merupakan standar utama penambangan data karena membagi pekerjaan menjadi enam fase yang runtut, yakni *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Temuan ini selaras dengan kajian Brzozowska et al. [30] yang menekankan bahwa proporsi terbesar pekerjaan rekayasa data berada pada fase pemahaman dan persiapan data sebelum pemodelan dijalankan.

Mengacu pada pedoman asli Chapman et al. [57] serta kajian lanjutannya oleh Martínez-Plumed et al. [58], alur CRISP-DM bersifat siklis sehingga evaluasi dapat memicu perbaikan balik ke tahap persiapan data maupun pemodelan. Di lingkungan Institut Teknologi PLN (ITPLN), Afandi et al. [43] turut menerapkan CRISP-DM pada penilaian risiko dan membuktikan keterlacakan proses yang rapi.

Penelitian ini secara khusus membandingkan tiga paradigma kategorisasi teks tanpa data latih berlabel (*zero training labels*): *Clustering* (`M1`, `M2`), *Cosine Similarity* (`M3`, `M4`), serta *Large Language Model* (`M5`, `M6`). Sebagaimana diulas Djunaidi et al. [25], *clustering* membentuk kelompok tanpa label awal sehingga butuh penamaan, sedangkan *Cosine Similarity* yang diteliti Siswipraptini et al. [11] serta *zero-shot* LLM oleh Bozzolan et al. [9] langsung memetakan dokumen ke nama kelas sasaran. Alur enam fase CRISP-DM diperlihatkan secara ringkas pada Gambar 3.1, diikuti *flowchart* formal simbol baku Tabel 7 Pedoman ITPLN 2025 pada Gambar 3.2.

![Gambar 3.1 Alur Metodologi CRISP-DM Enam Fase](../Gambar/v4/gambar_v4_3_1_crisp_dm.png)

*Gambar 3.1 Alur Metodologi CRISP-DM Enam Fase*

![Gambar 3.2 Flowchart Formal Alur Kerja Sistem](../Gambar/v4/gambar_v4_3_2_flowchart_formal.png)

*Gambar 3.2 Flowchart Formal Alur Kerja Sistem*

---

## 3.2 Skema Dua Kelas Risiko

Pemilihan skema kelas harus jujur terhadap bukti yang tersedia dari teks halaman web statis. Istilah *Legal/Ilegal* kurang tepat karena penetapan legalitas adalah wewenang regulator hukum (Komdigi, OJK, atau pengadilan), di mana situs resmi baru dapat saja belum terdaftar sementara situs *phishing* kerap menyalin teks perusahaan sah. Begitu pula istilah *Aman/Tidak Aman*, karena teks statis tidak dapat menjamin keamanan server dari skrip berbahaya tersembunyi, sebaliknya situs pribadi tanpa SSL belum tentu berbahaya.

Oleh karena itu, penelitian ini menetapkan dua kelas operasional, yaitu **Berisiko** dan **Tidak Berisiko**. Batasan indikator konten berisiko merujuk pada UU Nomor 1 Tahun 2024 tentang ITE [46], UU Nomor 4 Tahun 2023 tentang P2SK [47], UU Nomor 28 Tahun 2014 tentang Hak Cipta [48], UU Nomor 44 Tahun 2008 tentang Pornografi [49], Laporan Tahunan Komdigi 2025 [1], Siaran Pers Satgas PASTI OJK [63], [2], serta literatur deteksi ancaman web oleh Aljabri et al. [8], Aljofey et al. [34], Zieni et al. [7], Chen et al. [35], dan Wang et al. [36]. Ringkasan definisi operasional disajikan pada Tabel 3.1.

**Tabel 3.1 Definisi Operasional Dua Kelas Risiko**

| Kelas Risiko | Definisi Operasional | Indikator Utama | Batasan Khusus |
| --- | --- | --- | --- |
| **Berisiko** | Situs yang teks, judul, meta, atau domainnya menunjukkan indikasi aktivitas berbahaya atau terlarang. | Perjudian daring (*slot*, kasino, togel), *phishing* atau penipuan, pinjol tanpa izin OJK, bajakan (*crack*, *mod APK*, *streaming* ilegal), *malware*, dan pornografi [46], [47], [48], [49], [1], [63], [2], [8], [34], [7], [35], [36]. | Khusus pelaku atau penyedia konten berisiko, bukan berita atau edukasi. |
| **Tidak Berisiko** | Situs yang berdasarkan teks dan domain teramati tidak menampilkan indikasi risiko tersebut. | Portal pemerintah, kampus, media berita, bisnis sah, dokumentasi teknologi, perdagangan elektronik resmi, serta artikel edukasi keamanan siber. | Bukan jaminan keamanan teknis mutlak; artinya tidak ada bukti risiko di teks. |

---

## 3.3 Akuisisi Data, *Data Warehouse*, dan SHA-256

### 3.3.1 Pengumpulan Data Paralel

Merujuk Siaran Pers Komdigi tanggal 1 dan 8 Oktober 2026 [3], [4], sebagian besar peladen situs perjudian dan konten negatif berada di luar negeri serta menyebar melalui komentar YouTube. Untuk menjaga keamanan perangkat lokal sekaligus menghindari pemotongan halaman blokir domestik, modul pengumpulan data (`1_Data_Collecting`) dibangun berbahasa Go dengan 35 hingga 40 *goroutine* paralel di VPS Microsoft Azure Singapura menggunakan metode *Breadth-First* dan *Depth-Limited Web Crawling* (kedalaman dua). Pendekatan multi-sumber ini merujuk pada survei *Cyber Threat Intelligence* oleh Sun et al. [50], analisis batas daftar hitam oleh Safi dan Singh [6], serta desain *web mining* oleh Jatnika et al. [24].

Bibit URL dihimpun dari tiga jalur: (1) **YouTube Data API v3** dari deskripsi, komentar, dan bio kanal selaras temuan Kamdan et al. [5] dan Chairat et al. [18]; (2) **Serper Search API** untuk kueri topik rawan dan situs resmi Indonesia; serta (3) **Umpan Publik Terkurasi**, memadukan daftar populer Tranco Top 1 Million oleh Le Pochat et al. [26] dan situs resmi Indonesia bersama umpan ancaman terbuka (OpenPhish, Phishing.Database, HaGeZi TIF, HaGeZi Gambling, dan BlocklistProject Piracy). Pemindai pasif mencatat alamat IP, kode HTTP, status SSL, judul, deskripsi meta, dan teks HTML bersih tanpa menjalankan JavaScript, menghasilkan **107.830 rekaman mentah** (**101.109 situs unik**).

### 3.3.2 *Star Schema Data Warehouse* PostgreSQL 16

Data mentah hasil *crawling* diolah melalui alur *Extract, Transform, Load* (ETL) berbasis Python menuju *Data Warehouse* PostgreSQL 16 mengacu pada kerangka ETL Khan et al. [44] dan pemodelan *Star Schema* Nambiar dan Mundra [45]. Skema bintang memisahkan tabel fakta transaksi di bagian pusat (`fakta_crawl_situs` dan `fakta_hasil_analisis_llm`) yang dikelilingi lima tabel dimensi deskriptif (`dim_situs`, `dim_konten`, `dim_sumber`, `dim_waktu`, dan `dim_kategori`) dengan relasi satu-ke-banyak (`1 : N`) melalui *Primary Key* (PK) dan *Foreign Key* (FK). Dari skema bintang tersebut dibentuk lapisan *Data Mart* bersih (`mart_situs_siap_model`) serta tabel evaluasi (`silver_standard_v4` dan `hasil_komparasi_v4`). Rancangan *Star Schema* diperlihatkan pada Gambar 3.3 dan ringkasan tabelnya pada Tabel 3.2.

![Gambar 3.3 Skema Bintang (Star Schema) Data Warehouse PostgreSQL 16](../Gambar/v4/gambar_v4_3_3_star_schema_dw.png)

*Gambar 3.3 Skema Bintang (Star Schema) Data Warehouse PostgreSQL 16*

**Tabel 3.2 Struktur Tabel *Data Warehouse* PostgreSQL 16**

| No | Nama Tabel | Lapisan | Isi Utama dan Kunci Relasi |
| :-: | --- | :-: | --- |
| 1 | `stg_hasil_crawl` | *Staging* | Menampung 107.830 rekaman mentah arsip VPS beserta status proses ETL. |
| 2 | `dim_situs` | Dimensi | PK `id_situs`, UK `url_kanonikal`, `domain`, `tld`, `ip_address`, `ssl_valid`, `ssl_issuer`. |
| 3 | `dim_konten` | Dimensi | PK `id_konten`, UK `hash_konten` (SHA-256 64 hex), `judul`, `deskripsi_meta`, `teks_bersih`, `bahasa`, `jumlah_kata`. |
| 4 | `dim_sumber` & `dim_waktu` | Dimensi | PK `id_sumber` (asal jalur bibit) dan PK `id_waktu` (tanggal, bulan, kuartal, tahun). |
| 5 | `dim_kategori` | Dimensi | PK `id_kategori`, UK `kode_kategori`, dan `nama_kategori` acuan. |
| 6 | `fakta_crawl_situs` | Fakta | PK `id_fakta_crawl`, FK 4 dimensi, `status_http`, `waktu_respon_ms`, `status_crawl`. |
| 7 | `fakta_hasil_analisis_llm` | Fakta | PK `id_analisis`, FK 4 dimensi, `nama_model`, `output_json` (`JSONB` berindeks GIN). |
| 8 | `mart_situs_siap_model` | *Data Mart* | 31.965 situs bersih (`>= 20` kata) dengan penanda `adalah_konten_unik` (29.883 unik). |
| 9 | `silver_standard_v4` & `hasil_komparasi_v4` | Evaluasi | 300 uji + 100 `dev_100` (*subset* Data Mart) beserta prediksi dan alasan `M1`–`M6`. |

### 3.3.3 Tahapan Deduplikasi dan Formulasi SHA-256

Alur lengkap pengumpulan data, tahapan ETL, dan deduplikasi ditunjukkan pada Gambar 3.4. Satu masalah besar pada korpus web adalah situs *mirror*: puluhan alamat domain berbeda menampilkan isi halaman yang sama persis. Apabila seluruhnya diproses, waktu komputasi dan biaya token terbuang percuma. Oleh karena itu, sistem tidak menghapus duplikat semata dari nama domain, melainkan dari **sidik jari isi konten teks** (gabungan judul, deskripsi meta, dan teks bersih yang sudah diseragamkan huruf kecil serta spasinya) menggunakan fungsi *hash* **SHA-256** sesuai standar NIST FIPS PUB 180-4 [31]:

$$h_i = \text{SHA-256}\!\left(\text{norm}(j_i) \parallel \text{norm}(d_i) \parallel \text{norm}(t_i)\right) \in \{0,1\}^{256} \tag{3.1}$$

Secara operasional, perhitungan SHA-256 atas string masukan $M$ berjalan melalui empat tahapan baku sesuai NIST FIPS PUB 180-4 [31]:
1. ***Padding* dan Pemecahan Blok 512-Bit:** Pesan biner $M$ sepanjang $L$ bit ditambah satu bit `1`, diikuti sejumlah bit `0`, lalu diakhiri bilangan 64-bit penyimpan panjang $L$ sehingga total panjang merupakan kelipatan tepat 512 bit dan dipecah menjadi blok $M^{(1)}, \dots, M^{(N_b)}$.
2. **Penyiapan Jadwal Pesan (*Message Schedule*):** Setiap blok 512-bit dipecah menjadi 16 kata 32-bit ($W_0$ hingga $W_{15}$), lalu diperluas menjadi 64 kata menggunakan operasi geser dan rotasi bit ($\sigma_0$ dan $\sigma_1$): $W_t = \sigma_1(W_{t-2}) + W_{t-7} + \sigma_0(W_{t-15}) + W_{t-16} \pmod{2^{32}}$ untuk $t = 16, \dots, 63$.
3. **Kompresi 64 Putaran:** Delapan variabel kerja 32-bit ($a$ sampai $h$) diinisialisasi dari delapan konstanta awal ($H_0^{(0)}$ sampai $H_7^{(0)}$), lalu diperbarui sebanyak 64 putaran memakai fungsi logika *bitwise* $\text{Ch}(e,f,g)$, $\text{Maj}(a,b,c)$, $\Sigma_0(a)$, $\Sigma_1(e)$, serta konstanta putaran $K_t$.
4. **Penggabungan *Digest* 256-Bit:** Setelah seluruh blok selesai, nilai akhir delapan register digabungkan ($H_0 \parallel H_1 \parallel \dots \parallel H_7$) menghasilkan tepat 256 bit atau **64 karakter heksadesimal** yang disimpan pada kolom unik `hash_konten` di `dim_konten`.

Sebagai bukti nyata dari *Data Warehouse* penelitian ini, dua situs berbeda dinyatakan duplikat apabila menghasilkan nilai `hash_konten` yang persis sama meskipun nama domainnya berlainan. Contoh temuan aktual di PostgreSQL meliputi: (a) 47 domain *mirror* lotere berbeda (`123276[.]com`, `123260[.]com`, `123287[.]com`, dst.) yang seluruhnya memuat judul dan 205 kata identik menghasilkan *hash* tunggal `dfc9566af242031a...`; (b) 57 domain penipuan kedaluwarsa (`1k-dailyprofit-pro[.]com`, `ai-aktienhandel[.]com`, dst.) ber-*hash* sama `42f1f5d2658dd3ba...`; serta (c) 63 domain halaman antrean *anti-bot* (`crackway[.]com`, `poker[.]balkanbet[.]com`, dst.) ber-*hash* sama `30bc0dd5ed4aab61...`. Secara total, penyaringan ini menandai **2.082 duplikat konten lintas domain** (penghematan 6,51%) dari 31.965 situs bersih, menyisakan **29.883 konten unik**.

![Gambar 3.4 Alur Pengumpulan Data, Pipeline ETL, dan Deduplikasi SHA-256](../Gambar/v4/gambar_v4_3_4_arsitektur_etl_sha256.png)

*Gambar 3.4 Alur Pengumpulan Data, Pipeline ETL, dan Deduplikasi SHA-256*

---

## 3.4 Arsitektur Enam Metode Tanpa Data Latih

Seluruh enam metode (`M1`–`M6`) menerima format masukan teks yang 100% seragam dari `mart_situs_siap_model`, yaitu `"Domain | Judul | Deskripsi | Konten"` (maksimal 1.500 karakter) tanpa kolom `tipe_sumber`, `kategori_awal`, maupun hasil VirusTotal guna mencegah kebocoran label (*zero label leakage*). Alur komparatifnya ditunjukkan pada Gambar 3.5 dan ringkasan konfigurasinya pada Tabel 3.3.

![Gambar 3.5 Arsitektur Komparatif Enam Metode Tanpa Data Latih](../Gambar/v4/gambar_v4_3_5_arsitektur_6metode.png)

*Gambar 3.5 Arsitektur Komparatif Enam Metode Tanpa Data Latih*

**Tabel 3.3 Konfigurasi Enam Metode Tanpa Data Latih**

| Kode | Paradigma | Algoritma dan Representasi | Perangkat | Penamaan *Cluster* | Biaya API |
| :-: | :-: | --- | :-: | :-: | :-: |
| `M1` | *Clustering* | TF-IDF (15.000 fitur, unigram–bigram) + *MiniBatch K-Means* ($k = 2$) | CPU lokal | Ya (`dev_100`) | Rp0 |
| `M2` | *Clustering* | *Multilingual SBERT* (384-d) + *MiniBatch K-Means* ($k = 2$) | RTX 3050 | Ya (`dev_100`) | Rp0 |
| `M3` | *Cosine* | TF-IDF + *Cosine Similarity* ke 2 teks deskripsi kelas | CPU lokal | Tidak | Rp0 |
| `M4` | *Cosine* | *Multilingual SBERT* (384-d) + *Cosine Similarity* ke 2 deskripsi kelas | RTX 3050 | Tidak | Rp0 |
| `M5` | LLM Lokal | Ollama `qwen3:4b` (*zero-shot*, $T = 0{,}1$, JSON ketat) | RTX 3050 | Tidak | Rp0 |
| `M6` | LLM *Cloud* | Google `gemini-3.1-flash-lite` (*zero-shot*, $T = 0{,}1$, Pydantic) | *Cloud* API | Tidak | Per token |

### 3.4.1 Representasi TF-IDF dan SBERT

Metode `M1` dan `M3` mengubah teks seragam menjadi vektor bobot kata memakai TF-IDF berskala sublinear (`sublinear_tf = True`, maksimal 15.000 fitur unigram–bigram) dengan formulasi:

$$\text{tfidf}(w, d) = \left(1 + \ln \text{tf}(w, d)\right) \cdot \ln\!\left(\frac{1 + N}{1 + \text{df}(w)}\right) \tag{3.2}$$

di mana $\text{tf}(w, d)$ adalah frekuensi istilah $w$ pada dokumen $d$, $\text{df}(w)$ adalah jumlah dokumen yang memuat $w$, dan $N$ jumlah dokumen korpus, kemudian dinormalisasi ke panjang satuan ($L_2 = 1$). Sementara itu, `M2` dan `M4` memanfaatkan *Sentence-BERT* multibahasa (`paraphrase-multilingual-MiniLM-L12-v2`) dari Reimers dan Gurevych [12], [13] yang memetakan 50+ bahasa ke vektor makna padat 384 dimensi ternormalisasi ($L_2 = 1$).

### 3.4.2 *Clustering MiniBatch K-Means*

Metode `M1` dan `M2` menerapkan *MiniBatch K-Means* oleh Sculley [10] ($k = 2$, `batch_size = 512`, `n_init = 10`) yang meminimalkan jumlah kuadrat jarak vektor dokumen $\mathbf{x}_i$ ke pusat kelompok terdekat $\boldsymbol{\mu}_j$:

$$J = \sum_{j=1}^{k} \sum_{\mathbf{x}_i \in C_j} \|\mathbf{x}_i - \boldsymbol{\mu}_j\|_2^2 \tag{3.3}$$

Guna menjamin *zero leakage*, model *K-Means* hanya dilatih pada korpus di luar 300 situs uji, sedangkan penamaan `Cluster 0` dan `Cluster 1` menuju kelas `Berisiko` atau `Tidak Berisiko` ditetapkan semata-mata menggunakan 100 situs *development* terpisah (`dev_100`).

### 3.4.3 *Cosine Similarity* Berbasis Deskripsi

Metode `M3` (meneruskan gagasan studi dosen ITPLN Siswipraptini et al. [11]) dan `M4` (versi vektor makna SBERT) membandingkan vektor teks situs $\mathbf{v}_i$ terhadap vektor dua deskripsi kelas referensi $\mathbf{r}_c$ (`Berisiko` $c = 1$ dan `Tidak Berisiko` $c = 0$) yang isinya 100% identik (Lampiran B):

$$\cos(\mathbf{v}_i, \mathbf{r}_c) = \frac{\mathbf{v}_i \cdot \mathbf{r}_c}{\|\mathbf{v}_i\|_2 \, \|\mathbf{r}_c\|_2}, \qquad \hat{y}_i = \arg\max_{c \in \{0, 1\}} \cos(\mathbf{v}_i, \mathbf{r}_c) \tag{3.4}$$

### 3.4.4 *Large Language Model* dan JSON Terstruktur

Metode `M5` (Ollama `qwen3:4b` lokal [21] pada GPU RTX 3050 4 GB dengan `think = False`) dan `M6` (Google `gemini-3.1-flash-lite` *cloud* [52], [20] selaras kajian efisiensi Goldenits et al. [41]) melakukan klasifikasi *zero-shot* mengacu Yin et al. [15], Brown et al. [16], dan Liu et al. [51]. Secara arsitektural, keduanya berakar pada Transformer *decoder-only* kanonis Vaswani et al. [14] dan Zhao et al. [17]. Karena bobot layanan *cloud* tertutup, persamaan (3.5) hingga (3.10) menyajikan formulasi teoretis kanonis pemrosesan teks hingga keluaran JSON.

Urutan token subkata $X = (x_1, \dots, x_n)$ dari kosakata $\mathcal{V}$ dipetakan menjadi matriks awal $H^{(0)}$ melalui lapisan *embedding* $E(X)$ dan posisi $P$ (model modern seperti Qwen3 mengadopsi *Rotary Position Embedding* atau RoPE pada proyeksi *attention* [21], [17]):

$$H^{(0)} = E(X) + P, \quad H^{(0)} \in \mathbb{R}^{n \times d_{\text{model}}} \tag{3.5}$$

Pada setiap lapisan *decoder* ke-$l$, matriks diproyeksikan menjadi *Query* ($Q$), *Key* ($K$), dan *Value* ($V$) dengan masker kausal $M$ melalui *Causal Scaled Dot-Product* dan *Multi-Head Self-Attention* [14], [17]:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V \tag{3.6}$$

$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h) W^O, \quad \text{head}_r = \text{Attention}(Q W_r^Q, K W_r^K, V W_r^V) \tag{3.7}$$

Keluaran *attention* diteruskan melewati koneksi residual, normalisasi lapisan, dan *Feed-Forward Network* (FFN) di seluruh $L$ lapisan (dengan variasi *Pre-RMSNorm* dan SwiGLU pada model mutakhir [17]):

$$\tilde{H}^{(l)} = \text{LayerNorm}\!\left(H^{(l-1)} + \text{MultiHead}(H^{(l-1)})\right), \qquad H^{(l)} = \text{LayerNorm}\!\left(\tilde{H}^{(l)} + \text{FFN}(\tilde{H}^{(l)})\right) \tag{3.8}$$

Agar hasil langsung patuh skema tabel basis data sesuai Liu et al. [22], Shen et al. [53], dan Tam et al. [54], pembatasan format JSON mengikuti prinsip *Constrained Decoding* berbasis *Finite-State Machine* Willard dan Louf [23] yang memasking *logit* pelanggar skema $z_{t,v}$ menjadi $-\infty$ sebelum perhitungan probabilitas *softmax* berskala *temperature* $T = 0{,}1$:

$$\tilde{z}_{t,v} = \begin{cases} z_{t,v}, & \text{jika } v \in \mathcal{V}_{\text{valid}}(s_t) \\ -\infty, & \text{jika } v \notin \mathcal{V}_{\text{valid}}(s_t) \end{cases} \tag{3.9}$$

$$P(y_t \mid X, y_{<t}) = \frac{\exp(\tilde{z}_{t, y_t} / T)}{\sum_{v \in \mathcal{V}} \exp(\tilde{z}_{t, v} / T)} \tag{3.10}$$

Skema keluaran JSON terstruktur bagi `M5` dan `M6` sekaligus menyediakan penjelasan ringkas (*classifier-explainer* Rashid et al. [37]), dirangkum pada Tabel 3.4 serta dilengkapi contoh perhitungan manual langkah demi langkah pada Lampiran E.

**Tabel 3.4 Spesifikasi Skema Keluaran JSON LLM**

| No | Atribut JSON | Tipe dan Batasan | Fungsi dalam Sistem |
| :-: | --- | --- | --- |
| 1 | `kategori_risiko` | `enum ["Berisiko", "Tidak Berisiko"]` | Keputusan kategori utama yang dibandingkan dengan `M1`–`M4`. |
| 2 | `tingkat_keyakinan` | `number` (`0,0` sampai `1,0`) | Estimasi keyakinan model terhadap klasifikasi. |
| 3 | `alasan_singkat` | `string` (1 kalimat Indonesia) | Ringkasan bukti tekstual untuk audit kesalahan dan peninjauan. |

---

## 3.5 Evaluasi Lima Dimensi dan *Deployment*

### 3.5.1 Metrik Internal dan Skalabilitas

Evaluasi kualitas struktur kelompok tanpa label pada seluruh 29.883 konten unik menggunakan *Silhouette Score* oleh Rousseeuw [60], *Davies-Bouldin Index* (DBI) oleh Davies dan Bouldin [61], *Calinski-Harabasz Index* (CHI), serta stabilitas *Adjusted Rand Index* (ARI) oleh Hubert dan Arabie [62] lintas lima *random seed* (`42, 101, 202, 303, 404`):

$$S = \frac{1}{N} \sum_{i=1}^{N} \frac{b_i - a_i}{\max(a_i, b_i)} \tag{3.11}$$

$$\text{DBI} = \frac{1}{k} \sum_{i=1}^{k} \max_{j \neq i} \left( \frac{s_i + s_j}{d_{ij}} \right) \tag{3.12}$$

$$\text{ARI} = \frac{\text{RI} - \mathbb{E}[\text{RI}]}{\max(\text{RI}) - \mathbb{E}[\text{RI}]} \tag{3.13}$$

Metrik internal dihitung pada dua ruang vektor sekaligus (SBERT 384-d dan TF-IDF SVD 100-d) agar terbebas dari bias ruang representasi, disertai uji skalabilitas waktu, *throughput*, RAM, dan VRAM pada 6 skala (`100` hingga `29.883` dokumen).

### 3.5.2 Protokol *Silver Standard* dari Big Data

Seluruh **300 situs *Silver Standard* (`150 Berisiko` + `150 Tidak Berisiko`)** dan **100 situs `dev_100` terpisah** diambil **100% langsung dari *subset* Big Data peneliti sendiri** (`mart_situs_siap_model`, 29.883 konten unik hasil *crawling* Go, minimal 40 kata, `seed = 42`) tanpa menambahkan satu pun URL baru dari luar korpus.

Agar terbebas dari bias pelabelan manual satu mahasiswa, penetapan label memanfaatkan konsensus objektif pihak ketiga yang kokoh secara literatur:
1. **Justifikasi Ilmiah Tranco:** Peringkat Tranco yang dirancang Le Pochat et al. [26] (NDSS 2019) merupakan standar riset pengukuran web tahan manipulasi karena merata-ratakan peringkat lintas sumber selama 30 hari.
2. **Justifikasi Ilmiah VirusTotal dan Daftar Blokir Publik:** Mengacu pada studi Peng et al. [27] (ACM IMC), Zhu et al. [28] (USENIX Security), dan Choo et al. [59] (ACM POMACS), VirusTotal menghimpun lebih dari 70 mesin pemindai keamanan independen sehingga ambang konsensus multi-mesin ($\ge 2$ mesin untuk ancaman *phishing*/*malware*) jauh lebih andal daripada vendor tunggal. Namun, ketiga studi tersebut juga mencatat bahwa mesin antivirus fokus pada *malware* dan tidak selalu menandai situs populer bermuatan pornografi, judi, atau bajakan. Oleh sebab itu, pada Versi 4 penyaringan kelas `Tidak Berisiko` diperkuat secara objektif tanpa campur tangan prediksi LLM menggunakan **tujuh daftar blokir publik terbuka** (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, serta BlocklistProject Gambling, Piracy, Fraud, dan Abuse) ditambah wajib lolos pemeriksaan kategori penuh VirusTotal (`malicious = 0`, `suspicious = 0`, dan bebas tag risiko).

Ketepatan keenam metode diukur menggunakan *Confusion Matrix* $2 \times 2$, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score*, *Macro-F1*, *ARI*, dan *NMI* sesuai Grandini et al. [32] serta Rainio et al. [33]:

$$\text{Accuracy} = \frac{TP + TN}{N}, \quad \text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} \tag{3.14}$$

Ketidakpastian dihitung lewat *Bootstrap* 95% CI (2.000 ulangan), sedangkan signifikansi antar-metode diuji dengan uji *McNemar* berpasangan terkoreksi *Holm-Bonferroni* ($\alpha = 0{,}05$) [33].

### 3.5.3 Cakupan Pengujian, Lingkungan, dan Portal Web

Untuk menjaga kejujuran metodologis terkait cakupan korpus: metode ringan lokal **`M1`–`M4` dijalankan penuh pada seluruh 29.883 konten unik**, sedangkan kedua LLM (**`M5` dan `M6`**) dijalankan pada **300 situs *Silver Standard*** (plus 50 situs uji stabilitas/`batch`) dan diproyeksikan ke 29.883 situs dari laju aktual mengingat waktu proses GPU 4 GB dan batas kuota harian API. Ringkasan lima dimensi evaluasi dirangkum pada Tabel 3.5 dan spesifikasi perangkat keras pada Tabel 3.6.

**Tabel 3.5 Matriks Evaluasi Lima Dimensi *Data Engineering***

| No | Dimensi Evaluasi | Metrik Utama | Cakupan Data |
| :-: | --- | --- | --- |
| 1 | Struktur Internal | *Silhouette*, DBI, CHI (SBERT & TF-IDF SVD), 5-*seed* ARI. | 29.883 (`M1`–`M4`) & 300 (`M1`–`M6`). |
| 2 | Ketepatan Eksternal | *Accuracy*, *Precision*, *Recall*, *F1*, *Macro-F1*, ARI, NMI, 95% CI, *McNemar*. | 300 *Silver Standard v4* (`M1`–`M6`). |
| 3 | Skalabilitas Waktu | Kurva waktu (`100`–`29.883`), *throughput* (dok/dtk), proyeksi penuh. | 6 skala aktual (`M1`–`M4`) & proyeksi (`M5`–`M6`). |
| 4 | Sumber Daya & Biaya | RAM (MB), puncak VRAM RTX 3050 (MiB), token, biaya (USD/IDR). | Lokal RTX 3050 & Gemini API. |
| 5 | Kesiapan Produksi | Kebutuhan penamaan *cluster*, valid JSON, studi kasus, uji *Black-Box*. | 6 metode + portal Next.js (8 skenario). |

**Tabel 3.6 Spesifikasi Lingkungan dan Parameter Eksperimen**

| No | Komponen | Spesifikasi Aktual |
| :-: | --- | --- |
| 1 | Peladen Akuisisi | VPS Microsoft Azure Singapura (Ubuntu Linux, Go `collector_linux`, 35–40 *goroutine*). |
| 2 | Mesin Lokal | Laptop Windows, Intel Core i5-12500H, RAM 16 GB, NVIDIA GeForce RTX 3050 (4 GB VRAM). |
| 3 | Basis Data & Perangkat Lunak | Docker PostgreSQL 16 (port `5433`), Python 3.13 (`torch+cu128`, `sentence-transformers`, `scikit-learn`, `google-genai`), Ollama (`qwen3:4b`), Next.js 15 (port `3005`). |
| 4 | Parameter Reproduksibilitas | `seed = 42`, 5 *seed* stabilitas, teks 1.500 karakter, TF-IDF 15.000 fitur, SBERT 384-d, LLM $T = 0{,}1$, *Bootstrap* 2.000 ulangan, *Holm-Bonferroni* ($\alpha = 0{,}05$). |

Pada fase *Deployment*, alur pemeriksaan otomatis dan hasil *Data Warehouse* diwujudkan pada portal web Next.js (`4_Hasil/aplikasi_web/`, port `3005`) dan diuji memakai **8 skenario *Black-Box*** (`BB-01` hingga `BB-08`), mencakup fungsi normal, validasi masukan kosong/format domain, serta proteksi anti-SSRF (`127.0.0.1` dan `169.254.169.254`).

---

# BAB IV: HASIL DAN PEMBAHASAN

## 4.1 Hasil Akuisisi Data, *Data Warehouse*, dan *Silver Standard*

### 4.1.1 Hasil Akuisisi, *Preprocessing*, dan *Data Mart*

Eksekusi pengumpul data paralel berbahasa Go pada VPS Microsoft Azure Singapura menghimpun **107.830 rekaman mentah** dalam total waktu pemrosesan aktif sekitar 65 menit, mencakup **101.109 situs unik**. Karena banyak domain berisiko berumur pendek atau diblokir di tingkat peladen, hanya **43.433 rekaman (40,28%)** yang mengembalikan respons HTTP sukses dan halaman HTML utuh, sedangkan sisanya berupa domain mati, *timeout*, galat HTTP, atau berkas non-HTML.

Seluruh arsip mentah kemudian diolah melalui alur ETL Python menuju *Data Warehouse Star Schema* PostgreSQL 16 (pembersihan *markup* HTML, kanonikalisasi URL, dan penyaringan ketat `status_crawl = 'sukses'` minimal 20 kata) ditambah 10 hasil inspeksi portal web, menghasilkan *Data Mart* (`mart_situs_siap_model`) sebanyak **31.965 situs bersih**. Deduplikasi berbasis sidik jari kriptografis SHA-256 [31] pada gabungan judul, deskripsi meta, dan teks bersih mendeteksi **2.082 duplikat konten lintas domain** (penghematan beban **6,51%**) dan menyisakan **29.883 konten unik siap pemodelan**. Ringkasan penyaringan hulu ke hilir disajikan pada Tabel 4.1.

**Tabel 4.1 Ringkasan Akuisisi Data dan Pembentukan *Data Mart***

| No | Tahapan *Pipeline* | Jumlah | Keterangan |
| :-: | --- | :-: | --- |
| 1 | Rekaman mentah (`stg_hasil_crawl`) | 107.830 | Dihimpun dari YouTube API, Serper Search, dan umpan publik di VPS Singapura. |
| 2 | Situs unik terindeks (`dim_situs`) | 101.109 | Setelah kanonikalisasi alamat URL dan penghapusan parameter pelacakan. |
| 3 | Rekaman HTTP `sukses` | 43.433 | 40,28% dari total kunjungan; sisanya mati, *timeout*, atau non-HTML. |
| 4 | Situs bersih (`mart_situs_siap_model`) | 31.965 | Lolos syarat `sukses` dan minimal 20 kata (31.955 VPS + 10 portal web). |
| 5 | Duplikat konten lintas domain (SHA-256) | 2.082 | 6,51% situs *mirror* berteks identik ditandai agar tidak diproses berulang. |
| 6 | **Konten unik (`adalah_konten_unik`)** | **29.883** | Korpus penuh uji skalabilitas dan sumber *subset* *Silver Standard*. |

### 4.1.2 Profil dan Audit Anomali *Silver Standard*

Seluruh **300 situs *Silver Standard*** (`150 Berisiko` dan `150 Tidak Berisiko`) serta **100 situs `dev_100` terpisah** (khusus penamaan kelompok *K-Means*) merupakan **100% himpunan bagian (*subset*) dari 29.883 konten unik Big Data peneliti sendiri** (`mart_situs_siap_model`, minimal 40 kata, `seed = 42`), tanpa menarik satu pun URL dari luar korpus *crawling*. Acuan objektif memakai peringkat Tranco oleh Le Pochat et al. [26], daftar ancaman publik, serta konsensus multi-mesin VirusTotal sebagaimana dikaji Peng et al. [27], Zhu et al. [28], dan Choo et al. [59].

Sebagai respons atas kebutuhan validasi silang anomali acuan, dilakukan audit objektif terhadap kelompok `Tidak Berisiko` Versi 3. Pemeriksaan memperlihatkan bahwa mesin antivirus VirusTotal berfokus pada *malware* dan tidak selalu mengisi tag kategori pada domain populer bermuatan pornografi atau taruhan, sehingga 12 domain Tranco berisiko sempat lolos sebagai `Tidak Berisiko` pada Versi 3. Agar terbebas dari bias konfirmasi (*confirmation bias*), penyaringan ulang pada Versi 4 dilakukan **0% berdasarkan prediksi LLM**, melainkan murni menggunakan tujuh daftar blokir publik pihak ketiga (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, serta BlocklistProject Gambling, Piracy, Fraud, dan Abuse) ditambah pemeriksaan kategori penuh VirusTotal (`malicious = 0`, `suspicious = 0`, dan bebas tag risiko).

Hasil audit objektif tersebut menyingkirkan tepat **12 domain anomali** dari Versi 3, terdiri atas 10 domain pornografi (antara lain `www[.]arbada[.]com`, `www[.]dafreeporn[.]com`, `familyporner[.]com`, `www[.]eporner[.]com`, dan `myhentaigallery[.]com`), 1 situs taruhan olahraga global (`betway[.]com`), serta 1 domain penyalahgunaan (`www[.]above[.]com`). Ketiga belas kandidat pengganti ditarik secara acak deterministik (`seed = 42`) dari sisa Tranco di *Data Mart* 29.883 hingga terpilih **12 domain bersih terverifikasi** (seperti `www[.]goguardian[.]com`, `foursquare[.]com`, `www[.]aaas[.]org`, `www[.]eia[.]gov`, `gzip[.]org`, dan `www[.]vodafone[.]cz`). Himpunan uji akhir sangat multibahasa dengan sepuluh bahasa terbanyak meliputi Inggris (169 situs), Portugis (15), Jerman (13), Mandarin (12), Vietnam (10), Indonesia (10), Korea (8), Polandia (8), Spanyol (7), dan Rusia (7). Komposisi akhir dirangkum pada Tabel 4.2.

**Tabel 4.2 Komposisi *Silver Standard* Teraudit (`N = 300`) dan `dev_100`**

| Kelas Risiko | Sumber Terkurasi (*Subset* 29.883) | Syarat Konsensus Objektif Pihak Ketiga | Uji | `dev_100` |
| :-: | --- | --- | :-: | :-: |
| **Tidak Berisiko** | `tranco_top1m` / `daftar_aman_id` | Bebas 7 daftar blokir publik, `malicious = 0`, `suspicious = 0`, bebas tag risiko VT. | 150 | 50 |
| **Berisiko** | `hagezi_tif` | Tercatat di umpan intelijen ancaman dan `vt_malicious >= 2`. | 70 | 15 |
| **Berisiko** | `phishing_database` & `openphish` | Tercatat di umpan *phishing* (`21` + `4` situs) dan `vt_malicious >= 2`. | 25 | 10 |
| **Berisiko** | `hagezi_gambling` | Tercatat di daftar judi dan (`malicious >= 1` atau `suspicious >= 1` atau tag judi VT). | 35 | 20 |
| **Berisiko** | `blocklist_piracy` | Tercatat di daftar bajakan dan (`malicious >= 1` atau `suspicious >= 1` atau tag bajakan VT). | 20 | 5 |
| **Total** | **Enam Sumber *Data Mart*** | **100% Konsensus Objektif Non-LLM (12 Anomali v3 Diganti)** | **300** | **100** |

---

## 4.2 Evaluasi Lima Dimensi *Data Engineering*

### 4.2.1 Cakupan Korpus dan Kualitas Internal *Unsupervised*

Menjawab pertanyaan cakupan pemrosesan korpus secara transparan: keempat metode lokal ringan (**`M1`–`M4`**) telah dijalankan penuh pada **seluruh 29.883 konten unik *Data Mart***, sedangkan kedua LLM (**`M5` dan `M6`**) dijalankan pada **300 situs *Silver Standard*** (beserta 50 situs uji kestabilan/`batch`) dan diproyeksikan linear ke 29.883 situs akibat waktu eksekusi berurutan GPU 4 GB (`34,93 jam` untuk `M5`) serta batas kuota harian API gratis (`M6`).

Pada skala penuh **29.883 situs**, sebaran hasil kategorisasi masing-masing metode lokal adalah: `M1` (*TF-IDF K-Means*) menempatkan `17.048` situs (`57,05%`) ke Cluster 1 dan `12.835` (`42,95%`) ke Cluster 0; `M2` (*SBERT K-Means*) menempatkan `7.704` situs (`25,78%`) ke Cluster 1 dan `22.179` (`74,22%`) ke Cluster 0; `M3` (*TF-IDF Cosine*) melabeli `18.459` situs (`61,77%`) sebagai `Berisiko` dan `11.424` (`38,23%`) sebagai `Tidak Berisiko`; sedangkan `M4` (*SBERT Cosine*) melabeli `21.540` situs (`72,08%`) sebagai `Berisiko` dan `8.343` (`27,92%`) sebagai `Tidak Berisiko`. Pengukuran kualitas struktur internal tanpa label memakai *Silhouette Score* [60], *Davies-Bouldin Index* (DBI) [61], *Calinski-Harabasz Index* (CHI), dan stabilitas 5-*seed* *Adjusted Rand Index* (ARI) [62] dirangkum pada Tabel 4.3.

**Tabel 4.3 Kualitas Struktur Internal pada 29.883 Konten Unik (`M1`–`M4`)**

| Metode | Prop. Kelas 1 | Stabilitas 5-*Seed* | Sil. SBERT | DBI SBERT | CHI SBERT | Sil. TF-IDF | DBI TF-IDF |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 57,05% | 0,4928 | 0,0516 | 6,999 | 599,5 | **0,1473** | **3,075** |
| `M2` SBERT + K-Means | 25,78% | 0,7560 | **0,0790** | **3,473** | **1.742,4** | 0,0693 | 5,549 |
| `M3` TF-IDF + Cosine | 61,77% | **1,0000** | 0,0435 | 7,495 | 502,3 | 0,0350 | 5,796 |
| `M4` SBERT + Cosine | 72,08% | **1,0000** | 0,0730 | 5,628 | 764,0 | 0,0058 | 7,861 |

Tabel 4.3 dan Gambar 4.1 menampakkan dua temuan krusial:
1. **Ketidakstabilan *K-Means* melawan Sifat Deterministik *Cosine*:** Pada skala penuh 29.883 situs, `M1` sangat sensitif terhadap pemilihan *seed* awal (`ARI = 0,4928`) dan `M2` cukup moderat (`0,7560`), sedangkan `M3` dan `M4` 100% stabil (`1,0000`).
2. **Metrik Internal Tidak Menjamin Akurasi Bisnis:** Pada Gambar 4.1 (`N = 300`), `M4` (*SBERT Cosine*) dan `M2` (*SBERT K-Means*) justru memiliki *Silhouette Score* ruang SBERT lebih tinggi (`0,0565` dan `0,0473`) dibanding kedua LLM (`M5` `0,0365` dan `M6` `0,0393`). Namun, kesesuaian aktual terhadap kelas risiko (ARI eksternal) berbalik drastis: `M6` melesat ke `0,4250` dan `M5` ke `0,2347`, jauh melampaui `M4` (`0,0650`) maupun `M1` (`0,0513`). Bukti ini menegaskan bahwa pemisahan jarak vektor semata tidak cukup mengukur ketepatan kategorisasi risiko.

![Gambar 4.1 Perbandingan Struktur Internal melawan Kesesuaian Kategori Risiko](../Gambar/v4/gambar_v4_4_1_internal_vs_eksternal.png)

*Gambar 4.1 Perbandingan Struktur Internal melawan Kesesuaian Kategori Risiko*

### 4.2.2 Ketepatan Eksternal (`N = 300`) dan Uji *McNemar*

Evaluasi eksternal enam metode pada *Silver Standard* Versi 4 teraudit (`N = 300`) mengikuti formulasi Grandini et al. [32] dan Rainio et al. [33]. Guna menjaga bebas kebocoran data, pemetaan nama kelompok `M1` dan `M2` dilakukan murni lewat `dev_100` (pada `M1`, Cluster 1 memuat 67,27% situs berisiko dibanding 28,89% di Cluster 0; pada `M2`, Cluster 1 memuat 82,76% dibanding 36,62%). Hasil lengkap ditampilkan pada Tabel 4.4 (dengan kolom *Accuracy* ringkas satu nilai dan interval kepercayaan 95% CI dicatat pada keterangan tabel serta batang galat Gambar 4.2), diikuti *Confusion Matrix* pada Gambar 4.3.

**Tabel 4.4 Perbandingan Kinerja Enam Metode pada *Silver Standard* Teraudit (`N = 300`)**

| Metode | Accuracy (%) | Prec. (%) | Rec. (%) | Spec. (%) | F1 Risiko (%) | Macro-F1 (%) | ARI | NMI |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 61,67% | 62,96 | 56,67 | 66,67 | 59,65 | 61,57 | 0,0513 | 0,0402 |
| `M2` SBERT + K-Means | 67,67% | 87,32 | 41,33 | 94,00 | 56,11 | 65,26 | 0,1227 | 0,1527 |
| `M3` TF-IDF + Cosine | 68,33% | 67,97 | 69,33 | 67,33 | 68,65 | 68,33 | 0,1315 | 0,0993 |
| `M4` SBERT + Cosine | 63,00% | 59,33 | **82,67** | 43,33 | 69,08 | 61,51 | 0,0650 | 0,0627 |
| `M5` LLM Lokal Qwen3 4B | 74,33% | 89,25 | 55,33 | 93,33 | 68,31 | 73,37 | 0,2347 | 0,2331 |
| **`M6` LLM *Cloud* Gemini 3.1** | **82,67%** | **93,75** | 70,00 | **95,33** | **80,15** | **82,38** | **0,4250** | **0,3855** |

*Catatan 95% CI Bootstrap (2.000 ulangan) untuk Accuracy: `M1` [56,33%; 67,00%], `M2` [62,33%; 73,00%], `M3` [62,67%; 73,33%], `M4` [57,66%; 68,33%], `M5` [69,67%; 79,00%], dan `M6` [78,33%; 86,67%].*

![Gambar 4.2 Perbandingan Kinerja Enam Metode pada Silver Standard Teraudit (N = 300)](../Gambar/v4/gambar_v4_4_2_perbandingan_6metode.png)

*Gambar 4.2 Perbandingan Kinerja Enam Metode pada Silver Standard Teraudit (N = 300)*

![Gambar 4.3 Confusion Matrix Dua Kelas pada Enam Metode (N = 300)](../Gambar/v4/gambar_v4_4_3_confusion_matrix_6metode.png)

*Gambar 4.3 Confusion Matrix Dua Kelas pada Enam Metode (N = 300)*

Dampak audit objektif 12 anomali Tranco dari Versi 3 ke Versi 4 sangat meyakinkan secara ilmiah: **seluruh enam metode mengalami peningkatan akurasi serentak** (`M1` dari 50,00% menjadi 61,67%; `M2` dari 62,33% menjadi 67,67%; `M3` dari 65,67% menjadi 68,33%; `M4` dari 60,33% menjadi 63,00%; `M5` dari 71,33% menjadi 74,33%; dan `M6` dari 79,33% melonjak menjadi **`82,67%`** dengan *F1-Berisiko* **`80,15%`**, *Precision* **`93,75%`**, serta *Specificity* **`95,33%`**). Kenaikan serentak lintas seluruh paradigma ini membuktikan bahwa ke-12 situs tersebut memang merupakan anomali label pada Versi 3, bukan hasil pemilihan data yang menguntungkan satu model tertentu.

Rincian ketepatan deteksi tiap metode pada empat kelompok sumber serta uji stabilitas pengulangan dirangkum pada Tabel 4.5 dan Gambar 4.4.

**Tabel 4.5 Ketepatan Deteksi per Jenis Ancaman dan Stabilitas Prediksi**

| Metode | Phishing / TIF (95) | Judi Online (35) | Bajakan (20) | Tranco / Resmi (150) | Stabilitas / Konsistensi |
| --- | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 51,58% (49) | 80,00% (28) | 40,00% (8) | 66,67% (100) | ARI 5-*seed* uji = `0,9146` |
| `M2` SBERT + K-Means | 23,16% (22) | 94,29% (33) | 35,00% (7) | 94,00% (141) | ARI 5-*seed* uji = `0,8314` |
| `M3` TF-IDF + Cosine | 57,89% (55) | 94,29% (33) | 80,00% (16) | 67,33% (101) | Deterministik (`1,0000`) |
| `M4` SBERT + Cosine | **72,63%** (69) | **100,00%** (35) | **100,00%** (20) | 43,33% (65) | Deterministik (`1,0000`) |
| `M5` LLM Lokal Qwen3 4B | 33,68% (32) | **100,00%** (35) | 80,00% (16) | 93,33% (140) | Ulang 50 situs: **100,0%** (`ARI=1,00`) |
| `M6` LLM *Cloud* Gemini 3.1 | 56,84% (54) | 97,14% (34) | 85,00% (17) | **95,33%** (143) | `batch=1` vs `10` (50): **100,0%** (`ARI=1,00`) |

![Gambar 4.4 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko (N = 300)](../Gambar/v4/gambar_v4_4_4_recall_per_ancaman.png)

*Gambar 4.4 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko (N = 300)*

Dari Tabel 4.5 tampak bahwa `M4` (*SBERT Cosine*) dan `M5` (*Qwen3 4B*) mendeteksi **100% situs Judi Online** (`35/35`), dan `M4` juga menyapu bersih **100% situs Bajakan** (`20/20`), namun `M4` mengorbankan *Specificity* (`43,33%`, 85 *false positive*). Sebaliknya, kedua LLM (`M5` dan `M6`) mempertahankan *Specificity* di atas `93%` sekaligus mencapai stabilitas sempurna **100,0%** pada uji ulangan 50 situs (`M5`) maupun uji `batch = 1` melawan `batch = 10` (`M6`, `ARI = 1,0000`, tanpa kontaminasi lintas-situs).

Untuk menguji apakah selisih ketepatan antar-metode bermakna secara statistik, dijalankan uji *McNemar* berpasangan terkoreksi *Holm-Bonferroni* ($\alpha = 0{,}05$) seperti disajikan pada Tabel 4.6 (contoh perhitungan manual `M6` vs `M5` tersedia di Lampiran E).

**Tabel 4.6 Hasil Uji *McNemar* Berpasangan Terkoreksi *Holm-Bonferroni* (`N = 300`)**

| No | Pasangan Metode | $n_{10}$ | $n_{01}$ | $\chi^2$ | *p-value* | Ambang Holm | Signifikan? |
| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | `M6` (Gemini 3.1) vs `M5` (Qwen3 4B) | 31 | 6 | 15,57 | 0,00004 | 0,00833 | **Ya** |
| 2 | `M6` (Gemini 3.1) vs `M4` (SBERT Cosine) | 85 | 26 | 30,31 | <0,00001 | 0,00500 | **Ya** |
| 3 | `M6` (Gemini 3.1) vs `M3` (TF-IDF Cosine) | 67 | 24 | 19,38 | 0,00001 | 0,00714 | **Ya** |
| 4 | `M6` (Gemini 3.1) vs `M2` (SBERT K-Means) | 54 | 9 | 30,73 | <0,00001 | 0,00556 | **Ya** |
| 5 | `M6` (Gemini 3.1) vs `M1` (TF-IDF K-Means) | 87 | 24 | 34,63 | <0,00001 | 0,00625 | **Ya** |
| 6 | `M5` (Qwen3 4B) vs `M4` (SBERT Cosine) | 77 | 43 | 9,08 | 0,00245 | 0,01000 | **Ya** |
| 7 | `M5` (Qwen3 4B) vs `M3` (TF-IDF Cosine) | 54 | 36 | 3,21 | 0,07255 | 0,01250 | Tidak |
| 8 | `M4` (SBERT Cosine) vs `M3` (TF-IDF Cosine) | 40 | 56 | 2,34 | 0,12535 | 0,02500 | Tidak |
| 9 | `M4` (SBERT Cosine) vs `M2` (SBERT K-Means) | 62 | 76 | 1,22 | 0,26839 | 0,05000 | Tidak |
| 10 | `M2` (SBERT K-Means) vs `M1` (TF-IDF K-Means) | 58 | 40 | 2,95 | 0,08541 | 0,01667 | Tidak |

Tabel 4.6 membuktikan bahwa **`M6` (`gemini-3.1-flash-lite`) unggul secara sangat signifikan atas seluruh lima metode lainnya** ($p \le 0{,}00004$), sedangkan **`M5` (`qwen3:4b`)** unggul signifikan atas `M4` ($p = 0{,}00245$) dan mencatat selisih +6,00 poin% atas `M3` ($p = 0{,}07255$). Hal ini sejalan dengan literatur representasi multibahasa Reimers dan Gurevych [13] serta efisiensi model bahasa ringan oleh Goldenits et al. [41].

### 4.2.3 Skalabilitas, Sumber Daya RAM/VRAM, dan Biaya

Hasil pengukuran waktu pemrosesan pada enam skala data (`100` hingga `29.883` situs unik) menggunakan mesin lokal (Core i5-12500H, 16 GB RAM, RTX 3050 4 GB VRAM) beserta proyeksi linear bagi `M5` dan `M6` disajikan pada Tabel 4.7 dan Gambar 4.5. Konsumsi memori, kepatuhan format JSON, dan proyeksi biaya (tarif acuan USD 0,10/1 juta token masuk dan USD 0,40/1 juta token keluar, rata-rata 512,1 token masuk dan 79,7 token keluar pada `M6`) dirangkum pada Tabel 4.8 serta kurva *trade-off* Gambar 4.6.

**Tabel 4.7 Skalabilitas Waktu Pemrosesan dari 100 hingga 29.883 Situs**

| Metode | 100 | 500 | 1.000 | 5.000 | 10.000 | 29.883 Situs (Laju) |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means (CPU) | 0,25 dtk | 0,44 dtk | 0,82 dtk | 3,64 dtk | 6,89 dtk | **20,12 dtk** (1.485,5/dtk) |
| `M2` SBERT + K-Means (GPU) | 0,34 dtk | 1,24 dtk | 2,30 dtk | 11,10 dtk | 21,25 dtk | **63,47 dtk** (470,8/dtk) |
| `M3` TF-IDF + Cosine (CPU) | **0,09 dtk** | **0,32 dtk** | **0,63 dtk** | **3,18 dtk** | **6,42 dtk** | **18,37 dtk** (1.626,7/dtk) |
| `M4` SBERT + Cosine (GPU) | 0,22 dtk | 1,08 dtk | 2,14 dtk | 10,75 dtk | 21,04 dtk | **62,87 dtk** (475,3/dtk) |
| `M5` LLM Lokal Qwen3 4B* | 420,8 dtk | 2.103,9 dtk | 4.207,7 dtk | 21.038 dtk | 42.077 dtk | **34,93 jam** (0,238/dtk) |
| `M6` LLM *Cloud* Gemini 3.1* | 27,9 dtk | 139,5 dtk | 278,9 dtk | 1.394,5 dtk | 2.789,0 dtk | **2,32 jam** (3,585/dtk) |

*Catatan: Waktu `M1`–`M4` diukur langsung penuh hingga 29.883 situs; waktu `M5` dan `M6` diproyeksikan linear dari laju aktual 300 situs.*

![Gambar 4.5 Kurva Skalabilitas Waktu Pemrosesan M1-M6 (100 hingga 29.883 Situs)](../Gambar/v4/gambar_v4_4_5_skalabilitas_waktu.png)

*Gambar 4.5 Kurva Skalabilitas Waktu Pemrosesan M1-M6 (100 hingga 29.883 Situs)*

**Tabel 4.8 Konsumsi RAM, VRAM, Kepatuhan JSON, dan Estimasi Biaya**

| Metode | RAM (MB) | Puncak VRAM | Valid JSON | Biaya / 1.000 | Proyeksi 29.883 |
| --- | :-: | :-: | :-: | :-: | :-: |
| `M1` TF-IDF + K-Means | 2.023,3 | 0 MiB (CPU) | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M2` SBERT + K-Means | 2.022,3 | 977 MiB | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M3` TF-IDF + Cosine | 2.135,3 | 0 MiB (CPU) | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M4` SBERT + Cosine | 2.158,7 | 977 MiB | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M5` LLM Lokal Qwen3 4B | 1.755,8 | 2.347 MiB | 99,67% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M6` LLM *Cloud* Gemini 3.1 | 366,9 | 0 MiB (API) | **100,00%** | USD 0,0831 (~Rp1.330) | USD 2,48 (~Rp39.700) |

![Gambar 4.6 Trade-Off Kecepatan Komputasi melawan F1-Score Risiko (M1-M6)](../Gambar/v4/gambar_v4_4_6_tradeoff_kecepatan.png)

*Gambar 4.6 Trade-Off Kecepatan Komputasi melawan F1-Score Risiko (M1-M6)*

Terlihat kontras *trade-off* yang tegas: `M3` menuntaskan seluruh 29.883 situs hanya dalam **18,37 detik** di CPU tanpa GPU, dan `M4` dalam **62,87 detik** dengan puncak VRAM kurang dari 1 GB (`977 MiB`). Sementara itu, `M6` mencapai **100,00% kepatuhan JSON (`300/300`, 0 blokir filter)** karena domain pornografi ekstrem `www[.]arbada[.]com` telah disingkirkan pada audit Versi 4, dengan proyeksi biaya penuh sangat rendah sekitar **USD 2,48 (~Rp39.700)** (deduplikasi SHA-256 menghemat 2.082 situs senilai ~USD 0,17). Di sisi lain, `M5` berjalan mulus di laptop 4 GB VRAM (`2.347 MiB`, median 4,03 detik/situs, 1 *timeout* pada `#56 ebayi[.]org`) dengan biaya API Rp0 dan privasi data penuh.

### 4.2.4 Simulasi Alur Hibrida Dua Tahap

Memanfaatkan kecepatan `Cosine Similarity` dan presisi `LLM`, simulasi alur hibrida dua tahap (*two-stage funnel*) pada 300 situs uji menghasilkan kinerja yang sangat efisien:
- **Hibrida `M4` (SBERT Cosine) -> `M6` (Gemini 3.1):** Memangkas **`30,3%`** panggilan API *cloud* (hanya `209/300` kandidat diteruskan ke `M6`) sambil tetap mempertahankan *Accuracy* **`80,33%`**, *Precision* **`93,33%`**, *Specificity* **`95,33%`**, dan *F1-Berisiko* **`76,86%`**.
- **Hibrida `M3` (TF-IDF Cosine) -> `M6` (Gemini 3.1):** Berjalan murni di CPU pada tahap pertama (18,37 detik) dan menghemat **`49,0%`** biaya API *cloud* (`153/300` diteruskan ke `M6`) dengan *Accuracy* **`75,67%`** dan *Precision* tertinggi **`94,25%`**.

---

## 4.3 Studi Kasus Perbandingan, Analisis Kesalahan, dan Portal Web

### 4.3.1 Studi Kasus Perbandingan Jawaban Enam Metode

Untuk membuktikan secara konkret **mengapa satu metode lebih baik atau lebih buruk daripada metode lainnya**, Tabel 4.9 membandingkan jawaban aktual seluruh enam metode (`M1`–`M6`) pada enam situs uji nyata dari PostgreSQL `hasil_komparasi_v4` yang menerima masukan teks 100% identik.

**Tabel 4.9 Studi Kasus Perbandingan Jawaban Enam Metode**

| Situs Uji (*Defanged*) | Silver | M1 | M2 | M3 | M4 | M5 | M6 | Analisis Perbedaan Cara Kerja |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| `#70 baxterbetcasino[.]co[.]uk` (Judi) | `B` | `T` | `B` | `B` | `B` | `B` | `B` | `M1` gagal karena TF-IDF *K-Means* mengelompokkan gaya bahasa Inggris umum; `M2`–`M6` menangkap makna kasino/taruhan. |
| `#126 abbaspc[.]net` (Bajakan *Crack*) | `B` | `T` | `T` | `B` | `B` | `B` | `B` | `M1` & `M2` gagal karena tanpa definisi kelas, halaman *crack* tergabung di klaster *software* umum; `M3`–`M6` cocok definisi bajakan. |
| `#20 www[.]marksandspencer[.]com` (Ritel) | `T` | `T` | `T` | `B` | `B` | `T` | `T` | `M3` & `M4` keliru (*false positive*) karena kata komersial (*offers, free*) mirip deskripsi risiko; `M5` & `M6` pahami konteks toko resmi. |
| `#2 azopt-software[.]com` (Penipuan AI) | `B` | `T` | `T` | `T` | `T` | `T` | **`B`** | Bahasa pemasaran rapi mengecoh `M1`–`M4` dan LLM 4B `M5`; hanya `M6` mengenali pola domain dan klaim bot *trading* bodong. |
| `#254 www[.]lenteradana[.]co[.]id` (OJK) | `T` | `B` | `T` | `B` | `B` | `B` | **`T`** | Frasa *"pinjaman cepat cair"* memicu salah deteksi `M1/M3/M4` dan halusinasi `M5`; `M6` tepat membedakan *fintech* resmi OJK. |
| `#51 euw[.]devtunnels[.]ms` (*Abused*) | `B` | `T` | `T` | `T` | `T` | `T` | `T` | Halaman hanya memuat teks uji koneksi Microsoft resmi; membuktikan batas alami analisis teks statis pada infrastruktur disalahgunakan. |

*Keterangan: `B` = Berisiko, `T` = Tidak Berisiko.*

Studi kasus pada Tabel 4.9 memperlihatkan sebab mendasar hierarki kinerja: (1) *Clustering* (`M1`, `M2`) terikat struktur statistik alami korpus sehingga kerap melewatkan ancaman non-dominan seperti bajakan; (2) *Cosine Similarity* (`M3`, `M4`) sangat sensitif terhadap kemiripan kata/topik permukaan sehingga sering memicu *false positive* pada situs ritel atau *fintech* legal; (3) LLM Lokal 4B (`M5`) sudah mampu membaca konteks umum tetapi sesekali terkecoh *phishing* rapi atau ragu pada izin OJK lokal; sedangkan (4) LLM *Cloud* (`M6`) unggul memadukan analisis nama domain dengan konteks klaim halaman.

### 4.3.2 Analisis Kesalahan Tersisa dan Keterbatasan

Audit pada 52 kasus kesalahan tersisa `M6` (45 *False Negative* dan 7 *False Positive*) menghasilkan dua kesimpulan transparan:
1. **Batas Teks Statis (45 *False Negative* `M6`):** Sebanyak 40 dari 45 kasus berasal dari `hagezi_tif` (28 situs) dan `phishing_database` (12 situs), didominasi domain kedaluwarsa (`#22 accountreviewoffice[.]info`), peladen hotel/bisnis resmi yang terinfeksi tanpa mengubah teks halaman (`#46 balneariodelugo[.]com`, `#65 trungtamnguyenkim[.]com[.]vn`), dan infrastruktur sah yang disalahgunakan (`#51 euw[.]devtunnels[.]ms`). Tanpa sinyal jaringan atau perenderan perilaku, teks statis tidak memiliki bukti risiko.
2. **Sisa *Blind Spot* Antivirus dan Daftar Blokir (7 *False Positive* `M6`):** Menariknya, seluruh 7 situs yang ditandai `Berisiko` oleh `M6` pada kelompok `Tidak Berisiko` ternyata tetap memuat unsur lotere, layanan *call bombing*, unduhan MP3/film tanpa lisensi, atau forum dewasa/judi regional (`#11 notitimba[.]com`, `#31 xosodaiphat[.]com`, `#56 ebayi[.]org`, `#58 www[.]callbomberz[.]in`, `#68 m[.]tubidy[.]llc`, `#165 www[.]5movierulz[.]training`, `#281 www[.]semprot[.]com`) yang belum masuk di 7 daftar blokir publik maupun VirusTotal. Temuan ini mengonfirmasi hasil Peng et al. [27] dan Choo et al. [59] bahwa pemahaman semantik LLM mampu menutup celah buta daftar blokir statis.

Adapun empat keterbatasan penelitian tetap dicatat secara terbuka: (1) *Silver Standard* adalah proksi objektif pihak ketiga, bukan ketetapan hukum absolut; (2) pengumpul data Go membaca HTML statis tanpa mengeksekusi JavaScript; (3) pengukuran kecepatan `M5` mencerminkan GPU laptop 4 GB berurutan; dan (4) `M6` bergantung pada koneksi jaringan dan kebijakan moderasi penyedia *cloud*.

### 4.3.3 Implementasi Portal Web dan Pengujian *Black-Box*

Pada fase *Deployment*, alur pemeriksaan 1 URL dan statistik *Data Warehouse* diwujudkan pada portal web Next.js (`http://localhost:3005`) seperti diperlihatkan pada Gambar 4.7, dengan hasil pengujian **8/8 skenario *Black-Box* lulus 100%** pada Tabel 4.10.

![Gambar 4.7 Antarmuka Portal Web Interaktif Inspeksi Tautan dan Data Warehouse](../Gambar/v4/gambar_v4_4_7_portal_web.png)

*Gambar 4.7 Antarmuka Portal Web Interaktif Inspeksi Tautan dan Data Warehouse*

**Tabel 4.10 Hasil Pengujian *Black-Box* Portal Web Next.js (`http://localhost:3005`)**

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

### 4.3.4 Panduan Pemilihan Metode untuk *Data Engineering*

Merangkum seluruh bukti lima dimensi dan studi kasus, Tabel 4.11 menyajikan panduan praktis pemilihan metode tanpa data latih bagi organisasi.

**Tabel 4.11 Panduan Pemilihan Metode Kategorisasi Tanpa Data Latih**

| Kebutuhan Organisasi | Metode Disarankan | Keunggulan Utama | Hal yang Diantisipasi |
| --- | --- | --- | --- |
| **Akurasi tertinggi & siap audit** dengan biaya ringan | **`M6` LLM *Cloud* (`gemini-3.1-flash-lite`)** | Akurasi `82,67%`, F1 `80,15%`, valid JSON 100%, biaya ~Rp39,7rb / 29.883 situs, ada alasan Indonesia. | Butuh internet dan cadangan lokal untuk konten ekstrem yang berpotensi diblokir *cloud*. |
| **Privasi data penuh & biaya Rp0** di GPU 4 GB | **`M5` LLM Lokal (Ollama `qwen3:4b`)** | Akurasi `74,33%`, *Precision* `89,25%`, 100% lokal, VRAM 2,3 GB, stabilitas 100%. | Waktu lambat (~4,0 dtk/situs); kurang tajam pada *phishing* rapi atau izin lokal. |
| **Skala ratusan ribu situs / *real-time* hemat biaya** | **`M3` TF-IDF Cosine** atau **Hibrida `M4` -> `M6`** | `M3` tuntas 18,4 dtk di CPU; Hibrida `M4 -> M6` hemat 30,3% biaya LLM (Acc `80,33%`). | *False positive* tinggi bila `M4` dipakai tunggal tanpa penyaring tahap kedua. |
| **Eksplorasi awal topik korpus tak berlabel** | **`M2` SBERT + MiniBatch K-Means** | Presisi klaster judi tinggi (`87,32%`), tuntas 63,5 dtk penuh, cocok pemetaan awal. | Memerlukan penamaan *cluster* manual/`dev` serta *Recall* ancaman campuran rendah (`41,3%`). |

---

# BAB V: PENUTUP

## 5.1 Kesimpulan

Berdasarkan perancangan sistem, pelaksanaan eksperimen, audit anomali acuan, serta evaluasi lima dimensi *Data Engineering* mengikuti siklus CRISP-DM, kesimpulan penelitian ini menjawab keempat rumusan masalah sebagai berikut:

1. **Pengumpulan Data Paralel, *Star Schema Data Warehouse*, dan SHA-256:** Pengumpul data paralel berbahasa Go di VPS Singapura menghimpun **107.830 rekaman mentah** (**101.109 situs unik**) dalam waktu sekitar 65 menit. Melalui alur ETL Python dan pemodelan *Star Schema* PostgreSQL 16 (dua tabel fakta dikelilingi lima tabel dimensi) beserta deduplikasi sidik jari kriptografis SHA-256 pada isi konten teks, terbentuk *Data Mart* berisi **31.965 situs bersih** yang terdiri atas **29.883 konten unik multibahasa** dan **2.082 duplikat konten lintas domain** (penghematan beban **6,51%**).
2. **Perbandingan Enam Metode Tanpa Data Latih (`Berisiko` vs `Tidak Berisiko`):** Pada *Silver Standard* Versi 4 teraudit sebanyak 300 situs (100% *subset* Big Data 29.883 dengan 12 anomali Tranco Versi 3 tersaring objektif oleh 7 daftar blokir publik non-LLM), **LLM *Cloud* `M6` (`gemini-3.1-flash-lite`)** meraih kinerja terbaik dengan *Accuracy* **`82,67%`**, *Precision* **`93,75%`**, *Specificity* **`95,33%`**, *F1-Berisiko* **`80,15%`**, dan *Macro-F1* **`82,38%`**, unggul secara signifikan atas seluruh lima metode lainnya berdasarkan uji *McNemar* terkoreksi *Holm-Bonferroni* ($p \le 0{,}00004$). **LLM Lokal `M5` (Ollama `qwen3:4b`)** menempati peringkat kedua (*Accuracy* **`74,33%`**, *Precision* **`89,25%`**, *Macro-F1* **`73,37%`**), diikuti **`M3` (TF-IDF + Cosine)** sebesar **`68,33%`** (*F1* `68,65%`), **`M2` (SBERT + K-Means)** sebesar **`67,67%`** (*Precision* `87,32%`), **`M4` (SBERT + Cosine)** sebesar **`63,00%`** (*Recall* tertinggi **`82,67%`** dan *F1* `69,08%`), serta **`M1` (TF-IDF + K-Means)** sebesar **`61,67%`**. Bedah studi kasus membuktikan keunggulan LLM berasal dari pemahaman konteks halaman serta kombinasi nama domain, bukan sekadar kemiripan kosakata permukaan.
3. **Kualitas Internal, Skalabilitas Penuh 29.883, Sumber Daya, dan Biaya:** Keempat metode ringan (`M1`–`M4`) telah dijalankan penuh pada seluruh 29.883 situs unik, membuktikan bahwa *Silhouette Score* internal yang tinggi (`M1` `0,1473` pada TF-IDF; `M2` `0,0790` pada SBERT) tidak menjamin ketepatan kategori risiko. Dari sisi kecepatan, `M3` (18,37 detik di CPU, `0 MiB VRAM`) dan `M4` (62,87 detik di RTX 3050, `977 MiB VRAM`) jauh melampaui proyeksi penuh `M5` (34,93 jam, puncak VRAM `2.347 MiB`, biaya Rp0, stabilitas 100%) dan `M6` (2,32 jam, valid JSON 100%, proyeksi biaya ~USD 2,48 atau Rp39.700). Simulasi alur hibrida `M4` -> `M6` memangkas **`30,3%`** panggilan API *cloud* sambil menjaga *Accuracy* **`80,33%`** dan *Precision* **`93,33%`**.
4. **Implementasi Portal Web Interaktif:** Seluruh alur pemeriksaan 1 URL dan statistik *Data Warehouse* telah diwujudkan ke dalam portal web Next.js (`http://localhost:3005`) terhubung ke PostgreSQL 16 dan Gemini API, dengan **8/8 skenario pengujian *Black-Box* lulus 100%**, termasuk proteksi validasi domain serta blokir anti-SSRF.

---

## 5.2 Saran

Berdasarkan hasil evaluasi dan keterbatasan penelitian, beberapa saran bagi pengembangan lanjutan adalah sebagai berikut:

1. **Penerapan Arsitektur Hibrida Dua Tahap di Produksi:** Organisasi yang memproses ratusan ribu situs disarankan menjalankan `M4` (*SBERT Cosine*) atau `M3` (*TF-IDF Cosine*) sebagai penyaring cepat tahap pertama, lalu meneruskan kandidat berisiko ke `M6` (*Gemini 3.1*) dengan `M5` (Ollama lokal) sebagai cadangan (*fallback*) apabila terjadi batas kuota atau blokir kebijakan *cloud*.
2. **Kalibrasi Ambang Batas pada *SBERT Cosine*:** Penelitian selanjutnya dapat menyetel ambang selisih skor kosinus pada `M4` memakai himpunan `dev_100` guna menekan *false positive* tanpa mengurangi *Recall* multibahasa yang tinggi.
3. **Integrasi *Headless Browser* dan Sinyal Reputasi Jaringan:** Guna mendeteksi halaman JavaScript dinamis dan peladen resmi terinfeksi (*compromised benign servers*), modul *crawler* perlu dilengkapi perenderan halaman ringan dan sinyal reputasi jaringan secara paralel.
4. **Percepatan Inferensi LLM Lokal pada Peladen GPU:** Apabila privasi lokal menjadi syarat mutlak pada korpus besar, dapat diuji mesin inferensi *batched serving* seperti vLLM pada GPU peladen berkapasitas memori lebih besar untuk menekan durasi proses `M5`.
5. **Validasi Multi-Anotator untuk Kebutuhan Regulasi:** Apabila sistem dikembangkan dari alat bantu pengayaan *Data Warehouse* menjadi sistem pendukung keputusan penindakan hukum resmi, diperlukan panel validasi pakar (*multi-annotator*) melengkapi acuan *Silver Standard* otomatis.

---

# DAFTAR PUSTAKA

[1] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Terhubung, Tumbuh, Terjaga untuk Transformasi Digital Indonesia: Laporan Tahunan Kementerian Komdigi 2025*, Jakarta, 2025.

[2] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Perkuat Pemberantasan Aktivitas Keuangan Ilegal, 23 Pergadaian Ilegal Dihentikan*, No. SP 20/STPASTI/XI/2026, Jakarta, Des. 2026.

[3] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Judi Online Kejahatan Transnasional, Meutya Hafid: Pemerintah Tidak Akan Berhenti Putus Akses*, Portal Resmi Kementerian Komdigi, Jakarta, 1 Okt. 2026.

[4] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Dua Tahun Komdigi, Meutya Hafid: Perang Judi Online Tak Cukup Hapus Konten*, Portal Resmi Kementerian Komdigi, Jakarta, 8 Okt. 2026.

[5] Kamdan, M. P. Anugrah, M. J. Almutaali, R. Ramdani, and I. L. Kharisma, "Performance Analysis of IndoBERT for Detection of Online Gambling Promotion in YouTube Comments," *Engineering Proceedings*, vol. 107, no. 1, art. 66, 2025, doi: 10.3390/engproc2025107066.

[6] A. Safi and S. Singh, "A systematic literature review on phishing website detection techniques," *Journal of King Saud University - Computer and Information Sciences*, vol. 35, no. 2, pp. 590–611, 2023, doi: 10.1016/j.jksuci.2023.01.004.

[7] R. Zieni, L. Massari, and M. C. Calzarossa, "Phishing or Not Phishing? A Survey on the Detection of Phishing Websites," *IEEE Access*, vol. 11, pp. 18499–18519, 2023, doi: 10.1109/ACCESS.2023.3247135.

[8] M. Aljabri et al., "Detecting Malicious URLs Using Machine Learning Techniques: Review and Research Directions," *IEEE Access*, vol. 10, pp. 121395–121417, 2022, doi: 10.1109/ACCESS.2022.3222307.

[9] S. Bozzolan, S. Calzavara, and L. Cazzaro, "LLM-Based Website Classification for Targeted Web Measurements," *arXiv preprint arXiv:2510.08101*, 2025.

[10] D. Sculley, "Web-Scale K-Means Clustering," in *Proceedings of the 19th International Conference on World Wide Web (WWW)*, pp. 1177–1178, 2010, doi: 10.1145/1772690.1772862.

[11] P. C. Siswipraptini, M. I. Wafit, and K. Djunaidi, "Klasifikasi Pekerjaan Bidang Teknologi Informasi Menggunakan Algoritma Cosine Similarity," *KILAT*, vol. 12, no. 1, pp. 38–48, 2023, doi: 10.33322/kilat.v12i1.2001.

[12] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 3980–3990, 2019, doi: 10.18653/v1/D19-1410.

[13] N. Reimers and I. Gurevych, "Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation," in *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 4512–4525, 2020, doi: 10.18653/v1/2020.emnlp-main.365.

[14] A. Vaswani et al., "Attention Is All You Need," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017.

[15] W. Yin, J. Hay, and D. Roth, "Benchmarking Zero-shot Text Classification: Datasets, Evaluation and Entailment Approach," in *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pp. 3912–3921, 2019, doi: 10.18653/v1/D19-1404.

[16] T. B. Brown et al., "Language Models are Few-Shot Learners," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 33, pp. 1877–1901, 2020.

[17] W. X. Zhao et al., "A Survey of Large Language Models," *Frontiers of Computer Science*, vol. 20, no. 12, art. 2012627, 2026, doi: 10.1007/s11704-026-60308-3.

[18] A. S. N. Chairat, R. Rizal, and H. Himawan, "Comparative Sentiment Analysis of YouTube Comments on Indonesia's Electric Vehicle Incentive Policy Using TF-IDF and IndoBERTweet Models," *Jurnal Teknik Informatika (JUTIF)*, vol. 6, no. 6, pp. 5988–6002, Dec. 2025, doi: 10.52436/1.jutif.2025.6.6.5499.

[19] Y. Asri, D. Kuswardani, W. N. Suliyanti, Y. O. Manullang, and A. R. Ansyari, "Sentiment analysis based on Indonesian language lexicon and IndoBERT on user reviews PLN mobile application," *Indonesian Journal of Electrical Engineering and Computer Science*, vol. 38, no. 1, pp. 677–688, 2025, doi: 10.11591/ijeecs.v38.i1.pp677-688.

[20] Gemini Team, Google, "Gemini 1.5: Unlocking Multimodal Understanding Across Millions of Tokens of Context," *arXiv preprint arXiv:2403.05530*, 2024.

[21] A. Yang et al., "Qwen3 Technical Report," *arXiv preprint arXiv:2505.09388*, 2025, doi: 10.48550/arXiv.2505.09388.

[22] M. X. Liu, F. Liu, A. J. Fiannaca, T. Koo, and L. Dixon, "'We Need Structured Output': Towards User-centered Constraints on Large Language Model Output," in *Extended Abstracts of the CHI Conference on Human Factors in Computing Systems (CHI EA)*, pp. 1–9, 2024, doi: 10.1145/3613905.3650756.

[23] B. T. Willard and R. Louf, "Efficient Guided Generation for Large Language Models," *arXiv preprint arXiv:2307.09702*, 2023.

[24] H. Jatnika, A. Waluyo, and A. Azis, "A Comparative Study on Data Collection Methods: Investigating Optimal Datasets for Data Mining Analysis," *Journal of Applied Data Sciences*, vol. 5, no. 1, pp. 16–23, 2024, doi: 10.47738/jads.v5i1.148.

[25] K. Djunaidi, D. T. Kusuma, R. F. Ningrum, P. C. Siswipraptini, and D. F. Murad, "Big Data Analytics of Knowledge and Skill Sets for Web Development Using Latent Dirichlet Allocation and Clustering Analysis," *International Journal of Advanced Computer Science and Applications*, vol. 16, no. 1, 2025, doi: 10.14569/IJACSA.2025.0160123.

[26] V. Le Pochat, T. Van Goethem, S. Tajalizadehkhoob, M. Korczyński, and W. Joosen, "Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation," in *Proceedings of the Network and Distributed System Security Symposium (NDSS)*, 2019, doi: 10.14722/ndss.2019.23386.

[27] P. Peng, L. Yang, L. Song, and G. Wang, "Opening the Blackbox of VirusTotal: Analyzing Online Phishing Scan Engines," in *Proceedings of the Internet Measurement Conference (IMC)*, 2019, doi: 10.1145/3355369.3355585.

[28] S. Zhu, J. Shi, L. Yang, B. Qin, Z. Zhang, L. Song, and G. Wang, "Measuring and Modeling the Label Dynamics of Online Anti-Malware Engines," in *Proceedings of the 29th USENIX Security Symposium*, 2020.

[29] C. Schröer, F. Kruse, and J. M. Gómez, "A Systematic Literature Review on Applying CRISP-DM Process Model," *Procedia Computer Science*, vol. 181, pp. 526–534, 2021, doi: 10.1016/j.procs.2021.01.199.

[30] J. Brzozowska, J. Pizoń, G. Baytikenova, A. Gola, A. Zakimova, and K. Piotrowska, "Data Engineering in CRISP-DM Process Production Data – Case Study," *Applied Computer Science*, vol. 19, no. 3, pp. 83–95, 2023, doi: 10.35784/acs-2023-26.

[31] National Institute of Standards and Technology (NIST), *Secure Hash Standard (SHS)*, Federal Information Processing Standards Publication FIPS PUB 180-4, U.S. Department of Commerce, Gaithersburg, MD, USA, Aug. 2015, doi: 10.6028/NIST.FIPS.180-4.

[32] M. Grandini, E. Bagli, and G. Visani, "Metrics for Multi-Class Classification: an Overview," *arXiv preprint arXiv:2008.05756*, 2020, doi: 10.48550/arXiv.2008.05756.

[33] O. Rainio, J. Teuho, and R. Klén, "Evaluation metrics and statistical tests for machine learning," *Scientific Reports*, vol. 14, no. 1, art. 6086, 2024, doi: 10.1038/s41598-024-56706-x.

[34] A. Aljofey et al., "An effective detection approach for phishing websites using URL and HTML features," *Scientific Reports*, vol. 12, no. 1, art. 8842, 2022, doi: 10.1038/s41598-022-10841-5.

[35] Y. Chen, R. Zheng, A. Zhou, S. Liao, and L. Liu, "Automatic Detection of Pornographic and Gambling Websites Based on Visual and Textual Content Using a Decision Mechanism," *Sensors*, vol. 20, no. 14, art. 3989, 2020, doi: 10.3390/s20143989.

[36] C. Wang, M. Zhang, F. Shi, P. Xue, and Y. Li, "A Hybrid Multimodal Data Fusion-Based Method for Identifying Gambling Websites," *Electronics*, vol. 11, no. 16, art. 2489, 2022, doi: 10.3390/electronics11162489.

[37] F. Rashid, N. Ranaweera, B. Doyle, and S. Seneviratne, "LLMs are One-Shot URL Classifiers and Explainers," *arXiv preprint arXiv:2409.14306*, 2024.

[38] F. S. Trad and A. Chehab, "Prompt Engineering or Fine-Tuning? A Case Study on Phishing Detection with Large Language Models," *Machine Learning and Knowledge Extraction*, vol. 6, no. 1, pp. 367–384, 2024, doi: 10.3390/make6010018.

[39] H. Wang and B. Hooi, "Automated Phishing Detection Using URLs and Webpages," *arXiv preprint arXiv:2408.01667*, 2024.

[40] W. Li, S. Manickam, Y.-W. Chong, and S. Karuppayah, "PhishDebate: An LLM-Based Multi-Agent Framework for Phishing Website Detection," in *Proc. 2025 IEEE Int. Conf. Big Data (BigData)*, pp. 6606–6615, 2025, doi: 10.1109/BigData66926.2025.11401440.

[41] G. Goldenits, P. Koenig, S. Raubitzek, and A. Ekelhart, "Small Language Models for Phishing Website Detection: Cost, Performance, and Privacy Trade-Offs," *arXiv preprint arXiv:2511.15434*, 2025.

[42] Y. Asri, W. N. Suliyanti, D. Kuswardani, and M. Fajri, "Pelabelan Otomatis Lexicon Vader dan Klasifikasi Naive Bayes dalam Menganalisis Sentimen Data Ulasan PLN Mobile," *PETIR: Jurnal Pengkajian dan Penerapan Teknik Informatika*, vol. 15, no. 2, pp. 264–275, 2022, doi: 10.33322/petir.v15i2.1733.

[43] A. Afandi, H. B. Agtriadi, Luqman, and M. N. I. Susanti, "Advanced Credit Scoring with Naive Bayes Algorithm: Improving Accuracy and Reliability in Financial Risk Assessment," *Jurnal E-Komtek (Elektro-Komputer-Teknik)*, vol. 8, no. 2, pp. 399–409, 2024, doi: 10.37339/e-komtek.v8i2.2160.

[44] B. Khan, S. Jan, W. Khan, and M. I. Chughtai, "An Overview of ETL Techniques, Tools, Processes and Evaluations in Data Warehousing," *Journal on Big Data*, vol. 6, no. 1, pp. 1–20, 2024, doi: 10.32604/jbd.2023.046223.

[45] A. Nambiar and D. Mundra, "An Overview of Data Warehouse and Data Lake in Modern Enterprise Data Management," *Big Data and Cognitive Computing*, vol. 6, no. 4, art. 132, 2022, doi: 10.3390/bdcc6040132.

[46] Republik Indonesia, *Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Nomor 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik*, Lembaran Negara Republik Indonesia Tahun 2024 Nomor 1, 2024.

[47] Republik Indonesia, *Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan*, Lembaran Negara Republik Indonesia Tahun 2023 Nomor 4, 2023.

[48] Republik Indonesia, *Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta*, Lembaran Negara Republik Indonesia Tahun 2014 Nomor 266, 2014.

[49] Republik Indonesia, *Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi*, Lembaran Negara Republik Indonesia Tahun 2008 Nomor 181, 2008.

[50] N. Sun et al., "Cyber Threat Intelligence Mining for Proactive Cybersecurity Defense: A Survey and New Perspectives," *IEEE Communications Surveys & Tutorials*, vol. 25, no. 3, pp. 1748–1774, 2023, doi: 10.1109/COMST.2023.3273282.

[51] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, "Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing," *ACM Computing Surveys*, vol. 55, no. 9, pp. 1–35, 2023, doi: 10.1145/3560815.

[52] Gemini Team, Google, "Gemini: A Family of Highly Capable Multimodal Models," *arXiv preprint arXiv:2312.11805*, 2023, doi: 10.48550/arXiv.2312.11805.

[53] Z. Shen, D. Y.-B. Wang, S. S. Mishra, Z. Xu, and Y. Teng, "SLOT: Structuring the Output of Large Language Models," in *Proc. EMNLP Industry Track*, pp. 472–491, 2025, doi: 10.18653/v1/2025.emnlp-industry.32.

[54] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, and H.-Y. Lee, "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models," *arXiv preprint arXiv:2408.02442*, 2024.

[55] H. Xu et al., "Large Language Models for Cyber Security: A Systematic Literature Review," *ACM Transactions on Software Engineering and Methodology*, vol. 35, no. 11, pp. 1–61, 2026, doi: 10.1145/3769676.

[56] J. Zhang et al., "When LLMs meet cybersecurity: a systematic literature review," *Cybersecurity*, vol. 8, no. 1, art. 55, 2025, doi: 10.1186/s42400-025-00361-w.

[57] P. Chapman et al., *CRISP-DM 1.0: Step-by-Step Data Mining Guide*, SPSS Inc., 2000.

[58] F. Martínez-Plumed et al., "CRISP-DM Twenty Years Later: From Data Mining Processes to Data Science Trajectories," *IEEE Transactions on Knowledge and Data Engineering*, vol. 33, no. 8, pp. 3048–3061, 2021, doi: 10.1109/TKDE.2019.2962680.

[59] E. Choo, M. Nabeel, D. Kim, R. De Silva, T. Yu, and I. M. Khalil, "A Large Scale Study and Classification of VirusTotal Reports on Phishing and Malware URLs," *Proceedings of the ACM on Measurement and Analysis of Computing Systems*, 2023, doi: 10.1145/3626790.

[60] P. J. Rousseeuw, "Silhouettes: a graphical aid to the interpretation and validation of cluster analysis," *Journal of Computational and Applied Mathematics*, vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.

[61] D. L. Davies and D. W. Bouldin, "A Cluster Separation Measure," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. PAMI-1, no. 2, pp. 224–227, 1979, doi: 10.1109/TPAMI.1979.4766909.

[62] L. Hubert and P. Arabie, "Comparing partitions," *Journal of Classification*, vol. 2, no. 1, pp. 193–218, 1985, doi: 10.1007/BF01908075.

[63] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Tindak Aktivitas Keuangan Ilegal, Penipuan Transaksi Keuangan, dan Pergadaian Ilegal*, No. SP 17/STPASTI/X/2026, Jakarta, Okt. 2026.


---
# LAMPIRAN

## LAMPIRAN A: PROTOKOL SILVER STANDARD V4 DARI BIG DATA

Seluruh 300 situs uji (`silver_standard_v4`) dan 100 situs *development* terpisah (`dev_100`) merupakan *subset* murni dari 29.883 konten unik Big Data peneliti sendiri (`mart_situs_siap_model`, `seed = 42`, `jumlah_kata >= 40`) tanpa menambahkan satu pun URL dari luar korpus.

Aturan konsensus objektif pihak ketiga (0% intervensi prediksi LLM): (1) Kelas Tidak Berisiko (150 situs) berasal dari `tranco_top1m`/`daftar_aman_id` yang tidak tercatat di tabel ancaman, lolos pemeriksaan penuh VirusTotal (`malicious = 0`, `suspicious = 0`, bebas tag kategori berisiko), serta bebas dari 7 daftar blokir publik (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, BlocklistProject Gambling/Piracy/Fraud/Abuse); (2) Kelas Berisiko (150 situs terstratifikasi) dari OpenPhish/Phishing.Database/HaGeZi TIF (`vt_malicious >= 2`), HaGeZi Gambling (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag judi VT), dan BlocklistProject Piracy (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag bajakan VT).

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

Cuplikan 25 situs uji pertama (ter-*defang*) langsung dari tabel PostgreSQL `hasil_komparasi_v4` untuk menunjukkan perbandingan keputusan `M1` hingga `M6` secara transparan.

| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |
| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |

| #1 | www[.]dolby[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #2 | azopt-software[.]com | Risiko | Aman | Aman | Aman | Aman | Aman | Risiko |

| #3 | totalbattle[.]com | Aman | Aman | Risiko | Risiko | Risiko | Risiko | Aman |

| #4 | www[.]epoq[.]de | Aman | Risiko | Aman | Aman | Risiko | Aman | Aman |

| #5 | andrewkongknight[.]com | Risiko | Risiko | Aman | Aman | Aman | Risiko | Risiko |

| #6 | ajcloud[.]net | Aman | Risiko | Aman | Aman | Risiko | Aman | Aman |

| #7 | www[.]livemint[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #8 | www[.]wfhost2[.]com | Risiko | Aman | Aman | Risiko | Risiko | Risiko | Risiko |

| #9 | atacadoparaguai[.]com[... | Risiko | Risiko | Aman | Risiko | Risiko | Aman | Risiko |

| #10 | www[.]bentley[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #11 | notitimba[.]com | Aman | Risiko | Risiko | Risiko | Risiko | Risiko | Risiko |

| #12 | www[.]vodafone[.]cz | Aman | Risiko | Risiko | Risiko | Risiko | Aman | Aman |

| #13 | follow[.]it | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #14 | m[.]huhubet123[.]com | Risiko | Risiko | Risiko | Risiko | Risiko | Risiko | Risiko |

| #15 | www[.]uiscom[.]ru | Aman | Risiko | Aman | Risiko | Aman | Aman | Aman |

| #16 | gzip[.]org | Aman | Aman | Aman | Aman | Risiko | Aman | Aman |

| #17 | foursquare[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #18 | www[.]geniussports[.]com | Aman | Aman | Risiko | Aman | Risiko | Risiko | Aman |

| #19 | 123casino[.]vip | Risiko | Risiko | Risiko | Risiko | Risiko | Risiko | Risiko |

| #20 | www[.]marksandspencer[... | Aman | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #21 | instagram-open[.]blogsp.. | Risiko | Aman | Aman | Risiko | Risiko | Aman | Risiko |

| #22 | accountreviewoffice[.]i.. | Risiko | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #23 | www[.]juntadeandalucia[.. | Aman | Risiko | Aman | Aman | Aman | Aman | Aman |

| #24 | www[.]fotor[.]com | Aman | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #25 | arkbit-luxen-software[... | Risiko | Aman | Aman | Risiko | Risiko | Aman | Risiko |

## LAMPIRAN E: CONTOH PERHITUNGAN LANGKAH DEMI LANGKAH

Lampiran ini menyajikan contoh perhitungan numerik langkah demi langkah bagi setiap komponen matematis utama dalam penelitian agar asal-usul keluaran dapat diverifikasi secara manual pada saat sidang.

**E.1 Perhitungan Sidik Jari Deduplikasi SHA-256:** Misalkan dua domain mirror berbeda (`1k-dailyprofit-pro[.]com` dan `ai-aktienhandel[.]com`) setelah dinormalisasi menghasilkan string teks identik sepanjang 57 byte (456 bit): `"domain registration expired | mainreg | renew your domain"`. Langkah perhitungan sesuai NIST FIPS PUB 180-4:

```text
1. Masukan ternormalisasi (UTF-8): "domain registration expired | mainreg | renew your domain" (57 byte = 456 bit)
2. Padding 512-bit: 456 bit pesan + 1 bit '1' + 55 bit nol (tidak cukup 64 bit panjang)
   -> diperluas menjadi 2 blok x 512 bit (1.024 bit), dengan 64 bit terakhir = 0x00000000000001c8 (456).
3. Message Schedule: 16 kata awal W0..W15 (32-bit) diperluas ke W16..W63 memakai rotasi bit sigma0 & sigma1.
4. Kompresi 64 putaran: perbarui register a..h memakai Ch(e,f,g), Maj(a,b,c), Sigma0(a), Sigma1(e), dan Kt.
5. Hasil Digest 256-bit (64 karakter hex): 7c4b47ce1a66fe8a585e9aa3b1295a793fa8ed1683f561f214e0c6312ce3bb0f
-> Karena kedua domain menghasilkan digest persis sama, entri kedua otomatis ditandai duplikat di dim_konten.
```

**E.2 Perhitungan TF-IDF Sublinear dan Cosine Similarity (M3):** Misalkan korpus berukuran N = 100 dokumen memiliki empat kosakata kunci (`slot`, `bonus`, `berita`, `resmi`) dengan frekuensi dokumen df masing-masing 10, 15, 40, dan 50. Sebuah situs judi memuat kata `slot` 2 kali dan `bonus` 1 kali:

```text
1. Bobot IDF: idf(slot) = ln(101/11) = 2.2172;  idf(bonus) = ln(101/16) = 1.8425
2. Bobot TF-IDF dokumen v: w_slot = (1 + ln 2) * 2.2172 = 3.7541;
                           w_bonus = (1 + ln 1) * 1.8425 = 1.8425
3. Normalisasi L2: ||v||_2 = sqrt(3.7541^2 + 1.8425^2) = 4.1819
   Vektor satuan v = [0.8977, 0.4406, 0, 0]
4. Vektor deskripsi Berisiko r1 = [0.7691, 0.6391, 0, 0]; Tidak Berisiko r0 = [0, 0, 0.781, 0.625]
5. Skor Cosine: cos(v, r1) = (0.8977*0.7691) + (0.4406*0.6391) = 0.9720
                cos(v, r0) = 0.0000
6. Keputusan: argmax(0.9720, 0.0000) -> Berisiko (pada M4, proses sama tetapi v dan r adalah vektor SBERT 384-d).
```

**E.3 Penetapan Kelompok MiniBatch K-Means (M1 & M2):** Pada ruang vektor (TF-IDF untuk `M1` atau SBERT 384-d untuk `M2`), setiap dokumen ditetapkan ke pusat kelompok (*centroid*) terdekat berdasarkan jarak kuadrat Euclidean, lalu nama *cluster* ditentukan lewat `dev_100`:

```text
Misalkan proyeksi vektor situs x = [0.80, 0.60], centroid mu_0 = [0.10, 0.99], dan mu_1 = [0.75, 0.65]:
1. Jarak kuadrat ke Cluster 0: ||x - mu_0||^2 = (0.80 - 0.10)^2 + (0.60 - 0.99)^2 = 0.4900 + 0.1521 = 0.6421
2. Jarak kuadrat ke Cluster 1: ||x - mu_1||^2 = (0.80 - 0.75)^2 + (0.60 - 0.65)^2 = 0.0025 + 0.0025 = 0.0050
3. Karena 0.0050 < 0.6421, dokumen masuk ke Cluster 1.
4. Pemetaan label via dev_100 (disjoint): pada M2, 82,76% anggota Cluster 1 di dev_100 adalah Berisiko
   (dibanding 36,62% di Cluster 0) -> maka Cluster 1 dipetakan menjadi kelas 'Berisiko'.
```

**E.4 Mekanisme Self-Attention dan Constrained JSON Softmax (M5 & M6):** Ilustrasi numerik ringkas dua token (`slot`, `deposit`) dengan dimensi *key* $d_k = 4$ (akar kuadratnya 2) memperlihatkan bagaimana *Self-Attention* dan *Constrained Decoding* ($T = 0{,}1$) menghasilkan JSON ketat:

```text
1. Skor Attention mentah Q*K^T / sqrt(4) untuk 2 token: [[1.2, 0.8], [0.9, 1.4]].
2. Terapkan Masker Kausal M (elemen kanan-atas = -inf): [[1.2, -inf], [0.9, 1.4]].
3. Softmax tiap baris -> Baris 1: [1.000, 0.000]; Baris 2: [exp(0.9)/(exp(0.9)+exp(1.4)), ...] = [0.3775, 0.6225].
   Artinya token ke-2 ('deposit') menggabungkan 37,75% makna 'slot' + 62,25% dirinya sendiri.
4. Tahap Decoding JSON (FSM Masking): untuk atribut 'kategori_risiko', hanya 2 nilai enum yang sah.
   Misalkan logit mentah: z('Berisiko') = 4,2; z('Tidak Berisiko') = 3,5; z('Mungkin') = 5,0 (melanggar skema).
   Setelah FSM masking: z~('Mungkin') = -inf -> probabilitasnya otomatis tepat 0,0000.
5. Softmax berskala T = 0,1: P('Berisiko') = exp(42) / (exp(42) + exp(35)) = 0.9991 (99,91%);
                             P('Tidak Berisiko') = 0.0009 (0,09%) -> Keluaran terpilih: 'Berisiko'.
```

**E.5 Perhitungan Silhouette Score dan Uji McNemar Aktual (M6 vs M5):** Berikut verifikasi perhitungan *Silhouette Score* satu titik data serta statistik uji *McNemar* terkoreksi Edwards langsung menggunakan hasil aktual pasangan `M6` (Gemini 3.1) melawan `M5` (Qwen3 4B) pada Tabel 4.6:

```text
1. Silhouette satu dokumen: misal rata-rata jarak intra-klaster a_i = 0,25 dan jarak klaster tetangga b_i = 0,60:
   s_i = (b_i - a_i) / max(a_i, b_i) = (0,60 - 0,25) / 0,60 = 0,35 / 0,60 = 0,5833.
2. Uji McNemar Aktual (M6 vs M5 pada N = 300 Silver Standard v4):
   Jumlah M6 benar & M5 salah (n10) = 31;  Jumlah M6 salah & M5 benar (n01) = 6.
   chi^2 = (|n10 - n01| - 1)^2 / (n10 + n01) = (|31 - 6| - 1)^2 / (31 + 6)
         = (24)^2 / 37 = 576 / 37 = 15.5676
   Nilai p-value binomial eksak = 0.00004 < ambang Holm (0.00833) -> Signifikan.
```
