# Ringkasan Referensi: A Systematic Literature Review on Applying CRISP-DM Process Model

- **Penulis:** Christoph Schröer, Felix Kruse, dan Jorge Marx Gómez
- **Tahun:** 2021
- **Publikasi:** *Procedia Computer Science*, vol. 181, pp. 526–534 (CENTERIS / ProjMAN / HCist 2020, Elsevier)
- **DOI:** `10.1016/j.procs.2021.01.199`
- **Tipe:** Jurnal / Prosiding Internasional Bereputasi (ScienceDirect / Elsevier)
- **Sitasi IEEE:** C. Schröer, F. Kruse, and J. M. Gómez, "A Systematic Literature Review on Applying CRISP-DM Process Model," *Procedia Comput. Sci.*, vol. 181, pp. 526–534, 2021, doi: 10.1016/j.procs.2021.01.199.

---

## Intisari Utama (Siap Rujuk untuk BAB II & BAB III)

1. **Posisi CRISP-DM:** CRISP-DM (*Cross-Industry Standard Process for Data Mining*) tetap menjadi standar *de-facto* yang independen terhadap industri dalam proyek *data mining*, *data science*, dan *big data* meskipun telah dirilis sejak tahun 2000 (meninjau 24 studi terkurasi dari ScienceDirect, IEEE, dan ACM tahun 2017–2019).
2. **Alasan Pemilihan CRISP-DM (RQ1):** Sebagian besar penelitian memilih CRISP-DM karena statusnya sebagai standar *de-facto* (10 studi), mudah dan terstruktur (5 studi), andal (2 studi), serta independen terhadap teknologi maupun sektor industri.
3. **Enam Fase Iteratif CRISP-DM (Tabel 1, hal. 527):**
   - **Business Understanding:** Menilai situasi masalah, ketersediaan sumber daya, menentukan tipe *data mining* secara eksplisit (contoh: klasifikasi), menetapkan kriteria keberhasilan (seperti *precision*), serta menyusun rencana proyek.
   - **Data Understanding:** Mengumpulkan data dari berbagai sumber, mengeksplorasi, mendeskripsikan data (terutama dengan statistik deskriptif & visualisasi), dan memeriksa kualitas data.
   - **Data Preparation:** Seleksi data berdasarkan kriteria inklusi/eksklusi, pembersihan data bermasalah (*cleaning*), transformasi data (paling sering dan kompleks), serta konstruksi atribut turunan sesuai kebutuhan model.
   - **Modeling:** Memilih teknik pemodelan (dan menjelaskan alasan ilmiah pemilihannya), menyusun desain pengujian (*test case*), mengatur parameter model, dan menilai model menggunakan kriteria evaluasi.
   - **Evaluation:** Memeriksa hasil model terhadap tujuan bisnis/penelitian memakai metrik kuantitatif (mis. *confusion matrix*, *precision*, *recall*, *F1*), interpretasi hasil, peninjauan proses, dan penentuan langkah lanjutan.
   - **Deployment:** Implementasi model ke sistem nyata atau penyajian laporan akhir, perencanaan *deployment*, pemantauan, dan pemeliharaan.
4. **Celah Utama Penelitian Terdahulu (Temuan Kritis untuk Kebaruan Skripsi!):**
   - **17 dari 24 studi (70,8%) tidak melaksanakan fase *Deployment*** — mayoritas berhenti pada tahap evaluasi model saja. Hanya 3 studi yang benar-benar mengimplementasikan arsitektur ke sistem berjalan.
   - *Implikasi langsung bagi skripsi ini:* Karena penelitian kita benar-benar membangun portal web interaktif (`4_Hasil/aplikasi_web`) dengan penyimpanan balik ke PostgreSQL sebagai fase *Deployment*, hal ini menjadi nilai tambah konkret yang menjawab celah literatur Schröer et al. (2021)!
5. **Template Penyajian CRISP-DM (Tabel 2, hal. 531):**
   - 1. Business understanding (deskripsi tekstual + definisi tujuan data mining eksplisit)
   - 2. Data understanding (sumber & proses pengumpulan, struktur/model data, statistik deskriptif wajib)
   - 3. Data preparation (input/output data + metode transformasi, seleksi, pembersihan)
   - 4. Modeling (pendekatan model, teknologi yang dipakai, pembuatan set uji)
   - 5. Evaluation (definisi metrik + visualisasi model dan metrik)
   - 6. Deployment (deskripsi implementasi sistem jika masuk cakupan)
