r"""
Tahap 3 (Versi 4): Evaluasi Komparatif Penuh 6 Metode Tanpa Data Latih (M1-M6)
pada Silver Standard v4 Teraudit (N = 300, bebas kontaminasi Tranco secara objektif).

- Menggunakan ulang 100% cache prediksi M5 (Qwen3 4B) & M6 (Gemini 3.1) untuk
  ~286 situs yang sama dengan v3, dan hanya memanggil Ollama & Gemini untuk
  ~14 situs pengganti baru!
- Menghitung ulang seluruh 5 dimensi evaluasi + Bootstrap 95% CI + McNemar Holm-Bonferroni
- Menyimpan tabel PostgreSQL `hasil_komparasi_v4` + JSON `4_Hasil/evaluasi_v4/ringkasan_komparasi_v4.json`
- Menghasilkan 6 grafik akademik 300 DPI versi 4 (font lebih besar & tajam!) di `Draft_Skripsi/Gambar/v4/`
- Mencetak ringkasan distribusi penuh 29.883 situs (M1-M4) serta 5 studi kasus komparatif M1-M6 untuk BAB IV!
"""

from __future__ import annotations

import json
import os
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

os.environ["HF_HOME"] = r"D:\SKRIPSI\.hf_cache"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    confusion_matrix,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_V3 = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_V4 = DIR_ROOT / "4_Hasil" / "evaluasi_v4"
DIR_GBR_V4 = DIR_ROOT / "Draft_Skripsi" / "Gambar" / "v4"
DIR_V4.mkdir(parents=True, exist_ok=True)
DIR_GBR_V4.mkdir(parents=True, exist_ok=True)

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from benchmark_skalabilitas_v3 import (  # noqa: E402
    DESKRIPSI_BERISIKO,
    DESKRIPSI_TIDAK_BERISIKO,
    SEEDS_STABILITAS,
    ambil_ram_mb,
    format_dokumen_seragam,
)
from evaluasi_komparasi_v3 import (  # noqa: E402
    baca_cache_jsonl,
    hitung_metrik_2kelas_lengkap,
    jalankan_m5_ollama,
    jalankan_m6_gemini,
)
from evaluasi_model import atur_gaya_akademik_matplotlib, uji_mcnemar  # noqa: E402
from evaluasi_tambahan_v2 import koreksi_holm_bonferroni  # noqa: E402
from klasifikasi_llm import buat_koneksi_db  # noqa: E402


def siapkan_cache_gabungan_v4(src_v3: Path, dst_v4: Path) -> None:
    """Menyalin cache JSONL v3 ke v4 bila dst_v4 belum ada sehingga 286 situs lama tidak diulang."""
    if dst_v4.exists() or not src_v3.exists():
        return
    dst_v4.write_text(src_v3.read_text(encoding="utf-8"), encoding="utf-8")


def buat_grafik_komparasi_v4(ringkasan: dict, skal: dict) -> list[Path]:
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

    # 1. Grafik Perbandingan 6 Metode (Font lebih besar & bersih!)
    fig, ax = plt.subplots(figsize=(10.8, 5.4), dpi=300)
    x = np.arange(len(urutan))
    w = 0.21
    acc_v = [met[k]["eksternal_300"]["accuracy"] for k, _ in urutan]
    f1_v = [met[k]["eksternal_300"]["f1_berisiko"] for k, _ in urutan]
    mf1_v = [met[k]["eksternal_300"]["macro_f1"] for k, _ in urutan]
    nmi_v = [met[k]["eksternal_300"]["nmi"] * 100.0 for k, _ in urutan]
    acc_err_lo = [met[k]["eksternal_300"]["accuracy"] - met[k]["eksternal_300"]["accuracy_95ci"][0] for k, _ in urutan]
    acc_err_hi = [met[k]["eksternal_300"]["accuracy_95ci"][1] - met[k]["eksternal_300"]["accuracy"] for k, _ in urutan]

    b1 = ax.bar(x - 1.5 * w, acc_v, w, yerr=[acc_err_lo, acc_err_hi], capsize=2.8, error_kw={"lw": 1.0, "ecolor": "#333"}, label="Accuracy (95% CI)", color="#1F3A52")
    b2 = ax.bar(x - 0.5 * w, f1_v, w, label="F1-Score (Berisiko)", color="#C85A32")
    b3 = ax.bar(x + 0.5 * w, mf1_v, w, label="Macro-F1", color="#2A6F7B")
    b4 = ax.bar(x + 1.5 * w, nmi_v, w, label="NMI (x100)", color="#5B8266")

    for b_idx, bars in enumerate((b1, b2, b3, b4)):
        for i_bar, bar in enumerate(bars):
            hv = bar.get_height()
            y_pos = hv + acc_err_hi[i_bar] if b_idx == 0 else hv
            ax.annotate(f"{hv:.1f}", xy=(bar.get_x() + bar.get_width() / 2, y_pos), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8.0, fontweight="bold")

    ax.axvline(1.5, color="#999", linestyle="--", lw=1.0)
    ax.axvline(3.5, color="#999", linestyle="--", lw=1.0)
    ax.text(0.5, 105, "Clustering", ha="center", fontsize=9.8, style="italic", color="#444")
    ax.text(2.5, 105, "Cosine Similarity", ha="center", fontsize=9.8, style="italic", color="#444")
    ax.text(4.5, 105, "Zero-Shot LLM", ha="center", fontsize=9.8, style="italic", color="#1F3A52")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in urutan], fontsize=9.4)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Skor Evaluasi (%)", fontsize=10.8, fontweight="bold")
    ax.set_title("Perbandingan Kinerja 6 Metode pada Silver Standard Teraudit (N = 300)", fontsize=11.4, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=4, frameon=False, fontsize=9.4)
    p1 = DIR_GBR_V4 / "gambar_v4_4_2_perbandingan_6metode.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p1)

    # 2. Confusion Matrix 2x3
    fig, axes = plt.subplots(2, 3, figsize=(10.6, 6.6), dpi=300)
    for ax, (k, lbl) in zip(axes.flat, urutan):
        e = met[k]["eksternal_300"]
        mat = np.array([[e["tp"], e["fn"]], [e["fp"], e["tn"]]])
        mat_pct = mat / mat.sum(axis=1, keepdims=True) * 100.0
        ax.imshow(mat_pct, cmap="Blues", vmin=0, vmax=100)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Berisiko", "Tidak\nBerisiko"], fontsize=9.0)
        ax.set_yticklabels(["Berisiko", "Tidak\nBerisiko"], fontsize=9.0)
        ax.set_title(f"{lbl.replace(chr(10), ' ')}\n(Acc={e['accuracy']:.1f}%, F1={e['f1_berisiko']:.1f}%)", fontsize=9.5, fontweight="bold")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{mat[i, j]}\n({mat_pct[i, j]:.1f}%)", ha="center", va="center", fontsize=9.4,
                        color="#FFF" if mat_pct[i, j] >= 55 else "#141413", fontweight="bold")
    fig.suptitle("Confusion Matrix Dua Kelas pada Enam Metode (N = 300)", fontsize=11.6, fontweight="bold", y=1.01)
    p2 = DIR_GBR_V4 / "gambar_v4_4_3_confusion_matrix_6metode.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p2)

    # 3. Recall per Jenis Ancaman
    kelompok = [
        ("phish_tif", "Phishing / TIF\n(Berisiko)"),
        ("gambling", "Judi Online\n(Berisiko)"),
        ("piracy", "Bajakan\n(Berisiko)"),
        ("tidak_berisiko", "Tranco / Resmi\n(Specificity)"),
    ]
    fig, ax = plt.subplots(figsize=(10.4, 5.1), dpi=300)
    xk = np.arange(len(kelompok))
    wk = 0.13
    warna = ["#8A9BA8", "#5A7D95", "#D4A259", "#2A6F7B", "#C85A32", "#1F3A52"]
    for idx_m, ((k, lbl), col) in enumerate(zip(urutan, warna)):
        vals = [met[k]["per_sub_sumber"][gk]["ketepatan_persen"] for gk, _ in kelompok]
        offset = (idx_m - 2.5) * wk
        bars = ax.bar(xk + offset, vals, wk, label=lbl.replace("\n", " "), color=col)
        for bar in bars:
            hv = bar.get_height()
            ax.annotate(f"{hv:.0f}", xy=(bar.get_x() + bar.get_width() / 2, hv), xytext=(0, 2.5), textcoords="offset points", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
    ax.set_xticks(xk)
    ax.set_xticklabels([gl for _, gl in kelompok], fontsize=9.8)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Ketepatan Deteksi (%)", fontsize=10.6, fontweight="bold")
    ax.set_title("Ketepatan Deteksi per Jenis Ancaman dan Situs Non-Berisiko (N = 300)", fontsize=11.4, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False, fontsize=9.2)
    p3 = DIR_GBR_V4 / "gambar_v4_4_4_recall_per_ancaman.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p3)

    # 4. Skalabilitas Waktu (Log-Log)
    fig, ax = plt.subplots(figsize=(9.6, 5.2), dpi=300)
    sk_x = [r["n_dokumen"] for r in skal["skalabilitas"]["M1_tfidf_kmeans"]]
    for k, lbl, col, mk, ls in [
        ("M1_tfidf_kmeans", "M1 TF-IDF + K-Means (CPU)", "#8A9BA8", "o", "-"),
        ("M3_tfidf_cosine", "M3 TF-IDF + Cosine (CPU)", "#D4A259", "s", "-"),
        ("M2_sbert_kmeans", "M2 SBERT + K-Means (RTX 3050)", "#5A7D95", "^", "-"),
        ("M4_sbert_cosine", "M4 SBERT + Cosine (RTX 3050)", "#2A6F7B", "D", "-"),
    ]:
        ys = [r["waktu_detik"] for r in skal["skalabilitas"][k]]
        ax.plot(sk_x, ys, marker=mk, linestyle=ls, color=col, linewidth=2.2, markersize=6.0, label=lbl)
    for k, lbl, col, mk in [
        ("M6_gemini31", "M6 Gemini 3.1 Flash-Lite (Proyeksi Cloud)", "#1F3A52", "P"),
        ("M5_qwen3_4b", "M5 Ollama Qwen3 4B (Proyeksi RTX 3050)", "#C85A32", "X"),
    ]:
        tp_rate = met[k]["efisiensi"]["throughput_dok_per_detik"]
        ys_proj = [n_v / max(tp_rate, 1e-6) for n_v in sk_x]
        ax.plot(sk_x, ys_proj, marker=mk, linestyle="--", color=col, linewidth=2.1, markersize=6.2, label=lbl)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Jumlah Dokumen Unik Data Mart (Skala Logaritmik)", fontsize=10.4, fontweight="bold")
    ax.set_ylabel("Total Waktu Pemrosesan (Detik, Skala Log)", fontsize=10.4, fontweight="bold")
    ax.set_title("Kurva Skalabilitas Waktu Pemrosesan M1-M6 (100 hingga 29.883 Situs)", fontsize=11.2, fontweight="bold", pad=10)
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="#FFF", edgecolor="#DDD", fontsize=8.8)
    p4 = DIR_GBR_V4 / "gambar_v4_4_5_skalabilitas_waktu.png"
    fig.tight_layout()
    fig.savefig(p4, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p4)

    # 5. Pareto Trade-Off
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=300)
    offsets = {
        "M1_tfidf_kmeans": (-18, -32, "left"),
        "M2_sbert_kmeans": (14, -14, "left"),
        "M3_tfidf_cosine": (0, 14, "left"),
        "M4_sbert_cosine": (12, 8, "left"),
        "M5_qwen3_4b": (-10, 14, "right"),
        "M6_gemini31": (12, -4, "left"),
    }
    for (k, lbl), col in zip(urutan, warna):
        w_1k = met[k]["efisiensi"]["estimasi_waktu_1000_detik"]
        f1_s = met[k]["eksternal_300"]["f1_berisiko"]
        dx, dy, ha_al = offsets[k]
        ax.scatter(w_1k, f1_s, s=175, color=col, edgecolors="#141413", linewidth=1.1, zorder=4)
        ax.annotate(
            f"{lbl.replace(chr(10), ' ')}\n(F1={f1_s:.1f}%, {w_1k:.1f}s/1k)",
            xy=(w_1k, f1_s), xytext=(dx, dy),
            textcoords="offset points", ha=ha_al, fontsize=8.6, fontweight="bold", color="#141413",
        )
    ax.set_xscale("log")
    ax.set_xlim(0.35, 13000)
    ax.set_ylim(0, 98)
    ax.set_xlabel("Estimasi Waktu per 1.000 Situs (Detik, Skala Log; Makin Kiri Makin Cepat)", fontsize=10.0, fontweight="bold")
    ax.set_ylabel("F1-Score Kelas Berisiko (%; Makin Atas Makin Akurat)", fontsize=10.0, fontweight="bold")
    ax.set_title("Trade-Off Kecepatan Komputasi melawan F1-Score Risiko (M1-M6)", fontsize=11.2, fontweight="bold", pad=10)
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    p5 = DIR_GBR_V4 / "gambar_v4_4_6_tradeoff_kecepatan.png"
    fig.tight_layout()
    fig.savefig(p5, dpi=300, bbox_inches="tight")
    plt.close(fig)
    paths.append(p5)

    # 6. Internal vs Eksternal
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.7), dpi=300)
    lbls_short = [lbl.replace("\n", " ") for _, lbl in urutan]
    y_pos = np.arange(len(urutan))
    sil_vals = [met[k]["internal_300"]["ruang_sbert_384d"]["silhouette"] for k, _ in urutan]
    ari_vals = [met[k]["eksternal_300"]["ari"] for k, _ in urutan]
    ax1.barh(y_pos, sil_vals, height=0.55, color="#5A7D95")
    ax1.axvline(0.0, color="#333", lw=0.9)
    for i, v in enumerate(sil_vals):
        ax1.text(v + 0.004 if v >= 0 else v - 0.004, i, f"{v:.4f}", va="center", ha="left" if v >= 0 else "right", fontsize=8.8, fontweight="bold")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(lbls_short, fontsize=9.2)
    ax1.set_xlim(-0.12, 0.12)
    ax1.set_xlabel("Silhouette Score (Ruang SBERT 384-d)", fontsize=9.8, fontweight="bold")
    ax1.set_title("(a) Struktur Internal Tanpa Label", fontsize=10.6, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.barh(y_pos, ari_vals, height=0.55, color="#C85A32")
    ax2.axvline(0.0, color="#333", lw=0.9)
    for i, v in enumerate(ari_vals):
        ax2.text(max(v, 0.0) + 0.015, i, f"{v:.4f}", va="center", ha="left", fontsize=8.8, fontweight="bold")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(["" for _ in lbls_short])
    ax2.set_xlim(-0.04, max(0.55, max(ari_vals) + 0.14))
    ax2.set_xlabel("Adjusted Rand Index (ARI) vs Silver Standard", fontsize=9.8, fontweight="bold")
    ax2.set_title("(b) Kesesuaian Eksternal Kategori Risiko", fontsize=10.6, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    p6 = DIR_GBR_V4 / "gambar_v4_4_1_internal_vs_eksternal.png"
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

    silver = json.loads((DIR_V4 / "silver_standard_300_v4.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_V3 / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    emb_all = np.load(DIR_V3 / "emb_sbert_29873.npy")
    ids_all = np.load(DIR_V3 / "id_situs_29873.npy")
    id_to_pos = {int(sid): idx for idx, sid in enumerate(ids_all)}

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

    sbert_cpu = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu", local_files_only=True)
    emb_desc = sbert_cpu.encode([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO], normalize_embeddings=True)
    del sbert_cpu

    # M1-M4 Zero Leakage
    vec_tf = TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True, min_df=2)
    X_tf_nontest = vec_tf.fit_transform(teks_non_test)
    X_tf_uji = vec_tf.transform(teks_uji)
    X_tf_dev = vec_tf.transform(teks_dev)
    X_tf_desc = vec_tf.transform([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO])

    def eval_km(X_fit, X_d, X_u):
        runs_u, info, pred_utama = [], {}, None
        for sd in SEEDS_STABILITAS:
            km = MiniBatchKMeans(n_clusters=2, random_state=sd, batch_size=512, n_init=10)
            km.fit(X_fit)
            cd, cu = km.predict(X_d), km.predict(X_u)
            p_c0 = float(np.mean(y_true_dev[cd == 0])) if np.any(cd == 0) else 0.0
            p_c1 = float(np.mean(y_true_dev[cd == 1])) if np.any(cd == 1) else 0.0
            cb = 1 if p_c1 >= p_c0 else 0
            yp_u = (cu == cb).astype(int)
            runs_u.append(yp_u)
            if sd == 42:
                pred_utama = yp_u.tolist()
                info = {"cluster_dipetakan_berisiko": int(cb), "prop_c0": round(p_c0 * 100, 2), "prop_c1": round(p_c1 * 100, 2)}
        aris = [adjusted_rand_score(runs_u[i], runs_u[j]) for i in range(len(runs_u)) for j in range(i + 1, len(runs_u))]
        return pred_utama, round(float(np.mean(aris)), 4), info

    pred_m1, stab_m1, map_m1 = eval_km(X_tf_nontest, X_tf_dev, X_tf_uji)
    pred_m2, stab_m2, map_m2 = eval_km(emb_non_test, emb_dev, emb_uji)
    pred_m3 = (cosine_similarity(X_tf_uji, X_tf_desc)[:, 0] >= cosine_similarity(X_tf_uji, X_tf_desc)[:, 1]).astype(int).tolist()
    sims_m4 = emb_uji @ emb_desc.T
    pred_m4 = (sims_m4[:, 0] >= sims_m4[:, 1]).astype(int).tolist()

    # M5 & M6 (reuse 100% cache v3 -> hanya panggil LLM untuk ~12 pengganti baru!)
    p_m5 = DIR_V4 / "pred_M5_qwen3_4b_v4.jsonl"
    p_m5_st = DIR_V4 / "pred_M5_stab50_v4.jsonl"
    p_m6 = DIR_V4 / "pred_M6_gemini31_v4.jsonl"
    p_m6_b1 = DIR_V4 / "pred_M6_b1_50_v4.jsonl"
    siapkan_cache_gabungan_v4(DIR_V3 / "pred_M5_qwen3_4b.jsonl", p_m5)
    siapkan_cache_gabungan_v4(DIR_V3 / "pred_M5_qwen3_4b_stab50.jsonl", p_m5_st)
    siapkan_cache_gabungan_v4(DIR_V3 / "pred_M6_gemini31.jsonl", p_m6)
    siapkan_cache_gabungan_v4(DIR_V3 / "pred_M6_gemini31_b1_50.jsonl", p_m6_b1)

    peta_m5 = jalankan_m5_ollama(uji_items, p_m5, "M5_qwen3_4b_v4")
    peta_m5_r2 = jalankan_m5_ollama(uji_items[:50], p_m5_st, "M5_stab50_v4")
    peta_m6 = jalankan_m6_gemini(client, uji_items, p_m6, ukuran_batch=10, label_run="M6_gemini31_v4")
    peta_m6_b1 = jalankan_m6_gemini(client, uji_items[:50], p_m6_b1, ukuran_batch=1, label_run="M6_b1_50_v4")

    pred_m5 = [1 if peta_m5[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items]
    pred_m6 = [1 if peta_m6[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items]

    p5_1 = [1 if peta_m5[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    p5_2 = [1 if peta_m5_r2[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    stab_m5_ari = round(float(adjusted_rand_score(p5_1, p5_2)), 4)
    stab_m5_agr = round(float(np.mean(np.array(p5_1) == np.array(p5_2))) * 100.0, 2)

    p6_1 = [1 if peta_m6[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    p6_2 = [1 if peta_m6_b1[int(x["id_situs"])]["prediksi"] == "Berisiko" else 0 for x in uji_items[:50]]
    stab_m6_ari = round(float(adjusted_rand_score(p6_1, p6_2)), 4)
    stab_m6_agr = round(float(np.mean(np.array(p6_1) == np.array(p6_2))) * 100.0, 2)

    svd300 = TruncatedSVD(n_components=50, random_state=42)
    X_svd_uji = normalize(svd300.fit_transform(X_tf_uji))

    def internal_300(yp):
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

    def ketepatan_sub(yp):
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
        return {k: {"n": len(v), "benar": sum(v), "ketepatan_persen": round(sum(v) / len(v) * 100.0, 2) if v else 0.0} for k, v in grp.items()}

    def ef_lokal(kode_skal: str) -> dict:
        row_1k = next(r for r in skal["skalabilitas"][kode_skal] if r["n_dokumen"] == 1000)
        row_full = skal["skalabilitas"][kode_skal][-1]
        return {
            "estimasi_waktu_1000_detik": row_1k["waktu_detik"],
            "waktu_29883_detik": row_full["waktu_detik"],
            "throughput_dok_per_detik": row_full["throughput_dok_per_detik"],
            "ram_mb": row_full["ram_mb"],
            "vram_mib": row_full["vram_mib"],
            "biaya_api_usd_per_1000": 0.0,
            "biaya_api_usd_29883": 0.0,
            "valid_json_persen": 100.0,
        }

    n_dm_f = float(skal["n_konten_unik_datamart"])
    lats_m5 = [peta_m5[int(x["id_situs"])]["latensi_ms"] for x in uji_items if peta_m5[int(x["id_situs"])].get("valid_json")]
    mean_m5_s = statistics.mean(lats_m5) / 1000.0
    tp_m5 = 1.0 / max(mean_m5_s, 1e-6)
    ef_m5 = {
        "median_latensi_ms": round(statistics.median(lats_m5), 1),
        "rata_latensi_ms": round(statistics.mean(lats_m5), 1),
        "p95_latensi_ms": round(float(np.percentile(lats_m5, 95)), 1),
        "estimasi_waktu_1000_detik": round(1000.0 / tp_m5, 1),
        "waktu_29883_detik": round(n_dm_f / tp_m5, 1),
        "throughput_dok_per_detik": round(tp_m5, 3),
        "ram_mb": round(max(peta_m5[int(x["id_situs"])]["ram_mb"] for x in uji_items), 1),
        "vram_mib": int(max(peta_m5[int(x["id_situs"])]["vram_mib"] for x in uji_items)),
        "biaya_api_usd_per_1000": 0.0,
        "biaya_api_usd_29883": 0.0,
        "valid_json_persen": round(sum(1 for x in uji_items if peta_m5[int(x["id_situs"])]["valid_json"]) / len(uji_items) * 100.0, 2),
        "rata_token_in": round(statistics.mean(peta_m5[int(x["id_situs"])]["token_input"] for x in uji_items), 1),
        "rata_token_out": round(statistics.mean(peta_m5[int(x["id_situs"])]["token_output"] for x in uji_items), 1),
    }

    lats_m6 = [peta_m6[int(x["id_situs"])]["latensi_per_situs_ms"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json") and peta_m6[int(x["id_situs"])]["latensi_per_situs_ms"] > 0]
    tin_m6 = statistics.mean(peta_m6[int(x["id_situs"])]["token_input"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json"))
    tout_m6 = statistics.mean(peta_m6[int(x["id_situs"])]["token_output"] for x in uji_items if peta_m6[int(x["id_situs"])].get("valid_json"))
    n_m6_blk = sum(1 for x in uji_items if peta_m6[int(x["id_situs"])].get("api_blocked"))
    mean_m6_s = statistics.mean(lats_m6) / 1000.0
    tp_m6 = 1.0 / max(mean_m6_s, 1e-6)
    ef_m6 = {
        "rata_latensi_per_situs_ms": round(statistics.mean(lats_m6), 1),
        "estimasi_waktu_1000_detik": round(1000.0 / tp_m6, 1),
        "waktu_29883_detik": round(n_dm_f / tp_m6, 1),
        "throughput_dok_per_detik": round(tp_m6, 3),
        "ram_mb": ambil_ram_mb(),
        "vram_mib": 0,
        "rata_token_in": round(tin_m6, 1),
        "rata_token_out": round(tout_m6, 1),
        "biaya_api_usd_per_1000": round((tin_m6 * 1000 / 1e6) * 0.25 + (tout_m6 * 1000 / 1e6) * 1.50, 4),
        "biaya_api_usd_29883": round((tin_m6 * n_dm_f / 1e6) * 0.25 + (tout_m6 * n_dm_f / 1e6) * 1.50, 2),
        "valid_json_persen": round(sum(1 for x in uji_items if peta_m6[int(x["id_situs"])]["valid_json"]) / len(uji_items) * 100.0, 2),
        "diblokir_filter_cloud": n_m6_blk,
    }

    semua_pred = {
        "M1_tfidf_kmeans": (pred_m1, "TF-IDF + MiniBatch K-Means", stab_m1, ef_lokal("M1_tfidf_kmeans"), map_m1),
        "M2_sbert_kmeans": (pred_m2, "Multilingual SBERT + MiniBatch K-Means", stab_m2, ef_lokal("M2_sbert_kmeans"), map_m2),
        "M3_tfidf_cosine": (pred_m3, "TF-IDF + Cosine Similarity", 1.0, ef_lokal("M3_tfidf_cosine"), None),
        "M4_sbert_cosine": (pred_m4, "Multilingual SBERT + Cosine Similarity", 1.0, ef_lokal("M4_sbert_cosine"), None),
        "M5_qwen3_4b": (pred_m5, "LLM Lokal Ollama Qwen3 4B", stab_m5_ari, ef_m5, {"kesepakatan_ulangan_50_persen": stab_m5_agr}),
        "M6_gemini31": (pred_m6, "LLM Cloud Gemini 3.1 Flash-Lite", stab_m6_ari, ef_m6, {"kesepakatan_batch1_vs_10_50_persen": stab_m6_agr}),
    }

    metode_out, benar_map = {}, {}
    for kode, (yp, nama, stab, ef, extra) in semua_pred.items():
        metode_out[kode] = {
            "nama": nama,
            "eksternal_300": hitung_metrik_2kelas_lengkap(y_true_uji, yp),
            "internal_300": internal_300(yp),
            "per_sub_sumber": ketepatan_sub(yp),
            "stabilitas_ari": stab,
            "efisiensi": ef,
            "catatan_tambahan": extra,
        }
        benar_map[kode] = [a == b for a, b in zip(y_true_uji, yp)]

    pasangan_uji = [
        ("M6_gemini31", "M5_qwen3_4b", "M6 (Gemini 3.1) vs M5 (Qwen3 4B)"),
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
    for ka, kb, lp in pasangan_uji:
        u = uji_mcnemar(benar_map[ka], benar_map[kb])
        u["pasangan"] = lp
        raw_mc.append(u)
    mc_holm = koreksi_holm_bonferroni(raw_mc, alpha=0.05)

    # Simulasi Hibrida Dua Tahap
    hibrida = {}
    for nama_h, s1, s2 in [
        ("M4_ke_M6", pred_m4, pred_m6),
        ("M4_ke_M5", pred_m4, pred_m5),
        ("M3_ke_M6", pred_m3, pred_m6),
    ]:
        yp_h = [b if a == 1 else 0 for a, b in zip(s1, s2)]
        mt_h = hitung_metrik_2kelas_lengkap(y_true_uji, yp_h)
        lolos = sum(s1)
        hibrida[nama_h] = {
            "lolos_tahap1": lolos,
            "persen_diteruskan": round(lolos / 300 * 100, 1),
            "persen_hemat_llm": round((300 - lolos) / 300 * 100, 1),
            **mt_h,
        }

    # Simpan ke PostgreSQL `hasil_komparasi_v4`
    with buat_koneksi_db() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS hasil_komparasi_v4 (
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
            TRUNCATE TABLE hasil_komparasi_v4;
        """)
        for idx_i, it in enumerate(uji_items):
            sid = int(it["id_situs"])
            cur.execute(
                """
                INSERT INTO hasil_komparasi_v4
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
        "versi": "v4_teraudit",
        "n_uji_silver": len(uji_items),
        "n_dev_disjoint": len(dev_items),
        "n_datamart_unik": skal["n_konten_unik_datamart"],
        "anomali_v3_tersaring": silver["anomali_v3_tersaring"],
        "metode": metode_out,
        "uji_mcnemar_holm": mc_holm,
        "simulasi_hibrida": hibrida,
        "skalabilitas_ringkas": skal["kualitas_internal_29873"],
    }
    path_json = DIR_V4 / "ringkasan_komparasi_v4.json"
    path_json.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")
    grafik = buat_grafik_komparasi_v4(ringkasan, skal)

    print("\n================ RINGKASAN KOMPARASI V4 TERAUDIT (N = 300) ================")
    for k, v in metode_out.items():
        e = v["eksternal_300"]
        ef = v["efisiensi"]
        print(
            f"  {k:16s} | Acc={e['accuracy']:5.2f}% {e['accuracy_95ci']} | P={e['precision_berisiko']:5.2f}% | "
            f"R={e['recall_berisiko']:5.2f}% | Spec={e['specificity_tidak_berisiko']:5.2f}% | F1={e['f1_berisiko']:5.2f}% | "
            f"MF1={e['macro_f1']:5.2f}% | ARI={e['ari']:6.4f} | NMI={e['nmi']:.4f}"
        )
    print("\nSIMULASI HIBRIDA V4:")
    for hk, hv in hibrida.items():
        print(f"  {hk:12s} | Hemat LLM={hv['persen_hemat_llm']:4.1f}% | Acc={hv['accuracy']:5.2f}% | P={hv['precision_berisiko']:5.2f}% | R={hv['recall_berisiko']:5.2f}% | F1={hv['f1_berisiko']:5.2f}%")
    print("\nMCNEMAR + HOLM V4:")
    for u in mc_holm:
        print(f"  {u['pasangan']:40s} | n10={u['a_benar_b_salah']:3d}, n01={u['a_salah_b_benar']:3d} | p={u['p_value_exact']:.5f} | holm={u['signifikan_holm']}")
    print("\nGRAFIK V4:", [p.name for p in grafik])


if __name__ == "__main__":
    main()
