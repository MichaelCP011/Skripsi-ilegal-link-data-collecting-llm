r"""
Pembangkit 5 Diagram Akademik Standar ITPLN 2025 untuk Skripsi Versi 3 (300 DPI):
1. gambar_v3_kerangka_pemikiran.png         (BAB II — Gambar 2.1)
2. gambar_v3_crisp_dm.png                   (BAB III — Gambar 3.1)
3. gambar_v3_flowchart_formal.png           (BAB III — Gambar 3.2, Simbol Baku Tabel 7 ITPLN)
4. gambar_v3_arsitektur_collecting_warehouse.png (BAB III — Gambar 3.3)
5. gambar_v3_arsitektur_6metode.png         (BAB III — Gambar 3.4)

Seluruh berkas disimpan di `Draft_Skripsi/Gambar/v3/` sehingga seluruh gambar v1 & v2 tetap utuh.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

DIR_OUT = Path(__file__).resolve().parent.parent / "Gambar" / "v3"
DIR_OUT.mkdir(parents=True, exist_ok=True)


def draw_card(
    ax, x, y, w, h, title, bullets, header_bg,
    body_bg="#FFFFFF", border="#1F3A52", wrap_chars=52, font_sz=8.4, header_h=0.44
):
    outer = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=body_bg, edgecolor=border, linewidth=1.35, zorder=2,
    )
    ax.add_patch(outer)
    header = FancyBboxPatch(
        (x, y + h - header_h), w, header_h, boxstyle="round,pad=0.02,rounding_size=0.10",
        facecolor=header_bg, edgecolor=border, linewidth=1.1, zorder=3,
    )
    ax.add_patch(header)
    ax.text(
        x + w / 2, y + h - header_h / 2, title,
        ha="center", va="center", fontsize=9.2, fontweight="bold",
        color="#FFFFFF", family="serif", zorder=4,
    )
    wrapped = [textwrap.fill(b, width=wrap_chars, subsequent_indent="  ") for b in bullets]
    total_lines = sum(blk.count("\n") + 1 for blk in wrapped)
    top_y = y + h - header_h - 0.14
    bot_y = y + 0.12
    usable = top_y - bot_y
    unit = usable / max(total_lines + 0.35 * max(len(wrapped) - 1, 0), 1)
    curr = top_y
    for blk in wrapped:
        n_ln = blk.count("\n") + 1
        bh = n_ln * unit
        ax.text(
            x + 0.16, curr - bh / 2, blk,
            ha="left", va="center", fontsize=font_sz, color="#1A1A1A",
            family="serif", linespacing=1.24, zorder=4,
        )
        curr -= (bh + 0.35 * unit)


def arrow(ax, x1, y1, x2, y2, color="#1F3A52", lw=1.5, ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.26,head_length=0.38", lw=lw, color=color, linestyle=ls),
        zorder=5,
    )


# ==============================================================================
# 1. GAMBAR 2.1 — KERANGKA PEMIKIRAN PENELITIAN (VERSI 3)
# ==============================================================================
def buat_kerangka_pemikiran() -> Path:
    fig, ax = plt.subplots(figsize=(11.6, 10.6), dpi=300)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    ax.text(5.8, 10.48, "KERANGKA PEMIKIRAN PENELITIAN", ha="center", va="center",
            fontsize=13.0, fontweight="bold", color="#14283B", family="serif")
    ax.text(5.8, 10.14, "Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web",
            ha="center", va="center", fontsize=9.4, style="italic", color="#4A5568", family="serif")

    draw_card(
        ax, 0.30, 7.28, 5.25, 2.52,
        "1. PERMASALAHAN DATA ENGINEERING",
        [
            "• Ribuan data teks situs web mentah bersifat multibahasa, tidak terstruktur, penuh duplikasi, dan tanpa label.",
            "• Metode daftar hitam cepat tertinggal terhadap domain baru, sedangkan ML terawasi butuh ribuan label manual.",
            "• Pelabelan manual tunggal oleh mahasiswa rawan bias subjektif pada teks ambigu.",
            "• Dibutuhkan perbandingan adil metode tanpa data latih (0 training labels) untuk pengayaan Data Warehouse.",
        ],
        header_bg="#7D3C2E", body_bg="#FDF8F6", border="#7D3C2E", wrap_chars=53, font_sz=8.4,
    )
    draw_card(
        ax, 6.05, 7.28, 5.25, 2.52,
        "2. LANDASAN TEORI & CELAH PENELITIAN",
        [
            "• Representasi teks: TF-IDF (leksikal) vs Multilingual SBERT (vektor makna 384 dimensi, 50+ bahasa).",
            "• Tiga paradigma tanpa label: MiniBatch K-Means, Cosine Similarity (pengembangan studi dosen ITPLN), dan LLM.",
            "• Kelas operasional Berisiko vs Tidak Berisiko lebih objektif daripada Legal/Ilegal atau Aman/Tidak Aman.",
            "• Celah riset: belum ada komparasi 6 metode pada korpus web nyata beserta RAM/VRAM, skala, dan web portal.",
        ],
        header_bg="#1F3A52", body_bg="#F5F8FA", border="#1F3A52", wrap_chars=53, font_sz=8.4,
    )

    arrow(ax, 2.92, 7.28, 4.30, 6.72)
    arrow(ax, 8.67, 7.28, 7.30, 6.72)

    draw_card(
        ax, 0.30, 3.78, 11.00, 2.90,
        "3. PENDEKATAN SOLUSI & EKSPERIMEN KOMPARATIF (SIKLUS CRISP-DM)",
        [
            "• Akuisisi & Gudang Data (Go VPS Singapura + PostgreSQL 16): Pengumpulan 107.830 rekaman mentah (101.109 situs unik), pembersihan HTML, dan deduplikasi konten SHA-256 -> Data Mart bersih 29.883 konten unik.",
            "• Enam Metode Tanpa Data Latih (Masukan Teks 100% Seragam): M1 (TF-IDF + K-Means), M2 (SBERT + K-Means), M3 (TF-IDF + Cosine), M4 (SBERT + Cosine), M5 (LLM Lokal Ollama Qwen3 4B di RTX 3050), dan M6 (LLM Cloud Gemini 3.1 Flash-Lite).",
            "• Protokol Evaluasi Objektif Tanpa Label Subjektif: (a) Evaluasi internal & skalabilitas 100 -> 29.883 situs; (b) Silver Standard 2 kelas (300 situs: 150 Berisiko + 150 Tidak Berisiko) berbasis konsensus sumber terkurasi (Tranco/Resmi & Threat Feed) + VirusTotal API v3, serta disjoint dev_100 untuk penamaan cluster.",
        ],
        header_bg="#2A6F7B", body_bg="#F4FAFA", border="#2A6F7B", wrap_chars=108, font_sz=8.4,
    )

    arrow(ax, 3.70, 3.78, 2.92, 3.28)
    arrow(ax, 7.90, 3.78, 8.67, 3.28)

    draw_card(
        ax, 0.30, 1.12, 5.25, 2.12,
        "4. EVALUASI 5 DIMENSI DATA ENGINEERING",
        [
            "• Kualitas internal unsupervised (Silhouette, DBI, CHI, 5-seed ARI).",
            "• Ketepatan Silver Standard 300 situs (Accuracy, F1, ARI, NMI, 95% CI, McNemar Holm-Bonferroni).",
            "• Skalabilitas waktu (100 -> 29.883), konsumsi RAM/VRAM RTX 3050.",
            "• Estimasi biaya operasional, kepatuhan JSON, & kebutuhan tenaga manusia.",
        ],
        header_bg="#3A5F4B", body_bg="#F5FAF7", border="#3A5F4B", wrap_chars=53, font_sz=8.3,
    )
    draw_card(
        ax, 6.05, 1.12, 5.25, 2.12,
        "5. DEPLOYMENT & LUARAN PENELITIAN",
        [
            "• Portal web interaktif Next.js terhubung langsung ke PostgreSQL 16 dan API LLM (validasi anti-SSRF, crawl, ETL, klasifikasi, simpan).",
            "• Pengujian fungsional dan keamanan perangkat lunak (Black-Box 8 skenario).",
            "• Panduan pemilihan metode kategorisasi teks otomatis paling tepat guna berdasarkan anggaran, perangkat keras, dan skala data.",
        ],
        header_bg="#2F4858", body_bg="#F5F7F9", border="#2F4858", wrap_chars=53, font_sz=8.3,
    )

    arrow(ax, 2.92, 1.12, 4.40, 0.72)
    arrow(ax, 8.67, 1.12, 7.20, 0.72)

    final_box = FancyBboxPatch(
        (0.75, 0.08), 10.10, 0.60, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor="#14283B", edgecolor="#14283B", linewidth=1.2, zorder=3,
    )
    ax.add_patch(final_box)
    ax.text(
        5.8, 0.38,
        "TUJUAN AKHIR: Rekomendasi Empiris dan Sistem Pengayaan Data Warehouse Otomatis\nBerbasis Perbandingan LLM, Clustering, dan Cosine Similarity Tanpa Data Latih",
        ha="center", va="center", fontsize=9.0, fontweight="bold",
        color="#FFFFFF", family="serif", linespacing=1.25, zorder=4,
    )

    out = DIR_OUT / "gambar_v3_kerangka_pemikiran.png"
    fig.tight_layout(pad=0.22)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 2. GAMBAR 3.1 — METODOLOGI CRISP-DM 6 FASE VERTIKAL (VERSI 3)
# ==============================================================================
def buat_crisp_dm_v3() -> Path:
    fig, ax = plt.subplots(figsize=(11.2, 12.2), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 12.4)
    ax.axis("off")

    ax.text(5.6, 12.08, "ALUR METODOLOGI PENELITIAN BERBASIS CRISP-DM (6 FASE)", ha="center", va="center",
            fontsize=12.6, fontweight="bold", color="#14283B", family="serif")
    ax.text(5.6, 11.74, "Pemetaan Enam Fase CRISP-DM pada Perbandingan LLM, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web",
            ha="center", va="center", fontsize=8.9, style="italic", color="#4A5568", family="serif")

    fases = [
        ("FASE 1", "Business Understanding", "#1F3A52", "#F4F8FB", [
            "• Merumuskan kebutuhan pengayaan otomatis Data Warehouse teks situs web tanpa data latih berlabel.",
            "• Menetapkan skema 2 kelas operasional (Berisiko vs Tidak Berisiko) dan 5 dimensi evaluasi Data Engineering.",
            "• Menyelaraskan rumusan masalah, tujuan, dan ruang lingkup studi kasus (diuraikan lengkap pada BAB I).",
        ]),
        ("FASE 2", "Data Understanding", "#2A6F7B", "#F3FAFA", [
            "• Mengakuisisi 107.830 rekaman mentah (101.109 situs unik) menggunakan crawler Go paralel di VPS Singapura.",
            "• Memadukan 3 jalur bibit (YouTube API, Serper Search, serta umpan publik Tranco, OpenPhish, HaGeZi, Blocklist).",
            "• Mengeksplorasi rasio respons HTTP, keberagaman bahasa, panjang kata, serta duplikasi konten antar-domain.",
        ]),
        ("FASE 3", "Data Preparation", "#3A5F4B", "#F5FAF7", [
            "• Menjalankan pipeline ETL Python menuju PostgreSQL 16 (Star Schema) dengan kanonikalisasi URL dan pembersihan HTML.",
            "• Menerapkan deduplikasi konten SHA-256 lintas domain -> membentuk Data Mart bersih berisi 29.883 konten unik.",
            "• Menyusun masukan teks seragam (domain + judul + deskripsi + 1.500 karakter) dan Silver Standard objektif 300 situs + dev 100 situs.",
        ]),
        ("FASE 4", "Modeling", "#8A5A2B", "#FDF9F3", [
            "• Membangun 6 metode tanpa data latih pada input seragam: M1 (TF-IDF + K-Means), M2 (SBERT + K-Means), M3 (TF-IDF + Cosine), M4 (SBERT + Cosine).",
            "• Menjalankan M5 (LLM Lokal Ollama Qwen3 4B pada RTX 3050 4 GB) dan M6 (LLM Cloud Gemini 3.1 Flash-Lite) dengan JSON terstruktur.",
            "• Menjaga zero leakage: K-Means fit di luar uji dan penamaan cluster memakai disjoint dev_100.",
        ]),
        ("FASE 5", "Evaluation", "#7D3C2E", "#FDF6F5", [
            "• Mengukur kualitas internal unsupervised (Silhouette, DBI, CHI, 5-seed ARI) dan kurva skalabilitas 100 -> 29.883 situs.",
            "• Mengevaluasi ketepatan eksternal Silver Standard (Accuracy, Precision, Recall, F1, ARI, NMI, Bootstrap 95% CI, McNemar Holm-Bonferroni).",
            "• Membandingkan RAM, VRAM GPU, throughput, biaya API, kepatuhan JSON, kebutuhan tenaga manusia, dan analisis kesalahan.",
        ]),
        ("FASE 6", "Deployment", "#2F4858", "#F4F7F9", [
            "• Mewujudkan alur pemeriksaan otomatis (validasi anti-SSRF -> crawl -> ETL -> inferensi LLM -> simpan PostgreSQL) pada portal web Next.js.",
            "• Menyediakan antarmuka eksplorasi Data Warehouse dan visualisasi interaktif hasil pengayaan data.",
            "• Melakukan pengujian Black-Box 8 skenario (positif, negatif, dan keamanan SSRF) serta merumuskan panduan adopsi metode.",
        ]),
    ]

    y_top = 11.42
    box_h = 1.62
    gap = 0.28
    for idx, (tag, nama, col, bg, bullets) in enumerate(fases):
        y = y_top - idx * (box_h + gap) - box_h
        # Badge kiri
        badge = FancyBboxPatch(
            (0.35, y), 2.25, box_h, boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=col, edgecolor=col, linewidth=1.2, zorder=3,
        )
        ax.add_patch(badge)
        ax.text(1.475, y + box_h * 0.65, tag, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#E2E8F0", family="serif", zorder=4)
        ax.text(1.475, y + box_h * 0.36, textwrap.fill(nama, 16), ha="center", va="center", fontsize=9.8, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)

        # Panel kanan
        panel = FancyBboxPatch(
            (2.75, y), 7.80, box_h, boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=bg, edgecolor=col, linewidth=1.25, zorder=2,
        )
        ax.add_patch(panel)
        wrapped = [textwrap.fill(b, width=82, subsequent_indent="  ") for b in bullets]
        tot_ln = sum(w.count("\n") + 1 for w in wrapped)
        u_h = (box_h - 0.20) / max(tot_ln + 0.3 * (len(wrapped) - 1), 1)
        cy = y + box_h - 0.10
        for blk in wrapped:
            nl = blk.count("\n") + 1
            bh = nl * u_h
            ax.text(2.93, cy - bh / 2, blk, ha="left", va="center", fontsize=8.3, color="#1A1A1A", family="serif", linespacing=1.22, zorder=4)
            cy -= (bh + 0.3 * u_h)

        if idx < len(fases) - 1:
            arrow(ax, 5.60, y, 5.60, y - gap + 0.02, color="#1F3A52", lw=1.6)

    # Panah iterasi balik CRISP-DM di sisi kanan (Evaluation -> Data Preparation & Business Understanding)
    y_eval = y_top - 4 * (box_h + gap) - box_h / 2
    y_prep = y_top - 2 * (box_h + gap) - box_h / 2
    ax.plot([10.55, 10.92, 10.92], [y_eval, y_eval, y_prep], color="#7D3C2E", lw=1.4, linestyle="--", zorder=4)
    arrow(ax, 10.92, y_prep, 10.57, y_prep, color="#7D3C2E", lw=1.4, ls="--")
    ax.text(11.02, (y_eval + y_prep) / 2, "Iterasi Perbaikan Data & Model", rotation=90,
            ha="center", va="center", fontsize=8.0, style="italic", color="#7D3C2E", family="serif")

    out = DIR_OUT / "gambar_v3_crisp_dm.png"
    fig.tight_layout(pad=0.22)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 3. GAMBAR 3.2 — FLOWCHART FORMAL TABEL 7 ITPLN 2025 (VERSI 3)
# ==============================================================================
def draw_terminator(ax, cx, cy, w, h, txt, bg="#1F3A52", fg="#FFFFFF"):
    p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0.01,rounding_size={h/2}",
                       facecolor=bg, edgecolor="#14283B", linewidth=1.35, zorder=3)
    ax.add_patch(p)
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.6, fontweight="bold", color=fg, family="serif", zorder=4)


def draw_io(ax, cx, cy, w, h, txt, bg="#EDF5FA", border="#1F3A52"):
    dx = 0.25
    pts = [(cx - w / 2 + dx, cy + h / 2), (cx + w / 2 + dx, cy + h / 2),
           (cx + w / 2 - dx, cy - h / 2), (cx - w / 2 - dx, cy - h / 2)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=bg, edgecolor=border, linewidth=1.3, zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.0, color="#141413", family="serif", linespacing=1.18, zorder=4)


def draw_process(ax, cx, cy, w, h, txt, bg="#FFFFFF", border="#1F3A52", predefined=False):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=bg, edgecolor=border, linewidth=1.3, zorder=3))
    if predefined:
        ax.plot([cx - w / 2 + 0.16, cx - w / 2 + 0.16], [cy - h / 2, cy + h / 2], color=border, lw=1.2, zorder=4)
        ax.plot([cx + w / 2 - 0.16, cx + w / 2 - 0.16], [cy - h / 2, cy + h / 2], color=border, lw=1.2, zorder=4)
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.0, color="#141413", family="serif", linespacing=1.18, zorder=4)


def draw_decision(ax, cx, cy, w, h, txt, bg="#FDF6EC", border="#8A5A2B"):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=bg, edgecolor=border, linewidth=1.3, zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=7.6, fontweight="bold", color="#141413", family="serif", linespacing=1.12, zorder=4)


def draw_db(ax, cx, cy, w, h, txt, bg="#F2FAF6", border="#2A6F7B"):
    eh = 0.18
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + eh / 2), w, h - eh, facecolor=bg, edgecolor=border, linewidth=1.3, zorder=3))
    ax.add_patch(Ellipse((cx, cy - h / 2 + eh / 2), w, eh, facecolor=bg, edgecolor=border, linewidth=1.3, zorder=3))
    ax.add_patch(Ellipse((cx, cy + h / 2 - eh / 2), w, eh, facecolor="#DDF1EC", edgecolor=border, linewidth=1.3, zorder=4))
    ax.text(cx, cy - 0.04, txt, ha="center", va="center", fontsize=7.8, color="#141413", family="serif", linespacing=1.16, zorder=5)


def buat_flowchart_formal_v3() -> Path:
    fig, ax = plt.subplots(figsize=(11.4, 13.0), dpi=300)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 13.2)
    ax.axis("off")

    ax.text(5.7, 12.90, "FLOWCHART FORMAL ALUR KERJA SISTEM (SIMBOL BAKU TABEL 7 ITPLN 2025)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#14283B", family="serif")
    ax.text(5.7, 12.58, "Akuisisi Paralel, Deduplikasi SHA-256, Perbandingan 6 Metode (M1-M6), Evaluasi 5 Dimensi, dan Portal Web",
            ha="center", va="center", fontsize=8.8, style="italic", color="#4A5568", family="serif")

    # Kolom kiri (x=3.1): Akuisisi & Persiapan Data
    draw_terminator(ax, 3.1, 11.95, 2.2, 0.50, "MULAI")
    arrow(ax, 3.1, 11.70, 3.1, 11.35)

    draw_io(ax, 3.1, 10.95, 4.0, 0.78, "Input Bibit URL Multi-Sumber\n(YouTube API, Serper, Tranco, Threat Feed)")
    arrow(ax, 3.1, 10.56, 3.1, 10.22)

    draw_process(ax, 3.1, 9.75, 4.4, 0.90, "Akuisisi Paralel Bahasa Go (VPS Singapura)\nBreadth-First & Depth-Limited Crawling\nPemindaian Pasif HTTP, IP, SSL, & HTML", predefined=True)
    arrow(ax, 3.1, 9.30, 3.1, 8.92)

    draw_db(ax, 3.1, 8.42, 3.7, 0.96, "Staging & Star Schema PostgreSQL 16\n107.830 Rekaman (101.109 Situs Unik)")
    arrow(ax, 3.1, 7.94, 3.1, 7.56)

    draw_process(ax, 3.1, 7.12, 4.4, 0.84, "ETL Cleaning & Deduplikasi SHA-256\nNormalisasi URL, Pembersihan Teks,\nHashing Konten (FIPS PUB 180-4)")
    arrow(ax, 3.1, 6.70, 3.1, 6.28)

    draw_decision(ax, 3.1, 5.62, 3.5, 1.28, "Sukses HTTP &\n>= 20 Kata &\nUnik SHA-256?")

    # Cabang Tidak -> Arsip Gagal/Duplikat (rapi di kiri tanpa menimpa silinder Data Mart)
    arrow(ax, 1.35, 5.62, 0.88, 5.62, color="#7D3C2E")
    ax.text(1.12, 5.76, "Tidak", fontsize=7.6, fontweight="bold", color="#7D3C2E", ha="center", family="serif")
    arrow(ax, 0.88, 5.62, 0.88, 4.42, color="#7D3C2E")
    draw_process(ax, 0.98, 3.96, 1.56, 0.90, "Arsip Gagal /\nDuplikat\n(2.082 situs)", bg="#FDF6F5", border="#7D3C2E")

    # Cabang Ya -> Data Mart
    arrow(ax, 3.1, 4.98, 3.1, 4.48)
    ax.text(3.32, 4.74, "Ya", fontsize=7.6, fontweight="bold", color="#2A6F7B", ha="left", family="serif")
    draw_db(ax, 3.55, 3.96, 3.10, 1.00, "Data Mart Konten Unik\n(mart_situs_siap_model)\n29.883 Situs Unik")

    # Connector A dari Kolom Kiri ke Kolom Kanan
    arrow(ax, 5.10, 3.96, 5.45, 3.96)
    ax.add_patch(Circle((5.70, 3.96), 0.25, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.3, zorder=4))
    ax.text(5.70, 3.96, "A", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#1F3A52", family="serif", zorder=5)

    # Kolom kanan (x=8.35): Pemodelan 6 Metode, Evaluasi, Deployment
    ax.add_patch(Circle((8.35, 11.95), 0.25, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.3, zorder=4))
    ax.text(8.35, 11.95, "A", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#1F3A52", family="serif", zorder=5)
    arrow(ax, 8.35, 11.70, 8.35, 11.35)

    draw_process(ax, 8.35, 10.88, 4.7, 0.90, "Format Input Teks Seragam & Silver Standard\nKonsensus Sumber Terkurasi + VirusTotal v3\n(300 Uji Seimbang + 100 Disjoint Dev)", predefined=True)
    arrow(ax, 8.35, 10.43, 8.35, 10.02)

    draw_process(ax, 8.35, 9.42, 4.7, 1.16, "Eksekusi 6 Metode Tanpa Data Latih (0 Labels)\n• Clustering: M1 (TF-IDF+KM), M2 (SBERT+KM)\n• Cosine: M3 (TF-IDF+Cos), M4 (SBERT+Cos)\n• LLM JSON: M5 (Qwen3 4B), M6 (Gemini 3.1)", bg="#F4FAFA", border="#2A6F7B", predefined=True)
    arrow(ax, 8.35, 8.84, 8.35, 8.46)

    draw_decision(ax, 8.35, 7.82, 3.6, 1.24, "Keluaran Valid\n(JSON M5/M6 &\nZero Leakage)?")
    # Loop retry kanan
    ax.plot([10.15, 10.95, 10.95], [7.82, 7.82, 9.42], color="#7D3C2E", lw=1.25, linestyle="--")
    arrow(ax, 10.95, 9.42, 10.72, 9.42, color="#7D3C2E", lw=1.25, ls="--")
    ax.text(10.55, 8.00, "Tidak\n(Retry)", fontsize=7.2, color="#7D3C2E", ha="center", family="serif")

    arrow(ax, 8.35, 7.20, 8.35, 6.76)
    ax.text(8.55, 6.98, "Ya", fontsize=7.6, fontweight="bold", color="#2A6F7B", ha="left", family="serif")

    draw_db(ax, 8.35, 6.26, 4.2, 0.96, "Tabel Hasil & Audit PostgreSQL 16\nhasil_komparasi_v3 & silver_standard_v3")
    arrow(ax, 8.35, 5.78, 8.35, 5.40)

    draw_process(ax, 8.35, 4.86, 4.7, 1.04, "Evaluasi 5 Dimensi Data Engineering\nInternal (Silhouette, DBI, CHI, 5-Seed ARI) +\nEksternal 300 (Acc, F1, 95% CI, McNemar) +\nSkalabilitas 29.883, RAM/VRAM & Biaya")
    arrow(ax, 8.35, 4.34, 8.35, 3.96)

    draw_process(ax, 8.35, 3.48, 4.7, 0.92, "Deployment Portal Web Next.js & Black-Box\nInspeksi 1 URL (Anti-SSRF), Eksplorasi DW,\nVisualisasi Interaktif (Uji 8 Skenario)", predefined=True)
    arrow(ax, 8.35, 3.02, 8.35, 2.66)

    draw_io(ax, 8.35, 2.28, 4.3, 0.72, "Output: Peringkat 6 Metode, Rekomendasi\nArsitektur, dan Portal Web Teruji")
    arrow(ax, 8.35, 1.92, 8.35, 1.56)

    draw_terminator(ax, 8.35, 1.30, 2.2, 0.50, "SELESAI")

    # Legenda Baku Tabel 7 ITPLN di Kiri Bawah
    leg = FancyBboxPatch((0.35, 0.40), 5.30, 2.55, boxstyle="round,pad=0.02,rounding_size=0.10",
                         facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.1, zorder=2)
    ax.add_patch(leg)
    ax.text(3.00, 2.72, "LEGENDA SIMBOL BAKU (TABEL 7 PEDOMAN ITPLN 2025)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#14283B", family="serif", zorder=4)

    draw_terminator(ax, 1.15, 2.22, 1.10, 0.30, "Start/End", bg="#1F3A52")
    ax.text(1.82, 2.22, "Terminator (Mulai / Selesai)", va="center", fontsize=7.5, family="serif")

    draw_io(ax, 1.15, 1.72, 1.00, 0.32, "I/O")
    ax.text(1.82, 1.72, "Input / Output Data", va="center", fontsize=7.5, family="serif")

    draw_process(ax, 1.15, 1.22, 1.10, 0.32, "Proses")
    ax.text(1.82, 1.22, "Proses Pengolahan", va="center", fontsize=7.5, family="serif")

    draw_process(ax, 1.15, 0.72, 1.10, 0.32, "Sub", predefined=True)
    ax.text(1.82, 0.72, "Predefined Process (Modul)", va="center", fontsize=7.5, family="serif")

    draw_decision(ax, 3.85, 2.22, 0.85, 0.38, "?")
    ax.text(4.38, 2.22, "Decision (Cabang)", va="center", fontsize=7.5, family="serif")

    eh_l = 0.12
    ax.add_patch(Rectangle((3.41, 1.45), 0.88, 0.34, facecolor="#F2FAF6", edgecolor="#2A6F7B", linewidth=1.2, zorder=3))
    ax.add_patch(Ellipse((3.85, 1.45), 0.88, eh_l, facecolor="#F2FAF6", edgecolor="#2A6F7B", linewidth=1.2, zorder=3))
    ax.add_patch(Ellipse((3.85, 1.79), 0.88, eh_l, facecolor="#DDF1EC", edgecolor="#2A6F7B", linewidth=1.2, zorder=4))
    ax.text(3.85, 1.60, "DB", ha="center", va="center", fontsize=7.2, color="#141413", family="serif", zorder=5)
    ax.text(4.38, 1.62, "Basis Data / DW", va="center", fontsize=7.5, family="serif")

    ax.add_patch(Circle((3.85, 1.05), 0.16, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.1, zorder=4))
    ax.text(3.85, 1.05, "A", ha="center", va="center", fontsize=7.5, fontweight="bold", family="serif", zorder=5)
    ax.text(4.38, 1.05, "On-Page Connector", va="center", fontsize=7.5, family="serif")

    out = DIR_OUT / "gambar_v3_flowchart_formal.png"
    fig.tight_layout(pad=0.22)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 4. GAMBAR 3.3 — ARSITEKTUR COLLECTING, ETL SHA-256 & STAR SCHEMA (VERSI 3)
# ==============================================================================
def buat_arsitektur_warehouse_v3() -> Path:
    fig, ax = plt.subplots(figsize=(12.2, 6.8), dpi=300)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.9)
    ax.axis("off")

    ax.text(6.1, 6.62, "Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")
    ax.text(6.1, 6.30, "Pemisahan aman antara akuisisi data paralel di VPS Singapura (Go) dan Data Warehouse lokal (Python + PostgreSQL 16)",
            ha="center", va="center", fontsize=8.8, style="italic", color="#4A5568", family="serif")

    # Panel 1: Data Collecting
    draw_card(ax, 0.25, 0.30, 3.45, 5.75, "1. DATA COLLECTING (Go VPS Singapura)", [
        "• 3 Jalur Bibit Multi-Sumber: YouTube Data API v3, Serper Search API, dan Umpan Publik (Tranco, OpenPhish, Phishing.DB, HaGeZi, Blocklist, Resmi RI).",
        "• Worker Pool Paralel: 35-40 goroutine hemat RAM; mengikuti rantai redirect pemendek URL (bit.ly, linktr.ee) hingga tujuan akhir.",
        "• Passive Scanner: Catat IP, HTTP status, SSL valid/issuer, server header, dan teks HTML bersih tanpa eksekusi JavaScript.",
        "• Ekspansi Depth-Limited (kedalaman 2) dengan saringan email & login media sosial -> 107.830 rekaman mentah (.jsonl.gz).",
    ], header_bg="#1F538D", body_bg="#F5F9FD", border="#1F538D", wrap_chars=36, font_sz=8.2)

    # Panel 2: Pipeline ETL
    draw_card(ax, 4.05, 0.30, 3.15, 5.75, "2. PIPELINE ETL (Python Lokal)", [
        "• Extract -> Staging: Muat utuh 107.830 baris .jsonl.gz ke tabel stg_hasil_crawl sebagai arsip audit mentah.",
        "• Transform & Cleaning: Kanonikalisasi URL dan TLD majemuk (.co.id, .go.id), bersihkan noise HTML, hitung kata, dan deteksi bahasa.",
        "• Deduplikasi SHA-256: Hitung sidik jari 256-bit (64 hex) pada judul + meta + teks bersih untuk mendeteksi 2.082 konten mirror identik.",
        "• Load & Kurasi Data Mart: Seleksi syarat ketat status_crawl='sukses' dan >= 20 kata -> 29.883 konten unik siap model.",
    ], header_bg="#A65E2E", body_bg="#FDF8F3", border="#A65E2E", wrap_chars=33, font_sz=8.2)

    # Panel 3: Star Schema PostgreSQL 16
    outer3 = FancyBboxPatch((7.55, 0.30), 4.40, 5.75, boxstyle="round,pad=0.02,rounding_size=0.12",
                            facecolor="#F3FAF7", edgecolor="#1E6B52", linewidth=1.35, zorder=2)
    ax.add_patch(outer3)
    hdr3 = FancyBboxPatch((7.55, 5.61), 4.40, 0.44, boxstyle="round,pad=0.02,rounding_size=0.10",
                          facecolor="#1E6B52", edgecolor="#1E6B52", linewidth=1.1, zorder=3)
    ax.add_patch(hdr3)
    ax.text(9.75, 5.83, "3. DATA WAREHOUSE POSTGRESQL 16", ha="center", va="center",
            fontsize=9.1, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)

    def mini_tbl(x, y, w, h, title, desc, bg="#FFFFFF", bd="#1E6B52"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.08",
                                    facecolor=bg, edgecolor=bd, lw=1.1, zorder=3))
        ax.text(x + w / 2, y + h - 0.19, title, ha="center", va="center", fontsize=7.8, fontweight="bold", color=bd, family="serif", zorder=4)
        ax.text(x + w / 2, y + (h - 0.30) / 2, desc, ha="center", va="center", fontsize=7.1, color="#1A1A1A", family="serif", linespacing=1.15, zorder=4)

    mini_tbl(7.72, 4.48, 1.88, 0.96, "dim_situs & dim_sumber", "101.109 situs unik,\nURL, IP, SSL, asal bibit")
    mini_tbl(9.90, 4.48, 1.88, 0.96, "dim_konten & dim_waktu", "SHA-256 (hash_konten),\nteks bersih, kalender")
    mini_tbl(8.05, 3.25, 3.40, 0.96, "fakta_crawl_situs", "FK dimensi + status_http, redirect,\nstatus_crawl, waktu_respon_ms", bg="#E2F4EE")
    mini_tbl(7.72, 1.98, 2.00, 1.00, "silver_standard_v3", "300 uji konsensus VT +\n100 disjoint dev_100", bg="#FDF6EC", bd="#8A5A2B")
    mini_tbl(9.86, 1.98, 1.92, 1.00, "hasil_komparasi_v3", "Prediksi M1-M6, alasan\nLLM & JSONB teraudit", bg="#F1EFFA", bd="#4C3F8F")
    mini_tbl(7.72, 0.48, 4.06, 1.24, "Data Mart: mart_situs_siap_model",
             "31.965 situs bersih (29.883 konten unik SHA-256 + 2.082 duplikat)\nMenyuplai masukan teks 100% seragam ke seluruh 6 metode (M1-M6)",
             bg="#EBF5F0", bd="#1E6B52")

    arrow(ax, 3.70, 3.20, 4.04, 3.20, color="#1F538D", lw=1.8)
    arrow(ax, 7.20, 3.20, 7.54, 3.20, color="#A65E2E", lw=1.8)
    arrow(ax, 8.66, 4.48, 9.05, 4.22, color="#1E6B52", lw=1.1)
    arrow(ax, 10.84, 4.48, 10.45, 4.22, color="#1E6B52", lw=1.1)
    arrow(ax, 9.75, 3.25, 9.75, 1.74, color="#1E6B52", lw=1.2)

    out = DIR_OUT / "gambar_v3_arsitektur_collecting_warehouse.png"
    fig.tight_layout(pad=0.22)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 5. GAMBAR 3.4 — ARSITEKTUR KOMPARATIF 6 METODE & MEKANISME LLM (VERSI 3)
# ==============================================================================
def buat_arsitektur_6metode_v3() -> Path:
    fig, ax = plt.subplots(figsize=(12.2, 8.0), dpi=300)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(6.1, 7.90, "Arsitektur Komparatif 6 Metode Kategorisasi Teks Situs Web Tanpa Data Latih (M1-M6)",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")
    ax.text(6.1, 7.58, "Seluruh metode menerima format teks masukan yang identik dari Data Mart (29.883 konten unik) dan dievaluasi pada 2 kelas risiko",
            ha="center", va="center", fontsize=8.8, style="italic", color="#4A5568", family="serif")

    # Pita input seragam di atas
    inp = FancyBboxPatch((0.55, 6.45), 11.10, 0.86, boxstyle="round,pad=0.02,rounding_size=0.10",
                         facecolor="#14283B", edgecolor="#14283B", lw=1.2, zorder=3)
    ax.add_patch(inp)
    ax.text(6.1, 7.03, "MASUKAN TEKS 100% SERAGAM UNTUK SELURUH 6 METODE (ZERO LABEL LEAKAGE)",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)
    ax.text(6.1, 6.68, "Domain  |  Judul Halaman  |  Deskripsi Meta  |  Potongan Teks Bersih (hingga 1.500 karakter)  |  Tanpa kategori_awal & Tanpa Data Latih",
            ha="center", va="center", fontsize=8.3, color="#E2E8F0", family="serif", zorder=4)

    arrow(ax, 2.15, 6.45, 2.15, 5.98, lw=1.6)
    arrow(ax, 6.10, 6.45, 6.10, 5.98, lw=1.6)
    arrow(ax, 10.05, 6.45, 10.05, 5.98, lw=1.6)

    # Kolom 1: Clustering (M1 & M2)
    draw_card(ax, 0.35, 1.75, 3.60, 4.20, "PARADIGMA 1: CLUSTERING (M1 & M2)", [
        "• M1 (CPU): Vektorisasi TF-IDF (15.000 fitur unigram-bigram) -> MiniBatch K-Means (k = 2, batch = 512).",
        "• M2 (RTX 3050): Encoding Multilingual SBERT (MiniLM-L12-v2, 384-d) -> MiniBatch K-Means (k = 2).",
        "• Karakteristik: Tidak mengetahui definisi kelas bisnis; mengelompokkan dokumen menurut kemiripan struktur vektor.",
        "• Penamaan Cluster: Memerlukan pemetaan cluster 0/1 ke Berisiko/Tidak Berisiko memakai disjoint dev_100 (zero leakage).",
    ], header_bg="#5A7D95", body_bg="#F5F8FA", border="#5A7D95", wrap_chars=38, font_sz=8.1)

    # Kolom 2: Cosine Similarity (M3 & M4)
    draw_card(ax, 4.30, 1.75, 3.60, 4.20, "PARADIGMA 2: COSINE SIMILARITY (M3 & M4)", [
        "• M3 (CPU): Vektor TF-IDF teks situs dibandingkan terhadap vektor TF-IDF dua teks deskripsi kelas referensi.",
        "• M4 (RTX 3050): Vektor makna Multilingual SBERT (384-d) dibandingkan terhadap vektor SBERT dua deskripsi kelas.",
        "• Keputusan: Memilih kelas dengan sudut kosinus paling dekat: argmax cos(v_situs, v_kelas).",
        "• Karakteristik: Deterministik 100% (ARI stabilitas = 1,000), langsung memberi nama kelas tanpa pelatihan dan tanpa label manusia.",
    ], header_bg="#2A6F7B", body_bg="#F4FAFA", border="#2A6F7B", wrap_chars=38, font_sz=8.1)

    # Kolom 3: Large Language Model (M5 & M6)
    draw_card(ax, 8.25, 1.75, 3.60, 4.20, "PARADIGMA 3: ZERO-SHOT LLM (M5 & M6)", [
        "• M5 (Lokal RTX 3050 4 GB): Ollama Qwen3 4B (think=False, T=0,1, biaya API USD 0, privasi data lokal penuh).",
        "• M6 (Cloud API): Google Gemini 3.1 Flash-Lite (batch=10 & 1, T=0,1, skema Pydantic ketat).",
        "• Mekanisme Transformer: Tokenisasi subkata -> Embedding -> Causal Multi-Head Self-Attention -> FFN -> Softmax T=0,1.",
        "• Constrained JSON Output: Masking logit menjaga 100% kepatuhan skema (kategori_risiko, tingkat_keyakinan, alasan_singkat).",
    ], header_bg="#C85A32", body_bg="#FDF7F4", border="#C85A32", wrap_chars=38, font_sz=8.1)

    arrow(ax, 2.15, 1.75, 2.15, 1.25, lw=1.6)
    arrow(ax, 6.10, 1.75, 6.10, 1.25, lw=1.6)
    arrow(ax, 10.05, 1.75, 10.05, 1.25, lw=1.6)

    # Pita Evaluasi 5 Dimensi di bawah
    ev = FancyBboxPatch((0.35, 0.25), 11.50, 0.98, boxstyle="round,pad=0.02,rounding_size=0.10",
                        facecolor="#F0EEE6", edgecolor="#1F3A52", lw=1.35, zorder=3)
    ax.add_patch(ev)
    ax.text(6.1, 0.92, "EVALUASI LIMA DIMENSI DATA ENGINEERING & PENYIMPANAN KE POSTGRESQL 16",
            ha="center", va="center", fontsize=9.1, fontweight="bold", color="#14283B", family="serif", zorder=4)
    ax.text(6.1, 0.54, "(1) Kualitas Internal Unsupervised (29.883 situs)   |   (2) Ketepatan Eksternal Silver Standard (N = 300, 95% CI, McNemar Holm-Bonferroni)\n(3) Skalabilitas Waktu (100 -> 29.883)   |   (4) Sumber Daya RAM/VRAM & Biaya API   |   (5) Kebutuhan Tenaga Manusia & Kepatuhan JSON",
            ha="center", va="center", fontsize=8.0, color="#1A1A1A", family="serif", linespacing=1.28, zorder=4)

    out = DIR_OUT / "gambar_v3_arsitektur_6metode.png"
    fig.tight_layout(pad=0.22)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def main():
    hasil = [
        buat_kerangka_pemikiran(),
        buat_crisp_dm_v3(),
        buat_flowchart_formal_v3(),
        buat_arsitektur_warehouse_v3(),
        buat_arsitektur_6metode_v3(),
    ]
    for p in hasil:
        print(f"Tersimpan: {p}")


if __name__ == "__main__":
    main()
