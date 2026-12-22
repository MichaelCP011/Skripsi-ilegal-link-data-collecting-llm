-- =============================================================================
-- SKEMA DATA WAREHOUSE SITUS WEB ILEGAL & THREAT INTELLIGENCE (STAR SCHEMA)
-- Database Engine : PostgreSQL 16
-- Arsitektur      : Staging (Bronze) -> Star Schema Data Warehouse (Gold)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. LAYER STAGING (BRONZE)
-- Menampung data mentah hasil crawling dari VPS (JSONL) sebelum proses ETL.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stg_hasil_crawl (
    stg_id              BIGSERIAL PRIMARY KEY,
    batch_id            VARCHAR(64) NOT NULL,
    sumber_bibit        VARCHAR(50) NOT NULL,
    kategori_awal       VARCHAR(50) DEFAULT 'tidak_diketahui',
    detail_sumber       TEXT DEFAULT '',
    url_awal            TEXT NOT NULL,
    url_akhir           TEXT,
    domain_akhir        VARCHAR(255),
    status_http         INTEGER,
    rantai_redirect     JSONB DEFAULT '[]'::jsonb,
    judul_mentah        TEXT,
    deskripsi_meta      TEXT,
    teks_konten         TEXT,
    tautan_keluar       JSONB DEFAULT '[]'::jsonb,
    metadata_teknis     JSONB DEFAULT '{}'::jsonb,
    kedalaman_crawl     SMALLINT DEFAULT 0,
    waktu_respon_ms     INTEGER,
    status_crawl        VARCHAR(30) DEFAULT 'sukses',
    pesan_error         TEXT,
    waktu_crawl         TIMESTAMPTZ NOT NULL,
    sudah_diproses      BOOLEAN DEFAULT FALSE,
    waktu_masuk_stg     TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_stg_belum_diproses ON stg_hasil_crawl (sudah_diproses) WHERE sudah_diproses = FALSE;
CREATE INDEX IF NOT EXISTS idx_stg_batch ON stg_hasil_crawl (batch_id);
CREATE INDEX IF NOT EXISTS idx_stg_domain ON stg_hasil_crawl (domain_akhir);

-- -----------------------------------------------------------------------------
-- 2. TABEL DIMENSI (GOLD - STAR SCHEMA)
-- -----------------------------------------------------------------------------

-- Dimensi Waktu
CREATE TABLE IF NOT EXISTS dim_waktu (
    id_waktu            INTEGER PRIMARY KEY, -- Format YYYYMMDD, mis. 20261211
    tanggal             DATE NOT NULL UNIQUE,
    tahun               SMALLINT NOT NULL,
    bulan               SMALLINT NOT NULL,
    hari                SMALLINT NOT NULL,
    kuartal             SMALLINT NOT NULL,
    nama_hari           VARCHAR(15) NOT NULL
);

-- Dimensi Sumber Pengumpulan Bibit
CREATE TABLE IF NOT EXISTS dim_sumber (
    id_sumber           SERIAL PRIMARY KEY,
    tipe_sumber         VARCHAR(50) NOT NULL,  -- youtube_komentar, youtube_bio, youtube_deskripsi, pencarian_api, urlhaus, openphish, tranco, ekspansi_tautan
    kategori_awal       VARCHAR(50) NOT NULL DEFAULT 'tidak_diketahui',
    detail_sumber       TEXT NOT NULL DEFAULT '',
    UNIQUE (tipe_sumber, kategori_awal, detail_sumber)
);

-- Dimensi Situs (Entitas URL/Domain & Metadata Teknis Passive Scanner)
CREATE TABLE IF NOT EXISTS dim_situs (
    id_situs            BIGSERIAL PRIMARY KEY,
    domain              VARCHAR(255) NOT NULL,
    url_kanonikal       TEXT NOT NULL UNIQUE,
    tld                 VARCHAR(32),
    ip_address          VARCHAR(64),
    ssl_valid           BOOLEAN,
    ssl_issuer          VARCHAR(255),
    ssl_kadaluarsa      TIMESTAMPTZ,
    server_header       VARCHAR(255),
    adalah_shortener    BOOLEAN DEFAULT FALSE,
    pertama_ditemukan   TIMESTAMPTZ DEFAULT NOW(),
    terakhir_diperbarui TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dim_situs_domain ON dim_situs (domain);
CREATE INDEX IF NOT EXISTS idx_dim_situs_tld ON dim_situs (tld);

-- Dimensi Konten (Hasil Cleaning HTML + Hash SHA-256 untuk Deduplikasi)
CREATE TABLE IF NOT EXISTS dim_konten (
    id_konten           BIGSERIAL PRIMARY KEY,
    hash_konten         CHAR(64) NOT NULL UNIQUE, -- SHA-256 dari judul + deskripsi + teks bersih
    judul               TEXT,
    deskripsi_meta      TEXT,
    teks_bersih         TEXT,
    bahasa              VARCHAR(16),
    jumlah_kata         INTEGER DEFAULT 0,
    panjang_karakter    INTEGER DEFAULT 0,
    dibuat_pada         TIMESTAMPTZ DEFAULT NOW()
);

-- Dimensi Kategori Taksonomi Situs
CREATE TABLE IF NOT EXISTS dim_kategori (
    id_kategori              SERIAL PRIMARY KEY,
    kode_kategori            VARCHAR(40) NOT NULL UNIQUE,
    nama_kategori            VARCHAR(100) NOT NULL,
    status_legalitas_default VARCHAR(20) NOT NULL CHECK (status_legalitas_default IN ('ilegal', 'legal', 'tidak_pasti')),
    deskripsi                TEXT
);

-- Isi awal master taksonomi kategori
INSERT INTO dim_kategori (kode_kategori, nama_kategori, status_legalitas_default, deskripsi) VALUES
    ('judi_online',   'Judi Online',              'ilegal',      'Situs perjudian daring, slot, togel, taruhan bola, dan situs agen/mirror judi.'),
    ('pinjol_ilegal', 'Pinjaman Online Ilegal',   'ilegal',      'Penawaran pinjaman online tanpa izin OJK, pinjol abal-abal, atau jeratan dana cepat ilegal.'),
    ('phishing_scam', 'Phishing & Penipuan',      'ilegal',      'Situs pencurian kredensial, login palsu, penipuan undian, investasi bodong, atau rekayasa sosial.'),
    ('bajakan',       'Situs Bajakan',            'ilegal',      'Streaming film/olahraga ilegal, unduhan software crack, mod APK ilegal, atau pembajakan konten.'),
    ('malware',       'Malware & Unduhan Bahaya', 'ilegal',      'Situs penyebar malware, trojan, ransomware, atau file APK/EXE berbahaya.'),
    ('pornografi',    'Konten Pornografi Ilegal', 'ilegal',      'Situs pornografi atau konten dewasa yang melanggar regulasi.'),
    ('legal_aman',    'Situs Legal & Aman',       'legal',       'Situs resmi, berita, edukasi, pemerintahan, e-commerce legal, pinjol berizin OJK, atau informasi normal.'),
    ('parkir_mati',   'Domain Parkir / Mati',     'tidak_pasti', 'Halaman parkir domain, sedang dijual, error 404/403/500, halaman kosong, atau diblokir.'),
    ('lainnya',       'Kategori Lainnya',         'tidak_pasti', 'Situs aktif yang tidak masuk ke kategori spesifik di atas atau membutuhkan peninjauan lanjutan.')
ON CONFLICT (kode_kategori) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 3. TABEL FAKTA (GOLD - STAR SCHEMA)
-- -----------------------------------------------------------------------------

-- Fakta Crawl & Scanning Situs
CREATE TABLE IF NOT EXISTS fakta_crawl_situs (
    id_fakta_crawl       BIGSERIAL PRIMARY KEY,
    id_situs             BIGINT NOT NULL REFERENCES dim_situs(id_situs),
    id_konten            BIGINT REFERENCES dim_konten(id_konten),
    id_sumber            INTEGER NOT NULL REFERENCES dim_sumber(id_sumber),
    id_waktu             INTEGER NOT NULL REFERENCES dim_waktu(id_waktu),
    url_awal             TEXT NOT NULL,
    status_http          INTEGER,
    jumlah_redirect      SMALLINT DEFAULT 0,
    rantai_redirect      JSONB DEFAULT '[]'::jsonb,
    panjang_url          INTEGER DEFAULT 0,
    jumlah_tautan_keluar INTEGER DEFAULT 0,
    kedalaman_crawl      SMALLINT DEFAULT 0,
    waktu_respon_ms      INTEGER,
    status_crawl         VARCHAR(30) NOT NULL,
    waktu_crawl          TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fakta_crawl_situs ON fakta_crawl_situs (id_situs);
CREATE INDEX IF NOT EXISTS idx_fakta_crawl_konten ON fakta_crawl_situs (id_konten);
CREATE INDEX IF NOT EXISTS idx_fakta_crawl_sumber ON fakta_crawl_situs (id_sumber);
CREATE INDEX IF NOT EXISTS idx_fakta_crawl_waktu ON fakta_crawl_situs (id_waktu);

-- Fakta Hasil Analisis & Klasifikasi LLM (Disimpan kembali dari Tahap 4_Hasil)
CREATE TABLE IF NOT EXISTS fakta_hasil_analisis_llm (
    id_analisis          BIGSERIAL PRIMARY KEY,
    id_situs             BIGINT NOT NULL REFERENCES dim_situs(id_situs),
    id_konten            BIGINT REFERENCES dim_konten(id_konten),
    id_kategori          INTEGER NOT NULL REFERENCES dim_kategori(id_kategori),
    id_waktu             INTEGER NOT NULL REFERENCES dim_waktu(id_waktu),
    nama_model           VARCHAR(100) NOT NULL,
    versi_prompt         VARCHAR(50) NOT NULL DEFAULT 'v1',
    status_legalitas     VARCHAR(20) NOT NULL CHECK (status_legalitas IN ('ilegal', 'legal', 'tidak_pasti')),
    status_keamanan      VARCHAR(20) NOT NULL CHECK (status_keamanan IN ('tidak_aman', 'aman', 'mencurigakan')),
    skor_risiko          SMALLINT NOT NULL CHECK (skor_risiko BETWEEN 0 AND 100),
    tingkat_keyakinan    NUMERIC(4,3) NOT NULL CHECK (tingkat_keyakinan BETWEEN 0 AND 1),
    nama_brand           VARCHAR(255),
    indikator_terdeteksi JSONB DEFAULT '[]'::jsonb,
    ringkasan_analisis   TEXT,
    output_json_lengkap  JSONB NOT NULL,
    latensi_ms           INTEGER,
    token_input          INTEGER,
    token_output         INTEGER,
    dianalisis_pada      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (id_situs, id_konten, nama_model, versi_prompt)
);

CREATE INDEX IF NOT EXISTS idx_fakta_llm_kategori ON fakta_hasil_analisis_llm (id_kategori);
CREATE INDEX IF NOT EXISTS idx_fakta_llm_legalitas ON fakta_hasil_analisis_llm (status_legalitas);
CREATE INDEX IF NOT EXISTS idx_fakta_llm_jsonb ON fakta_hasil_analisis_llm USING GIN (output_json_lengkap);

-- Tabel Ground Truth (Gold Test Set) untuk Evaluasi Ilmiah BAB 4
CREATE TABLE IF NOT EXISTS tabel_evaluasi_gold (
    id_gold                     BIGSERIAL PRIMARY KEY,
    id_situs                    BIGINT NOT NULL UNIQUE REFERENCES dim_situs(id_situs),
    id_kategori_sebenarnya      INTEGER NOT NULL REFERENCES dim_kategori(id_kategori),
    status_legalitas_sebenarnya VARCHAR(20) NOT NULL CHECK (status_legalitas_sebenarnya IN ('ilegal', 'legal', 'tidak_pasti')),
    status_keamanan_sebenarnya  VARCHAR(20) NOT NULL DEFAULT 'mencurigakan' CHECK (status_keamanan_sebenarnya IN ('tidak_aman', 'aman', 'mencurigakan')),
    sumber_verifikasi           VARCHAR(100) NOT NULL, -- manual_blind, manual_dan_otoritas, ojk, openphish, tranco
    catatan                     TEXT,
    diverifikasi_pada           TIMESTAMPTZ DEFAULT NOW()
);

-- Tabel Antrean Sampel Uji Blind Terstratifikasi (250 Situs, seed=42)
-- Kolom strata_sampling disembunyikan dari UI anotasi agar proses pelabelan 100% blind.
CREATE TABLE IF NOT EXISTS antrean_sampel_gold (
    urutan_uji        INTEGER PRIMARY KEY,
    id_situs          BIGINT NOT NULL UNIQUE REFERENCES dim_situs(id_situs),
    strata_sampling   VARCHAR(50) NOT NULL,
    catatan_otoritas  TEXT DEFAULT '',
    seed_sampling     INTEGER NOT NULL DEFAULT 42,
    dibuat_pada       TIMESTAMPTZ DEFAULT NOW()
);

-- Tabel Bukti Triangulasi Independen untuk Anotasi Gold Standard (NON-LLM)
-- Menyimpan tangkapan layar PNG sandbox urlscan.io, reputasi multi-engine VirusTotal,
-- serta cache terjemahan literal non-LLM ke Bahasa Indonesia.
CREATE TABLE IF NOT EXISTS bukti_verifikasi_gold (
    id_situs              BIGINT PRIMARY KEY REFERENCES dim_situs(id_situs),
    screenshot_path       TEXT DEFAULT '',
    urlscan_uuid          VARCHAR(80) DEFAULT '',
    urlscan_malicious     BOOLEAN,
    urlscan_skor          INTEGER,
    urlscan_ringkasan     TEXT DEFAULT '',
    vt_malicious          INTEGER,
    vt_suspicious         INTEGER,
    vt_harmless           INTEGER,
    vt_undetected         INTEGER,
    vt_kategori           JSONB DEFAULT '[]'::jsonb,
    vt_sumber             VARCHAR(20) DEFAULT '',
    vt_diperiksa_pada     TIMESTAMPTZ,
    judul_terjemahan_id   TEXT DEFAULT '',
    teks_terjemahan_id    TEXT DEFAULT '',
    diperbarui_pada       TIMESTAMPTZ DEFAULT NOW()
);

-- -----------------------------------------------------------------------------
-- 4. ANALYTICAL VIEWS (Untuk Adminer, Laporan BAB 4 & Export Google Sheets)
-- -----------------------------------------------------------------------------

-- View ringkasan lengkap situs terklasifikasi (siap ekspor ke CSV / Google Sheets)
CREATE OR REPLACE VIEW vw_ringkasan_situs_terklasifikasi AS
SELECT
    s.id_situs,
    s.domain,
    s.url_kanonikal,
    s.tld,
    s.ssl_valid,
    k.judul,
    k.bahasa,
    k.jumlah_kata,
    kat.kode_kategori,
    kat.nama_kategori,
    a.status_legalitas,
    a.status_keamanan,
    a.skor_risiko,
    a.tingkat_keyakinan,
    a.nama_brand,
    a.ringkasan_analisis,
    a.indikator_terdeteksi,
    a.nama_model,
    a.versi_prompt,
    a.dianalisis_pada
FROM fakta_hasil_analisis_llm a
JOIN dim_situs s ON a.id_situs = s.id_situs
LEFT JOIN dim_konten k ON a.id_konten = k.id_konten
JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori;

-- View statistik agregasi per kategori (siap tabel BAB 4)
CREATE OR REPLACE VIEW vw_statistik_per_kategori AS
SELECT
    kat.kode_kategori,
    kat.nama_kategori,
    a.status_legalitas,
    COUNT(*) AS jumlah_situs,
    ROUND(AVG(a.skor_risiko), 2) AS rata_rata_skor_risiko,
    ROUND(AVG(a.tingkat_keyakinan), 3) AS rata_rata_keyakinan
FROM fakta_hasil_analisis_llm a
JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
GROUP BY kat.kode_kategori, kat.nama_kategori, a.status_legalitas
ORDER BY jumlah_situs DESC;

-- View metrik efisiensi deduplikasi ETL (bukti kontribusi arsitektur BAB 4)
CREATE OR REPLACE VIEW vw_efisiensi_deduplikasi AS
SELECT
    (SELECT COUNT(*) FROM stg_hasil_crawl) AS total_rekaman_mentah,
    (SELECT COUNT(*) FROM dim_situs) AS total_situs_unik,
    (SELECT COUNT(*) FROM dim_konten) AS total_konten_unik_hash,
    (SELECT COUNT(*) FROM fakta_hasil_analisis_llm) AS total_situs_dianalisis_llm;

-- -----------------------------------------------------------------------------
-- 5. DATA MART KHUSUS DATA BERSIH & SIAP PEMODELAN (~30% DATA LAYAK)
-- Memisahkan situs aktif yang bersih (status sukses & minimal 20 kata) agar
-- mudah diinspeksi, divisualisasikan, diekspor untuk ML tradisional, maupun
-- disiapkan untuk tahap data imputation LLM di penelitian lanjutan.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mart_situs_siap_model (
    id_situs              BIGINT PRIMARY KEY REFERENCES dim_situs(id_situs),
    id_konten             BIGINT NOT NULL REFERENCES dim_konten(id_konten),
    hash_konten           CHAR(64) NOT NULL,
    domain                VARCHAR(255) NOT NULL,
    url_kanonikal         TEXT NOT NULL,
    tld                   VARCHAR(32),
    ip_address            VARCHAR(64),
    ssl_valid             BOOLEAN,
    ssl_issuer            VARCHAR(255),
    adalah_shortener      BOOLEAN DEFAULT FALSE,
    status_http           INTEGER,
    jumlah_redirect       SMALLINT DEFAULT 0,
    jumlah_tautan_keluar  INTEGER DEFAULT 0,
    tipe_sumber           VARCHAR(50) NOT NULL,
    kategori_awal         VARCHAR(50) NOT NULL,
    judul                 TEXT,
    deskripsi_meta        TEXT,
    teks_bersih           TEXT NOT NULL,
    bahasa                VARCHAR(16),
    jumlah_kata           INTEGER NOT NULL,
    panjang_karakter      INTEGER NOT NULL,
    adalah_konten_unik    BOOLEAN NOT NULL DEFAULT TRUE,
    punya_deskripsi_meta  BOOLEAN NOT NULL DEFAULT FALSE,
    perlu_imputasi_label  BOOLEAN NOT NULL DEFAULT FALSE,
    perlu_pengayaan_teks  BOOLEAN NOT NULL DEFAULT FALSE,
    waktu_crawl           TIMESTAMPTZ NOT NULL,
    dibuat_pada           TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_mart_kategori ON mart_situs_siap_model (kategori_awal);
CREATE INDEX IF NOT EXISTS idx_mart_sumber ON mart_situs_siap_model (tipe_sumber);
CREATE INDEX IF NOT EXISTS idx_mart_bahasa ON mart_situs_siap_model (bahasa);
CREATE INDEX IF NOT EXISTS idx_mart_konten_unik ON mart_situs_siap_model (adalah_konten_unik);
CREATE INDEX IF NOT EXISTS idx_mart_imputasi_label ON mart_situs_siap_model (perlu_imputasi_label);
CREATE INDEX IF NOT EXISTS idx_mart_punya_meta ON mart_situs_siap_model (punya_deskripsi_meta);
