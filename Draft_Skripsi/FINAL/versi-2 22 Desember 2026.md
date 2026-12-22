# PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI OTOMATIS KATEGORI SITUS WEB BERDASARKAN URL DAN KONTEN HALAMAN

> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-2 22 Desember 2026`)  
> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  
> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  
> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  
> **Cakupan:** Abstrak (ID/EN) + Daftar Notasi + BAB I s.d. BAB V + Daftar Pustaka Terpadu (54 pustaka IEEE) + Lampiran A-D

---

## ABSTRAK

Pertumbuhan situs web ilegal seperti perjudian daring, pinjaman daring tanpa izin, phishing, situs bajakan, malware, dan pornografi di Indonesia terus meningkat dengan perputaran domain cepat sehingga metode daftar hitam statis dan penyaringan kata kunci kerap tertinggal. Penelitian ini menerapkan siklus CRISP-DM secara menyeluruh untuk merancang, membangun, dan mengevaluasi sistem klasifikasi otomatis sembilan kategori situs web berbasis Large Language Model (LLM) dari kombinasi URL, metadata teknis pasif, dan konten halaman. Akuisisi konkuren berbahasa Go pada VPS Singapura menghimpun 107.830 rekaman mentah (101.109 situs unik) yang diproses melalui ETL dan deduplikasi SHA-256 pada Data Warehouse PostgreSQL 16 menjadi Data Mart bersih berisi 31.955 situs (29.873 konten unik multibahasa). Kriteria regulasi Indonesia dikodifikasikan ke dalam instruksi sistem v2 bersama keluaran terstruktur JSON Pydantic pada model Google Gemini Flash-Lite. Evaluasi pada 250 sampel Gold Standard menunjukkan konfigurasi terbaik gemini-3.1-flash-lite mencapai Accuracy sembilan kelas 66,00%, Macro-F1 52,27%, Weighted-F1 63,89%, dan F1 biner ilegal 71,62% dengan kepatuhan JSON 100%, melampaui baseline kata kunci (56,40%) secara signifikan serta unggul Macro-F1 atas TF-IDF Linear SVM (69,60% Accuracy), disertai kesepakatan 83,3% antar-mode batch dan portal web Next.js untuk penyaringan awal.

**Kata Kunci:** CRISP-DM, Data Warehouse, Klasifikasi Situs Web, Large Language Model, Structured Output.


## ABSTRACT

The rapid proliferation of illegal websites such as online gambling, unlicensed lending, phishing, piracy, malware, and pornography in Indonesia outpaces static blacklists and simple keyword filters due to short domain lifespans. This study adopts the complete CRISP-DM lifecycle to design, implement, and evaluate an automated nine-category website classification system using Large Language Models (LLMs) over combined URLs, passive technical metadata, and webpage content. A concurrent Go crawler on a Singapore VPS collected 107,830 raw records (101,109 unique sites), transformed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Data Warehouse into a 31,955-site curated Data Mart (29,873 unique multilingual pages). Indonesian legal criteria were codified into v2 system prompts with Pydantic JSON structured outputs on Gemini Flash-Lite models. On 250 Gold Standard sites, gemini-3.1-flash-lite with v2 rules achieves 66.00% nine-class accuracy, 52.27% Macro-F1, 63.89% Weighted-F1, and 71.62% binary illegal F1 with 100% JSON schema compliance, significantly outperforming the keyword baseline (56.40%) and exceeding supervised TF-IDF Linear SVM (69.60% accuracy) on Macro-F1 without training labels, with 83.3% batch-to-single agreement in the deployed Next.js screening portal.

**Keywords:** CRISP-DM, Data Warehouse, Large Language Model, Structured Output, Website Classification.


---

# BAB I: PENDAHULUAN

## 1.1 Latar Belakang

Perkembangan ekosistem digital di Indonesia membawa kemudahan besar bagi aktivitas ekonomi, pendidikan, dan pelayanan publik, namun di sisi lain juga memicu pertumbuhan situs web ilegal dan berbahaya dalam skala yang semakin masif. Berdasarkan Laporan Tahunan Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi) tahun 2025 [1], pemerintah telah melakukan pemutusan akses terhadap 2.737.962 konten negatif sepanjang tahun 2025, dengan 2.358.557 konten di antaranya tersebar pada situs web. Komposisi situs web bermasalah tersebut didominasi oleh konten perjudian daring sebanyak 1.809.358 situs atau 76,71 persen dan pornografi sebanyak 534.836 situs atau 22,68 persen, disusul penipuan daring sebanyak 7.376 situs, pelanggaran hak kekayaan intelektual dan situs bajakan sebanyak 5.757 situs, serta gangguan keamanan informasi sebanyak 652 situs [1]. Pada sektor jasa keuangan, Siaran Pers Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) bersama Otoritas Jasa Keuangan (OJK) tertanggal 2 Desember 2026 [2] mencatat bahwa sepanjang periode Januari hingga 31 Oktober 2026 telah dihentikan 1.512 entitas keuangan ilegal yang terdiri atas 1.199 pinjaman daring ilegal, 250 investasi ilegal, 61 pergadaian ilegal, serta 2 aktivitas keuangan ilegal lainnya. Pada periode yang hampir bersamaan, *Indonesia Anti-Scam Centre* (IASC) menerima 741.545 laporan pengaduan penipuan transaksi keuangan dan memblokir 748.284 rekening dengan nilai dana terselamatkan mencapai Rp970,3 miliar [2].

Penanganan situs web ilegal tersebut menghadapi tantangan teknis yang kompleks karena sifat operasinya yang dinamis dan lintas negara. Dalam Siaran Pers Kementerian Komdigi tertanggal 1 Oktober 2026 [3], pemerintah menegaskan bahwa dari 4,1 juta konten perjudian yang ditangani (mencakup 3,6 juta situs dan alamat IP), mayoritas infrastruktur peladen situs ilegal berada di luar negeri, sementara pengelolanya terus meregenerasi domain baru setiap kali pemblokiran dilakukan. Selain memanfaatkan domain berumur pendek, pelaku juga menyebarkan tautan situs ilegal melalui kanal media sosial dan platform video. Hal ini sejalan dengan Siaran Pers Kementerian Komdigi tertanggal 8 Oktober 2026 [4] yang melaporkan penanganan 5,15 juta konten negatif pada periode Oktober 2024 hingga September 2026, termasuk 43.475 konten perjudian yang tersebar melalui layanan Google dan YouTube sepanjang tahun 2025. Fenomena penyusupan tautan promosi judi daring pada kolom komentar YouTube Indonesia menggunakan karakter huruf dekoratif untuk mengelabui penyaring kata kunci juga telah dibuktikan secara empiris oleh penelitian Kamdan et al. [5].

Pada sisi teknologi deteksi, metode konvensional berbasis daftar hitam statis (*blacklist*) dan penyaringan kata kunci sederhana semakin sulit mengimbangi kecepatan kemunculan situs ilegal baru. Menurut tinjauan sistematis Safi dan Singh [6] serta survei Zieni et al. [7], daftar hitam statis memiliki kelemahan mendasar berupa keterlambatan pembaruan terhadap domain *zero-day* yang kerap berganti alamat dalam hitungan hari. Pendekatan alternatif berupa pembelajaran mesin tradisional (*supervised machine learning*) memang mampu mempelajari pola fitur URL maupun HTML secara otomatis, sebagaimana diulas oleh Aljabri et al. [8], namun metode ini menuntut penyediaan data latih berlabel dalam jumlah besar, rekayasa fitur manual (*feature engineering*) yang kaku, serta pelatihan ulang setiap kali definisi kategori atau teknik kamuflase pelaku berubah. Penelitian Bozzolan et al. [9] menyoroti bahwa pelabelan manual terhadap daftar situs web berskala besar memakan biaya tinggi dan sulit direplikasi, sedangkan heuristik berbasis kata kunci rawan menimbulkan bias sistematis. Keterbatasan metode pencocokan leksikal konvensional pada data teks hasil *web scraping* juga tercermin secara konseptual pada penelitian dosen Institut Teknologi PLN (ITPLN) oleh Siswipraptini et al. [10], yang memperlihatkan rendahnya kemampuan algoritma *Cosine Similarity* dalam menangkap nuansa semantik pada klasifikasi teks multi-kategori.

Kemunculan *Large Language Model* (LLM) berbasis arsitektur Transformer yang diperkenalkan oleh Vaswani et al. [11] membuka peluang besar untuk mengatasi keterbatasan tersebut. Sebagaimana ditunjukkan oleh Brown et al. [12] serta diulas secara menyeluruh oleh Zhao et al. [13], model bahasa berskala besar memiliki pemahaman semantik lintas bahasa yang memungkinkan klasifikasi teks secara *zero-shot* maupun berbasis aturan instruksi (*rule-guided prompting*) tanpa proses pelatihan ulang bobot yang mahal. Merujuk pada survei Liu et al. [14], perumusan instruksi terstruktur dapat mengarahkan penalaran model pada batas keputusan domain yang spesifik. Keunggulan representasi kontekstual arsitektur Transformer dalam mengolah teks berbahasa Indonesia dibandingkan algoritma pembelajaran mesin klasik juga telah terkonfirmasi pada penelitian dosen ITPLN oleh Chairat et al. [15] terhadap komentar YouTube Indonesia serta studi Asri et al. [16] pada ulasan aplikasi digital. Lebih jauh, penelitian Aljofey et al. [17] dan Wang dan Hooi [18] menunjukkan bahwa pemanfaatan sinyal URL secara bersamaan dengan konten halaman HTML meningkatkan ketepatan identifikasi situs berbahaya dibandingkan hanya menganalisis teks halaman secara terpisah. Dengan penalaran kontekstual tersebut, LLM juga berpotensi membedakan situs pelaku aktivitas ilegal dari situs media massa, instansi pemerintah, maupun laman edukasi yang sekadar memberitakan isu judi daring atau pinjaman ilegal.

Walaupun menjanjikan, penerapan LLM secara nyata untuk mengklasifikasikan situs web berskala besar masih menyisakan sejumlah persoalan rekayasa yang harus ditangani secara terpadu. Pertama, pengumpulan data mentah dari beragam sumber daring sering menghasilkan rekaman tidak seragam, halaman mati atau terblokir, *noise* skrip HTML, serta duplikasi konten dari puluhan domain *mirror*, sehingga menuntut perancangan akuisisi dan *preprocessing* data yang ketat sejak hulu sebagaimana ditegaskan dalam studi perbandingan metode pengumpulan data oleh dosen ITPLN Jatnika et al. [19] serta kajian analitik *big data* teks web oleh Djunaidi et al. [20]. Kedua, keluaran LLM yang secara bawaan berbentuk teks bebas menyulitkan penyimpanan ke basis data analitik; temuan Liu et al. [21] dan formulasi *constrained decoding* oleh Willard dan Louf [22] menegaskan bahwa pembatasan format keluaran JSON terstruktur merupakan syarat krusial agar hasil inferensi LLM dapat diintegrasikan secara andal ke dalam *Data Warehouse*. Ketiga, tinjauan sistematis Schröer et al. [23] terhadap penerapan metodologi CRISP-DM mengungkapkan bahwa 17 dari 24 penelitian berhenti pada tahap evaluasi tanpa melanjutkan ke tahap implementasi sistem (*deployment*).

Berangkat dari urgensi empiris dan kesenjangan teknis tersebut, penelitian ini mengusung judul *"Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman"* dengan mengadopsi kerangka kerja CRISP-DM secara utuh mulai dari pemahaman masalah hingga implementasi portal web [23], [24]. Penelitian ini mendefinisikan sembilan kategori situs web beserta indikasi legalitas dan keamanannya secara operasional mengacu pada regulasi Indonesia, yakni Undang-Undang Nomor 1 Tahun 2024 tentang Informasi dan Transaksi Elektronik [25], Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan [26], Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta [27], dan Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi [28]. Seluruh alur sistem dibangun melalui akuisisi data konkuren berbahasa Go pada peladen luar negeri, pemrosesan ETL dan deduplikasi konten SHA-256 [29] pada *Data Warehouse* PostgreSQL 16, pemodelan klasifikasi otomatis menggunakan LLM Gemini varian ringan berkeluaran JSON terstruktur beserta penjelasan teraudit [30], evaluasi kuantitatif multi-kelas [31], [32] dilengkapi *baseline* non-LLM, desain faktorial $2 \times 2$, serta uji ablasi sinyal URL dan metadata, hingga *deployment* portal web interaktif sebagai alat bantu penyaringan awal dan prioritisasi peninjauan manual.

---

## 1.2 Rumusan Masalah

Mengacu pada tahapan siklus metodologi CRISP-DM dan permasalahan yang telah diuraikan pada latar belakang, rumusan masalah dalam penelitian ini disusun ke dalam empat pertanyaan utama sebagai berikut:

1. Bagaimana merancang dan menerapkan mekanisme akuisisi dataset URL berskala besar secara stabil dan konsisten dari beragam sumber daring yang heterogen menggunakan metode *crawling*, *searching*, dan *scraping* tanpa kehilangan atribut teknis maupun konten halaman?
2. Bagaimana merancang dan menerapkan tahapan *preprocessing* data yang mencakup penanganan *missing value*, penyaringan *noise*, serta penghapusan duplikasi konten lintas domain melalui fungsi *hash* SHA-256 pada arsitektur *Data Warehouse* guna meningkatkan kualitas dataset sebelum tahap pemodelan?
3. Bagaimana menerapkan arsitektur *Large Language Model* (LLM) dengan kodifikasi aturan operasional berbasis regulasi serta pembatasan keluaran terstruktur JSON untuk mengklasifikasikan sembilan kategori situs web secara otomatis berdasarkan kombinasi URL, metadata teknis, dan konten halaman?
4. Bagaimana kinerja kuantitatif klasifikasi multi-kelas model LLM dibandingkan metode *baseline* non-LLM, bagaimana indikasi kontribusi penambahan sinyal URL dan metadata teknis melalui uji ablasi serta pengaruh kodifikasi aturan *prompt* dan varian model terhadap himpunan uji *Gold Standard*, serta bagaimana perwujudan sistemnya ke dalam portal web interaktif?

---

## 1.3 Tujuan

Selaras dengan rumusan masalah di atas, tujuan yang ingin dicapai melalui penelitian ini adalah sebagai berikut:

1. Merancang dan membangun mekanisme akuisisi dataset situs web berskala besar secara konkuren dari berbagai sumber daring heterogen (YouTube Data API, mesin pencari, dan umpan intelijen ancaman publik) menggunakan teknik *Breadth-First* dan *Depth-Limited Web Crawling* disertai pemindaian pasif atribut jaringan dan HTML.
2. Merancang dan menerapkan tahapan *preprocessing* dan *Extract, Transform, Load* (ETL) menuju *Data Warehouse Star Schema* PostgreSQL 16 yang dilengkapi deduplikasi konten berbasis algoritma SHA-256 serta pembentukan *Data Mart* bersih siap pemodelan.
3. Menerapkan model *Large Language Model* (Google Gemini varian ringan) dengan kodifikasi aturan keputusan berbasis regulasi Indonesia (`R1` hingga `R5`) serta skema keluaran terstruktur JSON untuk mengklasifikasikan situs web ke dalam sembilan kategori beserta indikasi legalitas, indikasi keamanan, skor risiko, dan ringkasan penalaran secara otomatis.
4. Mengevaluasi kinerja klasifikasi model LLM secara kuantitatif terhadap himpunan uji *Gold Standard* dan membandingkannya dengan *baseline* non-LLM menggunakan *Confusion Matrix*, *Accuracy*, *Precision*, *Recall*, *Macro-F1*, *Weighted-F1*, uji ablasi fitur URL dan metadata, uji McNemar terkoreksi Holm-Bonferroni, interval kepercayaan *bootstrap*, serta mengimplementasikan alur klasifikasi langsung ke dalam portal web interaktif yang diuji secara *black-box*.

---

## 1.4 Manfaat

Hasil penelitian ini diharapkan dapat memberikan kontribusi yang bermanfaat baik secara akademis maupun praktis sebagai berikut:

1. **Manfaat Akademis dan Teoritis.** Penelitian ini memperkaya khazanah keilmuan di bidang kecerdasan buatan, penambangan data web, dan keamanan siber di lingkungan Institut Teknologi PLN, khususnya melalui kajian empiris *rule-guided zero-shot prompting* pada klasifikasi multi-kelas situs web, evaluasi perbandingan LLM terhadap *baseline* non-LLM, uji ablasi fitur URL dan metadata, serta penerapan siklus CRISP-DM secara menyeluruh dari akuisisi data hingga *deployment*.
2. **Manfaat Praktis bagi Pengawas Ruang Digital dan Praktisi Keamanan Siber.** Arsitektur pengumpulan data pasif, gudang data terdeduplikasi SHA-256, dan klasifikasi otomatis berbasis LLM berkeluaran JSON terstruktur dapat berperan sebagai alat bantu penyaringan awal (*initial screening*) dan prioritisasi peninjauan manual terhadap situs terindikasi ilegal dengan dukungan alasan teraudit pada setiap keputusan.
3. **Manfaat Praktis bagi Masyarakat dan Pengguna Umum.** Keberadaan antarmuka portal web inspeksi langsung memungkinkan pengguna maupun peneliti memeriksa indikasi kategori dan risiko keamanan suatu tautan situs web secara aman tanpa harus mengunjungi halaman berisiko tersebut secara langsung melalui peramban pribadi.

---

## 1.5 Ruang Lingkup Masalah

Agar penelitian berjalan terarah, terukur, dan objektif sesuai cakupan data aktual, ditetapkan ruang lingkup dan batasan masalah sebagai berikut:

1. **Taksonomi Klasifikasi dan Posisi Keputusan Sistem.** Penelitian ini berfokus pada klasifikasi multi-kelas ke dalam sembilan kategori baku (`judi_online`, `pinjol_ilegal`, `phishing_scam`, `bajakan`, `malware`, `pornografi`, `legal_aman`, `parkir_mati`, dan `lainnya`) disertai pemetaan indikasi legalitas (`ilegal`, `legal`, `tidak_pasti`) dan indikasi keamanan (`tidak_aman`, `aman`, `mencurigakan`). Keluaran sistem berfungsi sebagai indikasi operasional berbasis bukti halaman yang teramati untuk penyaringan awal, bukan penetapan hukum final maupun jaminan keamanan absolut.
2. **Cakupan Korpus Multibahasa dan Akuisisi Pasif.** Pengumpulan data dilakukan menggunakan *crawler* statis berbasis HTTP berbahasa Go pada *Virtual Private Server* (VPS) region Singapura secara pasif tanpa mengeksekusi JavaScript dinamis maupun mengunduh berkas biner berbahaya. Karena memanfaatkan umpan intelijen ancaman global bersama sumber domestik Indonesia, korpus *Data Mart* bersifat multibahasa (9,92% berbahasa Indonesia dan selebihnya lintas bahasa global seperti Inggris, Portugis, Mandarin, Vietnam, dan Rusia) yang seluruhnya dievaluasi menggunakan kerangka operasional regulasi Indonesia.
3. **Skala Akuisisi Data dan Cakupan Inferensi LLM.** Total rekaman mentah yang dihimpun mencapai 107.830 rekaman (101.109 situs unik) pada *Data Warehouse* PostgreSQL 16, lalu disaring menjadi *Data Mart* bersih berisi 31.955 situs layak model (29.873 konten unik SHA-256). Mengingat batasan kuota API gratis, inferensi LLM pada penelitian ini tidak dijalankan pada seluruh 29.873 konten unik, melainkan difokuskan pada 1.000 sampel proporsional eksploratif dan 250 sampel uji *Gold Standard* terstratifikasi (*random seed = 42*).
4. **Pendekatan Pemodelan dan Skenario Pengujian.** Pemodelan menggunakan *rule-guided zero-shot prompting* dengan keluaran terstruktur JSON (`temperature = 0,1`) melalui Gemini Interactions API pada model `gemini-3.5-flash-lite` dan `gemini-3.1-flash-lite` tanpa *fine-tuning* bobot, mencakup lima konfigurasi LLM (desain faktorial $2 \times 2$ antara model dan versi *prompt* ditambah uji ablasi tanpa metadata), uji konsistensi `batch = 1` melawan `batch = 10`, serta tiga *baseline* non-LLM (*Majority Class*, *Rule-Based Keyword*, dan *TF-IDF + Linear SVM*).
5. **Protokol Evaluasi *Gold Standard* dan *Deployment* Lokal.** Pelabelan 250 sampel uji dilakukan secara *blind* oleh satu anotator berbantuan bukti pendukung non-LLM (tangkapan layar *sandbox*, terjemahan literal non-LLM, dan reputasi VirusTotal API v3), dengan audit transparansi *overlap* data dan analisis kesalahan mendalam. Portal web Next.js dijalankan pada lingkungan lokal yang terhubung ke PostgreSQL 16 dan Gemini API serta diverifikasi melalui pengujian *black-box*.

---

## 1.6 Kebaharuan

Dengan membedakan kontribusi ilmiah dari komponen rekayasa perangkat lunak standar, kebaharuan utama yang ditawarkan penelitian ini difokuskan pada tiga kontribusi yang diuji secara empiris:

1. **Kerangka Klasifikasi Sembilan Kategori Berbasis Regulasi Indonesia dengan Aturan Disambiguasi (`R1`–`R5`).** Berbeda dari mayoritas penelitian terdahulu yang berfokus pada klasifikasi biner (*phishing* atau judi semata), penelitian ini merumuskan taksonomi operasional sembilan kategori situs web yang diturunkan dari empat undang-undang Indonesia (UU ITE 2024, UU P2SK 2023, UU Hak Cipta 2014, dan UU Pornografi 2008), dilengkapi aturan penyelesaian konflik antar-kategori serta kaidah disambiguasi khusus antara situs pelaku ilegal melawan situs berita atau edukasi (`R1`) dan penyelenggara *fintech* berizin OJK melawan pinjaman ilegal (`R2`).
2. **Evaluasi Empiris Faktorial $2 \times 2$, Uji Ablasi, Konsistensi Internal, dan Kalibrasi pada Korpus Multibahasa.** Penelitian ini mengukur secara sistematis pengaruh kodifikasi aturan domain (`v2` melawan `v1`), perbandingan antar-generasi model bahasa ringan (`gemini-3.5-flash-lite` melawan `gemini-3.1-flash-lite`), pembanding *baseline* non-LLM, kontribusi sinyal URL dan metadata teknis terhadap konten halaman saja, tingkat konsistensi internal antara kategori dan status legalitas, serta kalibrasi skor keyakinan (*Expected Calibration Error*) pada data situs web multibahasa nyata.
3. **Realisasi Siklus CRISP-DM Utuh Berbasis *Data Warehouse* SHA-256 hingga Portal Inspeksi Langsung.** Penelitian ini menutup celah penghentian proyek sebelum fase *deployment* pada literatur CRISP-DM melalui integrasi penuh antara akuisisi konkuren multi-sumber (termasuk normalisasi Unicode NFKC komentar YouTube), deduplikasi konten SHA-256 lintas domain, inferensi LLM berkeluaran JSON terstruktur menuju kolom `JSONB` PostgreSQL, serta portal web inspeksi langsung yang teruji secara *black-box*.

---

# BAB II: TINJAUAN PUSTAKA

## 2.1 Penelitian yang Relevan

Kajian literatur dalam penelitian ini menelusuri tiga kelompok utama yang saling beririsan, yaitu deteksi situs berbahaya berbasis kombinasi fitur URL dan konten halaman, penerapan *Large Language Model* (LLM) untuk klasifikasi situs web dan keamanan siber, serta studi pemrosesan teks, pengumpulan data web, dan analitik *big data* di lingkungan Institut Teknologi PLN (ITPLN).

Pada kelompok pertama, penelitian Aljofey et al. [17] menunjukkan bahwa integrasi fitur leksikal URL bersama karakteristik dokumen HTML meningkatkan kinerja deteksi situs *phishing* dibandingkan penggunaan satu jenis fitur saja. Sejalan dengan pendekatan multi-sinyal tersebut, Chen et al. [33] serta Wang et al. [34] merancang mekanisme deteksi situs perjudian daring dan pornografi berbasis fusi konten teks dan visual untuk menghadapi situs ilegal yang menyamarkan tampilannya. Sementara itu, dalam konteks ekosistem digital Indonesia, Kamdan et al. [5] memanfaatkan model IndoBERT untuk mendeteksi promosi judi daring terselubung pada kolom komentar YouTube Indonesia, yang mengonfirmasi bahwa platform berbagi video menjadi salah satu saluran distribusi tautan ilegal yang aktif.

Pada kelompok kedua, perkembangan LLM menggeser paradigma klasifikasi situs web dari rekayasa fitur manual menuju penalaran semantik berbasis *prompt*. Penelitian Bozzolan et al. [9] menjadi acuan yang paling dekat dengan fokus penelitian ini karena menerapkan LLM untuk mengklasifikasikan daftar situs web tak berlabel (seperti daftar Tranco) secara otomatis tanpa perlu melatih model khusus tiap kali target kelas berubah. Penelitian Rashid et al. [30] memperluas peran tersebut dengan menunjukkan bahwa LLM tidak hanya mampu mengklasifikasikan URL secara *one-shot*, tetapi juga menghasilkan penjelasan yang dapat diaudit bagi setiap keputusan. Pada ranah deteksi *phishing*, Trad dan Chehab [35] membandingkan *prompt engineering* melawan *fine-tuning* LLM dan menyimpulkan bahwa rekayasa *prompt* yang terstruktur mampu memberikan performa kompetitif dengan biaya pengembangan jauh lebih efisien, sementara Wang dan Hooi [18] menggabungkan sinyal URL dan isi halaman web ke dalam alur deteksi otomatis. Pendekatan kolaboratif multi-agen berbasis LLM untuk *phishing* berskala *big data* dikembangkan pula oleh Li et al. [36], sedangkan Goldenits et al. [37] mengevaluasi model bahasa berukuran ringan (*Small Language Models*) dan menunjukkan keseimbangan optimal antara akurasi, latensi, dan biaya operasional.

Pada kelompok ketiga, sejumlah karya ilmiah dosen ITPLN memberikan pijakan metodologis penting bagi penelitian ini. Penelitian Chairat et al. [15] pada komentar YouTube Indonesia menunjukkan bahwa model berbasis arsitektur Transformer (IndoBERTweet) mengungguli algoritma pembelajaran mesin klasik seperti SVM dan Random Forest dalam memahami teks informal berbahasa Indonesia. Keunggulan model berbasis Transformer pada teks berbahasa Indonesia turut diperkuat oleh studi Asri et al. [16] serta penelitian pelabelan otomatis skala besar oleh Asri et al. [38]. Di sisi lain, studi klasifikasi sepuluh kategori pekerjaan bidang TI dari hasil *web scraping* menggunakan algoritma *Cosine Similarity* oleh Siswipraptini et al. [10] mengilustrasikan secara konseptual keterbatasan pencocokan kemiripan kata pada klasifikasi multi-kategori yang kompleks. Dari sisi rekayasa data dan metodologi, Jatnika et al. [19] menekankan bahwa data hasil *web mining* menuntut tahapan pembersihan ketat agar layak dianalisis, Djunaidi et al. [20] membedakan analitik *big data* web berbasis *clustering* tak berlabel dari klasifikasi berlabel, dan Afandi et al. [39] menerapkan kerangka kerja CRISP-DM pada penilaian risiko berbasis data. Ringkasan komparatif penelitian terdahulu disajikan pada Tabel 2.1, diikuti matriks kesenjangan fitur pada Tabel 2.2.

**Tabel 2.1 Ringkasan Penelitian Terdahulu yang Relevan**

| No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini |
| :-: | --- | --- | --- | --- |
| 1 | Bozzolan et al. (2025) [9] | Klasifikasi kategori situs web tak berlabel (Tranco) memakai LLM *zero-shot*. | LLM berkinerja kuat untuk pengukuran web terarah tanpa pelatihan ulang khusus. | Belum mencakup taksonomi 9 kelas situs ilegal berbasis regulasi Indonesia serta *Data Warehouse* terpadu. |
| 2 | Rashid et al. (2024) [30] | Klasifikasi URL berbahaya sekaligus pembangkit penjelasan (*explainer*) via LLM. | LLM mampu mengklasifikasikan URL *one-shot* disertai alasan semantik teraudit. | Fokus pada analisis URL semata; belum mengintegrasikan konten halaman HTML dan uji ablasi metadata. |
| 3 | Trad & Chehab (2024) [35] | Perbandingan *prompt engineering* melawan *fine-tuning* LLM pada deteksi *phishing*. | Rekayasa *prompt* terstruktur kompetitif tanpa beban komputasi *fine-tuning*. | Terbatas pada klasifikasi biner *phishing*, belum memetakan 9 kategori maupun keluaran JSON ketat. |
| 4 | Wang & Hooi (2024) [18] | Deteksi *phishing* otomatis menggabungkan URL dan konten halaman web. | Gabungan sinyal URL dan halaman meningkatkan ketepatan deteksi situs berbahaya. | Fokus pada *phishing* saja, belum menguji disambiguasi berita/edukasi (`R1`) dan pinjol OJK (`R2`). |
| 5 | Li et al. (2025) [36] | Kerangka multi-agen berbasis LLM (*PhishDebate*) pada deteksi *phishing* skala *big data*. | Penalaran terstruktur meningkatkan keandalan deteksi pada ancaman kompleks. | Biaya panggilan API tinggi untuk multi-agen dan belum menggunakan model ringan *batch* tunggal. |
| 6 | Goldenits et al. (2025) [37] | Evaluasi efisiensi biaya, latensi, dan performa model bahasa ringan untuk *phishing*. | Model ringan menawarkan *trade-off* biaya dan akurasi terbaik bagi produksi. | Belum dikombinasikan dengan *Data Warehouse Star Schema* dan *deployment* portal inspeksi langsung. |
| 7 | Aljofey et al. (2022) [17] | Deteksi *phishing* menggunakan gabungan fitur leksikal URL dan konten HTML (ML). | Kombinasi fitur URL dan HTML konsisten lebih akurat daripada fitur tunggal. | Mengandalkan rekayasa fitur manual dan model latih terawasi yang kaku terhadap kategori baru. |
| 8 | Chen et al. (2020) [33]; Wang et al. (2022) [34] | Deteksi otomatis situs judi daring dan pornografi berbasis fusi teks dan visual. | Efektif mengenali situs judi dan pornografi meski terdapat kamuflase tampilan. | Memerlukan model khusus tiap kategori dan belum mencakup pinjol ilegal, bajakan, serta *malware*. |
| 9 | Kamdan et al. (2025) [5] | Deteksi promosi judi daring di komentar YouTube Indonesia memakai IndoBERT. | Memvalidasi maraknya promosi judi terselubung pada komentar YouTube RI. | Berhenti pada teks komentar tanpa menelusuri URL tujuan hingga klasifikasi isi situs webnya. |
| 10 | Chairat et al. (2025) [15]; Asri et al. (2025) [16] | Klasifikasi teks berbahasa Indonesia berbasis Transformer (IndoBERT dan IndoBERTweet). | Model berbasis Transformer mengungguli metode klasik SVM dan Random Forest. | Fokus pada analisis sentimen aplikasi dan komentar, belum pada klasifikasi kategori situs web. |
| 11 | Siswipraptini et al. (2023) [10] | Klasifikasi 10 kategori pekerjaan TI hasil *web scraping* memakai *Cosine Similarity*. | Menunjukkan batas kemiripan leksikal pada teks hasil *web scraping* multi-kelas. | Domain lowongan kerja dan belum memanfaatkan penalaran semantik LLM berbasis *prompt*. |
| 12 | Jatnika et al. (2024) [19]; Djunaidi et al. (2025) [20] | Evaluasi kualitas dataset *web mining* serta analitik *big data* teks domain web. | Kualitas data *web mining* dan pemilihan skema klasifikasi sangat krusial. | Belum memadukan deduplikasi konten SHA-256 dan pemodelan LLM berkeluaran JSON terstruktur. |

**Tabel 2.2 Matriks Kesenjangan Penelitian (*Research Gap Matrix*)**

| Penulis (Tahun) | URL | Konten HTML | Metadata SSL/HTTP | LLM | Multi-Kelas (>2) | Uji Ablasi | Aturan Domain & *Deployment* |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Aljofey et al. (2022) [17] | Ya | Ya | Tidak | Tidak | Tidak | Ya | Tidak |
| Chen et al. (2020) [33]; Wang et al. (2022) [34] | Ya | Ya | Tidak | Tidak | Ya | Ya | Tidak |
| Trad & Chehab (2024) [35] | Ya | Tidak | Tidak | Ya | Tidak | Tidak | Tidak |
| Rashid et al. (2024) [30] | Ya | Tidak | Tidak | Ya | Ya | Tidak | Tidak |
| Wang & Hooi (2024) [18] | Ya | Ya | Tidak | Ya | Tidak | Ya | Tidak |
| Bozzolan et al. (2025) [9] | Ya | Ya | Tidak | Ya | Ya | Ya | Tidak |
| Goldenits et al. (2025) [37] | Ya | Ya | Tidak | Ya | Tidak | Tidak | Tidak |
| **Penelitian Ini (2026)** | **Ya** | **Ya** | **Ya** | **Ya** | **Ya (9)** | **Ya** | **Ya (`R1`–`R5` + Web)** |

Berdasarkan sintesis Tabel 2.1 dan Tabel 2.2, terlihat celah penelitian yang jelas: belum terdapat sistem berkerangka CRISP-DM utuh hingga *deployment* yang memadukan akuisisi multi-sumber berskala besar, *Data Warehouse* berdeduplikasi SHA-256, kodifikasi aturan regulasi Indonesia (`R1` hingga `R5`), klasifikasi sembilan kategori situs web memakai LLM ringan berkeluaran JSON ketat, serta evaluasi komparatif terhadap *baseline* non-LLM lengkap dengan uji ablasi, konsistensi internal, dan kalibrasi keyakinan.

---

## 2.2 Landasan Teori

### 2.2.1 Situs Web Ilegal, Regulasi Ruang Digital, dan *Cyber Threat Intelligence*

Pengelompokan indikasi legalitas situs web di Indonesia memiliki landasan normatif yang tegas. Merujuk pada Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas UU ITE [25], larangan distribusi informasi elektronik mencakup muatan melanggar kesusilaan (Pasal 27 ayat 1), muatan perjudian daring (Pasal 27 ayat 2), serta penyebaran informasi palsu yang merugikan konsumen dalam transaksi elektronik seperti penipuan dan *phishing* (Pasal 28 ayat 1), disertai kewenangan pemerintah memutus akses konten melanggar hukum (Pasal 40). Pengawasan sektor keuangan daring diatur oleh Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan (UU P2SK) [26] yang mewajibkan izin OJK serta menjadi dasar penindakan pinjaman daring dan investasi ilegal oleh Satgas PASTI [40], [2]. Sementara itu, situs penyedia penayangan film, olahraga, atau perangkat lunak bajakan melanggar Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta (Pasal 9 serta Pasal 54 hingga 56) [27], dan situs pornografi dilarang berdasarkan Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi [28].

Dari perspektif keamanan siber, upaya mendeteksi situs berbahaya secara proaktif merupakan bagian dari *Cyber Threat Intelligence* (CTI). Menurut survei Sun et al. [41], penambangan CTI modern menuntut pengumpulan sinyal ancaman dari beragam sumber terbuka agar organisasi mampu mengenali indikator bahaya sebelum merugikan pengguna. Merujuk pada ulasan Aljabri et al. [8], Safi dan Singh [6], serta Zieni et al. [7], karakteristik situs web berbahaya dapat diamati melalui tiga kelompok fitur utama, yaitu fitur leksikal URL (struktur domain, subdomain, TLD, dan alamat IP mentah), fitur jaringan pasif (status HTTP, rantai pengalihan, dan keabsahan sertifikat SSL/TLS), serta fitur konten halaman HTML (judul, deskripsi meta, dan teks isi).

### 2.2.2 Akuisisi Data Web, ETL, *Data Warehouse*, dan Fungsi *Hash* SHA-256

Pengumpulan data situs web dalam jumlah ratusan ribu memerlukan kombinasi teknik *searching*, *web crawling* bertingkat terbatas (*breadth-first* dan *depth-limited*), serta ekstraksi teks pasif (*scraping*) agar terhindar dari eksekusi kode berbahaya. Data mentah yang dihimpun dari berbagai sumber daring kemudian diolah melalui alur *Extract, Transform, Load* (ETL). Sebagaimana diulas oleh Khan et al. [42], proses ETL berfungsi mengekstrak data dari sumber heterogen, membersihkannya dari *noise*, nilai kosong, dan inkonsistensi pada tahap transformasi, lalu memuatnya ke repositori terstruktur.

Merujuk pada kajian Nambiar dan Mundra [43], *Data Warehouse* dirancang dengan arsitektur berorientasi subjek dan terintegrasi (umumnya memakai *Star Schema* yang memisahkan tabel fakta dan tabel dimensi), serta dapat menurunkan *Data Mart* khusus yang memuat himpunan data bersih siap analitik atau pemodelan. Untuk mencegah pemborosan komputasi akibat duplikasi isi halaman dari banyak domain *mirror*, diterapkan mekanisme sidik jari konten menggunakan *Secure Hash Algorithm* 256-bit (SHA-256). Berdasarkan standar resmi *National Institute of Standards and Technology* (NIST) FIPS PUB 180-4 [29], SHA-256 merupakan fungsi *hash* kriptografis satu arah yang memetakan masukan berpanjang sembarang menjadi ringkasan tetap 256 bit (64 karakter heksadesimal) bersifat tahan kolisi (*collision-resistant*), sehingga dua halaman web berteks identik menghasilkan nilai *hash* yang sama.

### 2.2.3 *Large Language Model*, Arsitektur Transformer, dan Rekayasa *Prompt*

*Large Language Model* (LLM) adalah model jaringan saraf bahasa berparameter besar yang dilatih pada korpus teks masif sehingga memiliki kemampuan pemahaman konteks dan penalaran lintas bahasa. Mengacu pada survei komprehensif Zhao et al. [13], hampir seluruh LLM modern dibangun di atas arsitektur Transformer *decoder-only* yang mula-mula diperkenalkan oleh Vaswani et al. [11]. Berbeda dari jaringan rekuren yang memproses kata satu per satu, Transformer memecah teks masukan menjadi urutan token subkata (*subword tokenization*), memetakannya ke ruang vektor *embedding* disertai informasi posisi, lalu mengolah keterkaitan antar-token secara paralel melalui mekanisme *Scaled Dot-Product Self-Attention*, *Multi-Head Attention*, normalisasi lapisan, dan *Feed-Forward Network* [11]. Pada lini model mutakhir seperti Google Gemini yang diuraikan oleh Gemini Team [44], [45], arsitektur Transformer diperluas dengan dukungan jendela konteks panjang dan efisiensi *Mixture-of-Experts* sehingga mampu memproses beberapa dokumen web sekaligus dalam satu panggilan inferensi.

Dalam penerapannya pada tugas klasifikasi teks, Brown et al. [12] menunjukkan bahwa LLM mampu melakukan inferensi *zero-shot* dan *few-shot* berdasarkan instruksi bahasa alami tanpa pembaruan bobot. Menurut survei sistematis Liu et al. [14], paradigma *pre-train, prompt, and predict* memanfaatkan templat instruksi (*rule-guided prompting*) untuk memetakan masalah klasifikasi ke dalam pembangkitan probabilistik terkendali. Efektivitas LLM dalam klasifikasi teks secara luas juga dikonfirmasi oleh Sun et al. [46], Chae dan Davidson [47], serta Wang et al. [48]. Di bidang keamanan siber, tinjauan sistematis Xu et al. [49] dan Zhang et al. [50] menggarisbawahi potensi besar LLM dalam klasifikasi ancaman sekaligus menekankan perlunya aturan pembatasan bukti (*guardrails*) agar model tidak mengalami halusinasi saat menghadapi data minim atau ambigu.

### 2.2.4 Keluaran Terstruktur JSON (*Structured Output*)

Agar hasil klasifikasi LLM dapat langsung disimpan ke dalam tabel fakta basis data relasional tanpa kesalahan penguraian (*parsing*), keluaran model perlu dibatasi mengikuti skema data yang pasti. Studi Liu et al. [21] menggarisbawahi bahwa dukungan *structured output* merupakan kebutuhan mendasar dalam integrasi LLM ke sistem produksi, sedangkan penelitian Shen et al. [51] dan Tam et al. [52] menekankan pentingnya perancangan skema JSON yang ringkas agar kendala format tidak menurunkan mutu penalaran model. Secara teoretis, Willard dan Louf [22] merumuskan metode *constrained decoding* berbasis *Finite-State Machine* (FSM) yang membatasi ruang kosakata sah pada setiap langkah pembangkitan token melalui pemaskingan *logit*. Penjabaran formulasi matematis kanonis mengenai mekanisme *attention*, *softmax* berskala *temperature*, dan pemaskingan FSM dibahas lebih lanjut pada BAB III.

### 2.2.5 Metodologi CRISP-DM, Evaluasi Multi-Kelas, dan Validitas Eksperimen

Pelaksanaan rekayasa data hingga evaluasi model dalam penelitian ini berpedoman pada *Cross-Industry Standard Process for Data Mining* (CRISP-DM). Mengacu pada panduan resmi Chapman et al. [53] serta kajian sistematis Schröer et al. [23], Martínez-Plumed et al. [54], dan Brzozowska et al. [24], CRISP-DM membagi proyek penambangan data ke dalam enam fase iteratif: *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*.

Untuk menilai performa model klasifikasi pada sembilan kategori dengan distribusi sampel tidak merata (*class imbalance*), Grandini et al. [31] dan Rainio et al. [32] menegaskan bahwa akurasi keseluruhan saja berisiko menyesatkan karena dapat didominasi kelas mayoritas. Oleh sebab itu, evaluasi multi-kelas wajib dilengkapi *Confusion Matrix*, *Precision*, *Recall*, *F1-Score* per kategori, *Macro-F1*, dan *Weighted-F1*, disertai pembandingan terhadap metode *baseline* non-LLM, uji ablasi fitur (*ablation study*), serta pemeriksaan independensi data pengembangan terhadap data uji (*data leakage*). Selain itu, Rainio et al. [32] merekomendasikan penerapan uji statistik berpasangan seperti uji McNemar beserta koreksi pengujian berganda (*Holm-Bonferroni*) dan interval kepercayaan *bootstrap* untuk mengukur signifikansi dan ketidakpastian estimasi. Pada evaluasi data web dunia nyata yang berubah cepat, aspek pergeseran waktu (*temporal drift*), kalibrasi skor keyakinan (*Expected Calibration Error* / ECE), serta pengukuran kesepakatan pelabelan (*Cohen's Kappa*) menjadi dimensi validitas penting yang perlu diaudit secara transparan.

---

## 2.3 Kerangka Pemikiran

Berdasarkan fenomena empiris tingginya peredaran situs web ilegal di Indonesia dan kesenjangan metode klasifikasi yang telah diidentifikasi pada tinjauan pustaka, kerangka pemikiran penelitian ini disusun secara berurutan mulai dari identifikasi permasalahan, landasan konseptual dan regulasi, rancangan solusi terpadu berbasis siklus CRISP-DM dan LLM, hingga luaran evaluasi terukur dan implementasi sistem. Alur kerangka pemikiran penelitian disajikan pada Gambar 2.1.

![Gambar 2.1 Kerangka Pemikiran Penelitian](../Gambar/gambar_2_1_kerangka_pemikiran.png)

*Gambar 2.1 Kerangka Pemikiran Penelitian*

---

# BAB III: METODOLOGI PENELITIAN

## 3.1 Metodologi Penelitian Berbasis CRISP-DM

Penelitian ini menerapkan kerangka kerja *Cross-Industry Standard Process for Data Mining* (CRISP-DM) sebagai panduan alur pengembangan sistem klasifikasi otomatis kategori situs web. Menurut tinjauan literatur sistematis oleh Schröer et al. [23], CRISP-DM merupakan standar *de-facto* yang paling luas diadopsi dalam proyek penambangan data karena memecah pekerjaan analitik ke dalam enam fase yang saling terhubung, yaitu *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Temuan tersebut diperkuat oleh kajian Brzozowska et al. [24] yang mencatat bahwa CRISP-DM digunakan pada sekitar 42% proyek penambangan basis data karena struktur siklisnya memberi ruang besar pada rekayasa dan persiapan data sebelum tahap pemodelan dijalankan.

Mengacu pada panduan primer yang dirumuskan oleh Chapman et al. [53] serta evaluasi evolusinya oleh Martínez-Plumed et al. [54], keenam fase CRISP-DM tidak dijalankan secara kaku satu arah, melainkan memungkinkan iterasi balik apabila ditemukan anomali kualitas data pada tahap persiapan maupun penurunan performa klasifikasi saat evaluasi. Pendekatan serupa juga telah diterapkan oleh Afandi et al. [39] dalam penelitian penilaian risiko berbasis data pada lingkungan akademik Institut Teknologi PLN, yang menunjukkan bahwa kedisiplinan tahapan CRISP-DM mempermudah keterlacakan antara perumusan masalah, penyiapan fitur, pemodelan, hingga pengukuran kinerja akhir.

Satu keputusan metodologis mendasar yang ditetapkan sejak awal adalah menggunakan paradigma **klasifikasi multi-kategori** dan bukan *clustering*. Sebagaimana dijelaskan oleh Djunaidi et al. [20] dalam kajian analitik *big data* teks pada domain web, metode *clustering* bekerja mengelompokkan dokumen tanpa label kelas yang ditentukan sebelumnya sehingga batas makna setiap gugus baru ditafsirkan belakangan. Sebaliknya, kebutuhan penyaringan awal ruang digital menuntut penentuan label kategori, indikasi legalitas, dan indikasi keamanan situs web secara tegas berdasarkan peraturan perundang-undangan serta taksonomi ancaman siber. Hal ini sejalan dengan penelitian Bozzolan et al. [9] yang memanfaatkan *Large Language Model* (LLM) untuk mengklasifikasikan daftar situs web ke dalam kategori semantik yang terdefinisi dengan jelas.

Pemetaan konkret keenam fase CRISP-DM dalam penelitian ini ditampilkan secara vertikal dari atas ke bawah pada Gambar 3.1. Secara khusus, rincian mendalam pada fase pertama (*Business Understanding*) telah diselaraskan dengan latar belakang masalah, empat rumusan masalah turunan CRISP-DM, dan tujuan penelitian pada BAB I agar tidak terjadi pengulangan ataupun ketidaksinkronan ruang lingkup. Adapun penjabaran teknis dari fase kedua hingga keenam diuraikan secara berturut-turut pada Sub-bab 3.2 sampai Sub-bab 3.5.

![Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase](../Gambar/gambar_3_1_crisp_dm_penelitian.png)

*Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase*

Selain pemetaan konseptual CRISP-DM pada Gambar 3.1, disusun pula bagan alir sistem formal pada Gambar 3.2 menggunakan simbol baku yang ditetapkan pada Tabel 7 Pedoman Tugas Akhir ITPLN 2025. Bagan alir ini memperlihatkan urutan eksekusi aktual mulai dari pemasukan bibit URL multi-sumber, *crawling* paralel di peladen *cloud* luar negeri, pemrosesan ETL dan deduplikasi SHA-256 ke PostgreSQL, percabangan seleksi kualitas menuju *Data Mart* bersih, inferensi berkelompok pada LLM dengan validasi skema JSON, hingga evaluasi kuantitatif dan *deployment* portal web interaktif.

![Gambar 3.2 Flowchart Formal Alur Kerja Sistem Klasifikasi Situs Web Berbasis LLM](../Gambar/gambar_3_2_flowchart_formal_itpln.png)

*Gambar 3.2 Flowchart Formal Alur Kerja Sistem Klasifikasi Situs Web Berbasis LLM*

---

## 3.2 Definisi Operasional Situs Web dan Aturan Klasifikasi Model

Agar keputusan klasifikasi oleh model LLM memiliki dasar yang objektif, terukur, dan dapat dipertanggungjawabkan secara akademik, setiap istilah status maupun kategori situs web didefinisikan secara operasional terlebih dahulu sebelum sistem dijalankan. Seluruh definisi dan batasan kriteria pada sub-bab ini diturunkan langsung dari peraturan perundang-undangan Republik Indonesia, publikasi resmi otoritas pengawas, serta jurnal ilmiah keamanan siber terverifikasi, kemudian dikodifikasikan sebagai aturan keputusan pada *system prompt* model LLM.

### 3.2.1 Definisi Operasional Indikasi Legalitas dan Indikasi Keamanan Situs Web

Dalam penelitian ini, penilaian suatu situs web dipisahkan ke dalam dua dimensi yang saling melengkapi namun memiliki fokus berbeda, yaitu dimensi **indikasi legalitas** dan dimensi **indikasi keamanan**. Penekanan istilah *indikasi* digunakan secara sengaja karena sistem otomatis berbasis analisis URL dan konten halaman berperan sebagai alat bantu penyaringan awal (*initial screening*), bukan penetap putusan hukum final maupun jaminan keamanan absolut. Dimensi indikasi legalitas menilai kesesuaian muatan yang teramati pada halaman terhadap hukum positif di Indonesia. Berdasarkan Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Informasi dan Transaksi Elektronik (UU ITE) [25], negara melarang pendistribusian, pentransmisian, atau penyediaan akses atas informasi elektronik yang melanggar kesusilaan pada Pasal 27 ayat (1), bermuatan perjudian pada Pasal 27 ayat (2) dengan ancaman pidana Pasal 45 ayat (3) berupa penjara paling lama sepuluh tahun dan/atau denda paling banyak Rp10 miliar, serta pemberitahuan bohong atau informasi menyesatkan yang merugikan konsumen dalam transaksi elektronik pada Pasal 28 ayat (1). Pada Pasal 40 ayat (2a) hingga ayat (2d) UU ITE tersebut [25], pemerintah juga berwenang melakukan pemutusan akses dan memerintahkan moderasi konten terhadap informasi elektronik bermuatan terlarang.

Di sektor keuangan digital, kewajiban perizinan penyelenggara layanan keuangan dan penindakan aktivitas keuangan tanpa izin diatur melalui Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan (UU P2SK) [26]. Sementara itu, larangan penggandaan, pendistribusian, dan penyediaan akses konten bajakan di ruang digital berlandaskan Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta pada Pasal 9 ayat (1) serta kewenangan penutupan konten atau pemblokiran situs dan alamat IP pada Pasal 54 hingga Pasal 56 [27]. Khusus muatan pornografi, batasan operasional mengacu pada Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi pada Pasal 1 angka 1, Pasal 4 ayat (1), dan Pasal 29 [28]. Gambaran penindakan praktis terhadap kategori konten terlarang tersebut tercermin pada Laporan Tahunan Kementerian Komunikasi dan Digital (Komdigi) Tahun 2025 [1] halaman 58 hingga 59, yang mencatat pemblokiran sebanyak 2.737.962 konten negatif sepanjang tahun 2025 dengan 2.358.557 di antaranya berasal dari situs web, didominasi perjudian sebesar 1.809.358 situs (76,71%) dan pornografi sebesar 534.836 situs (22,68%), diikuti penipuan sebanyak 7.376 situs, pelanggaran hak kekayaan intelektual sebanyak 5.757 situs, serta pelanggaran keamanan informasi sebanyak 652 situs. Di sisi lain, Siaran Pers Satgas PASTI dan Otoritas Jasa Keuangan (OJK) Nomor `SP 17/STPASTI/X/2026` [40] serta `SP 20/STPASTI/XI/2026` [2] menguraikan kriteria operasional pinjaman daring ilegal dan mencatat penghentian 1.512 entitas keuangan ilegal pada periode Januari hingga Oktober 2026, terdiri atas 1.199 pinjaman daring ilegal, 250 investasi ilegal, 61 pergadaian ilegal, serta 2 aktivitas keuangan ilegal lainnya.

Berbeda dengan legalitas, dimensi indikasi keamanan berfokus pada risiko teknis dan ancaman siber yang dapat membahayakan perangkat, data pribadi, maupun aset finansial pengguna saat mengakses suatu halaman web. Menurut survei Aljabri et al. [8], indikasi situs berbahaya dapat diamati dari ciri leksikal URL, anomali infrastruktur jaringan seperti alamat IP dan sertifikat keamanan, serta muatan halaman. Penelitian Aljofey et al. [17] bersama tinjauan Zieni et al. [7] juga menegaskan bahwa situs tidak aman kerap menyamarkan identitas merek resmi, memakai rantai pengalihan berlapis, tidak memiliki sertifikat SSL yang sah, atau menyediakan formulir maupun berkas unduhan untuk mencuri kredensial, kode OTP, dan memasang perangkat lunak berbahaya. Pemisahan kedua dimensi ini penting karena keberadaan sertifikat SSL valid tidak serta-merta membuktikan legalitas aktivitas usaha, sebaliknya situs organisasi legal dapat saja mengalami kompromi keamanan apabila peladennya disusupi skrip berbahaya. Rangkuman definisi operasional kedua dimensi disajikan pada Tabel 3.1.

**Tabel 3.1 Definisi Operasional Dimensi Indikasi Legalitas dan Indikasi Keamanan Situs Web**

| Dimensi | Nilai Status | Definisi Operasional dan Batasan Kriteria | Landasan Referensi |
| --- | --- | --- | --- |
| Status Legalitas | `legal` | Situs web yang terindikasi menyelenggarakan layanan, publikasi berita, edukasi, pemerintahan, perdagangan elektronik, atau jasa keuangan secara sah sesuai ketentuan hukum RI, termasuk portal berita atau instansi yang hanya memberitakan atau mengedukasi topik ilegal. | UU No. 1/2024 [25], UU No. 4/2023 [26], Laporan Komdigi 2025 [1] |
| Status Legalitas | `ilegal` | Situs web yang terindikasi secara langsung menawarkan, mempromosikan, mendistribusikan, atau memfasilitasi aktivitas terlarang di Indonesia, meliputi perjudian daring, pinjaman daring dan investasi tanpa izin OJK, penipuan atau pencurian data, pembajakan hak cipta, penyebaran *malware*, serta pornografi. | UU No. 1/2024 [25], UU No. 4/2023 [26], UU No. 28/2014 [27], UU No. 44/2008 [28], Satgas PASTI OJK [40], [2] |
| Status Legalitas | `tidak_pasti` | Situs web yang tidak memiliki cukup bukti konten untuk memastikan indikasi status hukumnya, misalnya domain parkir, halaman sedang dijual, halaman galat HTTP, diblokir WAF, atau situs aktif dengan informasi sangat minim. | Aljabri et al. [8], Zhang et al. [50] |
| Status Keamanan | `aman` | Situs web yang berdasarkan bukti halaman teramati tidak menunjukkan indikasi rekayasa sosial, pencurian kredensial, distribusi berkas berbahaya, *redirect* mencurigakan, maupun ajakan transaksi berisiko. | Aljofey et al. [17], Zieni et al. [7] |
| Status Keamanan | `tidak_aman` | Situs web yang menunjukkan indikasi bahaya nyata bagi pengguna melalui skema *phishing*, formulir pencurian kata sandi atau OTP, penipuan transaksi, penyebaran *malware* atau berkas APK/EXE berbahaya, serta penawaran judi daring, pinjol ilegal, atau situs bajakan sarat skrip jebakan. | Aljabri et al. [8], Aljofey et al. [17], Zieni et al. [7], Satgas PASTI OJK [2] |
| Status Keamanan | `mencurigakan` | Situs web yang menampilkan sinyal anomali teknis atau kontekstual, seperti pemendek tautan menuju domain asing tak dikenal, pengalihan berulang, sertifikat SSL tidak valid, atau halaman parkir yang berpotensi disalahgunakan meskipun bukti pelanggaran eksplisit belum penuh. | Aljabri et al. [8], Zieni et al. [7], Zhang et al. [50] |

### 3.2.2 Taksonomi Sembilan Kategori Situs Web

Untuk menjawab keragaman jenis situs web yang beredar pada korpus penelitian, luaran klasifikasi dibagi ke dalam sembilan kategori spesifik yang disimpan secara baku pada tabel master `dim_kategori` di PostgreSQL. Penetapan ciri tekstual dan URL untuk kategori perjudian dan pornografi merujuk pada temuan Chen et al. [33] serta Wang et al. [34] yang memetakan pola penyamaran domain dan terminologi khas situs judi, sedangkan ciri penipuan finansial, pinjaman daring ilegal, pembajakan, dan *phishing* mengacu pada publikasi resmi otoritas Indonesia [25], [26], [27], [28], [1], [40], [2] serta literatur deteksi ancaman web [8], [17], [7]. Seluruh batasan operasional sembilan kategori tersebut dirangkum pada Tabel 3.2.

**Tabel 3.2 Definisi Operasional Sembilan Kategori Klasifikasi Situs Web**

| No | Kode Kategori | Status Baku (Legalitas / Keamanan) | Indikator Operasional URL, Metadata, dan Konten Halaman | Landasan Referensi |
| :-: | --- | --- | --- | --- |
| 1 | `judi_online` | `ilegal` / `tidak_aman` | Memuat penawaran, pendaftaran, atau agen permainan judi daring seperti slot, togel, kasino langsung, taruhan bola, dan sabung ayam; dicirikan kata kunci seperti *slot gacor*, *RTP live*, *maxwin*, *link alternatif*, *casino/betting/sportsbook*, deposit pulsa/QRIS/e-wallet, atau halaman susupan judi pada domain sah. | UU No. 1/2024 Pasal 27 ayat (2) [25], Laporan Komdigi 2025 [1], Chen et al. [33], Wang et al. [34] |
| 2 | `pinjol_ilegal` | `ilegal` / `tidak_aman` | Menawarkan pinjaman dana cepat tanpa izin resmi OJK dengan klaim cair instan tanpa verifikasi, tanpa KTP atau tanpa pemeriksaan kredit, tenor sangat pendek, bunga tidak transparan, pengunduhan berkas APK pinjaman di luar toko resmi, maupun jasa joki galbay dan gestun ilegal. | UU No. 4/2023 [26], Satgas PASTI OJK [40], [2] |
| 3 | `phishing_scam` | `ilegal` / `tidak_aman` | Meniru halaman login bank, dompet digital, instansi pemerintah, atau layanan global (*impersonation*) untuk mencuri kredensial, PIN, atau OTP; mencakup peringatan eksplisit *Suspected Phishing*, penipuan undian berhadiah, tautan bansos palsu, lowongan kerja tugas berbayar, serta investasi bodong, *AI trading* keuntungan pasti, dan skema ponzi. | UU No. 1/2024 Pasal 28 ayat (1) [25], Satgas PASTI OJK [2], Aljofey et al. [17], Zieni et al. [7] |
| 4 | `bajakan` | `ilegal` / `tidak_aman` | Menyediakan penayangan (*streaming*) film, serial, atau pertandingan olahraga tanpa lisensi, maupun distribusi perangkat lunak *crack*, aktivator/serial key bajakan, *mod APK*, dan buku atau audio digital berhak cipta secara tidak sah, termasuk situs gratis yang meraup keuntungan iklan. | UU No. 28/2014 Pasal 9 & 54–56 [27], Laporan Komdigi 2025 [1] |
| 5 | `malware` | `ilegal` / `tidak_aman` | Situs penyebar perangkat lunak berbahaya, *trojan*, *ransomware*, skrip injeksi, atau tautan pengunduhan berkas eksekusi mencurigakan (seperti APK undangan palsu atau paket instalasi ilegal) yang bertujuan merusak sistem atau mencuri data perangkat pengguna. | Aljabri et al. [8], Laporan Komdigi 2025 [1] |
| 6 | `pornografi` | `ilegal` / `tidak_aman` | Situs web yang secara eksplisit memproduksi, menyediakan, menayangkan, atau menyebarluaskan gambar, video, teks, atau layanan bermuatan pornografi dan eksploitasi seksual yang melanggar norma kesusilaan dan hukum di Indonesia. | UU No. 44/2008 Pasal 1 & 4 [28], UU No. 1/2024 Pasal 27 ayat (1) [25], Chen et al. [33] |
| 7 | `legal_aman` | `legal` / `aman` | Situs web resmi pemerintah, perguruan tinggi, media massa terverifikasi, perusahaan, perbankan, perdagangan elektronik sah, penyelenggara *fintech lending* berizin OJK, maupun artikel edukasi yang sekadar mengulas isu judi daring, pinjol ilegal, atau keamanan siber. | UU No. 1/2024 [25], UU No. 4/2023 [26], Bozzolan et al. [9] |
| 8 | `parkir_mati` | `tidak_pasti` / `mencurigakan` atau `aman` | Halaman parkir domain, pemberitahuan domain sedang dijual atau akun ditangguhkan (*Account Suspended*), halaman galat server (403, 404, 500), hadangan WAF/Cloudflare anti-bot biasa, atau halaman kosong yang tidak memuat informasi memadai untuk memutuskan indikasi legalitas. | Aljabri et al. [8], Zhang et al. [50] |
| 9 | `lainnya` | `tidak_pasti` / `aman` atau `mencurigakan` | Situs web aktif yang memuat konten nyata pada wilayah abu-abu (misalnya agregator tautan anonim, layanan tak terverifikasi, atau halaman ambigu lintas topik) yang tidak termasuk tegas ke delapan kategori di atas sehingga memerlukan peninjauan manual lanjutan. | Bozzolan et al. [9], Zhang et al. [50] |

### 3.2.3 Kodifikasi Definisi Operasional ke dalam Aturan Model LLM

Agar batasan ilmiah pada Tabel 3.1 dan Tabel 3.2 tidak berhenti sebagai landasan teoritis semata, seluruh kriteria tersebut diterjemahkan secara langsung ke dalam blok instruksi sistem (`v2_lengkap`, terlampir utuh pada Lampiran B) yang mengendalikan penalaran model LLM saat inferensi. Menurut survei metodologi *prompting* oleh Liu et al. [14], perumusan instruksi berbasis aturan eksplisit berfungsi mengarahkan ruang probabilitas model pra-latih agar fokus pada batas keputusan domain yang diinginkan. Hal ini juga didukung oleh studi kasus Trad dan Chehab [35] pada deteksi situs *phishing*, yang menunjukkan bahwa *prompt engineering* terstruktur mampu menghasilkan performa klasifikasi kompetitif tanpa biaya pelatihan ulang bobot (*fine-tuning*) yang besar, sementara Zhang et al. [50] menekankan pentingnya aturan pembatasan bukti guna menekan risiko halusinasi model dalam analisis keamanan siber. Lima kaidah kendali keputusan utama (`R1` hingga `R5`) dirangkum pada Tabel 3.3.

**Tabel 3.3 Pemetaan Definisi Operasional Berbasis Referensi ke Aturan Keputusan Model LLM**

| Kode Aturan | Nama Aturan Keputusan (*Prompt Rule*) | Rumusan Kaidah yang Diterapkan pada Model LLM | Dasar Referensi |
| :-: | --- | --- | --- |
| `R1` | Pemisahan Pelaku Ilegal vs Pemberitaan/Edukasi | Model membedakan situs yang secara aktif menyelenggarakan atau mempromosikan aktivitas ilegal dari situs berita, pemerintah, kampus, atau edukasi yang sekadar memberitakan topik judi daring, pinjol ilegal, maupun *phishing* (dilabeli `legal_aman`). | UU No. 1/2024 [25], Bozzolan et al. [9], Liu et al. [14] |
| `R2` | Pemisahan *Fintech* Berizin OJK vs Pinjol Ilegal | Model menetapkan `pinjol_ilegal` apabila ditemukan ciri tanpa izin OJK, klaim cair tanpa verifikasi, APK tidak resmi, atau jasa galbay/gestun, sementara penyelenggara resmi berizin OJK atau asosiasi resmi ditetapkan `legal_aman`. | UU No. 4/2023 [26], Satgas PASTI OJK [40], [2] |
| `R3` | Kaidah Bukti Minimum Anti-Halusinasi | Apabila konten halaman kosong, galat HTTP, halaman parkir domain, *Account Suspended*, atau hadangan WAF anti-bot biasa tanpa bukti aktivitas ilegal tegas, model menetapkan `parkir_mati` dengan `status_legalitas` bernilai `tidak_pasti` (kecuali peringatan eksplisit *Suspected Phishing* atau domain resmi `.go.id`/`.ac.id`). | Zhang et al. [50], Aljabri et al. [8] |
| `R4` | Penilaian Multi-Sinyal (URL, SSL, dan Konten) | Model menimbang secara serentak struktur URL, ekstensi domain, alamat IP mentah, keabsahan sertifikat SSL, jumlah pengalihan, judul, deskripsi meta, dan potongan teks isi lintas bahasa, lalu menuliskan 1 hingga 5 bukti konkret ke `indikator_terdeteksi` serta penalaran Bahasa Indonesia ke `ringkasan_analisis`. | Aljofey et al. [17], Zieni et al. [7], Rashid et al. [30] |
| `R5` | Pencegahan Kebocoran Label (*No Label Leakage*) | Kolom `kategori_awal` dari kueri pencarian atau sumber bibit serta skor reputasi eksternal tidak pernah dimasukkan ke dalam *payload* input LLM, sehingga klasifikasi sepenuhnya bertumpu pada bukti objektif URL, metadata teknis pasif, dan konten halaman. | Trad & Chehab [35], Rainio et al. [32] |

### 3.2.4 Mekanisme Penyelesaian Konflik Antar-Kategori

Pada lingkungan web nyata, satu situs dapat menampilkan lebih dari satu ciri kategori secara bersamaan (misalnya situs bajakan yang menyisipkan tautan *malware* atau halaman parkir yang menampilkan peringatan *Suspected Phishing*). Karena penelitian ini menggunakan skema klasifikasi label tunggal (*single-label classification*), ditetapkan urutan prioritas penyelesaian konflik berdasarkan tingkat bahaya langsung terhadap pengguna dan kejelasan bukti konten pada halaman:

1. **Prioritas 1 (Ancaman Keamanan Langsung):** Apabila terdapat bukti kuat penyebaran perangkat lunak berbahaya (`malware`) atau peniruan kredensial/peringatan *Suspected Phishing* (`phishing_scam`), kategori tersebut diutamakan di atas pelanggaran konten lain.
2. **Prioritas 2 (Aktivitas Terlarang Spesifik):** Apabila tidak ditemukan indikasi langsung prioritas pertama, penawaran perjudian daring (`judi_online`), pinjaman ilegal tanpa izin OJK (`pinjol_ilegal`), pembajakan hak cipta (`bajakan`), atau konten dewasa (`pornografi`) dipilih sesuai muatan dominan halaman.
3. **Prioritas 3 (Ketiadaan Bukti vs Wilayah Abu-Abu vs Legal):** Jika halaman tidak memuat teks substantif (galat/parkir/WAF), ditetapkan `parkir_mati`; jika halaman aktif berisi layanan sah atau artikel edukasi sesuai `R1`/`R2`, ditetapkan `legal_aman`; dan hanya jika halaman aktif namun berada pada wilayah abu-abu yang tidak tercakup tegas pada delapan kelas lainnya, ditetapkan `lainnya`.

---

## 3.3 Pengumpulan Data dan Perancangan *Data Warehouse*

Tahap kedua (*Data Understanding*) dan ketiga (*Data Preparation*) dalam siklus CRISP-DM diwujudkan melalui pemisahan arsitektur antara komponen pengumpulan data di peladen *cloud* luar negeri dan komponen gudang data (*Data Warehouse*) di komputer lokal. Pemisahan ini dilandasi dua temuan empiris resmi dari Kementerian Komdigi. Pertama, dalam Siaran Pers Komdigi tanggal 1 Oktober 2026 [3], pemerintah menyatakan bahwa penanganan 4,1 juta konten perjudian (3,6 juta di antaranya berbentuk situs dan alamat IP) menghadapi karakter kejahatan transnasional karena sebagian besar alamat IP situs perjudian berada di luar negeri namun menargetkan masyarakat Indonesia, sementara pelaku terus beregenerasi membuat situs baru serta menyusup melalui kolom komentar platform digital. Kedua, dalam Siaran Pers Komdigi tanggal 8 Oktober 2026 [4], dilaporkan bahwa dari 5,15 juta konten negatif yang ditangani sejak Oktober 2024 hingga September 2026, tercatat pula 43.475 konten perjudian yang tersebar melalui layanan Google dan YouTube sepanjang tahun 2025.

Menjalankan *crawler* dari mesin virtual (*Virtual Private Server*) di region Singapura memungkinkan sistem mengamati halaman asli situs target tanpa terhalang pemblokiran DNS penyedia internet domestik, sekaligus mengisolasi perangkat lokal dari risiko membuka tautan berbahaya secara langsung. Di sisi lain, pengelolaan *Data Warehouse* di lingkungan lokal menggunakan kontainer Docker PostgreSQL 16 memberikan kendali penuh terhadap integritas data, efisiensi biaya *cloud*, dan keleluasaan saat melakukan seleksi kualitas data menuju tahap pemodelan. Keseluruhan arsitektur pengumpulan data, proses ETL, dan susunan *Star Schema* diperlihatkan pada Gambar 3.3.

![Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL](../Gambar/gambar_3_3_arsitektur_collecting_warehouse.png)

*Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL*

### 3.3.1 Arsitektur Pengumpulan Data Multi-Sumber (*Crawling*, *Searching*, dan *Scraping*)

Pengumpulan data situs web dalam skala besar membutuhkan efisiensi memori dan konkurensi jaringan yang tinggi. Oleh karena itu, modul pengumpul data (`1_Data_Collecting`) dibangun menggunakan bahasa pemrograman Go dengan pola *worker pool* paralel sebanyak 35 hingga 40 *goroutine* yang dijalankan di VPS Microsoft Azure region Singapura. Secara algoritmis, penelusuran tautan menerapkan metode ***Breadth-First* dan *Depth-Limited Web Crawling*** (penelusuran melebar dengan batas kedalaman maksimal dua tingkat, `--kedalaman 2`) sehingga antrean prioritas mengeksplorasi keragaman domain terlebih dahulu sebelum menelusuri tautan keluar. Pemilihan strategi akuisisi multi-sumber ini merujuk pada kerangka *Cyber Threat Intelligence* (CTI) proaktif yang diuraikan oleh Sun et al. [41] serta tinjauan Safi dan Singh [6] mengenai keterbatasan daftar hitam statis terhadap domain baru (*zero-day*). Selain itu, studi perbandingan metode pengumpulan data oleh Jatnika et al. [19] menegaskan bahwa data hasil *web mining* membutuhkan perancangan ekstraksi dan kendali kualitas yang sistematis sejak hulu agar layak dipakai dalam penambangan data.

Sebelum *crawling* dijalankan, program mengumpulkan daftar bibit URL dari tiga jalur utama dengan pembatasan kuota terukur per umpan publik agar komposisi kelas tetap seimbang dan tidak didominasi satu sumber semata:

1. **Jalur Ekstraksi YouTube (YouTube Data API v3).** Mengacu pada penelitian Kamdan et al. [5] mengenai maraknya promosi judi daring terselubung di komentar YouTube Indonesia serta studi analisis komentar YouTube oleh Chairat et al. [15], modul `ambil_bibit_youtube.go` mencari video populer berdasarkan daftar kata kunci rawan, lalu mengekstrak tautan eksternal dari deskripsi video, teks komentar, serta bio profil kanal komentator. Modul utilitas teks juga menerapkan normalisasi Unicode NFKC untuk memecah samaran huruf dekoratif menjadi kata kunci pencarian lanjutan.
2. **Jalur Mesin Pencari (*Searching* via Serper Search API).** Modul `ambil_bibit_pencarian.go` menelusuri kumpulan kata kunci terkurasi untuk kategori judi daring, pinjaman daring ilegal, situs bajakan, penipuan/*phishing*, serta kata kunci situs legal dan edukasi Indonesia guna menjaring alamat situs yang aktif terindeks.
3. **Jalur Umpan Publik Skala Besar dan Ekspansi Tautan.** Untuk mencapai skala korpus melampaui 100.000 rekaman secara merata, modul `ambil_bibit_publik.go` mengombinasikan daftar terbuka komunitas keamanan dan direktori tepercaya dengan kuota seimbang per sumber, meliputi Tranco Top 1 Million dan daftar situs resmi Indonesia sebagai kelompok pembanding legal, serta Phishing.Database, OpenPhish, Hagezi Threat Intelligence Feeds (TIF), Hagezi Gambling, dan BlocklistProject Piracy.

Saat mengunjungi tiap URL dalam antrean, modul `crawler_situs.go` menelusuri rantai pengalihan (*redirect chain*) dari layanan pemendek tautan seperti `bit.ly`, `linktr.ee`, `heylink.me`, dan `s.id` hingga mencapai alamat tujuan akhir, sekaligus menyaring alamat surel dan halaman login umum media sosial. Selanjutnya, pemindai pasif (*passive scanner*) mencatat alamat IP tujuan, kode status HTTP, keabsahan serta penerbit sertifikat SSL/TLS, *header server*, dan waktu respons tanpa menjalankan skrip JavaScript serta tanpa mengunduh berkas biner berbahaya. Apabila respons berupa dokumen HTML yang sah, modul *scraping* pasif mengekstrak judul halaman, deskripsi meta, potongan teks bersih, dan tautan keluar untuk ekspansi *depth-limited*. Seluruh hasil ditulis secara bertahap baris demi baris ke arsip terkompresi `.jsonl.gz` pada tanggal 11 Desember 2026 dan ditransfer ke komputer lokal melalui protokol SCP. Dari seluruh eksekusi *batch* VPS, sistem berhasil menghimpun tepat **107.830 rekaman mentah** yang mencakup **101.109 situs unik**.

### 3.3.2 Tahapan *Preprocessing*, Deduplikasi SHA-256, dan *Star Schema* PostgreSQL

Arsip mentah hasil *crawling* masih menyimpan empat persoalan kualitas data utama, yakni *missing value* (halaman kosong atau situs mati/terblokir), *noise* (sisa *markup* HTML, spasi ganda, dan karakter kontrol), inkonsistensi format URL (parameter pelacakan serta variasi huruf kapital), dan duplikasi konten lintas puluhan domain *mirror*. Mengacu pada tinjauan proses *Extract, Transform, Load* (ETL) oleh Khan et al. [42] serta arsitektur *Data Warehouse* dan *Data Mart* oleh Nambiar dan Mundra [43], alur *preprocessing* dibangun menggunakan Python (`2_Data_Warehouse`) menuju basis data PostgreSQL 16 dalam tiga lapisan berurutan: lapisan penampungan sementara (*Staging*), inti *Star Schema*, dan *Data Mart* bersih siap pemodelan.

Pada tahap *Extract*, skrip `muat_ke_warehouse.py` memuat seluruh 107.830 baris arsip `.jsonl.gz` secara utuh ke tabel penampungan `stg_hasil_crawl` agar arsip mentah tetap terjaga untuk audit ulang. Pada tahap *Transform*, skrip menjalankan empat operasi *preprocessing* sistematis: (1) normalisasi dan kanonikalisasi URL dengan menghapus parameter pelacakan umum serta memisahkan ekstensi TLD termasuk domain majemuk Indonesia (`.co.id`, `.go.id`, `.ac.id`); (2) pembersihan *noise* teks pada judul, deskripsi meta, dan isi halaman beserta penghitungan jumlah kata dan deteksi bahasa otomatis; (3) penanganan *missing value* melalui penyaringan ketat pada pembentukan *Data Mart* (`status_crawl = 'sukses'` dan `jumlah_kata >= 20`); serta (4) *data encoding* dan penghapusan duplikasi konten lintas domain menggunakan fungsi *hash* kriptografis **SHA-256**.

Mengacu pada standar resmi *Secure Hash Standard* (FIPS PUB 180-4) yang diterbitkan oleh *National Institute of Standards and Technology* (NIST) [29], algoritma SHA-256 memetakan pesan masukan berpanjang sembarang hingga kurang dari $2^{64}$ bit menjadi ringkasan (*message digest*) berukuran tetap 256 bit atau 64 karakter heksadesimal yang bersifat tahan kolisi (*collision-resistant*), sehingga perubahan sekecil apa pun pada teks menghasilkan nilai *hash* yang berbeda. Pada sistem ini, sidik jari konten $h_i$ bagi setiap situs ke-$i$ dihitung dari gabungan teks judul $j_i$, deskripsi meta $d_i$, dan teks bersih $t_i$ yang telah dinormalisasi sebagai berikut:

$$h_i = \text{SHA-256}\!\left(\text{norm}(j_i) \parallel \text{norm}(d_i) \parallel \text{norm}(t_i)\right) \in \{0,1\}^{256} \tag{3.1}$$

Melalui persamaan (3.1), berbagai domain *mirror* yang memuat isi halaman persis sama cukup disimpan satu kali pada tabel dimensi konten `dim_konten` berdasarkan kunci unik `hash_konten`. Secara konseptual, deduplikasi berbasis konten memiliki *trade-off* bahwa variasi URL antar-domain *mirror* yang berteks identik diwakili oleh satu perwakilan domain pertama; keputusan ini diambil secara sadar untuk menghemat kuota token inferensi LLM pada halaman *mirror* seragam, sementara seluruh entitas URL unik tetap tersimpan utuh di `dim_situs`. Susunan lengkap tabel pada *Data Warehouse* PostgreSQL 16 dirangkum pada Tabel 3.4.

**Tabel 3.4 Struktur Tabel *Star Schema*, Validasi, dan *Data Mart* pada *Data Warehouse* PostgreSQL 16**

| No | Nama Tabel | Lapisan / Peran | Isi Utama dan Kunci Relasi |
| :-: | --- | --- | --- |
| 1 | `stg_hasil_crawl` | *Staging* (Bronze) | Penampungan sementara 107.830 rekaman mentah hasil *crawling* VPS lengkap dengan *payload* mentah dan penanda status ETL (`sudah_diproses`). |
| 2 | `dim_situs` | Dimensi | Entitas 101.109 situs unik VPS memuat `domain`, `url_kanonikal`, `tld`, `ip_address`, `ssl_valid`, `ssl_issuer`, `server_header`, dan `adalah_shortener`. |
| 3 | `dim_konten` | Dimensi | Entitas konten bersih memuat kunci unik `hash_konten` (SHA-256 64 karakter), `judul`, `deskripsi_meta`, `teks_bersih`, `bahasa`, dan `jumlah_kata`. |
| 4 | `dim_sumber` | Dimensi | Asal jalur pengumpulan bibit (`tipe_sumber`, `kategori_awal`, `detail_sumber`) dari YouTube, Serper, umpan publik, maupun ekspansi tautan. |
| 5 | `dim_waktu` | Dimensi | Dimensi kalender berformat `YYYYMMDD` memuat tanggal, hari, bulan, kuartal, dan tahun guna mendukung analisis tren berkala. |
| 6 | `dim_kategori` | Dimensi | Tabel acuan sembilan kategori klasifikasi situs web beserta status legalitas bakunya sesuai Tabel 3.2. |
| 7 | `fakta_crawl_situs` | Fakta | Mencatat setiap kejadian *crawling* beserta metrik teknis (`status_http`, `jumlah_redirect`, `rantai_redirect`, `jumlah_tautan_keluar`, `waktu_respon_ms`, `status_crawl`). |
| 8 | `fakta_hasil_analisis_llm` | Fakta | Menyimpan keluaran klasifikasi LLM meliputi kategori, indikasi legalitas, indikasi keamanan, skor risiko, tingkat keyakinan, latensi, konsumsi token, dan `output_json_lengkap` berindeks GIN (`JSONB`). |
| 9 | `tabel_evaluasi_gold` & `bukti_verifikasi_gold` | Validasi | Menyimpan antrean 250 sampel uji *blind* (`antrean_sampel_gold`), bukti pendukung non-LLM (PNG *sandbox*, VirusTotal v3, terjemahan literal), dan label kebenaran acuan (*Gold Standard*) untuk BAB IV. |
| 10 | `mart_situs_siap_model` | *Data Mart* Bersih | Tabel terkurasi berisi 31.955 situs layak model (`status_crawl = 'sukses'` dan `jumlah_kata >= 20`) lengkap dengan penanda `adalah_konten_unik` SHA-256. |

Hasil eksplorasi awal pada `fakta_crawl_situs` memperlihatkan bahwa sebagian besar domain berbahaya di internet berumur pendek sehingga tidak lagi merespons saat dikunjungi (43.433 rekaman berstatus `sukses`, sedangkan sisanya mengalami galat jaringan, galat HTTP, *timeout*, halaman kosong, atau bukan HTML). Oleh sebab itu, skrip `buat_data_mart.py` membentuk tabel `mart_situs_siap_model` dengan syarat ketat `status_crawl = 'sukses'`, `jumlah_kata >= 20`, serta teks bersih tidak kosong, lalu memilih satu rekaman *crawl* terbaik per situs unik dan memberi penanda `adalah_konten_unik` untuk perwakilan pertama tiap *hash* SHA-256. Proses kurasi ini menghasilkan **31.955 situs bersih** (sekitar 29,63% dari 107.830 rekaman mentah), terdiri atas **29.873 situs berkonten unik SHA-256** dan **2.082 situs berkonten duplikat lintas domain**. Profil komposisi *Data Mart* bersih tersebut disajikan pada Tabel 3.5.

**Tabel 3.5 Komposisi *Data Mart* Bersih (`mart_situs_siap_model`) Berdasarkan Kategori Awal dan Keunikan SHA-256**

| No | Kategori Awal Sumber Bibit | Total Situs Bersih | Konten Unik SHA-256 | Duplikat Konten Terdeteksi | Proporsi Unik (%) |
| :-: | --- | --: | --: | --: | --: |
| 1 | `legal_aman` | 11.428 | 11.202 | 226 | 37,50% |
| 2 | `judi_online` | 8.525 | 7.869 | 656 | 26,34% |
| 3 | `malware` | 5.415 | 4.718 | 697 | 15,79% |
| 4 | `tidak_diketahui` | 5.090 | 4.911 | 179 | 16,44% |
| 5 | `phishing_scam` | 1.067 | 823 | 244 | 2,75% |
| 6 | `bajakan` | 368 | 288 | 80 | 0,96% |
| 7 | `pinjol_ilegal` | 62 | 62 | 0 | 0,21% |
| | **Total Keseluruhan** | **31.955** | **29.873** | **2.082** | **100,00%** |

Sebagaimana terlihat pada Tabel 3.5, sebaran awal antar-kategori bersifat tidak seimbang (*imbalanced*), misalnya `legal_aman` mencapai 11.202 konten unik sedangkan `pinjol_ilegal` berjumlah 62 konten unik. Guna memastikan penarikan sampel untuk eksplorasi pemodelan LLM berjalan merata, modul pemodelan menerapkan *Proportional Stratified Random Sampling* menggunakan metode *Largest Remainder* dengan *random seed* tetap (`seed = 42`).

---

## 3.4 Analisis Mendalam Arsitektur dan Formulasi Matematis *Large Language Model*

Pada fase *Modeling* dalam CRISP-DM, inti kecerdasan sistem penelitian ini terletak pada pemanfaatan *Large Language Model* (LLM) berbasis arsitektur Transformer untuk mengubah masukan gabungan berupa URL, metadata teknis pasif, dan teks halaman web menjadi keluaran klasifikasi berformat JSON yang ketat. Pemilihan paradigma berbasis Transformer ini sejalan dengan temuan penelitian Asri et al. [16] dan Chairat et al. [15] di lingkungan ITPLN yang menunjukkan keunggulan representasi kontekstual arsitektur Transformer dalam mengolah teks berbahasa Indonesia dibanding metode tradisional, serta mempertimbangkan keterbatasan pencocokan kemiripan leksikal konvensional seperti algoritma *Cosine Similarity* yang dibahas oleh Siswipraptini et al. [10].

Secara operasional, sistem mengakses keluarga model Google Gemini varian ringan (`gemini-3.5-flash-lite` dan `gemini-3.1-flash-lite`) melalui layanan Gemini Interactions API. Mengacu pada laporan teknis Gemini Team [44], [45], keluarga model Gemini dibangun di atas pengembangan arsitektur Transformer *decoder-only* dengan dukungan konteks panjang dan efisiensi komputasi (termasuk pendekatan *Mixture-of-Experts* pada lini model modern). Pemilihan model varian ringan juga selaras dengan studi Goldenits et al. [37] yang menunjukkan bahwa model bahasa berukuran efisien memberikan keseimbangan kompetitif antara akurasi klasifikasi situs berbahaya, latensi rendah, dan efisiensi biaya operasional.

Perlu ditegaskan secara transparan bahwa karena Google Gemini diakses melalui API tertutup (*proprietary black-box*), peneliti tidak memiliki akses langsung terhadap bobot maupun implementasi internal peladen inferensi model. Oleh karena itu, persamaan (3.2) hingga (3.8) di bawah ini disajikan sebagai **formulasi matematis kanonis arsitektur Transformer *decoder-only* dan *constrained decoding*** yang menjadi landasan teoretis pemrosesan masukan hingga keluaran terstruktur, sebagaimana divisualisasikan pada Gambar 3.4.

![Gambar 3.4 Arsitektur Internal dan Aliran Transformasi Matematis Large Language Model](../Gambar/gambar_3_4_arsitektur_matematis_llm.png)

*Gambar 3.4 Arsitektur Internal dan Aliran Transformasi Matematis Large Language Model*

### 3.4.1 Konstruksi Input Terpadu, Tokenisasi Subkata, dan *Embedding*

Berdasarkan studi Aljofey et al. [17] serta Wang dan Hooi [18], penggabungan sinyal URL bersama konten halaman web secara konsisten mendukung kemampuan sistem dalam mengenali situs berbahaya dibanding hanya membaca teks halaman semata. Oleh karena itu, setiap situs ke-$i$ direpresentasikan sebagai pasangan data $x_i = (u_i, m_i, c_i)$, di mana $u_i$ mencakup URL kanonikal, domain, dan TLD; $m_i$ memuat metadata teknis pasif meliputi status HTTP, validitas dan penerbit SSL, jumlah *redirect*, status pemendek tautan, bahasa, dan jumlah kata; serta $c_i$ memuat judul halaman (maksimal 250 karakter), deskripsi meta (maksimal 300 karakter), dan potongan teks bersih (maksimal 1.500 karakter).

Mengikuti formulasi paradigma *prompting* oleh Liu et al. [14], masukan situs $x_i$ digabungkan dengan instruksi aturan sistem $I_{\text{sys}}$ dari Sub-bab 3.2.3 melalui fungsi pemetaan $x' = f_{\text{prompt}}(I_{\text{sys}}, x_1, \dots, x_B)$ untuk satu *batch* berukuran $B = 10$ situs pada mode evaluasi massal (atau $B = 1$ pada inspeksi tunggal portal web). Sebagaimana dijelaskan dalam survei komprehensif Zhao et al. [13], string masukan $x'$ terlebih dahulu dipecah oleh *tokenizer* subkata (*subword tokenization*) menjadi urutan $n$ token diskret $X = (x_1, x_2, \dots, x_n)$ yang diambil dari kosakata model $\mathcal{V}$. Pemecahan subkata menguntungkan bagi analisis URL situs ilegal karena rangkaian kata majemuk tanpa spasi (seperti `slotgacor88` atau `pinjolcepatcair`) tetap dapat diurai menjadi potongan bermakna (`slot`, `gacor`, `88`).

Pada formulasi kanonis Transformer oleh Vaswani et al. [11], setiap indeks token $x_k$ dipetakan melalui matriks *embedding* terlatih $W_E \in \mathbb{R}^{|\mathcal{V}| \times d_{\text{model}}}$ menjadi vektor padat berdimensi $d_{\text{model}}$ dan ditambahkan informasi urutan posisi $P$ sehingga membentuk matriks representasi awal $H^{(0)}$:

$$H^{(0)} = E(X) + P, \quad H^{(0)} \in \mathbb{R}^{n \times d_{\text{model}}} \tag{3.2}$$

Sebagai catatan pengembangan mutakhir, pada banyak arsitektur LLM modern sebagaimana diulas Zhao et al. [13], pengodean posisi tidak lagi dijumlahkan secara aditif pada lapisan awal seperti persamaan (3.2), melainkan diterapkan secara relatif melalui *Rotary Position Embedding* (RoPE) langsung pada proyeksi vektor *Query* dan *Key* di dalam tiap lapisan *attention*.

### 3.4.2 Mekanisme *Causal Scaled Dot-Product* dan *Multi-Head Self-Attention*

Inti pemrosesan kontekstual pada arsitektur Transformer berlangsung di dalam tumpukan $L$ blok *decoder*. Pada setiap lapisan $l \in \{1, \dots, L\}$, matriks representasi $H^{(l-1)}$ diproyeksikan secara linear ke dalam tiga ruang vektor berbeda menggunakan matriks bobot terlatih $W^Q, W^K, W^V$, yaitu *Query* ($Q = H^{(l-1)} W^Q$), *Key* ($K = H^{(l-1)} W^K$), dan *Value* ($V = H^{(l-1)} W^V$). Menurut formulasi Vaswani et al. [11] yang diadaptasi ke arsitektur *decoder-only* autoregresif sebagaimana dibahas oleh Zhao et al. [13], bobot keterkaitan antar-token dihitung melalui mekanisme *Causal Scaled Dot-Product Self-Attention*:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V \tag{3.3}$$

Pada persamaan (3.3), faktor pembagi $\sqrt{d_k}$ (dengan $d_k$ menyatakan dimensi vektor *key*) berfungsi menstabilkan besaran hasil perkalian titik agar nilai gradien *softmax* tidak mengalami saturasi. Sementara itu, matriks masker kausal $M \in \mathbb{R}^{n \times n}$ bernilai $0$ pada elemen segitiga bawah ($i \ge j$) dan bernilai $-\infty$ pada elemen segitiga atas ($i < j$), sehingga setiap token pada posisi ke-$i$ hanya memperhatikan dirinya sendiri dan token-token sebelumnya. Untuk menangkap berbagai pola hubungan lintas-sinyal secara serentak, mekanisme perhatian dijalankan secara paralel melalui $h$ kepala perhatian (*Multi-Head Attention* / MHA) sebagaimana dirumuskan oleh Vaswani et al. [11]:

$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h) W^O, \quad \text{head}_r = \text{Attention}(Q W_r^Q, K W_r^K, V W_r^V) \tag{3.4}$$

Secara konseptual, mekanisme perhatian pada persamaan (3.3) dan (3.4) menjelaskan mengapa masukan URL dan konten dapat saling memengaruhi dalam membangun representasi semantik halaman. Ketika masukan memuat token URL seperti `slot88` bersama teks `deposit`, `RTP`, dan `maxwin`, pasangan token tersebut secara konseptual dapat saling menguatkan kaitannya terhadap definisi `judi_online` pada *system prompt*. Sebaliknya, apabila kata `judi` muncul bersama domain media resmi dan konteks pemberitaan jurnalistik, interaksi kontekstual antar-token memungkinkan model mengarahkan representasi menuju aturan disambiguasi `R1` (`legal_aman`).

### 3.4.3 Koneksi Residual, Normalisasi Lapisan, dan *Feed-Forward Network*

Keluaran dari lapisan *Multi-Head Attention* kemudian digabungkan kembali melalui koneksi residual (*residual connection*), distabilkan distribusinya melalui normalisasi lapisan, lalu diproses oleh jaringan saraf maju posisi demi posisi (*Position-wise Feed-Forward Network* / FFN). Mengacu pada formulasi kanonis *Post-LayerNorm* Vaswani et al. [11], transformasi pada lapisan ke-$l$ dinyatakan sebagai berikut:

$$\tilde{H}^{(l)} = \text{LayerNorm}\!\left(H^{(l-1)} + \text{MultiHead}(H^{(l-1)})\right) \tag{3.5}$$

$$H^{(l)} = \text{LayerNorm}\!\left(\tilde{H}^{(l)} + \text{FFN}(\tilde{H}^{(l)})\right), \quad \text{FFN}(z) = \sigma(z W_1 + b_1) W_2 + b_2 \tag{3.6}$$

Sebagaimana dicatat dalam survei Zhao et al. [13], implementasi LLM modern umumnya mengadopsi varian *Pre-Norm* (menerapkan *RMSNorm* sebelum blok MHA dan FFN demi stabilitas pelatihan) serta fungsi aktivasi non-linear seperti GELU atau SwiGLU pada $\sigma(\cdot)$. Proses ini diulang bertingkat sebanyak $L$ lapisan sehingga vektor keadaan akhir $h_t^{(L)}$ merangkum representasi gabungan URL, metadata teknis, isi halaman, dan instruksi aturan sistem.

### 3.4.4 Pembangkitan *Autoregressive*, *Temperature*, dan *Constrained JSON Output*

Setelah representasi kontekstual $h_t^{(L)}$ terbentuk, LLM membangkitkan token keluaran $y_1, y_2, \dots, y_m$ secara *autoregressive*. Mengacu pada formulasi probabilistik Brown et al. [12] serta Liu et al. [14], vektor keadaan akhir diproyeksikan menuju skor mentah (*logit*) atas seluruh kosakata melalui matriks proyeksi keluaran $z_t = h_t^{(L)} W_{\text{out}} \in \mathbb{R}^{|\mathcal{V}|}$.

Pada sistem produksi berbasis basis data relasional, pembangkitan teks bebas berisiko menghasilkan struktur format tidak konsisten. Penelitian Liu et al. [21] menegaskan bahwa kendala keluaran terstruktur (*structured output*) merupakan prasyarat utama integrasi LLM ke *Data Warehouse*, sementara studi Tam et al. [52] mencatat bahwa pembatasan format perlu dirancang ringkas agar tidak menurunkan mutu penalaran model. Pada implementasi program `klasifikasi_llm.py`, sistem mengaktifkan parameter `response_format` bertipe `application/json` dengan skema Pydantic `BatchHasilAnalisis`. Karena mekanisme internal *decoder* Gemini API bersifat tertutup, secara teoretis pendekatan pembatasan skema ini sejalan dengan prinsip *Constrained Decoding* berbasis *Finite-State Machine* (FSM) yang diformulasikan oleh Willard dan Louf [22]. Pada setiap langkah pembangkitan ke-$t$ dengan status tata bahasa JSON $s_t$, himpunan token kosakata sah $\mathcal{V}_{\text{valid}}(s_t) \subseteq \mathcal{V}$ dipertahankan sementara token pelanggar skema dimasking menjadi $-\infty$:

$$\tilde{z}_{t,v} = \begin{cases} z_{t,v}, & \text{jika } v \in \mathcal{V}_{\text{valid}}(s_t) \\ -\infty, & \text{jika } v \notin \mathcal{V}_{\text{valid}}(s_t) \end{cases} \tag{3.7}$$

Selanjutnya, probabilitas bersyarat terpilihnya token keluaran $y_t$ dihitung menggunakan fungsi *softmax* berskala *temperature* $T > 0$ pada persamaan (3.8):

$$P(y_t \mid X, y_{<t}) = \frac{\exp(\tilde{z}_{t, y_t} / T)}{\sum_{v \in \mathcal{V}} \exp(\tilde{z}_{t, v} / T)} \tag{3.8}$$

Pada penelitian ini, parameter *temperature* diatur rendah pada nilai $T = 0{,}1$ untuk mempertajam distribusi *softmax* dan mengurangi variasi acak keluaran, meski perlu dicatat bahwa inferensi API *cloud* tetap dapat memiliki ketidakdeterministikan numerik kecil. Skema keluaran JSON mewajibkan sembilan atribut tervalidasi termasuk `indikator_terdeteksi` dan `ringkasan_analisis` (mengadopsi gagasan *classifier-explainer* Rashid et al. [30]), sebagaimana tercantum pada Tabel 3.6. Adapun atribut `skor_risiko` (0–100) dan `tingkat_keyakinan` (0,0–1,0) diperlakukan sebagai estimasi heuristik model yang dievaluasi tingkat kalibrasinya secara empiris pada BAB IV.

**Tabel 3.6 Spesifikasi Skema Keluaran Terstruktur JSON (`HasilAnalisisSatuSitus`) dan Pemetaan ke PostgreSQL**

| No | Atribut JSON | Tipe Data & Batasan Skema | Kolom Tujuan di `fakta_hasil_analisis_llm` | Peran dalam Sistem |
| :-: | --- | --- | --- | --- |
| 1 | `id_situs` | `integer` (wajib sama dengan input) | `id_situs` (`BIGINT` FK) | Menjaga kecocokan 1-ke-1 antara situs input dan hasil klasifikasi dalam satu *batch*. |
| 2 | `kode_kategori` | `Literal` (9 kode baku Tabel 3.2) | `id_kategori` (`INTEGER` FK) | Label klasifikasi utama yang dipetakan ke tabel dimensi `dim_kategori`. |
| 3 | `status_legalitas` | `Literal["ilegal", "legal", "tidak_pasti"]` | `status_legalitas` (`VARCHAR`) | Indikasi kepatuhan situs terhadap peraturan perundang-undangan RI. |
| 4 | `status_keamanan` | `Literal["tidak_aman", "aman", "mencurigakan"]` | `status_keamanan` (`VARCHAR`) | Indikasi tingkat ancaman siber dan risiko keamanan bagi pengguna. |
| 5 | `skor_risiko` | `integer` (rentang `0` sampai `100`) | `skor_risiko` (`SMALLINT`) | Estimasi heuristik tingkat keparahan bahaya atau ilegalitas situs. |
| 6 | `tingkat_keyakinan` | `float` (rentang `0,000` sampai `1,000`) | `tingkat_keyakinan` (`NUMERIC`) | Estimasi heuristik kepercayaan model (diuji kalibrasinya melalui ECE di BAB IV). |
| 7 | `nama_brand` | `string` (opsional) | `nama_brand` (`VARCHAR`) | Nama merek, organisasi, atau nama jaringan situs yang teridentifikasi. |
| 8 | `indikator_terdeteksi` | `list[string]` (1 sampai 5 bukti utama) | `indikator_terdeteksi` (`JSONB`) | Daftar sinyal spesifik dari URL, SSL, atau teks yang melandasi keputusan model. |
| 9 | `ringkasan_analisis` | `string` (1–2 kalimat Bahasa Indonesia) | `ringkasan_analisis` (`TEXT`) | Penjelasan singkat teraudit mengenai isi halaman dan alasan penetapan kategori. |

---

## 3.5 Rancangan Evaluasi, Lingkungan Eksperimen, dan *Deployment*

Dua fase terakhir dalam kerangka CRISP-DM memastikan bahwa kinerja model diukur secara kuantitatif terhadap acuan pembanding yang adil, terdokumentasi secara reproduksibel, serta diwujudkan menjadi aplikasi yang dapat diuji secara fungsional.

### 3.5.1 Rancangan Evaluasi Kuantitatif Multi-Kelas, *Baseline*, dan Uji Statistik

Mengingat klasifikasi situs web pada penelitian ini melibatkan sembilan kelas dengan distribusi sampel tidak merata (*imbalanced classes*), pemilihan metrik evaluasi tidak cukup mengandalkan akurasi total (*overall accuracy*). Menurut ulasan metrik klasifikasi multi-kelas oleh Grandini et al. [31] serta panduan evaluasi pembelajaran mesin oleh Rainio et al. [32], evaluasi terhadap himpunan uji *Gold Standard* ($N = 250$ situs terstratifikasi dengan `seed = 42`, terdiri atas 235 situs dari `mart_situs_siap_model` dan 15 kandidat halaman parkir/galat dari `fakta_crawl_situs`) menggunakan *Confusion Matrix* berukuran $K \times K$ beserta lima metrik baku berikut:

$$\text{Accuracy} = \frac{\sum_{c=1}^{K} TP_c}{N} \tag{3.9}$$

$$\text{Precision}_c = \frac{TP_c}{TP_c + FP_c} \tag{3.10}$$

$$\text{Recall}_c = \frac{TP_c}{TP_c + FN_c} \tag{3.11}$$

$$F1_c = \frac{2 \times \text{Precision}_c \times \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c} \tag{3.12}$$

$$\text{Macro-}F1 = \frac{1}{K}\sum_{c=1}^{K} F1_c, \qquad \text{Weighted-}F1 = \sum_{c=1}^{K} \frac{N_c}{N} F1_c \tag{3.13}$$

Pada persamaan (3.9) hingga (3.13), $N$ menyatakan jumlah total situs pada himpunan uji *Gold Standard*, $K$ menyatakan jumlah kategori aktif ($K = 9$), $N_c$ adalah jumlah sampel aktual pada kelas $c$, sedangkan $TP_c$, $FP_c$, dan $FN_c$ masing-masing menyatakan jumlah prediksi benar positif, salah positif, dan salah negatif bagi kelas $c$. Selain itu, untuk mengukur konsistensi kesepakatan antar-mode inferensi (`batch = 1` melawan `batch = 10`, serta sebagai acuan reliabilitas antar-anotator pada pengembangan lanjutan), digunakan koefisien *Cohen's Kappa* ($\kappa$):

$$\kappa = \frac{P_o - P_e}{1 - P_e} \tag{3.14}$$

dengan $P_o$ merupakan proporsi kesepakatan aktual dan $P_e$ merupakan proporsi kesepakatan yang diperkirakan terjadi secara kebetulan.

Pelabelan 250 sampel *Gold Standard* dilakukan secara *blind* oleh satu anotator menggunakan antarmuka lokal aman (URL *defanged* tidak dapat diklik, tanpa menampilkan `kategori_awal` maupun prediksi LLM) dengan bantuan tiga sumber bukti pendukung non-LLM: tangkapan layar PNG *sandbox* (`urlscan.io` / `thum.io`), terjemahan literal teks asing non-LLM, dan reputasi multi-vendor VirusTotal API v3. Untuk menjaga integritas evaluasi, dilakukan pemeriksaan tumpang tindih (*overlap audit*) antara 1.000 sampel eksplorasi awal (`v1_lengkap`) dan 250 sampel *Gold Standard*, disertai perhitungan sensitivitas pada himpunan bersih tanpa irisan domain.

Evaluasi dirancang dalam tiga level terpisah yang didefinisikan secara eksplisit: (1) **Level 1 (9 Kategori Spesifik)** membandingkan `kode_kategori` terhadap label aktual; (2) **Level 2 (3 Status Legalitas)** membandingkan baik kolom langsung `status_legalitas` keluaran LLM maupun hasil pemetaan baku `kode_kategori`, sekaligus menghitung **Tingkat Konsistensi Internal Kategori–Legalitas**; serta (3) **Level 3 (Deteksi Biner Ilegal vs Non-Ilegal)** mengelompokkan `ilegal` sebagai kelas positif dan `legal` + `tidak_pasti` sebagai kelas negatif.

Untuk mengisolasi pengaruh setiap faktor secara bersih tanpa mencampur variabel, eksperimen dirancang mencakup **tiga *baseline* non-LLM** (*Majority Class* `M0`, *Rule-Based Keyword* `M1`, dan *TF-IDF + Linear SVM* `M2` melalui 3-fold *Stratified Cross-Validation*) serta **lima konfigurasi LLM** (desain faktorial $2 \times 2$ antara varian model `gemini-3.5-flash-lite` vs `gemini-3.1-flash-lite` dan versi *prompt* `v1_baseline` vs `v2_lengkap`, ditambah konfigurasi ablasi `v2_tanpa_metadata`), dilengkapi uji signifikansi **McNemar berpasangan dengan koreksi *Holm-Bonferroni***, interval kepercayaan ***Paired Bootstrap* 95% (2.000 ulangan)**, **kalibrasi `tingkat_keyakinan` (*Expected Calibration Error* / ECE)**, serta **uji konsistensi `batch = 1` vs `batch = 10`** pada 30 sampel terstratifikasi. Seluruh matriks skenario evaluasi dirangkum pada Tabel 3.7 dan spesifikasi lingkungan reproduksibilitas pada Tabel 3.8.

**Tabel 3.7 Matriks Skenario Evaluasi Sistem, Desain Faktorial, dan Metrik Pengukuran untuk BAB IV**

| No | Skenario Pengujian | Desain Eksperimen dan Sumber Data | Ukuran Evaluasi Utama |
| :-: | --- | --- | --- |
| 1 | Efisiensi Akuisisi, ETL SHA-256, dan *Structured Output* | Audit menyeluruh pada 107.830 rekaman *crawl* VPS, *Data Mart* 31.955 situs (29.873 unik SHA-256), 1.000 sampel eksplorasi, serta 1.250 prediksi evaluasi LLM. | Laju sukses *crawling*, persentase reduksi duplikasi SHA-256, kepatuhan skema JSON Pydantic (%), latensi (rata-rata, median, P95), konsumsi token, dan estimasi biaya API. |
| 2 | Pembandingan *Baseline* Non-LLM vs 5 Konfigurasi LLM (Faktorial $2 \times 2$ + Ablasi) | Membandingkan `M0` (*Majority*), `M1` (*Rule-Based Keyword*), `M2` (*TF-IDF + Linear SVM*) terhadap 5 konfigurasi LLM (`A`: 3.5+v2 Lengkap, `B`: 3.5+v2 Konten Saja, `C`: 3.1+v2 Lengkap, `D`: 3.5+v1 Dasar, `E`: 3.1+v1 Dasar) pada $N = 250$ *Gold Standard*. | *Confusion Matrix* 9x9, *Accuracy*, *Precision*, *Recall*, *Macro-F1*, *Weighted-F1*, *F1-Ilegal* (dari kategori & status LLM), konsistensi internal, 95% *Bootstrap CI*, dan uji McNemar + *Holm-Bonferroni*. |
| 3 | Validitas Tambahan (*Overlap*, *Batch=1 vs 10*, Kalibrasi ECE, dan *Error Analysis*) | Pemeriksaan irisan *dev* 1.000 vs *Gold* 250, uji konsistensi `batch=1` vs `batch=10` (30 sampel), evaluasi kalibrasi 4 rentang keyakinan, dan audit satu per satu seluruh kesalahan model terbaik. | Jumlah *overlap* & sensitivitas zero-overlap, % kesepakatan & *Cohen's Kappa* ($\kappa$), *Expected Calibration Error* (ECE), serta pemetaan akar penyebab kesalahan. |

**Tabel 3.8 Spesifikasi Lingkungan Perangkat Keras, Perangkat Lunak, dan Parameter Reproduksibilitas**

| No | Komponen / Parameter | Spesifikasi Aktual Penelitian |
| :-: | --- | --- |
| 1 | Peladen Akuisisi (*Crawler*) | VPS Microsoft Azure Region Singapura (Ubuntu Linux, eksekusi *binary* Go `collector_linux`, 35–40 *worker goroutine*, `--kedalaman 2`, tanggal akuisisi 11 Desember 2026). |
| 2 | Mesin Pengolahan & *Data Warehouse* | Workstation lokal Windows (RAM 16 GB), Docker Desktop dengan kontainer PostgreSQL 16 (port `5433`, basis data `skripsi_warehouse`). |
| 3 | Lingkungan Pemrograman & Pustaka | Go 1.25+, Python 3.12 (`google-genai`, `pydantic`, `psycopg`, `numpy`, `scikit-learn`, `matplotlib`), Node.js / Next.js 15 (`4_Hasil/aplikasi_web`, port `3005`). |
| 4 | Model LLM & Parameter Inferensi | `gemini-3.5-flash-lite` dan `gemini-3.1-flash-lite` via Gemini Interactions API (`store=False`, `temperature=0,1`, `response_format=application/json`, `potong_teks=1.500` karakter, `ukuran_batch=10` & `1`, `maks_coba=4`, tanggal evaluasi 22 Desember 2026). |
| 5 | Parameter *Sampling* & Pengujian | *Stratified Random Sampling* dengan `seed=42`, *Bootstrap* 2.000 ulangan (`seed=42`), koreksi *Holm-Bonferroni* ($\alpha = 0{,}05$), serta 3-*Fold Stratified CV* untuk *baseline* SVM. |

### 3.5.2 Rancangan *Deployment* Portal Web dan Pengujian *Black-Box*

Dalam kajian sistematisnya terhadap penerapan CRISP-DM, Schröer et al. [23] menyoroti bahwa 17 dari 24 penelitian penambangan data berhenti pada tahap evaluasi tanpa melanjutkan ke fase *Deployment*. Untuk menutup celah tersebut sekaligus menguji kegunaan praktis keluaran terstruktur LLM sesuai rekomendasi Liu et al. [21], dibangun portal web analisis berbasis Next.js 15 pada folder `4_Hasil/aplikasi_web/` yang terhubung langsung dengan *Data Warehouse* PostgreSQL 16 dan Gemini API.

Portal web menyediakan tiga kapabilitas utama: (1) **Inspeksi Langsung Satu URL (*Live Single-URL Pipeline*)** yang mengeksekusi enam tahap nyata mulai validasi anti-SSRF, *crawling* HTTP dan pemindaian pasif IP/SSL, proses ETL dan penyimpanan ke PostgreSQL, ringkasan teks bersih, inferensi *real-time* Gemini API berkeluaran JSON, hingga penyimpanan ke `fakta_hasil_analisis_llm`; (2) **Eksplorasi *Data Warehouse* dan Visualisasi *Data Mart*** untuk menelusuri tabel klasifikasi dan sebaran 31.955 situs bersih; serta (3) **Modul Anotasi *Gold Standard* (*Zero-Click Blind*)** untuk pelabelan aman tanpa tautan aktif. Guna memverifikasi keandalan perangkat lunak secara objektif pada BAB IV, portal diuji menggunakan metode **pengujian *black-box*** yang mencakup skenario normal (positif), skenario masukan tidak sah (negatif), serta skenario keamanan anti-SSRF terhadap alamat *loopback* (`127.0.0.1`) dan *cloud metadata* (`169.254.169.254`).

---

# BAB IV: HASIL DAN PEMBAHASAN

## 4.1 Hasil

Bab ini menyajikan seluruh hasil empiris dari pelaksanaan keenam fase metodologi CRISP-DM yang dirancang pada BAB III, mencakup akuisisi dataset berskala besar, *preprocessing* dan deduplikasi SHA-256 pada *Data Warehouse* PostgreSQL 16, uji eksplorasi 1.000 sampel awal, evaluasi kuantitatif tiga *baseline* non-LLM dan lima konfigurasi *Large Language Model* (LLM) (desain faktorial $2 \times 2$ ditambah uji ablasi) pada 250 situs *Gold Standard*, audit tumpang tindih data, uji konsistensi `batch = 1` melawan `batch = 10`, kalibrasi tingkat keyakinan (*Expected Calibration Error*), proyeksi efisiensi biaya, hingga pengujian *black-box* portal web interaktif. Seluruh angka yang dilaporkan diambil langsung dari basis data PostgreSQL 16 dan berkas hasil evaluasi yang dapat diaudit ulang.

### 4.1.1 Hasil Akuisisi Dataset Multi-Sumber

Eksekusi modul pengumpul data berbahasa Go (`collector_linux`) menggunakan pola *worker pool* paralel sebanyak 35 hingga 40 *goroutine* pada *Virtual Private Server* (VPS) Microsoft Azure region Singapura pada tanggal 11 Desember 2026 berlangsung selama kurang lebih 65 menit waktu eksekusi aktif (enam *batch* beruntun dengan laju efektif sekitar 1.650 URL per menit). Proses tersebut berhasil menghimpun tepat **107.830 rekaman mentah** yang mencakup **101.109 situs unik** pada tabel `dim_situs`. Setelah ditambah 22 rekaman awal hasil uji inspeksi langsung melalui portal web interaktif sebelum pengujian *black-box* otomatis, total riwayat *crawling* acuan pada tabel `fakta_crawl_situs` berjumlah **107.852 rekaman** dengan **101.126 situs unik**.

Pada aspek kinerja jaringan, penelusuran pasif terhadap seluruh situs yang berhasil merespons mencatat rata-rata waktu respons sebesar **971,0 milidetik** dengan median **726,0 milidetik**, serta mendeteksi **55 domain layanan pemendek tautan** (*URL shortener*). Pemeriksaan sertifikat keamanan pada 101.126 entitas situs unik menunjukkan bahwa **62.018 situs (61,33%)** memiliki sertifikat SSL/TLS valid, **3.293 situs (3,26%)** memiliki sertifikat tidak valid atau kedaluwarsa, dan **35.815 situs (35,42%)** tidak menyajikan sesi TLS (menggunakan HTTP biasa atau gagal jabat tangan jaringan). Selain itu, tercatat **22.979 rekaman mengalami pengalihan URL** (`jumlah_redirect > 0`); secara kebetulan numerik, angka ini sama persis dengan jumlah status `error_http` (22.979 rekaman), namun keduanya merupakan atribut independen karena irisan antar keduanya hanya 3.943 rekaman, sedangkan 16.253 pengalihan terjadi pada rekaman berstatus `sukses`.

Agar setiap dimensi pengukuran berjumlah tepat 100,00%, sebaran status *crawling* dan kontribusi jalur sumber bibit URL disajikan secara terpisah pada Tabel 4.1 dan Tabel 4.2.

**Tabel 4.1 Sebaran Status Hasil *Crawling* pada Tabel Fakta `fakta_crawl_situs` ($N = 107.852$)**

| No | Kategori Status *Crawling* | Jumlah Rekaman | Proporsi (%) |
| :-: | --- | --: | --: |
| 1 | `sukses` (respons HTML berhasil diekstrak) | 43.433 | 40,27% |
| 2 | `error_jaringan` (DNS mati atau koneksi ditolak) | 23.104 | 21,42% |
| 3 | `error_http` (kode 403, 404, 500, 502, 503) | 22.979 | 21,31% |
| 4 | `timeout` (peladen melewati batas waktu respons) | 12.345 | 11,45% |
| 5 | `kosong` (respons HTTP 200 tanpa isi teks) | 4.643 | 4,30% |
| 6 | `bukan_html` (berkas biner, PDF, gambar, JSON) | 1.348 | 1,25% |
| | **Total Keseluruhan** | **107.852** | **100,00%** |

**Tabel 4.2 Kontribusi Jalur Sumber Bibit URL pada Tabel Fakta `fakta_crawl_situs` ($N = 107.852$)**

| No | Jalur Sumber Bibit URL | Jumlah Rekaman | Proporsi (%) |
| :-: | --- | --: | --: |
| 1 | Tranco Top 1 Million (`tranco_top1m`) | 23.642 | 21,92% |
| 2 | Phishing.Database (`phishing_database`) | 23.641 | 21,92% |
| 3 | Hagezi Threat Intelligence Feeds (`hagezi_tif`) | 23.636 | 21,92% |
| 4 | Hagezi Gambling (`hagezi_gambling`) | 23.635 | 21,91% |
| 5 | Ekspansi Tautan Keluar (*Depth-Limited*, `ekspansi_tautan`) | 8.845 | 8,20% |
| 6 | BlocklistProject Piracy (`blocklist_piracy`) | 2.308 | 2,14% |
| 7 | Mesin Pencari Serper dan OpenPhish (`pencarian_serper`, `openphish`) | 1.754 | 1,63% |
| 8 | YouTube API, Daftar Aman RI, Web Interaktif, dan Manual | 391 | 0,36% |
| | **Total Keseluruhan** | **107.852** | **100,00%** |

Data pada Tabel 4.1 memperlihatkan karakteristik lapangan yang menonjol pada pengumpulan data keamanan siber: sebanyak **59,73% rekaman mentah** (64.419 rekaman) tidak menghasilkan dokumen HTML yang dapat dianalisis karena domain berbahaya cepat tidak aktif, menolak akses otomatis, atau mengalami *timeout*. Sebaran pada Tabel 4.2 juga menunjukkan bahwa empat umpan publik global menyumbang proporsi terbesar, sehingga pengumpulan melebihi 100.000 URL awal sangat diperlukan agar korpus bersih yang tersisa tetap memadai untuk pemodelan.

### 4.1.2 Hasil *Preprocessing*, Deduplikasi SHA-256, dan *Data Mart* Bersih

Proses *Extract, Transform, Load* (ETL) melalui `muat_ke_warehouse.py` dan seleksi kualitas melalui `buat_data_mart.py` menyaring 107.830 rekaman mentah *batch* VPS menggunakan kanonikalisasi URL, pembersihan sisa *markup* HTML, ambang panjang minimal 20 kata, serta perhitungan sidik jari kriptografis SHA-256 mengacu pada standar NIST FIPS PUB 180-4 [29]. Tahapan tersebut menghasilkan tabel *Data Mart* bersih `mart_situs_siap_model` berisi **31.955 situs layak model** (29,63% dari rekaman mentah VPS; berjumlah 31.966 situs apabila menyertakan 11 situs hasil pengujian web).

Penerapan atribut `hash_konten` berbasis SHA-256 berhasil mendeteksi tepat **2.082 situs berkonten teks identik lintas domain** (6,52% dari *Data Mart* bersih), terutama pada jaringan *mirror* judi daring (656 duplikat), *malware* (697 duplikat), dan *phishing* (244 duplikat). Dengan hanya meloloskan satu perwakilan unik per nilai *hash* ke antrean pemodelan, tersisa **29.873 konten unik SHA-256** (93,48%). Pengurangan ini secara langsung menghemat **2.082 objek inferensi** (setara estimasi **208 panggilan *batch* API** pada ukuran *batch* 10 situs). Meskipun demikian, perlu dicatat adanya kompromi (*trade-off*) kecil: apabila dua domain berbeda memiliki isi teks identik tetapi hanya berbeda pada pola nama domainnya, pemodelan satu perwakilan per *hash* hanya akan menilai alamat perwakilan tersebut.

Pada sisi kelengkapan teks, situs pada `mart_situs_siap_model` memiliki rata-rata panjang konten **861,4 kata** (median **845 kata**) dan **26.126 situs (81,73%)** dilengkapi atribut `deskripsi_meta`. Deteksi bahasa otomatis memperlihatkan sifat korpus yang sangat multibahasa: bahasa Inggris menempati porsi tertinggi sebanyak **16.015 situs (50,10%)**, diikuti bahasa Indonesia **3.172 situs (9,92%)**, Portugis (**1.742**), Mandarin (**1.717**), Vietnam (**1.131**), Rusia (**1.102**), Jerman (**1.032**), Spanyol (**869**), Polandia (**659**), dan Prancis (**543**). Alur reduksi data dan sepuluh bahasa dominan tersebut ditampilkan pada Gambar 4.1.

![Gambar 4.1 Profil Reduksi Data Pipeline ETL SHA-256 dan Sepuluh Bahasa Teratas pada Data Mart Bersih](../Gambar/gambar_4_0_profil_crawl_datamart.png)

*Gambar 4.1 Profil Reduksi Data Pipeline ETL SHA-256 dan Sepuluh Bahasa Teratas pada Data Mart Bersih*

### 4.1.3 Hasil Eksplorasi 1.000 Sampel Proporsional dan Iterasi Aturan *Prompt*

Sebelum pengujian formal *Gold Standard* dijalankan, alur inferensi *batch* dieksplorasi terlebih dahulu terhadap **1.000 situs unik** yang diambil secara *Proportional Stratified Random Sampling* (`seed = 42`) dari `mart_situs_siap_model` menggunakan `gemini-3.5-flash-lite` dengan instruksi versi awal (`v1_lengkap`, ukuran *batch* 10, `temperature = 0,1`). Seluruh 100 panggilan API menghasilkan keluaran JSON sesuai skema Pydantic dengan **kepatuhan skema 100,00%**, rata-rata latensi **13.601,3 milidetik** per *batch*, serta rata-rata konsumsi **619,4 token masukan** dan **184,1 token keluaran** per situs. Sebaran hasil eksplorasi ini dirangkum pada Tabel 4.3.

**Tabel 4.3 Distribusi Klasifikasi 1.000 Sampel Eksplorasi *Data Mart* Menggunakan `gemini-3.5-flash-lite` (`v1_lengkap`)**

| No | Kode Kategori | Jumlah | Proporsi (%) | Skor Risiko | Keyakinan | Sebaran Status Legalitas (`v1_lengkap`) |
| :-: | --- | --: | --: | --: | --: | --- |
| 1 | `legal_aman` | 532 | 53,20% | 1,0 | 0,978 | Seluruhnya `legal` (532). |
| 2 | `judi_online` | 261 | 26,10% | 91,8 | 0,973 | 255 `ilegal`, 5 `tidak_pasti`, 1 `legal`. |
| 3 | `bajakan` | 48 | 4,80% | 78,3 | 0,902 | 41 `ilegal`, 6 `tidak_pasti`, 1 `legal`. |
| 4 | `phishing_scam` | 45 | 4,50% | 77,1 | 0,867 | 19 `ilegal`, **25 `tidak_pasti`**, 1 `legal`. |
| 5 | `parkir_mati` | 39 | 3,90% | 29,0 | 0,887 | Seluruhnya `tidak_pasti` (39). |
| 6 | `lainnya` | 38 | 3,80% | 36,7 | 0,792 | 18 `legal`, 17 `tidak_pasti`, 3 `ilegal`. |
| 7 | `pornografi` | 33 | 3,30% | 88,6 | 0,985 | 29 `ilegal`, 3 `legal`, 1 `tidak_pasti`. |
| 8 | `malware` | 3 | 0,30% | 86,0 | 0,917 | 1 `ilegal`, 1 `tidak_pasti`, 1 `legal`. |
| 9 | `pinjol_ilegal` | 1 | 0,10% | 75,0 | 0,850 | 1 `tidak_pasti`. |
| | **Total Keseluruhan** | **1.000** | **100,00%** | - | - | **Kepatuhan JSON Pydantic = 100,00%** |

Pengamatan pada kolom terakhir Tabel 4.3 menyingkap inkonsistensi penting pada *prompt* versi awal: meskipun model telah menetapkan `phishing_scam` (45 situs) atau `pornografi` (33 situs), model sering menandai `status_legalitas` sebagai `tidak_pasti` (25 dari 45 kasus `phishing_scam`) atau `legal` (3 kasus `pornografi`). Temuan empiris inilah yang melandasi iterasi CRISP-DM menuju instruksi sistem `v2_lengkap` yang mengkodifikasikan pemetaan Tabel 3.2 dan kaidah `R1` hingga `R5` secara eksplisit.

### 4.1.4 Hasil Evaluasi Kuantitatif *Baseline* Non-LLM dan Desain Faktorial LLM pada *Gold Standard*

Himpunan uji *Gold Standard* terdiri atas **250 situs unik terstratifikasi** (`seed = 42`, terdiri atas 235 situs dari `mart_situs_siap_model` dan 15 kandidat halaman parkir atau galat dari `fakta_crawl_situs`) yang dilabeli secara *blind* oleh satu anotator berbantuan tiga sumber bukti non-LLM: tangkapan layar PNG *sandbox* (250/250 situs), terjemahan literal teks asing non-LLM (198/198 situs berbahasa asing), dan reputasi multi-vendor VirusTotal API v3 (243/250 situs, dengan 88 bertanda *malicious* dan 30 *suspicious*). Distribusi akhir label aktual tertera pada Tabel 4.4.

**Tabel 4.4 Distribusi Label Aktual Himpunan Uji *Gold Standard* ($N = 250$)**

| No | Kode Kategori | Nama Kategori | Status Legalitas Baku | Jumlah ($N_c$) | Proporsi (%) |
| :-: | --- | --- | --- | --: | --: |
| 1 | `legal_aman` | Situs Legal dan Aman | `legal` | 90 | 36,00% |
| 2 | `judi_online` | Judi Online | `ilegal` | 46 | 18,40% |
| 3 | `phishing_scam` | *Phishing* dan Penipuan | `ilegal` | 35 | 14,00% |
| 4 | `bajakan` | Situs Bajakan | `ilegal` | 30 | 12,00% |
| 5 | `parkir_mati` | Domain Parkir atau Mati | `tidak_pasti` | 24 | 9,60% |
| 6 | `pinjol_ilegal` | Pinjaman Online Ilegal | `ilegal` | 11 | 4,40% |
| 7 | `lainnya` | Kategori Lainnya | `tidak_pasti` | 7 | 2,80% |
| 8 | `pornografi` | Konten Pornografi Ilegal | `ilegal` | 4 | 1,60% |
| 9 | `malware` | *Malware* dan Unduhan Bahaya | `ilegal` | 3 | 1,20% |
| | **Total Keseluruhan** | **Seluruh Sampel Uji *Gold Standard*** | **129 ilegal, 90 legal, 31 tidak pasti** | **250** | **100,00%** |

Sebagai bagian dari audit integritas data (*data leakage audit*), dilakukan pemeriksaan irisan antara 1.000 sampel eksplorasi awal (`v1_lengkap`) dan 250 sampel *Gold Standard*. Audit menemukan adanya **7 `id_situs` (URL dan `hash_konten`) yang identik** serta **9 domain yang sama**, sehingga himpunan uji bersih tanpa irisan domain (*strict zero-overlap*) berjumlah **$N = 241$ situs**. Karena aturan `v2_lengkap` dirumuskan dari pola umum agregat dan bukan aturan khusus per domain, evaluasi utama tetap dilaporkan pada $N = 250$ sambil menyertakan pemeriksaan sensitivitas pada $N = 241$ secara transparan.

Pada $N = 250$ sampel yang sama, dievaluasi **tiga *baseline* non-LLM** (`M0`: *Majority Class*, `M1`: *Rule-Based Keyword & URL Heuristic* deterministik tanpa data latih, dan `M2`: *TF-IDF kata + n-gram karakter + Linear SVM* terawasi dengan 3-*Fold Stratified Cross-Validation*) melawan **lima konfigurasi LLM** yang membentuk desain faktorial $2 \times 2$ bersih (`A`: `3.5-FL + v2`, `C`: `3.1-FL + v2`, `D`: `3.5-FL + v1`, `E`: `3.1-FL + v1`) ditambah uji ablasi konten saja (`B`: `3.5-FL + v2` tanpa URL/metadata). Seluruh **1.250 prediksi LLM** (`5 x 250`) memenuhi skema JSON Pydantic **100,00%** tanpa satu pun galat format. Ringkasan kinerja lintas delapan model beserta interval kepercayaan *Paired Bootstrap* 95% (2.000 ulangan), tingkat konsistensi internal (`kode_kategori` terhadap `status_legalitas`), serta latensi median dan rata-rata tertera pada Tabel 4.5 dan Gambar 4.2.

**Tabel 4.5 Perbandingan Tiga *Baseline* Non-LLM dan Lima Konfigurasi LLM pada *Gold Standard* ($N = 250$, *Bootstrap* 95% CI)**

| Kode | Model / Metode | Acc 9-Kls (95% CI) | Macro-F1 (95% CI) | W-F1 (%) | F1-Ilegal (Kat / LLM) | Konsistensi | Latensi Med / Mean (ms) |
| :-: | --- | --- | --- | --: | --- | --: | --: |
| **M0** | *Majority Class* (`legal_aman`) | 36,00% (30,0–42,4) | 5,88% (5,2–6,8) | 19,06 | 0,00% / - | 100,0% | <1 / <1 |
| **M1** | *Rule-Based Keyword* (Non-LLM) | 56,40% (50,8–62,8) | 37,06% (29,2–44,6) | 52,49 | 57,14% / - | 100,0% | <1 / <1 |
| **M2** | *TF-IDF + Linear SVM* (3-Fold CV) | **69,60%** (64,0–75,2) | 47,77% (39,6–55,0) | **65,80** | **77,50%** / - | 100,0% | <5 / <5 |
| **D** | `3.5-Flash-Lite` / `v1_baseline` | 63,60% (58,0–69,6) | 45,16% (38,3–52,1) | 61,29 | 69,64% / 62,86% | 92,8% | 10.551 / 23.446 |
| **E** | `3.1-Flash-Lite` / `v1_baseline` | 63,60% (58,0–69,2) | 44,61% (38,4–51,2) | 60,84 | 71,05% / 71,86% | 94,0% | **5.206 / 5.699** |
| **B** | `3.5-Flash-Lite` / `v2` Konten Saja | 63,60% (58,0–69,6) | 44,30% (37,7–51,3) | 60,19 | 70,54% / 70,27% | 97,6% | 8.342 / 46.747 |
| **A** | `3.5-Flash-Lite` / `v2_lengkap` | 64,40% (58,8–70,0) | 45,62% (38,9–52,4) | 61,74 | 72,49% / 70,54% | **97,6%** | 9.169 / 27.109 |
| **C** | `3.1-Flash-Lite` / `v2_lengkap` | 66,00% (60,8–71,6) | **52,27%** (42,1–60,5) | 63,89 | 71,62% / **73,04%** | 96,8% | 5.528 / 7.119 |

![Gambar 4.2 Perbandingan Tiga Baseline Non-LLM dan Lima Konfigurasi Eksperimen LLM pada 250 Situs Gold Standard](../Gambar/gambar_4_2_perbandingan_eksperimen.png)

*Gambar 4.2 Perbandingan Tiga Baseline Non-LLM dan Lima Konfigurasi Eksperimen LLM pada 250 Situs Gold Standard*

Beberapa angka pendukung penting dari Tabel 4.5 perlu diperjelas agar tidak menimbulkan kerancuan antar-level evaluasi:

1. **Pemisahan Eksplisit Level 2 dan Level 3 (Kategori vs Status LLM).** Pada **Model Terbaik C (`gemini-3.1-flash-lite`, `v2_lengkap`)**, *Accuracy* legalitas 3-kelas mencapai **69,60%** (dari kolom `status_legalitas` LLM) dan **69,20%** (dari pemetaan baku `kode_kategori`). Pada deteksi biner situs ilegal melawan non-ilegal, evaluasi berbasis pemetaan `kode_kategori` menghasilkan *Accuracy* **74,00%**, *Precision* **82,00%**, *Recall* **63,57%**, *Specificity* **85,12%**, dan *F1-Ilegal* **71,62%** (`TP = 82`, `FP = 18`, `FN = 47`, `TN = 103`, 95% CI `64,63%–77,68%`), sedangkan evaluasi langsung pada kolom `status_legalitas` LLM menghasilkan *Accuracy* **75,20%**, *Precision* **83,17%**, *Recall* **65,12%**, *Specificity* **85,95%**, dan *F1-Ilegal* **73,04%** (`TP = 84`, `FP = 17`, `FN = 45`, `TN = 104`). Selisih kecil ini dijelaskan langsung oleh **Tingkat Konsistensi Internal**: pada `v1_baseline`, ketidakcocokan antara `kode_kategori` dan `status_legalitas` masih cukup tinggi (18/250 pada Model D atau konsistensi 92,8%, dan 15/250 pada Model E atau 94,0%), lalu menurun drastis setelah kodifikasi aturan `v2_lengkap` menjadi hanya 6/250 pada Model A (97,6%, sehingga `TP` biner kategori = 83 dan `TP` status LLM = 79) dan 8/250 pada Model C (96,8%).
2. **Audit Sensitivitas *Zero-Overlap* ($N = 241$).** Setelah mengeluarkan seluruh 9 domain yang beririsan dengan sampel eksplorasi awal, kinerja *Accuracy* 9-kelas tetap stabil pada seluruh model LLM: Konfigurasi C mencatat **65,98%** (selisih hanya `-0,02` poin% dari `66,00%`), Konfigurasi A **64,32%** (vs `64,40%`), Konfigurasi D **63,49%** (vs `63,60%`), dan Konfigurasi E **63,90%** (vs `63,60%`). Pada Konfigurasi C, nilai *Weighted-F1* tetap stabil di **63,73%** (vs `63,89%`) dan *F1-Ilegal* di **71,49%** (vs `71,62%`), sedangkan *Macro-F1* bergeser menjadi **47,93%** karena satu sampel dari kelas minoritas `malware` ($n = 3$) termasuk dalam 9 domain yang dikeluarkan. Kestabilan angka *Accuracy*, *Weighted-F1*, dan *F1-Ilegal* ini menunjukkan bahwa keunggulan `v2_lengkap` bukan disebabkan kebocoran sampel eksplorasi.
3. **Sebaran Latensi Ekor Panjang (*P95*) dan Konsumsi Token.** Konfigurasi C mencatat latensi *P95* sebesar **22.590 ms** (rata-rata 7.119 ms, median 5.528 ms, konsumsi rata-rata 712,9 token masukan dan 180,7 token keluaran per situs), jauh lebih stabil dibandingkan `gemini-3.5-flash-lite` yang mengalami lonjakan antrean peladen (*HTTP 503* sementara) dengan *P95* mencapai **76.556 ms** pada Model A dan **104.495 ms** pada Model B.

Karena **Konfigurasi C (`gemini-3.1-flash-lite`, `v2_lengkap`)** merupakan varian LLM dengan performa tertinggi sekaligus tercepat dan paling stabil, rincian metrik per kategori, *Confusion Matrix* 9x9, serta analisis kesalahan pada versi ini difokuskan langsung pada **Model Terbaik C**, dengan tetap menyajikan perbandingan *F1-Score* terhadap Model A, Ablasi B, dan *baseline* non-LLM (`M1`, `M2`) pada Tabel 4.6, Gambar 4.3, dan Gambar 4.4.

**Tabel 4.6 Rincian *Precision*, *Recall*, dan *F1-Score* per Kategori pada Model Terbaik C dan Pembanding ($N = 250$)**

| Kode Kategori | $N_c$ | Prec C (%) | Rec C (%) | F1 C (%) | F1 A (%) | F1 B (%) | F1 M1 (%) | F1 M2 (%) |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| `pornografi` | 4 | 80,00 | 100,00 | **88,89** | 88,89 | 88,89 | 44,44 | 75,00 |
| `judi_online` | 46 | 82,69 | 93,48 | **87,76** | 83,33 | 85,42 | 72,50 | 80,85 |
| `legal_aman` | 90 | 68,42 | 86,67 | 76,47 | 73,33 | 72,81 | 63,36 | **78,50** |
| `bajakan` | 30 | 77,27 | 56,67 | 65,38 | 72,73 | 64,15 | 46,15 | **87,10** |
| `phishing_scam` | 35 | 61,11 | 31,43 | 41,51 | 42,31 | 36,73 | 37,50 | **47,46** |
| `malware` | 3 | 50,00 | 33,33 | **40,00** | 0,00 | 0,00 | 0,00 | 0,00 |
| `parkir_mati` | 24 | 38,10 | 33,33 | **35,56** | 33,33 | 34,04 | 34,29 | 32,43 |
| `lainnya` | 7 | 13,33 | 28,57 | **18,18** | 0,00 | 0,00 | 0,00 | 0,00 |
| `pinjol_ilegal` | 11 | 100,00 | 9,09 | 16,67 | 16,67 | 16,67 | **35,29** | 28,57 |
| **Macro Avg** | **250** | **63,44** | **52,51** | **52,27** | **45,62** | **44,30** | **37,06** | **47,77** |
| **Weighted Avg** | **250** | **67,99** | **66,00** | **63,89** | **61,74** | **60,19** | **52,49** | **65,80** |

![Gambar 4.3 Confusion Matrix Sembilan Kategori Model Terbaik C (Gemini 3.1 Flash-Lite, v2 Lengkap)](../Gambar/gambar_4_1_confusion_matrix_9kelas.png)

*Gambar 4.3 Confusion Matrix Sembilan Kategori Model Terbaik C (Gemini 3.1 Flash-Lite, v2 Lengkap)*

![Gambar 4.4 Rincian Precision, Recall, dan F1-Score per Kategori Model Terbaik C (Gemini 3.1 Flash-Lite)](../Gambar/gambar_4_3_metrik_per_kategori.png)

*Gambar 4.4 Rincian Precision, Recall, dan F1-Score per Kategori Model Terbaik C (Gemini 3.1 Flash-Lite)*

Untuk mengevaluasi signifikansi statistik secara ketat tanpa mencampur dua faktor sekaligus (*confounding*) serta mengendalikan risiko positif palsu akibat pengujian berganda (*multiple testing*), dilakukan uji McNemar berpasangan (*exact two-sided binomial* dan $\chi^2$ terkoreksi kontinuitas Edwards) yang disertai koreksi **Holm-Bonferroni** pada sembilan perbandingan satu-variabel mengacu pada panduan Rainio et al. [32], sebagaimana dirangkum pada Tabel 4.7.

**Tabel 4.7 Hasil Uji Signifikansi Statistik McNemar Berpasangan dengan Koreksi *Holm-Bonferroni* ($N = 250$, $\alpha = 0{,}05$)**

| No | Pasangan Konfigurasi (Satu Variabel) | Level Evaluasi | $n_{10}$ | $n_{01}$ | $\chi^2$ | Exact *p* | Ambang Holm | Sig. Holm |
| :-: | --- | --- | --: | --: | --: | --: | --: | :-: |
| 1 | C (`3.1+v2`) vs M1 (*Rule-Based*) | 9 Kategori | 39 | 15 | 9,7963 | **0,00150** | 0,00556 | **Ya** |
| 2 | A (`3.5+v2`) vs D (`3.5+v1`) | Biner Ilegal (LLM) | 14 | 2 | 7,5625 | **0,00418** | 0,00625 | **Ya** |
| 3 | A (`3.5+v2`) vs D (`3.5+v1`) | Legalitas 3-Kls (LLM) | 15 | 4 | 5,2632 | 0,01921* | 0,00714 | Tidak |
| 4 | C (`3.1+v2`) vs E (`3.1+v1`) | 9 Kategori | 7 | 1 | 3,1250 | 0,07031 | 0,00833 | Tidak |
| 5 | C (`3.1+v2`) vs E (`3.1+v1`) | Biner Ilegal (LLM) | 4 | 1 | 0,8000 | 0,37500 | 0,01000 | Tidak |
| 6 | A (`3.5+v2`) vs C (`3.1+v2`) | 9 Kategori | 4 | 8 | 0,7500 | 0,38770 | 0,01250 | Tidak |
| 7 | C (`3.1+v2`) vs E (`3.1+v1`) | Legalitas 3-Kls (LLM) | 3 | 1 | 0,2500 | 0,62500 | 0,01667 | Tidak |
| 8 | A (`3.5+v2`) vs D (`3.5+v1`) | 9 Kategori | 4 | 2 | 0,1667 | 0,68750 | 0,02500 | Tidak |
| 9 | A (`v2` Lengkap) vs B (`v2` Konten Saja) | 9 Kategori | 5 | 3 | 0,1250 | 0,72656 | 0,05000 | Tidak |

*Catatan: Baris 3 (tanda bintang pada p-value) signifikan pada pengujian tunggal ($p = 0{,}01921 < 0{,}05$), namun tidak melewati ambang koreksi ketat Holm-Bonferroni ($0{,}00714$).*

### 4.1.5 Uji Konsistensi `batch = 1` vs `batch = 10`, Kalibrasi Keyakinan, dan Proyeksi Biaya

Untuk menguji apakah pengelompokan sepuluh situs dalam satu panggilan evaluasi (`batch = 10`) menimbulkan pergeseran prediksi dibandingkan mode inspeksi satu situs pada portal web (`batch = 1`), dilakukan uji konsistensi pada **30 sampel *Gold Standard* terstratifikasi** lintas sembilan kategori menggunakan Model Terbaik C (`gemini-3.1-flash-lite`, `v2_lengkap`, `temperature = 0,1`). Hasil pengujian mencatat **tingkat kesepakatan 9-kategori sebesar 83,33%** (25 dari 30 situs berlabel identik) dengan **koefisien *Cohen's Kappa* $\kappa = 0{,}7875$** (kategori kesepakatan substansial) dan kesepakatan status legalitas sebesar **80,00%**. Akurasi terhadap *Gold Standard* pada subsampel 30 situs tersebut juga sangat berdekatan (`56,67%` pada `batch = 1` melawan `60,00%` pada `batch = 10`, terpaut hanya 1 situs), dengan rata-rata latensi mode tunggal sebesar **12.002,6 ms** (dipengaruhi tiga panggilan yang mengalami *retry* peladen; median latensi bersih di bawah 2,5 detik). Seluruh lima ketidaksesuaian antar-mode terjadi pada situs abu-abu seperti portal unduhan pihak ketiga (`soft112`, `softmany`) yang berpindah batas antara `lainnya`, `legal_aman`, dan `bajakan`.

Selanjutnya, keandalan skor `tingkat_keyakinan` keluaran LLM dievaluasi melalui analisis kalibrasi empat rentang dan *Expected Calibration Error* (ECE), sebagaimana dirangkum pada Tabel 4.8 dan Gambar 4.5.

**Tabel 4.8 Evaluasi Kalibrasi Skor `tingkat_keyakinan` terhadap Akurasi Empiris Model C dan Model A ($N = 250$)**

| Rentang Keyakinan | Jumlah C | Rata Keyakinan C (%) | Akurasi Empiris C (%) | Selisih Kalibrasi C | Akurasi Empiris A (%) |
| :-: | --: | --: | --: | --: | --: |
| 0,00 - 0,50 | 0 | 0,00% | 0,00% | 0,00 poin | 0,00% ($n=0$) |
| 0,51 - 0,70 | 6 | 70,00% | 0,00% | +70,00 poin | 16,67% ($n=6$) |
| 0,71 - 0,90 | 57 | 87,98% | 47,37% | +40,61 poin | 38,18% ($n=55$) |
| 0,91 - 1,00 | 187 | 99,51% | 73,80% | +25,71 poin | 73,54% ($n=189$) |
| **Ringkasan ECE** | **250** | **96,17%** | **66,00%** | **ECE = 30,17%** | **ECE = 30,90%** |

![Gambar 4.5 Evaluasi Kalibrasi Tingkat Keyakinan LLM terhadap Akurasi Empiris pada Model C dan Model A](../Gambar/gambar_4_5_kalibrasi_keyakinan.png)

*Gambar 4.5 Evaluasi Kalibrasi Tingkat Keyakinan LLM terhadap Akurasi Empiris pada Model C dan Model A*

Tabel 4.8 dan Gambar 4.5 mengungkap temuan operasional yang sangat krusial: kedua model LLM mengalami **kelebihan percaya diri (*overconfidence*) yang jelas** dengan nilai **ECE sebesar 30,17%** pada Model C dan **30,90%** pada Model A. Meski demikian, skor keyakinan tetap mempertahankan urutan monotonik yang bermanfaat untuk prioritisasi: prediksi pada rentang `0,91–1,00` mencatat akurasi empiris **73,80%**, turun menjadi **47,37%** pada `0,71–0,90`, dan **0,00%** pada `0,51–0,70`. Oleh sebab itu, seluruh prediksi dengan `tingkat_keyakinan <= 0,90` (63 dari 250 situs atau 25,2%) merupakan kandidat utama untuk antrean peninjauan manual.

Dari sisi skalabilitas operasional, Tabel 4.9 merangkum proyeksi konsumsi token, durasi waktu eksekusi, dan estimasi biaya apabila seluruh **29.873 konten unik SHA-256** pada *Data Mart* diklasifikasikan menggunakan arsitektur *batch* 10 situs dengan acuan tarif referensi *tier* berbayar Gemini Flash-Lite sebesar USD 0,10 per juta token masukan dan USD 0,40 per juta token keluaran (kurs asumsi Rp16.000/USD; seluruh eksperimen skripsi sendiri dijalankan pada kuota *free tier*).

**Tabel 4.9 Proyeksi Waktu Pemrosesan, Konsumsi Token, dan Estimasi Biaya Inferensi Penuh *Data Mart***

| Skenario Beban Kerja | Jumlah Situs | Total Token In / Out | Estimasi Biaya (USD / IDR) | Estimasi Durasi Model C (`3.1-FL`) | Estimasi Durasi Model A (`3.5-FL`) |
| --- | --: | --- | --- | --- | --- |
| Sampel Eksplorasi Menengah | 1.000 | 0,71 jt / 0,18 jt | USD 0,14 (Rp2.297) | ~11,9 menit (aktif) | ~45,2 menit (aktif) |
| Penghematan Deduplikasi SHA-256 | 2.082 | 1,48 jt / 0,38 jt | USD 0,30 (Rp4.783) | Hemat ~24,7 menit | Hemat ~94,1 menit |
| **Seluruh Konten Unik *Data Mart*** | **29.873** | **21,30 jt / 5,40 jt** | **USD 4,29 (Rp68.622)** | **~5,9 jam (aktif)** | **~22,5 jam (aktif)** |

### 4.1.6 Hasil Implementasi Portal Web Interaktif dan Pengujian *Black-Box*

Sebagai realisasi fase *Deployment* CRISP-DM, portal web berbasis Next.js 15 (`4_Hasil/aplikasi_web`) dijalankan pada lingkungan produksi lokal (`http://localhost:3005`) dengan koneksi langsung ke PostgreSQL 16 (port `5433`) dan Gemini API, mencakup modul inspeksi langsung satu URL (alur 6 tahap), eksplorasi *Data Warehouse*, visualisasi *Data Mart*, dan antarmuka anotasi *Gold Standard* tanpa tautan aktif. Guna memverifikasi perilaku perangkat lunak secara sistematis, dilakukan **8 skenario pengujian *black-box*** otomatis meliputi fungsi normal (positif), validasi masukan (negatif), dan proteksi keamanan anti-SSRF sebagaimana dirangkum pada Tabel 4.10.

**Tabel 4.10 Hasil Pengujian *Black-Box* Formal terhadap Portal Web Interaktif (`http://localhost:3005`)**

| Kode | Skenario Pengujian | Masukan Endpoint | Ekspektasi Sistem | Respon Aktual | Status |
| :-: | --- | --- | --- | --- | :-: |
| BB-01 | Muat halaman utama portal | `GET /` | HTTP 200 memuat antarmuka | HTTP 200 (35 ms) | **Lulus** |
| BB-02 | Kueri statistik *Data Warehouse* | `GET /api/statistik` | HTTP 200 JSON 31.955+ *Data Mart* | HTTP 200 (1.612 ms, `postgresql_live`) | **Lulus** |
| BB-03 | Kueri tabel hasil klasifikasi | `GET /api/database?batas=5` | HTTP 200 daftar baris klasifikasi | HTTP 200 (76 ms, 2.276 baris) | **Lulus** |
| BB-04 | Muat antrean *blind Gold Standard* | `GET /api/gold-standard` | HTTP 200 250 item *blind* | HTTP 200 (67 ms, `vt_siap: true`) | **Lulus** |
| BB-05 | Validasi URL kosong (negatif) | `POST /api/analisis-url` (`""`) | HTTP 400 tolak masukan kosong | HTTP 400 (5 ms, pesan galat jelas) | **Lulus** |
| BB-06 | Validasi format URL tidak sah | `POST /api/analisis-url` (`bukan-url-valid!!!`) | HTTP 400 tolak format tidak sah | HTTP 200 (3.616 ms, *auto-prefix* `https://` lalu gagal DNS aman) | **Temuan Minor** |
| BB-07 | Anti-SSRF *loopback* `127.0.0.1` | `POST /api/analisis-url` (`http://127.0.0.1:5433`) | HTTP 400 blokir IP lokal | HTTP 400 (3 ms, ditolak anti-SSRF) | **Lulus** |
| BB-08 | Anti-SSRF *cloud metadata* | `POST /api/analisis-url` (`169.254.169.254`) | HTTP 400 blokir IP *link-local* | HTTP 400 (2 ms, ditolak anti-SSRF) | **Lulus** |

Dari delapan skenario pengujian *black-box*, **tujuh skenario lulus sepenuhnya** termasuk kedua skenario keamanan anti-SSRF (`BB-07` dan `BB-08`) yang memblokir akses ke layanan lokal dan *cloud metadata* dalam waktu 2–3 milidetik. Satu temuan minor teridentifikasi pada `BB-06`: fungsi `normalisasiInputUrl` secara otomatis menambahkan awalan `https://` pada string sembarang tanpa memvalidasi keberadaan titik domain (*TLD*) terlebih dahulu, sehingga permintaan tidak memicu *crash* melainkan tetap masuk ke tahap *crawling* sebelum berakhir aman sebagai `error_jaringan`. Temuan ini menjadi masukan langsung untuk pengetatan ekspresi reguler validasi nama domain pada iterasi perbaikan berikutnya.

---

## 4.2 Pembahasan

Mengacu pada standar pembahasan Pedoman Tugas Akhir ITPLN 2025 yang mensyaratkan kedalaman analisis peristiwa (*event*), pola (*pattern*), dan struktur (*structure*) berlandaskan pustaka ilmiah, bagian ini mengkaji secara objektif posisi kinerja LLM terhadap *baseline* non-LLM, efek desain faktorial $2 \times 2$ dan uji ablasi, serta akar struktural di balik ketidaksesuaian prediksi.

### 4.2.1 Perbandingan *Baseline* Non-LLM, Desain Faktorial $2 \times 2$, dan Uji Ablasi

Hasil perbandingan *apple-to-apple* pada Tabel 4.5 menyajikan gambaran empiris yang seimbang mengenai keunggulan sekaligus batas pendekatan *zero-shot/rule-guided* LLM pada 250 sampel *Gold Standard*:

1. **Keunggulan Signifikan atas *Baseline* Tanpa Data Latih (`M0` dan `M1`).** Apabila dibandingkan secara setara dalam skenario tanpa data latih berlabel (*zero-shot*), Konfigurasi Terbaik C (`gemini-3.1-flash-lite`, `v2_lengkap`) melampaui *Majority Class* (`M0`, *Accuracy* 36,00%) sebesar **+30,00 poin%** dan melampaui pengklasifikasi heuristik kata kunci (`M1`, *Accuracy* 56,40%, *Macro-F1* 37,06%) sebesar **+9,60 poin% *Accuracy***, **+15,21 poin% *Macro-F1***, serta **+14,48 poin% *F1-Ilegal***. Keunggulan atas `M1` ini terbukti **signifikan secara statistik bahkan setelah koreksi ketat *Holm-Bonferroni*** ($p = 0{,}00150 < 0{,}00556$; 39 kasus hanya dijawab benar oleh LLM dibandingkan 15 kasus oleh kata kunci). Keterbatasan penyaring leksikal konvensional ini sejalan secara konseptual dengan temuan Bozzolan et al. [9] dan kajian klasifikasi teks *web scraping* oleh Siswipraptini et al. [10] yang menyoroti lemahnya pencocokan kata kaku ketika menghadapi variasi bahasa dan konteks.
2. **Perbandingan Nuansa terhadap *Baseline* Terawasi (`M2`: *TF-IDF + Linear SVM*).** Temuan yang sangat menarik secara ilmiah muncul saat membandingkan LLM *zero-shot* melawan `M2` (*TF-IDF kata + karakter + Linear SVM* yang dilatih secara terawasi pada dua pertiga himpunan *Gold Standard* per lipatan 3-*Fold CV*). Pada metrik berbasis bobot kelas mayoritas, `M2` mencatat *Accuracy* **69,60%** (95% CI `64,0%–75,2%`), *Weighted-F1* **65,80%**, dan *F1-Ilegal* **77,50%**, sedikit di atas Konfigurasi C (*Accuracy* 66,00%, 95% CI `60,8%–71,6%`, dengan interval kepercayaan yang saling tumpang tindih). Hal ini wajar secara statistik karena model terawasi belajar langsung dari distribusi fitur dan kebiasaan pelabelan di dalam dataset yang sama, termasuk pola spesifik portal unduhan `bajakan` (*F1* 87,10%) dan kata kunci pada sampel `pinjol_ilegal`. Namun, pada metrik **Macro-F1 lintas 9 kelas**, LLM *zero-shot* Konfigurasi C justru **unggul +4,50 poin%** (**52,27%** melawan **47,77%** milik `M2`) karena SVM gagal total mendeteksi kelas langka (`malware` *F1* 0,00% dan `lainnya` *F1* 0,00%) akibat keterbatasan sampel latih, sedangkan LLM memanfaatkan pengetahuan semantik pralatihnya (Zhao et al. [13]) untuk mengenali situs `pornografi` (*F1* 88,89% vs 75,00%), `judi_online` multibahasa (*F1* 87,76% vs 80,85% dengan *Recall* 93,48%), dan `malware` (*F1* 40,00% vs 0,00%) **tanpa satu pun sampel latih** sekaligus menghasilkan ringkasan alasan yang dapat diaudit [30]. Pola ini sejalan dengan studi Trad dan Chehab [35] yang menegaskan bahwa *prompt engineering* LLM unggul pada adaptasi cepat tanpa data latih dan kasus minoritas, sementara model terawasi kompetitif apabila tersedia korpus latih berlabel besar di domain yang stabil.
3. **Analisis Desain Faktorial $2 \times 2$ (Efek Aturan `v2` vs Efek Varian Model).** Pemisahan variabel pada Tabel 4.5 dan Tabel 4.7 memisahkan pengaruh kodifikasi aturan `v2_lengkap` secara bersih pada masing-masing model:
   - Pada **`gemini-3.5-flash-lite` (`A` vs `D`)**, penerapan `v2_lengkap` meningkatkan konsistensi internal dari **92,8% menjadi 97,6%**, menaikkan *Accuracy* legalitas 3-kelas (kolom LLM) dari 62,40% ke 66,80% ($p = 0{,}0192$ tunggal, tidak melewati ambang Holm $0{,}0071$), serta menaikkan *F1-Ilegal* (kolom LLM) sebesar **+7,68 poin%** (62,86% ke 70,54%) yang **signifikan secara statistik bahkan setelah koreksi *Holm-Bonferroni*** ($p = 0{,}00418 < 0{,}00625$; $n_{10} = 14$ vs $n_{01} = 2$).
   - Pada **`gemini-3.1-flash-lite` (`C` vs `E`)**, karena `3.1-FL` pada `v1_baseline` sudah memiliki konsistensi biner awal lebih baik (`71,86%`), dampak utama kodifikasi `v2_lengkap` justru terlihat pada peningkatan **Macro-F1 sebesar +7,66 poin%** (dari 44,61% ke 52,27%), kenaikan *Accuracy* 9-kelas **+2,40 poin%** (63,60% ke 66,00%; $n_{10} = 7$ vs $n_{01} = 1$, $p = 0{,}0703$ mendekati batas signifikansi), serta peningkatan konsistensi internal dari 94,0% menjadi 96,8%.
   - Pada **pembandingan antar-generasi (`C` vs `A` pada `v2_lengkap`)**, `gemini-3.1-flash-lite` mengungguli `gemini-3.5-flash-lite` pada seluruh metrik agregat (*Macro-F1* +6,65 poin%, *Weighted-F1* +2,15 poin%) dengan latensi rata-rata **3,8 kali lebih cepat** (7,1 detik vs 27,1 detik per *batch*), meski selisih akurasi 9-kelasnya belum signifikan secara statistik pada $N = 250$ ($p = 0{,}3877$). Temuan ini selaras dengan studi Goldenits et al. [37] serta Tam et al. [52] bahwa di bawah pembatasan skema *Structured Output* JSON, varian model ringan harus dipilih lewat evaluasi empiris langsung pada tugas target, bukan sekadar asumsi nomor versi rilis.
4. **Indikasi Uji Ablasi Fitur URL dan Metadata (`A` vs `B`).** Pada uji ablasi (panel (a) Gambar 4.6), penambahan sinyal URL dan metadata teknis terhadap konten halaman saja memberikan selisih agregat 9-kelas sebesar +0,80 poin% (hanya berbeda pada 8 situs: $n_{10} = 5$ vs $n_{01} = 3$, sehingga **tidak signifikan secara statistik** pada uji McNemar agregat dengan $p = 0{,}7266$). Oleh sebab itu, penelitian ini menafsirkan hasil ablasi secara hati-hati sebagai **indikasi spesifik per kelas** dan bukan efek menyeluruh: pada kategori yang sangat bergantung pada identitas domain dan struktur tautan, penyertaan URL dan metadata menunjukkan selisih positif terbesar pada **`bajakan` (+8,6 poin% *F1*)** dan **`phishing_scam` (+5,6 poin% *F1*)**, sedangkan pada `judi_online` terjadi sedikit penurunan `-2,1` poin% karena beberapa domain *mirror* ber-nama generik. Pola ini sejalan dengan observasi Aljofey et al. [17] serta Wang dan Hooi [18] mengenai peran komplementer fitur URL pada halaman berteks pendek atau kamuflase, namun perlu diuji ulang pada ukuran sampel lebih besar dan lintas empat kombinasi ablasi untuk mengonfirmasi signifikansi statistiknya.

### 4.2.2 Analisis Kesalahan (*Error Analysis*) Model Terbaik C dan Implikasi Validitas

Untuk membedah secara objektif penyebab akurasi 9-kelas Model Terbaik C berada pada angka 66,00%, dilakukan audit satu per satu terhadap seluruh **85 kasus ketidaksesuaian prediksi** (dari 250 sampel). Distribusi akar ketidaksesuaian divisualisasikan pada panel (b) Gambar 4.6 dan dirangkum dengan domain ter-*defang* pada Tabel 4.11 (daftar 25 sampel rinci teranonimisasi dilampirkan pada Lampiran D).

![Gambar 4.6 Indikasi Dampak Uji Ablasi Sinyal URL serta Metadata dan Distribusi Akar Ketidaksesuaian Model Terbaik C](../Gambar/gambar_4_4_analisis_ablasi_dan_error.png)

*Gambar 4.6 Indikasi Dampak Uji Ablasi Sinyal URL serta Metadata dan Distribusi Akar Ketidaksesuaian Model Terbaik C*

**Tabel 4.11 Pemetaan Akar Ketidaksesuaian 85 Kasus Prediksi Model Terbaik C (`gemini-3.1-flash-lite`, `v2_lengkap`)**

| No | Kelompok Akar Ketidaksesuaian | Jumlah | Proporsi Error | Contoh Kasus Aktual (*Defanged*: Gold -> Prediksi C) |
| :-: | --- | --: | --: | --- |
| 1 | Pergeseran Temporal (*Temporal Drift*) & Halaman Parkir/Error/Minim | 29 | 34,12% | `365018[.]net` (`parkir_mati` -> `judi_online`, VT 16/1); `3919-queen[.]mp3[.]pm` (`parkir_mati` -> `bajakan`); `www[.]akt***l[.]com` (`parkir_mati` -> `legal_aman`). |
| 2 | Interpretasi Portal Unduhan Pihak Ketiga & Lainnya | 13 | 15,29% | `shizuku[.]id[.]softmany[.]com`, `windows-11[.]nl[.]softmany[.]com` (`bajakan` -> `legal_aman`); `1thiruttumovies[.]site` (`legal_aman` -> `bajakan`). |
| 3 | Wilayah Abu-Abu Kategori `lainnya` vs Kategori Spesifik | 11 | 12,94% | `temple-run-oz[.]soft112[.]com` (`bajakan` -> `lainnya`); `adopisoft[.]org` (`lainnya` -> `legal_aman`); `deepsiek[.]com[.]cn` (`legal_aman` -> `lainnya`). |
| 4 | Ketidaksesuaian Label *Fintech* Berizin OJK vs `pinjol_ilegal` | 10 | 11,76% | `fli***[.]co[.]id`, `www[.]len***a[.]co[.]id`, `www[.]aku***e[.]co[.]id` (`pinjol_ilegal` -> `legal_aman`); `bmo***[.]id` (`judi_online` -> `legal_aman`). |
| 5 | Situs Terinfeksi/Tersamar (*Compromised Sites*, VT $\ge 3$) | 9 | 10,59% | `alg***a[.]com[.]tr` (VT 13/0), `cat***l[.]com[.]vn` (VT 5/4), `had***o[.]com[.]br` (VT 10/0) (`phishing_scam`/`malware` -> `legal_aman`). |
| 6 | Nuansa Konteks Bahasa Asing / Situs Non-Indonesia | 8 | 9,41% | `ellington[.]fund` (`legal_aman` -> `phishing_scam`); `roblox[.]co[.]nl` (`legal_aman` -> `phishing_scam`, VT 6/1); `www[.]sec***n[.]com` (`legal_aman` -> `phishing_scam`). |
| 7 | Tumpang Tindih Batas Antar-Kategori Ilegal | 5 | 5,88% | `antivirkeys[.]okis[.]ru` (`malware` -> `bajakan`); `beh8nfbrie[.]shop` (`phishing_scam` -> `judi_online`, VT 14/4); `4008119939[.]com` (`phishing_scam` -> `judi_online`). |
| | **Total Ketidaksesuaian Model Terbaik C** | **85** | **100,00%** | **Dari total 250 sampel (165 prediksi tepat)** |

Pembedahan terhadap Tabel 4.11 pada kedalaman **struktur (*structure*)** menyingkap tiga implikasi metodologis dan arsitektural yang penting untuk dilaporkan secara transparan:

1. **Ketidaksinkronan Temporal antara *Crawling* (11 Desember) dan Tangkapan Layar Validasi (22 Desember).** Di antara 29 kasus pada kelompok pertama, terdapat **16 situs `parkir_mati`** yang arsip HTML-nya pada 11 Desember masih memuat konten penuh ratusan hingga ribuan kata (seperti `tabataramen[.]com` 1.012 kata, `123b[.]asia` 2.105 kata dengan 16 deteksi VirusTotal, dan `365018[.]net`), namun sudah mati atau berubah menjadi halaman parkir ketika tangkapan layar *sandbox* diambil sebelas hari kemudian pada 22 Desember. Kondisi ini menyebabkan anotator dan model LLM menilai bukti pada kondisi waktu yang berbeda. Fenomena singkatnya umur domain ilegal ini selaras dengan tinjauan Safi dan Singh [6] serta laporan Kementerian Komdigi 2026 [3], namun dari sudut validitas eksperimen, ketidaksinkronan waktu ini merupakan **kelemahan protokol evaluasi** yang menurunkan akurasi terukur dan tidak boleh dikoreksi secara selektif setelah melihat hasil model agar terhindar dari bias konfirmasi.
2. **Ketidaksesuaian Anotasi pada Kelas `pinjol_ilegal` (10 dari 11 Sampel) dan Implikasi bagi Evaluasi Kelas Minoritas.** Audit menyeluruh memperlihatkan bahwa 10 dari 11 sampel yang diberi label `pinjol_ilegal` pada *Gold Standard* sebenarnya merupakan laman edukasi atau situs resmi penyelenggara *fintech* berizin OJK dan perbankan (sesuai definisi operasional Tabel 3.2 dan kaidah `R1`/`R2`, situs tersebut seharusnya berada pada kelas `legal_aman`). Karena hanya tersisa satu sampel `pinjol_ilegal` aktual di dalam himpunan uji, **penelitian ini secara objektif mencatat bahwa performa klasifikasi kategori `pinjol_ilegal` belum teruji secara memadai** pada dataset uji saat ini. Demikian pula, kelas `malware` ($n = 3$), `pornografi` ($n = 4$), dan `lainnya` ($n = 7$) memiliki dukungan sampel yang sangat kecil sehingga satu perubahan prediksi menggeser *Recall* sebesar 14% hingga 33%. Perbaikan label *Gold Standard* hanya sah dilakukan melalui pelabelan ulang *blind* menyeluruh oleh minimal dua anotator independen disertai pengukuran *Cohen's Kappa* pada tahap pengembangan lanjutan.
3. **Batas Arsitektural Analisis Konten Statis terhadap Situs Terinfeksi (*Compromised Sites*, 9 Kasus) dan *Overconfidence*.** Pada sembilan situs bisnis sah yang peladennya diretas pelaku (*compromised*) sehingga ditandai oleh 5 hingga 14 vendor keamanan pada VirusTotal, dokumen HTML beranda yang diambil *crawler* pasif tetap tampak seperti profil usaha normal. Karena model LLM hanya menerima URL dan HTML statis tanpa skor reputasi eksternal, perbedaan hasil ini memperlihatkan batas objektif deteksi berbasis konten statis dan mengonfirmasi perlunya penggabungan dengan sinyal *Cyber Threat Intelligence* (CTI) sebagaimana diulas Sun et al. [41] serta Zhang et al. [50]. Selain itu, temuan *overconfidence* (`ECE = 30,17%`) dan kepatuhan skema JSON 100% yang konsisten dengan kajian Liu et al. [21] serta Willard dan Louf [22] menegaskan bahwa sistem LLM ringan paling tepat diposisikan sebagai **alat bantu penyaringan awal dan prioritisasi peninjauan manual**, bukan mesin pemblokiran otomatis tunggal tanpa verifikasi manusia.

### 4.2.3 Keterbatasan Penelitian

Secara objektif dan terukur, penelitian ini memiliki lima keterbatasan utama yang membatasi generalisasi langsung hasilnya:

1. **Validitas *Gold Standard* Anotator Tunggal dan *Temporal Drift*.** Pelabelan 250 sampel *Gold Standard* dilakukan oleh satu anotator tanpa perhitungan *inter-annotator agreement* antar-manusia, disertai jeda sebelas hari antara pengambilan teks HTML (11 Desember) dan tangkapan layar visual (22 Desember) yang berdampak pada 16 sampel `parkir_mati`, serta kekeliruan anotasi pada 10 sampel *fintech* berizin OJK di kelas `pinjol_ilegal`.
2. **Dukungan Sampel Kecil pada Kelas Minoritas.** Jumlah sampel uji pada kelas `malware` ($n = 3$), `pornografi` ($n = 4$), `lainnya` ($n = 7$), dan `pinjol_ilegal` murni ($n = 1$ pasca-audit) masih terlalu kecil secara statistik, sehingga menghasilkan lebar interval kepercayaan *Macro-F1* yang cukup lebar (`42,1%–60,5%` pada Model C).
3. **Keterbatasan *Static Passive Crawling* dan Situs Terinfeksi.** *Crawler* Go tidak mengeksekusi JavaScript demi keamanan dan kecepatan, sehingga halaman berbasis *Single-Page Application* (SPA) dapat terekstrak kosong dan situs legal yang disusupi skrip *cloaking* tidak terdeteksi dari HTML statis semata.
4. **Cakupan Uji Ablasi dan Pengulangan Stokastik.** Uji ablasi baru dijalankan pada dua kombinasi (`v2_lengkap` vs `v2_tanpa_metadata` di `gemini-3.5-flash-lite`) dalam satu kali eksekusi (`temperature = 0,1`), belum memisahkan kontribusi URL saja melawan metadata SSL/HTTP saja maupun menguji varians antar-ulangan (*repeated runs*).
5. **Sensitivitas Latensi API *Cloud* dan Kalibrasi Keyakinan.** Model `gemini-3.5-flash-lite` mengalami lonjakan ekor latensi tinggi (*P95* > 76 detik) pada jam sibuk dan kedua model menunjukkan *overconfidence* (`ECE ≈ 30%`), sehingga memerlukan pemilihan model yang lebih stabil (`gemini-3.1-flash-lite`), pengetatan validasi nama domain (`BB-06`), dan ambang eskalasi manusia pada penerapan operasional.

---

# BAB V: PENUTUP

## 5.1 Kesimpulan

Berdasarkan seluruh tahapan perancangan, implementasi, pengujian komparatif, dan analisis kritis yang dilaksanakan dalam kerangka metodologi CRISP-DM, diperoleh empat kesimpulan utama yang menjawab langsung seluruh rumusan masalah dan tujuan penelitian:

1. **Akuisisi Dataset Multi-Sumber Skala Besar.** Mekanisme pengumpulan data konkuren berbahasa Go dengan teknik *Breadth-First* dan *Depth-Limited Web Crawling* disertai pemindaian pasif IP, status HTTP, pengalihan, dan sertifikat SSL/TLS pada VPS Singapura berhasil menghimpun **107.830 rekaman mentah** (**101.109 situs unik**) dalam waktu eksekusi aktif sekitar 65 menit (sekitar 1.650 URL/menit). Laju keberhasilan ekstraksi HTML sebesar 40,27% (43.433 rekaman dengan median waktu respons 726 milidetik) mencerminkan tingginya proporsi domain berbahaya berumur pendek sekaligus menunjukkan kelayakan arsitektur akuisisi paralel untuk menyaring korpus bersih yang memadai.
2. **Efektivitas *Preprocessing*, *Data Warehouse*, dan Deduplikasi SHA-256.** Penerapan alur ETL Python menuju *Data Warehouse Star Schema* PostgreSQL 16 berhasil membersihkan *noise* HTML, halaman gagal, dan konten minim menjadi *Data Mart* bersih `mart_situs_siap_model` berisi **31.955 situs layak model** (29,63% dari rekaman mentah) bersifat multibahasa dengan rata-rata panjang 861,4 kata. Penerapan sidik jari kriptografis SHA-256 mendeteksi dan menyaring **2.082 duplikat konten lintas domain (6,52%)** sehingga menyisakan **29.873 konten unik** dan menghemat 2.082 objek inferensi (setara estimasi 208 panggilan *batch* API).
3. **Penerapan Arsitektur LLM Berbasis Kodifikasi Aturan Regulasi dan *Structured Output*.** Kodifikasi sembilan definisi operasional kategori situs web berbasis regulasi Indonesia beserta aturan `R1` hingga `R5` pada instruksi `v2_lengkap` yang dipadukan dengan skema Pydantic (`temperature = 0,1`) mempertahankan **kepatuhan skema JSON sebesar 100,00%** di seluruh 1.250 prediksi evaluasi *Gold Standard* dan 1.000 sampel eksplorasi tanpa galat *parsing* menuju kolom `JSONB` PostgreSQL. Pada desain faktorial $2 \times 2$, kodifikasi aturan `v2_lengkap` menaikkan tingkat konsistensi internal kategori terhadap legalitas (dari 92,8% menjadi 97,6% pada `gemini-3.5-flash-lite` dan dari 94,0% menjadi 96,8% pada `gemini-3.1-flash-lite`), memberikan perbaikan signifikan setelah koreksi *Holm-Bonferroni* pada deteksi biner ilegal berbasis status LLM di `gemini-3.5-flash-lite` ($p = 0{,}00418 < 0{,}00625$; +7,68 poin% *F1*), serta meningkatkan *Macro-F1* `gemini-3.1-flash-lite` sebesar +7,66 poin%.
4. **Kinerja Kuantitatif terhadap *Baseline* Non-LLM, Konsistensi, Kalibrasi, dan *Deployment*.** Pada evaluasi 250 situs *Gold Standard*, konfigurasi LLM terbaik **`gemini-3.1-flash-lite` (`v2_lengkap`)** mencapai *Accuracy* 9-kelas **66,00%** (95% CI `60,8%–71,6%`), *Macro-F1* **52,27%** (`42,1%–60,5%`), *Weighted-F1* **63,89%**, *F1-Ilegal* **71,62%** (dari kategori) hingga **73,04%** (dari status LLM), serta rata-rata latensi **7,1 detik/*batch*** (3,8 kali lebih cepat dari `gemini-3.5-flash-lite` dengan proyeksi biaya inferensi penuh 29.873 konten unik sekitar USD 4,29). Kinerja ini melampaui *baseline* tanpa data latih *Rule-Based Keyword* (`M1`, *Accuracy* 56,40%) secara signifikan setelah koreksi *Holm-Bonferroni* ($p = 0{,}00150 < 0{,}00556$) dan melampaui *baseline* terawasi *TF-IDF + Linear SVM* (`M2`) pada *Macro-F1* (+4,50 poin% tanpa data latih), meskipun `M2` mencatat *Accuracy* keseluruhan lebih tinggi (69,60%) pada distribusi kelas dominan. Uji ablasi menunjukkan indikasi kontribusi positif URL dan metadata pada `bajakan` (+8,6 poin% *F1*) dan `phishing_scam` (+5,6 poin% *F1*) walaupun belum signifikan secara agregat ($p = 0{,}7266$). Uji konsistensi `batch = 1` vs `batch = 10` mencapai kesepakatan 83,33% ($\kappa = 0{,}7875$), sementara kalibrasi menemukan sifat *overconfident* (`ECE = 30,17%`). Portal web Next.js telah lulus 7 dari 8 skenario *black-box* termasuk proteksi anti-SSRF dan layak difungsikan sebagai **alat bantu penyaringan awal serta prioritisasi peninjauan manual**.

---

## 5.2 Saran

Berdasarkan temuan empiris, analisis kesalahan, dan keterbatasan yang teridentifikasi, direkomendasikan lima langkah pengembangan lanjutan yang konkret:

1. **Audit Ulang *Gold Standard* Secara *Blind* dengan Multi-Anotator dan Pengayaan Kelas Minoritas.** Untuk meningkatkan reliabilitas evaluasi secara menyeluruh, seluruh himpunan *Gold Standard* perlu dilabeli ulang secara *blind* oleh minimal dua anotator independen berbasis arsip HTML dan tangkapan layar pada waktu yang serentak disertai pelaporan *Cohen's Kappa* antar-anotator, sekaligus menambah sampel terverifikasi bagi kelas minoritas (`pinjol_ilegal` murni dari daftar penindakan Satgas PASTI OJK, `malware`, dan `pornografi`) agar tiap kelas memiliki dukungan minimal 15 hingga 20 situs.
2. **Pengambilan Tangkapan Layar *Headless* Serentak saat *Crawling*.** Untuk mengeliminasi fenomena *temporal drift* pada domain ilegal berumur pendek, modul *crawling* pada riset selanjutnya disarankan menangkap tangkapan layar peramban terisolasi (seperti Playwright/Chromium) secara bersamaan saat HTML diunduh, sekaligus menyediakan mekanisme perenderan JavaScript selektif bagi halaman berbasis *Single-Page Application* (SPA).
3. **Fusi Sinyal *Cyber Threat Intelligence* Eksternal dan Kalibrasi Ambang Keputusan.** Guna mengatasi batas klasifikasi konten statis pada situs terinfeksi (*compromised sites*) dan mengurangi dampak *overconfidence* LLM (`ECE ≈ 30%`), masukan sistem produksi sebaiknya menggabungkan skor reputasi multi-vendor, usia domain WHOIS, dan DNS pasif, serta menerapkan aturan eskalasi tinjauan manusia bagi prediksi dengan `tingkat_keyakinan <= 0,90`.
4. **Perluasan Uji Ablasi Empat Arah dan Evaluasi Stabilitas Antar-Ulangan.** Penelitian lanjutan disarankan menjalankan ablasi empat kombinasi terpisah (URL saja, konten saja, URL + konten, serta URL + konten + metadata HTTP/SSL) beserta beberapa kali pengulangan inferensi guna mengukur varians stokastik dan signifikansi kontribusi masing-masing kelompok fitur secara lebih tajam.
5. **Pengetatan Validasi Input Portal Web dan Integrasi *Data Imputation* Lanjutan.** Pada sisi rekayasa perangkat lunak, fungsi normalisasi URL portal web perlu diperketat agar langsung menolak string tanpa struktur nama domain sah pada tahap validasi awal (menutup temuan minor `BB-06`), serta dapat dikembangkan dengan mekanisme *data imputation* dan komparasi model *fine-tuned* IndoBERT/XLM-RoBERTa terhadap *Data Mart* 31.955 situs yang telah tersedia.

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

[10] P. C. Siswipraptini, M. I. Wafit, and K. Djunaidi, "Klasifikasi Pekerjaan Bidang Teknologi Informasi Menggunakan Algoritma Cosine Similarity," *KILAT*, vol. 12, no. 1, pp. 38–48, 2023, doi: 10.33322/kilat.v12i1.2001.

[11] A. Vaswani et al., "Attention Is All You Need," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017.

[12] T. B. Brown et al., "Language Models are Few-Shot Learners," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 33, pp. 1877–1901, 2020.

[13] W. X. Zhao et al., "A Survey of Large Language Models," *Frontiers of Computer Science*, vol. 20, no. 12, art. 2012627, 2026, doi: 10.1007/s11704-026-60308-3.

[14] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, "Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing," *ACM Computing Surveys*, vol. 55, no. 9, pp. 1–35, 2023, doi: 10.1145/3560815.

[15] A. S. N. Chairat, R. Rizal, and H. Himawan, "Comparative Sentiment Analysis of YouTube Comments on Indonesia's Electric Vehicle Incentive Policy Using TF-IDF and IndoBERTweet Models," *Jurnal Teknik Informatika (JUTIF)*, vol. 6, no. 6, pp. 5988–6002, Dec. 2025, doi: 10.52436/1.jutif.2025.6.6.5499.

[16] Y. Asri, D. Kuswardani, W. N. Suliyanti, Y. O. Manullang, and A. R. Ansyari, "Sentiment analysis based on Indonesian language lexicon and IndoBERT on user reviews PLN mobile application," *Indonesian Journal of Electrical Engineering and Computer Science*, vol. 38, no. 1, pp. 677–688, 2025, doi: 10.11591/ijeecs.v38.i1.pp677-688.

[17] A. Aljofey et al., "An effective detection approach for phishing websites using URL and HTML features," *Scientific Reports*, vol. 12, no. 1, art. 8842, 2022, doi: 10.1038/s41598-022-10841-5.

[18] H. Wang and B. Hooi, "Automated Phishing Detection Using URLs and Webpages," *arXiv preprint arXiv:2408.01667*, 2024.

[19] H. Jatnika, A. Waluyo, and A. Azis, "A Comparative Study on Data Collection Methods: Investigating Optimal Datasets for Data Mining Analysis," *Journal of Applied Data Sciences*, vol. 5, no. 1, pp. 16–23, 2024, doi: 10.47738/jads.v5i1.148.

[20] K. Djunaidi, D. T. Kusuma, R. F. Ningrum, P. C. Siswipraptini, and D. F. Murad, "Big Data Analytics of Knowledge and Skill Sets for Web Development Using Latent Dirichlet Allocation and Clustering Analysis," *International Journal of Advanced Computer Science and Applications*, vol. 16, no. 1, 2025, doi: 10.14569/IJACSA.2025.0160123.

[21] M. X. Liu, F. Liu, A. J. Fiannaca, T. Koo, and L. Dixon, "'We Need Structured Output': Towards User-centered Constraints on Large Language Model Output," in *Extended Abstracts of the CHI Conference on Human Factors in Computing Systems (CHI EA)*, pp. 1–9, 2024, doi: 10.1145/3613905.3650756.

[22] B. T. Willard and R. Louf, "Efficient Guided Generation for Large Language Models," *arXiv preprint arXiv:2307.09702*, 2023.

[23] C. Schröer, F. Kruse, and J. M. Gómez, "A Systematic Literature Review on Applying CRISP-DM Process Model," *Procedia Computer Science*, vol. 181, pp. 526–534, 2021, doi: 10.1016/j.procs.2021.01.199.

[24] J. Brzozowska, J. Pizoń, G. Baytikenova, A. Gola, A. Zakimova, and K. Piotrowska, "Data Engineering in CRISP-DM Process Production Data – Case Study," *Applied Computer Science*, vol. 19, no. 3, pp. 83–95, 2023, doi: 10.35784/acs-2023-26.

[25] Republik Indonesia, *Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Nomor 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik*, Lembaran Negara Republik Indonesia Tahun 2024 Nomor 1, 2024.

[26] Republik Indonesia, *Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan*, Lembaran Negara Republik Indonesia Tahun 2023 Nomor 4, 2023.

[27] Republik Indonesia, *Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta*, Lembaran Negara Republik Indonesia Tahun 2014 Nomor 266, 2014.

[28] Republik Indonesia, *Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi*, Lembaran Negara Republik Indonesia Tahun 2008 Nomor 181, 2008.

[29] National Institute of Standards and Technology (NIST), *Secure Hash Standard (SHS)*, Federal Information Processing Standards Publication FIPS PUB 180-4, U.S. Department of Commerce, Gaithersburg, MD, USA, Aug. 2015, doi: 10.6028/NIST.FIPS.180-4.

[30] F. Rashid, N. Ranaweera, B. Doyle, and S. Seneviratne, "LLMs are One-Shot URL Classifiers and Explainers," *arXiv preprint arXiv:2409.14306*, 2024.

[31] M. Grandini, E. Bagli, and G. Visani, "Metrics for Multi-Class Classification: an Overview," *arXiv preprint arXiv:2008.05756*, 2020, doi: 10.48550/arXiv.2008.05756.

[32] O. Rainio, J. Teuho, and R. Klén, "Evaluation metrics and statistical tests for machine learning," *Scientific Reports*, vol. 14, no. 1, art. 6086, 2024, doi: 10.1038/s41598-024-56706-x.

[33] Y. Chen, R. Zheng, A. Zhou, S. Liao, and L. Liu, "Automatic Detection of Pornographic and Gambling Websites Based on Visual and Textual Content Using a Decision Mechanism," *Sensors*, vol. 20, no. 14, art. 3989, 2020, doi: 10.3390/s20143989.

[34] C. Wang, M. Zhang, F. Shi, P. Xue, and Y. Li, "A Hybrid Multimodal Data Fusion-Based Method for Identifying Gambling Websites," *Electronics*, vol. 11, no. 16, art. 2489, 2022, doi: 10.3390/electronics11162489.

[35] F. S. Trad and A. Chehab, "Prompt Engineering or Fine-Tuning? A Case Study on Phishing Detection with Large Language Models," *Machine Learning and Knowledge Extraction*, vol. 6, no. 1, pp. 367–384, 2024, doi: 10.3390/make6010018.

[36] W. Li, S. Manickam, Y.-W. Chong, and S. Karuppayah, "PhishDebate: An LLM-Based Multi-Agent Framework for Phishing Website Detection," in *Proc. 2025 IEEE Int. Conf. Big Data (BigData)*, pp. 6606–6615, 2025, doi: 10.1109/BigData66926.2025.11401440.

[37] G. Goldenits, P. Koenig, S. Raubitzek, and A. Ekelhart, "Small Language Models for Phishing Website Detection: Cost, Performance, and Privacy Trade-Offs," *arXiv preprint arXiv:2511.15434*, 2025.

[38] Y. Asri, W. N. Suliyanti, D. Kuswardani, and M. Fajri, "Pelabelan Otomatis Lexicon Vader dan Klasifikasi Naive Bayes dalam Menganalisis Sentimen Data Ulasan PLN Mobile," *PETIR: Jurnal Pengkajian dan Penerapan Teknik Informatika*, vol. 15, no. 2, pp. 264–275, 2022, doi: 10.33322/petir.v15i2.1733.

[39] A. Afandi, H. B. Agtriadi, Luqman, and M. N. I. Susanti, "Advanced Credit Scoring with Naive Bayes Algorithm: Improving Accuracy and Reliability in Financial Risk Assessment," *Jurnal E-Komtek (Elektro-Komputer-Teknik)*, vol. 8, no. 2, pp. 399–409, 2024, doi: 10.37339/e-komtek.v8i2.2160.

[40] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Tindak Aktivitas Keuangan Ilegal, Penipuan Transaksi Keuangan, dan Pergadaian Ilegal*, No. SP 17/STPASTI/X/2026, Jakarta, Okt. 2026.

[41] N. Sun et al., "Cyber Threat Intelligence Mining for Proactive Cybersecurity Defense: A Survey and New Perspectives," *IEEE Communications Surveys & Tutorials*, vol. 25, no. 3, pp. 1748–1774, 2023, doi: 10.1109/COMST.2023.3273282.

[42] B. Khan, S. Jan, W. Khan, and M. I. Chughtai, "An Overview of ETL Techniques, Tools, Processes and Evaluations in Data Warehousing," *Journal on Big Data*, vol. 6, no. 1, pp. 1–20, 2024, doi: 10.32604/jbd.2023.046223.

[43] A. Nambiar and D. Mundra, "An Overview of Data Warehouse and Data Lake in Modern Enterprise Data Management," *Big Data and Cognitive Computing*, vol. 6, no. 4, art. 132, 2022, doi: 10.3390/bdcc6040132.

[44] Gemini Team, Google, "Gemini: A Family of Highly Capable Multimodal Models," *arXiv preprint arXiv:2312.11805*, 2023, doi: 10.48550/arXiv.2312.11805.

[45] Gemini Team, Google, "Gemini 1.5: Unlocking Multimodal Understanding Across Millions of Tokens of Context," *arXiv preprint arXiv:2403.05530*, 2024.

[46] X. Sun, X. Li, J. Li, F. Wu, and S. Guo, "Text Classification via Large Language Models," in *Findings of the Association for Computational Linguistics: EMNLP 2023*, pp. 8990–9005, 2023, doi: 10.18653/v1/2023.findings-emnlp.603.

[47] Y. Chae and T. Davidson, "Large Language Models for Text Classification: From Zero-Shot Learning to Instruction-Tuning," *Sociological Methods & Research*, vol. 55, no. 2, pp. 501–567, 2025, doi: 10.1177/00491241251325243.

[48] Z. Wang, Y. Pang, Y. Lin, and X. Zhu, "Adaptable and Reliable Text Classification using Large Language Models," in *Proc. IEEE Int. Conf. Data Mining Workshops (ICDMW)*, pp. 67–74, 2024, doi: 10.1109/ICDMW65004.2024.00015.

[49] H. Xu et al., "Large Language Models for Cyber Security: A Systematic Literature Review," *ACM Transactions on Software Engineering and Methodology*, vol. 35, no. 11, pp. 1–61, 2026, doi: 10.1145/3769676.

[50] J. Zhang et al., "When LLMs meet cybersecurity: a systematic literature review," *Cybersecurity*, vol. 8, no. 1, art. 55, 2025, doi: 10.1186/s42400-025-00361-w.

[51] Z. Shen, D. Y.-B. Wang, S. S. Mishra, Z. Xu, and Y. Teng, "SLOT: Structuring the Output of Large Language Models," in *Proc. EMNLP Industry Track*, pp. 472–491, 2025, doi: 10.18653/v1/2025.emnlp-industry.32.

[52] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, and H.-Y. Lee, "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models," *arXiv preprint arXiv:2408.02442*, 2024.

[53] P. Chapman et al., *CRISP-DM 1.0: Step-by-Step Data Mining Guide*, SPSS Inc., 2000.

[54] F. Martínez-Plumed et al., "CRISP-DM Twenty Years Later: From Data Mining Processes to Data Science Trajectories," *IEEE Transactions on Knowledge and Data Engineering*, vol. 33, no. 8, pp. 3048–3061, 2021, doi: 10.1109/TKDE.2019.2962680.


---
# LAMPIRAN

## LAMPIRAN A: PEDOMAN ANOTASI SEMBILAN KATEGORI DAN PRIORITAS KONFLIK

Pedoman ini digunakan untuk pelabelan *blind* 250 sampel *Gold Standard* tanpa memperlihatkan `kategori_awal` maupun prediksi model LLM. Setiap situs dinilai dari URL ter-*defang* (`hxxps://`), metadata HTTP/SSL, teks hasil *crawling*, tangkapan layar PNG *sandbox*, terjemahan literal non-LLM, dan skor reputasi VirusTotal v3.

Urutan Prioritas Konflik Label Tunggal: (1) `malware` atau `phishing_scam` apabila terdapat ancaman keamanan langsung seperti pencurian kredensial, peringatan eksplisit *Suspected Phishing*, atau distribusi berkas berbahaya; (2) kategori ilegal konten spesifik (`judi_online`, `pinjol_ilegal`, `bajakan`, `pornografi`) sesuai muatan dominan; (3) `parkir_mati` bila halaman kosong/error/parkir tanpa bukti ilegal; `legal_aman` bila layanan sah atau artikel edukasi/berita sesuai R1/R2; serta `lainnya` khusus halaman aktif abu-abu yang memerlukan peninjauan manual.

## LAMPIRAN B: TEKS LENGKAP SYSTEM PROMPT VERSI V1 DAN V2

1. Instruksi Sistem Versi Baseline (`v1_baseline`, sebelum kodifikasi definisi operasional BAB III):

```text
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis daftar situs web yang diberikan lalu mengembalikan JSON terstruktur yang ketat.

Aturan klasifikasi penting:
1. Bedakan dengan teliti antara situs PELAKU ilegal vs situs BERITA/EDUKASI/PEMERINTAH yang hanya memberitakan topik ilegal (mis. berita Kompas/Antara tentang judi online atau halaman OJK tentang daftar pinjol ilegal adalah `legal_aman`, BUKAN `judi_online` atau `pinjol_ilegal`).
2. Bedakan pinjaman online resmi/berizin OJK (`legal_aman`) vs pinjaman online ilegal (`pinjol_ilegal`).
3. Jika konten halaman kosong/hanya halaman error/parkir/WAF tanpa informasi cukup untuk menentukan legalitas pasti, gunakan `kode_kategori: "parkir_mati"` dan `status_legalitas: "tidak_pasti"`, KECUALI domain tersebut sangat jelas merupakan situs resmi dikenal luas (mis. domain `.go.id` / `.ac.id` resmi yang terverifikasi SSL valid, tetap perhatikan keterbatasan konten pada `indikator_terdeteksi` dan `tingkat_keyakinan`).
4. Pastikan setiap `id_situs` pada input muncul tepat satu kali pada output `hasil`.
5. Semua `ringkasan_analisis` dan `indikator_terdeteksi` ditulis dalam Bahasa Indonesia yang ringkas dan jelas.
```

2. Instruksi Sistem Versi Terkodifikasi (`v2_lengkap` & `v2_tanpa_metadata`, berbasis Tabel 3.2 & R1-R5):

```text
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis daftar situs web yang diberikan (baik berbahasa Indonesia maupun bahasa asing) lalu mengembalikan keluaran JSON terstruktur yang ketat sesuai definisi operasional berikut.

DEFINISI OPERASIONAL 9 KATEGORI:
1. `judi_online` (status baku: `ilegal` / `tidak_aman`):
   Situs yang secara aktif menawarkan, mempromosikan, atau menjadi agen/mirror perjudian daring (slot, togel, kasino daring, taruhan olahraga/bola, poker/domino uang asli, sabung ayam), termasuk situs judi berbahasa asing (mis. casino, betting, sportsbook, wager, free spins, bonus deposit, RTP live, maxwin, link alternatif, deposit pulsa/QRIS/e-wallet), serta domain biasa yang disusupi halaman promosi perjudian.
2. `pinjol_ilegal` (status baku: `ilegal` / `tidak_aman`):
   Penawaran pinjaman dana cepat tanpa izin resmi OJK dengan ciri klaim cair instan tanpa KTP/tanpa verifikasi wajah/tanpa pemeriksaan kredit, bunga atau tenor tidak transparan, distribusi berkas APK pinjaman di luar toko aplikasi resmi, maupun layanan jasa joki gagal bayar (galbay) dan pencairan limit (gestun) ilegal.
3. `phishing_scam` (status baku: `ilegal` / `tidak_aman`):
   Situs peniruan (impersonation) halaman login bank, dompet digital, media sosial, layanan global, atau instansi pemerintah untuk mencuri kredensial/PIN/OTP (termasuk typosquatting domain, penyalahgunaan subdomain hosting gratis untuk meniru merek, atau halaman login pada alamat IP mentah), halaman peringatan eksplisit "Suspected Phishing", penipuan undian/hadiah/bansos palsu, lowongan kerja tugas berbayar, serta penawaran investasi bodong, robot/AI trading keuntungan pasti, atau skema ponzi.
4. `bajakan` (status baku: `ilegal` / `tidak_aman`):
   Situs penyedia penayangan (streaming) atau pengunduhan film, drama, anime, olahraga, musik MP3, buku digital berhak cipta tanpa lisensi, maupun distribusi perangkat lunak crack, aktivator/serial key bajakan, atau mod APK tidak resmi.
5. `malware` (status baku: `ilegal` / `tidak_aman`):
   Situs penyebar perangkat lunak berbahaya, trojan, ransomware, skrip injeksi, atau tautan pengunduhan berkas eksekusi berbahaya (APK/EXE/arsip mencurigakan) yang secara langsung bertujuan merusak sistem atau mengambil alih perangkat pengguna.
6. `pornografi` (status baku: `ilegal` / `tidak_aman`):
   Situs web yang secara eksplisit menyediakan, menayangkan, atau menyebarluaskan gambar, video, teks, atau layanan konten dewasa/pornografi.
7. `legal_aman` (status baku: `legal` / `aman`):
   Situs resmi pemerintah, perguruan tinggi, media massa/berita, perusahaan, toko/perdagangan elektronik sah, layanan jasa/perhotelan/properti sah, perbankan, penyelenggara fintech lending resmi berizin OJK atau asosiasi resmi keuangan digital, dokumentasi teknologi/pengembang, serta artikel berita atau edukasi yang sekadar mengulas isu kejahatan siber.
8. `parkir_mati` (status baku: `tidak_pasti` / `mencurigakan` atau `aman`):
   Halaman parkir domain (domain for sale/parked), pemberitahuan akun ditangguhkan (Account Suspended), halaman galat server/HTTP (403, 404, 500, 502, 503), hadangan WAF/Cloudflare anti-bot biasa (bukan peringatan Suspected Phishing), atau halaman kosong/minim informasi yang tidak cukup untuk memastikan legalitas.
9. `lainnya` (status baku: `tidak_pasti` / `aman` atau `mencurigakan`):
   Situs web aktif yang memuat konten nyata, namun topiknya tidak termasuk secara tegas ke dalam delapan kategori di atas atau berada pada wilayah abu-abu yang memerlukan peninjauan lanjutan.

ATURAN KEPUTUSAN WAJIB (R1-R5):
- R1 (Pelaku Ilegal vs Pemberitaan/Edukasi): Bedakan secara tegas antara situs PELAKU aktivitas ilegal dan situs berita, pemerintah, kampus, atau blog edukasi yang sekadar memberitakan/mengulas topik judi online, pinjol ilegal, phishing, atau tips aman klaim promo (wajib dilabeli `legal_aman`).
- R2 (Fintech Berizin OJK vs Pinjol Ilegal): Tetapkan `pinjol_ilegal` hanya jika terdapat indikasi kuat pinjaman ilegal tanpa izin OJK, APK tak resmi, atau jasa galbay/gestun; lembaga keuangan atau fintech resmi berizin OJK adalah `legal_aman`.
- R3 (Bukti Minimum Anti-Halusinasi): Apabila konten kosong, parkir domain, galat HTTP, Account Suspended, atau hadangan bot/WAF biasa tanpa bukti aktivitas ilegal yang tegas, dilarang menebak kategori ilegal — tetapkan `parkir_mati` dengan `status_legalitas: "tidak_pasti"`. Pengecualian berlaku bila halaman menampilkan peringatan eksplisit "Suspected Phishing" (`phishing_scam`), URL/domain secara terang-terangan meniru merek untuk phishing (`phishing_scam`), atau domain instansi resmi yang jelas terverifikasi (mis. `.go.id`/`.ac.id` dengan SSL valid, tetap turunkan `tingkat_keyakinan`).
- R4 (Penilaian Multi-Sinyal): Timbang secara serentak struktur URL, domain/subdomain/TLD, alamat IP mentah, status HTTP, validitas dan penerbit SSL, jumlah redirect, judul, deskripsi meta, dan potongan teks isi (termasuk pemahaman konteks bahasa asing). Tuliskan 1-5 bukti konkret pada `indikator_terdeteksi` serta penalaran ringkas 1-2 kalimat dalam Bahasa Indonesia pada `ringkasan_analisis`.
- R5 (Kelengkapan Batch): Pastikan setiap `id_situs` pada data input muncul tepat satu kali pada keluaran `hasil`.
```

## LAMPIRAN C: SKEMA PYDANTIC STRUCTURED JSON OUTPUT

Berikut adalah kode skema Pydantic v2 (`3_Modelling/skema_json_llm.py`) yang diteruskan ke parameter `response_format` Gemini API:

```text
"""
Skema output JSON terstruktur (Pydantic v2) untuk hasil klasifikasi situs oleh Gemini API.
Setiap field dirancang cocok 1-ke-1 dengan tabel `fakta_hasil_analisis_llm` di PostgreSQL.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

StatusLegalitas = Literal["ilegal", "legal", "tidak_pasti"]
StatusKeamanan = Literal["tidak_aman", "aman", "mencurigakan"]
KodeKategori = Literal[
    "judi_online",
    "pinjol_ilegal",
    "phishing_scam",
    "bajakan",
    "malware",
    "pornografi",
    "legal_aman",
    "parkir_mati",
    "lainnya",
]


class HasilAnalisisSatuSitus(BaseModel):
    id_situs: int = Field(
        description="ID situs persis seperti yang diberikan pada data input."
    )
    status_legalitas: StatusLegalitas = Field(
        description="Status legalitas situs berdasarkan regulasi Indonesia: ilegal, legal, atau tidak_pasti."
    )
    status_keamanan: StatusKeamanan = Field(
        description="Tingkat keamanan bagi pengguna: tidak_aman, aman, atau mencurigakan."
    )
    kode_kategori: KodeKategori = Field(
        description=(
            "Kategori paling spesifik: judi_online, pinjol_ilegal, phishing_scam, "
            "bajakan, malware, pornografi, legal_aman, parkir_mati, atau lainnya."
        )
    )
    skor_risiko: int = Field(
        ge=0,
        le=100,
        description="Skor risiko bahaya/ilegalitas 0 (sangat aman) hingga 100 (sangat berbahaya/ilegal).",
    )
    tingkat_keyakinan: float = Field(
        ge=0.0,
        le=1.0,
        description="Tingkat keyakinan klasifikasi antara 0.0 hingga 1.0.",
    )
    nama_brand: str = Field(
        default="",
        description="Nama brand, organisasi, atau nama situs yang terdeteksi (kosongkan jika tidak jelas).",
    )
    indikator_terdeteksi: list[str] = Field(
        default_factory=list,
        description="Daftar 1-5 bukti atau indikator utama dari teks/URL/metadata yang mendasari klasifikasi.",
    )
    ringkasan_analisis: str = Field(
        description="Ringkasan singkat 1-2 kalimat dalam Bahasa Indonesia mengenai isi situs dan alasan klasifikasinya."
    )


class BatchHasilAnalisis(BaseModel):
    hasil: list[HasilAnalisisSatuSitus] = Field(
        description="Daftar hasil analisis terurut sesuai setiap situs yang dikirim dalam batch input."
    )
```

## LAMPIRAN D: DAFTAR 25 SAMPEL ANALISIS KESALAHAN MODEL TERBAIK C (TERANONIMISASI)

Seluruh nama domain pada tabel berikut telah di-defang (`[.]`) dan sebagian domain bisnis sah disamarkan sebagian karakternya untuk keamanan serta mencegah salah atribusi terhadap pihak ketiga.

| #Uji | Domain (Defanged) | Gold | Prediksi C | VT | Akar Penyebab |
| --: | --- | --- | --- | :-: | --- |

| #1 | antivirkeys[.]okis[.]ru | malware | bajakan | 1/0 | Tumpang Tindih Batas Kategori Ilegal |

| #2 | ell***n[.]fund | legal_aman | phishing_scam | 0/0 | Nuansa Konteks Bahasa Asing |

| #3 | www[.]aktpl[.]com | parkir_mati | legal_aman | 11/1 | Temporal Drift / Parkir / Error / Minim |

| #5 | temple-run-oz[.]soft112[.]com | bajakan | lainnya | 0/0 | Wilayah Abu-Abu Kategori Lainnya |

| #8 | panda-antivirus[.]it[.]softmany[.]com | bajakan | lainnya | 0/0 | Wilayah Abu-Abu Kategori Lainnya |

| #9 | adopisoft[.]org | lainnya | legal_aman | 1/1 | Wilayah Abu-Abu Kategori Lainnya |

| #11 | shizuku[.]id[.]softmany[.]com | bajakan | legal_aman | 0/0 | Interpretasi Portal Unduhan & Lainnya |

| #13 | 1th***s[.]site | legal_aman | bajakan | 1/0 | Interpretasi Portal Unduhan & Lainnya |

| #14 | windows-11[.]nl[.]softmany[.]com | bajakan | legal_aman | 0/0 | Interpretasi Portal Unduhan & Lainnya |

| #23 | 727***a[.]pages[.]dev | parkir_mati | phishing_scam | 5/0 | Temporal Drift / Parkir / Error / Minim |

| #24 | flin[.]co[.]id | pinjol_ilegal | legal_aman | 0/0 | Ketidaksesuaian Label Fintech OJK vs Pinjol |

| #28 | dee***k[.]com[.]cn | legal_aman | lainnya | 7/3 | Wilayah Abu-Abu Kategori Lainnya |

| #31 | 365***8[.]net | parkir_mati | judi_online | 16/1 | Temporal Drift / Parkir / Error / Minim |

| #33 | www***n[.]translate[.]goog | pinjol_ilegal | legal_aman | 0/0 | Nuansa Konteks Bahasa Asing |

| #34 | 3919-queen[.]mp3[.]pm | parkir_mati | bajakan | 0/0 | Temporal Drift / Parkir / Error / Minim |

| #35 | tabataramen[.]com | parkir_mati | judi_online | 0/0 | Temporal Drift / Parkir / Error / Minim |

| #36 | alg***a[.]com[.]tr | phishing_scam | legal_aman | 13/0 | Situs Terinfeksi/Tersamar (VT >= 3) |

| #37 | 012***n[.]com | parkir_mati | lainnya | 12/2 | Temporal Drift / Parkir / Error / Minim |

| #38 | www[.]adweek[.]com | parkir_mati | legal_aman | 0/0 | Temporal Drift / Parkir / Error / Minim |

| #41 | 365***o[.]com | judi_online | lainnya | 14/0 | Wilayah Abu-Abu Kategori Lainnya |

| #42 | www[.]lenteradana[.]co[.]id | pinjol_ilegal | legal_aman | 0/0 | Ketidaksesuaian Label Fintech OJK vs Pinjol |

| #44 | 123b[.]asia | parkir_mati | judi_online | 16/1 | Temporal Drift / Parkir / Error / Minim |

| #46 | baxterbetcasino[.]co[.]uk | parkir_mati | judi_online | 0/1 | Temporal Drift / Parkir / Error / Minim |

| #47 | soundcloud[.]com | bajakan | legal_aman | 1/0 | Interpretasi Portal Unduhan & Lainnya |

| #49 | bil***y[.]co[.]uk | legal_aman | parkir_mati | 0/1 | Temporal Drift / Parkir / Error / Minim |
