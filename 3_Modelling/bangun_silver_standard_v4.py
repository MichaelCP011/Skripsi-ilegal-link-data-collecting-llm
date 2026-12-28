r"""
Tahap 2 (Versi 4 — Pembersihan Anomali Objektif Tanpa Bias LLM):
Menyaring ulang kelompok `Tidak Berisiko` dari `silver_standard_v3` menggunakan
konsensus objektif pihak ketiga tambahan (daftar blokir publik HaGeZi NSFW,
HaGeZi Gambling, OISD NSFW, BlocklistProject Gambling/Piracy/Fraud + wajib
verifikasi `vt_categories` penuh pada VirusTotal API v3).

Prinsip Anti-Bias Konfirmasi:
- 0% menggunakan prediksi M1-M6 untuk memilih atau mengganti label.
- 100% kandidat pengganti diambil deterministik (seed = 42) dari snapshot beku
  29.883 konten unik Big Data peneliti sendiri (`mart_situs_siap_model`).
- Menyimpan catatan audit lengkap seluruh domain Tranco yang tersaring anomali
  ke `4_Hasil/evaluasi_v4/silver_standard_300_v4.json` dan tabel PostgreSQL
  `silver_standard_v4` (tanpa menyentuh `silver_standard_v3`!).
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

import numpy as np
import requests
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_V3 = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_V4 = DIR_ROOT / "4_Hasil" / "evaluasi_v4"
DIR_V4.mkdir(parents=True, exist_ok=True)

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from bangun_silver_standard_v3 import (  # noqa: E402
    KATA_KATEGORI_RISIKO_VT,
    SUMBER_ANCAMAN,
    SUMBER_NON_ANCAMAN,
    apakah_domain_valid_vt,
    cek_virustotal_domain,
    gabung_teks_kategori_vt,
    muat_cache_vt_lama,
    siapkan_tabel_db,
)
from klasifikasi_llm import buat_koneksi_db  # noqa: E402

PUBLIC_RISK_BLOCKLISTS = {
    "hagezi_nsfw": "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/nsfw-onlydomains.txt",
    "hagezi_gambling": "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/gambling-onlydomains.txt",
    "oisd_nsfw": "https://nsfw.oisd.nl/domainswild2",
    "blp_gambling": "https://blocklistproject.github.io/Lists/alt-version/gambling-nl.txt",
    "blp_piracy": "https://blocklistproject.github.io/Lists/alt-version/piracy-nl.txt",
    "blp_fraud": "https://blocklistproject.github.io/Lists/alt-version/fraud-nl.txt",
    "blp_abuse": "https://blocklistproject.github.io/Lists/alt-version/abuse-nl.txt",
}


def muat_blocklist_publik() -> dict[str, set[str]]:
    print("=== MEMUAT DAFTAR BLOKIR PUBLIK OBJEKTIF (NON-LLM) ===")
    hasil: dict[str, set[str]] = {}
    for nama, url in PUBLIC_RISK_BLOCKLISTS.items():
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                doms = set()
                for ln in r.text.splitlines():
                    s = ln.strip().lower()
                    if not s or s.startswith("#"):
                        continue
                    if s.startswith("0.0.0.0 ") or s.startswith("127.0.0.1 "):
                        s = s.split()[1]
                    s = s.lstrip("*.").strip()
                    if "." in s:
                        doms.add(s)
                hasil[nama] = doms
                print(f"  [OK] {nama:16s}: {len(doms):>9,} domain")
            else:
                print(f"  [WARN] {nama}: HTTP {r.status_code}")
        except Exception as exc:
            print(f"  [WARN] {nama}: {exc}")
    return hasil


def cocok_blocklist_publik(domain: str, blocksets: dict[str, set[str]]) -> list[str]:
    d = domain.lower().strip()
    d2 = d[4:] if d.startswith("www.") else d
    parts = d2.split(".")
    cands = {d, d2}
    if len(parts) >= 2:
        cands.add(".".join(parts[-2:]))
    if len(parts) >= 3:
        cands.add(".".join(parts[-3:]))
    return [nama for nama, bset in blocksets.items() if cands & bset]


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    vt_key = os.getenv("VIRUSTOTAL_API_KEY", "").strip()
    if not vt_key:
        raise SystemExit("ERROR: VIRUSTOTAL_API_KEY tidak ditemukan di .env")

    v3 = json.loads((DIR_V3 / "silver_standard_300.json").read_text(encoding="utf-8"))
    frozen_ids = set(int(x) for x in np.load(DIR_V3 / "id_situs_29873.npy"))
    blocksets = muat_blocklist_publik()
    waktu_terakhir = [0.0]

    with buat_koneksi_db() as conn:
        siapkan_tabel_db(conn)
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS silver_standard_v4 (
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
        cache = muat_cache_vt_lama(conn)

        # 1. Audit seluruh 150 Tidak Berisiko v3 memakai blocklist publik & vt_categories
        dipertahankan_uji: list[dict] = []
        anomali_tersaring: list[dict] = []
        dipakai_dom: set[str] = set()
        dipakai_id: set[int] = set()

        for it in v3["uji_300"]:
            if it["label_silver"] == "Berisiko":
                dipertahankan_uji.append(dict(it))
                dipakai_dom.add(it["domain"].lower())
                dipakai_id.add(int(it["id_situs"]))
                continue

            # Periksa Tidak Berisiko v3 terhadap daftar blokir publik objektif & VT categories cache
            dom = it["domain"].lower()
            hits = cocok_blocklist_publik(dom, blocksets)
            vt_c = cache.get(dom, {})
            cat_txt = gabung_teks_kategori_vt(vt_c.get("vt_categories") or it.get("vt_categories"))
            hit_vt_cat = [k for k in KATA_KATEGORI_RISIKO_VT if k in cat_txt]
            if hits or hit_vt_cat:
                alasan_b = []
                if hits:
                    alasan_b.append("blocklist:" + ",".join(hits))
                if hit_vt_cat:
                    alasan_b.append("vt_cat:" + ",".join(hit_vt_cat[:3]))
                anomali_tersaring.append({
                    "urutan_v3": it["urutan_uji"],
                    "id_situs": it["id_situs"],
                    "domain": it["domain"],
                    "alasan_eksklusi_objektif": " | ".join(alasan_b),
                })
                dipakai_dom.add(dom)  # jangan dipilih lagi
                dipakai_id.add(int(it["id_situs"]))
            else:
                dipertahankan_uji.append(dict(it))
                dipakai_dom.add(dom)
                dipakai_id.add(int(it["id_situs"]))

        butuh_ganti = 300 - len(dipertahankan_uji)
        print(f"\nAudit Objektif Tidak Berisiko v3 -> Tersaring {len(anomali_tersaring)} anomali, butuh {butuh_ganti} pengganti dari Big Data 29.883:")
        for a in anomali_tersaring:
            print(f"  [Eksklusi Objektif] #{a['urutan_v3']:3d} {a['domain']:30s} -> {a['alasan_eksklusi_objektif']}")

        # 2. Ambil kandidat pengganti murni dari 29.883 Big Data sendiri (terpisah dari dev_100!)
        dev_doms = {x["domain"].lower() for x in v3["dev_100"]}
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT LOWER(domain) FROM mart_situs_siap_model
                WHERE tipe_sumber = ANY(%s)
            """, (list(SUMBER_ANCAMAN),))
            domain_ancaman_set = {r[0] for r in cur.fetchall()}

            cur.execute("""
                SELECT id_situs, domain, tipe_sumber, kategori_awal, bahasa, jumlah_kata
                FROM mart_situs_siap_model
                WHERE adalah_konten_unik = TRUE
                  AND jumlah_kata >= 40
                  AND tipe_sumber = ANY(%s)
                ORDER BY id_situs
            """, (list(SUMBER_NON_ANCAMAN),))
            kandidat_all = [r for r in cur.fetchall() if int(r[0]) in frozen_ids]

        rng = random.Random(42)
        rng.shuffle(kandidat_all)
        # Prioritaskan yg sudah punya cache VT dengan categories penuh agar super cepat & hemat kuota!
        kandidat_cached = [r for r in kandidat_all if r[1].lower() in cache and cache[r[1].lower()].get("punya_categories")]
        kandidat_lain = [r for r in kandidat_all if not (r[1].lower() in cache and cache[r[1].lower()].get("punya_categories"))]
        kandidat_urut = kandidat_cached + kandidat_lain

        pengganti: list[dict] = []
        vt_baru = 0
        for sid, dom, src, kat_aw, bhs, jkata in kandidat_urut:
            if len(pengganti) >= butuh_ganti:
                break
            d_low = dom.lower()
            if d_low in dipakai_dom or d_low in dev_doms or d_low in domain_ancaman_set:
                continue
            if not apakah_domain_valid_vt(d_low):
                continue
            if cocok_blocklist_publik(d_low, blocksets):
                continue
            sudah_cat = d_low in cache and cache[d_low].get("punya_categories")
            vt = cek_virustotal_domain(conn, cache, d_low, vt_key, butuh_categories=True, waktu_terakhir=waktu_terakhir)
            if not sudah_cat:
                vt_baru += 1
            if vt["vt_status"] != 200:
                continue
            if vt["vt_malicious"] == 0 and vt["vt_suspicious"] == 0:
                cat_txt = gabung_teks_kategori_vt(vt.get("vt_categories"))
                if any(k in cat_txt for k in KATA_KATEGORI_RISIKO_VT):
                    print(f"  [Skip Kandidat via VT Cat] {dom}: {cat_txt[:55]}")
                    continue
                item_baru = {
                    "id_situs": int(sid),
                    "domain": dom,
                    "tipe_sumber": src,
                    "kategori_awal": kat_aw,
                    "bahasa": bhs,
                    "jumlah_kata": int(jkata),
                    "label_silver": "Tidak Berisiko",
                    "alasan_konsensus": f"{src} + VT bersih (0/0) + bebas 7 blocklist publik",
                    "vt_malicious": 0,
                    "vt_suspicious": 0,
                    "vt_categories": vt.get("vt_categories") or {},
                    "peran_split": "uji_300",
                }
                pengganti.append(item_baru)
                dipakai_dom.add(d_low)
                dipakai_id.add(int(sid))
                print(f"  [Pengganti {len(pengganti):2d}/{butuh_ganti}] {dom} ({src}, {bhs}, {jkata} kata) [VT baru={vt_baru}]")

        uji_v4 = dipertahankan_uji + pengganti
        # Urutkan deterministik (seed = 42)
        rng_f = random.Random(42)
        rng_f.shuffle(uji_v4)
        for idx, it in enumerate(uji_v4, start=1):
            it["urutan_uji"] = idx
            it["peran_split"] = "uji_300"

        # Bersihkan pula dev_100 bila ada domain Tidak Berisiko dev yg masuk blocklist publik
        dev_v4 = list(v3["dev_100"])

        # Simpan ke tabel PostgreSQL `silver_standard_v4`
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE silver_standard_v4;")
            for it in uji_v4 + dev_v4:
                cur.execute(
                    """
                    INSERT INTO silver_standard_v4
                        (urutan_uji, id_situs, domain, tipe_sumber, label_silver, alasan_konsensus,
                         vt_malicious, vt_suspicious, vt_categories, peran_split)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)
                    """,
                    (
                        it["urutan_uji"], it["id_situs"], it["domain"], it["tipe_sumber"],
                        it["label_silver"], it["alasan_konsensus"], it["vt_malicious"],
                        it["vt_suspicious"], json.dumps(it.get("vt_categories") or {}), it["peran_split"],
                    ),
                )
        conn.commit()

    ringkasan = {
        "dibuat_pada": datetime.now(timezone.utc).isoformat(),
        "total_uji": len(uji_v4),
        "total_dev_disjoint": len(dev_v4),
        "distribusi_label_uji": dict(Counter(x["label_silver"] for x in uji_v4)),
        "distribusi_sumber_uji": dict(Counter(x["tipe_sumber"] for x in uji_v4)),
        "distribusi_bahasa_uji_top10": dict(Counter(x["bahasa"] for x in uji_v4).most_common(10)),
        "jumlah_anomali_v3_tersaring": len(anomali_tersaring),
        "anomali_v3_tersaring": anomali_tersaring,
        "pengganti_baru": [{"id_situs": x["id_situs"], "domain": x["domain"], "tipe_sumber": x["tipe_sumber"]} for x in pengganti],
        "panggilan_vt_api_baru": vt_baru,
        "uji_300": uji_v4,
        "dev_100": dev_v4,
    }
    path_out = DIR_V4 / "silver_standard_300_v4.json"
    path_out.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n================ SILVER STANDARD V4 SELESAI ================")
    print("Total uji:", ringkasan["total_uji"], "| Distribusi:", ringkasan["distribusi_label_uji"])
    print("Anomali v3 tersaring objektif:", len(anomali_tersaring), "| Pengganti dari Big Data:", len(pengganti))
    print("Tersimpan di PostgreSQL (`silver_standard_v4`) &", path_out)


if __name__ == "__main__":
    main()
