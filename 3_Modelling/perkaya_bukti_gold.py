r"""
Program Pengumpul Bukti Triangulasi Independen (NON-LLM) untuk 250 Sampel Gold Standard:
1. Tangkapan layar visual PNG aman dari sandbox luar negeri `urlscan.io` (0% risiko ke host Windows,
   0% blokir ISP Indonesia) disimpan ke `4_Hasil/aplikasi_web/public/gold_screenshots/situs_<id>.png`.
2. Reputasi multi-engine antivirus & ancaman siber independen dari VirusTotal API v3
   (memerlukan `VIRUSTOTAL_API_KEY` di `D:\SKRIPSI\.env`; mendukung batas gratis 4 req/menit & 500 req/hari).
3. Terjemahan literal non-LLM ke Bahasa Indonesia untuk situs berbahasa asing (Rusia, Vietnam, dll.)
   agar proses pelabelan manual oleh peneliti tetap 100% bebas kontaminasi LLM.

Seluruh bukti disimpan bertahap ke tabel `bukti_verifikasi_gold` di PostgreSQL (bisa dihentikan & dilanjutkan).

Contoh penggunaan:
  # Ambil screenshot urlscan.io + terjemahan untuk semua 250 situs dulu (cepat, ~3-5 menit):
  .\.venv\Scripts\python.exe -u 3_Modelling\perkaya_bukti_gold.py --lewati-vt

  # Ambil lengkap termasuk VirusTotal API v3 (setelah VIRUSTOTAL_API_KEY diisi di .env):
  .\.venv\Scripts\python.exe -u 3_Modelling\perkaya_bukti_gold.py --batas 250
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import time
from pathlib import Path

import psycopg
import requests
from dotenv import load_dotenv

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_SCREENSHOT = DIR_ROOT / "4_Hasil" / "aplikasi_web" / "public" / "gold_screenshots"
DIR_SCREENSHOT.mkdir(parents=True, exist_ok=True)

HEADERS_UMUM = {
    "User-Agent": "Skripsi-ITPLN-ThreatIntel-Verifier/1.0 (Academic Research)",
    "Accept": "application/json",
}

SQL_DDL_BUKTI = """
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


def cari_screenshot_urlscan(
    sess: requests.Session,
    id_situs: int,
    domain: str,
    url_kanonikal: str,
    urlscan_api_key: str,
) -> dict:
    """Mengambil tangkapan layar PNG & ringkasan sandbox dari arsip publik urlscan.io."""
    hasil = {
        "screenshot_path": "",
        "urlscan_uuid": "",
        "urlscan_malicious": None,
        "urlscan_skor": None,
        "urlscan_ringkasan": "",
    }
    dom_bersih = (domain or "").strip().lower()
    if not dom_bersih:
        return hasil

    headers = dict(HEADERS_UMUM)
    if urlscan_api_key:
        headers["API-Key"] = urlscan_api_key

    uuid_terpilih = ""
    entry_terpilih: dict | None = None

    try:
        r = sess.get(
            "https://urlscan.io/api/v1/search/",
            params={"q": f"domain:{dom_bersih}", "size": 5},
            headers=headers,
            timeout=15,
        )
        if r.status_code == 200:
            data = r.json()
            results = data.get("results") or []
            for item in results:
                task = item.get("task") or {}
                uid = task.get("uuid") or item.get("_id") or ""
                if uid:
                    uuid_terpilih = str(uid)
                    entry_terpilih = item
                    break
    except Exception:
        pass

    # Jika belum ada di arsip dan user punya URLSCAN_API_KEY, coba ajukan scan baru unlisted
    if not uuid_terpilih and urlscan_api_key and url_kanonikal:
        try:
            r_sub = sess.post(
                "https://urlscan.io/api/v1/scan/",
                headers={**headers, "Content-Type": "application/json"},
                json={"url": url_kanonikal, "visibility": "unlisted"},
                timeout=15,
            )
            if r_sub.status_code == 200:
                uid = str(r_sub.json().get("uuid") or "")
                if uid:
                    time.sleep(16)
                    uuid_terpilih = uid
                    r_res = sess.get(f"https://urlscan.io/api/v1/result/{uid}/", headers=headers, timeout=15)
                    if r_res.status_code == 200:
                        entry_terpilih = r_res.json()
        except Exception:
            pass

    # Unduh gambar PNG statis ke folder public lokal (verifikasi header PNG)
    out_file = DIR_SCREENSHOT / f"situs_{id_situs}.png"
    if uuid_terpilih:
        hasil["urlscan_uuid"] = uuid_terpilih
        if entry_terpilih:
            verdicts = entry_terpilih.get("verdicts") or {}
            overall = verdicts.get("overall") or {}
            if isinstance(overall, dict) and "score" in overall:
                hasil["urlscan_skor"] = int(overall.get("score") or 0)
                hasil["urlscan_malicious"] = bool(overall.get("malicious", False))
            page = entry_terpilih.get("page") or {}
            negara = page.get("country") or ""
            server = page.get("server") or ""
            status_p = page.get("status") or ""
            bagian = [x for x in (f"HTTP {status_p}" if status_p else "", f"Negara {negara}" if negara else "", server) if x]
            hasil["urlscan_ringkasan"] = " · ".join(bagian)[:250]
        try:
            r_img = sess.get(f"https://urlscan.io/screenshots/{uuid_terpilih}.png", headers=HEADERS_UMUM, timeout=20)
            if r_img.status_code == 200 and len(r_img.content) > 2048 and r_img.content[:8] == b"\x89PNG\r\n\x1a\n":
                out_file.write_bytes(r_img.content)
                hasil["screenshot_path"] = f"/gold_screenshots/situs_{id_situs}.png"
        except Exception:
            pass

    # Fallback remote cloud screenshot tanpa API key (thum.io) — 0% eksekusi di host lokal
    if not hasil["screenshot_path"] and url_kanonikal:
        try:
            r_thum = sess.get(
                f"https://image.thum.io/get/width/1200/crop/800/noanimate/{url_kanonikal}",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=22,
            )
            if r_thum.status_code == 200 and len(r_thum.content) > 4096 and r_thum.content[:8] == b"\x89PNG\r\n\x1a\n":
                out_file.write_bytes(r_thum.content)
                hasil["screenshot_path"] = f"/gold_screenshots/situs_{id_situs}.png"
                if not hasil["urlscan_ringkasan"]:
                    hasil["urlscan_ringkasan"] = "Render visual cloud (thum.io remote)"
        except Exception:
            pass

    return hasil


def cek_virustotal(
    sess: requests.Session,
    url_kanonikal: str,
    domain: str,
    vt_api_key: str,
) -> dict | None:
    """Memeriksa reputasi URL (fallback domain) melalui VirusTotal API v3."""
    if not vt_api_key:
        return None

    headers = {"x-apikey": vt_api_key, "Accept": "application/json"}

    def ekstrak_atribut(attr: dict, sumber: str) -> dict:
        stats = attr.get("last_analysis_stats") or {}
        hasil_mesin = attr.get("last_analysis_results") or {}
        kategori_dict = attr.get("categories") or {}

        label_deteksi: list[str] = []
        seen: set[str] = set()
        # Kumpulkan label deteksi ancaman spesifik dari mesin yang menandai malicious/suspicious
        for engine_res in hasil_mesin.values():
            if not isinstance(engine_res, dict):
                continue
            cat = str(engine_res.get("category") or "").lower()
            res_txt = str(engine_res.get("result") or "").strip()
            if cat in ("malicious", "suspicious") and res_txt and res_txt.lower() not in ("clean", "unrated"):
                k = res_txt.lower()
                if k not in seen:
                    seen.add(k)
                    label_deteksi.append(res_txt)
        # Tambahkan kategori vendor (mis. gambling, pornography, finance, shopping)
        for v_cat in kategori_dict.values():
            val = str(v_cat or "").strip()
            if val and val.lower() not in seen:
                seen.add(val.lower())
                label_deteksi.append(val)

        return {
            "vt_malicious": int(stats.get("malicious") or 0),
            "vt_suspicious": int(stats.get("suspicious") or 0),
            "vt_harmless": int(stats.get("harmless") or 0),
            "vt_undetected": int(stats.get("undetected") or 0),
            "vt_kategori": label_deteksi[:8],
            "vt_sumber": sumber,
        }

    # 1. Coba lookup URL langsung dulu (URL ID = base64url tanpa padding '=')
    if url_kanonikal:
        url_id = base64.urlsafe_b64encode(url_kanonikal.encode("utf-8")).decode("ascii").rstrip("=")
        try:
            r = sess.get(f"https://www.virustotal.com/api/v3/urls/{url_id}", headers=headers, timeout=18)
            if r.status_code == 200:
                attr = (r.json().get("data") or {}).get("attributes") or {}
                if attr.get("last_analysis_stats"):
                    return ekstrak_atribut(attr, "vt_url")
            elif r.status_code == 429:
                print("  [VirusTotal] Rate limit 429, menunggu 60 detik...")
                time.sleep(60)
        except Exception:
            pass

    # 2. Fallback ke reputasi domain (hampir selalu tersedia di VirusTotal!)
    if domain:
        try:
            r_dom = sess.get(
                f"https://www.virustotal.com/api/v3/domains/{domain.strip().lower()}",
                headers=headers,
                timeout=18,
            )
            if r_dom.status_code == 200:
                attr = (r_dom.json().get("data") or {}).get("attributes") or {}
                if attr.get("last_analysis_stats"):
                    return ekstrak_atribut(attr, "vt_domain")
            elif r_dom.status_code == 429:
                print("  [VirusTotal] Rate limit 429 pada domain lookup, menunggu 60 detik...")
                time.sleep(60)
        except Exception:
            pass

    return None


def terjemahkan_literal_id(sess: requests.Session, teks: str) -> str:
    """Penerjemahan literal non-LLM ke Bahasa Indonesia (bebas kontaminasi LLM)."""
    bersih = (teks or "").strip()
    if not bersih:
        return ""
    potong = bersih[:1800]
    try:
        r = sess.get(
            "https://translate.googleapis.com/translate_a/single",
            params={"client": "gtx", "sl": "auto", "tl": "id", "dt": "t", "q": potong},
            headers=HEADERS_UMUM,
            timeout=15,
        )
        if r.status_code == 200:
            arr = r.json()
            if isinstance(arr, list) and arr and isinstance(arr[0], list):
                return "".join(seg[0] for seg in arr[0] if isinstance(seg, list) and seg and seg[0]).strip()
    except Exception:
        pass
    return ""


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Mengumpulkan bukti triangulasi independen (Screenshot urlscan.io, VirusTotal, Terjemahan non-LLM) untuk 250 sampel Gold Standard."
    )
    parser.add_argument("--batas", type=int, default=250, help="Jumlah maksimum situs yang diperkaya pada sesi ini")
    parser.add_argument("--lewati-vt", action="store_true", help="Lewati panggilan VirusTotal (hanya ambil screenshot & terjemahan cepat)")
    parser.add_argument("--lewati-screenshot", action="store_true", help="Lewati pengambilan screenshot urlscan.io")
    parser.add_argument("--lewati-terjemah", action="store_true", help="Lewati terjemahan otomatis teks asing")
    parser.add_argument("--jeda-vt", type=float, default=15.5, help="Jeda detik antar panggilan VirusTotal Free Tier (4 req/menit -> 15.5s)")
    parser.add_argument("--hanya-belum-dilabeli", action="store_true", help="Hanya proses situs yang belum diberi label di tabel_evaluasi_gold")
    args = parser.parse_args()

    vt_key = "" if args.lewati_vt else os.getenv("VIRUSTOTAL_API_KEY", "").strip()
    urlscan_key = os.getenv("URLSCAN_API_KEY", "").strip()

    if not args.lewati_vt and not vt_key:
        print("[Info] VIRUSTOTAL_API_KEY belum diisi di D:\\SKRIPSI\\.env — bagian VirusTotal akan dilewati otomatis.")

    with buat_koneksi_db() as conn:
        with conn.cursor() as cur:
            cur.execute(SQL_DDL_BUKTI)
        conn.commit()

        where_extra = "AND g.id_situs IS NULL" if args.hanya_belum_dilabeli else ""
        sql = f"""
            SELECT
                q.urutan_uji,
                q.id_situs,
                s.domain,
                s.url_kanonikal,
                COALESCE(k.judul, '') AS judul,
                LEFT(COALESCE(k.teks_bersih, ''), 1800) AS teks_bersih,
                COALESCE(k.bahasa, '') AS bahasa,
                COALESCE(b.screenshot_path, '') AS ss_lama,
                b.vt_diperiksa_pada,
                COALESCE(b.teks_terjemahan_id, '') AS terj_lama
            FROM antrean_sampel_gold q
            JOIN dim_situs s ON q.id_situs = s.id_situs
            LEFT JOIN LATERAL (
                SELECT id_konten
                FROM fakta_crawl_situs
                WHERE id_situs = q.id_situs
                ORDER BY CASE WHEN status_crawl = 'sukses' THEN 0 ELSE 1 END, waktu_crawl DESC
                LIMIT 1
            ) fc ON TRUE
            LEFT JOIN dim_konten k ON fc.id_konten = k.id_konten
            LEFT JOIN bukti_verifikasi_gold b ON b.id_situs = q.id_situs
            LEFT JOIN tabel_evaluasi_gold g ON g.id_situs = q.id_situs
            WHERE 1=1 {where_extra}
            ORDER BY q.urutan_uji ASC
            LIMIT %s
        """
        with conn.cursor() as cur:
            cur.execute(sql, (args.batas,))
            daftar = cur.fetchall()

        print("=== PENGUMPULAN BUKTI TRIANGULASI GOLD STANDARD (NON-LLM) ===")
        print(f"Total target  : {len(daftar)} situs")
        print(f"Screenshot    : {'TIDAK' if args.lewati_screenshot else 'YA (urlscan.io sandbox)'}")
        print(f"VirusTotal v3 : {'YA (API aktif)' if vt_key else 'Dilewati'}")
        print(f"Terjemahan ID : {'TIDAK' if args.lewati_terjemah else 'YA (non-LLM untuk bahasa != id)'}\n")

        sess = requests.Session()
        jml_ss = 0
        jml_vt = 0
        jml_tr = 0

        for idx, row in enumerate(daftar, start=1):
            urutan, id_situs, domain, url_k, judul, teks, bahasa, ss_lama, vt_lama, terj_lama = row
            id_situs = int(id_situs)
            butuh_ss = (not args.lewati_screenshot) and (not ss_lama or not (DIR_SCREENSHOT / f"situs_{id_situs}.png").exists())
            butuh_vt = bool(vt_key) and (vt_lama is None)
            butuh_tr = (not args.lewati_terjemah) and (bahasa != "id") and bool(teks.strip()) and (not terj_lama)

            if not (butuh_ss or butuh_vt or butuh_tr):
                continue

            status_log: list[str] = []
            ss_data = None
            vt_data = None
            judul_tr = ""
            teks_tr = ""

            if butuh_ss:
                ss_data = cari_screenshot_urlscan(sess, id_situs, domain, url_k, urlscan_key)
                if ss_data["screenshot_path"]:
                    jml_ss += 1
                    status_log.append(f"PNG=OK(skor={ss_data['urlscan_skor']})")
                else:
                    status_log.append("PNG=tidak_ada_arsip")
                time.sleep(0.8)

            if butuh_tr:
                if judul.strip():
                    judul_tr = terjemahkan_literal_id(sess, judul)
                teks_tr = terjemahkan_literal_id(sess, teks)
                if teks_tr:
                    jml_tr += 1
                    status_log.append(f"Terjemah({bahasa}->id)=OK")
                time.sleep(0.4)

            if butuh_vt:
                vt_data = cek_virustotal(sess, url_k, domain, vt_key)
                if vt_data:
                    jml_vt += 1
                    status_log.append(
                        f"VT={vt_data['vt_malicious']}mal/{vt_data['vt_suspicious']}susp({vt_data['vt_sumber']})"
                    )
                else:
                    status_log.append("VT=tidak_terdata")

            # Simpan hasil parsial maupun lengkap ke PostgreSQL secara idempoten
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO bukti_verifikasi_gold (
                        id_situs, screenshot_path, urlscan_uuid, urlscan_malicious, urlscan_skor, urlscan_ringkasan,
                        vt_malicious, vt_suspicious, vt_harmless, vt_undetected, vt_kategori, vt_sumber, vt_diperiksa_pada,
                        judul_terjemahan_id, teks_terjemahan_id, diperbarui_pada
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s, CASE WHEN %s THEN NOW() ELSE NULL END, %s, %s, NOW())
                    ON CONFLICT (id_situs) DO UPDATE SET
                        screenshot_path     = CASE WHEN EXCLUDED.screenshot_path <> '' THEN EXCLUDED.screenshot_path ELSE bukti_verifikasi_gold.screenshot_path END,
                        urlscan_uuid        = CASE WHEN EXCLUDED.urlscan_uuid <> '' THEN EXCLUDED.urlscan_uuid ELSE bukti_verifikasi_gold.urlscan_uuid END,
                        urlscan_malicious   = COALESCE(EXCLUDED.urlscan_malicious, bukti_verifikasi_gold.urlscan_malicious),
                        urlscan_skor        = COALESCE(EXCLUDED.urlscan_skor, bukti_verifikasi_gold.urlscan_skor),
                        urlscan_ringkasan   = CASE WHEN EXCLUDED.urlscan_ringkasan <> '' THEN EXCLUDED.urlscan_ringkasan ELSE bukti_verifikasi_gold.urlscan_ringkasan END,
                        vt_malicious        = COALESCE(EXCLUDED.vt_malicious, bukti_verifikasi_gold.vt_malicious),
                        vt_suspicious       = COALESCE(EXCLUDED.vt_suspicious, bukti_verifikasi_gold.vt_suspicious),
                        vt_harmless         = COALESCE(EXCLUDED.vt_harmless, bukti_verifikasi_gold.vt_harmless),
                        vt_undetected       = COALESCE(EXCLUDED.vt_undetected, bukti_verifikasi_gold.vt_undetected),
                        vt_kategori         = CASE WHEN jsonb_array_length(EXCLUDED.vt_kategori) > 0 THEN EXCLUDED.vt_kategori ELSE bukti_verifikasi_gold.vt_kategori END,
                        vt_sumber           = CASE WHEN EXCLUDED.vt_sumber <> '' THEN EXCLUDED.vt_sumber ELSE bukti_verifikasi_gold.vt_sumber END,
                        vt_diperiksa_pada   = COALESCE(EXCLUDED.vt_diperiksa_pada, bukti_verifikasi_gold.vt_diperiksa_pada),
                        judul_terjemahan_id = CASE WHEN EXCLUDED.judul_terjemahan_id <> '' THEN EXCLUDED.judul_terjemahan_id ELSE bukti_verifikasi_gold.judul_terjemahan_id END,
                        teks_terjemahan_id  = CASE WHEN EXCLUDED.teks_terjemahan_id <> '' THEN EXCLUDED.teks_terjemahan_id ELSE bukti_verifikasi_gold.teks_terjemahan_id END,
                        diperbarui_pada     = NOW()
                    """,
                    (
                        id_situs,
                        (ss_data or {}).get("screenshot_path", ""),
                        (ss_data or {}).get("urlscan_uuid", ""),
                        (ss_data or {}).get("urlscan_malicious"),
                        (ss_data or {}).get("urlscan_skor"),
                        (ss_data or {}).get("urlscan_ringkasan", ""),
                        (vt_data or {}).get("vt_malicious"),
                        (vt_data or {}).get("vt_suspicious"),
                        (vt_data or {}).get("vt_harmless"),
                        (vt_data or {}).get("vt_undetected"),
                        json.dumps((vt_data or {}).get("vt_kategori") or [], ensure_ascii=False),
                        (vt_data or {}).get("vt_sumber", ""),
                        bool(butuh_vt),
                        judul_tr,
                        teks_tr,
                    ),
                )
            conn.commit()
            print(f"[{idx:3d}/{len(daftar)}] #{urutan:3d} {domain[:38]:38s} | {' | '.join(status_log)}")

            if butuh_vt and idx < len(daftar):
                time.sleep(args.jeda_vt)

        print(f"\nSelesai! Screenshot baru: {jml_ss} | Reputasi VirusTotal baru: {jml_vt} | Terjemahan baru: {jml_tr}")


if __name__ == "__main__":
    main()
