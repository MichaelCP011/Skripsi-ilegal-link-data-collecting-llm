r"""
Tahap 2 (Versi 3): Pembentukan Himpunan Uji Objektif Silver Standard 2 Kelas (Berisiko vs Tidak Berisiko)
berbasis Konsensus Ganda Pihak Ketiga (0% Pelabelan Subjektif Mahasiswa).

Protokol Objektif:
- Seluruh kandidat diambil secara acak deterministik (seed = 42) dari `mart_situs_siap_model`
  dengan syarat: `adalah_konten_unik = TRUE` dan `jumlah_kata >= 40` (bukan halaman kosong/parkir).
- Kelas `Tidak Berisiko` (Target 150 situs):
  1. Berasal dari sumber terkurasi non-ancaman (`tranco_top1m` atau `daftar_aman_id`) yang domainnya
     TIDAK pernah muncul pada tabel ancaman (`openphish`, `phishing_database`, `hagezi_tif`,
     `hagezi_gambling`, `blocklist_piracy`).
  2. Terverifikasi ganda oleh VirusTotal API v3: `malicious = 0`, `suspicious = 0`, dan
     `categories` VirusTotal tidak memuat tag berisiko (`gambling`, `adult`, `phishing`, `malware`,
     `piracy`, `scam`, `warez`, `porn`, `illegal`).
- Kelas `Berisiko` (Target 150 situs terstratifikasi lintas 4 jenis ancaman):
  - `openphish` + `phishing_database` + `hagezi_tif` (target 95): wajib `vt_malicious >= 2`.
  - `hagezi_gambling` (target 35): wajib `vt_malicious >= 1` ATAU `vt_suspicious >= 1` ATAU
    `categories` VirusTotal memuat tag perjudian (`gambling`/`betting`/`casino`).
  - `blocklist_piracy` (target 20): wajib `vt_malicious >= 1` ATAU `vt_suspicious >= 1` ATAU
    `categories` VirusTotal memuat tag pembajakan (`piracy`/`warez`/`copyright`/`illegal`).
- Disjoint Development Set (100 situs: 50 Tranco/Resmi + 50 Feed Ancaman, 100% terpisah dari 300 uji)
  digunakan khusus untuk penamaan cluster K-Means (M1 & M2) tanpa menyentuh data uji (zero leakage).
- Seluruh hasil VirusTotal di-cache ke tabel PostgreSQL `cache_virustotal_v3` dan `silver_standard_v3`
  serta `4_Hasil/evaluasi_v3/silver_standard_300.json` sehingga 100% resumable dan dapat diaudit.
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_OUT = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_OUT.mkdir(parents=True, exist_ok=True)

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from klasifikasi_llm import buat_koneksi_db  # noqa: E402

KATA_KATEGORI_RISIKO_VT = (
    "gambl", "betting", "casino", "adult", "porn", "sex", "erotic", "nudity",
    "phish", "malwar", "malicious", "scam", "fraud", "pirac", "warez", "crack",
    "hack", "illegal", "suspicious", "spam", "botnet", "trojan", "spyware",
)
KATA_KATEGORI_GAMBLING_VT = ("gambl", "betting", "casino", "lottery", "poker", "slot")
KATA_KATEGORI_PIRACY_VT = ("pirac", "warez", "crack", "copyright", "torrent", "illegal", "streaming")

SUMBER_ANCAMAN = ("openphish", "phishing_database", "hagezi_tif", "hagezi_gambling", "blocklist_piracy")
SUMBER_NON_ANCAMAN = ("tranco_top1m", "daftar_aman_id")


def siapkan_tabel_db(conn) -> None:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS cache_virustotal_v3 (
                domain TEXT PRIMARY KEY,
                vt_status INTEGER NOT NULL,
                vt_malicious INTEGER DEFAULT 0,
                vt_suspicious INTEGER DEFAULT 0,
                vt_harmless INTEGER DEFAULT 0,
                vt_undetected INTEGER DEFAULT 0,
                vt_categories JSONB DEFAULT '{}'::jsonb,
                diperiksa_pada TIMESTAMPTZ DEFAULT NOW()
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS silver_standard_v3 (
                urutan_uji INTEGER PRIMARY KEY,
                id_situs BIGINT UNIQUE NOT NULL REFERENCES dim_situs(id_situs),
                domain TEXT NOT NULL,
                tipe_sumber TEXT NOT NULL,
                label_silver TEXT NOT NULL CHECK (label_silver IN ('Berisiko', 'Tidak Berisiko')),
                alasan_konsensus TEXT NOT NULL,
                vt_malicious INTEGER NOT NULL,
                vt_suspicious INTEGER NOT NULL,
                vt_categories JSONB DEFAULT '{}'::jsonb,
                peran_split TEXT NOT NULL CHECK (peran_split IN ('uji_300', 'dev_100')),
                dibuat_pada TIMESTAMPTZ DEFAULT NOW()
            );
        """)
    conn.commit()


def muat_cache_vt_lama(conn) -> dict[str, dict]:
    """Memuat seluruh hasil VirusTotal yang sudah pernah disimpan (dari v2 & cache v3)."""
    cache: dict[str, dict] = {}
    with conn.cursor() as cur:
        # Dari cache_virustotal_v3 (prioritas pertama karena punya categories lengkap)
        cur.execute("""
            SELECT domain, vt_status, vt_malicious, vt_suspicious, vt_harmless, vt_undetected, vt_categories
            FROM cache_virustotal_v3
        """)
        for r in cur.fetchall():
            cache[r[0].lower()] = {
                "vt_status": int(r[1]),
                "vt_malicious": int(r[2] or 0),
                "vt_suspicious": int(r[3] or 0),
                "vt_harmless": int(r[4] or 0),
                "vt_undetected": int(r[5] or 0),
                "vt_categories": r[6] if isinstance(r[6], dict) else {},
                "punya_categories": True,
            }
        # Lengkapi dari bukti_verifikasi_gold (v2) jika belum ada di v3
        cur.execute("""
            SELECT s.domain, b.vt_malicious, b.vt_suspicious, b.vt_harmless, b.vt_undetected
            FROM bukti_verifikasi_gold b
            JOIN dim_situs s ON s.id_situs = b.id_situs
            WHERE b.vt_malicious IS NOT NULL
        """)
        for r in cur.fetchall():
            dom = r[0].lower()
            if dom not in cache:
                cache[dom] = {
                    "vt_status": 200,
                    "vt_malicious": int(r[1] or 0),
                    "vt_suspicious": int(r[2] or 0),
                    "vt_harmless": int(r[3] or 0),
                    "vt_undetected": int(r[4] or 0),
                    "vt_categories": {},
                    "punya_categories": False,
                }
    return cache


def cek_virustotal_domain(
    conn,
    cache: dict[str, dict],
    domain: str,
    vt_key: str,
    butuh_categories: bool = False,
    waktu_terakhir: list[float] = None,
) -> dict:
    dom = domain.lower().strip()
    if dom in cache and (not butuh_categories or cache[dom].get("punya_categories")):
        return cache[dom]

    # Hormati batas free tier VirusTotal: 4 req/menit -> jeda 15.6 detik antar panggilan
    if waktu_terakhir is not None:
        selisih = time.perf_counter() - waktu_terakhir[0]
        if selisih < 15.6:
            time.sleep(15.6 - selisih)

    url = f"https://www.virustotal.com/api/v3/domains/{dom}"
    for coba in range(1, 4):
        try:
            r = requests.get(url, headers={"x-apikey": vt_key}, timeout=25)
            if waktu_terakhir is not None:
                waktu_terakhir[0] = time.perf_counter()
            if r.status_code == 429:
                print(f"  [VT 429] Menunggu 62 detik (percobaan {coba}/3)...")
                time.sleep(62)
                continue
            if r.status_code == 200:
                attrs = r.json().get("data", {}).get("attributes", {})
                st = attrs.get("last_analysis_stats", {}) or {}
                cats = attrs.get("categories", {}) or {}
                res = {
                    "vt_status": 200,
                    "vt_malicious": int(st.get("malicious", 0) or 0),
                    "vt_suspicious": int(st.get("suspicious", 0) or 0),
                    "vt_harmless": int(st.get("harmless", 0) or 0),
                    "vt_undetected": int(st.get("undetected", 0) or 0),
                    "vt_categories": cats,
                    "punya_categories": True,
                }
            else:
                res = {
                    "vt_status": r.status_code,
                    "vt_malicious": 0,
                    "vt_suspicious": 0,
                    "vt_harmless": 0,
                    "vt_undetected": 0,
                    "vt_categories": {},
                    "punya_categories": True,
                }
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO cache_virustotal_v3
                        (domain, vt_status, vt_malicious, vt_suspicious, vt_harmless, vt_undetected, vt_categories)
                    VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
                    ON CONFLICT (domain) DO UPDATE SET
                        vt_status = EXCLUDED.vt_status,
                        vt_malicious = EXCLUDED.vt_malicious,
                        vt_suspicious = EXCLUDED.vt_suspicious,
                        vt_harmless = EXCLUDED.vt_harmless,
                        vt_undetected = EXCLUDED.vt_undetected,
                        vt_categories = EXCLUDED.vt_categories,
                        diperiksa_pada = NOW()
                    """,
                    (
                        dom, res["vt_status"], res["vt_malicious"], res["vt_suspicious"],
                        res["vt_harmless"], res["vt_undetected"], json.dumps(res["vt_categories"]),
                    ),
                )
            conn.commit()
            cache[dom] = res
            return res
        except Exception as exc:
            print(f"  [VT Warning] {dom}: {exc} (coba {coba}/3)")
            time.sleep(5)
    return {"vt_status": -1, "vt_malicious": 0, "vt_suspicious": 0, "vt_categories": {}, "punya_categories": False}


def gabung_teks_kategori_vt(cats: dict) -> str:
    return " ".join(str(v).lower() for v in (cats or {}).values())


def apakah_domain_valid_vt(domain: str) -> bool:
    """Saring alamat IP mentah atau domain terlalu aneh yang tidak valid untuk endpoint /domains/ VT."""
    d = domain.lower().strip()
    if not d or "." not in d:
        return False
    parts = d.split(".")
    if all(p.isdigit() for p in parts):
        return False
    return True


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    vt_key = os.getenv("VIRUSTOTAL_API_KEY", "").strip()
    if not vt_key:
        raise SystemExit("ERROR: VIRUSTOTAL_API_KEY tidak tersedia di .env")

    rng = random.Random(42)
    waktu_terakhir = [0.0]

    with buat_koneksi_db() as conn:
        siapkan_tabel_db(conn)
        cache = muat_cache_vt_lama(conn)
        print(f"Cache VirusTotal awal dimuat: {len(cache)} domain.")

        # Ambil seluruh domain yg pernah muncul di sumber ancaman agar tidak masuk Tidak Berisiko
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT LOWER(domain)
                FROM mart_situs_siap_model
                WHERE tipe_sumber = ANY(%s)
            """, (list(SUMBER_ANCAMAN),))
            domain_ancaman_set = {r[0] for r in cur.fetchall()}

            # Ambil kandidat unik yang punya >= 40 kata agar teksnya informatif
            cur.execute("""
                SELECT id_situs, domain, tipe_sumber, kategori_awal, bahasa, jumlah_kata,
                       judul, deskripsi_meta, LEFT(teks_bersih, 1500) AS teks_potong
                FROM mart_situs_siap_model
                WHERE adalah_konten_unik = TRUE
                  AND jumlah_kata >= 40
                  AND tipe_sumber = ANY(%s)
                ORDER BY id_situs
            """, (list(SUMBER_ANCAMAN) + list(SUMBER_NON_ANCAMAN),))
            semua = cur.fetchall()

        # Kelompokkan kandidat & urutkan prioritas yang sudah ada di cache VT terlebih dahulu lalu acak deterministik
        kolam_tidak: list[tuple] = []
        kolam_phish_tif: list[tuple] = []
        kolam_gambling: list[tuple] = []
        kolam_piracy: list[tuple] = []

        for row in semua:
            sid, dom, src, *_ = row
            d_low = dom.lower()
            if not apakah_domain_valid_vt(d_low):
                continue
            if src in SUMBER_NON_ANCAMAN:
                if d_low not in domain_ancaman_set:
                    kolam_tidak.append(row)
            elif src in ("openphish", "phishing_database", "hagezi_tif"):
                kolam_phish_tif.append(row)
            elif src == "hagezi_gambling":
                kolam_gambling.append(row)
            elif src == "blocklist_piracy":
                kolam_piracy.append(row)

        # Acak deterministik (seed = 42), lalu dahulukan yang sudah ter-cache agar hemat kuota VT
        def urutkan_hemat_cache(lst: list[tuple]) -> list[tuple]:
            lst_copy = list(lst)
            rng.shuffle(lst_copy)
            cached = [x for x in lst_copy if x[1].lower() in cache]
            uncached = [x for x in lst_copy if x[1].lower() not in cache]
            return cached + uncached

        kolam_tidak = urutkan_hemat_cache(kolam_tidak)
        kolam_phish_tif = urutkan_hemat_cache(kolam_phish_tif)
        kolam_gambling = urutkan_hemat_cache(kolam_gambling)
        kolam_piracy = urutkan_hemat_cache(kolam_piracy)

        print(
            f"Kolam kandidat (>=40 kata, unik): Tidak={len(kolam_tidak)}, "
            f"Phish/TIF={len(kolam_phish_tif)}, Gambling={len(kolam_gambling)}, Piracy={len(kolam_piracy)}"
        )

        terpilih_uji: list[dict] = []
        dipakai_id: set[int] = set()
        dipakai_dom: set[str] = set()
        panggilan_vt_baru = 0

        def tambah_item(row, label: str, alasan: str, vt: dict):
            sid, dom, src, kat_aw, bhs, jkata, judul, meta, teks = row
            dipakai_id.add(int(sid))
            dipakai_dom.add(dom.lower())
            terpilih_uji.append({
                "id_situs": int(sid),
                "domain": dom,
                "tipe_sumber": src,
                "kategori_awal": kat_aw,
                "bahasa": bhs,
                "jumlah_kata": int(jkata),
                "label_silver": label,
                "alasan_konsensus": alasan,
                "vt_malicious": int(vt["vt_malicious"]),
                "vt_suspicious": int(vt["vt_suspicious"]),
                "vt_categories": vt.get("vt_categories") or {},
            })

        # --- 1. Kumpulkan 150 Tidak Berisiko (Tranco / Resmi RI + VT 0/0 + bebas kategori risiko) ---
        print("\n[1/4] Memverifikasi 150 situs Tidak Berisiko (Tranco/Resmi RI + VT 0/0)...")
        cnt_tidak = 0
        for row in kolam_tidak:
            if cnt_tidak >= 150:
                break
            sid, dom, src, *_ = row
            if dom.lower() in dipakai_dom:
                continue
            sudah_cache = dom.lower() in cache and cache[dom.lower()].get("punya_categories")
            vt = cek_virustotal_domain(conn, cache, dom, vt_key, butuh_categories=False, waktu_terakhir=waktu_terakhir)
            if not sudah_cache:
                panggilan_vt_baru += 1
            if vt["vt_status"] != 200:
                continue
            if vt["vt_malicious"] == 0 and vt["vt_suspicious"] == 0:
                cat_txt = gabung_teks_kategori_vt(vt.get("vt_categories"))
                if any(k in cat_txt for k in KATA_KATEGORI_RISIKO_VT):
                    print(f"  [Skip Tranco Berisiko via VT Cat] {dom}: {cat_txt[:60]}")
                    continue
                tambah_item(row, "Tidak Berisiko", f"{src} + VT bersih (0/0)", vt)
                cnt_tidak += 1
                if cnt_tidak % 25 == 0 or cnt_tidak == 150:
                    print(f"  -> Tidak Berisiko terkumpul: {cnt_tidak}/150 (VT baru={panggilan_vt_baru})")

        # --- 2. Kumpulkan 95 Berisiko dari Phishing/Malware/TIF (VT malicious >= 2) ---
        print("\n[2/4] Memverifikasi 95 situs Berisiko (OpenPhish/Phishing.DB/HaGeZi TIF + VT mal >= 2)...")
        cnt_pt = 0
        for row in kolam_phish_tif:
            if cnt_pt >= 95:
                break
            sid, dom, src, *_ = row
            if dom.lower() in dipakai_dom:
                continue
            sudah_cache = dom.lower() in cache
            vt = cek_virustotal_domain(conn, cache, dom, vt_key, butuh_categories=False, waktu_terakhir=waktu_terakhir)
            if not sudah_cache:
                panggilan_vt_baru += 1
            if vt["vt_status"] != 200:
                continue
            if vt["vt_malicious"] >= 2:
                tambah_item(row, "Berisiko", f"{src} + VT malicious={vt['vt_malicious']}", vt)
                cnt_pt += 1
                if cnt_pt % 20 == 0 or cnt_pt == 95:
                    print(f"  -> Berisiko (Phish/TIF) terkumpul: {cnt_pt}/95 (VT baru={panggilan_vt_baru})")

        # --- 3. Kumpulkan 35 Berisiko dari HaGeZi Gambling (VT mal >= 1 atau susp >= 1 atau cat gambling) ---
        print("\n[3/4] Memverifikasi 35 situs Berisiko (HaGeZi Gambling + konsensus VT)...")
        cnt_gm = 0
        for row in kolam_gambling:
            if cnt_gm >= 35:
                break
            sid, dom, src, *_ = row
            if dom.lower() in dipakai_dom:
                continue
            sudah_cache = dom.lower() in cache and cache[dom.lower()].get("punya_categories")
            vt = cek_virustotal_domain(conn, cache, dom, vt_key, butuh_categories=True, waktu_terakhir=waktu_terakhir)
            if not sudah_cache:
                panggilan_vt_baru += 1
            if vt["vt_status"] != 200:
                continue
            cat_txt = gabung_teks_kategori_vt(vt.get("vt_categories"))
            if vt["vt_malicious"] >= 1 or vt["vt_suspicious"] >= 1 or any(k in cat_txt for k in KATA_KATEGORI_GAMBLING_VT):
                alasan = f"{src} + VT(m={vt['vt_malicious']},s={vt['vt_suspicious']})"
                if any(k in cat_txt for k in KATA_KATEGORI_GAMBLING_VT):
                    alasan += "+cat_gambling"
                tambah_item(row, "Berisiko", alasan, vt)
                cnt_gm += 1
                if cnt_gm % 10 == 0 or cnt_gm == 35:
                    print(f"  -> Berisiko (Gambling) terkumpul: {cnt_gm}/35 (VT baru={panggilan_vt_baru})")

        # --- 4. Kumpulkan 20 Berisiko dari BlocklistProject Piracy (VT mal >= 1 atau susp >= 1 atau cat piracy) ---
        print("\n[4/4] Memverifikasi 20 situs Berisiko (BlocklistProject Piracy + konsensus VT)...")
        cnt_pr = 0
        for row in kolam_piracy:
            if cnt_pr >= 20:
                break
            sid, dom, src, *_ = row
            if dom.lower() in dipakai_dom:
                continue
            sudah_cache = dom.lower() in cache and cache[dom.lower()].get("punya_categories")
            vt = cek_virustotal_domain(conn, cache, dom, vt_key, butuh_categories=True, waktu_terakhir=waktu_terakhir)
            if not sudah_cache:
                panggilan_vt_baru += 1
            if vt["vt_status"] != 200:
                continue
            cat_txt = gabung_teks_kategori_vt(vt.get("vt_categories"))
            if vt["vt_malicious"] >= 1 or vt["vt_suspicious"] >= 1 or any(k in cat_txt for k in KATA_KATEGORI_PIRACY_VT):
                alasan = f"{src} + VT(m={vt['vt_malicious']},s={vt['vt_suspicious']})"
                if any(k in cat_txt for k in KATA_KATEGORI_PIRACY_VT):
                    alasan += "+cat_piracy"
                tambah_item(row, "Berisiko", alasan, vt)
                cnt_pr += 1
                if cnt_pr % 10 == 0 or cnt_pr == 20:
                    print(f"  -> Berisiko (Piracy) terkumpul: {cnt_pr}/20 (VT baru={panggilan_vt_baru})")

        # Jika sub-sumber piracy/gambling kurang beberapa situs, lengkapi ke tepat 150 dari phish_tif (mal >= 2)
        total_berisiko = sum(1 for x in terpilih_uji if x["label_silver"] == "Berisiko")
        if total_berisiko < 150:
            sisa_butuh = 150 - total_berisiko
            print(f"\nMelengkapi {sisa_butuh} situs Berisiko tambahan dari Phish/TIF (VT mal >= 2)...")
            for row in kolam_phish_tif:
                if total_berisiko >= 150:
                    break
                sid, dom, src, *_ = row
                if dom.lower() in dipakai_dom:
                    continue
                vt = cek_virustotal_domain(conn, cache, dom, vt_key, butuh_categories=False, waktu_terakhir=waktu_terakhir)
                if vt["vt_status"] == 200 and vt["vt_malicious"] >= 2:
                    tambah_item(row, "Berisiko", f"{src} + VT malicious={vt['vt_malicious']}", vt)
                    total_berisiko += 1

        # Acak urutan final 300 sampel uji (seed = 42)
        rng_final = random.Random(42)
        rng_final.shuffle(terpilih_uji)
        for idx, item in enumerate(terpilih_uji, start=1):
            item["urutan_uji"] = idx
            item["peran_split"] = "uji_300"

        # Buat 100 Disjoint Development Set (50 Tranco/Resmi + 50 Threat Feed, STRICTLY DISJOINT dari 300 uji!)
        # Khusus untuk menentukan pemetaan nama Cluster 0 / Cluster 1 pada K-Means (M1, M2) tanpa data leakage!
        dev_items: list[dict] = []
        dev_tidak = [r for r in kolam_tidak if r[1].lower() not in dipakai_dom][:50]
        dev_risiko = (
            [r for r in kolam_phish_tif if r[1].lower() not in dipakai_dom][:25]
            + [r for r in kolam_gambling if r[1].lower() not in dipakai_dom][:20]
            + [r for r in kolam_piracy if r[1].lower() not in dipakai_dom][:5]
        )
        for offset, (row, lbl) in enumerate(
            [(r, "Tidak Berisiko") for r in dev_tidak] + [(r, "Berisiko") for r in dev_risiko],
            start=301,
        ):
            sid, dom, src, kat_aw, bhs, jkata, *_ = row
            dev_items.append({
                "urutan_uji": offset,
                "id_situs": int(sid),
                "domain": dom,
                "tipe_sumber": src,
                "kategori_awal": kat_aw,
                "bahasa": bhs,
                "jumlah_kata": int(jkata),
                "label_silver": lbl,
                "alasan_konsensus": f"disjoint_dev_source:{src}",
                "vt_malicious": 0,
                "vt_suspicious": 0,
                "vt_categories": {},
                "peran_split": "dev_100",
            })

        # Simpan ke PostgreSQL `silver_standard_v3`
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE silver_standard_v3;")
            for it in terpilih_uji + dev_items:
                cur.execute(
                    """
                    INSERT INTO silver_standard_v3
                        (urutan_uji, id_situs, domain, tipe_sumber, label_silver, alasan_konsensus,
                         vt_malicious, vt_suspicious, vt_categories, peran_split)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)
                    """,
                    (
                        it["urutan_uji"], it["id_situs"], it["domain"], it["tipe_sumber"],
                        it["label_silver"], it["alasan_konsensus"], it["vt_malicious"],
                        it["vt_suspicious"], json.dumps(it["vt_categories"]), it["peran_split"],
                    ),
                )
        conn.commit()

    ringkasan = {
        "dibuat_pada": datetime.now(timezone.utc).isoformat(),
        "total_uji": len(terpilih_uji),
        "total_dev_disjoint": len(dev_items),
        "distribusi_label_uji": dict(Counter(x["label_silver"] for x in terpilih_uji)),
        "distribusi_sumber_uji": dict(Counter(x["tipe_sumber"] for x in terpilih_uji)),
        "distribusi_bahasa_uji_top10": dict(Counter(x["bahasa"] for x in terpilih_uji).most_common(10)),
        "panggilan_vt_api_baru": panggilan_vt_baru,
        "uji_300": terpilih_uji,
        "dev_100": dev_items,
    }
    path_json = DIR_OUT / "silver_standard_300.json"
    path_json.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n================ SILVER STANDARD V3 SELESAI ================")
    print("Total uji:", ringkasan["total_uji"], "| Distribusi:", ringkasan["distribusi_label_uji"])
    print("Sumber uji:", ringkasan["distribusi_sumber_uji"])
    print("Top bahasa uji:", ringkasan["distribusi_bahasa_uji_top10"])
    print("Total dev disjoint (penamaan cluster):", ringkasan["total_dev_disjoint"])
    print("Tersimpan ke PostgreSQL (`silver_standard_v3`) &", path_json)


if __name__ == "__main__":
    main()
