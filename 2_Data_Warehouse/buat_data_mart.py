r"""
Program Pembentuk Data Mart Data Bersih (2_Data_Warehouse):
Memindahkan situs yang sudah lolos seleksi kualitas (`status_crawl = 'sukses'`
dan `jumlah_kata >= 20`, sekitar ~30% dari total Big Data) ke tabel khusus
`mart_situs_siap_model` di PostgreSQL.

Keunggulan tabel `mart_situs_siap_model`:
1. Berisi 1 baris per situs unik yang siap langsung dipakai untuk pemodelan LLM,
   visualisasi, maupun eksperimen Machine Learning tradisional di masa depan.
2. Dilengkapi penanda kualitas untuk kebutuhan `data imputation` berikutnya:
   - `adalah_konten_unik`   : TRUE untuk perwakilan unik per hash SHA-256 (hemat token LLM)
   - `punya_deskripsi_meta` : FALSE jika kolom deskripsi_meta masih kosong
   - `perlu_imputasi_label` : TRUE jika kategori_awal masih `tidak_diketahui`
   - `perlu_pengayaan_teks` : TRUE jika jumlah kata masih singkat (< 50 kata)

Cara menjalankan:
  .\.venv\Scripts\python.exe 2_Data_Warehouse\buat_data_mart.py
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent


def buat_koneksi_db() -> psycopg.Connection:
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


SQL_DDL = """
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
"""


SQL_ISI_MART = """
WITH kandidat_terbaik AS (
    -- Pilih 1 hasil crawl sukses terbaik (teks terbanyak, lalu terbaru) untuk tiap situs unik
    SELECT DISTINCT ON (f.id_situs)
        f.id_situs,
        f.id_konten,
        k.hash_konten,
        s.domain,
        s.url_kanonikal,
        s.tld,
        s.ip_address,
        s.ssl_valid,
        s.ssl_issuer,
        s.adalah_shortener,
        f.status_http,
        f.jumlah_redirect,
        f.jumlah_tautan_keluar,
        src.tipe_sumber,
        src.kategori_awal,
        k.judul,
        k.deskripsi_meta,
        k.teks_bersih,
        k.bahasa,
        k.jumlah_kata,
        k.panjang_karakter,
        f.waktu_crawl
    FROM fakta_crawl_situs f
    JOIN dim_situs s ON f.id_situs = s.id_situs
    JOIN dim_konten k ON f.id_konten = k.id_konten
    JOIN dim_sumber src ON f.id_sumber = src.id_sumber
    WHERE f.status_crawl = 'sukses'
      AND k.jumlah_kata >= %s
      AND COALESCE(TRIM(k.teks_bersih), '') <> ''
    ORDER BY
        f.id_situs,
        -- Prioritaskan baris yang punya kategori_awal jelas (bukan tidak_diketahui), lalu teks terpanjang
        CASE WHEN src.kategori_awal <> 'tidak_diketahui' THEN 0 ELSE 1 END,
        k.jumlah_kata DESC,
        f.waktu_crawl DESC
),
dengan_tanda_unik AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY hash_konten
            ORDER BY
                CASE WHEN kategori_awal <> 'tidak_diketahui' THEN 0 ELSE 1 END,
                id_situs ASC
        ) AS urutan_hash
    FROM kandidat_terbaik
)
INSERT INTO mart_situs_siap_model (
    id_situs, id_konten, hash_konten, domain, url_kanonikal, tld,
    ip_address, ssl_valid, ssl_issuer, adalah_shortener,
    status_http, jumlah_redirect, jumlah_tautan_keluar,
    tipe_sumber, kategori_awal, judul, deskripsi_meta, teks_bersih,
    bahasa, jumlah_kata, panjang_karakter,
    adalah_konten_unik, punya_deskripsi_meta, perlu_imputasi_label,
    perlu_pengayaan_teks, waktu_crawl
)
SELECT
    id_situs,
    id_konten,
    hash_konten,
    domain,
    url_kanonikal,
    tld,
    ip_address,
    ssl_valid,
    ssl_issuer,
    adalah_shortener,
    status_http,
    jumlah_redirect,
    jumlah_tautan_keluar,
    tipe_sumber,
    kategori_awal,
    judul,
    deskripsi_meta,
    teks_bersih,
    bahasa,
    jumlah_kata,
    panjang_karakter,
    (urutan_hash = 1) AS adalah_konten_unik,
    (COALESCE(TRIM(deskripsi_meta), '') <> '') AS punya_deskripsi_meta,
    (kategori_awal = 'tidak_diketahui') AS perlu_imputasi_label,
    (jumlah_kata < 50) AS perlu_pengayaan_teks,
    waktu_crawl
FROM dengan_tanda_unik;
"""


def tampilkan_profil_mart(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT
                COUNT(*) AS total_bersih,
                COUNT(*) FILTER (WHERE adalah_konten_unik) AS konten_unik,
                COUNT(*) FILTER (WHERE NOT adalah_konten_unik) AS konten_duplikat,
                COUNT(*) FILTER (WHERE punya_deskripsi_meta) AS ada_meta,
                COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta) AS kosong_meta,
                COUNT(*) FILTER (WHERE perlu_imputasi_label) AS label_kosong,
                COUNT(*) FILTER (WHERE perlu_pengayaan_teks) AS teks_singkat_20_49,
                COUNT(*) FILTER (WHERE bahasa = 'id') AS bahasa_id
            FROM mart_situs_siap_model;
        """)
        tot, unik, dup, ada_m, kos_m, lbl_k, singk, b_id = cur.fetchone()

        print("\n=== PROFIL TABEL BARU: mart_situs_siap_model ===")
        print(f"Total situs bersih (siap model)     : {tot:,}")
        print(f"  - Konten unik SHA-256             : {unik:,} ({unik/tot*100:.1f}%)")
        print(f"  - Konten kembar (duplikat hash)   : {dup:,} ({dup/tot*100:.1f}%)")
        print(f"  - Berbahasa Indonesia (id)        : {b_id:,} ({b_id/tot*100:.1f}%)")
        print("\n=== KANDIDAT DATA IMPUTATION (PROYEK LANJUTAN) ===")
        print(f"  - Deskripsi meta KOSONG           : {kos_m:,} ({kos_m/tot*100:.1f}%) | Terisi: {ada_m:,}")
        print(f"  - Label awal `tidak_diketahui`    : {lbl_k:,} ({lbl_k/tot*100:.1f}%)")
        print(f"  - Teks masih singkat (20-49 kata) : {singk:,} ({singk/tot*100:.1f}%)")

        print("\n=== SEBARAN PER KATEGORI AWAL (TOTAL vs KONTEN UNIK vs BAHASA ID) ===")
        cur.execute("""
            SELECT
                kategori_awal,
                COUNT(*) AS total,
                COUNT(*) FILTER (WHERE adalah_konten_unik) AS unik_sha256,
                COUNT(*) FILTER (WHERE bahasa = 'id') AS bahasa_id,
                COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta) AS meta_kosong
            FROM mart_situs_siap_model
            GROUP BY 1
            ORDER BY total DESC;
        """)
        print(f"  {'Kategori Awal':20s} | {'Total':>8s} | {'Unik SHA256':>11s} | {'Bhs ID':>7s} | {'Meta Kosong':>11s}")
        print("  " + "-" * 68)
        for kat, t, u, idn, mk in cur.fetchall():
            print(f"  {kat:20s} | {t:8,} | {u:11,} | {idn:7,} | {mk:11,}")

        print("\n=== SEBARAN PER SUMBER BIBIT ===")
        cur.execute("""
            SELECT tipe_sumber, COUNT(*), COUNT(*) FILTER (WHERE adalah_konten_unik)
            FROM mart_situs_siap_model
            GROUP BY 1
            ORDER BY 2 DESC;
        """)
        for src, t, u in cur.fetchall():
            print(f"  {src:24s} : total={t:6,} | unik_sha256={u:6,}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Membangun tabel khusus data bersih `mart_situs_siap_model` dari Star Schema PostgreSQL."
    )
    parser.add_argument("--min-kata", type=int, default=20, help="Batas minimum jumlah kata bersih (default: 20)")
    args = parser.parse_args()

    with buat_koneksi_db() as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_DDL)
            cur.execute("TRUNCATE TABLE mart_situs_siap_model;")
            cur.execute(SQL_ISI_MART, (args.min_kata,))
        conn.commit()
        print(f"Tabel `mart_situs_siap_model` berhasil dibangun (syarat: status_crawl='sukses' & jumlah_kata >= {args.min_kata}).")
        tampilkan_profil_mart(conn)


if __name__ == "__main__":
    main()
