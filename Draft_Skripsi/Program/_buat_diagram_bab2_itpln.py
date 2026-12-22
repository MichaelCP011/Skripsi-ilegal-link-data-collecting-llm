r"""
Pembangkit Gambar 2.1: Kerangka Pemikiran Penelitian (300 DPI, standar akademik ITPLN).
Output: D:\SKRIPSI\Draft_Skripsi\Gambar\gambar_2_1_kerangka_pemikiran.png
"""

from __future__ import annotations

import textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DIR_GAMBAR = Path(__file__).resolve().parent.parent / "Gambar"
DIR_GAMBAR.mkdir(parents=True, exist_ok=True)
OUT_PNG = DIR_GAMBAR / "gambar_2_1_kerangka_pemikiran.png"


def draw_box(ax, x, y, w, h, title, bullets, header_bg, body_bg="#FFFFFF", border="#2C3E50", wrap_chars=52, font_sz=8.8):
    outer = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor=body_bg, edgecolor=border, linewidth=1.35, zorder=2,
    )
    ax.add_patch(outer)
    hh = 0.46
    header = FancyBboxPatch(
        (x, y + h - hh), w, hh,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=header_bg, edgecolor=border, linewidth=1.1, zorder=3,
    )
    ax.add_patch(header)
    ax.text(
        x + w / 2, y + h - hh / 2, title,
        ha="center", va="center", fontsize=9.8, fontweight="bold",
        color="#FFFFFF", family="serif", zorder=4,
    )

    wrapped_blocks = [
        textwrap.fill(b, width=wrap_chars, subsequent_indent="  ")
        for b in bullets
    ]
    total_lines = sum(blk.count("\n") + 1 for blk in wrapped_blocks)
    top_body = y + h - hh - 0.16
    bot_body = y + 0.14
    usable_h = top_body - bot_body
    # Alokasikan tinggi proporsional terhadap jumlah baris setiap poin
    line_unit = usable_h / max(total_lines + 0.35 * (len(wrapped_blocks) - 1), 1)

    curr_y = top_body
    for blk in wrapped_blocks:
        n_ln = blk.count("\n") + 1
        blk_h = n_ln * line_unit
        ax.text(
            x + 0.18, curr_y - blk_h / 2, blk,
            ha="left", va="center", fontsize=font_sz,
            color="#1A1A1A", family="serif", linespacing=1.28, zorder=4,
        )
        curr_y -= (blk_h + 0.35 * line_unit)


def draw_arrow(ax, x1, y1, x2, y2, color="#2C3E50"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.30,head_length=0.42", lw=1.6, color=color),
        zorder=5,
    )


def main():
    fig, ax = plt.subplots(figsize=(11.6, 10.6), dpi=300)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 10.8)
    ax.axis("off")

    ax.text(
        5.8, 10.48,
        "KERANGKA PEMIKIRAN PENELITIAN",
        ha="center", va="center", fontsize=13.0, fontweight="bold",
        color="#14283B", family="serif",
    )
    ax.text(
        5.8, 10.14,
        "Penerapan Large Language Model untuk Klasifikasi Otomatis Kategori Situs Web Berdasarkan URL dan Konten Halaman",
        ha="center", va="center", fontsize=9.3, style="italic",
        color="#4A5568", family="serif",
    )

    # Baris 1: 2 kolom (lebar masing-masing 5.25 -> wrap 50 karakter, sangat lega!)
    draw_box(
        ax, 0.30, 7.25, 5.25, 2.55,
        "1. FENOMENA & PERMASALAHAN EMPIRIS",
        [
            "• 2,73 juta konten negatif (Komdigi 2025) dan 1.512 entitas keuangan ilegal (Satgas PASTI OJK 2026).",
            "• Situs ilegal bersifat lintas negara, berumur pendek, dan menyusup lewat komentar YouTube.",
            "• Daftar hitam statis cepat usang menghadapi kemunculan domain baru (zero-day).",
            "• Pelabelan manual mahal; ML klasik butuh rekayasa fitur kaku dan latih ulang per kategori.",
        ],
        header_bg="#7D3C2E", body_bg="#FDF8F6", border="#7D3C2E", wrap_chars=52, font_sz=8.6,
    )
    draw_box(
        ax, 6.05, 7.25, 5.25, 2.55,
        "2. LANDASAN TEORI & KESENJANGAN RISET",
        [
            "• Landasan hukum RI: UU ITE 1/2024, UU P2SK 4/2023, UU Hak Cipta 28/2014, dan UU Pornografi.",
            "• Kombinasi sinyal URL + HTML dan arsitektur Transformer unggul dalam pemahaman semantik.",
            "• Celah riset: dominasi klasifikasi biner dan 17/24 studi CRISP-DM berhenti sebelum deployment.",
            "• Diperlukan aturan disambiguasi berita vs pelaku (R1-R5) dan keluaran JSON ketat.",
        ],
        header_bg="#1F3A52", body_bg="#F5F8FA", border="#1F3A52", wrap_chars=52, font_sz=8.6,
    )

    draw_arrow(ax, 2.92, 7.25, 4.30, 6.72)
    draw_arrow(ax, 8.67, 7.25, 7.30, 6.72)

    # Baris 2: Kotak Penuh (lebar 11.00 -> wrap 108 karakter, super rapi!)
    draw_box(
        ax, 0.30, 3.85, 11.00, 2.82,
        "3. PENDEKATAN SOLUSI TERPADU (SIKLUS CRISP-DM & ARSITEKTUR LLM)",
        [
            "• Akuisisi Multi-Sumber (Go di VPS Singapura): Breadth-First & Depth-Limited Crawling (YouTube API, Serper Search, dan umpan publik) dengan pemindaian pasif IP/SSL -> 107.830 rekaman mentah (101.109 situs unik).",
            "• Preprocessing & Data Warehouse (PostgreSQL 16): ETL pembersihan HTML, kanonikalisasi URL, dan deduplikasi konten SHA-256 lintas domain -> Data Mart bersih 31.955 situs (29.873 konten unik).",
            "• Pemodelan LLM (Gemini Flash-Lite): Kodifikasi definisi 9 kategori dan kaidah R1-R5, input gabungan URL + metadata teknis + konten halaman, temperature T = 0,1, serta FSM Constrained JSON Output ke kolom JSONB.",
            "• Protokol Validasi Aman Non-LLM: Pelabelan 250 sampel uji Gold Standard secara blind dengan triangulasi tangkapan layar PNG sandbox, reputasi multi-engine VirusTotal v3, dan terjemahan literal non-LLM.",
        ],
        header_bg="#2A6F7B", body_bg="#F4FAFA", border="#2A6F7B", wrap_chars=106, font_sz=8.6,
    )

    draw_arrow(ax, 3.70, 3.85, 2.92, 3.35)
    draw_arrow(ax, 7.90, 3.85, 8.67, 3.35)

    # Baris 3: 2 kolom sejajar
    draw_box(
        ax, 0.30, 1.15, 5.25, 2.15,
        "4. EVALUASI KUANTITATIF (GOLD STANDARD)",
        [
            "• Confusion Matrix 9x9, Accuracy, Precision, Recall, Macro-F1, dan Weighted-F1 (3 level evaluasi).",
            "• Uji ablasi fitur: (URL + Metadata + Konten) melawan (Konten Saja) serta uji signifikansi McNemar.",
            "• Pembandingan varian model (3.5 vs 3.1 Flash-Lite) dan prompt v2 melawan v1 baseline.",
            "• Analisis kesalahan mendalam (error analysis) dan efisiensi latensi/konsumsi token JSONB.",
        ],
        header_bg="#3A5F4B", body_bg="#F5FAF7", border="#3A5F4B", wrap_chars=52, font_sz=8.5,
    )
    draw_box(
        ax, 6.05, 1.15, 5.25, 2.15,
        "5. DEPLOYMENT & LUARAN PENELITIAN",
        [
            "• Portal web interaktif Next.js yang terhubung langsung ke PostgreSQL 16 dan Gemini API.",
            "• Fitur inspeksi langsung satu URL (validasi anti-SSRF -> crawl -> ETL -> inferensi LLM -> DB).",
            "• Menu eksplorasi basis data hasil klasifikasi dan visualisasi interaktif Data Mart 31.955 situs.",
            "• Rekomendasi arsitektur klasifikasi situs web ilegal otomatis yang teraudit dan siap pakai.",
        ],
        header_bg="#2F4858", body_bg="#F5F7F9", border="#2F4858", wrap_chars=52, font_sz=8.5,
    )

    draw_arrow(ax, 2.92, 1.15, 4.40, 0.72)
    draw_arrow(ax, 8.67, 1.15, 7.20, 0.72)

    final_box = FancyBboxPatch(
        (0.85, 0.08), 9.90, 0.60,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor="#14283B", edgecolor="#14283B", linewidth=1.2, zorder=3,
    )
    ax.add_patch(final_box)
    ax.text(
        5.8, 0.38,
        "TUJUAN AKHIR: Sistem Klasifikasi Otomatis 9 Kategori Situs Web Berbasis LLM\nyang Akurat, Terukur, Teraudit, dan Siap Diterapkan",
        ha="center", va="center", fontsize=9.1, fontweight="bold",
        color="#FFFFFF", family="serif", linespacing=1.25, zorder=4,
    )

    fig.tight_layout(pad=0.25)
    fig.savefig(OUT_PNG, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Tersimpan: {OUT_PNG}")


if __name__ == "__main__":
    main()
