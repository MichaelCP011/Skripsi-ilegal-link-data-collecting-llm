r"""
Program Stasiun 3 (Modelling - Klasifikasi Situs Web Berbasis LLM Gemini API):
1. Membaca data situs unik dari PostgreSQL Data Warehouse yang belum dianalisis.
2. Mengirim beberapa situs sekaligus dalam satu batch (hemat kuota Free Tier 500 RPD & 15 RPM)
   ke Gemini API (`gemini-3.1-flash-lite`) dengan Structured Output JSON (Pydantic).
3. Menyimpan seluruh hasil JSON ke file backup aman di `4_Hasil\output_json\*.jsonl`.

Cara menjalankan:
  .\.venv\Scripts\python.exe 3_Modelling\klasifikasi_llm.py --batas 5 --ukuran-batch 5
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from google import genai

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from skema_json_llm import BatchHasilAnalisis  # noqa: E402

INSTRUKSI_SISTEM = """
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis daftar situs web yang diberikan lalu mengembalikan JSON terstruktur yang ketat.

Aturan klasifikasi penting:
1. Bedakan dengan teliti antara situs PELAKU ilegal vs situs BERITA/EDUKASI/PEMERINTAH yang hanya memberitakan topik ilegal (mis. berita Kompas/Antara tentang judi online atau halaman OJK tentang daftar pinjol ilegal adalah `legal_aman`, BUKAN `judi_online` atau `pinjol_ilegal`).
2. Bedakan pinjaman online resmi/berizin OJK (`legal_aman`) vs pinjaman online ilegal (`pinjol_ilegal`).
3. Jika konten halaman kosong/hanya halaman error/parkir/WAF tanpa informasi cukup untuk menentukan legalitas pasti, gunakan `kode_kategori: "parkir_mati"` dan `status_legalitas: "tidak_pasti"`, KECUALI domain tersebut sangat jelas merupakan situs resmi dikenal luas (mis. domain `.go.id` / `.ac.id` resmi yang terverifikasi SSL valid, tetap perhatikan keterbatasan konten pada `indikator_terdeteksi` dan `tingkat_keyakinan`).
4. Pastikan setiap `id_situs` pada input muncul tepat satu kali pada output `hasil`.
5. Semua `ringkasan_analisis` dan `indikator_terdeteksi` ditulis dalam Bahasa Indonesia yang ringkas dan jelas.
""".strip()


def buat_koneksi_db() -> psycopg.Connection:
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


def ambil_situs_belum_dianalisis(
    conn: psycopg.Connection,
    nama_model: str,
    versi_prompt: str,
    batas: int,
) -> list[dict]:
    """Mengambil data situs & konten bersih terbaru yang belum memiliki hasil analisis untuk model & prompt ini."""
    sql = """
        WITH crawl_terbaru AS (
            SELECT DISTINCT ON (id_situs)
                id_situs, id_konten, status_http, jumlah_redirect,
                rantai_redirect, panjang_url, jumlah_tautan_keluar,
                status_crawl, waktu_crawl
            FROM fakta_crawl_situs
            ORDER BY id_situs, waktu_crawl DESC
        )
        SELECT
            s.id_situs,
            c.id_konten,
            s.domain,
            s.url_kanonikal,
            s.tld,
            s.ssl_valid,
            s.ssl_issuer,
            s.adalah_shortener,
            c.status_http,
            c.jumlah_redirect,
            c.rantai_redirect,
            c.status_crawl,
            k.judul,
            k.deskripsi_meta,
            k.teks_bersih,
            k.bahasa,
            k.jumlah_kata
        FROM crawl_terbaru c
        JOIN dim_situs s ON c.id_situs = s.id_situs
        LEFT JOIN dim_konten k ON c.id_konten = k.id_konten
        LEFT JOIN fakta_hasil_analisis_llm a
            ON a.id_situs = s.id_situs
           AND a.id_konten IS NOT DISTINCT FROM c.id_konten
           AND a.nama_model = %s
           AND a.versi_prompt = %s
        WHERE a.id_analisis IS NULL
        ORDER BY s.id_situs ASC
        LIMIT %s
    """
    kolom = [
        "id_situs", "id_konten", "domain", "url_kanonikal", "tld",
        "ssl_valid", "ssl_issuer", "adalah_shortener", "status_http",
        "jumlah_redirect", "rantai_redirect", "status_crawl",
        "judul", "deskripsi_meta", "teks_bersih", "bahasa", "jumlah_kata",
    ]
    with conn.cursor() as cur:
        cur.execute(sql, (nama_model, versi_prompt, batas))
        return [dict(zip(kolom, row)) for row in cur.fetchall()]


def bentuk_payload_situs(item: dict, sertakan_metadata: bool) -> dict:
    """Merangkum data situs secara hemat token sebelum dikirim ke Gemini API."""
    teks = (item.get("teks_bersih") or "")[:2500]
    data = {
        "id_situs": item["id_situs"],
        "judul": (item.get("judul") or "")[:300],
        "deskripsi_meta": (item.get("deskripsi_meta") or "")[:400],
        "potongan_teks": teks,
        "status_crawl": item.get("status_crawl") or "",
    }
    if sertakan_metadata:
        data["metadata_teknis"] = {
            "domain": item.get("domain") or "",
            "url_kanonikal": item.get("url_kanonikal") or "",
            "tld": item.get("tld") or "",
            "status_http": item.get("status_http"),
            "ssl_valid": item.get("ssl_valid"),
            "ssl_issuer": item.get("ssl_issuer") or "",
            "jumlah_redirect": item.get("jumlah_redirect") or 0,
            "adalah_shortener": bool(item.get("adalah_shortener")),
            "bahasa": item.get("bahasa") or "",
            "jumlah_kata": item.get("jumlah_kata") or 0,
        }
    return data


def ekstrak_penggunaan_token(interaction: object) -> tuple[int | None, int | None]:
    usage = getattr(interaction, "usage", None)
    if usage is None:
        return None, None
    t_in = getattr(usage, "total_input_tokens", None) or getattr(usage, "input_tokens", None)
    t_out = getattr(usage, "total_output_tokens", None) or getattr(usage, "output_tokens", None)
    return t_in, t_out


def analisis_satu_batch(
    client: genai.Client,
    nama_model: str,
    batch_items: list[dict],
    sertakan_metadata: bool,
    maks_coba: int = 3,
) -> tuple[BatchHasilAnalisis, int, int | None, int | None]:
    payload_list = [bentuk_payload_situs(x, sertakan_metadata) for x in batch_items]
    prompt = (
        "Analisis seluruh situs web berikut dan kembalikan hasil klasifikasi JSON sesuai skema:\n\n"
        + json.dumps(payload_list, ensure_ascii=False, indent=2)
    )

    for percobaan in range(1, maks_coba + 1):
        mulai = time.perf_counter()
        try:
            interaction = client.interactions.create(
                model=nama_model,
                system_instruction=INSTRUKSI_SISTEM,
                input=prompt,
                store=False,
                generation_config={"temperature": 0.1},
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": BatchHasilAnalisis.model_json_schema(),
                },
            )
            latensi_ms = int((time.perf_counter() - mulai) * 1000)
            teks_json = interaction.output_text or ""
            hasil_valid = BatchHasilAnalisis.model_validate_json(teks_json)
            t_in, t_out = ekstrak_penggunaan_token(interaction)
            return hasil_valid, latensi_ms, t_in, t_out
        except Exception as err:  # noqa: BLE001
            pesan = str(err)
            if percobaan < maks_coba and ("429" in pesan or "RESOURCE_EXHAUSTED" in pesan or "503" in pesan):
                jeda = 15 * percobaan
                print(f"[Rate Limit/Sementara] Percobaan {percobaan}/{maks_coba} gagal ({pesan[:120]}). Menunggu {jeda}s...")
                time.sleep(jeda)
                continue
            raise

    raise RuntimeError("Gagal memproses batch setelah batas percobaan.")


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Klasifikasi situs web dari PostgreSQL Data Warehouse menggunakan Gemini API (Structured JSON)."
    )
    parser.add_argument("--batas", type=int, default=20, help="Jumlah maksimum situs yang dianalisis pada sesi ini")
    parser.add_argument("--ukuran-batch", type=int, default=5, help="Jumlah situs per 1 panggilan API (hemat RPD)")
    parser.add_argument("--jeda-detik", type=float, default=4.5, help="Jeda antar panggilan API (4.5s aman untuk 15 RPM)")
    parser.add_argument("--model", type=str, default=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"), help="Model ID Gemini")
    parser.add_argument("--versi-prompt", type=str, default="v1_lengkap", help="Label versi prompt (berguna untuk eksperimen BAB 4)")
    parser.add_argument("--tanpa-metadata", action="store_true", help="Mode ablasi BAB 4: kirim teks konten saja tanpa metadata URL/SSL")
    parser.add_argument("--output", type=str, default="", help="Path file JSONL output (default: 4_Hasil/output_json/hasil_llm_<waktu>.jsonl)")
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY belum diisi di file D:\\SKRIPSI\\.env")

    versi_prompt = args.versi_prompt
    if args.tanpa_metadata and versi_prompt == "v1_lengkap":
        versi_prompt = "v1_tanpa_metadata"

    folder_out = DIR_ROOT / "4_Hasil" / "output_json"
    folder_out.mkdir(parents=True, exist_ok=True)
    path_out = Path(args.output) if args.output else (
        folder_out / f"hasil_llm_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    )

    with buat_koneksi_db() as conn:
        daftar_situs = ambil_situs_belum_dianalisis(conn, args.model, versi_prompt, args.batas)

    if not daftar_situs:
        print(f"Semua situs di Data Warehouse sudah dianalisis untuk model='{args.model}' prompt='{versi_prompt}'.")
        return

    print(f"=== KLASIFIKASI SITUS VIA GEMINI API ===")
    print(f"Model         : {args.model}")
    print(f"Versi Prompt  : {versi_prompt} (metadata={'TIDAK' if args.tanpa_metadata else 'YA'})")
    print(f"Jumlah Situs  : {len(daftar_situs)} (ukuran batch: {args.ukuran_batch})")
    print(f"File Output   : {path_out}\n")

    client = genai.Client(api_key=api_key)
    peta_konten = {item["id_situs"]: item["id_konten"] for item in daftar_situs}
    peta_domain = {item["id_situs"]: item["domain"] for item in daftar_situs}

    total_tersimpan = 0
    with path_out.open("w", encoding="utf-8") as fout:
        for i in range(0, len(daftar_situs), args.ukuran_batch):
            batch = daftar_situs[i : i + args.ukuran_batch]
            nomor_batch = (i // args.ukuran_batch) + 1
            print(f"[Batch {nomor_batch}] Mengirim {len(batch)} situs ke {args.model}...")

            hasil_batch, latensi_ms, t_in, t_out = analisis_satu_batch(
                client=client,
                nama_model=args.model,
                batch_items=batch,
                sertakan_metadata=not args.tanpa_metadata,
            )

            waktu_skrg = datetime.now(timezone.utc).isoformat()
            bagi_in = (t_in // len(batch)) if t_in is not None and len(batch) > 0 else None
            bagi_out = (t_out // len(batch)) if t_out is not None and len(batch) > 0 else None

            for item_hasil in hasil_batch.hasil:
                rekaman = {
                    "id_situs": item_hasil.id_situs,
                    "id_konten": peta_konten.get(item_hasil.id_situs),
                    "domain": peta_domain.get(item_hasil.id_situs, ""),
                    "nama_model": args.model,
                    "versi_prompt": versi_prompt,
                    "latensi_ms": latensi_ms,
                    "token_input": bagi_in,
                    "token_output": bagi_out,
                    "dianalisis_pada": waktu_skrg,
                    "hasil_json": item_hasil.model_dump(),
                }
                fout.write(json.dumps(rekaman, ensure_ascii=False) + "\n")
                total_tersimpan += 1
                print(
                    f"  -> [{item_hasil.id_situs}] {rekaman['domain']:22s} | "
                    f"{item_hasil.kode_kategori:14s} | {item_hasil.status_legalitas:11s} | "
                    f"risiko={item_hasil.skor_risiko:3d} | yakin={item_hasil.tingkat_keyakinan:.2f}"
                )

            fout.flush()
            print(f"  (Latensi batch: {latensi_ms} ms | Token in/out: {t_in}/{t_out})")

            if i + args.ukuran_batch < len(daftar_situs) and args.jeda_detik > 0:
                time.sleep(args.jeda_detik)

    print(f"\nSelesai! {total_tersimpan} hasil klasifikasi tersimpan ke: {path_out}")


if __name__ == "__main__":
    main()
