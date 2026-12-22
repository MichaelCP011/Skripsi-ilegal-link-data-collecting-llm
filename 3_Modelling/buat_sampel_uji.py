r"""
Program Pembentuk Antrean Sampel Uji Gold Standard (3_Modelling):
Menarik 250 situs unik secara Stratified Random Sampling (seed=42) dari Data Mart bersih
(`mart_situs_siap_model`) ditambah sampel terbatas situs parkir/galat dari `fakta_crawl_situs`
untuk dianotasi secara BLIND & AMAN (Zero-Click Offline Inspection) melalui halaman lokal
"Anotasi Gold Standard" pada portal web (`4_Hasil/aplikasi_web`).

Prinsip Ilmiah & Keamanan:
1. Reproducible: urutan diacak dengan random seed tetap (`--seed 42`).
2. Blind Annotation: `strata_sampling` disimpan di `antrean_sampel_gold` hanya untuk audit
   metodologi, dan TIDAK ditampilkan ke peneliti saat melabeli di antarmuka web.
3. Authoritative Cross-Check Hint: hanya mencatat fakta sumber otoritas (mis. domain `.go.id`/`.ac.id`,
   Tranco Top 1M, atau umpan OpenPhish) sebagai petunjuk faktual, bukan label otomatis.

Cara menjalankan (pastikan Docker PostgreSQL port 5433 aktif):
  .\.venv\Scripts\python.exe 3_Modelling\buat_sampel_uji.py
"""

from __future__ import annotations

import argparse
import os
import random
from pathlib import Path

import psycopg
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent

# Alokasi terstratifikasi baku (total tepat 250 situs unik)
ALOKASI_DEFAULT: dict[str, int] = {
    "legal_aman": 45,
    "judi_online": 40,
    "phishing_scam": 35,
    "malware": 30,
    "bajakan": 30,
    "pinjol_ilegal": 30,
    "tidak_diketahui": 25,
    "kandidat_parkir_error": 15,
}

SQL_DDL_GOLD = """
ALTER TABLE tabel_evaluasi_gold
    ADD COLUMN IF NOT EXISTS status_keamanan_sebenarnya VARCHAR(20) NOT NULL DEFAULT 'mencurigakan';

CREATE TABLE IF NOT EXISTS antrean_sampel_gold (
    urutan_uji        INTEGER PRIMARY KEY,
    id_situs          BIGINT NOT NULL UNIQUE REFERENCES dim_situs(id_situs),
    strata_sampling   VARCHAR(50) NOT NULL,
    catatan_otoritas  TEXT DEFAULT '',
    seed_sampling     INTEGER NOT NULL DEFAULT 42,
    dibuat_pada       TIMESTAMPTZ DEFAULT NOW()
);
"""


def buat_koneksi_db() -> psycopg.Connection:
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


def bentuk_petunjuk_otoritas(domain: str, tld: str, tipe_sumber: str, ssl_valid: bool | None) -> str:
    """Menyusun catatan faktual lintas-sumber (bukan label otomatis) sebagai referensi bantu."""
    petunjuk: list[str] = []
    dom = (domain or "").lower()
    tld_low = (tld or "").lower()

    if dom.endswith(".go.id") or tld_low == "go.id":
        petunjuk.append("Domain resmi pemerintah Indonesia (.go.id)")
    elif dom.endswith(".ac.id") or tld_low == "ac.id":
        petunjuk.append("Domain resmi perguruan tinggi Indonesia (.ac.id)")
    elif dom.endswith(".or.id") or dom.endswith(".sch.id"):
        petunjuk.append("Domain organisasi/sekolah Indonesia (.or.id / .sch.id)")

    peta_sumber = {
        "tranco_top1m": "Tercatat pada daftar domain populer global Tranco Top 1M",
        "daftar_aman_id": "Tercatat pada direktori situs resmi/fintech berizin OJK Indonesia",
        "openphish": "Pernah tercatat pada umpan ancaman phishing publik OpenPhish",
        "phishing_database": "Pernah tercatat pada repositori publik Phishing.Database",
        "hagezi_gambling": "Pernah tercatat pada daftar blokir domain perjudian Hagezi",
        "hagezi_tif": "Pernah tercatat pada umpan ancaman malware/keamanan Hagezi TIF",
        "blocklist_piracy": "Pernah tercatat pada daftar situs pembajakan BlocklistProject",
        "youtube_komentar": "Tautan diekstrak dari kolom komentar YouTube",
        "youtube_deskripsi": "Tautan diekstrak dari deskripsi video YouTube",
        "pencarian_serper": "Ditemukan melalui pencarian mesin pencari (tetap cek pelaku vs berita)",
        "ekspansi_tautan": "Ditemukan dari penelusuran tautan keluar halaman lain",
    }
    if tipe_sumber in peta_sumber:
        petunjuk.append(peta_sumber[tipe_sumber])

    if ssl_valid is False:
        petunjuk.append("Sertifikat SSL/TLS tidak valid saat pemindaian pasif")

    return " | ".join(petunjuk)


def tarik_kandidat_dan_isi_antrean(conn: psycopg.Connection, seed: int, timpa: bool) -> None:
    with conn.cursor() as cur:
        cur.execute(SQL_DDL_GOLD)
        cur.execute("SELECT COUNT(*) FROM antrean_sampel_gold;")
        sudah_ada = cur.fetchone()[0]

        if sudah_ada > 0 and not timpa:
            print(
                f"Tabel `antrean_sampel_gold` sudah berisi {sudah_ada} situs. "
                "Gunakan `--timpa` jika ingin membangkitkan ulang antrean (progres di `tabel_evaluasi_gold` tidak dihapus)."
            )
            return

        rng = random.Random(seed)
        terpilih: list[tuple[int, str, str]] = []  # (id_situs, strata, catatan_otoritas)
        sudah_id: set[int] = set()

        print(f"=== MENARIK SAMPEL UJI GOLD STANDARD TERSTRATIFIKASI (seed={seed}) ===")

        # 1. Tarik dari Data Mart bersih (`mart_situs_siap_model`, konten unik SHA-256)
        for strata, kuota in ALOKASI_DEFAULT.items():
            if strata == "kandidat_parkir_error":
                continue

            cur.execute(
                """
                SELECT id_situs, domain, COALESCE(tld, ''), tipe_sumber, ssl_valid
                FROM mart_situs_siap_model
                WHERE adalah_konten_unik = TRUE
                  AND tipe_sumber <> 'web_interaktif'
                  AND kategori_awal = %s
                ORDER BY id_situs ASC
                """,
                (strata,),
            )
            kandidat = [row for row in cur.fetchall() if int(row[0]) not in sudah_id]
            ambil_n = min(kuota, len(kandidat))
            sampel = rng.sample(kandidat, ambil_n) if ambil_n > 0 else []

            for id_situs, domain, tld, tipe_sumber, ssl_valid in sampel:
                sid = int(id_situs)
                sudah_id.add(sid)
                hint = bentuk_petunjuk_otoritas(domain, tld, tipe_sumber, ssl_valid)
                terpilih.append((sid, strata, hint))

            print(f"  - Strata {strata:22s}: ambil {ambil_n:3d} dari {len(kandidat):6,} kandidat unik")

        # 2. Tarik kandidat parkir / error / teks sangat pendek untuk menguji aturan anti-halusinasi R3
        kuota_parkir = ALOKASI_DEFAULT["kandidat_parkir_error"]
        cur.execute(
            """
            WITH terbaru AS (
                SELECT DISTINCT ON (f.id_situs)
                    f.id_situs,
                    s.domain,
                    COALESCE(s.tld, '') AS tld,
                    src.tipe_sumber,
                    s.ssl_valid,
                    f.status_crawl,
                    f.status_http,
                    COALESCE(k.jumlah_kata, 0) AS jumlah_kata
                FROM fakta_crawl_situs f
                JOIN dim_situs s ON f.id_situs = s.id_situs
                JOIN dim_sumber src ON f.id_sumber = src.id_sumber
                LEFT JOIN dim_konten k ON f.id_konten = k.id_konten
                WHERE src.tipe_sumber <> 'web_interaktif'
                  AND (
                      f.status_crawl IN ('kosong', 'error_http')
                      OR (f.status_crawl = 'sukses' AND COALESCE(k.jumlah_kata, 0) BETWEEN 1 AND 19)
                  )
                ORDER BY f.id_situs, f.waktu_crawl DESC
            )
            SELECT id_situs, domain, tld, tipe_sumber, ssl_valid
            FROM terbaru
            ORDER BY id_situs ASC
            """
        )
        kandidat_parkir = [row for row in cur.fetchall() if int(row[0]) not in sudah_id]
        ambil_p = min(kuota_parkir, len(kandidat_parkir))
        sampel_p = rng.sample(kandidat_parkir, ambil_p) if ambil_p > 0 else []
        for id_situs, domain, tld, tipe_sumber, ssl_valid in sampel_p:
            sid = int(id_situs)
            sudah_id.add(sid)
            hint = bentuk_petunjuk_otoritas(domain, tld, tipe_sumber, ssl_valid)
            terpilih.append((sid, "kandidat_parkir_error", hint))
        print(f"  - Strata {'kandidat_parkir_error':22s}: ambil {ambil_p:3d} dari {len(kandidat_parkir):6,} kandidat")

        # 3. Acak seluruh urutan agar proses anotasi benar-benar BLIND antar-kategori
        rng.shuffle(terpilih)

        cur.execute("TRUNCATE TABLE antrean_sampel_gold;")
        for urutan, (sid, strata, hint) in enumerate(terpilih, start=1):
            cur.execute(
                """
                INSERT INTO antrean_sampel_gold (urutan_uji, id_situs, strata_sampling, catatan_otoritas, seed_sampling)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (urutan, sid, strata, hint, seed),
            )

    conn.commit()
    print(f"\nSelesai! Total {len(terpilih)} situs unik masuk ke `antrean_sampel_gold` (urutan acak blind, seed={seed}).")
    print("Buka portal web lokal -> tab 'Anotasi Gold' untuk mulai memberi label dengan tombol 1-9 secara aman.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Membangun antrean 250 sampel uji Gold Standard terstratifikasi (blind) di PostgreSQL."
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed agar pengambilan sampel dapat direproduksi")
    parser.add_argument("--timpa", action="store_true", help="Bangkitkan ulang antrean jika tabel sudah terisi")
    args = parser.parse_args()

    with buat_koneksi_db() as conn:
        tarik_kandidat_dan_isi_antrean(conn, seed=args.seed, timpa=args.timpa)


if __name__ == "__main__":
    main()
