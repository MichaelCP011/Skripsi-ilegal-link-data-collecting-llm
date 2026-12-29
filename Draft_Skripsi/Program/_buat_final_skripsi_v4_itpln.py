r"""
Kompiler Lengkap Skripsi Resmi Standar ITPLN 2025 — VERSI 4 (PD-A03-2-003-03):
Judul (13 kata): Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web

Peningkatan Versi 4 sesuai seluruh 17 poin revisi Dr. Efy Yosrita:
1. Kata Kunci & Keywords pada Abstrak dibuat rata kanan-kiri (JUSTIFY).
2. Daftar Tabel, Daftar Gambar, dan Daftar Lampiran menggunakan <w:hyperlink w:anchor="...">
   sehingga seluruh baris dapat diklik langsung menuju halaman tujuan di Word & PDF.
3. Kolom Simbol pada Daftar Notasi diseragamkan rata tengah (CENTER).
4. Perataan seluruh isi tabel diseragamkan dengan headernya (kolom pendek/angka/centang/kode =
   CENTER untuk header & isi; kolom teks panjang = LEFT/JUSTIFY untuk header & isi).
5. Lampiran A-E lengkap termasuk LAMPIRAN E: Formulasi dan Contoh Perhitungan Langkah demi Langkah
   (SHA-256, TF-IDF, Cosine Similarity, MiniBatch K-Means, Self-Attention & Softmax LLM,
   Silhouette Score, dan Uji McNemar dari data aktual v4).
6. Seluruh berkas versi-1, versi-2, dan versi-3 tetap dipertahankan utuh.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_ROOT = DIR_DRAFT.parent
DIR_FINAL = DIR_DRAFT / "FINAL"
DIR_FINAL.mkdir(parents=True, exist_ok=True)

if str(DIR_PROGRAM) not in sys.path:
    sys.path.insert(0, str(DIR_PROGRAM))
if str(DIR_ROOT / "3_Modelling") not in sys.path:
    sys.path.insert(0, str(DIR_ROOT / "3_Modelling"))

import _buat_final_skripsi_itpln as base_mod  # noqa: E402
from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    INLINE_MATH_MAP,
    OMML_EQUATIONS,
    konfig_gaya_itpln_2025,
    set_cell_border_horizontal,
    set_cell_margins,
    set_cell_shading,
    set_itpln_3line_table_borders,
    tambah_nomor_halaman_tengah_bawah,
    tambah_teks_inline,
    tambah_toc_halaman_awal,
)
from _buat_final_skripsi_v3_itpln import bangun_persamaan_omml_v3  # noqa: E402

# Aktifkan 14 persamaan OMML v3/v4 (3.1)-(3.14)
OMML_EQUATIONS.clear()
OMML_EQUATIONS.update(bangun_persamaan_omml_v3())

# Lengkapi seluruh inline math tokens untuk v4 (0 raw LaTeX!)
INLINE_MATH_MAP.update({
    r"+1": [("+1", False, False, False, False)],
    r"-1": [("−1", False, False, False, False)],
    r"-\infty": [("−∞", False, False, False, False)],
    r"0{,}00": [("0,00", False, False, False, False)],
    r"1{,}00": [("1,00", False, False, False, False)],
    r"2 \times 2": [("2 × 2", False, False, False, False)],
    r"\ge 2": [("≥ 2", False, False, False, False)],
    r"E(X)": [("E(X)", False, True, False, False)],
    r"H^{(0)}": [("H", False, True, False, False), ("(0)", False, False, False, True)],
    r"K": [("K", False, True, False, False)],
    r"K_t": [("K", False, True, False, False), ("t", False, True, True, False)],
    r"L": [("L", False, True, False, False)],
    r"L_2 = 1": [("L", False, True, False, False), ("2", False, False, True, False), (" = 1", False, False, False, False)],
    r"M": [("M", False, True, False, False)],
    r"M^{(1)}, \dots, M^{(N_b)}": [
        ("M", False, True, False, False), ("(1)", False, False, False, True),
        (", …, ", False, False, False, False),
        ("M", False, True, False, False), ("(Nb)", False, True, False, True),
    ],
    r"N": [("N", False, True, False, False)],
    r"N = 300": [("N", False, True, False, False), (" = 300", False, False, False, False)],
    r"N = 29.883": [("N", False, True, False, False), (" = 29.883", False, False, False, False)],
    r"P": [("P", False, True, False, False)],
    r"Q": [("Q", False, True, False, False)],
    r"V": [("V", False, True, False, False)],
    r"W_0": [("W", False, True, False, False), ("0", False, False, True, False)],
    r"W_{15}": [("W", False, True, False, False), ("15", False, False, True, False)],
    r"W_t = \sigma_1(W_{t-2}) + W_{t-7} + \sigma_0(W_{t-15}) + W_{t-16} \pmod{2^{32}}": [
        ("W", False, True, False, False), ("t", False, True, True, False), (" = σ", False, False, False, False),
        ("1", False, False, True, False), ("(W", False, True, False, False), ("t−2", False, True, True, False),
        (") + W", False, True, False, False), ("t−7", False, True, True, False), (" + σ", False, False, False, False),
        ("0", False, False, True, False), ("(W", False, True, False, False), ("t−15", False, True, True, False),
        (") + W", False, True, False, False), ("t−16", False, True, True, False), (" (mod 2", False, False, False, False),
        ("32", False, False, False, True), (")", False, False, False, False),
    ],
    r"H_0^{(0)}": [("H", False, True, False, False), ("0", False, False, True, False), ("(0)", False, False, False, True)],
    r"H_7^{(0)}": [("H", False, True, False, False), ("7", False, False, True, False), ("(0)", False, False, False, True)],
    r"H_0 \parallel H_1 \parallel \dots \parallel H_7": [
        ("H", False, True, False, False), ("0", False, False, True, False), (" ∥ H", False, True, False, False),
        ("1", False, False, True, False), (" ∥ … ∥ H", False, True, False, False), ("7", False, False, True, False),
    ],
    r"\sigma_0": [("σ", False, True, False, False), ("0", False, False, True, False)],
    r"\sigma_1": [("σ", False, True, False, False), ("1", False, False, True, False)],
    r"\text{Ch}(e,f,g)": [("Ch(", False, False, False, False), ("e, f, g", False, True, False, False), (")", False, False, False, False)],
    r"\text{Maj}(a,b,c)": [("Maj(", False, False, False, False), ("a, b, c", False, True, False, False), (")", False, False, False, False)],
    r"\Sigma_0(a)": [("Σ", False, False, False, False), ("0", False, False, True, False), ("(", False, False, False, False), ("a", False, True, False, False), (")", False, False, False, False)],
    r"\Sigma_1(e)": [("Σ", False, False, False, False), ("1", False, False, True, False), ("(", False, False, False, False), ("e", False, True, False, False), (")", False, False, False, False)],
    r"t = 16, \dots, 63": [("t", False, True, False, False), (" = 16, …, 63", False, False, False, False)],
    r"a": [("a", False, True, False, False)],
    r"h": [("h", False, True, False, False)],
    r"T = 0{,}1": [("T", False, True, False, False), (" = 0,1", False, False, False, False)],
    r"X = (x_1, \dots, x_n)": [
        ("X = (x", False, True, False, False), ("1", False, False, True, False),
        (", …, x", False, True, False, False), ("n", False, True, True, False), (")", False, False, False, False),
    ],
    r"\alpha = 0{,}05": [("α", False, True, False, False), (" = 0,05", False, False, False, False)],
    r"\alpha": [("α", False, True, False, False)],
    r"\boldsymbol{\mu}_j": [("μ", True, True, False, False), ("j", False, True, True, False)],
    r"\mathbf{r}_c": [("r", True, False, False, False), ("c", False, True, True, False)],
    r"\mathbf{v}_i": [("v", True, False, False, False), ("i", False, True, True, False)],
    r"\mathbf{x}_i": [("x", True, False, False, False), ("i", False, True, True, False)],
    r"\mathcal{V}": [("V", False, True, False, False)],
    r"\text{df}(w)": [("df(", False, False, False, False), ("w", False, True, False, False), (")", False, False, False, False)],
    r"\text{tf}(w, d)": [("tf(", False, False, False, False), ("w, d", False, True, False, False), (")", False, False, False, False)],
    r"a_i": [("a", False, True, False, False), ("i", False, True, True, False)],
    r"b_i": [("b", False, True, False, False), ("i", False, True, True, False)],
    r"c = 0": [("c", False, True, False, False), (" = 0", False, False, False, False)],
    r"c = 1": [("c", False, True, False, False), (" = 1", False, False, False, False)],
    r"d": [("d", False, True, False, False)],
    r"d_i": [("d", False, True, False, False), ("i", False, True, True, False)],
    r"d_{ij}": [("d", False, True, False, False), ("ij", False, True, True, False)],
    r"i": [("i", False, True, False, False)],
    r"j_i": [("j", False, True, False, False), ("i", False, True, True, False)],
    r"k": [("k", False, True, False, False)],
    r"k = 2": [("k", False, True, False, False), (" = 2", False, False, False, False)],
    r"l": [("l", False, True, False, False)],
    r"n": [("n", False, True, False, False)],
    r"s_i": [("s", False, True, False, False), ("i", False, True, True, False)],
    r"t": [("t", False, True, False, False)],
    r"t_i": [("t", False, True, False, False), ("i", False, True, True, False)],
    r"w": [("w", False, True, False, False)],
    r"z_{t,v}": [("z", False, True, False, False), ("t,v", False, True, True, False)],
    r"n_{10}": [("n", False, True, False, False), ("10", False, False, True, False)],
    r"n_{01}": [("n", False, True, False, False), ("01", False, False, True, False)],
    r"\chi^2": [("χ", False, True, False, False), ("2", False, False, False, True)],
    r"p < 0{,}001": [("p", False, True, False, False), (" < 0,001", False, False, False, False)],
    r"p < 0{,}00001": [("p", False, True, False, False), (" < 0,00001", False, False, False, False)],
    r"p < 0{,}0001": [("p", False, True, False, False), (" < 0,0001", False, False, False, False)],
    r"p < 0{,}05": [("p", False, True, False, False), (" < 0,05", False, False, False, False)],
    r"d_k = 4": [("d", False, True, False, False), ("k", False, True, True, False), (" = 4", False, False, False, False)],
    r"p \le 0{,}00004": [("p", False, True, False, False), (" ≤ 0,00004", False, False, False, False)],
    r"p = 0{,}00245": [("p", False, True, False, False), (" = 0,00245", False, False, False, False)],
    r"p = 0{,}07255": [("p", False, True, False, False), (" = 0,07255", False, False, False, False)],
    r"p \le 0{,}00012": [("p", False, True, False, False), (" ≤ 0,00012", False, False, False, False)],
    r"p \le 0{,}0001": [("p", False, True, False, False), (" ≤ 0,0001", False, False, False, False)],
    r"p \le 0{,}0002": [("p", False, True, False, False), (" ≤ 0,0002", False, False, False, False)],
    r"H^{(0)}, H^{(l)}": [
        ("H", False, True, False, False), ("(0)", False, False, False, True),
        (", ", False, False, False, False),
        ("H", False, True, False, False), ("(l)", False, True, False, True),
    ],
    r"Q, K, V": [("Q, K, V", False, True, False, False)],
    r"\tilde{z}_{t,v}, T": [
        ("z̃", False, True, False, False), ("t,v", False, True, True, False),
        (", T", False, True, False, False),
    ],
    r"\mathbf{v}_i, \mathbf{r}_c": [
        ("v", True, False, False, False), ("i", False, True, True, False), (", ", False, False, False, False),
        ("r", True, False, False, False), ("c", False, True, True, False),
    ],
    r"S, \text{DBI}, \text{ARI}": [("S", False, True, False, False), (", DBI, ARI", False, False, False, False)],
    r"TP, FP, FN, TN": [("TP, FP, FN, TN", False, False, False, False)],
    r"n_{10}, n_{01}, \alpha": [
        ("n", False, True, False, False), ("10", False, False, True, False), (", ", False, False, False, False),
        ("n", False, True, False, False), ("01", False, False, True, False), (", α", False, True, False, False),
    ],
})

# ==============================================================================
# UPGRADE 1 (POIN #3): DAFTAR TABEL / GAMBAR / LAMPIRAN BER-HYPERLINK AKTIF!
# ==============================================================================
def tambah_daftar_hyperlink_v4(
    doc: Document,
    judul: str,
    item_list: list[tuple[str, str]],
    page_break_after: bool = True,
) -> None:
    """Membuat Daftar Tabel / Gambar / Lampiran dengan <w:hyperlink w:anchor='...'> agar klik langsung ke halaman tujuan."""
    p_j = doc.add_paragraph()
    p_j.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_j.paragraph_format.space_before = Pt(0)
    p_j.paragraph_format.space_after = Pt(16)
    p_j.paragraph_format.line_spacing = 1.15
    r = p_j.add_run(judul)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True

    for bm_name, teks_label in item_list:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

        # Render teks sementara ke paragraf lalu pindahkan seluruh run-nya ke dalam <w:hyperlink w:anchor=bm_name>
        tambah_teks_inline(p, teks_label, font_size=11.0, default_bold=False)
        r_tab = p.add_run("\t")
        r_tab.font.name = "Times New Roman"
        r_tab.font.size = Pt(11.0)

        run_pg = p.add_run()
        run_pg.font.name = "Times New Roman"
        run_pg.font.size = Pt(11.0)
        for tag_el, attrs in (
            ("fldChar", {"fldCharType": "begin", "dirty": "true"}),
            ("instrText", {"_text": f" PAGEREF {bm_name} \\h "}),
            ("fldChar", {"fldCharType": "separate"}),
            ("t", {"_text": "1"}),
            ("fldChar", {"fldCharType": "end"}),
        ):
            node = OxmlElement(f"w:{tag_el}")
            for k, v in attrs.items():
                if k == "_text":
                    node.set(qn("xml:space"), "preserve")
                    node.text = v
                else:
                    node.set(qn(f"w:{k}"), v)
            run_pg._r.append(node)

        # Bungkus seluruh <w:r> di paragraf p ke dalam satu <w:hyperlink w:anchor="bm_name" w:history="1">
        hlink = OxmlElement("w:hyperlink")
        hlink.set(qn("w:anchor"), bm_name)
        hlink.set(qn("w:history"), "1")
        runs_to_move = [child for child in list(p._p) if child.tag == qn("w:r")]
        for r_el in runs_to_move:
            p._p.remove(r_el)
            # Pastikan warna tetap hitam akademik tanpa garis bawah biru
            rPr = r_el.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                r_el.insert(0, rPr)
            if rPr.find(qn("w:color")) is None:
                c_el = OxmlElement("w:color")
                c_el.set(qn("w:val"), "000000")
                rPr.append(c_el)
            if rPr.find(qn("w:u")) is None:
                u_el = OxmlElement("w:u")
                u_el.set(qn("w:val"), "none")
                rPr.append(u_el)
            hlink.append(r_el)
        p._p.append(hlink)

    if page_break_after:
        doc.add_page_break()


# ==============================================================================
# UPGRADE 2 (POIN #4 & #10): TABEL 3-GARIS DENGAN PERATAAN SERAGAM HEADER & ISI!
# ==============================================================================
# Peta lebar kolom resmi (total 15,0 cm) dan perataan eksplisit per kolom ('C'=Center, 'L'=Left, 'J'=Justify)
TABLE_CONFIG_V4: dict[str, tuple[list[float], float, list[str]]] = {
    "Daftar Simbol": ([3.5, 11.5], 9.5, ["C", "J"]),
    "Tabel 2.1": ([0.7, 2.7, 3.8, 3.6, 4.2], 9.0, ["C", "L", "L", "L", "L"]),
    "Tabel 2.2": ([3.6, 1.5, 1.6, 1.4, 1.5, 1.5, 1.7, 2.2], 8.6, ["L", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 3.1": ([2.2, 4.3, 4.6, 3.9], 9.2, ["C", "L", "L", "L"]),
    "Tabel 3.2": ([0.8, 4.2, 2.0, 8.0], 9.2, ["C", "L", "C", "L"]),
    "Tabel 3.3": ([1.0, 2.0, 5.2, 2.2, 2.5, 2.1], 8.6, ["C", "C", "L", "C", "C", "C"]),
    "Tabel 3.4": ([0.8, 3.2, 4.2, 6.8], 9.4, ["C", "L", "L", "L"]),
    "Tabel 3.5": ([0.8, 3.2, 6.8, 4.2], 9.2, ["C", "L", "L", "L"]),
    "Tabel 3.6": ([0.8, 3.8, 10.4], 9.4, ["C", "L", "L"]),
    "Tabel 4.1": ([0.8, 5.0, 2.1, 7.1], 9.2, ["C", "L", "C", "L"]),
    "Tabel 4.2": ([2.3, 3.0, 6.3, 1.7, 1.7], 8.8, ["C", "L", "L", "C", "C"]),
    "Tabel 4.3": ([3.2, 1.8, 1.8, 1.6, 1.6, 1.8, 1.6, 1.6], 8.4, ["L", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.4": ([3.1, 1.5, 1.5, 1.4, 1.5, 1.6, 1.6, 1.4, 1.4], 8.2, ["L", "C", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.5": ([3.0, 2.4, 2.2, 2.1, 2.4, 2.9], 8.6, ["L", "C", "C", "C", "C", "C"]),
    "Tabel 4.6": ([0.7, 4.9, 1.0, 1.0, 1.5, 1.8, 2.0, 2.1], 8.2, ["C", "L", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.7": ([3.0, 1.7, 1.8, 1.9, 1.9, 1.9, 2.8], 8.2, ["L", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.8": ([2.9, 2.1, 2.2, 2.4, 2.6, 2.8], 8.5, ["L", "C", "C", "C", "C", "C"]),
    "Tabel 4.9": ([2.6, 1.8, 1.1, 1.1, 1.1, 1.1, 1.1, 1.1, 4.0], 7.6, ["L", "C", "C", "C", "C", "C", "C", "C", "L"]),
    "Tabel 4.10": ([1.2, 2.8, 3.2, 2.6, 3.6, 1.6], 8.0, ["C", "L", "L", "L", "L", "C"]),
    "Tabel 4.11": ([2.8, 3.6, 4.3, 4.3], 8.8, ["L", "L", "L", "L"]),
    "Lampiran D": ([0.9, 4.1, 1.5, 1.4, 1.4, 1.4, 1.4, 1.4, 1.5], 7.8, ["C", "L", "C", "C", "C", "C", "C", "C", "C"]),
}


def _to_wd_align(code: str):
    if code == "C":
        return WD_ALIGN_PARAGRAPH.CENTER
    if code == "J":
        return WD_ALIGN_PARAGRAPH.JUSTIFY
    if code == "R":
        return WD_ALIGN_PARAGRAPH.RIGHT
    return WD_ALIGN_PARAGRAPH.LEFT


def tambah_tabel_resmi_v4(
    doc: Document,
    caption: str,
    header: list[str],
    rows: list[list[str]],
    pakai_gaya_daftar: bool,
    bm_counter: list[int] | None = None,
    daftar_tabel_out: list[tuple[str, str]] | None = None,
) -> None:
    tbl_key = " ".join(caption.split()[:2])
    cfg = TABLE_CONFIG_V4.get(tbl_key)
    if cfg and len(cfg[0]) == len(header):
        widths, font_sz, aligns = cfg
    else:
        widths = [round(15.0 / len(header), 2)] * len(header)
        font_sz = 9.0
        # Otomatis tentukan perataan seragam: kolom pendek/angka/simbol -> CENTER, teks panjang -> LEFT
        aligns = []
        for c_idx in range(len(header)):
            max_len = max((len(re.sub(r"[*`]", "", r[c_idx]).strip()) for r in rows if c_idx < len(r)), default=0)
            aligns.append("C" if max_len <= 18 else "L")

    p_cap = doc.add_paragraph(style="CaptionTabel" if pakai_gaya_daftar else "Normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(10)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.first_line_indent = Cm(0)
    p_cap.paragraph_format.keep_with_next = True
    cap_clean = re.sub(r"^(Tabel\s+\d+\.\d+)\s+", r"\1  ", caption.strip().rstrip("."))
    tambah_teks_inline(p_cap, cap_clean, font_size=11.0, default_bold=True)
    if pakai_gaya_daftar and bm_counter is not None and daftar_tabel_out is not None:
        bm_counter[0] += 1
        bm_name = f"bm_tbl_{bm_counter[0]}"
        base_mod.tambah_bookmark_pada_paragraf(p_cap, bm_name, bm_counter[0])
        daftar_tabel_out.append((bm_name, cap_clean))

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    set_itpln_3line_table_borders(table)

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

    # Header: perataan SERAGAM dengan kolom isinya!
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, text in enumerate(header):
        cell = hdr_row.cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "F2F4F7")
        set_cell_border_horizontal(cell, top_sz="12", bottom_sz="8")
        set_cell_margins(cell, top=60, bottom=60, left=45, right=45)
        p = cell.paragraphs[0]
        p.alignment = _to_wd_align(aligns[i]) if aligns[i] != "J" else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        tambah_teks_inline(p, text.strip(), font_size=font_sz, default_bold=True)

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        is_last = r_idx == len(rows) - 1
        is_total = any(k in v for v in row_vals for k in ("**Total**", "Total Keseluruhan"))
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(widths[c_idx])
            semua_pendek = all(al == "C" for al in aligns[1:])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER if semua_pendek else WD_ALIGN_VERTICAL.TOP
            if is_total:
                set_cell_shading(cell, "F8FAFC")
                set_cell_border_horizontal(cell, top_sz="6", bottom_sz="12" if is_last else None)
            elif is_last:
                set_cell_border_horizontal(cell, bottom_sz="12")
            set_cell_margins(cell, top=48, bottom=48, left=45, right=45)
            p = cell.paragraphs[0]
            p.alignment = _to_wd_align(aligns[c_idx])
            p.paragraph_format.line_spacing = 1.14
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            tambah_teks_inline(p, val.strip(), font_size=font_sz, default_bold=False)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)
    p_sp.paragraph_format.line_spacing = 1.0


# Pasang override bersih agar render_blok_markdown_ke_doc memakai tabel v4 seragam!
base_mod.tambah_tabel_resmi = tambah_tabel_resmi_v4

NAMA_VERSI_V4 = "versi-4 29 Desember 2026"

DAFTAR_BAB_V4 = [
    ("BAB I", "BAB I\nPENDAHULUAN", DIR_DRAFT / "BAB I" / "BAB_I_2026-12-29_v4.md"),
    ("BAB II", "BAB II\nTINJAUAN PUSTAKA", DIR_DRAFT / "BAB II" / "BAB_II_2026-12-29_v4.md"),
    ("BAB III", "BAB III\nMETODOLOGI PENELITIAN", DIR_DRAFT / "BAB III" / "BAB_III_2026-12-29_v4.md"),
    ("BAB IV", "BAB IV\nHASIL DAN PEMBAHASAN", DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-29_v4.md"),
    ("BAB V", "BAB V\nPENUTUP", DIR_DRAFT / "BAB V" / "BAB_V_2026-12-29_v4.md"),
]


def gabung_dan_nomor_ulang_v4() -> tuple[list[tuple[str, str, str]], list[str]]:
    global_key_to_id: dict[str, int] = {}
    global_entries: list[str] = []
    hasil_bab: list[tuple[str, str, str]] = []
    pat_cite = re.compile(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?")

    for kode_bab, judul_bab, path_md in DAFTAR_BAB_V4:
        raw = path_md.read_text(encoding="utf-8")
        body, _, refs_part = raw.partition("## DAFTAR PUSTAKA")
        cleaned_lines: list[str] = []
        skip_top = True
        for ln in body.splitlines():
            s = ln.strip()
            if skip_top:
                if not s or s.startswith("# ") or s.startswith(">") or s == "---":
                    continue
                skip_top = False
            cleaned_lines.append(ln)
        body_clean = re.sub(r"\n+---\s*$", "", "\n".join(cleaned_lines).strip()).strip()

        local_refs: dict[int, str] = {}
        for m in re.finditer(r"^\[(\d+)\]\s+(.+)$", refs_part, flags=re.M):
            local_refs[int(m.group(1))] = m.group(2).strip()

        def ganti_sitasi(m: re.Match) -> str:
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            global_ids: list[int] = []
            for local_n in range(a, b + 1):
                entri = local_refs.get(local_n)
                if not entri:
                    raise ValueError(f"Sitasi [{local_n}] di {kode_bab} tidak ditemukan pada Daftar Pustaka!")
                k_kan = base_mod.kunci_kanonikal_pustaka(entri)
                if k_kan not in global_key_to_id:
                    gid = len(global_entries) + 1
                    global_key_to_id[k_kan] = gid
                    global_entries.append(entri)
                else:
                    gid = global_key_to_id[k_kan]
                    if len(entri) > len(global_entries[gid - 1]):
                        global_entries[gid - 1] = entri
                global_ids.append(gid)
            return base_mod.format_daftar_id_ieee(global_ids)

        body_renum = pat_cite.sub(ganti_sitasi, body_clean)
        hasil_bab.append((kode_bab, judul_bab, body_renum))
    return hasil_bab, global_entries


def bangun_bab_mandiri_v4(path_md: Path, judul_bab: str, label_dp: str | None) -> Path:
    raw = path_md.read_text(encoding="utf-8")
    body, _, refs_part = raw.partition("## DAFTAR PUSTAKA")
    cleaned: list[str] = []
    skip_top = True
    for ln in body.splitlines():
        s = ln.strip()
        if skip_top:
            if not s or s.startswith("# ") or s.startswith(">") or s == "---":
                continue
            skip_top = False
        cleaned.append(ln)
    body_clean = re.sub(r"\n+---\s*$", "", "\n".join(cleaned).strip()).strip()

    doc = Document()
    konfig_gaya_itpln_2025(doc)
    tambah_toc_halaman_awal(doc)

    h1 = doc.add_heading(judul_bab, level=1)
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    base_mod.render_blok_markdown_ke_doc(doc, body_clean, base_dir_gambar=path_md.parent, pakai_gaya_daftar=False)

    if label_dp and refs_part.strip():
        entri = [m.group(2).strip() for m in re.finditer(r"^\[(\d+)\]\s+(.+)$", refs_part, flags=re.M)]
        m_cat = re.search(r"^\*\[.+\]\*$", refs_part, flags=re.M)
        base_mod.tambah_daftar_pustaka_ke_doc(doc, label_dp, m_cat.group(0) if m_cat else None, entri)

    path_docx = path_md.with_suffix(".docx")
    doc.save(str(path_docx))
    print(f"Word mandiri v4 tersimpan: {path_docx}")
    return path_docx


def tambah_sampul_v4(doc: Document) -> None:
    def p_c(teks: str, sz: float, bold: bool = True, before: float = 0, after: float = 6, italic: bool = False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(teks)
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)
        r.bold = bold
        r.italic = italic
        return p

    p_c("SKRIPSI", 16, True, before=6, after=26)
    p_c(
        "PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING,\n"
        "DAN COSINE SIMILARITY UNTUK KATEGORISASI\n"
        "TEKS SITUS WEB",
        13.5, True, before=0, after=32,
    )
    p_c("DRAF GABUNGAN LENGKAP (VERSI 4, 29 DESEMBER 2026)", 11, False, before=0, after=42, italic=True)
    p_c("DISUSUN OLEH:", 12, True, before=12, after=8)
    p_c("MICHAEL CHRISTIA PUTRA", 12, True, before=0, after=4)
    p_c("NIM. 202331203", 12, True, before=0, after=48)
    p_c("DOSEN PEMBIMBING:", 12, True, before=0, after=6)
    p_c("Dr. Efy Yosrita, S.Si., M.Kom", 12, False, before=0, after=60)
    p_c(
        "PROGRAM STUDI SARJANA TEKNIK INFORMATIKA\n"
        "FAKULTAS TELEMATIKA ENERGI\n"
        "INSTITUT TEKNOLOGI PLN\n"
        "JAKARTA\n"
        "2026",
        14, True, before=20, after=0,
    )


def _fmt_id(v: float, dec: int = 2) -> str:
    return f"{v:.{dec}f}".replace(".", ",")


def tambah_abstrak_v4(doc: Document, r_v4: dict, skal: dict) -> tuple[str, str]:
    m = r_v4["metode"]
    n_unik = f"{r_v4['n_datamart_unik']:,}".replace(",", ".")
    n_unik_en = f"{r_v4['n_datamart_unik']:,}"

    acc = {k: m[k]["eksternal_300"]["accuracy"] for k in m}
    f1 = {k: m[k]["eksternal_300"]["f1_berisiko"] for k in m}
    w_m3 = skal["skalabilitas"]["M3_tfidf_cosine"][-1]["waktu_detik"]
    w_m4 = skal["skalabilitas"]["M4_sbert_cosine"][-1]["waktu_detik"]
    vram_m5 = m["M5_qwen3_4b"]["efisiensi"]["vram_mib"]
    biaya_m6 = m["M6_gemini31"]["efisiensi"]["biaya_api_usd_29883"]

    abstrak_id = (
        "Pengayaan Data Warehouse dari ratusan ribu teks situs web mentah yang multibahasa dan tidak berlabel merupakan "
        "tantangan penting dalam rekayasa data, karena daftar hitam statis cepat tertinggal sedangkan pembelajaran terawasi "
        "membutuhkan pelabelan manual yang mahal dan rawan bias subjektif. Mengikuti siklus CRISP-DM, penelitian ini "
        "membandingkan secara setara enam metode tanpa data latih berlabel lintas tiga paradigma: Clustering (TF-IDF dan "
        "Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi kelas (TF-IDF dan SBERT), serta "
        "Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud (Gemini 3.1 Flash-Lite) berformat JSON ketat. "
        "Pengumpul data paralel berbahasa Go di VPS Singapura menghimpun 107.830 rekaman mentah yang melalui ETL dan "
        f"deduplikasi SHA-256 pada Star Schema PostgreSQL 16 membentuk Data Mart berisi {n_unik} konten unik. Evaluasi "
        "menggunakan metrik internal unsupervised skala penuh serta Silver Standard objektif 300 situs (Berisiko melawan "
        "Tidak Berisiko) yang merupakan subset Big Data peneliti sendiri terverifikasi Tranco, VirusTotal, dan daftar blokir "
        f"publik. Gemini 3.1 Flash-Lite meraih Accuracy tertinggi {_fmt_id(acc['M6_gemini31'])}% (F1 {_fmt_id(f1['M6_gemini31'])}%), "
        f"diikuti Ollama Qwen3 4B lokal {_fmt_id(acc['M5_qwen3_4b'])}% (VRAM {vram_m5} MiB, biaya API nol), TF-IDF Cosine "
        f"{_fmt_id(acc['M3_tfidf_cosine'])}% ({_fmt_id(w_m3)} detik), SBERT K-Means {_fmt_id(acc['M2_sbert_kmeans'])}%, SBERT "
        f"Cosine {_fmt_id(acc['M4_sbert_cosine'])}% ({_fmt_id(w_m4)} detik), dan TF-IDF K-Means {_fmt_id(acc['M1_tfidf_kmeans'])}%, "
        f"dengan portal web Next.js lulus 100% uji Black-Box dan proyeksi biaya penuh cloud USD {_fmt_id(biaya_m6)}."
    )
    kata_kunci_id = "Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model."

    abstract_en = (
        "Enriching a Data Warehouse from hundreds of thousands of raw, multilingual, and unlabeled website texts poses a key "
        "data engineering challenge, as static blacklists degrade rapidly while supervised learning requires costly manual "
        "labeling prone to subjective bias. Following the CRISP-DM lifecycle, this study conducts a fair comparison of six "
        "zero-training methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT with MiniBatch K-Means), "
        "class-description Cosine Similarity (TF-IDF and SBERT), and structured-JSON Large Language Models running locally "
        "(Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A concurrent Go crawler on a Singapore VPS "
        "collected 107,830 raw records, transformed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Star Schema "
        f"into a Data Mart of {n_unik_en} unique pages. Evaluation combined full-scale unsupervised metrics with an audited "
        "300-site objective Silver Standard (Risky vs Non-Risky) sampled strictly from the crawled Data Mart and verified via "
        f"Tranco, VirusTotal, and public blocklists. Gemini 3.1 Flash-Lite achieves {acc['M6_gemini31']:.2f}% accuracy "
        f"(F1 {f1['M6_gemini31']:.2f}%), followed by local Ollama Qwen3 4B at {acc['M5_qwen3_4b']:.2f}% ({vram_m5} MiB VRAM, "
        f"zero API cost), TF-IDF Cosine at {acc['M3_tfidf_cosine']:.2f}% ({w_m3:.2f}s), SBERT K-Means at "
        f"{acc['M2_sbert_kmeans']:.2f}%, SBERT Cosine at {acc['M4_sbert_cosine']:.2f}% ({w_m4:.2f}s), and TF-IDF K-Means at "
        f"{acc['M1_tfidf_kmeans']:.2f}%, alongside a Next.js portal passing all 8 Black-Box tests and an estimated USD {biaya_m6:.2f} cloud cost."
    )
    keywords_en = "Clustering, Cosine Similarity, Data Warehouse, Large Language Model, Text Categorization."

    def blok_abs(judul: str, isi: str, lbl_kw: str, kw: str, italic_body: bool = False):
        pj = doc.add_paragraph()
        pj.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pj.paragraph_format.space_before = Pt(4)
        pj.paragraph_format.space_after = Pt(8)
        pj.paragraph_format.line_spacing = 1.0
        r = pj.add_run(judul)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.bold = True

        pb = doc.add_paragraph()
        pb.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pb.paragraph_format.line_spacing = 1.0
        pb.paragraph_format.space_before = Pt(0)
        pb.paragraph_format.space_after = Pt(6)
        pb.paragraph_format.first_line_indent = Cm(0)
        rb = pb.add_run(isi)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(10.5)
        rb.italic = italic_body

        # REVISI POIN #1: Keyword dan Kata Kunci dibuat JUSTIFY!
        pk = doc.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pk.paragraph_format.line_spacing = 1.0
        pk.paragraph_format.space_before = Pt(0)
        pk.paragraph_format.space_after = Pt(14)
        pk.paragraph_format.first_line_indent = Cm(0)
        rk1 = pk.add_run(lbl_kw + ": ")
        rk1.font.name = "Times New Roman"
        rk1.font.size = Pt(10.5)
        rk1.bold = True
        rk1.italic = italic_body
        rk2 = pk.add_run(kw)
        rk2.font.name = "Times New Roman"
        rk2.font.size = Pt(10.5)
        rk2.italic = italic_body

    blok_abs("ABSTRAK", abstrak_id, "Kata Kunci", kata_kunci_id, italic_body=False)
    blok_abs("ABSTRACT", abstract_en, "Keywords", keywords_en, italic_body=True)
    doc.add_page_break()
    return f"{abstrak_id}\n\n**Kata Kunci:** {kata_kunci_id}", f"{abstract_en}\n\n**Keywords:** {keywords_en}"


def tambah_daftar_notasi_v4(doc: Document) -> None:
    pj = doc.add_paragraph()
    pj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pj.paragraph_format.space_before = Pt(0)
    pj.paragraph_format.space_after = Pt(14)
    pj.paragraph_format.line_spacing = 1.15
    r = pj.add_run("DAFTAR NOTASI")
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True

    notasi_rows = [
        ["$h_i$", "Sidik jari kriptografis SHA-256 (256 bit / 64 karakter heksadesimal) konten situs ke-$i$."],
        ["$\\text{tf}(w, d)$", "Frekuensi kemunculan istilah $w$ pada dokumen $d$ untuk pembobotan TF-IDF."],
        ["$\\text{df}(w)$", "Jumlah dokumen dalam korpus yang memuat istilah $w$."],
        ["$\\mathbf{v}_i, \\mathbf{r}_c$", "Vektor representasi dokumen situs ke-$i$ dan vektor teks deskripsi kelas referensi ke-$c$."],
        ["$\\boldsymbol{\\mu}_j$", "Titik pusat kelompok (*centroid*) ke-$j$ pada algoritma *MiniBatch K-Means* ($k = 2$)."],
        ["$H^{(0)}, H^{(l)}$", "Matriks representasi vektor token pada lapisan awal dan lapisan Transformer ke-$l$."],
        ["$Q, K, V$", "Matriks proyeksi *Query*, *Key*, dan *Value* pada mekanisme *Causal Self-Attention*."],
        ["$\\tilde{z}_{t,v}, T$", "*Logit* termasking skema JSON pada langkah ke-$t$ dan parameter *temperature* ($T = 0{,}1$)."],
        ["$S, \\text{DBI}, \\text{ARI}$", "Metrik evaluasi struktur kelompok (*Silhouette Score*, *Davies-Bouldin Index*, dan *Adjusted Rand Index*)."],
        ["$TP, FP, FN, TN$", "Jumlah prediksi benar positif, salah positif, salah negatif, dan benar negatif pada 2 kelas risiko."],
        ["$n_{10}, n_{01}, \\alpha$", "Pasangan diskordan pada uji *McNemar* dan taraf signifikansi koreksi *Holm-Bonferroni* ($\\alpha = 0{,}05$)."],
    ]
    # REVISI POIN #4: Daftar Simbol otomatis memakai perataan ["C", "J"]!
    tambah_tabel_resmi_v4(doc, "Daftar Simbol dan Notasi Matematis", ["Simbol", "Keterangan"], notasi_rows, pakai_gaya_daftar=False)
    doc.add_page_break()


def tambah_lampiran_v4(doc: Document, bm_counter: list[int], daftar_lampiran_bm: list[tuple[str, str]], r_v4: dict) -> str:
    from benchmark_skalabilitas_v3 import DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO
    from evaluasi_komparasi_v3 import INSTRUKSI_LLM_2KELAS, OLLAMA_SCHEMA_2KELAS
    from klasifikasi_llm import buat_koneksi_db

    md_lamp: list[str] = ["# LAMPIRAN\n"]

    def judul_lamp(bm_name: str, judul: str):
        h = doc.add_heading(judul, level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.page_break_before = True
        bm_counter[0] += 1
        base_mod.tambah_bookmark_pada_paragraf(h, bm_name, bm_counter[0])
        daftar_lampiran_bm.append((bm_name, judul))
        md_lamp.append(f"## {judul}\n")

    def tulis_kode(teks: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(8)
        r = p.add_run(teks.strip())
        r.font.name = "Courier New"
        r.font.size = Pt(8.2)
        md_lamp.append("```text\n" + teks.strip() + "\n```\n")

    def tulis_p(teks: str, bold_head: str | None = None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.32
        p.paragraph_format.first_line_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(5)
        if bold_head:
            rb = p.add_run(bold_head + " ")
            rb.font.name = "Times New Roman"
            rb.font.size = Pt(11.0)
            rb.bold = True
        tambah_teks_inline(p, teks, font_size=11.0)
        md_lamp.append((f"**{bold_head}** " if bold_head else "") + teks + "\n")

    # LAMPIRAN A
    judul_lamp("bm_lamp_a", "LAMPIRAN A: PROTOKOL SILVER STANDARD V4 DARI BIG DATA")
    tulis_p(
        "Seluruh 300 situs uji (`silver_standard_v4`) dan 100 situs *development* terpisah (`dev_100`) merupakan "
        "*subset* murni dari 29.883 konten unik Big Data peneliti sendiri (`mart_situs_siap_model`, `seed = 42`, "
        "`jumlah_kata >= 40`) tanpa menambahkan satu pun URL dari luar korpus."
    )
    tulis_p(
        "Aturan konsensus objektif pihak ketiga (0% intervensi prediksi LLM): (1) Kelas Tidak Berisiko (150 situs) berasal "
        "dari `tranco_top1m`/`daftar_aman_id` yang tidak tercatat di tabel ancaman, lolos pemeriksaan penuh VirusTotal "
        "(`malicious = 0`, `suspicious = 0`, bebas tag kategori berisiko), serta bebas dari 7 daftar blokir publik "
        "(HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, BlocklistProject Gambling/Piracy/Fraud/Abuse); (2) Kelas Berisiko "
        "(150 situs terstratifikasi) dari OpenPhish/Phishing.Database/HaGeZi TIF (`vt_malicious >= 2`), HaGeZi Gambling "
        "(`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag judi VT), dan BlocklistProject Piracy (`vt_malicious >= 1` "
        "atau `vt_suspicious >= 1` atau tag bajakan VT)."
    )

    # LAMPIRAN B
    judul_lamp("bm_lamp_b", "LAMPIRAN B: TEKS DESKRIPSI KELAS DAN SYSTEM PROMPT LLM")
    tulis_p("1. Deskripsi Referensi Kelas Berisiko (identik untuk `M3` dan `M4`):")
    tulis_kode(DESKRIPSI_BERISIKO)
    tulis_p("2. Deskripsi Referensi Kelas Tidak Berisiko (identik untuk `M3` dan `M4`):")
    tulis_kode(DESKRIPSI_TIDAK_BERISIKO)
    tulis_p("3. Instruksi Sistem Dua Kelas (identik untuk `M5` dan `M6`):")
    tulis_kode(INSTRUKSI_LLM_2KELAS)

    # LAMPIRAN C
    judul_lamp("bm_lamp_c", "LAMPIRAN C: SKEMA STRUCTURED JSON OUTPUT LLM")
    tulis_p("Skema JSON ketat untuk Ollama (`M5`) dan Pydantic Gemini (`M6`):")
    tulis_kode(json.dumps(OLLAMA_SCHEMA_2KELAS, ensure_ascii=False, indent=2))

    # LAMPIRAN D
    judul_lamp("bm_lamp_d", "LAMPIRAN D: CONTOH 25 SAMPEL PREDIKSI ENAM METODE")
    tulis_p(
        "Cuplikan 25 situs uji pertama (ter-*defang*) langsung dari tabel PostgreSQL `hasil_komparasi_v4` untuk "
        "menunjukkan perbandingan keputusan `M1` hingga `M6` secara transparan."
    )
    rows_d = []
    try:
        with buat_koneksi_db() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT urutan_uji, domain, label_silver,
                       pred_m1_tfidf_kmeans, pred_m2_sbert_kmeans, pred_m3_tfidf_cosine,
                       pred_m4_sbert_cosine, pred_m5_qwen3_4b, pred_m6_gemini31
                FROM hasil_komparasi_v4
                ORDER BY urutan_uji
                LIMIT 25
            """)
            def singkat(v: str) -> str:
                return "Risiko" if v == "Berisiko" else "Aman"

            for r in cur.fetchall():
                dom_s = r[1].replace(".", "[.]")
                if len(dom_s) > 25:
                    dom_s = dom_s[:23] + ".."
                rows_d.append([
                    f"#{r[0]}", dom_s, singkat(r[2]),
                    singkat(r[3]), singkat(r[4]), singkat(r[5]),
                    singkat(r[6]), singkat(r[7]), singkat(r[8]),
                ])
    except Exception:
        rows_d = []

    if rows_d:
        tambah_tabel_resmi_v4(
            doc,
            "Lampiran D  Contoh 25 Sampel Prediksi Enam Metode (Risiko = Berisiko, Aman = Tidak Berisiko)",
            ["#Uji", "Domain (Defanged)", "Silver", "M1", "M2", "M3", "M4", "M5", "M6"],
            rows_d,
            pakai_gaya_daftar=False,
        )
        md_lamp.append("| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |\n| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |\n")
        for rw in rows_d:
            md_lamp.append("| " + " | ".join(rw) + " |\n")

    # LAMPIRAN E (REVISI POIN #17!): FORMULASI & CONTOH PERHITUNGAN LANGKAH DEMI LANGKAH!
    judul_lamp("bm_lamp_e", "LAMPIRAN E: CONTOH PERHITUNGAN LANGKAH DEMI LANGKAH")
    tulis_p(
        "Lampiran ini menyajikan contoh perhitungan numerik langkah demi langkah bagi setiap komponen matematis utama "
        "dalam penelitian agar asal-usul keluaran dapat diverifikasi secara manual pada saat sidang."
    )

    # E.1 SHA-256
    contoh_str = "domain registration expired | mainreg | renew your domain"
    b_str = contoh_str.encode("utf-8")
    h_hex = hashlib.sha256(b_str).hexdigest()
    tulis_p(
        "Misalkan dua domain mirror berbeda (`1k-dailyprofit-pro[.]com` dan `ai-aktienhandel[.]com`) setelah dinormalisasi "
        f"menghasilkan string teks identik sepanjang {len(b_str)} byte ({len(b_str)*8} bit): `\"{contoh_str}\"`. "
        "Langkah perhitungan sesuai NIST FIPS PUB 180-4:",
        bold_head="E.1 Perhitungan Sidik Jari Deduplikasi SHA-256:",
    )
    tulis_kode(
        f"1. Masukan ternormalisasi (UTF-8): \"{contoh_str}\" ({len(b_str)} byte = {len(b_str)*8} bit)\n"
        f"2. Padding 512-bit: 456 bit pesan + 1 bit '1' + 55 bit nol (tidak cukup 64 bit panjang)\n"
        f"   -> diperluas menjadi 2 blok x 512 bit (1.024 bit), dengan 64 bit terakhir = 0x00000000000001c8 (456).\n"
        f"3. Message Schedule: 16 kata awal W0..W15 (32-bit) diperluas ke W16..W63 memakai rotasi bit sigma0 & sigma1.\n"
        f"4. Kompresi 64 putaran: perbarui register a..h memakai Ch(e,f,g), Maj(a,b,c), Sigma0(a), Sigma1(e), dan Kt.\n"
        f"5. Hasil Digest 256-bit (64 karakter hex): {h_hex}\n"
        f"-> Karena kedua domain menghasilkan digest persis sama, entri kedua otomatis ditandai duplikat di dim_konten."
    )

    # E.2 TF-IDF & Cosine Similarity (M3)
    # Mini-korpus N=100: term 'slot'(df=10), 'bonus'(df=15), 'berita'(df=40), 'resmi'(df=50)
    idf_slot = math.log((1 + 100) / (1 + 10))
    idf_bonus = math.log((1 + 100) / (1 + 15))
    idf_berita = math.log((1 + 100) / (1 + 40))
    idf_resmi = math.log((1 + 100) / (1 + 50))
    # Dokumen situs d: slot=2, bonus=1, berita=0, resmi=0
    v_slot = (1 + math.log(2)) * idf_slot
    v_bonus = (1 + math.log(1)) * idf_bonus
    norm_v = math.sqrt(v_slot**2 + v_bonus**2)
    vn_slot, vn_bonus = v_slot / norm_v, v_bonus / norm_v
    # Deskripsi Berisiko r1: slot=1, bonus=1 -> norm
    r1_s, r1_b = idf_slot, idf_bonus
    norm_r1 = math.sqrt(r1_s**2 + r1_b**2)
    cos_r1 = vn_slot * (r1_s / norm_r1) + vn_bonus * (r1_b / norm_r1)
    # Deskripsi Tidak Berisiko r0: berita=1, resmi=1 -> dot=0
    tulis_p(
        "Misalkan korpus berukuran N = 100 dokumen memiliki empat kosakata kunci (`slot`, `bonus`, `berita`, `resmi`) "
        "dengan frekuensi dokumen df masing-masing 10, 15, 40, dan 50. Sebuah situs judi memuat kata `slot` 2 kali "
        "dan `bonus` 1 kali:",
        bold_head="E.2 Perhitungan TF-IDF Sublinear dan Cosine Similarity (M3):",
    )
    tulis_kode(
        f"1. Bobot IDF: idf(slot) = ln(101/11) = {idf_slot:.4f};  idf(bonus) = ln(101/16) = {idf_bonus:.4f}\n"
        f"2. Bobot TF-IDF dokumen v: w_slot = (1 + ln 2) * {idf_slot:.4f} = {v_slot:.4f};\n"
        f"                           w_bonus = (1 + ln 1) * {idf_bonus:.4f} = {v_bonus:.4f}\n"
        f"3. Normalisasi L2: ||v||_2 = sqrt({v_slot:.4f}^2 + {v_bonus:.4f}^2) = {norm_v:.4f}\n"
        f"   Vektor satuan v = [{vn_slot:.4f}, {vn_bonus:.4f}, 0, 0]\n"
        f"4. Vektor deskripsi Berisiko r1 = [{r1_s/norm_r1:.4f}, {r1_b/norm_r1:.4f}, 0, 0]; Tidak Berisiko r0 = [0, 0, 0.781, 0.625]\n"
        f"5. Skor Cosine: cos(v, r1) = ({vn_slot:.4f}*{r1_s/norm_r1:.4f}) + ({vn_bonus:.4f}*{r1_b/norm_r1:.4f}) = {cos_r1:.4f}\n"
        f"                cos(v, r0) = 0.0000\n"
        f"6. Keputusan: argmax({cos_r1:.4f}, 0.0000) -> Berisiko (pada M4, proses sama tetapi v dan r adalah vektor SBERT 384-d)."
    )

    # E.3 MiniBatch K-Means (M1/M2)
    tulis_p(
        "Pada ruang vektor (TF-IDF untuk `M1` atau SBERT 384-d untuk `M2`), setiap dokumen ditetapkan ke pusat kelompok "
        "(*centroid*) terdekat berdasarkan jarak kuadrat Euclidean, lalu nama *cluster* ditentukan lewat `dev_100`:",
        bold_head="E.3 Penetapan Kelompok MiniBatch K-Means (M1 & M2):",
    )
    m2_map = r_v4["metode"]["M2_sbert_kmeans"]["catatan_tambahan"]
    c_ber = m2_map["cluster_dipetakan_berisiko"]
    p_ber_c = _fmt_id(m2_map["prop_c1"] if c_ber == 1 else m2_map["prop_c0"])
    p_amn_c = _fmt_id(m2_map["prop_c0"] if c_ber == 1 else m2_map["prop_c1"])
    tulis_kode(
        "Misalkan proyeksi vektor situs x = [0.80, 0.60], centroid mu_0 = [0.10, 0.99], dan mu_1 = [0.75, 0.65]:\n"
        "1. Jarak kuadrat ke Cluster 0: ||x - mu_0||^2 = (0.80 - 0.10)^2 + (0.60 - 0.99)^2 = 0.4900 + 0.1521 = 0.6421\n"
        "2. Jarak kuadrat ke Cluster 1: ||x - mu_1||^2 = (0.80 - 0.75)^2 + (0.60 - 0.65)^2 = 0.0025 + 0.0025 = 0.0050\n"
        "3. Karena 0.0050 < 0.6421, dokumen masuk ke Cluster 1.\n"
        f"4. Pemetaan label via dev_100 (disjoint): pada M2, {p_ber_c}% anggota Cluster {c_ber} di dev_100 adalah Berisiko\n"
        f"   (dibanding {p_amn_c}% di Cluster {1 - c_ber}) -> maka Cluster {c_ber} dipetakan menjadi kelas 'Berisiko'."
    )

    # E.4 Self-Attention & Constrained Softmax LLM (M5/M6)
    tulis_p(
        "Ilustrasi numerik ringkas dua token (`slot`, `deposit`) dengan dimensi *key* $d_k = 4$ (akar kuadratnya 2) "
        "memperlihatkan bagaimana *Self-Attention* dan *Constrained Decoding* ($T = 0{,}1$) menghasilkan JSON ketat:",
        bold_head="E.4 Mekanisme Self-Attention dan Constrained JSON Softmax (M5 & M6):",
    )
    e42 = math.exp(4.2 / 0.1)
    e35 = math.exp(3.5 / 0.1)
    p_ber = e42 / (e42 + e35)
    p_tdk = e35 / (e42 + e35)
    tulis_kode(
        "1. Skor Attention mentah Q*K^T / sqrt(4) untuk 2 token: [[1.2, 0.8], [0.9, 1.4]].\n"
        "2. Terapkan Masker Kausal M (elemen kanan-atas = -inf): [[1.2, -inf], [0.9, 1.4]].\n"
        "3. Softmax tiap baris -> Baris 1: [1.000, 0.000]; Baris 2: [exp(0.9)/(exp(0.9)+exp(1.4)), ...] = [0.3775, 0.6225].\n"
        "   Artinya token ke-2 ('deposit') menggabungkan 37,75% makna 'slot' + 62,25% dirinya sendiri.\n"
        "4. Tahap Decoding JSON (FSM Masking): untuk atribut 'kategori_risiko', hanya 2 nilai enum yang sah.\n"
        "   Misalkan logit mentah: z('Berisiko') = 4,2; z('Tidak Berisiko') = 3,5; z('Mungkin') = 5,0 (melanggar skema).\n"
        "   Setelah FSM masking: z~('Mungkin') = -inf -> probabilitasnya otomatis tepat 0,0000.\n"
        f"5. Softmax berskala T = 0,1: P('Berisiko') = exp(42) / (exp(42) + exp(35)) = {p_ber:.4f} (99,91%);\n"
        f"                             P('Tidak Berisiko') = {p_tdk:.4f} (0,09%) -> Keluaran terpilih: 'Berisiko'."
    )

    # E.5 Silhouette Score & Uji McNemar Aktual dari Data v4!
    mc_m6_m5 = next(u for u in r_v4["uji_mcnemar_holm"] if "M5" in u["pasangan"] and "M6" in u["pasangan"])
    n10 = mc_m6_m5["a_benar_b_salah"]
    n01 = mc_m6_m5["a_salah_b_benar"]
    chi2_v = ((abs(n10 - n01) - 1) ** 2) / max(n10 + n01, 1)
    tulis_p(
        "Berikut verifikasi perhitungan *Silhouette Score* satu titik data serta statistik uji *McNemar* terkoreksi "
        "Edwards langsung menggunakan hasil aktual pasangan `M6` (Gemini 3.1) melawan `M5` (Qwen3 4B) pada Tabel 4.6:",
        bold_head="E.5 Perhitungan Silhouette Score dan Uji McNemar Aktual (M6 vs M5):",
    )
    tulis_kode(
        "1. Silhouette satu dokumen: misal rata-rata jarak intra-klaster a_i = 0,25 dan jarak klaster tetangga b_i = 0,60:\n"
        "   s_i = (b_i - a_i) / max(a_i, b_i) = (0,60 - 0,25) / 0,60 = 0,35 / 0,60 = 0,5833.\n"
        f"2. Uji McNemar Aktual (M6 vs M5 pada N = 300 Silver Standard v4):\n"
        f"   Jumlah M6 benar & M5 salah (n10) = {n10};  Jumlah M6 salah & M5 benar (n01) = {n01}.\n"
        f"   chi^2 = (|n10 - n01| - 1)^2 / (n10 + n01) = (|{n10} - {n01}| - 1)^2 / ({n10} + {n01})\n"
        f"         = ({abs(n10 - n01) - 1})^2 / {n10 + n01} = {(abs(n10 - n01) - 1)**2} / {n10 + n01} = {chi2_v:.4f}\n"
        f"   Nilai p-value binomial eksak = {mc_m6_m5['p_value_exact']:.5f} < ambang Holm ({mc_m6_m5['ambang_holm']}) -> Signifikan."
    )

    return "\n".join(md_lamp)


def bangun_final_v4() -> tuple[Path, Path, int]:
    r_v4 = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v4" / "ringkasan_komparasi_v4.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    hasil_bab, global_entries = gabung_dan_nomor_ulang_v4()

    full_body = "\n".join(b for _, _, b in hasil_bab)
    cites_found = []
    for m in re.finditer(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?", full_body):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        cites_found.extend(range(a, b + 1))
    seen, jumps, mx = [], [], 0
    for c in cites_found:
        if c not in seen:
            seen.append(c)
            if c != mx + 1:
                jumps.append((c, mx + 1))
            if c > mx:
                mx = c
    print(f"Audit Sitasi Terpadu FINAL v4: unik={len(seen)}/{len(global_entries)}, lompat={jumps}")
    assert len(seen) == len(global_entries) and not jumps, f"Sitasi tidak sinkron: {jumps}"

    pra_bm = [100]
    pra_tabel: list[tuple[str, str]] = []
    pra_gambar: list[tuple[str, str]] = []
    for _, _, b_md in hasil_bab:
        b_lines = b_md.splitlines()
        k_idx = 0
        pend_cap = None
        while k_idx < len(b_lines):
            ln_s = b_lines[k_idx].strip()
            if ln_s.startswith("**Tabel "):
                pend_cap = re.sub(r"^\*\*|\*\*$", "", ln_s).strip()
                k_idx += 1
                continue
            if ln_s.startswith("|"):
                while k_idx < len(b_lines) and b_lines[k_idx].strip().startswith("|"):
                    k_idx += 1
                if pend_cap:
                    pra_bm[0] += 1
                    c_cln = re.sub(r"^(Tabel\s+\d+\.\d+)\s+", r"\1  ", pend_cap.rstrip("."))
                    pra_tabel.append((f"bm_tbl_{pra_bm[0]}", c_cln))
                    pend_cap = None
                continue
            m_im = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", ln_s)
            if m_im:
                c_im = m_im.group(1).strip()
                j_idx = k_idx + 1
                while j_idx < len(b_lines) and not b_lines[j_idx].strip():
                    j_idx += 1
                if j_idx < len(b_lines) and b_lines[j_idx].strip().startswith("*Gambar "):
                    c_im = b_lines[j_idx].strip()
                    k_idx = j_idx + 1
                else:
                    k_idx += 1
                pra_bm[0] += 1
                c_cln = re.sub(r"^\*|\*$", "", c_im.strip()).rstrip(".")
                c_cln = re.sub(r"^(Gambar\s+\d+\.\d+)\s+", r"\1  ", c_cln)
                pra_gambar.append((f"bm_gbr_{pra_bm[0]}", c_cln))
                continue
            k_idx += 1

    pra_lampiran = [
        ("bm_lamp_a", "LAMPIRAN A: Protokol Silver Standard v4 dari Big Data"),
        ("bm_lamp_b", "LAMPIRAN B: Teks Deskripsi Kelas dan System Prompt LLM"),
        ("bm_lamp_c", "LAMPIRAN C: Skema Structured JSON Output LLM"),
        ("bm_lamp_d", "LAMPIRAN D: Contoh 25 Sampel Prediksi Enam Metode"),
        ("bm_lamp_e", "LAMPIRAN E: Contoh Perhitungan Langkah demi Langkah"),
    ]

    doc = Document()
    konfig_gaya_itpln_2025(doc)
    base_mod.pastikan_gaya_caption_daftar(doc)

    sec_cover = doc.sections[0]
    sec_cover.different_first_page_header_footer = True
    tambah_sampul_v4(doc)

    sec_awal = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_awal, attr, Cm(val))
    sec_awal.different_first_page_header_footer = False
    sec_awal.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_awal)
    base_mod.atur_format_halaman_section(sec_awal, fmt="lowerRoman", start=1)

    abs_id_md, abs_en_md = tambah_abstrak_v4(doc, r_v4, skal)

    for toc_st in ("TOC 1", "TOC 2", "TOC 3"):
        if toc_st in doc.styles:
            st_t = doc.styles[toc_st]
            st_t.font.name = "Times New Roman"
            st_t.font.size = Pt(10.5)
            st_t.paragraph_format.line_spacing = 1.1
            st_t.paragraph_format.space_before = Pt(2 if toc_st == "TOC 1" else 0)
            st_t.paragraph_format.space_after = Pt(1.5)

    base_mod.tambah_field_toc(doc, "DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u', "Daftar Isi otomatis Word.", page_break_after=True)
    # REVISI POIN #3: Hyperlink aktif penuh pada Daftar Tabel, Daftar Gambar, dan Daftar Lampiran!
    tambah_daftar_hyperlink_v4(doc, "DAFTAR TABEL", pra_tabel, page_break_after=True)
    tambah_daftar_hyperlink_v4(doc, "DAFTAR GAMBAR", pra_gambar, page_break_after=True)
    tambah_daftar_notasi_v4(doc)
    tambah_daftar_hyperlink_v4(doc, "DAFTAR LAMPIRAN", pra_lampiran, page_break_after=False)

    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    doc.settings.element.append(uf)

    sec_isi = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_isi, attr, Cm(val))
    sec_isi.different_first_page_header_footer = False
    sec_isi.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_isi)
    base_mod.atur_format_halaman_section(sec_isi, fmt="decimal", start=1)

    bm_real = [100]
    tbl_chk, gbr_chk = [], []
    for idx_bab, (_, judul_bab, body_md) in enumerate(hasil_bab):
        h1 = doc.add_heading(judul_bab, level=1)
        h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if idx_bab > 0:
            h1.paragraph_format.page_break_before = True
        base_mod.render_blok_markdown_ke_doc(
            doc, body_md, base_dir_gambar=DIR_DRAFT / "BAB I", pakai_gaya_daftar=True,
            bm_counter=bm_real, daftar_tabel_out=tbl_chk, daftar_gambar_out=gbr_chk,
        )
    assert [x[0] for x in pra_tabel] == [x[0] for x in tbl_chk], "Bookmark Tabel v4 tidak sinkron!"
    assert [x[0] for x in pra_gambar] == [x[0] for x in gbr_chk], "Bookmark Gambar v4 tidak sinkron!"

    base_mod.tambah_daftar_pustaka_ke_doc(doc, "DAFTAR PUSTAKA", None, global_entries)
    lamp_chk: list[tuple[str, str]] = []
    lamp_md_text = tambah_lampiran_v4(doc, bm_real, lamp_chk, r_v4)

    path_final_docx = DIR_FINAL / f"{NAMA_VERSI_V4}.docx"
    doc.save(str(path_final_docx))
    print(f"Word FINAL v4 tersimpan: {path_final_docx}")

    md_parts = [
        "# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB\n",
        "> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-4 29 Desember 2026`)  ",
        "> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  ",
        "> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  ",
        "> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  ",
        f"> **Cakupan:** Abstrak (ID/EN) + Daftar Notasi + BAB I s.d. BAB V + Daftar Pustaka Terpadu ({len(global_entries)} pustaka IEEE) + Lampiran A-E\n",
        "---\n",
        "## ABSTRAK\n", abs_id_md, "\n\n## ABSTRACT\n", abs_en_md, "\n\n---\n",
    ]
    for _, judul_bab, body_md in hasil_bab:
        md_parts.append(f"# {judul_bab.replace(chr(10), ': ')}\n")
        md_parts.append(body_md + "\n\n---\n")
    md_parts.append("# DAFTAR PUSTAKA\n")
    for idx, entri in enumerate(global_entries, start=1):
        md_parts.append(f"[{idx}] {entri}\n")
    md_parts.append("\n---\n" + lamp_md_text)

    path_final_md = DIR_FINAL / f"{NAMA_VERSI_V4}.md"
    path_final_md.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"Markdown FINAL v4 tersimpan: {path_final_md}")
    return path_final_md, path_final_docx, len(global_entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bab123-saja", action="store_true", help="Bangun Word & PDF mandiri BAB I, II, III v4")
    parser.add_argument("--semua", action="store_true", help="Bangun Word & PDF mandiri BAB I-V + FINAL v4")
    args = parser.parse_args()

    if args.bab123_saja:
        docs = [
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-29_v4.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-29_v4.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-29_v4.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
        ]
        base_mod.ekspor_semua_pdf_word(docs)
        return

    docs = []
    if args.semua:
        docs.extend([
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-29_v4.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-29_v4.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v4(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-29_v4.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
        ])
    docs.extend([
        bangun_bab_mandiri_v4(DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-29_v4.md", "BAB IV\nHASIL DAN PEMBAHASAN", "DAFTAR PUSTAKA SEMENTARA (BAB IV)"),
        bangun_bab_mandiri_v4(DIR_DRAFT / "BAB V" / "BAB_V_2026-12-29_v4.md", "BAB V\nPENUTUP", None),
    ])
    _, docx_final, _ = bangun_final_v4()
    docs.append(docx_final)
    base_mod.ekspor_semua_pdf_word(docs)


if __name__ == "__main__":
    main()
