# Sistem Pengumpulan, Data Warehouse, dan Klasifikasi Situs Web Ilegal Berbasis LLM

Proyek skripsi ini dirancang dengan arsitektur **Polyglot Pipeline** yang terbagi menjadi **4 folder utama** sesuai tahapan penelitian:

## Struktur Proyek

```text
D:\SKRIPSI\
├── docker-compose.yml                # PostgreSQL 16 (Data Warehouse) + Adminer
├── .env.example                      # Template API Key & kredensial database
├── 1_Data_Collecting\                # [Go] Pengumpulan bibit, crawler, passive scanner & ekspansi tautan (jalan di VPS Singapura)
├── 2_Data_Warehouse\                 # [PostgreSQL + Python] Skema Star Schema & proses ETL (jalan di PC Lokal)
├── 3_Modelling\                      # [Python + Gemini API] Klasifikasi Structured JSON & evaluasi metrik BAB 4
└── 4_Hasil\                          # [Python + Web] Transfer hasil balik ke Data Warehouse, ekspor BAB 4 & aplikasi web
```

## Tahap 1: Menjalankan Data Warehouse (PostgreSQL Docker di PC Lokal)

1. Pastikan **Docker Desktop** sudah menyala.
2. Salin `.env.example` menjadi `.env` lalu isi API key milikmu.
3. Nyalakan PostgreSQL + Adminer:
   ```powershell
   docker compose up -d
   ```
4. Buka Adminer di browser: `http://127.0.0.1:8080`
   - **System:** PostgreSQL
   - **Server:** `postgres` *(dari luar Docker / Python gunakan host `127.0.0.1` port `5433`)*
   - **Username:** `skripsi_admin`
   - **Password:** `skripsi_rahasia_2026` *(atau sesuai `.env`)*
   - **Database:** `skripsi_warehouse`
5. Saat selesai bekerja, matikan container agar RAM laptop tetap ringan (data tersimpan aman di volume):
   ```powershell
   docker compose stop
   ```

## Tahap 2: Menjalankan Collector Go (`1_Data_Collecting`)

### Uji Coba Aman Lokal (hanya 5 situs resmi Indonesia, tanpa situs berbahaya):
```powershell
cd D:\SKRIPSI\1_Data_Collecting
.\collector.exe --mode manual --file-bibit contoh_bibit_aman.txt --maks-situs 5 --worker 5 --kedalaman 0 --output data_mentah\uji_aman_lokal.jsonl
```

### Uji Coba Cepat Feed Publik (disarankan di VPS Singapura):
```powershell
cd D:\SKRIPSI\1_Data_Collecting
go run . --mode uji --maks-situs 25 --worker 10 --kedalaman 0
```

### Build Binary Linux untuk VPS Singapura (1 file siap jalankan):
```powershell
cd D:\SKRIPSI\1_Data_Collecting
.\build_vps.ps1
```
Kirim file `collector_linux`, `daftar_katakunci.json`, dan `.env` ke VPS Singapura lalu jalankan:
```bash
chmod +x collector_linux
./collector_linux --mode semua --maks-situs 30000 --worker 40 --kedalaman 1 --output data_mentah/vps_batch_01.jsonl
```
Jika proses sempat terhenti, lanjutkan tanpa mengulang dengan menambahkan flag `--lanjutkan`.

## Tahap 3: Memuat Data Mentah ke PostgreSQL Data Warehouse (`2_Data_Warehouse`)

Jalankan skrip ETL Python menggunakan virtual environment `.venv`:
```powershell
cd D:\SKRIPSI
.\.venv\Scripts\python.exe 2_Data_Warehouse\muat_ke_warehouse.py --file 1_Data_Collecting\data_mentah\uji_aman_lokal.jsonl
```
*(Jika flag `--file` dikosongkan, skrip otomatis memuat seluruh file `.jsonl` di `1_Data_Collecting\data_mentah\`.)*

## Tahap 4: Klasifikasi LLM Gemini API (`3_Modelling`) & Simpan Hasil ke Big Data (`4_Hasil`)

1. Jalankan klasifikasi batch menggunakan `gemini-3.1-flash-lite` (output JSON tersimpan di `4_Hasil\output_json\`):
   ```powershell
   .\.venv\Scripts\python.exe 3_Modelling\klasifikasi_llm.py --batas 50 --ukuran-batch 5
   ```
2. Transfer hasil JSON kembali ke tabel fakta `fakta_hasil_analisis_llm` di PostgreSQL:
   ```powershell
   .\.venv\Scripts\python.exe 4_Hasil\simpan_hasil_ke_warehouse.py
   ```


