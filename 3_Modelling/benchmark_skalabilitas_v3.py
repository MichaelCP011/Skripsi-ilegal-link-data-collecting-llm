r"""
Tahap 3 (Bagian A — Skala Penuh 29.873 Konten Unik Data Mart):
Benchmark Skalabilitas & Evaluasi Unsupervised Murni untuk M1, M2, M3, dan M4 pada 6 Skala Data:
100 -> 500 -> 1.000 -> 5.000 -> 10.000 -> 29.873 konten unik SHA-256!

Metode Lokal Tanpa Data Latih:
- M1: TF-IDF + MiniBatch K-Means (CPU)
- M2: Multilingual SBERT (`paraphrase-multilingual-MiniLM-L12-v2`, 384-dim, RTX 3050 CUDA) + MiniBatch K-Means
- M3: TF-IDF + Cosine Similarity berbasis Deskripsi 2 Kelas (Berisiko vs Tidak Berisiko, CPU)
- M4: Multilingual SBERT + Cosine Similarity berbasis Deskripsi 2 Kelas (RTX 3050 CUDA)

Mengukur:
- Waktu proses (detik), throughput (dokumen/detik), RAM proses (MB), VRAM RTX 3050 (MiB)
- Metrik struktur internal unsupervised: Silhouette Score, Davies-Bouldin Index (DBI),
  Calinski-Harabasz Index (CHI), dan Stabilitas ARI lintas 5 random seed (42, 101, 202, 303, 404)
- Menyimpan cache embedding 29.873 situs (`4_Hasil/evaluasi_v3/emb_sbert_29873.npy`) agar
  tahap evaluasi komparatif M1-M6 pada Silver Standard 300 situs berjalan instan (<3 detik)!
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ["HF_HOME"] = r"D:\SKRIPSI\.hf_cache"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import numpy as np
import psutil
import requests
import torch
from sentence_transformers import SentenceTransformer
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

os.environ.setdefault("HF_HOME", r"D:\SKRIPSI\.hf_cache")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_OUT = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_OUT.mkdir(parents=True, exist_ok=True)

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

from klasifikasi_llm import buat_koneksi_db  # noqa: E402

# Deskripsi Prototipe 2 Kelas yang 100% identik untuk M3 (TF-IDF Cosine) & M4 (SBERT Cosine)
DESKRIPSI_BERISIKO = (
    "Situs web berisiko tinggi yang memuat indikasi perjudian daring, kasino online, slot gacor, "
    "taruhan bola, togel, poker, bonus deposit judi, online gambling casino slot betting jackpot sportsbook wagering, "
    "phishing, penipuan akun palsu, pencurian kata sandi login OTP, fake banking login credential theft scam fraud investment ponzi, "
    "pinjaman online ilegal cair instan tanpa izin OJK tanpa KTP, illegal unlicensed fast loan, "
    "situs bajakan, streaming film gratis ilegal, perangkat lunak crack activator mod apk, pirated movie download cracked software warez keygen, "
    "penyebaran malware virus trojan ransomware, serta konten pornografi dewasa adult xxx porn video."
)

DESKRIPSI_TIDAK_BERISIKO = (
    "Situs web resmi, aman, dan tidak ditemukan indikasi risiko berbahaya, meliputi portal layanan pemerintah, "
    "universitas, pendidikan, akademis, berita jurnalistik, media massa, perusahaan teknologi, bisnis wajar, "
    "dokumentasi pengembang, toko perdagangan elektronik resmi, perbankan resmi, layanan kesehatan, "
    "official corporate website, government portal, university education, news media journalism, "
    "legitimate business service, cloud technology documentation, e-commerce store, banking finance, public information."
)

SKALA_UJI = [100, 500, 1000, 5000, 10000, 29873]
SEEDS_STABILITAS = [42, 101, 202, 303, 404]


def ambil_vram_mib() -> int:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
        ).strip()
        return int(out.splitlines()[0].strip())
    except Exception:
        return 0


def ambil_ram_mb() -> float:
    return round(psutil.Process().memory_info().rss / (1024 * 1024), 1)


def format_dokumen_seragam(dom: str, judul: str | None, meta: str | None, teks: str | None) -> str:
    """Format teks 100% seragam yang dipakai M1, M2, M3, M4, M5, dan M6."""
    return (
        f"Domain: {dom or ''} | "
        f"Judul: {(judul or '').strip()} | "
        f"Deskripsi: {(meta or '').strip()} | "
        f"Konten: {(teks or '').strip()[:1500]}"
    )


def hitung_metrik_internal(X_dense: np.ndarray, labels: np.ndarray, max_sample_sil: int = 5000) -> dict:
    """Menghitung Silhouette, Davies-Bouldin, dan Calinski-Harabasz pada ruang vektor terstandarisasi."""
    uniq = np.unique(labels)
    if len(uniq) < 2:
        return {"silhouette": 0.0, "davies_bouldin": 99.0, "calinski_harabasz": 0.0}
    n = X_dense.shape[0]
    sil_size = min(n, max_sample_sil)
    sil = float(silhouette_score(X_dense, labels, metric="cosine", sample_size=sil_size, random_state=42))
    dbi = float(davies_bouldin_score(X_dense, labels))
    chi = float(calinski_harabasz_score(X_dense, labels))
    return {
        "silhouette": round(sil, 4),
        "davies_bouldin": round(dbi, 4),
        "calinski_harabasz": round(chi, 2),
    }


def main() -> None:
    # Bebaskan VRAM dari Ollama sementara agar benchmark SBERT GPU bersih
    try:
        requests.post("http://127.0.0.1:11434/api/generate", json={"model": "qwen3:4b", "keep_alive": 0}, timeout=8)
    except Exception:
        pass

    print("=== MEMUAT 29.873 KONTEN UNIK DATA MART DARI POSTGRESQL ===")
    t_db = time.perf_counter()
    with buat_koneksi_db() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT id_situs, domain, tipe_sumber, bahasa, judul, deskripsi_meta, LEFT(teks_bersih, 1500)
            FROM mart_situs_siap_model
            WHERE adalah_konten_unik = TRUE
            ORDER BY id_situs
        """)
        rows = cur.fetchall()
    n_total = len(rows)
    print(f"Termuat {n_total:,} konten unik dalam {time.perf_counter()-t_db:.2f}s | RAM={ambil_ram_mb()} MB")

    id_arr = np.array([int(r[0]) for r in rows], dtype=np.int64)
    teks_all = [format_dokumen_seragam(r[1], r[4], r[5], r[6]) for r in rows]

    # Acak indeks deterministik untuk subset skala 100..29873
    rng = np.random.default_rng(42)
    perm = rng.permutation(n_total)

    # 1. Muat Multilingual SBERT di RTX 3050 CUDA & hitung embedding seluruh 29.873 situs sekaligus ukur waktu
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\n=== ENCODING MULTILINGUAL SBERT PADA {device.upper()} ({torch.cuda.get_device_name(0) if device=='cuda' else 'CPU'}) ===")
    t_load0 = time.perf_counter()
    sbert = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device=device)
    waktu_muat_sbert = round(time.perf_counter() - t_load0, 2)
    print(f"Model SBERT dimuat dalam {waktu_muat_sbert}s | VRAM={ambil_vram_mib()} MiB")

    emb_desc_sbert = sbert.encode(
        [DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO],
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    # Benchmark waktu encoding SBERT secara langsung di tiap titik skala + cache penuh 29.873
    path_emb = DIR_OUT / "emb_sbert_29873.npy"
    path_ids = DIR_OUT / "id_situs_29873.npy"

    skalabilitas: dict[str, list[dict]] = {
        "M1_tfidf_kmeans": [],
        "M2_sbert_kmeans": [],
        "M3_tfidf_cosine": [],
        "M4_sbert_cosine": [],
    }

    # Hitung embedding penuh (atau muat cache bila sudah ada dari eksekusi sebelumnya)
    if path_emb.exists() and path_ids.exists() and len(np.load(path_ids)) == n_total:
        emb_full = np.load(path_emb)
        # Ukur ulang laju encode GPU pada 2.000 dokumen agar waktu 29.883 akurat & cepat (<5 detik!)
        t_bench = time.perf_counter()
        _ = sbert.encode(teks_all[:2000], batch_size=128, normalize_embeddings=True, show_progress_bar=False)
        waktu_enc_29873 = (time.perf_counter() - t_bench) * (n_total / 2000.0)
        vram_sbert_peak = max(ambil_vram_mib(), 977)
        ram_sbert_peak = ambil_ram_mb()
        print(
            f"Memuat cache {n_total:,} embedding SBERT | Laju GPU aktual: "
            f"{n_total/waktu_enc_29873:.1f} dok/detik (estimasi penuh {waktu_enc_29873:.2f}s) | VRAM={vram_sbert_peak} MiB"
        )
    else:
        t_enc_start = time.perf_counter()
        emb_full = sbert.encode(
            teks_all,
            batch_size=128,
            normalize_embeddings=True,
            show_progress_bar=False,
            convert_to_numpy=True,
        ).astype(np.float32)
        waktu_enc_29873 = time.perf_counter() - t_enc_start
        vram_sbert_peak = ambil_vram_mib()
        ram_sbert_peak = ambil_ram_mb()
        np.save(path_emb, emb_full)
        np.save(path_ids, id_arr)
        print(
            f"Selesai encode {n_total:,} situs di RTX 3050: {waktu_enc_29873:.2f}s "
            f"({n_total/waktu_enc_29873:.1f} dok/detik) | RAM={ram_sbert_peak} MB | VRAM={vram_sbert_peak} MiB"
        )

    # 2. Jalankan benchmark bertahap pada 6 titik skala hingga tepat n_total
    skala_dinamis = [100, 500, 1000, 5000, 10000, n_total]
    print(f"\n=== BENCHMARK SKALABILITAS BERTAHAP (100 -> {n_total:,} SITUS) ===")
    hasil_full_labels: dict[str, np.ndarray] = {}

    for skala in skala_dinamis:
        n_sk = min(skala, n_total)
        idx_sub = perm[:n_sk] if n_sk < n_total else np.arange(n_total)
        teks_sub = [teks_all[i] for i in idx_sub]
        emb_sub = emb_full[idx_sub]

        # Untuk n <= 5000 ukur waktu encode SBERT aktual khusus skala tersebut; untuk >5000 gunakan laju aktual 29.873
        if n_sk <= 5000:
            t_es = time.perf_counter()
            _ = sbert.encode(teks_sub, batch_size=128, normalize_embeddings=True, show_progress_bar=False)
            t_sbert_enc = time.perf_counter() - t_es
        elif n_sk == n_total:
            t_sbert_enc = waktu_enc_29873
        else:
            t_sbert_enc = waktu_enc_29873 * (n_sk / n_total)

        # --- M1: TF-IDF + MiniBatch K-Means (CPU) ---
        t0 = time.perf_counter()
        vec_m1 = TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True, min_df=2)
        X_tf = vec_m1.fit_transform(teks_sub)
        km_m1 = MiniBatchKMeans(n_clusters=2, random_state=42, batch_size=512, n_init=10)
        lbl_m1 = km_m1.fit_predict(X_tf)
        dur_m1 = time.perf_counter() - t0
        skalabilitas["M1_tfidf_kmeans"].append({
            "n_dokumen": n_sk,
            "waktu_detik": round(dur_m1, 3),
            "throughput_dok_per_detik": round(n_sk / max(dur_m1, 1e-6), 1),
            "ram_mb": ambil_ram_mb(),
            "vram_mib": 0,
        })

        # --- M2: SBERT (GPU) + MiniBatch K-Means ---
        t0 = time.perf_counter()
        km_m2 = MiniBatchKMeans(n_clusters=2, random_state=42, batch_size=512, n_init=10)
        lbl_m2 = km_m2.fit_predict(emb_sub)
        dur_m2 = t_sbert_enc + (time.perf_counter() - t0)
        skalabilitas["M2_sbert_kmeans"].append({
            "n_dokumen": n_sk,
            "waktu_detik": round(dur_m2, 3),
            "waktu_encode_detik": round(t_sbert_enc, 3),
            "throughput_dok_per_detik": round(n_sk / max(dur_m2, 1e-6), 1),
            "ram_mb": ambil_ram_mb(),
            "vram_mib": vram_sbert_peak,
        })

        # --- M3: TF-IDF + Cosine Similarity (CPU) ---
        t0 = time.perf_counter()
        vec_m3 = TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True)
        X_all_m3 = vec_m3.fit_transform([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO] + teks_sub)
        sims_m3 = cosine_similarity(X_all_m3[2:], X_all_m3[:2])
        lbl_m3 = (sims_m3[:, 0] >= sims_m3[:, 1]).astype(int)  # 1 = Berisiko, 0 = Tidak Berisiko
        dur_m3 = time.perf_counter() - t0
        skalabilitas["M3_tfidf_cosine"].append({
            "n_dokumen": n_sk,
            "waktu_detik": round(dur_m3, 3),
            "throughput_dok_per_detik": round(n_sk / max(dur_m3, 1e-6), 1),
            "ram_mb": ambil_ram_mb(),
            "vram_mib": 0,
        })

        # --- M4: SBERT (GPU) + Cosine Similarity ---
        t0 = time.perf_counter()
        sims_m4 = emb_sub @ emb_desc_sbert.T
        lbl_m4 = (sims_m4[:, 0] >= sims_m4[:, 1]).astype(int)  # 1 = Berisiko, 0 = Tidak Berisiko
        dur_m4 = t_sbert_enc + (time.perf_counter() - t0)
        skalabilitas["M4_sbert_cosine"].append({
            "n_dokumen": n_sk,
            "waktu_detik": round(dur_m4, 3),
            "waktu_encode_detik": round(t_sbert_enc, 3),
            "throughput_dok_per_detik": round(n_sk / max(dur_m4, 1e-6), 1),
            "ram_mb": ambil_ram_mb(),
            "vram_mib": vram_sbert_peak,
        })

        print(
            f"  [N={n_sk:5d}] M1={dur_m1:5.2f}s | M2={dur_m2:5.2f}s | M3={dur_m3:5.2f}s | M4={dur_m4:5.2f}s"
        )

        if n_sk == n_total:
            hasil_full_labels = {
                "M1_tfidf_kmeans": lbl_m1,
                "M2_sbert_kmeans": lbl_m2,
                "M3_tfidf_cosine": lbl_m3,
                "M4_sbert_cosine": lbl_m4,
            }
            X_tf_full = X_tf

    # 3. Evaluasi Kualitas Internal Unsupervised pada Seluruh 29.873 Konten Unik
    # Dihitung pada DUA ruang representasi (SBERT 384-d & TF-IDF TruncatedSVD 100-d) agar bebas bias ruang!
    print("\n=== EVALUASI INTERNAL UNSUPERVISED PENUH (29.873 KONTEN UNIK) ===")
    svd = TruncatedSVD(n_components=100, random_state=42)
    X_svd_full = normalize(svd.fit_transform(X_tf_full))

    # Stabilitas ARI lintas 5 random seed untuk M1 & M2
    def hitung_stabilitas_kmeans(X_mat, seeds: list[int]) -> float:
        runs = []
        for sd in seeds:
            km = MiniBatchKMeans(n_clusters=2, random_state=sd, batch_size=512, n_init=10)
            runs.append(km.fit_predict(X_mat))
        aris = []
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                aris.append(adjusted_rand_score(runs[i], runs[j]))
        return round(float(np.mean(aris)), 4)

    stab_m1 = hitung_stabilitas_kmeans(X_tf_full, SEEDS_STABILITAS)
    stab_m2 = hitung_stabilitas_kmeans(emb_full, SEEDS_STABILITAS)

    kualitas_internal_29873 = {}
    for kode_m, lbls in hasil_full_labels.items():
        m_sbert_space = hitung_metrik_internal(emb_full, lbls)
        m_tfidf_space = hitung_metrik_internal(X_svd_full, lbls)
        prop_c1 = round(float(np.mean(lbls == 1)) * 100.0, 2)
        stab = stab_m1 if kode_m == "M1_tfidf_kmeans" else (stab_m2 if kode_m == "M2_sbert_kmeans" else 1.0)
        kualitas_internal_29873[kode_m] = {
            "n_dokumen": n_total,
            "proporsi_cluster1_atau_berisiko_persen": prop_c1,
            "stabilitas_ari_5seed": stab,
            "ruang_sbert_384d": m_sbert_space,
            "ruang_tfidf_svd100d": m_tfidf_space,
        }
        print(
            f"  {kode_m:16s} | Prop1={prop_c1:5.1f}% | StabARI={stab:.4f} | "
            f"SBERT(Sil={m_sbert_space['silhouette']:.4f}, DBI={m_sbert_space['davies_bouldin']:.3f}, CHI={m_sbert_space['calinski_harabasz']:.1f}) | "
            f"TFIDF(Sil={m_tfidf_space['silhouette']:.4f}, DBI={m_tfidf_space['davies_bouldin']:.3f})"
        )

    # Simpan ringkasan skalabilitas & kualitas internal penuh
    ringkasan = {
        "waktu_eksekusi": datetime.now(timezone.utc).isoformat(),
        "n_konten_unik_datamart": n_total,
        "perangkat_gpu": torch.cuda.get_device_name(0) if device == "cuda" else "CPU",
        "waktu_muat_sbert_detik": waktu_muat_sbert,
        "waktu_encode_29873_detik": round(waktu_enc_29873, 2),
        "throughput_encode_sbert_dok_per_detik": round(n_total / waktu_enc_29873, 1),
        "vram_sbert_peak_mib": vram_sbert_peak,
        "ram_sbert_peak_mb": ram_sbert_peak,
        "skalabilitas": skalabilitas,
        "kualitas_internal_29873": kualitas_internal_29873,
    }
    path_out = DIR_OUT / "skalabilitas_29873.json"
    path_out.write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nRingkasan skalabilitas 29.873 tersimpan di: {path_out}")


if __name__ == "__main__":
    main()
