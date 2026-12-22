"""
Generator Dokumen Microsoft Word (.docx) dan PDF (.pdf) Resmi Standar ITPLN 2025
untuk BAB III (PD-A03-2-003-03 Pedoman Tugas Akhir ITPLN 2025):
- Kertas A4 (21 x 29,7 cm) | Margin: Atas 3,5 cm, Kiri 4,0 cm, Kanan 2,0 cm, Bawah 3,5 cm
- Font: Times New Roman 12 pt (isi) & 10 pt (tabel), spasi 1,5, rata kanan-kiri (justify), indentasi 1,25 cm
- Judul BAB: 14 pt Bold KAPITAL center (jarak 3 baris); Sub-bab: 12 pt Bold Title Case
- Nomor halaman: Tengah bawah (1,5 cm dari tepi bawah)
- Tabel: Resmi 3 garis horizontal TANPA garis vertikal, judul di atas tanpa titik akhir
- Gambar: Resolusi 300 DPI rata tengah, judul di bawah tengah tanpa titik akhir
- Persamaan: Native Microsoft Word Equation Editor (OMML m:oMath) dengan nomor rata kanan (3.1)-(3.13)
- Sumber teks: Membaca langsung dari BAB_III_2026-12-16.md agar .md, .docx, dan .pdf 100% sinkron!
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_BAB3 = DIR_DRAFT / "BAB III"
DIR_GAMBAR = DIR_DRAFT / "Gambar"

NAMA_BASE = "BAB_III_2026-12-16"
PATH_MD = DIR_BAB3 / f"{NAMA_BASE}.md"
PATH_DOCX = DIR_BAB3 / f"{NAMA_BASE}.docx"
PATH_PDF = DIR_BAB3 / f"{NAMA_BASE}.pdf"

MATH_NS = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


# ==============================================================================
# HELPER NATIVE WORD EQUATION EDITOR (OMML m:oMath) UNTUK 13 PERSAMAAN (3.1)-(3.13)
# ==============================================================================
def mr(text: str, italic: bool = True) -> str:
    """m:r run inside OMML."""
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    sty = "" if italic else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f"<m:r>{sty}<m:t xml:space=\"preserve\">{esc}</m:t></m:r>"


def msub(base: str, sub: str) -> str:
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def msup(base: str, sup: str) -> str:
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"


def msubsup(base: str, sub: str, sup: str) -> str:
    return f"<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>"


def mfrac(num: str, den: str) -> str:
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def mrad(expr: str) -> str:
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{expr}</m:e></m:rad>'


def mdelim(expr: str, beg: str = "(", end: str = ")") -> str:
    b = beg.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    e = end.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<m:d><m:dPr><m:begChr m:val="{b}"/><m:endChr m:val="{e}"/></m:dPr><m:e>{expr}</m:e></m:d>'


def msum(sub: str, sup: str, expr: str) -> str:
    return (
        '<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
        f"<m:sub>{sub}</m:sub><m:sup>{sup}</m:sup><m:e>{expr}</m:e></m:nary>"
    )


def mtilde(expr: str) -> str:
    return f'<m:acc><m:accPr><m:chr m:val="̃"/></m:accPr><m:e>{expr}</m:e></m:acc>'


def build_omml_equations() -> dict[str, str]:
    """Membangun XML native Word Equation Editor untuk Persamaan (3.1) hingga (3.13)."""
    eqs: dict[str, str] = {}

    # (3.1) h_i = SHA-256(norm(j_i) || norm(d_i) || norm(t_i)) in {0,1}^256
    # Gunakan non-breaking hyphen \u2011 agar OMML tidak merender tanda hubung sebagai operator minus!
    inner_31 = (
        mr("norm", False) + mdelim(msub(mr("j"), mr("i")))
        + mr(" ∥ ", False)
        + mr("norm", False) + mdelim(msub(mr("d"), mr("i")))
        + mr(" ∥ ", False)
        + mr("norm", False) + mdelim(msub(mr("t"), mr("i")))
    )
    eqs["3.1"] = (
        msub(mr("h"), mr("i")) + mr(" = ", False) + mr("SHA\u2011256", False)
        + mdelim(inner_31) + mr(" ∈ ", False)
        + msup(mdelim(mr("0, 1", False), "{", "}"), mr("256", False))
    )

    # (3.2) H^(0) = E(X) + P,  H^(0) in R^(n x d_model)
    eqs["3.2"] = (
        msup(mr("H"), mr("(0)", False)) + mr(" = ", False)
        + mr("E") + mdelim(mr("X")) + mr(" + ", False) + mr("P")
        + mr(",   ", False)
        + msup(mr("H"), mr("(0)", False)) + mr(" ∈ ", False)
        + msup(mr("ℝ", False), mr("n") + mr(" × ", False) + msub(mr("d"), mr("model", False)))
    )

    # (3.3) Attention(Q, K, V) = softmax((Q K^T)/sqrt(d_k) + M) V
    eqs["3.3"] = (
        mr("Attention", False) + mdelim(mr("Q") + mr(", ", False) + mr("K") + mr(", ", False) + mr("V"))
        + mr(" = ", False) + mr("softmax", False)
        + mdelim(
            mfrac(mr("Q") + msup(mr("K"), mr("T")), mrad(msub(mr("d"), mr("k"))))
            + mr(" + ", False) + mr("M")
        )
        + mr("V")
    )

    # (3.4) MultiHead(Q, K, V) = Concat(head_1, ..., head_h) W^O, head_r = Attention(Q W_r^Q, K W_r^K, V W_r^V)
    eqs["3.4"] = (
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

    # (3.5) H~^(l) = LayerNorm(H^(l-1) + MultiHead(H^(l-1)))
    hl_prev = msup(mr("H"), mr("(l − 1)"))
    eqs["3.5"] = (
        msup(mtilde(mr("H")), mr("(l)")) + mr(" = ", False)
        + mr("LayerNorm", False)
        + mdelim(hl_prev + mr(" + ", False) + mr("MultiHead", False) + mdelim(hl_prev))
    )

    # (3.6) H^(l) = LayerNorm(H~^(l) + FFN(H~^(l))),  FFN(z) = sigma(z W_1 + b_1) W_2 + b_2
    ht_l = msup(mtilde(mr("H")), mr("(l)"))
    eqs["3.6"] = (
        msup(mr("H"), mr("(l)")) + mr(" = ", False) + mr("LayerNorm", False)
        + mdelim(ht_l + mr(" + ", False) + mr("FFN", False) + mdelim(ht_l))
        + mr(",   ", False)
        + mr("FFN", False) + mdelim(mr("z")) + mr(" = ", False)
        + mr("σ") + mdelim(mr("z") + msub(mr("W"), mr("1", False)) + mr(" + ", False) + msub(mr("b"), mr("1", False)))
        + msub(mr("W"), mr("2", False)) + mr(" + ", False) + msub(mr("b"), mr("2", False))
    )

    # (3.7) Piecewise FSM Masking: z~_{t,v} = { z_{t,v} jika v in V_valid(s_t); -infty jika v notin V_valid(s_t)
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
    cases = mdelim(f"<m:m>{row1}{row2}</m:m>", "{", "")
    eqs["3.7"] = msub(mtilde(mr("z")), mr("t,v")) + mr(" = ", False) + cases

    # (3.8) P(y_t | X, y_{<t}) = exp(z~_{t,y_t} / T) / sum_{v in V} exp(z~_{t,v} / T)
    num_38 = mr("exp", False) + mdelim(msub(mtilde(mr("z")), mr("t,") + msub(mr("y"), mr("t"))) + mr(" / ", False) + mr("T"))
    den_38 = msum(mr("v") + mr(" ∈ ", False) + mr("V"), "", mr("exp", False) + mdelim(msub(mtilde(mr("z")), mr("t,v")) + mr(" / ", False) + mr("T")))
    eqs["3.8"] = (
        mr("P") + mdelim(msub(mr("y"), mr("t")) + mr(" | ", False) + mr("X") + mr(", ", False) + msub(mr("y"), mr("<t")))
        + mr(" = ", False) + mfrac(num_38, den_38)
    )

    # (3.9) Accuracy = (sum_{c=1}^K TP_c) / N
    eqs["3.9"] = (
        mr("Accuracy", False) + mr(" = ", False)
        + mfrac(msum(mr("c") + mr(" = 1", False), mr("K"), msub(mr("TP", False), mr("c"))), mr("N"))
    )

    # (3.10) Precision_c = TP_c / (TP_c + FP_c)
    eqs["3.10"] = (
        msub(mr("Precision", False), mr("c")) + mr(" = ", False)
        + mfrac(msub(mr("TP", False), mr("c")), msub(mr("TP", False), mr("c")) + mr(" + ", False) + msub(mr("FP", False), mr("c")))
    )

    # (3.11) Recall_c = TP_c / (TP_c + FN_c)
    eqs["3.11"] = (
        msub(mr("Recall", False), mr("c")) + mr(" = ", False)
        + mfrac(msub(mr("TP", False), mr("c")), msub(mr("TP", False), mr("c")) + mr(" + ", False) + msub(mr("FN", False), mr("c")))
    )

    # (3.12) F1_c = (2 x Precision_c x Recall_c) / (Precision_c + Recall_c)
    eqs["3.12"] = (
        msub(mr("F1", False), mr("c")) + mr(" = ", False)
        + mfrac(
            mr("2 × ", False) + msub(mr("Precision", False), mr("c")) + mr(" × ", False) + msub(mr("Recall", False), mr("c")),
            msub(mr("Precision", False), mr("c")) + mr(" + ", False) + msub(mr("Recall", False), mr("c")),
        )
    )

    # (3.13) Macro-F1 = (1/K) sum_{c=1}^K F1_c,  Weighted-F1 = sum_{c=1}^K (N_c / N) F1_c
    eqs["3.13"] = (
        mr("Macro\u2011F1", False) + mr(" = ", False)
        + mfrac(mr("1", False), mr("K"))
        + msum(mr("c") + mr(" = 1", False), mr("K"), msub(mr("F1", False), mr("c")))
        + mr(",    ", False)
        + mr("Weighted\u2011F1", False) + mr(" = ", False)
        + msum(mr("c") + mr(" = 1", False), mr("K"), mfrac(msub(mr("N"), mr("c")), mr("N")) + msub(mr("F1", False), mr("c")))
    )
    return eqs


OMML_EQUATIONS = build_omml_equations()


# ==============================================================================
# HELPER TATA LETAK RESMI ITPLN 2025 (MARGIN, TOC, TABEL 3 GARIS, PERSAMAAN)
# ==============================================================================
def set_cell_margins(cell, top=65, bottom=65, left=85, right=85) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_border_horizontal(cell, top_sz: str | None = None, bottom_sz: str | None = None) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    parts = [
        '<w:left w:val="none"/>',
        '<w:right w:val="none"/>',
    ]
    if top_sz:
        parts.append(f'<w:top w:val="single" w:sz="{top_sz}" w:space="0" w:color="000000"/>')
    if bottom_sz:
        parts.append(f'<w:bottom w:val="single" w:sz="{bottom_sz}" w:space="0" w:color="000000"/>')
    tcPr.append(parse_xml(f'<w:tcBorders {nsdecls("w")}>{"".join(parts)}</w:tcBorders>'))


def set_itpln_3line_table_borders(table) -> None:
    """Tabel resmi ITPLN 2025: 3 garis horizontal utama, TANPA garis vertikal!"""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:left w:val="none"/>'
        '  <w:right w:val="none"/>'
        '  <w:insideH w:val="none"/>'
        '  <w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def set_borderless_table(table) -> None:
    tblPr = table._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '  <w:top w:val="none"/><w:bottom w:val="none"/>'
            '  <w:left w:val="none"/><w:right w:val="none"/>'
            '  <w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )


def tambah_nomor_halaman_tengah_bawah(section) -> None:
    """Nomor halaman tengah bawah (1,5 cm dari tepi bawah) sesuai Pedoman ITPLN 2025 Hal. 44."""
    section.footer_distance = Cm(1.5)
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)

    for el in (
        ("fldChar", {"fldCharType": "begin"}),
        ("instrText", {"_text": " PAGE "}),
        ("fldChar", {"fldCharType": "separate"}),
        ("fldChar", {"fldCharType": "end"}),
    ):
        node = OxmlElement(f"w:{el[0]}")
        for k, v in el[1].items():
            if k == "_text":
                node.set(qn("xml:space"), "preserve")
                node.text = v
            else:
                node.set(qn(f"w:{k}"), v)
        run._r.append(node)


def tambah_toc_halaman_awal(doc: Document) -> None:
    p_judul = doc.add_paragraph()
    p_judul.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_judul.paragraph_format.space_before = Pt(0)
    p_judul.paragraph_format.space_after = Pt(18)
    p_judul.paragraph_format.line_spacing = 1.15
    r = p_judul.add_run("DAFTAR ISI")
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True

    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    fld_begin.set(qn("w:dirty"), "true")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_text = OxmlElement("w:t")
    fld_text.text = "Daftar Isi diperbarui otomatis saat dibuka/diekspor di Microsoft Word."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    for node in (fld_begin, instr, fld_sep, fld_text, fld_end):
        run._r.append(node)

    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    doc.settings.element.append(update_fields)
    doc.add_page_break()


def konfig_gaya_itpln_2025(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    # Margin resmi ITPLN 2025 (Hal. 42): Atas 3,5 | Kiri 4,0 | Kanan 2,0 | Bawah 3,5
    section.top_margin = Cm(3.5)
    section.left_margin = Cm(4.0)
    section.right_margin = Cm(2.0)
    section.bottom_margin = Cm(3.5)
    tambah_nomor_halaman_tengah_bawah(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.widow_control = True

    # Heading 1: Judul BAB (14 pt Bold KAPITAL center, jarak 3 baris = ~24 pt)
    # Heading 2: Sub-bab 3.1 (12 pt Bold Title Case left)
    # Heading 3: Sub-sub-bab 3.2.1 (12 pt Bold Title Case left)
    for lvl, size, align, before, after in (
        ("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER, 0, 24),
        ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT, 14, 6),
        ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT, 10, 4),
    ):
        st = doc.styles[lvl]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        st.paragraph_format.alignment = align
        st.paragraph_format.line_spacing = 1.15 if lvl == "Heading 1" else 1.5
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True


# ==============================================================================
# PARSER INLINE MARKDOWN (BOLD, ITALIC, CODE, INLINE MATH -> RUNS TNR RAPI)
# ==============================================================================
INLINE_MATH_MAP = {
    r"2^{64}": [("2", False, False, False, False), ("64", False, False, False, True)],
    r"h_i": [("h", False, True, False, False), ("i", False, True, True, False)],
    r"j_i": [("j", False, True, False, False), ("i", False, True, True, False)],
    r"d_i": [("d", False, True, False, False), ("i", False, True, True, False)],
    r"t_i": [("t", False, True, False, False), ("i", False, True, True, False)],
    r"x_i = (u_i, m_i, c_i)": [
        ("x", False, True, False, False), ("i", False, True, True, False),
        (" = (", False, False, False, False),
        ("u", False, True, False, False), ("i", False, True, True, False), (", ", False, False, False, False),
        ("m", False, True, False, False), ("i", False, True, True, False), (", ", False, False, False, False),
        ("c", False, True, False, False), ("i", False, True, True, False), (")", False, False, False, False),
    ],
    r"x_i": [("x", False, True, False, False), ("i", False, True, True, False)],
    r"u_i": [("u", False, True, False, False), ("i", False, True, True, False)],
    r"m_i": [("m", False, True, False, False), ("i", False, True, True, False)],
    r"c_i": [("c", False, True, False, False), ("i", False, True, True, False)],
    r"I_{\text{sys}}": [("I", False, True, False, False), ("sys", False, False, True, False)],
    r"x' = f_{\text{prompt}}(I_{\text{sys}}, x_1, \dots, x_B)": [
        ("x'", False, True, False, False), (" = ", False, False, False, False),
        ("f", False, True, False, False), ("prompt", False, False, True, False), ("(", False, False, False, False),
        ("I", False, True, False, False), ("sys", False, False, True, False), (", ", False, False, False, False),
        ("x", False, True, False, False), ("1", False, False, True, False), (", …, ", False, False, False, False),
        ("x", False, True, False, False), ("B", False, True, True, False), (")", False, False, False, False),
    ],
    r"B = 10": [("B", False, True, False, False), (" = 10", False, False, False, False)],
    r"x'": [("x'", False, True, False, False)],
    r"n": [("n", False, True, False, False)],
    r"X = (x_1, x_2, \dots, x_n)": [
        ("X", False, True, False, False), (" = (", False, False, False, False),
        ("x", False, True, False, False), ("1", False, False, True, False), (", ", False, False, False, False),
        ("x", False, True, False, False), ("2", False, False, True, False), (", …, ", False, False, False, False),
        ("x", False, True, False, False), ("n", False, True, True, False), (")", False, False, False, False),
    ],
    r"\mathcal{V}": [("V", False, True, False, False)],
    r"x_k": [("x", False, True, False, False), ("k", False, True, True, False)],
    r"W_E \in \mathbb{R}^{|\mathcal{V}| \times d_{\text{model}}}": [
        ("W", False, True, False, False), ("E", False, True, True, False),
        (" ∈ ℝ", False, False, False, False), ("|V| × d", False, False, False, True),
    ],
    r"d_{\text{model}}": [("d", False, True, False, False), ("model", False, False, True, False)],
    r"P": [("P", False, True, False, False)],
    r"H^{(0)}": [("H", False, True, False, False), ("(0)", False, False, False, True)],
    r"L": [("L", False, True, False, False)],
    r"l \in \{1, \dots, L\}": [("l", False, True, False, False), (" ∈ {1, …, ", False, False, False, False), ("L", False, True, False, False), ("}", False, False, False, False)],
    r"H^{(l-1)}": [("H", False, True, False, False), ("(l−1)", False, True, False, True)],
    r"W^Q, W^K, W^V": [
        ("W", False, True, False, False), ("Q", False, True, False, True), (", ", False, False, False, False),
        ("W", False, True, False, False), ("K", False, True, False, True), (", ", False, False, False, False),
        ("W", False, True, False, False), ("V", False, True, False, True),
    ],
    r"Q = H^{(l-1)} W^Q": [("Q", False, True, False, False), (" = ", False, False, False, False), ("H", False, True, False, False), ("(l−1)", False, True, False, True), ("W", False, True, False, False), ("Q", False, True, False, True)],
    r"K = H^{(l-1)} W^K": [("K", False, True, False, False), (" = ", False, False, False, False), ("H", False, True, False, False), ("(l−1)", False, True, False, True), ("W", False, True, False, False), ("K", False, True, False, True)],
    r"V = H^{(l-1)} W^V": [("V", False, True, False, False), (" = ", False, False, False, False), ("H", False, True, False, False), ("(l−1)", False, True, False, True), ("W", False, True, False, False), ("V", False, True, False, True)],
    r"\sqrt{d_k}": [("√(", False, False, False, False), ("d", False, True, False, False), ("k", False, True, True, False), (")", False, False, False, False)],
    r"d_k": [("d", False, True, False, False), ("k", False, True, True, False)],
    r"M \in \mathbb{R}^{n \times n}": [("M", False, True, False, False), (" ∈ ℝ", False, False, False, False), ("n×n", False, True, False, True)],
    r"0": [("0", False, False, False, False)],
    r"i \ge j": [("i", False, True, False, False), (" ≥ ", False, False, False, False), ("j", False, True, False, False)],
    r"-\infty": [("−∞", False, False, False, False)],
    r"i < j": [("i", False, True, False, False), (" < ", False, False, False, False), ("j", False, True, False, False)],
    r"i": [("i", False, True, False, False)],
    r"h": [("h", False, True, False, False)],
    r"QK^T": [("QK", False, True, False, False), ("T", False, True, False, True)],
    r"l": [("l", False, True, False, False)],
    r"\sigma(\cdot)": [("σ(·)", False, False, False, False)],
    r"W_1, W_2": [("W", False, True, False, False), ("1", False, False, True, False), (", ", False, False, False, False), ("W", False, True, False, False), ("2", False, False, True, False)],
    r"h_t^{(L)}": [("h", False, True, False, False), ("t", False, True, True, False), ("(L)", False, True, False, True)],
    r"y_1, y_2, \dots, y_m": [
        ("y", False, True, False, False), ("1", False, False, True, False), (", ", False, False, False, False),
        ("y", False, True, False, False), ("2", False, False, True, False), (", …, ", False, False, False, False),
        ("y", False, True, False, False), ("m", False, True, True, False),
    ],
    r"z_t = h_t^{(L)} W_{\text{out}} \in \mathbb{R}^{|\mathcal{V}|}": [
        ("z", False, True, False, False), ("t", False, True, True, False), (" = ", False, False, False, False),
        ("h", False, True, False, False), ("t", False, True, True, False), ("(L)", False, True, False, True),
        (" W", False, True, False, False), ("out", False, False, True, False),
        (" ∈ ℝ", False, False, False, False), ("|V|", False, False, False, True),
    ],
    r"t": [("t", False, True, False, False)],
    r"s_t": [("s", False, True, False, False), ("t", False, True, True, False)],
    r"\mathcal{V}_{\text{valid}}(s_t) \subseteq \mathcal{V}": [
        ("V", False, True, False, False), ("valid", False, False, True, False), ("(", False, False, False, False),
        ("s", False, True, False, False), ("t", False, True, True, False), (") ⊆ ", False, False, False, False),
        ("V", False, True, False, False),
    ],
    r"y_t": [("y", False, True, False, False), ("t", False, True, True, False)],
    r"T > 0": [("T", False, True, False, False), (" > 0", False, False, False, False)],
    r"v \notin \mathcal{V}_{\text{valid}}(s_t)": [
        ("v", False, True, False, False), (" ∉ ", False, False, False, False),
        ("V", False, True, False, False), ("valid", False, False, True, False), ("(", False, False, False, False),
        ("s", False, True, False, False), ("t", False, True, True, False), (")", False, False, False, False),
    ],
    r"\exp(-\infty) = 0": [("exp(−∞) = 0", False, False, False, False)],
    r"T = 0{,}1": [("T", False, True, False, False), (" = 0,1", False, False, False, False)],
    r"T": [("T", False, True, False, False)],
    r"K \times K": [("K", False, True, False, False), (" × ", False, False, False, False), ("K", False, True, False, False)],
    r"N": [("N", False, True, False, False)],
    r"K": [("K", False, True, False, False)],
    r"N_c": [("N", False, True, False, False), ("c", False, True, True, False)],
    r"c": [("c", False, True, False, False)],
    r"TP_c": [("TP", False, False, False, False), ("c", False, True, True, False)],
    r"FP_c": [("FP", False, False, False, False), ("c", False, True, True, False)],
    r"FN_c": [("FN", False, False, False, False), ("c", False, True, True, False)],
}

TOKEN_RE = re.compile(r"(\*\*(?:(?!\*\*(?!\*)).)+?\*\*(?!\*)|\*(?:(?!\*).)+?\*|`[^`]+`|\$[^$]+\$)")


def tambah_teks_inline(
    p,
    teks: str,
    font_size: float = 12.0,
    default_bold: bool = False,
    default_italic: bool = False,
) -> None:
    """Mengurai **bold**, *italic* (termasuk bersarang), `code`, dan $inline math$ menjadi run Word yang rapi."""
    pos = 0
    for m in TOKEN_RE.finditer(teks):
        if m.start() > pos:
            r = p.add_run(teks[pos:m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.bold = default_bold
            r.italic = default_italic
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            tambah_teks_inline(
                p, tok[2:-2], font_size=font_size, default_bold=True, default_italic=default_italic
            )
        elif tok.startswith("*") and tok.endswith("*"):
            tambah_teks_inline(
                p, tok[1:-1], font_size=font_size, default_bold=default_bold, default_italic=True
            )
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Courier New"
            # Ukuran sedikit lebih ringkas di dalam tabel agar nama kolom panjang tidak terpotong tengah kata
            code_sz = max(7.8, font_size - 2.0) if font_size <= 10.5 else max(9.5, font_size - 1.5)
            r.font.size = Pt(code_sz)
            r.bold = default_bold
            r.italic = default_italic
        elif tok.startswith("$") and tok.endswith("$"):
            expr = tok[1:-1].strip()
            if expr in INLINE_MATH_MAP:
                for txt, b, it, sub, sup in INLINE_MATH_MAP[expr]:
                    r = p.add_run(txt)
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(font_size)
                    r.bold = b or default_bold
                    r.italic = it or default_italic
                    r.font.subscript = sub
                    r.font.superscript = sup
            else:
                r = p.add_run(expr)
                r.font.name = "Times New Roman"
                r.font.size = Pt(font_size)
                r.bold = default_bold
                r.italic = True
        pos = m.end()

    if pos < len(teks):
        r = p.add_run(teks[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = default_bold
        r.italic = default_italic


def tambah_persamaan_omml(doc: Document, tag: str) -> None:
    """Menambahkan persamaan native Word Equation Editor (OMML) terpusat dengan nomor (3.X) rata kanan."""
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    set_borderless_table(table)

    row = table.rows[0]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    # Kolom 0: Equation (13,4 cm, center) | Kolom 1: Nomor (1,6 cm, right) -> total = 15,0 cm
    c0, c1 = row.cells[0], row.cells[1]
    c0.width = Cm(13.4)
    c1.width = Cm(1.6)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c0, top=40, bottom=40, left=20, right=20)
    set_cell_margins(c1, top=40, bottom=40, left=10, right=0)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(3)
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.line_spacing = 1.15

    omml_inner = OMML_EQUATIONS[tag]
    omml_el = parse_xml(f"<m:oMath {MATH_NS}>{omml_inner}</m:oMath>")
    p0._p.append(omml_el)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(3)
    p1.paragraph_format.space_after = Pt(3)
    p1.paragraph_format.line_spacing = 1.15
    rn = p1.add_run(f"({tag})")
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(12)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)
    p_sp.paragraph_format.line_spacing = 1.0


def tambah_tabel_itpln(doc: Document, caption: str, header: list[str], rows: list[list[str]], col_widths_cm: list[float]) -> None:
    """Membuat tabel resmi ITPLN 2025: 3 garis horizontal tanpa garis vertikal, judul di atas tanpa titik akhir."""
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(10)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.keep_with_next = True
    # Format ITPLN: "Tabel 3.1  Judul Tabel" (2 spasi setelah nomor, tanpa titik akhir)
    cap_clean = re.sub(r"^(Tabel\s+\d+\.\d+)\s+", r"\1  ", caption.strip().rstrip("."))
    tambah_teks_inline(p_cap, cap_clean, font_size=11.0, default_bold=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    set_itpln_3line_table_borders(table)

    for i, w in enumerate(col_widths_cm):
        table.columns[i].width = Cm(w)

    # Header row (garis atas tabel + garis bawah header = 2 dari 3 garis horizontal)
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, text in enumerate(header):
        cell = hdr_row.cells[i]
        cell.width = Cm(col_widths_cm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "F2F4F7")
        set_cell_border_horizontal(cell, top_sz="12", bottom_sz="8")
        set_cell_margins(cell, top=75, bottom=75, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        tambah_teks_inline(p, text.strip(), font_size=10.0, default_bold=True)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        is_last = r_idx == len(rows) - 1
        is_total = any("Total Keseluruhan" in v for v in row_vals)
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            if is_total:
                set_cell_shading(cell, "F8FAFC")
                set_cell_border_horizontal(cell, top_sz="6", bottom_sz="12")
            elif is_last:
                set_cell_border_horizontal(cell, bottom_sz="12")
            set_cell_margins(cell, top=55, bottom=55, left=70, right=70)
            p = cell.paragraphs[0]
            clean_v = val.strip()
            # Rata tengah untuk kolom nomor/kode pendek, rata kanan untuk angka statistik murni
            if c_idx == 0 and len(clean_v) <= 4:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif re.fullmatch(r"\*{0,2}[\d.,]+%?\*{0,2}", clean_v):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            tambah_teks_inline(p, clean_v, font_size=10.0, default_bold=False)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)
    p_sp.paragraph_format.line_spacing = 1.0


def tambah_gambar_itpln(doc: Document, path_png: Path, caption: str) -> None:
    """Menambahkan gambar 300 DPI terpusat (menyesuaikan rasio aspek agar pas 1 halaman bersama caption)."""
    from PIL import Image

    with Image.open(path_png) as im:
        w_px, h_px = im.size
    ratio = h_px / w_px
    # Lebar maksimal 14,4 cm, namun jika gambar tinggi (portrait), batasi tinggi maks 18,5 cm agar muat 1 halaman + caption!
    lebar_cm = 14.4
    if lebar_cm * ratio > 18.2:
        lebar_cm = 18.2 / ratio

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(path_png), width=Cm(lebar_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.15
    cap_clean = caption.strip().strip("*").rstrip(".")
    m = re.match(r"^(Gambar\s+\d+\.\d+)\s+(.+)$", cap_clean)
    if m:
        r1 = p_cap.add_run(m.group(1) + "  ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(11)
        r1.bold = True
        r2 = p_cap.add_run(m.group(2))
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(11)
    else:
        r = p_cap.add_run(cap_clean)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)


# Lebar kolom custom untuk masing-masing dari 7 tabel (total selalu persis 15,0 cm!)
# Dirancang supaya nama kolom/identifier panjang tidak terpotong di tengah kata.
TABLE_COL_WIDTHS: dict[str, list[float]] = {
    "Tabel 3.1": [2.2, 2.7, 7.1, 3.0],
    "Tabel 3.2": [0.8, 2.9, 2.6, 5.9, 2.8],
    "Tabel 3.3": [1.5, 3.2, 7.5, 2.8],
    "Tabel 3.4": [0.8, 4.5, 2.4, 7.3],
    "Tabel 3.5": [0.9, 3.7, 2.6, 2.7, 2.8, 2.3],
    "Tabel 3.6": [0.8, 3.6, 3.2, 3.7, 3.7],
    "Tabel 3.7": [0.9, 3.3, 5.6, 5.2],
}


def bangun_word_dari_markdown() -> Path:
    md_text = PATH_MD.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()
    konfig_gaya_itpln_2025(doc)

    # Halaman 1: Daftar Isi Otomatis
    tambah_toc_halaman_awal(doc)

    # Halaman 2: Judul BAB III resmi ITPLN 2025
    h1 = doc.add_heading("BAB III\nMETODOLOGI PENELITIAN", level=1)
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    i = 0
    in_refs = False
    pending_table_caption: str | None = None

    while i < len(lines):
        line = lines[i].strip()

        # Lewati header judul & catatan metadata awal MD (sudah dicetak rapi di Heading 1)
        if i < 8 and (line.startswith("# ") or line.startswith(">") or line == "---" or not line):
            i += 1
            continue

        if not line or line == "---":
            i += 1
            continue

        # Deteksi bagian Daftar Pustaka Sementara
        if line.startswith("## DAFTAR PUSTAKA"):
            doc.add_page_break()
            h_dp = doc.add_heading("DAFTAR PUSTAKA SEMENTARA (BAB III)", level=1)
            h_dp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            in_refs = True
            i += 1
            continue

        # Catatan miring di bawah judul Daftar Pustaka
        if in_refs and line.startswith("*["):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(10)
            tambah_teks_inline(p, line, font_size=10.5)
            i += 1
            continue

        # Entri Daftar Pustaka [1] .. [47] (hanging indent 1,0 cm)
        if in_refs and re.match(r"^\[\d+\]\s+", line):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-1.0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            tambah_teks_inline(p, line, font_size=11.5)
            i += 1
            continue

        # Heading 2 (## 3.1 ...) — dukung italic untuk istilah asing tanpa bintang mentah
        if line.startswith("## "):
            h2 = doc.add_heading("", level=2)
            tambah_teks_inline(h2, line[3:].strip(), font_size=12.0, default_bold=True)
            i += 1
            continue

        # Heading 3 (### 3.2.1 ...) — dukung italic untuk istilah asing tanpa bintang mentah
        if line.startswith("### "):
            h3 = doc.add_heading("", level=3)
            tambah_teks_inline(h3, line[4:].strip(), font_size=12.0, default_bold=True)
            i += 1
            continue

        # Gambar (![alt](path)) + baris caption miring di bawahnya
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m_img:
            rel_path = m_img.group(2).strip()
            png_path = (DIR_BAB3 / rel_path).resolve()
            cap = m_img.group(1).strip()
            # Cek jika baris non-kosong berikutnya adalah *Gambar 3.X ...*
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Gambar "):
                cap = lines[j].strip()
                i = j + 1
            else:
                i += 1
            tambah_gambar_itpln(doc, png_path, cap)
            continue

        # Caption Tabel (**Tabel 3.X ...**)
        if line.startswith("**Tabel "):
            pending_table_caption = line.strip("*").strip()
            i += 1
            continue

        # Blok Tabel Markdown (| ... |)
        if line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            # Parse header & rows (lewati baris pemisah | --- |)
            parsed = [
                [c.strip() for c in row.strip("|").split("|")]
                for row in tbl_lines
                if not re.fullmatch(r"[\s|:\-]+", row)
            ]
            if len(parsed) >= 2:
                header = parsed[0]
                rows = parsed[1:]
                cap = pending_table_caption or "Tabel"
                pending_table_caption = None
                tbl_key = " ".join(cap.split()[:2])
                widths = TABLE_COL_WIDTHS.get(tbl_key)
                if not widths or len(widths) != len(header):
                    widths = [round(15.0 / len(header), 2)] * len(header)
                tambah_tabel_itpln(doc, cap, header, rows, widths)
            continue

        # Blok Persamaan Display ($$ ... \tag{3.X} $$)
        if line.startswith("$$") and line.endswith("$$"):
            m_tag = re.search(r"\\tag\{([^}]+)\}", line)
            if m_tag and m_tag.group(1) in OMML_EQUATIONS:
                tambah_persamaan_omml(doc, m_tag.group(1))
            i += 1
            continue

        # Daftar bernomor (1. ..., 2. ..., 3. ...)
        m_num = re.match(r"^(\d+\.)\s+(.+)$", line)
        if m_num:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.left_indent = Cm(1.25)
            p.paragraph_format.first_line_indent = Cm(-0.55)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            r_num = p.add_run(m_num.group(1) + " ")
            r_num.font.name = "Times New Roman"
            r_num.font.size = Pt(12)
            r_num.bold = True
            tambah_teks_inline(p, m_num.group(2), font_size=12.0)
            i += 1
            continue

        # Paragraf normal (justify, indentasi baris pertama 1,25 cm, spasi 1,5)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.widow_control = True
        tambah_teks_inline(p, line, font_size=12.0)
        i += 1

    doc.save(str(PATH_DOCX))
    print(f"Berhasil membuat Word ITPLN 2025: {PATH_DOCX}")
    return PATH_DOCX


def ekspor_pdf_dan_update_toc_via_word() -> Path:
    """Memperbarui Daftar Isi Otomatis (TOC) lalu mengekspor .docx ke .pdf via Microsoft Word COM."""
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{str(PATH_DOCX)}')
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) {{
        $toc.Update()
    }}
    $doc.Save()
    $doc.ExportAsFixedFormat('{str(PATH_PDF)}', 17)
    $pages = $doc.ComputeStatistics(2)
    Write-Output "PDF_EXPORT_OK|PAGES=$pages"
    $doc.Close([ref]$false)
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        check=True,
    )
    print(res.stdout.strip())
    if res.stderr.strip():
        print("STDERR:", res.stderr.strip())
    return PATH_PDF


if __name__ == "__main__":
    bangun_word_dari_markdown()
    ekspor_pdf_dan_update_toc_via_word()
