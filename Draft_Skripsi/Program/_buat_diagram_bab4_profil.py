r"""
Pembangkit Gambar 4.1 (Profil Pipeline ETL SHA-256 & 10 Bahasa Teratas pada Data Mart Bersih).
Output: D:\SKRIPSI\Draft_Skripsi\Gambar\gambar_4_0_profil_crawl_datamart.png (300 DPI)
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DIR_GAMBAR = Path(__file__).resolve().parent.parent / "Gambar"
DIR_GAMBAR.mkdir(parents=True, exist_ok=True)
OUT_PNG = DIR_GAMBAR / "gambar_4_0_profil_crawl_datamart.png"


def main() -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif", "Georgia"],
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.8,
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "text.color": "#1A1A1A",
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.9), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.0]})

    # Panel (a): Corong Penyaringan Data (Akuisisi -> Sukses -> Data Mart -> Unik SHA-256)
    tahap = [
        "Rekaman Mentah\n(stg_hasil_crawl)",
        "Situs Unik\n(dim_situs)",
        "Status Crawl\nSukses",
        "Data Mart Bersih\n(>= 20 kata)",
        "Konten Unik\nSHA-256",
    ]
    nilai = [107830, 101109, 43433, 31955, 29873]
    warna = ["#1F3A52", "#2C5270", "#2A6F7B", "#3A7D6C", "#C85A32"]
    y1 = np.arange(len(tahap))[::-1]

    bars1 = ax1.barh(y1, nilai, height=0.58, color=warna)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(tahap, fontsize=8.9)
    ax1.set_xlim(0, 134000)
    ax1.set_xlabel("Jumlah Rekaman / Situs", fontsize=9.5, fontweight="bold")
    ax1.set_title("(a) Reduksi Data pada Pipeline ETL dan SHA-256", fontsize=10.3, fontweight="bold", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#999999")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for bar, v in zip(bars1, nilai):
        pct = v / 107830 * 100.0
        lbl = f"{v:,}".replace(",", ".") + f" ({pct:.1f}%)"
        ax1.text(v + 1600, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha="left", fontsize=8.3, fontweight="bold")

    # Panel (b): Top 10 Bahasa Terdeteksi pada Data Mart Bersih
    bhs_label = [
        "Inggris (en)", "Indonesia (id)", "Portugis (pt)", "Mandarin (zh-cn)",
        "Vietnam (vi)", "Rusia (ru)", "Jerman (de)", "Spanyol (es)",
        "Polandia (pl)", "Prancis (fr)",
    ]
    bhs_val = [16015, 3172, 1742, 1717, 1131, 1102, 1032, 869, 659, 543]
    y2 = np.arange(len(bhs_label))[::-1]
    cols2 = ["#C85A32" if "Indonesia" in b else "#2A6F7B" if "Inggris" in b else "#4A647A" for b in bhs_label]

    bars2 = ax2.barh(y2, bhs_val, height=0.62, color=cols2)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(bhs_label, fontsize=8.8)
    ax2.set_xlim(0, 19600)
    ax2.set_xlabel("Jumlah Situs pada Data Mart Bersih", fontsize=9.5, fontweight="bold")
    ax2.set_title("(b) Sepuluh Bahasa Teratas pada Data Mart Bersih", fontsize=10.3, fontweight="bold", pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#999999")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    for bar, v in zip(bars2, bhs_val):
        pct = v / 31966 * 100.0
        lbl = f"{v:,}".replace(",", ".") + f" ({pct:.1f}%)"
        ax2.text(v + 240, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha="left", fontsize=8.0, fontweight="bold")

    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT_PNG, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Tersimpan: {OUT_PNG}")


if __name__ == "__main__":
    main()
