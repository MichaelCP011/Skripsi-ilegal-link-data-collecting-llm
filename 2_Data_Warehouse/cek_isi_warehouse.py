r"""
Skrip cepat untuk memeriksa ringkasan isi PostgreSQL Data Warehouse
(total rekaman, efisiensi deduplikasi, sebaran TLD, bahasa, sumber, dan status analisis LLM).

Cara menjalankan:
  .\.venv\Scripts\python.exe 2_Data_Warehouse\cek_isi_warehouse.py
"""

from __future__ import annotations

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

DIR_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    with psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    ) as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM vw_efisiensi_deduplikasi;")
        mentah, situs_unik, konten_unik, dianalisis = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM fakta_crawl_situs;")
        jml_fakta = cur.fetchone()[0]

        hemat_pct = (1 - (konten_unik / mentah)) * 100 if mentah else 0.0
        print("=== RINGKASAN BIG DATA WAREHOUSE (PostgreSQL) ===")
        print(f"Rekaman mentah (stg_hasil_crawl)      : {mentah:,}")
        print(f"Fakta crawl (fakta_crawl_situs)       : {jml_fakta:,}")
        print(f"Situs unik (dim_situs)                : {situs_unik:,}")
        print(f"Konten unik SHA-256 (dim_konten)      : {konten_unik:,} (efisiensi deduplikasi: {hemat_pct:.1f}%)")
        print(f"Sudah dianalisis LLM                  : {dianalisis:,}")

        print("\n--- Top 10 TLD ---")
        cur.execute("SELECT COALESCE(tld, '(kosong)'), COUNT(*) FROM dim_situs GROUP BY tld ORDER BY 2 DESC LIMIT 10;")
        for tld, n in cur.fetchall():
            print(f"  .{tld:12s} : {n:,}")

        print("\n--- Top 6 Bahasa Konten ---")
        cur.execute("SELECT COALESCE(bahasa, 'unknown'), COUNT(*) FROM dim_konten GROUP BY bahasa ORDER BY 2 DESC LIMIT 6;")
        for bhs, n in cur.fetchall():
            print(f"  {bhs:12s} : {n:,}")

        print("\n--- Sebaran Status Crawl ---")
        cur.execute("SELECT status_crawl, COUNT(*) FROM fakta_crawl_situs GROUP BY status_crawl ORDER BY 2 DESC;")
        for st, n in cur.fetchall():
            print(f"  {st:16s} : {n:,}")

        print("\n--- Sebaran Sumber Bibit ---")
        cur.execute(
            """
            SELECT ds.tipe_sumber, COUNT(*)
            FROM fakta_crawl_situs f
            JOIN dim_sumber ds ON f.id_sumber = ds.id_sumber
            GROUP BY ds.tipe_sumber ORDER BY 2 DESC;
            """
        )
        for src, n in cur.fetchall():
            print(f"  {src:20s} : {n:,}")


if __name__ == "__main__":
    main()
