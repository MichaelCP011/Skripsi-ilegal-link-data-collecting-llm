# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB

> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-3 27 Desember 2026`)  
> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  
> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  
> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  
> **Cakupan:** Abstrak (ID/EN) + Daftar Notasi + BAB I s.d. BAB V + Daftar Pustaka Terpadu (60 pustaka IEEE) + Lampiran A-D

---

## ABSTRAK

Pengayaan Data Warehouse dari ratusan ribu teks situs web mentah yang multibahasa dan tidak berlabel merupakan tantangan utama dalam rekayasa data, karena metode daftar hitam statis cepat tertinggal sedangkan pembelajaran terawasi menuntut pelabelan manual yang mahal dan rawan bias subjektif. Penelitian ini menerapkan siklus CRISP-DM untuk membandingkan secara setara enam metode tanpa data latih berlabel lintas tiga paradigma, yaitu Clustering (TF-IDF dan Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi kelas (TF-IDF dan Multilingual SBERT), serta Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud (Gemini 3.1 Flash-Lite) berformat JSON ketat. Crawler paralel berbahasa Go pada VPS Singapura menghimpun 107.830 rekaman mentah yang melalui ETL dan deduplikasi SHA-256 di PostgreSQL 16 membentuk Data Mart berisi 29.883 konten unik. Evaluasi dilakukan pada lima dimensi menggunakan metrik internal unsupervised skala penuh serta Silver Standard objektif 300 situs (Berisiko melawan Tidak Berisiko) berbasis konsensus pihak ketiga dan VirusTotal. Hasil menunjukkan Gemini 3.1 Flash-Lite mencapai Accuracy 79,33% (F1 77,21%), diikuti Ollama Qwen3 4B lokal sebesar 71,33% (F1 65,87%, puncak VRAM 2347 MiB, biaya API nol), SBERT Cosine 60,33% (hanya 62,87 detik untuk 29.883 situs), TF-IDF Cosine 65,67% (18,37 detik), SBERT K-Means 62,33%, dan TF-IDF K-Means 50,00%, dengan portal web Next.js teruji 100% pada delapan skenario Black-Box dan proyeksi biaya penuh LLM cloud sekitar USD 2,49.

**Kata Kunci:** Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model.


## ABSTRACT

Enriching a Data Warehouse from hundreds of thousands of raw, multilingual, and unlabeled website texts poses a major data engineering challenge, as static blacklists degrade quickly while supervised learning requires costly manual annotation prone to subjective bias. Following the CRISP-DM lifecycle, this study conducts a fair comparison of six zero-training categorization methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT with MiniBatch K-Means), class-description Cosine Similarity (TF-IDF and Multilingual SBERT), and structured-JSON Large Language Models running locally (Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A concurrent Go crawler on a Singapore VPS collected 107,830 raw records, processed via Python ETL and SHA-256 deduplication in PostgreSQL 16 into a clean Data Mart of 29,883 unique pages. Methods were evaluated across five data engineering dimensions combining full-scale unsupervised metrics and an objective 300-site Silver Standard (Risky vs Non-Risky) built from third-party feeds and VirusTotal consensus. Gemini 3.1 Flash-Lite achieves 79.33% accuracy (F1 77.21%), followed by local Ollama Qwen3 4B at 71.33% (F1 65.87%, 2347 MiB VRAM, zero API cost), SBERT Cosine at 60.33% (62.87s for 29,883 sites), TF-IDF Cosine at 65.67% (18.37s), SBERT K-Means at 62.33%, and TF-IDF K-Means at 50.00%, complemented by a Next.js web portal passing all 8 Black-Box tests and an estimated USD 2.49 full-corpus cloud cost.

**Keywords:** Clustering, Cosine Similarity, Data Warehouse, Large Language Model, Text Categorization.


---

# BAB I: PENDAHULUAN

## 1.1 Latar Belakang

Pertumbuhan layanan digital mendorong peningkatan jumlah data teks di internet dari waktu ke waktu. Data tersebut berasal dari beragam sumber seperti situs web, media sosial, portal berita, hingga daftar pelaporan ancaman siber. Sebagian besar data ini tersimpan dalam bentuk teks bebas, memakai banyak bahasa, dan tidak seragam kualitasnya. Di sisi lain, organisasi membutuhkan data yang rapi dan berkategori jelas agar dapat disimpan di dalam *Data Warehouse* untuk bahan analisis dan pengambilan keputusan.

Studi kasus yang sangat relevan di Indonesia adalah pengawasan konten situs web. Berdasarkan Laporan Tahunan Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi) tahun 2025 [1], pemerintah telah memutus akses terhadap 2.737.962 konten negatif sepanjang 2025, dengan 2.358.557 di antaranya berada pada situs web. Mayoritas konten tersebut berupa perjudian daring sebanyak 1.809.358 situs dan pornografi sebanyak 534.836 situs, diikuti penipuan daring, situs bajakan, dan gangguan keamanan informasi [1]. Pada sektor keuangan, Siaran Pers Satgas PASTI dan Otoritas Jasa Keuangan (OJK) tertanggal 2 Desember 2026 [2] mencatat penghentian 1.512 entitas keuangan ilegal sepanjang Januari hingga Oktober 2026, terdiri atas 1.199 pinjaman daring ilegal, 250 investasi ilegal, 61 pergadaian ilegal, dan 2 aktivitas keuangan ilegal lainnya. Dalam Siaran Pers Komdigi tertanggal 1 dan 8 Oktober 2026 [3], [4], pemerintah juga menegaskan bahwa alamat situs berbahaya sering berganti dalam waktu singkat, banyak memakai peladen luar negeri, serta disebarkan hingga ke kolom komentar YouTube. Pola penyusupan promosi judi daring di komentar YouTube Indonesia ini juga ditemukan pada penelitian Kamdan et al. [5].

Masalah utama dari sudut pandang *Data Engineering* muncul ketika ratusan ribu halaman web mentah tersebut ingin diubah menjadi tabel terstruktur yang siap dianalisis. Metode daftar hitam statis (*blacklist*) cepat tertinggal karena alamat situs baru terus bermunculan, sebagaimana diulas oleh Safi dan Singh [6] serta Zieni et al. [7]. Sementara itu, metode pembelajaran terawasi (*supervised machine learning*) memang mampu mengolah teks dengan baik seperti diulas Aljabri et al. [8], tetapi membutuhkan ribuan contoh data latih yang harus diberi label satu per satu oleh manusia. Menyusun label manual pada data teks yang beragam dan multibahasa memakan tenaga besar, sulit direplikasi, serta rawan bias subjektif apabila tidak melibatkan banyak ahli [9]. Keterbatasan tersebut makin terasa ketika data terus bertambah dan topik situs berubah cepat.

Untuk mengurangi ketergantungan pada data latih berlabel, terdapat tiga keluarga metode yang dapat langsung memproses data teks tanpa pelatihan terawasi. Pendekatan pertama adalah *clustering* seperti *MiniBatch K-Means* yang diperkenalkan oleh Sculley [10]. Metode ini mengelompokkan dokumen secara otomatis berdasarkan kemiripan pola teks tanpa memerlukan label awal, namun kelompok yang terbentuk masih harus ditafsirkan maknanya oleh manusia. Pendekatan kedua adalah *Cosine Similarity* berbasis deskripsi kategori. Pada lingkungan Institut Teknologi PLN (ITPLN), Siswipraptini et al. [11] telah menerapkan *Cosine Similarity* untuk mengklasifikasikan sepuluh kategori teks hasil *web scraping* menggunakan kemiripan kosakata, tetapi masih menemui keterbatasan dalam menangkap makna kalimat. Keterbatasan kosakata tersebut kini dapat diatasi melalui representasi vektor makna (*sentence embedding*) multibahasa seperti *Sentence-BERT* yang dikembangkan Reimers dan Gurevych [12], [13].

Pendekatan ketiga yang berkembang pesat adalah *Large Language Model* (LLM) berbasis arsitektur Transformer dari Vaswani et al. [14]. Sebagaimana ditunjukkan oleh Yin et al. [15], Brown et al. [16], dan survei komprehensif Zhao et al. [17], LLM dapat melakukan klasifikasi *zero-shot* hanya dengan membaca definisi kategori dalam instruksi bahasa alami tanpa perlu dilatih ulang memakai data berlabel milik peneliti. Kemampuan pemahaman bahasa arsitektur Transformer pada teks Indonesia telah terkonfirmasi pada penelitian dosen ITPLN oleh Chairat et al. [18] dan Asri et al. [19]. Selain tersedia melalui layanan *cloud* seperti Google Gemini [20], LLM kini juga hadir dalam ukuran ringan yang dapat dijalankan secara lokal di komputer pribadi seperti keluarga Qwen3 [21]. Dengan pembatasan format keluaran JSON terstruktur sebagaimana diulas Liu et al. [22] dan Willard dan Louf [23], hasil kategorisasi LLM dapat langsung disimpan ke *Data Warehouse* tanpa galat format.

Walau ketiga pendekatan tersebut sama-sama tidak memerlukan data latih berlabel, belum banyak penelitian yang membandingkan ketiganya secara adil pada dataset situs web multibahasa yang sama. Pengumpulan data web sendiri sering penuh gangguan seperti halaman mati, teks kosong, dan duplikasi konten antar-domain, sehingga menuntut proses pembersihan dan penyimpanan terstruktur seperti ditekankan penelitian dosen ITPLN Jatnika et al. [24] serta Djunaidi et al. [25]. Selain itu, penentuan label acuan perlu dipilih secara hati-hati. Label *Aman/Tidak Aman* kurang tepat karena teks halaman tidak dapat menjamin keamanan teknis menyeluruh, sementara label *Legal/Ilegal* merupakan wewenang regulator hukum. Oleh karena itu, penelitian ini menggunakan dua kelas yang lebih jujur dan operasional, yaitu **Berisiko** dan **Tidak Berisiko**, serta menghindari pelabelan subjektif anotator tunggal melalui evaluasi internal *unsupervised* dan acuan eksternal (*Silver Standard*) berbasis konsensus sumber terkurasi seperti Tranco [26] dan VirusTotal.

Berdasarkan permasalahan tersebut, penelitian ini mengangkat judul *"Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web"* dengan mengikuti alur kerja CRISP-DM dari pengumpulan data hingga aplikasi web [27], [28]. Penelitian ini membangun alur pengumpulan data paralel berbahasa Go, pembersihan dan deduplikasi SHA-256 [29] pada *Data Warehouse* PostgreSQL 16, lalu membandingkan enam konfigurasi tanpa data latih (*TF-IDF + K-Means*, *SBERT + K-Means*, *TF-IDF + Cosine*, *SBERT + Cosine*, *LLM Lokal Qwen3 4B*, dan *LLM Cloud Gemini 3.1 Flash-Lite*) dari sisi ketepatan, kualitas struktur kelompok, kecepatan dan skalabilitas hingga 29.883 dokumen unik, penggunaan RAM/VRAM, estimasi biaya, serta kebutuhan tenaga manusia [30], [31].

---

## 1.2 Rumusan Masalah

Mengacu pada latar belakang yang telah diuraikan, rumusan masalah dalam penelitian ini disusun menjadi empat pertanyaan utama:

1. Bagaimana merancang proses pengumpulan data situs web dari berbagai sumber, pembersihan teks, penghapusan duplikasi konten memakai algoritma SHA-256, serta penyimpanannya ke dalam *Data Warehouse* PostgreSQL 16 agar siap diolah secara otomatis?
2. Bagaimana menerapkan dan membandingkan kualitas kategorisasi teks situs web ke dalam kelas **Berisiko** dan **Tidak Berisiko** menggunakan enam metode tanpa data latih berlabel dari keluarga *Clustering* (`TF-IDF + K-Means`, `SBERT + K-Means`), *Cosine Similarity* (`TF-IDF + Cosine`, `SBERT + Cosine`), serta *Large Language Model* (LLM Lokal `Qwen3 4B` dan LLM *Cloud* `Gemini 3.1 Flash-Lite`) pada masukan teks yang setara?
3. Bagaimana perbandingan keenam metode tersebut ditinjau dari kualitas pengelompokan internal tanpa label, ketepatan terhadap acuan eksternal *Silver Standard*, kecepatan dan skalabilitas pemrosesan, konsumsi RAM dan VRAM GPU, estimasi biaya, serta kebutuhan intervensi manusia?
4. Bagaimana mewujudkan alur kategorisasi otomatis dan hasil pengayaan data tersebut ke dalam portal web interaktif untuk mendukung analisis dan pengambilan keputusan?

---

## 1.3 Tujuan

Selaras dengan rumusan masalah di atas, tujuan penelitian ini adalah:

1. Merancang dan membangun alur pengumpulan data situs web secara paralel dari beragam sumber daring, tahapan *preprocessing* dan deduplikasi SHA-256, serta penyimpanan terstruktur pada *Data Warehouse* PostgreSQL 16 hingga membentuk *Data Mart* konten unik siap olah.
2. Menerapkan enam metode kategorisasi teks tanpa data latih berlabel (`TF-IDF + K-Means`, `Multilingual SBERT + K-Means`, `TF-IDF + Cosine Similarity`, `Multilingual SBERT + Cosine Similarity`, `Ollama Qwen3 4B` lokal, dan `Gemini 3.1 Flash-Lite` *cloud*) pada format teks situs web yang seragam untuk kelas **Berisiko** dan **Tidak Berisiko**.
3. Mengevaluasi dan membandingkan keenam metode tersebut secara menyeluruh berdasarkan metrik struktur *unsupervised* (*Silhouette*, *Davies-Bouldin*, *Calinski-Harabasz*, *Stabilitas ARI*), metrik ketepatan eksternal terhadap *Silver Standard* (*Accuracy*, *Precision*, *Recall*, *F1-Score*, *Bootstrap* 95% CI, dan uji *McNemar* terkoreksi *Holm-Bonferroni*), uji skalabilitas hingga seluruh *Data Mart*, konsumsi RAM/VRAM, estimasi biaya, dan kebutuhan tenaga manusia.
4. Mengimplementasikan alur pemeriksaan otomatis dan tampilan hasil pengayaan *Data Warehouse* ke dalam portal web interaktif berbasis Next.js yang diuji fungsionalitas dan keamanannya secara *black-box*.

---

## 1.4 Manfaat

Hasil penelitian ini diharapkan memberikan manfaat sebagai berikut:

1. **Manfaat Akademis.** Penelitian ini memberikan bukti empiris yang adil mengenai kelebihan dan batas tiga paradigma pengolahan teks tanpa data latih (*Clustering*, *Cosine Similarity*, dan *LLM Lokal maupun Cloud*) pada korpus situs web multibahasa di lingkungan Institut Teknologi PLN.
2. **Manfaat Praktis bagi Tim *Data Engineering* dan Analis.** Hasil pengukuran kecepatan, biaya, pemakaian GPU lokal, dan tingkat ketepatan tiap metode dapat menjadi panduan nyata bagi organisasi untuk memilih metode paling hemat dan tepat guna saat mengubah ribuan dokumen teks mentah menjadi data terstruktur di *Data Warehouse*.
3. **Manfaat Praktis bagi Pengguna Umum.** Portal web inspeksi langsung memungkinkan pemeriksaan indikasi risiko suatu tautan situs web secara aman dari sisi peladen tanpa harus membuka halaman mencurigakan langsung di peramban pribadi.

---

## 1.5 Ruang Lingkup Masalah

Agar pembahasan tetap terfokus dan terukur, ruang lingkup penelitian dibatasi sebagai berikut:

1. **Fokus Metode Tanpa Data Latih Berlabel.** Penelitian ini secara sengaja tidak menggunakan model terawasi (*supervised learning* seperti SVM atau *fine-tuning* BERT) pada eksperimen utama, melainkan membandingkan enam metode yang sama-sama tidak memerlukan data latih berlabel: `M1` (*TF-IDF + MiniBatch K-Means*), `M2` (*Multilingual SBERT + MiniBatch K-Means*), `M3` (*TF-IDF + Cosine Similarity*), `M4` (*Multilingual SBERT + Cosine Similarity*), `M5` (*LLM Lokal Ollama Qwen3 4B*), dan `M6` (*LLM Cloud Gemini 3.1 Flash-Lite*).
2. **Skema Dua Kelas Risiko.** Evaluasi komparatif difokuskan pada dua kelas operasional, yaitu **Berisiko** (terindikasi memuat perjudian daring, *phishing*/penipuan, pinjaman ilegal, bajakan, *malware*, atau pornografi) dan **Tidak Berisiko** (tidak ditemukan indikasi risiko dari teks dan domain yang teramati). Pemilihan kelas ini didasarkan pada fakta bahwa teks halaman statis tidak dapat menetapkan status hukum (*legal/ilegal*) maupun menjamin keamanan teknis absolut (*aman/tidak aman*).
3. **Korpus Data dan Kesetaraan Masukan.** Data mentah berjumlah 107.830 rekaman hasil *crawling* pasif HTML berbahasa Go (tanpa eksekusi JavaScript) di VPS Singapura, yang setelah dibersihkan dan dideduplikasi SHA-256 membentuk *Data Mart* berisi 29.883 konten unik multibahasa. Seluruh enam metode menerima masukan teks seragam (domain, judul, deskripsi meta, dan potongan teks hingga 1.500 karakter).
4. **Protokol Evaluasi Tanpa Label Subjektif Mahasiswa.** Kualitas pengelompokan internal dan uji skalabilitas (`100` hingga `29.883` situs) dijalankan tanpa label sama sekali pada seluruh *Data Mart* untuk metode lokal (`M1`–`M4`). Sementara itu, ketepatan dua kelas seluruh enam metode (`M1`–`M6`) diukur pada **300 situs *Silver Standard* seimbang** (150 `Berisiko` + 150 `Tidak Berisiko`) yang disusun secara otomatis berdasarkan konsensus pihak ketiga (sumber daftar populer/ancaman eksternal ditambah verifikasi VirusTotal API v3), bukan pelabelan manual satu mahasiswa.
5. **Lingkungan Eksekusi Lokal dan *Cloud*.** Seluruh eksperimen lokal (`M1`–`M5`) dijalankan pada laptop peneliti (Intel Core i5-12500H, RAM 16 GB, NVIDIA GeForce RTX 3050 4 GB VRAM) bersama PostgreSQL 16 dan portal web Next.js lokal, sedangkan `M6` diakses melalui Gemini API.

---

## 1.6 Kebaharuan

Kontribusi utama yang membedakan penelitian ini dari studi sebelumnya mencakup tiga hal:

1. **Perbandingan Adil Enam Metode Tanpa Data Latih Lintas Tiga Paradigma pada Korpus Multibahasa Nyata.** Alih-alih hanya menguji satu model atau membandingkan LLM dengan metode kata kunci sederhana, penelitian ini mengadu *Clustering* (leksikal dan semantik), *Cosine Similarity* (mereplikasi gagasan penelitian dosen ITPLN Siswipraptini et al. [11] bersama versi *Multilingual SBERT*), LLM lokal ringan (`Qwen3 4B` pada GPU 4 GB), serta LLM *cloud* (`Gemini 3.1 Flash-Lite`) menggunakan teks masukan yang sama persis.
2. **Evaluasi Lima Dimensi *Data Engineering* dan Protokol *Silver Standard* Multi-Vendor.** Keberhasilan metode tidak hanya diukur dari akurasi semata, melainkan juga kualitas struktur kelompok (*Silhouette*, *DBI*, *CHI*, *Stabilitas ARI*), kurva skalabilitas hingga 29.883 dokumen unik, konsumsi RAM/VRAM, estimasi biaya, dan kebutuhan tenaga manusia, dengan acuan eksternal *Silver Standard* berbasis konsensus VirusTotal API v3 dan sumber terkurasi tanpa pelabelan subjektif anotator tunggal.
3. **Integrasi Penuh Siklus CRISP-DM dari Akuisisi Paralel hingga Pengayaan *Data Warehouse* dan Portal Web.** Penelitian ini mewujudkan seluruh tahapan CRISP-DM hingga fase *deployment* melalui *crawler* Go konkuren, deduplikasi konten SHA-256 lintas domain, keluaran terstruktur JSON pada LLM lokal maupun *cloud*, serta portal web inspeksi yang teruji secara *black-box*.

---

# BAB II: TINJAUAN PUSTAKA

## 2.1 Penelitian yang Relevan

Kategorisasi teks situs web secara otomatis telah diteliti melalui berbagai pendekatan, mulai dari pembelajaran mesin terawasi, pencocokan kemiripan kosakata, pengelompokan tanpa label (*clustering*), hingga pemanfaatan *Large Language Model* (LLM).

Pada kelompok metode berbasis fitur URL dan HTML, Aljofey et al. [32] menggabungkan ciri alamat URL dan struktur konten HTML menggunakan model pembelajaran terawasi untuk mendeteksi situs *phishing*, dan membuktikan bahwa penggabungan keduanya lebih akurat daripada fitur tunggal. Pendekatan serupa diterapkan Chen et al. [33] dan Wang et al. [34] untuk mengenali situs perjudian dan pornografi dari pola teks serta tampilan halaman. Sementara itu, Kamdan et al. [5] meneliti deteksi promosi judi daring pada komentar YouTube Indonesia memakai IndoBERT dan menunjukkan bahwa penyebaran tautan berbahaya kerap menyamar memakai huruf dekoratif. Namun, seluruh metode terawasi tersebut bergantung pada ketersediaan data latih berlabel yang mahal dibuat dan harus dilatih ulang ketika pola situs berubah.

Pada kelompok metode *zero-shot* dan LLM untuk situs web, Bozzolan et al. [9] menguji LLM guna mengklasifikasikan daftar situs web tanpa label awal dan menyimpulkan bahwa LLM mampu menggantikan pelabelan manual yang lambat. Rashid et al. [35] menunjukkan bahwa LLM dapat mengklasifikasikan URL berbahaya sekaligus menghasilkan penjelasan alasan keputusan dalam satu panggilan. Trad dan Chehab [36] membandingkan rekayasa *prompt* melawan *fine-tuning* pada deteksi *phishing* dan menemukan bahwa *prompt* terstruktur cukup bersaing tanpa biaya pelatihan bobot. Wang dan Hooi [37] serta Li et al. [38] turut menegaskan keefektifan penggabungan URL dan isi halaman pada LLM, sementara Goldenits et al. [39] mengevaluasi model bahasa berukuran kecil (*small language models*) untuk menimbang keseimbangan antara akurasi, biaya, dan privasi data lokal.

Di lingkungan Institut Teknologi PLN (ITPLN), sejumlah studi dosen menjadi pijakan penting bagi penelitian ini. Chairat et al. [18] dan Asri et al. [19], [40] menunjukkan keunggulan model berbasis Transformer (*IndoBERT* dan *IndoBERTweet*) dibandingkan algoritma klasik pada teks berbahasa Indonesia. Khusus untuk metode tanpa pelatihan terawasi yang kompleks, Siswipraptini et al. [11] menguji algoritma *Cosine Similarity* pada 970 teks hasil *web scraping* sepuluh kategori dan mencatat keterbatasan kemiripan kosakata murni (*TF-IDF*) ketika dokumen memakai istilah berbeda untuk makna serupa. Di sisi pengelolaan data, Jatnika et al. [24] menyoroti pentingnya kualitas pembersihan data hasil *web mining*, Djunaidi et al. [25] menerapkan analitik *big data* teks dan *clustering* pada domain web, serta Afandi et al. [41] menerapkan kerangka kerja CRISP-DM untuk pemodelan penilaian risiko.

Rangkuman perbandingan 12 studi utama tersebut disajikan pada Tabel 2.1, diikuti matriks celah penelitian pada Tabel 2.2.

**Tabel 2.1 Ringkasan Penelitian Terdahulu yang Relevan**

| No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini |
| :-: | --- | --- | --- | --- |
| 1 | Bozzolan et al. (2025) [9] | Klasifikasi situs web tanpa label memakai LLM. | LLM efektif memberi label awal pada korpus web tak berlabel. | Belum membandingkan LLM lokal vs *cloud* serta belum menguji *Clustering* dan *Cosine* pada data yang sama. |
| 2 | Rashid et al. (2024) [35] | Klasifikasi URL berbahaya + penjelasan otomatis memakai LLM. | LLM menghasilkan kategori sekaligus ringkasan alasan. | Hanya membaca string URL tanpa konten HTML penuh dan tanpa *Data Warehouse*. |
| 3 | Trad & Chehab (2024) [36] | *Prompt engineering* vs *fine-tuning* LLM untuk *phishing*. | Rekayasa *prompt* kompetitif tanpa proses *fine-tuning*. | Belum diadu dengan *SBERT Cosine* maupun *K-Means Clustering*. |
| 4 | Wang & Hooi (2024) [37]; Li et al. (2025) [38] | Deteksi *phishing* memakai LLM dari URL dan konten halaman. | Penggabungan URL dan konten meningkatkan ketepatan deteksi. | Biaya API tinggi (khususnya multi-agen) dan belum menguji model lokal ringan. |
| 5 | Goldenits et al. (2025) [39] | Evaluasi efisiensi biaya, latensi, dan privasi model bahasa kecil. | Model bahasa ringan memberi keseimbangan biaya dan kinerja terbaik. | Belum diintegrasikan ke *Data Warehouse* SHA-256 dan uji skala puluhan ribu situs. |
| 6 | Aljofey et al. (2022) [32] | Deteksi *phishing* dari fitur URL dan HTML (terawasi). | Gabungan URL dan HTML konsisten melampaui fitur tunggal. | Membutuhkan data latih berlabel dan rekayasa fitur manual. |
| 7 | Chen et al. (2020) [33]; Wang et al. (2022) [34] | Deteksi situs judi dan pornografi dari teks dan gambar. | Efektif mengenali situs judi meski ada kamuflase. | Perlu model latih khusus tiap jenis ancaman. |
| 8 | Kamdan et al. (2025) [5] | Deteksi promosi judi di komentar YouTube memakai IndoBERT. | Memvalidasi penyebaran tautan judi di komentar YouTube RI. | Berhenti di teks komentar, belum mengambil isi halaman situs tujuan. |
| 9 | Siswipraptini et al. (2023) [11] | Klasifikasi teks *web scraping* memakai *Cosine Similarity*. | Menunjukkan batas kemiripan kosakata murni pada teks web. | Domain lowongan kerja dan belum membandingkan *TF-IDF Cosine* dengan *SBERT Cosine* dan LLM. |
| 10 | Chairat et al. (2025) [18]; Asri et al. (2022, 2025) [19], [40] | Klasifikasi teks Indonesia memakai Transformer dan pelabelan otomatis. | Arsitektur Transformer unggul memahami konteks bahasa. | Fokus pada ulasan dan komentar, belum membandingkan metode tanpa label untuk pengayaan *Data Warehouse*. |
| 11 | Jatnika et al. (2024) [24]; Djunaidi et al. (2025) [25] | Kualitas pengumpulan data *web mining* dan *clustering* teks web. | Kebersihan data menentukan mutu analitik teks skala besar. | Belum memadukan deduplikasi SHA-256, *SBERT*, dan LLM lokal/cloud. |
| 12 | Afandi et al. (2024) [41] | Penerapan CRISP-DM pada penilaian risiko. | Kerangka CRISP-DM membuat proses pemodelan terstruktur. | Fokus data tabular kredit, bukan teks situs web multibahasa. |

**Tabel 2.2 Matriks Kesenjangan Penelitian (*Research Gap Matrix*)**

| Penulis (Tahun) | 0 Data Latih | *Clustering* | *Cosine* (TF-IDF / SBERT) | LLM Lokal & *Cloud* | Uji Skala >20rb + RAM/VRAM | *Data Warehouse* & Web |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| Siswipraptini et al. (2023) [11] | Sebagian | Tidak | TF-IDF | Tidak | Tidak | Tidak |
| Djunaidi et al. (2025) [25] | Ya | Ya | Tidak | Tidak | Tidak | Tidak |
| Trad & Chehab (2024) [36] | Ya | Tidak | Tidak | *Cloud* saja | Tidak | Tidak |
| Bozzolan et al. (2025) [9] | Ya | Tidak | Tidak | *Cloud* saja | Tidak | Tidak |
| Goldenits et al. (2025) [39] | Ya | Tidak | Tidak | Ya | Tidak | Tidak |
| **Penelitian Ini (2026)** | **Ya (6 Metode)** | **Ya (`M1`, `M2`)** | **Ya (`M3`, `M4`)** | **Ya (`M5`, `M6`)** | **Ya (29.883 Situs)** | **Ya (PostgreSQL + Next.js)** |

Berdasarkan Tabel 2.1 dan Tabel 2.2, terlihat celah yang jelas: belum ada penelitian yang membandingkan secara langsung enam metode tanpa data latih lintas tiga paradigma (*Clustering*, *Cosine Similarity*, dan *LLM Lokal maupun Cloud*) pada masukan teks situs web multibahasa yang sama persis, lengkap dengan uji skalabilitas, pemakaian GPU lokal, kebutuhan tenaga manusia, serta integrasi *Data Warehouse* dan portal web.

---

## 2.2 Landasan Teori

### 2.2.1 Rekayasa Data Web, *Data Warehouse*, dan Deduplikasi SHA-256

Pengolahan data teks situs web dalam jumlah besar membutuhkan alur *Extract, Transform, Load* (ETL) yang rapi. Sebagaimana dijelaskan Khan et al. [42], tahap *Extract* mengambil data mentah dari beragam sumber daring, *Transform* membersihkan kode HTML, halaman kosong, serta kesalahan format, lalu *Load* menyimpannya ke repositori analitik. Menurut Nambiar dan Mundra [43], *Data Warehouse* menggunakan skema bintang (*Star Schema*) yang memisahkan tabel fakta dan tabel dimensi, lalu membentuk *Data Mart* bersih khusus untuk pemodelan.

Untuk mencegah pemborosan komputasi akibat banyak situs *mirror* yang isinya sama persis, diterapkan sidik jari digital berbasis *Secure Hash Algorithm 256-bit* (SHA-256). Merujuk pada standar resmi *National Institute of Standards and Technology* (NIST) FIPS PUB 180-4 [29], SHA-256 mengubah teks panjang sembarang menjadi kode unik 64 karakter heksadesimal yang tahan benturan, sehingga dua halaman berteks identik langsung dikenali dan cukup diproses satu kali. Pada sisi konteks domain studi kasus, batasan ciri konten berisiko di Indonesia mengacu pada kerangka regulasi ruang digital meliputi UU Nomor 1 Tahun 2024 tentang ITE [44], UU Nomor 4 Tahun 2023 tentang P2SK [45], UU Nomor 28 Tahun 2014 tentang Hak Cipta [46], UU Nomor 44 Tahun 2008 tentang Pornografi [47], serta prinsip penambangan intelijen ancaman oleh Sun et al. [48].

### 2.2.2 Representasi Teks: TF-IDF dan *Multilingual Sentence-BERT*

Agar komputer dapat menghitung kemiripan atau mengelompokkan teks, dokumen harus diubah dulu menjadi angka (vektor). Pendekatan klasik yang paling cepat adalah *Term Frequency-Inverse Document Frequency* (TF-IDF), yang memberi bobot tinggi pada kata yang sering muncul di satu halaman tetapi jarang muncul di halaman lain. Kekurangannya, TF-IDF hanya mencocokkan bentuk kata secara harfiah sehingga dua kalimat berbeda bahasa atau bersinonim dianggap tidak mirip.

Untuk memahami makna lintas bahasa, Reimers dan Gurevych [12] memperkenalkan *Sentence-BERT* (SBERT) berbasis jaringan siamese Transformer yang memetakan seluruh kalimat atau paragraf ke satu vektor makna padat. Pengembangan lanjutannya melalui distilasi pengetahuan multibahasa oleh Reimers dan Gurevych [13] menghasilkan model ringan seperti `paraphrase-multilingual-MiniLM-L12-v2` yang memetakan lebih dari 50 bahasa ke dalam ruang vektor 384 dimensi yang sama. Dengan cara ini, halaman kasino berbahasa Indonesia, Inggris, Vietnam, dan Polandia akan berada di posisi vektor yang berdekatan.

### 2.2.3 *Clustering* (*MiniBatch K-Means*) dan *Cosine Similarity*

Dalam pengolahan data tanpa label, terdapat dua cara utama memanfaatkan vektor teks tersebut. Pertama adalah *clustering* menggunakan *MiniBatch K-Means* yang dirumuskan oleh Sculley [10] sebagai versi hemat memori dari *K-Means* untuk data web skala besar. Algoritma ini membagi dokumen ke dalam $k$ kelompok berdasarkan jarak terdekat ke titik pusat kelompok (*centroid*) yang diperbarui lewat potongan data kecil (*mini-batch*). Karena *clustering* bekerja tanpa mengetahui definisi kategori bisnis, kelompok yang terbentuk (`Cluster 0` dan `Cluster 1`) tetap membutuhkan tahap penafsiran manusia agar dapat diberi nama kategori.

Kedua adalah metode *Cosine Similarity* berbasis deskripsi kategori. Pendekatan ini mengukur sudut kemiripan antara vektor teks sebuah situs dengan vektor teks definisi kelas referensi (*Berisiko* dan *Tidak Berisiko*), lalu memilih kelas dengan skor kemiripan tertinggi. Berbeda dari *clustering*, metode ini langsung menghasilkan nama kategori yang dibutuhkan organisasi tanpa data latih berlabel, dan dapat dijalankan baik di atas vektor kata (TF-IDF) maupun vektor makna (SBERT).

### 2.2.4 *Large Language Model* (LLM), *Zero-Shot Prompting*, dan *Structured Output*

*Large Language Model* adalah model bahasa besar berbasis arsitektur Transformer yang diperkenalkan Vaswani et al. [14] dan diulas menyeluruh oleh Zhao et al. [17]. Melalui mekanisme *self-attention*, model mampu membaca hubungan makna antar-kata di seluruh paragraf sekaligus. Sebagaimana ditunjukkan Yin et al. [15], Brown et al. [16], dan survei Liu et al. [49], kemampuan pemahaman bahasa ini memungkinkan klasifikasi *zero-shot*: pengguna cukup menuliskan definisi kategori dan aturan keputusan di dalam instruksi (*prompt*) tanpa perlu melatih ulang model.

Pada penerapannya, LLM dapat dijalankan lewat layanan *cloud* seperti keluarga Google Gemini [50], [20] yang menawarkan konteks panjang dan *batch* cepat, maupun dijalankan secara lokal pada komputer sendiri seperti keluarga model terbuka Qwen3 [21] melalui perangkat lunak Ollama guna menjaga privasi data dan menghilangkan biaya per token API. Agar hasil LLM dapat langsung masuk ke kolom basis data tanpa gagal pembacaan (*parsing*), diterapkan *Structured Output* berformat JSON mengikuti prinsip pembatasan ruang token yang diulas Liu et al. [22], Shen et al. [51], Tam et al. [52], dan Willard dan Louf [23], serta prinsip pembatasan bukti keamanan siber oleh Xu et al. [53] dan Zhang et al. [54].

### 2.2.5 Metodologi CRISP-DM dan Metrik Evaluasi Tanpa Data Latih

Penelitian ini mengikuti enam fase standar *Cross-Industry Standard Process for Data Mining* (CRISP-DM) mengacu pada Chapman et al. [55], Schröer et al. [27], Martínez-Plumed et al. [56], dan Brzozowska et al. [28], yakni *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*.

Karena penelitian membandingkan *clustering*, *cosine similarity*, dan *LLM*, evaluasi dilakukan pada dua lapis metrik yang saling melengkapi:
1. **Metrik Internal *Unsupervised* (tanpa label):** meliputi *Silhouette Score* yang dirumuskan Rousseeuw [57] untuk mengukur kekompakan dan pemisahan kelompok, *Davies-Bouldin Index* (DBI) oleh Davies dan Bouldin [58] yang makin kecil makin baik, *Calinski-Harabasz Index* (CHI), serta *Adjusted Rand Index* (ARI) oleh Hubert dan Arabie [59] untuk mengukur kestabilan hasil antar-pengulangan.
2. **Metrik Eksternal terhadap *Silver Standard* 2 Kelas:** mengacu pada Grandini et al. [30] dan Rainio et al. [31], digunakan *Confusion Matrix*, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score*, *Macro-F1*, *ARI*, dan *Normalized Mutual Information* (NMI), dilengkapi interval kepercayaan *Bootstrap* 95% serta uji signifikansi *McNemar* berpasangan dengan koreksi *Holm-Bonferroni*. Acuan situs populer memakai standar ilmiah Tranco yang dikembangkan Le Pochat et al. [26] bersama verifikasi reputasi eksternal VirusTotal agar terbebas dari bias subjektif anotator tunggal.

---

## 2.3 Kerangka Pemikiran

Alur pemikiran penelitian ini merangkum seluruh perjalanan dari persoalan melimpahnya teks situs web tak berlabel, persiapan *Data Warehouse* terdeduplikasi SHA-256, perbandingan adil enam metode tanpa data latih lintas tiga paradigma (*Clustering*, *Cosine Similarity*, dan *LLM Lokal/Cloud*), evaluasi lima dimensi *Data Engineering*, hingga penerapan pada portal web interaktif. Skema lengkap kerangka pemikiran ditampilkan pada Gambar 2.1.

![Gambar 2.1 Kerangka Pemikiran Penelitian](../Gambar/v3/gambar_v3_kerangka_pemikiran.png)

*Gambar 2.1 Kerangka Pemikiran Penelitian*

---

# BAB III: METODOLOGI PENELITIAN

## 3.1 Metodologi Penelitian Berbasis CRISP-DM

Penelitian ini menggunakan kerangka kerja *Cross-Industry Standard Process for Data Mining* (CRISP-DM) untuk memandu seluruh proses rekayasa data, pemodelan, evaluasi, hingga penerapan aplikasi web. Sebagaimana dijelaskan oleh Schröer et al. [27], CRISP-DM merupakan kerangka kerja yang paling banyak dipakai dalam proyek penambangan data karena membagi pekerjaan menjadi enam fase yang runtut dan terukur, yakni *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Temuan ini selaras dengan kajian Brzozowska et al. [28] yang menekankan bahwa sebagian besar pekerjaan rekayasa data berada pada fase pemahaman dan persiapan data sebelum pemodelan dijalankan.

Mengacu pada pedoman asli yang dirumuskan Chapman et al. [55] serta kajian modernnya oleh Martínez-Plumed et al. [56], alur CRISP-DM bersifat siklis sehingga peneliti dapat kembali memperbaiki persiapan data atau rancangan model ketika evaluasi menemukan kelemahan. Penerapan CRISP-DM untuk pemodelan penilaian risiko juga telah dipraktikkan di lingkungan Institut Teknologi PLN (ITPLN) oleh Afandi et al. [41], yang menunjukkan bahwa pembagian fase yang jelas memudahkan pelacakan antara rumusan masalah, data, dan hasil pengujian.

Berbeda dari penelitian klasifikasi terawasi yang menuntut ribuan label manual buatan manusia, penelitian ini membandingkan secara setara tiga paradigma kategorisasi teks tanpa data latih berlabel (*zero training labels*): *Clustering* (`M1`, `M2`), *Cosine Similarity* berbasis deskripsi kelas (`M3`, `M4`), serta *Large Language Model* (LLM) lokal dan *cloud* (`M5`, `M6`). Sebagaimana diulas Djunaidi et al. [25], metode *clustering* bekerja mengelompokkan data tanpa label awal sehingga tetap memerlukan penafsiran kelompok, sedangkan pendekatan *Cosine Similarity* yang diteliti Siswipraptini et al. [11] serta *zero-shot* LLM yang diuji Bozzolan et al. [9] langsung memetakan teks ke nama kategori yang ditentukan. Pemetaan lengkap keenam fase CRISP-DM pada penelitian ini diperlihatkan pada Gambar 3.1, dengan rincian fase *Business Understanding* telah dibahas pada BAB I.

![Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase](../Gambar/v3/gambar_v3_crisp_dm.png)

*Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase*

Untuk melengkapi pemetaan konseptual tersebut, bagan alir sistem formal disusun pada Gambar 3.2 menggunakan simbol baku Tabel 7 Pedoman Tugas Akhir ITPLN 2025. Bagan alir ini menggambarkan urutan proses dari pengumpulan data paralel, penyaringan dan deduplikasi SHA-256 ke *Data Mart*, pembentukan *Silver Standard* berbasis konsensus pihak ketiga, eksekusi enam metode tanpa data latih, evaluasi lima dimensi, hingga penerapan portal web.

![Gambar 3.2 Flowchart Formal Alur Kerja Sistem (Simbol Baku Tabel 7 ITPLN 2025)](../Gambar/v3/gambar_v3_flowchart_formal.png)

*Gambar 3.2 Flowchart Formal Alur Kerja Sistem (Simbol Baku Tabel 7 ITPLN 2025)*

---

## 3.2 Perumusan Skema Dua Kelas Risiko (*Berisiko* vs *Tidak Berisiko*)

Penentuan skema kelas merupakan keputusan kunci dalam rekayasa data teks agar luaran model tetap jujur terhadap batas data yang tersedia. Pada studi kasus pengawasan konten web, dua penamaan kelas yang sering dijumpai adalah *Legal/Ilegal* dan *Aman/Tidak Aman*. Namun, kedua istilah tersebut memiliki kelemahan metodologis apabila keputusan hanya diambil dari teks halaman statis hasil *web scraping*:

1. **Kelemahan istilah *Legal/Ilegal*:** Penetapan legalitas suatu situs merupakan kewenangan regulator hukum seperti Komdigi, OJK, atau pengadilan. Sebuah situs usaha rintisan yang sah dapat saja belum tercantum pada direktori resmi sehingga keliru dianggap ilegal, sementara situs *phishing* kerap menyalin teks perusahaan resmi agar tampak legal.
2. **Kelemahan istilah *Aman/Tidak Aman*:** Label *aman* mengesankan jaminan keamanan teknis menyeluruh atas server dan jaringan. Padahal, situs resmi dapat saja disusupi skrip berbahaya yang tidak tampak pada teks statis, sedangkan situs baru yang belum memasang sertifikat SSL belum tentu berbahaya.

Berdasarkan pertimbangan tersebut, penelitian ini menetapkan dua kelas operasional yang lebih jujur, terukur, dan dapat dipertanggungjawabkan secara ilmiah, yaitu **Berisiko** dan **Tidak Berisiko**. Batasan indikator konten berisiko mengacu pada regulasi ruang digital di Indonesia, meliputi UU Nomor 1 Tahun 2024 tentang ITE [44], UU Nomor 4 Tahun 2023 tentang P2SK [45], UU Nomor 28 Tahun 2014 tentang Hak Cipta [46], UU Nomor 44 Tahun 2008 tentang Pornografi [47], Laporan Tahunan Komdigi 2025 [1], serta Siaran Pers Satgas PASTI OJK [60], [2], dilengkapi literatur deteksi ancaman web oleh Aljabri et al. [8], Aljofey et al. [32], Zieni et al. [7], Chen et al. [33], dan Wang et al. [34]. Definisi operasional kedua kelas dirangkum pada Tabel 3.1.

**Tabel 3.1 Definisi Operasional Skema Dua Kelas Risiko Situs Web**

| Kelas Risiko | Definisi Operasional Berdasarkan URL dan Teks Halaman | Cakupan Indikator Utama | Batasan Khusus (Anti-Salah Tafsir) |
| --- | --- | --- | --- |
| **Berisiko** | Situs web yang teks halaman, judul, deskripsi meta, atau alamat domainnya menunjukkan indikasi jelas keterlibatan dalam aktivitas berbahaya atau konten terlarang sehingga berpotensi merugikan pengguna. | Perjudian daring (*slot*, kasino, togel, taruhan bola), *phishing* atau penipuan pencurian kata sandi/OTP dan investasi bodong, penawaran pinjaman daring tanpa izin OJK, situs bajakan (*streaming* ilegal, *crack*, *mod APK*), penyebaran *malware*, serta pornografi [44], [45], [46], [47], [1], [60], [2], [8], [32], [7], [33], [34]. | Mencakup situs pelaku atau penyebar langsung, bukan sekadar portal berita yang meliput kejahatan siber. |
| **Tidak Berisiko** | Situs web yang berdasarkan teks halaman dan domain yang teramati tidak menampilkan indikasi bahaya atau aktivitas terlarang di atas. | Portal resmi pemerintah, universitas, media massa, perusahaan bisnis wajar, dokumentasi teknologi, perdagangan elektronik resmi, layanan keuangan berizin, serta artikel berita atau edukasi yang membahas bahaya judi/pinjol/*phishing*. | Tidak berarti jaminan keamanan teknis mutlak; artinya tidak ada bukti risiko pada teks yang diperiksa. |

---

## 3.3 Pengumpulan Data, *Preprocessing*, dan *Data Warehouse* PostgreSQL 16

Fase *Data Understanding* dan *Data Preparation* memisahkan tugas pengumpulan data di peladen *cloud* luar negeri dari pengolahan dan penyimpanan *Data Warehouse* di komputer lokal. Merujuk pada Siaran Pers Komdigi tanggal 1 dan 8 Oktober 2026 [3], [4], sebagian besar peladen situs perjudian dan konten terlarang berada di luar negeri serta menyebar hingga ke kolom komentar YouTube. Menjalankan *crawler* dari mesin virtual di Singapura menjaga perangkat lokal tetap aman sekaligus memungkinkan pembacaan isi halaman asli tanpa terpotong halaman blokir penyedia internet lokal. Keseluruhan arsitektur pengumpulan data, tahapan ETL, dan skema bintang (*Star Schema*) PostgreSQL 16 ditampilkan pada Gambar 3.3.

![Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL](../Gambar/v3/gambar_v3_arsitektur_collecting_warehouse.png)

*Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL*

### 3.3.1 Arsitektur Pengumpulan Data Paralel (Bahasa Go)

Modul pengumpulan data (`1_Data_Collecting`) dibangun memakai bahasa Go dengan pola *worker pool* sebanyak 35 hingga 40 *goroutine* paralel di VPS Microsoft Azure region Singapura. Penelusuran tautan menerapkan metode *Breadth-First* dan *Depth-Limited Web Crawling* hingga kedalaman dua tingkat agar memperoleh keragaman domain yang luas secara cepat. Strategi akuisisi multi-sumber ini merujuk pada survei *Cyber Threat Intelligence* oleh Sun et al. [48], ulasan batas daftar hitam statis oleh Safi dan Singh [6], serta pentingnya desain pengumpulan data *web mining* oleh Jatnika et al. [24].

Daftar bibit URL dihimpun dari tiga jalur utama dengan pembatasan kuota seimbang per sumber:
1. **Jalur Ekstraksi YouTube (YouTube Data API v3):** mengambil tautan eksternal dari deskripsi video, komentar, dan bio kanal pada pencarian kata kunci rawan, selaras dengan temuan Kamdan et al. [5] dan penelitian analisis komentar YouTube oleh Chairat et al. [18].
2. **Jalur Mesin Pencari (Serper Search API):** mengumpulkan hasil pencarian terkurasi untuk topik rawan (judi daring, pinjaman ilegal, bajakan, penipuan) serta situs resmi dan edukasi Indonesia.
3. **Jalur Umpan Publik Terkurasi:** memadukan daftar situs populer internasional Tranco Top 1 Million yang dirancang Le Pochat et al. [26] dan daftar situs resmi Indonesia sebagai kelompok non-ancaman, bersama umpan komunitas keamanan terbuka (OpenPhish, Phishing.Database, HaGeZi Threat Intelligence Feeds, HaGeZi Gambling, dan BlocklistProject Piracy).

Untuk setiap tautan, *crawler* menelusuri pengalihan pemendek tautan (`bit.ly`, `linktr.ee`, `heylink.me`, `s.id`), mencatat alamat IP, kode HTTP, status sertifikat SSL, serta mengekstrak judul, deskripsi meta, dan teks bersih HTML secara pasif tanpa menjalankan skrip JavaScript. Seluruh hasil disimpan dalam arsip `.jsonl.gz` dan menghasilkan **107.830 rekaman mentah** mencakup **101.109 situs unik**.

### 3.3.2 *Preprocessing*, Deduplikasi SHA-256, dan *Data Mart* Konten Unik

Data mentah hasil *crawling* masih memuat situs mati, halaman kosong, sisa kode HTML, parameter pelacakan URL, serta banyak domain *mirror* yang isinya sama persis. Mengikuti prinsip *Extract, Transform, Load* (ETL) oleh Khan et al. [42] serta pemodelan *Data Warehouse* dan *Data Mart* oleh Nambiar dan Mundra [43], modul Python (`2_Data_Warehouse`) memproses data menuju PostgreSQL 16 melalui empat langkah utama:

1. **Penampungan Mentah (*Staging*):** memuat seluruh 107.830 baris mentah ke tabel `stg_hasil_crawl` agar rekam jejak data asli tetap terjaga.
2. **Pembersihan dan Kanonikalisasi:** menyeragamkan alamat URL, memisahkan ekstensi TLD majemuk (`.co.id`, `.go.id`, `.ac.id`), menghapus karakter kontrol serta spasi ganda, menghitung jumlah kata, dan mendeteksi bahasa teks.
3. **Deduplikasi Konten Lintas Domain dengan SHA-256:** merujuk standar kriptografi *National Institute of Standards and Technology* (NIST) FIPS PUB 180-4 [29], setiap situs ke-$i$ dihitung sidik jari 256-bit (64 karakter heksadesimal) dari gabungan teks judul $j_i$, deskripsi meta $d_i$, dan teks bersih $t_i$ yang telah dinormalisasi:

$$h_i = \text{SHA-256}\!\left(\text{norm}(j_i) \parallel \text{norm}(d_i) \parallel \text{norm}(t_i)\right) \in \{0,1\}^{256} \tag{3.1}$$

Melalui persamaan (3.1), domain berbeda yang menampilkan isi teks identik langsung dikenali dan ditandai sehingga cukup diproses satu kali pada tahap pemodelan.

4. **Pembentukan *Data Mart* Bersih:** menyaring hanya rekaman berstatus `sukses` dengan panjang minimal 20 kata dan teks tidak kosong ke tabel `mart_situs_siap_model`. Dari 107.830 rekaman mentah (ditambah 10 pengujian inspeksi langsung portal web), terbentuk **31.965 situs bersih** yang terdiri atas **29.883 konten unik SHA-256** dan **2.082 duplikat konten lintas domain** (penghematan beban pemrosesan sebesar 6,51%). Struktur tabel *Data Warehouse* dirangkum pada Tabel 3.2.

**Tabel 3.2 Struktur Tabel Utama pada *Data Warehouse* PostgreSQL 16**

| No | Nama Tabel | Peran / Lapisan | Isi Utama |
| :-: | --- | --- | --- |
| 1 | `stg_hasil_crawl` | *Staging* | Menyimpan 107.830 rekaman mentah arsip VPS beserta status pemrosesan ETL. |
| 2 | `dim_situs` & `dim_sumber` | Dimensi | Identitas 101.109+ situs unik (domain, URL, TLD, IP, SSL) dan asal jalur bibit. |
| 3 | `dim_konten` & `dim_waktu` | Dimensi | Teks bersih, judul, deskripsi meta, bahasa, kunci unik `hash_konten` (SHA-256), dan kalender. |
| 4 | `fakta_crawl_situs` | Fakta | Mencatat status HTTP, jumlah pengalihan, waktu respons, dan status *crawling* tiap kunjungan. |
| 5 | `mart_situs_siap_model` | *Data Mart* | Korpus bersih 31.965 situs layak model lengkap dengan penanda `adalah_konten_unik` (29.883 unik). |
| 6 | `cache_virustotal_v3` & `silver_standard_v3` | Acuan Evaluasi | Menyimpan hasil pemeriksaan VirusTotal API v3, 300 situs *Silver Standard* uji, dan 100 situs `dev_100` terpisah. |
| 7 | `hasil_komparasi_v3` & `fakta_hasil_analisis_llm` | Fakta Hasil | Menyimpan keluaran komparasi `M1` hingga `M6`, alasan singkat LLM, dan hasil JSONB inspeksi portal web. |

---

## 3.4 Arsitektur dan Formulasi Matematis Enam Metode Tanpa Data Latih (`M1`–`M6`)

Agar perbandingan antara *Clustering*, *Cosine Similarity*, dan *Large Language Model* berjalan adil tanpa bias masukan, seluruh enam metode menerima format dokumen teks yang persis sama dari `mart_situs_siap_model`, yaitu gabungan terstruktur `"Domain | Judul | Deskripsi | Konten"` dengan pemotongan teks isi maksimal 1.500 karakter. Kolom asal sumber bibit (`tipe_sumber`, `kategori_awal`) maupun hasil VirusTotal **tidak pernah** diberikan kepada metode mana pun guna mencegah kebocoran label (*zero label leakage*). Alur arsitektur komparatif keenam metode ditampilkan pada Gambar 3.4 dan ringkasan konfigurasinya pada Tabel 3.3.

![Gambar 3.4 Arsitektur Komparatif 6 Metode Kategorisasi Teks Situs Web Tanpa Data Latih (M1-M6)](../Gambar/v3/gambar_v3_arsitektur_6metode.png)

*Gambar 3.4 Arsitektur Komparatif 6 Metode Kategorisasi Teks Situs Web Tanpa Data Latih (M1-M6)*

**Tabel 3.3 Ringkasan Konfigurasi Enam Metode Kategorisasi Teks Tanpa Data Latih (`M1`–`M6`)**

| Kode | Paradigma | Representasi & Algoritma Utama | Perangkat Eksekusi | Butuh Penamaan *Cluster*? | Biaya API |
| :-: | --- | --- | --- | :-: | :-: |
| `M1` | *Clustering* | TF-IDF (15.000 fitur, unigram–bigram) + *MiniBatch K-Means* ($k = 2$) | CPU lokal | Ya (via `dev_100`) | Rp0 |
| `M2` | *Clustering* | *Multilingual SBERT* (384-d) + *MiniBatch K-Means* ($k = 2$) | GPU RTX 3050 | Ya (via `dev_100`) | Rp0 |
| `M3` | *Cosine Similarity* | TF-IDF + *Cosine Similarity* ke 2 teks deskripsi kelas | CPU lokal | Tidak | Rp0 |
| `M4` | *Cosine Similarity* | *Multilingual SBERT* (384-d) + *Cosine Similarity* ke 2 teks deskripsi kelas | GPU RTX 3050 | Tidak | Rp0 |
| `M5` | LLM Lokal | Ollama `qwen3:4b` (*zero-shot*, $T = 0{,}1$, JSON terstruktur) | GPU RTX 3050 (4 GB) | Tidak | Rp0 |
| `M6` | LLM *Cloud* | Google `gemini-3.1-flash-lite` (*zero-shot*, $T = 0{,}1$, skema Pydantic) | API *Cloud* Google | Tidak | Berbasis token |

### 3.4.1 Representasi Teks: TF-IDF dan *Multilingual Sentence-BERT*

Metode `M1` dan `M3` mengubah teks seragam menjadi vektor bobot kata menggunakan *Term Frequency-Inverse Document Frequency* (TF-IDF) berskala sublinear (`sublinear_tf=True`, fitur unigram hingga bigram, maksimal 15.000 kosakata). Bobot istilah $w$ pada dokumen $d$ dalam korpus berjumlah $N$ dokumen dihitung mengikuti formulasi baku berikut:

$$\text{tfidf}(w, d) = \left(1 + \ln \text{tf}(w, d)\right) \cdot \ln\!\left(\frac{1 + N}{1 + \text{df}(w)}\right) \tag{3.2}$$

dengan $\text{tf}(w, d)$ menyatakan frekuensi kemunculan istilah $w$ pada dokumen $d$ dan $\text{df}(w)$ menyatakan jumlah dokumen yang memuat istilah $w$. Selanjutnya setiap vektor dokumen dinormalisasi ke panjang satuan ($L_2 = 1$).

Sementara itu, metode `M2` dan `M4` menggunakan representasi makna padat lintas bahasa melalui *Sentence-BERT* (SBERT) yang diperkenalkan Reimers dan Gurevych [12] serta versi distilasi multibahasanya [13], tepatnya model `paraphrase-multilingual-MiniLM-L12-v2`. Model jaringan *siamese Transformer* ini memetakan teks dari lebih dari 50 bahasa (termasuk Indonesia, Inggris, Vietnam, dan Rusia) ke dalam vektor padat 384 dimensi yang dinormalisasi ($L_2 = 1$), sehingga halaman bermakna serupa berada pada posisi berdekatan meski memakai kata atau bahasa berbeda.

### 3.4.2 Paradigma *Clustering*: *MiniBatch K-Means* (`M1` dan `M2`)

Untuk mengelompokkan puluhan ribu teks situs web secara hemat memori tanpa label, diterapkan algoritma *MiniBatch K-Means* yang dirumuskan Sculley [10] dengan jumlah kelompok $k = 2$, ukuran potongan `batch_size = 512`, dan `n_init = 10`. Algoritma ini meminimalkan jumlah jarak kuadrat antara vektor dokumen $\mathbf{x}_i$ terhadap pusat kelompok (*centroid*) terdekat $\boldsymbol{\mu}_j$:

$$J = \sum_{j=1}^{k} \sum_{\mathbf{x}_i \in C_j} \|\mathbf{x}_i - \boldsymbol{\mu}_j\|_2^2 \tag{3.3}$$

Pembaruan pusat kelompok dilakukan secara bertahap menggunakan sampel acak *mini-batch* sehingga jauh lebih cepat dibandingkan *K-Means* standar pada data berskala besar [10]. Untuk menjaga evaluasi eksternal 100% bebas kebocoran data (*zero leakage*), model `M1` dan `M2` hanya dilatih pada dokumen *Data Mart* di luar 300 situs uji. Karena hasil *clustering* baru berupa nomor kelompok (`Cluster 0` dan `Cluster 1`), pemetaan nama kelompok menuju kelas `Berisiko` atau `Tidak Berisiko` dilakukan semata-mata menggunakan 100 situs *development* terpisah (`dev_100`) berdasarkan proporsi risiko dominan pada tiap kelompok, tanpa pernah melihat himpunan uji.

### 3.4.3 Paradigma *Cosine Similarity* Berbasis Deskripsi Kelas (`M3` dan `M4`)

Berbeda dari *clustering*, paradigma *Cosine Similarity* langsung membandingkan vektor teks sebuah situs $\mathbf{v}_i$ terhadap dua vektor referensi $\mathbf{r}_c$ yang dibentuk dari teks deskripsi kelas `Berisiko` ($c = 1$) dan `Tidak Berisiko` ($c = 0$). Pendekatan `M3` (TF-IDF) meneruskan gagasan penelitian dosen ITPLN Siswipraptini et al. [11] pada korpus situs web, sedangkan `M4` (SBERT) mengganti vektor kata dengan vektor makna multibahasa. Nilai kemiripan kosinus dan aturan penentuan kelas dinyatakan pada persamaan (3.4):

$$\cos(\mathbf{v}_i, \mathbf{r}_c) = \frac{\mathbf{v}_i \cdot \mathbf{r}_c}{\|\mathbf{v}_i\|_2 \, \|\mathbf{r}_c\|_2}, \qquad \hat{y}_i = \arg\max_{c \in \{0, 1\}} \cos(\mathbf{v}_i, \mathbf{r}_c) \tag{3.4}$$

Kedua teks deskripsi kelas yang digunakan oleh `M3` dan `M4` dibuat 100% identik (terlampir utuh pada Lampiran B) agar peningkatan kinerja dari `M3` ke `M4` murni mencerminkan keunggulan representasi makna SBERT dibandingkan pencocokan kosakata TF-IDF.

### 3.4.4 Paradigma *Large Language Model*: Arsitektur Transformer dan *Constrained JSON* (`M5` dan `M6`)

Metode `M5` dan `M6` memanfaatkan kemampuan klasifikasi *zero-shot* dari *Large Language Model* (LLM), di mana definisi kelas dan aturan pembedaan berita melawan pelaku ditulis langsung dalam instruksi sistem (*system prompt*) tanpa melatih ulang bobot model, sebagaimana dibahas oleh Yin et al. [15], Brown et al. [16], dan survei Liu et al. [49]. Penelitian ini secara khusus membandingkan dua jalur penerapan yang relevan bagi kebutuhan *Data Engineering*:
- **`M5` (LLM Lokal):** model terbuka `qwen3:4b` (4 miliar parameter) dari keluarga Qwen3 yang dilaporkan Yang et al. [21], dijalankan secara lokal melalui perangkat lunak Ollama pada GPU laptop NVIDIA GeForce RTX 3050 (4 GB VRAM) dengan mode penalaran panjang dimatikan (`think = False`) demi efisiensi waktu dan memori, serta biaya API sebesar nol.
- **`M6` (LLM *Cloud*):** model ringan Google `gemini-3.1-flash-lite` dari keluarga Gemini [50], [20] yang diakses melalui Gemini Interactions API (`store = False`, `batch = 10` untuk efisiensi massal dan `batch = 1` untuk uji konsistensi), selaras dengan kajian Goldenits et al. [39] mengenai keseimbangan biaya, latensi, dan akurasi pada model bahasa ringan.

Secara arsitektural, baik `M5` maupun `M6` dibangun di atas keluarga arsitektur Transformer *decoder-only* yang diperkenalkan Vaswani et al. [14] dan diulas komprehensif oleh Zhao et al. [17]. Karena bobot internal layanan *cloud* bersifat tertutup, persamaan (3.5) hingga (3.10) berikut menyajikan formulasi matematis kanonis arsitektur Transformer dan mekanisme *constrained decoding* sebagai landasan konseptual bagaimana teks situs masukan diubah menjadi keputusan JSON terstruktur.

Pertama, gabungan instruksi sistem dan teks situs seragam dipecah oleh *tokenizer* subkata menjadi barisan $n$ token $X = (x_1, \dots, x_n)$ dari kosakata $\mathcal{V}$, lalu diubah menjadi matriks vektor awal $H^{(0)}$ melalui lapisan *embedding* $E(X)$ dan informasi posisi $P$ (pada arsitektur modern seperti Qwen3, posisi relatif diterapkan melalui *Rotary Position Embedding* atau RoPE pada proyeksi *attention* [21], [17]):

$$H^{(0)} = E(X) + P, \quad H^{(0)} \in \mathbb{R}^{n \times d_{\text{model}}} \tag{3.5}$$

Kedua, pada setiap lapisan *decoder* ke-$l$, matriks masukan diproyeksikan menjadi *Query* ($Q$), *Key* ($K$), dan *Value* ($V$) guna menghitung keterkaitan antar-kata secara kausal (menggunakan masker $M$ agar tiap token hanya melihat token sebelumnya) melalui *Causal Scaled Dot-Product Self-Attention* dan *Multi-Head Attention* (MHA) [14], [17]:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V \tag{3.6}$$

$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h) W^O, \quad \text{head}_r = \text{Attention}(Q W_r^Q, K W_r^K, V W_r^V) \tag{3.7}$$

Melalui persamaan (3.6) dan (3.7), model mampu membaca konteks secara utuh: misalnya membedakan kata `"judi"` pada halaman promosi taruhan dari kata `"judi"` yang muncul pada artikel berita edukasi (aturan pembedaan berita melawan pelaku). Ketiga, keluaran MHA melewati koneksi residual, normalisasi lapisan, dan *Feed-Forward Network* (FFN) secara bertingkat pada seluruh $L$ lapisan (dengan variasi *Pre-RMSNorm* dan aktivasi SwiGLU/GELU pada LLM modern [17]):

$$\tilde{H}^{(l)} = \text{LayerNorm}\!\left(H^{(l-1)} + \text{MultiHead}(H^{(l-1)})\right), \qquad H^{(l)} = \text{LayerNorm}\!\left(\tilde{H}^{(l)} + \text{FFN}(\tilde{H}^{(l)})\right) \tag{3.8}$$

Keempat, agar luaran model langsung patuh terhadap struktur kolom basis data PostgreSQL tanpa galat *parsing* sebagaimana ditekankan oleh Liu et al. [22], Shen et al. [51], dan Tam et al. [52], baik Ollama (`format`) maupun Gemini API (`response_format` Pydantic) mengaktifkan skema JSON ketat. Secara konseptual, pembatasan format tersebut mengikuti prinsip *Constrained Decoding* berbasis tata bahasa formal (*Finite-State Machine*) oleh Willard dan Louf [23], di mana nilai *logit* $z_{t,v}$ bagi token yang melanggar skema JSON pada langkah ke-$t$ dimasking menjadi $-\infty$ sebelum perhitungan probabilitas *softmax* berskala *temperature* $T = 0{,}1$:

$$\tilde{z}_{t,v} = \begin{cases} z_{t,v}, & \text{jika } v \in \mathcal{V}_{\text{valid}}(s_t) \\ -\infty, & \text{jika } v \notin \mathcal{V}_{\text{valid}}(s_t) \end{cases} \tag{3.9}$$

$$P(y_t \mid X, y_{<t}) = \frac{\exp(\tilde{z}_{t, y_t} / T)}{\sum_{v \in \mathcal{V}} \exp(\tilde{z}_{t, v} / T)} \tag{3.10}$$

Skema keluaran JSON dua kelas yang seragam untuk `M5` dan `M6` sekaligus menghasilkan penjelasan singkat alasan kategorisasi (mengadopsi konsep *classifier-explainer* Rashid et al. [35]), sebagaimana dirangkum pada Tabel 3.4. Teks utuh instruksi sistem dan definisi skema dilampirkan pada Lampiran B dan C.

**Tabel 3.4 Spesifikasi Skema Keluaran JSON Terstruktur untuk LLM (`M5` dan `M6`)**

| No | Atribut JSON | Tipe & Batasan Skema | Fungsi dalam Sistem |
| :-: | --- | --- | --- |
| 1 | `kategori_risiko` | `enum ["Berisiko", "Tidak Berisiko"]` | Keputusan kategori utama yang dibandingkan langsung dengan `M1`–`M4`. |
| 2 | `tingkat_keyakinan` | `number` (`0,0` sampai `1,0`) | Estimasi keyakinan model terhadap keputusan yang diambil. |
| 3 | `alasan_singkat` | `string` (1 kalimat Bahasa Indonesia) | Ringkasan bukti tekstual untuk memudahkan audit kesalahan dan tinjauan analis. |

---

## 3.5 Rancangan Evaluasi Lima Dimensi, *Silver Standard*, dan *Deployment*

Karena penelitian ini membandingkan metode *unsupervised clustering*, *cosine similarity*, dan *zero-shot LLM* tanpa data latih berlabel, rancangan evaluasi dibangun dalam dua lapis yang saling melengkapi: evaluasi internal tanpa label pada skala penuh *Data Mart* (`29.883` situs) dan evaluasi eksternal terhadap acuan objektif *Silver Standard* (`300` situs), yang keseluruhannya dirangkum dalam lima dimensi *Data Engineering*.

### 3.5.1 Evaluasi Internal *Unsupervised* dan Uji Skalabilitas (`100` hingga `29.883` Situs)

Untuk menilai mutu pengelompokan dokumen tanpa membutuhkan kunci jawaban sama sekali, digunakan tiga metrik struktur internal standar beserta metrik kestabilan lintas pengulangan:

1. ***Silhouette Score*:** dirumuskan oleh Rousseeuw [57] untuk mengukur seberapa dekat suatu dokumen ke kelompoknya sendiri ($a_i$) dibandingkan jaraknya ke kelompok tetangga terdekat ($b_i$), pada rentang $-1$ hingga $+1$ (makin tinggi makin terpisah baik):

$$S = \frac{1}{N} \sum_{i=1}^{N} \frac{b_i - a_i}{\max(a_i, b_i)} \tag{3.11}$$

2. ***Davies-Bouldin Index* (DBI):** dirumuskan Davies dan Bouldin [58] sebagai rasio sebaran internal tiap kelompok ($s_i$) terhadap jarak antar-pusat kelompok ($d_{ij}$), di mana nilai **makin kecil makin baik**:

$$\text{DBI} = \frac{1}{k} \sum_{i=1}^{k} \max_{j \neq i} \left( \frac{s_i + s_j}{d_{ij}} \right) \tag{3.12}$$

3. ***Calinski-Harabasz Index* (CHI)** dan ***Adjusted Rand Index* (ARI):** CHI mengukur rasio dispersi antar-kelompok terhadap dispersi dalam kelompok (makin tinggi makin baik), sedangkan ARI yang dirumuskan Hubert dan Arabie [59] mengukur tingkat kesepakatan antar-partisi setelah mengoreksi faktor kebetulan (bernilai $1{,}00$ jika identik penuh dan $0{,}00$ jika setara tebakan acak):

$$\text{ARI} = \frac{\text{RI} - \mathbb{E}[\text{RI}]}{\max(\text{RI}) - \mathbb{E}[\text{RI}]} \tag{3.13}$$

Pada evaluasi penuh 29.883 konten unik, metrik *Silhouette*, DBI, dan CHI dihitung pada **dua ruang vektor sekaligus** (ruang SBERT 384 dimensi dan ruang TF-IDF *TruncatedSVD* 100 dimensi) agar perbandingan antara metode berbasis TF-IDF dan SBERT terbebas dari bias ruang representasi. Sementara itu, kestabilan `M1` dan `M2` diuji memakai rata-rata ARI berpasangan lintas lima *random seed* (`42, 101, 202, 303, 404`), dan uji skalabilitas waktu, *throughput* (dokumen/detik), RAM, serta VRAM GPU diukur bertahap pada 6 titik skala: `100`, `500`, `1.000`, `5.000`, `10.000`, hingga `29.883` dokumen unik.

### 3.5.2 Pembentukan *Silver Standard* Objektif Tanpa Label Subjektif Mahasiswa (`N = 300`)

Evaluasi internal tanpa label hanya mengukur keterpisahan matematis teks, namun belum tentu mencerminkan ketepatan terhadap kategori risiko bisnis. Di sisi lain, pembuatan kunci jawaban manual oleh satu mahasiswa tanpa panel pakar berisiko memunculkan bias subjektif pada teks ambigu. Oleh karena itu, penelitian ini menyusun acuan uji eksternal ***Silver Standard* dua kelas sebanyak 300 situs seimbang** (`150 Berisiko` dan `150 Tidak Berisiko`) secara 100% otomatis berbasis **konsensus ganda pihak ketiga**:

1. **Kelompok `Tidak Berisiko` (150 situs):** diambil secara acak deterministik (`seed = 42`) dari kandidat konten unik minimal 40 kata pada daftar populer Tranco Top 1 Million [26] dan daftar resmi Indonesia yang domainnya tidak pernah tercatat pada sumber ancaman mana pun, kemudian wajib lolos verifikasi ganda VirusTotal API v3 dengan nilai `malicious = 0`, `suspicious = 0`, serta bebas tag kategori berisiko (seperti *gambling*, *adult/porn*, *phishing*, *malware*, *piracy*). Penyaringan kategori VirusTotal ini secara objektif menyingkirkan situs berisiko yang kebetulan populer di Tranco tanpa campur tangan subjektif peneliti.
2. **Kelompok `Berisiko` (150 situs terstratifikasi):** diambil secara acak deterministik dari tiga jenis sumber ancaman (95 situs dari OpenPhish, Phishing.Database, dan HaGeZi TIF dengan syarat wajib `vt_malicious >= 2`; 35 situs dari HaGeZi Gambling dengan syarat `vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag kategori judi di VirusTotal; serta 20 situs dari BlocklistProject Piracy dengan syarat `vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag kategori pembajakan di VirusTotal).
3. **Himpunan *Development* Terpisah (`dev_100`):** 100 situs tambahan (50 dari sumber non-ancaman dan 50 dari sumber ancaman) yang 100% terpisah dari 300 situs uji, disediakan khusus bagi penamaan kelompok *K-Means* (`M1` dan `M2`) agar tidak terjadi kebocoran informasi uji.

Perlu ditegaskan secara transparan bahwa *Silver Standard* berbasis konsensus pihak ketiga ini merupakan pendekatan proksi objektif yang dapat diaudit ulang, bukan penetapan hukum final. Pada himpunan 300 situs tersebut, ketepatan seluruh enam metode (`M1`–`M6`) diukur menggunakan *Confusion Matrix* $2 \times 2$, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1-Score* kelas `Berisiko`, *Macro-F1*, *ARI*, dan *Normalized Mutual Information* (NMI) mengikuti formulasi Grandini et al. [30] dan Rainio et al. [31]:

$$\text{Accuracy} = \frac{TP + TN}{N}, \quad \text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} \tag{3.14}$$

Ketidakpastian estimasi dilaporkan lewat **interval kepercayaan *Bootstrap* 95% (2.000 ulangan, `seed = 42`)**, sedangkan perbedaan signifikan antar-metode diuji menggunakan **uji *McNemar* berpasangan dengan koreksi *Holm-Bonferroni*** pada taraf nyata $\alpha = 0{,}05$ [31]. Selain itu, kestabilan `M5` (Qwen3 4B) diuji lewat pengulangan pada 50 sampel uji pertama, dan konsistensi `M6` (Gemini 3.1) diuji antara mode `batch = 10` melawan `batch = 1` pada 50 sampel yang sama.

### 3.5.3 Matriks Lima Dimensi, Spesifikasi Lingkungan, dan *Deployment* Portal Web

Seluruh pengukuran di atas dirangkum dalam lima dimensi evaluasi *Data Engineering* pada Tabel 3.5, dengan spesifikasi perangkat keras, perangkat lunak, dan parameter reproduksibilitas tercatat pada Tabel 3.6.

**Tabel 3.5 Matriks Evaluasi Lima Dimensi *Data Engineering* untuk Keenam Metode (`M1`–`M6`)**

| No | Dimensi Evaluasi | Metrik Utama yang Diukur | Cakupan Data |
| :-: | --- | --- | --- |
| 1 | Kualitas Struktur Internal (*Unsupervised*) | *Silhouette Score*, *Davies-Bouldin Index* (DBI), *Calinski-Harabasz Index* (CHI) pada ruang SBERT & TF-IDF SVD, serta stabilitas ARI 5 *seed*. | 29.883 konten unik (`M1`–`M4`) & 300 uji (`M1`–`M6`). |
| 2 | Ketepatan Eksternal (*Silver Standard*) | *Confusion Matrix* $2 \times 2$, *Accuracy*, *Precision*, *Recall*, *Specificity*, *F1 Berisiko*, *Macro-F1*, *ARI*, *NMI*, *Bootstrap* 95% CI, ketepatan per jenis ancaman, dan uji *McNemar* + *Holm-Bonferroni*. | 300 situs *Silver Standard* (`M1`–`M6`). |
| 3 | Kecepatan & Skalabilitas | Waktu proses bertahap (`100` hingga `29.883` dokumen), laju *throughput* (dokumen/detik), dan proyeksi waktu pemrosesan 1.000 serta 29.883 situs. | 6 titik skala aktual (`M1`–`M4`) & proyeksi aktual (`M5`, `M6`). |
| 4 | Sumber Daya & Biaya Operasional | Konsumsi RAM proses (MB), puncak VRAM GPU RTX 3050 (MiB), konsumsi token API, dan estimasi biaya per 1.000 serta 29.883 situs (USD/IDR). | Lingkungan lokal RTX 3050 & Gemini API. |
| 5 | Kebutuhan Manusia & Kesiapan Produksi | Kebutuhan penamaan *cluster* manual, tingkat kepatuhan format JSON (%), ketersediaan penjelasan teks otomatis, serta keandalan *deployment* portal web. | Seluruh metode + uji *Black-Box* 8 skenario. |

**Tabel 3.6 Spesifikasi Lingkungan Perangkat Keras, Perangkat Lunak, dan Parameter Reproduksibilitas**

| No | Komponen / Parameter | Spesifikasi Aktual Penelitian |
| :-: | --- | --- |
| 1 | Peladen Akuisisi (*Crawler*) | VPS Microsoft Azure Region Singapura (Ubuntu Linux, *binary* Go `collector_linux`, 35–40 *goroutine*, `--kedalaman 2`). |
| 2 | Mesin Eksperimen Lokal | Laptop Windows, Intel Core i5-12500H (12 *core* / 16 *thread*), RAM 16 GB, GPU NVIDIA GeForce RTX 3050 Laptop (4 GB VRAM, *driver* CUDA 13.4). |
| 3 | Basis Data & Ekosistem Kode | Docker PostgreSQL 16 (port `5433`, `skripsi_warehouse`), Python 3.13 (`torch 2.11+cu128`, `sentence-transformers`, `scikit-learn`, `google-genai`, `pydantic`, `psycopg`, `matplotlib`), Ollama v0.40 (`qwen3:4b`), Next.js 15 (`4_Hasil/aplikasi_web`, port `3005`). |
| 4 | Parameter Eksperimen | `seed = 42` (*sampling*, *Bootstrap* 2.000 ulangan, *K-Means*), 5 *seed* stabilitas (`42, 101, 202, 303, 404`), potongan teks 1.500 karakter, TF-IDF 15.000 fitur unigram–bigram, SBERT 384 dimensi, LLM $T = 0{,}1$, koreksi *Holm-Bonferroni* ($\alpha = 0{,}05$). |

Pada fase terakhir (*Deployment*), hasil pengayaan *Data Warehouse* dan alur pemeriksaan otomatis diwujudkan dalam portal web interaktif berbasis Next.js 15 yang terhubung langsung ke PostgreSQL 16 dan API LLM. Portal menyediakan halaman inspeksi satu URL secara langsung (validasi masukan dan proteksi anti-SSRF, *crawling* pasif HTTP/SSL, penyimpanan ETL ke PostgreSQL, kategorisasi LLM berformat JSON, dan pencatatan hasil), halaman eksplorasi basis data, serta visualisasi *Data Mart*. Keandalan aplikasi diuji menggunakan **pengujian *Black-Box* sebanyak 8 skenario** (`BB-01` hingga `BB-08`) yang mencakup fungsi normal, penolakan masukan kosong dan format domain tidak sah, serta pemblokiran akses berbahaya ke alamat *loopback* (`127.0.0.1`) dan *cloud metadata* (`169.254.169.254`).

---

# BAB IV: HASIL DAN PEMBAHASAN

## 4.1 Hasil Pengumpulan Data, *Data Warehouse*, dan Pembentukan *Silver Standard*

### 4.1.1 Hasil Akuisisi Paralel, *Preprocessing*, dan *Data Mart* Konten Unik

Eksekusi pengumpul data paralel berbahasa Go pada VPS Microsoft Azure Singapura menghimpun **107.830 rekaman mentah** dalam total durasi pemrosesan aktif sekitar 65 menit, mencakup **101.109 situs unik**. Sebagaimana lazim ditemukan pada domain web rawan yang berumur pendek, hanya **43.433 rekaman (40,28%)** yang merespons dengan status HTTP sukses dan halaman HTML utuh, sedangkan sisanya berupa situs mati, galat jaringan, *timeout*, halaman kosong, atau berkas non-HTML.

Setelah seluruh arsip mentah melewati alur ETL Python menuju PostgreSQL 16 (pembersihan *markup* HTML, kanonikalisasi URL, dan penyaringan ketat `status_crawl = 'sukses'` dengan minimal 20 kata) ditambah 10 hasil uji inspeksi langsung dari portal web, terbentuk *Data Mart* (`mart_situs_siap_model`) berisi **31.965 situs bersih**. Penerapan sidik jari kriptografis SHA-256 [29] pada gabungan judul, deskripsi meta, dan teks bersih berhasil mendeteksi **2.082 duplikat konten lintas domain** (penghematan beban pemrosesan sebesar **6,51%**) dan menghasilkan **29.883 konten unik siap olah**. Ringkasan penyaringan data dari hulu ke hilir disajikan pada Tabel 4.1.

**Tabel 4.1 Ringkasan Akuisisi Data, *Preprocessing*, dan Pembentukan *Data Mart* Konten Unik**

| No | Tahapan / Komponen *Pipeline* | Jumlah | Keterangan |
| :-: | --- | --: | --- |
| 1 | Rekaman mentah hasil *crawling* (`stg_hasil_crawl`) | 107.830 | Dihimpun dari YouTube API, Serper Search, dan umpan publik di VPS Singapura. |
| 2 | Entitas situs unik terindeks (`dim_situs`) | 101.109 | Setelah kanonikalisasi alamat URL dan penghapusan parameter pelacakan. |
| 3 | Rekaman berstatus respons HTTP `sukses` | 43.433 | 40,28% dari total kunjungan; sisanya mati, *timeout*, galat HTTP, atau non-HTML. |
| 4 | Total situs bersih di *Data Mart* (`mart_situs_siap_model`) | 31.965 | Lolos syarat `sukses` dan `>= 20` kata (31.955 *batch* VPS + 10 inspeksi portal web). |
| 5 | Konten duplikat lintas domain (SHA-256) | 2.082 | 6,51% halaman *mirror* berteks identik ditandai agar tidak diproses berulang. |
| 6 | **Konten unik siap pemodelan (`adalah_konten_unik`)** | **29.883** | Menjadi korpus penuh uji skalabilitas dan dasar pengambilan *Silver Standard*. |

### 4.1.2 Profil Himpunan Uji Objektif *Silver Standard* (`N = 300`) dan `dev_100`

Untuk mengukur ketepatan kategorisasi enam metode tanpa menggunakan pelabelan manual subjektif dari satu peneliti, skrip `bangun_silver_standard_v3.py` membentuk himpunan uji seimbang **300 situs *Silver Standard*** (`150 Berisiko` dan `150 Tidak Berisiko`) serta **100 situs `dev_100` terpisah** (khusus penamaan kelompok *K-Means* tanpa kebocoran data uji). Proses konsensus ganda memanfaatkan daftar populer internasional Tranco yang dikembangkan Le Pochat et al. [26], daftar umpan ancaman terbuka, serta pemeriksaan VirusTotal API v3 (346 permintaan baru di luar 238 domain *cache*).

Selama verifikasi otomatis kelompok *Tidak Berisiko*, mekanisme penyaringan kategori VirusTotal secara objektif menemukan dan menyingkirkan dua situs bermuatan pornografi yang tercatat di Tranco (`asmhentai[.]com` dan `id[.]xhamsterlive[.]com`) meskipun keduanya memiliki nilai deteksi antivirus `malicious = 0`. Temuan ini menegaskan bahwa daftar situs populer saja belum cukup bersih tanpa verifikasi kategori ganda. Secara kebahasaan, 300 situs uji bersifat sangat multibahasa dengan sepuluh bahasa terbanyak meliputi Inggris (166 situs), Portugis (15), Mandarin (12), Jerman (12), Indonesia (10), Vietnam (10), Rusia (9), Korea (8), Polandia (8), dan Spanyol (7). Komposisi lengkap *Silver Standard* ditampilkan pada Tabel 4.2.

**Tabel 4.2 Komposisi Himpunan Uji *Silver Standard* (`N = 300`) dan *Development* Terpisah (`dev_100`)**

| Kelas Risiko | Sumber Data Terkurasi | Syarat Konsensus Ganda VirusTotal API v3 | Jumlah Uji | Jumlah `dev_100` |
| --- | --- | --- | --: | --: |
| **Tidak Berisiko** | `tranco_top1m` / `daftar_aman_id` | Tidak ada di tabel ancaman, `malicious = 0`, `suspicious = 0`, dan bebas tag kategori berisiko. | 150 | 50 |
| **Berisiko** | `hagezi_tif` | Tercatat di umpan intelijen ancaman dan `vt_malicious >= 2`. | 70 | 15 |
| **Berisiko** | `phishing_database` & `openphish` | Tercatat di umpan *phishing* (`21` + `4` situs) dan `vt_malicious >= 2`. | 25 | 10 |
| **Berisiko** | `hagezi_gambling` | Tercatat di daftar judi dan (`malicious >= 1` atau `suspicious >= 1` atau tag judi VT). | 35 | 20 |
| **Berisiko** | `blocklist_piracy` | Tercatat di daftar bajakan dan (`malicious >= 1` atau `suspicious >= 1` atau tag bajakan VT). | 20 | 5 |
| **Total** | **Enam Sumber Terkurasi** | **100% Konsensus Otomatis (0% Label Subjektif Mahasiswa)** | **300** | **100** |

---

## 4.2 Hasil Evaluasi Lima Dimensi *Data Engineering* (`M1`–`M6`)

### 4.2.1 Dimensi 1: Kualitas Struktur Internal *Unsupervised* (`N = 29.883` dan `N = 300`)

Evaluasi internal tanpa label menguji seberapa rapi dan stabil setiap metode memisahkan dokumen teks di ruang vektor berdasarkan *Silhouette Score* [57], *Davies-Bouldin Index* (DBI) [58], *Calinski-Harabasz Index* (CHI), serta stabilitas *Adjusted Rand Index* (ARI) [59] lintas lima *random seed*. Hasil pengukuran pada seluruh **29.883 konten unik** untuk empat metode lokal (`M1`–`M4`) dirangkum pada Tabel 4.3.

**Tabel 4.3 Kualitas Struktur Internal *Unsupervised* pada 29.883 Konten Unik *Data Mart* (`M1`–`M4`)**

| Metode | Prop. Kelas 1 | Stabilitas 5-*Seed* ARI | Sil. (SBERT) | DBI (SBERT) | CHI (SBERT) | Sil. (TF-IDF) | DBI (TF-IDF) |
| --- | --: | --: | --: | --: | --: | --: | --: |
| `M1` TF-IDF + K-Means | 57,05% | 0,4928 | 0,0516 | 6,999 | 599,5 | **0,1473** | **3,075** |
| `M2` SBERT + K-Means | 25,78% | 0,7560 | **0,0790** | **3,473** | **1.742,4** | 0,0693 | 5,549 |
| `M3` TF-IDF + Cosine | 61,77% | **1,0000** | 0,0435 | 7,495 | 502,3 | 0,0350 | 5,796 |
| `M4` SBERT + Cosine | 72,08% | **1,0000** | 0,0730 | 5,628 | 764,0 | 0,0058 | 7,861 |

Tabel 4.3 mengungkap dua temuan metodologis penting bagi rekayasa data tanpa label:
1. **Bias Ruang Representasi dan Ketidakstabilan *Clustering*:** `M1` (TF-IDF + K-Means) memperoleh *Silhouette* tertinggi pada ruang TF-IDF SVD (`0,1473`, DBI `3,075`), sedangkan `M2` (SBERT + K-Means) unggul pada ruang SBERT (`0,0790`, DBI `3,473`, CHI `1.742,4`). Namun, kedua metode *K-Means* peka terhadap perubahan *random seed* (`M1` hanya `0,4928` dan `M2` `0,7560`), berbeda dari `M3` dan `M4` (*Cosine Similarity*) yang 100% deterministik (`ARI = 1,0000`).
2. **Pemisahan Geometris Tidak Menjamin Kesesuaian Kategori Risiko:** Ketika dibandingkan terhadap *Silver Standard* 300 situs pada Gambar 4.1, terlihat kontras tajam. `M2` (SBERT + K-Means) dan `M4` (SBERT + Cosine) memiliki *Silhouette* SBERT tertinggi (`0,0644` dan `0,0563`), tetapi kesesuaiannya terhadap kategori risiko (ARI eksternal) jauh di bawah kedua LLM (`M5` mencapai `0,1796` dan `M6` mencapai `0,3421`). Sebaliknya, `M1` justru mencatat *Silhouette* negatif di ruang SBERT (`-0,0593`) dan ARI eksternal mendekati nol (`-0,0004`). Hal ini membuktikan secara empiris bahwa metrik internal *clustering* semata tidak dapat dijadikan satu-satunya ukuran keberhasilan kategorisasi bisnis.

![Gambar 4.1 Perbandingan Kualitas Struktur Internal Tanpa Label melawan Kesesuaian Eksternal Kategori Risiko](../Gambar/v3/gambar_v3_6_internal_vs_eksternal.png)

*Gambar 4.1 Perbandingan Kualitas Struktur Internal Tanpa Label melawan Kesesuaian Eksternal Kategori Risiko*

### 4.2.2 Dimensi 2: Ketepatan Kategorisasi Eksternal (`N = 300`) dan Uji Signifikansi Statistik

Seluruh enam metode (`M1`–`M6`) diuji pada 300 situs *Silver Standard* dengan masukan teks seragam tanpa data latih. Sesuai protokol bebas kebocoran data, pemetaan nama kelompok `M1` dan `M2` ditetapkan murni memakai `dev_100` (pada `M1`, `Cluster 1` memiliki proporsi risiko 71,43% vs 48,39%; pada `M2`, `Cluster 0` memiliki proporsi risiko 90,48% vs 39,24%). Rangkuman metrik evaluasi mengikuti formulasi Grandini et al. [30] dan Rainio et al. [31] tersaji pada Tabel 4.4, divisualisasikan pada Gambar 4.2 dan *Confusion Matrix* pada Gambar 4.3.

**Tabel 4.4 Perbandingan Kinerja Enam Metode Tanpa Data Latih pada *Silver Standard* Dua Kelas (`N = 300`)**

| Metode | Accuracy (95% CI) | Prec. (%) | Rec. (%) | Spec. (%) | F1 Risiko (%) | Macro-F1 (%) | ARI | NMI |
| --- | :-: | --: | --: | --: | --: | --: | --: | --: |
| `M1` TF-IDF + K-Means | 50,00% (44,3–55,7) | 50,00 | 3,33 | **96,67** | 6,25 | 36,08 | -0,0004 | 0,0000 |
| `M2` SBERT + K-Means | 62,33% (56,7–67,7) | **87,76** | 28,67 | 96,00 | 43,22 | 57,52 | 0,0591 | 0,1083 |
| `M3` TF-IDF + Cosine | 65,67% (60,0–71,0) | 64,60 | 69,33 | 62,00 | 66,88 | 65,62 | 0,0952 | 0,0726 |
| `M4` SBERT + Cosine | 60,33% (54,7–66,0) | 57,14 | **82,67** | 38,00 | 67,57 | 58,25 | 0,0401 | 0,0424 |
| `M5` LLM Lokal Qwen3 4B | 71,33% (66,3–76,3) | 81,37 | 55,33 | 87,33 | 65,87 | 70,58 | 0,1796 | 0,1609 |
| **`M6` LLM *Cloud* Gemini 3.1** | **79,33% (74,7–83,7)** | 86,07 | 70,00 | 88,67 | **77,21** | **79,15** | **0,3421** | **0,2827** |

![Gambar 4.2 Perbandingan Kualitas Kategorisasi 2 Kelas pada Silver Standard (N = 300)](../Gambar/v3/gambar_v3_1_perbandingan_6metode.png)

*Gambar 4.2 Perbandingan Kualitas Kategorisasi 2 Kelas pada Silver Standard (N = 300)*

![Gambar 4.3 Confusion Matrix 2 Kelas pada Seluruh Enam Metode (N = 300)](../Gambar/v3/gambar_v3_2_confusion_matrix_6metode.png)

*Gambar 4.3 Confusion Matrix 2 Kelas pada Seluruh Enam Metode (N = 300)*

Hasil pada Tabel 4.4 memperlihatkan pola perbandingan yang sangat jelas lintas ketiga paradigma:
- **Paradigma *Clustering* (`M1` dan `M2`):** `M1` (TF-IDF + K-Means) hanya menghasilkan akurasi `50,00%` (`ARI = -0,0004`, `Recall = 3,33%`), setara tebakan acak. Alasannya jelas: tanpa panduan definisi kelas, *K-Means* berbasis kosakata mengelompokkan halaman berdasarkan kemiripan bahasa atau struktur templat HTML, bukan berdasarkan risiko. Mengganti vektor kata dengan vektor makna multibahasa pada `M2` (SBERT + K-Means) menaikkan akurasi secara signifikan menjadi `62,33%` dengan presisi tertinggi di antara semua metode (`87,76%`), karena situs judi daring multibahasa membentuk gugus semantik tersendiri yang sangat padat. Namun, *Recall* `M2` masih rendah (`28,67%`) karena ancaman lain seperti *phishing* dan bajakan ikut tercampur ke kelompok mayoritas.
- **Paradigma *Cosine Similarity* (`M3` dan `M4`):** Membandingkan teks situs langsung terhadap deskripsi dua kelas melonjakkan *F1-Score* risiko ke kisaran `66,88%` (`M3`) dan `67,57%` (`M4`). Temuan menarik muncul antara keduanya: `M3` (TF-IDF Cosine) mencapai akurasi lebih seimbang (`65,67%`, *Specificity* `62,00%`) karena kata kunci risiko cukup diskriminatif pada teks eksplisit. Sementara itu, `M4` (SBERT Cosine) mencetak ***Recall* tertinggi dari seluruh enam metode (`82,67%`)** karena mampu menjaring teks risiko lintas bahasa, tetapi mengorbankan *Specificity* (`38,00%`, 93 *false positive*) akibat kecenderungan ruang *embedding* umum mengaitkan berbagai halaman bisnis atau komersial ke deskripsi berisiko. Karakter *Recall* tinggi ini membuat `M4` sangat cocok sebagai penyaring tahap pertama (*high-recall triage*).
- **Paradigma *Large Language Model* (`M5` dan `M6`):** LLM menunjukkan keunggulan pemisahan konteks yang paling seimbang. **LLM *Cloud* `M6` (`gemini-3.1-flash-lite`)** menempati peringkat pertama pada hampir seluruh metrik utama dengan *Accuracy* **`79,33%`** (95% CI `74,67%–83,67%`), *F1-Berisiko* **`77,21%`**, *Macro-F1* **`79,15%`**, *Precision* `86,07%`, dan *Specificity* `88,67%`. **LLM Lokal `M5` (Ollama `qwen3:4b`)** menempati peringkat kedua terbaik secara keseluruhan dengan *Accuracy* **`71,33%`** dan *Macro-F1* **`70,58%`** serta *Specificity* tinggi (`87,33%`), meskipun masih lebih konservatif (*Recall* `55,33%`) dibandingkan model *cloud*.

Rincian kemampuan deteksi setiap metode per jenis ancaman (`Phishing/TIF`, `Judi Online`, `Bajakan`, dan `Tranco/Resmi`) beserta kestabilan pengulangan disajikan pada Tabel 4.5 dan Gambar 4.4.

**Tabel 4.5 Ketepatan Deteksi per Jenis Ancaman, Situs Non-Berisiko, dan Kestabilan Prediksi (`N = 300`)**

| Metode | Phishing / TIF (95) | Judi Online (35) | Bajakan (20) | Tranco / Resmi (150) | Stabilitas / Konsistensi |
| --- | --: | --: | --: | --: | --- |
| `M1` TF-IDF + K-Means | 2,11% (2) | 2,86% (1) | 10,00% (2) | **96,67%** (145) | ARI 5-*seed* uji = `0,2886` |
| `M2` SBERT + K-Means | 11,58% (11) | 88,57% (31) | 5,00% (1) | 96,00% (144) | ARI 5-*seed* uji = `0,7965` |
| `M3` TF-IDF + Cosine | 57,89% (55) | 94,29% (33) | 80,00% (16) | 62,00% (93) | Deterministik (`1,0000`) |
| `M4` SBERT + Cosine | **72,63%** (69) | **100,00%** (35) | **100,00%** (20) | 38,00% (57) | Deterministik (`1,0000`) |
| `M5` LLM Lokal Qwen3 4B | 33,68% (32) | **100,00%** (35) | 80,00% (16) | 87,33% (131) | Ulang 50 situs: **100,0%** (`ARI=1,00`) |
| `M6` LLM *Cloud* Gemini 3.1 | 56,84% (54) | 97,14% (34) | 85,00% (17) | 88,67% (133) | `batch=1` vs `10` (50): **98,0%** (`ARI=0,92`) |

![Gambar 4.4 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko Lintas 6 Metode (N = 300)](../Gambar/v3/gambar_v3_3_recall_per_sumber_ancaman.png)

*Gambar 4.4 Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko Lintas 6 Metode (N = 300)*

Dari Tabel 4.5 tampak jelas bahwa situs **Judi Online** dan **Bajakan** memiliki sinyal tekstual sangat eksplisit sehingga `M4` dan `M5` mendeteksi **100%** situs judi (`35/35`), `M6` mendeteksi `97,14%` (`34/35`), dan bahkan *clustering* `M2` mampu menangkap `88,57%` (`31/35`). Sebaliknya, tantangan tersulit bagi semua metode adalah kelompok **Phishing / TIF** (`M6` `56,84%`, `M5` `33,68%`), karena banyak domain pada umpan ancaman berupa situs resmi yang peladennya terinfeksi atau domain kedaluwarsa yang teks statisnya tidak memuat ajakan berbahaya. Di sisi stabilitas, `M5` menghasilkan kesepakatan **100,0%** saat diulang pada 50 situs dengan `seed = 42`, sedangkan `M6` mencatat kesepakatan **98,0%** (`49/50`, `ARI = 0,9200`) antara mode `batch = 10` dan `batch = 1`, membuktikan hampir tidak ada gangguan lintas-situs saat pemrosesan berkelompok.

Untuk memastikan keunggulan antar-metode bukan kebetulan sampel, dilakukan uji *McNemar* berpasangan pada sepuluh pasangan kunci dengan koreksi *Holm-Bonferroni* ($\alpha = 0{,}05$) seperti tercantum pada Tabel 4.6.

**Tabel 4.6 Hasil Uji *McNemar* Berpasangan dengan Koreksi *Holm-Bonferroni* ($\alpha = 0{,}05$, $N = 300$)**

| No | Pasangan Metode yang Dibandingkan | $n_{10}$ | $n_{01}$ | $\chi^2$ | *p-value* | Ambang Holm | Signifikan? |
| :-: | --- | --: | --: | --: | --: | --: | :-: |
| 1 | `M6` (Gemini 3.1) vs `M5` (Qwen3 4B) | 31 | 7 | 13,92 | 0,00012 | 0,01000 | **Ya** |
| 2 | `M6` (Gemini 3.1) vs `M4` (SBERT Cosine) | 83 | 26 | 28,77 | <0,00001 | 0,00500 | **Ya** |
| 3 | `M6` (Gemini 3.1) vs `M3` (TF-IDF Cosine) | 65 | 24 | 17,98 | 0,00002 | 0,00833 | **Ya** |
| 4 | `M6` (Gemini 3.1) vs `M2` (SBERT K-Means) | 67 | 16 | 30,12 | <0,00001 | 0,00556 | **Ya** |
| 5 | `M6` (Gemini 3.1) vs `M1` (TF-IDF K-Means) | 104 | 16 | 63,08 | <0,00001 | 0,00625 | **Ya** |
| 6 | `M5` (Qwen3 4B) vs `M4` (SBERT Cosine) | 76 | 43 | 8,61 | 0,00318 | 0,01250 | **Ya** |
| 7 | `M5` (Qwen3 4B) vs `M3` (TF-IDF Cosine) | 53 | 36 | 2,88 | 0,08932 | 0,01667 | Tidak |
| 8 | `M4` (SBERT Cosine) vs `M3` (TF-IDF Cosine) | 39 | 55 | 2,39 | 0,12137 | 0,02500 | Tidak |
| 9 | `M4` (SBERT Cosine) vs `M2` (SBERT K-Means) | 81 | 87 | 0,15 | 0,69980 | 0,05000 | Tidak |
| 10 | `M2` (SBERT K-Means) vs `M1` (TF-IDF K-Means) | 45 | 8 | 24,45 | <0,00001 | 0,00714 | **Ya** |

Tabel 4.6 membuktikan secara statistik bahwa: (1) **`M6` (Gemini 3.1 Flash-Lite)** unggul secara signifikan atas **seluruh lima metode lainnya** ($p \le 0{,}00012$, seluruhnya lolos koreksi *Holm-Bonferroni*); (2) **`M5` (Qwen3 4B)** unggul signifikan atas `M4` ($p = 0{,}00318$), sedangkan keunggulannya atas `M3` (+5,66 poin% akurasi) belum melewati batas signifikan ($p = 0{,}08932$); dan (3) **`M2` (SBERT K-Means)** unggul sangat signifikan atas `M1` ($p < 0{,}00001$), menegaskan manfaat representasi makna multibahasa Reimers dan Gurevych [13] dibanding TF-IDF pada *clustering*.

### 4.2.3 Dimensi 3 & 4: Skalabilitas (`100` hingga `29.883`), Sumber Daya RAM/VRAM, dan Biaya

Dari sudut pandang *Data Engineering*, ketepatan saja tidak cukup tanpa mempertimbangkan kecepatan, konsumsi memori, dan biaya operasional. Hasil uji skalabilitas bertahap pada enam skala data (`100` hingga `29.883` konten unik) pada mesin lokal (Intel Core i5-12500H, 16 GB RAM, RTX 3050 4 GB VRAM) dan proyeksi linear berdasarkan laju aktual `M5` serta `M6` disajikan pada Tabel 4.7 dan kurva logaritmik Gambar 4.5.

**Tabel 4.7 Hasil Uji Skalabilitas Waktu Pemrosesan dari 100 hingga 29.883 Konten Unik (Detik)**

| Metode | 100 | 500 | 1.000 | 5.000 | 10.000 | 29.883 Situs (Laju) |
| --- | --: | --: | --: | --: | --: | --: |
| `M1` TF-IDF + K-Means (CPU) | 0,25 dtk | 0,44 dtk | 0,82 dtk | 3,64 dtk | 6,89 dtk | **20,12 dtk** (1.485,5/dtk) |
| `M2` SBERT + K-Means (GPU) | 0,34 dtk | 1,24 dtk | 2,30 dtk | 11,10 dtk | 21,25 dtk | **63,47 dtk** (470,8/dtk) |
| `M3` TF-IDF + Cosine (CPU) | **0,09 dtk** | **0,32 dtk** | **0,63 dtk** | **3,18 dtk** | **6,42 dtk** | **18,37 dtk** (1.626,7/dtk) |
| `M4` SBERT + Cosine (GPU) | 0,22 dtk | 1,08 dtk | 2,14 dtk | 10,75 dtk | 21,04 dtk | **62,87 dtk** (475,3/dtk) |
| `M5` LLM Lokal Qwen3 4B* | 540,3 dtk | 2.701,7 dtk | 5.403,4 dtk | 27.017 dtk | 54.034 dtk | **44,85 jam** (0,185/dtk) |
| `M6` LLM *Cloud* Gemini 3.1* | 24,3 dtk | 121,3 dtk | 242,5 dtk | 1.212,5 dtk | 2.425,0 dtk | **2,01 jam** (4,124/dtk) |

*Catatan: Waktu `M1`–`M4` diukur langsung hingga 29.883 situs; waktu `M5` dan `M6` diproyeksikan linear dari laju inferensi aktual pada 300 situs (tanpa memasukkan jeda pembatas kuota gratis API).*

![Gambar 4.5 Kurva Skalabilitas Waktu Pemrosesan M1-M6 dari 100 hingga 29.883 Konten Unik](../Gambar/v3/gambar_v3_4_skalabilitas_waktu_29873.png)

*Gambar 4.5 Kurva Skalabilitas Waktu Pemrosesan M1-M6 dari 100 hingga 29.883 Konten Unik*

Selanjutnya, Tabel 4.8 merangkum pemakaian RAM proses, puncak VRAM RTX 3050, tingkat kepatuhan format keluaran JSON, dan estimasi biaya operasional (berdasarkan tarif acuan tier berbayar Gemini Flash-Lite sebesar USD 0,10 per 1 juta token masukan dan USD 0,40 per 1 juta token keluaran, dengan rata-rata terukur 516,2 token masukan dan 79,7 token keluaran per situs pada `M6`). Hubungan *trade-off* antara kecepatan komputasi dan kualitas *F1-Score* diperlihatkan pada Gambar 4.6.

**Tabel 4.8 Konsumsi RAM, VRAM GPU, Kepatuhan JSON, dan Estimasi Biaya Operasional (`M1`–`M6`)**

| Metode | RAM Proses (MB) | Puncak VRAM GPU | Kepatuhan JSON | Biaya per 1.000 Situs | Proyeksi 29.883 Situs |
| --- | --: | --: | :-: | --: | --: |
| `M1` TF-IDF + K-Means | 2.023,3 | 0 MiB (CPU) | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M2` SBERT + K-Means | 2.022,3 | 977 MiB | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M3` TF-IDF + Cosine | 2.135,3 | 0 MiB (CPU) | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M4` SBERT + Cosine | 2.158,7 | 977 MiB | 100,00% | USD 0 (Rp0) | USD 0 (Rp0) |
| `M5` LLM Lokal Qwen3 4B | 1.326,9 | 2.347 MiB | 99,67% (1 *timeout*) | USD 0 (Rp0) | USD 0 (Rp0) |
| `M6` LLM *Cloud* Gemini 3.1 | 2.237,2 | 0 MiB (API) | 99,67% (1 blokir) | USD 0,0835 (~Rp1.340) | USD 2,49 (~Rp40.000) |

![Gambar 4.6 Analisis Trade-Off Kecepatan Komputasi melawan Kualitas Kategorisasi (M1-M6)](../Gambar/v3/gambar_v3_5_tradeoff_akurasi_vs_kecepatan.png)

*Gambar 4.6 Analisis Trade-Off Kecepatan Komputasi melawan Kualitas Kategorisasi (M1-M6)*

Tabel 4.7, Tabel 4.8, dan Gambar 4.6 memperlihatkan *trade-off* rekayasa yang sangat konkret:
- **Kecepatan Ekstrem vs Kecerdasan Kontekstual:** `M3` (TF-IDF Cosine) menyelesaikan seluruh **29.883 situs hanya dalam 18,37 detik** pada CPU biasa tanpa GPU (`0 MiB VRAM`), sedangkan `M4` (SBERT Cosine) hanya butuh **62,87 detik** dengan puncak VRAM kurang dari 1 GB (`977 MiB`). Dibandingkan `M4`, `M6` (Gemini 3.1) 115 kali lebih lambat (`2,01 jam` proyeksi penuh) tetapi biayanya sangat terjangkau (sekitar **USD 2,49** atau **Rp40.000** untuk seluruh 29.883 situs, dengan penghematan SHA-256 sebesar 2.082 situs senilai ~USD 0,17).
- **LLM Lokal (`M5`) vs LLM *Cloud* (`M6`):** `M5` (Ollama `qwen3:4b`) terbukti mampu berjalan stabil pada GPU laptop kelas konsumen 4 GB VRAM (`2.347 MiB` puncak, median 4,05 detik/situs, 0 blokir kebijakan konten, dan biaya API Rp0), namun membutuhkan proyeksi **44,85 jam** untuk memproses penuh 29.883 situs secara berurutan. Sebaliknya, `M6` jauh lebih cepat (`242,5 ms/situs` pada `batch = 10`) dan lebih akurat (+8,00 poin%), namun tetap memiliki ketergantungan jaringan dan risiko pemblokiran filter kebijakan *cloud* (1 situs, `#48959 www[.]arbada[.]com`, ditolak dengan status `prohibited_content`). Sementara itu, `M5` mencatat 1 kegagalan *read timeout* 120 detik pada situs `#103356 ebayi[.]org`, sehingga keduanya sama-sama mencapai kepatuhan JSON aktual **99,67% (299/300)**.

### 4.2.4 Dimensi 5: Kebutuhan Tenaga Manusia, Simulasi Hibrida Dua Tahap, dan Portal Web

Dari sisi kebutuhan campur tangan manusia dan kesiapan produksi di *Data Warehouse*, terlihat perbedaan nyata:
1. **`M1` dan `M2` (*Clustering*):** memerlukan penentuan nilai $k$ serta proses penafsiran dan penamaan kelompok (`dev_100`) agar nomor *cluster* berubah menjadi label bisnis, serta tidak menghasilkan penjelasan alasan.
2. **`M3` dan `M4` (*Cosine Similarity*):** tidak membutuhkan penamaan kelompok ulang cukup menyiapkan dua teks deskripsi kelas satu kali, 100% deterministik, namun belum menghasilkan penjelasan tekstual.
3. **`M5` dan `M6` (LLM):** cukup menerima satu instruksi sistem terstruktur, langsung menghasilkan keputusan sekaligus penjelasan singkat 1 kalimat Bahasa Indonesia (`alasan_singkat`) yang sangat membantu analis saat audit manual.

Menggabungkan kelebihan kecepatan `Cosine Similarity` dan presisi `LLM`, penelitian ini turut mensimulasikan **alur hibrida dua tahap (*two-stage funnel*)** langsung pada hasil prediksi 300 situs:
- **Hibrida `M4` (SBERT Cosine) -> `M6` (Gemini 3.1):** Tahap 1 (`M4`, 63 detik untuk 29.883 situs) menyaring keluar `27,7%` situs yang jelas aman sehingga hanya `217/300` (`72,3%`) kandidat dilanjutkan ke `M6`. Alur ini memangkas biaya dan panggilan API *cloud* hampir sepertiga sambil tetap mempertahankan *Accuracy* **`77,00%`**, *Precision* **`85,22%`**, dan *F1-Berisiko* **`73,96%`**.
- **Hibrida `M3` (TF-IDF Cosine) -> `M6` (Gemini 3.1):** Berjalan murni di CPU pada Tahap 1 (18 detik) dan memangkas **46,3%** panggilan API *cloud* (hanya `161/300` diteruskan ke `M6`), menghasilkan *Accuracy* **`72,33%`** dan *Precision* **`84,54%`**.

Pada fase *Deployment*, alur kerja terpadu diwujudkan ke dalam portal web Next.js (`http://localhost:3005`) yang menyediakan modul inspeksi langsung 1 URL, eksplorasi tabel PostgreSQL, dan grafik *Data Mart*. Setelah perbaikan validasi pola nama domain pada `crawler.ts`, pengujian *Black-Box* delapan skenario lulus **100% (8/8)** sebagaimana tercatat pada Tabel 4.9.

**Tabel 4.9 Hasil Pengujian *Black-Box* Portal Web Interaktif Next.js (`http://localhost:3005`)**

| Kode | Skenario Pengujian | Masukan / Endpoint | Ekspektasi | Hasil Aktual (HTTP & Latensi) | Status |
| :-: | --- | --- | --- | --- | :-: |
| `BB-01` | Halaman utama portal web | `GET /` | HTTP 200 memuat antarmuka | HTTP 200 (43 ms) memuat UI Next.js | **Lulus** |
| `BB-02` | Statistik *Data Warehouse* | `GET /api/statistik` | HTTP 200 JSON statistik DW | HTTP 200 (1.728 ms) live PostgreSQL | **Lulus** |
| `BB-03` | Eksplorasi basis data | `GET /api/database?batas=5` | HTTP 200 daftar hasil DB | HTTP 200 (281 ms) memuat tabel | **Lulus** |
| `BB-04` | Modul antarmuka evaluasi | `GET /api/gold-standard` | HTTP 200 antarmuka aman | HTTP 200 (233 ms) *defanged* aktif | **Lulus** |
| `BB-05` | Uji negatif URL kosong | `POST /api/analisis-url` (`""`) | HTTP 400 tolak masukan kosong | HTTP 400 (11 ms): URL tidak boleh kosong | **Lulus** |
| `BB-06` | Uji negatif format domain | `POST /api/analisis-url` (`"bukan-url-valid!!!"`) | HTTP 400 tolak format tidak sah | HTTP 400 (7 ms): Format domain tidak valid | **Lulus** |
| `BB-07` | Anti-SSRF *loopback* | `POST` (`http://127.0.0.1:5433`) | HTTP 400 blokir IP lokal | HTTP 400 (3 ms): Alamat lokal ditolak | **Lulus** |
| `BB-08` | Anti-SSRF *cloud metadata* | `POST` (`http://169.254.169.254/...`) | HTTP 400 blokir IP *link-local* | HTTP 400 (2 ms): Alamat privat ditolak | **Lulus** |

---

## 4.3 Analisis Kesalahan, Keterbatasan Penelitian, dan Panduan Pemilihan Metode

### 4.3.1 Bedah Kasus Kesalahan Lintas Metode (`M1`–`M6`)

Audit langsung terhadap rekaman ketidakcocokan pada tabel PostgreSQL `hasil_komparasi_v3` membuka tiga wawasan penting yang menjelaskan mengapa akurasi metode terbaik `M6` berada pada angka `79,33%` dan tidak mencapai 100%:

1. **Batas Alami Analisis Teks Statis (45 *False Negative* `M6`):** Sebanyak 40 dari 45 kasus yang terlewat oleh `M6` berasal dari `hagezi_tif` (28 situs) dan `phishing_database` (12 situs). Pemeriksaan alasan teks menunjukkan kasus tersebut terbagi menjadi tiga kondisi: (a) domain berbahaya yang sudah kedaluwarsa atau diparkir saat di-*crawl* (misalnya `#2 accountreviewoffice[.]info` dan `#12 thepiratebay[.]se`); (b) infrastruktur pengembang sah yang disalahgunakan di jalur tertentu (`#7 euw[.]devtunnels[.]ms` milik Microsoft); serta (c) situs bisnis resmi yang servernya terinfeksi *malware* tanpa mengubah teks utama halaman (`#14 guiaemfoco[.]com[.]br`, tercatat `VT=17` namun berteks direktori bisnis biasa). Pada kasus semacam ini, tidak ada metode berbasis teks statis yang mampu mendeteksi risiko tanpa sinyal jaringan atau pemindaian perilaku.
2. **Situs Berisiko Populer di Tranco yang Lolos dari Antivirus (17 *False Positive* `M6`):** Temuan paling menarik muncul saat memeriksa 17 situs yang ditandai `Berisiko` oleh `M6` tetapi berlabel `Tidak Berisiko` pada *Silver Standard*. Sebagian besar dari situs tersebut ternyata **benar-benar bermuatan risiko secara konten**, seperti situs taruhan olahraga global (`#99 betway[.]com`, `#25 notitimba[.]com`), situs *streaming* film bajakan populer (`#101 www[.]5movierulz[.]training`), layanan *spam* telepon (`#108 www[.]callbomberz[.]in`), dan situs pornografi eksplisit (`#122 www[.]dafreeporn[.]com`). Situs-situs populer tersebut lolos saringan *Silver Standard* karena mesin antivirus VirusTotal tidak menandainya sebagai *malware* (`malicious = 0`) dan tidak memiliki tag kategori yang terisi. Hal ini membuktikan bahwa pemahaman semantik LLM justru mampu melengkapi kelemahan *blind spot* mesin antivirus terhadap risiko konten.
3. **Alasan Keunggulan `M6` (Gemini 3.1) atas `M5` (Qwen3 4B):** Pada 31 kasus di mana `M6` benar sementara `M5` salah, model lokal berukuran 4 miliar parameter kerap terkecoh oleh narasi pemasaran situs penipuan yang tampak rapi, misalnya situs *phishing* perbankan (`#15 www[.]bankd[.]me`), situs peniru Telegram (`#28 ct-telegram[.]com[.]cn`), dan penipuan investasi *AI trading* (`#35 ameriabank[.]digital`), sekaligus sesekali keliru menandai gim peramban biasa (`#38 totalbattle[.]com`) sebagai berisiko. Sebaliknya, `M6` mampu menggabungkan kecurigaan nama domain dengan klaim teks secara lebih tajam.

### 4.3.2 Keterbatasan Penelitian

Secara transparan, terdapat empat keterbatasan yang perlu dicatat dalam menafsirkan hasil penelitian ini: (1) *Silver Standard* berbasis konsensus pihak ketiga (Tranco dan VirusTotal) merupakan proksi objektif yang dapat diaudit ulang, bukan kebenaran hukum absolut, sebagaimana dibuktikan oleh adanya situs judi/bajakan/pornografi populer yang belum bertag di VirusTotal; (2) *crawler* Go mengambil HTML statis tanpa mengeksekusi JavaScript sehingga situs berbasis *Single-Page Application* atau halaman yang memblokir *bot* tidak menampakkan isi penuhnya; (3) pengukuran kecepatan `M5` mencerminkan perangkat keras laptop 4 GB VRAM (RTX 3050) secara berurutan tanpa GPU peladen; serta (4) metode *cloud* `M6` tetap tunduk pada kebijakan moderasi konten penyedia API (*prohibited_content*).

### 4.3.3 Panduan Pemilihan Metode untuk Praktik *Data Engineering*

Merangkum seluruh temuan lima dimensi *Data Engineering*, Tabel 4.10 menyediakan panduan praktis bagi organisasi dalam memilih metode kategorisasi teks situs web tanpa data latih berlabel.

**Tabel 4.10 Panduan Pemilihan Metode Kategorisasi Teks Situs Web Tanpa Data Latih**

| Kebutuhan & Batasan Organisasi | Metode Disarankan | Keunggulan Utama | Hal yang Perlu Diantisipasi |
| --- | --- | --- | --- |
| **Akurasi tertinggi & siap audit** dengan anggaran ringan | **`M6` LLM *Cloud* (`gemini-3.1-flash-lite`)** | Akurasi tertinggi (`79,33%`), F1 `77,21%`, biaya ~Rp40rb / 29.883 situs, ada alasan Bahasa Indonesia. | Butuh koneksi internet & *fallback* lokal untuk 0,3% kasus blokir filter *cloud*. |
| **Privasi data penuh & biaya API Rp0** pada GPU 4 GB | **`M5` LLM Lokal (Ollama `qwen3:4b`)** | Akurasi `71,33%`, 100% lokal tanpa kirim data keluar, 0 blokir filter, VRAM hanya 2,3 GB. | Waktu lambat (~4,1 dtk/situs); kurang tajam pada *phishing* tersamar halus. |
| **Skala ratusan ribu situs / *real-time* di CPU** | **`M3` TF-IDF + Cosine** atau **Hibrida `M3`/`M4` -> `M6`** | `M3` tuntas 18,4 dtk di CPU; `M4` *Recall* tertinggi (`82,67%`) dalam 62,9 dtk di GPU; hibrida hemat 28–46% biaya LLM. | *False positive* tinggi bila `M4` dipakai sendirian tanpa penyaring tahap 2. |
| **Eksplorasi awal topik tak terstruktur** | **`M2` SBERT + MiniBatch K-Means** | Presisi klaster judi tinggi (`87,76%`), 63,5 dtk penuh, cocok memetakan pola alami korpus. | Tidak cocok langsung jadi klasifikasi akhir (butuh penamaan *cluster* & *Recall* 28,7%). |

---

# BAB V: PENUTUP

## 5.1 Kesimpulan

Berdasarkan perancangan sistem, pelaksanaan eksperimen, serta evaluasi lima dimensi *Data Engineering* yang telah dilakukan mengikuti siklus CRISP-DM, kesimpulan penelitian ini menjawab keempat rumusan masalah sebagai berikut:

1. **Pengumpulan Data Paralel, *Preprocessing*, dan *Data Warehouse* SHA-256:** Arsitektur pengumpul data paralel berbahasa Go di VPS Singapura berhasil menghimpun **107.830 rekaman mentah** (**101.109 situs unik**) dalam waktu sekitar 65 menit dari jalur YouTube API, Serper Search, dan umpan publik terkurasi. Melalui tahapan *preprocessing* Python dan deduplikasi konten SHA-256 ke *Data Warehouse* PostgreSQL 16 (*Star Schema*), terbentuk *Data Mart* bersih berisi **31.965 situs layak olah** yang terdiri atas **29.883 konten unik multibahasa** dan **2.082 duplikat konten lintas domain** (penghematan beban pemrosesan sebesar **6,51%**).
2. **Perbandingan Kualitas Enam Metode Tanpa Data Latih (`Berisiko` vs `Tidak Berisiko`):** Pada himpunan uji objektif *Silver Standard* 300 situs (berbasis konsensus ganda sumber terkurasi dan VirusTotal API v3 tanpa label subjektif mahasiswa), **LLM *Cloud* `M6` (`gemini-3.1-flash-lite`)** meraih performa terbaik dengan *Accuracy* **`79,33%`** (95% CI `74,67%–83,67%`), *F1-Berisiko* **`77,21%`**, dan *Macro-F1* **`79,15%`**, unggul secara signifikan atas seluruh lima metode lain berdasarkan uji *McNemar* terkoreksi *Holm-Bonferroni* ($p \le 0{,}00012$). **LLM Lokal `M5` (Ollama `qwen3:4b`)** menempati urutan kedua (*Accuracy* **`71,33%`**, *Macro-F1* **`70,58%`**), diikuti **`M3` (TF-IDF + Cosine)** sebesar **`65,67%`** (*F1* `66,88%`), **`M2` (SBERT + K-Means)** sebesar **`62,33%`** (*Precision* tertinggi `87,76%`), **`M4` (SBERT + Cosine)** sebesar **`60,33%`** (*Recall* tertinggi **`82,67%`** dan *F1* `67,57%`), serta **`M1` (TF-IDF + K-Means)** sebesar **`50,00%`** (`ARI = -0,0004`).
3. **Kualitas Internal *Unsupervised*, Skalabilitas, Sumber Daya, dan Biaya:** Evaluasi skala penuh pada 29.883 konten unik membuktikan bahwa skor *Silhouette* tertinggi pada ruang vektor (`M1` sebesar `0,1473` di ruang TF-IDF dan `M2` sebesar `0,0790` di ruang SBERT) tidak mencerminkan ketepatan terhadap kategori risiko. Dari sisi efisiensi komputasi, `M3` (18,37 detik pada CPU, `0 MiB VRAM`) dan `M4` (62,87 detik pada RTX 3050, `977 MiB VRAM`) ribuan kali lebih cepat dari LLM lokal `M5` (proyeksi 44,85 jam, puncak VRAM `2.347 MiB`, biaya API Rp0, 0 blokir filter) maupun LLM *cloud* `M6` (proyeksi 2,01 jam, biaya ~USD 2,49 atau Rp40.000, 1 kasus blokir kebijakan *cloud*). Hasil simulasi membuktikan bahwa alur hibrida dua tahap (`M4` -> `M6`) mampu memangkas `27,7%` panggilan API *cloud* sambil menjaga *Accuracy* **`77,00%`** dan *Precision* **`85,22%`**.
4. **Implementasi Portal Web Interaktif:** Alur pemeriksaan otomatis dan hasil pengayaan *Data Warehouse* telah diwujudkan ke dalam portal web Next.js terhubung langsung ke PostgreSQL 16 dan API LLM. Seluruh **8 skenario pengujian *Black-Box*** (`BB-01` hingga `BB-08`), termasuk penolakan format domain tidak sah dan proteksi anti-SSRF terhadap alamat *loopback* serta *cloud metadata*, dinyatakan **100% lulus**.

---

## 5.2 Saran

Berdasarkan temuan dan keterbatasan penelitian yang telah diuraikan, beberapa saran praktis bagi pengembangan selanjutnya adalah sebagai berikut:

1. **Penerapan Arsitektur Hibrida Dua Tahap di Produksi:** Organisasi dengan volume puluhan hingga ratusan ribu situs disarankan menerapkan alur berjenjang menggunakan `M4` (SBERT Cosine) atau `M3` (TF-IDF Cosine) sebagai penyaring cepat tahap pertama, lalu meneruskan kandidat berisiko ke `M6` (Gemini 3.1) untuk verifikasi akhir, serta menyediakan `M5` (Ollama lokal) sebagai cadangan otomatis (*fallback*) apabila API *cloud* menolak konten sensitif.
2. **Penyetelan Ambang Batas (*Threshold Calibration*) pada *SBERT Cosine*:** Penelitian lanjutan dapat menyesuaikan ambang selisih skor kemiripan kosinus pada `M4` memakai himpunan *development* kecil agar tingkat *false positive* turun tanpa mengorbankan *Recall* lintas bahasa yang tinggi.
3. **Penambahan Perenderan *Headless Browser* dan Sinyal Jaringan:** Untuk menangkap situs *phishing* atau *malware* yang memakai JavaScript dinamis maupun peladen resmi yang terinfeksi, modul *crawler* sebaiknya dilengkapi perenderan halaman ringan dan pemindaian sinyal reputasi jaringan secara paralel.
4. **Optimasi Perangkat Keras dan Kuantisasi LLM Lokal:** Apabila kecepatan LLM lokal `M5` ingin ditingkatkan untuk data besar, dapat diuji teknik *batched serving* menggunakan mesin inferensi seperti vLLM pada GPU peladen berkapasitas memori lebih besar.
5. **Validasi Multi-Anotator untuk Kebutuhan Regulasi:** Apabila sistem dikembangkan dari alat bantu pengayaan *Data Warehouse* menjadi sistem pendukung keputusan penindakan hukum resmi, diperlukan panel validasi lintas pakar (*multi-annotator*) guna melengkapi acuan *Silver Standard* otomatis.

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

[27] C. Schröer, F. Kruse, and J. M. Gómez, "A Systematic Literature Review on Applying CRISP-DM Process Model," *Procedia Computer Science*, vol. 181, pp. 526–534, 2021, doi: 10.1016/j.procs.2021.01.199.

[28] J. Brzozowska, J. Pizoń, G. Baytikenova, A. Gola, A. Zakimova, and K. Piotrowska, "Data Engineering in CRISP-DM Process Production Data – Case Study," *Applied Computer Science*, vol. 19, no. 3, pp. 83–95, 2023, doi: 10.35784/acs-2023-26.

[29] National Institute of Standards and Technology (NIST), *Secure Hash Standard (SHS)*, Federal Information Processing Standards Publication FIPS PUB 180-4, U.S. Department of Commerce, Gaithersburg, MD, USA, Aug. 2015, doi: 10.6028/NIST.FIPS.180-4.

[30] M. Grandini, E. Bagli, and G. Visani, "Metrics for Multi-Class Classification: an Overview," *arXiv preprint arXiv:2008.05756*, 2020, doi: 10.48550/arXiv.2008.05756.

[31] O. Rainio, J. Teuho, and R. Klén, "Evaluation metrics and statistical tests for machine learning," *Scientific Reports*, vol. 14, no. 1, art. 6086, 2024, doi: 10.1038/s41598-024-56706-x.

[32] A. Aljofey et al., "An effective detection approach for phishing websites using URL and HTML features," *Scientific Reports*, vol. 12, no. 1, art. 8842, 2022, doi: 10.1038/s41598-022-10841-5.

[33] Y. Chen, R. Zheng, A. Zhou, S. Liao, and L. Liu, "Automatic Detection of Pornographic and Gambling Websites Based on Visual and Textual Content Using a Decision Mechanism," *Sensors*, vol. 20, no. 14, art. 3989, 2020, doi: 10.3390/s20143989.

[34] C. Wang, M. Zhang, F. Shi, P. Xue, and Y. Li, "A Hybrid Multimodal Data Fusion-Based Method for Identifying Gambling Websites," *Electronics*, vol. 11, no. 16, art. 2489, 2022, doi: 10.3390/electronics11162489.

[35] F. Rashid, N. Ranaweera, B. Doyle, and S. Seneviratne, "LLMs are One-Shot URL Classifiers and Explainers," *arXiv preprint arXiv:2409.14306*, 2024.

[36] F. S. Trad and A. Chehab, "Prompt Engineering or Fine-Tuning? A Case Study on Phishing Detection with Large Language Models," *Machine Learning and Knowledge Extraction*, vol. 6, no. 1, pp. 367–384, 2024, doi: 10.3390/make6010018.

[37] H. Wang and B. Hooi, "Automated Phishing Detection Using URLs and Webpages," *arXiv preprint arXiv:2408.01667*, 2024.

[38] W. Li, S. Manickam, Y.-W. Chong, and S. Karuppayah, "PhishDebate: An LLM-Based Multi-Agent Framework for Phishing Website Detection," in *Proc. 2025 IEEE Int. Conf. Big Data (BigData)*, pp. 6606–6615, 2025, doi: 10.1109/BigData66926.2025.11401440.

[39] G. Goldenits, P. Koenig, S. Raubitzek, and A. Ekelhart, "Small Language Models for Phishing Website Detection: Cost, Performance, and Privacy Trade-Offs," *arXiv preprint arXiv:2511.15434*, 2025.

[40] Y. Asri, W. N. Suliyanti, D. Kuswardani, and M. Fajri, "Pelabelan Otomatis Lexicon Vader dan Klasifikasi Naive Bayes dalam Menganalisis Sentimen Data Ulasan PLN Mobile," *PETIR: Jurnal Pengkajian dan Penerapan Teknik Informatika*, vol. 15, no. 2, pp. 264–275, 2022, doi: 10.33322/petir.v15i2.1733.

[41] A. Afandi, H. B. Agtriadi, Luqman, and M. N. I. Susanti, "Advanced Credit Scoring with Naive Bayes Algorithm: Improving Accuracy and Reliability in Financial Risk Assessment," *Jurnal E-Komtek (Elektro-Komputer-Teknik)*, vol. 8, no. 2, pp. 399–409, 2024, doi: 10.37339/e-komtek.v8i2.2160.

[42] B. Khan, S. Jan, W. Khan, and M. I. Chughtai, "An Overview of ETL Techniques, Tools, Processes and Evaluations in Data Warehousing," *Journal on Big Data*, vol. 6, no. 1, pp. 1–20, 2024, doi: 10.32604/jbd.2023.046223.

[43] A. Nambiar and D. Mundra, "An Overview of Data Warehouse and Data Lake in Modern Enterprise Data Management," *Big Data and Cognitive Computing*, vol. 6, no. 4, art. 132, 2022, doi: 10.3390/bdcc6040132.

[44] Republik Indonesia, *Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Nomor 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik*, Lembaran Negara Republik Indonesia Tahun 2024 Nomor 1, 2024.

[45] Republik Indonesia, *Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan*, Lembaran Negara Republik Indonesia Tahun 2023 Nomor 4, 2023.

[46] Republik Indonesia, *Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta*, Lembaran Negara Republik Indonesia Tahun 2014 Nomor 266, 2014.

[47] Republik Indonesia, *Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi*, Lembaran Negara Republik Indonesia Tahun 2008 Nomor 181, 2008.

[48] N. Sun et al., "Cyber Threat Intelligence Mining for Proactive Cybersecurity Defense: A Survey and New Perspectives," *IEEE Communications Surveys & Tutorials*, vol. 25, no. 3, pp. 1748–1774, 2023, doi: 10.1109/COMST.2023.3273282.

[49] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, "Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing," *ACM Computing Surveys*, vol. 55, no. 9, pp. 1–35, 2023, doi: 10.1145/3560815.

[50] Gemini Team, Google, "Gemini: A Family of Highly Capable Multimodal Models," *arXiv preprint arXiv:2312.11805*, 2023, doi: 10.48550/arXiv.2312.11805.

[51] Z. Shen, D. Y.-B. Wang, S. S. Mishra, Z. Xu, and Y. Teng, "SLOT: Structuring the Output of Large Language Models," in *Proc. EMNLP Industry Track*, pp. 472–491, 2025, doi: 10.18653/v1/2025.emnlp-industry.32.

[52] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, and H.-Y. Lee, "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models," *arXiv preprint arXiv:2408.02442*, 2024.

[53] H. Xu et al., "Large Language Models for Cyber Security: A Systematic Literature Review," *ACM Transactions on Software Engineering and Methodology*, vol. 35, no. 11, pp. 1–61, 2026, doi: 10.1145/3769676.

[54] J. Zhang et al., "When LLMs meet cybersecurity: a systematic literature review," *Cybersecurity*, vol. 8, no. 1, art. 55, 2025, doi: 10.1186/s42400-025-00361-w.

[55] P. Chapman et al., *CRISP-DM 1.0: Step-by-Step Data Mining Guide*, SPSS Inc., 2000.

[56] F. Martínez-Plumed et al., "CRISP-DM Twenty Years Later: From Data Mining Processes to Data Science Trajectories," *IEEE Transactions on Knowledge and Data Engineering*, vol. 33, no. 8, pp. 3048–3061, 2021, doi: 10.1109/TKDE.2019.2962680.

[57] P. J. Rousseeuw, "Silhouettes: a graphical aid to the interpretation and validation of cluster analysis," *Journal of Computational and Applied Mathematics*, vol. 20, pp. 53–65, 1987, doi: 10.1016/0377-0427(87)90125-7.

[58] D. L. Davies and D. W. Bouldin, "A Cluster Separation Measure," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. PAMI-1, no. 2, pp. 224–227, 1979, doi: 10.1109/TPAMI.1979.4766909.

[59] L. Hubert and P. Arabie, "Comparing partitions," *Journal of Classification*, vol. 2, no. 1, pp. 193–218, 1985, doi: 10.1007/BF01908075.

[60] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Tindak Aktivitas Keuangan Ilegal, Penipuan Transaksi Keuangan, dan Pergadaian Ilegal*, No. SP 17/STPASTI/X/2026, Jakarta, Okt. 2026.


---
# LAMPIRAN

## LAMPIRAN A: PROTOKOL SILVER STANDARD DUA KELAS DAN DISJOINT DEV

Acuan uji eksternal 300 situs (`silver_standard_v3`) dibentuk 100% secara otomatis tanpa pelabelan subjektif peneliti. Seluruh kandidat diambil acak deterministik (`seed = 42`) dari `mart_situs_siap_model` dengan syarat `adalah_konten_unik = TRUE` dan `jumlah_kata >= 40`.

Kriteria konsensus ganda pihak ketiga: (1) Kelas Tidak Berisiko (150 situs) berasal dari `tranco_top1m` atau `daftar_aman_id` yang tidak pernah muncul di sumber ancaman, dengan verifikasi VirusTotal `malicious = 0`, `suspicious = 0`, dan bebas tag kategori berisiko; (2) Kelas Berisiko (150 situs terstratifikasi) berasal dari OpenPhish/Phishing.Database/HaGeZi TIF (`vt_malicious >= 2`), HaGeZi Gambling (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag perjudian VT), dan BlocklistProject Piracy (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag pembajakan VT); (3) Himpunan `dev_100` (50 non-ancaman + 50 ancaman) terpisah penuh dari 300 uji untuk pemetaan nama kelompok K-Means (`M1` dan `M2`).

## LAMPIRAN B: TEKS DESKRIPSI KELAS COSINE SIMILARITY DAN SYSTEM PROMPT LLM

1. Teks Deskripsi Referensi Kelas Berisiko (identik untuk `M3` TF-IDF Cosine dan `M4` SBERT Cosine):

```text
Situs web berisiko tinggi yang memuat indikasi perjudian daring, kasino online, slot gacor, taruhan bola, togel, poker, bonus deposit judi, online gambling casino slot betting jackpot sportsbook wagering, phishing, penipuan akun palsu, pencurian kata sandi login OTP, fake banking login credential theft scam fraud investment ponzi, pinjaman online ilegal cair instan tanpa izin OJK tanpa KTP, illegal unlicensed fast loan, situs bajakan, streaming film gratis ilegal, perangkat lunak crack activator mod apk, pirated movie download cracked software warez keygen, penyebaran malware virus trojan ransomware, serta konten pornografi dewasa adult xxx porn video.
```

2. Teks Deskripsi Referensi Kelas Tidak Berisiko (identik untuk `M3` TF-IDF Cosine dan `M4` SBERT Cosine):

```text
Situs web resmi, aman, dan tidak ditemukan indikasi risiko berbahaya, meliputi portal layanan pemerintah, universitas, pendidikan, akademis, berita jurnalistik, media massa, perusahaan teknologi, bisnis wajar, dokumentasi pengembang, toko perdagangan elektronik resmi, perbankan resmi, layanan kesehatan, official corporate website, government portal, university education, news media journalism, legitimate business service, cloud technology documentation, e-commerce store, banking finance, public information.
```

3. Instruksi Sistem Dua Kelas (identik untuk `M5` Ollama Qwen3 4B dan `M6` Gemini 3.1 Flash-Lite):

```text
Anda adalah analis kategorisasi teks situs web untuk pengayaan Data Warehouse. Berdasarkan teks domain, judul, deskripsi, dan cuplikan konten situs (berbahasa Indonesia maupun bahasa asing), klasifikasikan setiap situs ke dalam TEPAT SATU dari dua kategori risiko berikut:
1. 'Berisiko': Situs yang memuat indikasi perjudian/kasino/slot/taruhan daring, phishing atau penipuan pencurian kredensial/investasi bodong, penawaran pinjaman ilegal tanpa izin, pembajakan film/musik/software crack/mod apk, penyebaran malware, atau konten pornografi.
2. 'Tidak Berisiko': Situs resmi pemerintah, pendidikan, media berita, perusahaan bisnis wajar, teknologi, dokumentasi, perdagangan elektronik resmi, artikel edukasi/berita (meski membahas topik kejahatan siber), atau situs yang tidak menunjukkan indikasi risiko berdasarkan teks yang tersedia.
Aturan wajib: (a) Bedakan pelaku aktivitas berisiko dari berita atau edukasi; (b) Berikan alasan singkat 1 kalimat dalam Bahasa Indonesia; (c) Kembalikan JSON ketat sesuai skema.
```

## LAMPIRAN C: SKEMA STRUCTURED JSON OUTPUT UNTUK LLM LOKAL DAN CLOUD

Skema JSON ketat yang diteruskan ke parameter `format` Ollama (`M5`) dan `response_format` Pydantic Gemini (`M6`):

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

## LAMPIRAN D: CONTOH 25 SAMPEL PERBANDINGAN PREDIKSI ENAM METODE (DEFANGED)

Seluruh domain di bawah telah di-defang (`[.]`) dan diambil langsung dari tabel PostgreSQL `hasil_komparasi_v3` guna memperlihatkan secara transparan perbedaan keputusan `M1` hingga `M6` pada situs nyata.

| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |
| --: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |

| #1 | www[.]bidnex[.]com | Aman | Aman | Aman | Aman | Risiko | Aman | Aman |

| #2 | accountreviewoffice[.]info | Risiko | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #3 | dzwww[.]com | Aman | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #4 | www[.]bahesab[.]ir | Aman | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #5 | www[.]bca[.]co[.]id | Aman | Risiko | Aman | Aman | Risiko | Aman | Aman |

| #6 | glorycasinogame[.]com[.]pk | Risiko | Aman | Aman | Aman | Risiko | Risiko | Risiko |

| #7 | euw[.]devtunnels[.]ms | Risiko | Aman | Aman | Aman | Aman | Aman | Aman |

| #8 | www[.]creditmutuel[.]fr | Aman | Aman | Aman | Risiko | Risiko | Aman | Aman |

| #9 | www[.]ni[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #10 | biz-connct[.]acidit[.]net | Risiko | Aman | Aman | Aman | Risiko | Aman | Aman |

| #11 | cdnjs[.]com | Aman | Aman | Aman | Aman | Risiko | Aman | Aman |

| #12 | thepiratebay[.]se | Risiko | Aman | Aman | Aman | Risiko | Aman | Aman |

| #13 | epson[.]com | Aman | Aman | Aman | Aman | Aman | Aman | Aman |

| #14 | guiaemfoco[.]com[.]br | Risiko | Aman | Aman | Risiko | Aman | Aman | Aman |

| #15 | www[.]bankd[.]me | Risiko | Aman | Aman | Risiko | Risiko | Aman | Risiko |

| #16 | apkmb[.]com | Risiko | Aman | Aman | Risiko | Risiko | Risiko | Risiko |

| #17 | www[.]usemeplz[.]com | Risiko | Aman | Aman | Risiko | Risiko | Risiko | Risiko |

| #18 | www[.]berliner-kurier[.]de | Aman | Aman | Aman | Aman | Risiko | Aman | Aman |

| #19 | activatorscrack[.]com | Risiko | Aman | Aman | Risiko | Risiko | Risiko | Risiko |

| #20 | atacadoparaguai[.]com[.]py | Risiko | Aman | Aman | Risiko | Risiko | Aman | Risiko |

| #21 | 1971betcasinologin[.]net | Risiko | Aman | Risiko | Risiko | Risiko | Risiko | Risiko |

| #22 | www[.]tomsguide[.]com | Aman | Aman | Aman | Aman | Risiko | Aman | Aman |

| #23 | pnmtc[.]edu[.]gh | Risiko | Aman | Aman | Aman | Aman | Aman | Aman |

| #24 | www[.]10036bets10[.]net | Risiko | Aman | Risiko | Risiko | Risiko | Risiko | Risiko |

| #25 | notitimba[.]com | Aman | Aman | Aman | Risiko | Risiko | Risiko | Risiko |
