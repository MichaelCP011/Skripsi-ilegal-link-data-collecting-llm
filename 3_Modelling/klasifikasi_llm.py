r"""
Program Stasiun 3 (Modelling - Klasifikasi Situs Web Berbasis LLM Gemini API):
1. Membaca data situs unik dari Data Warehouse (`fakta_crawl_situs`) atau
   Data Mart bersih (`mart_situs_siap_model`) yang belum dianalisis.
2. Mendukung mode `--proporsional` (Proportional Stratified Sampling) agar
   setiap kategori awal menyusut secara merata dalam persentase yang sama.
3. Mengirim beberapa situs sekaligus dalam satu batch (hemat kuota Free Tier
   500 RPD & 15 RPM) ke Gemini API dengan Structured Output JSON (Pydantic).
4. Menyimpan seluruh hasil JSON secara bertahap (flush per batch) ke file backup
   aman di `4_Hasil\output_json\*.jsonl`.

Contoh menjalankan (1.000 situs proporsional Opsi B dari Data Mart bersih):
  .\.venv\Scripts\python.exe -u 3_Modelling\klasifikasi_llm.py ^
      --sumber-mart --proporsional --batas 1000 --ukuran-batch 10 ^
      --potong-teks 1500 --output 4_Hasil\output_json\hasil_llm_sampel_1000.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from collections import defaultdict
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

INSTRUKSI_SISTEM_V1 = """
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis daftar situs web yang diberikan lalu mengembalikan JSON terstruktur yang ketat.

Aturan klasifikasi penting:
1. Bedakan dengan teliti antara situs PELAKU ilegal vs situs BERITA/EDUKASI/PEMERINTAH yang hanya memberitakan topik ilegal (mis. berita Kompas/Antara tentang judi online atau halaman OJK tentang daftar pinjol ilegal adalah `legal_aman`, BUKAN `judi_online` atau `pinjol_ilegal`).
2. Bedakan pinjaman online resmi/berizin OJK (`legal_aman`) vs pinjaman online ilegal (`pinjol_ilegal`).
3. Jika konten halaman kosong/hanya halaman error/parkir/WAF tanpa informasi cukup untuk menentukan legalitas pasti, gunakan `kode_kategori: "parkir_mati"` dan `status_legalitas: "tidak_pasti"`, KECUALI domain tersebut sangat jelas merupakan situs resmi dikenal luas (mis. domain `.go.id` / `.ac.id` resmi yang terverifikasi SSL valid, tetap perhatikan keterbatasan konten pada `indikator_terdeteksi` dan `tingkat_keyakinan`).
4. Pastikan setiap `id_situs` pada input muncul tepat satu kali pada output `hasil`.
5. Semua `ringkasan_analisis` dan `indikator_terdeteksi` ditulis dalam Bahasa Indonesia yang ringkas dan jelas.
""".strip()

INSTRUKSI_SISTEM_V2 = """
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis daftar situs web yang diberikan (baik berbahasa Indonesia maupun bahasa asing) lalu mengembalikan keluaran JSON terstruktur yang ketat sesuai definisi operasional berikut.

DEFINISI OPERASIONAL 9 KATEGORI:
1. `judi_online` (status baku: `ilegal` / `tidak_aman`):
   Situs yang secara aktif menawarkan, mempromosikan, atau menjadi agen/mirror perjudian daring (slot, togel, kasino daring, taruhan olahraga/bola, poker/domino uang asli, sabung ayam), termasuk situs judi berbahasa asing (mis. casino, betting, sportsbook, wager, free spins, bonus deposit, RTP live, maxwin, link alternatif, deposit pulsa/QRIS/e-wallet), serta domain biasa yang disusupi halaman promosi perjudian.
2. `pinjol_ilegal` (status baku: `ilegal` / `tidak_aman`):
   Penawaran pinjaman dana cepat tanpa izin resmi OJK dengan ciri klaim cair instan tanpa KTP/tanpa verifikasi wajah/tanpa pemeriksaan kredit, bunga atau tenor tidak transparan, distribusi berkas APK pinjaman di luar toko aplikasi resmi, maupun layanan jasa joki gagal bayar (galbay) dan pencairan limit (gestun) ilegal.
3. `phishing_scam` (status baku: `ilegal` / `tidak_aman`):
   Situs peniruan (impersonation) halaman login bank, dompet digital, media sosial, layanan global, atau instansi pemerintah untuk mencuri kredensial/PIN/OTP (termasuk typosquatting domain, penyalahgunaan subdomain hosting gratis untuk meniru merek, atau halaman login pada alamat IP mentah), halaman peringatan eksplisit "Suspected Phishing", penipuan undian/hadiah/bansos palsu, lowongan kerja tugas berbayar, serta penawaran investasi bodong, robot/AI trading keuntungan pasti, atau skema ponzi.
4. `bajakan` (status baku: `ilegal` / `tidak_aman`):
   Situs penyedia penayangan (streaming) atau pengunduhan film, drama, anime, olahraga, musik MP3, buku digital berhak cipta tanpa lisensi, maupun distribusi perangkat lunak crack, aktivator/serial key bajakan, atau mod APK tidak resmi.
5. `malware` (status baku: `ilegal` / `tidak_aman`):
   Situs penyebar perangkat lunak berbahaya, trojan, ransomware, skrip injeksi, atau tautan pengunduhan berkas eksekusi berbahaya (APK/EXE/arsip mencurigakan) yang secara langsung bertujuan merusak sistem atau mengambil alih perangkat pengguna.
6. `pornografi` (status baku: `ilegal` / `tidak_aman`):
   Situs web yang secara eksplisit menyediakan, menayangkan, atau menyebarluaskan gambar, video, teks, atau layanan konten dewasa/pornografi.
7. `legal_aman` (status baku: `legal` / `aman`):
   Situs resmi pemerintah, perguruan tinggi, media massa/berita, perusahaan, toko/perdagangan elektronik sah, layanan jasa/perhotelan/properti sah, perbankan, penyelenggara fintech lending resmi berizin OJK atau asosiasi resmi keuangan digital, dokumentasi teknologi/pengembang, serta artikel berita atau edukasi yang sekadar mengulas isu kejahatan siber.
8. `parkir_mati` (status baku: `tidak_pasti` / `mencurigakan` atau `aman`):
   Halaman parkir domain (domain for sale/parked), pemberitahuan akun ditangguhkan (Account Suspended), halaman galat server/HTTP (403, 404, 500, 502, 503), hadangan WAF/Cloudflare anti-bot biasa (bukan peringatan Suspected Phishing), atau halaman kosong/minim informasi yang tidak cukup untuk memastikan legalitas.
9. `lainnya` (status baku: `tidak_pasti` / `aman` atau `mencurigakan`):
   Situs web aktif yang memuat konten nyata, namun topiknya tidak termasuk secara tegas ke dalam delapan kategori di atas atau berada pada wilayah abu-abu yang memerlukan peninjauan lanjutan.

ATURAN KEPUTUSAN WAJIB (R1-R5):
- R1 (Pelaku Ilegal vs Pemberitaan/Edukasi): Bedakan secara tegas antara situs PELAKU aktivitas ilegal dan situs berita, pemerintah, kampus, atau blog edukasi yang sekadar memberitakan/mengulas topik judi online, pinjol ilegal, phishing, atau tips aman klaim promo (wajib dilabeli `legal_aman`).
- R2 (Fintech Berizin OJK vs Pinjol Ilegal): Tetapkan `pinjol_ilegal` hanya jika terdapat indikasi kuat pinjaman ilegal tanpa izin OJK, APK tak resmi, atau jasa galbay/gestun; lembaga keuangan atau fintech resmi berizin OJK adalah `legal_aman`.
- R3 (Bukti Minimum Anti-Halusinasi): Apabila konten kosong, parkir domain, galat HTTP, Account Suspended, atau hadangan bot/WAF biasa tanpa bukti aktivitas ilegal yang tegas, dilarang menebak kategori ilegal — tetapkan `parkir_mati` dengan `status_legalitas: "tidak_pasti"`. Pengecualian berlaku bila halaman menampilkan peringatan eksplisit "Suspected Phishing" (`phishing_scam`), URL/domain secara terang-terangan meniru merek untuk phishing (`phishing_scam`), atau domain instansi resmi yang jelas terverifikasi (mis. `.go.id`/`.ac.id` dengan SSL valid, tetap turunkan `tingkat_keyakinan`).
- R4 (Penilaian Multi-Sinyal): Timbang secara serentak struktur URL, domain/subdomain/TLD, alamat IP mentah, status HTTP, validitas dan penerbit SSL, jumlah redirect, judul, deskripsi meta, dan potongan teks isi (termasuk pemahaman konteks bahasa asing). Tuliskan 1-5 bukti konkret pada `indikator_terdeteksi` serta penalaran ringkas 1-2 kalimat dalam Bahasa Indonesia pada `ringkasan_analisis`.
- R5 (Kelengkapan Batch): Pastikan setiap `id_situs` pada data input muncul tepat satu kali pada keluaran `hasil`.
""".strip()

INSTRUKSI_SISTEM = INSTRUKSI_SISTEM_V2


def pilih_instruksi_sistem(versi_prompt: str) -> str:
    """Memilih blok instruksi sistem berdasarkan versi prompt (v1 baseline vs v2 aturan BAB III)."""
    if (versi_prompt or "").lower().startswith("v1"):
        return INSTRUKSI_SISTEM_V1
    return INSTRUKSI_SISTEM_V2


def buat_koneksi_db() -> psycopg.Connection:
    load_dotenv(DIR_ROOT / ".env")
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5433")),
        dbname=os.getenv("DB_NAME", "skripsi_warehouse"),
        user=os.getenv("DB_USER", "skripsi_admin"),
        password=os.getenv("DB_PASSWORD", "skripsi_rahasia_2026"),
    )


def hitung_alokasi_proporsional(stok_per_kat: dict[str, int], target: int) -> dict[str, int]:
    """Menghitung jatah sampel per kategori menggunakan metode proporsional (Largest Remainder)."""
    total_stok = sum(stok_per_kat.values())
    if total_stok <= target:
        return dict(stok_per_kat)

    kuota_mentah = {k: (v * target) / total_stok for k, v in stok_per_kat.items()}
    alokasi = {k: int(val) for k, val in kuota_mentah.items()}

    # Pastikan kategori kecil yang tersedia minimal mendapat 1 sampel jika target mencukupi
    for k, stok in stok_per_kat.items():
        if stok > 0 and alokasi[k] == 0 and sum(alokasi.values()) < target:
            alokasi[k] = 1

    # Sesuaikan selisih pembulatan agar total tepat sama dengan target
    selisih = target - sum(alokasi.values())
    if selisih > 0:
        urut_sisa = sorted(
            stok_per_kat.keys(),
            key=lambda k: (kuota_mentah[k] - int(kuota_mentah[k]), stok_per_kat[k]),
            reverse=True,
        )
        for k in urut_sisa:
            if selisih <= 0:
                break
            if alokasi[k] < stok_per_kat[k]:
                alokasi[k] += 1
                selisih -= 1
    elif selisih < 0:
        urut_kurang = sorted(stok_per_kat.keys(), key=lambda k: alokasi[k], reverse=True)
        for k in urut_kurang:
            if selisih >= 0:
                break
            if alokasi[k] > 1:
                alokasi[k] -= 1
                selisih += 1

    return alokasi


def ambil_situs_dari_mart(
    conn: psycopg.Connection,
    nama_model: str,
    versi_prompt: str,
    batas: int,
    proporsional: bool,
    seed: int,
    kecualikan: set[str],
    sudah_di_file: set[int],
) -> list[dict]:
    """Mengambil situs bersih unik dari `mart_situs_siap_model` yang belum dianalisis."""
    sql_kandidat = """
        SELECT m.id_situs, m.kategori_awal
        FROM mart_situs_siap_model m
        LEFT JOIN fakta_hasil_analisis_llm a
            ON a.id_situs = m.id_situs
           AND a.id_konten IS NOT DISTINCT FROM m.id_konten
           AND a.nama_model = %s
           AND a.versi_prompt = %s
        WHERE m.adalah_konten_unik = TRUE
          AND a.id_analisis IS NULL
        ORDER BY m.id_situs ASC
    """
    per_kat: dict[str, list[int]] = defaultdict(list)
    with conn.cursor() as cur:
        cur.execute(sql_kandidat, (nama_model, versi_prompt))
        for id_situs, kat in cur.fetchall():
            if kat in kecualikan or id_situs in sudah_di_file:
                continue
            per_kat[kat].append(int(id_situs))

    if not per_kat:
        return []

    rng = random.Random(seed)
    id_terpilih: list[int] = []

    if proporsional:
        stok_per_kat = {k: len(v) for k, v in per_kat.items()}
        alokasi = hitung_alokasi_proporsional(stok_per_kat, batas)
        print("=== ALOKASI SAMPEL PROPORSIONAL (STRATIFIED RANDOM SAMPLING) ===")
        for k in sorted(alokasi.keys(), key=lambda x: stok_per_kat[x], reverse=True):
            n = alokasi[k]
            stok = stok_per_kat[k]
            pct = (n / stok * 100.0) if stok else 0.0
            print(f"  - {k:18s}: ambil {n:4d} dari {stok:6,} ({pct:5.2f}%) | sisa {stok - n:6,}")
            if n > 0:
                id_terpilih.extend(rng.sample(per_kat[k], n))
        # Acak urutan antar kategori agar setiap batch berisi campuran kategori yang sehat
        rng.shuffle(id_terpilih)
    else:
        semua_id = [i for ids in per_kat.values() for i in ids]
        semua_id.sort()
        id_terpilih = semua_id[:batas]

    if not id_terpilih:
        return []

    sql_detail = """
        SELECT
            m.id_situs,
            m.id_konten,
            m.domain,
            m.url_kanonikal,
            m.tld,
            m.ssl_valid,
            m.ssl_issuer,
            m.adalah_shortener,
            m.status_http,
            m.jumlah_redirect,
            '[]'::jsonb AS rantai_redirect,
            'sukses' AS status_crawl,
            m.judul,
            m.deskripsi_meta,
            m.teks_bersih,
            m.bahasa,
            m.jumlah_kata
        FROM mart_situs_siap_model m
        WHERE m.id_situs = ANY(%s)
    """
    kolom = [
        "id_situs", "id_konten", "domain", "url_kanonikal", "tld",
        "ssl_valid", "ssl_issuer", "adalah_shortener", "status_http",
        "jumlah_redirect", "rantai_redirect", "status_crawl",
        "judul", "deskripsi_meta", "teks_bersih", "bahasa", "jumlah_kata",
    ]
    with conn.cursor() as cur:
        cur.execute(sql_detail, (id_terpilih,))
        peta_baris = {int(row[0]): dict(zip(kolom, row)) for row in cur.fetchall()}

    return [peta_baris[i] for i in id_terpilih if i in peta_baris]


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


def bentuk_payload_situs(item: dict, sertakan_metadata: bool, potong_teks: int) -> dict:
    """Merangkum data situs secara hemat token sebelum dikirim ke Gemini API."""
    teks = (item.get("teks_bersih") or "")[:potong_teks]
    data = {
        "id_situs": item["id_situs"],
        "judul": (item.get("judul") or "")[:250],
        "deskripsi_meta": (item.get("deskripsi_meta") or "")[:300],
        "potongan_teks": teks,
        "status_crawl": item.get("status_crawl") or "",
    }
    if sertakan_metadata:
        data["metadata_teknis"] = {
            "domain": item.get("domain") or "",
            "url_kanonikal": (item.get("url_kanonikal") or "")[:300],
            "tld": item.get("tld") or "",
            "status_http": item.get("status_http"),
            "ssl_valid": item.get("ssl_valid"),
            "ssl_issuer": (item.get("ssl_issuer") or "")[:120],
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
    potong_teks: int,
    maks_coba: int = 4,
    instruksi_sistem: str | None = None,
) -> tuple[BatchHasilAnalisis, int, int | None, int | None]:
    payload_list = [bentuk_payload_situs(x, sertakan_metadata, potong_teks) for x in batch_items]
    prompt = (
        "Analisis seluruh situs web berikut dan kembalikan hasil klasifikasi JSON sesuai skema. "
        "Setiap id_situs harus muncul tepat sekali:\n\n"
        + json.dumps(payload_list, ensure_ascii=False)
    )
    sys_prompt = instruksi_sistem if instruksi_sistem is not None else INSTRUKSI_SISTEM

    for percobaan in range(1, maks_coba + 1):
        mulai = time.perf_counter()
        try:
            interaction = client.interactions.create(
                model=nama_model,
                system_instruction=sys_prompt,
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
            if percobaan < maks_coba:
                jeda = 12 * percobaan if ("429" in pesan or "RESOURCE_EXHAUSTED" in pesan) else 5 * percobaan
                print(
                    f"  [Peringatan] Percobaan {percobaan}/{maks_coba} gagal ({pesan[:140]}). "
                    f"Mengulang dalam {jeda}s..."
                )
                time.sleep(jeda)
                continue
            raise

    raise RuntimeError("Gagal memproses batch setelah batas percobaan.")


def baca_id_sudah_tersimpan(path_out: Path) -> set[int]:
    """Jika file output sudah ada pada mode lanjutkan, baca id_situs yang sudah selesai."""
    hasil: set[int] = set()
    if not path_out.exists():
        return hasil
    with path_out.open("r", encoding="utf-8") as f:
        for baris in f:
            baris = baris.strip()
            if not baris:
                continue
            try:
                rek = json.loads(baris)
                if "id_situs" in rek:
                    hasil.add(int(rek["id_situs"]))
            except json.JSONDecodeError:
                continue
    return hasil


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Klasifikasi situs web dari PostgreSQL Data Warehouse menggunakan Gemini API (Structured JSON)."
    )
    parser.add_argument("--batas", type=int, default=20, help="Jumlah maksimum situs yang dianalisis pada sesi ini")
    parser.add_argument("--ukuran-batch", type=int, default=10, help="Jumlah situs per 1 panggilan API (hemat RPD)")
    parser.add_argument("--potong-teks", type=int, default=1500, help="Batas karakter teks bersih per situs (default: 1500)")
    parser.add_argument("--jeda-detik", type=float, default=4.5, help="Jeda antar panggilan API (4.5s aman untuk 15 RPM)")
    parser.add_argument("--model", type=str, default=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), help="Model ID Gemini")
    parser.add_argument("--versi-prompt", type=str, default="v2_lengkap", help="Label versi prompt (v1_* baseline atau v2_* aturan BAB III)")
    parser.add_argument("--tanpa-metadata", action="store_true", help="Mode uji banding BAB 4: kirim teks konten saja tanpa metadata URL/SSL")
    parser.add_argument("--sumber-mart", action="store_true", help="Ambil situs bersih unik dari tabel mart_situs_siap_model")
    parser.add_argument("--proporsional", action="store_true", help="Gunakan Proportional Stratified Sampling per kategori awal")
    parser.add_argument("--seed", type=int, default=42, help="Random seed agar pengambilan sampel bisa direproduksi")
    parser.add_argument("--kecualikan", type=str, default="", help="Daftar kategori awal dipisah koma yang dikecualikan")
    parser.add_argument("--lanjutkan", action="store_true", help="Append ke file output yang sudah ada dan lewati id_situs yang sudah selesai")
    parser.add_argument("--output", type=str, default="", help="Path file JSONL output (default: 4_Hasil/output_json/hasil_llm_<waktu>.jsonl)")
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY belum diisi di file D:\\SKRIPSI\\.env")

    versi_prompt = args.versi_prompt
    if args.tanpa_metadata and versi_prompt in ("v1_lengkap", "v2_lengkap"):
        versi_prompt = f"{versi_prompt.split('_')[0]}_tanpa_metadata"
    sys_prompt_aktif = pilih_instruksi_sistem(versi_prompt)

    folder_out = DIR_ROOT / "4_Hasil" / "output_json"
    folder_out.mkdir(parents=True, exist_ok=True)
    path_out = Path(args.output) if args.output else (
        folder_out / f"hasil_llm_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl"
    )

    kecualikan = {k.strip() for k in args.kecualikan.split(",") if k.strip()}
    sudah_di_file = baca_id_sudah_tersimpan(path_out) if args.lanjutkan else set()
    sisa_target = max(0, args.batas - len(sudah_di_file))

    if sisa_target == 0:
        print(f"File {path_out} sudah memuat {len(sudah_di_file)} situs (mencapai target {args.batas}).")
        return

    with buat_koneksi_db() as conn:
        if args.sumber_mart:
            daftar_situs = ambil_situs_dari_mart(
                conn=conn,
                nama_model=args.model,
                versi_prompt=versi_prompt,
                batas=sisa_target,
                proporsional=args.proporsional,
                seed=args.seed,
                kecualikan=kecualikan,
                sudah_di_file=sudah_di_file,
            )
        else:
            daftar_situs = ambil_situs_belum_dianalisis(conn, args.model, versi_prompt, sisa_target)

    if not daftar_situs:
        print(f"Semua situs kandidat sudah dianalisis untuk model='{args.model}' prompt='{versi_prompt}'.")
        return

    total_batch = (len(daftar_situs) + args.ukuran_batch - 1) // args.ukuran_batch
    print("\n=== KLASIFIKASI SITUS VIA GEMINI API ===")
    print(f"Model         : {args.model}")
    print(f"Sumber Data   : {'mart_situs_siap_model (unik SHA-256)' if args.sumber_mart else 'fakta_crawl_situs'}")
    print(f"Versi Prompt  : {versi_prompt} (metadata={'TIDAK' if args.tanpa_metadata else 'YA'})")
    print(f"Jumlah Situs  : {len(daftar_situs)} ({total_batch} batch x {args.ukuran_batch} situs)")
    print(f"Potong Teks   : {args.potong_teks} karakter/situs")
    print(f"File Output   : {path_out}\n")

    client = genai.Client(api_key=api_key)
    peta_konten = {item["id_situs"]: item["id_konten"] for item in daftar_situs}
    peta_domain = {item["id_situs"]: item["domain"] for item in daftar_situs}

    total_tersimpan = 0
    total_batch_gagal = 0
    mulai_sesi = time.perf_counter()
    mode_buka = "a" if args.lanjutkan else "w"

    with path_out.open(mode_buka, encoding="utf-8") as fout:
        for i in range(0, len(daftar_situs), args.ukuran_batch):
            batch = daftar_situs[i : i + args.ukuran_batch]
            nomor_batch = (i // args.ukuran_batch) + 1
            id_valid_batch = {item["id_situs"] for item in batch}
            print(f"[Batch {nomor_batch}/{total_batch}] Mengirim {len(batch)} situs ke {args.model}...")

            try:
                hasil_batch, latensi_ms, t_in, t_out = analisis_satu_batch(
                    client=client,
                    nama_model=args.model,
                    batch_items=batch,
                    sertakan_metadata=not args.tanpa_metadata,
                    potong_teks=args.potong_teks,
                    instruksi_sistem=sys_prompt_aktif,
                )
            except Exception as err:  # noqa: BLE001
                total_batch_gagal += 1
                print(f"  [GAGAL BATCH {nomor_batch}] Dilewati setelah 4 percobaan: {str(err)[:180]}")
                if i + args.ukuran_batch < len(daftar_situs):
                    time.sleep(10)
                continue

            waktu_skrg = datetime.now(timezone.utc).isoformat()
            bagi_in = (t_in // len(batch)) if t_in is not None and len(batch) > 0 else None
            bagi_out = (t_out // len(batch)) if t_out is not None and len(batch) > 0 else None

            tercatat_batch: set[int] = set()
            ringkas_kat: dict[str, int] = defaultdict(int)
            for item_hasil in hasil_batch.hasil:
                if item_hasil.id_situs not in id_valid_batch or item_hasil.id_situs in tercatat_batch:
                    continue
                tercatat_batch.add(item_hasil.id_situs)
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
                ringkas_kat[item_hasil.kode_kategori] += 1

            fout.flush()
            kat_str = ", ".join(f"{k}:{v}" for k, v in sorted(ringkas_kat.items()))
            print(
                f"  -> OK {len(tercatat_batch)}/{len(batch)} situs | {latensi_ms} ms | "
                f"in/out={t_in}/{t_out} | total={total_tersimpan} | [{kat_str}]"
            )

            if i + args.ukuran_batch < len(daftar_situs) and args.jeda_detik > 0:
                time.sleep(args.jeda_detik)

    durasi = int(time.perf_counter() - mulai_sesi)
    print(
        f"\nSelesai dalam {durasi}s! {total_tersimpan} hasil klasifikasi tersimpan ke: {path_out} "
        f"(batch gagal: {total_batch_gagal})"
    )


if __name__ == "__main__":
    main()
