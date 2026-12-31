r"""
Pembangkit Seluruh 14 Gambar & Grafik Akademik Standar ITPLN 2025 untuk Skripsi Versi 5 (300 DPI):
- Seluruh label bersih tanpa penyebutan riwayat versi ("v3"/"v4") dan tanpa klaim absolut ("100% objektif"/"zero leakage").
- Menyelaraskan fokus pada 2 aspek utama (Ketepatan Kategorisasi & Efisiensi Pemrosesan) + implementasi Data Warehouse & Portal Web.
- Mencatat batas 128 token pada SBERT (M2 & M4) serta memisahkan tegas Pengukuran Aktual (garis solid) vs Proyeksi Linear (garis putus) pada kurva skalabilitas.
"""

from __future__ import annotations

import json
import shutil
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

DIR_PROG = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROG.parent
DIR_ROOT = DIR_DRAFT.parent
DIR_OUT = DIR_DRAFT / "Gambar" / "v5"
DIR_OUT.mkdir(parents=True, exist_ok=True)

if str(DIR_ROOT / "3_Modelling") not in sys.path:
    sys.path.insert(0, str(DIR_ROOT / "3_Modelling"))

from evaluasi_model import atur_gaya_akademik_matplotlib  # noqa: E402


def arrow(ax, x1, y1, x2, y2, color="#1F3A52", lw=1.7, ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.40", lw=lw, color=color, linestyle=ls),
        zorder=5,
    )


def card(ax, x, y, w, h, title, lines, header_bg, body_bg="#FFFFFF", border="#1F3A52",
         wrap_chars=44, font_sz=9.8, title_sz=10.6, header_h=0.52):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
                                facecolor=body_bg, edgecolor=border, lw=1.5, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y + h - header_h), w, header_h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=header_bg, edgecolor=border, lw=1.2, zorder=3))
    ax.text(x + w / 2, y + h - header_h / 2, title, ha="center", va="center",
            fontsize=title_sz, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)
    wrapped = [textwrap.fill(b, width=wrap_chars, subsequent_indent="  ") for b in lines]
    tot = sum(blk.count("\n") + 1 for blk in wrapped)
    top_y = y + h - header_h - 0.16
    bot_y = y + 0.14
    unit = (top_y - bot_y) / max(tot + 0.35 * max(len(wrapped) - 1, 0), 1)
    cy = top_y
    for blk in wrapped:
        nl = blk.count("\n") + 1
        bh = nl * unit
        ax.text(x + 0.20, cy - bh / 2, blk, ha="left", va="center", fontsize=font_sz,
                color="#141413", family="serif", linespacing=1.28, zorder=4)
        cy -= (bh + 0.35 * unit)


def f_term(ax, cx, cy, w, h, txt):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0.01,rounding_size={h/2}",
                                facecolor="#1F3A52", edgecolor="#14283B", lw=1.4, zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=9.6, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)


def f_io(ax, cx, cy, w, h, txt):
    dx = 0.24
    pts = [(cx - w / 2 + dx, cy + h / 2), (cx + w / 2 + dx, cy + h / 2),
           (cx + w / 2 - dx, cy - h / 2), (cx - w / 2 - dx, cy - h / 2)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#EDF5FA", edgecolor="#1F3A52", lw=1.4, zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=9.2, color="#141413", family="serif", linespacing=1.2, zorder=4)


def f_proc(ax, cx, cy, w, h, txt, bg="#FFFFFF", bd="#1F3A52", predef=False):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=bg, edgecolor=bd, lw=1.4, zorder=3))
    if predef:
        ax.plot([cx - w / 2 + 0.16, cx - w / 2 + 0.16], [cy - h / 2, cy + h / 2], color=bd, lw=1.2, zorder=4)
        ax.plot([cx + w / 2 - 0.16, cx + w / 2 - 0.16], [cy - h / 2, cy + h / 2], color=bd, lw=1.2, zorder=4)
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=9.2, color="#141413", family="serif", linespacing=1.2, zorder=4)


def f_dec(ax, cx, cy, w, h, txt):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#FDF6EC", edgecolor="#8A5A2B", lw=1.4, zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#141413", family="serif", linespacing=1.15, zorder=4)


def f_db(ax, cx, cy, w, h, txt):
    eh = 0.18
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2 + eh / 2), w, h - eh, facecolor="#F2FAF6", edgecolor="#2A6F7B", lw=1.4, zorder=3))
    ax.add_patch(Ellipse((cx, cy - h / 2 + eh / 2), w, eh, facecolor="#F2FAF6", edgecolor="#2A6F7B", lw=1.4, zorder=3))
    ax.add_patch(Ellipse((cx, cy + h / 2 - eh / 2), w, eh, facecolor="#DDF1EC", edgecolor="#2A6F7B", lw=1.4, zorder=4))
    ax.text(cx, cy - 0.04, txt, ha="center", va="center", fontsize=9.0, color="#141413", family="serif", linespacing=1.18, zorder=5)


def draw_erd_table(ax, x, y, w, h, name, fields, header_bg, border):
    hh = 0.42
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.10",
                                facecolor="#FFFFFF", edgecolor=border, lw=1.5, zorder=3))
    ax.add_patch(FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="round,pad=0.01,rounding_size=0.08",
                                facecolor=header_bg, edgecolor=border, lw=1.2, zorder=4))
    ax.text(x + w / 2, y + h - hh / 2, name, ha="center", va="center", fontsize=9.6,
            fontweight="bold", color="#FFFFFF", family="monospace", zorder=5)
    top_y = y + h - hh - 0.14
    step = (h - hh - 0.22) / max(len(fields), 1)
    for idx, (tag, col_name, dtype) in enumerate(fields):
        cy = top_y - idx * step - step / 2
        if tag:
            c_tag = "#B84A39" if tag == "PK" else ("#1F538D" if tag == "FK" else "#2A6F7B")
            ax.text(x + 0.12, cy, tag, ha="left", va="center", fontsize=8.0, fontweight="bold",
                    color=c_tag, family="monospace", zorder=5)
        ax.text(x + 0.56, cy, col_name, ha="left", va="center", fontsize=8.4,
                fontweight="bold" if tag in ("PK", "UK") else "normal",
                color="#141413", family="monospace", zorder=5)
        ax.text(x + w - 0.12, cy, dtype, ha="right", va="center", fontsize=7.8,
                color="#5E5D59", family="serif", zorder=5)


def buat_ilustrasi_3paradigma_v5() -> Path:
    plt.rcParams["font.family"] = "serif"
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.3), dpi=300)
    rng = np.random.default_rng(7)

    # Panel 1: Clustering (MiniBatch K-Means)
    ax = axes[0]
    c1 = rng.normal(loc=[-1.1, 0.8], scale=0.45, size=(18, 2))
    c2 = rng.normal(loc=[1.1, -0.7], scale=0.45, size=(18, 2))
    ax.scatter(c1[:, 0], c1[:, 1], c="#5A7D95", s=45, alpha=0.85, label="Cluster 0")
    ax.scatter(c2[:, 0], c2[:, 1], c="#C85A32", s=45, alpha=0.85, label="Cluster 1")
    ax.scatter([-1.1, 1.1], [0.8, -0.7], c="#141413", marker="X", s=140, zorder=5, label="Centroid")
    ax.plot([-2.1, 2.1], [-1.8, 1.9], linestyle="--", color="#666", lw=1.2)
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-2.2, 2.3)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("(a) Clustering (K-Means)\nKelompok tanpa label awal", fontsize=10.2, fontweight="bold", pad=8)
    ax.text(0, -1.98, "Butuh penamaan cluster manual/dev", ha="center", fontsize=8.4, style="italic", color="#444")
    ax.legend(loc="upper right", fontsize=7.8, frameon=True)

    # Panel 2: Cosine Similarity (Sudut Vektor ke 2 Deskripsi Kelas)
    ax = axes[1]
    ax.set_xlim(-0.2, 2.6)
    ax.set_ylim(-0.2, 2.5)
    ax.annotate("", xy=(2.2, 0.55), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_width=0.25", lw=2.3, color="#2A6F7B"))
    ax.annotate("", xy=(0.55, 2.2), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_width=0.25", lw=2.3, color="#C85A32"))
    ax.annotate("", xy=(1.05, 1.95), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>,head_width=0.25", lw=2.5, color="#141413"))
    ax.text(1.42, 0.04, "Deskripsi\nTidak Berisiko (r0)", fontsize=8.4, fontweight="bold", color="#2A6F7B")
    ax.text(0.05, 2.28, "Deskripsi Berisiko (r1)", fontsize=8.4, fontweight="bold", color="#C85A32")
    ax.text(1.16, 1.98, "Teks Situs (v)", fontsize=8.6, fontweight="bold", color="#141413")
    ax.text(1.15, 1.18, "Sudut kecil\n(cos tinggi)", fontsize=8.0, color="#C85A32", fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("(b) Cosine Similarity\nUkur sudut ke deskripsi kelas", fontsize=10.2, fontweight="bold", pad=8)
    ax.text(1.2, -0.08, "Langsung hasilkan nama kelas (deterministik)", ha="center", fontsize=8.3, style="italic", color="#444")

    # Panel 3: Zero-Shot LLM (Transformer Attention -> JSON)
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("(c) Zero-Shot LLM (Transformer)\nBaca konteks & hasilkan JSON", fontsize=10.2, fontweight="bold", pad=8)
    boxes = [
        (0.6, 7.6, 8.8, 1.6, "#1F3A52", "Prompt Aturan + Teks Situs"),
        (0.6, 5.1, 8.8, 1.7, "#2A6F7B", "Self-Attention Antar-Token\n(Pahami konteks: berita vs pelaku)"),
        (0.6, 2.6, 8.8, 1.7, "#C85A32", "Constrained Decoding (T = 0,1)\nMasking Skema JSON Ketat"),
        (0.6, 0.3, 8.8, 1.5, "#3A5F4B", '{"kategori": "Berisiko",\n "alasan": "Penawaran slot..."}'),
    ]
    for bx, by, bw, bh, bg, txt in boxes:
        ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.05,rounding_size=0.35",
                                    facecolor=bg, edgecolor="#141413", lw=1.0))
        ax.text(bx + bw / 2, by + bh / 2, txt, ha="center", va="center", fontsize=8.3,
                fontweight="bold", color="#FFFFFF", linespacing=1.2)
    for y1, y2 in [(7.6, 6.85), (5.1, 4.35), (2.6, 1.85)]:
        arrow(ax, 5.0, y1, 5.0, y2, color="#141413", lw=1.5)

    fig.suptitle(
        "Ilustrasi Konseptual Tiga Paradigma Tanpa Pelatihan Terawasi Khusus "
        "(Diadaptasi dari Sculley 2010, Reimers & Gurevych 2019, dan Vaswani et al. 2017)",
        fontsize=9.2, style="italic", y=1.02,
    )
    out = DIR_OUT / "gambar_v5_2_1_ilustrasi_3paradigma.png"
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_kerangka_v5() -> Path:
    fig, ax = plt.subplots(figsize=(11.2, 9.2), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 9.4)
    ax.axis("off")

    ax.text(5.6, 9.10, "KERANGKA PEMIKIRAN PENELITIAN", ha="center", va="center",
            fontsize=13.5, fontweight="bold", color="#14283B", family="serif")

    card(ax, 0.30, 6.45, 5.10, 2.25, "1. PERMASALAHAN", [
        "• Data teks web mentah heterogen, multibahasa, & tak berlabel.",
        "• Pelabelan manual mahal dan rawan bias subjektif.",
        "• Perlu pemilihan metode tepat dan efisien di Data Warehouse.",
    ], "#7D3C2E", "#FDF8F6", "#7D3C2E", wrap_chars=42, font_sz=9.8)

    card(ax, 5.80, 6.45, 5.10, 2.25, "2. PENDEKATAN & CELAH RISET", [
        "• 3 paradigma: Clustering, Cosine Similarity, & Zero-Shot LLM.",
        "• Skema 2 kelas risiko: Berisiko vs Tidak Berisiko.",
        "• Perlu evaluasi adil pada ketepatan sekaligus efisiensi.",
    ], "#1F3A52", "#F5F8FA", "#1F3A52", wrap_chars=42, font_sz=9.8)

    arrow(ax, 2.85, 6.45, 4.10, 5.88)
    arrow(ax, 8.35, 6.45, 7.10, 5.88)

    card(ax, 0.30, 3.35, 10.60, 2.50, "3. IMPLEMENTASI DATA WAREHOUSE & KOMPARASI ENAM METODE (CRISP-DM)", [
        "• Akuisisi & Data Warehouse (Go + PostgreSQL 16): 107.830 rekaman -> ETL + SHA-256 -> 29.883 konten unik.",
        "• Enam Metode Tanpa Pelatihan Terawasi Khusus: M1-M2 (K-Means), M3-M4 (Cosine), M5 (Qwen3 4B), M6 (Gemini 3.1).",
        "• Evaluasi Silver Standard (300 uji + 100 dev dari Data Mart): konsensus Tranco, VirusTotal, & daftar blokir publik.",
    ], "#2A6F7B", "#F4FAFA", "#2A6F7B", wrap_chars=88, font_sz=9.8)

    arrow(ax, 3.60, 3.35, 2.85, 2.82)
    arrow(ax, 7.60, 3.35, 8.35, 2.82)

    card(ax, 0.30, 1.00, 5.10, 1.80, "4. ASPEK KETEPATAN KATEGORISASI", [
        "• Accuracy, Precision, Recall, F1, & uji McNemar (300 situs).",
        "• Studi kasus perbedaan jawaban M1-M6 & analisis kesalahan.",
    ], "#3A5F4B", "#F5FAF7", "#3A5F4B", wrap_chars=42, font_sz=9.8)

    card(ax, 5.80, 1.00, 5.10, 1.80, "5. ASPEK EFISIENSI & DEPLOYMENT", [
        "• Waktu (29.883 situs), konsumsi RAM/VRAM, & biaya API.",
        "• Implementasi portal web Next.js teruji Black-Box (8/8).",
    ], "#2F4858", "#F5F7F9", "#2F4858", wrap_chars=42, font_sz=9.8)

    arrow(ax, 2.85, 1.00, 4.30, 0.66)
    arrow(ax, 8.35, 1.00, 6.90, 0.66)

    ax.add_patch(FancyBboxPatch((0.80, 0.08), 9.60, 0.56, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#14283B", edgecolor="#14283B", lw=1.2, zorder=3))
    ax.text(5.6, 0.36, "LUARAN: Rekomendasi Pemilihan Metode Kategorisasi untuk Pengayaan Data Warehouse",
            ha="center", va="center", fontsize=10.0, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)

    out = DIR_OUT / "gambar_v5_2_2_kerangka_pemikiran.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_crisp_dm_v5() -> Path:
    fig, ax = plt.subplots(figsize=(11.0, 10.6), dpi=300)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    ax.text(5.5, 10.50, "ALUR METODOLOGI PENELITIAN BERBASIS CRISP-DM", ha="center", va="center",
            fontsize=13.2, fontweight="bold", color="#14283B", family="serif")

    fases = [
        ("FASE 1", "Business\nUnderstanding", "#1F3A52", "#F4F8FB", [
            "• Fokus pada ketepatan dan efisiensi kategorisasi tanpa pelatihan terawasi khusus.",
            "• Definisikan skema 2 kelas risiko (Berisiko vs Tidak Berisiko).",
        ]),
        ("FASE 2", "Data\nUnderstanding", "#2A6F7B", "#F3FAFA", [
            "• Kumpulkan 107.830 rekaman (101.109 situs) via Go crawler di VPS Singapura.",
            "• Analisis rasio HTTP aktif, keragaman bahasa, dan duplikasi konten.",
        ]),
        ("FASE 3", "Data\nPreparation", "#3A5F4B", "#F5FAF7", [
            "• ETL Python + deduplikasi SHA-256 -> Star Schema & Data Mart (29.883 unik).",
            "• Susun teks seragam & Silver Standard (300 uji + 100 dev) dari Data Mart.",
        ]),
        ("FASE 4", "Modeling", "#8A5A2B", "#FDF9F3", [
            "• Jalankan 6 metode: Clustering (M1-M2), Cosine (M3-M4), & LLM (M5-M6).",
            "• Gunakan dev_100 untuk penamaan klaster & JSON terstruktur (T = 0,1) di LLM.",
        ]),
        ("FASE 5", "Evaluation", "#7D3C2E", "#FDF6F5", [
            "• Bandingkan ketepatan (300 situs, McNemar) & efisiensi (waktu, RAM/VRAM, biaya).",
            "• Lengkapi analisis pendukung: metrik internal (29.883), stabilitas, & studi kasus.",
        ]),
        ("FASE 6", "Deployment", "#2F4858", "#F4F7F9", [
            "• Integrasikan ke portal web Next.js + PostgreSQL 16 (uji Black-Box 8/8).",
            "• Susun rekomendasi pemilihan metode untuk pengayaan Data Warehouse.",
        ]),
    ]

    y_top = 10.12
    bh = 1.38
    gap = 0.28
    for i, (tag, nama, col, bg, bullets) in enumerate(fases):
        y = y_top - i * (bh + gap) - bh
        ax.add_patch(FancyBboxPatch((0.35, y), 2.40, bh, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    facecolor=col, edgecolor=col, lw=1.2, zorder=3))
        ax.text(1.55, y + bh * 0.72, tag, ha="center", va="center", fontsize=9.2, fontweight="bold", color="#E2E8F0", family="serif", zorder=4)
        ax.text(1.55, y + bh * 0.34, nama, ha="center", va="center", fontsize=10.6, fontweight="bold", color="#FFFFFF", family="serif", linespacing=1.15, zorder=4)

        ax.add_patch(FancyBboxPatch((2.92, y), 7.35, bh, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    facecolor=bg, edgecolor=col, lw=1.35, zorder=2))
        ax.text(3.15, y + bh * 0.68, bullets[0], ha="left", va="center", fontsize=9.6, color="#141413", family="serif", zorder=4)
        ax.text(3.15, y + bh * 0.30, bullets[1], ha="left", va="center", fontsize=9.6, color="#141413", family="serif", zorder=4)

        if i < len(fases) - 1:
            arrow(ax, 5.5, y, 5.5, y - gap + 0.03, color="#1F3A52", lw=1.8)

    y_eval = y_top - 4 * (bh + gap) - bh / 2
    y_prep = y_top - 2 * (bh + gap) - bh / 2
    ax.plot([10.27, 10.68, 10.68], [y_eval, y_eval, y_prep], color="#7D3C2E", lw=1.6, linestyle="--")
    arrow(ax, 10.68, y_prep, 10.29, y_prep, color="#7D3C2E", lw=1.6, ls="--")
    ax.text(10.82, (y_eval + y_prep) / 2, "Iterasi Perbaikan", rotation=90, ha="center", va="center",
            fontsize=9.2, style="italic", color="#7D3C2E", family="serif")

    out = DIR_OUT / "gambar_v5_3_1_crisp_dm.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_flowchart_v5() -> Path:
    fig, ax = plt.subplots(figsize=(11.4, 12.2), dpi=300)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 12.4)
    ax.axis("off")

    ax.text(5.7, 12.10, "FLOWCHART ALUR KERJA SISTEM",
            ha="center", va="center", fontsize=12.6, fontweight="bold", color="#14283B", family="serif")

    f_term(ax, 3.1, 11.42, 2.2, 0.52, "MULAI")
    arrow(ax, 3.1, 11.16, 3.1, 10.74)
    f_io(ax, 3.1, 10.30, 4.1, 0.82, "Input Bibit URL Multi-Sumber\n(YouTube, Serper, Tranco, Feed)")
    arrow(ax, 3.1, 9.89, 3.1, 9.48)
    f_proc(ax, 3.1, 9.02, 4.4, 0.86, "Crawling Paralel Go (VPS Singapura)\nEkstrak HTTP, SSL, & Teks HTML", predef=True)
    arrow(ax, 3.1, 8.59, 3.1, 8.18)
    f_db(ax, 3.1, 7.66, 3.9, 0.98, "Data Warehouse PostgreSQL 16\n107.830 Rekaman (Star Schema)")
    arrow(ax, 3.1, 7.17, 3.1, 6.76)
    f_proc(ax, 3.1, 6.32, 4.4, 0.82, "ETL Cleaning & Deduplikasi SHA-256\nTandai Konten Mirror Identik")
    arrow(ax, 3.1, 5.91, 3.1, 5.50)
    f_dec(ax, 3.1, 4.86, 3.4, 1.24, "Aktif, >=20 Kata,\n& Unik SHA-256?")

    arrow(ax, 1.40, 4.86, 0.90, 4.86, color="#7D3C2E")
    ax.text(1.16, 5.02, "Tidak", fontsize=8.4, fontweight="bold", color="#7D3C2E", ha="center", family="serif")
    arrow(ax, 0.90, 4.86, 0.90, 3.84, color="#7D3C2E")
    f_proc(ax, 0.98, 3.36, 1.60, 0.90, "Arsip Gagal /\nDuplikat\n(2.082 situs)", bg="#FDF6F5", bd="#7D3C2E")

    arrow(ax, 3.1, 4.24, 3.1, 3.86)
    ax.text(3.32, 4.04, "Ya", fontsize=8.4, fontweight="bold", color="#2A6F7B", ha="left", family="serif")
    f_db(ax, 3.55, 3.36, 3.15, 0.96, "Data Mart Konten Unik\n29.883 Situs Siap Olah")

    arrow(ax, 5.13, 3.36, 5.45, 3.36)
    ax.add_patch(Circle((5.70, 3.36), 0.25, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.4, zorder=4))
    ax.text(5.70, 3.36, "A", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#1F3A52", family="serif", zorder=5)

    ax.add_patch(Circle((8.4, 11.42), 0.25, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.4, zorder=4))
    ax.text(8.4, 11.42, "A", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#1F3A52", family="serif", zorder=5)
    arrow(ax, 8.4, 11.17, 8.4, 10.74)

    f_proc(ax, 8.4, 10.28, 4.7, 0.88, "Input Seragam & Silver Standard\n(300 Uji + 100 Dev dari Data Mart)", predef=True)
    arrow(ax, 8.4, 9.84, 8.4, 9.42)

    f_proc(ax, 8.4, 8.86, 4.7, 1.06, "Eksekusi 6 Metode Komparatif\nM1-M2 (K-Means) | M3-M4 (Cosine)\nM5 (Qwen3 4B) | M6 (Gemini 3.1)", bg="#F4FAFA", bd="#2A6F7B", predef=True)
    arrow(ax, 8.4, 8.33, 8.4, 7.90)

    f_dec(ax, 8.4, 7.28, 3.4, 1.20, "Keluaran Valid\nSesuai Skema\nJSON?")
    ax.plot([10.10, 10.95, 10.95], [7.28, 7.28, 8.86], color="#7D3C2E", lw=1.35, linestyle="--")
    arrow(ax, 10.95, 8.86, 10.77, 8.86, color="#7D3C2E", lw=1.35, ls="--")
    ax.text(10.52, 7.48, "Tidak\n(Retry)", fontsize=8.0, color="#7D3C2E", ha="center", family="serif")

    arrow(ax, 8.4, 6.68, 8.4, 6.24)
    ax.text(8.62, 6.46, "Ya", fontsize=8.4, fontweight="bold", color="#2A6F7B", ha="left", family="serif")

    f_db(ax, 8.4, 5.74, 4.2, 0.96, "Tabel Hasil & Audit PostgreSQL\nEvaluasi M1-M6 & Silver Standard")
    arrow(ax, 8.4, 5.26, 8.4, 4.86)

    f_proc(ax, 8.4, 4.38, 4.7, 0.90, "Evaluasi Ketepatan & Efisiensi\nSilver 300, McNemar, Skala, & Biaya")
    arrow(ax, 8.4, 3.93, 8.4, 3.52)

    f_proc(ax, 8.4, 3.06, 4.7, 0.86, "Deployment Portal Web Next.js\nInspeksi 1 URL & Uji Black-Box (8/8)", predef=True)
    arrow(ax, 8.4, 2.63, 8.4, 2.24)

    f_io(ax, 8.4, 1.84, 4.3, 0.74, "Output: Peringkat 6 Metode &\nRekomendasi Data Engineering")
    arrow(ax, 8.4, 1.47, 8.4, 1.12)
    f_term(ax, 8.4, 0.84, 2.2, 0.52, "SELESAI")

    ax.add_patch(FancyBboxPatch((0.30, 0.30), 5.35, 2.40, boxstyle="round,pad=0.02,rounding_size=0.10",
                                facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.2, zorder=2))
    ax.text(2.97, 2.48, "LEGENDA SIMBOL FLOWCHART", ha="center", va="center",
            fontsize=8.8, fontweight="bold", color="#14283B", family="serif", zorder=4)
    f_term(ax, 1.12, 2.02, 1.10, 0.32, "Mulai")
    ax.text(1.80, 2.02, "Terminator", va="center", fontsize=8.4, family="serif")
    f_io(ax, 1.12, 1.54, 1.00, 0.32, "I/O")
    ax.text(1.80, 1.54, "Input / Output", va="center", fontsize=8.4, family="serif")
    f_proc(ax, 1.12, 1.06, 1.10, 0.32, "Proses")
    ax.text(1.80, 1.06, "Proses", va="center", fontsize=8.4, family="serif")
    f_proc(ax, 1.12, 0.58, 1.10, 0.32, "Modul", predef=True)
    ax.text(1.80, 0.58, "Predefined Process", va="center", fontsize=8.4, family="serif")

    f_dec(ax, 3.85, 2.02, 0.84, 0.38, "?")
    ax.text(4.38, 2.02, "Decision", va="center", fontsize=8.4, family="serif")
    ax.add_patch(Rectangle((3.41, 1.34), 0.88, 0.32, facecolor="#F2FAF6", edgecolor="#2A6F7B", lw=1.2, zorder=3))
    ax.add_patch(Ellipse((3.85, 1.34), 0.88, 0.12, facecolor="#F2FAF6", edgecolor="#2A6F7B", lw=1.2, zorder=3))
    ax.add_patch(Ellipse((3.85, 1.66), 0.88, 0.12, facecolor="#DDF1EC", edgecolor="#2A6F7B", lw=1.2, zorder=4))
    ax.text(3.85, 1.48, "DB", ha="center", va="center", fontsize=7.8, family="serif", zorder=5)
    ax.text(4.38, 1.50, "Basis Data / DW", va="center", fontsize=8.4, family="serif")
    ax.add_patch(Circle((3.85, 0.90), 0.17, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.2, zorder=4))
    ax.text(3.85, 0.90, "A", ha="center", va="center", fontsize=8.4, fontweight="bold", family="serif", zorder=5)
    ax.text(4.38, 0.90, "Connector", va="center", fontsize=8.4, family="serif")

    out = DIR_OUT / "gambar_v5_3_2_flowchart_formal.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_star_schema_v5() -> Path:
    fig, ax = plt.subplots(figsize=(12.4, 8.8), dpi=300)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 9.0)
    ax.axis("off")

    ax.text(6.2, 8.68, "SKEMA BINTANG (STAR SCHEMA) DATA WAREHOUSE POSTGRESQL 16",
            ha="center", va="center", fontsize=13.0, fontweight="bold", color="#14283B", family="serif")
    ax.text(6.2, 8.34, "Relasi Tabel Fakta (Tengah), Lima Tabel Dimensi (Keliling), serta Data Mart & Evaluasi (Bawah)",
            ha="center", va="center", fontsize=9.4, style="italic", color="#4A5568", family="serif")

    draw_erd_table(ax, 0.25, 5.55, 3.65, 2.45, "dim_situs (DIMENSI)", [
        ("PK", "id_situs", "BIGINT"),
        ("UK", "url_kanonikal", "TEXT"),
        ("", "domain / tld", "VARCHAR"),
        ("", "ip_address", "VARCHAR"),
        ("", "ssl_valid", "BOOLEAN"),
        ("", "ssl_issuer", "VARCHAR"),
    ], "#1F538D", "#1F538D")

    draw_erd_table(ax, 8.50, 5.55, 3.65, 2.45, "dim_konten (DIMENSI)", [
        ("PK", "id_konten", "BIGINT"),
        ("UK", "hash_konten", "CHAR(64) SHA-256"),
        ("", "judul", "TEXT"),
        ("", "deskripsi_meta", "TEXT"),
        ("", "teks_bersih", "TEXT"),
        ("", "bahasa / jml_kata", "VARCHAR / INT"),
    ], "#2A6F7B", "#2A6F7B")

    draw_erd_table(ax, 0.25, 2.85, 3.65, 1.95, "dim_sumber (DIMENSI)", [
        ("PK", "id_sumber", "INTEGER"),
        ("", "tipe_sumber", "VARCHAR"),
        ("", "kategori_awal", "VARCHAR"),
        ("", "detail_sumber", "TEXT"),
    ], "#5A7D95", "#5A7D95")

    draw_erd_table(ax, 8.50, 3.45, 3.65, 1.75, "dim_waktu (DIMENSI)", [
        ("PK", "id_waktu", "INTEGER"),
        ("", "tanggal", "DATE"),
        ("", "bulan / kuartal", "SMALLINT"),
        ("", "tahun", "SMALLINT"),
    ], "#5A7D95", "#5A7D95")

    draw_erd_table(ax, 8.50, 1.75, 3.65, 1.45, "dim_kategori (DIMENSI)", [
        ("PK", "id_kategori", "INTEGER"),
        ("UK", "kode_kategori", "VARCHAR"),
        ("", "nama_kategori", "VARCHAR"),
    ], "#788C5D", "#788C5D")

    draw_erd_table(ax, 4.35, 5.20, 3.70, 2.80, "fakta_crawl_situs (FAKTA)", [
        ("PK", "id_fakta_crawl", "BIGINT"),
        ("FK", "id_situs", "-> dim_situs"),
        ("FK", "id_konten", "-> dim_konten"),
        ("FK", "id_sumber", "-> dim_sumber"),
        ("FK", "id_waktu", "-> dim_waktu"),
        ("", "status_http", "INTEGER"),
        ("", "waktu_respon_ms", "INTEGER"),
        ("", "status_crawl", "VARCHAR"),
    ], "#B84A39", "#B84A39")

    draw_erd_table(ax, 4.35, 2.15, 3.70, 2.65, "fakta_hasil_analisis_llm (FAKTA)", [
        ("PK", "id_analisis", "BIGINT"),
        ("FK", "id_situs", "-> dim_situs"),
        ("FK", "id_konten", "-> dim_konten"),
        ("FK", "id_kategori", "-> dim_kategori"),
        ("FK", "id_waktu", "-> dim_waktu"),
        ("", "nama_model", "VARCHAR"),
        ("", "output_json", "JSONB (GIN)"),
    ], "#8A5A2B", "#8A5A2B")

    ax.add_patch(FancyBboxPatch((0.25, 0.22), 7.80, 1.42, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#F2FAF6", edgecolor="#1E6B52", lw=1.6, zorder=2))
    ax.text(4.15, 1.36, "LAPISAN DATA MART & EVALUASI (TERHUBUNG KE dim_situs & dim_konten)",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E6B52", family="serif", zorder=4)
    ax.text(4.15, 0.72,
            "• mart_situs_siap_model : 31.965 situs aktif >= 20 kata (29.883 konten unik SHA-256 + 2.082 duplikat)\n"
            "• Tabel Silver Standard & Hasil Komparasi : 300 uji + 100 dev (subset Data Mart) + prediksi M1-M6",
            ha="center", va="center", fontsize=8.8, color="#141413", family="serif", linespacing=1.35, zorder=4)

    def rel(x1, y1, x2, y2, lbl1="1", lbl2="N", col="#333"):
        ax.plot([x1, x2], [y1, y2], color=col, lw=1.5, zorder=2)
        ax.text(x1 + (x2 - x1) * 0.14, y1 + (y2 - y1) * 0.14 + 0.14, lbl1, fontsize=8.2, fontweight="bold", color=col, ha="center")
        ax.text(x1 + (x2 - x1) * 0.86, y1 + (y2 - y1) * 0.86 + 0.14, lbl2, fontsize=8.2, fontweight="bold", color=col, ha="center")

    rel(3.90, 6.80, 4.35, 6.80, "1", "N", "#1F538D")
    rel(8.50, 6.80, 8.05, 6.80, "1", "N", "#2A6F7B")
    rel(3.90, 4.15, 4.35, 5.75, "1", "N", "#5A7D95")
    rel(8.50, 4.65, 8.05, 5.75, "1", "N", "#5A7D95")
    rel(8.50, 4.10, 8.05, 3.60, "1", "N", "#5A7D95")
    rel(8.50, 2.50, 8.05, 2.85, "1", "N", "#788C5D")
    rel(3.90, 5.85, 4.35, 4.20, "1", "N", "#1F538D")
    rel(8.50, 5.85, 8.05, 4.20, "1", "N", "#2A6F7B")
    arrow(ax, 6.20, 2.15, 6.20, 1.66, color="#1E6B52", lw=1.6)

    out = DIR_OUT / "gambar_v5_3_3_star_schema_dw.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_etl_sha256_v5() -> Path:
    fig, ax = plt.subplots(figsize=(11.8, 5.2), dpi=300)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 5.4)
    ax.axis("off")

    ax.text(5.9, 5.10, "ALUR PENGUMPULAN DATA PARALEL, PIPELINE ETL, DAN DEDUPLIKASI SHA-256",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")

    card(ax, 0.25, 0.35, 3.45, 4.35, "1. DATA COLLECTING (Go)", [
        "• Jalankan 35-40 worker paralel di VPS Singapura.",
        "• Bibit: YouTube API, Serper, Tranco, & Threat Feed.",
        "• Ekstrak pasif HTTP, IP, SSL, & HTML tanpa JS.",
        "• Hasil: 107.830 rekaman mentah (.jsonl.gz).",
    ], "#1F538D", "#F5F9FD", "#1F538D", wrap_chars=30, font_sz=9.6)

    card(ax, 4.18, 0.35, 3.45, 4.35, "2. ETL & SHA-256 (Python)", [
        "• Muat utuh ke tabel Staging (stg_hasil_crawl).",
        "• Normalisasi URL, bersihkan HTML, deteksi bahasa.",
        "• Hitung hash SHA-256 (judul + meta + teks).",
        "• Tandai 2.082 situs mirror berteks identik.",
    ], "#A65E2E", "#FDF8F3", "#A65E2E", wrap_chars=30, font_sz=9.6)

    card(ax, 8.10, 0.35, 3.45, 4.35, "3. DATA MART (PostgreSQL)", [
        "• Simpan ke Star Schema (dimensi & fakta).",
        "• Seleksi ketat: HTTP sukses & >= 20 kata.",
        "• Terbentuk 29.883 konten unik siap olah.",
        "• Subset 300 uji + 100 dev (Silver Standard).",
    ], "#1E6B52", "#F3FAF7", "#1E6B52", wrap_chars=30, font_sz=9.6)

    arrow(ax, 3.70, 2.50, 4.16, 2.50, color="#1F538D", lw=2.0)
    arrow(ax, 7.63, 2.50, 8.08, 2.50, color="#A65E2E", lw=2.0)

    out = DIR_OUT / "gambar_v5_3_4_arsitektur_etl_sha256.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_arsitektur_6metode_v5() -> Path:
    fig, ax = plt.subplots(figsize=(11.8, 7.0), dpi=300)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    ax.text(5.9, 6.90, "ARSITEKTUR KOMPARATIF ENAM METODE TANPA PELATIHAN TERAWASI KHUSUS",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")

    ax.add_patch(FancyBboxPatch((0.40, 5.65), 11.00, 0.88, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#14283B", edgecolor="#14283B", lw=1.2, zorder=3))
    ax.text(5.9, 6.22, "FORMAT MASUKAN TEKS SERAGAM (TANPA ATRIBUT LABEL SUMBER)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)
    ax.text(5.9, 5.88, "Domain  |  Judul  |  Deskripsi Meta  |  Teks Bersih <= 1.500 karakter (SBERT otomatis maks. 128 token)",
            ha="center", va="center", fontsize=9.2, color="#E2E8F0", family="serif", zorder=4)

    arrow(ax, 2.05, 5.65, 2.05, 5.18, lw=1.8)
    arrow(ax, 5.90, 5.65, 5.90, 5.18, lw=1.8)
    arrow(ax, 9.75, 5.65, 9.75, 5.18, lw=1.8)

    card(ax, 0.30, 1.55, 3.50, 3.60, "1. CLUSTERING (M1-M2)", [
        "• M1: TF-IDF + MiniBatch K-Means (CPU).",
        "• M2: SBERT 384-d (128 tok) + K-Means.",
        "• Fitting tak terawasi pada korpus non-uji.",
        "• Penamaan klaster via 100 data dev.",
    ], "#5A7D95", "#F5F8FA", "#5A7D95", wrap_chars=30, font_sz=9.4)

    card(ax, 4.15, 1.55, 3.50, 3.60, "2. COSINE SIMILARITY (M3-M4)", [
        "• M3: Vektor TF-IDF vs 2 deskripsi kelas.",
        "• M4: Vektor SBERT (128 tok) vs 2 deskripsi.",
        "• Pilih kelas sudut kosinus tertinggi.",
        "• Deterministik tanpa penamaan klaster.",
    ], "#2A6F7B", "#F4FAFA", "#2A6F7B", wrap_chars=30, font_sz=9.4)

    card(ax, 8.00, 1.55, 3.50, 3.60, "3. ZERO-SHOT LLM (M5-M6)", [
        "• M5: Ollama Qwen3 4B lokal (RTX 3050).",
        "• M6: Gemini 3.1 Flash-Lite (Cloud API).",
        "• Transformer Self-Attention (T = 0,1).",
        "• Skema JSON ketat + alasan Indonesia.",
    ], "#C85A32", "#FDF7F4", "#C85A32", wrap_chars=30, font_sz=9.4)

    arrow(ax, 2.05, 1.55, 2.05, 1.12, lw=1.8)
    arrow(ax, 5.90, 1.55, 5.90, 1.12, lw=1.8)
    arrow(ax, 9.75, 1.55, 9.75, 1.12, lw=1.8)

    ax.add_patch(FancyBboxPatch((0.30, 0.22), 11.20, 0.88, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#F0EEE6", edgecolor="#1F3A52", lw=1.4, zorder=3))
    ax.text(5.9, 0.80, "EVALUASI KETEPATAN & EFISIENSI SERTA PENYIMPANAN KE POSTGRESQL 16",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="#14283B", family="serif", zorder=4)
    ax.text(5.9, 0.45, "Ketepatan Silver Standard (300, McNemar)  |  Efisiensi (29.883, RAM/VRAM, Biaya API)  |  Portal Web (8/8)",
            ha="center", va="center", fontsize=9.1, color="#141413", family="serif", zorder=4)

    out = DIR_OUT / "gambar_v5_3_5_arsitektur_6metode.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_flowchart_sha256_v5() -> Path:
    fig, ax = plt.subplots(figsize=(10.6, 8.6), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    ax.text(5.3, 8.50, "FLOWCHART ALUR DEDUPLIKASI KONTEN BERBASIS SHA-256",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")

    f_term(ax, 5.3, 7.88, 2.3, 0.48, "MULAI")
    arrow(ax, 5.3, 7.64, 5.3, 7.26)
    f_io(ax, 5.3, 6.84, 5.4, 0.78, "Input Konten Bersih Situs Aktif (>= 20 Kata)\nJudul (j), Deskripsi Meta (d), & Teks Bersih (t)")
    arrow(ax, 5.3, 6.45, 5.3, 6.08)
    f_proc(ax, 5.3, 5.66, 5.6, 0.78, "Normalisasi Teks & Penggabungan String\nnorm(j) || norm(d) || norm(t) (huruf kecil, spasi tunggal)")
    arrow(ax, 5.3, 5.27, 5.3, 4.90)
    f_proc(ax, 5.3, 4.42, 6.0, 0.90, "Komputasi Sidik Jari SHA-256 (NIST FIPS 180-4)\nPadding Blok 512-bit -> Message Schedule -> 64 Putaran\nMenghasilkan hash_konten (64 Karakter Heksadesimal)", bg="#F5F8FA", bd="#1F538D", predef=True)
    arrow(ax, 5.3, 3.97, 5.3, 3.58)
    f_dec(ax, 5.3, 2.94, 4.2, 1.24, "hash_konten sudah ada\ndi tabel dim_konten?")

    # Cabang Ya (Kiri) -> Duplikat Mirror
    ax.plot([3.20, 2.15, 2.15], [2.94, 2.94, 2.24], color="#7D3C2E", lw=1.6)
    arrow(ax, 2.15, 2.35, 2.15, 2.16, color="#7D3C2E")
    ax.text(2.65, 3.12, "Ya (Duplikat)", fontsize=8.8, fontweight="bold", color="#7D3C2E", ha="center", family="serif")
    f_proc(ax, 2.15, 1.66, 3.6, 0.94, "Pakai id_konten Lama &\nTandai adalah_konten_unik = FALSE\n(2.082 Situs Mirror Disaring)", bg="#FDF6F5", bd="#7D3C2E")

    # Cabang Tidak (Kanan) -> Konten Unik Baru
    ax.plot([7.40, 8.45, 8.45], [2.94, 2.94, 2.24], color="#1E6B52", lw=1.6)
    arrow(ax, 8.45, 2.35, 8.45, 2.16, color="#1E6B52")
    ax.text(7.95, 3.12, "Tidak (Unik)", fontsize=8.8, fontweight="bold", color="#1E6B52", ha="center", family="serif")
    f_db(ax, 8.45, 1.66, 3.6, 0.96, "Simpan ke dim_konten &\nTandai adalah_konten_unik = TRUE\n(29.883 Konten Unik)")

    # Gabung ke Selesai
    ax.plot([2.15, 2.15, 4.15], [1.19, 0.56, 0.56], color="#1F3A52", lw=1.5)
    arrow(ax, 3.95, 0.56, 4.18, 0.56)
    ax.plot([8.45, 8.45, 6.45], [1.18, 0.56, 0.56], color="#1F3A52", lw=1.5)
    arrow(ax, 6.65, 0.56, 6.42, 0.56)
    f_term(ax, 5.3, 0.56, 2.2, 0.48, "SELESAI")

    out = DIR_OUT / "gambar_v5_3_5_flowchart_sha256.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_flowchart_kmeans_v5() -> Path:
    fig, ax = plt.subplots(figsize=(10.6, 9.0), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.text(5.3, 8.90, "FLOWCHART CARA KERJA ALGORITMA MINIBATCH K-MEANS (M1 & M2)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#14283B", family="serif")

    f_term(ax, 4.6, 8.32, 2.2, 0.46, "MULAI")
    arrow(ax, 4.6, 8.09, 4.6, 7.74)
    f_io(ax, 4.6, 7.36, 5.2, 0.72, "Input 29.583 Teks Seragam Non-Uji\n(Domain | Judul | Deskripsi | Konten)")
    arrow(ax, 4.6, 7.00, 4.6, 6.66)
    f_proc(ax, 4.6, 6.26, 5.6, 0.76, "Ekstraksi Vektor Ternormalisasi L2\nM1: TF-IDF (15.000 fitur) | M2: SBERT (384-d, 128 token)", bg="#F5F8FA", bd="#5A7D95", predef=True)
    arrow(ax, 4.6, 5.88, 4.6, 5.54)
    f_proc(ax, 4.6, 5.18, 5.4, 0.68, "Inisialisasi k = 2 Centroid Awal (mu_0, mu_1; seed = 42)")
    arrow(ax, 4.6, 4.84, 4.6, 4.50)
    f_proc(ax, 4.6, 4.10, 5.6, 0.76, "Ambil Mini-Batch (b = 512) & Hitung Jarak Kuadrat ||x - mu||^2\nTetapkan Tiap Dokumen ke Centroid Terdekat & Perbarui Centroid")
    arrow(ax, 4.6, 3.72, 4.6, 3.36)
    f_dec(ax, 4.6, 2.78, 3.6, 1.12, "Centroid Konvergen /\nBatas Iterasi Tercapai?")

    # Loop Tidak (Kanan)
    ax.plot([6.40, 8.85, 8.85, 7.42], [2.78, 2.78, 4.10, 4.10], color="#8A5A2B", lw=1.6, linestyle="--")
    arrow(ax, 7.60, 4.10, 7.40, 4.10, color="#8A5A2B", ls="--")
    ax.text(7.70, 2.98, "Tidak (Iterasi Ulang)", fontsize=8.5, fontweight="bold", color="#8A5A2B", ha="center", family="serif")

    # Lanjut Ya (Bawah)
    arrow(ax, 4.6, 2.22, 4.6, 1.88)
    ax.text(4.85, 2.05, "Ya", fontsize=8.6, fontweight="bold", color="#1E6B52", ha="left", family="serif")
    f_proc(ax, 4.6, 1.48, 6.0, 0.76, "Pemetaan Nama Klaster via 100 Data dev_100 Terpisah\n(Klaster dengan Proporsi Risiko Lebih Tinggi -> 'Berisiko')", bg="#F2FAF6", bd="#1E6B52")
    arrow(ax, 4.6, 1.10, 4.6, 0.78)
    f_io(ax, 4.6, 0.44, 5.2, 0.58, "Output Prediksi Situs Uji: Berisiko / Tidak Berisiko")
    arrow(ax, 7.20, 0.44, 7.80, 0.44)
    f_term(ax, 8.90, 0.44, 2.1, 0.46, "SELESAI")

    out = DIR_OUT / "gambar_v5_3_7_flowchart_kmeans.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_flowchart_cosine_v5() -> Path:
    fig, ax = plt.subplots(figsize=(10.6, 8.0), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(5.3, 7.90, "FLOWCHART CARA KERJA ALGORITMA COSINE SIMILARITY (M3 & M4)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#14283B", family="serif")

    f_term(ax, 5.3, 7.30, 2.2, 0.46, "MULAI")
    arrow(ax, 5.3, 7.07, 5.3, 6.72)
    f_io(ax, 5.3, 6.32, 6.2, 0.76, "Input Teks Seragam Situs (v) dan Dua Teks Deskripsi Referensi\n(Deskripsi Kelas Berisiko r1 & Tidak Berisiko r0)")
    arrow(ax, 5.3, 5.94, 5.3, 5.56)
    f_proc(ax, 5.3, 5.14, 6.0, 0.80, "Konversi ke Ruang Vektor Ternormalisasi L2\nM3: TF-IDF (15.000 fitur, CPU) | M4: SBERT (384-d, RTX 3050)", bg="#F4FAFA", bd="#2A6F7B", predef=True)
    arrow(ax, 5.3, 4.74, 5.3, 4.38)
    f_proc(ax, 5.3, 3.98, 6.0, 0.76, "Hitung Skor Kemiripan Sudut (Dot Product Vektor Satuan)\ns1 = cos(v, r1)  dan  s0 = cos(v, r0)")
    arrow(ax, 5.3, 3.60, 5.3, 3.24)
    f_dec(ax, 5.3, 2.66, 3.8, 1.12, "Apakah s1 >= s0 ?\n(cos r1 >= cos r0)")

    # Cabang Ya (Kiri)
    ax.plot([3.40, 2.35, 2.35], [2.66, 2.66, 2.02], color="#B84A39", lw=1.6)
    arrow(ax, 2.35, 2.12, 2.35, 1.94, color="#B84A39")
    ax.text(2.85, 2.84, "Ya", fontsize=8.8, fontweight="bold", color="#B84A39", ha="center", family="serif")
    f_io(ax, 2.35, 1.54, 3.4, 0.74, "Output Prediksi:\nKategori 'Berisiko'")

    # Cabang Tidak (Kanan)
    ax.plot([7.20, 8.25, 8.25], [2.66, 2.66, 2.02], color="#1E6B52", lw=1.6)
    arrow(ax, 8.25, 2.12, 8.25, 1.94, color="#1E6B52")
    ax.text(7.75, 2.84, "Tidak", fontsize=8.8, fontweight="bold", color="#1E6B52", ha="center", family="serif")
    f_io(ax, 8.25, 1.54, 3.4, 0.74, "Output Prediksi:\nKategori 'Tidak Berisiko'")

    ax.plot([2.35, 2.35, 4.18], [1.17, 0.56, 0.56], color="#1F3A52", lw=1.5)
    arrow(ax, 3.98, 0.56, 4.20, 0.56)
    ax.plot([8.25, 8.25, 6.42], [1.17, 0.56, 0.56], color="#1F3A52", lw=1.5)
    arrow(ax, 6.62, 0.56, 6.40, 0.56)
    f_term(ax, 5.3, 0.56, 2.2, 0.46, "SELESAI")

    out = DIR_OUT / "gambar_v5_3_8_flowchart_cosine.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_flowchart_llm_v5() -> Path:
    fig, ax = plt.subplots(figsize=(10.8, 9.2), dpi=300)
    ax.set_xlim(0, 10.8)
    ax.set_ylim(0, 9.4)
    ax.axis("off")

    ax.text(5.4, 9.10, "FLOWCHART CARA KERJA LARGE LANGUAGE MODEL (M5 & M6)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#14283B", family="serif")

    f_term(ax, 4.6, 8.52, 2.2, 0.46, "MULAI")
    arrow(ax, 4.6, 8.29, 4.6, 7.94)
    f_io(ax, 4.6, 7.56, 5.6, 0.72, "Input System Prompt Aturan 2 Kelas + Teks Seragam Situs\n(M5: Ollama Qwen3 4B Lokal | M6: Gemini 3.1 Cloud API)")
    arrow(ax, 4.6, 7.20, 4.6, 6.86)
    f_proc(ax, 4.6, 6.48, 5.8, 0.72, "Tokenisasi Subkata & Pemetaan Vektor Awal H^(0) = E(X) + P")
    arrow(ax, 4.6, 6.12, 4.6, 5.76)
    f_proc(ax, 4.6, 5.26, 6.0, 0.96, "Pemrosesan Lapisan Decoder Transformer (L Lapisan)\nCausal Multi-Head Self-Attention -> Residual & Norm -> FFN\n(Menangkap Konteks Pelaku Risiko vs Berita / Edukasi)", bg="#FDF7F4", bd="#C85A32", predef=True)
    arrow(ax, 4.6, 4.78, 4.6, 4.42)
    f_proc(ax, 4.6, 4.02, 5.8, 0.76, "Constrained Decoding Berbasis FSM (Temperature T = 0,1)\nMasking Logit Pelanggar Skema (-inf) -> Softmax Autoregresif")
    arrow(ax, 4.6, 3.64, 4.6, 3.28)
    f_dec(ax, 4.6, 2.68, 3.6, 1.14, "Output JSON Valid\nSesuai Skema\n& Tanpa Timeout?")

    # Cabang Tidak (Kanan) -> Retry / Fallback
    ax.plot([6.40, 8.95, 8.95, 7.52], [2.68, 2.68, 4.02, 4.02], color="#7D3C2E", lw=1.6, linestyle="--")
    arrow(ax, 7.70, 4.02, 7.50, 4.02, color="#7D3C2E", ls="--")
    ax.text(7.72, 2.92, "Tidak (Retry maks. 3x /\nFallback Konservatif)", fontsize=8.0, fontweight="bold", color="#7D3C2E", ha="center", family="serif")

    # Cabang Ya (Bawah)
    arrow(ax, 4.6, 2.11, 4.6, 1.76)
    ax.text(4.85, 1.94, "Ya", fontsize=8.6, fontweight="bold", color="#1E6B52", ha="left", family="serif")
    f_db(ax, 4.6, 1.32, 5.6, 0.84, "Simpan JSONB ke PostgreSQL (fakta_hasil_analisis_llm)\nkategori_risiko | tingkat_keyakinan | alasan_singkat")
    arrow(ax, 4.6, 0.90, 4.6, 0.56)
    f_term(ax, 4.6, 0.34, 2.2, 0.44, "SELESAI")

    out = DIR_OUT / "gambar_v5_3_9_flowchart_llm.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def buat_skalabilitas_dan_perbandingan_v5() -> list[Path]:
    atur_gaya_akademik_matplotlib()
    r = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v4" / "ringkasan_komparasi_v4.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    met = r["metode"]
    urutan = [
        ("M1_tfidf_kmeans", "M1\nTF-IDF\nK-Means"),
        ("M2_sbert_kmeans", "M2\nSBERT\nK-Means"),
        ("M3_tfidf_cosine", "M3\nTF-IDF\nCosine"),
        ("M4_sbert_cosine", "M4\nSBERT\nCosine"),
        ("M5_qwen3_4b", "M5\nOllama\nQwen3 4B"),
        ("M6_gemini31", "M6\nGemini 3.1\nFlash-Lite"),
    ]
    out_paths = []

    # 1. Perbandingan 6 Metode (judul bersih tanpa riwayat versi)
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
    ax.set_title("Perbandingan Kinerja Enam Metode pada Silver Standard (N = 300)", fontsize=11.4, fontweight="bold", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=4, frameon=False, fontsize=9.4)
    p_cmp = DIR_OUT / "gambar_v5_4_2_perbandingan_6metode.png"
    fig.tight_layout()
    fig.savefig(p_cmp, dpi=300, bbox_inches="tight")
    plt.close(fig)
    out_paths.append(p_cmp)

    # 2. Skalabilitas Waktu — Pisahkan TEGAS Pengukuran Aktual (Garis Solid) vs Proyeksi Linear (Garis Putus)!
    fig, ax = plt.subplots(figsize=(9.8, 5.4), dpi=300)
    sk_x = [row["n_dokumen"] for row in skal["skalabilitas"]["M1_tfidf_kmeans"]]
    for k, lbl, col, mk in [
        ("M1_tfidf_kmeans", "[Aktual] M1 TF-IDF + K-Means (CPU)", "#8A9BA8", "o"),
        ("M3_tfidf_cosine", "[Aktual] M3 TF-IDF + Cosine (CPU)", "#D4A259", "s"),
        ("M2_sbert_kmeans", "[Aktual] M2 SBERT + K-Means (RTX 3050)", "#5A7D95", "^"),
        ("M4_sbert_cosine", "[Aktual] M4 SBERT + Cosine (RTX 3050)", "#2A6F7B", "D"),
    ]:
        ys = [row["waktu_detik"] for row in skal["skalabilitas"][k]]
        ax.plot(sk_x, ys, marker=mk, linestyle="-", color=col, linewidth=2.3, markersize=6.0, label=lbl)
    for k, lbl, col, mk in [
        ("M6_gemini31", "[Proyeksi] M6 Gemini 3.1 (dari laju 300 situs)", "#1F3A52", "P"),
        ("M5_qwen3_4b", "[Proyeksi] M5 Qwen3 4B (dari laju 300 situs)", "#C85A32", "X"),
    ]:
        tp_rate = met[k]["efisiensi"]["throughput_dok_per_detik"]
        ys_proj = [n_v / max(tp_rate, 1e-6) for n_v in sk_x]
        ax.plot(sk_x, ys_proj, marker=mk, linestyle="--", color=col, linewidth=2.2, markersize=6.2, label=lbl)

    ax.axhspan(20, 3.0e5, color="#FDF6F0", alpha=0.35, zorder=0)
    ax.text(28000, 2.55e5, "Zona Proyeksi Linear (M5-M6, garis putus)", ha="right", va="top",
            fontsize=8.6, style="italic", color="#7D3C2E", fontweight="bold")
    ax.text(28000, 0.14, "Zona Pengukuran Aktual Penuh (M1-M4, garis solid)", ha="right", va="bottom",
            fontsize=8.6, style="italic", color="#1F3A52", fontweight="bold")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(0.06, 4.0e5)
    ax.set_xlabel("Jumlah Dokumen Unik Data Mart (Skala Logaritmik)", fontsize=10.4, fontweight="bold")
    ax.set_ylabel("Total Waktu Pemrosesan (Detik, Skala Log)", fontsize=10.4, fontweight="bold")
    ax.set_title("Perbandingan Waktu Pemrosesan Aktual (M1-M4) dan Proyeksi Linear (M5-M6)", fontsize=11.0, fontweight="bold", pad=10)
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="#FFF", edgecolor="#DDD", fontsize=8.4)
    p_sk = DIR_OUT / "gambar_v5_4_5_skalabilitas_waktu.png"
    fig.tight_layout()
    fig.savefig(p_sk, dpi=300, bbox_inches="tight")
    plt.close(fig)
    out_paths.append(p_sk)

    # 3. Internal vs Eksternal pada N = 300 (eksplisit mencantumkan N = 300 dan ruang SBERT 384-d)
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
    ax1.set_xlabel("Silhouette Score (N = 300, Ruang SBERT 384-d)", fontsize=9.6, fontweight="bold")
    ax1.set_title("(a) Struktur Internal Tanpa Label (N = 300)", fontsize=10.4, fontweight="bold")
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
    ax2.set_xlabel("Adjusted Rand Index (ARI) vs Silver Standard (N = 300)", fontsize=9.6, fontweight="bold")
    ax2.set_title("(b) Kesesuaian Eksternal Kategori Risiko (N = 300)", fontsize=10.4, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    p_int = DIR_OUT / "gambar_v5_4_1_internal_vs_eksternal.png"
    fig.tight_layout()
    fig.savefig(p_int, dpi=300, bbox_inches="tight")
    plt.close(fig)
    out_paths.append(p_int)

    # Salin gambar v4 yang sudah bebas riwayat versi & identik secara visual ke folder v5
    # (kecuali gambar_v5_4_7_portal_web.png yang ditangkap langsung dari portal 6 metode!)
    salin_peta = [
        ("gambar_v4_1_1_statistik_komdigi_ojk.png", "gambar_v5_1_1_statistik_komdigi_ojk.png"),
        ("gambar_v4_4_3_confusion_matrix_6metode.png", "gambar_v5_4_3_confusion_matrix_6metode.png"),
        ("gambar_v4_4_4_recall_per_ancaman.png", "gambar_v5_4_4_recall_per_ancaman.png"),
        ("gambar_v4_4_6_tradeoff_kecepatan.png", "gambar_v5_4_6_tradeoff_kecepatan.png"),
    ]
    dir_v4 = DIR_DRAFT / "Gambar" / "v4"
    for src_n, dst_n in salin_peta:
        dst_p = DIR_OUT / dst_n
        shutil.copy2(dir_v4 / src_n, dst_p)
        out_paths.append(dst_p)
    p_web = DIR_OUT / "gambar_v5_4_7_portal_web.png"
    if not p_web.exists() and (dir_v4 / "gambar_v4_4_7_portal_web.png").exists():
        shutil.copy2(dir_v4 / "gambar_v4_4_7_portal_web.png", p_web)
    out_paths.append(p_web)
    return out_paths


def main():
    hasil = [
        buat_ilustrasi_3paradigma_v5(),
        buat_kerangka_v5(),
        buat_crisp_dm_v5(),
        buat_flowchart_v5(),
        buat_star_schema_v5(),
        buat_etl_sha256_v5(),
        buat_flowchart_sha256_v5(),
        buat_arsitektur_6metode_v5(),
        buat_flowchart_kmeans_v5(),
        buat_flowchart_cosine_v5(),
        buat_flowchart_llm_v5(),
    ] + buat_skalabilitas_dan_perbandingan_v5()
    print(f"Total gambar v5 siap: {len(hasil)}")
    for p in hasil:
        print(" -", p.name)


if __name__ == "__main__":
    main()
