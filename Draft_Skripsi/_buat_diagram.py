"""
Generator 5 diagram resolusi tinggi (300 DPI) untuk BAB III Skripsi:
1. gambar_3_1_flowchart_formal.png       : Flowchart formal bersimbol baku (Start/End, Input/Output, Process, Decision, Database, Legenda)
2. gambar_3_2_arsitektur_sistem.png      : Diagram alur rinci keseluruhan sistem (4 tahap terpisah)
3. gambar_3_3_flowchart_collecting.png   : Diagram alur rinci Tahap 1 (Pengumpulan Data)
4. gambar_3_4_flowchart_warehouse.png    : Diagram alur rinci Tahap 2 (ETL & Data Warehouse)
5. gambar_3_5_flowchart_modelling_hasil.png : Diagram alur rinci Tahap 3 & 4 (Pemodelan LLM, Evaluasi, dan Hasil)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt

DIR_GAMBAR = Path(__file__).resolve().parent / "gambar"
DIR_GAMBAR.mkdir(parents=True, exist_ok=True)

# Palet warna akademis formal (tetap jelas saat dicetak warna maupun hitam-putih)
C_NAVY = "#1B365D"
C_BLUE_BG = "#EBF2FA"
C_BLUE_BD = "#2B5B84"
C_TEAL_BG = "#E6F4F1"
C_TEAL_BD = "#1E786C"
C_AMBER_BG = "#FDF3E3"
C_AMBER_BD = "#B87314"
C_PURP_BG = "#F1ECFA"
C_PURP_BD = "#5C3D99"
C_GRAY_BG = "#F5F6F8"
C_GRAY_BD = "#6C757D"
C_RED_BG = "#FDECEC"
C_RED_BD = "#B83B3B"
C_TEXT = "#1A1A1A"
C_ARROW = "#2C3E50"


# ==============================================================================
# HELPER SIMBOL FORMAL FLOWCHART (STANDAR ISO / ANSI)
# ==============================================================================
def simbol_terminator(
    ax, cx: float, cy: float, w: float, h: float, teks: str,
    bg: str = C_NAVY, bd: str = C_NAVY, warna_teks: str = "white", fs: float = 9.5,
) -> None:
    """Oval / kapsul untuk Mulai & Selesai."""
    box = patches.FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={h / 2}",
        facecolor=bg,
        edgecolor=bd,
        linewidth=1.6,
        zorder=3,
    )
    ax.add_patch(box)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=warna_teks, family="DejaVu Sans", zorder=4)


def simbol_io(
    ax, cx: float, cy: float, w: float, h: float, teks: str,
    slant: float = 0.28, bg: str = C_AMBER_BG, bd: str = C_AMBER_BD, fs: float = 8.5,
) -> None:
    """Jajar genjang (Parallelogram) untuk Input / Output data."""
    pts = [
        (cx - w / 2 + slant, cy + h / 2),
        (cx + w / 2 + slant, cy + h / 2),
        (cx + w / 2 - slant, cy - h / 2),
        (cx - w / 2 - slant, cy - h / 2),
    ]
    poly = patches.Polygon(pts, closed=True, facecolor=bg, edgecolor=bd, linewidth=1.6, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="medium",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.28, zorder=4)


def simbol_proses(
    ax, cx: float, cy: float, w: float, h: float, teks: str,
    bg: str = C_BLUE_BG, bd: str = C_BLUE_BD, fs: float = 8.6,
) -> None:
    """Persegi panjang (Rectangle) bersudut tegas untuk Proses."""
    rect = patches.Rectangle(
        (cx - w / 2, cy - h / 2), w, h,
        facecolor=bg, edgecolor=bd, linewidth=1.6, zorder=3,
    )
    ax.add_patch(rect)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="medium",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.28, zorder=4)


def simbol_keputusan(
    ax, cx: float, cy: float, w: float, h: float, teks: str,
    bg: str = "#FFF4E5", bd: str = "#B85D14", fs: float = 8.4,
) -> None:
    """Belah ketupat (Diamond) untuk Keputusan / Percabangan."""
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    poly = patches.Polygon(pts, closed=True, facecolor=bg, edgecolor=bd, linewidth=1.6, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.22, zorder=4)


def simbol_database(
    ax, cx: float, cy: float, w: float, h: float, teks: str,
    bg: str = C_TEAL_BG, bd: str = C_TEAL_BD, fs: float = 8.6,
) -> None:
    """Silinder (Cylinder) untuk penyimpanan Database / Data Warehouse."""
    eh = h * 0.22  # tinggi elips penutup atas & bawah
    body_h = h - eh
    y_bot = cy - h / 2 + eh / 2
    y_top = cy + h / 2 - eh / 2

    # Elips bawah (penuh, bagian atasnya akan tertimpa body)
    bot_ell = patches.Ellipse((cx, y_bot), w, eh, facecolor=bg, edgecolor=bd, linewidth=1.6, zorder=2)
    ax.add_patch(bot_ell)
    # Badan silinder tanpa garis atas/bawah
    body = patches.Rectangle((cx - w / 2, y_bot), w, body_h, facecolor=bg, edgecolor="none", zorder=2.5)
    ax.add_patch(body)
    # Garis sisi kiri & kanan
    ax.plot([cx - w / 2, cx - w / 2], [y_bot, y_top], color=bd, lw=1.6, zorder=3)
    ax.plot([cx + w / 2, cx + w / 2], [y_bot, y_top], color=bd, lw=1.6, zorder=3)
    # Elips atas (tutup silinder)
    top_ell = patches.Ellipse((cx, y_top), w, eh, facecolor="#D3ECE6", edgecolor=bd, linewidth=1.6, zorder=3.5)
    ax.add_patch(top_ell)

    ax.text(cx, cy - eh * 0.25, teks, ha="center", va="center", fontsize=fs, fontweight="bold",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.25, zorder=4)


def panah_siku(
    ax, titik: list[tuple[float, float]], label: str = "",
    pos_label: tuple[float, float] | None = None,
    warna: str = C_ARROW, putus: bool = False,
) -> None:
    """Menggambar panah bersiku (orthogonal) dari daftar koordinat [(x0,y0), ..., (xn,yn)]."""
    ls = "dashed" if putus else "solid"
    if len(titik) > 2:
        xs = [p[0] for p in titik[:-1]]
        ys = [p[1] for p in titik[:-1]]
        ax.plot(xs, ys, color=warna, lw=1.5, linestyle=ls, zorder=5)
    x1, y1 = titik[-2]
    x2, y2 = titik[-1]
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.30",
            color=warna,
            lw=1.5,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=5,
    )
    if label and pos_label:
        ax.text(
            pos_label[0], pos_label[1], label,
            ha="center", va="center", fontsize=7.8, fontweight="bold", color=warna,
            family="DejaVu Sans",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.92),
            zorder=6,
        )


# ==============================================================================
# HELPER DIAGRAM ALUR RINCI (MUDAH DIPAHAMI)
# ==============================================================================
def gambar_kotak(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    judul: str,
    isi: str = "",
    bg: str = C_BLUE_BG,
    bd: str = C_BLUE_BD,
    ukuran_judul: float = 10.0,
    ukuran_isi: float = 8.4,
    header_fill: bool = False,
) -> None:
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor=bg,
        edgecolor=bd,
        linewidth=1.6,
        zorder=2,
    )
    ax.add_patch(box)

    if header_fill and isi:
        hh = min(0.45, h * 0.34)
        hdr = patches.FancyBboxPatch(
            (x, y + h - hh),
            w,
            hh,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=bd,
            edgecolor=bd,
            linewidth=1.0,
            zorder=3,
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2, y + h - hh / 2, judul,
            ha="center", va="center", fontsize=ukuran_judul, fontweight="bold",
            color="white", family="DejaVu Sans", zorder=4,
        )
        ax.text(
            x + w / 2, y + (h - hh) / 2, isi,
            ha="center", va="center", fontsize=ukuran_isi, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.35, zorder=4,
        )
    elif isi:
        ax.text(
            x + w / 2, y + h * 0.69, judul,
            ha="center", va="center", fontsize=ukuran_judul, fontweight="bold",
            color=bd, family="DejaVu Sans", zorder=4,
        )
        ax.text(
            x + w / 2, y + h * 0.31, isi,
            ha="center", va="center", fontsize=ukuran_isi, color=C_TEXT,
            family="DejaVu Sans", linespacing=1.3, zorder=4,
        )
    else:
        ax.text(
            x + w / 2, y + h / 2, judul,
            ha="center", va="center", fontsize=ukuran_judul, fontweight="bold",
            color=C_TEXT, family="DejaVu Sans", linespacing=1.3, zorder=4,
        )


def panah(
    ax,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    rad: float = 0.0,
    putus: bool = False,
    label_dx: float = 0.0,
    label_dy: float = 0.14,
) -> None:
    style = "dashed" if putus else "solid"
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.32",
            color=C_ARROW,
            lw=1.5,
            linestyle=style,
            connectionstyle=f"arc3,rad={rad}",
        ),
        zorder=5,
    )
    if label:
        mx = (x1 + x2) / 2 + label_dx
        my = (y1 + y2) / 2 + label_dy
        ax.text(
            mx, my, label,
            ha="center", va="center", fontsize=8.0, color="#333333",
            family="DejaVu Sans",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.92),
            zorder=6,
        )


# ==============================================================================
# GAMBAR 3.1: FLOWCHART FORMAL (SIMBOL BAKU ISO/ANSI)
# ==============================================================================
def buat_gambar_3_1_formal() -> Path:
    fig, ax = plt.subplots(figsize=(10.2, 13.8), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 17.5)
    ax.axis("off")

    ax.text(
        5.6, 17.12,
        "FLOWCHART FORMAL ALUR KERJA SISTEM",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=C_NAVY, family="DejaVu Sans",
    )

    cx = 4.9

    # 1. Mulai (Terminator)
    simbol_terminator(ax, cx, 16.30, 2.3, 0.56, "Mulai")

    # 2. Input sumber data (Parallelogram)
    simbol_io(
        ax, cx, 15.18, 5.2, 0.80,
        "Input: Daftar Kata Kunci, YouTube API,\nMesin Pencari, dan Daftar Situs Publik",
    )

    # 3. Proses Crawling di VPS (Rectangle)
    simbol_proses(
        ax, cx, 13.90, 5.3, 0.80,
        "Kumpulkan URL, Saring Tautan Tidak Relevan,\ndan Lakukan Crawling di Cloud VPS",
    )

    # 4. Decision: Halaman aktif & valid? (Diamond)
    simbol_keputusan(ax, cx, 12.45, 3.0, 1.12, "Halaman Aktif\n& Valid?")

    # Cabang Kanan (Tidak): Catat Status Gagal
    simbol_proses(
        ax, 9.35, 12.45, 2.55, 0.78,
        "Catat Status Gagal\n(Timeout / Error)",
        bg=C_RED_BG, bd=C_RED_BD, fs=8.2,
    )

    # 5. Cabang Bawah (Ya): Ekstrak Konten & Info Teknis
    simbol_proses(
        ax, cx, 11.05, 5.3, 0.78,
        "Ekstrak Judul, Teks Halaman, dan Info Teknis\n(Alamat IP, Status HTTP, Sertifikat SSL, Redirect)",
    )

    # 6. Output/Input: Berkas Data Mentah (Parallelogram)
    simbol_io(
        ax, cx, 9.85, 4.9, 0.76,
        "Simpan Data Mentah (.jsonl.gz)\ndan Transfer ke PC Lokal",
    )

    # 7. Proses ETL (Rectangle)
    simbol_proses(
        ax, cx, 8.62, 5.3, 0.80,
        "Proses ETL: Bersihkan Teks, Deteksi Bahasa,\ndan Hapus Duplikasi Konten (SHA-256)",
    )

    # 8. Database: Data Warehouse PostgreSQL (Cylinder)
    simbol_database(
        ax, cx, 7.22, 4.1, 1.00,
        "Data Warehouse PostgreSQL\n(Staging & Star Schema)",
    )

    # 9. Proses Pemodelan LLM (Rectangle)
    simbol_proses(
        ax, cx, 5.82, 5.3, 0.80,
        "Pilih Subset Situs Layak dan Klasifikasikan\nMenggunakan LLM (Gemini API)",
        bg=C_PURP_BG, bd=C_PURP_BD,
    )

    # 10. Decision: Keluaran JSON Valid? (Diamond)
    simbol_keputusan(ax, cx, 4.45, 3.0, 1.06, "Keluaran JSON\nSesuai Skema?")

    # 11. Proses Simpan Hasil & Kirim Balik ke Warehouse (Rectangle)
    simbol_proses(
        ax, cx, 3.15, 5.3, 0.76,
        "Simpan Cadangan JSON dan Kirim Hasil\nKembali ke Tabel Fakta Data Warehouse",
        bg=C_TEAL_BG, bd=C_TEAL_BD,
    )

    # 12. Output Akhir (Parallelogram)
    simbol_io(
        ax, cx, 2.02, 5.0, 0.74,
        "Output: Evaluasi Akurasi (BAB IV)\ndan Penyajian Aplikasi Web",
    )

    # 13. Selesai (Terminator)
    simbol_terminator(ax, cx, 1.05, 2.3, 0.54, "Selesai")

    # ---- PANAH UTAMA ----
    panah_siku(ax, [(cx, 16.02), (cx, 15.58)])
    panah_siku(ax, [(cx, 14.78), (cx, 14.30)])
    panah_siku(ax, [(cx, 13.50), (cx, 13.01)])

    # Decision 1 -> Ya (bawah) & Tidak (kanan)
    panah_siku(ax, [(cx, 11.89), (cx, 11.44)], "Ya", (cx - 0.35, 11.68))
    panah_siku(ax, [(cx + 1.50, 12.45), (8.075, 12.45)], "Tidak", (7.15, 12.70))

    # Cabang Tidak -> turun ke Berkas Data Mentah
    panah_siku(ax, [(9.35, 12.06), (9.35, 9.85), (cx + 2.45, 9.85)])

    panah_siku(ax, [(cx, 10.66), (cx, 10.23)])
    panah_siku(ax, [(cx, 9.47), (cx, 9.02)])
    panah_siku(ax, [(cx, 8.22), (cx, 7.72)])
    panah_siku(ax, [(cx, 6.72), (cx, 6.22)])
    panah_siku(ax, [(cx, 5.42), (cx, 4.98)])

    # Decision 2 -> Ya (bawah) & Tidak (ulang ke proses LLM)
    panah_siku(ax, [(cx, 3.92), (cx, 3.53)], "Ya", (cx - 0.35, 3.74))
    panah_siku(
        ax,
        [(cx + 1.50, 4.45), (8.95, 4.45), (8.95, 5.82), (cx + 2.65, 5.82)],
        "Tidak\n(Ulangi / Catat)",
        (9.65, 5.14),
        warna=C_RED_BD,
    )

    # Panah umpan balik dari Langkah 11 kembali ke Silinder Data Warehouse (sisi kiri)
    panah_siku(
        ax,
        [(cx - 2.65, 3.15), (1.05, 3.15), (1.05, 7.22), (cx - 2.05, 7.22)],
        "Simpan\nHasil ke\nWarehouse",
        (1.05, 5.18),
        warna=C_TEAL_BD,
        putus=True,
    )

    panah_siku(ax, [(cx, 2.77), (cx, 2.39)])
    panah_siku(ax, [(cx, 1.65), (cx, 1.32)])

    # ---- LEGENDA SIMBOL FORMAL DI BAGIAN BAWAH ----
    leg_bg = patches.FancyBboxPatch(
        (0.25, 0.04), 10.70, 0.62,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor="#F8F9FA", edgecolor="#CCCCCC", linewidth=1.0, zorder=1,
    )
    ax.add_patch(leg_bg)
    ax.text(0.45, 0.35, "Legenda:", ha="left", va="center", fontsize=8.0, fontweight="bold", color=C_NAVY)

    # Item 1: Terminator
    simbol_terminator(ax, 1.90, 0.35, 0.72, 0.30, "", bg=C_NAVY, bd=C_NAVY)
    ax.text(2.36, 0.35, "Mulai / Selesai", ha="left", va="center", fontsize=7.6, color=C_TEXT)

    # Item 2: Input/Output
    simbol_io(ax, 4.10, 0.35, 0.68, 0.30, "", slant=0.10)
    ax.text(4.58, 0.35, "Input / Output", ha="left", va="center", fontsize=7.6, color=C_TEXT)

    # Item 3: Proses
    simbol_proses(ax, 6.20, 0.35, 0.68, 0.30, "")
    ax.text(6.64, 0.35, "Proses", ha="left", va="center", fontsize=7.6, color=C_TEXT)

    # Item 4: Keputusan
    simbol_keputusan(ax, 7.65, 0.35, 0.56, 0.36, "")
    ax.text(8.02, 0.35, "Keputusan", ha="left", va="center", fontsize=7.6, color=C_TEXT)

    # Item 5: Database
    simbol_database(ax, 9.45, 0.35, 0.56, 0.38, "")
    ax.text(9.82, 0.35, "Database", ha="left", va="center", fontsize=7.6, color=C_TEXT)

    out = DIR_GAMBAR / "gambar_3_1_flowchart_formal.png"
    fig.savefig(out, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    return out


# ==============================================================================
# GAMBAR 3.2: DIAGRAM ALUR RINCI KESELURUHAN (4 TAHAP TERPISAH)
# ==============================================================================
def buat_gambar_3_2_arsitektur() -> Path:
    fig, ax = plt.subplots(figsize=(12.6, 5.0), dpi=300)
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 5.1)
    ax.axis("off")

    ax.text(
        6.5, 4.78,
        "DIAGRAM ALUR RINCI SISTEM (4 TAHAP TERPISAH)",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=C_NAVY, family="DejaVu Sans",
    )

    # Zona Cloud VPS vs PC Lokal
    ax.add_patch(patches.FancyBboxPatch((0.18, 1.3), 2.94, 3.12, boxstyle="round,pad=0.05,rounding_size=0.15",
                                        facecolor="#F8FAFD", edgecolor="#9EB4CE", linestyle="--", linewidth=1.2, zorder=0))
    ax.text(1.65, 4.2, "Cloud VPS (Luar Negeri)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_BLUE_BD)

    ax.add_patch(patches.FancyBboxPatch((3.55, 1.3), 9.27, 3.12, boxstyle="round,pad=0.05,rounding_size=0.15",
                                        facecolor="#FAFBF9", edgecolor="#9EC2B9", linestyle="--", linewidth=1.2, zorder=0))
    ax.text(8.18, 4.2, "Komputer Lokal (Data Warehouse, Pemodelan & Hasil)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_TEAL_BD)

    gambar_kotak(
        ax, 0.38, 1.55, 2.54, 2.35,
        "1. PENGUMPULAN DATA",
        "Program Go di Cloud VPS\n• YouTube & Mesin Pencari\n• 6 Daftar Situs Publik\n• Crawl & Cek Info Teknis\n• Hasil: Berkas .jsonl.gz",
        bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=8.8, ukuran_isi=8.0, header_fill=True,
    )
    gambar_kotak(
        ax, 3.75, 1.55, 2.6, 2.35,
        "2. DATA WAREHOUSE",
        "PostgreSQL 16 + Python\n• Penampungan Sementara\n• Pembersihan & Bahasa\n• Hapus Duplikat (SHA-256)\n• Tabel Utama Star Schema",
        bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=8.8, ukuran_isi=8.0, header_fill=True,
    )
    gambar_kotak(
        ax, 6.95, 1.55, 2.55, 2.35,
        "3. PEMODELAN (LLM)",
        "Python + Gemini API\n• Pilih Situs yang Layak\n• Kirim Berkelompok\n• Analisis Isi & Info Teknis\n• Keluaran JSON Terstruktur",
        bg=C_PURP_BG, bd=C_PURP_BD, ukuran_judul=8.8, ukuran_isi=8.0, header_fill=True,
    )
    gambar_kotak(
        ax, 10.1, 1.55, 2.52, 2.35,
        "4. HASIL & PENYAJIAN",
        "Warehouse + Aplikasi Web\n• Simpan Cadangan JSON\n• Kirim ke Tabel Fakta\n• Uji Akurasi Sampel\n• Statistik & Simulasi Web",
        bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=8.8, ukuran_isi=8.0, header_fill=True,
    )

    panah(ax, 2.94, 2.72, 3.73, 2.72, "Transfer\n.jsonl.gz", label_dy=0.38)
    panah(ax, 6.37, 2.72, 6.93, 2.72, "Situs\nUnik", label_dy=0.38)
    panah(ax, 9.52, 2.72, 10.08, 2.72, "JSON\nHasil", label_dy=0.38)

    ax.annotate(
        "",
        xy=(5.05, 1.52),
        xytext=(11.36, 1.52),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.32",
            color=C_TEAL_BD,
            lw=1.7,
            linestyle="dashed",
            connectionstyle="arc3,rad=-0.16",
        ),
        zorder=5,
    )
    ax.text(
        8.2, 0.36,
        "Hasil klasifikasi JSON disimpan kembali ke tabel fakta_hasil_analisis_llm di PostgreSQL",
        ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_TEAL_BD,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=C_TEAL_BD, lw=0.9),
        zorder=6,
    )

    out = DIR_GAMBAR / "gambar_3_2_arsitektur_sistem.png"
    fig.savefig(out, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    return out


# ==============================================================================
# GAMBAR 3.3: DIAGRAM ALUR RINCI TAHAP 1 (PENGUMPULAN DATA)
# ==============================================================================
def buat_gambar_3_3_collecting() -> Path:
    fig, ax = plt.subplots(figsize=(10.2, 8.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.text(5.0, 8.9, "DIAGRAM ALUR RINCI TAHAP 1: PENGUMPULAN DATA",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=C_NAVY)

    # Baris 1: 3 Sumber Bibit
    gambar_kotak(ax, 0.3, 7.25, 2.9, 1.25, "Sumber 1: YouTube API",
                 "Deskripsi video, teks komentar,\nnormalisasi nama merek unik,\nserta bio kanal komentator",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.1, ukuran_isi=8.0)
    gambar_kotak(ax, 3.55, 7.25, 2.9, 1.25, "Sumber 2: Mesin Pencari",
                 "Pencarian kata kunci berbagai\nkategori (judol, pinjol, bajakan,\npenipuan, legal) & nama merek",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.1, ukuran_isi=8.0)
    gambar_kotak(ax, 6.8, 7.25, 2.9, 1.25, "Sumber 3: Daftar Publik",
                 "OpenPhish, Phishing.Database,\ndaftar judi & malware Hagezi,\nsitus bajakan & Tranco Top 1M",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.1, ukuran_isi=8.0)

    # Baris 2: Normalisasi & Penyaringan
    gambar_kotak(ax, 1.75, 5.85, 6.5, 0.85,
                 "Normalisasi URL, Penggabungan Seimbang & Penyaringan",
                 "Buang alamat email, halaman login media sosial, dan URL ganda",
                 bg=C_GRAY_BG, bd=C_GRAY_BD, ukuran_judul=9.3, ukuran_isi=8.3)

    # Baris 3: Antrean + Pekerja Paralel
    gambar_kotak(ax, 2.0, 4.5, 6.0, 0.9,
                 "Antrean URL & Pengambilan Paralel di Cloud VPS",
                 "Buka halaman tanpa menjalankan skrip, ikuti tautan pengalihan,\ndan catat info teknis (IP, status HTTP, sertifikat SSL)",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.3, ukuran_isi=8.2)

    # Baris 4: Decision HTML Valid
    simbol_keputusan(ax, 5.0, 3.3, 3.0, 1.0, "Halaman HTML\nAktif & Valid?")

    # Cabang Kiri (Ya): Ekstraksi Konten
    gambar_kotak(ax, 0.5, 1.65, 3.9, 1.15,
                 "Ekstrak Isi Halaman & Tautan Keluar",
                 "Ambil judul, ringkasan meta, teks bersih,\ndan daftar tautan menuju situs lain",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.1, ukuran_isi=8.1)

    # Cabang Kanan (Tidak): Catat Kegagalan
    gambar_kotak(ax, 5.7, 1.65, 3.8, 1.15,
                 "Catat Keterangan Kegagalan",
                 "Tandai status: timeout, error HTTP,\nerror jaringan, kosong, atau bukan HTML",
                 bg=C_RED_BG, bd=C_RED_BD, ukuran_judul=9.1, ukuran_isi=8.1)

    # Baris 5: Output JSONL
    gambar_kotak(ax, 2.0, 0.25, 6.0, 0.9,
                 "Simpan Data Mentah (.jsonl) & Kompres (.jsonl.gz)",
                 "Ditulis baris demi baris agar aman bila terhenti dan bisa dilanjutkan,\nlalu dikirim ke komputer lokal untuk Tahap Data Warehouse",
                 bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=9.3, ukuran_isi=8.1)

    panah(ax, 1.75, 7.23, 3.5, 6.72)
    panah(ax, 5.0, 7.23, 5.0, 6.72)
    panah(ax, 8.25, 7.23, 6.5, 6.72)
    panah(ax, 5.0, 5.83, 5.0, 5.42)
    panah(ax, 5.0, 4.48, 5.0, 3.82)
    panah(ax, 3.5, 3.3, 2.45, 2.82, "Ya", label_dx=-0.3, label_dy=0.12)
    panah(ax, 6.5, 3.3, 7.6, 2.82, "Tidak", label_dx=0.35, label_dy=0.12)
    panah(ax, 2.45, 1.63, 4.0, 1.17)
    panah(ax, 7.6, 1.63, 6.0, 1.17)

    # Panah penelusuran tautan tambahan kembali ke Antrean
    ax.annotate(
        "",
        xy=(1.98, 4.95),
        xytext=(0.48, 2.22),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.32",
            color=C_BLUE_BD,
            lw=1.5,
            linestyle="dashed",
            connectionstyle="arc3,rad=-0.28",
        ),
        zorder=5,
    )
    ax.text(
        0.92, 4.15,
        "Telusuri\nTautan Baru\n(sesuai batas)",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_BLUE_BD,
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=C_BLUE_BD, lw=0.7),
        zorder=6,
    )

    out = DIR_GAMBAR / "gambar_3_3_flowchart_collecting.png"
    fig.savefig(out, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    return out


# ==============================================================================
# GAMBAR 3.4: DIAGRAM ALUR RINCI TAHAP 2 (ETL & DATA WAREHOUSE)
# ==============================================================================
def buat_gambar_3_4_warehouse() -> Path:
    fig, ax = plt.subplots(figsize=(11.0, 7.4), dpi=300)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 7.8)
    ax.axis("off")

    ax.text(5.7, 7.52, "DIAGRAM ALUR RINCI TAHAP 2: PROSES ETL & DATA WAREHOUSE",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=C_NAVY)

    # Kiri: Alur ETL
    ax.add_patch(patches.FancyBboxPatch((0.2, 0.45), 4.0, 6.75, boxstyle="round,pad=0.05,rounding_size=0.15",
                                        facecolor="#F8FAFD", edgecolor="#9EB4CE", linestyle="--", linewidth=1.2, zorder=0))
    ax.text(2.2, 6.98, "Langkah Pemrosesan ETL (Python)", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_BLUE_BD)

    gambar_kotak(ax, 0.45, 5.8, 3.5, 0.9, "1. Baca Berkas Data Mentah",
                 "Membuka file .jsonl / .jsonl.gz\nhasil transfer dari Cloud VPS",
                 bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=9.0, ukuran_isi=8.1)
    gambar_kotak(ax, 0.45, 4.5, 3.5, 0.9, "2. Simpan Sementara (Staging)",
                 "Catat utuh ke stg_hasil_crawl\nsebagai arsip data mentah",
                 bg=C_GRAY_BG, bd=C_GRAY_BD, ukuran_judul=9.0, ukuran_isi=8.1)
    gambar_kotak(ax, 0.45, 3.15, 3.5, 0.95, "3. Rapikan URL & Deteksi Bahasa",
                 "Seragamkan URL, pisahkan TLD,\nbersihkan teks & cek bahasa",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=8.9, ukuran_isi=8.0)
    gambar_kotak(ax, 0.45, 1.8, 3.5, 0.95, "4. Hapus Duplikasi (SHA-256)",
                 "Beri sidik jari teks agar isi halaman\nyang sama tidak disimpan ganda",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=8.9, ukuran_isi=8.0)
    gambar_kotak(ax, 0.45, 0.65, 3.5, 0.8, "5. Muat ke Tabel Utama",
                 "Sebarkan data ke Dimensi & Fakta",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.0, ukuran_isi=8.1)

    panah(ax, 2.2, 5.78, 2.2, 5.42)
    panah(ax, 2.2, 4.48, 2.2, 4.12)
    panah(ax, 2.2, 3.13, 2.2, 2.77)
    panah(ax, 2.2, 1.78, 2.2, 1.47)

    # Kanan: Star Schema PostgreSQL
    ax.add_patch(patches.FancyBboxPatch((4.55, 0.45), 6.65, 6.75, boxstyle="round,pad=0.05,rounding_size=0.15",
                                        facecolor="#FAFBF9", edgecolor="#9EC2B9", linestyle="--", linewidth=1.2, zorder=0))
    ax.text(7.875, 6.98, "Rancangan Tabel Utama Star Schema (PostgreSQL 16)", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEAL_BD)

    gambar_kotak(ax, 4.8, 5.55, 2.8, 1.05, "dim_situs",
                 "id_situs (PK), domain,\nurl_kanonikal, tld, IP, SSL",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.3, ukuran_isi=7.9, header_fill=True)
    gambar_kotak(ax, 8.15, 5.55, 2.8, 1.05, "dim_konten",
                 "id_konten (PK), hash_konten,\njudul, teks_bersih, bahasa",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.3, ukuran_isi=7.9, header_fill=True)

    gambar_kotak(ax, 4.8, 3.1, 2.85, 1.5, "fakta_crawl_situs",
                 "FK: situs, konten, sumber, waktu\nstatus_http, jumlah_redirect,\ntautan_keluar, status_crawl",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.2, ukuran_isi=7.9, header_fill=True)
    gambar_kotak(ax, 8.1, 3.1, 2.85, 1.5, "fakta_hasil_analisis_llm",
                 "FK: situs, konten, kategori, waktu\nstatus_legalitas, skor_risiko,\nkeyakinan, output_json (JSONB)",
                 bg=C_PURP_BG, bd=C_PURP_BD, ukuran_judul=9.0, ukuran_isi=7.8, header_fill=True)

    gambar_kotak(ax, 4.75, 0.75, 1.95, 1.15, "dim_sumber",
                 "tipe_sumber,\nkategori_awal,\ndetail_sumber",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=8.9, ukuran_isi=7.8, header_fill=True)
    gambar_kotak(ax, 6.9, 0.75, 1.95, 1.15, "dim_waktu",
                 "id_waktu (PK),\ntanggal, bulan,\ntahun, kuartal",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=8.9, ukuran_isi=7.8, header_fill=True)
    gambar_kotak(ax, 9.05, 0.75, 1.95, 1.15, "dim_kategori",
                 "kode_kategori,\nnama_kategori,\nlegalitas_default",
                 bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=8.9, ukuran_isi=7.8, header_fill=True)

    panah(ax, 3.97, 1.05, 4.78, 3.55, "Muat\nBatch", rad=-0.12, label_dx=-0.1, label_dy=0.2)

    panah(ax, 6.2, 5.53, 6.2, 4.62)
    panah(ax, 6.8, 5.53, 8.8, 4.62)
    panah(ax, 8.9, 5.53, 6.8, 4.62)
    panah(ax, 9.55, 5.53, 9.55, 4.62)

    panah(ax, 5.7, 1.92, 6.0, 3.08)
    panah(ax, 7.65, 1.92, 6.6, 3.08)
    panah(ax, 8.1, 1.92, 9.0, 3.08)
    panah(ax, 10.0, 1.92, 9.7, 3.08)

    out = DIR_GAMBAR / "gambar_3_4_flowchart_warehouse.png"
    fig.savefig(out, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    return out


# ==============================================================================
# GAMBAR 3.5: DIAGRAM ALUR RINCI TAHAP 3 & 4 (PEMODELAN LLM, EVALUASI & HASIL)
# ==============================================================================
def buat_gambar_3_5_modelling() -> Path:
    fig, ax = plt.subplots(figsize=(10.6, 7.8), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 8.6)
    ax.axis("off")

    ax.text(5.3, 8.32, "DIAGRAM ALUR RINCI TAHAP 3 & 4: PEMODELAN LLM, EVALUASI, DAN HASIL",
            ha="center", va="center", fontsize=11.0, fontweight="bold", color=C_NAVY)

    gambar_kotak(ax, 1.15, 7.1, 8.3, 0.85,
                 "1. Ambil Situs Unik dari Data Warehouse (PostgreSQL)",
                 "Pilih situs aktif yang belum dianalisis tanpa menyertakan label asal pencarian",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.3, ukuran_isi=8.2)

    gambar_kotak(ax, 1.15, 5.85, 8.3, 0.85,
                 "2. Kelompokkan Data & Susun Masukan Ringkas",
                 "Gabungkan beberapa situs per panggilan API (isi teks bersih + info URL & SSL)",
                 bg=C_BLUE_BG, bd=C_BLUE_BD, ukuran_judul=9.3, ukuran_isi=8.2)

    gambar_kotak(ax, 1.15, 4.5, 8.3, 0.95,
                 "3. Analisis dan Klasifikasi oleh LLM (Gemini API)",
                 "Model membedakan situs ilegal asli dengan berita/edukasi resmi,\nlalu menghasilkan jawaban JSON rapi sesuai 9 kategori yang ditetapkan",
                 bg=C_PURP_BG, bd=C_PURP_BD, ukuran_judul=9.3, ukuran_isi=8.2)

    gambar_kotak(ax, 1.15, 3.2, 8.3, 0.9,
                 "4. Cek Kelengkapan JSON & Simpan Cadangan Lokal",
                 "Pastikan semua kolom terisi benar (legalitas, keamanan, skor risiko, ringkasan)",
                 bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=9.3, ukuran_isi=8.1)

    gambar_kotak(ax, 1.15, 1.9, 8.3, 0.9,
                 "5. Kirim Hasil Klasifikasi Kembali ke Data Warehouse",
                 "Simpan ke tabel fakta_hasil_analisis_llm beserta rincian JSON lengkapnya",
                 bg=C_TEAL_BG, bd=C_TEAL_BD, ukuran_judul=9.3, ukuran_isi=8.2)

    gambar_kotak(ax, 0.35, 0.25, 4.65, 1.15,
                 "6A. Evaluasi Akurasi & Laporan BAB IV",
                 "• Uji akurasi terhadap sampel terverifikasi\n• Uji banding dengan vs tanpa info teknis\n• Ringkasan statistik isi Data Warehouse",
                 bg=C_GRAY_BG, bd=C_NAVY, ukuran_judul=9.1, ukuran_isi=8.0)
    gambar_kotak(ax, 5.6, 0.25, 4.65, 1.15,
                 "6B. Penyajian & Simulasi Aplikasi Web",
                 "• Tampilan ringkasan hasil klasifikasi\n• Fitur simulasi pengecekan 1 URL langsung\n• Ekspor data ringkas untuk hosting web",
                 bg=C_AMBER_BG, bd=C_AMBER_BD, ukuran_judul=9.1, ukuran_isi=8.0)

    panah(ax, 5.3, 7.08, 5.3, 6.72)
    panah(ax, 5.3, 5.83, 5.3, 5.47)
    panah(ax, 5.3, 4.48, 5.3, 4.12)
    panah(ax, 5.3, 3.18, 5.3, 2.82)
    panah(ax, 4.2, 1.88, 2.7, 1.42)
    panah(ax, 6.4, 1.88, 7.9, 1.42)

    out = DIR_GAMBAR / "gambar_3_5_flowchart_modelling_hasil.png"
    fig.savefig(out, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)
    return out


def main() -> None:
    # Hapus nama gambar lama agar folder gambar tetap bersih tanpa duplikat
    lama = DIR_GAMBAR / "gambar_3_1_arsitektur_sistem.png"
    if lama.exists():
        lama.unlink()
    lama2 = DIR_GAMBAR / "gambar_3_2_flowchart_collecting.png"
    if lama2.exists():
        lama2.unlink()
    lama3 = DIR_GAMBAR / "gambar_3_3_flowchart_warehouse.png"
    if lama3.exists():
        lama3.unlink()
    lama4 = DIR_GAMBAR / "gambar_3_4_flowchart_modelling_hasil.png"
    if lama4.exists():
        lama4.unlink()

    hasil = [
        buat_gambar_3_1_formal(),
        buat_gambar_3_2_arsitektur(),
        buat_gambar_3_3_collecting(),
        buat_gambar_3_4_warehouse(),
        buat_gambar_3_5_modelling(),
    ]
    for p in hasil:
        print(f"Berhasil membuat diagram: {p}")


if __name__ == "__main__":
    main()
