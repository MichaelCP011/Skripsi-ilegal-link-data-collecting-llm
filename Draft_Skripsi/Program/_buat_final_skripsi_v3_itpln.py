r"""
Kompiler Lengkap Skripsi Resmi Standar ITPLN 2025 — VERSI 3 (PD-A03-2-003-03):
Judul (13 kata): Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web

1. Menghasilkan Word (.docx) dan PDF (.pdf) mandiri untuk setiap bab versi-3 (`BAB_I_2026-12-27_v3` .. `BAB_V_2026-12-27_v3`).
2. Menggabungkan seluruh naskah utuh menjadi:
   `D:\SKRIPSI\Draft_Skripsi\FINAL\versi-3 27 Desember 2026.{md,docx,pdf}`
   mencakup:
   - Halaman Sampul & Judul Dalam resmi ITPLN 2025 (piramida terbalik 13 kata)
   - Abstrak (ID) & Abstract (EN) (1 paragraf 150-250 kata, spasi 1, 5 kata kunci urut abjad)
   - Daftar Isi, Daftar Tabel, Daftar Gambar, Daftar Notasi, dan Daftar Lampiran (live Word TOC & PAGEREF)
   - BAB I s.d. BAB V versi-3 dengan penomoran sitasi IEEE terpadu sekuensial [1]..[N]
   - 14 persamaan native Word Equation Editor (OMML) (3.1)-(3.14) untuk SHA-256, TF-IDF, K-Means, Cosine,
     Transformer/LLM, Constrained Decoding, Silhouette, DBI, ARI, dan Metrik 2 Kelas
   - Daftar Pustaka Terpadu + Lampiran A, B, C, dan D (Reproduksibilitas Penuh!).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_ROOT = DIR_DRAFT.parent
DIR_FINAL = DIR_DRAFT / "FINAL"
DIR_GAMBAR = DIR_DRAFT / "Gambar"
DIR_FINAL.mkdir(parents=True, exist_ok=True)

if str(DIR_PROGRAM) not in sys.path:
    sys.path.insert(0, str(DIR_PROGRAM))
if str(DIR_ROOT / "3_Modelling") not in sys.path:
    sys.path.insert(0, str(DIR_ROOT / "3_Modelling"))

from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    INLINE_MATH_MAP,
    OMML_EQUATIONS,
    konfig_gaya_itpln_2025,
    mdelim,
    mfrac,
    mr,
    mrad,
    msub,
    msubsup,
    msum,
    msup,
    mtilde,
    tambah_nomor_halaman_tengah_bawah,
    tambah_teks_inline,
    tambah_toc_halaman_awal,
)
from _buat_final_skripsi_itpln import (  # noqa: E402
    ALL_TABLE_WIDTHS,
    atur_format_halaman_section,
    ekspor_semua_pdf_word,
    format_daftar_id_ieee,
    kunci_kanonikal_pustaka,
    pastikan_gaya_caption_daftar,
    render_blok_markdown_ke_doc,
    tambah_bookmark_pada_paragraf,
    tambah_daftar_berbasis_pageref,
    tambah_daftar_pustaka_ke_doc,
    tambah_field_toc,
    tambah_tabel_resmi,
)


def mhat(expr: str) -> str:
    return f'<m:acc><m:accPr><m:chr m:val="̂"/></m:accPr><m:e>{expr}</m:e></m:acc>'


def bangun_persamaan_omml_v3() -> dict[str, str]:
    """Membangun 14 persamaan native Word OMML (3.1)-(3.14) khusus BAB III Versi 3."""
    eq: dict[str, str] = {}

    # (3.1) SHA-256 Content Hash
    inner_31 = (
        mr("norm", False) + mdelim(msub(mr("j"), mr("i")))
        + mr(" ∥ ", False)
        + mr("norm", False) + mdelim(msub(mr("d"), mr("i")))
        + mr(" ∥ ", False)
        + mr("norm", False) + mdelim(msub(mr("t"), mr("i")))
    )
    eq["3.1"] = (
        msub(mr("h"), mr("i")) + mr(" = ", False) + mr("SHA\u2011256", False)
        + mdelim(inner_31) + mr(" ∈ ", False)
        + msup(mdelim(mr("0, 1", False), "{", "}"), mr("256", False))
    )

    # (3.2) Sublinear TF-IDF
    eq["3.2"] = (
        mr("tfidf", False) + mdelim(mr("w") + mr(", ", False) + mr("d"))
        + mr(" = ", False)
        + mdelim(mr("1 + ln ", False) + mr("tf", False) + mdelim(mr("w") + mr(", ", False) + mr("d")))
        + mr(" · ln", False)
        + mdelim(mfrac(mr("1 + ", False) + mr("N"), mr("1 + ", False) + mr("df", False) + mdelim(mr("w"))))
    )

    # (3.3) MiniBatch K-Means objective
    norm_km = msup(msub(mdelim(msub(mr("x"), mr("i")) + mr(" − ", False) + msub(mr("μ"), mr("j")), "∥", "∥"), mr("2", False)), mr("2", False))
    eq["3.3"] = (
        mr("J") + mr(" = ", False)
        + msum(mr("j") + mr(" = 1", False), mr("k"),
               msum(msub(mr("x"), mr("i")) + mr(" ∈ ", False) + msub(mr("C"), mr("j")), "", norm_km))
    )

    # (3.4) Cosine Similarity + argmax decision
    v_i = msub(mr("v"), mr("i"))
    r_c = msub(mr("r"), mr("c"))
    eq["3.4"] = (
        mr("cos", False) + mdelim(v_i + mr(", ", False) + r_c) + mr(" = ", False)
        + mfrac(
            v_i + mr(" · ", False) + r_c,
            msub(mdelim(v_i, "∥", "∥"), mr("2", False)) + mr(" ", False) + msub(mdelim(r_c, "∥", "∥"), mr("2", False)),
        )
        + mr(",    ", False)
        + msub(mhat(mr("y")), mr("i")) + mr(" = ", False)
        + msub(mr("arg max", False), mr("c") + mr(" ∈ {0, 1}", False))
        + mr(" cos", False) + mdelim(v_i + mr(", ", False) + r_c)
    )

    # (3.5) H^(0) = E(X) + P
    eq["3.5"] = (
        msup(mr("H"), mr("(0)", False)) + mr(" = ", False)
        + mr("E") + mdelim(mr("X")) + mr(" + ", False) + mr("P")
        + mr(",   ", False)
        + msup(mr("H"), mr("(0)", False)) + mr(" ∈ ", False)
        + msup(mr("ℝ", False), mr("n") + mr(" × ", False) + msub(mr("d"), mr("model", False)))
    )

    # (3.6) Causal Scaled Dot-Product Attention
    eq["3.6"] = (
        mr("Attention", False) + mdelim(mr("Q") + mr(", ", False) + mr("K") + mr(", ", False) + mr("V"))
        + mr(" = ", False) + mr("softmax", False)
        + mdelim(mfrac(mr("Q") + msup(mr("K"), mr("T")), mrad(msub(mr("d"), mr("k")))) + mr(" + ", False) + mr("M"))
        + mr("V")
    )

    # (3.7) Multi-Head Attention
    eq["3.7"] = (
        mr("MultiHead", False) + mdelim(mr("Q") + mr(", ", False) + mr("K") + mr(", ", False) + mr("V"))
        + mr(" = ", False) + mr("Concat", False)
        + mdelim(msub(mr("head", False), mr("1", False)) + mr(", …, ", False) + msub(mr("head", False), mr("h")))
        + msup(mr("W"), mr("O"))
        + mr(",  ", False)
        + msub(mr("head", False), mr("r")) + mr(" = ", False) + mr("Attention", False)
        + mdelim(
            mr("Q") + msubsup(mr("W"), mr("r"), mr("Q")) + mr(", ", False)
            + mr("K") + msubsup(mr("W"), mr("r"), mr("K")) + mr(", ", False)
            + mr("V") + msubsup(mr("W"), mr("r"), mr("V"))
        )
    )

    # (3.8) Residual LayerNorm + FFN
    hl_prev = msup(mr("H"), mr("(l − 1)"))
    ht_l = msup(mtilde(mr("H")), mr("(l)"))
    eq["3.8"] = (
        ht_l + mr(" = ", False) + mr("LayerNorm", False)
        + mdelim(hl_prev + mr(" + ", False) + mr("MultiHead", False) + mdelim(hl_prev))
        + mr(",   ", False)
        + msup(mr("H"), mr("(l)")) + mr(" = ", False) + mr("LayerNorm", False)
        + mdelim(ht_l + mr(" + ", False) + mr("FFN", False) + mdelim(ht_l))
    )

    # (3.9) FSM Constrained Decoding Masking
    v_valid = msub(mr("V"), mr("valid", False)) + mdelim(msub(mr("s"), mr("t")))
    row1 = (
        "<m:mr>"
        f"<m:e>{msub(mr('z'), mr('t,v'))}</m:e>"
        f"<m:e>{mr(',  jika ', False) + mr('v') + mr(' ∈ ', False) + v_valid}</m:e>"
        "</m:mr>"
    )
    row2 = (
        "<m:mr>"
        f"<m:e>{mr('−∞', False)}</m:e>"
        f"<m:e>{mr(',  jika ', False) + mr('v') + mr(' ∉ ', False) + v_valid}</m:e>"
        "</m:mr>"
    )
    eq["3.9"] = msub(mtilde(mr("z")), mr("t,v")) + mr(" = ", False) + mdelim(f"<m:m>{row1}{row2}</m:m>", "{", "")

    # (3.10) Softmax Temperature T
    num_10 = mr("exp", False) + mdelim(msub(mtilde(mr("z")), mr("t,") + msub(mr("y"), mr("t"))) + mr(" / ", False) + mr("T"))
    den_10 = msum(mr("v") + mr(" ∈ ", False) + mr("V"), "", mr("exp", False) + mdelim(msub(mtilde(mr("z")), mr("t,v")) + mr(" / ", False) + mr("T")))
    eq["3.10"] = (
        mr("P") + mdelim(msub(mr("y"), mr("t")) + mr(" | ", False) + mr("X") + mr(", ", False) + msub(mr("y"), mr("<t")))
        + mr(" = ", False) + mfrac(num_10, den_10)
    )

    # (3.11) Silhouette Score
    eq["3.11"] = (
        mr("S") + mr(" = ", False) + mfrac(mr("1", False), mr("N"))
        + msum(mr("i") + mr(" = 1", False), mr("N"),
               mfrac(msub(mr("b"), mr("i")) + mr(" − ", False) + msub(mr("a"), mr("i")),
                     mr("max", False) + mdelim(msub(mr("a"), mr("i")) + mr(", ", False) + msub(mr("b"), mr("i")))))
    )

    # (3.12) Davies-Bouldin Index (DBI)
    eq["3.12"] = (
        mr("DBI", False) + mr(" = ", False) + mfrac(mr("1", False), mr("k"))
        + msum(mr("i") + mr(" = 1", False), mr("k"),
               msub(mr("max", False), mr("j") + mr(" ≠ ", False) + mr("i"))
               + mdelim(mfrac(msub(mr("s"), mr("i")) + mr(" + ", False) + msub(mr("s"), mr("j")), msub(mr("d"), mr("ij")))))
    )

    # (3.13) Adjusted Rand Index (ARI)
    eq["3.13"] = (
        mr("ARI", False) + mr(" = ", False)
        + mfrac(
            mr("RI", False) + mr(" − ", False) + mr("𝔼", False) + mdelim(mr("RI", False), "[", "]"),
            mr("max", False) + mdelim(mr("RI", False)) + mr(" − ", False) + mr("𝔼", False) + mdelim(mr("RI", False), "[", "]"),
        )
    )

    # (3.14) Accuracy, Precision, Recall, F1
    eq["3.14"] = (
        mr("Acc", False) + mr(" = ", False) + mfrac(mr("TP + TN", False), mr("N"))
        + mr(",  ", False)
        + mr("P", False) + mr(" = ", False) + mfrac(mr("TP", False), mr("TP + FP", False))
        + mr(",  ", False)
        + mr("R", False) + mr(" = ", False) + mfrac(mr("TP", False), mr("TP + FN", False))
        + mr(",  ", False)
        + mr("F1", False) + mr(" = ", False) + mfrac(mr("2 × P × R", False), mr("P + R", False))
    )
    return eq


OMML_EQUATIONS.clear()
OMML_EQUATIONS.update(bangun_persamaan_omml_v3())

# Lengkapi seluruh token inline math v3 (0 raw LaTeX di Word/PDF!)
INLINE_MATH_MAP.update({
    r"+1": [("+1", False, False, False, False)],
    r"-1": [("−1", False, False, False, False)],
    r"-\infty": [("−∞", False, False, False, False)],
    r"0{,}00": [("0,00", False, False, False, False)],
    r"1{,}00": [("1,00", False, False, False, False)],
    r"2 \times 2": [("2 × 2", False, False, False, False)],
    r"E(X)": [("E(X)", False, True, False, False)],
    r"H^{(0)}": [("H", False, True, False, False), ("(0)", False, False, False, True)],
    r"K": [("K", False, True, False, False)],
    r"L": [("L", False, True, False, False)],
    r"L_2 = 1": [("L", False, True, False, False), ("2", False, False, True, False), (" = 1", False, False, False, False)],
    r"M": [("M", False, True, False, False)],
    r"N": [("N", False, True, False, False)],
    r"N = 300": [("N", False, True, False, False), (" = 300", False, False, False, False)],
    r"N = 29.883": [("N", False, True, False, False), (" = 29.883", False, False, False, False)],
    r"P": [("P", False, True, False, False)],
    r"Q": [("Q", False, True, False, False)],
    r"V": [("V", False, True, False, False)],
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
    r"p < 0{,}001": [("p", False, True, False, False), (" < 0,001", False, False, False, False)],
    r"p < 0{,}00001": [("p", False, True, False, False), (" < 0,00001", False, False, False, False)],
    r"p \le 0{,}00012": [("p", False, True, False, False), (" ≤ 0,00012", False, False, False, False)],
    r"p = 0{,}00318": [("p", False, True, False, False), (" = 0,00318", False, False, False, False)],
    r"p = 0{,}08932": [("p", False, True, False, False), (" = 0,08932", False, False, False, False)],
    r"p < 0{,}01": [("p", False, True, False, False), (" < 0,01", False, False, False, False)],
    r"p < 0{,}05": [("p", False, True, False, False), (" < 0,05", False, False, False, False)],
    r"n_{10}": [("n", False, True, False, False), ("10", False, False, True, False)],
    r"n_{01}": [("n", False, True, False, False), ("01", False, False, True, False)],
    r"\chi^2": [("χ", False, True, False, False), ("2", False, False, False, True)],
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

# Lebar kolom resmi (total persis 15,0 cm) untuk seluruh tabel v3
ALL_TABLE_WIDTHS.clear()
ALL_TABLE_WIDTHS.update({
    "Daftar Simbol": ([3.5, 11.5], 9.5),
    "Tabel 2.1": ([0.7, 2.7, 3.8, 3.6, 4.2], 9.0),
    "Tabel 2.2": ([3.5, 1.4, 1.5, 2.1, 2.0, 2.1, 2.4], 8.4),
    "Tabel 3.1": ([2.0, 4.4, 4.6, 4.0], 9.2),
    "Tabel 3.2": ([0.8, 4.3, 2.4, 7.5], 9.2),
    "Tabel 3.3": ([1.0, 2.1, 5.1, 2.4, 2.3, 2.1], 8.6),
    "Tabel 3.4": ([0.8, 3.2, 4.2, 6.8], 9.5),
    "Tabel 3.5": ([0.8, 3.3, 6.9, 4.0], 9.2),
    "Tabel 3.6": ([0.8, 3.8, 10.4], 9.5),
    "Tabel 4.1": ([0.8, 5.2, 2.1, 6.9], 9.2),
    "Tabel 4.2": ([2.4, 3.0, 6.2, 1.7, 1.7], 8.8),
    "Tabel 4.3": ([2.8, 1.6, 1.6, 1.7, 1.8, 1.8, 1.9, 1.8], 8.4),
    "Tabel 4.4": ([2.6, 2.2, 1.5, 1.5, 1.5, 1.6, 1.5, 1.3, 1.3], 7.8),
    "Tabel 4.5": ([2.8, 2.4, 2.4, 2.4, 2.5, 2.5], 8.8),
    "Tabel 4.6": ([0.7, 4.6, 1.0, 1.0, 1.6, 1.6, 2.3, 2.2], 8.0),
    "Tabel 4.7": ([2.9, 2.0, 2.1, 2.0, 2.0, 2.0, 2.0], 8.2),
    "Tabel 4.8": ([2.8, 2.2, 2.4, 2.4, 2.6, 2.6], 8.5),
    "Tabel 4.9": ([1.2, 3.0, 3.1, 2.5, 3.6, 1.6], 8.0),
    "Tabel 4.10": ([2.8, 3.8, 4.2, 4.2], 8.8),
})

NAMA_VERSI_V3 = "versi-3 27 Desember 2026"

DAFTAR_BAB_V3 = [
    ("BAB I", "BAB I\nPENDAHULUAN", DIR_DRAFT / "BAB I" / "BAB_I_2026-12-27_v3.md"),
    ("BAB II", "BAB II\nTINJAUAN PUSTAKA", DIR_DRAFT / "BAB II" / "BAB_II_2026-12-27_v3.md"),
    ("BAB III", "BAB III\nMETODOLOGI PENELITIAN", DIR_DRAFT / "BAB III" / "BAB_III_2026-12-27_v3.md"),
    ("BAB IV", "BAB IV\nHASIL DAN PEMBAHASAN", DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-27_v3.md"),
    ("BAB V", "BAB V\nPENUTUP", DIR_DRAFT / "BAB V" / "BAB_V_2026-12-27_v3.md"),
]


def gabung_dan_nomor_ulang_v3() -> tuple[list[tuple[str, str, str]], list[str]]:
    global_key_to_id: dict[str, int] = {}
    global_entries: list[str] = []
    hasil_bab: list[tuple[str, str, str]] = []
    pat_cite = re.compile(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?")

    for kode_bab, judul_bab, path_md in DAFTAR_BAB_V3:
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
                k_kan = kunci_kanonikal_pustaka(entri)
                if k_kan not in global_key_to_id:
                    gid = len(global_entries) + 1
                    global_key_to_id[k_kan] = gid
                    global_entries.append(entri)
                else:
                    gid = global_key_to_id[k_kan]
                    if len(entri) > len(global_entries[gid - 1]):
                        global_entries[gid - 1] = entri
                global_ids.append(gid)
            return format_daftar_id_ieee(global_ids)

        body_renum = pat_cite.sub(ganti_sitasi, body_clean)
        hasil_bab.append((kode_bab, judul_bab, body_renum))
    return hasil_bab, global_entries


def bangun_bab_mandiri_v3(path_md: Path, judul_bab: str, label_dp: str | None) -> Path:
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
    render_blok_markdown_ke_doc(doc, body_clean, base_dir_gambar=path_md.parent, pakai_gaya_daftar=False)

    if label_dp and refs_part.strip():
        entri = [m.group(2).strip() for m in re.finditer(r"^\[(\d+)\]\s+(.+)$", refs_part, flags=re.M)]
        m_cat = re.search(r"^\*\[.+\]\*$", refs_part, flags=re.M)
        tambah_daftar_pustaka_ke_doc(doc, label_dp, m_cat.group(0) if m_cat else None, entri)

    path_docx = path_md.with_suffix(".docx")
    doc.save(str(path_docx))
    print(f"Word mandiri v3 tersimpan: {path_docx}")
    return path_docx


def tambah_sampul_v3(doc: Document) -> None:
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

    # Piramida terbalik 3 baris (13 kata — mematuhi batas maks. 15 kata ITPLN 2025)
    p_c("SKRIPSI", 16, True, before=6, after=26)
    p_c(
        "PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING,\n"
        "DAN COSINE SIMILARITY UNTUK KATEGORISASI\n"
        "TEKS SITUS WEB",
        13.5, True, before=0, after=32,
    )
    p_c("DRAF GABUNGAN LENGKAP (VERSI 3, 27 DESEMBER 2026)", 11, False, before=0, after=42, italic=True)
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


def tambah_abstrak_v3(doc: Document, r_v3: dict, skal: dict) -> tuple[str, str]:
    m = r_v3["metode"]
    n_unik = f"{r_v3['n_datamart_unik']:,}".replace(",", ".")
    n_unik_en = f"{r_v3['n_datamart_unik']:,}"

    acc = {k: m[k]["eksternal_300"]["accuracy"] for k in m}
    f1 = {k: m[k]["eksternal_300"]["f1_berisiko"] for k in m}
    w_full_m3 = skal["skalabilitas"]["M3_tfidf_cosine"][-1]["waktu_detik"]
    w_full_m4 = skal["skalabilitas"]["M4_sbert_cosine"][-1]["waktu_detik"]
    vram_m5 = m["M5_qwen3_4b"]["efisiensi"]["vram_mib"]
    biaya_m6 = m["M6_gemini31"]["efisiensi"]["biaya_api_usd_29873"]

    abstrak_id = (
        "Pengayaan Data Warehouse dari ratusan ribu teks situs web mentah yang multibahasa dan tidak berlabel merupakan "
        "tantangan utama dalam rekayasa data, karena metode daftar hitam statis cepat tertinggal sedangkan pembelajaran "
        "terawasi menuntut pelabelan manual yang mahal dan rawan bias subjektif. Penelitian ini menerapkan siklus CRISP-DM "
        "untuk membandingkan secara setara enam metode tanpa data latih berlabel lintas tiga paradigma, yaitu Clustering "
        "(TF-IDF dan Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi kelas (TF-IDF dan "
        "Multilingual SBERT), serta Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud (Gemini 3.1 "
        "Flash-Lite) berformat JSON ketat. Crawler paralel berbahasa Go pada VPS Singapura menghimpun 107.830 rekaman "
        "mentah yang melalui ETL dan deduplikasi SHA-256 di PostgreSQL 16 membentuk Data Mart berisi "
        f"{n_unik} konten unik. Evaluasi dilakukan pada lima dimensi menggunakan metrik internal unsupervised skala penuh "
        "serta Silver Standard objektif 300 situs (Berisiko melawan Tidak Berisiko) berbasis konsensus pihak ketiga dan "
        f"VirusTotal. Hasil menunjukkan Gemini 3.1 Flash-Lite mencapai Accuracy {_fmt_id(acc['M6_gemini31'])}% (F1 "
        f"{_fmt_id(f1['M6_gemini31'])}%), diikuti Ollama Qwen3 4B lokal sebesar {_fmt_id(acc['M5_qwen3_4b'])}% (F1 "
        f"{_fmt_id(f1['M5_qwen3_4b'])}%, puncak VRAM {vram_m5} MiB, biaya API nol), SBERT Cosine {_fmt_id(acc['M4_sbert_cosine'])}% "
        f"(hanya {_fmt_id(w_full_m4)} detik untuk {n_unik} situs), TF-IDF Cosine {_fmt_id(acc['M3_tfidf_cosine'])}% "
        f"({_fmt_id(w_full_m3)} detik), SBERT K-Means {_fmt_id(acc['M2_sbert_kmeans'])}%, dan TF-IDF K-Means "
        f"{_fmt_id(acc['M1_tfidf_kmeans'])}%, dengan portal web Next.js teruji 100% pada delapan skenario Black-Box "
        f"dan proyeksi biaya penuh LLM cloud sekitar USD {_fmt_id(biaya_m6)}."
    )
    kata_kunci_id = "Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model."

    abstract_en = (
        "Enriching a Data Warehouse from hundreds of thousands of raw, multilingual, and unlabeled website texts poses a "
        "major data engineering challenge, as static blacklists degrade quickly while supervised learning requires costly "
        "manual annotation prone to subjective bias. Following the CRISP-DM lifecycle, this study conducts a fair comparison "
        "of six zero-training categorization methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT with "
        "MiniBatch K-Means), class-description Cosine Similarity (TF-IDF and Multilingual SBERT), and structured-JSON Large "
        "Language Models running locally (Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A "
        "concurrent Go crawler on a Singapore VPS collected 107,830 raw records, processed via Python ETL and SHA-256 "
        f"deduplication in PostgreSQL 16 into a clean Data Mart of {n_unik_en} unique pages. Methods were evaluated across "
        "five data engineering dimensions combining full-scale unsupervised metrics and an objective 300-site Silver Standard "
        "(Risky vs Non-Risky) built from third-party feeds and VirusTotal consensus. Gemini 3.1 Flash-Lite achieves "
        f"{acc['M6_gemini31']:.2f}% accuracy (F1 {f1['M6_gemini31']:.2f}%), followed by local Ollama Qwen3 4B at "
        f"{acc['M5_qwen3_4b']:.2f}% (F1 {f1['M5_qwen3_4b']:.2f}%, {vram_m5} MiB VRAM, zero API cost), SBERT Cosine at "
        f"{acc['M4_sbert_cosine']:.2f}% ({w_full_m4:.2f}s for {n_unik_en} sites), TF-IDF Cosine at {acc['M3_tfidf_cosine']:.2f}% "
        f"({w_full_m3:.2f}s), SBERT K-Means at {acc['M2_sbert_kmeans']:.2f}%, and TF-IDF K-Means at {acc['M1_tfidf_kmeans']:.2f}%, "
        f"complemented by a Next.js web portal passing all 8 Black-Box tests and an estimated USD {biaya_m6:.2f} full-corpus cloud cost."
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

        pk = doc.add_paragraph()
        pk.alignment = WD_ALIGN_PARAGRAPH.LEFT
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


def tambah_daftar_notasi_v3(doc: Document) -> None:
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
    tambah_tabel_resmi(doc, "Daftar Simbol dan Notasi Matematis", ["Simbol", "Keterangan"], notasi_rows, pakai_gaya_daftar=False)
    doc.add_page_break()


def tambah_lampiran_v3(doc: Document, bm_counter: list[int], daftar_lampiran_bm: list[tuple[str, str]]) -> str:
    from benchmark_skalabilitas_v3 import DESKRIPSI_BERISIKO, DESKRIPSI_TIDAK_BERISIKO
    from evaluasi_komparasi_v3 import INSTRUKSI_LLM_2KELAS, OLLAMA_SCHEMA_2KELAS
    from klasifikasi_llm import buat_koneksi_db

    md_lamp: list[str] = ["# LAMPIRAN\n"]

    def judul_lamp(bm_name: str, judul: str):
        h = doc.add_heading(judul, level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.page_break_before = True
        bm_counter[0] += 1
        tambah_bookmark_pada_paragraf(h, bm_name, bm_counter[0])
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

    def tulis_p(teks: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.first_line_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(5)
        tambah_teks_inline(p, teks, font_size=11.0)
        md_lamp.append(teks + "\n")

    # LAMPIRAN A: Protokol Pembentukan Silver Standard 2 Kelas & Disjoint Dev
    judul_lamp("bm_lamp_a", "LAMPIRAN A: PROTOKOL SILVER STANDARD DUA KELAS DAN DISJOINT DEV")
    tulis_p(
        "Acuan uji eksternal 300 situs (`silver_standard_v3`) dibentuk 100% secara otomatis tanpa pelabelan subjektif "
        "peneliti. Seluruh kandidat diambil acak deterministik (`seed = 42`) dari `mart_situs_siap_model` dengan syarat "
        "`adalah_konten_unik = TRUE` dan `jumlah_kata >= 40`."
    )
    tulis_p(
        "Kriteria konsensus ganda pihak ketiga: (1) Kelas Tidak Berisiko (150 situs) berasal dari `tranco_top1m` atau "
        "`daftar_aman_id` yang tidak pernah muncul di sumber ancaman, dengan verifikasi VirusTotal `malicious = 0`, "
        "`suspicious = 0`, dan bebas tag kategori berisiko; (2) Kelas Berisiko (150 situs terstratifikasi) berasal dari "
        "OpenPhish/Phishing.Database/HaGeZi TIF (`vt_malicious >= 2`), HaGeZi Gambling (`vt_malicious >= 1` atau "
        "`vt_suspicious >= 1` atau tag perjudian VT), dan BlocklistProject Piracy (`vt_malicious >= 1` atau "
        "`vt_suspicious >= 1` atau tag pembajakan VT); (3) Himpunan `dev_100` (50 non-ancaman + 50 ancaman) terpisah "
        "penuh dari 300 uji untuk pemetaan nama kelompok K-Means (`M1` dan `M2`)."
    )

    # LAMPIRAN B: Teks Deskripsi Kelas (M3 & M4) dan System Prompt LLM (M5 & M6)
    judul_lamp("bm_lamp_b", "LAMPIRAN B: TEKS DESKRIPSI KELAS COSINE SIMILARITY DAN SYSTEM PROMPT LLM")
    tulis_p("1. Teks Deskripsi Referensi Kelas Berisiko (identik untuk `M3` TF-IDF Cosine dan `M4` SBERT Cosine):")
    tulis_kode(DESKRIPSI_BERISIKO)
    tulis_p("2. Teks Deskripsi Referensi Kelas Tidak Berisiko (identik untuk `M3` TF-IDF Cosine dan `M4` SBERT Cosine):")
    tulis_kode(DESKRIPSI_TIDAK_BERISIKO)
    tulis_p("3. Instruksi Sistem Dua Kelas (identik untuk `M5` Ollama Qwen3 4B dan `M6` Gemini 3.1 Flash-Lite):")
    tulis_kode(INSTRUKSI_LLM_2KELAS)

    # LAMPIRAN C: Skema JSON Terstruktur untuk Ollama (M5) dan Pydantic Gemini (M6)
    judul_lamp("bm_lamp_c", "LAMPIRAN C: SKEMA STRUCTURED JSON OUTPUT UNTUK LLM LOKAL DAN CLOUD")
    tulis_p("Skema JSON ketat yang diteruskan ke parameter `format` Ollama (`M5`) dan `response_format` Pydantic Gemini (`M6`):")
    tulis_kode(json.dumps(OLLAMA_SCHEMA_2KELAS, ensure_ascii=False, indent=2))

    # LAMPIRAN D: Contoh 25 Sampel Audit Prediksi Lintas 6 Metode (Defanged)
    judul_lamp("bm_lamp_d", "LAMPIRAN D: CONTOH 25 SAMPEL PERBANDINGAN PREDIKSI ENAM METODE (DEFANGED)")
    tulis_p(
        "Seluruh domain di bawah telah di-defang (`[.]`) dan diambil langsung dari tabel PostgreSQL `hasil_komparasi_v3` "
        "guna memperlihatkan secara transparan perbedaan keputusan `M1` hingga `M6` pada situs nyata."
    )
    rows_d = []
    try:
        with buat_koneksi_db() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT urutan_uji, domain, label_silver,
                       pred_m1_tfidf_kmeans, pred_m2_sbert_kmeans, pred_m3_tfidf_cosine,
                       pred_m4_sbert_cosine, pred_m5_qwen3_4b, pred_m6_gemini31
                FROM hasil_komparasi_v3
                ORDER BY urutan_uji
                LIMIT 25
            """)
            def singkat(v: str) -> str:
                return "Risiko" if v == "Berisiko" else "Aman"

            for r in cur.fetchall():
                dom_s = r[1].replace(".", "[.]")
                if len(dom_s) > 26:
                    dom_s = dom_s[:24] + ".."
                rows_d.append([
                    f"#{r[0]}", dom_s, singkat(r[2]),
                    singkat(r[3]), singkat(r[4]), singkat(r[5]),
                    singkat(r[6]), singkat(r[7]), singkat(r[8]),
                ])
    except Exception:
        rows_d = []

    if rows_d:
        ALL_TABLE_WIDTHS["Lampiran D"] = ([0.9, 4.1, 1.5, 1.4, 1.4, 1.4, 1.4, 1.4, 1.5], 7.8)
        tambah_tabel_resmi(
            doc,
            "Lampiran D  Contoh 25 Sampel Prediksi Enam Metode (Risiko = Berisiko, Aman = Tidak Berisiko)",
            ["#Uji", "Domain (Defanged)", "Silver", "M1", "M2", "M3", "M4", "M5", "M6"],
            rows_d,
            pakai_gaya_daftar=False,
        )
        md_lamp.append("| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |\n| --: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |\n")
        for rw in rows_d:
            md_lamp.append("| " + " | ".join(rw) + " |\n")

    return "\n".join(md_lamp)


def bangun_final_v3() -> tuple[Path, Path, int]:
    r_v3 = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "ringkasan_komparasi_v3.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    hasil_bab, global_entries = gabung_dan_nomor_ulang_v3()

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
    print(f"Audit Sitasi Terpadu FINAL v3: unik={len(seen)}/{len(global_entries)}, lompat={jumps}")
    assert len(seen) == len(global_entries) and not jumps, f"Sitasi tidak sinkron: {jumps}"

    # Pra-ekstrak Tabel & Gambar untuk PAGEREF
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
        ("bm_lamp_a", "LAMPIRAN A: Protokol Silver Standard Dua Kelas dan Disjoint Dev"),
        ("bm_lamp_b", "LAMPIRAN B: Teks Deskripsi Kelas Cosine Similarity dan System Prompt LLM"),
        ("bm_lamp_c", "LAMPIRAN C: Skema Structured JSON Output untuk LLM Lokal dan Cloud"),
        ("bm_lamp_d", "LAMPIRAN D: Contoh 25 Sampel Perbandingan Prediksi Enam Metode (Defanged)"),
    ]

    doc = Document()
    konfig_gaya_itpln_2025(doc)
    pastikan_gaya_caption_daftar(doc)

    sec_cover = doc.sections[0]
    sec_cover.different_first_page_header_footer = True
    tambah_sampul_v3(doc)

    sec_awal = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_awal, attr, Cm(val))
    sec_awal.different_first_page_header_footer = False
    sec_awal.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_awal)
    atur_format_halaman_section(sec_awal, fmt="lowerRoman", start=1)

    abs_id_md, abs_en_md = tambah_abstrak_v3(doc, r_v3, skal)

    for toc_st in ("TOC 1", "TOC 2", "TOC 3"):
        if toc_st in doc.styles:
            st_t = doc.styles[toc_st]
            st_t.font.name = "Times New Roman"
            st_t.font.size = Pt(10.5)
            st_t.paragraph_format.line_spacing = 1.1
            st_t.paragraph_format.space_before = Pt(2 if toc_st == "TOC 1" else 0)
            st_t.paragraph_format.space_after = Pt(1.5)

    tambah_field_toc(doc, "DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u', "Daftar Isi otomatis Word.", page_break_after=True)
    tambah_daftar_berbasis_pageref(doc, "DAFTAR TABEL", pra_tabel, page_break_after=True)
    tambah_daftar_berbasis_pageref(doc, "DAFTAR GAMBAR", pra_gambar, page_break_after=True)
    tambah_daftar_notasi_v3(doc)
    tambah_daftar_berbasis_pageref(doc, "DAFTAR LAMPIRAN", pra_lampiran, page_break_after=False)

    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    doc.settings.element.append(uf)

    sec_isi = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_isi, attr, Cm(val))
    sec_isi.different_first_page_header_footer = False
    sec_isi.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_isi)
    atur_format_halaman_section(sec_isi, fmt="decimal", start=1)

    bm_real = [100]
    tbl_chk, gbr_chk = [], []
    for idx_bab, (_, judul_bab, body_md) in enumerate(hasil_bab):
        h1 = doc.add_heading(judul_bab, level=1)
        h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if idx_bab > 0:
            h1.paragraph_format.page_break_before = True
        render_blok_markdown_ke_doc(
            doc, body_md, base_dir_gambar=DIR_DRAFT / "BAB I", pakai_gaya_daftar=True,
            bm_counter=bm_real, daftar_tabel_out=tbl_chk, daftar_gambar_out=gbr_chk,
        )
    assert [x[0] for x in pra_tabel] == [x[0] for x in tbl_chk], "Bookmark Tabel v3 tidak sinkron!"
    assert [x[0] for x in pra_gambar] == [x[0] for x in gbr_chk], "Bookmark Gambar v3 tidak sinkron!"

    tambah_daftar_pustaka_ke_doc(doc, "DAFTAR PUSTAKA", None, global_entries)
    lamp_chk: list[tuple[str, str]] = []
    lamp_md_text = tambah_lampiran_v3(doc, bm_real, lamp_chk)

    path_final_docx = DIR_FINAL / f"{NAMA_VERSI_V3}.docx"
    doc.save(str(path_final_docx))
    print(f"Word FINAL v3 tersimpan: {path_final_docx}")

    md_parts = [
        "# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB\n",
        "> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-3 27 Desember 2026`)  ",
        "> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  ",
        "> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  ",
        "> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  ",
        f"> **Cakupan:** Abstrak (ID/EN) + Daftar Notasi + BAB I s.d. BAB V + Daftar Pustaka Terpadu ({len(global_entries)} pustaka IEEE) + Lampiran A-D\n",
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

    path_final_md = DIR_FINAL / f"{NAMA_VERSI_V3}.md"
    path_final_md.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"Markdown FINAL v3 tersimpan: {path_final_md}")
    return path_final_md, path_final_docx, len(global_entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bab123-saja", action="store_true", help="Bangun Word & PDF mandiri BAB I, II, III v3")
    parser.add_argument("--semua", action="store_true", help="Bangun Word & PDF mandiri BAB I-V + FINAL v3")
    args = parser.parse_args()

    if args.bab123_saja:
        docs = [
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-27_v3.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-27_v3.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-27_v3.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
        ]
        ekspor_semua_pdf_word(docs)
        return

    docs = []
    if args.semua:
        docs.extend([
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-27_v3.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-27_v3.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v3(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-27_v3.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
        ])
    docs.extend([
        bangun_bab_mandiri_v3(DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-27_v3.md", "BAB IV\nHASIL DAN PEMBAHASAN", "DAFTAR PUSTAKA SEMENTARA (BAB IV)"),
        bangun_bab_mandiri_v3(DIR_DRAFT / "BAB V" / "BAB_V_2026-12-27_v3.md", "BAB V\nPENUTUP", None),
    ])
    _, docx_final, _ = bangun_final_v3()
    docs.append(docx_final)
    ekspor_semua_pdf_word(docs)


if __name__ == "__main__":
    main()
