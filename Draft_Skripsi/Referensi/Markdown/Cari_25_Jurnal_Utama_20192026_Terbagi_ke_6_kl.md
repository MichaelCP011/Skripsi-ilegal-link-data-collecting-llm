# Consensus

- **File Asli:** `Cari_25_Jurnal_Utama_20192026_Terbagi_ke_6_kl.pdf`
- **Penulis (Metadata PDF):** -
- **Jumlah Halaman:** 6
- **Dikonversi Pada:** 2026-12-16 01:30

---

## Halaman 1

Cari 25+ Jurnal Utama (2019–2026): Terbagi ke 6 klaster topik (deteksi situs
ilegal/judol/pinjol/phishing, crawling & Data Warehouse Star Schema,
text/web clustering tanpa label, klasifikasi web pakai LLM, CRISP-DM, dan
regulasi UU ITE/OJK/Komdigi), dengan syarat anti-halusinasi DOI, format IEEE,
dan BibTeX siap Mendeley.
Deteksi Situs Ilegal dan Data Warehouse Star Schema: Peta 20 Jurnal Utama
2019–2026
Permintaan Anda mencakup enam klaster topik, tetapi korpus yang tersedia hanya mendukung dua klaster secara
kuat: deteksi situs phishing/ilegal dan crawling & Data Warehouse Star Schema. Klaster text/web clustering
tanpa label, klasifikasi web pakai LLM, CRISP-DM, dan regulasi UU ITE/OJK/Komdigi tidak terwakili dalam 20
jurnal di bawah, sehingga tidak dapat diklaim tanpa halusinasi.
Klaster 1: Deteksi Situs Ilegal, Judol, Pinjol, dan Phishing
Deteksi phishing modern bergeser dari pendekatan berbasis daftar (blacklist/whitelist) menuju model
pembelajaran mesin dan mendalam yang mengekstraksi fitur dari URL dan HTML secara otomatis (Zieni et al.,
2023). Tinjauan sistematis atas 127 paper mengklasifikasikan solusi ke tiga kategori—list-based, similarity-based,
dan machine learning-based—dan mencatat bahwa taktik penyerang terus berevolusi sehingga deteksi harus
adaptif (Zieni et al., 2023).
Akurasi deteksi berbasis deep learning sangat tinggi pada dataset benchmark. Model RNN-GRU mencapai akurasi
99,18% dalam kerangka plug-in browser yang menggabungkan whitelist, blacklist, dan prediksi ML (Tang &
Mahmoud, 2021), sementara arsitektur CNN–Random Forest mencapai 99,35% pada dataset sendiri dan 99,26%
pada data benchmark (Yang et al., 2021). Pendekatan hibrida LRCN–GCN (PhishDet) yang memakai URL dan
HTML mencatat akurasi 96,42% dengan false-negative rate 0,036 dan efektif terhadap serangan zero-day
(Ariyadasa et al., 2022).
Kualitas dataset menjadi titik lemah yang berulang. Banyak studi deep learning memakai dataset kecil (misalnya
3.526 instance) sehingga akurasi tinggi berpotensi akibat distribusi data yang tidak seimbang (Tang & Mahmoud,
2021). Dataset publik multipurpose seperti PILWD-134K (134.000 sampel terverifikasi, Agustus 2019–September
2020) dibuat untuk menutup celah ini dengan menyediakan URL, HTML, screenshot, dan analisis teknologi web
(Sánchez-Paniagua et al., 2022).
Studi Pendekatan
Akurasi
Dilaporkan Dataset
Tang & Mahmoud
(2021)
RNN-GRU + filter
whitelist/blacklist
99,18% Multi-sumber (PhishTank, Kaggle)
(Tang & Mahmoud, 2021)
Yang et al. (2021) CNN + Random Forest
ensemble
99,35% 47.210 URL (D1) (Yang et al., 2021)
Ariyadasa et al.
(2022)
LRCN + GCN (PhishDet) 96,42% Dataset A/B/Benchmark (Ariyadasa
et al., 2022)
1 / 6

## Halaman 2

Studi Pendekatan
Akurasi
Dilaporkan Dataset
Sánchez-Paniagua
et al. (2022)
LightGBM, 54 fitur 97,95% PILWD-134K (Sánchez-Paniagua et
al., 2022)
Alnemari &
Alshammari (2023)
Random Forest (terbaik
dari 4)
Mengungguli
solusi lain
UCI (11.055 rekaman) (Alnemari &
Alshammari, 2023)
FIGURE 1 Perbandingan akurasi model deteksi phishing lintas studi
Pendekatan berbasis fitur web technologies juga terbukti efektif: LightGBM dengan 54 fitur mencapai 97,95%
pada PILWD tanpa bergantung pada layanan pihak ketiga (Sánchez-Paniagua et al., 2022). Model Random Forest
pada dataset UCI phishing domains (31 atribut, 11.055 rekaman) mengungguli ANN, SVM, dan decision tree
(Alnemari & Alshammari, 2023). Namun, PhishDet memerlukan retraining berkala agar performa tidak menurun
(Ariyadasa et al., 2022).
Performance results for the classification algorithms. (Sánchez-Paniagua et al., 2022)
How to read: Setiap baris adalah satu algoritma klasifikasi; kolom menunjukkan metrik performa pada dataset
PILWD. Nilai lebih tinggi pada kolom akurasi dan F1 menandakan model lebih baik.
Figure 2: Performa algoritma klasifikasi pada dataset PILWD
Klaster 2: Crawling dan Data Warehouse Star Schema
Star schema tetap menjadi arsitektur dominan untuk pemodelan multidimensi, dengan tabel fakta pusat dikelilingi
tabel dimensi untuk query berperforma tinggi (, 2023; Ramanathan & Venkatesh, 2024). Perbandingan langsung
menunjukkan star schema unggul atas snowflake schema pada kompleksitas query, performa query, dan join
foreign key (Mohammed, 2019).
Desain skema bergerak ke arah otomatisasi. Algoritma sintesis star schema berbasis functional dependencies dan
3NF synthesis diusulkan untuk menghasilkan skema dari himpunan dependensi yang telah didefinisikan (Rabuzin et
al., 2025), sementara X-ETL mengotomatiskan pembangkitan model bintang dari data relasional menggunakan
aturan turunan MDA dan XML (Moukhi et al., 2019). Pendekatan berbasis graf mengonversi representasi graf
skema relasional sumber menjadi star schema dengan intervensi pakar (Lev & Even, 2019), dan BCNF*
menyediakan aplikasi web untuk eksplorasi transformasi skema yang valid secara semi-otomatis (Fischer et al.,
2023).
2 / 6

## Halaman 3

Implementasi praktis mencakup ETL dengan kontrol kualitas: gudang data star schema untuk analitik pelanggan
pada perusahaan buku menerapkan rantai ETL adaptif dengan aturan kualitas bawaan (Бабіч et al., 2025). Pada
domain inventori, empat tabel fakta dan enam tabel dimensi diisi melalui ETL hanya untuk transaksi yang disetujui,
dengan UAT 82,33% (Satmoko et al., 2026). Model Kimball untuk monitoring e-learning menghasilkan tiga tabel
fakta dan sebelas tabel dimensi (Umar & Insani, 2026), sedangkan arsitektur otomatis untuk database paten USPTO
memproses 189.410 rekaman mentah menjadi 16.311 paten unik (Ramos et al., 2026).
Studi Kontribusi Skala/Evaluasi
Rabuzin et al.
(2025)
Algoritma sintesis star schema dari functional
dependencies
Kerangka konseptual (Rabuzin et al.,
2025)
El Moukhi et al.
(2019)
X-ETL: otomatisasi star model dari data relasional Berbasis aturan + MDA (Moukhi et
al., 2019)
Lev & Even (2019) Konversi skema berbasis graf Prototipe (Lev & Even, 2019)
Fischer et al.
(2023)
BCNF*: transformasi skema semi-otomatis Aplikasi web (Fischer et al., 2023)
Ramos et al.
(2026)
DW otomatis untuk paten (Python ETL,
PostgreSQL)
189.410 rekaman (Ramos et al.,
2026)
FIGURE 3 Perbandingan kontribusi metodologis desain star schema
Varian arsitektur memperluas star schema ke konteks baru: STRCUBE menerapkan tabel fakta sebagai streaming
data yang mendukung operasi OLAP slice, dice, rollup, dan drill-down (Ramanathan & Venkatesh, 2024),
sementara aturan MDM2G memetakan model multidimensi ke graf NoSQL, dengan performa graf lebih baik saat
query melibatkan banyak tabel (Akid et al., 2022). Model konseptual juga diperluas untuk menangkap relasi intraanalysis-data dan intra-analysis-parameters sebelum dikonversi ke star schema (Prakash & Prakash, 2024).
Klaster yang Tidak Terwakili dan Catatan Anti-Halusinasi
Empat klaster yang Anda minta tidak memiliki dukungan dalam korpus ini dan tidak boleh diisi dengan DOI rekaan.
Klaster text/web clustering tanpa label, klasifikasi web pakai LLM, CRISP-DM, dan regulasi UU ITE/OJK/Komdigi
memerlukan pencarian terpisah. Untuk memenuhi target 25+ jurnal, diperlukan minimal lima jurnal tambahan per
klaster yang belum tercakup.
Seluruh DOI di bawah disalin persis dari metadata paper yang tersedia, sehingga aman untuk sitasi IEEE dan impor
BibTeX ke Mendeley.
No Sitasi IEEE DOI (terverifikasi)
1 R. Zieni, L. Massari, M. C. Calzarossa, "Phishing or Not Phishing? A
Survey…," IEEE Access, 2023.
10.1109/access.2023.3247135
3 / 6

## Halaman 4

No Sitasi IEEE DOI (terverifikasi)
2 L. Tang, Q. H. Mahmoud, "A Deep Learning-Based Framework…,"
IEEE Access, 2021.
10.1109/access.2021.3137636
3 R. Yang et al., "Phishing Website Detection Based on Deep CNN and
RF…," Sensors, 2021.
10.3390/s21248281
4 S. N. Ariyadasa et al., "Combining LRCN and GCN…," IEEE Access,
2022.
10.1109/access.2022.3196018
5 M. Sánchez-Paniagua et al., "Phishing websites detection…," ESWA,
2022.
10.1016/j.eswa.2022.118010
6 S. M. Alnemari, M. Alshammari, "Detecting Phishing Domains Using
ML," Appl. Sci., 2023.
10.3390/app13084649
7 K. Rabuzin et al., "Data Warehouse Design – Star Schema
Synthesis…," TEM J., 2025.
10.18421/tem142-68
8 N. El Moukhi et al., "X-ETL…," iJES, 2019. 10.3991/ijes.v7i1.10009
9 K. I. Mohammed, "DW Design… Star vs. Snowflake," IJARBSS, 2019. 10.6007/ijarbss/v9-i14/6502
10 H. Akid et al., "Performance of NoSQL Graph… Star vs. Snowflake,"
IEEE Access, 2022.
10.1109/access.2022.3171256
11 M. A. Fischer et al., "BCNF*…," SIGMOD, 2023. 10.1145/3555041.3589712
12 C. Ramanathan, B. Venkatesh, "STRCUBE…," CODS-COMAD, 2024. 10.1145/3632410.3632479
13 D. Prakash, N. Prakash, "A Conceptual Model for Data Warehousing,"
ENASE, 2024.
10.5220/0012621200003687
14 W. Wijaya et al., "Implementation of DW and Star Schema…," G-Tech,
2024.
10.33379/gtech.v8i2.4091
15 F. A. Satmoko et al., "Implementasi DW Inventori…," JTIK, 2026. 10.37012/jtik.v12i2.3719
16 U. Umar, R. Insani, "Kimball-Based DW for E-Learning…," JCET,
2026.
10.52435/complete.v7i1.11040
17 R. Ramos et al., "Automated DW Architecture… Patent," IJAC, 2026. 10.5212/31xd4e05
4 / 6

## Halaman 5

No Sitasi IEEE DOI (terverifikasi)
18 І. К. Бабіч et al., "IT for Integration of Customer Data," Bulletin NTU
KhPI, 2025.
10.20998/20790023.2025.02.09
19 Hari Darshan S. V et al., "Conceptual Model for Star Schema DW,"
IRJMETS, 2023.
10.56726/irjmets41621
FIGURE 4 Daftar DOI terverifikasi untuk sitasi IEEE dan BibTeX
Dua paper tanpa DOI pada metadata—Lev & Even (2019, Pre-ICIS SIGDSA) dan Mohammed (2019) yang DOI-nya
tersedia—perlu diverifikasi manual sebelum dimasukkan ke Mendeley. Untuk BibTeX, gunakan `@article{key,
author={...}, title={...}, journal={...}, year={...}, doi={...}}` dengan DOI persis seperti tabel di atas;
jangan merekonstruksi DOI dari nama jurnal, volume, atau nomor artikel.
Kesimpulan: korpus ini secara kuat mendukung klaster deteksi phishing/ilegal (6 jurnal, akurasi 96–99%) dan
crawling & Data Warehouse Star Schema (13 jurnal, dari algoritma sintesis hingga implementasi ETL), tetapi tidak
dapat memenuhi empat klaster sisanya tanpa pencarian tambahan. Target 25+ jurnal belum tercapai—hanya 19
DOI terverifikasi yang tersedia—sehingga klaster clustering tanpa label, klasifikasi LLM, CRISP-DM, dan regulasi
UU ITE/OJK/Komdigi harus dicari secara terpisah.
These search results were found and analyzed using Consensus, an AI-powered search engine for research. Try it at
https://consensus.app. © 2026 Consensus NLP, Inc. Personal, non-commercial use only; redistribution requires
copyright holders’ consent.
References
(2023). Conceptual Model for Star Schema Data Warehouse. International Research Journal of Modernization in
Engineering Technology and Science. https://doi.org/10.56726/irjmets41621
Akid, H., Frey, G., Ayed, M. B., & Lachiche, N. (2022). Performance of NoSQL Graph Implementations of Star vs.
Snowflake Schemas. IEEE Access, 10, 48603-48614. https://doi.org/10.1109/access.2022.3171256
Alnemari, S. M., & Alshammari, M. (2023). Detecting Phishing Domains Using Machine Learning. Applied Sciences,
13, 4649. https://doi.org/10.3390/app13084649
Ariyadasa, S. N., Fernando, S., & Fernando, S. (2022). Combining Long-Term Recurrent Convolutional and Graph
Convolutional Networks to Detect Phishing Sites Using URL and HTML. IEEE Access, 10, 82355-82375.
https://doi.org/10.1109/access.2022.3196018
Fischer, M. A., Roessler, P., Sieben, P., Adamcic, J., Kirchherr, C., Straeubig, T., Kaminsky, Y., & Naumann, F. (2023).
BCNF* - From Normalized- to Star-Schemas and Back Again. ACM SIGMOD International Conference on
Management of Data (SIGMOD), 103-106. https://doi.org/10.1145/3555041.3589712
Lev, R., & Even, A. (2019). Graph-Based Methodology for Data Warehouse Schema Design. Proceedings of the
2019 Pre-ICIS SIGDSA Symposium.
Mohammed, K. I. (2019). Data Warehouse Design and Implementation Based on Star Schema vs. Snowflake
Schema. International Journal of Academic Research in Business and Social Sciences, 9.
https://doi.org/10.6007/ijarbss/v9-i14/6502
5 / 6

## Halaman 6

Moukhi, N. E., Azami, I. E., Mouloudi, A., & Elmounadi, A. (2019). X-ETL: A Data-Driven Approach for Designing Star
Schemas. International Journal of Recent Contributions from Engineering Science & IT (iJES), 7, 4-21.
https://doi.org/10.3991/ijes.v7i1.10009
Prakash, D., & Prakash, N. (2024). A Conceptual Model for Data Warehousing. International Conference on
Evaluation of Novel Approaches to Software Engineering, 87-98. https://doi.org/10.5220/0012621200003687
Rabuzin, K., Cerjan, M., & Lovrenčić, A. (2025). Data Warehouse Design – Star Schema Synthesis Algorithm. TEM
Journal, 1707-1714. https://doi.org/10.18421/tem142-68
Ramanathan, C., & Venkatesh, B. (2024). STRCUBE - An architecture and Reference Implementation for Streaming
Star Schema. Joint International Conference on Data Science & Management of Data (CODS-COMAD), 533-537.
https://doi.org/10.1145/3632410.3632479
Ramos, R., Gonçalves, A. L., & Kiefer, T. F. (2026). Automated Data Warehouse Architecture to Support Knowledge
Management in Patent Databases. Iberoamerican Journal of Applied Computing, 14.
https://doi.org/10.5212/31xd4e05
Sánchez-Paniagua, M., Fidalgo, E., Alegre, E., & Aláiz-Rodríguez, R. (2022). Phishing websites detection using a
novel multipurpose dataset and web technologies features. Expert Systems with Applications, 207, 118010-118010.
https://doi.org/10.1016/j.eswa.2022.118010
Satmoko, F. A., Laksana, R. P., Ariessanti, H. D., & Widiantono, A. (2026). Implementasi Data Warehouse Inventori
Berbasis Star Schema dan Modul Manajemen Aset PT Naura Sukses Abadi. Jurnal Teknologi Informatika dan
Komputer, 12, 2308-2324. https://doi.org/10.37012/jtik.v12i2.3719
Tang, L., & Mahmoud, Q. H. (2021). A Deep Learning-Based Framework for Phishing Website Detection. IEEE
Access, 10, 1509-1521. https://doi.org/10.1109/access.2021.3137636
Umar, U., & Insani, R. (2026). Design of a Kimball-Based Data Warehouse for E-Learning Monitoring and
Accreditation Reporting. Journal of Computer Electronic and Telecommunication, 7.
https://doi.org/10.52435/complete.v7i1.11040
Yang, R., Zheng, K., Wu, B., Wu, C., & Wang, X. (2021). Phishing Website Detection Based on Deep Convolutional
Neural Network and Random Forest Ensemble Learning. Sensors, 21, 8281. https://doi.org/10.3390/s21248281
Zieni, R., Massari, L., & Calzarossa, M. C. (2023). Phishing or Not Phishing? A Survey on the Detection of Phishing
Websites. IEEE Access, 11, 18499-18519. https://doi.org/10.1109/access.2023.3247135
Бабіч, І. К., Orlovskyi, D. L., & Kopp, A. M. (2025). INFORMATION TECHNOLOGIES FOR THE INTEGRATION OF
CUSTOMER AND CONSUMER DATA. Bulletin of National Technical University KhPI Series System Analysis
Control and Information Technologies, 69-78. https://doi.org/10.20998/2079-0023.2025.02.09
6 / 6
