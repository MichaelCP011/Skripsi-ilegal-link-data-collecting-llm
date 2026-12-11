r"""
Program ETL Tahap 2 (Data Warehouse):
1. Membaca file JSONL mentah hasil Collector Go (1_Data_Collecting/data_mentah/*.jsonl)
   dan menyimpannya ke tabel penampungan (stg_hasil_crawl).
2. Membersihkan data (via bersihkan_data.py), melakukan deduplikasi URL & hash konten,
   lalu memuatnya ke tabel Star Schema PostgreSQL:
   - dim_waktu
   - dim_sumber
   - dim_situs
   - dim_konten
   - fakta_crawl_situs

Cara menjalankan:
  .venv\Scripts\python.exe 2_Data_Warehouse\muat_ke_warehouse.py --file 1_Data_Collecting\data_mentah\uji_aman_lokal.jsonl
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

# Pastikan modul bersihkan_data.py di folder yang sama bisa di-import dari direktori mana saja
DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from bersihkan_data import (  # noqa: E402
    bersihkan_teks,
    buat_hash_konten,
    deteksi_bahasa,
    ekstrak_domain_dan_tld,
    hitung_kata,
    normalisasi_url_kanonikal,
)

NAMA_HARI_ID = [
    "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"
]


def buat_koneksi_db() -> psycopg.Connection:
    """Membuka koneksi ke PostgreSQL Data Warehouse menggunakan konfigurasi dari file .env."""
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


def parse_waktu_iso(nilai: str | None) -> datetime:
    if not nilai:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(nilai.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(timezone.utc)


def muat_jsonl_ke_staging(conn: psycopg.Connection, path_file: Path) -> int:
    """Tahap 1 (Extract & Load ke Bronze): Memasukkan baris JSONL ke stg_hasil_crawl."""
    if not path_file.exists():
        raise FileNotFoundError(f"File JSONL tidak ditemukan: {path_file}")

    sql_insert = """
        INSERT INTO stg_hasil_crawl (
            batch_id, sumber_bibit, kategori_awal, detail_sumber,
            url_awal, url_akhir, domain_akhir, status_http,
            rantai_redirect, judul_mentah, deskripsi_meta, teks_konten,
            tautan_keluar, metadata_teknis, kedalaman_crawl,
            waktu_respon_ms, status_crawl, pesan_error, waktu_crawl
        ) VALUES (
            %(batch_id)s, %(sumber_bibit)s, %(kategori_awal)s, %(detail_sumber)s,
            %(url_awal)s, %(url_akhir)s, %(domain_akhir)s, %(status_http)s,
            %(rantai_redirect)s, %(judul_mentah)s, %(deskripsi_meta)s, %(teks_konten)s,
            %(tautan_keluar)s, %(metadata_teknis)s, %(kedalaman_crawl)s,
            %(waktu_respon_ms)s, %(status_crawl)s, %(pesan_error)s, %(waktu_crawl)s
        )
    """

    jumlah_masuk = 0
    pembuka = gzip.open if path_file.name.endswith(".gz") else open
    with conn.cursor() as cur, pembuka(path_file, "rt", encoding="utf-8") as f:
        for nomor_baris, baris in enumerate(f, start=1):
            baris = baris.strip()
            if not baris:
                continue
            try:
                data = json.loads(baris)
            except json.JSONDecodeError as err:
                print(f"[Peringatan] Baris {nomor_baris} bukan JSON valid ({err}), dilewati.")
                continue

            def bersih_str(val: object) -> str:
                return str(val).replace("\x00", "") if val else ""

            params = {
                "batch_id": bersih_str(data.get("batch_id")) or path_file.stem,
                "sumber_bibit": bersih_str(data.get("sumber_bibit")) or "tidak_diketahui",
                "kategori_awal": bersih_str(data.get("kategori_awal")) or "tidak_diketahui",
                "detail_sumber": bersih_str(data.get("detail_sumber")),
                "url_awal": bersih_str(data.get("url_awal")),
                "url_akhir": bersih_str(data.get("url_akhir")) or bersih_str(data.get("url_awal")),
                "domain_akhir": bersih_str(data.get("domain_akhir"))[:255],
                "status_http": data.get("status_http"),
                "rantai_redirect": Jsonb(data.get("rantai_redirect") or []),
                "judul_mentah": bersih_str(data.get("judul_mentah")),
                "deskripsi_meta": bersih_str(data.get("deskripsi_meta")),
                "teks_konten": bersih_str(data.get("teks_konten")),
                "tautan_keluar": Jsonb(data.get("tautan_keluar") or []),
                "metadata_teknis": Jsonb(data.get("metadata_teknis") or {}),
                "kedalaman_crawl": int(data.get("kedalaman_crawl") or 0),
                "waktu_respon_ms": data.get("waktu_respon_ms"),
                "status_crawl": bersih_str(data.get("status_crawl"))[:30] or "sukses",
                "pesan_error": bersih_str(data.get("pesan_error")) or None,
                "waktu_crawl": parse_waktu_iso(data.get("waktu_crawl")),
            }
            cur.execute(sql_insert, params)
            jumlah_masuk += 1

    conn.commit()
    return jumlah_masuk


def pastikan_dim_waktu(cur: psycopg.Cursor, dt: datetime) -> int:
    tgl = dt.date()
    id_waktu = int(tgl.strftime("%Y%m%d"))
    kuartal = (tgl.month - 1) // 3 + 1
    nama_hari = NAMA_HARI_ID[tgl.weekday()]
    cur.execute(
        """
        INSERT INTO dim_waktu (id_waktu, tanggal, tahun, bulan, hari, kuartal, nama_hari)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id_waktu) DO NOTHING
        """,
        (id_waktu, tgl, tgl.year, tgl.month, tgl.day, kuartal, nama_hari),
    )
    return id_waktu


def pastikan_dim_sumber(cur: psycopg.Cursor, tipe: str, kategori_awal: str, detail: str) -> int:
    cur.execute(
        """
        INSERT INTO dim_sumber (tipe_sumber, kategori_awal, detail_sumber)
        VALUES (%s, %s, %s)
        ON CONFLICT (tipe_sumber, kategori_awal, detail_sumber)
        DO UPDATE SET tipe_sumber = EXCLUDED.tipe_sumber
        RETURNING id_sumber
        """,
        (tipe[:50], kategori_awal[:50], detail),
    )
    return int(cur.fetchone()[0])


def pastikan_dim_situs(
    cur: psycopg.Cursor,
    url_kanonikal: str,
    domain: str,
    tld: str,
    meta: dict,
) -> int:
    ssl_kadaluarsa = meta.get("ssl_kadaluarsa") or None
    cur.execute(
        """
        INSERT INTO dim_situs (
            domain, url_kanonikal, tld, ip_address,
            ssl_valid, ssl_issuer, ssl_kadaluarsa,
            server_header, adalah_shortener
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (url_kanonikal) DO UPDATE SET
            ip_address = COALESCE(EXCLUDED.ip_address, dim_situs.ip_address),
            ssl_valid = COALESCE(EXCLUDED.ssl_valid, dim_situs.ssl_valid),
            ssl_issuer = COALESCE(EXCLUDED.ssl_issuer, dim_situs.ssl_issuer),
            ssl_kadaluarsa = COALESCE(EXCLUDED.ssl_kadaluarsa, dim_situs.ssl_kadaluarsa),
            server_header = COALESCE(EXCLUDED.server_header, dim_situs.server_header),
            terakhir_diperbarui = NOW()
        RETURNING id_situs
        """,
        (
            domain[:255],
            url_kanonikal,
            tld[:32] if tld else None,
            (meta.get("ip_address") or None),
            meta.get("ssl_valid"),
            (meta.get("ssl_issuer") or None),
            ssl_kadaluarsa,
            (meta.get("server_header") or None),
            bool(meta.get("adalah_shortener", False)),
        ),
    )
    return int(cur.fetchone()[0])


def pastikan_dim_konten(cur: psycopg.Cursor, judul: str, deskripsi: str, teks: str) -> int | None:
    hash_konten = buat_hash_konten(judul, deskripsi, teks)
    if not hash_konten:
        return None
    bahasa = deteksi_bahasa(judul, deskripsi, teks)
    jml_kata = hitung_kata(teks)
    panjang_kar = len(teks)
    cur.execute(
        """
        INSERT INTO dim_konten (
            hash_konten, judul, deskripsi_meta, teks_bersih,
            bahasa, jumlah_kata, panjang_karakter
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (hash_konten) DO UPDATE SET
            hash_konten = EXCLUDED.hash_konten
        RETURNING id_konten
        """,
        (hash_konten, judul, deskripsi, teks, bahasa, jml_kata, panjang_kar),
    )
    return int(cur.fetchone()[0])


def proses_staging_ke_warehouse(conn: psycopg.Connection) -> int:
    """Tahap 2 (Transform & Load ke Gold Star Schema): Mengolah baris staging yang belum diproses."""
    sql_ambil = """
        SELECT
            stg_id, sumber_bibit, kategori_awal, detail_sumber,
            url_awal, url_akhir, domain_akhir, status_http,
            rantai_redirect, judul_mentah, deskripsi_meta, teks_konten,
            tautan_keluar, metadata_teknis, kedalaman_crawl,
            waktu_respon_ms, status_crawl, waktu_crawl
        FROM stg_hasil_crawl
        WHERE sudah_diproses = FALSE
        ORDER BY stg_id ASC
    """

    diproses = 0
    with conn.cursor() as cur_baca, conn.cursor() as cur_tulis:
        cur_baca.execute(sql_ambil)
        baris_list = cur_baca.fetchall()

        for row in baris_list:
            (
                stg_id, sumber_bibit, kategori_awal, detail_sumber,
                url_awal, url_akhir, domain_akhir, status_http,
                rantai_redirect, judul_mentah, deskripsi_meta, teks_konten,
                tautan_keluar, metadata_teknis, kedalaman_crawl,
                waktu_respon_ms, status_crawl, waktu_crawl,
            ) = row

            url_target = url_akhir or url_awal
            url_kanonikal = normalisasi_url_kanonikal(url_target)
            if not url_kanonikal:
                cur_tulis.execute("UPDATE stg_hasil_crawl SET sudah_diproses = TRUE WHERE stg_id = %s", (stg_id,))
                continue

            domain, tld = ekstrak_domain_dan_tld(url_kanonikal, domain_akhir or "")
            judul_bersih = bersihkan_teks(judul_mentah)
            desc_bersih = bersihkan_teks(deskripsi_meta)
            teks_bersih = bersihkan_teks(teks_konten)

            meta = metadata_teknis if isinstance(metadata_teknis, dict) else {}
            rantai = rantai_redirect if isinstance(rantai_redirect, list) else []
            tautan = tautan_keluar if isinstance(tautan_keluar, list) else []

            id_waktu = pastikan_dim_waktu(cur_tulis, waktu_crawl)
            id_sumber = pastikan_dim_sumber(cur_tulis, sumber_bibit, kategori_awal or "tidak_diketahui", detail_sumber or "")
            id_situs = pastikan_dim_situs(cur_tulis, url_kanonikal, domain, tld, meta)
            id_konten = pastikan_dim_konten(cur_tulis, judul_bersih, desc_bersih, teks_bersih)

            cur_tulis.execute(
                """
                INSERT INTO fakta_crawl_situs (
                    id_situs, id_konten, id_sumber, id_waktu,
                    url_awal, status_http, jumlah_redirect, rantai_redirect,
                    panjang_url, jumlah_tautan_keluar, kedalaman_crawl,
                    waktu_respon_ms, status_crawl, waktu_crawl
                ) VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s
                )
                """,
                (
                    id_situs, id_konten, id_sumber, id_waktu,
                    url_awal, status_http, len(rantai), Jsonb(rantai),
                    len(url_kanonikal), len(tautan), kedalaman_crawl,
                    waktu_respon_ms, status_crawl, waktu_crawl,
                ),
            )
            cur_tulis.execute("UPDATE stg_hasil_crawl SET sudah_diproses = TRUE WHERE stg_id = %s", (stg_id,))
            diproses += 1
            if diproses % 2000 == 0:
                conn.commit()
                print(f"  [ETL Progres] {diproses:,}/{len(baris_list):,} baris selesai diproses ke Star Schema...")

    conn.commit()
    return diproses


def tampilkan_ringkasan(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM vw_efisiensi_deduplikasi;")
        mentah, situs_unik, konten_unik, dianalisis = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM fakta_crawl_situs;")
        jml_fakta = cur.fetchone()[0]

    print("\n=== RINGKASAN DATA WAREHOUSE (PostgreSQL) ===")
    print(f"Total rekaman mentah (stg_hasil_crawl) : {mentah}")
    print(f"Total fakta crawl (fakta_crawl_situs)  : {jml_fakta}")
    print(f"Total situs unik (dim_situs)           : {situs_unik}")
    print(f"Total konten unik SHA-256 (dim_konten) : {konten_unik}")
    print(f"Total dianalisis LLM                   : {dianalisis}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Memuat hasil crawling JSONL dari 1_Data_Collecting ke PostgreSQL Data Warehouse."
    )
    parser.add_argument(
        "--file",
        type=str,
        default="",
        help="Path file JSONL tertentu. Jika kosong, akan memproses semua .jsonl di 1_Data_Collecting/data_mentah/",
    )
    parser.add_argument(
        "--hanya-proses-staging",
        action="store_true",
        help="Hanya memproses baris yang sudah ada di stg_hasil_crawl tanpa membaca file JSONL baru.",
    )
    args = parser.parse_args()

    with buat_koneksi_db() as conn:
        if not args.hanya_proses_staging:
            if args.file:
                daftar_file = [Path(args.file)]
            else:
                folder_mentah = DIR_ROOT / "1_Data_Collecting" / "data_mentah"
                daftar_file = sorted(
                    list(folder_mentah.glob("*.jsonl")) + list(folder_mentah.glob("*.jsonl.gz"))
                )

            if not daftar_file:
                print("Tidak ada file .jsonl ditemukan untuk dimuat.")
                return

            for path_file in daftar_file:
                masuk = muat_jsonl_ke_staging(conn, path_file)
                print(f"[Staging] {path_file.name}: {masuk} baris masuk ke stg_hasil_crawl.")

        diproses = proses_staging_ke_warehouse(conn)
        print(f"[Warehouse] {diproses} baris berhasil diproses ke tabel Star Schema.")
        tampilkan_ringkasan(conn)


if __name__ == "__main__":
    main()
