r"""
Kompiler Lengkap Skripsi Resmi Standar ITPLN 2025 (PD-A03-2-003-03):
1. Menghasilkan dokumen Word (.docx) dan PDF (.pdf) mandiri untuk BAB IV dan BAB V.
2. Menggabungkan BAB I, BAB II, BAB III, BAB IV, dan BAB V menjadi satu naskah utuh di:
   `D:\SKRIPSI\Draft_Skripsi\FINAL\versi-1 22 Desember 2026.{md,docx,pdf}`
   dengan:
   - Penyatuan dan penomoran ulang sitasi IEEE secara otomatis dan ketat sekuensial [1]..[N]
   - Halaman Sampul ITPLN 2025 + Bagian Awal bernomor Romawi (Daftar Isi, Daftar Tabel, Daftar Gambar otomatis)
   - Bagian Isi bernomor Arab mulai halaman 1 (BAB I s.d. BAB V + Daftar Pustaka Terpadu)
   - Seluruh 13 persamaan native Word Equation Editor (OMML) (3.1)-(3.13)
   - Seluruh 10 gambar 300 DPI (Gambar 2.1, Gambar 3.1-3.4, Gambar 4.1-4.5)
   - Seluruh 16 tabel 3-garis resmi ITPLN tanpa garis vertikal (Tabel 2.1, 3.1-3.7, 4.1-4.8).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_FINAL = DIR_DRAFT / "FINAL"
DIR_GAMBAR = DIR_DRAFT / "Gambar"
DIR_FINAL.mkdir(parents=True, exist_ok=True)

if str(DIR_PROGRAM) not in sys.path:
    sys.path.insert(0, str(DIR_PROGRAM))

from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    INLINE_MATH_MAP,
    OMML_EQUATIONS,
    konfig_gaya_itpln_2025,
    set_cell_border_horizontal,
    set_cell_margins,
    set_cell_shading,
    set_itpln_3line_table_borders,
    tambah_nomor_halaman_tengah_bawah,
    tambah_persamaan_omml,
    tambah_teks_inline,
    tambah_toc_halaman_awal,
)

# Perluas INLINE_MATH_MAP agar simbol statistik BAB IV & BAB V tampil rapi tanpa LaTeX mentah
INLINE_MATH_MAP.update({
    r"N = 250": [("N", False, True, False, False), (" = 250", False, False, False, False)],
    r"\alpha = 0{,}05": [("α", False, True, False, False), (" = 0,05", False, False, False, False)],
    r"n_{10}": [("n", False, True, False, False), ("10", False, False, True, False)],
    r"n_{01}": [("n", False, True, False, False), ("01", False, False, True, False)],
    r"\chi^2": [("χ", False, True, False, False), ("2", False, False, False, True)],
    r"p = 0{,}0192 < 0{,}05": [("p", False, True, False, False), (" = 0,0192 < 0,05", False, False, False, False)],
    r"p = 0{,}0042 < 0{,}01": [("p", False, True, False, False), (" = 0,0042 < 0,01", False, False, False, False)],
    r"p = 0{,}00028": [("p", False, True, False, False), (" = 0,00028", False, False, False, False)],
    r"p = 0{,}00154": [("p", False, True, False, False), (" = 0,00154", False, False, False, False)],
    r"p = 0{,}0192": [("p", False, True, False, False), (" = 0,0192", False, False, False, False)],
    r"p = 0{,}0042": [("p", False, True, False, False), (" = 0,0042", False, False, False, False)],
    r"p = 0{,}0015": [("p", False, True, False, False), (" = 0,0015", False, False, False, False)],
    r"\ge 3": [("≥ 3", False, False, False, False)],
    r"n = 3": [("n", False, True, False, False), (" = 3", False, False, False, False)],
    r"n = 4": [("n", False, True, False, False), (" = 4", False, False, False, False)],
})

# Lebar kolom resmi (total persis 15,0 cm) untuk seluruh 16 tabel BAB II, III, dan IV
ALL_TABLE_WIDTHS: dict[str, tuple[list[float], float]] = {
    "Tabel 2.1": ([0.7, 2.7, 3.8, 3.6, 4.2], 9.0),
    "Tabel 3.1": ([2.2, 2.7, 7.1, 3.0], 10.0),
    "Tabel 3.2": ([0.8, 2.9, 2.6, 5.9, 2.8], 9.5),
    "Tabel 3.3": ([1.5, 3.2, 7.5, 2.8], 10.0),
    "Tabel 3.4": ([0.8, 4.5, 2.4, 7.3], 9.5),
    "Tabel 3.5": ([0.9, 3.7, 2.6, 2.7, 2.8, 2.3], 9.5),
    "Tabel 3.6": ([0.8, 3.6, 3.2, 3.7, 3.7], 9.5),
    "Tabel 3.7": ([0.9, 3.3, 5.6, 5.2], 9.5),
    "Tabel 4.1": ([0.7, 2.8, 6.7, 2.6, 2.2], 9.5),
    "Tabel 4.2": ([0.7, 2.5, 1.5, 1.6, 1.6, 1.8, 5.3], 9.0),
    "Tabel 4.3": ([0.7, 2.6, 3.6, 3.3, 2.6, 2.2], 9.5),
    "Tabel 4.4": ([0.9, 4.2, 1.4, 1.4, 1.5, 1.5, 1.4, 1.3, 1.4], 8.2),
    "Tabel 4.5": ([2.7, 1.3, 1.5, 1.5, 1.6, 1.5, 1.5, 1.7, 1.7], 8.5),
    "Tabel 4.6": ([0.7, 4.0, 2.4, 1.5, 1.5, 1.5, 1.7, 1.7], 8.5),
    "Tabel 4.7": ([0.7, 3.4, 5.7, 5.2], 9.5),
    "Tabel 4.8": ([0.7, 4.0, 1.4, 1.7, 7.2], 9.0),
}

NAMA_VERSI = "versi-1 22 Desember 2026"

DAFTAR_BAB = [
    ("BAB I", "BAB I\nPENDAHULUAN", DIR_DRAFT / "BAB I" / "BAB_I_2026-12-22.md"),
    ("BAB II", "BAB II\nTINJAUAN PUSTAKA", DIR_DRAFT / "BAB II" / "BAB_II_2026-12-22.md"),
    ("BAB III", "BAB III\nMETODOLOGI PENELITIAN", DIR_DRAFT / "BAB III" / "BAB_III_2026-12-16.md"),
    ("BAB IV", "BAB IV\nHASIL DAN PEMBAHASAN", DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-22.md"),
    ("BAB V", "BAB V\nPENUTUP", DIR_DRAFT / "BAB V" / "BAB_V_2026-12-22.md"),
]


# ==============================================================================
# 1. PENYATUAN & PENOMORAN ULANG SITASI IEEE TERPADU [1]..[N]
# ==============================================================================
def kunci_kanonikal_pustaka(teks_entri: str) -> str:
    """Menentukan kunci identitas unik entri pustaka (berbasis DOI, arXiv, nomor UU/SP, atau judul)."""
    low = teks_entri.lower()
    m_doi = re.search(r"doi:\s*(10\.\d{4,9}/[^\s,]+)", low)
    if m_doi:
        return "doi:" + m_doi.group(1).rstrip(".")
    m_arxiv = re.search(r"arxiv:(\d{4}\.\d{4,5})", low)
    if m_arxiv:
        return "arxiv:" + m_arxiv.group(1)
    m_sp = re.search(r"sp\s+\d+/[a-z0-9/]+", low)
    if m_sp:
        return "sp:" + re.sub(r"\s+", "", m_sp.group(0))
    m_uu = re.search(r"undang-undang nomor\s+(\d+)\s+tahun\s+(\d{4})", low)
    if m_uu:
        return f"uu:{m_uu.group(1)}_{m_uu.group(2)}"
    m_judul_kutip = re.search(r'"([^"]{12,})"', teks_entri)
    if m_judul_kutip:
        return "title:" + re.sub(r"[^a-z0-9]+", "", m_judul_kutip.group(1).lower())[:55]
    m_judul_miring = re.search(r"\*([^*]{12,})\*", teks_entri)
    if m_judul_miring:
        return "it:" + re.sub(r"[^a-z0-9]+", "", m_judul_miring.group(1).lower())[:55]
    return "raw:" + re.sub(r"[^a-z0-9]+", "", low)[:60]


def format_daftar_id_ieee(ids: list[int]) -> str:
    """Memformat daftar nomor global ke gaya IEEE rapi, mis. [8]–[11] atau [8], [12]."""
    uniq: list[int] = []
    for x in ids:
        if x not in uniq:
            uniq.append(x)
    # Cek jika urut naik berturut-turut >= 3 item -> rentang [a]–[b]
    if len(uniq) >= 3 and uniq == list(range(uniq[0], uniq[0] + len(uniq))):
        return f"[{uniq[0]}]–[{uniq[-1]}]"
    return ", ".join(f"[{x}]" for x in uniq)


def gabung_dan_nomor_ulang_skripsi() -> tuple[list[tuple[str, str, str]], list[str]]:
    """
    Membaca BAB I-V, menyatukan seluruh sitasi IEEE secara sekuensial [1]..[N],
    dan mengembalikan:
      - daftar (kode_bab, judul_bab, body_md_ternomor_ulang)
      - daftar entri Daftar Pustaka Terpadu berurut [1]..[N]
    """
    global_key_to_id: dict[str, int] = {}
    global_entries: list[str] = []
    hasil_bab: list[tuple[str, str, str]] = []

    # Regex menangkap rentang [a]–[b] / [a]-[b] maupun sitasi tunggal [a]
    pat_cite = re.compile(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?")

    for kode_bab, judul_bab, path_md in DAFTAR_BAB:
        raw = path_md.read_text(encoding="utf-8")
        body, _, refs_part = raw.partition("## DAFTAR PUSTAKA")

        # Bersihkan header pembuka bab (# BAB X / blockquote metadata) dari body agar konsisten
        body_lines = body.splitlines()
        cleaned_lines: list[str] = []
        skip_top = True
        for ln in body_lines:
            s = ln.strip()
            if skip_top:
                if not s or s.startswith("# ") or s.startswith(">") or s == "---":
                    continue
                skip_top = False
            cleaned_lines.append(ln)
        body_clean = "\n".join(cleaned_lines).strip()
        # Hapus garis pemisah --- tepat di ujung bab sebelum daftar pustaka
        body_clean = re.sub(r"\n+---\s*$", "", body_clean).strip()

        # Ekstrak peta sitasi lokal bab ini: local_num -> teks_entri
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
                    raise ValueError(f"Sitasi [{local_n}] di {kode_bab} tidak ditemukan pada Daftar Pustaka bab tersebut!")
                k_kan = kunci_kanonikal_pustaka(entri)
                if k_kan not in global_key_to_id:
                    gid = len(global_entries) + 1
                    global_key_to_id[k_kan] = gid
                    global_entries.append(entri)
                else:
                    gid = global_key_to_id[k_kan]
                    # Pilih teks entri yang lebih informatif (mis. memiliki DOI) jika panjang lebih lengkap
                    if len(entri) > len(global_entries[gid - 1]):
                        global_entries[gid - 1] = entri
                global_ids.append(gid)
            return format_daftar_id_ieee(global_ids)

        body_renum = pat_cite.sub(ganti_sitasi, body_clean)
        hasil_bab.append((kode_bab, judul_bab, body_renum))

    return hasil_bab, global_entries


# ==============================================================================
# 2. HELPER DOKUMEN WORD ITPLN 2025 (COVER, SECTION ROMAWI/ARAB, DAFTAR TABEL/GAMBAR)
# ==============================================================================
def atur_format_halaman_section(section, fmt: str = "decimal", start: int | None = None) -> None:
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))


def pastikan_gaya_caption_daftar(doc: Document) -> None:
    """Membuat gaya khusus CaptionTabel dan CaptionGambar agar Daftar Tabel & Gambar terisi otomatis oleh Word."""
    for nama, align in (("CaptionTabel", WD_ALIGN_PARAGRAPH.LEFT), ("CaptionGambar", WD_ALIGN_PARAGRAPH.CENTER)):
        if nama not in doc.styles:
            st = doc.styles.add_style(nama, 1)  # WD_STYLE_TYPE.PARAGRAPH = 1
            st.font.name = "Times New Roman"
            st.font.size = Pt(11)
            st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
            st.paragraph_format.alignment = align
            st.paragraph_format.line_spacing = 1.15


def tambah_field_toc(doc: Document, judul: str, instr_code: str, placeholder: str, page_break_after: bool = True) -> None:
    p_j = doc.add_paragraph()
    p_j.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_j.paragraph_format.space_before = Pt(0)
    p_j.paragraph_format.space_after = Pt(18)
    p_j.paragraph_format.line_spacing = 1.15
    r = p_j.add_run(judul)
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
    instr.text = instr_code
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_text = OxmlElement("w:t")
    fld_text.text = placeholder
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for node in (fld_begin, instr, fld_sep, fld_text, fld_end):
        run._r.append(node)

    if page_break_after:
        doc.add_page_break()


def tambah_halaman_sampul_itpln(doc: Document) -> None:
    """Halaman Sampul Draf Resmi ITPLN 2025 (judul 15 kata piramida terbalik 3 baris, TNR 16 pt Bold)."""
    def p_center(teks: str, sz: float, bold: bool = True, before: float = 0, after: float = 6, italic: bool = False):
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

    p_center("SKRIPSI", 16, True, before=6, after=28)
    p_center(
        "PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI\n"
        "OTOMATIS KATEGORI SITUS WEB BERDASARKAN\n"
        "URL DAN KONTEN HALAMAN",
        13.0, True, before=0, after=36,
    )
    p_center("DRAF GABUNGAN LENGKAP — VERSI 1 (22 DESEMBER 2026)", 11, False, before=0, after=48, italic=True)
    p_center("DISUSUN OLEH:", 12, True, before=12, after=8)
    p_center("MICHAEL CHRISTIA PUTRA", 12, True, before=0, after=4)
    p_center("NIM. 202331203", 12, True, before=0, after=54)
    p_center("DOSEN PEMBIMBING:", 12, True, before=0, after=6)
    p_center("Dr. Efy Yosrita, S.Si., M.Kom", 12, False, before=0, after=64)
    p_center(
        "PROGRAM STUDI SARJANA TEKNIK INFORMATIKA\n"
        "FAKULTAS TELEMATIKA ENERGI\n"
        "INSTITUT TEKNOLOGI PLN\n"
        "JAKARTA\n"
        "2026",
        14, True, before=24, after=0,
    )


def tambah_bookmark_pada_paragraf(p, nama_bm: str, bm_id: int) -> None:
    """Menyisipkan bookmark Word agar field PAGEREF di Daftar Tabel/Gambar menampilkan nomor halaman asli."""
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bm_id))
    start.set(qn("w:name"), nama_bm)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bm_id))
    p._p.insert(0, start)
    p._p.append(end)


def tambah_daftar_berbasis_pageref(doc: Document, judul: str, item_list: list[tuple[str, str]], page_break_after: bool = True) -> None:
    """Membuat Daftar Tabel / Daftar Gambar resmi dengan tab titik-titik & field PAGEREF otomatis Microsoft Word."""
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER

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

        # Tulis teks caption (tanpa bold berlebih, italic istilah asing tetap terjaga)
        tambah_teks_inline(p, teks_label, font_size=11.0, default_bold=False)
        r_tab = p.add_run("\t")
        r_tab.font.name = "Times New Roman"
        r_tab.font.size = Pt(11.0)

        # Sisipkan field PAGEREF bm_name \h (otomatis diperbarui oleh Word COM!)
        run = p.add_run()
        run.font.name = "Times New Roman"
        run.font.size = Pt(11.0)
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
            run._r.append(node)

    if page_break_after:
        doc.add_page_break()


def tambah_tabel_resmi(
    doc: Document,
    caption: str,
    header: list[str],
    rows: list[list[str]],
    pakai_gaya_daftar: bool,
    bm_counter: list[int] | None = None,
    daftar_tabel_out: list[tuple[str, str]] | None = None,
) -> None:
    tbl_key = " ".join(caption.split()[:2])
    widths, font_sz = ALL_TABLE_WIDTHS.get(tbl_key, ([round(15.0 / len(header), 2)] * len(header), 9.5))
    if len(widths) != len(header):
        widths = [round(15.0 / len(header), 2)] * len(header)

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
        tambah_bookmark_pada_paragraf(p_cap, bm_name, bm_counter[0])
        daftar_tabel_out.append((bm_name, cap_clean))

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    set_itpln_3line_table_borders(table)

    for i, w in enumerate(widths):
        table.columns[i].width = Cm(w)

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
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        tambah_teks_inline(p, text.strip(), font_size=font_sz, default_bold=True)

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        is_last = r_idx == len(rows) - 1
        is_total = any(
            k in v for v in row_vals for k in ("Total Keseluruhan", "Total Ketidaksesuaian", "Macro Average", "Weighted Average")
        )
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            if is_total:
                set_cell_shading(cell, "F8FAFC")
                set_cell_border_horizontal(cell, top_sz="6", bottom_sz="12" if is_last else None)
            elif is_last:
                set_cell_border_horizontal(cell, bottom_sz="12")
            set_cell_margins(cell, top=45, bottom=45, left=45, right=45)
            p = cell.paragraphs[0]
            clean_v = val.strip()
            if c_idx == 0 and len(clean_v) <= 5:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif re.fullmatch(r"\*{0,2}[\d.,/%+\-\s]+(\s*\(.*\))?\*{0,2}", clean_v) and any(ch.isdigit() for ch in clean_v) and len(clean_v) <= 18:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif clean_v in ("Ya", "Tidak", "-"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            tambah_teks_inline(p, clean_v, font_size=font_sz, default_bold=False)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)
    p_sp.paragraph_format.line_spacing = 1.0


def tambah_gambar_resmi(
    doc: Document,
    path_png: Path,
    caption: str,
    pakai_gaya_daftar: bool,
    bm_counter: list[int] | None = None,
    daftar_gambar_out: list[tuple[str, str]] | None = None,
) -> None:
    from PIL import Image

    with Image.open(path_png) as im:
        w_px, h_px = im.size
    ratio = h_px / w_px
    lebar_cm = 14.4
    if lebar_cm * ratio > 18.0:
        lebar_cm = 18.0 / ratio

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(path_png), width=Cm(lebar_cm))

    p_cap = doc.add_paragraph(style="CaptionGambar" if pakai_gaya_daftar else "Normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.first_line_indent = Cm(0)
    cap_clean = re.sub(r"^\*|\*$", "", caption.strip()).rstrip(".")
    m = re.match(r"^(Gambar\s+\d+\.\d+)\s+(.+)$", cap_clean)
    if m:
        r1 = p_cap.add_run(m.group(1) + "  ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(11)
        r1.bold = True
        r2 = p_cap.add_run(m.group(2))
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(11)
        label_daftar = f"{m.group(1)}  {m.group(2)}"
    else:
        r = p_cap.add_run(cap_clean)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        label_daftar = cap_clean

    if pakai_gaya_daftar and bm_counter is not None and daftar_gambar_out is not None:
        bm_counter[0] += 1
        bm_name = f"bm_gbr_{bm_counter[0]}"
        tambah_bookmark_pada_paragraf(p_cap, bm_name, bm_counter[0])
        daftar_gambar_out.append((bm_name, label_daftar))


def render_blok_markdown_ke_doc(
    doc: Document,
    md_text: str,
    base_dir_gambar: Path,
    pakai_gaya_daftar: bool = False,
    bm_counter: list[int] | None = None,
    daftar_tabel_out: list[tuple[str, str]] | None = None,
    daftar_gambar_out: list[tuple[str, str]] | None = None,
) -> None:
    """Merender isi satu bab Markdown (heading, tabel, gambar, persamaan OMML, daftar, paragraf) ke Word."""
    lines = md_text.splitlines()
    i = 0
    pending_table_caption: str | None = None

    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1
            continue

        if line.startswith("## "):
            h2 = doc.add_heading("", level=2)
            tambah_teks_inline(h2, line[3:].strip(), font_size=12.0, default_bold=True)
            i += 1
            continue

        if line.startswith("### "):
            h3 = doc.add_heading("", level=3)
            tambah_teks_inline(h3, line[4:].strip(), font_size=12.0, default_bold=True)
            i += 1
            continue

        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m_img:
            rel_path = m_img.group(2).strip()
            png_path = (base_dir_gambar / rel_path).resolve()
            if not png_path.exists():
                png_path = (DIR_GAMBAR / Path(rel_path).name).resolve()
            cap = m_img.group(1).strip()
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("*Gambar "):
                cap = lines[j].strip()
                i = j + 1
            else:
                i += 1
            tambah_gambar_resmi(
                doc, png_path, cap, pakai_gaya_daftar=pakai_gaya_daftar,
                bm_counter=bm_counter, daftar_gambar_out=daftar_gambar_out,
            )
            continue

        if line.startswith("**Tabel "):
            pending_table_caption = re.sub(r"^\*\*|\*\*$", "", line).strip()
            i += 1
            continue

        if line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            parsed = [
                [c.strip() for c in row.strip("|").split("|")]
                for row in tbl_lines
                if not re.fullmatch(r"[\s|:\-]+", row)
            ]
            if len(parsed) >= 2:
                cap = pending_table_caption or "Tabel"
                pending_table_caption = None
                tambah_tabel_resmi(
                    doc, cap, parsed[0], parsed[1:], pakai_gaya_daftar=pakai_gaya_daftar,
                    bm_counter=bm_counter, daftar_tabel_out=daftar_tabel_out,
                )
            continue

        if line.startswith("$$") and line.endswith("$$"):
            m_tag = re.search(r"\\tag\{([^}]+)\}", line)
            if m_tag and m_tag.group(1) in OMML_EQUATIONS:
                tambah_persamaan_omml(doc, m_tag.group(1))
            i += 1
            continue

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

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.widow_control = True
        tambah_teks_inline(p, line, font_size=12.0)
        i += 1


def tambah_daftar_pustaka_ke_doc(doc: Document, judul_dp: str, catatan: str | None, entri_list: list[str]) -> None:
    h_dp = doc.add_heading(judul_dp, level=1)
    h_dp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_dp.paragraph_format.page_break_before = True

    if catatan:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(10)
        tambah_teks_inline(p, catatan, font_size=10.5)

    for idx, entri in enumerate(entri_list, start=1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        tambah_teks_inline(p, f"[{idx}] {entri}", font_size=11.0)


def bangun_bab_mandiri(path_md: Path, judul_bab: str, label_dp: str | None) -> Path:
    """Membangun Word (.docx) mandiri untuk BAB IV atau BAB V."""
    raw = path_md.read_text(encoding="utf-8")
    body, _, refs_part = raw.partition("## DAFTAR PUSTAKA")
    body_clean = "\n".join(
        ln for idx, ln in enumerate(body.splitlines())
        if not (idx < 4 and (ln.strip().startswith("# ") or not ln.strip()))
    ).strip()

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
    print(f"Word mandiri tersimpan: {path_docx}")
    return path_docx


def bangun_final_gabungan() -> tuple[Path, Path, int]:
    """Menyusun FINAL/versi-1 22 Desember 2026.{md,docx} dengan penomoran sitasi IEEE terpadu."""
    hasil_bab, global_entries = gabung_dan_nomor_ulang_skripsi()

    # 1. Tulis berkas Markdown gabungan utuh
    md_parts: list[str] = [
        "# PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI OTOMATIS KATEGORI SITUS WEB BERDASARKAN URL DAN KONTEN HALAMAN\n",
        "> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 — `FINAL / versi-1 22 Desember 2026`  ",
        "> **Penyusun:** MICHAEL CHRISTIA PUTRA (NIM. 202331203)  ",
        "> **Dosen Pembimbing:** Dr. Efy Yosrita, S.Si., M.Kom  ",
        "> **Standar Format:** `PD-A03-2-003-03` Pedoman Tugas Akhir Institut Teknologi PLN (ITPLN) 2025  ",
        f"> **Cakupan:** BAB I s.d. BAB V + Daftar Pustaka Terpadu ({len(global_entries)} pustaka IEEE terverifikasi, termasuk 7 karya ilmiah dosen ITPLN)\n",
        "---\n",
    ]
    for kode_bab, judul_bab, body_md in hasil_bab:
        baris_j = judul_bab.replace("\n", " — ")
        md_parts.append(f"# {baris_j}\n")
        md_parts.append(body_md + "\n\n---\n")

    md_parts.append("# DAFTAR PUSTAKA\n")
    for idx, entri in enumerate(global_entries, start=1):
        md_parts.append(f"[{idx}] {entri}\n")

    path_final_md = DIR_FINAL / f"{NAMA_VERSI}.md"
    path_final_md.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"Markdown FINAL tersimpan: {path_final_md} ({len(global_entries)} pustaka terpadu)")

    # Verifikasi sekuensial sitasi pada Markdown gabungan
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
    print(f"Audit Sitasi Terpadu FINAL: unik={len(seen)}/{len(global_entries)}, lompat={jumps}")
    assert len(seen) == len(global_entries) and not jumps, f"Audit sitasi gagal: {len(seen)} vs {len(global_entries)}, jumps={jumps}"

    # 2. Bangun Microsoft Word FINAL resmi ITPLN 2025 (3 Section: Sampul tanpa nomor -> Bagian Awal Romawi -> Isi Arab mulai 1)
    doc = Document()
    konfig_gaya_itpln_2025(doc)
    pastikan_gaya_caption_daftar(doc)

    # Section 0: Halaman Sampul (tanpa nomor halaman di footer!)
    sec_cover = doc.sections[0]
    sec_cover.different_first_page_header_footer = True
    tambah_halaman_sampul_itpln(doc)

    # Section 1: Bagian Awal (nomor halaman Romawi kecil i, ii, iii...)
    sec_awal = doc.add_section(WD_SECTION_START.NEW_PAGE)
    sec_awal.page_width = Cm(21.0)
    sec_awal.page_height = Cm(29.7)
    sec_awal.top_margin = Cm(3.5)
    sec_awal.left_margin = Cm(4.0)
    sec_awal.right_margin = Cm(2.0)
    sec_awal.bottom_margin = Cm(3.5)
    sec_awal.different_first_page_header_footer = False
    sec_awal.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_awal)
    atur_format_halaman_section(sec_awal, fmt="lowerRoman", start=1)

    # Pra-ekstrak urutan bookmark Tabel & Gambar persis seperti yang akan dirender pada BAB I-V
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

    # Rapatkan gaya TOC 1/2/3 agar Daftar Isi muat rapi dalam 2 halaman tanpa 1 baris yatim di halaman iii
    for toc_st_name in ("TOC 1", "TOC 2", "TOC 3"):
        if toc_st_name in doc.styles:
            st_t = doc.styles[toc_st_name]
            st_t.font.name = "Times New Roman"
            st_t.font.size = Pt(11)
            st_t.paragraph_format.line_spacing = 1.15
            st_t.paragraph_format.space_before = Pt(2 if toc_st_name == "TOC 1" else 0)
            st_t.paragraph_format.space_after = Pt(2)

    tambah_field_toc(
        doc, "DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u',
        "Daftar Isi diperbarui otomatis oleh Microsoft Word.", page_break_after=True,
    )
    tambah_daftar_berbasis_pageref(doc, "DAFTAR TABEL", pra_tabel, page_break_after=True)
    tambah_daftar_berbasis_pageref(doc, "DAFTAR GAMBAR", pra_gambar, page_break_after=False)

    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    doc.settings.element.append(update_fields)

    # Section 2: Bagian Isi & Daftar Pustaka (nomor halaman Arab mulai 1)
    sec_isi = doc.add_section(WD_SECTION_START.NEW_PAGE)
    sec_isi.page_width = Cm(21.0)
    sec_isi.page_height = Cm(29.7)
    sec_isi.top_margin = Cm(3.5)
    sec_isi.left_margin = Cm(4.0)
    sec_isi.right_margin = Cm(2.0)
    sec_isi.bottom_margin = Cm(3.5)
    sec_isi.different_first_page_header_footer = False
    sec_isi.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_isi)
    atur_format_halaman_section(sec_isi, fmt="decimal", start=1)

    bm_counter_real = [100]
    tbl_check: list[tuple[str, str]] = []
    gbr_check: list[tuple[str, str]] = []
    for idx_bab, (kode_bab, judul_bab, body_md) in enumerate(hasil_bab):
        h1 = doc.add_heading(judul_bab, level=1)
        h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if idx_bab > 0:
            h1.paragraph_format.page_break_before = True
        render_blok_markdown_ke_doc(
            doc, body_md, base_dir_gambar=DIR_GAMBAR, pakai_gaya_daftar=True,
            bm_counter=bm_counter_real, daftar_tabel_out=tbl_check, daftar_gambar_out=gbr_check,
        )
    assert [x[0] for x in pra_tabel] == [x[0] for x in tbl_check], "Bookmark Tabel tidak sinkron!"
    assert [x[0] for x in pra_gambar] == [x[0] for x in gbr_check], "Bookmark Gambar tidak sinkron!"

    tambah_daftar_pustaka_ke_doc(doc, "DAFTAR PUSTAKA", None, global_entries)

    path_final_docx = DIR_FINAL / f"{NAMA_VERSI}.docx"
    doc.save(str(path_final_docx))
    print(f"Word FINAL tersimpan: {path_final_docx}")
    return path_final_md, path_final_docx, len(global_entries)


def ekspor_semua_pdf_word(daftar_docx: list[Path]) -> None:
    blok = []
    for p_docx in daftar_docx:
        p_pdf = p_docx.with_suffix(".pdf")
        blok.append(f"""
    $doc = $word.Documents.Open('{str(p_docx)}')
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
    foreach ($tof in $doc.TablesOfFigures) {{ $tof.Update() }}
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) {{ $toc.Update() }}
    $doc.Save()
    $doc.ExportAsFixedFormat('{str(p_pdf)}', 17)
    $pages = $doc.ComputeStatistics(2)
    Write-Output "PDF_OK|{p_pdf.name}|PAGES=$pages"
    $doc.Close([ref]$false)
""")
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
{''.join(blok)}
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


def main() -> None:
    docx_bab4 = bangun_bab_mandiri(
        DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-22.md",
        "BAB IV\nHASIL DAN PEMBAHASAN",
        "DAFTAR PUSTAKA SEMENTARA (BAB IV)",
    )
    docx_bab5 = bangun_bab_mandiri(
        DIR_DRAFT / "BAB V" / "BAB_V_2026-12-22.md",
        "BAB V\nPENUTUP",
        None,
    )
    _, docx_final, _ = bangun_final_gabungan()
    ekspor_semua_pdf_word([docx_bab4, docx_bab5, docx_final])


if __name__ == "__main__":
    main()
