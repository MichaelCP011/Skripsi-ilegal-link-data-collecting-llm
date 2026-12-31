r"""
Pembangkit Berkas Khusus Uji Kemiripan Turnitin (`versi-5_khusus_turnitin.docx`):
- Hanya memuat isi inti skripsi: ABSTRAK (ID), ABSTRACT (EN), dan BAB I s.d. BAB V
  dengan penomoran sitasi IEEE terpadu [1]..[63] yang identik dengan FINAL versi-5.
- Sengaja mengecualikan Halaman Sampul/Identitas (Nama, NIM, template kampus),
  Daftar Isi/Tabel/Gambar/Notasi/Lampiran, Daftar Pustaka, dan Lampiran A-E
  agar angka kemiripan mencerminkan teks inti skripsi sekaligus menjaga privasi draf.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_ROOT = DIR_DRAFT.parent
DIR_FINAL = DIR_DRAFT / "FINAL"

if str(DIR_PROGRAM) not in sys.path:
    sys.path.insert(0, str(DIR_PROGRAM))

import _buat_final_skripsi_itpln as base_mod  # noqa: E402
import _buat_final_skripsi_v5_itpln as v5_mod  # noqa: E402
from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    konfig_gaya_itpln_2025,
    tambah_nomor_halaman_tengah_bawah,
)


def main() -> None:
    r_v4 = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v4" / "ringkasan_komparasi_v4.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    hasil_bab, _ = v5_mod.gabung_dan_nomor_ulang_v5()

    doc = Document()
    konfig_gaya_itpln_2025(doc)
    base_mod.pastikan_gaya_caption_daftar(doc)
    tambah_nomor_halaman_tengah_bawah(doc.sections[0])

    # 1. Abstrak ID & EN saja (tanpa sampul, tanpa identitas, tanpa daftar isi/tabel/gambar/notasi)
    v5_mod.tambah_abstrak_v5(doc, r_v4, skal, sertakan_header_lampiran4=False)

    # 2. Isi Inti BAB I s.d. BAB V (tanpa Daftar Pustaka & tanpa Lampiran)
    for idx_bab, (_, judul_bab, body_md) in enumerate(hasil_bab):
        h1 = doc.add_heading(judul_bab, level=1)
        h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if idx_bab > 0:
            h1.paragraph_format.page_break_before = True
        base_mod.render_blok_markdown_ke_doc(
            doc,
            body_md,
            base_dir_gambar=DIR_DRAFT / "BAB I",
            pakai_gaya_daftar=False,
        )

    out_path = DIR_FINAL / "versi-5_khusus_turnitin.docx"
    doc.save(str(out_path))

    # Hitung ringkasan kata teks (paragraf + tabel) untuk pelaporan ke pengguna
    kata_par = sum(len(p.text.split()) for p in doc.paragraphs)
    kata_tbl = sum(
        len(cell.text.split())
        for tbl in doc.tables
        for row in tbl.rows
        for cell in row.cells
    )
    print(f"Tersimpan: {out_path}")
    print(f"Ukuran: {out_path.stat().st_size / (1024 * 1024):.2f} MB | Paragraf={len(doc.paragraphs)} | Tabel={len(doc.tables)} | Total kata={kata_par + kata_tbl:,} (narasi={kata_par:,}, tabel={kata_tbl:,})")


if __name__ == "__main__":
    main()

