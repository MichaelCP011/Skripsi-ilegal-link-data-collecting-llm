r"""
Program Konversi PDF Referensi -> Markdown Hemat Token
Lokasi: Draft_Skripsi\Program\konversi_pdf_ke_md.py

Fungsi:
- Membaca seluruh file .pdf di Draft_Skripsi\Referensi\PDF\ (atau folder argumen).
- Mengekstrak teks bersih per halaman memakai pypdf dan menyimpannya ke
  Draft_Skripsi\Referensi\Markdown\<nama_file>.md sekali saja.
- Secara default melewati PDF yang sudah pernah dikonversi (pakai --paksa untuk menimpa).
- Membantu agen AI & penulis membaca referensi berulang kali dengan hemat token
  tanpa merender gambar OCR PDF setiap sesi.

Cara menjalankan:
  .\.venv\Scripts\python.exe Draft_Skripsi\Program\konversi_pdf_ke_md.py
  .\.venv\Scripts\python.exe Draft_Skripsi\Program\konversi_pdf_ke_md.py --paksa
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader

DIR_PROGRAM = Path(__file__).resolve().parent
DIR_DRAFT = DIR_PROGRAM.parent
DIR_PDF_DEFAULT = DIR_DRAFT / "Referensi" / "PDF"
DIR_MD_DEFAULT = DIR_DRAFT / "Referensi" / "Markdown"


def bersihkan_teks(teks: str) -> str:
    teks = teks.replace("\r\n", "\n").replace("\r", "\n")
    # Gabungkan kata yang terpenggal tanda hubung di akhir baris
    teks = re.sub(r"(\w)-\n(\w)", r"\1\2", teks)
    # Rapikan spasi berlebih dan baris kosong beruntun
    teks = re.sub(r"[ \t]+", " ", teks)
    teks = re.sub(r"\n{3,}", "\n\n", teks)
    return teks.strip()


def buat_nama_aman(nama_stem: str) -> str:
    aman = re.sub(r"[^A-Za-z0-9._-]+", "_", nama_stem).strip("_")
    return aman or "dokumen"


def konversi_satu_pdf(path_pdf: Path, dir_md: Path, paksa: bool = False) -> Path | None:
    nama_md = f"{buat_nama_aman(path_pdf.stem)}.md"
    path_md = dir_md / nama_md
    if path_md.exists() and not paksa:
        print(f"[LEWATI] Sudah ada: {path_md.name}")
        return None

    reader = PdfReader(str(path_pdf))
    meta = reader.metadata
    judul_raw = getattr(meta, "title", None) if meta is not None else None
    penulis_raw = getattr(meta, "author", None) if meta is not None else None
    judul = (str(judul_raw) if judul_raw else path_pdf.stem).strip()
    penulis = (str(penulis_raw) if penulis_raw else "-").strip()
    jml_hal = len(reader.pages)

    bagian: list[str] = [
        f"# {judul}",
        "",
        f"- **File Asli:** `{path_pdf.name}`",
        f"- **Penulis (Metadata PDF):** {penulis}",
        f"- **Jumlah Halaman:** {jml_hal}",
        f"- **Dikonversi Pada:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "---",
        "",
    ]

    total_karakter = 0
    for idx, hal in enumerate(reader.pages, start=1):
        mentah = hal.extract_text() or ""
        bersih = bersihkan_teks(mentah)
        total_karakter += len(bersih)
        bagian.append(f"## Halaman {idx}")
        bagian.append("")
        bagian.append(bersih if bersih else "_(Tidak ada teks terekstrak pada halaman ini / halaman gambar)_")
        bagian.append("")

    path_md.write_text("\n".join(bagian), encoding="utf-8")
    print(f"[OK] {path_pdf.name} -> {path_md.name} ({jml_hal} hal, {total_karakter:,} karakter)")
    return path_md


def main() -> None:
    parser = argparse.ArgumentParser(description="Konversi PDF referensi ke Markdown hemat token.")
    parser.add_argument("--sumber", type=Path, default=DIR_PDF_DEFAULT, help="Folder sumber PDF")
    parser.add_argument("--tujuan", type=Path, default=DIR_MD_DEFAULT, help="Folder tujuan Markdown")
    parser.add_argument("--paksa", action="store_true", help="Timpa file Markdown yang sudah ada")
    args = parser.parse_args()

    args.sumber.mkdir(parents=True, exist_ok=True)
    args.tujuan.mkdir(parents=True, exist_ok=True)

    daftar_pdf = sorted(args.sumber.glob("*.pdf"))
    if not daftar_pdf:
        print(f"Belum ada file .pdf di {args.sumber}")
        return

    sukses = 0
    for pdf in daftar_pdf:
        try:
            hasil = konversi_satu_pdf(pdf, args.tujuan, paksa=args.paksa)
            if hasil is not None:
                sukses += 1
        except Exception as exc:
            print(f"[GAGAL] {pdf.name}: {exc}")

    print(f"\nSelesai. {sukses} file baru dikonversi ke {args.tujuan}")


if __name__ == "__main__":
    main()
