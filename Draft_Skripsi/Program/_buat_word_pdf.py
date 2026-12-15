"""
Generator dokumen Microsoft Word (.docx) formal standar skripsi Indonesia untuk BAB III:
- Kertas A4 (21 x 29,7 cm), Margin: Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm
- Font: Times New Roman 12 pt (isi) / 10 pt (tabel), spasi 1,5, rata kanan-kiri (justify)
- Daftar Isi Otomatis (Word TOC Field) + nomor halaman di footer kanan bawah
- Gaya penulisan natural sudut pandang orang pertama ("saya"), bebas AI-slop
- 5 diagram resolusi tinggi (1 flowchart formal bersimbol baku + 4 diagram alur rinci) & 4 tabel formal
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

DIR_DRAFT = Path(__file__).resolve().parent
DIR_GAMBAR = DIR_DRAFT / "gambar"
NAMA_BASE = "BAB_III_2026-12-12"


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=95, right=95) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = "444444") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def tambah_toc_field(doc: Document) -> None:
    p_judul = doc.add_paragraph()
    p_judul.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_judul.paragraph_format.space_before = Pt(0)
    p_judul.paragraph_format.space_after = Pt(14)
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
    fld_text.text = "Klik kanan lalu pilih 'Update Field' di Microsoft Word untuk memperbarui Daftar Isi."

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_text)
    run._r.append(fld_end)

    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)

    doc.add_page_break()


def tambah_nomor_halaman_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def konfig_gaya_dokumen(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(4.0)
    section.left_margin = Cm(4.0)
    section.bottom_margin = Cm(3.0)
    section.right_margin = Cm(3.0)
    tambah_nomor_halaman_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)

    for lvl, size, align, before, after in (
        ("Heading 1", 14, WD_ALIGN_PARAGRAPH.CENTER, 0, 12),
        ("Heading 2", 12, WD_ALIGN_PARAGRAPH.LEFT, 12, 6),
        ("Heading 3", 12, WD_ALIGN_PARAGRAPH.LEFT, 8, 4),
    ):
        st = doc.styles[lvl]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        st.paragraph_format.alignment = align
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True


def tambah_paragraf(doc: Document, segmen: list[tuple[str, bool, bool]], indent_pertama: bool = True) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    if indent_pertama:
        p.paragraph_format.first_line_indent = Cm(1.25)
    for teks, b, it in segmen:
        r = p.add_run(teks)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.bold = b
        r.italic = it


def tambah_poin(doc: Document, label_tebal: str, isi: str, nomor: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)

    awalan = f"{nomor} " if nomor else "• "
    r0 = p.add_run(awalan)
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(12)
    r0.bold = bool(nomor)

    if label_tebal:
        r1 = p.add_run(label_tebal)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(12)
        r1.bold = True

    r2 = p.add_run(isi)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12)


def tambah_gambar(doc: Document, path_png: Path, caption: str, lebar_cm: float = 13.8) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(path_png), width=Cm(lebar_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.15
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11)
    rc.italic = True


def tambah_tabel(
    doc: Document,
    caption: str,
    header: list[str],
    rows: list[list[str]],
    lebar_kolom_cm: list[float],
) -> None:
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11)
    rc.bold = True

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    table._tbl.tblPr.append(tblLayout)
    for i, w_cm in enumerate(lebar_kolom_cm):
        table.columns[i].width = Cm(w_cm)
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, text in enumerate(header):
        cell = hdr_row.cells[i]
        cell.width = Cm(lebar_kolom_cm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "1B365D")
        pad_lr = 60 if i == 0 else 95
        set_cell_margins(cell, top=90, bottom=90, left=pad_lr, right=pad_lr)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        bg = "F5F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(lebar_kolom_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            pad_lr = 60 if c_idx == 0 else 95
            set_cell_margins(cell, top=70, bottom=70, left=pad_lr, right=pad_lr)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 and len(val) <= 3 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            if c_idx == 1 and len(header) >= 4:
                r.bold = True

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)


def buat_dokumen_word() -> Path:
    doc = Document()
    konfig_gaya_dokumen(doc)

    # Halaman 1: Daftar Isi Otomatis
    tambah_toc_field(doc)

    # Halaman 2: BAB III
    h1 = doc.add_heading("BAB III\nMETODOLOGI PENELITIAN DAN PERANCANGAN SISTEM", level=1)
    h1.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_note.paragraph_format.line_spacing = 1.15
    p_note.paragraph_format.left_indent = Cm(0.5)
    p_note.paragraph_format.right_indent = Cm(0.5)
    p_note.paragraph_format.space_after = Pt(10)
    r_nt1 = p_note.add_run("Catatan Draf (12 Desember 2026): ")
    r_nt1.font.name = "Times New Roman"
    r_nt1.font.size = Pt(10.5)
    r_nt1.bold = True
    r_nt1.italic = True
    r_nt2 = p_note.add_run(
        "Dokumen ini adalah draf awal BAB III untuk bahan diskusi dan persetujuan dosen pembimbing. "
        "Isinya difokuskan pada gambaran alur sistem berjalan, peran tiap komponen, serta rancangan pengujian. "
        "Penyesuaian format akhir sesuai pedoman kampus akan saya rapikan setelah kerangka alur ini disetujui."
    )
    r_nt2.font.name = "Times New Roman"
    r_nt2.font.size = Pt(10.5)
    r_nt2.italic = True

    # --- 3.1 ---
    doc.add_heading("3.1 Gambaran Umum dan Alur Kerja Penelitian", level=2)
    tambah_paragraf(doc, [
        ("Pada penelitian ini, saya merancang dan membangun sebuah sistem bertahap untuk mengumpulkan data situs web dalam jumlah besar, merapikan dan menyimpannya ke dalam ", False, False),
        ("Data Warehouse", False, True),
        (", lalu mengklasifikasikannya secara otomatis menggunakan LLM. Tujuan utama sistem ini adalah membantu membedakan situs web yang legal dan aman dari berbagai jenis situs ilegal yang beredar di internet, seperti judi online, pinjaman online ilegal, penipuan atau phishing, pembajakan konten, dan penyebaran malware.", False, False),
    ])
    tambah_paragraf(doc, [
        ("Agar proses pengembangan lebih terarah dan mudah dievaluasi, saya membagi alur kerja sistem ke dalam empat tahap utama yang saling terhubung namun dijalankan secara terpisah:", False, False),
    ])
    tambah_poin(
        doc, "Tahap Pengumpulan Data. ",
        "Pada tahap ini, saya mengumpulkan tautan situs dari berbagai sumber seperti YouTube, mesin pencari, dan daftar keamanan publik. Pengambilan isi halaman dilakukan lewat server cloud di luar negeri supaya akses situs tidak terhalang blokir lokal sekaligus menjaga keamanan komputer pribadi.",
        "1.",
    )
    tambah_poin(
        doc, "Tahap Data Warehouse. ",
        "Berkas data mentah dari server cloud saya pindahkan ke komputer lokal, kemudian saya bersihkan, saya cek bahasanya, saya hapus isi halaman yang kembar, lalu saya simpan ke basis data PostgreSQL dengan susunan Star Schema.",
        "2.",
    )
    tambah_poin(
        doc, "Tahap Pemodelan. ",
        "Dari kumpulan data yang sudah rapi di Data Warehouse, saya memilih sebagian situs yang layak untuk dianalisis oleh LLM melalui Gemini API. Model diminta mengembalikan hasil klasifikasi dalam format JSON yang seragam, lalu ketepatannya saya uji dengan sampel yang sudah diverifikasi.",
        "3.",
    )
    tambah_poin(
        doc, "Tahap Hasil dan Penyajian. ",
        "Seluruh hasil klasifikasi JSON saya kirim kembali ke Data Warehouse agar bisa diolah menjadi statistik laporan untuk BAB IV. Selain itu, ringkasan hasil dan fitur simulasi pengecekan satu URL akan saya tampilkan melalui aplikasi web.",
        "4.",
    )

    tambah_paragraf(doc, [
        ("Untuk memudahkan pembacaan alur kerja di atas, saya menyajikannya dalam dua jenis diagram yang saling melengkapi. Pertama, Gambar 3.1 menunjukkan flowchart formal dengan simbol standar agar urutan input, proses, percabangan keputusan, dan penyimpanan basis datanya terlihat tegas. Kedua, Gambar 3.2 menampilkan diagram alur rinci yang menjabarkan pembagian tugas di setiap tahap agar gambaran besarnya lebih cepat dipahami.", False, False),
    ])

    tambah_gambar(
        doc,
        DIR_GAMBAR / "gambar_3_1_flowchart_formal.png",
        "Gambar 3.1 Flowchart Formal Alur Kerja Sistem Secara Keseluruhan",
        lebar_cm=13.2,
    )

    tambah_gambar(
        doc,
        DIR_GAMBAR / "gambar_3_2_arsitektur_sistem.png",
        "Gambar 3.2 Diagram Alur Rinci Sistem Berdasarkan Pembagian 4 Tahap",
        lebar_cm=14.0,
    )

    # --- 3.2 ---
    doc.add_heading("3.2 Komponen Utama dan Pembagian Arsitektur Sistem", level=2)
    tambah_paragraf(doc, [
        ("Saya tidak menyatukan seluruh proses dalam satu program besar, melainkan membaginya ke beberapa komponen sesuai kebutuhan masing-masing tahap. Pembagian lokasi pengerjaan dan teknologi yang saya gunakan dirangkum pada Tabel 3.1.", False, False),
    ])

    tambah_tabel(
        doc,
        "Tabel 3.1 Peran Komponen Utama dalam Sistem",
        ["No", "Komponen", "Lokasi", "Teknologi", "Peran Utama dalam Sistem"],
        [
            ["1", "Pengumpul Data", "Cloud VPS (Luar Negeri)", "Bahasa Go", "Mengambil puluhan hingga ratusan ribu URL secara paralel dengan pemakaian RAM yang ringan dan aman dari blokir DNS lokal."],
            ["2", "Data Warehouse dan ETL", "Komputer Lokal", "PostgreSQL 16 (Docker) dan Python", "Menampung data mentah, membersihkan teks, menghapus isi halaman ganda dengan SHA-256, dan menyimpannya ke susunan Star Schema."],
            ["3", "Pemodelan Klasifikasi", "Komputer Lokal ke Cloud API", "Python dan Gemini API", "Membaca isi konten bersih beserta informasi teknis situs untuk menentukan kategori, tingkat risiko, dan ringkasan dalam format JSON."],
            ["4", "Pengelola Hasil dan Web", "Komputer Lokal ke Hosting Web", "Python dan Aplikasi Web", "Menyimpan hasil klasifikasi kembali ke PostgreSQL, menyusun statistik BAB IV, serta menyediakan dashboard dan simulasi cek satu URL."],
        ],
        [1.0, 2.9, 2.4, 2.6, 5.1],
    )

    tambah_paragraf(doc, [
        ("Ada dua alasan utama mengapa saya sengaja memisahkan tahap pengumpulan data, penyimpanan ", False, False),
        ("Data Warehouse", False, True),
        (", dan klasifikasi LLM menjadi proses yang berdiri sendiri. Pertama, dari sisi keamanan dan kelengkapan data, proses crawling saya jalankan di server cloud luar negeri menggunakan Microsoft Azure. Cara ini mencegah halaman situs ilegal teralihkan ke halaman blokir penyedia internet di Indonesia, sekaligus melindungi perangkat pribadi saya dari risiko membuka tautan berbahaya secara langsung.", False, False),
    ])
    tambah_paragraf(doc, [
        ("Kedua, dari sisi efisiensi kuota API pada data berskala besar, saya ingin ", False, False),
        ("Data Warehouse", False, True),
        (" mampu menampung hingga sekitar 100.000 situs terlebih dahulu. Sementara itu, proses pemanggilan Gemini API hanya saya jalankan pada sebagian situs unik yang halamannya aktif dan sudah bersih dari duplikasi. Dengan pemisahan ini, saya tetap memiliki gudang data berskala besar tanpa menghabiskan kuota API secara sia-sia.", False, False),
    ])

    # --- 3.3 ---
    doc.add_heading("3.3 Alur Tahap 1: Pengumpulan Data", level=2)
    tambah_paragraf(doc, [
        ("Pada tahap pengumpulan data, saya berupaya menjaring situs ilegal dan situs legal secara seimbang. Jika saya hanya mengandalkan satu sumber saja, data yang terkumpul biasanya berat sebelah pada satu jenis pelanggaran tertentu, misalnya terlalu didominasi situs judi online. Karena itu, saya mengumpulkan daftar tautan awal dari tiga jalur sumber berbeda sebelum masuk ke proses crawling.", False, False),
    ])

    doc.add_heading("3.3.1 Sumber Daftar Tautan Awal", level=3)
    tambah_poin(
        doc, "Jalur YouTube. ",
        "Saya memanfaatkan YouTube API untuk mencari video populer di Indonesia berdasarkan daftar kata kunci tertentu. Tautan diambil dari tiga bagian, yaitu deskripsi video, teks komentar termasuk penulisan nama merek memakai huruf dekoratif yang sering digunakan untuk menghindari filter, serta bagian bio pada profil kanal komentator yang terindikasi menyebarkan spam.",
        "1.",
    )
    tambah_poin(
        doc, "Jalur Mesin Pencari. ",
        "Kata kunci promosi dari berbagai kategori seperti judi online, pinjaman online ilegal, situs bajakan, penipuan, serta beberapa kata kunci legal saya cari lewat layanan mesin pencari untuk memperoleh daftar alamat situs yang masih aktif. Nama merek yang sebelumnya ditemukan di komentar YouTube juga saya telusuri lewat jalur ini.",
        "2.",
    )
    tambah_poin(
        doc, "Jalur Daftar Publik Skala Besar. ",
        "Untuk mengejar skala data hingga 100.000 situs secara merata, saya mengambil daftar domain terbuka yang rutin dikelola komunitas keamanan internet, antara lain OpenPhish, Phishing.Database, daftar domain judi online dan malware dari Hagezi, daftar situs bajakan dari BlocklistProject, serta Tranco Top 1 Million dan direktori situs resmi Indonesia sebagai pembanding situs aman. Seluruh daftar ini saya gabungkan secara bergantian agar semua kategori terwakili secara seimbang.",
        "3.",
    )

    doc.add_heading("3.3.2 Cara Kerja Crawling dan Pencatatan Informasi Teknis", level=3)
    tambah_paragraf(doc, [
        ("Alur rinci pemrosesan setiap tautan pada tahap pertama diperlihatkan pada Gambar 3.3. Sebelum dikunjungi oleh program, seluruh daftar tautan saya rapikan dan saya saring dari alamat email maupun halaman login media sosial umum agar antrean tetap fokus pada situs target dan layanan pemendek tautan.", False, False),
    ])

    tambah_gambar(
        doc,
        DIR_GAMBAR / "gambar_3_3_flowchart_collecting.png",
        "Gambar 3.3 Diagram Alur Rinci Tahap 1: Pengumpulan Data",
        lebar_cm=13.5,
    )

    tambah_paragraf(doc, [
        ("Saat mengunjungi setiap URL di server VPS, program menjalankan beberapa langkah penting. Pertama, program mengikuti rangkaian pengalihan dari tautan pemendek seperti bit.ly, linktr.ee, heylink.me, atau s.id sampai tiba di halaman tujuan terakhir agar teks yang diambil benar-benar berasal dari situs aslinya. Kedua, program mencatat informasi teknis dasar seperti alamat IP, kode status HTTP, keabsahan dan penerbit sertifikat SSL, serta lama respons tanpa menjalankan skrip JavaScript dan tanpa mengunduh berkas berbahaya.", False, False),
    ])
    tambah_paragraf(doc, [
        ("Apabila halaman berhasil terbuka dan berisi HTML yang valid, program mengekstrak judul, ringkasan meta, teks bersih halaman, serta daftar tautan keluar menuju situs lain. Pada mode eksplorasi, tautan keluar tersebut ikut ditelusuri hingga batas kedalaman tertentu untuk menemukan situs tambahan yang terhubung. Sebaliknya, jika halaman gagal diakses karena timeout atau error jaringan, keterangan kegagalannya tetap dicatat. Semua hasil langsung ditulis baris demi baris ke dalam berkas terkompresi berekstensi .jsonl.gz agar aman bila proses sempat terhenti dan lebih cepat saat dipindahkan ke komputer lokal.", False, False),
    ])

    # --- 3.4 ---
    doc.add_heading("3.4 Alur Tahap 2: Proses ETL dan Data Warehouse", level=2)
    tambah_paragraf(doc, [
        ("Data mentah yang baru ditransfer dari server cloud masih belum seragam dan sering mengandung banyak duplikasi, sebab jaringan situs ilegal kerap memakai puluhan domain berbeda dengan isi halaman yang sama persis. Untuk mengatasinya, saya mengolah seluruh data mentah tersebut menggunakan skrip Python melalui proses ETL menuju basis data PostgreSQL dengan rancangan ", False, False),
        ("Star Schema", False, True),
        (", sebagaimana terlihat pada Gambar 3.4.", False, False),
    ])

    tambah_gambar(
        doc,
        DIR_GAMBAR / "gambar_3_4_flowchart_warehouse.png",
        "Gambar 3.4 Diagram Alur Rinci Tahap 2: Proses ETL dan Data Warehouse",
        lebar_cm=14.0,
    )

    tambah_paragraf(doc, [
        ("Di dalam PostgreSQL, saya memisahkan tabel penampungan sementara dari tabel utama ", False, False),
        ("Data Warehouse", False, True),
        (". Setiap berkas mentah mula-mula dimasukkan apa adanya ke tabel penampungan sementara agar arsip data aslinya tetap terjaga. Setelah itu, skrip ETL menyeragamkan format URL dengan membuang parameter pelacak, memisahkan ekstensi domain termasuk domain Indonesia seperti .co.id, .go.id, dan .ac.id, membersihkan teks halaman, lalu mendeteksi bahasanya secara otomatis.", False, False),
    ])
    tambah_paragraf(doc, [
        ("Salah satu langkah penting pada tahap ini adalah penghapusan duplikasi konten memakai kode hash SHA-256. Setiap teks halaman yang sudah bersih dibuatkan sidik jari uniknya. Jika ada banyak domain berbeda yang menampilkan isi halaman identik, teksnya cukup disimpan satu kali pada tabel konten. Cara ini menghemat ruang penyimpanan sekaligus menekan jumlah token yang harus dikirim ke LLM nantinya. Rincian sembilan tabel yang saya bangun pada ", False, False),
        ("Data Warehouse", False, True),
        (" tercantum pada Tabel 3.2.", False, False),
    ])

    tambah_tabel(
        doc,
        "Tabel 3.2 Ringkasan Struktur Tabel Data Warehouse PostgreSQL",
        ["No", "Nama Tabel", "Bagian / Jenis", "Fungsi dan Isi Utama"],
        [
            ["1", "stg_hasil_crawl", "Penampungan Sementara", "Menyimpan seluruh catatan mentah hasil crawling dari VPS sebagai arsip awal sebelum diolah ETL."],
            ["2", "dim_situs", "Dimensi", "Menyimpan data situs unik meliputi domain, URL bersih, ekstensi domain, alamat IP, info SSL, dan penanda tautan pemendek."],
            ["3", "dim_konten", "Dimensi", "Menyimpan judul halaman, ringkasan meta, teks bersih, bahasa, jumlah kata, serta hash SHA-256 penghapus duplikasi."],
            ["4", "dim_sumber", "Dimensi", "Mencatat asal-usul penemuan tautan, baik dari YouTube, mesin pencari, daftar publik, maupun penelusuran tautan keluar."],
            ["5", "dim_waktu", "Dimensi", "Menyimpan rincian kalender mulai dari tanggal, hari, bulan, kuartal, hingga tahun untuk memudahkan rekap berdasarkan waktu."],
            ["6", "dim_kategori", "Dimensi", "Daftar acuan 9 kategori situs legal maupun ilegal beserta status legalitas bakunya."],
            ["7", "fakta_crawl_situs", "Fakta", "Mencatat setiap kejadian pengambilan situs beserta angka ukurnya seperti status HTTP, jumlah pengalihan, tautan keluar, dan status crawl."],
            ["8", "fakta_hasil_analisis_llm", "Fakta", "Menyimpan hasil klasifikasi dari LLM berupa kategori, status legalitas, keamanan, skor risiko, tingkat keyakinan, dan JSON lengkapnya."],
            ["9", "tabel_evaluasi_gold", "Validasi", "Menyimpan label hasil pemeriksaan manual dan rujukan resmi sebagai kunci jawaban untuk pengujian akurasi di BAB IV."],
        ],
        [1.0, 4.4, 2.7, 5.9],
    )

    # --- 3.5 ---
    doc.add_heading("3.5 Alur Tahap 3 dan 4: Pemodelan LLM, Evaluasi, dan Hasil", level=2)
    tambah_paragraf(doc, [
        ("Pada tahap pemodelan, saya menggunakan kemampuan pemahaman bahasa dari LLM melalui Gemini API untuk mengelompokkan situs web berdasarkan isi dan konteks halamannya. Informasi kategori awal dari hasil pencarian kata kunci di tabel sumber sengaja tidak saya kirimkan ke LLM. Berdasarkan pengamatan saya pada data awal, pencarian kata kunci situs ilegal sering kali ikut menjaring halaman berita resmi atau situs legal yang hanya membahas topik tersebut. Oleh sebab itu, LLM hanya menerima teks bersih halaman beserta informasi teknis dasar seperti alamat domain, ekstensi domain, dan status sertifikat SSL. Alur kerja tahap 3 dan 4 secara rinci ditunjukkan pada Gambar 3.5.", False, False),
    ])

    tambah_gambar(
        doc,
        DIR_GAMBAR / "gambar_3_5_flowchart_modelling_hasil.png",
        "Gambar 3.5 Diagram Alur Rinci Tahap 3 dan 4: Pemodelan LLM, Evaluasi, dan Hasil",
        lebar_cm=13.5,
    )

    doc.add_heading("3.5.1 Pembagian Sembilan Kategori dan Format Keluaran JSON", level=3)
    tambah_paragraf(doc, [
        ("Untuk menghemat jumlah pemanggilan API, beberapa situs yang sudah bersih saya gabungkan dalam satu pengiriman berkelompok. Model saya arahkan agar selalu memberikan jawaban dalam format JSON yang terstruktur dan mengikuti sembilan kategori pada Tabel 3.3. Selain kode kategori, setiap jawaban JSON memuat status legalitas (ilegal, legal, atau tidak pasti), status keamanan (aman, mencurigakan, atau tidak aman), skor risiko dari 0 sampai 100, tingkat keyakinan antara 0,0 hingga 1,0, nama merek bila terdeteksi, daftar indikator temuan, serta ringkasan analisis singkat dalam Bahasa Indonesia.", False, False),
    ])

    tambah_tabel(
        doc,
        "Tabel 3.3 Pembagian Sembilan Kategori Klasifikasi Situs Web",
        ["No", "Kode Kategori", "Nama Kategori", "Legalitas", "Cakupan Singkat"],
        [
            ["1", "judi_online", "Judi Online", "Ilegal", "Situs slot, togel, taruhan bola, kasino daring, serta halaman agen atau susupan judi."],
            ["2", "pinjol_ilegal", "Pinjaman Online Ilegal", "Ilegal", "Penawaran pinjaman tanpa izin resmi, syarat tidak wajar, atau jasa galbay dan gestun ilegal."],
            ["3", "phishing_scam", "Phishing dan Penipuan", "Ilegal", "Halaman login palsu, pencurian data atau OTP, undian palsu, hingga investasi bodong."],
            ["4", "bajakan", "Situs Bajakan", "Ilegal", "Situs nonton film atau olahraga tanpa izin, perangkat lunak bajakan, dan aplikasi modifikasi."],
            ["5", "malware", "Malware dan Unduhan Bahaya", "Ilegal", "Penyebaran perangkat lunak berbahaya, trojan, atau berkas instalasi mencurigakan."],
            ["6", "pornografi", "Konten Pornografi Ilegal", "Ilegal", "Situs berkonten dewasa atau pornografi yang melanggar ketentuan berlaku."],
            ["7", "legal_aman", "Situs Legal dan Aman", "Legal", "Situs resmi, portal berita termasuk berita yang mengulas isu ilegal, kampus, pemerintah, dan layanan resmi."],
            ["8", "parkir_mati", "Domain Parkir atau Mati", "Tidak Pasti", "Halaman parkir domain, domain dijual, halaman error, atau halaman kosong tanpa informasi jelas."],
            ["9", "lainnya", "Kategori Lainnya", "Tidak Pasti", "Situs aktif yang isi utamanya tidak termasuk dalam delapan kategori di atas."],
        ],
        [1.0, 2.8, 2.9, 2.0, 5.3],
    )

    doc.add_heading("3.5.2 Pengiriman Hasil ke Data Warehouse dan Rencana Aplikasi Web", level=3)
    tambah_paragraf(doc, [
        ("Setiap keluaran JSON yang sudah lolos pemeriksaan kelengkapan langsung saya simpan terlebih dahulu sebagai berkas cadangan lokal. Setelah itu, data tersebut saya kirim kembali ke tabel ", False, False),
        ("fakta_hasil_analisis_llm", False, True),
        (" di PostgreSQL. Langkah penyimpanan cadangan ini saya lakukan supaya hasil pemanggilan API tidak hilang apabila sewaktu-waktu basis data perlu dibangun ulang.", False, False),
    ])
    tambah_paragraf(doc, [
        ("Untuk tahap penyajian akhir, saya berencana menampilkan ringkasan hasil yang telah terkumpul di ", False, False),
        ("Data Warehouse", False, True),
        (" melalui sebuah aplikasi web. Aplikasi web ini tidak melakukan crawling massal di server hosting, melainkan difokuskan untuk menampilkan statistik temuan serta fitur simulasi pengecekan satu URL secara langsung.", False, False),
    ])

    # --- 3.6 ---
    doc.add_heading("3.6 Rancangan Skenario Pengujian Sistem", level=2)
    tambah_paragraf(doc, [
        ("Agar kinerja sistem dan ketepatan hasil klasifikasi LLM dapat diukur secara objektif pada BAB IV nanti, saya menyiapkan tiga skenario pengujian yang dirangkum pada Tabel 3.4.", False, False),
    ])

    tambah_tabel(
        doc,
        "Tabel 3.4 Rancangan Skenario Pengujian dan Ukuran Evaluasi",
        ["No", "Aspek yang Diuji", "Skenario Pengujian", "Ukuran Utama yang Diamati"],
        [
            ["1", "Kinerja Alur Pengumpulan dan Pengolahan Data", "Mengamati kelancaran proses dari tahap pengambilan data di VPS, pembersihan ETL, hingga pemrosesan berkelompok ke LLM.", "Jumlah situs terkumpul, persentase crawl yang berhasil, kecepatan pengambilan data, tingkat pengurangan duplikasi SHA-256, dan ketepatan format JSON."],
            ["2", "Ketepatan Klasifikasi terhadap Sampel Uji", "Mengambil 300 sampai 500 situs secara acak yang diperiksa manual dan dicocokkan dengan rujukan resmi, lalu dibandingkan dengan tebakan LLM.", "Confusion Matrix, Accuracy, Precision, Recall, dan Macro F1-Score."],
            ["3", "Uji Perbandingan Dengan dan Tanpa Informasi Teknis", "Membandingkan hasil klasifikasi LLM saat hanya membaca teks halaman saja dengan saat membaca teks halaman ditambah informasi teknis URL, ekstensi domain, dan SSL.", "Selisih nilai Accuracy dan Macro F1-Score untuk melihat seberapa besar pengaruh informasi teknis hasil crawling terhadap ketepatan model."],
        ],
        [1.0, 3.2, 5.1, 4.7],
    )

    # --- 3.7 ---
    doc.add_heading("3.7 Susunan Folder Implementasi Proyek", level=2)
    tambah_paragraf(doc, [
        ("Untuk memudahkan dosen pembimbing dan penguji menelusuri setiap komponen program, saya mengelompokkan seluruh berkas proyek ke dalam empat folder utama yang urutannya mengikuti empat tahap kerja pada bab ini:", False, False),
    ])
    tambah_poin(
        doc, "1_Data_Collecting ",
        "berisi program pengumpul daftar tautan dari berbagai sumber, mesin crawler beserta pencatat informasi teknis untuk VPS luar negeri, serta folder penyimpanan data mentah terkompresi.",
        "1.",
    )
    tambah_poin(
        doc, "2_Data_Warehouse ",
        "berisi berkas rancangan tabel Star Schema PostgreSQL dan skrip ETL Python untuk membersihkan teks, merapikan URL, mendeteksi bahasa, menghapus duplikasi SHA-256, serta memuat data ke basis data.",
        "2.",
    )
    tambah_poin(
        doc, "3_Modelling ",
        "berisi skema format keluaran JSON, program pengiriman data berkelompok ke Gemini API, serta skrip pengambilan sampel uji dan perhitungan akurasi model.",
        "3.",
    )
    tambah_poin(
        doc, "4_Hasil ",
        "berisi cadangan keluaran JSON dari LLM, program pengiriman hasil kembali ke PostgreSQL Data Warehouse, pembuatan laporan statistik BAB IV, serta folder aplikasi web untuk penyajian dan simulasi.",
        "4.",
    )

    out_docx = DIR_DRAFT / f"{NAMA_BASE}.docx"
    doc.save(str(out_docx))
    print(f"Berhasil membuat dokumen Word: {out_docx}")
    return out_docx


if __name__ == "__main__":
    buat_dokumen_word()
