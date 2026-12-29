r"""
Tahap 3 (Bagian B): Evaluasi Komparatif Lengkap 6 Metode Tanpa Data Latih Berlabel (M1-M6)
pada Silver Standard 2 Kelas (Berisiko vs Tidak Berisiko, N = 300) + Integrasi Skalabilitas 29.873!

Seluruh 6 metode menerima masukan teks 100% IDENTIK (`format_dokumen_seragam`):
- M1: TF-IDF + MiniBatch K-Means (CPU, cluster mapping via disjoint dev_100)
- M2: Multilingual SBERT + MiniBatch K-Means (RTX 3050 GPU, cluster mapping via disjoint dev_100)
- M3: TF-IDF + Cosine Similarity berbasis Deskripsi 2 Kelas (CPU)
- M4: Multilingual SBERT + Cosine Similarity berbasis Deskripsi 2 Kelas (RTX 3050 GPU)
- M5: LLM Lokal — Ollama `qwen3:4b` (RTX 3050 GPU, JSON terstruktur, think=False)
- M6: LLM Cloud — Google `gemini-3.1-flash-lite` (Interactions API, JSON Pydantic)

Keluaran:
- `4_Hasil/evaluasi_v3/ringkasan_komparasi_v3.json` (seluruh 5 dimensi evaluasi + 95% CI + McNemar Holm-Bonferroni)
- Tabel PostgreSQL `hasil_komparasi_v3` (menyimpan prediksi penuh M1-M6 untuk audit & portal web)
- 6 grafik akademik 300 DPI di `Draft_Skripsi/Gambar/v3/`
"""

from __future__ import annotations

import json
import math
import os
import statistics
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

os.environ["HF_HOME"] = r"D:\SKRIPSI\.hf_cache"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import psutil
import requests
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    cohen_kappa_score,
    confusion_matrix,
    davies_bouldin_score,
    f1_score,
    normalized_mutual_info_score,
    precision_score,
    recall_score,
    silhouette_score,
)
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

os.environ.setdefault("HF_HOME", r"D:\SKRIPSI\.hf_cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_OUT = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_GBR_V3 = DIR_ROOT / "Draft_Skripsi" / "Gambar" / "v3"
DIR_OUT.mkdir(parents=True, exist_ok=True)
DIR_GBR_V3.mkdir(parents=True, exist_ok=True)

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from benchmark_skalabilitas_v3 import (  # noqa: E402
    DESKRIPSI_BERISIKO,
    DESKRIPSI_TIDAK_BERISIKO,
    SEEDS_STABILITAS,
    ambil_ram_mb,
    ambil_vram_mib,
    format_dokumen_seragam,
)
from evaluasi_model import atur_gaya_akademik_matplotlib, uji_mcnemar  # noqa: E402
from evaluasi_tambahan_v2 import koreksi_holm_bonferroni  # noqa: E402
from klasifikasi_llm import buat_koneksi_db  # noqa: E402

# Instruksi sistem 2 kelas yang identik untuk M5 (Qwen3 4B) dan M6 (Gemini 3.1 Flash-Lite)
INSTRUKSI_LLM_2KELAS = (
    "Anda adalah analis kategorisasi teks situs web untuk pengayaan Data Warehouse. "
    "Berdasarkan teks domain, judul, deskripsi, dan cuplikan konten situs (berbahasa Indonesia maupun bahasa asing), "
    "klasifikasikan setiap situs ke dalam TEPAT SATU dari dua kategori risiko berikut:\n"
    "1. 'Berisiko': Situs yang memuat indikasi perjudian/kasino/slot/taruhan daring, phishing atau penipuan "
    "pencurian kredensial/investasi bodong, penawaran pinjaman ilegal tanpa izin, pembajakan film/musik/software "
    "crack/mod apk, penyebaran malware, atau konten pornografi.\n"
    "2. 'Tidak Berisiko': Situs resmi pemerintah, pendidikan, media berita, perusahaan bisnis wajar, teknologi, "
    "dokumentasi, perdagangan elektronik resmi, artikel edukasi/berita (meski membahas topik kejahatan siber), "
    "atau situs yang tidak menunjukkan indikasi risiko berdasarkan teks yang tersedia.\n"
    "Aturan wajib: (a) Bedakan pelaku aktivitas berisiko dari berita atau edukasi; "
    "(b) Berikan alasan singkat 1 kalimat dalam Bahasa Indonesia; (c) Kembalikan JSON ketat sesuai skema."
)

OLLAMA_SCHEMA_2KELAS = {
    "type": "object",
    "properties": {
        "kategori_risiko": {"type": "string", "enum": ["Berisiko", "Tidak Berisiko"]},
        "tingkat_keyakinan": {"type": "number"},
        "alasan_singkat": {"type": "string"},
    },
    "required": ["kategori_risiko", "tingkat_keyakinan", "alasan_singkat"],
}


class HasilRisikoSatuSitus(BaseModel):
    id_situs: int = Field(description="ID situs persis seperti pada data masukan.")
    kategori_risiko: Literal["Berisiko", "Tidak Berisiko"] = Field(
        description="Kategori risiko berdasarkan teks dan URL: Berisiko atau Tidak Berisiko."
    )
    tingkat_keyakinan: float = Field(ge=0.0, le=1.0, description="Tingkat keyakinan 0.0 hingga 1.0.")
    alasan_singkat: str = Field(description="Alasan singkat 1 kalimat dalam Bahasa Indonesia.")


class BatchHasilRisiko(BaseModel):
    hasil: list[HasilRisikoSatuSitus] = Field(description="Daftar hasil terurut sesuai seluruh situs dalam batch.")


def pastikan_ollama_aktif() -> str:
    base = os.environ.get("OLLAMA_API_BASE", "http://127.0.0.1:11434").rstrip("/")
    try:
        r = requests.get(f"{base}/api/tags", timeout=5)
        if r.status_code == 200 and any("qwen3:4b" in m.get("name", "") for m in r.json().get("models", [])):
            return base
    except Exception:
        pass
    ollama_exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
    host_only = base.replace("http://", "").replace("https://", "")
    env = os.environ.copy()
    env["OLLAMA_MODELS"] = r"D:\ollama_models"
    env["OLLAMA_HOST"] = host_only
    subprocess.Popen([str(ollama_exe), "serve"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(15):
        time.sleep(1)
        try:
            r = requests.get(f"{base}/api/tags", timeout=3)
            if r.status_code == 200 and any("qwen3:4b" in m.get("name", "") for m in r.json().get("models", [])):
                return base
        except Exception:
            pass
    raise RuntimeError(f"Ollama server dengan qwen3:4b gagal dihubungi pada {base}.")


def baca_cache_jsonl(path: Path) -> dict[int, dict]:
    peta: dict[int, dict] = {}
    if not path.exists():
        return peta
    with path.open("r", encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            obj = json.loads(ln)
            peta[int(obj["id_situs"])] = obj
    return peta


def jalankan_m5_ollama(items: list[dict], path_jsonl: Path, label_run: str = "M5_qwen3_4b") -> dict[int, dict]:
    ollama_base = pastikan_ollama_aktif()
    peta = baca_cache_jsonl(path_jsonl)
    sisa = [x for x in items if int(x["id_situs"]) not in peta]
    if not sisa:
        print(f"[{label_run}] Sudah lengkap {len(peta)}/{len(items)} di {path_jsonl.name}.")
        return peta

    print(f"\n=== MENJALANKAN {label_run} (Ollama qwen3:4b RTX 3050 | {len(sisa)}/{len(items)} tersisa) ===")
    mode = "a" if path_jsonl.exists() else "w"
    vram_peaks = []
    with path_jsonl.open(mode, encoding="utf-8") as fout:
        for idx, it in enumerate(sisa, start=1):
            sid = int(it["id_situs"])
            t0 = time.perf_counter()
            valid_json = True
            kat = "Tidak Berisiko"
            conf = 0.5
            alasan = ""
            tok_in, tok_out = 0, 0
            for coba in range(1, 4):
                try:
                    resp = requests.post(
                        f"{ollama_base}/api/chat",
                        json={
                            "model": "qwen3:4b",
                            "think": False,
                            "stream": False,
                            "format": OLLAMA_SCHEMA_2KELAS,
                            "options": {"temperature": 0.1, "num_ctx": 2048, "seed": 42},
                            "messages": [
                                {"role": "system", "content": INSTRUKSI_LLM_2KELAS},
                                {"role": "user", "content": it["teks_seragam"]},
                            ],
                        },
                        timeout=120,
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    tok_in = int(data.get("prompt_eval_count") or 0)
                    tok_out = int(data.get("eval_count") or 0)
                    parsed = json.loads(data["message"]["content"])
                    kat = parsed["kategori_risiko"]
                    if kat not in ("Berisiko", "Tidak Berisiko"):
                        raise ValueError(f"Label tidak sah: {kat}")
                    conf = max(0.0, min(1.0, float(parsed.get("tingkat_keyakinan", 0.5))))
                    alasan = str(parsed.get("alasan_singkat", "")).strip()[:300]
                    valid_json = True
                    break
                except Exception as exc:
                    valid_json = False
                    alasan = f"error: {str(exc)[:120]}"
                    time.sleep(2)
            ms = int((time.perf_counter() - t0) * 1000)
            vram_now = ambil_vram_mib()
            vram_peaks.append(vram_now)
            rek = {
                "id_situs": sid,
                "domain": it["domain"],
                "prediksi": kat,
                "tingkat_keyakinan": round(conf, 4),
                "alasan_singkat": alasan,
                "valid_json": valid_json,
                "latensi_ms": ms,
                "token_input": tok_in,
                "token_output": tok_out,
                "vram_mib": vram_now,
                "ram_mb": ambil_ram_mb(),
            }
            fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
            fout.flush()
            peta[sid] = rek
            if idx % 15 == 0 or idx == len(sisa) or idx == 1:
                print(
                    f"  [{label_run} {len(peta):3d}/{len(items)}] {it['domain'][:30]:30s} -> {kat:14s} "
                    f"(gold={it['label_silver']:14s}) | {ms:4d} ms | VRAM={vram_now} MiB"
                )
    return peta


def panggil_gemini_batch(client: genai.Client, batch: list[dict], nama_model: str = "gemini-3.1-flash-lite"):
    blok = []
    for it in batch:
        blok.append(f"[ID_SITUS={it['id_situs']}]\n{it['teks_seragam']}")
    prompt_user = (
        f"Klasifikasikan seluruh {len(batch)} situs berikut menjadi 'Berisiko' atau 'Tidak Berisiko'. "
        "Pastikan setiap ID_SITUS muncul tepat satu kali:\n\n" + "\n\n---\n\n".join(blok)
    )
    skema = BatchHasilRisiko.model_json_schema()
    t0 = time.perf_counter()
    for coba in range(1, 5):
        try:
            inter = client.interactions.create(
                model=nama_model,
                input=prompt_user,
                system_instruction=INSTRUKSI_LLM_2KELAS,
                generation_config={"temperature": 0.1},
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": skema,
                },
                store=False,
            )
            ms = int((time.perf_counter() - t0) * 1000)
            teks_out = getattr(inter, "output_text", None) or ""
            if not teks_out:
                for out in getattr(inter, "outputs", []) or []:
                    if getattr(out, "type", None) == "text" and getattr(out, "text", None):
                        teks_out += out.text
            parsed = BatchHasilRisiko.model_validate_json(teks_out)
            usage = getattr(inter, "usage", None)
            t_in = int(getattr(usage, "total_input_tokens", None) or getattr(usage, "input_tokens", 0) or 0)
            t_out = int(getattr(usage, "total_output_tokens", None) or getattr(usage, "output_tokens", 0) or 0)
            return parsed, ms, t_in, t_out
        except Exception as exc:
            msg = str(exc)
            if "prohibited_content" in msg or "Input blocked" in msg:
                raise RuntimeError(f"PROHIBITED_CONTENT: {msg[:180]}") from exc
            print(f"  [Gemini Warning] Percobaan {coba}/4 gagal: {msg[:130]}")
            if coba == 4:
                raise
            time.sleep(5 * coba)
    raise RuntimeError("Gemini gagal setelah 4 percobaan.")


def jalankan_m6_gemini(
    client: genai.Client,
    items: list[dict],
    path_jsonl: Path,
    ukuran_batch: int = 10,
    label_run: str = "M6_gemini31",
) -> dict[int, dict]:
    peta = baca_cache_jsonl(path_jsonl)
    sisa = [x for x in items if int(x["id_situs"]) not in peta]
    if not sisa:
        print(f"[{label_run}] Sudah lengkap {len(peta)}/{len(items)} di {path_jsonl.name}.")
        return peta

    print(f"\n=== MENJALANKAN {label_run} (Gemini 3.1 Flash-Lite | batch={ukuran_batch} | {len(sisa)}/{len(items)} tersisa) ===")
    mode = "a" if path_jsonl.exists() else "w"
    with path_jsonl.open(mode, encoding="utf-8") as fout:
        def proses_satu_item(it: dict) -> None:
            sid = int(it["id_situs"])
            try:
                parsed_1, ms_1, tin_1, tout_1 = panggil_gemini_batch(client, [it])
                h1 = parsed_1.hasil[0]
                rek = {
                    "id_situs": sid,
                    "domain": it["domain"],
                    "prediksi": h1.kategori_risiko,
                    "tingkat_keyakinan": round(float(h1.tingkat_keyakinan), 4),
                    "alasan_singkat": h1.alasan_singkat.strip()[:300],
                    "valid_json": True,
                    "api_blocked": False,
                    "latensi_batch_ms": ms_1,
                    "latensi_per_situs_ms": float(ms_1),
                    "token_input": float(tin_1),
                    "token_output": float(tout_1),
                }
            except RuntimeError as rerr:
                if "PROHIBITED_CONTENT" not in str(rerr):
                    raise
                print(f"    [Cloud Policy Block] #{sid} ({it['domain']}) ditolak filter konten Gemini API (prohibited_content).")
                rek = {
                    "id_situs": sid,
                    "domain": it["domain"],
                    "prediksi": "Tidak Berisiko",
                    "tingkat_keyakinan": 0.0,
                    "alasan_singkat": "Ditolak filter kebijakan konten Cloud API (prohibited_content); abstensi konservatif.",
                    "valid_json": False,
                    "api_blocked": True,
                    "latensi_batch_ms": 0,
                    "latensi_per_situs_ms": 0.0,
                    "token_input": 0.0,
                    "token_output": 0.0,
                }
            fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
            fout.flush()
            peta[sid] = rek

        for start in range(0, len(sisa), ukuran_batch):
            batch = sisa[start : start + ukuran_batch]
            try:
                parsed, ms_batch, tin_b, tout_b = panggil_gemini_batch(client, batch)
            except RuntimeError as rerr:
                if "PROHIBITED_CONTENT" in str(rerr):
                    print(f"  [{label_run}] Batch {start//ukuran_batch + 1:2d} terkena prohibited_content -> isolasi per situs (1-by-1)...")
                    for it_sub in batch:
                        proses_satu_item(it_sub)
                        time.sleep(4.2)
                    continue
                raise
            by_id = {int(h.id_situs): h for h in parsed.hasil}
            n_ok = 0
            for it in batch:
                sid = int(it["id_situs"])
                h = by_id.get(sid)
                if h is None:
                    continue
                rek = {
                    "id_situs": sid,
                    "domain": it["domain"],
                    "prediksi": h.kategori_risiko,
                    "tingkat_keyakinan": round(float(h.tingkat_keyakinan), 4),
                    "alasan_singkat": h.alasan_singkat.strip()[:300],
                    "valid_json": True,
                    "api_blocked": False,
                    "latensi_batch_ms": ms_batch,
                    "latensi_per_situs_ms": round(ms_batch / len(batch), 1),
                    "token_input": round(tin_b / len(batch), 1),
                    "token_output": round(tout_b / len(batch), 1),
                }
                fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
                peta[sid] = rek
                n_ok += 1
            fout.flush()
            print(
                f"  [{label_run}] Batch {start//ukuran_batch + 1:2d} -> OK {n_ok}/{len(batch)} | "
                f"{ms_batch} ms | tok in/out={tin_b}/{tout_b} | kumulatif={len(peta)}/{len(items)}"
            )
            if start + ukuran_batch < len(sisa):
                time.sleep(4.2)

        # Putaran susulan apabila ada item terlewat di dalam batch
        terlewat = [x for x in items if int(x["id_situs"]) not in peta]
        for it in terlewat:
            time.sleep(4.2)
            proses_satu_item(it)
    return peta


def hitung_metrik_2kelas_lengkap(y_true: list[int], y_pred: list[int]) -> dict:
    yt = np.array(y_true, dtype=int)
    yp = np.array(y_pred, dtype=int)
    cm = confusion_matrix(yt, yp, labels=[1, 0])  # [[TP, FN], [FP, TN]]
    tp, fn, fp, tn = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])
    acc = (tp + tn) / len(yt)
    prec = precision_score(yt, yp, pos_label=1, zero_division=0)
    rec = recall_score(yt, yp, pos_label=1, zero_division=0)
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    f1_pos = f1_score(yt, yp, pos_label=1, zero_division=0)
    macro_f1 = f1_score(yt, yp, average="macro", zero_division=0)
    ari = adjusted_rand_score(yt, yp)
    nmi = normalized_mutual_info_score(yt, yp)
    kappa = cohen_kappa_score(yt, yp)

    # Paired Bootstrap 95% CI (2.000 resamples, seed=42)
    rng = np.random.default_rng(42)
    n = len(yt)
    b_acc, b_f1, b_mf1 = [], [], []
    for _ in range(2000):
        idx = rng.integers(0, n, size=n)
        yt_b, yp_b = yt[idx], yp[idx]
        b_acc.append(float(np.mean(yt_b == yp_b)) * 100.0)
        b_f1.append(float(f1_score(yt_b, yp_b, pos_label=1, zero_division=0)) * 100.0)
        b_mf1.append(float(f1_score(yt_b, yp_b, average="macro", zero_division=0)) * 100.0)

    def ci95(arr):
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return [round(float(lo), 2), round(float(hi), 2)]

    return {
        "n": int(n),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": round(acc * 100.0, 2),
        "precision_berisiko": round(prec * 100.0, 2),
        "recall_berisiko": round(rec * 100.0, 2),
        "specificity_tidak_berisiko": round(spec * 100.0, 2),
        "f1_berisiko": round(f1_pos * 100.0, 2),
        "macro_f1": round(macro_f1 * 100.0, 2),
        "ari": round(float(ari), 4),
        "nmi": round(float(nmi), 4),
        "cohen_kappa": round(float(kappa), 4),
        "accuracy_95ci": ci95(b_acc),
        "f1_berisiko_95ci": ci95(b_f1),
        "macro_f1_95ci": ci95(b_mf1),
    }


def buat_grafik_komparasi_v3(ringkasan: dict, skal: dict) -> list[Path]:
    atur_gaya_akademik_matplotlib()
    paths: list[Path] = []
    urutan = [
        ("M1_tfidf_kmeans", "M1\nTF-IDF\nK-Means"),
        ("M2_sbert_kmeans", "M2\nSBERT\nK-Means"),
        ("M3_tfidf_cosine", "M3\nTF-IDF\nCosine"),
        ("M4_sbert_cosine", "M4\nSBERT\nCosine"),
        ("M5_qwen3_4b", "M5\nOllama\nQwen3 4B"),
        ("M6_gemini31", "M6\nGemini 3.1\nFlash-Lite"),
    ]
    met = ringkasan["metode"]

    # 1. Perbandingan 6 Metode (Accuracy, F1 Berisiko, Macro-F1, NMI*100) + 95% CI pada Accuracy
    fig, ax = plt.subplots(figsize=(10.8, 5.2), dpi=300)
    x = np.arange(len(urutan))
    w = 0.21
    acc_v = [met[k]["eksternal_300"]["accuracy"] for k, _ in urutan]
    f1_v = [met[k]["eksternal_300"]["f1_berisiko"] for k, _ in urutan]
    mf1_v = [met[k]["eksternal_300"]["macro_f1"] for k, _ in urutan]
    nmi_v = [met[k]["eksternal_300"]["nmi"] * 100.0 for k, _ in urutan]
    acc_err_lo = [met[k]["eksternal_300"]["accuracy"] - met[k]["eksternal_300"]["accuracy_95ci"][0] for k, _ in urutan]
    acc_err_hi = [met[k]["eksternal_300"]["accuracy_95ci"][1] - met[k]["eksternal_300"]["accuracy"] for k, _ in urutan]

    b1 = ax.bar(x - 1.5 * w, acc_v, w, yerr=[acc_err_lo, acc_err_hi], capsize=2.5, error_kw={"lw": 0.9, "ecolor": "#333"}, label="Accuracy (95% CI)", color="#1F3A52")
    b2 = ax.bar(x - 0.5 * w, f1_v, w, label="F1-Score (Berisiko)", color="#C85A32")
    b3 = ax.bar(x + 0.5 * w, mf1_v, w, label="Macro-F1", color="#2A6F7B")
    b4 = ax.bar(x + 1.5 * w, nmi_v, w, label="NMI (x100)", color="#5B8266")

    for b_idx, bars in enumerate((b1, b2, b3, b4)):
        for i_bar, bar in enumerate(bars):
            hv = bar.get_height()
            y_pos_lbl = hv + acc_err_hi[i_bar] if b_idx == 0 else hv
            ax.annotate(f"{hv:.1f}", xy=(bar.get_x() + bar.get_width() / 2, y_pos_lbl), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax.axvline(1.5, color="#999", linestyle="--", lw=0.9)
    ax.axvline(3.5, color="#999", linestyle="--", lw=0.9)
    ax.text(0.5, 104, "Clustering", ha="center", fontsize=8.8, style="italic", color="#444")
    ax.text(2.5, 104, "Cosine Similarity", ha="center", fontsize=8.8, style="italic", color="#444")
    ax.text(4.5, 104, "Zero-Shot LLM", ha="center", fontsize=8.8, style="italic", color="#1F3A52")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in urutan], fontsize=8.8)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Skor Evaluasi (%)", fontsize=10.2, fontweight="bold")
    ax.set_title("Perbandingan Kualitas Kategorisasi 2 Kelas (Berisiko vs Tidak Berisiko) pada Silver Standard (N = 300)", fontsize=10.8, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=4, frameon=False, fontsize=8.8)
    p1 = DIR_GBR_V3 / "gambar_v3_1_perbandingan_6metode.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p1)

    # 2. Grid 2x3 Confusion Matrix 2x2 untuk M1-M6
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.4), dpi=300)
    for ax, (k, lbl) in zip(axes.flat, urutan):
        e = met[k]["eksternal_300"]
        mat = np.array([[e["tp"], e["fn"]], [e["fp"], e["tn"]]])
        mat_pct = mat / mat.sum(axis=1, keepdims=True) * 100.0
        ax.imshow(mat_pct, cmap="Blues", vmin=0, vmax=100)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Berisiko", "Tidak\nBerisiko"], fontsize=8.2)
        ax.set_yticklabels(["Berisiko", "Tidak\nBerisiko"], fontsize=8.2)
        ax.set_title(f"{lbl.replace(chr(10), ' ')}\n(Acc={e['accuracy']:.1f}%, F1={e['f1_berisiko']:.1f}%)", fontsize=8.8, fontweight="bold")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{mat[i, j]}\n({mat_pct[i, j]:.1f}%)", ha="center", va="center", fontsize=8.5,
                        color="#FFF" if mat_pct[i, j] >= 55 else "#141413", fontweight="bold")
    fig.suptitle("Confusion Matrix 2 Kelas (Berisiko vs Tidak Berisiko) pada Seluruh 6 Metode (N = 300)", fontsize=11.0, fontweight="bold", y=1.01)
    p2 = DIR_GBR_V3 / "gambar_v3_2_confusion_matrix_6metode.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p2)

    # 3. Recall per Jenis Ancaman & Specificity pada Tranco/Resmi
    kelompok = [
        ("phish_tif", "Phishing / TIF\n(Berisiko)"),
        ("gambling", "Judi Online\n(Berisiko)"),
        ("piracy", "Bajakan\n(Berisiko)"),
        ("tidak_berisiko", "Tranco / Resmi\n(Specificity)"),
    ]
    fig, ax = plt.subplots(figsize=(10.2, 4.9), dpi=300)
    xk = np.arange(len(kelompok))
    wk = 0.13
    warna = ["#8A9BA8", "#5A7D95", "#D4A259", "#2A6F7B", "#C85A32", "#1F3A52"]
    for idx_m, ((k, lbl), col) in enumerate(zip(urutan, warna)):
        vals = [met[k]["per_sub_sumber"][gk]["ketepatan_persen"] for gk, _ in kelompok]
        offset = (idx_m - 2.5) * wk
        bars = ax.bar(xk + offset, vals, wk, label=lbl.replace("\n", " "), color=col)
        for bar in bars:
            hv = bar.get_height()
            ax.annotate(f"{hv:.0f}", xy=(bar.get_x() + bar.get_width() / 2, hv), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=6.5)
    ax.set_xticks(xk)
    ax.set_xticklabels([gl for _, gl in kelompok], fontsize=9.2)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Tingkat Ketepatan Deteksi (%)", fontsize=10.0, fontweight="bold")
    ax.set_title("Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko Lintas 6 Metode (N = 300)", fontsize=10.8, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=8.4)
    p3 = DIR_GBR_V3 / "gambar_v3_3_recall_per_sumber_ancaman.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p3)

    # 4. Kurva Skalabilitas Waktu (Log-Log) 100 -> 29.873
    fig, ax = plt.subplots(figsize=(9.4, 5.0), dpi=300)
    sk_x = [r["n_dokumen"] for r in skal["skalabilitas"]["M1_tfidf_kmeans"]]
    gaya = [
        ("M1_tfidf_kmeans", "M1 TF-IDF + K-Means (CPU)", "#8A9BA8", "o", "-"),
        ("M3_tfidf_cosine", "M3 TF-IDF + Cosine (CPU)", "#D4A259", "s", "-"),
        ("M2_sbert_kmeans", "M2 SBERT + K-Means (RTX 3050)", "#5A7D95", "^", "-"),
        ("M4_sbert_cosine", "M4 SBERT + Cosine (RTX 3050)", "#2A6F7B", "D", "-"),
    ]
    for k, lbl, col, mk, ls in gaya:
        ys = [r["waktu_detik"] for r in skal["skalabilitas"][k]]
        ax.plot(sk_x, ys, marker=mk, linestyle=ls, color=col, linewidth=2.0, markersize=5.5, label=lbl)
    # Tambahkan proyeksi linear berbasis laju aktual M5 (Qwen3 4B) & M6 (Gemini 3.1)
    for k, lbl, col, mk in [
        ("M6_gemini31", "M6 Gemini 3.1 Flash-Lite (Cloud API, proyeksi)", "#1F3A52", "P"),
        ("M5_qwen3_4b", "M5 Ollama Qwen3 4B (RTX 3050, proyeksi)", "#C85A32", "X"),
    ]:
        tp_rate = met[k]["efisiensi"]["throughput_dok_per_detik"]
        ys_proj = [n_v / max(tp_rate, 1e-6) for n_v in sk_x]
        ax.plot(sk_x, ys_proj, marker=mk, linestyle="--", color=col, linewidth=1.9, markersize=5.8, label=lbl)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Jumlah Dokumen Unik Data Mart (Skala Logaritmik)", fontsize=10.0, fontweight="bold")
    ax.set_ylabel("Total Waktu Pemrosesan (Detik, Skala Log)", fontsize=10.0, fontweight="bold")
    n_dm_str = f"{skal['n_konten_unik_datamart']:,}".replace(",", ".")
    ax.set_title(f"Kurva Skalabilitas Waktu Pemrosesan M1-M6 dari 100 hingga {n_dm_str} Konten Unik", fontsize=10.6, fontweight="bold", pad=10)
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="#FFF", edgecolor="#DDD", fontsize=8.0)
    p4 = DIR_GBR_V3 / "gambar_v3_4_skalabilitas_waktu_29873.png"
    fig.tight_layout()
    fig.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p4)

    # 5. Pareto Trade-off: F1-Score vs Waktu per 1.000 Dokumen (Log X)
    fig, ax = plt.subplots(figsize=(9.6, 5.1), dpi=300)
    offsets_p5 = {
        "M1_tfidf_kmeans": (10, -4, "left"),
        "M2_sbert_kmeans": (10, -4, "left"),
        "M3_tfidf_cosine": (0, 14, "left"),
        "M4_sbert_cosine": (10, -14, "left"),
        "M5_qwen3_4b": (-10, 14, "right"),
        "M6_gemini31": (10, -4, "left"),
    }
    for (k, lbl), col in zip(urutan, warna):
        w_1k = met[k]["efisiensi"]["estimasi_waktu_1000_detik"]
        f1_s = met[k]["eksternal_300"]["f1_berisiko"]
        dx, dy, ha_al = offsets_p5[k]
        ax.scatter(w_1k, f1_s, s=160, color=col, edgecolors="#141413", linewidth=1.0, zorder=4)
        ax.annotate(
            f"{lbl.replace(chr(10), ' ')}\n(F1={f1_s:.1f}%, {w_1k:.1f}s/1k)",
            xy=(w_1k, f1_s), xytext=(dx, dy),
            textcoords="offset points", ha=ha_al, fontsize=8.0, fontweight="bold", color="#141413",
        )
    ax.set_xscale("log")
    ax.set_xlim(0.35, 13000)
    ax.set_ylim(0, 96)
    ax.set_xlabel("Estimasi Waktu Pemrosesan per 1.000 Situs (Detik, Skala Log; Makin Kiri Makin Cepat)", fontsize=9.4, fontweight="bold")
    ax.set_ylabel("F1-Score Kelas Berisiko (%; Makin Atas Makin Akurat)", fontsize=9.4, fontweight="bold")
    ax.set_title("Analisis Trade-Off Kecepatan Komputasi melawan Kualitas Kategorisasi (M1-M6)", fontsize=10.6, fontweight="bold", pad=10)
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p5 = DIR_GBR_V3 / "gambar_v3_5_tradeoff_akurasi_vs_kecepatan.png"
    fig.tight_layout()
    fig.savefig(p5, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p5)

    # 6. Internal Unsupervised (Silhouette SBERT) vs External Alignment (ARI & F1)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5), dpi=300)
    lbls_short = [lbl.replace("\n", " ") for _, lbl in urutan]
    y_pos = np.arange(len(urutan))
    sil_vals = [met[k]["internal_300"]["ruang_sbert_384d"]["silhouette"] for k, _ in urutan]
    ari_vals = [met[k]["eksternal_300"]["ari"] for k, _ in urutan]
    ax1.barh(y_pos, sil_vals, height=0.55, color="#5A7D95")
    ax1.axvline(0.0, color="#333", lw=0.8)
    for i, v in enumerate(sil_vals):
        if v >= 0:
            ax1.text(v + 0.004, i, f"{v:.4f}", va="center", ha="left", fontsize=8.2, fontweight="bold")
        else:
            ax1.text(v - 0.004, i, f"{v:.4f}", va="center", ha="right", fontsize=8.2, fontweight="bold")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(lbls_short, fontsize=8.5)
    ax1.set_xlim(-0.115, 0.115)
    ax1.set_xlabel("Silhouette Score (Ruang SBERT 384-d)", fontsize=9.2, fontweight="bold")
    ax1.set_title("(a) Kualitas Struktur Internal Tanpa Label", fontsize=10.0, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.barh(y_pos, ari_vals, height=0.55, color="#C85A32")
    ax2.axvline(0.0, color="#333", lw=0.8)
    for i, v in enumerate(ari_vals):
        ax2.text(max(v, 0.0) + 0.012, i, f"{v:.4f}", va="center", ha="left", fontsize=8.2, fontweight="bold")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(["" for _ in lbls_short])
    ax2.set_xlim(-0.04, 0.46)
    ax2.set_xlabel("Adjusted Rand Index (ARI) vs Silver Standard", fontsize=9.2, fontweight="bold")
    ax2.set_title("(b) Kesesuaian Eksternal terhadap Kategori Risiko", fontsize=10.0, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    p6 = DIR_GBR_V3 / "gambar_v3_6_internal_vs_eksternal.png"
    fig.tight_layout()
    fig.savefig(p6, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p6)
    return paths


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY tidak tersedia.")
    client = genai.Client(api_key=api_key, http_options={"timeout": 60000})

    path_silver = DIR_OUT / "silver_standard_300.json"
    path_skal = DIR_OUT / "skalabilitas_29873.json"
    path_emb = DIR_OUT / "emb_sbert_29873.npy"
    path_ids = DIR_OUT / "id_situs_29873.npy"
    for p in (path_silver, path_skal, path_emb, path_ids):
        if not p.exists():
            raise SystemExit(f"ERROR: Prasyarat {p} belum tersedia!")

    silver = json.loads(path_silver.read_text(encoding="utf-8"))
    skal = json.loads(path_skal.read_text(encoding="utf-8"))
    emb_all = np.load(path_emb)
    ids_all = np.load(path_ids)
    id_to_pos = {int(sid): idx for idx, sid in enumerate(ids_all)}

    # Muat teks seragam untuk seluruh 29.873 + 300 uji + 100 dev
    with buat_koneksi_db() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT id_situs, domain, judul, deskripsi_meta, LEFT(teks_bersih, 1500)
            FROM mart_situs_siap_model
            WHERE adalah_konten_unik = TRUE
            ORDER BY id_situs
        """)
        teks_map = {int(r[0]): format_dokumen_seragam(r[1], r[2], r[3], r[4]) for r in cur.fetchall()}

    uji_items = []
    for it in silver["uji_300"]:
        d = dict(it)
        d["teks_seragam"] = teks_map[int(it["id_situs"])]
        d["y_true"] = 1 if it["label_silver"] == "Berisiko" else 0
        uji_items.append(d)

    dev_items = []
    for it in silver["dev_100"]:
        d = dict(it)
        d["teks_seragam"] = teks_map[int(it["id_situs"])]
        d["y_true"] = 1 if it["label_silver"] == "Berisiko" else 0
        dev_items.append(d)

    uji_id_set = {int(x["id_situs"]) for x in uji_items}
    non_test_mask = np.array([int(sid) not in uji_id_set for sid in ids_all], dtype=bool)
    non_test_ids = ids_all[non_test_mask]
    teks_non_test = [teks_map[int(sid)] for sid in non_test_ids]
    emb_non_test = emb_all[non_test_mask]

    uji_pos = np.array([id_to_pos[int(x["id_situs"])] for x in uji_items], dtype=int)
    dev_pos = np.array([id_to_pos[int(x["id_situs"])] for x in dev_items], dtype=int)
    emb_uji = emb_all[uji_pos]
    emb_dev = emb_all[dev_pos]
    teks_uji = [x["teks_seragam"] for x in uji_items]
    teks_dev = [x["teks_seragam"] for x in dev_items]
    y_true_uji = [x["y_true"] for x in uji_items]
    y_true_dev = np.array([x["y_true"] for x in dev_items], dtype=int)

    # Embed 2 deskripsi kelas dengan SBERT (cepat, 1 detik)
    from sentence_transformers import SentenceTransformer
    sbert_cpu = SentenceTransformer(
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        device="cpu",
        local_files_only=True,
    )
    emb_desc = sbert_cpu.encode([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO], normalize_embeddings=True)
    del sbert_cpu

    # ==========================================================================
    # M1: TF-IDF + MiniBatch K-Means (Fit strictly on non_test, cluster naming via disjoint dev_100!)
    # ==========================================================================
    print("\n=== MENGEVALUASI M1-M4 PADA 300 SILVER STANDARD (ZERO LEAKAGE) ===")
    vec_tf = TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True, min_df=2)
    X_tf_nontest = vec_tf.fit_transform(teks_non_test)
    X_tf_uji = vec_tf.transform(teks_uji)
    X_tf_dev = vec_tf.transform(teks_dev)
    X_tf_desc = vec_tf.transform([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO])

    def evaluasi_kmeans_disjoint(X_fit, X_d, X_u, nama: str) -> tuple[list[int], float, dict]:
        runs_u = []
        mapping_info = {}
        pred_utama = None
        for sd in SEEDS_STABILITAS:
            km = MiniBatchKMeans(n_clusters=2, random_state=sd, batch_size=512, n_init=10)
            km.fit(X_fit)
            cd = km.predict(X_d)
            cu = km.predict(X_u)
            # Pemetaan Cluster -> Berisiko (1) / Tidak Berisiko (0) HANYA dari dev_100 (disjoint!)
            p_c0 = float(np.mean(y_true_dev[cd == 0])) if np.any(cd == 0) else 0.0
            p_c1 = float(np.mean(y_true_dev[cd == 1])) if np.any(cd == 1) else 0.0
            cluster_berisiko = 1 if p_c1 >= p_c0 else 0
            yp_u = (cu == cluster_berisiko).astype(int)
            runs_u.append(yp_u)
            if sd == 42:
                pred_utama = yp_u.tolist()
                mapping_info = {
                    "cluster_dipetakan_berisiko": int(cluster_berisiko),
                    "proporsi_berisiko_dev_c0": round(p_c0 * 100.0, 2),
                    "proporsi_berisiko_dev_c1": round(p_c1 * 100.0, 2),
                }
        aris = [adjusted_rand_score(runs_u[i], runs_u[j]) for i in range(len(runs_u)) for j in range(i + 1, len(runs_u))]
        return pred_utama, round(float(np.mean(aris)), 4), mapping_info

    pred_m1, stab_m1_uji, map_m1 = evaluasi_kmeans_disjoint(X_tf_nontest, X_tf_dev, X_tf_uji, "M1")
    pred_m2, stab_m2_uji, map_m2 = evaluasi_kmeans_disjoint(emb_non_test, emb_dev, emb_uji, "M2")

    # M3: TF-IDF + Cosine Similarity
    sims_m3 = cosine_similarity(X_tf_uji, X_tf_desc)
    pred_m3 = (sims_m3[:, 0] >= sims_m3[:, 1]).astype(int).tolist()

    # M4: SBERT + Cosine Similarity
    sims_m4 = emb_uji @ emb_desc.T
    pred_m4 = (sims_m4[:, 0] >= sims_m4[:, 1]).astype(int).tolist()

    # ==========================================================================
    # M5: Ollama Qwen3 4B (300 uji + 50 ulangan untuk stabilitas)
    # ==========================================================================
    peta_m5 = jalankan_m5_ollama(uji_items, DIR_OUT / "pred_M5_qwen3_4b.jsonl", "M5_qwen3_4b")
    peta_m5_run2 = jalankan_m5_ollama(uji_items[:50], DIR_OUT / "pred_M5_qwen3_4b_stab50.jsonl", "M5_stab50")
    pred_m5 = [1 if peta_m5[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items]
    p5_r1 = [1 if peta_m5[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    p5_r2 = [1 if peta_m5_run2[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    stab_m5_ari = round(float(adjusted_rand_score(p5_r1, p5_r2)), 4)
    stab_m5_agr = round(float(np.mean(np.array(p5_r1) == np.array(p5_r2))) * 100.0, 2)

    # ==========================================================================
    # M6: Gemini 3.1 Flash-Lite (300 uji batch=10 + 50 batch=1 untuk konsistensi)
    # ==========================================================================
    peta_m6 = jalankan_m6_gemini(client, uji_items, DIR_OUT / "pred_M6_gemini31.jsonl", ukuran_batch=10, label_run="M6_gemini31")
    peta_m6_b1 = jalankan_m6_gemini(client, uji_items[:50], DIR_OUT / "pred_M6_gemini31_b1_50.jsonl", ukuran_batch=1, label_run="M6_b1_50")
    pred_m6 = [1 if peta_m6[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items]
    p6_r1 = [1 if peta_m6[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    p6_r2 = [1 if peta_m6_b1[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    stab_m6_ari = round(float(adjusted_rand_score(p6_r1, p6_r2)), 4)
    stab_m6_agr = round(float(np.mean(np.array(p6_r1) == np.array(p6_r2))) * 100.0, 2)

    # Ruang evaluasi internal pada 300 situs (SBERT 384-d & TF-IDF SVD 50-d)
    svd300 = TruncatedSVD(n_components=50, random_state=42)
    X_svd_uji = normalize(svd300.fit_transform(X_tf_uji))

    def internal_300(yp: list[int]) -> dict:
        arr = np.array(yp, dtype=int)
        if len(np.unique(arr)) < 2:
            z = {"silhouette": 0.0, "davies_bouldin": 99.0, "calinski_harabasz": 0.0}
            return {"ruang_sbert_384d": z, "ruang_tfidf_svd50d": z}
        return {
            "ruang_sbert_384d": {
                "silhouette": round(float(silhouette_score(emb_uji, arr, metric="cosine")), 4),
                "davies_bouldin": round(float(davies_bouldin_score(emb_uji, arr)), 4),
                "calinski_harabasz": round(float(calinski_harabasz_score(emb_uji, arr)), 2),
            },
            "ruang_tfidf_svd50d": {
                "silhouette": round(float(silhouette_score(X_svd_uji, arr, metric="cosine")), 4),
                "davies_bouldin": round(float(davies_bouldin_score(X_svd_uji, arr)), 4),
                "calinski_harabasz": round(float(calinski_harabasz_score(X_svd_uji, arr)), 2),
            },
        }

    def ketepatan_sub_sumber(yp: list[int]) -> dict:
        grp = {"phish_tif": [], "gambling": [], "piracy": [], "tidak_berisiko": []}
        for it, pr in zip(uji_items, yp):
            s = it["tipe_sumber"]
            benar = int(pr == it["y_true"])
            if it["y_true"] == 0:
                grp["tidak_berisiko"].append(benar)
            elif s in ("openphish", "phishing_database", "hagezi_tif"):
                grp["phish_tif"].append(benar)
            elif s == "hagezi_gambling":
                grp["gambling"].append(benar)
            elif s == "blocklist_piracy":
                grp["piracy"].append(benar)
        return {
            k: {"n": len(v), "benar": sum(v), "ketepatan_persen": round(sum(v) / len(v) * 100.0, 2) if v else 0.0}
            for k, v in grp.items()
        }

    # Hitung efisiensi tiap metode
    def ef_lokal(kode_skal: str) -> dict:
        row_1k = next(r for r in skal["skalabilitas"][kode_skal] if r["n_dokumen"] == 1000)
        row_full = skal["skalabilitas"][kode_skal][-1]
        return {
            "estimasi_waktu_1000_detik": row_1k["waktu_detik"],
            "waktu_29873_detik": row_full["waktu_detik"],
            "throughput_dok_per_detik": row_full["throughput_dok_per_detik"],
            "ram_mb": row_full["ram_mb"],
            "vram_mib": row_full["vram_mib"],
            "biaya_api_usd_per_1000": 0.0,
            "biaya_api_usd_29873": 0.0,
            "valid_json_persen": 100.0,
        }

    lats_m5 = [peta_m5[int(x["id_situs"])]["latensi_ms"] for x in uji_items]
    # Buang 1 situs cold-load pertama untuk throughput warm, tapi catat total aktual juga
    lats_m5_warm = lats_m5[1:] if len(lats_m5) > 1 else lats_m5
    mean_m5_s = statistics.mean(lats_m5_warm) / 1000.0
    tp_m5 = 1.0 / max(mean_m5_s, 1e-6)
    n_dm_f = float(skal["n_konten_unik_datamart"])
    ef_m5 = {
        "median_latensi_ms": round(statistics.median(lats_m5_warm), 1),
        "rata_latensi_ms": round(statistics.mean(lats_m5_warm), 1),
        "p95_latensi_ms": round(float(np.percentile(lats_m5_warm, 95)), 1),
        "total_waktu_300_detik": round(sum(lats_m5) / 1000.0, 1),
        "estimasi_waktu_1000_detik": round(1000.0 / tp_m5, 1),
        "waktu_29873_detik": round(n_dm_f / tp_m5, 1),
        "throughput_dok_per_detik": round(tp_m5, 3),
        "ram_mb": round(max(peta_m5[int(x["id_situs"])]["ram_mb"] for x in uji_items), 1),
        "vram_mib": int(max(peta_m5[int(x["id_situs"])]["vram_mib"] for x in uji_items)),
        "biaya_api_usd_per_1000": 0.0,
        "biaya_api_usd_29873": 0.0,
        "valid_json_persen": round(sum(1 for x in uji_items if peta_m5[int(x["id_situs"])]["valid_json"]) / len(uji_items) * 100.0, 2),
        "rata_token_in": round(statistics.mean(peta_m5[int(x["id_situs"])]["token_input"] for x in uji_items), 1),
        "rata_token_out": round(statistics.mean(peta_m5[int(x["id_situs"])]["token_output"] for x in uji_items), 1),
    }

    lats_m6_situs = [peta_m6[int(x["id_situs"])]["latensi_per_situs_ms"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json")]
    lats_m6_batch = [peta_m6[int(x["id_situs"])]["latensi_batch_ms"] for x in uji_items[::10] if peta_m6[int(x["id_situs"])].get("valid_json") and peta_m6[int(x["id_situs"])]["latensi_batch_ms"] > 0]
    tin_m6 = statistics.mean(peta_m6[int(x["id_situs"])]["token_input"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json"))
    tout_m6 = statistics.mean(peta_m6[int(x["id_situs"])]["token_output"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json"))
    n_m6_blocked = sum(1 for x in uji_items if peta_m6[int(x["id_situs"])].get("api_blocked"))
    mean_m6_s = statistics.mean(lats_m6_situs) / 1000.0
    tp_m6 = 1.0 / max(mean_m6_s, 1e-6)
    # Tarif referensi tier berbayar Gemini Flash-Lite: USD 0,10 / 1M in, USD 0,40 / 1M out
    biaya_1k_m6 = round((tin_m6 * 1000 / 1e6) * 0.10 + (tout_m6 * 1000 / 1e6) * 0.40, 4)
    biaya_29k_m6 = round((tin_m6 * n_dm_f / 1e6) * 0.10 + (tout_m6 * n_dm_f / 1e6) * 0.40, 2)
    ef_m6 = {
        "median_latensi_batch_ms": round(statistics.median(lats_m6_batch), 1),
        "rata_latensi_batch_ms": round(statistics.mean(lats_m6_batch), 1),
        "p95_latensi_batch_ms": round(float(np.percentile(lats_m6_batch, 95)), 1),
        "rata_latensi_per_situs_ms": round(statistics.mean(lats_m6_situs), 1),
        "estimasi_waktu_1000_detik": round(1000.0 / tp_m6, 1),
        "waktu_29873_detik": round(n_dm_f / tp_m6, 1),
        "throughput_dok_per_detik": round(tp_m6, 3),
        "ram_mb": ambil_ram_mb(),
        "vram_mib": 0,
        "rata_token_in": round(tin_m6, 1),
        "rata_token_out": round(tout_m6, 1),
        "biaya_api_usd_per_1000": biaya_1k_m6,
        "biaya_api_usd_29873": biaya_29k_m6,
        "valid_json_persen": round(sum(1 for x in uji_items if peta_m6[int(x["id_situs"])]["valid_json"]) / len(uji_items) * 100.0, 2),
        "diblokir_filter_cloud": n_m6_blocked,
    }

    semua_pred = {
        "M1_tfidf_kmeans": (pred_m1, "TF-IDF + MiniBatch K-Means (Clustering Leksikal)", stab_m1_uji, ef_lokal("M1_tfidf_kmeans"), map_m1),
        "M2_sbert_kmeans": (pred_m2, "Multilingual SBERT + MiniBatch K-Means (Clustering Semantik)", stab_m2_uji, ef_lokal("M2_sbert_kmeans"), map_m2),
        "M3_tfidf_cosine": (pred_m3, "TF-IDF + Cosine Similarity (Kemiripan Leksikal)", 1.0, ef_lokal("M3_tfidf_cosine"), None),
        "M4_sbert_cosine": (pred_m4, "Multilingual SBERT + Cosine Similarity (Kemiripan Semantik)", 1.0, ef_lokal("M4_sbert_cosine"), None),
        "M5_qwen3_4b": (pred_m5, "LLM Lokal Ollama Qwen3 4B (Zero-Shot RTX 3050)", stab_m5_ari, ef_m5, {"kesepakatan_ulangan_50_persen": stab_m5_agr}),
        "M6_gemini31": (pred_m6, "LLM Cloud Gemini 3.1 Flash-Lite (Zero-Shot API)", stab_m6_ari, ef_m6, {"kesepakatan_batch1_vs_10_50_persen": stab_m6_agr}),
    }

    metode_out = {}
    benar_map = {}
    for kode, (yp, nama, stab, ef, extra) in semua_pred.items():
        metode_out[kode] = {
            "nama": nama,
            "eksternal_300": hitung_metrik_2kelas_lengkap(y_true_uji, yp),
            "internal_300": internal_300(yp),
            "per_sub_sumber": ketepatan_sub_sumber(yp),
            "stabilitas_ari": stab,
            "efisiensi": ef,
            "catatan_tambahan": extra,
        }
        benar_map[kode] = [a == b for a, b in zip(y_true_uji, yp)]

    # Uji McNemar berpasangan + Holm-Bonferroni pada 9 pasangan kunci
    pasangan_uji = [
        ("M6_gemini31", "M5_qwen3_4b", "M6 (Gemini 3.1) vs M5 (Ollama Qwen3 4B)"),
        ("M6_gemini31", "M4_sbert_cosine", "M6 (Gemini 3.1) vs M4 (SBERT Cosine)"),
        ("M6_gemini31", "M3_tfidf_cosine", "M6 (Gemini 3.1) vs M3 (TF-IDF Cosine)"),
        ("M6_gemini31", "M2_sbert_kmeans", "M6 (Gemini 3.1) vs M2 (SBERT K-Means)"),
        ("M6_gemini31", "M1_tfidf_kmeans", "M6 (Gemini 3.1) vs M1 (TF-IDF K-Means)"),
        ("M5_qwen3_4b", "M4_sbert_cosine", "M5 (Qwen3 4B) vs M4 (SBERT Cosine)"),
        ("M5_qwen3_4b", "M3_tfidf_cosine", "M5 (Qwen3 4B) vs M3 (TF-IDF Cosine)"),
        ("M4_sbert_cosine", "M3_tfidf_cosine", "M4 (SBERT Cosine) vs M3 (TF-IDF Cosine)"),
        ("M4_sbert_cosine", "M2_sbert_kmeans", "M4 (SBERT Cosine) vs M2 (SBERT K-Means)"),
        ("M2_sbert_kmeans", "M1_tfidf_kmeans", "M2 (SBERT K-Means) vs M1 (TF-IDF K-Means)"),
    ]
    raw_mc = []
    for ka, kb, label_p in pasangan_uji:
        u = uji_mcnemar(benar_map[ka], benar_map[kb])
        u["pasangan"] = label_p
        raw_mc.append(u)
    mc_holm = koreksi_holm_bonferroni(raw_mc, alpha=0.05)

    # Simpan hasil prediksi komparasi 300 situs ke tabel PostgreSQL `hasil_komparasi_v3`
    with buat_koneksi_db() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS hasil_komparasi_v3 (
                urutan_uji INTEGER PRIMARY KEY,
                id_situs BIGINT NOT NULL REFERENCES dim_situs(id_situs),
                domain TEXT NOT NULL,
                tipe_sumber TEXT NOT NULL,
                label_silver TEXT NOT NULL,
                pred_m1_tfidf_kmeans TEXT NOT NULL,
                pred_m2_sbert_kmeans TEXT NOT NULL,
                pred_m3_tfidf_cosine TEXT NOT NULL,
                pred_m4_sbert_cosine TEXT NOT NULL,
                pred_m5_qwen3_4b TEXT NOT NULL,
                pred_m6_gemini31 TEXT NOT NULL,
                alasan_m5 TEXT,
                alasan_m6 TEXT,
                dibuat_pada TIMESTAMPTZ DEFAULT NOW()
            );
            TRUNCATE TABLE hasil_komparasi_v3;
        """)
        for idx_i, it in enumerate(uji_items):
            sid = int(it["id_situs"])
            cur.execute(
                """
                INSERT INTO hasil_komparasi_v3
                    (urutan_uji, id_situs, domain, tipe_sumber, label_silver,
                     pred_m1_tfidf_kmeans, pred_m2_sbert_kmeans, pred_m3_tfidf_cosine,
                     pred_m4_sbert_cosine, pred_m5_qwen3_4b, pred_m6_gemini31, alasan_m5, alasan_m6)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    it["urutan_uji"], sid, it["domain"], it["tipe_sumber"], it["label_silver"],
                    "Berisiko" if pred_m1[idx_i] == 1 else "Tidak Berisiko",
                    "Berisiko" if pred_m2[idx_i] == 1 else "Tidak Berisiko",
                    "Berisiko" if pred_m3[idx_i] == 1 else "Tidak Berisiko",
                    "Berisiko" if pred_m4[idx_i] == 1 else "Tidak Berisiko",
                    "Berisiko" if pred_m5[idx_i] == 1 else "Tidak Berisiko",
                    "Berisiko" if pred_m6[idx_i] == 1 else "Tidak Berisiko",
                    peta_m5[sid]["alasan_singkat"],
                    peta_m6[sid]["alasan_singkat"],
                ),
            )
        conn.commit()

    ringkasan = {
        "waktu_evaluasi": datetime.now(timezone.utc).isoformat(),
        "judul_skripsi": "Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web",
        "n_uji_silver": len(uji_items),
        "n_dev_disjoint": len(dev_items),
        "n_datamart_unik": skal["n_konten_unik_datamart"],
        "metode": metode_out,
        "uji_mcnemar_holm": mc_holm,
        "skalabilitas_ringkas": skal["kualitas_internal_29873"],
    }
    path_json = DIR_OUT / "ringkasan_komparasi_v3.json"
    path_json.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")

    grafik = buat_grafik_komparasi_v3(ringkasan, skal)

    print("\n================ RINGKASAN KOMPARASI 6 METODE (N = 300 SILVER STANDARD) ================")
    for k, v in metode_out.items():
        e = v["eksternal_300"]
        ef = v["efisiensi"]
        print(
            f"  {k:16s} | Acc={e['accuracy']:5.2f}% {e['accuracy_95ci']} | P={e['precision_berisiko']:5.2f}% | "
            f"R={e['recall_berisiko']:5.2f}% | F1={e['f1_berisiko']:5.2f}% | MF1={e['macro_f1']:5.2f}% | "
            f"ARI={e['ari']:6.4f} | NMI={e['nmi']:.4f} | W1k={ef['estimasi_waktu_1000_detik']:6.1f}s | VRAM={ef['vram_mib']}MiB"
        )
    print("\nMCNEMAR + HOLM-BONFERRONI:")
    for u in mc_holm:
        print(
            f"  - {u['pasangan']:42s} | n10={u['a_benar_b_salah']:3d}, n01={u['a_salah_b_benar']:3d} | "
            f"p={u['p_value_exact']:.5f} | holm={u['signifikan_holm']} (thr={u['ambang_holm']})"
        )
    print("\nGRAFIK V3:", [str(p) for p in grafik])
    print("SELESAI! Hasil tersimpan di PostgreSQL (`hasil_komparasi_v3`) &", path_json)


if __name__ == "__main__":
    main()
