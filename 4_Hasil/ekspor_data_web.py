r"""
Program Ekspor Snapshot Data Web & CSV (4_Hasil):
Mengekspor ringkasan statistik PostgreSQL (`107.830` crawl, `31.955` Data Mart bersih,
dan seluruh hasil klasifikasi LLM) ke:
1. `4_Hasil/aplikasi_web/public/data/snapshot_statistik.json` & `snapshot_sampel.json`
   (fallback otomatis jika aplikasi web di-host di Netlify tanpa koneksi PostgreSQL)
2. `4_Hasil/ekspor_bab4/hasil_klasifikasi_llm.csv`
   (siap diimpor ke Google Sheets atau Microsoft Excel untuk BAB IV)

Cara menjalankan:
  .\.venv\Scripts\python.exe 4_Hasil\ekspor_data_web.py
"""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_PUBLIC_DATA = DIR_SCRIPT / "aplikasi_web" / "public" / "data"
DIR_EKSPOR_BAB4 = DIR_SCRIPT / "ekspor_bab4"


def buat_koneksi_db() -> psycopg.Connection:
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


def serialisasi(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


def query_dict(cur: psycopg.Cursor, sql: str) -> list[dict]:
    cur.execute(sql)
    cols = [desc[0] for desc in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def main() -> None:
    DIR_PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
    DIR_EKSPOR_BAB4.mkdir(parents=True, exist_ok=True)

    with buat_koneksi_db() as conn, conn.cursor() as cur:
        r = query_dict(
            cur,
            """
            SELECT
                (SELECT COUNT(*)::int FROM stg_hasil_crawl) AS total_mentah,
                (SELECT COUNT(*)::int FROM dim_situs) AS total_situs_unik,
                (SELECT COUNT(*)::int FROM dim_konten) AS total_konten_unik_all,
                (SELECT COUNT(DISTINCT id_situs)::int FROM fakta_crawl_situs WHERE status_crawl = 'sukses') AS situs_sukses,
                (SELECT COUNT(*)::int FROM mart_situs_siap_model) AS total_mart_bersih,
                (SELECT COUNT(*)::int FROM mart_situs_siap_model WHERE adalah_konten_unik) AS mart_konten_unik,
                (SELECT COUNT(*)::int FROM fakta_hasil_analisis_llm) AS total_dianalisis_llm,
                pg_size_pretty(pg_database_size(current_database())) AS ukuran_db
            """,
        )[0]

        snapshot_stat = {
            "ringkasan": r,
            "corong": [
                {"tahap": "Total Rekaman Crawl", "jumlah": r["total_mentah"]},
                {"tahap": "Situs Unik (dim_situs)", "jumlah": r["total_situs_unik"]},
                {"tahap": "Crawl Sukses Aktif", "jumlah": r["situs_sukses"]},
                {"tahap": "Data Mart Bersih (>=20 Kata)", "jumlah": r["total_mart_bersih"]},
                {"tahap": "Konten Unik SHA-256", "jumlah": r["mart_konten_unik"]},
                {"tahap": "Sudah Dianalisis LLM", "jumlah": r["total_dianalisis_llm"]},
            ],
            "status_crawl": query_dict(
                cur,
                "SELECT status_crawl, COUNT(*)::int AS jumlah FROM fakta_crawl_situs GROUP BY 1 ORDER BY jumlah DESC",
            ),
            "mart_per_kategori": query_dict(
                cur,
                """
                SELECT kategori_awal,
                       COUNT(*)::int AS total,
                       COUNT(*) FILTER (WHERE adalah_konten_unik)::int AS konten_unik,
                       COUNT(*) FILTER (WHERE bahasa = 'id')::int AS bahasa_id,
                       COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta)::int AS meta_kosong
                FROM mart_situs_siap_model GROUP BY 1 ORDER BY total DESC
                """,
            ),
            "mart_per_sumber": query_dict(
                cur,
                """
                SELECT tipe_sumber, COUNT(*)::int AS total,
                       COUNT(*) FILTER (WHERE adalah_konten_unik)::int AS konten_unik
                FROM mart_situs_siap_model GROUP BY 1 ORDER BY total DESC
                """,
            ),
            "mart_bahasa": query_dict(
                cur,
                """
                SELECT COALESCE(NULLIF(bahasa, ''), 'unknown') AS bahasa, COUNT(*)::int AS jumlah
                FROM mart_situs_siap_model GROUP BY 1 ORDER BY jumlah DESC LIMIT 10
                """,
            ),
            "mart_tld": query_dict(
                cur,
                """
                SELECT COALESCE(NULLIF(tld, ''), 'lainnya') AS tld, COUNT(*)::int AS jumlah
                FROM mart_situs_siap_model GROUP BY 1 ORDER BY jumlah DESC LIMIT 10
                """,
            ),
            "mart_ssl": query_dict(
                cur,
                """
                SELECT
                  CASE
                    WHEN ssl_valid = TRUE THEN 'SSL Valid'
                    WHEN ssl_valid = FALSE THEN 'SSL Tidak Valid / HTTP'
                    ELSE 'Tidak Terdeteksi'
                  END AS status_ssl,
                  COUNT(*)::int AS jumlah
                FROM mart_situs_siap_model GROUP BY 1 ORDER BY jumlah DESC
                """,
            ),
            "imputasi": query_dict(
                cur,
                """
                SELECT
                  COUNT(*)::int AS total_mart,
                  COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta)::int AS meta_kosong,
                  COUNT(*) FILTER (WHERE punya_deskripsi_meta)::int AS meta_terisi,
                  COUNT(*) FILTER (WHERE perlu_imputasi_label)::int AS label_tidak_diketahui,
                  COUNT(*) FILTER (WHERE perlu_pengayaan_teks)::int AS teks_singkat,
                  COUNT(*) FILTER (WHERE NOT adalah_konten_unik)::int AS konten_duplikat,
                  ROUND(AVG(jumlah_kata), 1)::float AS rata_rata_kata
                FROM mart_situs_siap_model
                """,
            )[0],
            "llm_per_kategori": query_dict(
                cur,
                """
                SELECT kat.kode_kategori, kat.nama_kategori,
                       kat.status_legalitas_default AS status_legalitas,
                       COUNT(*)::int AS jumlah,
                       ROUND(AVG(a.skor_risiko), 1)::float AS rata_risiko,
                       ROUND(AVG(a.tingkat_keyakinan), 3)::float AS rata_keyakinan
                FROM fakta_hasil_analisis_llm a
                JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
                GROUP BY kat.kode_kategori, kat.nama_kategori, kat.status_legalitas_default
                ORDER BY jumlah DESC
                """,
            ),
            "llm_legalitas": query_dict(
                cur,
                "SELECT status_legalitas, COUNT(*)::int AS jumlah FROM fakta_hasil_analisis_llm GROUP BY 1 ORDER BY jumlah DESC",
            ),
            "llm_distribusi_risiko": query_dict(
                cur,
                """
                SELECT
                  CASE
                    WHEN skor_risiko <= 20 THEN '0–20 (Sangat Rendah)'
                    WHEN skor_risiko <= 40 THEN '21–40 (Rendah)'
                    WHEN skor_risiko <= 60 THEN '41–60 (Sedang)'
                    WHEN skor_risiko <= 80 THEN '61–80 (Tinggi)'
                    ELSE '81–100 (Sangat Tinggi)'
                  END AS rentang,
                  CASE
                    WHEN skor_risiko <= 20 THEN 1
                    WHEN skor_risiko <= 40 THEN 2
                    WHEN skor_risiko <= 60 THEN 3
                    WHEN skor_risiko <= 80 THEN 4
                    ELSE 5
                  END AS urutan,
                  COUNT(*)::int AS jumlah
                FROM fakta_hasil_analisis_llm GROUP BY 1, 2 ORDER BY urutan ASC
                """,
            ),
            "pergeseran_label": query_dict(
                cur,
                """
                SELECT COALESCE(m.kategori_awal, 'lainnya') AS kategori_awal,
                       kat.kode_kategori AS kategori_llm,
                       COUNT(*)::int AS jumlah
                FROM fakta_hasil_analisis_llm a
                JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
                LEFT JOIN mart_situs_siap_model m ON a.id_situs = m.id_situs
                GROUP BY 1, 2 ORDER BY jumlah DESC LIMIT 30
                """,
            ),
            "riwayat_web_live": query_dict(
                cur,
                """
                SELECT a.id_analisis, s.id_situs, s.domain, s.url_kanonikal,
                       kat.kode_kategori, kat.nama_kategori, a.status_legalitas,
                       a.skor_risiko, a.tingkat_keyakinan::float AS tingkat_keyakinan, a.dianalisis_pada
                FROM fakta_hasil_analisis_llm a
                JOIN dim_situs s ON a.id_situs = s.id_situs
                JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
                WHERE a.versi_prompt IN ('v1_web_interaktif', 'v1_web_tanpa_metadata')
                ORDER BY a.dianalisis_pada DESC LIMIT 12
                """,
            ),
        }

        sampel_llm = query_dict(
            cur,
            """
            SELECT a.id_analisis, s.id_situs, s.domain, s.url_kanonikal, s.tld, s.ssl_valid,
                   k.judul, k.deskripsi_meta, LEFT(COALESCE(k.teks_bersih,''), 800) AS teks_pratinjau,
                   k.bahasa, k.jumlah_kata, m.kategori_awal, m.tipe_sumber,
                   kat.kode_kategori, kat.nama_kategori, a.status_legalitas, a.status_keamanan,
                   a.skor_risiko, a.tingkat_keyakinan::float AS tingkat_keyakinan,
                   a.nama_brand, a.indikator_terdeteksi, a.ringkasan_analisis,
                   a.output_json_lengkap, a.nama_model, a.versi_prompt, a.dianalisis_pada
            FROM fakta_hasil_analisis_llm a
            JOIN dim_situs s ON a.id_situs = s.id_situs
            LEFT JOIN dim_konten k ON a.id_konten = k.id_konten
            LEFT JOIN mart_situs_siap_model m ON a.id_situs = m.id_situs
            JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
            ORDER BY a.dianalisis_pada DESC LIMIT 1500
            """,
        )

        sampel_mart = query_dict(
            cur,
            """
            SELECT id_situs, domain, url_kanonikal, tld, ssl_valid, status_http,
                   tipe_sumber, kategori_awal, judul, deskripsi_meta,
                   LEFT(teks_bersih, 600) AS teks_pratinjau, bahasa, jumlah_kata,
                   adalah_konten_unik, punya_deskripsi_meta, perlu_imputasi_label,
                   perlu_pengayaan_teks, waktu_crawl
            FROM mart_situs_siap_model
            ORDER BY id_situs DESC LIMIT 500
            """,
        )

    p_stat = DIR_PUBLIC_DATA / "snapshot_statistik.json"
    p_sampel = DIR_PUBLIC_DATA / "snapshot_sampel.json"
    p_csv = DIR_EKSPOR_BAB4 / "hasil_klasifikasi_llm.csv"

    p_stat.write_text(json.dumps(snapshot_stat, ensure_ascii=False, default=serialisasi), encoding="utf-8")
    p_sampel.write_text(
        json.dumps({"llm": sampel_llm, "mart": sampel_mart}, ensure_ascii=False, default=serialisasi),
        encoding="utf-8",
    )

    kolom_csv = [
        "id_analisis", "id_situs", "domain", "url_kanonikal", "tld", "ssl_valid",
        "bahasa", "kategori_awal", "kode_kategori", "nama_kategori",
        "status_legalitas", "status_keamanan", "skor_risiko", "tingkat_keyakinan",
        "nama_brand", "ringkasan_analisis", "nama_model", "dianalisis_pada",
    ]
    with p_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom_csv, extrasaction="ignore")
        w.writeheader()
        for row in sampel_llm:
            w.writerow(row)

    print(f"Snapshot statistik tersimpan : {p_stat}")
    print(f"Snapshot sampel tersimpan    : {p_sampel} ({len(sampel_llm)} LLM, {len(sampel_mart)} Mart)")
    print(f"CSV siap Google Sheets/BAB4  : {p_csv} ({len(sampel_llm)} baris)")


if __name__ == "__main__":
    main()
