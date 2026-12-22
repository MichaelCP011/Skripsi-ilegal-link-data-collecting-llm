r"""
Generator Dokumen Microsoft Word (.docx) dan PDF (.pdf) Resmi Standar ITPLN 2025
untuk BAB I dan BAB II (PD-A03-2-003-03 Pedoman Tugas Akhir ITPLN 2025):
- Kertas A4 (21 x 29,7 cm) | Margin: Atas 3,5 cm, Kiri 4,0 cm, Kanan 2,0 cm, Bawah 3,5 cm
- Font: Times New Roman 12 pt (isi) & 9,5-10 pt (tabel), spasi 1,5, rata kanan-kiri (justify), indentasi 1,25 cm
- Judul BAB: 14 pt Bold KAPITAL center (jarak 3 baris); Sub-bab: 12 pt Bold Title Case
- Nomor halaman: Tengah bawah (1,5 cm dari tepi bawah)
- Tabel: Resmi 3 garis horizontal TANPA garis vertikal, judul di atas tanpa titik akhir
- Gambar: Resolusi 300 DPI rata tengah, judul di bawah tengah tanpa titik akhir
- Daftar Isi Otomatis (TOC) diperbarui dan diekspor ke PDF via Microsoft Word COM.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
if str(DIR_PROGRAM) not in sys.path:
    sys.path.insert(0, str(DIR_PROGRAM))

from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    konfig_gaya_itpln_2025,
    set_cell_border_horizontal,
    set_cell_margins,
    set_cell_shading,
    set_itpln_3line_table_borders,
    tambah_gambar_itpln,
    tambah_teks_inline,
    tambah_toc_halaman_awal,
)

TABLE_WIDTHS_BAB = {
    # Tabel 2.1: No | Penulis (Tahun) | Fokus & Metode Utama | Hasil Utama | Celah terhadap Penelitian Ini (total 15,0 cm)
    "Tabel 2.1": [0.7, 2.7, 3.8, 3.6, 4.2],
}


def tambah_tabel_kompak_itpln(
    doc: Document,
    caption: str,
    header: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    font_sz: float = 9.0,
) -> None:
    """Tabel resmi ITPLN 2025 (3 garis horizontal tanpa garis vertikal) dengan ukuran ringkas untuk Tabel 2.1."""
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(10)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.keep_with_next = True
    cap_clean = re.sub(r"^(Tabel\s+\d+\.\d+)\s+", r"\1  ", caption.strip().rstrip("."))
    tambah_teks_inline(p_cap, cap_clean, font_size=11.0, default_bold=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    set_itpln_3line_table_borders(table)

    for i, w in enumerate(col_widths_cm):
        table.columns[i].width = Cm(w)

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
        set_cell_margins(cell, top=65, bottom=65, left=55, right=55)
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
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            if is_last:
                set_cell_border_horizontal(cell, bottom_sz="12")
            set_cell_margins(cell, top=45, bottom=45, left=55, right=55)
            p = cell.paragraphs[0]
            clean_v = val.strip()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (c_idx == 0 and len(clean_v) <= 4) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            tambah_teks_inline(p, clean_v, font_size=font_sz, default_bold=False)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)
    p_sp.paragraph_format.line_spacing = 1.0


def bangun_word_bab(path_md: Path, judul_bab: str, label_dp: str) -> Path:
    path_docx = path_md.with_suffix(".docx")
    dir_md = path_md.parent
    lines = path_md.read_text(encoding="utf-8").splitlines()

    doc = Document()
    konfig_gaya_itpln_2025(doc)
    tambah_toc_halaman_awal(doc)

    h1 = doc.add_heading(judul_bab, level=1)
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    i = 0
    in_refs = False
    pending_table_caption: str | None = None

    while i < len(lines):
        line = lines[i].strip()
        if i < 5 and (line.startswith("# ") or not line or line == "---"):
            i += 1
            continue
        if not line or line == "---":
            i += 1
            continue

        if line.startswith("## DAFTAR PUSTAKA"):
            h_dp = doc.add_heading(label_dp, level=1)
            h_dp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            h_dp.paragraph_format.page_break_before = True
            in_refs = True
            i += 1
            continue

        if in_refs and line.startswith("*["):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(10)
            tambah_teks_inline(p, line, font_size=10.5)
            i += 1
            continue

        if in_refs and re.match(r"^\[\d+\]\s+", line):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-1.0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(5)
            tambah_teks_inline(p, line, font_size=11.0)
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
            png_path = (dir_md / rel_path).resolve()
            cap = m_img.group(1).strip()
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

        if line.startswith("**Tabel "):
            pending_table_caption = line.strip("*").strip()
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
                header = parsed[0]
                rows = parsed[1:]
                cap = pending_table_caption or "Tabel"
                pending_table_caption = None
                tbl_key = " ".join(cap.split()[:2])
                widths = TABLE_WIDTHS_BAB.get(tbl_key) or [round(15.0 / len(header), 2)] * len(header)
                tambah_tabel_kompak_itpln(doc, cap, header, rows, widths, font_sz=9.0)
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

    doc.save(str(path_docx))
    print(f"Word tersimpan: {path_docx}")
    return path_docx


def ekspor_batch_pdf_word(daftar_docx: list[Path]) -> None:
    """Memperbarui TOC dan mengekspor seluruh file Word ke PDF dalam satu sesi Microsoft Word COM."""
    blok_docs = []
    for p_docx in daftar_docx:
        p_pdf = p_docx.with_suffix(".pdf")
        blok_docs.append(f"""
    $doc = $word.Documents.Open('{str(p_docx)}')
    $doc.Fields.Update() | Out-Null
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
{''.join(blok_docs)}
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
    targets = [
        (
            DIR_DRAFT / "BAB I" / "BAB_I_2026-12-22.md",
            "BAB I\nPENDAHULUAN",
            "DAFTAR PUSTAKA SEMENTARA (BAB I)",
        ),
        (
            DIR_DRAFT / "BAB II" / "BAB_II_2026-12-22.md",
            "BAB II\nTINJAUAN PUSTAKA",
            "DAFTAR PUSTAKA SEMENTARA (BAB II)",
        ),
    ]
    hasil_docx = [bangun_word_bab(md, judul, dp) for md, judul, dp in targets]
    ekspor_batch_pdf_word(hasil_docx)


if __name__ == "__main__":
    main()
