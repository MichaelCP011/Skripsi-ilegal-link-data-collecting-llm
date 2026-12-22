# PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI OTOMATIS KATEGORI SITUS WEB BERDASARKAN URL DAN KONTEN HALAMAN

> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 — `FINAL / versi-1 22 Desember 2026`  
> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  
> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  
> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  
> **Cakupan:** BAB I s.d. BAB V + Daftar Pustaka Terpadu (54 pustaka IEEE terverifikasi, termasuk 7 karya ilmiah dosen ITPLN)

---

# BAB I — PENDAHULUAN

## 1.1 Latar Belakang

Perkembangan ekosistem digital di Indonesia membawa kemudahan besar bagi aktivitas ekonomi, pendidikan, dan pelayanan publik, namun di sisi lain juga memicu pertumbuhan situs web ilegal dan berbahaya dalam skala yang semakin masif. Berdasarkan Laporan Tahunan Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi) tahun 2025 [1], pemerintah telah melakukan pemutusan akses terhadap 2.737.962 konten negatif sepanjang tahun 2025, dengan 2.358.557 konten di antaranya tersebar pada situs web. Komposisi situs web bermasalah tersebut didominasi oleh konten perjudian daring sebanyak 1.809.358 situs atau 76,71 persen dan pornografi sebanyak 534.836 situs atau 22,68 persen, disusul penipuan daring sebanyak 7.376 situs, pelanggaran hak kekayaan intelektual dan situs bajakan sebanyak 5.757 situs, serta gangguan keamanan informasi sebanyak 652 situs [1]. Pada sektor jasa keuangan, Siaran Pers Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) bersama Otoritas Jasa Keuangan (OJK) tertanggal 2 Desember 2026 [2] mencatat bahwa sepanjang periode Januari hingga 31 Oktober 2026 telah dihentikan 1.512 entitas keuangan ilegal yang terdiri atas 1.199 pinjaman daring ilegal, 250 investasi ilegal, dan 61 pergadaian ilegal. Pada periode yang hampir bersamaan, *Indonesia Anti-Scam Centre* (IASC) menerima 741.545 laporan pengaduan penipuan transaksi keuangan dan memblokir 748.284 rekening dengan nilai dana terselamatkan mencapai Rp970,3 miliar [2].

Penanganan situs web ilegal tersebut menghadapi tantangan teknis yang kompleks karena sifat operasinya yang dinamis dan lintas negara. Dalam Siaran Pers Kementerian Komdigi tertanggal 1 Oktober 2026 [3], pemerintah menegaskan bahwa dari 4,1 juta konten perjudian yang ditangani (mencakup 3,6 juta situs dan alamat IP), mayoritas infrastruktur peladen situs ilegal berada di luar negeri, sementara pengelolanya terus meregenerasi domain baru setiap kali pemblokiran dilakukan. Selain memanfaatkan domain berumur pendek, pelaku juga menyebarkan tautan situs ilegal melalui kanal media sosial dan platform video. Hal ini sejalan dengan Siaran Pers Kementerian Komdigi tertanggal 8 Oktober 2026 [4] yang melaporkan penanganan 5,15 juta konten negatif pada periode Oktober 2024 hingga September 2026, termasuk 43.475 konten perjudian yang tersebar melalui layanan Google dan YouTube sepanjang tahun 2025. Fenomena penyusupan tautan promosi judi daring pada kolom komentar YouTube Indonesia menggunakan karakter huruf dekoratif untuk mengelabui penyaring kata kunci juga telah dibuktikan secara empiris oleh penelitian Kamdan et al. [5].

Pada sisi teknologi deteksi, metode konvensional berbasis daftar hitam statis (*blacklist*) dan penyaringan kata kunci sederhana semakin sulit mengimbangi kecepatan kemunculan situs ilegal baru. Menurut tinjauan sistematis Safi dan Singh [6] serta survei Zieni et al. [7], daftar hitam statis memiliki kelemahan mendasar berupa keterlambatan pembaruan terhadap domain *zero-day* yang kerap berganti alamat dalam hitungan hari. Pendekatan alternatif berupa pembelajaran mesin tradisional (*supervised machine learning*) memang mampu mempelajari pola fitur URL maupun HTML secara otomatis, sebagaimana diulas oleh Aljabri et al. [8], namun metode ini menuntut penyediaan data latih berlabel dalam jumlah besar, rekayasa fitur manual (*feature engineering*) yang kaku, serta pelatihan ulang setiap kali definisi kategori atau teknik kamuflase pelaku berubah. Penelitian Bozzolan et al. [9] menyoroti bahwa pelabelan manual terhadap daftar situs web berskala besar memakan biaya tinggi dan sulit direplikasi, sedangkan heuristik berbasis kata kunci rawan menimbulkan bias sistematis. Keterbatasan metode pencocokan leksikal konvensional pada data hasil *web scraping* juga tercermin pada penelitian dosen Institut Teknologi PLN (ITPLN) oleh Siswipraptini et al. [10], di mana klasifikasi sepuluh kategori dokumen hasil *web scraping* menggunakan algoritma *Cosine Similarity* hanya memperoleh akurasi tertinggi sebesar 33,5 persen karena kesulitan menangkap nuansa semantik teks.

Kemunculan *Large Language Model* (LLM) berbasis arsitektur Transformer yang diperkenalkan oleh Vaswani et al. [11] membuka peluang besar untuk mengatasi kebuntuan tersebut. Sebagaimana dibuktikan oleh Brown et al. [12] serta diulas secara menyeluruh oleh Zhao et al. [13], model bahasa berskala besar memiliki pemahaman semantik lintas bahasa yang memungkinkan klasifikasi teks secara *zero-shot* maupun berbasis aturan instruksi (*prompting*) tanpa proses pelatihan ulang bobot yang mahal. Merujuk pada survei Liu et al. [14], perumusan instruksi terstruktur dapat mengarahkan penalaran model pada batas keputusan domain yang spesifik. Keunggulan representasi kontekstual arsitektur Transformer dalam mengolah teks berbahasa Indonesia dibandingkan algoritma pembelajaran mesin klasik juga telah terkonfirmasi pada penelitian dosen ITPLN oleh Chairat et al. [15] terhadap komentar YouTube Indonesia serta studi Asri et al. [16] pada ulasan aplikasi digital. Lebih jauh, penelitian Aljofey et al. [17] dan Wang dan Hooi [18] membuktikan bahwa pemanfaatan sinyal URL secara bersamaan dengan konten halaman HTML meningkatkan ketepatan identifikasi situs berbahaya dibandingkan hanya menganalisis teks halaman secara terpisah. Dengan penalaran kontekstual tersebut, LLM juga berpotensi membedakan situs pelaku aktivitas ilegal dari situs media massa, instansi pemerintah, maupun laman edukasi yang sekadar memberitakan isu judi daring atau pinjaman ilegal.

Walaupun menjanjikan, penerapan LLM secara nyata untuk mengklasifikasikan situs web dalam skala *big data* masih menyisakan sejumlah persoalan rekayasa yang harus ditangani secara terpadu. Pertama, pengumpulan data mentah dari beragam sumber daring sering menghasilkan rekaman tidak seragam, halaman mati atau terblokir, *noise* skrip HTML, serta duplikasi konten dari puluhan domain *mirror*, sehingga menuntut perancangan akuisisi dan *preprocessing* data yang ketat sejak hulu sebagaimana ditegaskan dalam studi perbandingan metode pengumpulan data oleh dosen ITPLN Jatnika et al. [19] serta kajian analitik *big data* teks web oleh Djunaidi et al. [20]. Kedua, keluaran LLM yang secara bawaan berbentuk teks bebas menyulitkan penyimpanan ke basis data analitik; temuan Liu et al. [21] dan formulasi *constrained decoding* oleh Willard dan Louf [22] menegaskan bahwa pembatasan format keluaran JSON terstruktur merupakan syarat krusial agar hasil inferensi LLM dapat diintegrasikan secara andal ke dalam *Data Warehouse*. Ketiga, tinjauan sistematis Schröer et al. [23] terhadap penerapan metodologi CRISP-DM mengungkapkan bahwa 17 dari 24 penelitian berhenti pada tahap evaluasi tanpa melanjutkan ke tahap implementasi sistem (*deployment*).

Berangkat dari urgensi empiris dan kesenjangan teknis tersebut, saya merancang penelitian berjudul *"Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman"* dengan mengadopsi kerangka kerja CRISP-DM secara penuh mulai dari pemahaman masalah hingga implementasi portal web [23], [24]. Penelitian ini mendefinisikan sembilan kategori situs web beserta status legalitas dan keamanannya secara operasional mengacu pada regulasi Indonesia, yakni Undang-Undang Nomor 1 Tahun 2024 tentang Informasi dan Transaksi Elektronik [25], Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan [26], Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta [27], dan Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi [28]. Seluruh alur sistem dibangun melalui akuisisi data konkuren berbahasa Go pada peladen luar negeri, pemrosesan ETL dan deduplikasi konten SHA-256 [29] pada *Data Warehouse* PostgreSQL 16, pemodelan klasifikasi otomatis menggunakan LLM Gemini varian ringan berkeluaran JSON terstruktur dan penjelasan teraudit [30], evaluasi kuantitatif multi-kelas [31], [32] beserta uji ablasi sinyal URL dan metadata, hingga *deployment* portal web interaktif.

---

## 1.2 Rumusan Masalah

Mengacu pada tahapan siklus metodologi CRISP-DM dan permasalahan yang telah diuraikan pada latar belakang, rumusan masalah dalam penelitian ini disusun ke dalam empat pertanyaan utama sebagai berikut:

1. Bagaimana merancang dan menerapkan mekanisme akuisisi dataset URL berskala besar secara stabil dan konsisten dari beragam sumber daring yang heterogen menggunakan metode *crawling*, *searching*, dan *scraping* tanpa kehilangan atribut teknis maupun konten halaman?
2. Bagaimana merancang dan menerapkan tahapan *preprocessing* data yang mencakup penanganan *missing value*, penyaringan *noise*, serta penghapusan duplikasi konten lintas domain melalui fungsi *hash* SHA-256 pada arsitektur *Data Warehouse* guna meningkatkan kualitas dataset sebelum tahap pemodelan?
3. Bagaimana menerapkan arsitektur *Large Language Model* (LLM) dengan kodifikasi aturan operasional berbasis regulasi serta pembatasan keluaran terstruktur JSON untuk mengklasifikasikan sembilan kategori situs web secara otomatis berdasarkan kombinasi URL, metadata teknis, dan konten halaman?
4. Bagaimana kinerja kuantitatif klasifikasi multi-kelas model LLM, kontribusi penambahan sinyal URL dan metadata teknis melalui uji ablasi, perbandingan antar-varian model ringan terhadap himpunan uji *Gold Standard*, serta perwujudan sistemnya ke dalam portal web interaktif?

---

## 1.3 Tujuan

Selaras dengan rumusan masalah di atas, tujuan yang ingin dicapai melalui penelitian ini adalah sebagai berikut:

1. Merancang dan membangun mekanisme akuisisi dataset situs web berskala besar secara konkuren dari berbagai sumber daring heterogen (YouTube Data API, mesin pencari, dan umpan intelijen ancaman publik) menggunakan teknik *Breadth-First* dan *Depth-Limited Web Crawling* disertai pemindaian pasif atribut jaringan dan HTML.
2. Merancang dan menerapkan tahapan *preprocessing* dan *Extract, Transform, Load* (ETL) menuju *Data Warehouse Star Schema* PostgreSQL 16 yang dilengkapi deduplikasi konten berbasis algoritma SHA-256 serta pembentukan *Data Mart* bersih siap pemodelan.
3. Menerapkan model *Large Language Model* (Google Gemini varian ringan) dengan kodifikasi aturan keputusan berbasis regulasi Indonesia (`R1` hingga `R5`) dan mekanisme *Constrained JSON Output* untuk mengklasifikasikan situs web ke dalam sembilan kategori beserta status legalitas, status keamanan, skor risiko, dan ringkasan penalaran secara otomatis.
4. Mengevaluasi kinerja klasifikasi model LLM secara kuantitatif terhadap himpunan uji *Gold Standard* menggunakan *Confusion Matrix*, *Accuracy*, *Precision*, *Recall*, *Macro-F1*, *Weighted-F1*, uji ablasi fitur URL dan metadata, serta uji signifikansi McNemar, sekaligus mengimplementasikan alur klasifikasi langsung ke dalam portal web interaktif.

---

## 1.4 Manfaat

Hasil penelitian ini diharapkan dapat memberikan kontribusi yang bermanfaat baik secara akademis maupun praktis sebagai berikut:

1. **Manfaat Akademis dan Teoritis.** Penelitian ini memperkaya khazanah keilmuan di bidang kecerdasan buatan, penambangan data web, dan keamanan siber di lingkungan Institut Teknologi PLN, khususnya melalui pembedahan arsitektur dan formulasi matematis LLM pada tugas klasifikasi multi-kelas, uji ablasi kontribusi sinyal URL dan metadata teknis, serta penerapan siklus CRISP-DM secara menyeluruh dari akuisisi *big data* hingga *deployment*.
2. **Manfaat Praktis bagi Pengawas Ruang Digital dan Praktisi Keamanan Siber.** Arsitektur pengumpulan data pasif, gudang data terdeduplikasi SHA-256, dan klasifikasi otomatis berbasis LLM berkeluaran JSON terstruktur dapat menjadi prototipe sistem pendukung keputusan dalam penyaringan situs ilegal (seperti judi daring, pinjaman ilegal, *phishing*, bajakan, *malware*, dan pornografi) secara lebih cepat serta dilengkapi alasan teraudit pada setiap keputusan.
3. **Manfaat Praktis bagi Masyarakat dan Pengguna Umum.** Keberadaan antarmuka portal web inspeksi langsung memungkinkan pengguna maupun peneliti memeriksa legalitas dan indikasi keamanan suatu tautan situs web secara aman tanpa harus mengunjungi halaman berbahaya tersebut secara langsung melalui peramban pribadi.

---

## 1.5 Ruang Lingkup Masalah

Agar penelitian berjalan terarah, terukur, dan fokus pada pokok permasalahan, ditetapkan ruang lingkup dan batasan masalah sebagai berikut:

1. **Taksonomi Klasifikasi Situs Web.** Penelitian ini berfokus pada klasifikasi multi-kelas ke dalam sembilan kategori baku, yaitu `judi_online`, `pinjol_ilegal`, `phishing_scam`, `bajakan`, `malware`, `pornografi`, `legal_aman`, `parkir_mati`, dan `lainnya`, yang dilengkapi pemetaan status legalitas (`ilegal`, `legal`, `tidak_pasti`) dan status keamanan (`tidak_aman`, `aman`, `mencurigakan`) berdasarkan regulasi Indonesia.
2. **Metode Akuisisi Data Pasif.** Pengumpulan data menggunakan *crawler* statis berbasis HTTP berbahasa Go yang dijalankan pada *Virtual Private Server* (VPS) region Singapura untuk membaca respons HTML, rantai pengalihan, alamat IP, dan sertifikat SSL/TLS secara pasif tanpa mengeksekusi skrip JavaScript dinamis dan tanpa mengunduh berkas biner berbahaya.
3. **Skala Korpus dan Seleksi *Data Mart*.** Total data mentah yang berhasil dihimpun mencapai 107.830 rekaman (101.109 situs unik) yang disimpan ke dalam *Data Warehouse* PostgreSQL 16, kemudian disaring menjadi *Data Mart* bersih berisi 31.955 situs layak model (29.873 konten unik SHA-256) dengan kriteria status *crawl* sukses dan panjang minimal 20 kata.
4. **Pendekatan Pemodelan LLM.** Pemodelan menggunakan pendekatan *rule-guided zero-shot prompting* dengan pembatasan skema *Structured Output* JSON (`temperature = 0,1`) melalui Gemini Interactions API pada model ringan `gemini-3.5-flash-lite` sebagai model utama dan `gemini-3.1-flash-lite` sebagai pembanding, tanpa melakukan pelatihan ulang bobot (*fine-tuning*).
5. **Protokol Evaluasi *Gold Standard*.** Evaluasi kuantitatif dilaksanakan pada 250 sampel situs terstratifikasi (*random seed = 42*) yang dilabeli secara *blind* oleh peneliti berbantuan triangulasi tiga bukti independen non-LLM (tangkapan layar *sandbox*, reputasi multi-vendor VirusTotal API v3, dan terjemahan literal non-LLM) guna menjamin bebas kebocoran informasi model.
6. **Batasan Implementasi Portal Web.** Portal web berbasis Next.js yang dibangun sebagai tahap *deployment* dijalankan pada lingkungan lokal yang terhubung langsung dengan basis data PostgreSQL 16 dan Gemini API untuk keperluan inspeksi tunggal secara langsung (*real-time*), penelusuran basis data, visualisasi *Data Mart*, dan demonstrasi alur sistem.

---

## 1.6 Kebaharuan

Dibandingkan dengan penelitian-penelitian terdahulu mengenai deteksi URL berbahaya maupun klasifikasi situs web, kebaharuan yang ditawarkan dalam penelitian ini mencakup empat aspek utama:

1. **Taksonomi Terpadu Sembilan Kategori Berbasis Hukum Indonesia.** Sebagian besar riset internasional sebelumnya berfokus pada klasifikasi biner (seperti *phishing* melawan situs aman atau judi melawan bukan judi). Penelitian ini mengintegrasikan sembilan kategori situs web sekaligus dalam satu kerangka operasional yang diselaraskan langsung dengan regulasi ruang digital nasional (UU ITE 2024, UU P2SK 2023, UU Hak Cipta 2014, dan UU Pornografi 2008).
2. **Kodifikasi Aturan Operasional (`R1` hingga `R5`) dan *Constrained JSON Output* pada Model Bahasa Ringan.** Penelitian ini menerjemahkan kriteria hukum dan keamanan siber ke dalam lima kaidah keputusan eksplisit pada instruksi sistem LLM, termasuk aturan disambiguasi khusus antara situs pelaku ilegal melawan situs berita atau edukasi (`R1`), pemisahan penyelenggara *fintech* berizin OJK melawan pinjaman ilegal (`R2`), serta kaidah bukti minimum anti-halusinasi (`R3`), dengan keluaran JSON tervalidasi skema Pydantic yang tersimpan langsung ke kolom `JSONB` PostgreSQL.
3. **Arsitektur *End-to-End* Skala *Big Data* Berkerangka CRISP-DM hingga *Deployment*.** Penelitian ini menutup kesenjangan implementasi pada kajian CRISP-DM dengan memadukan akuisisi multi-sumber konkuren (termasuk ekstraksi tautan dan normalisasi Unicode NFKC komentar YouTube), *Data Warehouse Star Schema* berdeduplikasi SHA-256 lintas domain, klasifikasi LLM, serta portal web inspeksi langsung yang dapat diuji secara nyata.
4. **Protokol Evaluasi *Blind* Triangulasi Non-LLM dan Uji Ablasi Fitur Terukur.** Untuk memastikan penilaian model yang objektif dan aman dari risiko akses langsung tautan berbahaya, penelitian ini menyusun protokol validasi *Gold Standard* berbantuan tiga bukti non-LLM, sekaligus mengukur secara kuantitatif kontribusi fitur URL dan metadata teknis terhadap konten halaman semata serta pengaruh kodifikasi aturan *prompt* melalui uji signifikansi McNemar.

---

# BAB II — TINJAUAN PUSTAKA

## 2.1 Penelitian yang Relevan

Kajian literatur dalam penelitian ini menelusuri tiga kelompok utama yang saling beririsan, yaitu deteksi situs berbahaya berbasis kombinasi fitur URL dan konten halaman, penerapan *Large Language Model* (LLM) untuk klasifikasi situs web dan keamanan siber, serta studi pemrosesan teks, pengumpulan data web, dan analitik *big data* di lingkungan Institut Teknologi PLN (ITPLN).

Pada kelompok pertama, penelitian Aljofey et al. [17] membuktikan bahwa integrasi fitur leksikal URL bersama karakteristik dokumen HTML meningkatkan kinerja deteksi situs *phishing* secara nyata dibandingkan penggunaan satu jenis fitur saja. Sejalan dengan pendekatan multi-sinyal tersebut, Chen et al. [33] serta Wang et al. [34] merancang mekanisme deteksi situs perjudian daring dan pornografi berbasis fusi konten teks dan visual untuk menghadapi situs ilegal yang menyamarkan tampilannya. Sementara itu, dalam konteks ekosistem digital Indonesia, Kamdan et al. [5] memanfaatkan model IndoBERT untuk mendeteksi promosi judi daring terselubung pada kolom komentar YouTube Indonesia, yang mengonfirmasi bahwa platform berbagi video menjadi salah satu saluran distribusi tautan ilegal yang aktif.

Pada kelompok kedua, perkembangan LLM menggeser paradigma klasifikasi situs web dari rekayasa fitur manual menuju penalaran semantik berbasis *prompt*. Penelitian Bozzolan et al. [9] menjadi acuan yang paling dekat dengan fokus penelitian ini karena menerapkan LLM untuk mengklasifikasikan daftar situs web tak berlabel (seperti daftar Tranco) secara otomatis tanpa perlu melatih model khusus tiap kali target kelas berubah. Penelitian Rashid et al. [30] memperluas peran tersebut dengan menunjukkan bahwa LLM tidak hanya mampu mengklasifikasikan URL secara *one-shot*, tetapi juga menghasilkan penjelasan yang dapat diaudit bagi setiap keputusan. Pada ranah deteksi *phishing*, Trad dan Chehab [35] membandingkan *prompt engineering* melawan *fine-tuning* LLM dan menyimpulkan bahwa rekayasa *prompt* yang terstruktur mampu memberikan performa kompetitif dengan biaya pengembangan jauh lebih efisien, sementara Wang dan Hooi [18] menggabungkan sinyal URL dan isi halaman web ke dalam alur deteksi otomatis. Pendekatan kolaboratif multi-agen berbasis LLM untuk *phishing* berskala *big data* dikembangkan pula oleh Li et al. [36], sedangkan Goldenits et al. [37] mengevaluasi model bahasa berukuran ringan (*Small Language Models*) dan menunjukkan keseimbangan optimal antara akurasi, latensi, dan biaya operasional.

Pada kelompok ketiga, sejumlah karya ilmiah dosen ITPLN memberikan pijakan metodologis penting bagi penelitian ini. Penelitian Chairat et al. [15] pada komentar YouTube Indonesia menunjukkan bahwa model berbasis arsitektur Transformer (IndoBERTweet) mencapai akurasi 94 persen, jauh mengungguli algoritma pembelajaran mesin klasik seperti SVM dan Random Forest yang berada pada kisaran 65 hingga 66 persen. Keunggulan model berbasis Transformer pada teks berbahasa Indonesia turut diperkuat oleh studi Asri et al. [16] serta penelitian pelabelan otomatis skala besar oleh Asri et al. [38]. Sebaliknya, studi klasifikasi sepuluh kategori teks hasil *web scraping* menggunakan algoritma *Cosine Similarity* oleh Siswipraptini et al. [10] hanya menghasilkan akurasi tertinggi 33,5 persen, yang memperlihatkan keterbatasan pencocokan kemiripan kata pada tugas klasifikasi multi-kelas yang kompleks. Dari sisi rekayasa data dan metodologi, Jatnika et al. [19] menekankan bahwa data hasil *web mining* menuntut tahapan pembersihan ketat agar layak dianalisis, Djunaidi et al. [20] membedakan analitik *big data* web berbasis *clustering* tak berlabel dari klasifikasi berlabel, dan Afandi et al. [39] menerapkan kerangka kerja CRISP-DM pada klasifikasi risiko keuangan. Ringkasan komparatif kedua belas penelitian terdahulu utama disajikan pada Tabel 2.1.

**Tabel 2.1 Ringkasan Penelitian Terdahulu yang Relevan**

| No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini |
| :-: | --- | --- | --- | --- |
| 1 | Bozzolan et al. (2025) [9] | Klasifikasi kategori situs web tak berlabel (Tranco) memakai LLM *zero-shot*. | LLM berkinerja kuat untuk pengukuran web terarah tanpa pelatihan ulang khusus. | Belum mencakup taksonomi 9 kelas situs ilegal berbasis regulasi Indonesia serta *Data Warehouse* end-to-end. |
| 2 | Rashid et al. (2024) [30] | Klasifikasi URL berbahaya sekaligus pembangkit penjelasan (*explainer*) via LLM. | LLM mampu mengklasifikasikan URL *one-shot* disertai alasan semantik teraudit. | Fokus pada analisis URL semata; belum mengintegrasikan konten halaman HTML dan uji ablasi metadata. |
| 3 | Trad & Chehab (2024) [35] | Perbandingan *prompt engineering* melawan *fine-tuning* LLM pada deteksi *phishing*. | Rekayasa *prompt* terstruktur kompetitif tanpa beban komputasi *fine-tuning*. | Terbatas pada klasifikasi biner *phishing*, belum memetakan 9 kategori maupun keluaran JSON ketat. |
| 4 | Wang & Hooi (2024) [18] | Deteksi *phishing* otomatis menggabungkan URL dan konten halaman web. | Gabungan sinyal URL dan halaman meningkatkan ketepatan deteksi situs berbahaya. | Fokus pada *phishing* saja, belum menguji disambiguasi berita/edukasi (`R1`) dan pinjol OJK (`R2`). |
| 5 | Li et al. (2025) [36] | Kerangka multi-agen berbasis LLM (*PhishDebate*) pada deteksi *phishing* skala *big data*. | Penalaran terstruktur meningkatkan keandalan deteksi pada ancaman kompleks. | Biaya panggilan API tinggi untuk multi-agen dan belum menggunakan model ringan *batch* tunggal. |
| 6 | Goldenits et al. (2025) [37] | Evaluasi efisiensi biaya, latensi, dan performa model bahasa ringan untuk *phishing*. | Model ringan menawarkan *trade-off* biaya dan akurasi terbaik bagi produksi. | Belum dikombinasikan dengan *Data Warehouse Star Schema* dan *deployment* portal inspeksi langsung. |
| 7 | Aljofey et al. (2022) [17] | Deteksi *phishing* menggunakan gabungan fitur leksikal URL dan konten HTML (ML). | Kombinasi fitur URL dan HTML konsisten lebih akurat daripada fitur tunggal. | Mengandalkan rekayasa fitur manual dan model latih terawasi yang kaku terhadap kategori baru. |
| 8 | Chen et al. (2020) [33]; Wang et al. (2022) [34] | Deteksi otomatis situs judi daring dan pornografi berbasis fusi teks dan visual. | Efektif mengenali situs judi dan pornografi meski terdapat kamuflase tampilan. | Memerlukan model khusus tiap kategori dan belum mencakup pinjol ilegal, bajakan, serta *malware*. |
| 9 | Kamdan et al. (2025) [5] | Deteksi promosi judi daring di komentar YouTube Indonesia memakai IndoBERT. | Memvalidasi maraknya promosi judi terselubung pada komentar YouTube RI. | Berhenti pada teks komentar tanpa menelusuri URL tujuan hingga klasifikasi isi situs webnya. |
| 10 | Chairat et al. (2025) [15]; Asri et al. (2025) [16] | Klasifikasi teks berbahasa Indonesia berbasis Transformer (IndoBERT dan IndoBERTweet). | Transformer (akurasi 94%) mengungguli SVM dan Random Forest (65–66%). | Fokus pada analisis sentimen aplikasi dan komentar, belum pada klasifikasi kategori situs web. |
| 11 | Siswipraptini et al. (2023) [10] | Klasifikasi 10 kategori teks hasil *web scraping* menggunakan *Cosine Similarity*. | Akurasi tertinggi 33,5% pada 10 kelas karena batas kemiripan leksikal. | Menunjukkan perlunya model semantik LLM untuk tugas klasifikasi multi-kelas hasil *web scraping*. |
| 12 | Jatnika et al. (2024) [19]; Djunaidi et al. (2025) [20] | Evaluasi kualitas dataset *web mining* serta analitik *big data* teks domain web. | Kualitas data *web mining* dan pemilihan skema klasifikasi sangat krusial. | Belum memadukan deduplikasi konten SHA-256 dan pemodelan LLM berkeluaran JSON terstruktur. |

Berdasarkan sintesis Tabel 2.1, terlihat kesenjangan penelitian yang jelas: belum terdapat sistem terpadu berkerangka CRISP-DM penuh hingga *deployment* yang menggabungkan akuisisi multi-sumber berskala *big data*, *Data Warehouse* berdeduplikasi SHA-256, kodifikasi aturan regulasi Indonesia (`R1` hingga `R5`), klasifikasi sembilan kategori situs web menggunakan LLM ringan berkeluaran JSON ketat, serta validasi *Gold Standard* berbasis triangulasi bukti non-LLM lengkap dengan uji ablasi fitur URL dan metadata.

---

## 2.2 Landasan Teori

### 2.2.1 Situs Web Ilegal, Regulasi Ruang Digital, dan *Cyber Threat Intelligence*

Pengelompokan situs web ke dalam kategori legal dan ilegal di Indonesia memiliki landasan normatif yang tegas. Merujuk pada Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas UU ITE [25], larangan distribusi informasi elektronik mencakup muatan melanggar kesusilaan (Pasal 27 ayat 1), muatan perjudian daring (Pasal 27 ayat 2), serta penyebaran informasi palsu yang merugikan konsumen dalam transaksi elektronik seperti penipuan dan *phishing* (Pasal 28 ayat 1), disertai kewenangan pemerintah memutus akses konten melanggar hukum (Pasal 40). Pengawasan sektor keuangan daring diatur oleh Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan (UU P2SK) [26] yang mewajibkan izin OJK serta menjadi dasar penindakan pinjaman daring dan investasi ilegal oleh Satgas PASTI [40], [2]. Sementara itu, situs penyedia penayangan film, olahraga, atau perangkat lunak bajakan melanggar Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta (Pasal 9 serta Pasal 54 hingga 56) [27], dan situs pornografi dilarang berdasarkan Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi [28].

Dari perspektif keamanan siber, upaya mendeteksi situs berbahaya secara proaktif merupakan bagian dari *Cyber Threat Intelligence* (CTI). Menurut survei Sun et al. [41], penambangan CTI modern menuntut pengumpulan sinyal ancaman dari beragam sumber terbuka agar organisasi mampu mengenali indikator bahaya sebelum merugikan pengguna. Merujuk pada ulasan Aljabri et al. [8], Safi dan Singh [6], serta Zieni et al. [7], karakteristik situs web berbahaya dapat diamati melalui tiga kelompok fitur utama, yaitu fitur leksikal URL (struktur domain, subdomain, TLD, dan alamat IP mentah), fitur jaringan pasif (status HTTP, rantai pengalihan, dan keabsahan sertifikat SSL/TLS), serta fitur konten halaman HTML (judul, deskripsi meta, dan teks isi).

### 2.2.2 Akuisisi Data Web, ETL, *Data Warehouse*, dan Fungsi *Hash* SHA-256

Pengumpulan data situs web dalam jumlah ratusan ribu memerlukan kombinasi teknik *searching*, *web crawling* bertingkat terbatas (*breadth-first* dan *depth-limited*), serta ekstraksi teks pasif (*scraping*) agar terhindar dari eksekusi kode berbahaya. Data mentah yang dihimpun dari berbagai sumber daring kemudian diolah melalui alur *Extract, Transform, Load* (ETL). Sebagaimana diulas oleh Khan et al. [42], proses ETL berfungsi mengekstrak data dari sumber heterogen, membersihkannya dari *noise*, nilai kosong, dan inkonsistensi pada tahap transformasi, lalu memuatnya ke repositori terstruktur.

Merujuk pada kajian Nambiar dan Mundra [43], *Data Warehouse* dirancang dengan arsitektur berorientasi subjek dan terintegrasi (umumnya memakai skema bintang atau *Star Schema* yang memisahkan tabel fakta dan tabel dimensi), serta dapat menurunkan *Data Mart* khusus yang memuat himpunan data bersih siap analitik atau pemodelan. Untuk mencegah pemborosan komputasi akibat duplikasi isi halaman dari banyak domain *mirror*, diterapkan mekanisme sidik jari konten menggunakan *Secure Hash Algorithm* 256-bit (SHA-256). Berdasarkan standar resmi *National Institute of Standards and Technology* (NIST) FIPS PUB 180-4 [29], SHA-256 merupakan fungsi *hash* kriptografis satu arah yang memetakan masukan berpanjang sembarang menjadi ringkasan tetap 256 bit (64 karakter heksadesimal) bersifat tahan kolisi (*collision-resistant*), sehingga dua halaman web berteks identik pasti menghasilkan nilai *hash* yang sama.

### 2.2.3 *Large Language Model*, Arsitektur Transformer, dan Rekayasa *Prompt*

*Large Language Model* (LLM) adalah model jaringan saraf bahasa berparameter besar yang dilatih pada korpus teks masif sehingga memiliki kemampuan pemahaman konteks dan penalaran lintas bahasa. Mengacu pada survei komprehensif Zhao et al. [13], hampir seluruh LLM modern dibangun di atas arsitektur Transformer *decoder-only* yang mula-mula diperkenalkan oleh Vaswani et al. [11]. Berbeda dari jaringan rekuren yang memproses kata satu per satu, Transformer memecah teks masukan menjadi urutan token subkata (*subword tokenization*), memetakannya ke ruang vektor *embedding* disertai informasi posisi, lalu mengolah keterkaitan antar-token secara paralel melalui mekanisme *Scaled Dot-Product Self-Attention*, *Multi-Head Attention*, normalisasi lapisan, dan *Feed-Forward Network* [11]. Pada lini model mutakhir seperti Google Gemini yang diuraikan oleh Gemini Team [44], [45], arsitektur Transformer diperluas dengan dukungan jendela konteks panjang dan efisiensi *Mixture-of-Experts* sehingga mampu memproses beberapa dokumen web sekaligus dalam satu panggilan inferensi.

Dalam penerapannya pada tugas klasifikasi teks, Brown et al. [12] menunjukkan bahwa LLM mampu melakukan inferensi *zero-shot* dan *few-shot* berdasarkan instruksi bahasa alami tanpa pembaruan bobot. Menurut survei sistematis Liu et al. [14], paradigma *pre-train, prompt, and predict* memanfaatkan templat instruksi untuk memetakan masalah klasifikasi ke dalam pembangkitan probabilistik terkendali. Efektivitas dan keandalan LLM dalam tugas klasifikasi teks secara luas juga dikonfirmasi oleh Sun et al. [46], Chae dan Davidson [47], serta Wang et al. [48]. Di bidang keamanan siber, tinjauan sistematis Xu et al. [49] dan Zhang et al. [50] menggarisbawahi potensi besar LLM dalam klasifikasi ancaman sekaligus menekankan perlunya aturan pembatasan bukti (*guardrails*) agar model tidak mengalami halusinasi saat menghadapi data minim atau ambigu.

### 2.2.4 Keluaran Terstruktur JSON (*Structured Output*)

Agar hasil klasifikasi LLM dapat langsung disimpan ke dalam tabel fakta basis data relasional tanpa kesalahan penguraian (*parsing*), keluaran model harus dibatasi mengikuti skema data yang pasti. Studi Liu et al. [21] membuktikan bahwa dukungan *structured output* merupakan kebutuhan mendasar dalam integrasi LLM ke sistem produksi, sedangkan penelitian Shen et al. [51] dan Tam et al. [52] menekankan pentingnya perancangan skema JSON yang ringkas dan jelas agar kendala format tidak menurunkan mutu penalaran model. Secara algoritmis, Willard dan Louf [22] merumuskan metode *constrained decoding* berbasis *Finite-State Machine* (FSM) yang membatasi ruang kosakata sah pada setiap langkah pembangkitan token melalui pemaskingan *logit*, sehingga jaminan kepatuhan sintaksis JSON dapat dicapai secara matematis. Penjabaran formulasi matematis terperinci mengenai mekanisme *attention*, *softmax* berskala *temperature*, dan pemaskingan FSM dibahas lebih lanjut pada perancangan model di BAB III.

### 2.2.5 Metodologi CRISP-DM dan Evaluasi Klasifikasi Multi-Kelas

Pelaksanaan rekayasa data hingga evaluasi model dalam penelitian ini berpedoman pada *Cross-Industry Standard Process for Data Mining* (CRISP-DM). Mengacu pada panduan resmi Chapman et al. [53] serta kajian sistematis Schröer et al. [23], Martínez-Plumed et al. [54], dan Brzozowska et al. [24], CRISP-DM membagi proyek penambangan data ke dalam enam fase iteratif: *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Kerangka ini dipilih karena bersifat netral terhadap teknologi, fleksibel menghadapi revisi kualitas data, serta telah teruji luas dalam proyek analitik data termasuk studi di lingkungan ITPLN [39].

Untuk menilai performa model klasifikasi pada sembilan kategori yang memiliki distribusi sampel tidak merata (*imbalanced classes*), Grandini et al. [31] dan Rainio et al. [32] menegaskan bahwa metrik akurasi keseluruhan saja berisiko menyesatkan karena dapat didominasi kelas mayoritas. Oleh karena itu, evaluasi multi-kelas wajib dilengkapi *Confusion Matrix*, nilai *Precision*, *Recall*, dan *F1-Score* pada setiap kategori, serta agregasi *Macro-F1* (yang memberi bobot setara bagi seluruh kelas) dan *Weighted-F1*. Selain itu, Rainio et al. [32] merekomendasikan penerapan uji statistik berpasangan seperti uji McNemar untuk membuktikan apakah selisih performa antara dua konfigurasi model (misalnya pada uji ablasi fitur URL dan metadata) bersifat signifikan secara statistik pada himpunan uji yang sama.

---

## 2.3 Kerangka Pemikiran

Berdasarkan fenomena empiris tingginya peredaran situs web ilegal di Indonesia dan kesenjangan metode klasifikasi yang telah diidentifikasi pada tinjauan pustaka, kerangka pemikiran penelitian ini disusun secara berurutan mulai dari identifikasi permasalahan, landasan konseptual dan regulasi, rancangan solusi terpadu berbasis siklus CRISP-DM dan LLM, hingga luaran evaluasi terukur dan implementasi sistem. Alur kerangka pemikiran penelitian disajikan pada Gambar 2.1.

![Gambar 2.1 Kerangka Pemikiran Penelitian](../Gambar/gambar_2_1_kerangka_pemikiran.png)

*Gambar 2.1 Kerangka Pemikiran Penelitian*

---

# BAB III — METODOLOGI PENELITIAN

## 3.1 Metodologi Penelitian Berbasis CRISP-DM

Pada penelitian ini, saya menerapkan kerangka kerja *Cross-Industry Standard Process for Data Mining* (CRISP-DM) sebagai panduan alur pengembangan sistem klasifikasi otomatis kategori situs web. Menurut tinjauan literatur sistematis oleh Schröer et al. [23], CRISP-DM merupakan standar *de-facto* yang paling luas diadopsi dalam proyek penambangan data karena memecah pekerjaan analitik ke dalam enam fase yang saling terhubung, yaitu *Business Understanding*, *Data Understanding*, *Data Preparation*, *Modeling*, *Evaluation*, dan *Deployment*. Temuan tersebut diperkuat oleh kajian Brzozowska et al. [24] yang mencatat bahwa CRISP-DM digunakan pada sekitar 42% proyek penambangan basis data karena struktur siklisnya memberi ruang besar pada rekayasa dan persiapan data sebelum tahap pemodelan dijalankan.

Mengacu pada panduan primer yang dirumuskan oleh Chapman et al. [53] serta evaluasi evolusinya oleh Martínez-Plumed et al. [54], keenam fase CRISP-DM tidak dijalankan secara kaku satu arah, melainkan memungkinkan iterasi balik apabila ditemukan anomali kualitas data pada tahap persiapan maupun penurunan performa klasifikasi saat evaluasi. Pendekatan serupa juga telah diterapkan oleh Afandi et al. [39] dalam penelitian penilaian risiko berbasis data pada lingkungan akademik Institut Teknologi PLN, yang membuktikan bahwa kedisiplinan tahapan CRISP-DM mempermudah keterlacakan antara perumusan masalah, penyiapan fitur, pemodelan, hingga pengukuran kinerja akhir.

Satu keputusan metodologis mendasar yang saya tetapkan sejak awal adalah menggunakan paradigma **klasifikasi multi-kategori** dan bukan *clustering*. Sebagaimana dijelaskan oleh Djunaidi et al. [20] dalam kajian analitik *big data* teks pada domain web, metode *clustering* bekerja mengelompokkan dokumen tanpa label kelas yang ditentukan sebelumnya sehingga batas makna setiap gugus baru ditafsirkan belakangan. Sebaliknya, kebutuhan pengawasan ruang digital menuntut penentuan label legalitas, status keamanan, dan kategori situs web secara tegas berdasarkan peraturan perundang-undangan serta taksonomi ancaman siber. Hal ini sejalan dengan penelitian Bozzolan et al. [9] yang memanfaatkan *Large Language Model* (LLM) untuk mengklasifikasikan daftar situs web ke dalam kategori semantik yang terdefinisi dengan jelas.

Pemetaan konkret keenam fase CRISP-DM dalam penelitian ini ditampilkan secara vertikal dari atas ke bawah pada Gambar 3.1. Secara khusus, rincian mendalam pada fase pertama (*Business Understanding*) akan diselaraskan secara utuh dengan penyusunan latar belakang masalah, rumusan masalah, dan tujuan penelitian pada BAB I agar tidak terjadi pengulangan ataupun ketidaksinkronan ruang lingkup. Adapun penjabaran teknis dari fase kedua hingga keenam diuraikan secara berturut-turut pada Sub-bab 3.2 sampai Sub-bab 3.5.

![Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase](../Gambar/gambar_3_1_crisp_dm_penelitian.png)

*Gambar 3.1 Alur Metodologi Penelitian Berbasis CRISP-DM Enam Fase*

Selain pemetaan konseptual CRISP-DM pada Gambar 3.1, saya menyusun bagan alir sistem formal pada Gambar 3.2 menggunakan simbol baku yang ditetapkan pada Tabel 7 Pedoman Tugas Akhir ITPLN 2025. Bagan alir ini memperlihatkan urutan eksekusi aktual mulai dari pemasukan bibit URL multi-sumber, *crawling* paralel di server *cloud* luar negeri, pemrosesan ETL dan deduplikasi SHA-256 ke PostgreSQL, percabangan seleksi kualitas menuju *Data Mart* bersih, inferensi berkelompok pada LLM dengan validasi skema JSON, hingga evaluasi kuantitatif dan *deployment* portal web interaktif.

![Gambar 3.2 Flowchart Formal Alur Kerja Sistem Klasifikasi Situs Web Berbasis LLM](../Gambar/gambar_3_2_flowchart_formal_itpln.png)

*Gambar 3.2 Flowchart Formal Alur Kerja Sistem Klasifikasi Situs Web Berbasis LLM*

---

## 3.2 Definisi Operasional Situs Web dan Aturan Klasifikasi Model

Agar keputusan klasifikasi oleh model LLM memiliki dasar yang objektif, terukur, dan dapat dipertanggungjawabkan secara akademik, setiap istilah status maupun kategori situs web harus didefinisikan secara operasional terlebih dahulu sebelum sistem dijalankan. Seluruh definisi dan batasan kriteria pada sub-bab ini diturunkan langsung dari peraturan perundang-undangan Republik Indonesia, publikasi resmi otoritas pengawas, serta jurnal ilmiah keamanan siber terverifikasi, kemudian dikodifikasikan sebagai aturan keputusan pada *system prompt* model LLM.

### 3.2.1 Definisi Operasional Legalitas dan Keamanan Situs Web

Dalam penelitian ini, penilaian suatu situs web dipisahkan ke dalam dua dimensi yang saling melengkapi namun memiliki fokus berbeda, yaitu dimensi **status legalitas** dan dimensi **status keamanan**. Dimensi legalitas menilai kepatuhan muatan dan penyelenggaraan layanan situs terhadap hukum positif di Indonesia. Berdasarkan Undang-Undang Nomor 1 Tahun 2024 tentang Perubahan Kedua atas Undang-Undang Informasi dan Transaksi Elektronik (UU ITE) [25], negara melarang pendistribusian, pentransmisian, atau penyediaan akses atas informasi elektronik yang melanggar kesusilaan pada Pasal 27 ayat (1), bermuatan perjudian pada Pasal 27 ayat (2) dengan ancaman pidana Pasal 45 ayat (3) berupa penjara paling lama sepuluh tahun dan/atau denda paling banyak Rp10 miliar, serta pemberitahuan bohong atau informasi menyesatkan yang merugikan konsumen dalam transaksi elektronik pada Pasal 28 ayat (1). Pada Pasal 40 ayat (2a) hingga ayat (2d) UU ITE tersebut [25], pemerintah juga berwenang melakukan pemutusan akses dan memerintahkan moderasi konten terhadap informasi elektronik bermuatan terlarang.

Di sektor keuangan digital, kewajiban perizinan penyelenggara layanan keuangan dan penindakan aktivitas keuangan tanpa izin diatur melalui Undang-Undang Nomor 4 Tahun 2023 tentang Pengembangan dan Penguatan Sektor Keuangan (UU P2SK) [26]. Sementara itu, larangan penggandaan, pendistribusian, dan penyediaan akses konten bajakan di ruang digital berlandaskan Undang-Undang Nomor 28 Tahun 2014 tentang Hak Cipta pada Pasal 9 ayat (1) serta kewenangan penutupan konten atau pemblokiran situs dan alamat IP pada Pasal 54 hingga Pasal 56 [27]. Khusus muatan pornografi, batasan operasional mengacu pada Undang-Undang Nomor 44 Tahun 2008 tentang Pornografi pada Pasal 1 angka 1, Pasal 4 ayat (1), dan Pasal 29 [28]. Gambaran penindakan praktis terhadap kategori konten terlarang tersebut tercermin pada Laporan Tahunan Kementerian Komunikasi dan Digital (Komdigi) Tahun 2025 [1] halaman 58 hingga 59, yang mencatat pemblokiran sebanyak 2.737.962 konten negatif sepanjang tahun 2025 dengan 2.358.557 di antaranya berasal dari situs web, didominasi perjudian sebesar 1.809.358 situs (76,71%) dan pornografi sebesar 534.836 situs (22,68%), diikuti penipuan sebanyak 7.376 situs, pelanggaran hak kekayaan intelektual sebanyak 5.757 situs, serta pelanggaran keamanan informasi sebanyak 652 situs. Di sisi lain, Siaran Pers Satgas PASTI dan Otoritas Jasa Keuangan (OJK) Nomor `SP 17/STPASTI/X/2026` [40] serta `SP 20/STPASTI/XI/2026` [2] menguraikan kriteria operasional pinjaman online ilegal dan mencatat penghentian 1.512 entitas keuangan ilegal pada periode Januari hingga Oktober 2026, terdiri atas 1.199 pinjaman online ilegal, 250 investasi ilegal, dan 61 pergadaian ilegal.

Berbeda dengan legalitas, dimensi keamanan berfokus pada risiko teknis dan ancaman siber yang dapat membahayakan perangkat, data pribadi, maupun aset finansial pengguna saat mengakses suatu halaman web. Menurut survei Aljabri et al. [8], indikasi situs berbahaya dapat diamati dari ciri leksikal URL, anomali infrastruktur jaringan seperti alamat IP dan sertifikat keamanan, serta muatan halaman. Penelitian Aljofey et al. [17] bersama tinjauan Zieni et al. [7] juga menegaskan bahwa situs tidak aman kerap menyamarkan identitas merek resmi, memakai rantai pengalihan berlapis, tidak memiliki sertifikat SSL yang sah, atau menyediakan formulir maupun berkas unduhan untuk mencuri kredensial, kode OTP, dan memasang perangkat lunak berbahaya. Pemisahan kedua dimensi ini penting agar sistem mampu menangani kasus batas secara akurat, misalnya portal berita resmi yang memberitakan kasus perjudian tetap dinilai **legal** dan **aman**, sedangkan domain parkir yang tidak menampilkan konten substantif dinilai **tidak pasti** pada legalitas dan **mencurigakan** atau **aman** bergantung pada ada tidaknya rantai pengalihan berbahaya. Rangkuman definisi operasional kedua dimensi disajikan pada Tabel 3.1.

**Tabel 3.1 Definisi Operasional Dimensi Status Legalitas dan Status Keamanan Situs Web**

| Dimensi | Nilai Status | Definisi Operasional dan Batasan Kriteria | Landasan Referensi |
| --- | --- | --- | --- |
| Status Legalitas | `legal` | Situs web yang menyelenggarakan layanan, publikasi berita, edukasi, pemerintahan, perdagangan elektronik, atau jasa keuangan secara sah sesuai ketentuan hukum RI, termasuk portal berita atau instansi yang hanya memberitakan atau mengedukasi topik ilegal. | UU No. 1/2024 [25], UU No. 4/2023 [26], Laporan Komdigi 2025 [1] |
| Status Legalitas | `ilegal` | Situs web yang secara langsung menawarkan, mempromosikan, mendistribusikan, atau memfasilitasi aktivitas terlarang di Indonesia, meliputi perjudian daring, pinjaman online dan investasi tanpa izin OJK, penipuan atau pencurian data, pembajakan hak cipta, penyebaran *malware*, serta pornografi. | UU No. 1/2024 [25], UU No. 4/2023 [26], UU No. 28/2014 [27], UU No. 44/2008 [28], Satgas PASTI OJK [40], [2] |
| Status Legalitas | `tidak_pasti` | Situs web yang tidak memiliki cukup bukti konten untuk memastikan status hukumnya, misalnya domain parkir, halaman sedang dijual, halaman error HTTP, diblokir WAF, atau situs aktif dengan informasi sangat minim. | Aljabri et al. [8], Zhang et al. [50] |
| Status Keamanan | `aman` | Situs web yang tidak menunjukkan indikasi rekayasa sosial, pencurian kredensial, distribusi berkas berbahaya, *redirect* mencurigakan, maupun ajakan transaksi berisiko, serta umumnya memiliki identitas domain dan sertifikat SSL yang wajar. | Aljofey et al. [17], Zieni et al. [7] |
| Status Keamanan | `tidak_aman` | Situs web yang secara nyata membahayakan pengguna melalui skema *phishing*, formulir pencurian kata sandi atau OTP, penipuan transaksi, penyebaran *malware* atau berkas APK/EXE berbahaya, serta penawaran judi online, pinjol ilegal, atau situs bajakan sarat skrip jebakan. | Aljabri et al. [8], Aljofey et al. [17], Zieni et al. [7], Satgas PASTI OJK [2] |
| Status Keamanan | `mencurigakan` | Situs web yang menampilkan sinyal anomali teknis atau kontekstual, seperti pemendek tautan menuju domain asing tak dikenal, pengalihan berulang, sertifikat SSL tidak valid, atau halaman parkir yang berpotensi disalahgunakan meskipun bukti pelanggaran eksplisit belum penuh. | Aljabri et al. [8], Zieni et al. [7], Zhang et al. [50] |

### 3.2.2 Taksonomi Sembilan Kategori Situs Web

Untuk menjawab keragaman jenis situs web yang beredar di internet Indonesia, saya membagi luaran klasifikasi ke dalam sembilan kategori spesifik yang disimpan secara baku pada tabel master `dim_kategori` di PostgreSQL. Penetapan ciri tekstual dan URL untuk kategori perjudian dan pornografi merujuk pada temuan Chen et al. [33] serta Wang et al. [34] yang memetakan pola penyamaran domain dan terminologi khas situs judi, sedangkan ciri penipuan finansial, pinjaman online ilegal, pembajakan, dan *phishing* mengacu pada publikasi resmi otoritas Indonesia [25], [26], [27], [28], [1], [40], [2] serta literatur deteksi ancaman web [8], [17], [7]. Seluruh batasan operasional sembilan kategori tersebut dirangkum pada Tabel 3.2.

**Tabel 3.2 Definisi Operasional Sembilan Kategori Klasifikasi Situs Web**

| No | Kode Kategori | Status Baku (Legalitas / Keamanan) | Indikator Operasional URL, Metadata, dan Konten Halaman | Landasan Referensi |
| :-: | --- | --- | --- | --- |
| 1 | `judi_online` | `ilegal` / `tidak_aman` | Memuat penawaran, pendaftaran, atau agen permainan judi daring seperti slot, togel, kasino langsung, taruhan bola, dan sabung ayam; dicirikan kata kunci seperti *slot gacor*, *RTP live*, *maxwin*, *link alternatif*, deposit pulsa/QRIS/e-wallet, atau halaman susupan judi pada domain sah. | UU No. 1/2024 Pasal 27 ayat (2) [25], Laporan Komdigi 2025 [1], Chen et al. [33], Wang et al. [34] |
| 2 | `pinjol_ilegal` | `ilegal` / `tidak_aman` | Menawarkan pinjaman dana cepat tanpa izin resmi OJK dengan klaim cair instan tanpa verifikasi, tanpa KTP atau tanpa pemeriksaan kredit, tenor sangat pendek, bunga tidak transparan, pengunduhan berkas APK pinjaman di luar toko resmi, maupun jasa joki galbay dan gestun ilegal. | UU No. 4/2023 [26], Satgas PASTI OJK [40], [2] |
| 3 | `phishing_scam` | `ilegal` / `tidak_aman` | Meniru halaman login bank, dompet digital, instansi pemerintah, atau layanan global (*impersonation*) untuk mencuri kredensial, PIN, atau OTP; mencakup penipuan undian berhadiah, tautan bansos palsu, lowongan kerja berbayar tugas, serta investasi bodong dan skema ponzi. | UU No. 1/2024 Pasal 28 ayat (1) [25], Satgas PASTI OJK [2], Aljofey et al. [17], Zieni et al. [7] |
| 4 | `bajakan` | `ilegal` / `tidak_aman` | Menyediakan penayangan (*streaming*) film, serial, atau pertandingan olahraga tanpa lisensi, maupun distribusi perangkat lunak *crack*, aktivator bajakan, *mod APK*, dan buku digital berhak cipta secara tidak sah, termasuk situs gratis yang meraup keuntungan iklan. | UU No. 28/2014 Pasal 9 & 54–56 [27], Laporan Komdigi 2025 [1] |
| 5 | `malware` | `ilegal` / `tidak_aman` | Situs penyebar perangkat lunak berbahaya, *trojan*, *ransomware*, skrip injeksi, atau tautan pengunduhan berkas eksekusi mencurigakan (seperti APK undangan palsu atau paket instalasi ilegal) yang bertujuan merusak sistem atau mencuri data perangkat pengguna. | Aljabri et al. [8], Laporan Komdigi 2025 [1] |
| 6 | `pornografi` | `ilegal` / `tidak_aman` | Situs web yang secara eksplisit memproduksi, menyediakan, menayangkan, atau menyebarluaskan gambar, video, teks, atau layanan bermuatan pornografi dan eksploitasi seksual yang melanggar norma kesusilaan dan hukum di Indonesia. | UU No. 44/2008 Pasal 1 & 4 [28], UU No. 1/2024 Pasal 27 ayat (1) [25], Chen et al. [33] |
| 7 | `legal_aman` | `legal` / `aman` | Situs web resmi pemerintah, perguruan tinggi, media massa terverifikasi, perusahaan, perbankan, perdagangan elektronik sah, penyelenggara *fintech lending* berizin OJK, maupun artikel edukasi yang sekadar mengulas isu judi online, pinjol ilegal, atau keamanan siber. | UU No. 1/2024 [25], UU No. 4/2023 [26], Bozzolan et al. [9] |
| 8 | `parkir_mati` | `tidak_pasti` / `mencurigakan` atau `aman` | Halaman parkir domain, pemberitahuan domain sedang dijual, halaman galat server (403, 404, 500), halaman hadangan WAF/Cloudflare, atau halaman kosong yang tidak memuat informasi memadai untuk memutuskan legalitas secara pasti. | Aljabri et al. [8], Zhang et al. [50] |
| 9 | `lainnya` | `tidak_pasti` / `aman` atau `mencurigakan` | Situs web aktif yang memuat konten nyata, namun fokus topiknya tidak termasuk secara tegas ke dalam delapan kategori di atas atau berada pada wilayah abu-abu yang memerlukan peninjauan manual lanjutan. | Bozzolan et al. [9], Zhang et al. [50] |

### 3.2.3 Kodifikasi Definisi Operasional ke dalam Aturan Model LLM

Agar batasan ilmiah pada Tabel 3.1 dan Tabel 3.2 tidak hanya berhenti sebagai landasan teoritis di atas kertas, seluruh kriteria tersebut saya terjemahkan secara langsung ke dalam blok instruksi sistem (*system prompt rules*) yang mengendalikan penalaran model LLM pada saat inferensi. Menurut survei metodologi *prompting* oleh Liu et al. [14], perumusan instruksi berbasis aturan eksplisit berfungsi mengarahkan ruang probabilitas model pra-latih agar fokus pada batas keputusan domain yang diinginkan. Hal ini juga didukung oleh studi kasus Trad dan Chehab [35] pada deteksi situs *phishing*, yang menunjukkan bahwa *prompt engineering* yang dirancang terstruktur mampu menghasilkan performa klasifikasi kompetitif tanpa biaya pelatihan ulang bobot (*fine-tuning*) yang besar, sementara Zhang et al. [50] menekankan pentingnya aturan pembatasan bukti guna menekan risiko halusinasi model dalam analisis keamanan siber.

Selain memetakan definisi sembilan kategori, aturan sistem dalam model LLM pada penelitian ini memuat lima kaidah kendali keputusan yang dirancang dari temuan karakteristik data aktual di lapangan, sebagaimana dirangkum pada Tabel 3.3.

**Tabel 3.3 Pemetaan Definisi Operasional Berbasis Referensi ke Aturan Keputusan Model LLM**

| Kode Aturan | Nama Aturan Keputusan (*Prompt Rule*) | Rumusan Kaidah yang Diterapkan pada Model LLM | Dasar Referensi |
| :-: | --- | --- | --- |
| `R1` | Pemisahan Pelaku Ilegal vs Pemberitaan/Edukasi | Model wajib membedakan situs yang secara aktif menyelenggarakan atau mempromosikan aktivitas ilegal dari situs berita, pemerintah, kampus, atau edukasi yang sekadar memberitakan topik judi online, pinjol ilegal, maupun *phishing* (wajib dilabeli `legal_aman`). | UU No. 1/2024 [25], Bozzolan et al. [9], Liu et al. [14] |
| `R2` | Pemisahan *Fintech* Berizin OJK vs Pinjol Ilegal | Model mengklasifikasikan penawaran pinjaman sebagai `pinjol_ilegal` apabila ditemukan ciri tanpa izin OJK, klaim cair tanpa verifikasi, APK tidak resmi, atau jasa galbay/gestun, sementara penyelenggara resmi berizin OJK diklasifikasikan sebagai `legal_aman`. | UU No. 4/2023 [26], Satgas PASTI OJK [40], [2] |
| `R3` | Kaidah Bukti Minimum Anti-Halusinasi | Apabila konten halaman kosong, berupa galat HTTP, halaman parkir domain, atau hadangan WAF tanpa informasi cukup, model dilarang menebak kategori ilegal dan wajib menetapkan `parkir_mati` dengan `status_legalitas` bernilai `tidak_pasti` (kecuali domain resmi terverifikasi seperti `.go.id` atau `.ac.id` dengan catatan penurunan keyakinan). | Zhang et al. [50], Aljabri et al. [8] |
| `R4` | Penilaian Multi-Sinyal (URL, SSL, dan Konten) | Model wajib menimbang secara serentak struktur URL, ekstensi domain, keabsahan sertifikat SSL, jumlah pengalihan, judul, deskripsi meta, dan potongan teks isi, lalu menuliskan 1 hingga 5 bukti konkret ke kolom `indikator_terdeteksi` serta penalaran Bahasa Indonesia ke `ringkasan_analisis`. | Aljofey et al. [17], Zieni et al. [7], Rashid et al. [30] |
| `R5` | Pencegahan Kebocoran Label (*No Label Leakage*) | Kolom `kategori_awal` yang berasal dari kueri pencarian atau daftar sumber bibit tidak pernah dimasukkan ke dalam *payload* input LLM, sehingga klasifikasi sepenuhnya bertumpu pada bukti objektif URL dan konten halaman. | Trad & Chehab [35], Rainio et al. [32] |

---

## 3.3 Pengumpulan Data dan Perancangan *Data Warehouse*

Tahap kedua (*Data Understanding*) dan ketiga (*Data Preparation*) dalam siklus CRISP-DM diwujudkan melalui pemisahan arsitektur yang jelas antara komponen pengumpulan data di server *cloud* luar negeri dan komponen gudang data (*Data Warehouse*) di komputer lokal. Pemisahan ini dilandasi dua temuan empiris resmi dari Kementerian Komdigi. Pertama, dalam Siaran Pers Komdigi tanggal 1 Oktober 2026 [3], pemerintah menyatakan bahwa penanganan 4,1 juta konten perjudian (3,6 juta di antaranya berbentuk situs dan alamat IP) menghadapi karakter kejahatan transnasional karena sebagian besar alamat IP situs perjudian berada di luar negeri namun menargetkan masyarakat Indonesia, sementara pelaku terus beregenerasi membuat situs baru serta menyusup melalui kolom komentar platform digital. Kedua, dalam Siaran Pers Komdigi tanggal 8 Oktober 2026 [4], dilaporkan bahwa dari 5,15 juta konten negatif yang ditangani sejak Oktober 2024 hingga September 2026, tercatat pula 43.475 konten perjudian yang tersebar melalui layanan Google dan YouTube sepanjang tahun 2025.

Menjalankan *crawler* dari mesin virtual (*Virtual Private Server*) di region Singapura memungkinkan sistem mengamati halaman asli situs target tanpa terhalang pemblokiran DNS penyedia internet domestik, sekaligus mengisolasi perangkat lokal dari risiko membuka tautan berbahaya secara langsung. Di sisi lain, pengelolaan *Data Warehouse* di lingkungan lokal menggunakan kontainer Docker PostgreSQL 16 menjamin kendali penuh terhadap integritas data, efisiensi biaya *cloud*, dan keleluasaan saat melakukan seleksi kualitas data menuju tahap pemodelan. Keseluruhan arsitektur pengumpulan data, proses ETL, dan susunan *Star Schema* diperlihatkan pada Gambar 3.3.

![Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL](../Gambar/gambar_3_3_arsitektur_collecting_warehouse.png)

*Gambar 3.3 Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL*

### 3.3.1 Arsitektur Pengumpulan Data Multi-Sumber Menggunakan Bahasa Go

Pengumpulan data situs web dalam skala besar membutuhkan efisiensi memori dan konkurensi jaringan yang tinggi. Oleh karena itu, modul pengumpul data (`1_Data_Collecting`) dibangun menggunakan bahasa pemrograman Go dengan pola *worker pool* paralel sebanyak 35 hingga 40 *goroutine* yang dijalankan di VPS Microsoft Azure region Singapura. Pemilihan strategi akuisisi multi-sumber ini merujuk pada kerangka *Cyber Threat Intelligence* (CTI) proaktif yang diuraikan oleh Sun et al. [41] serta tinjauan Safi dan Singh [6] mengenai keterbatasan daftar hitam statis yang cepat usang menghadapi kemunculan domain baru (*zero-day*). Selain itu, studi perbandingan metode pengumpulan data oleh Jatnika et al. [19] menegaskan bahwa data hasil *web mining* membutuhkan perancangan ekstraksi dan kendali kualitas yang sistematis sejak hulu agar layak dipakai dalam penambangan data.

Sebelum *crawling* dijalankan, program mengumpulkan daftar bibit URL dari tiga jalur utama agar komposisi kelas situs ilegal dan legal tetap kaya serta beragam:

1. **Jalur Ekstraksi YouTube (YouTube Data API v3).** Mengacu pada penelitian Kamdan et al. [5] mengenai maraknya promosi judi online terselubung di komentar YouTube Indonesia serta studi analisis komentar YouTube oleh Chairat et al. [15], modul `ambil_bibit_youtube.go` mencari video populer berdasarkan daftar kata kunci rawan, lalu mengekstrak tautan eksternal dari deskripsi video, teks komentar, serta bio profil kanal komentator. Modul utilitas teks juga menerapkan normalisasi Unicode NFKC untuk memecah samaran huruf dekoratif (seperti penulisan nama merek memakai karakter matematis tebal) menjadi kata kunci pencarian lanjutan.
2. **Jalur Mesin Pencari (Serper Search API).** Modul `ambil_bibit_pencarian.go` menelusuri kumpulan kata kunci terkurasi untuk kategori judi online, pinjaman online ilegal, situs bajakan, penipuan/*phishing*, serta kata kunci situs legal dan edukasi Indonesia guna menjaring alamat situs yang benar-benar masih aktif terindeks.
3. **Jalur Umpan Publik Skala Besar dan Ekspansi Tautan.** Untuk mencapai skala *big data* melampaui 100.000 rekaman secara merata, modul `ambil_bibit_publik.go` mengombinasikan daftar terbuka komunitas keamanan dan direktori tepercaya secara bergiliran, meliputi Tranco Top 1 Million dan daftar situs resmi Indonesia sebagai kelompok pembanding legal, serta Phishing.Database, OpenPhish, Hagezi Threat Intelligence Feeds (TIF), Hagezi Gambling, dan BlocklistProject Piracy.

Saat mengunjungi tiap URL dalam antrean, modul `crawler_situs.go` melakukan penelusuran rantai pengalihan (*redirect chain*) dari layanan pemendek tautan seperti `bit.ly`, `linktr.ee`, `heylink.me`, dan `s.id` hingga mencapai alamat tujuan akhir. Program juga menerapkan saringan awal untuk mengabaikan alamat surel dan halaman login umum media sosial agar antrean tetap fokus pada situs target. Selanjutnya, pemindai pasif (*passive scanner*) mencatat alamat IP tujuan, kode status HTTP, keabsahan serta penerbit sertifikat SSL/TLS, *header server*, dan waktu respons tanpa menjalankan skrip JavaScript serta tanpa mengunduh berkas biner berbahaya. Apabila respons berupa dokumen HTML yang sah, program mengekstrak judul halaman, deskripsi meta, potongan teks bersih, dan tautan keluar untuk ekspansi *crawling* hingga kedalaman dua tingkat. Seluruh hasil ditulis secara bertahap baris demi baris ke arsip terkompresi `.jsonl.gz` dan ditransfer ke komputer lokal melalui protokol SCP. Dari seluruh eksekusi *batch* VPS, sistem berhasil menghimpun tepat **107.830 rekaman mentah** yang mencakup **101.109 situs unik**, dengan distribusi sumber terbesar berasal dari Tranco (23.642), Phishing.Database (23.641), Hagezi TIF (23.636), Hagezi Gambling (23.635), ekspansi tautan (8.845), BlocklistProject Piracy (2.308), pencarian Serper (878), OpenPhish (876), deskripsi dan komentar YouTube (289), serta daftar situs aman Indonesia dan input manual (80).

### 3.3.2 Proses ETL, Deduplikasi SHA-256, dan *Star Schema* PostgreSQL

Arsip mentah hasil *crawling* masih menyimpan beragam ketidakseragaman, seperti parameter pelacakan URL, halaman galat jaringan, potongan *markup* HTML, hingga puluhan domain *mirror* judi online yang menampilkan teks halaman identik. Mengacu pada tinjauan proses *Extract, Transform, Load* (ETL) oleh Khan et al. [42] serta arsitektur *Data Warehouse* dan *Data Mart* oleh Nambiar dan Mundra [43], saya membangun alur pengolahan data menggunakan Python (`2_Data_Warehouse`) menuju basis data PostgreSQL 16 dalam tiga lapisan berurutan: lapisan penampungan sementara (*Staging*), inti *Star Schema*, dan *Data Mart* bersih siap pemodelan.

Pada tahap *Extract*, skrip `muat_ke_warehouse.py` memuat seluruh 107.830 baris arsip `.jsonl.gz` secara utuh ke tabel penampungan `stg_hasil_crawl` agar arsip mentah tetap terjaga bila suatu saat dibutuhkan audit ulang. Pada tahap *Transform*, skrip melakukan kanonikalisasi URL dengan menghapus parameter pelacakan umum, memisahkan ekstensi domain tingkat atas termasuk domain majemuk Indonesia seperti `.co.id`, `.go.id`, dan `.ac.id`, membersihkan karakter berlebih dari judul dan isi halaman, menghitung jumlah kata serta panjang karakter, dan mendeteksi bahasa teks secara otomatis.

Langkah krusial dalam tahap transformasi adalah penghapusan duplikasi konten lintas domain menggunakan fungsi *hash* kriptografis **SHA-256**. Mengacu pada standar resmi *Secure Hash Standard* (FIPS PUB 180-4) yang diterbitkan oleh *National Institute of Standards and Technology* (NIST) [29], algoritma SHA-256 memetakan pesan masukan berpanjang sembarang hingga kurang dari $2^{64}$ bit menjadi ringkasan (*message digest*) berukuran tetap 256 bit atau 64 karakter heksadesimal yang bersifat tahan kolisi (*collision-resistant*), sehingga perubahan sekecil apa pun pada teks akan menghasilkan nilai *hash* yang berbeda. Pada sistem ini, sidik jari konten $h_i$ bagi setiap situs ke-$i$ dihitung dari gabungan teks judul $j_i$, deskripsi meta $d_i$, dan teks bersih $t_i$ yang telah dinormalisasi sebagai berikut:

$$h_i = \text{SHA-256}\!\left(\text{norm}(j_i) \parallel \text{norm}(d_i) \parallel \text{norm}(t_i)\right) \in \{0,1\}^{256} \tag{3.1}$$

Melalui persamaan (3.1), berbagai domain *mirror* yang memuat isi halaman persis sama cukup disimpan satu kali pada tabel dimensi konten `dim_konten` berdasarkan kunci unik `hash_konten`. Mekanisme ini secara langsung menghemat ruang penyimpanan basis data sekaligus mencegah pemborosan kuota token LLM pada tahap pemodelan. Susunan lengkap sepuluh tabel yang dibentuk pada *Data Warehouse* PostgreSQL 16 dirangkum pada Tabel 3.4.

**Tabel 3.4 Struktur Tabel *Star Schema* dan *Data Mart* pada *Data Warehouse* PostgreSQL 16**

| No | Nama Tabel | Lapisan / Peran | Isi Utama dan Kunci Relasi |
| :-: | --- | --- | --- |
| 1 | `stg_hasil_crawl` | *Staging* (Bronze) | Penampungan sementara 107.830 rekaman mentah hasil *crawling* VPS lengkap dengan *payload* mentah dan penanda status ETL (`sudah_diproses`). |
| 2 | `dim_situs` | Dimensi | Entitas 101.109 situs unik memuat `domain`, `url_kanonikal`, `tld`, `ip_address`, `ssl_valid`, `ssl_issuer`, `server_header`, dan `adalah_shortener`. |
| 3 | `dim_konten` | Dimensi | Entitas konten bersih memuat kunci unik `hash_konten` (SHA-256 64 karakter), `judul`, `deskripsi_meta`, `teks_bersih`, `bahasa`, dan `jumlah_kata`. |
| 4 | `dim_sumber` | Dimensi | Asal jalur pengumpulan bibit (`tipe_sumber`, `kategori_awal`, `detail_sumber`) dari YouTube, Serper, umpan publik, maupun ekspansi tautan. |
| 5 | `dim_waktu` | Dimensi | Dimensi kalender berformat `YYYYMMDD` memuat tanggal, hari, bulan, kuartal, dan tahun guna mendukung analisis tren berkala. |
| 6 | `dim_kategori` | Dimensi | Tabel acuan sembilan kategori klasifikasi situs web beserta status legalitas bakunya sesuai Tabel 3.2. |
| 7 | `fakta_crawl_situs` | Fakta | Mencatat setiap kejadian *crawling* beserta metrik teknis (`status_http`, `jumlah_redirect`, `rantai_redirect`, `jumlah_tautan_keluar`, `waktu_respon_ms`, `status_crawl`). |
| 8 | `fakta_hasil_analisis_llm` | Fakta | Menyimpan keluaran klasifikasi LLM meliputi kategori, status legalitas, status keamanan, skor risiko, tingkat keyakinan, latensi, konsumsi token, dan `output_json_lengkap` berindeks GIN (`JSONB`). |
| 9 | `tabel_evaluasi_gold` | Validasi | Menyimpan label kebenaran dasar (*ground truth*) hasil verifikasi manual dan rujukan otoritas resmi sebagai acuan evaluasi BAB IV. |
| 10 | `mart_situs_siap_model` | *Data Mart* Bersih | Tabel terkurasi berisi 31.955 situs layak model (`status_crawl = 'sukses'` dan `jumlah_kata >= 20`) lengkap dengan penanda `adalah_konten_unik` SHA-256. |

Hasil eksplorasi awal pada `fakta_crawl_situs` memperlihatkan bahwa sebagian besar domain berbahaya di internet berumur pendek sehingga tidak lagi merespons saat dikunjungi (43.433 rekaman berstatus `sukses`, sedangkan sisanya mengalami galat jaringan, galat HTTP, *timeout*, halaman kosong, atau bukan HTML). Oleh sebab itu, skrip `buat_data_mart.py` membentuk tabel khusus `mart_situs_siap_model` dengan syarat ketat `status_crawl = 'sukses'`, `jumlah_kata >= 20`, serta teks bersih tidak kosong, lalu memilih satu rekaman crawl terbaik per situs unik dan memberi penanda `adalah_konten_unik` untuk perwakilan pertama tiap *hash* SHA-256. Proses kurasi ini menghasilkan **31.955 situs bersih** (sekitar 29,6% dari 107.830 rekaman mentah), yang terdiri atas **29.873 situs berkonten unik SHA-256** dan **2.082 situs berkonten duplikat lintas domain** yang berhasil dieliminasi dari antrean inferensi LLM. Profil komposisi *Data Mart* bersih tersebut disajikan pada Tabel 3.5.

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

Sebagaimana terlihat pada Tabel 3.5, sebaran awal antar-kategori bersifat tidak seimbang (*imbalanced*), misalnya `legal_aman` mencapai 11.202 konten unik sedangkan `pinjol_ilegal` berjumlah 62 konten unik. Guna memastikan penarikan sampel untuk pemodelan LLM berjalan adil tanpa menghabiskan stok kategori minoritas secara tiba-tiba, modul pemodelan menerapkan *Proportional Stratified Random Sampling* menggunakan metode *Largest Remainder* dengan *random seed* tetap (`seed = 42`) agar setiap pengambilan sampel dapat direproduksi kembali secara konsisten.

---

## 3.4 Analisis Mendalam Arsitektur dan Formulasi Matematis *Large Language Model*

Pada fase *Modeling* dalam CRISP-DM, inti kecerdasan sistem penelitian ini terletak pada pemanfaatan *Large Language Model* (LLM) berbasis arsitektur Transformer untuk mengubah masukan gabungan berupa URL, metadata teknis, dan teks halaman web menjadi keluaran klasifikasi berformat JSON yang ketat. Pemilihan paradigma berbasis Transformer ini sejalan dengan temuan penelitian Asri et al. [16] dan Chairat et al. [15] di lingkungan ITPLN yang menunjukkan keunggulan representasi kontekstual arsitektur Transformer dalam mengolah teks berbahasa Indonesia dibanding metode tradisional. Sebagai perbandingan, penelitian Siswipraptini et al. [10] yang mengklasifikasikan sepuluh kategori teks hasil *web scraping* menggunakan algoritma kemiripan kosinus (*Cosine Similarity*) hanya mencapai akurasi tertinggi 33,5% karena pendekatan berbasis kecocokan kata semata kesulitan menangkap konteks kalimat dan ambiguitas makna.

Secara operasional, sistem ini menggunakan model Google Gemini varian ringan (`gemini-3.5-flash-lite`) melalui Gemini Interactions API. Mengacu pada laporan teknis Gemini Team [44], [45], keluarga model Gemini dibangun di atas pengembangan arsitektur Transformer *decoder-only* dengan dukungan konteks panjang dan efisiensi komputasi (termasuk pendekatan *Mixture-of-Experts* pada lini model modern), sehingga mampu memproses beberapa dokumen web sekaligus dalam satu panggilan API. Pemilihan model varian ringan juga selaras dengan studi Goldenits et al. [37] yang menunjukkan bahwa model bahasa berukuran efisien memberikan keseimbangan optimal antara akurasi klasifikasi situs berbahaya, latensi rendah, dan efisiensi biaya operasional.

Untuk menjelaskan secara komprehensif bagaimana masukan sebuah situs web diproses secara matematis di dalam LLM hingga menghasilkan keputusan kategori tertentu, aliran transformasi internal model dibedah menjadi lima tahapan berurutan yang divisualisasikan pada Gambar 3.4.

![Gambar 3.4 Arsitektur Internal dan Aliran Transformasi Matematis Large Language Model](../Gambar/gambar_3_4_arsitektur_matematis_llm.png)

*Gambar 3.4 Arsitektur Internal dan Aliran Transformasi Matematis Large Language Model*

### 3.4.1 Konstruksi Input Terpadu, Tokenisasi Subkata, dan *Embedding*

Berdasarkan studi Aljofey et al. [17] serta Wang dan Hooi [18], penggabungan sinyal URL bersama konten halaman web secara konsisten meningkatkan kemampuan sistem dalam mengenali situs berbahaya dibanding hanya membaca teks halaman semata. Oleh karena itu, setiap situs ke-$i$ yang diambil dari `mart_situs_siap_model` direpresentasikan sebagai pasangan data $x_i = (u_i, m_i, c_i)$, di mana $u_i$ mencakup URL kanonikal, domain, dan TLD; $m_i$ memuat metadata teknis pasif meliputi status HTTP, validitas dan penerbit SSL, jumlah *redirect*, status pemendek tautan, bahasa, dan jumlah kata; serta $c_i$ memuat judul halaman (maksimal 250 karakter), deskripsi meta (maksimal 300 karakter), dan potongan teks bersih (maksimal 1.500 karakter).

Mengikuti formulasi paradigma *prompting* oleh Liu et al. [14], masukan situs $x_i$ digabungkan dengan instruksi aturan sistem $I_{\text{sys}}$ dari Sub-bab 3.2.3 melalui fungsi pemetaan $x' = f_{\text{prompt}}(I_{\text{sys}}, x_1, \dots, x_B)$ untuk satu *batch* berukuran $B = 10$ situs. Sebagaimana dijelaskan dalam survei komprehensif Zhao et al. [13], string masukan $x'$ terlebih dahulu dipecah oleh *tokenizer* subkata (*subword tokenization*) menjadi urutan $n$ token diskret $X = (x_1, x_2, \dots, x_n)$ yang diambil dari kosakata model $\mathcal{V}$. Pemecahan subkata sangat menguntungkan bagi analisis URL situs ilegal karena rangkaian kata majemuk tanpa spasi (seperti `slotgacor88` atau `pinjolcepatcair`) tetap dapat diurai menjadi potongan bermakna (`slot`, `gacor`, `88`) tanpa berubah menjadi token tidak dikenal.

Selanjutnya, merujuk pada arsitektur Transformer oleh Vaswani et al. [11], setiap indeks token $x_k$ dipetakan melalui matriks *embedding* terlatih $W_E \in \mathbb{R}^{|\mathcal{V}| \times d_{\text{model}}}$ menjadi vektor padat berdimensi $d_{\text{model}}$ dan ditambahkan informasi urutan posisi $P$ (melalui *positional encoding* atau pengodean posisi rotasional pada LLM modern) sehingga membentuk matriks representasi awal $H^{(0)}$:

$$H^{(0)} = E(X) + P, \quad H^{(0)} \in \mathbb{R}^{n \times d_{\text{model}}} \tag{3.2}$$

### 3.4.2 Mekanisme *Causal Scaled Dot-Product* dan *Multi-Head Self-Attention*

Inti penalaran semantik pada LLM berlangsung di dalam tumpukan $L$ blok *Transformer decoder*. Pada setiap lapisan $l \in \{1, \dots, L\}$, matriks representasi $H^{(l-1)}$ diproyeksikan secara linear ke dalam tiga ruang vektor berbeda menggunakan matriks bobot terlatih $W^Q, W^K, W^V$, yaitu *Query* ($Q = H^{(l-1)} W^Q$), *Key* ($K = H^{(l-1)} W^K$), dan *Value* ($V = H^{(l-1)} W^V$). Menurut formulasi Vaswani et al. [11] yang diadaptasi ke arsitektur *decoder-only* autoregresif sebagaimana dibahas oleh Zhao et al. [13], bobot keterkaitan antar-token dihitung melalui mekanisme *Causal Scaled Dot-Product Self-Attention*:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V \tag{3.3}$$

Pada persamaan (3.3), faktor pembagi $\sqrt{d_k}$ (dengan $d_k$ menyatakan dimensi vektor *key*) berfungsi menstabilkan besaran hasil perkalian titik agar nilai gradien *softmax* tidak mengalami saturasi. Sementara itu, matriks masker kausal $M \in \mathbb{R}^{n \times n}$ bernilai $0$ pada elemen segitiga bawah ($i \ge j$) dan bernilai $-\infty$ pada elemen segitiga atas ($i < j$), sehingga setiap token pada posisi ke-$i$ hanya dapat memperhatikan dirinya sendiri serta token-token sebelumnya tanpa membocorkan informasi token masa depan.

Untuk menangkap berbagai pola hubungan lintas-sinyal secara serentak, mekanisme perhatian dijalankan secara paralel melalui $h$ kepala perhatian (*Multi-Head Attention* / MHA) sebagaimana dirumuskan oleh Vaswani et al. [11]:

$$\text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \dots, \text{head}_h) W^O, \quad \text{head}_r = \text{Attention}(Q W_r^Q, K W_r^K, V W_r^V) \tag{3.4}$$

Melalui persamaan (3.3) dan (3.4), dapat dipahami secara konkret bagaimana input URL dan konten memengaruhi keluaran klasifikasi. Pada contoh pertama, ketika sebuah situs memuat token URL `slot88` disertai token teks `deposit`, `RTP`, dan `maxwin`, perkalian $QK^T$ menghasilkan bobot perhatian tinggi yang saling menguatkan antar-token tersebut serta terhubung dengan kaidah `judi_online` pada *system prompt*. Sebaliknya, pada contoh kedua, apabila token `judi` dan `slot` muncul di dalam paragraf tetapi disertai token domain `kompas.com`, `ssl_valid: true`, dan frasa jurnalistik `polisi menangkap`, kepala perhatian lain menyalurkan bobot kuat menuju aturan disambiguasi `R1`, sehingga representasi semantik mengarah pada kelas `legal_aman` dan bukan `judi_online`.

### 3.4.3 Koneksi Residual, Normalisasi Lapisan, dan *Feed-Forward Network*

Keluaran dari lapisan *Multi-Head Attention* kemudian digabungkan kembali dengan masukan sebelumnya melalui koneksi residual (*residual connection*) dan distabilkan distribusinya melalui normalisasi lapisan (*Layer Normalization* / *RMSNorm*), lalu diproses oleh jaringan saraf maju posisi demi posisi (*Position-wise Feed-Forward Network* / FFN). Merujuk pada Vaswani et al. [11] dan tinjauan Zhao et al. [13], transformasi pada lapisan ke-$l$ dinyatakan melalui dua persamaan berikut:

$$\tilde{H}^{(l)} = \text{LayerNorm}\!\left(H^{(l-1)} + \text{MultiHead}(H^{(l-1)})\right) \tag{3.5}$$

$$H^{(l)} = \text{LayerNorm}\!\left(\tilde{H}^{(l)} + \text{FFN}(\tilde{H}^{(l)})\right), \quad \text{FFN}(z) = \sigma(z W_1 + b_1) W_2 + b_2 \tag{3.6}$$

Pada persamaan (3.6), fungsi aktivasi non-linear $\sigma(\cdot)$ (seperti GELU atau SwiGLU pada arsitektur LLM modern) bersama pasangan matriks proyeksi $W_1, W_2$ berperan mentransformasi informasi kontekstual yang baru dihimpun oleh lapisan *attention* menjadi abstraksi fitur tingkat tinggi. Proses ini diulang secara bertingkat sebanyak $L$ lapisan sehingga representasi pada vektor keadaan akhir $h_t^{(L)}$ telah merangkum keseluruhan bukti leksikal URL, keabsahan SSL, isi halaman, dan aturan legalitas secara terpadu.

### 3.4.4 Pembangkitan *Autoregressive* dengan *Temperature* dan *FSM Constrained JSON Decoding*

Setelah representasi kontekstual pada lapisan terakhir $h_t^{(L)}$ terbentuk, LLM membangkitkan token keluaran $y_1, y_2, \dots, y_m$ satu per satu secara *autoregressive*. Mengacu pada formulasi probabilistik Brown et al. [12] serta Liu et al. [14], vektor keadaan akhir diproyeksikan menuju skor mentah (*logit*) atas seluruh kosakata melalui matriks proyeksi keluaran $z_t = h_t^{(L)} W_{\text{out}} \in \mathbb{R}^{|\mathcal{V}|}$.

Namun, pada sistem produksi berbasis basis data relasional, pembangkitan teks bebas berisiko menghasilkan struktur format yang tidak konsisten. Penelitian Liu et al. [21] menegaskan bahwa kendala keluaran terstruktur (*structured output*) merupakan prasyarat utama agar hasil LLM dapat diintegrasikan langsung ke dalam *Data Warehouse* dan aplikasi hilir, sementara studi Tam et al. [52] mencatat bahwa penerapan batasan format perlu dirancang selaras dengan skema klasifikasi yang ringkas agar tidak menurunkan kualitas penalaran model.

Untuk menjamin bahwa setiap respons Gemini API selalu mematuhi skema Pydantic `BatchHasilAnalisis` tanpa satu pun galat sintaksis JSON maupun kode kategori di luar sembilan kelas resmi, sistem mengaktifkan parameter `response_format` bertipe `application/json` yang secara teoretis diformulasikan oleh Willard dan Louf [22] sebagai *Constrained Decoding* berbasis *Finite-State Machine* (FSM). Pada setiap langkah pembangkitan ke-$t$ dengan status tata bahasa JSON $s_t$, mesin keadaan menentukan himpunan bagian token kosakata yang sah $\mathcal{V}_{\text{valid}}(s_t) \subseteq \mathcal{V}$, kemudian melakukan pemaskingan *logit* sebelum fungsi *softmax* diterapkan:

$$\tilde{z}_{t,v} = \begin{cases} z_{t,v}, & \text{jika } v \in \mathcal{V}_{\text{valid}}(s_t) \\ -\infty, & \text{jika } v \notin \mathcal{V}_{\text{valid}}(s_t) \end{cases} \tag{3.7}$$

Selanjutnya, probabilitas bersyarat terpilihnya token keluaran $y_t$ dihitung menggunakan fungsi *softmax* berskala *temperature* $T > 0$ sebagaimana dirumuskan pada persamaan (3.8):

$$P(y_t \mid X, y_{<t}) = \frac{\exp(\tilde{z}_{t, y_t} / T)}{\sum_{v \in \mathcal{V}} \exp(\tilde{z}_{t, v} / T)} \tag{3.8}$$

Kombinasi persamaan (3.7) dan (3.8) menghasilkan dua jaminan matematis penting bagi sistem klasifikasi ini. Pertama, setiap token $v \notin \mathcal{V}_{\text{valid}}(s_t)$ memperoleh probabilitas tepat nol karena $\exp(-\infty) = 0$, sehingga keluaran dijamin selalu membentuk objek JSON sah dengan nilai `kode_kategori` tepat berada dalam himpunan 9 kategori baku. Kedua, pada skrip `klasifikasi_llm.py`, parameter *temperature* diatur sangat rendah pada nilai $T = 0{,}1$. Secara matematis, pembagian *logit* dengan nilai $T$ kecil memperlebar selisih eksponensial antara kandidat kelas tertinggi dan kandidat lainnya sehingga distribusi probabilitas menjadi tajam, deterministik, serta stabil saat eksperimen diulang.

Selain label kategori, skema JSON juga mewajibkan kolom `indikator_terdeteksi` dan `ringkasan_analisis` dalam Bahasa Indonesia. Rancangan ini mengadopsi gagasan Rashid et al. [30] yang memosisikan LLM bukan sekadar pemberi label gelap (*black-box classifier*), melainkan sekaligus *explainer* yang menyajikan alasan teraudit di balik setiap keputusan klasifikasi. Spesifikasi lengkap sembilan atribut keluaran JSON dan pemetaannya ke tabel fakta PostgreSQL tercantum pada Tabel 3.6.

**Tabel 3.6 Spesifikasi Skema Keluaran Terstruktur JSON (`HasilAnalisisSatuSitus`) dan Pemetaan ke PostgreSQL**

| No | Atribut JSON | Tipe Data & Batasan Skema | Kolom Tujuan di `fakta_hasil_analisis_llm` | Peran dalam Sistem |
| :-: | --- | --- | --- | --- |
| 1 | `id_situs` | `integer` (wajib sama dengan input) | `id_situs` (`BIGINT` FK) | Menjamin kecocokan 1-ke-1 antara situs input dan hasil klasifikasi dalam satu *batch*. |
| 2 | `kode_kategori` | `Literal` (9 kode baku Tabel 3.2) | `id_kategori` (`INTEGER` FK) | Label klasifikasi utama yang dipetakan ke tabel dimensi `dim_kategori`. |
| 3 | `status_legalitas` | `Literal["ilegal", "legal", "tidak_pasti"]` | `status_legalitas` (`VARCHAR`) | Status kepatuhan situs terhadap peraturan perundang-undangan RI. |
| 4 | `status_keamanan` | `Literal["tidak_aman", "aman", "mencurigakan"]` | `status_keamanan` (`VARCHAR`) | Penilaian tingkat ancaman siber dan risiko keamanan bagi pengguna. |
| 5 | `skor_risiko` | `integer` (rentang `0` sampai `100`) | `skor_risiko` (`SMALLINT`) | Indikator kuantitatif tingkat keparahan bahaya atau ilegalitas situs. |
| 6 | `tingkat_keyakinan` | `float` (rentang `0,000` sampai `1,000`) | `tingkat_keyakinan` (`NUMERIC`) | Perkiraan kepercayaan model berdasarkan kelengkapan bukti URL dan konten. |
| 7 | `nama_brand` | `string` (opsional) | `nama_brand` (`VARCHAR`) | Nama merek, organisasi, atau nama jaringan situs ilegal yang teridentifikasi. |
| 8 | `indikator_terdeteksi` | `list[string]` (1 sampai 5 bukti utama) | `indikator_terdeteksi` (`JSONB`) | Daftar sinyal spesifik dari URL, SSL, atau teks yang melandasi keputusan model. |
| 9 | `ringkasan_analisis` | `string` (1–2 kalimat Bahasa Indonesia) | `ringkasan_analisis` (`TEXT`) | Penjelasan singkat teraudit mengenai isi halaman dan alasan penetapan kategori. |

Untuk mematuhi batas *rate limit* kuota API (15 permintaan per menit) sekaligus menjaga efisiensi pemakaian token, setiap panggilan mengirim 10 situs dalam satu *batch* dengan jeda 4,5 detik antar-permintaan dan mekanisme pengulangan otomatis (*exponential backoff*) hingga 4 kali jika terjadi galat jaringan sementara. Seluruh respons tervalidasi ditulis segera (*flush*) ke cadangan berkas `.jsonl` pada `4_Hasil/output_json/` sebelum dimuat balik ke tabel `fakta_hasil_analisis_llm` oleh modul `simpan_hasil_ke_warehouse.py`.

---

## 3.5 Rancangan Evaluasi dan *Deployment* Sistem

Dua fase terakhir dalam kerangka CRISP-DM memastikan bahwa kualitas model tidak hanya diklaim secara subjektif, tetapi diukur secara kuantitatif serta diwujudkan menjadi perangkat lunak yang dapat dioperasikan langsung oleh pengguna maupun penguji.

### 3.5.1 Rancangan Evaluasi Kuantitatif Multi-Kelas (*Evaluation*)

Mengingat klasifikasi situs web pada penelitian ini melibatkan sembilan kelas dengan sebaran data yang tidak merata (*imbalanced classes*), pemilihan metrik evaluasi tidak boleh hanya bergantung pada akurasi total (*overall accuracy*). Menurut ulasan metrik klasifikasi multi-kelas oleh Grandini et al. [31] serta panduan evaluasi pembelajaran mesin oleh Rainio et al. [32], nilai akurasi keseluruhan dapat terlihat tinggi secara semu apabila model hanya menebak kelas mayoritas dengan baik namun gagal mendeteksi kelas minoritas yang kritis (seperti `pinjol_ilegal` dan `phishing_scam`). Oleh sebab itu, evaluasi kinerja klasifikasi terhadap sampel kunci jawaban (*Gold Standard*) pada `tabel_evaluasi_gold` menggunakan *Confusion Matrix* multi-kelas berukuran $K \times K$ beserta lima metrik baku berikut:

$$\text{Accuracy} = \frac{\sum_{c=1}^{K} TP_c}{N} \tag{3.9}$$

$$\text{Precision}_c = \frac{TP_c}{TP_c + FP_c} \tag{3.10}$$

$$\text{Recall}_c = \frac{TP_c}{TP_c + FN_c} \tag{3.11}$$

$$F1_c = \frac{2 \times \text{Precision}_c \times \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c} \tag{3.12}$$

$$\text{Macro-}F1 = \frac{1}{K}\sum_{c=1}^{K} F1_c, \qquad \text{Weighted-}F1 = \sum_{c=1}^{K} \frac{N_c}{N} F1_c \tag{3.13}$$

Pada persamaan (3.9) hingga (3.13), $N$ menyatakan jumlah total situs pada himpunan uji *Gold Standard*, $K$ menyatakan jumlah kategori aktif yang diuji, $N_c$ adalah jumlah sampel aktual pada kelas $c$, sedangkan $TP_c$, $FP_c$, dan $FN_c$ masing-masing menyatakan jumlah prediksi benar positif, salah positif, dan salah negatif bagi kelas $c$. Nilai *Macro-F1* dijadikan acuan utama karena memberi bobot setara bagi setiap kategori tanpa terpengaruh dominasi jumlah sampel kelas tertentu.

Untuk menguji keandalan sistem secara menyeluruh pada BAB IV, saya merancang tiga skenario evaluasi terstruktur sebagaimana dirangkum pada Tabel 3.7. Secara khusus, skenario uji ablasi fitur (`v1_lengkap` melawan `v1_tanpa_metadata`) dirancang untuk menjawab langsung fokus judul skripsi mengenai kontribusi nyata informasi URL dan metadata teknis di samping teks isi halaman, sejalan dengan rancangan pengujian Aljofey et al. [17] serta Wang dan Hooi [18].

**Tabel 3.7 Matriks Skenario Evaluasi Sistem dan Metrik Pengukuran untuk BAB IV**

| No | Skenario Pengujian | Desain Eksperimen dan Sumber Data | Ukuran Evaluasi Utama |
| :-: | --- | --- | --- |
| 1 | Efisiensi *Pipeline* Pengumpulan, ETL, dan *Structured Output* | Analisis menyeluruh terhadap 107.830 rekaman *crawl* VPS, *Data Mart* bersih 31.955 situs, serta log pemrosesan *batch* LLM di PostgreSQL. | Laju sukses *crawling*, persentase reduksi duplikasi konten SHA-256, tingkat kepatuhan skema JSON Pydantic (%), rata-rata latensi (ms), dan konsumsi token per situs. |
| 2 | Evaluasi Akurasi Klasifikasi Terhadap *Gold Standard* | Pengambilan sampel uji terstratifikasi (200 hingga 300 situs) yang diverifikasi manual dan dicocokkan terhadap daftar otoritas (OJK, Komdigi, OpenPhish, Tranco) pada `tabel_evaluasi_gold`. | *Confusion Matrix* multi-kelas, *Accuracy*, *Precision*, *Recall*, *F1-Score* per kategori, *Macro-F1*, dan *Weighted-F1* pada level kategori serta legalitas. |
| 3 | Uji Ablasi Fitur (URL+Konten vs Konten Saja) & Pembandingan Model | Membandingkan performa konfigurasi prompt `v1_lengkap` (URL, metadata SSL/HTTP, dan konten) terhadap `v1_tanpa_metadata` (teks konten saja) serta perbandingan varian model ringan Gemini (`gemini-3.5-flash-lite` vs `gemini-3.1-flash-lite`) pada sampel *Gold Standard* yang sama. | Selisih *Macro-F1*, *Weighted-F1*, *Accuracy*, tingkat kesalahan disambiguasi berita vs pelaku ilegal, serta perbandingan latensi dan efisiensi token. |

### 3.5.2 Rancangan *Deployment* Portal Web dan Keterlacakan Implementasi

Dalam kajian sistematisnya terhadap penerapan CRISP-DM, Schröer et al. [23] menyoroti bahwa 17 dari 24 penelitian penambangan data berhenti pada tahap evaluasi tanpa melanjutkan ke fase *Deployment*. Untuk menutup celah tersebut sekaligus menguji kegunaan praktis keluaran terstruktur LLM sesuai rekomendasi Liu et al. [21], saya membangun sebuah portal web analisis berbasis Next.js pada folder `4_Hasil/aplikasi_web/` yang terhubung langsung dengan *Data Warehouse* PostgreSQL dan Gemini API.

Portal web tersebut dirancang dengan dua kapabilitas utama agar dosen pembimbing, penguji, maupun pengguna umum dapat mengamati kerja sistem secara transparan tanpa menjalankan *crawling* massal di peladen web:

1. **Inspeksi Langsung Satu URL (*Live Single-URL Pipeline*).** Pengguna dapat menempelkan alamat situs web tertentu melalui bilah pencarian di halaman utama. Sistem selanjutnya mengeksekusi enam tahap secara nyata dan menampilkannya dalam grafik alur kerja interaktif, meliputi validasi alamat anti-SSRF, *crawling* HTTP dan pemindaian pasif IP/SSL, proses ETL dan penyimpanan ke PostgreSQL, ringkasan teks bersih yang terkumpul, inferensi *real-time* melalui Gemini API dengan skema JSON ketat, serta penyimpanan hasil analisis kembali ke tabel `fakta_hasil_analisis_llm`.
2. **Eksplorasi *Data Warehouse*, Visualisasi *Data Mart*, dan Arsitektur Sistem.** Portal menyediakan menu khusus untuk menelusuri isi tabel hasil klasifikasi, menampilkan grafik interaktif sebaran 31.955 situs bersih beserta rasio keunikan SHA-256 pada `mart_situs_siap_model`, serta menyajikan visualisasi interaktif susunan komponen arsitektur sistem.

Sebagai bentuk keterlacakan implementasi terhadap tahapan CRISP-DM yang diuraikan sepanjang bab ini, seluruh kode sumber dan berkas proyek diorganisasikan secara modular ke dalam empat direktori utama, yaitu `1_Data_Collecting` (program Go *collector* VPS dan konfigurasi kata kunci), `2_Data_Warehouse` (skema SQL *Star Schema* PostgreSQL 16, ETL Python, dan pembentuk *Data Mart*), `3_Modelling` (skema Pydantic, aturan prompt, klasifikasi *batch* LLM, dan skrip evaluasi), serta `4_Hasil` (cadangan keluaran JSONL, pemuat balik ke PostgreSQL, ekspor statistik BAB IV, dan aplikasi web Next.js).

---

# BAB IV — HASIL DAN PEMBAHASAN

## 4.1 Hasil

Bab ini menyajikan seluruh hasil empiris dari pelaksanaan keenam tahapan metodologi CRISP-DM yang dirancang pada BAB III, mulai dari akuisisi dataset berskala besar di peladen luar negeri, tahapan *preprocessing* dan deduplikasi SHA-256 pada *Data Warehouse* PostgreSQL 16, pemodelan klasifikasi otomatis pada 1.000 sampel produksi, evaluasi kuantitatif empat konfigurasi *Large Language Model* (LLM) terhadap 250 situs *Gold Standard*, hingga implementasi portal web interaktif. Seluruh angka yang dilaporkan diambil secara langsung dari tabel basis data dan berkas hasil evaluasi yang dapat diaudit kembali.

### 4.1.1 Hasil Akuisisi Dataset Multi-Sumber

Eksekusi modul pengumpul data berbahasa Go (`collector_linux`) menggunakan pola *worker pool* paralel sebanyak 35 hingga 40 *goroutine* di *Virtual Private Server* (VPS) Microsoft Azure region Singapura berhasil menghimpun tepat **107.830 rekaman mentah** dari berbagai jalur akuisisi, mencakup **101.109 situs unik** pada tabel dimensi `dim_situs`. Setelah ditambah 22 rekaman hasil pengujian inspeksi langsung melalui portal web interaktif, total riwayat *crawling* yang tercatat pada tabel `fakta_crawl_situs` mencapai **107.852 rekaman** dengan **101.126 situs unik**.

Pada sisi kinerja jaringan, penelusuran pasif terhadap seluruh situs yang berhasil merespons mencatat rata-rata waktu respons sebesar **971,0 milidetik** dengan nilai median **726,0 milidetik**, serta berhasil mengikuti **22.979 kejadian pengalihan URL** (*redirect*) dan mengenali **55 domain layanan pemendek tautan** (*URL shortener*). Dari pemeriksaan sertifikat keamanan pada 101.126 entitas situs unik, ditemukan sebanyak **62.018 situs (61,33%)** memiliki sertifikat SSL/TLS valid, **3.293 situs (3,26%)** memiliki sertifikat tidak valid atau kedaluwarsa, sedangkan **35.815 situs (35,42%)** tidak menyajikan sesi TLS (menggunakan HTTP biasa atau gagal berjabat tangan jaringan). Rincian sebaran status *crawling* serta kontribusi tiap jalur sumber bibit URL ditampilkan pada Tabel 4.1.

**Tabel 4.1 Sebaran Status Hasil *Crawling* dan Jalur Sumber Bibit URL pada `fakta_crawl_situs`**

| No | Dimensi Pengukuran | Kategori Status / Jalur Sumber | Jumlah Rekaman | Proporsi (%) |
| :-: | --- | --- | --: | --: |
| 1 | Status *Crawling* | `sukses` (respons HTML berhasil diekstrak) | 43.433 | 40,27% |
| 2 | Status *Crawling* | `error_jaringan` (DNS mati / koneksi ditolak) | 23.104 | 21,42% |
| 3 | Status *Crawling* | `error_http` (kode 403, 404, 500, 502, 503) | 22.979 | 21,31% |
| 4 | Status *Crawling* | `timeout` (peladen tidak merespons batas waktu) | 12.345 | 11,45% |
| 5 | Status *Crawling* | `kosong` (respons HTTP 200 tanpa isi teks) | 4.643 | 4,30% |
| 6 | Status *Crawling* | `bukan_html` (berkas biner, PDF, gambar, JSON) | 1.348 | 1,25% |
| 7 | Jalur Sumber Bibit | Tranco Top 1 Million (`tranco_top1m`) | 23.642 | 21,92% |
| 8 | Jalur Sumber Bibit | Phishing.Database (`phishing_database`) | 23.641 | 21,92% |
| 9 | Jalur Sumber Bibit | Hagezi Threat Intelligence Feeds (`hagezi_tif`) | 23.636 | 21,92% |
| 10 | Jalur Sumber Bibit | Hagezi Gambling (`hagezi_gambling`) | 23.635 | 21,91% |
| 11 | Jalur Sumber Bibit | Ekspansi Tautan Keluar (*Depth-Limited*, `ekspansi_tautan`) | 8.845 | 8,20% |
| 12 | Jalur Sumber Bibit | BlocklistProject Piracy (`blocklist_piracy`) | 2.308 | 2,14% |
| 13 | Jalur Sumber Bibit | Mesin Pencari Serper & OpenPhish (`pencarian_serper`, `openphish`) | 1.754 | 1,63% |
| 14 | Jalur Sumber Bibit | YouTube API, Daftar Aman RI, Web Interaktif & Manual | 391 | 0,36% |
| | **Total Keseluruhan** | **Seluruh Rekaman pada `fakta_crawl_situs`** | **107.852** | **100,00%** |

Data pada Tabel 4.1 memperlihatkan fakta lapangan yang sangat khas pada penelitian keamanan siber: hampir **59,73% rekaman mentah** (`64.419` rekaman) gagal menghasilkan dokumen HTML bersih karena domain berbahaya cepat mati, memblokir permintaan otomatis, atau mengalami *timeout*. Kondisi ini membenarkan strategi pengumpulan awal melampaui 100.000 URL di VPS luar negeri agar korpus bersih yang tersisa tetap berukuran besar dan representatif.

### 4.1.2 Hasil *Preprocessing*, Deduplikasi SHA-256, dan *Data Mart* Bersih

Tahap *Extract, Transform, Load* (ETL) oleh skrip `muat_ke_warehouse.py` dan seleksi kualitas oleh `buat_data_mart.py` menyaring 107.830 rekaman mentah batch VPS secara bertingkat melalui pembuangan halaman gagal, pembersihan sisa *markup* HTML, kanonikalisasi URL, ambang panjang konten minimal 20 kata, serta perhitungan sidik jari konten SHA-256 [29]. Hasil penyaringan tersebut membentuk tabel *Data Mart* bersih `mart_situs_siap_model` berisi **31.955 situs layak model** (29,63% dari rekaman mentah VPS; meningkat menjadi 31.966 situs setelah penambahan 11 situs dari pengujian portal web).

Penerapan kunci unik `hash_konten` berbasis SHA-256 berhasil mengidentifikasi tepat **2.082 situs berkonten identik lintas domain** (6,52% dari *Data Mart* bersih), terutama pada jaringan domain *mirror* judi daring (656 duplikat), *malware* (697 duplikat), dan *phishing* (244 duplikat). Dengan hanya meloloskan satu perwakilan unik per nilai *hash* ke antrean pemodelan, tersisa **29.873 konten unik SHA-256** (93,48%) sehingga sistem secara langsung menghemat 2.082 pemanggilan inferensi LLM yang bernilai redundan.

Dari segi kekayaan teks, seluruh situs pada `mart_situs_siap_model` memiliki rata-rata panjang konten sebesar **861,4 kata** (median **845 kata**) dan sebanyak **26.126 situs (81,73%)** dilengkapi atribut `deskripsi_meta`. Selain itu, deteksi bahasa otomatis menunjukkan bahwa korpus bersifat sangat multibahasa: bahasa Inggris menempati porsi terbesar sebanyak **16.015 situs (50,10%)**, diikuti bahasa Indonesia sebanyak **3.172 situs (9,92%)**, Portugis (**1.742**), Mandarin (**1.717**), Vietnam (**1.131**), Rusia (**1.102**), Jerman (**1.032**), Spanyol (**869**), Polandia (**659**), dan Prancis (**543**). Alur reduksi data dan komposisi sepuluh bahasa teratas tersebut divisualisasikan pada Gambar 4.1.

![Gambar 4.1 Profil Reduksi Data Pipeline ETL SHA-256 dan Sepuluh Bahasa Teratas pada Data Mart Bersih](../Gambar/gambar_4_0_profil_crawl_datamart.png)

*Gambar 4.1 Profil Reduksi Data Pipeline ETL SHA-256 dan Sepuluh Bahasa Teratas pada Data Mart Bersih*

### 4.1.3 Hasil Penerapan Model LLM pada 1.000 Sampel Proporsional

Sebelum evaluasi *Gold Standard* dijalankan, alur pemodelan batch telah diuji dalam skala menengah terhadap **1.000 situs unik** yang diambil secara *Proportional Stratified Random Sampling* (`seed = 42`) dari `mart_situs_siap_model` menggunakan `gemini-3.5-flash-lite` dengan instruksi versi awal (`v1_lengkap`, ukuran *batch* 10 situs, `temperature = 0,1`). Seluruh 100 panggilan API berhasil mengembalikan keluaran JSON sesuai skema Pydantic dengan **tingkat kepatuhan skema 100,00%**, rata-rata latensi **13.601,3 milidetik** per *batch* (sekitar 1,36 detik per situs), serta rata-rata konsumsi **619,4 token masukan** dan **184,1 token keluaran** per situs. Sebaran klasifikasi 1.000 situs tersebut dirangkum pada Tabel 4.2.

**Tabel 4.2 Distribusi Klasifikasi 1.000 Sampel Proporsional *Data Mart* Menggunakan `gemini-3.5-flash-lite` (`v1_lengkap`)**

| No | Kode Kategori | Jumlah Situs | Proporsi (%) | Rata-Rata Skor Risiko | Rata-Rata Keyakinan | Catatan Sebaran Status Legalitas (`v1_lengkap`) |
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

Pengamatan kritis terhadap kolom terakhir Tabel 4.2 menyingkap satu inkonsistensi penting pada instruksi sederhana `v1_lengkap`: meskipun model mampu mengenali kategori `phishing_scam` (45 situs) dan `pornografi` (33 situs), model sering menandai `status_legalitas` menjadi `tidak_pasti` (25 dari 45 kasus `phishing_scam`) atau `legal` (3 kasus `pornografi`) karena belum memiliki pemetaan status legalitas baku berbasis hukum Indonesia di dalam *system prompt*. Temuan empiris inilah yang langsung menjadi dasar iterasi CRISP-DM untuk merumuskan instruksi sistem versi kedua (`v2_lengkap`) yang mengkodifikasikan Tabel 3.2 dan kaidah `R1` hingga `R5` secara eksplisit sebelum evaluasi *Gold Standard* dilakukan.

### 4.1.4 Hasil Evaluasi Kuantitatif pada 250 Situs *Gold Standard*

Himpunan uji kebenaran dasar (*Gold Standard*) dibentuk dari **250 situs unik terstratifikasi** (`seed = 42`, terdiri atas 235 situs dari `mart_situs_siap_model` dan 15 kandidat halaman parkir atau galat dari `fakta_crawl_situs`) yang diacak urutannya dan dilabeli secara *blind* melalui antarmuka lokal khusus. Untuk menjamin objektivitas pelabelan tanpa membuka tautan berbahaya secara langsung dan tanpa kontaminasi LLM, seluruh 250 situs diperkaya menggunakan tiga bukti independen non-LLM: tangkapan layar PNG *sandbox* (**250/250 situs** atau 100%), terjemahan literal bahasa asing ke Bahasa Indonesia non-LLM (**198/198 situs berbahasa asing** atau 100%), serta pemeriksaan reputasi multi-vendor VirusTotal API v3 (**243/250 situs** atau 97,2%, dengan **88 situs** bertanda positif *malicious* dan **30 situs** bertanda *suspicious*). Komposisi akhir label *Gold Standard* tertera pada Tabel 4.3, memperlihatkan bahwa seluruh sembilan kategori aktif terwakili.

**Tabel 4.3 Distribusi Label Aktual Himpunan Uji *Gold Standard* ($N = 250$)**

| No | Kode Kategori | Nama Kategori | Status Legalitas Baku | Jumlah Situs ($N_c$) | Proporsi (%) |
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
| | **Total Keseluruhan** | **Seluruh Sampel Uji** *Gold Standard* | **129 ilegal, 90 legal, 31 tidak pasti** | **250** | **100,00%** |

Keempat konfigurasi eksperimen dieksekusi pada 250 situs yang sama dengan urutan identik (`ukuran_batch = 10`, `temperature = 0,1`, potongan teks maksimal 1.500 karakter), yakni **Konfigurasi A** (`gemini-3.5-flash-lite` + `v2_lengkap`), **Konfigurasi B** (`gemini-3.5-flash-lite` + `v2_tanpa_metadata` untuk uji ablasi konten saja), **Konfigurasi C** (`gemini-3.1-flash-lite` + `v2_lengkap` sebagai pembanding generasi model), dan **Konfigurasi D** (`gemini-3.5-flash-lite` + `v1_baseline` sebelum kodifikasi aturan BAB III). Seluruh 1.000 prediksi (4 × 250) menghasilkan objek JSON tervalidasi Pydantic **100,00%** tanpa satu pun galat format maupun `id_situs` yang hilang. Ringkasan kinerja lintas tiga level evaluasi dan efisiensi operasional ditampilkan pada Tabel 4.4 serta Gambar 4.2.

**Tabel 4.4 Perbandingan Kinerja Empat Konfigurasi Eksperimen LLM pada 250 Situs *Gold Standard* ($N = 250$)**

| Kode | Model & Versi Prompt | Acc 9-Kls | Macro-F1 | Weighted-F1 | Acc Legalitas (3-Kls) | F1-Ilegal (Biner) | Latensi Batch (ms) | Rata Token In / Out |
| --- | --- | --: | --: | --: | --: | --: | --: | --: |
| **A** | `gemini-3.5-flash-lite` / `v2_lengkap` | 64,40% | 45,62% | 61,74% | 66,80% | 70,54% | 27.109 | 713 / 188 |
| **B** | `gemini-3.5-flash-lite` / `v2_tanpa_metadata` | 63,60% | 44,30% | 60,19% | 66,80% | 70,27% | 46.747 | 599 / 185 |
| **C** | `gemini-3.1-flash-lite` / `v2_lengkap` | **66,00%** | **52,27%** | **63,89%** | **69,60%** | **73,04%** | **7.119** | 713 / 181 |
| **D** | `gemini-3.5-flash-lite` / `v1_baseline` | 63,60% | 45,16% | 61,29% | 62,40% | 62,86% | 23.446 | 603 / 182 |

![Gambar 4.2 Perbandingan Kinerja Empat Konfigurasi Eksperimen LLM pada 250 Situs Gold Standard](../Gambar/gambar_4_2_perbandingan_eksperimen.png)

*Gambar 4.2 Perbandingan Kinerja Empat Konfigurasi Eksperimen LLM pada 250 Situs Gold Standard*

Hasil pada Tabel 4.4 menunjukkan dua temuan penting sekaligus. Pertama, **Konfigurasi C** (`gemini-3.1-flash-lite` + `v2_lengkap`) meraih performa tertinggi di seluruh metrik evaluasi, yaitu Accuracy 9-Kelas sebesar **66,00%**, Macro-F1 **52,27%** (unggul **+6,65 poin persentase** atas Konfigurasi A), Weighted-F1 **63,89%**, Accuracy Legalitas 3-Kelas **69,60%**, dan F1 Deteksi Biner Situs Ilegal **73,04%**, disertai latensi rata-rata hanya **7.119 milidetik** per *batch* (3,8 kali lebih cepat dibandingkan `gemini-3.5-flash-lite`). Kedua, pada model yang sama (`gemini-3.5-flash-lite`), kodifikasi aturan operasional `v2_lengkap` (Konfigurasi A) menaikkan F1 Deteksi Situs Ilegal sebesar **+7,68 poin persentase** (dari 62,86% ke 70,54%) dan Legalitas 3-Kelas sebesar **+4,40 poin persentase** dibandingkan `v1_baseline` (Konfigurasi D), sementara penyertaan sinyal URL dan metadata teknis (Konfigurasi A vs B) secara konsisten mengangkat seluruh metrik 9-kelas (Accuracy +0,80%, Macro-F1 +1,32%, dan Weighted-F1 +1,55%).

Untuk mengamati sebaran kinerja secara terperinci pada masing-masing kategori, Tabel 4.5 merangkum nilai *Precision*, *Recall*, dan *F1-Score* bagi Konfigurasi A (model utama `gemini-3.5-flash-lite`) dan Konfigurasi C (model terbaik `gemini-3.1-flash-lite`), dilengkapi visualisasi *Confusion Matrix* pada Gambar 4.3 dan grafik rincian per kategori pada Gambar 4.4.

**Tabel 4.5 Rincian *Precision*, *Recall*, dan *F1-Score* per Kategori (Konfigurasi A vs Konfigurasi C)**

| Kode Kategori | Support ($N_c$) | Prec A (%) | Rec A (%) | F1 A (%) | Prec C (%) | Rec C (%) | F1 C (%) | F1 Ablasi B (%) |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| `pornografi` | 4 | 80,00 | 100,00 | **88,89** | 80,00 | 100,00 | **88,89** | 88,89 |
| `judi_online` | 46 | 80,00 | 86,96 | **83,33** | 82,69 | 93,48 | **87,76** | 85,42 |
| `legal_aman` | 90 | 64,17 | 85,56 | **73,33** | 68,42 | 86,67 | **76,47** | 72,81 |
| `bajakan` | 30 | 80,00 | 66,67 | **72,73** | 77,27 | 56,67 | **65,38** | 64,15 |
| `phishing_scam` | 35 | 64,71 | 31,43 | **42,31** | 61,11 | 31,43 | **41,51** | 36,73 |
| `parkir_mati` | 24 | 33,33 | 33,33 | **33,33** | 38,10 | 33,33 | **35,56** | 34,04 |
| `pinjol_ilegal` | 11 | 100,00 | 9,09 | **16,67** | 100,00 | 9,09 | **16,67** | 16,67 |
| `malware` | 3 | 0,00 | 0,00 | **0,00** | 50,00 | 33,33 | **40,00** | 0,00 |
| `lainnya` | 7 | 0,00 | 0,00 | **0,00** | 13,33 | 28,57 | **18,18** | 0,00 |
| **Macro Average** | **250** | **55,80** | **45,89** | **45,62** | **63,44** | **52,51** | **52,27** | **44,30** |
| **Weighted Average** | **250** | **65,36** | **64,40** | **61,74** | **67,99** | **66,00** | **63,89** | **60,19** |

![Gambar 4.3 Confusion Matrix Sembilan Kategori Model Utama (Gemini 3.5 Flash-Lite, v2 Lengkap)](../Gambar/gambar_4_1_confusion_matrix_9kelas.png)

*Gambar 4.3 Confusion Matrix Sembilan Kategori Model Utama (Gemini 3.5 Flash-Lite, v2 Lengkap)*

![Gambar 4.4 Rincian Precision, Recall, dan F1-Score per Kategori Model Utama](../Gambar/gambar_4_3_metrik_per_kategori.png)

*Gambar 4.4 Rincian Precision, Recall, dan F1-Score per Kategori Model Utama*

Pada level deteksi biner situs ilegal melawan non-ilegal, Konfigurasi A mencapai *Precision* sebesar **83,16%**, *Recall* **61,24%**, *Specificity* **86,78%**, dan *Accuracy* biner **73,60%** (`TP = 79`, `FP = 16`, `FN = 50`, `TN = 105`), sedangkan Konfigurasi C mencapai *Accuracy* biner **75,20%** dan *F1-Ilegal* **73,04%**. Untuk menguji apakah selisih kinerja antar-konfigurasi bersifat signifikan secara statistik dan bukan sekadar kebetulan sampel, dilakukan uji McNemar berpasangan (*exact two-sided binomial* dan koreksi kontinuitas Edwards) pada $N = 250$ sesuai rekomendasi Rainio et al. [32], sebagaimana dirangkum pada Tabel 4.6.

**Tabel 4.6 Hasil Uji Signifikansi Statistik McNemar Berpasangan ($N = 250$, $\alpha = 0{,}05$)**

| No | Pasangan Konfigurasi yang Diuji | Level Evaluasi | Unggul Kiri ($n_{10}$) | Unggul Kanan ($n_{01}$) | $\chi^2$ Edwards | Exact *p-value* | Signifikan |
| :-: | --- | --- | --: | --: | --: | --: | :-: |
| 1 | A (`v2_lengkap`) vs B (`v2_tanpa_metadata`) | 9 Kategori | 5 | 3 | 0,1250 | 0,72656 | Tidak |
| 2 | A (`3.5-flash-lite`) vs C (`3.1-flash-lite`) | 9 Kategori | 4 | 8 | 0,7500 | 0,38770 | Tidak |
| 3 | A (`v2_lengkap`) vs D (`v1_baseline`) | 9 Kategori | 4 | 2 | 0,1667 | 0,68750 | Tidak |
| 4 | A (`v2_lengkap`) vs D (`v1_baseline`) | Legalitas 3-Kelas | 15 | 4 | 5,2632 | **0,01921** | **Ya** |
| 5 | A (`v2_lengkap`) vs D (`v1_baseline`) | Biner Ilegal | 14 | 2 | 7,5625 | **0,00418** | **Ya** |
| 6 | C (`3.1` + `v2`) vs D (`3.5` + `v1`) | Legalitas 3-Kelas | 21 | 3 | 12,0417 | **0,00028** | **Ya** |
| 7 | C (`3.1` + `v2`) vs D (`3.5` + `v1`) | Biner Ilegal | 20 | 4 | 9,3750 | **0,00154** | **Ya** |

Tabel 4.6 membuktikan secara statistik bahwa kodifikasi definisi operasional dan aturan `R1` hingga `R5` berbasis regulasi Indonesia (`v2_lengkap`) menghasilkan perbaikan yang **signifikan secara statistik** pada penentuan status legalitas 3-kelas ($p = 0{,}0192 < 0{,}05$) dan deteksi biner situs ilegal ($p = 0{,}0042 < 0{,}01$), bahkan mencapai signifikansi sangat kuat ($p = 0{,}00028$ dan $p = 0{,}00154$) ketika dipadukan dengan `gemini-3.1-flash-lite`.

### 4.1.5 Hasil Implementasi Portal Web Interaktif (*Deployment*)

Sebagai perwujudan fase keenam CRISP-DM (*Deployment*), portal web berbasis Next.js 15 (`4_Hasil/aplikasi_web`) telah dibangun dan dijalankan di lingkungan produksi lokal (`http://localhost:3005`) dengan koneksi langsung ke basis data PostgreSQL 16 (port `5433`) serta Gemini API. Sistem menerapkan desain antarmuka *Warm Editorial Intelligence* tanpa elemen visual berlebihan dan telah diuji secara fungsional pada keempat modul utamanya sebagaimana dirangkum pada Tabel 4.7.

**Tabel 4.7 Hasil Pengujian Fungsional Modul Portal Web (*Deployment*)**

| No | Nama Modul Portal Web | Fungsi Utama dan Integrasi Sistem | Status Pengujian Empiris |
| :-: | --- | --- | --- |
| 1 | Inspeksi Langsung Satu URL (*Live Pipeline*) | Validasi anti-SSRF, *crawling* HTTP + IP/SSL pasif, ETL + SHA-256 ke PostgreSQL, inferensi *real-time* Gemini API, dan visualisasi grafik alur kerja 6 tahap. | **Berhasil** (21 eksekusi *real-time* pada 19 situs tersimpan di `fakta_hasil_analisis_llm` dengan label `v1_web_interaktif`). |
| 2 | Eksplorasi *Data Warehouse* | Penelusuran, pencarian, dan penyaringan hasil klasifikasi lintas kategori lengkap dengan skor risiko, tingkat keyakinan, indikator bukti, dan ringkasan penalaran LLM. | **Berhasil** (menampilkan seluruh rekaman produksi, inspeksi web, dan evaluasi *Gold Standard* secara dinamis). |
| 3 | Visualisasi *Data Mart* Bersih | Grafik interaktif komposisi 31.955 situs layak model, rasio keunikan SHA-256, dan sebaran kategori awal serta kualitas atribut metadata. | **Berhasil** (sinkron langsung dengan kueri agregasi `mart_situs_siap_model` PostgreSQL 16). |
| 4 | Anotasi *Gold Standard* (*Zero-Click Blind*) | Antarmuka pelabelan aman dengan tautan tak dapat diklik (`hxxps://`), tampilan tangkapan layar PNG *sandbox* dinamis, skor VirusTotal v3, terjemahan non-LLM, dan pintasan tombol `1`–`9`. | **Berhasil** (digunakan penuh hingga tuntas melabeli 250/250 sampel uji ke `tabel_evaluasi_gold`). |

---

## 4.2 Pembahasan

Mengacu pada standar pembahasan Pedoman Tugas Akhir ITPLN 2025 yang menuntut kedalaman analisis meliputi peristiwa (*event*), pola (*pattern*), dan struktur (*structure*) dengan dukungan pustaka, bagian ini membedah secara kritis mengapa angka kinerja tersebut terbentuk, bagaimana kontribusi masing-masing komponen arsitektur, serta akar penyebab struktural di balik setiap kategori kesalahan model.

### 4.2.1 Analisis Kinerja Multi-Kelas, Uji Ablasi, dan Pembandingan Model

Pada tingkat fenomena (*event*) dan pola (*pattern*), hasil evaluasi menunjukkan bahwa model LLM ringan berbasis aturan *prompt* (`v2_lengkap`) mampu mencapai **Accuracy 9-kelas sebesar 64,40% hingga 66,00%** (dengan **F1 Deteksi Situs Ilegal 70,54% hingga 73,04%**) secara *zero-shot* pada korpus dunia nyata yang sangat heterogen dan mencakup lebih dari sepuluh bahasa. Jika dibandingkan dengan penelitian terdahulu di lingkungan ITPLN oleh Siswipraptini et al. [10] yang mengklasifikasikan sepuluh kategori teks hasil *web scraping* menggunakan algoritma kemiripan kosinus (*Cosine Similarity*) dengan akurasi tertinggi 33,5%, pendekatan LLM pada penelitian ini mencatat capaian hampir dua kali lipat lebih tinggi tanpa memerlukan proses pelatihan ulang bobot (*fine-tuning*) maupun rekayasa fitur manual per kelas. Temuan ini selaras dengan penelitian Bozzolan et al. [9] serta Trad dan Chehab [35] yang menyimpulkan bahwa *prompt engineering* terstruktur pada LLM memberikan keandalan tinggi sekaligus fleksibilitas adaptasi kategori pada tugas klasifikasi situs web.

Secara spesifik, model menunjukkan ketajaman klasifikasi yang sangat baik pada kategori dengan ciri semantik dan leksikal yang eksplisit, yaitu `pornografi` (*F1-Score* **88,89%**, *Recall* 100%), `judi_online` (**83,33%** pada Model A dan **87,76%** pada Model C dengan *Recall* 93,48%), `legal_aman` (**73,33%** hingga **76,47%**), serta `bajakan` (**72,73%**). Hal ini mengonfirmasi kesimpulan Chen et al. [33] dan Wang et al. [34] bahwa situs perjudian dan konten dewasa memiliki pola terminologi serta struktur halaman yang kuat, sementara kemampuan penalaran lintas bahasa Transformer yang diulas Zhao et al. [13] memungkinkan model mengenali situs kasino berbahasa Vietnam, Portugis, Rusia, Turki, Jerman, dan Polandia secara otomatis tanpa penerjemahan awal.

Pengujian **kodifikasi aturan berbasis regulasi (`v2_lengkap` vs `v1_baseline`)** mengungkap pola perbaikan yang terukur dan signifikan secara statistik pada Level 2 Legalitas ($p = 0{,}0192$) dan Level 3 Deteksi Biner Ilegal ($p = 0{,}0042$). Ketika model hanya diberi instruksi singkat pada `v1_baseline`, model kerap bersikap terlalu konservatif dengan mengisi `status_legalitas = "tidak_pasti"` meskipun kategorinya sudah ditebak `phishing_scam` atau `bajakan`. Dengan mengkodifikasikan definisi operasional Tabel 3.2 dan kaidah `R1` hingga `R5` secara eksplisit di dalam *system prompt*, sebagaimana diteorikan oleh Liu et al. [14] serta Zhang et al. [50], ruang probabilitas *softmax* model terarah secara tegas untuk menyelaraskan kategori ilegal dengan status legalitas `ilegal` dan keamanan `tidak_aman`.

Pada **uji ablasi fitur (`A` melawan `B`)**, terlihat pola kontribusi sinyal URL dan metadata teknis yang sangat spesifik antar-kelas sebagaimana diperlihatkan pada panel (a) Gambar 4.5. Meskipun selisih akurasi agregat keseluruhan tercatat +0,80 poin% (tidak signifikan secara agregat pada uji McNemar 9-kelas karena mayoritas sampel berasal dari kelas `legal_aman` dan `judi_online` yang teks halamannya sudah kaya informasi), penghilangan URL dan metadata menyebabkan penurunan tajam tepatnya pada dua kategori yang sangat bergantung pada identitas alamat situs, yakni **`bajakan` turun 8,6 poin%** (dari 72,73% ke 64,15%) dan **`phishing_scam` turun 5,6 poin%** (dari 42,31% ke 36,73%). Pola ini memperkuat bukti empiris Aljofey et al. [17] serta Wang dan Hooi [18] bahwa sinyal domain, *subdomain hosting* gratis, ekstensi TLD, dan status SSL memegang peran pembeda krusial ketika isi teks halaman bajakan atau tiruan halaman login sengaja dibuat ringkas atau menyerupai situs resmi.

Temuan yang tak kalah penting muncul dari **pembandingan varian model (`C: gemini-3.1-flash-lite` melawan `A: gemini-3.5-flash-lite`)**. Di luar dugaan awal bahwa versi generasi lebih baru akan otomatis lebih akurat, `gemini-3.1-flash-lite` justru mencatat keunggulan merata pada seluruh metrik (**Macro-F1 52,27% vs 45,62%**, **Weighted-F1 63,89% vs 61,74%**, **F1-Ilegal 73,04% vs 70,54%**) sekaligus beroperasi **3,8 kali lebih cepat** (`7,1 detik` melawan `27,1 detik` per *batch* 10 situs) tanpa satu pun gangguan galat beban peladen (*HTTP 503*). Keunggulan Macro-F1 sebesar +6,65 poin% tersebut terutama berasal dari kemampuan `gemini-3.1-flash-lite` mendeteksi kelas minoritas `malware` (*F1* 40,00% vs 0,00%) dan `lainnya` (*F1* 18,18% vs 0,00%), serta *Recall* `judi_online` yang lebih tinggi (93,48% vs 86,96%). Hasil ini selaras dengan kajian Goldenits et al. [37] serta Tam et al. [52] yang mengingatkan bahwa di bawah pembatasan skema *Structured Output* JSON yang ketat, pemilihan varian model ringan harus ditentukan melalui pengujian empiris langsung terhadap tugas target dan bukan sekadar berdasarkan nomor versi rilis. Selain itu, seluruh 1.000 prediksi lintas empat konfigurasi membuktikan jaminan matematis *FSM Constrained Decoding* Willard dan Louf [22] serta prinsip integrasi produksi Liu et al. [21], di mana tingkat kepatuhan skema JSON mencapai 100,00% tanpa kegagalan *parsing* menuju kolom `JSONB` PostgreSQL.

### 4.2.2 Bedah Mendalam *Error Analysis* dan Implikasi Struktural

Untuk memahami secara jujur mengapa akurasi 9-kelas berada pada kisaran 64,40% hingga 66,00% dan *Recall* beberapa kelas tampak rendah (`parkir_mati` 33,33%, `phishing_scam` 31,43%, `pinjol_ilegal` 9,09%), saya melakukan audit satu per satu terhadap seluruh **89 kasus ketidaksesuaian prediksi** pada Model Utama (Konfigurasi A). Rangkuman distribusi akar penyebab ditampilkan pada panel (b) Gambar 4.5 dan diperinci beserta contoh domain aktual pada Tabel 4.8.

![Gambar 4.5 Dampak Uji Ablasi Fitur per Kategori dan Distribusi Akar Penyebab Kesalahan Model Utama](../Gambar/gambar_4_4_analisis_ablasi_dan_error.png)

*Gambar 4.5 Dampak Uji Ablasi Fitur per Kategori dan Distribusi Akar Penyebab Kesalahan Model Utama*

**Tabel 4.8 Pemetaan Akar Penyebab 89 Ketidaksesuaian Prediksi Model Utama (`A_utama`)**

| No | Kelompok Akar Penyebab | Jumlah | Proporsi Error | Contoh Kasus Nyata (*Domain*: Gold -> Prediksi LLM) |
| :-: | --- | --: | --: | --- |
| 1 | Pergeseran Temporal & Halaman Parkir/Error/Konten Minim | 32 | 35,96% | `123b.asia`, `baxterbetcasino.co.uk`, `tabataramen.com`, `365018.net` (`parkir_mati` -> `judi_online`); `3919-queen.mp3.pm` (`parkir_mati` -> `bajakan`); `afpi.or.id` (`parkir_mati` -> `legal_aman`). |
| 2 | Interpretasi Portal Unduhan Pihak Ketiga & Lainnya | 12 | 13,48% | `shizuku.id.softmany.com`, `windows-11.nl.softmany.com` (`bajakan` -> `legal_aman`); `1thiruttumovies.site` (`legal_aman` -> `bajakan`). |
| 3 | Nuansa Konteks Bahasa Asing / Situs Non-Indonesia | 10 | 11,24% | `ellington.fund` (`legal_aman` -> `phishing_scam`); `365oko.com` (`judi_online` -> `legal_aman`). |
| 4 | Disambiguasi Pelaku Ilegal vs Edukasi/*Fintech* OJK (`R1`/`R2`) | 10 | 11,24% | `www.lenteradana.co.id`, `www.adapundi.com`, `easycash.id`, `www.akulakufinance.co.id`, `flin.co.id`, `kredito.id` (`pinjol_ilegal` -> `legal_aman`). |
| 5 | Wilayah Abu-Abu Kategori `lainnya` vs Kategori Spesifik | 9 | 10,11% | `adopisoft.org`, `weblinks.ru` (`lainnya` -> `legal_aman`); `deepsiek.com.cn` (`legal_aman` -> `lainnya`). |
| 6 | Situs Terinfeksi/Tersamar (*Compromised Sites*, VT $\ge 3$) | 9 | 10,11% | `algoritmaarastirma.com.tr` (VT 13/0), `athuselevadores.com.br` (VT 14/1), `catbaparadisehotel.com.vn` (VT 5/4) (`phishing_scam`/`malware` -> `legal_aman`). |
| 7 | Tumpang Tindih Batas Antar-Kategori Ilegal | 7 | 7,87% | `antivirkeys.okis.ru` (`malware` -> `bajakan`); `021bag.com`, `4008119939.com` (`phishing_scam` -> `judi_online`). |
| | **Total Ketidaksesuaian Model Utama** | **89** | **100,00%** | **Dari total 250 sampel (161 prediksi tepat)** |

Pembedahan terhadap Tabel 4.8 pada level kedalaman **struktur (*structure*)** mengungkap tiga temuan arsitektural mendasar yang menjelaskan hampir **40% dari total ketidaksesuaian** (35 dari 89 kasus) bukan sebagai kegagalan penalaran model semata, melainkan sebagai sifat alami ekosistem web dan protokol evaluasi:

1. **Fenomena Pergeseran Temporal (*Temporal Drift*) antara *Crawling* dan Validasi Visual (16 kasus pada `parkir_mati`).** Pengambilan data mentah di VPS berlangsung pada 11 Desember 2026, sedangkan pengambilan tangkapan layar PNG *sandbox* untuk pelabelan *Gold Standard* dilakukan sebelas hari kemudian pada 22 Desember 2026. Pada rentang waktu singkat tersebut, banyak domain ilegal berumur pendek yang pada 11 Desember masih aktif penuh memuat ratusan hingga ribuan kata konten judi daring atau pembajakan (misalnya `tabataramen.com` sepanjang 1.012 kata bertajuk *SRIKANDI88*, `123b.asia` sepanjang 2.105 kata dengan 16 deteksi VirusTotal, `baxterbetcasino.co.uk` sepanjang 1.679 kata, `3919-queen.mp3.pm` sepanjang 799 kata, dan tiruan perbankan `onlinetrdenizmobil.vercel.app`) telah mati, diturunkan penyedia *hosting*, atau berubah menjadi halaman parkir pada 22 Desember. Akibatnya, anotator melihat tampilan layar mati lalu melabelinya `parkir_mati`, padahal LLM membaca arsip teks 11 Desember yang masih hidup dan justru menebak kategori aslinya secara tepat. Hal serupa terjadi pada situs legal berproteksi anti-bot seperti `afpi.or.id` dan `surfshark.com` yang berhasil di-*crawl* pada 11 Desember (>1.200 kata) namun memblokir bot *screenshot* pada 22 Desember. Temuan ini secara langsung memvalidasi kajian Safi dan Singh [6] serta Siaran Pers Komdigi 2026 [3] mengenai singkatnya siklus hidup domain ilegal.
2. **Keberhasilan Kaidah Disambiguasi `R1` dan `R2` pada Kasus `pinjol_ilegal` (10 dari 11 kasus).** Nilai *Recall* `pinjol_ilegal` yang tampak rendah (9,09%) justru menyingkap ketepatan penalaran semantik LLM terhadap kaidah `R1` (memisahkan pelaku ilegal dari artikel edukasi) dan `R2` (memisahkan *fintech* berizin OJK dari pinjol ilegal). Audit manual terhadap kesepuluh situs yang dilabeli `pinjol_ilegal` pada *Gold Standard* memperlihatkan bahwa seluruhnya merupakan laman resmi penyelenggara *fintech* berizin OJK atau perbankan (seperti `www.lenteradana.co.id`, `www.adapundi.com`, `easycash.id`, `www.akulakufinance.co.id`, `www.pinjamango.co.id`, `kredito.id`, `flin.co.id`, dan ICICI Bank) yang menerbitkan artikel edukatif bertajuk bahaya joki galbay atau fakta pinjaman tanpa verifikasi wajah. Dengan demikian, keputusan LLM melabeli kesepuluh situs tersebut sebagai `legal_aman` justru membuktikan keberhasilan mekanisme disambiguasi semantik melawan jebakan kata kunci, sesuatu yang gagal dicapai penyaring kata kunci konvensional [2].
3. **Batas Objektif Klasifikasi Konten Statis terhadap Situs Terinfeksi (*Compromised Sites*, 9 kasus).** Pada situs bisnis sah yang peladennya diretas pelaku untuk menyisipkan halaman *phishing* tersembunyi atau *cloaking* (misalnya `algoritmaarastirma.com.tr` dengan 13 deteksi VirusTotal dan `athuselevadores.com.br` dengan 14 deteksi VirusTotal), dokumen HTML beranda yang dibaca *crawler* pasif sepenuhnya berisi profil perusahaan yang normal. Model LLM yang hanya menerima masukan URL dan HTML statis secara rasional mengklasifikasikannya sebagai `legal_aman`, sedangkan anotator menetapkannya `phishing_scam` berdasarkan konsensus VirusTotal. Di luar 9 situs terinfeksi yang berada di luar jangkauan konten statis tersebut, akurasi efektif Model A pada konten yang dapat diamati naik menjadi **66,80%** (`161/241`). Secara struktural, temuan ini menegaskan prinsip *Cyber Threat Intelligence* oleh Sun et al. [41] dan tinjauan Zhang et al. [50] bahwa klasifikasi berbasis LLM statis akan mencapai ketahanan optimal apabila pada sistem produksi dipadukan dengan sinyal reputasi eksternal (*threat intelligence feed* dan usia domain WHOIS).

### 4.2.3 Keterbatasan Penelitian

Secara objektif, terdapat empat keterbatasan dalam penelitian ini yang perlu dicatat sebagai ruang pengembangan ke depan:

1. **Keterbatasan *Static Passive Crawling*.** *Crawler* Go dirancang murni pasif tanpa mengeksekusi JavaScript demi keamanan dan kecepatan skala *big data*, sehingga situs modern berbasis *Single-Page Application* (SPA) yang memuat seluruh teks secara dinamis di sisi klien berpotensi menyisakan konten kosong atau masuk ke halaman parkir.
2. **Jeda Temporal Validasi Visual dan Anotator Tunggal.** Jeda sebelas hari antara *crawling* VPS (11 Desember) dan pengambilan tangkapan layar *sandbox* (22 Desember) menimbulkan *temporal drift* pada 16 situs, sementara pelabelan *Gold Standard* masih dilakukan oleh satu anotator sehingga belum disertai pengukuran kesepakatan antar-anotator (*inter-annotator agreement* seperti *Cohen's Kappa*).
3. **Keterwakilan Kecil pada Dua Kelas Minoritas.** Meskipun seluruh sembilan kelas hadir pada 250 sampel *Gold Standard*, kelas `malware` ($n = 3$) dan `pornografi` ($n = 4$) masih memiliki jumlah dukungan sangat kecil sehingga sedikit perubahan satu prediksi memengaruhi fluktuasi *Macro-F1* secara signifikan.
4. **Sensitivitas Latensi Layanan API *Cloud*.** Pengujian pada jam sibuk memperlihatkan lonjakan latensi dan galat sementara *HTTP 503* pada `gemini-3.5-flash-lite` (rata-rata 27,1 detik per *batch*), sehingga operasionalisasi skala sangat besar tetap membutuhkan mekanisme antrean asinkron dan pemilihan varian model yang stabil seperti `gemini-3.1-flash-lite`.

---

# BAB V — PENUTUP

## 5.1 Kesimpulan

Berdasarkan seluruh tahapan perancangan, implementasi, pengujian, dan pembahasan yang telah dilakukan sepanjang penelitian berkerangka CRISP-DM ini, dapat ditarik empat kesimpulan utama yang menjawab langsung seluruh rumusan masalah dan tujuan penelitian:

1. **Akuisisi Dataset Multi-Sumber Skala *Big Data*.** Mekanisme pengumpulan data konkuren berbahasa Go (*Breadth-First* dan *Depth-Limited Web Crawling* disertai pemindaian pasif IP, status HTTP, pengalihan, dan sertifikat SSL/TLS) yang dijalankan di VPS luar negeri terbukti stabil menghimpun **107.830 rekaman mentah** (**101.109 situs unik**) dari beragam sumber heterogen, termasuk ekstraksi komentar dan deskripsi YouTube, mesin pencari Serper, umpan intelijen ancaman publik, dan ekspansi tautan. Laju sukses ekstraksi HTML sebesar 40,27% (43.433 rekaman dengan median waktu respons 726 milidetik) menegaskan tingginya proporsi domain berbahaya berumur pendek sekaligus membuktikan kecukupan arsitektur akuisisi paralel untuk menjamin ketersediaan data bersih.
2. **Efektivitas *Preprocessing*, *Data Warehouse*, dan Deduplikasi SHA-256.** Penerapan alur ETL Python menuju *Data Warehouse Star Schema* PostgreSQL 16 berhasil menyaring *noise*, halaman gagal, dan konten minim menjadi *Data Mart* bersih `mart_situs_siap_model` berisi **31.955 situs layak model** (29,63% dari rekaman mentah) yang bersifat multibahasa dan memiliki rata-rata panjang 861,4 kata. Mekanisme sidik jari konten kriptografis SHA-256 berhasil mengidentifikasi serta mengeliminasi **2.082 duplikat konten lintas domain (6,52%)** sehingga menyisakan **29.873 konten unik** dan secara langsung mencegah pemborosan kuota token inferensi LLM.
3. **Penerapan Arsitektur LLM dengan Aturan Operasional Berbasis Regulasi dan *Structured Output*.** Kodifikasi sembilan definisi kategori situs web berbasis hukum Indonesia dan lima kaidah keputusan (`R1` hingga `R5`) pada instruksi sistem `v2_lengkap` bersama mekanisme *FSM Constrained JSON Output* (`temperature = 0,1`) berhasil mencapai **tingkat kepatuhan skema JSON Pydantic sebesar 100,00%** di seluruh 1.000 prediksi evaluasi dan 1.000 sampel produksi tanpa satu pun galat *parsing* menuju kolom `JSONB` PostgreSQL. Uji signifikansi McNemar membuktikan bahwa kodifikasi aturan `v2_lengkap` memberikan peningkatan yang signifikan secara statistik dibandingkan instruksi dasar `v1_baseline` pada klasifikasi status legalitas 3-kelas ($p = 0{,}0192$) serta deteksi biner situs ilegal ($p = 0{,}0042$; kenaikan *F1-Ilegal* sebesar +7,68 poin% pada `gemini-3.5-flash-lite` dan +10,18 poin% pada `gemini-3.1-flash-lite` dengan $p = 0{,}0015$).
4. **Kinerja Kuantitatif Evaluasi Multi-Kelas, Uji Ablasi, dan *Deployment* Portal Web.** Evaluasi kuantitatif terhadap 250 situs *Gold Standard* menunjukkan bahwa konfigurasi terbaik **`gemini-3.1-flash-lite` (`v2_lengkap`)** mencapai *Accuracy* 9-kelas sebesar **66,00%**, *Macro-F1* **52,27%**, *Weighted-F1* **63,89%**, *Accuracy* legalitas 3-kelas **69,60%**, dan *F1* deteksi biner situs ilegal **73,04%** dengan latensi rata-rata hanya **7,1 detik** per *batch* (3,8 kali lebih cepat sekaligus +6,65 poin% *Macro-F1* lebih tinggi daripada `gemini-3.5-flash-lite`), dengan performa sangat kuat pada `pornografi` (*F1* 88,89%), `judi_online` (87,76%), `legal_aman` (76,47%), dan `bajakan` (72,73% pada Model A). Uji ablasi fitur membuktikan bahwa sinyal URL dan metadata teknis memberi kontribusi paling besar pada deteksi `bajakan` (+8,6 poin% *F1*) dan `phishing_scam` (+5,6 poin% *F1*), sementara *error analysis* menyingkap faktor *temporal drift* (16 kasus), ketepatan disambiguasi `R1`/`R2` pada *fintech* OJK (10 kasus), serta batas analisis statis pada situs terinfeksi (9 kasus). Seluruh alur kerja juga telah terwujud secara fungsional dalam portal web interaktif Next.js yang terhubung langsung dengan PostgreSQL 16 dan Gemini API.

---

## 5.2 Saran

Berdasarkan temuan empiris dan keterbatasan yang teridentifikasi pada penelitian ini, beberapa saran pengembangan lanjutan yang direkomendasikan adalah sebagai berikut:

1. **Sinkronisasi Tangkapan Layar Visual saat *Crawling*.** Untuk mengeliminasi fenomena *temporal drift* pada domain ilegal berumur pendek, penelitian selanjutnya disarankan menangkap tangkapan layar *headless browser* (seperti Playwright atau Chromium terisolasi) secara serentak pada saat proses *crawling* berlangsung, sehingga bukti teks dan bukti visual bagi anotasi *Gold Standard* selalu merepresentasikan kondisi waktu yang sama.
2. **Integrasi Arsitektur Hibrida LLM dengan Umpan Intelijen Ancaman Eksternal.** Guna mengatasi keterbatasan deteksi situs legal yang disusupi muatan *phishing* tersembunyi (*compromised sites*), masukan fitur LLM pada sistem produksi sebaiknya diperkaya dengan sinyal reputasi eksternal terstruktur seperti skor reputasi multi-vendor VirusTotal, usia pendaftaran domain WHOIS, serta riwayat DNS pasif.
3. **Pengayaan Sampel Kelas Minoritas dan Validasi Multi-Anotator.** Untuk meningkatkan stabilitas pengukuran *Macro-F1* pada kelas berfrekuensi rendah (`malware`, `pornografi`, dan `pinjol_ilegal` murni tanpa izin OJK), himpunan uji *Gold Standard* perlu diperluas dengan penambahan sampel terverifikasi dari kanal pelaporan resmi serta melibatkan minimal dua anotator independen disertai pengukuran kesepakatan *Cohen's Kappa*.
4. **Pembandingan Empiris dengan Model Pembelajaran Mesin Tradisional dan *Fine-Tuned Transformer*.** *Data Mart* bersih berisi 31.955 situs yang telah terbentuk pada penelitian ini dapat dimanfaatkan pada riset lanjutan untuk membandingkan kinerja *zero-shot/rule-guided* LLM secara langsung melawan model terawasi seperti *Support Vector Machine* (TF-IDF + fitur URL) maupun *fine-tuned* IndoBERT/XLM-RoBERTa guna memetakan kurva efisiensi biaya dan akurasi secara komprehensif.
5. **Pengembangan *Deployment* Produksi Berbasis *Headless Rendering* Selektif.** Pada lingkungan operasional nyata, portal web dan layanan inspeksi dapat dikembangkan ke infrastruktur *cloud* terisolasi yang memadukan *crawler* HTTP statis cepat dengan mekanisme *fallback* perenderan JavaScript selektif khusus bagi situs berbasis *Single-Page Application* (SPA), dilengkapi fitur *data imputation* otomatis bagi baris data mentah yang memiliki atribut kosong.

---

# DAFTAR PUSTAKA

[1] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Terhubung, Tumbuh, Terjaga untuk Transformasi Digital Indonesia: Laporan Tahunan Kementerian Komdigi 2025*, Jakarta, 2025.

[2] Satuan Tugas Pemberantasan Aktivitas Keuangan Ilegal (Satgas PASTI) dan Otoritas Jasa Keuangan (OJK), *Siaran Pers: Satgas PASTI Perkuat Pemberantasan Aktivitas Keuangan Ilegal, 23 Pergadaian Ilegal Dihentikan*, No. SP 20/STPASTI/XI/2026, Jakarta, Des. 2026.

[3] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Judi Online Kejahatan Transnasional, Meutya Hafid: Pemerintah Tidak Akan Berhenti Putus Akses*, Portal Resmi Kementerian Komdigi, Jakarta, Okt. 2026.

[4] Kementerian Komunikasi dan Digital Republik Indonesia (Komdigi), *Siaran Pers: Dua Tahun Komdigi, Meutya Hafid: Perang Judi Online Tak Cukup Hapus Konten*, Portal Resmi Kementerian Komdigi, Jakarta, Okt. 2026.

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
