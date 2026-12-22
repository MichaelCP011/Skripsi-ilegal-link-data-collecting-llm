r"""
Program Evaluasi Kuantitatif Multi-Kelas LLM terhadap Gold Standard (N = 250) — BAB IV Skripsi:
1. Menjalankan inferensi terstruktur (Structured Output JSON Pydantic, T = 0.1) pada 250 situs
   Gold Standard (`tabel_evaluasi_gold`) untuk 4 konfigurasi eksperimen:
   - A (Utama)     : gemini-3.5-flash-lite | v2_lengkap        (URL + Metadata + Konten + Aturan BAB III R1-R5)
   - B (Ablasi)    : gemini-3.5-flash-lite | v2_tanpa_metadata (Konten Saja tanpa URL/Metadata)
   - C (Pembanding): gemini-3.1-flash-lite | v2_lengkap        (Varian Model Generasi Sebelumnya)
   - D (Baseline)  : gemini-3.5-flash-lite | v1_baseline       (Prompt Awal Sebelum Kodifikasi Aturan BAB III)
2. Menyimpan seluruh cadangan JSONL ke `4_Hasil\output_json\eval_gold_*.jsonl` dan memuatnya
   secara bersih ke tabel `fakta_hasil_analisis_llm` di PostgreSQL.
3. Menghitung metrik evaluasi resmi Persamaan (3.9)-(3.13) BAB III:
   - Level 1: 9 Kategori Spesifik (Confusion Matrix 9x9, Precision, Recall, F1, Macro-F1, Weighted-F1, Accuracy)
   - Level 2: 3 Status Legalitas (`ilegal`, `legal`, `tidak_pasti`)
   - Level 3: Deteksi Biner Ilegal vs Non-Ilegal (Sensitivity/Recall, Specificity, Precision, F1-Ilegal)
   - Uji Signifikansi Statistik McNemar (Exact Binomial & Continuity-Corrected Chi-Square)
   - Error Analysis mendalam (termasuk identifikasi situs *compromised* bertanda VirusTotal vs statis)
4. Menghasilkan 4 gambar grafik 300 DPI siap BAB IV di `Draft_Skripsi\Gambar\`:
   - `gambar_4_1_confusion_matrix_9kelas.png`
   - `gambar_4_2_perbandingan_eksperimen.png`
   - `gambar_4_3_metrik_per_kategori.png`
   - `gambar_4_4_analisis_ablasi_dan_error.png`

Cara menjalankan:
  .\.venv\Scripts\python.exe -u 3_Modelling\evaluasi_model.py
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import psycopg
from dotenv import load_dotenv
from google import genai
from psycopg.types.json import Jsonb

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from klasifikasi_llm import (  # noqa: E402
    analisis_satu_batch,
    buat_koneksi_db,
    pilih_instruksi_sistem,
)

URUTAN_9_KATEGORI = [
    "judi_online",
    "pinjol_ilegal",
    "phishing_scam",
    "bajakan",
    "malware",
    "pornografi",
    "legal_aman",
    "parkir_mati",
    "lainnya",
]

LABEL_RINGKAS_9 = {
    "judi_online": "Judi Online",
    "pinjol_ilegal": "Pinjol Ilegal",
    "phishing_scam": "Phishing/Scam",
    "bajakan": "Bajakan",
    "malware": "Malware",
    "pornografi": "Pornografi",
    "legal_aman": "Legal/Aman",
    "parkir_mati": "Parkir/Mati",
    "lainnya": "Lainnya",
}

LEGALITAS_BAKU_KATEGORI = {
    "judi_online": "ilegal",
    "pinjol_ilegal": "ilegal",
    "phishing_scam": "ilegal",
    "bajakan": "ilegal",
    "malware": "ilegal",
    "pornografi": "ilegal",
    "legal_aman": "legal",
    "parkir_mati": "tidak_pasti",
    "lainnya": "tidak_pasti",
}

URUTAN_3_LEGALITAS = ["ilegal", "legal", "tidak_pasti"]

NAMA_HARI_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

EKSPERIMEN_DEFAULT = [
    {
        "kode": "A_utama",
        "label_pendek": "3.5-Flash-Lite\n(v2 Lengkap)",
        "nama": "Konfigurasi A — Gemini 3.5 Flash-Lite (v2 Lengkap: URL+Metadata+Konten)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v2_lengkap",
        "sertakan_metadata": True,
    },
    {
        "kode": "B_ablasi",
        "label_pendek": "3.5-Flash-Lite\n(Konten Saja)",
        "nama": "Konfigurasi B — Gemini 3.5 Flash-Lite (v2 Tanpa Metadata / Uji Ablasi)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v2_tanpa_metadata",
        "sertakan_metadata": False,
    },
    {
        "kode": "C_model31",
        "label_pendek": "3.1-Flash-Lite\n(v2 Lengkap)",
        "nama": "Konfigurasi C — Gemini 3.1 Flash-Lite (v2 Lengkap: Pembanding Model)",
        "model": "gemini-3.1-flash-lite",
        "versi_prompt": "v2_lengkap",
        "sertakan_metadata": True,
    },
    {
        "kode": "D_baseline",
        "label_pendek": "3.5-Flash-Lite\n(v1 Baseline)",
        "nama": "Konfigurasi D — Gemini 3.5 Flash-Lite (v1 Baseline Prompt Sederhana)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v1_baseline",
        "sertakan_metadata": True,
    },
]


def ambil_dataset_gold(conn: psycopg.Connection) -> list[dict]:
    """Mengambil seluruh 250 situs Gold Standard beserta fitur teknis & bukti triangulasi (hanya untuk audit)."""
    sql = """
        SELECT
            q.urutan_uji,
            g.id_situs,
            fc.id_konten,
            s.domain,
            s.url_kanonikal,
            s.tld,
            s.ssl_valid,
            s.ssl_issuer,
            s.adalah_shortener,
            fc.status_http,
            fc.jumlah_redirect,
            COALESCE(fc.rantai_redirect, '[]'::jsonb) AS rantai_redirect,
            COALESCE(fc.status_crawl, '') AS status_crawl,
            COALESCE(k.judul, '') AS judul,
            COALESCE(k.deskripsi_meta, '') AS deskripsi_meta,
            COALESCE(k.teks_bersih, '') AS teks_bersih,
            COALESCE(k.bahasa, '') AS bahasa,
            COALESCE(k.jumlah_kata, 0) AS jumlah_kata,
            dk.kode_kategori AS gold_kategori,
            dk.status_legalitas_default AS gold_legalitas_baku,
            g.status_legalitas_sebenarnya AS gold_legalitas_mentah,
            g.status_keamanan_sebenarnya AS gold_keamanan_mentah,
            g.sumber_verifikasi,
            COALESCE(b.vt_malicious, 0) AS vt_malicious,
            COALESCE(b.vt_suspicious, 0) AS vt_suspicious,
            COALESCE(b.vt_sumber, '') AS vt_sumber,
            COALESCE(b.vt_kategori, '[]'::jsonb) AS vt_kategori
        FROM tabel_evaluasi_gold g
        JOIN antrean_sampel_gold q ON q.id_situs = g.id_situs
        JOIN dim_situs s ON s.id_situs = g.id_situs
        JOIN dim_kategori dk ON dk.id_kategori = g.id_kategori_sebenarnya
        LEFT JOIN LATERAL (
            SELECT id_konten, status_http, jumlah_redirect, rantai_redirect, status_crawl
            FROM fakta_crawl_situs
            WHERE id_situs = g.id_situs
            ORDER BY CASE WHEN status_crawl = 'sukses' THEN 0 ELSE 1 END, waktu_crawl DESC
            LIMIT 1
        ) fc ON TRUE
        LEFT JOIN dim_konten k ON k.id_konten = fc.id_konten
        LEFT JOIN bukti_verifikasi_gold b ON b.id_situs = g.id_situs
        ORDER BY q.urutan_uji ASC
    """
    kolom = [
        "urutan_uji", "id_situs", "id_konten", "domain", "url_kanonikal", "tld",
        "ssl_valid", "ssl_issuer", "adalah_shortener", "status_http",
        "jumlah_redirect", "rantai_redirect", "status_crawl",
        "judul", "deskripsi_meta", "teks_bersih", "bahasa", "jumlah_kata",
        "gold_kategori", "gold_legalitas_baku", "gold_legalitas_mentah",
        "gold_keamanan_mentah", "sumber_verifikasi",
        "vt_malicious", "vt_suspicious", "vt_sumber", "vt_kategori",
    ]
    with conn.cursor() as cur:
        cur.execute(sql)
        return [dict(zip(kolom, row)) for row in cur.fetchall()]


def path_jsonl_eksperimen(exp: dict) -> Path:
    folder = DIR_ROOT / "4_Hasil" / "output_json"
    folder.mkdir(parents=True, exist_ok=True)
    aman_model = exp["model"].replace("/", "_").replace(":", "_")
    return folder / f"eval_gold_{aman_model}_{exp['versi_prompt']}.jsonl"


def baca_jsonl_eksperimen(path_file: Path) -> dict[int, dict]:
    hasil: dict[int, dict] = {}
    if not path_file.exists():
        return hasil
    with path_file.open("r", encoding="utf-8") as f:
        for baris in f:
            baris = baris.strip()
            if not baris:
                continue
            try:
                rek = json.loads(baris)
                if "id_situs" in rek:
                    hasil[int(rek["id_situs"])] = rek
            except json.JSONDecodeError:
                continue
    return hasil


def simpan_hasil_eval_ke_db(conn: psycopg.Connection, exp: dict, peta_hasil: dict[int, dict]) -> int:
    """Menyimpan hasil evaluasi ke `fakta_hasil_analisis_llm` secara bersih (tanpa duplikasi NULL id_konten)."""
    with conn.cursor() as cur:
        cur.execute("SELECT kode_kategori, id_kategori FROM dim_kategori")
        peta_kat = {kode: int(idk) for kode, idk in cur.fetchall()}
    id_lainnya = peta_kat.get("lainnya", 9)

    ids = list(peta_hasil.keys())
    if not ids:
        return 0

    tersimpan = 0
    with conn.cursor() as cur:
        # Hapus baris lama untuk pasangan (id_situs, nama_model, versi_prompt) ini agar aman untuk id_konten NULL
        cur.execute(
            """
            DELETE FROM fakta_hasil_analisis_llm
            WHERE id_situs = ANY(%s)
              AND nama_model = %s
              AND versi_prompt = %s
            """,
            (ids, exp["model"], exp["versi_prompt"]),
        )
        for id_situs, rek in peta_hasil.items():
            hj = rek.get("hasil_json") or {}
            waktu_str = rek.get("dianalisis_pada")
            dt = (
                datetime.fromisoformat(waktu_str.replace("Z", "+00:00"))
                if waktu_str
                else datetime.now(timezone.utc)
            )
            tgl = dt.date()
            id_waktu = int(tgl.strftime("%Y%m%d"))
            cur.execute(
                """
                INSERT INTO dim_waktu (id_waktu, tanggal, tahun, bulan, hari, kuartal, nama_hari)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id_waktu) DO NOTHING
                """,
                (id_waktu, tgl, tgl.year, tgl.month, tgl.day, (tgl.month - 1) // 3 + 1, NAMA_HARI_ID[tgl.weekday()]),
            )
            kode_kat = hj.get("kode_kategori", "lainnya")
            cur.execute(
                """
                INSERT INTO fakta_hasil_analisis_llm (
                    id_situs, id_konten, id_kategori, id_waktu,
                    nama_model, versi_prompt,
                    status_legalitas, status_keamanan, skor_risiko, tingkat_keyakinan,
                    nama_brand, indikator_terdeteksi, ringkasan_analisis,
                    output_json_lengkap, latensi_ms, token_input, token_output, dianalisis_pada
                ) VALUES (
                    %s, %s, %s, %s,
                    %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                """,
                (
                    int(id_situs),
                    rek.get("id_konten"),
                    peta_kat.get(kode_kat, id_lainnya),
                    id_waktu,
                    exp["model"],
                    exp["versi_prompt"],
                    hj.get("status_legalitas", "tidak_pasti"),
                    hj.get("status_keamanan", "mencurigakan"),
                    max(0, min(100, int(hj.get("skor_risiko", 0)))),
                    max(0.0, min(1.0, float(hj.get("tingkat_keyakinan", 0.5)))),
                    (hj.get("nama_brand") or "")[:255] or None,
                    Jsonb(hj.get("indikator_terdeteksi") or []),
                    hj.get("ringkasan_analisis") or "",
                    Jsonb(hj),
                    rek.get("latensi_ms"),
                    rek.get("token_input"),
                    rek.get("token_output"),
                    dt,
                ),
            )
            tersimpan += 1
    conn.commit()
    return tersimpan


def jalankan_inferensi_eksperimen(
    client: genai.Client,
    exp: dict,
    gold_items: list[dict],
    ukuran_batch: int,
    potong_teks: int,
    jeda_detik: float,
    paksa_ulang: bool,
) -> tuple[dict[int, dict], dict]:
    """Menjalankan inferensi terstruktur (resume-safe) pada seluruh 250 situs Gold Standard."""
    path_out = path_jsonl_eksperimen(exp)
    if paksa_ulang and path_out.exists():
        path_out.unlink()

    peta_hasil = baca_jsonl_eksperimen(path_out)
    sisa_items = [x for x in gold_items if int(x["id_situs"]) not in peta_hasil]
    sys_prompt = pilih_instruksi_sistem(exp["versi_prompt"])

    meta_run = {
        "batch_dikirim": 0,
        "batch_valid_json": 0,
        "item_hilang_putaran_awal": 0,
        "putaran_susulan": 0,
    }

    if not sisa_items:
        print(f"[{exp['kode']}] Sudah lengkap {len(peta_hasil)}/{len(gold_items)} di {path_out.name} (melewati panggilan API).")
        return peta_hasil, meta_run

    print(f"\n==================================================================")
    print(f"MENJALANKAN {exp['nama']}")
    print(f"Model={exp['model']} | Prompt={exp['versi_prompt']} | Metadata={exp['sertakan_metadata']}")
    print(f"Target tersisa: {len(sisa_items)}/{len(gold_items)} situs | Batch={ukuran_batch} | Jeda={jeda_detik}s")
    print(f"==================================================================")

    total_batch = (len(sisa_items) + ukuran_batch - 1) // ukuran_batch
    mode_file = "a" if path_out.exists() else "w"

    with path_out.open(mode_file, encoding="utf-8") as fout:
        for i in range(0, len(sisa_items), ukuran_batch):
            batch = sisa_items[i : i + ukuran_batch]
            no_batch = (i // ukuran_batch) + 1
            id_valid = {int(x["id_situs"]) for x in batch}
            peta_item = {int(x["id_situs"]): x for x in batch}
            meta_run["batch_dikirim"] += 1

            print(f"  [{exp['kode']} | Batch {no_batch:2d}/{total_batch:2d}] Mengirim {len(batch)} situs...")
            hasil_batch, latensi_ms, t_in, t_out = analisis_satu_batch(
                client=client,
                nama_model=exp["model"],
                batch_items=batch,
                sertakan_metadata=exp["sertakan_metadata"],
                potong_teks=potong_teks,
                instruksi_sistem=sys_prompt,
            )
            meta_run["batch_valid_json"] += 1

            waktu_skrg = datetime.now(timezone.utc).isoformat()
            bagi_in = (t_in // len(batch)) if t_in is not None and len(batch) > 0 else None
            bagi_out = (t_out // len(batch)) if t_out is not None and len(batch) > 0 else None

            tercatat: set[int] = set()
            for item_h in hasil_batch.hasil:
                sid = int(item_h.id_situs)
                if sid not in id_valid or sid in tercatat:
                    continue
                tercatat.add(sid)
                rek = {
                    "id_situs": sid,
                    "id_konten": peta_item[sid]["id_konten"],
                    "domain": peta_item[sid]["domain"],
                    "nama_model": exp["model"],
                    "versi_prompt": exp["versi_prompt"],
                    "latensi_ms": latensi_ms,
                    "token_input": bagi_in,
                    "token_output": bagi_out,
                    "dianalisis_pada": waktu_skrg,
                    "hasil_json": item_h.model_dump(),
                }
                fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
                peta_hasil[sid] = rek
            fout.flush()

            hilang = id_valid - tercatat
            if hilang:
                meta_run["item_hilang_putaran_awal"] += len(hilang)
                print(f"    -> {len(tercatat)}/{len(batch)} valid ({latensi_ms} ms) | {len(hilang)} situs tidak tercetak, akan diambil susulan")
            else:
                print(f"    -> OK {len(tercatat)}/{len(batch)} | {latensi_ms} ms | tok in/out={t_in}/{t_out} | kumulatif={len(peta_hasil)}/{len(gold_items)}")

            if i + ukuran_batch < len(sisa_items) and jeda_detik > 0:
                time.sleep(jeda_detik)

        # Putaran susulan bila ada 1-2 id_situs yang terlewat dari batch
        masih_hilang = [x for x in gold_items if int(x["id_situs"]) not in peta_hasil]
        if masih_hilang:
            meta_run["putaran_susulan"] = len(masih_hilang)
            print(f"  [{exp['kode']}] Menjalankan putaran susulan untuk {len(masih_hilang)} situs terlewat...")
            for j in range(0, len(masih_hilang), min(5, ukuran_batch)):
                sub = masih_hilang[j : j + min(5, ukuran_batch)]
                id_valid = {int(x["id_situs"]) for x in sub}
                peta_item = {int(x["id_situs"]): x for x in sub}
                time.sleep(jeda_detik)
                hasil_sub, latensi_ms, t_in, t_out = analisis_satu_batch(
                    client=client,
                    nama_model=exp["model"],
                    batch_items=sub,
                    sertakan_metadata=exp["sertakan_metadata"],
                    potong_teks=potong_teks,
                    instruksi_sistem=sys_prompt,
                )
                waktu_skrg = datetime.now(timezone.utc).isoformat()
                bagi_in = (t_in // len(sub)) if t_in is not None and len(sub) > 0 else None
                bagi_out = (t_out // len(sub)) if t_out is not None and len(sub) > 0 else None
                for item_h in hasil_sub.hasil:
                    sid = int(item_h.id_situs)
                    if sid not in id_valid or sid in peta_hasil:
                        continue
                    rek = {
                        "id_situs": sid,
                        "id_konten": peta_item[sid]["id_konten"],
                        "domain": peta_item[sid]["domain"],
                        "nama_model": exp["model"],
                        "versi_prompt": exp["versi_prompt"],
                        "latensi_ms": latensi_ms,
                        "token_input": bagi_in,
                        "token_output": bagi_out,
                        "dianalisis_pada": waktu_skrg,
                        "hasil_json": item_h.model_dump(),
                    }
                    fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
                    peta_hasil[sid] = rek
                fout.flush()

    return peta_hasil, meta_run


def hitung_metrik_multikelas(y_true: list[str], y_pred: list[str], daftar_kelas: list[str]) -> dict:
    """Menghitung Confusion Matrix, Accuracy, Precision, Recall, F1 per kelas, Macro-F1, Weighted-F1 (Pers. 3.9-3.13)."""
    n = len(y_true)
    k = len(daftar_kelas)
    idx_map = {c: i for i, c in enumerate(daftar_kelas)}
    cm = np.zeros((k, k), dtype=int)
    for yt, yp in zip(y_true, y_pred):
        if yt in idx_map and yp in idx_map:
            cm[idx_map[yt], idx_map[yp]] += 1

    benar_total = int(np.trace(cm))
    accuracy = benar_total / n if n > 0 else 0.0

    per_kelas: dict[str, dict] = {}
    aktif_f1: list[float] = []
    aktif_p: list[float] = []
    aktif_r: list[float] = []
    weighted_f1_num = 0.0
    weighted_p_num = 0.0
    weighted_r_num = 0.0

    for i, c in enumerate(daftar_kelas):
        tp = int(cm[i, i])
        fn = int(cm[i, :].sum() - tp)
        fp = int(cm[:, i].sum() - tp)
        support = int(cm[i, :].sum())
        pred_total = int(cm[:, i].sum())

        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

        per_kelas[c] = {
            "support": support,
            "prediksi_total": pred_total,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
        }
        if support > 0:
            aktif_p.append(prec)
            aktif_r.append(rec)
            aktif_f1.append(f1)
            weighted_p_num += support * prec
            weighted_r_num += support * rec
            weighted_f1_num += support * f1

    macro_p = sum(aktif_p) / len(aktif_p) if aktif_p else 0.0
    macro_r = sum(aktif_r) / len(aktif_r) if aktif_r else 0.0
    macro_f1 = sum(aktif_f1) / len(aktif_f1) if aktif_f1 else 0.0
    weighted_p = weighted_p_num / n if n > 0 else 0.0
    weighted_r = weighted_r_num / n if n > 0 else 0.0
    weighted_f1 = weighted_f1_num / n if n > 0 else 0.0

    return {
        "n": n,
        "benar": benar_total,
        "accuracy": round(accuracy, 4),
        "macro_precision": round(macro_p, 4),
        "macro_recall": round(macro_r, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_precision": round(weighted_p, 4),
        "weighted_recall": round(weighted_r, 4),
        "weighted_f1": round(weighted_f1, 4),
        "per_kelas": per_kelas,
        "confusion_matrix": cm.tolist(),
        "urutan_kelas": daftar_kelas,
    }


def hitung_metrik_biner_ilegal(y_true_leg: list[str], y_pred_leg: list[str]) -> dict:
    """Menghitung metrik deteksi biner: situs ilegal (positif) vs non-ilegal (legal / tidak_pasti)."""
    tp = fp = fn = tn = 0
    for yt, yp in zip(y_true_leg, y_pred_leg):
        t_pos = yt == "ilegal"
        p_pos = yp == "ilegal"
        if t_pos and p_pos:
            tp += 1
        elif (not t_pos) and p_pos:
            fp += 1
        elif t_pos and (not p_pos):
            fn += 1
        else:
            tn += 1
    n = tp + fp + fn + tn
    acc = (tp + tn) / n if n else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    spec = tn / (tn + fp) if (tn + fp) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": round(acc, 4),
        "precision_ilegal": round(prec, 4),
        "recall_ilegal": round(rec, 4),
        "specificity_non_ilegal": round(spec, 4),
        "f1_ilegal": round(f1, 4),
    }


def uji_mcnemar(benar_a: list[bool], benar_b: list[bool]) -> dict:
    """Uji McNemar berpasangan (exact two-sided binomial p-value + Edwards continuity-corrected chi2)."""
    n11 = n10 = n01 = n00 = 0
    for a, b in zip(benar_a, benar_b):
        if a and b:
            n11 += 1
        elif a and (not b):
            n10 += 1  # A benar, B salah
        elif (not a) and b:
            n01 += 1  # A salah, B benar
        else:
            n00 += 1

    discordant = n10 + n01
    if discordant == 0:
        return {
            "a_benar_b_salah": n10,
            "a_salah_b_benar": n01,
            "keduanya_benar": n11,
            "keduanya_salah": n00,
            "chi2_edwards": 0.0,
            "p_value_exact": 1.0,
            "signifikan_005": False,
        }

    chi2 = ((abs(n10 - n01) - 1.0) ** 2) / discordant if abs(n10 - n01) >= 1 else 0.0
    k_min = min(n10, n01)
    # Two-sided exact binomial test P(X <= k_min | n=discordant, p=0.5) * 2
    tail = sum(math.comb(discordant, k) for k in range(0, k_min + 1)) * (0.5 ** discordant)
    p_exact = min(1.0, 2.0 * tail)
    return {
        "a_benar_b_salah": n10,
        "a_salah_b_benar": n01,
        "keduanya_benar": n11,
        "keduanya_salah": n00,
        "chi2_edwards": round(chi2, 4),
        "p_value_exact": round(p_exact, 5),
        "signifikan_005": p_exact < 0.05,
    }


def klasifikasi_akar_kesalahan(item: dict, pred_kat: str) -> str:
    """Mengelompokkan penyebab kesalahan prediksi model utama untuk error analysis BAB IV."""
    gt = item["gold_kategori"]
    vt_mal = int(item.get("vt_malicious") or 0)
    jkata = int(item.get("jumlah_kata") or 0)
    bhs = (item.get("bahasa") or "").lower()

    if gt in ("phishing_scam", "malware") and pred_kat in ("legal_aman", "lainnya") and vt_mal >= 3:
        return "Situs Terinfeksi/Tersamar (Terdeteksi VirusTotal, Konten Statis Tampak Wajar)"
    if gt == "parkir_mati" or pred_kat == "parkir_mati" or jkata < 20:
        return "Ambiguitas Halaman Parkir, Error HTTP, atau Konten Sangat Minim"
    if {gt, pred_kat} <= {"bajakan", "malware", "phishing_scam"} or {gt, pred_kat} <= {"judi_online", "phishing_scam"}:
        return "Tumpang Tindih Batas Kategori Ilegal (mis. Bajakan/Malware/Phishing/Judi)"
    if gt in ("legal_aman", "pinjol_ilegal", "judi_online", "phishing_scam") and pred_kat in ("legal_aman", "pinjol_ilegal", "judi_online", "phishing_scam"):
        if bhs not in ("", "id"):
            return "Nuansa Konteks Bahasa Asing / Situs Non-Indonesia"
        return "Disambiguasi Pelaku Ilegal vs Edukasi/Fintech Resmi (R1/R2)"
    if gt == "lainnya" or pred_kat == "lainnya":
        return "Wilayah Abu-Abu Kategori Lainnya vs Kategori Spesifik"
    return "Perbedaan Interpretasi Lainnya"


def atur_gaya_akademik_matplotlib() -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif", "Georgia"],
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.8,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "text.color": "#1A1A1A",
        "axes.labelcolor": "#1A1A1A",
        "xtick.color": "#2A2A2A",
        "ytick.color": "#2A2A2A",
    })


def buat_grafik_bab4(ringkasan: dict, daftar_error_utama: list[dict]) -> list[Path]:
    """Menghasilkan 4 gambar 300 DPI rapi, hemat tinta, siap sisip BAB IV ITPLN."""
    atur_gaya_akademik_matplotlib()
    dir_gbr = DIR_ROOT / "Draft_Skripsi" / "Gambar"
    dir_gbr.mkdir(parents=True, exist_ok=True)
    hasil_path: list[Path] = []

    utama = ringkasan["eksperimen"]["A_utama"]
    ablasi = ringkasan["eksperimen"]["B_ablasi"]

    # ------------------------------------------------------------------
    # GAMBAR 4.1: Confusion Matrix 9x9 Model Utama (Counts + Row Recall %)
    # ------------------------------------------------------------------
    cm = np.array(utama["level1_9kategori"]["confusion_matrix"], dtype=int)
    row_sums = cm.sum(axis=1, keepdims=True)
    cm_norm = np.divide(cm, np.where(row_sums == 0, 1, row_sums)) * 100.0
    label_sumbu = [LABEL_RINGKAS_9[k] for k in URUTAN_9_KATEGORI]

    fig, ax = plt.subplots(figsize=(9.2, 7.6), dpi=300)
    im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=100, aspect="auto")

    ax.set_xticks(np.arange(len(label_sumbu)))
    ax.set_yticks(np.arange(len(label_sumbu)))
    ax.set_xticklabels(label_sumbu, rotation=32, ha="right", fontsize=9.5)
    ax.set_yticklabels(
        [f"{lbl} (n={int(row_sums[i, 0])})" for i, lbl in enumerate(label_sumbu)],
        fontsize=9.5,
    )
    ax.set_xlabel("Label Prediksi Model LLM (Gemini 3.5 Flash-Lite, v2 Lengkap)", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.set_ylabel("Label Aktual Gold Standard (N = 250)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_title(
        f"Confusion Matrix 9 Kategori — Model Utama (Accuracy = {utama['level1_9kategori']['accuracy']*100:.2f}%, "
        f"Macro-F1 = {utama['level1_9kategori']['macro_f1']*100:.2f}%)",
        fontsize=11.5, fontweight="bold", pad=12,
    )

    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val = cm[i, j]
            pct = cm_norm[i, j]
            if val == 0:
                ax.text(j, i, "0", ha="center", va="center", fontsize=8.5, color="#B0B0B0")
            else:
                txt_color = "#FFFFFF" if pct >= 55 else "#141413"
                weight = "bold" if i == j else "normal"
                ax.text(j, i, f"{val}\n({pct:.0f}%)", ha="center", va="center", fontsize=8.3, color=txt_color, fontweight=weight)

    # Garis kisi tipis pemisah sel
    ax.set_xticks(np.arange(-0.5, len(label_sumbu), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(label_sumbu), 1), minor=True)
    ax.grid(which="minor", color="#D8D8D8", linestyle="-", linewidth=0.6)
    ax.tick_params(which="minor", bottom=False, left=False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.042, pad=0.03)
    cbar.set_label("Persentase Recall per Baris (%)", fontsize=9.5)
    cbar.ax.tick_params(labelsize=8.5)

    p1 = dir_gbr / "gambar_4_1_confusion_matrix_9kelas.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p1)

    # ------------------------------------------------------------------
    # GAMBAR 4.2: Perbandingan 4 Konfigurasi Eksperimen (Multi-Metrik)
    # ------------------------------------------------------------------
    kodes = [e["kode"] for e in EKSPERIMEN_DEFAULT]
    x_labels = [e["label_pendek"] for e in EKSPERIMEN_DEFAULT]
    m_acc = [ringkasan["eksperimen"][k]["level1_9kategori"]["accuracy"] * 100 for k in kodes]
    m_wf1 = [ringkasan["eksperimen"][k]["level1_9kategori"]["weighted_f1"] * 100 for k in kodes]
    m_mf1 = [ringkasan["eksperimen"][k]["level1_9kategori"]["macro_f1"] * 100 for k in kodes]
    m_bin = [ringkasan["eksperimen"][k]["level3_biner_ilegal"]["f1_ilegal"] * 100 for k in kodes]

    fig, ax = plt.subplots(figsize=(9.6, 5.2), dpi=300)
    x = np.arange(len(kodes))
    w = 0.19
    b1 = ax.bar(x - 1.5 * w, m_acc, w, label="Accuracy (9 Kelas)", color="#1F3A52")
    b2 = ax.bar(x - 0.5 * w, m_wf1, w, label="Weighted-F1 (9 Kelas)", color="#2A6F7B")
    b3 = ax.bar(x + 0.5 * w, m_mf1, w, label="Macro-F1 (9 Kelas)", color="#C85A32")
    b4 = ax.bar(x + 1.5 * w, m_bin, w, label="F1 Deteksi Situs Ilegal", color="#5B8266")

    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.1f}%",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center", va="bottom", fontsize=7.8, fontweight="bold",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(x_labels, fontsize=9.5)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Skor Metrik (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("Perbandingan Kinerja 4 Konfigurasi Eksperimen LLM pada 250 Situs Gold Standard", fontsize=11.5, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#999999")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=4, frameon=False, fontsize=9)

    p2 = dir_gbr / "gambar_4_2_perbandingan_eksperimen.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p2)

    # ------------------------------------------------------------------
    # GAMBAR 4.3: Precision, Recall, dan F1-Score per Kategori (Model Utama)
    # ------------------------------------------------------------------
    pk = utama["level1_9kategori"]["per_kelas"]
    kat_sorted = sorted(URUTAN_9_KATEGORI, key=lambda c: pk[c]["f1"], reverse=False)
    y_lbls = [f"{LABEL_RINGKAS_9[c]} (n={pk[c]['support']})" for c in kat_sorted]
    p_vals = [pk[c]["precision"] * 100 for c in kat_sorted]
    r_vals = [pk[c]["recall"] * 100 for c in kat_sorted]
    f_vals = [pk[c]["f1"] * 100 for c in kat_sorted]

    fig, ax = plt.subplots(figsize=(9.2, 5.8), dpi=300)
    y = np.arange(len(kat_sorted))
    h = 0.25
    ax.barh(y + h, p_vals, h, label="Precision", color="#1F3A52")
    ax.barh(y, r_vals, h, label="Recall", color="#2A6F7B")
    bars_f1 = ax.barh(y - h, f_vals, h, label="F1-Score", color="#C85A32")

    for i, bar in enumerate(bars_f1):
        w_val = bar.get_width()
        ax.text(min(w_val + 1.2, 102), bar.get_y() + bar.get_height() / 2, f"{w_val:.1f}%", va="center", ha="left", fontsize=8.2, fontweight="bold", color="#9E3F1E")

    ax.axvline(utama["level1_9kategori"]["macro_f1"] * 100, color="#C85A32", linestyle=":", linewidth=1.2, label=f"Macro-F1 ({utama['level1_9kategori']['macro_f1']*100:.1f}%)")
    ax.set_yticks(y)
    ax.set_yticklabels(y_lbls, fontsize=9.5)
    ax.set_xlim(0, 112)
    ax.set_xlabel("Skor Evaluasi (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("Rincian Precision, Recall, dan F1-Score per Kategori (Gemini 3.5 Flash-Lite, v2 Lengkap)", fontsize=11.2, fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.4, color="#999999")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#DCDCDC", fontsize=8.8)

    p3 = dir_gbr / "gambar_4_3_metrik_per_kategori.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p3)

    # ------------------------------------------------------------------
    # GAMBAR 4.4: 2-Panel Analisis Ablasi Fitur & Akar Penyebab Kesalahan
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 5.0), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.15]})

    # Panel A: Selisih F1 (v2 Lengkap - v2 Tanpa Metadata) per kategori
    pk_a = utama["level1_9kategori"]["per_kelas"]
    pk_b = ablasi["level1_9kategori"]["per_kelas"]
    deltas = [(c, (pk_a[c]["f1"] - pk_b[c]["f1"]) * 100.0) for c in URUTAN_9_KATEGORI]
    deltas.sort(key=lambda t: t[1])
    y_d = np.arange(len(deltas))
    vals_d = [d[1] for d in deltas]
    cols_d = ["#2A6F7B" if v >= 0 else "#B84A39" for v in vals_d]

    ax1.barh(y_d, vals_d, height=0.58, color=cols_d)
    ax1.axvline(0, color="#333333", linewidth=0.9)
    ax1.set_yticks(y_d)
    ax1.set_yticklabels([LABEL_RINGKAS_9[d[0]] for d in deltas], fontsize=9)
    lim_x = max(12.0, max(abs(v) for v in vals_d) + 8.0)
    ax1.set_xlim(-lim_x, lim_x)
    for i, v in enumerate(vals_d):
        ha = "left" if v >= 0 else "right"
        off = 1.0 if v >= 0 else -1.0
        ax1.text(v + off, i, f"{v:+.1f}%", va="center", ha=ha, fontsize=8.2, fontweight="bold")
    ax1.set_xlabel("Selisih F1-Score: Lengkap vs Konten Saja (poin %)", fontsize=9.2, fontweight="bold")
    ax1.set_title("(a) Dampak Sinyal URL & Metadata per Kategori", fontsize=10.2, fontweight="bold", pad=8)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Distribusi Akar Penyebab Kesalahan Model Utama
    hitung_err = Counter(e["akar_penyebab"] for e in daftar_error_utama)
    urut_err = hitung_err.most_common()
    lbl_err_pendek = {
        "Situs Terinfeksi/Tersamar (Terdeteksi VirusTotal, Konten Statis Tampak Wajar)": "Situs Terinfeksi/Tersamar\n(VT >= 3, HTML Tampak Wajar)",
        "Ambiguitas Halaman Parkir, Error HTTP, atau Konten Sangat Minim": "Halaman Parkir / Error /\nKonten Sangat Minim",
        "Tumpang Tindih Batas Kategori Ilegal (mis. Bajakan/Malware/Phishing/Judi)": "Tumpang Tindih Batas\nKategori Ilegal",
        "Nuansa Konteks Bahasa Asing / Situs Non-Indonesia": "Nuansa Konteks\nBahasa Asing",
        "Disambiguasi Pelaku Ilegal vs Edukasi/Fintech Resmi (R1/R2)": "Disambiguasi Pelaku vs\nBerita/Fintech Resmi",
        "Wilayah Abu-Abu Kategori Lainnya vs Kategori Spesifik": "Wilayah Abu-Abu\nKategori Lainnya",
        "Perbedaan Interpretasi Lainnya": "Perbedaan Interpretasi\nLainnya",
    }
    if urut_err:
        e_lbls = [lbl_err_pendek.get(k, k) for k, _ in reversed(urut_err)]
        e_vals = [v for _, v in reversed(urut_err)]
        y_e = np.arange(len(e_vals))
        bars_e = ax2.barh(y_e, e_vals, height=0.56, color="#1F3A52")
        for i, v in enumerate(e_vals):
            pct_e = (v / len(daftar_error_utama) * 100.0) if daftar_error_utama else 0.0
            ax2.text(v + 0.4, i, f"{v} ({pct_e:.1f}%)", va="center", ha="left", fontsize=8.3, fontweight="bold")
        ax2.set_yticks(y_e)
        ax2.set_yticklabels(e_lbls, fontsize=8.6)
        ax2.set_xlim(0, max(e_vals) * 1.28)
    ax2.set_xlabel(f"Jumlah Situs Salah Klasifikasi (Total = {len(daftar_error_utama)} dari 250)", fontsize=9.2, fontweight="bold")
    ax2.set_title("(b) Distribusi Akar Penyebab Kesalahan Model Utama", fontsize=10.2, fontweight="bold", pad=8)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    p4 = dir_gbr / "gambar_4_4_analisis_ablasi_dan_error.png"
    fig.tight_layout(w_pad=2.5)
    fig.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p4)

    return hasil_path


def tulis_laporan_markdown(ringkasan: dict, daftar_error_utama: list[dict], path_md: Path) -> None:
    """Menyusun laporan evaluasi kuantitatif lengkap siap rujuk untuk penulisan BAB IV."""
    lines: list[str] = []
    lines.append("# Laporan Evaluasi Kuantitatif Model LLM terhadap 250 Situs Gold Standard\n")
    lines.append(f"- **Waktu Evaluasi:** {ringkasan['waktu_evaluasi']}")
    lines.append(f"- **Jumlah Sampel Gold Standard ($N$):** {ringkasan['jumlah_gold']} situs (seluruh 9 kategori terwakili)")
    lines.append("- **Metode Verifikasi Gold Standard:** Pelabelan *blind* manual dengan triangulasi 3 bukti independen non-LLM (tangkapan layar PNG sandbox, reputasi multi-engine VirusTotal v3, dan terjemahan literal non-LLM).\n")

    lines.append("## 1. Distribusi Kelas Gold Standard (N = 250)\n")
    lines.append("| No | Kode Kategori | Nama Kategori | Status Legalitas Baku | Jumlah Situs | Proporsi (%) |")
    lines.append("| :-: | --- | --- | --- | --: | --: |")
    dist = ringkasan["distribusi_gold"]
    for idx, k in enumerate(URUTAN_9_KATEGORI, start=1):
        jml = dist.get(k, 0)
        lines.append(f"| {idx} | `{k}` | {LABEL_RINGKAS_9[k]} | `{LEGALITAS_BAKU_KATEGORI[k]}` | {jml} | {jml / ringkasan['jumlah_gold'] * 100:.2f}% |")

    lines.append("\n## 2. Perbandingan Kinerja 4 Konfigurasi Eksperimen LLM\n")
    lines.append("| Konfigurasi | Model & Prompt | Acc 9-Kls | Macro-F1 | Weighted-F1 | Acc Legalitas (3-Kls) | F1 Ilegal (Biner) | Latensi Batch (ms) | Rata Token In/Out |")
    lines.append("| --- | --- | --: | --: | --: | --: | --: | --: | --: |")
    for exp in EKSPERIMEN_DEFAULT:
        d = ringkasan["eksperimen"][exp["kode"]]
        l1 = d["level1_9kategori"]
        l2 = d["level2_3legalitas_baku"]
        l3 = d["level3_biner_ilegal"]
        op = d["efisiensi_operasional"]
        lines.append(
            f"| **{exp['kode']}** | `{exp['model']}` / `{exp['versi_prompt']}` | "
            f"{l1['accuracy']*100:.2f}% | **{l1['macro_f1']*100:.2f}%** | {l1['weighted_f1']*100:.2f}% | "
            f"{l2['accuracy']*100:.2f}% | {l3['f1_ilegal']*100:.2f}% | "
            f"{op['rata_latensi_batch_ms']:.0f} ms | {op['rata_token_in']:.0f} / {op['rata_token_out']:.0f} |"
        )

    utama = ringkasan["eksperimen"]["A_utama"]
    lines.append("\n## 3. Metrik Rinci per Kategori — Model Utama (Konfigurasi A)\n")
    lines.append("| Kode Kategori | Support | Prediksi | TP | FP | FN | Precision | Recall | F1-Score |")
    lines.append("| --- | --: | --: | --: | --: | --: | --: | --: | --: |")
    for k in URUTAN_9_KATEGORI:
        r = utama["level1_9kategori"]["per_kelas"][k]
        lines.append(
            f"| `{k}` | {r['support']} | {r['prediksi_total']} | {r['tp']} | {r['fp']} | {r['fn']} | "
            f"{r['precision']*100:.2f}% | {r['recall']*100:.2f}% | **{r['f1']*100:.2f}%** |"
        )
    l1u = utama["level1_9kategori"]
    lines.append(
        f"| **Macro Average** | **250** | **250** | — | — | — | "
        f"**{l1u['macro_precision']*100:.2f}%** | **{l1u['macro_recall']*100:.2f}%** | **{l1u['macro_f1']*100:.2f}%** |"
    )
    lines.append(
        f"| **Weighted Average** | **250** | **250** | — | — | — | "
        f"**{l1u['weighted_precision']*100:.2f}%** | **{l1u['weighted_recall']*100:.2f}%** | **{l1u['weighted_f1']*100:.2f}%** |"
    )

    lines.append("\n## 4. Evaluasi Level 2 (Status Legalitas 3 Kelas) & Level 3 (Deteksi Biner Situs Ilegal) — Model Utama\n")
    l2u = utama["level2_3legalitas_baku"]
    l3u = utama["level3_biner_ilegal"]
    lines.append(f"- **Level 2 (3 Status Legalitas Baku):** Accuracy = **{l2u['accuracy']*100:.2f}%**, Macro-F1 = **{l2u['macro_f1']*100:.2f}%**, Weighted-F1 = **{l2u['weighted_f1']*100:.2f}%**")
    lines.append(
        f"- **Level 3 (Deteksi Biner Ilegal vs Non-Ilegal):** Accuracy = **{l3u['accuracy']*100:.2f}%**, "
        f"Precision = **{l3u['precision_ilegal']*100:.2f}%**, Recall (Sensitivity) = **{l3u['recall_ilegal']*100:.2f}%**, "
        f"Specificity = **{l3u['specificity_non_ilegal']*100:.2f}%**, F1-Ilegal = **{l3u['f1_ilegal']*100:.2f}%** "
        f"(TP={l3u['tp']}, FP={l3u['fp']}, FN={l3u['fn']}, TN={l3u['tn']})"
    )

    lines.append("\n## 5. Uji Signifikansi Statistik McNemar (Berpasangan pada N = 250)\n")
    lines.append("| Pembandingan | A Benar & Pembanding Salah | A Salah & Pembanding Benar | Chi-Square (Edwards) | Exact p-value | Signifikan (alpha=0.05) |")
    lines.append("| --- | --: | --: | --: | --: | :-: |")
    for nama_uji, res in ringkasan["uji_mcnemar"].items():
        sig = "Ya" if res["signifikan_005"] else "Tidak"
        lines.append(
            f"| {nama_uji} | {res['a_benar_b_salah']} | {res['a_salah_b_benar']} | "
            f"{res['chi2_edwards']:.4f} | {res['p_value_exact']:.5f} | {sig} |"
        )

    lines.append(f"\n## 6. Analisis Kesalahan (*Error Analysis*) Model Utama ({len(daftar_error_utama)} dari 250 situs)\n")
    hitung_err = Counter(e["akar_penyebab"] for e in daftar_error_utama)
    lines.append("| Akar Penyebab Kesalahan | Jumlah | Proporsi dari Total Error |")
    lines.append("| --- | --: | --: |")
    for sebab, jml in hitung_err.most_common():
        pct = (jml / len(daftar_error_utama) * 100.0) if daftar_error_utama else 0.0
        lines.append(f"| {sebab} | {jml} | {pct:.1f}% |")

    # Tambahan simulasi sensitivitas bila situs terinfeksi/tersamar (VT>=3 berpenampilan legal) dipisahkan
    jml_comp = sum(1 for e in daftar_error_utama if e["akar_penyebab"].startswith("Situs Terinfeksi/Tersamar"))
    if jml_comp > 0:
        acc_non_comp = (l1u["benar"]) / (250 - jml_comp) * 100.0
        lines.append(
            f"\n> **Catatan Kritis BAB IV:** Sebanyak **{jml_comp} situs** kesalahan berasal dari situs bisnis/umum yang diretas "
            f"atau tersamar (*compromised/cloaked sites*, VirusTotal >= 3 mesin berbahaya namun halaman HTML statisnya tampak wajar tanpa "
            f"indikator teks phishing). Di luar {jml_comp} situs terinfeksi yang memang di luar jangkauan analisis teks statis, akurasi efektif "
            f"model utama pada konten yang dapat diamati mencapai **{acc_non_comp:.2f}%** ({l1u['benar']}/{250 - jml_comp}).\n"
        )

    lines.append("### Daftar Sampel Kesalahan Utama (Maks. 25 Kasus Teratas)\n")
    lines.append("| #Uji | Domain | Gold | Prediksi LLM | VT (Mal/Susp) | Akar Penyebab | Ringkasan LLM |")
    lines.append("| --: | --- | --- | --- | :-: | --- | --- |")
    for e in daftar_error_utama[:25]:
        ringkas = (e["ringkasan_llm"] or "").replace("|", "/").replace("\n", " ")[:95]
        lines.append(
            f"| #{e['urutan_uji']} | `{e['domain']}` | `{e['gold_kategori']}` | `{e['pred_kategori']}` | "
            f"{e['vt_malicious']}/{e['vt_suspicious']} | {e['akar_penyebab'][:40]} | {ringkas} |"
        )

    path_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    parser = argparse.ArgumentParser(description="Evaluasi Kuantitatif 4 Konfigurasi LLM pada 250 Gold Standard.")
    parser.add_argument("--ukuran-batch", type=int, default=10, help="Jumlah situs per 1 panggilan API (default 10)")
    parser.add_argument("--potong-teks", type=int, default=1500, help="Batas karakter teks per situs (default 1500)")
    parser.add_argument("--jeda-detik", type=float, default=4.5, help="Jeda antar panggilan API (default 4.5s)")
    parser.add_argument("--hanya-hitung", action="store_true", help="Lewati panggilan API, langsung hitung metrik & grafik dari JSONL yang ada")
    parser.add_argument("--paksa-ulang", action="store_true", help="Hapus JSONL lama dan jalankan ulang seluruh panggilan API")
    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not args.hanya_hitung and not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY belum tersedia di D:\\SKRIPSI\\.env")

    with buat_koneksi_db() as conn:
        gold_items = ambil_dataset_gold(conn)
        if len(gold_items) == 0:
            raise SystemExit("ERROR: tabel_evaluasi_gold masih kosong!")

        print(f"=== EVALUASI KUANTITATIF LLM TERHADAP GOLD STANDARD (N = {len(gold_items)}) ===")
        dist_gold = Counter(x["gold_kategori"] for x in gold_items)
        print("Sebaran Gold Standard:", dict(dist_gold.most_common()))

        client = genai.Client(api_key=api_key) if not args.hanya_hitung else None
        hasil_semua: dict[str, dict[int, dict]] = {}
        meta_semua: dict[str, dict] = {}

        for exp in EKSPERIMEN_DEFAULT:
            if args.hanya_hitung:
                peta = baca_jsonl_eksperimen(path_jsonl_eksperimen(exp))
                meta = {"batch_dikirim": 0, "batch_valid_json": 0, "item_hilang_putaran_awal": 0, "putaran_susulan": 0}
            else:
                peta, meta = jalankan_inferensi_eksperimen(
                    client=client,
                    exp=exp,
                    gold_items=gold_items,
                    ukuran_batch=args.ukuran_batch,
                    potong_teks=args.potong_teks,
                    jeda_detik=args.jeda_detik,
                    paksa_ulang=args.paksa_ulang,
                )
                n_db = simpan_hasil_eval_ke_db(conn, exp, peta)
                print(f"  -> Tersimpan ke PostgreSQL fakta_hasil_analisis_llm: {n_db} baris ({exp['model']} | {exp['versi_prompt']}).")
            hasil_semua[exp["kode"]] = peta
            meta_semua[exp["kode"]] = meta

    # Hitung seluruh metrik evaluasi kuantitatif
    ringkasan: dict = {
        "waktu_evaluasi": datetime.now(timezone.utc).isoformat(),
        "jumlah_gold": len(gold_items),
        "distribusi_gold": dict(dist_gold),
        "eksperimen": {},
        "uji_mcnemar": {},
    }

    benar_per_exp: dict[str, list[bool]] = {}
    daftar_error_utama: list[dict] = []

    for exp in EKSPERIMEN_DEFAULT:
        kode = exp["kode"]
        peta = hasil_semua[kode]

        y_true_9: list[str] = []
        y_pred_9: list[str] = []
        y_true_leg_baku: list[str] = []
        y_true_leg_mentah: list[str] = []
        y_pred_leg: list[str] = []
        lat_list: list[int] = []
        tin_list: list[int] = []
        tout_list: list[int] = []
        yakin_list: list[float] = []
        benar_vec: list[bool] = []

        for item in gold_items:
            sid = int(item["id_situs"])
            rek = peta.get(sid)
            if not rek:
                continue
            hj = rek.get("hasil_json") or {}
            gt_kat = item["gold_kategori"]
            pr_kat = hj.get("kode_kategori", "lainnya")
            gt_leg_baku = item["gold_legalitas_baku"]
            gt_leg_mentah = item["gold_legalitas_mentah"]
            pr_leg = hj.get("status_legalitas") or LEGALITAS_BAKU_KATEGORI.get(pr_kat, "tidak_pasti")

            y_true_9.append(gt_kat)
            y_pred_9.append(pr_kat)
            y_true_leg_baku.append(gt_leg_baku)
            y_true_leg_mentah.append(gt_leg_mentah)
            y_pred_leg.append(pr_leg)
            benar_vec.append(gt_kat == pr_kat)

            if rek.get("latensi_ms") is not None:
                lat_list.append(int(rek["latensi_ms"]))
            if rek.get("token_input") is not None:
                tin_list.append(int(rek["token_input"]))
            if rek.get("token_output") is not None:
                tout_list.append(int(rek["token_output"]))
            if hj.get("tingkat_keyakinan") is not None:
                yakin_list.append(float(hj["tingkat_keyakinan"]))

            if kode == "A_utama" and gt_kat != pr_kat:
                daftar_error_utama.append({
                    "urutan_uji": item["urutan_uji"],
                    "id_situs": sid,
                    "domain": item["domain"],
                    "bahasa": item["bahasa"],
                    "jumlah_kata": item["jumlah_kata"],
                    "gold_kategori": gt_kat,
                    "pred_kategori": pr_kat,
                    "pred_legalitas": pr_leg,
                    "skor_risiko_llm": hj.get("skor_risiko"),
                    "keyakinan_llm": hj.get("tingkat_keyakinan"),
                    "vt_malicious": item["vt_malicious"],
                    "vt_suspicious": item["vt_suspicious"],
                    "akar_penyebab": klasifikasi_akar_kesalahan(item, pr_kat),
                    "indikator_llm": "; ".join(hj.get("indikator_terdeteksi") or []),
                    "ringkasan_llm": hj.get("ringkasan_analisis") or "",
                })

        benar_per_exp[kode] = benar_vec
        m_9 = hitung_metrik_multikelas(y_true_9, y_pred_9, URUTAN_9_KATEGORI)
        m_leg_baku = hitung_metrik_multikelas(y_true_leg_baku, y_pred_leg, URUTAN_3_LEGALITAS)
        m_leg_mentah = hitung_metrik_multikelas(y_true_leg_mentah, y_pred_leg, URUTAN_3_LEGALITAS)
        m_bin = hitung_metrik_biner_ilegal(y_true_leg_baku, y_pred_leg)

        ringkasan["eksperimen"][kode] = {
            "nama": exp["nama"],
            "model": exp["model"],
            "versi_prompt": exp["versi_prompt"],
            "sertakan_metadata": exp["sertakan_metadata"],
            "jumlah_terklasifikasi": len(y_true_9),
            "kepatuhan_json_persen": round(len(y_true_9) / len(gold_items) * 100.0, 2),
            "level1_9kategori": m_9,
            "level2_3legalitas_baku": m_leg_baku,
            "level2_3legalitas_mentah": m_leg_mentah,
            "level3_biner_ilegal": m_bin,
            "efisiensi_operasional": {
                "rata_latensi_batch_ms": round(statistics.mean(lat_list), 1) if lat_list else 0.0,
                "median_latensi_batch_ms": round(statistics.median(lat_list), 1) if lat_list else 0.0,
                "rata_token_in": round(statistics.mean(tin_list), 1) if tin_list else 0.0,
                "rata_token_out": round(statistics.mean(tout_list), 1) if tout_list else 0.0,
                "rata_keyakinan": round(statistics.mean(yakin_list), 4) if yakin_list else 0.0,
                "meta_run": meta_semua[kode],
            },
        }

    # Uji McNemar berpasangan terhadap Konfigurasi A (Utama)
    for k_pembanding, label_uji in [
        ("B_ablasi", "A (v2 Lengkap) vs B (v2 Tanpa Metadata / Uji Ablasi)"),
        ("C_model31", "A (Gemini 3.5 Flash-Lite) vs C (Gemini 3.1 Flash-Lite)"),
        ("D_baseline", "A (v2 Aturan BAB III) vs D (v1 Prompt Baseline)"),
    ]:
        if len(benar_per_exp.get("A_utama", [])) == len(benar_per_exp.get(k_pembanding, [])) > 0:
            ringkasan["uji_mcnemar"][label_uji] = uji_mcnemar(
                benar_per_exp["A_utama"], benar_per_exp[k_pembanding]
            )

    # Simpan seluruh artefak evaluasi ke 4_Hasil/evaluasi_bab4/
    dir_eval = DIR_ROOT / "4_Hasil" / "evaluasi_bab4"
    dir_eval.mkdir(parents=True, exist_ok=True)

    path_json = dir_eval / "ringkasan_evaluasi_gold.json"
    path_json.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")

    path_csv = dir_eval / "analisis_kesalahan_model_utama.csv"
    if daftar_error_utama:
        with path_csv.open("w", encoding="utf-8-sig", newline="") as fcsv:
            writer = csv.DictWriter(fcsv, fieldnames=list(daftar_error_utama[0].keys()))
            writer.writeheader()
            writer.writerows(daftar_error_utama)

    path_md = dir_eval / "laporan_evaluasi_bab4.md"
    tulis_laporan_markdown(ringkasan, daftar_error_utama, path_md)

    gambar_dibuat = buat_grafik_bab4(ringkasan, daftar_error_utama)

    print("\n================ RINGKASAN HASIL EVALUASI KUANTITATIF ================")
    for exp in EKSPERIMEN_DEFAULT:
        d = ringkasan["eksperimen"][exp["kode"]]
        l1 = d["level1_9kategori"]
        l2 = d["level2_3legalitas_baku"]
        l3 = d["level3_biner_ilegal"]
        print(
            f"  {exp['kode']:10s} | Acc9={l1['accuracy']*100:5.2f}% | MacroF1={l1['macro_f1']*100:5.2f}% | "
            f"WeightedF1={l1['weighted_f1']*100:5.2f}% | Leg3={l2['accuracy']*100:5.2f}% | F1-Ilegal={l3['f1_ilegal']*100:5.2f}%"
        )
    print("\nUji McNemar:")
    for nama_u, res in ringkasan["uji_mcnemar"].items():
        print(
            f"  - {nama_u}: A>Pembanding={res['a_benar_b_salah']}, A<Pembanding={res['a_salah_b_benar']}, "
            f"p={res['p_value_exact']:.5f} (sig={res['signifikan_005']})"
        )
    print(f"\nFile tersimpan:\n  - {path_json}\n  - {path_md}\n  - {path_csv}")
    for g in gambar_dibuat:
        print(f"  - {g}")


if __name__ == "__main__":
    main()
