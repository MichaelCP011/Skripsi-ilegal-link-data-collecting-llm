r"""
Pembangkit 8 Diagram & Ilustrasi Akademik Standar ITPLN 2025 untuk Skripsi Versi 4 (300 DPI):
Dirancang ringkas, lega, dan ber-font besar (9.5-11 pt) sesuai revisi dosen pembimbing:
1. gambar_v4_1_1_statistik_komdigi_ojk.png  (BAB I  — Gambar 1.1: Data resmi Komdigi 2025 & OJK 2026)
2. gambar_v4_2_1_ilustrasi_3paradigma.png   (BAB II — Gambar 2.1: Ilustrasi 3 Paradigma Tanpa Label)
3. gambar_v4_2_2_kerangka_pemikiran.png     (BAB II — Gambar 2.2: Kerangka Pemikiran ringkas)
4. gambar_v4_3_1_crisp_dm.png               (BAB III — Gambar 3.1: CRISP-DM 6 Fase ringkas)
5. gambar_v4_3_2_flowchart_formal.png       (BAB III — Gambar 3.2: Flowchart Formal Tabel 7 ITPLN)
6. gambar_v4_3_3_star_schema_dw.png         (BAB III — Gambar 3.3: Diagram Khusus Star Schema DW PK/FK)
7. gambar_v4_3_4_arsitektur_etl_sha256.png  (BAB III — Gambar 3.4: Alur Collecting, ETL & SHA-256)
8. gambar_v4_3_5_arsitektur_6metode.png     (BAB III — Gambar 3.5: Arsitektur Komparatif 6 Metode)
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

DIR_OUT = Path(__file__).resolve().parent.parent / "Gambar" / "v4"
DIR_OUT.mkdir(parents=True, exist_ok=True)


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


# ==============================================================================
# 1. GAMBAR 1.1 — STATISTIK RESMI KOMDIGI 2025 & SATGAS PASTI OJK 2026
# ==============================================================================
def buat_statistik_bab1() -> Path:
    plt.rcParams["font.family"] = "serif"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=300)

    # Panel A: Pemblokiran Situs Web Komdigi 2025 (2.358.557 situs)
    kat_k = ["Judi Online", "Pornografi", "Penipuan &\nBajakan / Lain"]
    val_k = [1809.36, 534.84, 14.36]  # dalam ribuan situs
    pct_k = [76.71, 22.68, 0.61]
    cols_k = ["#B84A39", "#D4A259", "#5A7D95"]
    bars1 = ax1.barh(kat_k[::-1], val_k[::-1], height=0.52, color=cols_k[::-1], edgecolor="#141413", lw=0.7)
    for bar, v, p in zip(bars1, val_k[::-1], pct_k[::-1]):
        lbl_v = f"{v:,.1f} rb ({p:.2f}%)".replace(".", ",") if v < 1000 else f"1,81 juta ({p:.2f}%)".replace(".", ",")
        ax1.text(v + 35, bar.get_y() + bar.get_height() / 2, lbl_v, va="center", ha="left",
                 fontsize=9.2, fontweight="bold", color="#141413")
    ax1.set_xlim(0, 2650)
    ax1.set_xlabel("Jumlah Situs Diblokir (Ribu Situs)", fontsize=9.8, fontweight="bold")
    ax1.set_title("(a) Situs Negatif Diblokir Komdigi 2025\n(Total: 2.358.557 Situs Web)", fontsize=10.4, fontweight="bold", pad=8)
    ax1.tick_params(axis="both", labelsize=9.2)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Entitas Keuangan Ilegal Dihentikan Satgas PASTI OJK (Jan-Okt 2026: 1.512)
    kat_o = ["Pinjol Ilegal", "Investasi Ilegal", "Pergadaian &\nLainnya"]
    val_o = [1199, 250, 63]
    pct_o = [79.30, 16.53, 4.17]
    cols_o = ["#1F3A52", "#2A6F7B", "#788C5D"]
    bars2 = ax2.barh(kat_o[::-1], val_o[::-1], height=0.52, color=cols_o[::-1], edgecolor="#141413", lw=0.7)
    for bar, v, p in zip(bars2, val_o[::-1], pct_o[::-1]):
        ax2.text(v + 25, bar.get_y() + bar.get_height() / 2, f"{v:,} ({p:.1f}%)".replace(",", "X").replace(".", ",").replace("X", "."),
                 va="center", ha="left", fontsize=9.2, fontweight="bold", color="#141413")
    ax2.set_xlim(0, 1680)
    ax2.set_xlabel("Jumlah Entitas Dihentikan", fontsize=9.8, fontweight="bold")
    ax2.set_title("(b) Entitas Keuangan Ilegal Satgas PASTI OJK\n(Januari-Oktober 2026, Total: 1.512 Entitas)", fontsize=10.4, fontweight="bold", pad=8)
    ax2.tick_params(axis="both", labelsize=9.2)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("Skala Konten Berisiko di Ruang Digital Indonesia (Sumber: Laporan Komdigi 2025 & Satgas PASTI OJK 2026)",
                 fontsize=10.8, fontweight="bold", y=1.02)
    out = DIR_OUT / "gambar_v4_1_1_statistik_komdigi_ojk.png"
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 2. GAMBAR 2.1 — ILUSTRASI VISUAL 3 PARADIGMA TANPA DATA LATIH
# ==============================================================================
def buat_ilustrasi_3paradigma() -> Path:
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

    fig.suptitle("Ilustrasi Konseptual Tiga Paradigma Kategorisasi Tanpa Data Latih (Diadaptasi dari Sculley [28], Reimers & Gurevych [26], dan Vaswani et al. [29])",
                 fontsize=9.6, style="italic", y=1.02)
    out = DIR_OUT / "gambar_v4_2_1_ilustrasi_3paradigma.png"
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 3. GAMBAR 2.2 — KERANGKA PEMIKIRAN RINGKAS & FONT BESAR
# ==============================================================================
def buat_kerangka_v4() -> Path:
    fig, ax = plt.subplots(figsize=(11.2, 9.2), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 9.4)
    ax.axis("off")

    ax.text(5.6, 9.10, "KERANGKA PEMIKIRAN PENELITIAN", ha="center", va="center",
            fontsize=13.5, fontweight="bold", color="#14283B", family="serif")

    card(ax, 0.30, 6.45, 5.10, 2.25, "1. MASALAH UTAMA", [
        "• Data teks web mentah besar, multibahasa, & tak berlabel.",
        "• Pelabelan manual mahal dan rawan bias subjektif.",
        "• Perlu uji adil metode tanpa data latih di Data Warehouse.",
    ], "#7D3C2E", "#FDF8F6", "#7D3C2E", wrap_chars=42, font_sz=9.8)

    card(ax, 5.80, 6.45, 5.10, 2.25, "2. LANDASAN & CELAH RISET", [
        "• 3 paradigma: Clustering, Cosine Similarity, & LLM.",
        "• Skema jujur 2 kelas: Berisiko vs Tidak Berisiko.",
        "• Belum ada komparasi 6 metode + RAM/VRAM & skala penuh.",
    ], "#1F3A52", "#F5F8FA", "#1F3A52", wrap_chars=42, font_sz=9.8)

    arrow(ax, 2.85, 6.45, 4.10, 5.88)
    arrow(ax, 8.35, 6.45, 7.10, 5.88)

    card(ax, 0.30, 3.35, 10.60, 2.50, "3. SOLUSI & EKSPERIMEN KOMPARATIF (CRISP-DM)", [
        "• Data Warehouse (Go + PostgreSQL 16): 107.830 crawl -> ETL + SHA-256 -> 29.883 konten unik.",
        "• 6 Metode Input Seragam: M1-M2 (K-Means), M3-M4 (Cosine), M5 (Qwen3 4B lokal), M6 (Gemini 3.1).",
        "• Acuan Objektif (0% Label Mahasiswa): Silver Standard 300 situs dari Big Data sendiri + konsensus VirusTotal & daftar blokir publik.",
    ], "#2A6F7B", "#F4FAFA", "#2A6F7B", wrap_chars=88, font_sz=9.8)

    arrow(ax, 3.60, 3.35, 2.85, 2.82)
    arrow(ax, 7.60, 3.35, 8.35, 2.82)

    card(ax, 0.30, 1.00, 5.10, 1.80, "4. EVALUASI 5 DIMENSI", [
        "• Internal (29.883) & Eksternal Silver Standard (300).",
        "• Skalabilitas, RAM/VRAM, biaya, & uji McNemar.",
    ], "#3A5F4B", "#F5FAF7", "#3A5F4B", wrap_chars=42, font_sz=9.8)

    card(ax, 5.80, 1.00, 5.10, 1.80, "5. DEPLOYMENT & LUARAN", [
        "• Portal web Next.js teruji Black-Box (8/8 lulus).",
        "• Panduan pemilihan metode bagi tim Data Engineering.",
    ], "#2F4858", "#F5F7F9", "#2F4858", wrap_chars=42, font_sz=9.8)

    arrow(ax, 2.85, 1.00, 4.30, 0.66)
    arrow(ax, 8.35, 1.00, 6.90, 0.66)

    ax.add_patch(FancyBboxPatch((0.80, 0.08), 9.60, 0.56, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#14283B", edgecolor="#14283B", lw=1.2, zorder=3))
    ax.text(5.6, 0.36, "HASIL AKHIR: Panduan Empiris & Sistem Pengayaan Data Warehouse Tanpa Data Latih",
            ha="center", va="center", fontsize=10.2, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)

    out = DIR_OUT / "gambar_v4_2_2_kerangka_pemikiran.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 4. GAMBAR 3.1 — CRISP-DM 6 FASE RINGKAS & FONT BESAR
# ==============================================================================
def buat_crisp_dm_v4() -> Path:
    fig, ax = plt.subplots(figsize=(11.0, 10.6), dpi=300)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    ax.text(5.5, 10.50, "ALUR METODOLOGI PENELITIAN BERBASIS CRISP-DM", ha="center", va="center",
            fontsize=13.2, fontweight="bold", color="#14283B", family="serif")

    fases = [
        ("FASE 1", "Business\nUnderstanding", "#1F3A52", "#F4F8FB", [
            "• Tetapkan fokus Data Engineering: kategorisasi teks tanpa data latih.",
            "• Definisikan skema 2 kelas risiko (Berisiko vs Tidak Berisiko).",
        ]),
        ("FASE 2", "Data\nUnderstanding", "#2A6F7B", "#F3FAFA", [
            "• Kumpulkan 107.830 rekaman (101.109 situs) via Go crawler di VPS Singapura.",
            "• Analisis rasio HTTP aktif, keragaman bahasa, dan duplikasi konten.",
        ]),
        ("FASE 3", "Data\nPreparation", "#3A5F4B", "#F5FAF7", [
            "• ETL Python + deduplikasi SHA-256 -> Star Schema & Data Mart (29.883 unik).",
            "• Susun input seragam & Silver Standard 300 situs (dari Big Data sendiri).",
        ]),
        ("FASE 4", "Modeling", "#8A5A2B", "#FDF9F3", [
            "• Jalankan 6 metode tanpa label: Clustering (M1-M2), Cosine (M3-M4), LLM (M5-M6).",
            "• Terapkan JSON terstruktur (T = 0,1) & disjoint dev_100 (zero leakage).",
        ]),
        ("FASE 5", "Evaluation", "#7D3C2E", "#FDF6F5", [
            "• Ukur 5 dimensi: internal (29.883), akurasi Silver (300), skala, VRAM, & biaya.",
            "• Uji signifikansi McNemar Holm-Bonferroni & audit anomali silang.",
        ]),
        ("FASE 6", "Deployment", "#2F4858", "#F4F7F9", [
            "• Integrasikan ke portal web Next.js + PostgreSQL 16 (uji Black-Box 8/8).",
            "• Susun panduan pemilihan metode & rekomendasi arsitektur hibrida.",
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
        ax.text(3.15, y + bh * 0.68, bullets[0], ha="left", va="center", fontsize=9.8, color="#141413", family="serif", zorder=4)
        ax.text(3.15, y + bh * 0.30, bullets[1], ha="left", va="center", fontsize=9.8, color="#141413", family="serif", zorder=4)

        if i < len(fases) - 1:
            arrow(ax, 5.5, y, 5.5, y - gap + 0.03, color="#1F3A52", lw=1.8)

    # Panah iterasi balik
    y_eval = y_top - 4 * (bh + gap) - bh / 2
    y_prep = y_top - 2 * (bh + gap) - bh / 2
    ax.plot([10.27, 10.68, 10.68], [y_eval, y_eval, y_prep], color="#7D3C2E", lw=1.6, linestyle="--")
    arrow(ax, 10.68, y_prep, 10.29, y_prep, color="#7D3C2E", lw=1.6, ls="--")
    ax.text(10.82, (y_eval + y_prep) / 2, "Iterasi Perbaikan", rotation=90, ha="center", va="center",
            fontsize=9.2, style="italic", color="#7D3C2E", family="serif")

    out = DIR_OUT / "gambar_v4_3_1_crisp_dm.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 5. GAMBAR 3.2 — FLOWCHART FORMAL TABEL 7 ITPLN (RINGKAS & FONT BESAR)
# ==============================================================================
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


def buat_flowchart_v4() -> Path:
    fig, ax = plt.subplots(figsize=(11.4, 12.2), dpi=300)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 12.4)
    ax.axis("off")

    ax.text(5.7, 12.10, "FLOWCHART FORMAL ALUR SISTEM (SIMBOL BAKU TABEL 7 ITPLN 2025)",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#14283B", family="serif")

    # Kolom kiri (x=3.1)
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

    # Kolom kanan (x=8.4)
    ax.add_patch(Circle((8.4, 11.42), 0.25, facecolor="#FDF6EC", edgecolor="#1F3A52", lw=1.4, zorder=4))
    ax.text(8.4, 11.42, "A", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#1F3A52", family="serif", zorder=5)
    arrow(ax, 8.4, 11.17, 8.4, 10.74)

    f_proc(ax, 8.4, 10.28, 4.7, 0.88, "Input Seragam & Silver Standard v4\n(300 Uji + 100 Dev dari Big Data)", predef=True)
    arrow(ax, 8.4, 9.84, 8.4, 9.42)

    f_proc(ax, 8.4, 8.86, 4.7, 1.06, "Eksekusi 6 Metode Tanpa Data Latih\nM1-M2 (K-Means) | M3-M4 (Cosine)\nM5 (Qwen3 4B) | M6 (Gemini 3.1)", bg="#F4FAFA", bd="#2A6F7B", predef=True)
    arrow(ax, 8.4, 8.33, 8.4, 7.90)

    f_dec(ax, 8.4, 7.28, 3.4, 1.20, "Keluaran Valid\n(JSON & Zero\nLeakage)?")
    ax.plot([10.10, 10.95, 10.95], [7.28, 7.28, 8.86], color="#7D3C2E", lw=1.35, linestyle="--")
    arrow(ax, 10.95, 8.86, 10.77, 8.86, color="#7D3C2E", lw=1.35, ls="--")
    ax.text(10.52, 7.48, "Tidak\n(Retry)", fontsize=8.0, color="#7D3C2E", ha="center", family="serif")

    arrow(ax, 8.4, 6.68, 8.4, 6.24)
    ax.text(8.62, 6.46, "Ya", fontsize=8.4, fontweight="bold", color="#2A6F7B", ha="left", family="serif")

    f_db(ax, 8.4, 5.74, 4.2, 0.96, "Tabel Hasil & Audit PostgreSQL\nhasil_komparasi_v4 & silver_v4")
    arrow(ax, 8.4, 5.26, 8.4, 4.86)

    f_proc(ax, 8.4, 4.38, 4.7, 0.90, "Evaluasi 5 Dimensi Data Engineering\nInternal, Silver 300, Skala, & McNemar")
    arrow(ax, 8.4, 3.93, 8.4, 3.52)

    f_proc(ax, 8.4, 3.06, 4.7, 0.86, "Deployment Portal Web Next.js\nInspeksi 1 URL & Uji Black-Box (8/8)", predef=True)
    arrow(ax, 8.4, 2.63, 8.4, 2.24)

    f_io(ax, 8.4, 1.84, 4.3, 0.74, "Output: Peringkat 6 Metode &\nPanduan Data Engineering")
    arrow(ax, 8.4, 1.47, 8.4, 1.12)
    f_term(ax, 8.4, 0.84, 2.2, 0.52, "SELESAI")

    # Legenda rapi
    ax.add_patch(FancyBboxPatch((0.30, 0.30), 5.35, 2.40, boxstyle="round,pad=0.02,rounding_size=0.10",
                                facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.2, zorder=2))
    ax.text(2.97, 2.48, "LEGENDA SIMBOL BAKU (TABEL 7 ITPLN 2025)", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color="#14283B", family="serif", zorder=4)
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

    out = DIR_OUT / "gambar_v4_3_2_flowchart_formal.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 6. GAMBAR 3.3 — DIAGRAM KHUSUS STAR SCHEMA DATA WAREHOUSE (REVISI POIN #9!)
# ==============================================================================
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


def buat_star_schema_v4() -> Path:
    fig, ax = plt.subplots(figsize=(12.4, 8.8), dpi=300)
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 9.0)
    ax.axis("off")

    ax.text(6.2, 8.68, "SKEMA BINTANG (STAR SCHEMA) DATA WAREHOUSE POSTGRESQL 16",
            ha="center", va="center", fontsize=13.0, fontweight="bold", color="#14283B", family="serif")
    ax.text(6.2, 8.34, "Relasi Tabel Fakta (Tengah), Lima Tabel Dimensi (Keliling), serta Data Mart & Evaluasi (Bawah)",
            ha="center", va="center", fontsize=9.4, style="italic", color="#4A5568", family="serif")

    # 5 Tabel Dimensi mengelilingi Fakta di tengah
    # Kiri Atas: dim_situs
    draw_erd_table(ax, 0.25, 5.55, 3.65, 2.45, "dim_situs (DIMENSI)", [
        ("PK", "id_situs", "BIGINT"),
        ("UK", "url_kanonikal", "TEXT"),
        ("", "domain / tld", "VARCHAR"),
        ("", "ip_address", "VARCHAR"),
        ("", "ssl_valid", "BOOLEAN"),
        ("", "ssl_issuer", "VARCHAR"),
    ], "#1F538D", "#1F538D")

    # Kanan Atas: dim_konten (menonjolkan SHA-256!)
    draw_erd_table(ax, 8.50, 5.55, 3.65, 2.45, "dim_konten (DIMENSI)", [
        ("PK", "id_konten", "BIGINT"),
        ("UK", "hash_konten", "CHAR(64) SHA-256"),
        ("", "judul", "TEXT"),
        ("", "deskripsi_meta", "TEXT"),
        ("", "teks_bersih", "TEXT"),
        ("", "bahasa / jml_kata", "VARCHAR / INT"),
    ], "#2A6F7B", "#2A6F7B")

    # Kiri Tengah: dim_sumber
    draw_erd_table(ax, 0.25, 2.85, 3.65, 1.95, "dim_sumber (DIMENSI)", [
        ("PK", "id_sumber", "INTEGER"),
        ("", "tipe_sumber", "VARCHAR"),
        ("", "kategori_awal", "VARCHAR"),
        ("", "detail_sumber", "TEXT"),
    ], "#5A7D95", "#5A7D95")

    # Kanan Tengah: dim_waktu
    draw_erd_table(ax, 8.50, 3.45, 3.65, 1.75, "dim_waktu (DIMENSI)", [
        ("PK", "id_waktu", "INTEGER"),
        ("", "tanggal", "DATE"),
        ("", "bulan / kuartal", "SMALLINT"),
        ("", "tahun", "SMALLINT"),
    ], "#5A7D95", "#5A7D95")

    # Kanan Bawah-Tengah: dim_kategori
    draw_erd_table(ax, 8.50, 1.75, 3.65, 1.45, "dim_kategori (DIMENSI)", [
        ("PK", "id_kategori", "INTEGER"),
        ("UK", "kode_kategori", "VARCHAR"),
        ("", "nama_kategori", "VARCHAR"),
    ], "#788C5D", "#788C5D")

    # TENGAH: 2 Tabel Fakta Inti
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

    # BAWAH: Data Mart & Lapisan Evaluasi v4
    ax.add_patch(FancyBboxPatch((0.25, 0.22), 7.80, 1.42, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#F2FAF6", edgecolor="#1E6B52", lw=1.6, zorder=2))
    ax.text(4.15, 1.36, "LAPISAN DATA MART & EVALUASI OBJEKTIF (TERHUBUNG KE dim_situs & dim_konten)",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#1E6B52", family="serif", zorder=4)
    ax.text(4.15, 0.72,
            "• mart_situs_siap_model : 31.965 situs aktif >= 20 kata (29.883 konten unik SHA-256 + 2.082 duplikat)\n"
            "• silver_standard_v4 & hasil_komparasi_v4 : 300 uji + 100 dev (100% subset Data Mart) + prediksi M1-M6",
            ha="center", va="center", fontsize=8.8, color="#141413", family="serif", linespacing=1.35, zorder=4)

    # Garis relasi 1 : N
    def rel(x1, y1, x2, y2, lbl1="1", lbl2="N", col="#333"):
        ax.plot([x1, x2], [y1, y2], color=col, lw=1.5, zorder=2)
        ax.text(x1 + (x2 - x1) * 0.14, y1 + (y2 - y1) * 0.14 + 0.14, lbl1, fontsize=8.2, fontweight="bold", color=col, ha="center")
        ax.text(x1 + (x2 - x1) * 0.86, y1 + (y2 - y1) * 0.86 + 0.14, lbl2, fontsize=8.2, fontweight="bold", color=col, ha="center")

    rel(3.90, 6.80, 4.35, 6.80, "1", "N", "#1F538D")   # dim_situs -> fakta_crawl
    rel(8.50, 6.80, 8.05, 6.80, "1", "N", "#2A6F7B")   # dim_konten -> fakta_crawl
    rel(3.90, 4.15, 4.35, 5.75, "1", "N", "#5A7D95")   # dim_sumber -> fakta_crawl
    rel(8.50, 4.65, 8.05, 5.75, "1", "N", "#5A7D95")   # dim_waktu -> fakta_crawl
    rel(8.50, 4.10, 8.05, 3.60, "1", "N", "#5A7D95")   # dim_waktu -> fakta_llm
    rel(8.50, 2.50, 8.05, 2.85, "1", "N", "#788C5D")   # dim_kategori -> fakta_llm
    rel(3.90, 5.85, 4.35, 4.20, "1", "N", "#1F538D")   # dim_situs -> fakta_llm
    rel(8.50, 5.85, 8.05, 4.20, "1", "N", "#2A6F7B")   # dim_konten -> fakta_llm
    arrow(ax, 6.20, 2.15, 6.20, 1.66, color="#1E6B52", lw=1.6)

    out = DIR_OUT / "gambar_v4_3_3_star_schema_dw.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 7. GAMBAR 3.4 — ALUR COLLECTING, ETL & DEDUPLIKASI SHA-256 RINGKAS
# ==============================================================================
def buat_etl_sha256_v4() -> Path:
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
        "• Terbentuk 29.883 konten unik siap model.",
        "• Subset 300 uji + 100 dev (Silver Standard v4).",
    ], "#1E6B52", "#F3FAF7", "#1E6B52", wrap_chars=30, font_sz=9.6)

    arrow(ax, 3.70, 2.50, 4.16, 2.50, color="#1F538D", lw=2.0)
    arrow(ax, 7.63, 2.50, 8.08, 2.50, color="#A65E2E", lw=2.0)

    out = DIR_OUT / "gambar_v4_3_4_arsitektur_etl_sha256.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


# ==============================================================================
# 8. GAMBAR 3.5 — ARSITEKTUR KOMPARATIF 6 METODE RINGKAS & FONT BESAR
# ==============================================================================
def buat_arsitektur_6metode_v4() -> Path:
    fig, ax = plt.subplots(figsize=(11.8, 7.0), dpi=300)
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    ax.text(5.9, 6.90, "ARSITEKTUR KOMPARATIF ENAM METODE TANPA DATA LATIH (M1-M6)",
            ha="center", va="center", fontsize=12.4, fontweight="bold", color="#14283B", family="serif")

    ax.add_patch(FancyBboxPatch((0.40, 5.65), 11.00, 0.88, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#14283B", edgecolor="#14283B", lw=1.2, zorder=3))
    ax.text(5.9, 6.22, "MASUKAN TEKS 100% SERAGAM (ZERO LABEL LEAKAGE)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color="#FFFFFF", family="serif", zorder=4)
    ax.text(5.9, 5.88, "Domain  |  Judul  |  Deskripsi Meta  |  Teks Bersih <= 1.500 karakter (Tanpa label sumber)",
            ha="center", va="center", fontsize=9.4, color="#E2E8F0", family="serif", zorder=4)

    arrow(ax, 2.05, 5.65, 2.05, 5.18, lw=1.8)
    arrow(ax, 5.90, 5.65, 5.90, 5.18, lw=1.8)
    arrow(ax, 9.75, 5.65, 9.75, 5.18, lw=1.8)

    card(ax, 0.30, 1.55, 3.50, 3.60, "1. CLUSTERING (M1-M2)", [
        "• M1: TF-IDF + MiniBatch K-Means (CPU).",
        "• M2: SBERT 384-d + K-Means (RTX 3050).",
        "• Kelompok tanpa definisi bisnis.",
        "• Penamaan cluster via disjoint dev_100.",
    ], "#5A7D95", "#F5F8FA", "#5A7D95", wrap_chars=30, font_sz=9.4)

    card(ax, 4.15, 1.55, 3.50, 3.60, "2. COSINE SIMILARITY (M3-M4)", [
        "• M3: Vektor TF-IDF vs 2 deskripsi kelas.",
        "• M4: Vektor SBERT vs 2 deskripsi kelas.",
        "• Pilih kelas sudut kosinus tertinggi.",
        "• Deterministik 100% tanpa label latih.",
    ], "#2A6F7B", "#F4FAFA", "#2A6F7B", wrap_chars=30, font_sz=9.4)

    card(ax, 8.00, 1.55, 3.50, 3.60, "3. ZERO-SHOT LLM (M5-M6)", [
        "• M5: Ollama Qwen3 4B lokal (RTX 3050).",
        "• M6: Gemini 3.1 Flash-Lite (Cloud API).",
        "• Transformer Self-Attention (T = 0,1).",
        "• Constrained JSON + alasan Indonesia.",
    ], "#C85A32", "#FDF7F4", "#C85A32", wrap_chars=30, font_sz=9.4)

    arrow(ax, 2.05, 1.55, 2.05, 1.12, lw=1.8)
    arrow(ax, 5.90, 1.55, 5.90, 1.12, lw=1.8)
    arrow(ax, 9.75, 1.55, 9.75, 1.12, lw=1.8)

    ax.add_patch(FancyBboxPatch((0.30, 0.22), 11.20, 0.88, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor="#F0EEE6", edgecolor="#1F3A52", lw=1.4, zorder=3))
    ax.text(5.9, 0.80, "EVALUASI LIMA DIMENSI DATA ENGINEERING & PENYIMPANAN KE POSTGRESQL 16",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="#14283B", family="serif", zorder=4)
    ax.text(5.9, 0.45, "Internal (29.883)  |  Silver Standard v4 (300)  |  Skalabilitas  |  RAM/VRAM & Biaya  |  Portal Web (8/8 Black-Box)",
            ha="center", va="center", fontsize=9.2, color="#141413", family="serif", zorder=4)

    out = DIR_OUT / "gambar_v4_3_5_arsitektur_6metode.png"
    fig.tight_layout(pad=0.20)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return out


def main():
    hasil = [
        buat_statistik_bab1(),
        buat_ilustrasi_3paradigma(),
        buat_kerangka_v4(),
        buat_crisp_dm_v4(),
        buat_flowchart_v4(),
        buat_star_schema_v4(),
        buat_etl_sha256_v4(),
        buat_arsitektur_6metode_v4(),
    ]
    for p in hasil:
        print("Tersimpan:", p)


if __name__ == "__main__":
    main()
