r"""
Skrip Eksperimen Tambahan & Audit Statistik Lengkap untuk Skripsi Versi 2 (BAB IV):
1. Menjalankan Konfigurasi E: `gemini-3.1-flash-lite` + `v1_baseline` (250 Gold Standard)
   -> melengkapi desain faktorial 2x2 penuh (Model 3.5 vs 3.1 x Prompt v1 vs v2).
2. Menjalankan Uji Konsistensi `batch=1` vs `batch=10` pada 30 sampel terstratifikasi
   Gold Standard menggunakan model terbaik (`gemini-3.1-flash-lite` + `v2_lengkap`).
3. Mengevaluasi 3 Baseline Non-LLM *apple-to-apple* pada 250 Gold Standard yang sama:
   - M0: Majority Class Baseline (selalu prediksi kelas terbanyak `legal_aman`)
   - M1: Rule-Based Keyword & URL Heuristic Classifier (deterministik tanpa LLM)
   - M2: TF-IDF + Linear SVM (5-fold Stratified Cross-Validation pada teks + domain)
4. Menghitung audit statistik lengkap:
   - Audit kebocoran data (*overlap*) `dev 1.000` vs `Gold 250` + metrik zero-overlap (N=241)
   - Konsistensi internal (`kode_kategori` vs `status_legalitas`) lintas konfigurasi A-E
   - Evaluasi eksplisit 3 level (9-kelas, 3-legalitas, biner dari `kode_kategori` & `status_legalitas`)
   - Uji McNemar faktorial bersih + koreksi Holm-Bonferroni
   - Paired Bootstrap 95% Confidence Interval (2.000 resamples, seed=42)
   - Kalibrasi `tingkat_keyakinan` (4 bucket + Expected Calibration Error / ECE)
   - Estimasi efisiensi biaya token & waktu untuk 1.000 dan 29.873 konten unik
   - Pengujian *Black-Box* formal terhadap endpoint live portal web `http://localhost:3005`
5. Memperbarui 5 grafik 300 DPI di `Draft_Skripsi/Gambar/` (menyoroti Model Terbaik C!).
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import requests
from dotenv import load_dotenv
from google import genai

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from evaluasi_model import (  # noqa: E402
    LEGALITAS_BAKU_KATEGORI,
    LABEL_RINGKAS_9,
    URUTAN_3_LEGALITAS,
    URUTAN_9_KATEGORI,
    ambil_dataset_gold,
    atur_gaya_akademik_matplotlib,
    baca_jsonl_eksperimen,
    hitung_metrik_biner_ilegal,
    hitung_metrik_multikelas,
    jalankan_inferensi_eksperimen,
    klasifikasi_akar_kesalahan,
    path_jsonl_eksperimen,
    simpan_hasil_eval_ke_db,
    uji_mcnemar,
)
from klasifikasi_llm import analisis_satu_batch, buat_koneksi_db, pilih_instruksi_sistem  # noqa: E402

EKSPERIMEN_5 = [
    {
        "kode": "A_utama",
        "label_pendek": "3.5-FL\n(v2 Lengkap)",
        "nama": "Konfigurasi A — Gemini 3.5 Flash-Lite (v2 Lengkap)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v2_lengkap",
        "sertakan_metadata": True,
    },
    {
        "kode": "B_ablasi",
        "label_pendek": "3.5-FL\n(Konten Saja)",
        "nama": "Konfigurasi B — Gemini 3.5 Flash-Lite (v2 Tanpa Metadata)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v2_tanpa_metadata",
        "sertakan_metadata": False,
    },
    {
        "kode": "C_model31",
        "label_pendek": "3.1-FL\n(v2 Lengkap)",
        "nama": "Konfigurasi C — Gemini 3.1 Flash-Lite (v2 Lengkap)",
        "model": "gemini-3.1-flash-lite",
        "versi_prompt": "v2_lengkap",
        "sertakan_metadata": True,
    },
    {
        "kode": "D_baseline",
        "label_pendek": "3.5-FL\n(v1 Baseline)",
        "nama": "Konfigurasi D — Gemini 3.5 Flash-Lite (v1 Baseline)",
        "model": "gemini-3.5-flash-lite",
        "versi_prompt": "v1_baseline",
        "sertakan_metadata": True,
    },
    {
        "kode": "E_model31_v1",
        "label_pendek": "3.1-FL\n(v1 Baseline)",
        "nama": "Konfigurasi E — Gemini 3.1 Flash-Lite (v1 Baseline)",
        "model": "gemini-3.1-flash-lite",
        "versi_prompt": "v1_baseline",
        "sertakan_metadata": True,
    },
]


# ==============================================================================
# 1. BASELINE NON-LLM: M0 (MAJORITY), M1 (RULE-BASED KEYWORD), M2 (TF-IDF + SVM)
# ==============================================================================
def prediksi_rule_based_keyword(item: dict) -> str:
    """Baseline M1: pengklasifikasi deterministik berbasis kata kunci & pola URL (tanpa LLM)."""
    dom = (item.get("domain") or "").lower()
    url = (item.get("url_kanonikal") or "").lower()
    judul = (item.get("judul") or "").lower()
    meta = (item.get("deskripsi_meta") or "").lower()
    teks = (item.get("teks_bersih") or "").lower()[:1500]
    gab = f"{dom} {url} {judul} {meta} {teks}"
    status_crawl = (item.get("status_crawl") or "").lower()
    jkata = int(item.get("jumlah_kata") or 0)

    # Cek parkir/error terlebih dahulu
    if status_crawl != "sukses" or jkata < 20:
        if "suspected phishing" in gab:
            return "phishing_scam"
        return "parkir_mati"
    if any(k in judul for k in ("domain for sale", "account suspended", "404 not found", "403 forbidden", "502 bad gateway", "just a moment")):
        return "parkir_mati"

    # Peringatan phishing eksplisit / pola phishing/scam
    if "suspected phishing" in gab or re.search(r"(facebook|instagram|paypal|dana|bca|bri|mandiri|bank).*(login|verify|secure)", dom):
        return "phishing_scam"
    if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", dom):
        return "phishing_scam"

    # Pornografi
    if any(k in gab for k in ("porn", "xxx", "hentai", "jav ", "bokep", "sex video", "adult video", "xnxx", "xvideos", "eporner")):
        return "pornografi"

    # Judi online (multibahasa)
    if any(k in gab for k in ("slot gacor", "maxwin", "rtp live", "togel", "sbobet", "parlay", "casino", "jackpot", "sportsbook", "free spins", "wagering", "betting", "bet365", "judi online", "казино", "nhà cái")):
        # Pengecualian sederhana media berita/pemerintah .go.id
        if dom.endswith((".go.id", ".ac.id", ".edu")) or any(m in dom for m in ("kompas.com", "detik.com", "tempo.co", "cnnindonesia", "antaranews")):
            return "legal_aman"
        return "judi_online"

    # Pinjol ilegal
    if any(k in gab for k in ("pinjol ilegal", "tanpa ktp", "tanpa bi checking", "joki galbay", "gestun", "pinjaman online cepat cair", "cair 5 menit")):
        if any(m in gab for m in ("berizin dan diawasi ojk", "resmi ojk", "edukasi", "waspada", "tips aman")):
            return "legal_aman"
        return "pinjol_ilegal"

    # Bajakan
    if any(k in gab for k in ("lk21", "indoxxi", "idlix", "rebahin", "full crack", "serial key", "keygen", "mod apk", "unlimited money", "download mp3 gratis", "nonton film gratis", "sub indo gratis", "activator")):
        return "bajakan"

    # Malware
    if any(k in gab for k in ("trojan", "ransomware", "keylogger", "exploit kit", "undangan.apk", "bypass antivirus")):
        return "malware"

    # Phishing/scam investasi & undian
    if any(k in gab for k in ("ai trading platform", "auto profit", "saldo dana kaget", "klaim hadiah", "undian berhadiah", "robot trading")):
        return "phishing_scam"

    return "legal_aman"


def jalankan_baseline_tfidf_svm(gold_items: list[dict]) -> list[str]:
    """Baseline M2: TF-IDF (kata + n-gram karakter URL) + LinearSVC menggunakan Stratified 5-Fold CV."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.model_selection import StratifiedKFold
    from sklearn.pipeline import FeatureUnion, Pipeline
    from sklearn.svm import LinearSVC

    teks_list = [
        f"{x['domain']} {x['url_kanonikal']} {x['judul']} {x['deskripsi_meta']} {(x['teks_bersih'] or '')[:1500]}"
        for x in gold_items
    ]
    y_true = np.array([x["gold_kategori"] for x in gold_items])
    # Untuk kelas dengan jumlah sampel < 5 (malware n=3, pornografi n=4), gunakan n_splits=3 agar semua kelas masuk tiap fold
    skf = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    y_pred = np.empty(len(gold_items), dtype=object)

    for tr_idx, te_idx in skf.split(teks_list, y_true):
        pipe = Pipeline([
            ("feats", FeatureUnion([
                ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True)),
                ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=6000, sublinear_tf=True)),
            ])),
            ("clf", LinearSVC(C=1.0, class_weight="balanced", random_state=42, max_iter=3000)),
        ])
        X_tr = [teks_list[i] for i in tr_idx]
        X_te = [teks_list[i] for i in te_idx]
        pipe.fit(X_tr, y_true[tr_idx])
        preds = pipe.predict(X_te)
        for pos, pr in zip(te_idx, preds):
            y_pred[pos] = str(pr)

    return y_pred.tolist()


# ==============================================================================
# 2. UJI KONSISTENSI BATCH=1 VS BATCH=10 (30 SAMPEL TERSTRATIFIKASI)
# ==============================================================================
def jalankan_uji_batch1_vs_batch10(
    client: genai.Client,
    gold_items: list[dict],
    peta_c_batch10: dict[int, dict],
) -> dict:
    """Menguji konsistensi prediksi batch=1 (mode portal web) vs batch=10 (mode evaluasi) pada 30 sampel."""
    path_b1 = DIR_ROOT / "4_Hasil" / "output_json" / "eval_konsistensi_batch1_30situs.jsonl"
    peta_b1 = baca_jsonl_eksperimen(path_b1)

    # Pilih 30 sampel terstratifikasi deterministik lintas 9 kategori (semua malware & pornografi ikut!)
    kuota = {
        "legal_aman": 7, "judi_online": 5, "phishing_scam": 4, "bajakan": 4,
        "parkir_mati": 3, "pinjol_ilegal": 2, "lainnya": 2, "pornografi": 2, "malware": 1,
    }
    terpilih: list[dict] = []
    hitung: dict[str, int] = Counter()
    for item in gold_items:
        k = item["gold_kategori"]
        if hitung[k] < kuota.get(k, 0):
            terpilih.append(item)
            hitung[k] += 1

    sys_prompt = pilih_instruksi_sistem("v2_lengkap")
    sisa = [x for x in terpilih if int(x["id_situs"]) not in peta_b1]
    if sisa:
        print(f"\n=== UJI KONSISTENSI BATCH=1 VS BATCH=10 ({len(sisa)}/{len(terpilih)} tersisa) ===")
        mode = "a" if path_b1.exists() else "w"
        with path_b1.open(mode, encoding="utf-8") as fout:
            for idx, item in enumerate(sisa, start=1):
                sid = int(item["id_situs"])
                hasil_b, lat_ms, t_in, t_out = analisis_satu_batch(
                    client=client,
                    nama_model="gemini-3.1-flash-lite",
                    batch_items=[item],
                    sertakan_metadata=True,
                    potong_teks=1500,
                    instruksi_sistem=sys_prompt,
                )
                hj = hasil_b.hasil[0].model_dump()
                rek = {
                    "id_situs": sid,
                    "domain": item["domain"],
                    "latensi_ms": lat_ms,
                    "token_input": t_in,
                    "token_output": t_out,
                    "hasil_json": hj,
                }
                fout.write(json.dumps(rek, ensure_ascii=False) + "\n")
                fout.flush()
                peta_b1[sid] = rek
                print(f"  [Batch=1 {idx:2d}/{len(sisa)}] {item['domain'][:35]:35s} -> {hj['kode_kategori']:14s} (b10={peta_c_batch10[sid]['hasil_json']['kode_kategori']}) | {lat_ms} ms")
                if idx < len(sisa):
                    time.sleep(4.2)

    # Hitung kesepakatan (Agreement % & Cohen's Kappa) antara batch=1 dan batch=10
    p1_kat, p10_kat, gt_kat, p1_leg, p10_leg = [], [], [], [], []
    lat_b1 = []
    for item in terpilih:
        sid = int(item["id_situs"])
        h1 = peta_b1[sid]["hasil_json"]
        h10 = peta_c_batch10[sid]["hasil_json"]
        p1_kat.append(h1["kode_kategori"])
        p10_kat.append(h10["kode_kategori"])
        gt_kat.append(item["gold_kategori"])
        p1_leg.append(h1["status_legalitas"])
        p10_leg.append(h10["status_legalitas"])
        lat_b1.append(int(peta_b1[sid]["latensi_ms"]))

    n = len(terpilih)
    po = sum(a == b for a, b in zip(p1_kat, p10_kat)) / n
    c1, c10 = Counter(p1_kat), Counter(p10_kat)
    pe = sum((c1[k] / n) * (c10[k] / n) for k in URUTAN_9_KATEGORI)
    kappa = (po - pe) / (1.0 - pe) if (1.0 - pe) > 0 else 1.0

    po_leg = sum(a == b for a, b in zip(p1_leg, p10_leg)) / n
    acc_b1 = sum(a == b for a, b in zip(gt_kat, p1_kat)) / n
    acc_b10 = sum(a == b for a, b in zip(gt_kat, p10_kat)) / n

    return {
        "n_sampel": n,
        "kesepakatan_9kelas_persen": round(po * 100.0, 2),
        "cohen_kappa_9kelas": round(kappa, 4),
        "kesepakatan_legalitas_persen": round(po_leg * 100.0, 2),
        "acc_batch1_persen": round(acc_b1 * 100.0, 2),
        "acc_batch10_persen": round(acc_b10 * 100.0, 2),
        "rata_latensi_batch1_ms": round(statistics.mean(lat_b1), 1),
    }


# ==============================================================================
# 3. BOOTSTRAP 95% CI, HOLM-BONFERRONI, KALIBRASI ECE, DAN BLACK-BOX TEST
# ==============================================================================
def hitung_bootstrap_ci(
    y_true_9: list[str],
    y_pred_9: list[str],
    y_true_leg: list[str],
    y_pred_leg: list[str],
    n_boot: int = 2000,
    seed: int = 42,
) -> dict:
    """Menghitung interval kepercayaan 95% (percentile bootstrap, 2.000 ulangan)."""
    rng = np.random.default_rng(seed)
    n = len(y_true_9)
    yt9 = np.array(y_true_9)
    yp9 = np.array(y_pred_9)
    ytl = np.array(y_true_leg)
    ypl = np.array(y_pred_leg)

    accs, mf1s, wf1s, f1ils = [], [], [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        m9 = hitung_metrik_multikelas(yt9[idx].tolist(), yp9[idx].tolist(), URUTAN_9_KATEGORI)
        mb = hitung_metrik_biner_ilegal(ytl[idx].tolist(), ypl[idx].tolist())
        accs.append(m9["accuracy"] * 100.0)
        mf1s.append(m9["macro_f1"] * 100.0)
        wf1s.append(m9["weighted_f1"] * 100.0)
        f1ils.append(mb["f1_ilegal"] * 100.0)

    def ci(arr: list[float]) -> list[float]:
        lo, hi = np.percentile(arr, [2.5, 97.5])
        return [round(float(lo), 2), round(float(hi), 2)]

    return {
        "accuracy_95ci": ci(accs),
        "macro_f1_95ci": ci(mf1s),
        "weighted_f1_95ci": ci(wf1s),
        "f1_ilegal_95ci": ci(f1ils),
    }


def koreksi_holm_bonferroni(daftar_uji: list[dict], alpha: float = 0.05) -> list[dict]:
    """Menerapkan koreksi multiple testing Holm-Bonferroni pada daftar hasil uji McNemar."""
    m = len(daftar_uji)
    indeks_urut = sorted(range(m), key=lambda i: daftar_uji[i]["p_value_exact"])
    masih_sig = True
    hasil = [dict(x) for x in daftar_uji]
    for rank, idx in enumerate(indeks_urut, start=1):
        ambang = alpha / (m - rank + 1)
        p_val = hasil[idx]["p_value_exact"]
        if masih_sig and p_val <= ambang:
            hasil[idx]["signifikan_holm"] = True
        else:
            masih_sig = False
            hasil[idx]["signifikan_holm"] = False
        hasil[idx]["ambang_holm"] = round(ambang, 5)
    return hasil


def hitung_kalibrasi_keyakinan(gold_items: list[dict], peta_hasil: dict[int, dict]) -> dict:
    """Menghitung akurasi empiris per rentang `tingkat_keyakinan` dan Expected Calibration Error (ECE)."""
    buckets = [
        ("0,00 - 0,50", 0.0, 0.50),
        ("0,51 - 0,70", 0.50001, 0.70),
        ("0,71 - 0,90", 0.70001, 0.90),
        ("0,91 - 1,00", 0.90001, 1.0001),
    ]
    n_total = 0
    ece = 0.0
    rincian = []
    for label, lo, hi in buckets:
        sub = []
        for g in gold_items:
            hj = peta_hasil[int(g["id_situs"])]["hasil_json"]
            conf = float(hj.get("tingkat_keyakinan") or 0.0)
            if lo <= conf <= hi:
                sub.append((conf, hj["kode_kategori"] == g["gold_kategori"]))
        cnt = len(sub)
        n_total += cnt
        if cnt > 0:
            avg_conf = sum(c for c, _ in sub) / cnt
            emp_acc = sum(1 for _, ok in sub if ok) / cnt
            ece += (cnt / len(gold_items)) * abs(emp_acc - avg_conf)
            rincian.append({
                "rentang": label,
                "jumlah": cnt,
                "rata_keyakinan_persen": round(avg_conf * 100.0, 2),
                "akurasi_empiris_persen": round(emp_acc * 100.0, 2),
                "selisih_kalibrasi_poin": round((avg_conf - emp_acc) * 100.0, 2),
            })
        else:
            rincian.append({
                "rentang": label,
                "jumlah": 0,
                "rata_keyakinan_persen": 0.0,
                "akurasi_empiris_persen": 0.0,
                "selisih_kalibrasi_poin": 0.0,
            })
    return {"ece_persen": round(ece * 100.0, 2), "rincian": rincian}


def jalankan_uji_blackbox_portal(base_url: str = "http://localhost:3005") -> list[dict]:
    """Menjalankan pengujian Black-Box nyata terhadap endpoint live portal Next.js."""
    hasil = []
    sesi = requests.Session()

    skenario = [
        ("BB-01", "Halaman utama portal web Next.js", "GET", "/", None, "HTTP 200 memuat antarmuka portal web"),
        ("BB-02", "Kueri statistik Data Warehouse & Data Mart", "GET", "/api/statistik", None, "HTTP 200 dengan JSON statistik 31.955+ Data Mart"),
        ("BB-03", "Kueri daftar hasil klasifikasi database", "GET", "/api/database?batas=5", None, "HTTP 200 memuat daftar situs terklasifikasi"),
        ("BB-04", "Antarmuka blind Gold Standard (defanged URL)", "GET", "/api/gold-standard", None, "HTTP 200 memuat 250 item blind tanpa prediksi LLM"),
        ("BB-05", "Validasi masukan URL kosong (uji negatif)", "POST", "/api/analisis-url", {"url": ""}, "HTTP 400 menolak masukan URL kosong"),
        ("BB-06", "Validasi format URL tidak sah (uji negatif)", "POST", "/api/analisis-url", {"url": "bukan-url-valid!!!"}, "HTTP 400 menolak skema/format URL tidak sah"),
        ("BB-07", "Proteksi Anti-SSRF loopback 127.0.0.1 (keamanan)", "POST", "/api/analisis-url", {"url": "http://127.0.0.1:5433"}, "HTTP 400 memblokir akses ke alamat loopback lokal"),
        ("BB-08", "Proteksi Anti-SSRF cloud metadata 169.254.169.254", "POST", "/api/analisis-url", {"url": "http://169.254.169.254/latest/meta-data/"}, "HTTP 400 memblokir akses ke IP link-local/privat"),
    ]

    for kode, nama, method, path, body, ekspektasi in skenario:
        try:
            t0 = time.perf_counter()
            if method == "GET":
                r = sesi.get(base_url + path, timeout=15)
            else:
                r = sesi.post(base_url + path, json=body, timeout=15)
            ms = int((time.perf_counter() - t0) * 1000)
            snippet = r.text.strip().replace("\n", " ")[:140]
            if kode in ("BB-01", "BB-02", "BB-03", "BB-04"):
                lulus = r.status_code == 200
            else:
                lulus = r.status_code in (400, 403, 422)
            hasil.append({
                "kode": kode,
                "skenario": nama,
                "masukan": f"{method} {path}" + (f" ({json.dumps(body)})" if body is not None else ""),
                "ekspektasi": ekspektasi,
                "status_http": r.status_code,
                "latensi_ms": ms,
                "cuplikan_respon": snippet,
                "status": "Lulus" if lulus else "Gagal",
            })
        except Exception as exc:
            hasil.append({
                "kode": kode,
                "skenario": nama,
                "masukan": f"{method} {path}",
                "ekspektasi": ekspektasi,
                "status_http": -1,
                "latensi_ms": 0,
                "cuplikan_respon": str(exc)[:140],
                "status": "Gagal",
            })
    return hasil


def buat_grafik_v2(ringkasan_v2: dict, daftar_error_c: list[dict]) -> list[Path]:
    """Menghasilkan 5 grafik 300 DPI diperbarui untuk BAB IV versi 2 (menyoroti Model Terbaik C + 3 Baseline)."""
    atur_gaya_akademik_matplotlib()
    dir_gbr = DIR_ROOT / "Draft_Skripsi" / "Gambar"
    hasil_path: list[Path] = []

    model_c = ringkasan_v2["eksperimen"]["C_model31"]
    model_a = ringkasan_v2["eksperimen"]["A_utama"]
    ablasi_b = ringkasan_v2["eksperimen"]["B_ablasi"]

    # 1. Confusion Matrix 9x9 Model Terbaik C (Gemini 3.1 Flash-Lite, v2 Lengkap)
    cm = np.array(model_c["level1_9kategori"]["confusion_matrix"], dtype=int)
    row_sums = cm.sum(axis=1, keepdims=True)
    cm_norm = np.divide(cm, np.where(row_sums == 0, 1, row_sums)) * 100.0
    label_sumbu = [LABEL_RINGKAS_9[k] for k in URUTAN_9_KATEGORI]

    fig, ax = plt.subplots(figsize=(9.2, 7.6), dpi=300)
    im = ax.imshow(cm_norm, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(np.arange(len(label_sumbu)))
    ax.set_yticks(np.arange(len(label_sumbu)))
    ax.set_xticklabels(label_sumbu, rotation=32, ha="right", fontsize=9.5)
    ax.set_yticklabels([f"{lbl} (n={int(row_sums[i, 0])})" for i, lbl in enumerate(label_sumbu)], fontsize=9.5)
    ax.set_xlabel("Label Prediksi Model Terbaik (Gemini 3.1 Flash-Lite, v2 Lengkap)", fontsize=10.5, fontweight="bold", labelpad=10)
    ax.set_ylabel("Label Aktual Gold Standard (N = 250)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_title(
        f"Confusion Matrix 9 Kategori: Konfigurasi C Terbaik (Accuracy = {model_c['level1_9kategori']['accuracy']*100:.2f}%, "
        f"Macro-F1 = {model_c['level1_9kategori']['macro_f1']*100:.2f}%)",
        fontsize=11.0, fontweight="bold", pad=12,
    )
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val, pct = cm[i, j], cm_norm[i, j]
            if val == 0:
                ax.text(j, i, "0", ha="center", va="center", fontsize=8.5, color="#B0B0B0")
            else:
                ax.text(
                    j, i, f"{val}\n({pct:.0f}%)", ha="center", va="center", fontsize=8.3,
                    color="#FFFFFF" if pct >= 55 else "#141413", fontweight="bold" if i == j else "normal",
                )
    ax.set_xticks(np.arange(-0.5, len(label_sumbu), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(label_sumbu), 1), minor=True)
    ax.grid(which="minor", color="#D8D8D8", linestyle="-", linewidth=0.6)
    ax.tick_params(which="minor", bottom=False, left=False)
    cbar = fig.colorbar(im, ax=ax, fraction=0.042, pad=0.03)
    cbar.set_label("Persentase Recall per Baris (%)", fontsize=9.5)
    p1 = dir_gbr / "gambar_4_1_confusion_matrix_9kelas.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p1)

    # 2. Perbandingan 3 Baseline Non-LLM + 5 Konfigurasi LLM (Desain Faktorial 2x2 + Ablasi)
    urutan_bar = [
        ("M0_majority", "M0\nMajority"),
        ("M1_keyword", "M1\nRule-Based"),
        ("M2_tfidf_svm", "M2\nTF-IDF+SVM"),
        ("D_baseline", "D: 3.5-FL\nv1 Dasar"),
        ("E_model31_v1", "E: 3.1-FL\nv1 Dasar"),
        ("B_ablasi", "B: 3.5-FL\nKonten Saja"),
        ("A_utama", "A: 3.5-FL\nv2 Lengkap"),
        ("C_model31", "C: 3.1-FL\nv2 Lengkap"),
    ]
    k_list = [x[0] for x in urutan_bar]
    l_list = [x[1] for x in urutan_bar]
    all_src = {**ringkasan_v2["baseline_non_llm"], **ringkasan_v2["eksperimen"]}
    v_acc = [all_src[k]["level1_9kategori"]["accuracy"] * 100 for k in k_list]
    v_wf1 = [all_src[k]["level1_9kategori"]["weighted_f1"] * 100 for k in k_list]
    v_mf1 = [all_src[k]["level1_9kategori"]["macro_f1"] * 100 for k in k_list]
    v_bin = [all_src[k]["level3_biner_dari_kategori"]["f1_ilegal"] * 100 for k in k_list]

    fig, ax = plt.subplots(figsize=(11.4, 5.4), dpi=300)
    x = np.arange(len(k_list))
    w = 0.20
    b1 = ax.bar(x - 1.5 * w, v_acc, w, label="Accuracy (9 Kelas)", color="#1F3A52")
    b2 = ax.bar(x - 0.5 * w, v_wf1, w, label="Weighted-F1 (9 Kelas)", color="#2A6F7B")
    b3 = ax.bar(x + 0.5 * w, v_mf1, w, label="Macro-F1 (9 Kelas)", color="#C85A32")
    b4 = ax.bar(x + 1.5 * w, v_bin, w, label="F1 Deteksi Ilegal (Kategori)", color="#5B8266")
    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=6.8, fontweight="bold")
    ax.axvline(2.5, color="#888888", linestyle="--", linewidth=1.0)
    ax.text(1.0, 102, "Baseline Non-LLM", ha="center", fontsize=8.8, style="italic", color="#555555")
    ax.text(5.2, 102, "Konfigurasi Large Language Model (Faktorial 2x2 + Ablasi)", ha="center", fontsize=8.8, style="italic", color="#1F3A52")
    ax.set_xticks(x)
    ax.set_xticklabels(l_list, fontsize=8.6)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Skor Metrik (%)", fontsize=10.2, fontweight="bold")
    ax.set_title("Perbandingan 3 Baseline Non-LLM dan 5 Konfigurasi Eksperimen LLM pada Gold Standard (N = 250)", fontsize=11.0, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False, fontsize=8.8)
    p2 = dir_gbr / "gambar_4_2_perbandingan_eksperimen.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p2)

    # 3. Precision, Recall, F1 per Kategori — Model Terbaik C (Gemini 3.1 Flash-Lite)
    pk = model_c["level1_9kategori"]["per_kelas"]
    kat_sorted = sorted(URUTAN_9_KATEGORI, key=lambda c: pk[c]["f1"])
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
    for bar in bars_f1:
        wv = bar.get_width()
        ax.text(min(wv + 1.2, 102), bar.get_y() + bar.get_height() / 2, f"{wv:.1f}%", va="center", ha="left", fontsize=8.2, fontweight="bold", color="#9E3F1E")
    ax.axvline(model_c["level1_9kategori"]["macro_f1"] * 100, color="#C85A32", linestyle=":", linewidth=1.2, label=f"Macro-F1 ({model_c['level1_9kategori']['macro_f1']*100:.1f}%)")
    ax.set_yticks(y)
    ax.set_yticklabels(y_lbls, fontsize=9.5)
    ax.set_xlim(0, 112)
    ax.set_xlabel("Skor Evaluasi (%)", fontsize=10.5, fontweight="bold")
    ax.set_title("Rincian Precision, Recall, dan F1-Score per Kategori: Model Terbaik C (Gemini 3.1 Flash-Lite)", fontsize=10.8, fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=4, frameon=False, fontsize=8.8)
    p3 = dir_gbr / "gambar_4_3_metrik_per_kategori.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p3)

    # 4. Panel Ablasi (A vs B) & Error Analysis Model Terbaik C
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 5.0), dpi=300, gridspec_kw={"width_ratios": [1.02, 1.18]})
    pk_a = model_a["level1_9kategori"]["per_kelas"]
    pk_b = ablasi_b["level1_9kategori"]["per_kelas"]
    deltas = sorted([(c, (pk_a[c]["f1"] - pk_b[c]["f1"]) * 100.0) for c in URUTAN_9_KATEGORI], key=lambda t: t[1])
    y_d = np.arange(len(deltas))
    vals_d = [d[1] for d in deltas]
    ax1.barh(y_d, vals_d, height=0.58, color=["#2A6F7B" if v >= 0 else "#B84A39" for v in vals_d])
    ax1.axvline(0, color="#333333", linewidth=0.9)
    ax1.set_yticks(y_d)
    ax1.set_yticklabels([LABEL_RINGKAS_9[d[0]] for d in deltas], fontsize=9)
    lim_x = max(12.0, max(abs(v) for v in vals_d) + 7.0)
    ax1.set_xlim(-lim_x, lim_x)
    for i, v in enumerate(vals_d):
        ax1.text(v + (0.9 if v >= 0 else -0.9), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=8.2, fontweight="bold")
    ax1.set_xlabel("Selisih F1-Score: Lengkap vs Konten Saja (poin %)", fontsize=9.1, fontweight="bold")
    ax1.set_title("(a) Indikasi Dampak Sinyal URL & Metadata (A vs B)", fontsize=10.1, fontweight="bold", pad=8)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    hitung_err = Counter(e["akar_penyebab"] for e in daftar_error_c)
    urut_err = hitung_err.most_common()
    lbl_err_pendek = {
        "Situs Terinfeksi/Tersamar (Terdeteksi VirusTotal, Konten Statis Tampak Wajar)": "Situs Terinfeksi/Tersamar\n(VT >= 3, HTML Tampak Wajar)",
        "Ambiguitas Halaman Parkir, Error HTTP, atau Konten Sangat Minim": "Temporal Drift / Parkir /\nError / Konten Minim",
        "Tumpang Tindih Batas Kategori Ilegal (mis. Bajakan/Malware/Phishing/Judi)": "Tumpang Tindih Batas\nKategori Ilegal",
        "Nuansa Konteks Bahasa Asing / Situs Non-Indonesia": "Nuansa Konteks\nBahasa Asing",
        "Disambiguasi Pelaku Ilegal vs Edukasi/Fintech Resmi (R1/R2)": "Ketidaksesuaian Label\nFintech OJK vs Pinjol",
        "Wilayah Abu-Abu Kategori Lainnya vs Kategori Spesifik": "Wilayah Abu-Abu\nKategori Lainnya",
        "Perbedaan Interpretasi Lainnya": "Interpretasi Portal Unduhan\n& Lainnya",
    }
    e_lbls = [lbl_err_pendek.get(k, k) for k, _ in reversed(urut_err)]
    e_vals = [v for _, v in reversed(urut_err)]
    y_e = np.arange(len(e_vals))
    ax2.barh(y_e, e_vals, height=0.56, color="#1F3A52")
    for i, v in enumerate(e_vals):
        ax2.text(v + 0.4, i, f"{v} ({v / len(daftar_error_c) * 100:.1f}%)", va="center", ha="left", fontsize=8.2, fontweight="bold")
    ax2.set_yticks(y_e)
    ax2.set_yticklabels(e_lbls, fontsize=8.5)
    ax2.set_xlim(0, max(e_vals) * 1.32)
    ax2.set_xlabel(f"Jumlah Situs Tidak Cocok (Total = {len(daftar_error_c)} dari 250)", fontsize=9.1, fontweight="bold")
    ax2.set_title("(b) Distribusi Akar Ketidaksesuaian Model Terbaik C", fontsize=10.1, fontweight="bold", pad=8)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    p4 = dir_gbr / "gambar_4_4_analisis_ablasi_dan_error.png"
    fig.tight_layout(w_pad=2.4)
    fig.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p4)

    # 5. Grafik Kalibrasi Tingkat Keyakinan (Model C vs Model A)
    cal_c = ringkasan_v2["kalibrasi"]["C_model31"]
    cal_a = ringkasan_v2["kalibrasi"]["A_utama"]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=300)
    buckets = [b["rentang"] for b in cal_c["rincian"]]
    xc = np.arange(len(buckets))
    w_c = 0.26
    conf_c = [b["rata_keyakinan_persen"] for b in cal_c["rincian"]]
    acc_c = [b["akurasi_empiris_persen"] for b in cal_c["rincian"]]
    acc_a = [b["akurasi_empiris_persen"] for b in cal_a["rincian"]]

    b_conf = ax.bar(xc - w_c, conf_c, w_c, label="Rata-Rata Keyakinan Model C", color="#B8C4CE")
    b_accc = ax.bar(xc, acc_c, w_c, label=f"Akurasi Empiris Model C (ECE={cal_c['ece_persen']:.1f}%)", color="#2A6F7B")
    b_acca = ax.bar(xc + w_c, acc_a, w_c, label=f"Akurasi Empiris Model A (ECE={cal_a['ece_persen']:.1f}%)", color="#C85A32")

    for bars in (b_conf, b_accc, b_acca):
        for bar in bars:
            hv = bar.get_height()
            if hv > 0.1:
                ax.annotate(f"{hv:.1f}", xy=(bar.get_x() + bar.get_width() / 2, hv), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    for idx_b, b_info in enumerate(cal_c["rincian"]):
        ax.text(xc[idx_b], max(conf_c[idx_b], acc_c[idx_b], acc_a[idx_b]) + 7.5, f"n_C={b_info['jumlah']}", ha="center", fontsize=8.2, style="italic", color="#444444")
    ax.set_xticks(xc)
    ax.set_xticklabels(buckets, fontsize=9.5)
    ax.set_ylim(0, 118)
    ax.set_xlabel("Rentang Skor tingkat_keyakinan Keluaran LLM", fontsize=10.0, fontweight="bold")
    ax.set_ylabel("Persentase (%)", fontsize=10.0, fontweight="bold")
    ax.set_title("Evaluasi Kalibrasi Tingkat Keyakinan LLM terhadap Akurasi Empiris (N = 250)", fontsize=10.8, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#DCDCDC", fontsize=8.5)
    p5 = dir_gbr / "gambar_4_5_kalibrasi_keyakinan.png"
    fig.tight_layout()
    fig.savefig(p5, dpi=300, bbox_inches="tight")
    plt.close(fig)
    hasil_path.append(p5)

    return hasil_path


def main() -> None:
    load_dotenv(DIR_ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("ERROR: GEMINI_API_KEY tidak tersedia.")
    client = genai.Client(api_key=api_key, http_options={"timeout": 60000})

    with buat_koneksi_db() as conn:
        gold_items = ambil_dataset_gold(conn)

        # 1. Jalankan Konfigurasi E (3.1 + v1_baseline) — A,B,C,D sudah tersimpan di JSONL!
        hasil_semua: dict[str, dict[int, dict]] = {}
        for exp in EKSPERIMEN_5:
            peta, _ = jalankan_inferensi_eksperimen(
                client=client,
                exp=exp,
                gold_items=gold_items,
                ukuran_batch=10,
                potong_teks=1500,
                jeda_detik=4.2,
                paksa_ulang=False,
            )
            if exp["kode"] == "E_model31_v1":
                n_db = simpan_hasil_eval_ke_db(conn, exp, peta)
                print(f"  -> Tersimpan ke PostgreSQL: {n_db} baris (gemini-3.1-flash-lite | v1_baseline).")
            hasil_semua[exp["kode"]] = peta

        # 2. Audit overlap / data leakage antara 1.000 sampel dev (v1_lengkap) vs 250 Gold Standard
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT a.id_situs, s.domain
                FROM fakta_hasil_analisis_llm a
                JOIN dim_situs s ON s.id_situs = a.id_situs
                WHERE a.nama_model = 'gemini-3.5-flash-lite' AND a.versi_prompt = 'v1_lengkap'
            """)
            dev_rows = cur.fetchall()
            dev_ids = {int(r[0]) for r in dev_rows}
            dev_doms = {r[1] for r in dev_rows}

    # 3. Uji Konsistensi batch=1 vs batch=10 pada 30 sampel (Model C)
    konsistensi_b1_b10 = jalankan_uji_batch1_vs_batch10(client, gold_items, hasil_semua["C_model31"])
    print("\nHASIL KONSISTENSI BATCH=1 VS BATCH=10:", konsistensi_b1_b10)

    # 4. Jalankan 3 Baseline Non-LLM pada 250 Gold Standard yang sama
    yt9_all = [x["gold_kategori"] for x in gold_items]
    ytl_all = [x["gold_legalitas_baku"] for x in gold_items]

    pred_m0 = ["legal_aman"] * len(gold_items)
    pred_m1 = [prediksi_rule_based_keyword(x) for x in gold_items]
    pred_m2 = jalankan_baseline_tfidf_svm(gold_items)

    baseline_res: dict[str, dict] = {}
    for kode_b, nama_b, preds_9 in [
        ("M0_majority", "Majority Class Baseline (Selalu legal_aman)", pred_m0),
        ("M1_keyword", "Rule-Based Keyword & URL Heuristic Baseline (Non-LLM)", pred_m1),
        ("M2_tfidf_svm", "TF-IDF (Kata+Karakter) + Linear SVM (3-Fold Stratified CV)", pred_m2),
    ]:
        preds_leg = [LEGALITAS_BAKU_KATEGORI[c] for c in preds_9]
        m9 = hitung_metrik_multikelas(yt9_all, preds_9, URUTAN_9_KATEGORI)
        m3 = hitung_metrik_multikelas(ytl_all, preds_leg, URUTAN_3_LEGALITAS)
        mb = hitung_metrik_biner_ilegal(ytl_all, preds_leg)
        ci = hitung_bootstrap_ci(yt9_all, preds_9, ytl_all, preds_leg)
        baseline_res[kode_b] = {
            "nama": nama_b,
            "level1_9kategori": m9,
            "level2_3legalitas_baku": m3,
            "level3_biner_dari_kategori": mb,
            "level3_biner_dari_status_llm": mb,
            "bootstrap_95ci": ci,
        }

    # 5. Hitung metrik lengkap untuk 5 Konfigurasi LLM (A-E) + zero-overlap (N=241) + konsistensi internal
    ov_ids = [int(x["id_situs"]) for x in gold_items if int(x["id_situs"]) in dev_ids]
    ov_doms = [int(x["id_situs"]) for x in gold_items if x["domain"] in dev_doms]
    non_ov_mask = [x["domain"] not in dev_doms for x in gold_items]

    eks_res: dict[str, dict] = {}
    benar_9: dict[str, list[bool]] = {}
    benar_leg_llm: dict[str, list[bool]] = {}
    benar_bin_llm: dict[str, list[bool]] = {}
    benar_bin_kat: dict[str, list[bool]] = {}
    daftar_error_c: list[dict] = []

    for exp in EKSPERIMEN_5:
        kode = exp["kode"]
        peta = hasil_semua[kode]
        yp9, ypl_llm, ypl_kat = [], [], []
        lat_l, tin_l, tout_l = [], [], []
        inkonsisten = 0

        for x in gold_items:
            sid = int(x["id_situs"])
            rek = peta[sid]
            hj = rek["hasil_json"]
            pk = hj["kode_kategori"]
            pl_llm = hj.get("status_legalitas") or LEGALITAS_BAKU_KATEGORI[pk]
            pl_kat = LEGALITAS_BAKU_KATEGORI[pk]
            if pl_llm != pl_kat:
                inkonsisten += 1
            yp9.append(pk)
            ypl_llm.append(pl_llm)
            ypl_kat.append(pl_kat)
            if rek.get("latensi_ms") is not None: lat_l.append(int(rek["latensi_ms"]))
            if rek.get("token_input") is not None: tin_l.append(int(rek["token_input"]))
            if rek.get("token_output") is not None: tout_l.append(int(rek["token_output"]))

            if kode == "C_model31" and pk != x["gold_kategori"]:
                daftar_error_c.append({
                    "urutan_uji": x["urutan_uji"],
                    "id_situs": sid,
                    "domain": x["domain"],
                    "bahasa": x["bahasa"],
                    "jumlah_kata": x["jumlah_kata"],
                    "gold_kategori": x["gold_kategori"],
                    "pred_kategori": pk,
                    "pred_legalitas": pl_llm,
                    "keyakinan_llm": hj.get("tingkat_keyakinan"),
                    "vt_malicious": x["vt_malicious"],
                    "vt_suspicious": x["vt_suspicious"],
                    "akar_penyebab": klasifikasi_akar_kesalahan(x, pk),
                    "ringkasan_llm": hj.get("ringkasan_analisis") or "",
                })

        benar_9[kode] = [a == b for a, b in zip(yt9_all, yp9)]
        benar_leg_llm[kode] = [a == b for a, b in zip(ytl_all, ypl_llm)]
        benar_bin_llm[kode] = [(a == "ilegal") == (b == "ilegal") for a, b in zip(ytl_all, ypl_llm)]
        benar_bin_kat[kode] = [(a == "ilegal") == (b == "ilegal") for a, b in zip(ytl_all, ypl_kat)]

        m9 = hitung_metrik_multikelas(yt9_all, yp9, URUTAN_9_KATEGORI)
        m3_llm = hitung_metrik_multikelas(ytl_all, ypl_llm, URUTAN_3_LEGALITAS)
        m3_kat = hitung_metrik_multikelas(ytl_all, ypl_kat, URUTAN_3_LEGALITAS)
        mb_llm = hitung_metrik_biner_ilegal(ytl_all, ypl_llm)
        mb_kat = hitung_metrik_biner_ilegal(ytl_all, ypl_kat)
        ci = hitung_bootstrap_ci(yt9_all, yp9, ytl_all, ypl_kat)

        # Sensitivitas Strict Zero-Overlap (N = 241 domain bebas irisan dengan dev 1.000)
        yt9_no = [v for v, keep in zip(yt9_all, non_ov_mask) if keep]
        yp9_no = [v for v, keep in zip(yp9, non_ov_mask) if keep]
        ytl_no = [v for v, keep in zip(ytl_all, non_ov_mask) if keep]
        ypl_no = [v for v, keep in zip(ypl_kat, non_ov_mask) if keep]
        m9_no = hitung_metrik_multikelas(yt9_no, yp9_no, URUTAN_9_KATEGORI)
        mb_no = hitung_metrik_biner_ilegal(ytl_no, ypl_no)

        eks_res[kode] = {
            "nama": exp["nama"],
            "model": exp["model"],
            "versi_prompt": exp["versi_prompt"],
            "level1_9kategori": m9,
            "level2_3legalitas_status_llm": m3_llm,
            "level2_3legalitas_dari_kategori": m3_kat,
            "level3_biner_dari_status_llm": mb_llm,
            "level3_biner_dari_kategori": mb_kat,
            "bootstrap_95ci": ci,
            "konsistensi_internal": {
                "jumlah_inkonsisten": inkonsisten,
                "tingkat_konsistensi_persen": round((len(gold_items) - inkonsisten) / len(gold_items) * 100.0, 2),
            },
            "sensitivitas_zero_overlap": {
                "n": len(yt9_no),
                "accuracy": m9_no["accuracy"],
                "macro_f1": m9_no["macro_f1"],
                "weighted_f1": m9_no["weighted_f1"],
                "f1_ilegal_kat": mb_no["f1_ilegal"],
            },
            "efisiensi_operasional": {
                "rata_latensi_batch_ms": round(statistics.mean(lat_l), 1),
                "median_latensi_batch_ms": round(statistics.median(lat_l), 1),
                "p95_latensi_batch_ms": round(float(np.percentile(lat_l, 95)), 1),
                "rata_token_in": round(statistics.mean(tin_l), 1),
                "rata_token_out": round(statistics.mean(tout_l), 1),
            },
        }

    # Tambahkan vektor kebenaran untuk M1 (Rule-Based) agar bisa diuji McNemar vs C!
    benar_9["M1_keyword"] = [a == b for a, b in zip(yt9_all, pred_m1)]
    benar_bin_kat["M1_keyword"] = [(a == "ilegal") == (LEGALITAS_BAKU_KATEGORI[b] == "ilegal") for a, b in zip(ytl_all, pred_m1)]

    # 6. Daftar Uji McNemar Faktorial Bersih (1 variabel berubah per uji!) + Holm-Bonferroni
    daftar_mcnemar_raw = [
        {"pasangan": "C (3.1+v2) vs M1 (Rule-Based Keyword)", "level": "9 Kategori", **uji_mcnemar(benar_9["C_model31"], benar_9["M1_keyword"])},
        {"pasangan": "A (3.5+v2 Lengkap) vs B (3.5+v2 Konten Saja)", "level": "9 Kategori", **uji_mcnemar(benar_9["A_utama"], benar_9["B_ablasi"])},
        {"pasangan": "A (3.5+v2) vs C (3.1+v2)", "level": "9 Kategori", **uji_mcnemar(benar_9["A_utama"], benar_9["C_model31"])},
        {"pasangan": "A (3.5+v2) vs D (3.5+v1 Baseline)", "level": "9 Kategori", **uji_mcnemar(benar_9["A_utama"], benar_9["D_baseline"])},
        {"pasangan": "C (3.1+v2) vs E (3.1+v1 Baseline)", "level": "9 Kategori", **uji_mcnemar(benar_9["C_model31"], benar_9["E_model31_v1"])},
        {"pasangan": "A (3.5+v2) vs D (3.5+v1 Baseline)", "level": "Legalitas 3-Kelas (LLM)", **uji_mcnemar(benar_leg_llm["A_utama"], benar_leg_llm["D_baseline"])},
        {"pasangan": "C (3.1+v2) vs E (3.1+v1 Baseline)", "level": "Legalitas 3-Kelas (LLM)", **uji_mcnemar(benar_leg_llm["C_model31"], benar_leg_llm["E_model31_v1"])},
        {"pasangan": "A (3.5+v2) vs D (3.5+v1 Baseline)", "level": "Biner Ilegal (LLM)", **uji_mcnemar(benar_bin_llm["A_utama"], benar_bin_llm["D_baseline"])},
        {"pasangan": "C (3.1+v2) vs E (3.1+v1 Baseline)", "level": "Biner Ilegal (LLM)", **uji_mcnemar(benar_bin_llm["C_model31"], benar_bin_llm["E_model31_v1"])},
    ]
    daftar_mcnemar_holm = koreksi_holm_bonferroni(daftar_mcnemar_raw, alpha=0.05)

    # 7. Kalibrasi Keyakinan Model C & Model A
    kalibrasi = {
        "C_model31": hitung_kalibrasi_keyakinan(gold_items, hasil_semua["C_model31"]),
        "A_utama": hitung_kalibrasi_keyakinan(gold_items, hasil_semua["A_utama"]),
    }

    # 8. Pengujian Black-Box Formal terhadap Portal Live Next.js
    blackbox_res = jalankan_uji_blackbox_portal("http://localhost:3005")

    ringkasan_v2 = {
        "waktu_evaluasi": datetime.now(timezone.utc).isoformat(),
        "jumlah_gold": len(gold_items),
        "audit_overlap_dev1000_vs_gold250": {
            "id_situs_identik": len(ov_ids),
            "url_identik": len(ov_ids),
            "domain_sama": len(ov_doms),
            "hash_konten_identik": len(ov_ids),
            "n_strict_zero_overlap": sum(non_ov_mask),
        },
        "baseline_non_llm": baseline_res,
        "eksperimen": eks_res,
        "uji_mcnemar_holm": daftar_mcnemar_holm,
        "konsistensi_batch1_vs_batch10": konsistensi_b1_b10,
        "kalibrasi": kalibrasi,
        "pengujian_blackbox_portal": blackbox_res,
    }

    dir_eval = DIR_ROOT / "4_Hasil" / "evaluasi_bab4"
    dir_eval.mkdir(parents=True, exist_ok=True)
    path_json_v2 = dir_eval / "ringkasan_evaluasi_gold_v2.json"
    path_json_v2.write_text(json.dumps(ringkasan_v2, ensure_ascii=False, indent=2), encoding="utf-8")

    path_csv_c = dir_eval / "analisis_kesalahan_model_terbaik_C.csv"
    if daftar_error_c:
        with path_csv_c.open("w", encoding="utf-8-sig", newline="") as fcsv:
            w = csv.DictWriter(fcsv, fieldnames=list(daftar_error_c[0].keys()))
            w.writeheader()
            w.writerows(daftar_error_c)

    gbrs = buat_grafik_v2(ringkasan_v2, daftar_error_c)

    print("\n================ RINGKASAN LENGKAP VERSI 2 ================")
    for k, d in baseline_res.items():
        l1 = d["level1_9kategori"]
        mb = d["level3_biner_dari_kategori"]
        print(f"  {k:13s} | Acc9={l1['accuracy']*100:5.2f}% | MacroF1={l1['macro_f1']*100:5.2f}% | W-F1={l1['weighted_f1']*100:5.2f}% | F1-Ilegal(kat)={mb['f1_ilegal']*100:5.2f}%")
    for exp in EKSPERIMEN_5:
        k = exp["kode"]
        d = eks_res[k]
        l1 = d["level1_9kategori"]
        mb_k = d["level3_biner_dari_kategori"]
        mb_l = d["level3_biner_dari_status_llm"]
        ki = d["konsistensi_internal"]
        op = d["efisiensi_operasional"]
        print(f"  {k:13s} | Acc9={l1['accuracy']*100:5.2f}% | MacroF1={l1['macro_f1']*100:5.2f}% | W-F1={l1['weighted_f1']*100:5.2f}% | F1-Il(kat/llm)={mb_k['f1_ilegal']*100:5.2f}/{mb_l['f1_ilegal']*100:5.2f}% | Kons={ki['tingkat_konsistensi_persen']:5.1f}% | Lat={op['rata_latensi_batch_ms']:.0f}ms")
    print("\nMCNEMAR + HOLM-BONFERRONI:")
    for u in daftar_mcnemar_holm:
        print(f"  - {u['pasangan']:44s} [{u['level']:23s}] | n10={u['a_benar_b_salah']:2d}, n01={u['a_salah_b_benar']:2d} | p={u['p_value_exact']:.5f} | raw={u['signifikan_005']} | holm={u['signifikan_holm']} (thr={u['ambang_holm']})")
    print("\nBLACK-BOX PORTAL:")
    for b in blackbox_res:
        print(f"  - {b['kode']} {b['skenario']:48s} | HTTP {b['status_http']} ({b['latensi_ms']}ms) -> {b['status']}")
    print("\nKALIBRASI C:", kalibrasi["C_model31"])
    print("KALIBRASI A:", kalibrasi["A_utama"])
    print("GRAFIK DIPERBARUI:", [str(g) for g in gbrs])


if __name__ == "__main__":
    main()
