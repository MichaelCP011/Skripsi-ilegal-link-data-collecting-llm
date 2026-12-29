r"""
Penyimpanan Model Terlatih (M1-M4) & Mesin Inferensi Terpadu (M1-M5) untuk Portal Web Skripsi.

Model yang disimpan di `D:\SKRIPSI\4_Hasil\model_tersimpan\`:
- `tfidf_vectorizer.joblib`     : TfidfVectorizer (15.000 fitur, unigram+bigram, sublinear_tf, min_df=2)
                                  dilatih pada 29.583 konten unik non-uji (zero data leakage).
- `m1_tfidf_kmeans.joblib`      : MiniBatchKMeans (k=2, seed=42) pada ruang TF-IDF + peta klaster dev_100.
- `m2_sbert_kmeans.joblib`      : MiniBatchKMeans (k=2, seed=42) pada ruang Multilingual SBERT 384-d + peta klaster dev_100.
- `m3_tfidf_cosine_proto.joblib`: Vektor TF-IDF deskripsi prototipe kelas Berisiko vs Tidak Berisiko.
- `m4_sbert_cosine_proto.npz`   : Vektor embedding SBERT 384-d ternormalisasi L2 untuk prototipe 2 kelas.
- `manifest_model_6metode.json` : Manifest versi model, metrik terverifikasi pada N=300 Silver Standard v4/v5,
                                  dan konfigurasi M5 (Ollama qwen3:4b) serta M6 (Gemini 3.1 Flash-Lite).

Penggunaan CLI:
1. Latih, verifikasi terhadap N=300 v4/v5, dan simpan seluruh model:
   `python 3_Modelling/simpan_dan_inferensi_6metode.py --latih-simpan`
2. Inferensi satu situs dari stdin JSON (dipanggil Next.js API `/api/analisis-url`):
   `python 3_Modelling/simpan_dan_inferensi_6metode.py --prediksi --model m3-tfidf-cosine`
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ["HF_HOME"] = r"D:\SKRIPSI\.hf_cache"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import joblib
import numpy as np
import requests
from sklearn.cluster import MiniBatchKMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DIR_SCRIPT = Path(__file__).resolve().parent
DIR_ROOT = DIR_SCRIPT.parent
DIR_V3 = DIR_ROOT / "4_Hasil" / "evaluasi_v3"
DIR_V4 = DIR_ROOT / "4_Hasil" / "evaluasi_v4"
DIR_MODEL = DIR_ROOT / "4_Hasil" / "model_tersimpan"

if str(DIR_SCRIPT) not in sys.path:
    sys.path.insert(0, str(DIR_SCRIPT))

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
        "indikator_terdeteksi": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["kategori_risiko", "tingkat_keyakinan", "alasan_singkat"],
}

SBERT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def format_dokumen_seragam(
    dom: str,
    judul: str | None,
    meta: str | None,
    teks: str | None,
    sertakan_metadata: bool = True,
) -> str:
    """Format teks seragam persis seperti eksperimen M1-M6 (mendukung mode tanpa metadata)."""
    if sertakan_metadata:
        return (
            f"Domain: {(dom or '').strip()} | "
            f"Judul: {(judul or '').strip()} | "
            f"Deskripsi: {(meta or '').strip()} | "
            f"Konten: {(teks or '').strip()[:1500]}"
        )
    return (
        f"Judul: {(judul or '').strip()} | "
        f"Konten: {(teks or '').strip()[:1500]}"
    )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pastikan_ollama_aktif() -> str:
    """Mencari server Ollama aktif yang sudah memuat model qwen3:4b (cek 11435 dulu lalu 11434)."""
    kandidat = []
    env_base = os.environ.get("OLLAMA_API_BASE", "").strip().rstrip("/")
    if env_base:
        kandidat.append(env_base)
    for b in ("http://127.0.0.1:11435", "http://127.0.0.1:11434"):
        if b not in kandidat:
            kandidat.append(b)

    for base in kandidat:
        try:
            r = requests.get(f"{base}/api/tags", timeout=3)
            if r.status_code == 200:
                names = [m.get("name", "") for m in r.json().get("models", [])]
                if any("qwen3:4b" in n for n in names):
                    return base
        except Exception:
            continue

    # Jika belum aktif, nyalakan daemon Ollama dengan OLLAMA_MODELS=D:\ollama_models pada 11435
    ollama_exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
    if not ollama_exe.exists():
        raise RuntimeError(
            "Model lokal Ollama qwen3:4b belum aktif dan biner ollama.exe tidak ditemukan."
        )
    target_base = "http://127.0.0.1:11435"
    env = os.environ.copy()
    env["OLLAMA_MODELS"] = r"D:\ollama_models"
    env["OLLAMA_HOST"] = "127.0.0.1:11435"
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen(
        [str(ollama_exe), "serve"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    for _ in range(20):
        time.sleep(0.8)
        try:
            r = requests.get(f"{target_base}/api/tags", timeout=2)
            if r.status_code == 200:
                names = [m.get("name", "") for m in r.json().get("models", [])]
                if any("qwen3:4b" in n for n in names):
                    return target_base
        except Exception:
            pass
    raise RuntimeError("Gagal menghubungi server Ollama lokal dengan model qwen3:4b pada port 11435.")


def latih_dan_simpan() -> None:
    from sentence_transformers import SentenceTransformer
    from klasifikasi_llm import buat_koneksi_db

    DIR_MODEL.mkdir(parents=True, exist_ok=True)

    print("=== MEMUAT KORPUS 29.883 UNIK & SILVER STANDARD V4/V5 ===")
    silver = json.loads((DIR_V4 / "silver_standard_300_v4.json").read_text(encoding="utf-8"))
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
        teks_map = {
            int(r[0]): format_dokumen_seragam(r[1], r[2], r[3], r[4], True)
            for r in cur.fetchall()
        }

    uji_items = silver["uji_300"]
    dev_items = silver["dev_100"]
    uji_id_set = {int(x["id_situs"]) for x in uji_items}

    non_test_mask = np.array([int(sid) not in uji_id_set for sid in ids_all], dtype=bool)
    non_test_ids = ids_all[non_test_mask]
    teks_non_test = [teks_map[int(sid)] for sid in non_test_ids]
    emb_non_test = emb_all[non_test_mask]

    teks_uji = [teks_map[int(x["id_situs"])] for x in uji_items]
    teks_dev = [teks_map[int(x["id_situs"])] for x in dev_items]
    uji_pos = np.array([id_to_pos[int(x["id_situs"])] for x in uji_items], dtype=int)
    dev_pos = np.array([id_to_pos[int(x["id_situs"])] for x in dev_items], dtype=int)
    emb_uji = emb_all[uji_pos]
    emb_dev = emb_all[dev_pos]

    y_true_uji = np.array([1 if x["label_silver"] == "Berisiko" else 0 for x in uji_items], dtype=int)
    y_true_dev = np.array([1 if x["label_silver"] == "Berisiko" else 0 for x in dev_items], dtype=int)

    print(f"Korpus non-uji: {len(teks_non_test):,} dokumen | dev: {len(dev_items)} | uji: {len(uji_items)}")

    # 1. Fit TF-IDF Vectorizer (M1 & M3)
    t0 = time.perf_counter()
    vec_tf = TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True, min_df=2)
    X_tf_nontest = vec_tf.fit_transform(teks_non_test)
    X_tf_dev = vec_tf.transform(teks_dev)
    X_tf_uji = vec_tf.transform(teks_uji)
    X_tf_desc = vec_tf.transform([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO])
    print(f"[TF-IDF] Selesai fit {X_tf_nontest.shape} dalam {time.perf_counter()-t0:.2f}s")

    # 2. Fit M1: TF-IDF + MiniBatch K-Means (seed=42)
    km_m1 = MiniBatchKMeans(n_clusters=2, random_state=42, batch_size=512, n_init=10)
    km_m1.fit(X_tf_nontest)
    cd1 = km_m1.predict(X_tf_dev)
    cu1 = km_m1.predict(X_tf_uji)
    p1_c0 = float(np.mean(y_true_dev[cd1 == 0])) if np.any(cd1 == 0) else 0.0
    p1_c1 = float(np.mean(y_true_dev[cd1 == 1])) if np.any(cd1 == 1) else 0.0
    cb_m1 = 1 if p1_c1 >= p1_c0 else 0
    acc_m1 = float(np.mean((cu1 == cb_m1).astype(int) == y_true_uji)) * 100.0
    print(f"[M1 TF-IDF + K-Means] cluster_berisiko={cb_m1} | Acc(N=300)={acc_m1:.2f}% ({int(np.sum((cu1 == cb_m1).astype(int) == y_true_uji))}/300)")

    # 3. Fit M2: Multilingual SBERT + MiniBatch K-Means (seed=42)
    km_m2 = MiniBatchKMeans(n_clusters=2, random_state=42, batch_size=512, n_init=10)
    km_m2.fit(emb_non_test)
    cd2 = km_m2.predict(emb_dev)
    cu2 = km_m2.predict(emb_uji)
    p2_c0 = float(np.mean(y_true_dev[cd2 == 0])) if np.any(cd2 == 0) else 0.0
    p2_c1 = float(np.mean(y_true_dev[cd2 == 1])) if np.any(cd2 == 1) else 0.0
    cb_m2 = 1 if p2_c1 >= p2_c0 else 0
    acc_m2 = float(np.mean((cu2 == cb_m2).astype(int) == y_true_uji)) * 100.0
    print(f"[M2 SBERT + K-Means]  cluster_berisiko={cb_m2} | Acc(N=300)={acc_m2:.2f}% ({int(np.sum((cu2 == cb_m2).astype(int) == y_true_uji))}/300)")

    # 4. Verifikasi M3: TF-IDF + Cosine Similarity
    sims_m3 = cosine_similarity(X_tf_uji, X_tf_desc)
    pred_m3 = (sims_m3[:, 0] >= sims_m3[:, 1]).astype(int)
    acc_m3 = float(np.mean(pred_m3 == y_true_uji)) * 100.0
    print(f"[M3 TF-IDF + Cosine]  Acc(N=300)={acc_m3:.2f}% ({int(np.sum(pred_m3 == y_true_uji))}/300)")

    # 5. Hitung & Verifikasi M4: SBERT + Cosine Similarity
    sbert_cpu = SentenceTransformer(SBERT_MODEL_NAME, device="cpu", local_files_only=True)
    emb_desc = sbert_cpu.encode([DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO], normalize_embeddings=True)
    sims_m4 = emb_uji @ emb_desc.T
    pred_m4 = (sims_m4[:, 0] >= sims_m4[:, 1]).astype(int)
    acc_m4 = float(np.mean(pred_m4 == y_true_uji)) * 100.0
    print(f"[M4 SBERT + Cosine]   Acc(N=300)={acc_m4:.2f}% ({int(np.sum(pred_m4 == y_true_uji))}/300)")

    # 6. Simpan seluruh artefak ke 4_Hasil/model_tersimpan/
    p_vec = DIR_MODEL / "tfidf_vectorizer.joblib"
    p_m1 = DIR_MODEL / "m1_tfidf_kmeans.joblib"
    p_m2 = DIR_MODEL / "m2_sbert_kmeans.joblib"
    p_m3 = DIR_MODEL / "m3_tfidf_cosine_proto.joblib"
    p_m4 = DIR_MODEL / "m4_sbert_cosine_proto.npz"
    p_man = DIR_MODEL / "manifest_model_6metode.json"

    joblib.dump(vec_tf, p_vec, compress=3)
    joblib.dump(
        {
            "kmeans": km_m1,
            "cluster_berisiko": int(cb_m1),
            "prop_dev_c0_persen": round(p1_c0 * 100, 2),
            "prop_dev_c1_persen": round(p1_c1 * 100, 2),
            "n_fit": int(len(teks_non_test)),
        },
        p_m1,
        compress=3,
    )
    joblib.dump(
        {
            "kmeans": km_m2,
            "cluster_berisiko": int(cb_m2),
            "prop_dev_c0_persen": round(p2_c0 * 100, 2),
            "prop_dev_c1_persen": round(p2_c1 * 100, 2),
            "n_fit": int(len(emb_non_test)),
            "sbert_model": SBERT_MODEL_NAME,
        },
        p_m2,
        compress=3,
    )
    joblib.dump(
        {
            "X_tf_desc": X_tf_desc,
            "deskripsi_berisiko": DESKRIPSI_BERISIKO,
            "deskripsi_tidak_berisiko": DESKRIPSI_TIDAK_BERISIKO,
        },
        p_m3,
        compress=3,
    )
    np.savez_compressed(p_m4, emb_desc=emb_desc.astype(np.float32))

    manifest = {
        "dibuat_pada": datetime.now(timezone.utc).isoformat(),
        "versi_eksperimen": "v4_v5_teraudit",
        "n_fit_nontest": int(len(teks_non_test)),
        "n_uji_silver": int(len(uji_items)),
        "artefak": {
            p.name: {"ukuran_bytes": p.stat().st_size, "sha256": sha256_file(p)}
            for p in (p_vec, p_m1, p_m2, p_m3, p_m4)
        },
        "metode": {
            "m1-tfidf-kmeans": {
                "kode": "M1",
                "nama": "TF-IDF + MiniBatch K-Means",
                "akurasi_silver_300": round(acc_m1, 2),
                "cluster_berisiko": int(cb_m1),
            },
            "m2-sbert-kmeans": {
                "kode": "M2",
                "nama": "Multilingual SBERT + MiniBatch K-Means",
                "akurasi_silver_300": round(acc_m2, 2),
                "cluster_berisiko": int(cb_m2),
                "sbert_model": SBERT_MODEL_NAME,
            },
            "m3-tfidf-cosine": {
                "kode": "M3",
                "nama": "TF-IDF + Cosine Similarity",
                "akurasi_silver_300": round(acc_m3, 2),
            },
            "m4-sbert-cosine": {
                "kode": "M4",
                "nama": "Multilingual SBERT + Cosine Similarity",
                "akurasi_silver_300": round(acc_m4, 2),
                "sbert_model": SBERT_MODEL_NAME,
            },
            "m5-qwen3-4b": {
                "kode": "M5",
                "nama": "LLM Lokal Ollama Qwen3 4B",
                "ollama_model": "qwen3:4b",
                "lokasi_model": r"D:\ollama_models",
                "akurasi_silver_300": 74.33,
            },
            "m6-gemini-3.1-flash-lite": {
                "kode": "M6",
                "nama": "LLM Cloud Gemini 3.1 Flash-Lite",
                "gemini_model": "gemini-3.1-flash-lite",
                "akurasi_silver_300": 82.67,
            },
        },
    }
    p_man.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSeluruh model tersimpan rapi di: {DIR_MODEL}")


def sigmoid_skor(delta: float, skala: float = 8.0) -> float:
    x = max(-20.0, min(20.0, delta * skala))
    return 1.0 / (1.0 + math.exp(-x))


def ambil_fitur_tfidf_teratas(vec: TfidfVectorizer, X_row, batas: int = 6) -> list[str]:
    arr = X_row.toarray()[0]
    nz = np.where(arr > 0)[0]
    if len(nz) == 0:
        return []
    top_idx = nz[np.argsort(arr[nz])[::-1][:batas]]
    names = vec.get_feature_names_out()
    return [f"{names[i]} ({arr[i]:.2f})" for i in top_idx]


def prediksi_satu_situs(model_id: str, payload: dict) -> dict:
    t0 = time.perf_counter()
    domain = str(payload.get("domain") or "").strip()
    judul = str(payload.get("judul") or "").strip()
    deskripsi = str(payload.get("deskripsi_meta") or "").strip()
    teks_bersih = str(payload.get("teks_bersih") or "").strip()
    sertakan_meta = bool(payload.get("sertakan_metadata", True))
    dok = format_dokumen_seragam(domain, judul, deskripsi, teks_bersih, sertakan_meta)

    if model_id == "m1-tfidf-kmeans":
        vec: TfidfVectorizer = joblib.load(DIR_MODEL / "tfidf_vectorizer.joblib")
        pack = joblib.load(DIR_MODEL / "m1_tfidf_kmeans.joblib")
        km: MiniBatchKMeans = pack["kmeans"]
        cb = int(pack["cluster_berisiko"])
        ca = 1 - cb

        X = vec.transform([dok])
        cid = int(km.predict(X)[0])
        dists = km.transform(X)[0]
        d_b = float(dists[cb])
        d_a = float(dists[ca])
        # Semakin kecil jarak ke centroid berisiko dibanding aman -> skor risiko tinggi
        prob_b = sigmoid_skor(d_a - d_b, skala=6.0)
        berisiko = cid == cb
        skor_risiko = int(round(prob_b * 100))
        if berisiko and skor_risiko < 52:
            skor_risiko = 55
        if (not berisiko) and skor_risiko > 48:
            skor_risiko = 45
        keyakinan = round(max(0.51, min(0.95, abs(prob_b - 0.5) * 2.0 * 0.45 + 0.50)), 4)
        top_terms = ambil_fitur_tfidf_teratas(vec, X, batas=5)
        indikator = [
            f"Klaster K-Means #{cid} ({'Berisiko' if berisiko else 'Tidak Berisiko'})",
            f"Jarak centroid Berisiko: {d_b:.4f}",
            f"Jarak centroid Tidak Berisiko: {d_a:.4f}",
        ] + [f"Token TF-IDF: {t}" for t in top_terms[:3]]
        ringkasan = (
            f"Metode M1 (TF-IDF + MiniBatch K-Means) menempatkan dokumen ke klaster #{cid} "
            f"yang dipetakan sebagai {'Berisiko' if berisiko else 'Tidak Berisiko'} "
            f"(jarak ke centroid Berisiko {d_b:.4f} dibanding Tidak Berisiko {d_a:.4f})."
        )
        return {
            "nama_model": "M1 · TF-IDF + MiniBatch K-Means",
            "latensi_ms": int((time.perf_counter() - t0) * 1000),
            "token_input": None,
            "token_output": None,
            "hasil": {
                "metode_kode": "M1",
                "kategori_risiko": "Berisiko" if berisiko else "Tidak Berisiko",
                "kode_kategori": "berisiko" if berisiko else "legal_aman",
                "status_legalitas": "tidak_pasti" if berisiko else "legal",
                "status_keamanan": "tidak_aman" if berisiko else "aman",
                "skor_risiko": skor_risiko,
                "tingkat_keyakinan": keyakinan,
                "nama_brand": None,
                "indikator_terdeteksi": indikator,
                "ringkasan_analisis": ringkasan,
                "detail_metode": {
                    "klaster_terpilih": cid,
                    "klaster_berisiko": cb,
                    "jarak_berisiko": round(d_b, 4),
                    "jarak_tidak_berisiko": round(d_a, 4),
                    "top_tfidf": top_terms,
                },
            },
        }

    if model_id == "m3-tfidf-cosine":
        vec: TfidfVectorizer = joblib.load(DIR_MODEL / "tfidf_vectorizer.joblib")
        pack = joblib.load(DIR_MODEL / "m3_tfidf_cosine_proto.joblib")
        X_desc = pack["X_tf_desc"]
        X = vec.transform([dok])
        sims = cosine_similarity(X, X_desc)[0]
        sim_b = float(sims[0])
        sim_a = float(sims[1])
        berisiko = sim_b >= sim_a
        selisih = sim_b - sim_a
        prob_b = sigmoid_skor(selisih, skala=22.0)
        skor_risiko = int(round(prob_b * 100))
        if berisiko and skor_risiko < 52:
            skor_risiko = 54
        if (not berisiko) and skor_risiko > 48:
            skor_risiko = 46
        keyakinan = round(max(0.51, min(0.96, abs(prob_b - 0.5) * 2.0 * 0.45 + 0.50)), 4)

        # Cari kata yang saling beririsan dengan prototipe pemenang
        proto_idx = 0 if berisiko else 1
        irisan = X.multiply(X_desc[proto_idx]).toarray()[0]
        nz = np.where(irisan > 0)[0]
        names = vec.get_feature_names_out()
        top_match = [
            f"{names[i]} ({irisan[i]:.3f})"
            for i in nz[np.argsort(irisan[nz])[::-1][:4]]
        ]
        indikator = [
            f"Cosine Berisiko: {sim_b:.4f}",
            f"Cosine Tidak Berisiko: {sim_a:.4f}",
            f"Selisih: {selisih:+.4f}",
        ] + [f"Irisan fitur: {t}" for t in top_match]
        ringkasan = (
            f"Metode M3 (TF-IDF + Cosine Similarity) menghasilkan kemiripan kosinus {sim_b:.4f} "
            f"terhadap prototipe Berisiko dan {sim_a:.4f} terhadap prototipe Tidak Berisiko "
            f"(selisih {selisih:+.4f}), sehingga dikategorikan sebagai "
            f"{'Berisiko' if berisiko else 'Tidak Berisiko'}."
        )
        return {
            "nama_model": "M3 · TF-IDF + Cosine Similarity",
            "latensi_ms": int((time.perf_counter() - t0) * 1000),
            "token_input": None,
            "token_output": None,
            "hasil": {
                "metode_kode": "M3",
                "kategori_risiko": "Berisiko" if berisiko else "Tidak Berisiko",
                "kode_kategori": "berisiko" if berisiko else "legal_aman",
                "status_legalitas": "tidak_pasti" if berisiko else "legal",
                "status_keamanan": "tidak_aman" if berisiko else "aman",
                "skor_risiko": skor_risiko,
                "tingkat_keyakinan": keyakinan,
                "nama_brand": None,
                "indikator_terdeteksi": indikator,
                "ringkasan_analisis": ringkasan,
                "detail_metode": {
                    "cosine_berisiko": round(sim_b, 4),
                    "cosine_tidak_berisiko": round(sim_a, 4),
                    "selisih_cosine": round(selisih, 4),
                    "irisan_fitur": top_match,
                },
            },
        }

    if model_id in ("m2-sbert-kmeans", "m4-sbert-cosine"):
        from sentence_transformers import SentenceTransformer

        sbert = SentenceTransformer(SBERT_MODEL_NAME, device="cpu", local_files_only=True)
        emb = sbert.encode([dok], normalize_embeddings=True, show_progress_bar=False)

        if model_id == "m2-sbert-kmeans":
            pack = joblib.load(DIR_MODEL / "m2_sbert_kmeans.joblib")
            km: MiniBatchKMeans = pack["kmeans"]
            cb = int(pack["cluster_berisiko"])
            ca = 1 - cb
            cid = int(km.predict(emb)[0])
            dists = km.transform(emb)[0]
            d_b = float(dists[cb])
            d_a = float(dists[ca])
            prob_b = sigmoid_skor(d_a - d_b, skala=5.0)
            berisiko = cid == cb
            skor_risiko = int(round(prob_b * 100))
            if berisiko and skor_risiko < 52:
                skor_risiko = 55
            if (not berisiko) and skor_risiko > 48:
                skor_risiko = 45
            keyakinan = round(max(0.51, min(0.95, abs(prob_b - 0.5) * 2.0 * 0.45 + 0.50)), 4)
            indikator = [
                f"Embedding SBERT 384-dimensi (multilingual)",
                f"Klaster K-Means #{cid} ({'Berisiko' if berisiko else 'Tidak Berisiko'})",
                f"Jarak centroid Berisiko: {d_b:.4f}",
                f"Jarak centroid Tidak Berisiko: {d_a:.4f}",
            ]
            ringkasan = (
                f"Metode M2 (Multilingual SBERT + MiniBatch K-Means) memetakan vektor semantik 384-d "
                f"ke klaster #{cid} ({'Berisiko' if berisiko else 'Tidak Berisiko'}) dengan jarak "
                f"centroid Berisiko {d_b:.4f} dibanding Tidak Berisiko {d_a:.4f}."
            )
            return {
                "nama_model": "M2 · SBERT + MiniBatch K-Means",
                "latensi_ms": int((time.perf_counter() - t0) * 1000),
                "token_input": None,
                "token_output": None,
                "hasil": {
                    "metode_kode": "M2",
                    "kategori_risiko": "Berisiko" if berisiko else "Tidak Berisiko",
                    "kode_kategori": "berisiko" if berisiko else "legal_aman",
                    "status_legalitas": "tidak_pasti" if berisiko else "legal",
                    "status_keamanan": "tidak_aman" if berisiko else "aman",
                    "skor_risiko": skor_risiko,
                    "tingkat_keyakinan": keyakinan,
                    "nama_brand": None,
                    "indikator_terdeteksi": indikator,
                    "ringkasan_analisis": ringkasan,
                    "detail_metode": {
                        "klaster_terpilih": cid,
                        "klaster_berisiko": cb,
                        "jarak_berisiko": round(d_b, 4),
                        "jarak_tidak_berisiko": round(d_a, 4),
                    },
                },
            }

        # M4: Multilingual SBERT + Cosine Similarity
        emb_desc = np.load(DIR_MODEL / "m4_sbert_cosine_proto.npz")["emb_desc"]
        sims = (emb @ emb_desc.T)[0]
        sim_b = float(sims[0])
        sim_a = float(sims[1])
        berisiko = sim_b >= sim_a
        selisih = sim_b - sim_a
        prob_b = sigmoid_skor(selisih, skala=10.0)
        skor_risiko = int(round(prob_b * 100))
        if berisiko and skor_risiko < 52:
            skor_risiko = 54
        if (not berisiko) and skor_risiko > 48:
            skor_risiko = 46
        keyakinan = round(max(0.51, min(0.96, abs(prob_b - 0.5) * 2.0 * 0.45 + 0.50)), 4)
        indikator = [
            "Embedding SBERT 384-dimensi (multilingual)",
            f"Cosine Berisiko: {sim_b:.4f}",
            f"Cosine Tidak Berisiko: {sim_a:.4f}",
            f"Selisih semantik: {selisih:+.4f}",
        ]
        ringkasan = (
            f"Metode M4 (Multilingual SBERT + Cosine Similarity) menghasilkan kesamaan semantik "
            f"{sim_b:.4f} terhadap prototipe Berisiko dan {sim_a:.4f} terhadap prototipe Tidak Berisiko "
            f"(selisih {selisih:+.4f}), sehingga dikategorikan sebagai "
            f"{'Berisiko' if berisiko else 'Tidak Berisiko'}."
        )
        return {
            "nama_model": "M4 · SBERT + Cosine Similarity",
            "latensi_ms": int((time.perf_counter() - t0) * 1000),
            "token_input": None,
            "token_output": None,
            "hasil": {
                "metode_kode": "M4",
                "kategori_risiko": "Berisiko" if berisiko else "Tidak Berisiko",
                "kode_kategori": "berisiko" if berisiko else "legal_aman",
                "status_legalitas": "tidak_pasti" if berisiko else "legal",
                "status_keamanan": "tidak_aman" if berisiko else "aman",
                "skor_risiko": skor_risiko,
                "tingkat_keyakinan": keyakinan,
                "nama_brand": None,
                "indikator_terdeteksi": indikator,
                "ringkasan_analisis": ringkasan,
                "detail_metode": {
                    "cosine_berisiko": round(sim_b, 4),
                    "cosine_tidak_berisiko": round(sim_a, 4),
                    "selisih_cosine": round(selisih, 4),
                },
            },
        }

    if model_id == "m5-qwen3-4b":
        ollama_base = pastikan_ollama_aktif()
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
                    {"role": "user", "content": dok},
                ],
            },
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()
        tok_in = int(data.get("prompt_eval_count") or 0)
        tok_out = int(data.get("eval_count") or 0)
        parsed = json.loads(data["message"]["content"])
        kat = parsed.get("kategori_risiko", "Tidak Berisiko")
        berisiko = kat == "Berisiko"
        conf = max(0.0, min(1.0, float(parsed.get("tingkat_keyakinan", 0.75))))
        alasan = str(parsed.get("alasan_singkat", "")).strip()
        indikator = parsed.get("indikator_terdeteksi")
        if not isinstance(indikator, list) or not indikator:
            indikator = [
                "Inferensi LLM lokal 4B (Ollama RTX 3050)",
                f"Putusan 2 kelas: {kat}",
                f"Token: {tok_in} in / {tok_out} out",
            ]
        else:
            indikator = [str(x) for x in indikator[:6]]
        skor_risiko = int(round(conf * 100)) if berisiko else int(round((1.0 - conf) * 100))
        skor_risiko = max(0, min(100, skor_risiko))
        return {
            "nama_model": "M5 · Ollama Qwen3 4B",
            "latensi_ms": int((time.perf_counter() - t0) * 1000),
            "token_input": tok_in,
            "token_output": tok_out,
            "hasil": {
                "metode_kode": "M5",
                "kategori_risiko": "Berisiko" if berisiko else "Tidak Berisiko",
                "kode_kategori": "berisiko" if berisiko else "legal_aman",
                "status_legalitas": "tidak_pasti" if berisiko else "legal",
                "status_keamanan": "tidak_aman" if berisiko else "aman",
                "skor_risiko": skor_risiko,
                "tingkat_keyakinan": round(conf, 4),
                "nama_brand": None,
                "indikator_terdeteksi": indikator,
                "ringkasan_analisis": alasan or f"Qwen3 4B mengategorikan situs ini sebagai {kat}.",
                "detail_metode": {
                    "ollama_endpoint": ollama_base,
                    "model_lokal": "qwen3:4b",
                    "temperature": 0.1,
                },
            },
        }

    raise ValueError(f"Model lokal tidak dikenal: {model_id}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Simpan dan jalankan inferensi model M1-M5 skripsi.")
    parser.add_argument("--latih-simpan", action="store_true", help="Fit ulang M1-M4 pada 29.583 non-uji dan simpan ke 4_Hasil/model_tersimpan/")
    parser.add_argument("--prediksi", action="store_true", help="Jalankan inferensi 1 situs membaca JSON dari stdin")
    parser.add_argument("--model", type=str, default="m3-tfidf-cosine", help="ID model (m1-tfidf-kmeans .. m5-qwen3-4b)")
    args = parser.parse_args()

    if args.latih_simpan:
        latih_dan_simpan()
        return

    if args.prediksi:
        raw = sys.stdin.read().strip()
        if not raw:
            raise SystemExit("ERROR: stdin JSON kosong.")
        payload = json.loads(raw)
        hasil = prediksi_satu_situs(args.model.strip(), payload)
        sys.stdout.write(json.dumps(hasil, ensure_ascii=False))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
