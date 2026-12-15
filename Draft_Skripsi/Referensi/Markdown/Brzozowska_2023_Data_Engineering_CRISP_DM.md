# Ringkasan Referensi: Data Engineering in CRISP-DM Process Production Data – Case Study

- **Penulis:** Jolanta Brzozowska, Jakub Pizoń, Gulzhan Baytikenova, Arkadiusz Gola, Alfiya Zakimova, dan Katarzyna Piotrowska
- **Tahun:** 2023
- **Publikasi:** *Applied Computer Science*, vol. 19, no. 3, pp. 83–95
- **DOI:** `10.35784/acs-2023-26`
- **Tipe:** Jurnal Internasional Bereputasi (Scopus / Open Access)
- **Sitasi IEEE:** J. Brzozowska, J. Pizoń, G. Baytikenova, A. Gola, A. Zakimova, and K. Piotrowska, "Data Engineering in CRISP-DM Process Production Data – Case Study," *Appl. Comput. Sci.*, vol. 19, no. 3, pp. 83–95, 2023, doi: 10.35784/acs-2023-26.

---

## Intisari Utama (Siap Rujuk untuk BAB II & BAB III)

1. **Dominasi Metodologi CRISP-DM:** Dalam proyek penambangan basis data berskala besar (*large database mining*), CRISP-DM mendominasi hingga **42% penerapan**, melampaui metodologi internal (*proprietary*, 19%) maupun SEMMA dari SAS (13%).
2. **Sifat Siklus (Iteratif) CRISP-DM (Gambar 1 & 2, hal. 87–89):**
   - Urutan 6 fase CRISP-DM tidak kaku satu arah; perpindahan bolak-balik antar-fase (*Business Understanding* ↔ *Data Understanding*, *Data Preparation* ↔ *Modeling*, *Evaluation* → *Business Understanding*) sangat wajar dan sering diperlukan.
   - Lingkaran luar pada diagram referensi CRISP-DM melambangkan sifat siklikal *data mining*: proses tidak berhenti setelah *deployment*, melainkan temuan dari sistem yang berjalan dapat memicu iterasi analisis baru yang lebih terfokus.
3. **Peran Penting *Data Preparation* & *ETL* (Bagian 5, hal. 84 & 90–92):**
   - Tahap *Data Preparation* ditegaskan sebagai fase terpanjang dan paling padat tenaga dalam keseluruhan CRISP-DM, namun sangat menentukan kualitas model.
   - Brzozowska et al. mencontohkan penerapan proses **ETL (*Extract, Transform, Load*)** untuk mengekstrak data dari multi-sumber, menyatukan skema atribut, menghapus data redundan, menandai data hilang (`NaN`), dan membangun model data terintegrasi sebelum tahap pemodelan AI.
4. **Rincian Tugas per Fase CRISP-DM (Gambar 2 — Referensi Chapman et al., 2000, hal. 89):**
   - **Business Understanding:** *Determine Business Objectives*, *Assess Situation*, *Determine Data Mining Goals*, *Produce Project Plan*.
   - **Data Understanding:** *Collect Initial Data*, *Describe Data*, *Explore Data*, *Verify Data Quality*.
   - **Data Preparation:** *Select Data*, *Clean Data*, *Construct Data*, *Integrate Data*, *Format Data*.
   - **Modeling:** *Select Modeling Techniques*, *Generate Test Design*, *Build Model*, *Assess Model*.
   - **Evaluation:** *Evaluate Results*, *Review Process*, *Determine Next Steps*.
   - **Deployment:** *Plan Deployment*, *Plan Monitoring and Maintenance*, *Produce Final Report*, *Review Project*.
5. **Pembedaan *Machine Learning* vs Statistika Tradisional (hal. 86):** Dalam *machine learning* pada *data mining*, penekanan utama adalah pada akurasi dan kegunaan prediksi/klasifikasi serta representasi data yang akurat, bukan sekadar estimasi parameter populasi seperti pada analisis statistik klasik.
