---
name: penulisan-skripsi
description: >-
  Panduan gaya penulisan skripsi Bahasa Indonesia yang natural ala mahasiswa
  (anti AI-slop), menggunakan sudut pandang orang pertama ("saya"), dilengkapi
  standar penyusunan dua jenis flowchart (simbol baku formal dan diagram alur
  rinci) serta format dokumen Word/PDF formal. Gunakan skill ini setiap kali
  menulis, merevisi, atau memformat draf BAB skripsi (BAB I–V), abstrak, atau
  diagram alur penelitian di folder Draft_Skripsi.
---

# Panduan Penulisan Skripsi Natural (Anti AI-Slop)

Skill ini memastikan seluruh draf skripsi di proyek ini terbaca alami seperti
tulisan mahasiswa yang benar-benar memahami alur sistemnya, mudah dibaca dosen
pembimbing, dan bersih dari gaya bahasa khas AI.

## 1. Sudut Pandang Penulisan

- Gunakan **sudut pandang orang pertama ("saya")** secara wajar saat
  menjelaskan rancangan, langkah kerja, dan alasan di balik setiap keputusan
  penelitian.
- Contoh yang baik:
  - *"Pada penelitian ini, saya merancang dan membangun alur pengumpulan data situs web..."*
  - *"Saya memisahkan tahap pengambilan data dari tahap klasifikasi agar kuota API tetap hemat."*
  - *"Untuk mendapatkan variasi situs yang seimbang, saya mengambil tautan dari tiga jalur sumber."*
- Variasikan awal kalimat secara alami (tidak setiap kalimat harus diawali kata
  "Saya..."), tetapi tetap jaga agar pembaca merasakan penjelasan datang dari
  penulisnya sendiri.

## 2. Aturan Anti AI-Slop (Wajib Dipatuhi)

1. **Hindari tanda kurung terjemahan Inggris yang berlebihan.**
   - **Salah:** *"pipa data (data pipeline) ujung ke ujung (end-to-end)"*,
     *"arsitektur terpisah (decoupled architecture)"*, *"ekspansi tautan
     (snowball crawling)"*.
   - **Benar:** Langsung pakai istilah yang sudah umum (*Data Warehouse*,
     *crawling*, *big data*, *LLM*, *API*, *VPS*, *PostgreSQL*, *JSON*,
     *Star Schema*, *domain*, *redirect*) secukupnya tanpa menerjemahkan
     bolak-balik di dalam kurung.
2. **Jangan mendefinisikan ulang istilah dasar terus-menerus.**
   - Jelaskan alurnya dengan bahasa Indonesia sehari-hari yang tetap sopan dan
     akademis.
3. **Hindari tanda pisah panjang (`—`) dan pola daftar kaku.**
   - Jangan memakai simbol `—` (em-dash) di tengah kalimat atau judul poin.
   - Jangan semua daftar selalu berformat `**Judul Tebal:** penjelasan panjang`.
     Gunakan paragraf naratif yang mengalir, dan pakai daftar bernomor atau
     poin secara wajar saja ketika merinci tahapan.
4. **Ganti jargon berat/klise AI dengan bahasa yang lugas:**
   - *Bronze layer / Staging* → **tabel penampungan sementara (staging)**
   - *Gold layer* → **tabel utama Data Warehouse**
   - *provenance* → **asal-usul sumber tautan**
   - *throughput* → **kecepatan pengambilan data**
   - *non-intrusif* → **tanpa menjalankan skrip halaman atau mengunduh berkas**
   - *passive scanning* → **pengecekan informasi teknis dasar** (alamat IP, status HTTP, sertifikat SSL)
   - *snowball crawling* → **penelusuran tautan tambahan di dalam halaman**
   - *filter noise* → **penyaringan tautan yang tidak relevan**
   - *uji ablasi* → **uji perbandingan dengan dan tanpa informasi teknis**
5. **Utamakan alur dan alasan logis, bukan kerumitan teknis.**
   - Jelaskan *apa yang terjadi di setiap tahap*, *input dan outputnya apa*,
     serta *kenapa tahap itu penting* dalam keseluruhan sistem.

## 3. Standar Pembuatan Flowchart & Diagram

Setiap bab perancangan sistem (khususnya BAB III) menyertakan **dua jenis
flowchart yang saling melengkapi**:

1. **Flowchart Formal (Simbol Baku Flowchart):**
   - Menggambarkan alur sistem secara profesional dengan simbol standar:
     - **Oval / Kapsul (Terminator):** Mulai dan Selesai.
     - **Jajar Genjang (Parallelogram):** Input dan Output data.
     - **Persegi Panjang (Rectangle):** Proses atau langkah pengolahan.
     - **Belah Ketupat (Diamond):** Keputusan atau percabangan (`Ya` / `Tidak`).
     - **Silinder (Cylinder):** Penyimpanan basis data (*Data Warehouse*).
     - **Panah lurus rapi (Arrows)** + **Legenda simbol** agar mudah dibaca.
2. **Diagram Alur Rinci (Mudah Dipahami):**
   - Menjabarkan isi setiap tahap, pembagian komponen, dan langkah kerjanya
     secara visual yang ringkas dan bebas istilah rumit agar dosen pembimbing
     cepat memahami keseluruhan alur.

## 4. Standar Format Dokumen & Verifikasi

- Simpan naskah di `D:\SKRIPSI\Draft_Skripsi\` dengan pola nama
  `BAB_<ROM>_<YYYY-MM-DD>.{md,docx,pdf}`.
- Format Microsoft Word formal:
  - Kertas **A4**, margin **Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm**.
  - Font **Times New Roman 12 pt** (isi) dan **10 pt** (tabel), spasi **1,5**,
    rata kanan-kiri (*justify*).
  - **Daftar Isi otomatis** yang diperbarui lewat Microsoft Word sebelum ekspor
    PDF, serta nomor halaman di bagian footer kanan bawah.
  - Atur `keep_with_next` pada judul tabel dan baris header tabel agar header
    tidak pernah tertinggal sendirian di bagian bawah halaman.
- **Verifikasi wajib sebelum selesai:**
  1. Periksa setiap gambar diagram (`.png`) secara visual untuk memastikan
     tidak ada teks terpotong atau panah bertumpuk.
  2. Periksa seluruh halaman PDF hasil ekspor secara visual sebelum diserahkan
     ke pengguna.
