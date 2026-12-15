"""
Generator 4 diagram resolusi tinggi (300 DPI) untuk BAB III Skripsi ITPLN 2025:
1. gambar_3_1_crisp_dm_penelitian.png          : Bagan vertikal CRISP-DM 6 fase (atas->bawah) dengan cincin nomor, ikon vektor, poin aksi nyata, dan panah iterasi (tanpa tanggal/jadwal)
2. gambar_3_2_flowchart_formal_itpln.png       : Flowchart formal sistem keseluruhan sesuai simbol baku Tabel 7 Pedoman Tugas Akhir ITPLN 2025 + legenda lengkap
3. gambar_3_3_arsitektur_collecting_warehouse.png : Diagram arsitektur Pengumpulan Data Go (VPS), Proses ETL SHA-256, Star Schema PostgreSQL, dan Data Mart 31.955 situs
4. gambar_3_4_arsitektur_matematis_llm.png     : Diagram bedah arsitektur internal & transformasi matematis LLM (Tokenizer -> Transformer Decoder -> Softmax T=0,1 + FSM JSON Masking)
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_GAMBAR = DIR_PROGRAM.parent / "Gambar"
DIR_GAMBAR.mkdir(parents=True, exist_ok=True)

# Palet warna akademis bersih & harmonis (tetap kontras bila dicetak hitam-putih)
C_NAVY = "#1B365D"
C_DARK = "#1E293B"
C_TEXT = "#1A1A1A"
C_MUTED = "#475569"
C_ARROW = "#334155"
C_LIGHT_BG = "#F8FAFC"

C_BLUE_BG = "#EDF4FC"
C_BLUE_BD = "#2563EB"
C_TEAL_BG = "#E8F6F5"
C_TEAL_BD = "#0F766E"
C_AMBER_BG = "#FEF5E7"
C_AMBER_BD = "#B45309"
C_PURP_BG = "#F3EEFC"
C_PURP_BD = "#6D28D9"
C_ROSE_BG = "#FDF0F2"
C_ROSE_BD = "#BE123C"
C_GREEN_BG = "#ECF7EE"
C_GREEN_BD = "#15803D"
C_GRAY_BG = "#F1F5F9"
C_GRAY_BD = "#64748B"


# ==============================================================================
# HELPER IKON VEKTOR CRISP-DM (TANPA EMOJI, TAJAM DI 300 DPI)
# ==============================================================================
def ikon_business(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon target sasaran (Business Understanding)."""
    for mult, lw in ((1.0, 1.8), (0.64, 1.5), (0.28, 1.5)):
        c = patches.Circle((cx, cy), r * mult, facecolor=color if mult == 0.28 else "none",
                           edgecolor=color, linewidth=lw, zorder=5)
        ax.add_patch(c)
    ax.annotate("", xy=(cx + r * 0.12, cy + r * 0.12), xytext=(cx + r * 1.15, cy + r * 1.1),
                arrowprops=dict(arrowstyle="-|>", color=C_DARK, lw=1.6, mutation_scale=9), zorder=6)


def ikon_data_understanding(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon bola dunia & kaca pembesar (Data Understanding / Crawling)."""
    globe = patches.Circle((cx - r * 0.15, cy + r * 0.1), r * 0.78, facecolor="white",
                           edgecolor=color, linewidth=1.7, zorder=5)
    ax.add_patch(globe)
    ell = patches.Ellipse((cx - r * 0.15, cy + r * 0.1), r * 0.78, r * 1.54, facecolor="none",
                          edgecolor=color, linewidth=1.1, zorder=5)
    ax.add_patch(ell)
    ax.plot([cx - r * 0.92, cx + r * 0.62], [cy + r * 0.1, cy + r * 0.1], color=color, lw=1.1, zorder=5)
    ax.plot([cx - r * 0.78, cx + r * 0.48], [cy + r * 0.48, cy + r * 0.48], color=color, lw=0.9, zorder=5)
    ax.plot([cx - r * 0.78, cx + r * 0.48], [cy - r * 0.28, cy - r * 0.28], color=color, lw=0.9, zorder=5)
    # Kaca pembesar
    lens = patches.Circle((cx + r * 0.45, cy - r * 0.35), r * 0.40, facecolor="#FFFFFF",
                          edgecolor=C_DARK, linewidth=1.8, zorder=6)
    ax.add_patch(lens)
    ax.plot([cx + r * 0.73, cx + r * 1.05], [cy - r * 0.63, cy - r * 0.95],
            color=C_DARK, lw=2.3, solid_capstyle="round", zorder=6)


def ikon_data_prep(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon corong filter menuju silinder database + tanda hash (Data Preparation / ETL)."""
    # Corong filter di kiri-atas
    pts = [
        (cx - r * 1.0, cy + r * 0.85),
        (cx + r * 0.2, cy + r * 0.85),
        (cx - r * 0.22, cy + r * 0.15),
        (cx - r * 0.22, cy - r * 0.22),
        (cx - r * 0.58, cy - r * 0.38),
        (cx - r * 0.58, cy + r * 0.15),
    ]
    funnel = patches.Polygon(pts, closed=True, facecolor="white", edgecolor=color, lw=1.6, zorder=5)
    ax.add_patch(funnel)
    # Silinder DB di kanan-bawah
    dx, dy, dw, dh = cx + r * 0.45, cy - r * 0.25, r * 0.95, r * 1.05
    eh = dh * 0.28
    ax.add_patch(patches.Ellipse((dx, dy - dh / 2 + eh / 2), dw, eh, facecolor="#FFF5F7", edgecolor=color, lw=1.5, zorder=5))
    ax.add_patch(patches.Rectangle((dx - dw / 2, dy - dh / 2 + eh / 2), dw, dh - eh, facecolor="#FFF5F7", edgecolor="none", zorder=5.2))
    ax.plot([dx - dw / 2, dx - dw / 2], [dy - dh / 2 + eh / 2, dy + dh / 2 - eh / 2], color=color, lw=1.5, zorder=5.4)
    ax.plot([dx + dw / 2, dx + dw / 2], [dy - dh / 2 + eh / 2, dy + dh / 2 - eh / 2], color=color, lw=1.5, zorder=5.4)
    ax.add_patch(patches.Ellipse((dx, dy + dh / 2 - eh / 2), dw, eh, facecolor="white", edgecolor=color, lw=1.5, zorder=5.5))
    ax.text(dx, dy - r * 0.08, "#", ha="center", va="center", fontsize=8.5, fontweight="bold",
            color=color, family="DejaVu Sans", zorder=6)


def ikon_modeling(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon jaringan attention/neural + kurung kurawal JSON (Modeling LLM)."""
    # 3 layer simpul kecil
    l1 = [(cx - r * 0.85, cy + r * 0.55), (cx - r * 0.85, cy), (cx - r * 0.85, cy - r * 0.55)]
    l2 = [(cx - r * 0.08, cy + r * 0.35), (cx - r * 0.08, cy - r * 0.35)]
    for p1 in l1:
        for p2 in l2:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=1.0, alpha=0.75, zorder=5)
    for p in l1 + l2:
        ax.add_patch(patches.Circle(p, r * 0.17, facecolor="white", edgecolor=color, lw=1.5, zorder=6))
    # Panah kecil ke blok JSON
    ax.plot([cx + r * 0.12, cx + r * 0.42], [cy, cy], color=C_DARK, lw=1.4, zorder=5)
    box = patches.FancyBboxPatch((cx + r * 0.40, cy - r * 0.50), r * 0.72, r * 1.0,
                                 boxstyle="round,pad=0.02,rounding_size=0.08",
                                 facecolor="white", edgecolor=color, lw=1.5, zorder=5)
    ax.add_patch(box)
    ax.text(cx + r * 0.76, cy, "{ }", ha="center", va="center", fontsize=9.5, fontweight="bold",
            color=color, family="DejaVu Sans", zorder=6)


def ikon_evaluation(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon matriks evaluasi & grafik batang metrik (Evaluation)."""
    # Kotak matriks 2x2 di kiri
    s = r * 0.42
    ox, oy = cx - r * 0.92, cy - r * 0.15
    fills = [[color, "#EDE9FE"], ["#EDE9FE", color]]
    for i in range(2):
        for j in range(2):
            rect = patches.Rectangle((ox + j * s, oy + (1 - i) * s), s * 0.9, s * 0.9,
                                     facecolor=fills[i][j], edgecolor=color, lw=1.1, zorder=5)
            ax.add_patch(rect)
    # Grafik batang metrik di kanan
    bx = cx + r * 0.15
    by = cy - r * 0.68
    heights = [r * 0.55, r * 0.95, r * 1.30]
    for k, h in enumerate(heights):
        rect = patches.Rectangle((bx + k * r * 0.30, by), r * 0.22, h,
                                 facecolor=color if k == 2 else "#DDD6FE",
                                 edgecolor=color, lw=1.1, zorder=5)
        ax.add_patch(rect)
    ax.plot([bx - r * 0.05, bx + r * 0.92], [by, by], color=C_DARK, lw=1.3, zorder=6)


def ikon_deployment(ax, cx: float, cy: float, r: float, color: str) -> None:
    """Ikon antarmuka portal web & status aktif (Deployment)."""
    w, h = r * 1.95, r * 1.45
    x0, y0 = cx - w / 2, cy - h / 2
    frame = patches.FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=0.10",
                                   facecolor="white", edgecolor=color, lw=1.7, zorder=5)
    ax.add_patch(frame)
    # Header bar
    ax.plot([x0, x0 + w], [y0 + h * 0.72, y0 + h * 0.72], color=color, lw=1.3, zorder=5.5)
    for k in range(3):
        ax.add_patch(patches.Circle((x0 + w * (0.14 + k * 0.12), y0 + h * 0.86), r * 0.075,
                                    facecolor=color, edgecolor="none", zorder=6))
    # Search bar & live bar inside
    ax.add_patch(patches.FancyBboxPatch((x0 + w * 0.12, y0 + h * 0.42), w * 0.76, h * 0.18,
                                        boxstyle="round,pad=0.0,rounding_size=0.04",
                                        facecolor="#FEF3C7", edgecolor=color, lw=1.0, zorder=5.5))
    # Mini chart bars bottom
    for k, bh in enumerate((0.20, 0.28, 0.16, 0.25)):
        ax.add_patch(patches.Rectangle((x0 + w * (0.14 + k * 0.19), y0 + h * 0.10),
                                       w * 0.13, h * bh, facecolor=color, alpha=0.8, zorder=5.5))


# ==============================================================================
# GAMBAR 3.1: BAGAN VERTIKAL CRISP-DM 6 FASE (ATAS -> BAWAH, TANPA TANGGAL)
# ==============================================================================
def buat_gambar_3_1_crisp_dm() -> None:
    fig, ax = plt.subplots(figsize=(12.0, 14.2), dpi=300)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 14.2)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Judul utama
    ax.text(6.0, 13.82, "Alur Metodologi Penelitian Berbasis CRISP-DM (Enam Fase)",
            ha="center", va="center", fontsize=13.8, fontweight="bold", color=C_NAVY, family="DejaVu Sans")
    ax.text(6.0, 13.46, "Pemetaan tahapan siklus CRISP-DM dari atas ke bawah pada sistem klasifikasi kategori situs web berbasis LLM",
            ha="center", va="center", fontsize=9.2, style="italic", color=C_MUTED, family="DejaVu Sans")

    fase_list = [
        {
            "num": "1",
            "title": "Fase 1: Business Understanding",
            "sub": "Pemahaman Masalah & Tujuan Penelitian",
            "color": "#94A822",
            "bg": "#F9FBEF",
            "ikon": ikon_business,
            "poin": [
                "Perumusan latar belakang masalah, urgensi regulasi, dan tujuan penelitian diselaraskan dengan BAB I.",
                "Target utama: klasifikasi otomatis status legalitas, keamanan, dan 9 kategori situs web berbasis URL dan konten.",
                "Paradigma klasifikasi berlabel (bukan clustering) dengan luaran JSON terstruktur siap audit.",
            ],
        },
        {
            "num": "2",
            "title": "Fase 2: Data Understanding",
            "sub": "Akuisisi Multi-Sumber & Eksplorasi Karakteristik Data",
            "color": "#26939B",
            "bg": "#EFF9FA",
            "ikon": ikon_data_understanding,
            "poin": [
                "Pengumpulan bibit URL multi-sumber (YouTube API + deobfuskasi, Serper, Tranco, OpenPhish, Phishing.DB, Hagezi, Blocklist).",
                "Crawling paralel berbasis Go di VPS Singapura dengan passive scanning (redirect, IP, HTTP, SSL, HTML) tanpa eksekusi JS.",
                "Eksplorasi 107.830 rekaman mentah (101.109 situs unik) guna memetakan laju sukses akses dan ketimpangan kelas.",
            ],
        },
        {
            "num": "3",
            "title": "Fase 3: Data Preparation",
            "sub": "Pipeline ETL, Deduplikasi SHA-256 & Pembentukan Data Mart",
            "color": "#C51D44",
            "bg": "#FDF2F5",
            "ikon": ikon_data_prep,
            "poin": [
                "Pemuatan arsip mentah ke tabel staging (stg_hasil_crawl), normalisasi URL, pembersihan HTML, dan deteksi bahasa.",
                "Deduplikasi konten lintas domain memakai hash kriptografis SHA-256 (NIST FIPS 180-4) ke Star Schema PostgreSQL 16.",
                "Seleksi kualitas (sukses & >= 20 kata) membentuk Data Mart bersih 31.955 situs (29.873 unik) + stratified sampling.",
            ],
        },
        {
            "num": "4",
            "title": "Fase 4: Modeling",
            "sub": "Kodifikasi Aturan Referensi & Klasifikasi Berbasis LLM",
            "color": "#2E7D32",
            "bg": "#F1F9F2",
            "ikon": ikon_modeling,
            "poin": [
                "Kodifikasi definisi operasional legal/ilegal/aman/tidak aman & 9 kategori dari UU RI dan jurnal ke System Prompt Rules.",
                "Inferensi batch (10 situs/panggilan, T = 0,1) menggunakan Gemini API berbasis gabungan URL, metadata teknis, dan teks.",
                "Penegakan Structured JSON Output (FSM Constrained Decoding / Pydantic) lalu simpan balik ke fakta_hasil_analisis_llm.",
            ],
        },
        {
            "num": "5",
            "title": "Fase 5: Evaluation",
            "sub": "Pengujian Kuantitatif Multi-Kelas & Uji Ablasi Fitur",
            "color": "#6435B8",
            "bg": "#F5F1FC",
            "ikon": ikon_evaluation,
            "poin": [
                "Penyusunan Gold Standard (tabel_evaluasi_gold) melalui verifikasi manual dan pencocokan daftar resmi otoritas.",
                "Evaluasi multi-kelas memakai Confusion Matrix, Accuracy, Precision, Recall, Macro-F1, dan Weighted-F1.",
                "Uji ablasi fitur (URL + Metadata + Konten vs Konten Saja) serta perbandingan efisiensi antar-varian model ringan LLM.",
            ],
        },
        {
            "num": "6",
            "title": "Fase 6: Deployment",
            "sub": "Integrasi Portal Web Analisis & Inspeksi Langsung",
            "color": "#E59400",
            "bg": "#FFF9EC",
            "ikon": ikon_deployment,
            "poin": [
                "Publikasi ringkasan Data Warehouse, profil Data Mart 31.955 situs, dan distribusi hasil klasifikasi pada web Next.js.",
                "Implementasi inspeksi langsung 1 URL secara real-time (crawl, ETL PostgreSQL, inferensi LLM, dan pembaruan tabel fakta).",
                "Penyediaan ekspor data analitik terstruktur untuk mendukung penyusunan hasil dan pembahasan pada BAB IV.",
            ],
        },
    ]

    top_y = 12.10
    step_y = 2.14
    card_x = 2.52
    card_w = 9.20
    card_h = 1.80
    ring_cx = 1.66
    ring_r = 0.50

    centers_y = [top_y - i * step_y for i in range(6)]

    def gambar_loop_iterasi(y_from: float, y_to: float, x_out: float, label: str, warna: str) -> None:
        verts = [
            (ring_cx - ring_r - 0.08, y_from),
            (x_out, y_from),
            (x_out, y_to),
            (ring_cx - ring_r - 0.10, y_to),
        ]
        codes = [MplPath.MOVETO, MplPath.LINETO, MplPath.LINETO, MplPath.LINETO]
        ax.add_patch(patches.PathPatch(MplPath(verts, codes), facecolor="none",
                                       edgecolor=warna, lw=1.25, linestyle="--", zorder=2))
        ax.annotate("", xy=(ring_cx - ring_r - 0.05, y_to), xytext=(ring_cx - ring_r - 0.24, y_to),
                    arrowprops=dict(arrowstyle="-|>", color=warna, lw=1.25, mutation_scale=10), zorder=3)
        ax.text(x_out - 0.11, (y_from + y_to) / 2, label, ha="center", va="center",
                rotation=90, fontsize=7.3, color=warna, fontweight="bold", family="DejaVu Sans")

    gambar_loop_iterasi(centers_y[2] + 0.14, centers_y[1] - 0.14, 0.72, "Iterasi Data", "#64748B")
    gambar_loop_iterasi(centers_y[3] + 0.14, centers_y[2] - 0.14, 0.72, "Perbaikan Fitur", "#64748B")
    gambar_loop_iterasi(centers_y[4], centers_y[0], 0.28, "Evaluasi & Penyesuaian Siklus CRISP-DM", "#475569")

    for idx, f in enumerate(fase_list):
        cy = centers_y[idx]
        col = f["color"]

        arc = patches.Arc((ring_cx, cy), ring_r * 2, ring_r * 2, angle=0,
                          theta1=25, theta2=335, edgecolor=col, linewidth=6.2, capstyle="round", zorder=4)
        ax.add_patch(arc)
        ax.add_patch(patches.Circle((ring_cx, cy), ring_r * 0.78, facecolor="white", edgecolor="none", zorder=3))
        ax.text(ring_cx, cy, f["num"], ha="center", va="center", fontsize=17, fontweight="bold",
                color=C_DARK, family="DejaVu Sans", zorder=5)

        ax.annotate("", xy=(card_x - 0.02, cy), xytext=(ring_cx + ring_r + 0.04, cy),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, mutation_scale=13), zorder=4)

        if idx < 5:
            ax.annotate("", xy=(ring_cx, centers_y[idx + 1] + ring_r + 0.10),
                        xytext=(ring_cx, cy - ring_r - 0.10),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, mutation_scale=14), zorder=4)

        ax.add_patch(patches.FancyBboxPatch(
            (card_x, cy - card_h / 2), card_w, card_h,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor=f["bg"], edgecolor=col, linewidth=1.6, zorder=3,
        ))

        icon_cx = card_x + 0.66
        ax.add_patch(patches.FancyBboxPatch(
            (card_x + 0.16, cy - 0.54), 1.00, 1.08,
            boxstyle="round,pad=0.0,rounding_size=0.12",
            facecolor="white", edgecolor=col, linewidth=1.0, alpha=0.96, zorder=4,
        ))
        f["ikon"](ax, icon_cx, cy, 0.34, col)

        tx = card_x + 1.34
        ax.text(tx, cy + 0.66, f["title"], ha="left", va="center", fontsize=10.2,
                fontweight="bold", color=C_DARK, family="DejaVu Sans", zorder=5)
        ax.text(tx, cy + 0.43, f["sub"], ha="left", va="center", fontsize=8.0,
                style="italic", color=col, fontweight="bold", family="DejaVu Sans", zorder=5)
        ax.plot([tx, card_x + card_w - 0.22], [cy + 0.28, cy + 0.28], color=col, lw=0.75, alpha=0.45, zorder=5)

        for p_idx, teks in enumerate(f["poin"]):
            py = cy + 0.08 - p_idx * 0.36
            ax.add_patch(patches.Circle((tx + 0.06, py), 0.042, facecolor=col, edgecolor="none", zorder=5))
            ax.text(tx + 0.18, py, teks, ha="left", va="center", fontsize=7.6,
                    color=C_TEXT, family="DejaVu Sans", zorder=5)

    ax.text(6.0, 0.32,
            "Catatan: Fase 1 (Business Understanding) dirinci selaras dengan perumusan masalah pada BAB I; panah putus-putus menandai iterasi siklis CRISP-DM.",
            ha="center", va="center", fontsize=7.8, style="italic", color=C_MUTED, family="DejaVu Sans")

    out = DIR_GAMBAR / "gambar_3_1_crisp_dm_penelitian.png"
    plt.tight_layout(pad=0.25)
    plt.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Tersimpan: {out}")


# ==============================================================================
# HELPER SIMBOL FORMAL TABEL 7 PEDOMAN TUGAS AKHIR ITPLN 2025
# ==============================================================================
def t7_terminator(ax, cx, cy, w, h, teks, bg=C_NAVY, bd=C_NAVY, fg="white", fs=8.8):
    box = patches.FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                 boxstyle=f"round,pad=0.0,rounding_size={h / 2}",
                                 facecolor=bg, edgecolor=bd, lw=1.6, zorder=3)
    ax.add_patch(box)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=fg, family="DejaVu Sans", zorder=4)


def t7_io(ax, cx, cy, w, h, teks, slant=0.26, bg=C_AMBER_BG, bd=C_AMBER_BD, fs=8.0):
    pts = [(cx - w / 2 + slant, cy + h / 2), (cx + w / 2 + slant, cy + h / 2),
           (cx + w / 2 - slant, cy - h / 2), (cx - w / 2 - slant, cy - h / 2)]
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor=bg, edgecolor=bd, lw=1.5, zorder=3))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.24, zorder=4)


def t7_process(ax, cx, cy, w, h, teks, bg=C_BLUE_BG, bd=C_BLUE_BD, fs=8.0):
    ax.add_patch(patches.Rectangle((cx - w / 2, cy - h / 2), w, h,
                                   facecolor=bg, edgecolor=bd, lw=1.5, zorder=3))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.24, zorder=4)


def t7_predefined(ax, cx, cy, w, h, teks, bg=C_PURP_BG, bd=C_PURP_BD, fs=8.0):
    """Predefined Process (Tabel 7 ITPLN): persegi panjang dengan garis vertikal ganda kiri-kanan."""
    ax.add_patch(patches.Rectangle((cx - w / 2, cy - h / 2), w, h,
                                   facecolor=bg, edgecolor=bd, lw=1.5, zorder=3))
    ins = 0.22
    ax.plot([cx - w / 2 + ins, cx - w / 2 + ins], [cy - h / 2, cy + h / 2], color=bd, lw=1.3, zorder=4)
    ax.plot([cx + w / 2 - ins, cx + w / 2 - ins], [cy - h / 2, cy + h / 2], color=bd, lw=1.3, zorder=4)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.24, zorder=4)


def t7_decision(ax, cx, cy, w, h, teks, bg="#FFF7ED", bd="#C2410C", fs=7.7):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor=bg, edgecolor=bd, lw=1.5, zorder=3))
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.18, zorder=4)


def t7_database(ax, cx, cy, w, h, teks, bg=C_TEAL_BG, bd=C_TEAL_BD, fs=7.9):
    eh = h * 0.24
    y_bot = cy - h / 2 + eh / 2
    y_top = cy + h / 2 - eh / 2
    ax.add_patch(patches.Ellipse((cx, y_bot), w, eh, facecolor=bg, edgecolor=bd, lw=1.5, zorder=2.5))
    ax.add_patch(patches.Rectangle((cx - w / 2, y_bot), w, y_top - y_bot, facecolor=bg, edgecolor="none", zorder=2.8))
    ax.plot([cx - w / 2, cx - w / 2], [y_bot, y_top], color=bd, lw=1.5, zorder=3)
    ax.plot([cx + w / 2, cx + w / 2], [y_bot, y_top], color=bd, lw=1.5, zorder=3)
    ax.add_patch(patches.Ellipse((cx, y_top), w, eh, facecolor="#FFFFFF", edgecolor=bd, lw=1.5, zorder=3.2))
    ax.text(cx, cy - eh * 0.28, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.2, zorder=4)


def t7_document(ax, cx, cy, w, h, teks, bg=C_GREEN_BG, bd=C_GREEN_BD, fs=7.8):
    """Simbol Document (Tabel 7 ITPLN): persegi panjang dengan sisi bawah bergelombang."""
    x0, x1 = cx - w / 2, cx + w / 2
    y_top = cy + h / 2
    y_bot = cy - h / 2 + 0.12
    wave_xs = [x1 - i * (w / 24) for i in range(25)]
    wave_pts = [(x, y_bot + 0.10 * math.sin(2 * math.pi * (x - x0) / w)) for x in wave_xs]
    pts = [(x0, y_top), (x1, y_top)] + wave_pts
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor=bg, edgecolor=bd, lw=1.5, zorder=3))
    ax.text(cx, cy + 0.05, teks, ha="center", va="center", fontsize=fs, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.22, zorder=4)


def t7_arrow(ax, x1, y1, x2, y2, label="", lx=None, ly=None, color=C_ARROW, rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4, mutation_scale=11,
                                connectionstyle=f"arc3,rad={rad}"), zorder=4)
    if label:
        tx = (x1 + x2) / 2 if lx is None else lx
        ty = (y1 + y2) / 2 if ly is None else ly
        ax.text(tx, ty, label, ha="center", va="center", fontsize=7.6, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none"), zorder=5)


def t7_poly_arrow(ax, pts, label="", lx=None, ly=None, color=C_ARROW, ls="-"):
    for i in range(len(pts) - 2):
        ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]],
                color=color, lw=1.4, linestyle=ls, zorder=3.5)
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4, linestyle=ls, mutation_scale=11), zorder=4)
    if label and lx is not None and ly is not None:
        ax.text(lx, ly, label, ha="center", va="center", fontsize=7.5, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"), zorder=5)


# ==============================================================================
# GAMBAR 3.2: FLOWCHART FORMAL SISTEM BERBASIS SIMBOL BAKU TABEL 7 ITPLN 2025
# ==============================================================================
def buat_gambar_3_2_flowchart_formal() -> None:
    fig, ax = plt.subplots(figsize=(11.4, 15.0), dpi=300)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 15.0)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(5.7, 14.62, "Flowchart Formal Alur Kerja Sistem Klasifikasi Situs Web Berbasis LLM",
            ha="center", va="center", fontsize=12.8, fontweight="bold", color=C_NAVY, family="DejaVu Sans")
    ax.text(5.7, 14.28, "Menggunakan simbol standar bagan alir sesuai Tabel 7 Pedoman Tugas Akhir ITPLN 2025",
            ha="center", va="center", fontsize=8.8, style="italic", color=C_MUTED, family="DejaVu Sans")

    cx = 4.55

    t7_terminator(ax, cx, 13.70, 2.2, 0.50, "MULAI")
    t7_arrow(ax, cx, 13.45, cx, 13.08)

    t7_io(ax, cx, 12.64, 5.1, 0.86,
          "Input Bibit URL Multi-Sumber\n(YouTube API, Serper, Tranco, OpenPhish, Phishing.DB, Hagezi, Blocklist)")
    t7_arrow(ax, cx, 12.21, cx, 11.82)

    t7_predefined(ax, cx, 11.34, 5.1, 0.94,
                  "Pengumpulan & Passive Scanning Paralel (Bahasa Go di VPS Singapura)\n"
                  "Ikuti Redirect, Catat IP/HTTP/SSL, Ekstrak Teks HTML -> 107.830 Rekaman")
    t7_arrow(ax, cx, 10.87, cx, 10.48)

    t7_predefined(ax, cx, 10.00, 5.1, 0.94,
                  "Pipeline ETL Python & Deduplikasi Kriptografis SHA-256\n"
                  "Muat stg_hasil_crawl, Normalisasi URL, Bersihkan HTML, Deteksi Bahasa")
    t7_arrow(ax, cx, 9.53, cx, 9.12)

    t7_decision(ax, cx, 8.52, 3.6, 1.18, "Status Crawl Sukses\ndan Jumlah Kata\n>= 20?")
    t7_poly_arrow(ax, [(cx + 1.80, 8.52), (9.50, 8.52), (9.50, 7.38)],
                  label="Tidak", lx=7.92, ly=8.70, color="#B45309")
    t7_process(ax, 9.50, 6.88, 2.90, 0.96,
               "Simpan sebagai Log\nGagal/Non-HTML pada\nfakta_crawl_situs",
               bg=C_GRAY_BG, bd=C_GRAY_BD, fs=7.7)

    t7_arrow(ax, cx, 7.93, cx, 7.52, label="Ya", lx=cx - 0.34, ly=7.73, color=C_TEAL_BD)

    t7_database(ax, cx, 6.84, 4.9, 1.32,
                "PostgreSQL Data Warehouse (Star Schema)\n"
                "dan Data Mart Bersih (mart_situs_siap_model: 31.955 Situs\n"
                "| 29.873 Konten Unik SHA-256)")
    t7_arrow(ax, 8.05, 6.88, cx + 2.47, 6.88, color=C_GRAY_BD)
    t7_arrow(ax, cx, 6.18, cx, 5.76)

    t7_predefined(ax, cx, 5.26, 5.1, 0.98,
                  "Pemodelan Klasifikasi Batch LLM (Gemini API, T = 0,1)\n"
                  "Aturan Prompt Berbasis Referensi + Input URL, Metadata & Konten (FSM JSON)")
    t7_arrow(ax, cx, 4.77, cx, 4.36)

    t7_decision(ax, cx, 3.78, 3.5, 1.14, "Keluaran JSON Valid\nSkema Pydantic\n9 Kategori?")
    t7_poly_arrow(ax, [(cx - 1.75, 3.78), (0.95, 3.78), (0.95, 5.26), (cx - 2.56, 5.26)],
                  label="Tidak (Ulangi Maks. 4x)", lx=0.95, ly=4.52, color=C_ROSE_BD, ls="--")

    t7_arrow(ax, cx, 3.21, cx, 2.84, label="Ya", lx=cx - 0.34, ly=3.02, color=C_GREEN_BD)
    t7_document(ax, cx, 2.38, 5.0, 0.88,
                "Simpan Cadangan JSONL & Muat ke Tabel Fakta\nfakta_hasil_analisis_llm (JSONB) pada PostgreSQL",
                bg=C_GREEN_BG, bd=C_GREEN_BD, fs=7.8)

    t7_poly_arrow(ax, [(cx + 2.50, 2.42), (7.68, 2.42), (7.68, 6.50), (cx + 2.47, 6.50)],
                  label="Simpan Balik ke DW", lx=8.70, ly=4.50, color=C_TEAL_BD, ls=":")

    t7_arrow(ax, cx, 1.94, cx, 1.62, color=C_ARROW)
    t7_process(ax, cx, 1.22, 5.1, 0.78,
               "Evaluasi Multi-Kelas (Gold Standard, Macro-F1, Uji Ablasi)\n"
               "dan Deployment Portal Web Analisis & Inspeksi Langsung URL",
               bg=C_BLUE_BG, bd=C_BLUE_BD, fs=7.8)
    t7_arrow(ax, cx + 2.55, 1.22, 8.22, 1.22)
    t7_terminator(ax, 9.35, 1.22, 2.15, 0.52, "SELESAI")

    leg_y = 0.08
    ax.add_patch(patches.FancyBboxPatch((0.20, leg_y), 11.05, 0.56,
                                        boxstyle="round,pad=0.0,rounding_size=0.08",
                                        facecolor=C_LIGHT_BG, edgecolor="#CBD5E1", lw=1.0, zorder=2))
    ax.text(0.36, leg_y + 0.28, "Legenda\nTabel 7 ITPLN:", ha="left", va="center",
            fontsize=7.2, fontweight="bold", color=C_NAVY, family="DejaVu Sans", zorder=3)

    lx = 1.62
    t7_terminator(ax, lx + 0.28, leg_y + 0.28, 0.54, 0.24, "", bg=C_NAVY, bd=C_NAVY)
    ax.text(lx + 0.64, leg_y + 0.28, "Terminator", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_io(ax, lx + 1.94, leg_y + 0.28, 0.50, 0.24, "", slant=0.08)
    ax.text(lx + 2.28, leg_y + 0.28, "Data I/O", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_process(ax, lx + 3.24, leg_y + 0.28, 0.50, 0.24, "")
    ax.text(lx + 3.56, leg_y + 0.28, "Process", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_predefined(ax, lx + 4.54, leg_y + 0.28, 0.54, 0.24, "")
    ax.text(lx + 4.88, leg_y + 0.28, "Predefined", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_decision(ax, lx + 5.96, leg_y + 0.28, 0.42, 0.28, "")
    ax.text(lx + 6.24, leg_y + 0.28, "Decision", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_database(ax, lx + 7.22, leg_y + 0.28, 0.40, 0.30, "")
    ax.text(lx + 7.50, leg_y + 0.28, "Database", ha="left", va="center", fontsize=7.0, color=C_TEXT)
    t7_document(ax, lx + 8.52, leg_y + 0.28, 0.44, 0.26, "")
    ax.text(lx + 8.80, leg_y + 0.28, "Document", ha="left", va="center", fontsize=7.0, color=C_TEXT)

    out = DIR_GAMBAR / "gambar_3_2_flowchart_formal_itpln.png"
    plt.tight_layout(pad=0.2)
    plt.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Tersimpan: {out}")


# ==============================================================================
# GAMBAR 3.3: ARSITEKTUR COLLECTING GO, ETL SHA-256 & STAR SCHEMA POSTGRESQL
# ==============================================================================
def buat_gambar_3_3_collecting_warehouse() -> None:
    fig, ax = plt.subplots(figsize=(13.2, 7.6), dpi=300)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(6.6, 7.26, "Arsitektur Pengumpulan Data Multi-Sumber, Pipeline ETL SHA-256, dan Star Schema PostgreSQL",
            ha="center", va="center", fontsize=12.4, fontweight="bold", color=C_NAVY, family="DejaVu Sans")
    ax.text(6.6, 6.92, "Pemisahan aman antara akuisisi data di VPS luar negeri (Go) dan gudang data terstruktur di lokal (Python + PostgreSQL 16)",
            ha="center", va="center", fontsize=8.6, style="italic", color=C_MUTED, family="DejaVu Sans")

    def zona(x, y, w, h, judul, bg, bd):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.14",
                                            facecolor=bg, edgecolor=bd, lw=1.5, zorder=1))
        ax.add_patch(patches.FancyBboxPatch((x, y + h - 0.48), w, 0.48, boxstyle="round,pad=0.0,rounding_size=0.14",
                                            facecolor=bd, edgecolor=bd, lw=1.0, zorder=2))
        ax.text(x + w / 2, y + h - 0.24, judul, ha="center", va="center", fontsize=8.8, fontweight="bold",
                color="white", family="DejaVu Sans", zorder=3)

    def kotak(x, y, w, h, judul, isi, bg="white", bd=C_BLUE_BD, fs_j=8.0, fs_i=7.0):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.10",
                                            facecolor=bg, edgecolor=bd, lw=1.25, zorder=3))
        ax.text(x + w / 2, y + h - 0.22, judul, ha="center", va="center", fontsize=fs_j, fontweight="bold",
                color=C_DARK, family="DejaVu Sans", zorder=4)
        ax.text(x + w / 2, y + (h - 0.36) / 2, isi, ha="center", va="center", fontsize=fs_i,
                color=C_TEXT, family="DejaVu Sans", linespacing=1.26, zorder=4)

    # ZONA 1: DATA COLLECTING (VPS SINGAPURA)
    zona(0.20, 0.35, 3.65, 6.25, "1. DATA COLLECTING (Go di VPS Singapura)", "#F5F9FF", C_BLUE_BD)

    kotak(0.42, 4.90, 3.21, 1.02, "3 Jalur Bibit Multi-Sumber",
          "• YouTube API (deskripsi, komentar, bio)\n"
          "• Serper Search API (kueri & brand)\n"
          "• Feed Publik (Tranco, OpenPhish, Hagezi,\n  Phishing.DB, Blocklist, Aman ID)",
          bd=C_BLUE_BD, fs_i=6.8)

    kotak(0.42, 3.30, 3.21, 1.24, "Worker Pool Paralel & Passive Scanner",
          "• 35-40 goroutine paralel hemat RAM\n"
          "• Ikuti rantai redirect (bit.ly, linktr.ee)\n"
          "• Catat IP, HTTP status, SSL, Server\n"
          "• Ekstrak teks HTML tanpa eksekusi JS",
          bd=C_BLUE_BD, fs_i=6.9)

    kotak(0.42, 1.85, 3.21, 1.06, "Ekspansi Tautan & Saringan Awal",
          "• Saring email & login media sosial\n"
          "• Ikuti tautan keluar hingga kedalaman 2\n"
          "• Total panen batch: 107.830 rekaman",
          bd=C_BLUE_BD, fs_i=6.9)

    kotak(0.42, 0.58, 3.21, 0.90, "Arsip Mentah Terkompresi",
          "vps_batch_01..06.jsonl.gz\nTransfer aman via SCP ke lokal",
          bg="#EBF3FF", bd=C_NAVY, fs_i=7.2)

    t7_arrow(ax, 2.02, 4.90, 2.02, 4.55, color=C_BLUE_BD)
    t7_arrow(ax, 2.02, 3.30, 2.02, 2.92, color=C_BLUE_BD)
    t7_arrow(ax, 2.02, 1.85, 2.02, 1.49, color=C_BLUE_BD)

    # ZONA 2: PIPELINE ETL PYTHON
    zona(4.20, 0.35, 3.10, 6.25, "2. PIPELINE ETL (Python Lokal)", "#FFFBF2", C_AMBER_BD)

    kotak(4.42, 4.90, 2.66, 1.02, "Extract -> Staging (Bronze)",
          "Tabel stg_hasil_crawl\n(107.830 baris mentah)\nArsip utuh + penanda proses",
          bd=C_AMBER_BD, fs_i=6.9)

    kotak(4.42, 3.22, 2.66, 1.30, "Transform & Cleaning",
          "• Kanonikalisasi URL & TLD\n"
          "• Pembersihan noise HTML\n"
          "• Hitung jumlah kata & karakter\n"
          "• Deteksi bahasa otomatis",
          bd=C_AMBER_BD, fs_i=6.9)

    kotak(4.42, 1.72, 2.66, 1.12, "Deduplikasi SHA-256",
          "NIST FIPS PUB 180-4\n"
          "Hash 256-bit (64 hex) pada\n"
          "judul + meta + teks bersih",
          bg="#FEF3C7", bd="#92400E", fs_i=7.0)

    kotak(4.42, 0.58, 2.66, 0.80, "Load & Seleksi Data Mart",
          "Syarat: sukses & >= 20 kata\nTandai konten unik SHA-256",
          bd=C_AMBER_BD, fs_i=7.0)

    # Panah antar zona 1 -> zona 2
    t7_poly_arrow(ax, [(3.63, 1.02), (4.02, 1.02), (4.02, 5.40), (4.41, 5.40)], color=C_NAVY)
    t7_arrow(ax, 5.75, 4.90, 5.75, 4.53, color=C_AMBER_BD)
    t7_arrow(ax, 5.75, 3.22, 5.75, 2.85, color=C_AMBER_BD)
    t7_arrow(ax, 5.75, 1.72, 5.75, 1.39, color=C_AMBER_BD)

    # ZONA 3: STAR SCHEMA POSTGRESQL 16 & DATA MART
    zona(7.65, 0.35, 5.35, 6.25, "3. DATA WAREHOUSE POSTGRESQL 16 (Star Schema & Data Mart)", "#F0FAF9", C_TEAL_BD)

    # 2 Tabel Fakta di tengah-atas
    kotak(9.18, 4.35, 2.28, 1.10, "fakta_crawl_situs",
          "FK: id_situs, id_konten,\nid_sumber, id_waktu\nHTTP, redirect, status_crawl",
          bg="#CCFBF1", bd=C_TEAL_BD, fs_j=7.7, fs_i=6.6)

    kotak(9.18, 2.40, 2.28, 1.24, "fakta_hasil_analisis_llm",
          "FK: id_situs, id_konten,\nid_kategori, id_waktu\nLegalitas, Keamanan, Risiko,\nJSONB Lengkap + Token/Latensi",
          bg="#E0E7FF", bd=C_PURP_BD, fs_j=7.5, fs_i=6.5)

    # 5 Dimensi di sekeliling
    kotak(7.82, 5.20, 1.20, 0.80, "dim_situs", "101.109 unik\nURL, IP, SSL", fs_j=7.2, fs_i=6.3, bd=C_TEAL_BD)
    kotak(11.62, 5.20, 1.22, 0.80, "dim_konten", "Hash SHA-256\nTeks, Bahasa", fs_j=7.2, fs_i=6.3, bd=C_TEAL_BD)
    kotak(7.82, 3.92, 1.20, 0.80, "dim_sumber", "Asal bibit &\nkategori awal", fs_j=7.2, fs_i=6.3, bd=C_TEAL_BD)
    kotak(11.62, 3.92, 1.22, 0.80, "dim_waktu", "Tanggal, bln,\nkuartal, thn", fs_j=7.2, fs_i=6.3, bd=C_TEAL_BD)
    kotak(7.82, 2.55, 1.20, 0.86, "dim_kategori", "Master 9\nkategori baku", fs_j=7.2, fs_i=6.3, bd=C_PURP_BD)
    kotak(11.62, 2.55, 1.22, 0.86, "tabel_evaluasi\n_gold", "Ground Truth\nuji BAB IV", fs_j=6.8, fs_i=6.3, bd=C_ROSE_BD)

    # Garis relasi Star Schema
    rel_kw = dict(color=C_TEAL_BD, lw=1.1, zorder=2.5)
    ax.plot([9.02, 9.18], [5.50, 5.15], **rel_kw)
    ax.plot([11.62, 11.46], [5.50, 5.15], **rel_kw)
    ax.plot([9.02, 9.18], [4.32, 4.65], **rel_kw)
    ax.plot([11.62, 11.46], [4.32, 4.65], **rel_kw)
    ax.plot([9.02, 9.18], [2.98, 2.98], color=C_PURP_BD, lw=1.1, zorder=2.5)
    ax.plot([11.62, 11.46], [2.98, 2.98], color=C_ROSE_BD, lw=1.1, linestyle="--", zorder=2.5)
    ax.plot([10.32, 10.32], [4.35, 3.64], color=C_MUTED, lw=1.0, linestyle=":", zorder=2.5)

    # Data Mart bersih di bagian bawah Zona 3
    kotak(7.88, 0.56, 4.90, 1.38,
          "Data Mart Siap Pemodelan: mart_situs_siap_model",
          "• Total Situs Bersih: 31.955 situs (~29,6% dari 107.830 crawl mentah)\n"
          "• Konten Unik SHA-256: 29.873 situs (2.082 duplikat konten ditandai)\n"
          "• Penanda Kualitas Imputasi & Stratified Sampling -> Input ke Tahap 3 (LLM)",
          bg="#DCFCE7", bd=C_GREEN_BD, fs_j=8.1, fs_i=7.0)

    # Panah Load dari Zona 2 ke Star Schema & Data Mart, lalu Data Mart -> LLM -> fakta_hasil_analisis_llm
    t7_poly_arrow(ax, [(7.08, 0.98), (7.46, 0.98), (7.46, 4.90), (7.80, 4.90)], color=C_TEAL_BD)
    t7_arrow(ax, 7.08, 0.98, 7.86, 0.98, color=C_GREEN_BD)
    t7_arrow(ax, 10.32, 1.94, 10.32, 2.39, label="Hasil LLM", lx=10.88, ly=2.16, color=C_PURP_BD)

    out = DIR_GAMBAR / "gambar_3_3_arsitektur_collecting_warehouse.png"
    plt.tight_layout(pad=0.22)
    plt.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Tersimpan: {out}")


# ==============================================================================
# GAMBAR 3.4: BEDAH ARSITEKTUR INTERNAL & FORMULASI MATEMATIS LLM
# ==============================================================================
def buat_gambar_3_4_arsitektur_llm() -> None:
    fig, ax = plt.subplots(figsize=(13.2, 7.8), dpi=300)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 7.8)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(6.6, 7.46, "Arsitektur Internal dan Aliran Transformasi Matematis Large Language Model",
            ha="center", va="center", fontsize=12.6, fontweight="bold", color=C_NAVY, family="DejaVu Sans")
    ax.text(6.6, 7.12, "Mekanisme pemrosesan input URL dan konten halaman hingga keluaran klasifikasi JSON terstruktur (Gemini API)",
            ha="center", va="center", fontsize=8.6, style="italic", color=C_MUTED, family="DejaVu Sans")

    def blok(x, y, w, h, nomor, judul, bg, bd):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.14",
                                            facecolor=bg, edgecolor=bd, lw=1.6, zorder=1))
        ax.add_patch(patches.FancyBboxPatch((x, y + h - 0.50), w, 0.50, boxstyle="round,pad=0.0,rounding_size=0.14",
                                            facecolor=bd, edgecolor=bd, lw=1.0, zorder=2))
        ax.text(x + w / 2, y + h - 0.25, f"{nomor}. {judul}", ha="center", va="center",
                fontsize=8.2, fontweight="bold", color="white", family="DejaVu Sans", zorder=3)

    def sub(x, y, w, h, teks, bg="white", bd="#CBD5E1", fs=7.3, bold_first=True):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.09",
                                            facecolor=bg, edgecolor=bd, lw=1.15, zorder=3))
        if bold_first and "\n" in teks:
            first, rest = teks.split("\n", 1)
            ax.text(x + w / 2, y + h - 0.21, first, ha="center", va="center", fontsize=fs + 0.3,
                    fontweight="bold", color=C_DARK, family="DejaVu Sans", zorder=4)
            ax.text(x + w / 2, y + (h - 0.34) / 2, rest, ha="center", va="center", fontsize=fs,
                    color=C_TEXT, family="DejaVu Sans", linespacing=1.28, zorder=4)
        else:
            ax.text(x + w / 2, y + h / 2, teks, ha="center", va="center", fontsize=fs,
                    color=C_TEXT, family="DejaVu Sans", linespacing=1.28, zorder=4)

    # BLOK 1: KONSTRUKSI INPUT & TOKENISASI
    blok(0.20, 0.70, 2.85, 6.05, "1", "Input & Tokenisasi", "#F4F8FE", C_BLUE_BD)
    sub(0.36, 4.68, 2.53, 1.40,
        "System Prompt Rules (I_sys)\n"
        "• Definisi Legal/Ilegal/Aman\n"
        "• Kriteria 9 Kategori (UU & Jurnal)\n"
        "• Aturan Disambiguasi Berita\n"
        "• Tanpa label kategori_awal",
        bd=C_BLUE_BD, fs=6.9)
    sub(0.36, 2.85, 2.53, 1.56,
        "Payload Situs x = (u, m, c)\n"
        "• URL Kanonikal, Domain, TLD\n"
        "• Status HTTP, SSL, Redirect\n"
        "• Judul & Deskripsi Meta\n"
        "• Teks Bersih (<= 1.500 kar.)\n"
        "• Batch: 10 situs / panggilan",
        bd=C_BLUE_BD, fs=6.9)
    sub(0.36, 0.92, 2.53, 1.58,
        "Subword Tokenizer & Embedding\n"
        "X = (x_1, x_2, ..., x_n)\n"
        "$H^{(0)} = E(X) + P$\n"
        "$H^{(0)} \\in \\mathbb{R}^{n \\times d_{model}}$",
        bg="#EBF3FF", bd=C_NAVY, fs=7.1)
    t7_arrow(ax, 1.62, 4.68, 1.62, 4.42, color=C_BLUE_BD)
    t7_arrow(ax, 1.62, 2.85, 1.62, 2.52, color=C_BLUE_BD)

    # BLOK 2: L x TRANSFORMER DECODER BLOCKS
    blok(3.40, 0.70, 3.85, 6.05, "2", "L x Blok Transformer Decoder", "#F6F2FE", C_PURP_BD)

    sub(3.60, 4.46, 3.45, 1.60,
        "Causal Multi-Head Self-Attention\n"
        "Proyeksi $Q=HW^Q,\\; K=HW^K,\\; V=HW^V$\n"
        "$\\mathrm{Attn}(Q,K,V)=\\mathrm{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}}+M\\right)V$\n"
        "$\\mathrm{MHA}=\\mathrm{Concat}(\\mathrm{head}_1,\\dots,\\mathrm{head}_h)W^O$",
        bg="#FFFFFF", bd=C_PURP_BD, fs=7.2)

    sub(3.60, 3.62, 3.45, 0.62,
        "Add & LayerNorm:  $\\tilde{H}^{(l)} = \\mathrm{LN}(H^{(l-1)} + \\mathrm{MHA}(H^{(l-1)}))$",
        bg="#EFE8FD", bd=C_PURP_BD, fs=7.1, bold_first=False)

    sub(3.60, 2.38, 3.45, 1.00,
        "Position-wise Feed-Forward Network (FFN)\n"
        "$\\mathrm{FFN}(z) = \\sigma(zW_1 + b_1)W_2 + b_2$\n"
        "$H^{(l)} = \\mathrm{LN}(\\tilde{H}^{(l)} + \\mathrm{FFN}(\\tilde{H}^{(l)}))$",
        bg="#FFFFFF", bd=C_PURP_BD, fs=7.2)

    # Kotak ilustrasi semantik lintas token (kenapa input -> output tertentu)
    sub(3.60, 0.92, 3.45, 1.18,
        "Contoh Penalaran Kontekstual Self-Attention\n"
        "• 'slot88' + 'RTP' + 'deposit' -> Bobot tinggi judi_online\n"
        "• 'kompas.com' + 'berita' + 'judi' -> Tetap legal_aman\n"
        "• 'tanpa OJK' + 'cair 5 menit' -> Bobot tinggi pinjol_ilegal",
        bg="#FAF5FF", bd="#7E22CE", fs=6.8)

    t7_poly_arrow(ax, [(3.05, 1.70), (3.22, 1.70), (3.22, 5.26), (3.39, 5.26)], color=C_NAVY)
    t7_arrow(ax, 5.32, 4.46, 5.32, 4.25, color=C_PURP_BD)
    t7_arrow(ax, 5.32, 3.62, 5.32, 3.39, color=C_PURP_BD)
    t7_arrow(ax, 5.32, 2.38, 5.32, 2.11, color=C_PURP_BD)

    # BLOK 3: DECODING & FSM CONSTRAINED JSON
    blok(7.60, 0.70, 2.78, 6.05, "3", "Decoding & FSM Mask", "#FFF9EE", C_AMBER_BD)

    sub(7.76, 4.86, 2.46, 1.20,
        "Proyeksi Logit Kosakata\n"
        "Keadaan akhir $h_t^{(L)}$ dipetakan:\n"
        "$z_t = h_t^{(L)} W_{out} \\in \\mathbb{R}^{|V|}$",
        bd=C_AMBER_BD, fs=7.1)

    sub(7.76, 3.04, 2.46, 1.52,
        "FSM Constrained Masking\n"
        "Skema JSON Pydantic membatasi\n"
        "himpunan token sah $\\mathcal{V}_{valid}(s_t)$:\n"
        "$\\tilde{z}_{t,v} = z_{t,v}$ jika valid\n"
        "$\\tilde{z}_{t,v} = -\\infty$ jika melanggar",
        bg="#FEF3C7", bd="#B45309", fs=6.9)

    sub(7.76, 0.92, 2.46, 1.82,
        "Softmax Temperature (T = 0,1)\n"
        "$P(y_t|X,y_{<t}) = \\frac{\\exp(\\tilde{z}_{t,y_t}/T)}{\\sum_v \\exp(\\tilde{z}_{t,v}/T)}$\n\n"
        "Nilai T rendah mempertajam\n"
        "distribusi -> deterministik\n"
        "& konsisten antar-pengujian",
        bd=C_AMBER_BD, fs=6.8)

    t7_poly_arrow(ax, [(7.25, 2.88), (7.43, 2.88), (7.43, 5.45), (7.59, 5.45)], color=C_AMBER_BD)
    t7_arrow(ax, 8.99, 4.86, 8.99, 4.57, color=C_AMBER_BD)
    t7_arrow(ax, 8.99, 3.04, 8.99, 2.75, color=C_AMBER_BD)

    # BLOK 4: OUTPUT TERSTRUKTUR JSON & DATABASE
    blok(10.72, 0.70, 2.28, 6.05, "4", "Output JSONB", "#EFFAF2", C_GREEN_BD)

    sub(10.88, 3.00, 1.96, 3.06,
        "Skema Hasil Tervalidasi\n"
        "{\n"
        "  id_situs: int,\n"
        "  kode_kategori: 1..9,\n"
        "  status_legalitas,\n"
        "  status_keamanan,\n"
        "  skor_risiko: 0..100,\n"
        "  tingkat_keyakinan,\n"
        "  nama_brand: str,\n"
        "  indikator_terdeteksi,\n"
        "  ringkasan_analisis\n"
        "}",
        bg="#FFFFFF", bd=C_GREEN_BD, fs=6.7)

    sub(10.88, 0.92, 1.96, 1.72,
        "Simpan Balik ke DW\n"
        "• Cadangan .jsonl\n"
        "• Tabel Fakta:\n"
        "  fakta_hasil_analisis\n"
        "  _llm (JSONB + GIN)\n"
        "• Siap Evaluasi BAB IV",
        bg="#DCFCE7", bd=C_TEAL_BD, fs=6.8)

    t7_poly_arrow(ax, [(10.38, 1.75), (10.55, 1.75), (10.55, 4.55), (10.71, 4.55)], color=C_GREEN_BD)
    t7_arrow(ax, 11.86, 3.00, 11.86, 2.65, color=C_GREEN_BD)

    # Catatan kaki sumber formulasi
    ax.text(6.6, 0.28,
            "Landasan Formulasi: Vaswani et al. (2017), Brown et al. (2020), Liu et al. (2023), Willard & Louf (2023), Gemini Team (2023–2024), dan Zhao et al. (2026).",
            ha="center", va="center", fontsize=7.6, style="italic", color=C_MUTED, family="DejaVu Sans")

    out = DIR_GAMBAR / "gambar_3_4_arsitektur_matematis_llm.png"
    plt.tight_layout(pad=0.22)
    plt.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Tersimpan: {out}")


def main() -> None:
    buat_gambar_3_1_crisp_dm()
    buat_gambar_3_2_flowchart_formal()
    buat_gambar_3_3_collecting_warehouse()
    buat_gambar_3_4_arsitektur_llm()
    print("Semua 4 diagram BAB III ITPLN 2025 berhasil dibuat pada resolusi 300 DPI!")


if __name__ == "__main__":
    main()
