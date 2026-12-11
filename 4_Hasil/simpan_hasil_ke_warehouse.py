r"""
Program Stasiun 4 (Hasil - Transfer Output JSON LLM Kembali ke PostgreSQL Data Warehouse):
Membaca file JSONL di `4_Hasil\output_json\` lalu memasukkannya ke tabel fakta
`fakta_hasil_analisis_llm` (lengkap dengan kolom `output_json_lengkap` bertipe JSONB).

Cara menjalankan:
  .\.venv\Scripts\python.exe 4_Hasil\simpan_hasil_ke_warehouse.py
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent

NAMA_HARI_ID = [
    "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"
]


def buat_koneksi_db() -> psycopg.Connection:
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


def muat_peta_kategori(conn: psycopg.Connection) -> dict[str, int]:
    with conn.cursor() as cur:
        cur.execute("SELECT kode_kategori, id_kategori FROM dim_kategori;")
        return {kode: int(idk) for kode, idk in cur.fetchall()}


def simpan_file_jsonl_ke_warehouse(
    conn: psycopg.Connection,
    path_file: Path,
    peta_kategori: dict[str, int],
) -> int:
    if not path_file.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path_file}")

    sql_upsert = """
        INSERT INTO fakta_hasil_analisis_llm (
            id_situs, id_konten, id_kategori, id_waktu,
            nama_model, versi_prompt,
            status_legalitas, status_keamanan, skor_risiko, tingkat_keyakinan,
            nama_brand, indikator_terdeteksi, ringkasan_analisis,
            output_json_lengkap, latensi_ms, token_input, token_output, dianalisis_pada
        ) VALUES (
            %(id_situs)s, %(id_konten)s, %(id_kategori)s, %(id_waktu)s,
            %(nama_model)s, %(versi_prompt)s,
            %(status_legalitas)s, %(status_keamanan)s, %(skor_risiko)s, %(tingkat_keyakinan)s,
            %(nama_brand)s, %(indikator_terdeteksi)s, %(ringkasan_analisis)s,
            %(output_json_lengkap)s, %(latensi_ms)s, %(token_input)s, %(token_output)s, %(dianalisis_pada)s
        )
        ON CONFLICT (id_situs, id_konten, nama_model, versi_prompt) DO UPDATE SET
            id_kategori = EXCLUDED.id_kategori,
            status_legalitas = EXCLUDED.status_legalitas,
            status_keamanan = EXCLUDED.status_keamanan,
            skor_risiko = EXCLUDED.skor_risiko,
            tingkat_keyakinan = EXCLUDED.tingkat_keyakinan,
            nama_brand = EXCLUDED.nama_brand,
            indikator_terdeteksi = EXCLUDED.indikator_terdeteksi,
            ringkasan_analisis = EXCLUDED.ringkasan_analisis,
            output_json_lengkap = EXCLUDED.output_json_lengkap,
            latensi_ms = EXCLUDED.latensi_ms,
            token_input = EXCLUDED.token_input,
            token_output = EXCLUDED.token_output,
            dianalisis_pada = EXCLUDED.dianalisis_pada
    """

    tersimpan = 0
    id_lainnya = peta_kategori.get("lainnya", 9)

    with conn.cursor() as cur, path_file.open("r", encoding="utf-8") as f:
        for baris in f:
            baris = baris.strip()
            if not baris:
                continue
            rek = json.loads(baris)
            hj = rek.get("hasil_json") or {}
            dt = parse_waktu_iso(rek.get("dianalisis_pada"))
            id_waktu = pastikan_dim_waktu(cur, dt)

            kode_kat = hj.get("kode_kategori", "lainnya")
            id_kategori = peta_kategori.get(kode_kat, id_lainnya)

            params = {
                "id_situs": int(rek["id_situs"]),
                "id_konten": rek.get("id_konten"),
                "id_kategori": id_kategori,
                "id_waktu": id_waktu,
                "nama_model": rek.get("nama_model", "gemini-3.1-flash-lite"),
                "versi_prompt": rek.get("versi_prompt", "v1_lengkap"),
                "status_legalitas": hj.get("status_legalitas", "tidak_pasti"),
                "status_keamanan": hj.get("status_keamanan", "mencurigakan"),
                "skor_risiko": max(0, min(100, int(hj.get("skor_risiko", 0)))),
                "tingkat_keyakinan": max(0.0, min(1.0, float(hj.get("tingkat_keyakinan", 0.5)))),
                "nama_brand": (hj.get("nama_brand") or "")[:255] or None,
                "indikator_terdeteksi": Jsonb(hj.get("indikator_terdeteksi") or []),
                "ringkasan_analisis": hj.get("ringkasan_analisis") or "",
                "output_json_lengkap": Jsonb(hj),
                "latensi_ms": rek.get("latensi_ms"),
                "token_input": rek.get("token_input"),
                "token_output": rek.get("token_output"),
                "dianalisis_pada": dt,
            }
            cur.execute(sql_upsert, params)
            tersimpan += 1

    conn.commit()
    return tersimpan


def tampilkan_statistik(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM vw_statistik_per_kategori;")
        rows = cur.fetchall()

    print("\n=== STATISTIK DATA WAREHOUSE (vw_statistik_per_kategori) ===")
    for kode, nama, legal, jml, rata_risiko, rata_yakin in rows:
        print(f"  - {nama:24s} ({kode:13s} | {legal:11s}) : {jml} situs | rata risiko={rata_risiko} | yakin={rata_yakin}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transfer hasil JSON klasifikasi LLM dari 4_Hasil/output_json/ kembali ke PostgreSQL."
    )
    parser.add_argument(
        "--file",
        type=str,
        default="",
        help="Path file JSONL tertentu. Jika kosong, akan memuat semua file di 4_Hasil/output_json/",
    )
    args = parser.parse_args()

    with buat_koneksi_db() as conn:
        peta_kategori = muat_peta_kategori(conn)
        if args.file:
            daftar = [Path(args.file)]
        else:
            daftar = sorted((DIR_SCRIPT / "output_json").glob("*.jsonl"))

        if not daftar:
            print("Belum ada file hasil JSONL di 4_Hasil/output_json/.")
            return

        total = 0
        for p in daftar:
            n = simpan_file_jsonl_ke_warehouse(conn, p, peta_kategori)
            print(f"[Transfer] {p.name}: {n} hasil analisis disimpan ke fakta_hasil_analisis_llm.")
            total += n

        print(f"\nTotal {total} rekaman analisis LLM berhasil ditransfer ke Data Warehouse.")
        tampilkan_statistik(conn)


if __name__ == "__main__":
    main()
