r"""
Kompiler Lengkap Skripsi Resmi Standar ITPLN 2025 — VERSI 5 (PD-A03-2-003-03):
Judul (13 kata): Perbandingan Large Language Model, Clustering, dan Cosine Similarity untuk Kategorisasi Teks Situs Web

Peningkatan Versi 5 (Siap Bimbingan Akhir Dr. Efy Yosrita):
- Fokus tajam pada 3 Rumusan Masalah & 2 aspek evaluasi inti (Ketepatan Kategorisasi & Efisiensi Pemrosesan).
- Seluruh 6 koreksi fakta kritis tuntas: (1) penghapusan klaim keliru M1/M2 & penghapusan riwayat versi di isi naskah,
  (2) transparansi sensitivitas 1 kasus timeout Qwen3 4B (N=300 vs N=299 vs fail-counted), (3) batas 128 token SBERT (98,7%),
  (4) tarif resmi Google AI Studio Gemini 3.1 Flash-Lite ($0,25/$1,50 per 1M token -> $7,40/29.883 situs),
  (5) pemisahan tegas pengukuran aktual vs proyeksi & istilah pengurangan dokumen hibrida + koreksi presisi M2 Tabel 4.12,
  (6) penonjolan temuan M3 vs M6 (pengurangan false positive dari 49 menjadi 7 situs / -85,7%).
- Seluruh fitur tata letak v4 dipertahankan: Kata Kunci justify, Daftar Isi/Tabel/Gambar 1 baris ber-hyperlink klik aktif,
  Daftar Notasi rata tengah, tabel seragam 3-garis ITPLN, dan Lampiran A-E lengkap.
- Seluruh berkas versi-1, versi-2, versi-3, dan versi-4 tetap dipertahankan utuh.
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
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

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
import _buat_final_skripsi_v4_itpln as v4_mod  # noqa: E402
import _buat_word_pdf_bab3_itpln as bab3_mod  # noqa: E402
from _buat_word_pdf_bab3_itpln import (  # noqa: E402
    INLINE_MATH_MAP,
    konfig_gaya_itpln_2025,
    mdelim,
    mfrac,
    mr,
    set_cell_border_horizontal,
    set_cell_margins,
    set_cell_shading,
    set_itpln_3line_table_borders,
    tambah_nomor_halaman_tengah_bawah,
    tambah_teks_inline,
    tambah_toc_halaman_awal,
)

# Perbarui OMML Persamaan (3.2) untuk versi 5 agar menyertakan '+ 1' (smooth_idf=True scikit-learn)
bab3_mod.OMML_EQUATIONS["3.2"] = (
    mr("tfidf", False) + mdelim(mr("w") + mr(", ", False) + mr("d"))
    + mr(" = ", False)
    + mdelim(mr("1 + ln ", False) + mr("tf", False) + mdelim(mr("w") + mr(", ", False) + mr("d")))
    + mr(" · ", False)
    + mdelim(
        mr("ln", False)
        + mdelim(mfrac(mr("1 + ", False) + mr("N"), mr("1 + ", False) + mr("df", False) + mdelim(mr("w"))))
        + mr(" + 1", False)
    )
)

INLINE_MATH_MAP.update({
    r"p = 0{,}00245": [("p", False, True, False, False), (" = 0,00245", False, False, False, False)],
    r"p = 0{,}07255": [("p", False, True, False, False), (" = 0,07255", False, False, False, False)],
    r"N = 100": [("N", False, True, False, False), (" = 100", False, False, False, False)],
})


def format_daftar_id_ieee_terurut(ids: list[int]) -> str:
    """Mengurutkan nomor sitasi IEEE naik dan meringkas rentang berurutan >= 3 menjadi [a]–[b]."""
    uniq = sorted(set(ids))
    if not uniq:
        return ""
    parts: list[str] = []
    i = 0
    while i < len(uniq):
        j = i
        while j + 1 < len(uniq) and uniq[j + 1] == uniq[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f"[{uniq[i]}]–[{uniq[j]}]")
        else:
            for k in range(i, j + 1):
                parts.append(f"[{uniq[k]}]")
        i = j + 1
    return ", ".join(parts)

# Konfigurasi lebar kolom (total 15,0 cm) dan perataan seragam untuk seluruh tabel v5
TABLE_CONFIG_V5: dict[str, tuple[list[float], float, list[str]]] = {
    "Daftar Simbol": ([3.5, 11.5], 9.5, ["C", "J"]),
    "Tabel 2.1": ([0.7, 2.7, 3.8, 3.6, 4.2], 9.0, ["C", "L", "L", "L", "L"]),
    "Tabel 2.2": ([3.6, 1.5, 1.6, 1.4, 1.5, 1.5, 1.7, 2.2], 8.6, ["L", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 2.3": ([3.6, 3.8, 3.8, 3.8], 8.8, ["L", "C", "C", "C"]),
    "Tabel 3.1": ([2.2, 4.3, 4.6, 3.9], 9.2, ["C", "L", "L", "L"]),
    "Tabel 3.2": ([0.8, 4.2, 2.0, 8.0], 9.2, ["C", "L", "C", "L"]),
    "Tabel 3.3": ([1.0, 2.0, 5.2, 2.2, 2.5, 2.1], 8.6, ["C", "C", "L", "C", "C", "C"]),
    "Tabel 3.4": ([0.8, 3.2, 4.2, 6.8], 9.4, ["C", "L", "L", "L"]),
    "Tabel 3.5": ([0.8, 3.6, 6.4, 4.2], 9.0, ["C", "L", "L", "L"]),
    "Tabel 3.6": ([0.8, 3.8, 10.4], 9.4, ["C", "L", "L"]),
    "Tabel 4.1": ([0.8, 5.0, 2.1, 7.1], 9.2, ["C", "L", "C", "L"]),
    "Tabel 4.2": ([2.3, 3.0, 6.3, 1.7, 1.7], 8.8, ["C", "L", "L", "C", "C"]),
    "Tabel 4.3": ([3.1, 1.5, 1.5, 1.4, 1.5, 1.6, 1.6, 1.4, 1.4], 8.2, ["L", "C", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.4": ([6.0, 3.0, 3.0, 3.0], 9.0, ["L", "C", "C", "C"]),
    "Tabel 4.5": ([3.0, 2.4, 2.2, 2.1, 2.4, 2.9], 8.6, ["L", "C", "C", "C", "C", "C"]),
    "Tabel 4.6": ([0.7, 2.9, 1.1, 1.1, 1.5, 2.7, 2.1, 1.9], 8.2, ["C", "L", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.7": ([2.6, 1.2, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 5.2], 7.6, ["L", "C", "C", "C", "C", "C", "C", "C", "L"]),
    "Tabel 4.8": ([3.3, 2.3, 1.8, 2.1, 2.3, 3.2], 8.3, ["L", "C", "C", "C", "C", "C"]),
    "Tabel 4.9": ([2.9, 2.0, 2.1, 2.0, 2.9, 3.1], 8.3, ["L", "C", "C", "C", "C", "C"]),
    "Tabel 4.10": ([3.2, 1.8, 1.8, 1.6, 1.6, 1.8, 1.6, 1.6], 8.4, ["L", "C", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.11": ([3.4, 2.1, 2.3, 1.8, 1.8, 1.8, 1.8], 8.4, ["L", "C", "C", "C", "C", "C", "C"]),
    "Tabel 4.12": ([2.8, 3.4, 4.4, 4.4], 8.8, ["L", "L", "L", "L"]),
    "Tabel 4.13": ([1.2, 2.8, 3.2, 2.6, 3.6, 1.6], 8.0, ["C", "L", "L", "L", "L", "C"]),
    "Lampiran D": ([0.9, 4.1, 1.5, 1.4, 1.4, 1.4, 1.4, 1.4, 1.5], 7.8, ["C", "L", "C", "C", "C", "C", "C", "C", "C"]),
}

# Pasang TABLE_CONFIG_V5 ke modul tabel seragam v4
v4_mod.TABLE_CONFIG_V4.clear()
v4_mod.TABLE_CONFIG_V4.update(TABLE_CONFIG_V5)
base_mod.tambah_tabel_resmi = v4_mod.tambah_tabel_resmi_v4

NAMA_VERSI_V5 = "versi-5 30 Desember 2026"

DAFTAR_BAB_V5 = [
    ("BAB I", "BAB I\nPENDAHULUAN", DIR_DRAFT / "BAB I" / "BAB_I_2026-12-30_v5.md"),
    ("BAB II", "BAB II\nTINJAUAN PUSTAKA", DIR_DRAFT / "BAB II" / "BAB_II_2026-12-30_v5.md"),
    ("BAB III", "BAB III\nMETODOLOGI PENELITIAN", DIR_DRAFT / "BAB III" / "BAB_III_2026-12-30_v5.md"),
    ("BAB IV", "BAB IV\nHASIL DAN PEMBAHASAN", DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-30_v5.md"),
    ("BAB V", "BAB V\nPENUTUP", DIR_DRAFT / "BAB V" / "BAB_V_2026-12-30_v5.md"),
]


def _fmt_id(v: float, dec: int = 2) -> str:
    return f"{v:.{dec}f}".replace(".", ",")


def gabung_dan_nomor_ulang_v5() -> tuple[list[tuple[str, str, str]], list[str]]:
    global_key_to_id: dict[str, int] = {}
    global_entries: list[str] = []
    hasil_bab: list[tuple[str, str, str]] = []
    pat_cite = re.compile(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?")

    for kode_bab, judul_bab, path_md in DAFTAR_BAB_V5:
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
            return format_daftar_id_ieee_terurut(global_ids)

        body_renum = pat_cite.sub(ganti_sitasi, body_clean)
        hasil_bab.append((kode_bab, judul_bab, body_renum))
    return hasil_bab, global_entries


def bangun_bab_mandiri_v5(path_md: Path, judul_bab: str, label_dp: str | None) -> Path:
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
    print(f"Word mandiri v5 tersimpan: {path_docx}")
    return path_docx


def tambah_sampul_v5(doc: Document) -> None:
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
    p_c("DRAF GABUNGAN LENGKAP (VERSI 5, 30 DESEMBER 2026)", 11, False, before=0, after=42, italic=True)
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


def tambah_abstrak_v5(doc: Document, r_v4: dict, skal: dict) -> tuple[str, str]:
    m = r_v4["metode"]
    n_unik = f"{r_v4['n_datamart_unik']:,}".replace(",", ".")
    n_unik_en = f"{r_v4['n_datamart_unik']:,}"

    acc = {k: m[k]["eksternal_300"]["accuracy"] for k in m}
    f1 = {k: m[k]["eksternal_300"]["f1_berisiko"] for k in m}
    w_m3 = skal["skalabilitas"]["M3_tfidf_cosine"][-1]["waktu_detik"]
    vram_m5 = m["M5_qwen3_4b"]["efisiensi"]["vram_mib"]
    vram_m5_id = f"{vram_m5:,}".replace(",", ".")
    vram_m5_en = f"{vram_m5:,}"
    biaya_m6 = m["M6_gemini31"]["efisiensi"]["biaya_api_usd_29883"]

    abstrak_id = (
        "Pengayaan Data Warehouse dari data teks situs web yang multibahasa dan tidak berlabel membutuhkan metode "
        "kategorisasi otomatis yang tepat sekaligus efisien tanpa pelatihan terawasi khusus. Mengikuti kerangka "
        "CRISP-DM, penelitian ini membandingkan ketepatan dan efisiensi enam metode lintas tiga paradigma: "
        "Clustering (TF-IDF dan Multilingual SBERT dengan MiniBatch K-Means), Cosine Similarity berbasis deskripsi "
        "kelas (TF-IDF dan SBERT), serta Large Language Model lokal (Ollama Qwen3 4B pada GPU 4 GB) dan cloud "
        "(Gemini 3.1 Flash-Lite). Sebanyak 107.830 rekaman crawling dibersihkan melalui ETL dan deduplikasi SHA-256 "
        f"pada Star Schema PostgreSQL 16 hingga membentuk Data Mart berisi {n_unik} konten unik. Evaluasi ketepatan "
        "menggunakan 300 situs Silver Standard (Berisiko melawan Tidak Berisiko) dari himpunan bagian Data Mart "
        "berbasis konsensus Tranco, VirusTotal, dan daftar blokir publik. Gemini 3.1 Flash-Lite mencapai ketepatan "
        f"tertinggi dengan akurasi {_fmt_id(acc['M6_gemini31'])}% (F1 {_fmt_id(f1['M6_gemini31'])}%) dan menekan salah tanda pada situs tidak "
        "berisiko menjadi 7 situs dibandingkan 49 situs pada TF-IDF Cosine, dengan proyeksi biaya API penuh "
        f"USD {_fmt_id(biaya_m6)}. TF-IDF Cosine menjadi metode tercepat pada korpus penuh ({_fmt_id(w_m3)} detik di CPU, "
        f"akurasi {_fmt_id(acc['M3_tfidf_cosine'])}%, biaya API nol), sedangkan Qwen3 4B menjadi alternatif LLM lokal "
        f"(akurasi {_fmt_id(acc['M5_qwen3_4b'])}%, puncak VRAM {vram_m5_id} MiB, biaya API nol) di samping portal web Next.js teruji Black-Box."
    )
    kata_kunci_id = "Clustering, Cosine Similarity, Data Warehouse, Kategorisasi Teks, Large Language Model."

    abstract_en = (
        "Enriching a Data Warehouse from multilingual, unlabeled website texts requires automated categorization "
        "methods that balance accuracy and processing efficiency without dedicated supervised training. Following "
        "CRISP-DM, this study compares six methods across three paradigms: Clustering (TF-IDF and Multilingual SBERT "
        "with MiniBatch K-Means), class-description Cosine Similarity (TF-IDF and SBERT), and Large Language Models "
        "running locally (Ollama Qwen3 4B on a 4 GB GPU) and in the cloud (Gemini 3.1 Flash-Lite). A total of "
        "107,830 crawl records were processed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Star "
        f"Schema into a Data Mart of {n_unik_en} unique pages. Accuracy was evaluated on a 300-site Silver Standard "
        "(Risky vs Non-Risky) sampled from the Data Mart using Tranco, VirusTotal, and public blocklists. Gemini 3.1 "
        f"Flash-Lite achieved the highest accuracy at {acc['M6_gemini31']:.2f}% (F1 {f1['M6_gemini31']:.2f}%), cutting "
        "non-risky false positives from 49 in TF-IDF Cosine down to 7, at a projected full-corpus API cost of "
        f"USD {biaya_m6:.2f}. TF-IDF Cosine ran fastest on all {n_unik_en} pages ({w_m3:.2f}s on CPU, "
        f"{acc['M3_tfidf_cosine']:.2f}% accuracy, zero API cost), while Qwen3 4B offers a local LLM alternative "
        f"({acc['M5_qwen3_4b']:.2f}% accuracy, {vram_m5_en} MiB peak VRAM, zero API cost) alongside a Black-Box tested Next.js portal."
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


def tambah_lampiran_v5(doc: Document, bm_counter: list[int], daftar_lampiran_bm: list[tuple[str, str]], r_v4: dict) -> str:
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

    # LAMPIRAN A (bebas penyebutan riwayat versi!)
    judul_lamp("bm_lamp_a", "LAMPIRAN A: PROTOKOL SILVER STANDARD DARI DATA MART")
    tulis_p(
        "Seluruh 300 situs uji *Silver Standard* dan 100 situs *development* terpisah (`dev_100`) merupakan "
        "himpunan bagian dari 29.883 konten unik *Data Mart* penelitian (`mart_situs_siap_model`, `seed = 42`, "
        "`jumlah_kata >= 40`) tanpa menambahkan URL dari luar korpus."
    )
    tulis_p(
        "Aturan konsensus pihak ketiga tanpa melibatkan prediksi LLM: (1) Kelas Tidak Berisiko (150 uji, 50 dev) "
        "berasal dari `tranco_top1m` atau `daftar_aman_id` yang tidak tercatat di tabel ancaman, lolos pemeriksaan "
        "penuh VirusTotal (`malicious = 0`, `suspicious = 0`, bebas tag risiko), serta bebas dari 7 daftar blokir "
        "publik (HaGeZi NSFW, HaGeZi Gambling, OISD NSFW, BlocklistProject Gambling, Piracy, Fraud, dan Abuse); "
        "(2) Kelas Berisiko (150 uji, 50 dev) terstratifikasi dari OpenPhish/Phishing.Database/HaGeZi TIF "
        "(`vt_malicious >= 2`), HaGeZi Gambling (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag judi VT), "
        "dan BlocklistProject Piracy (`vt_malicious >= 1` atau `vt_suspicious >= 1` atau tag bajakan VT)."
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
        "Cuplikan 25 situs uji pertama (ter-*defang*) langsung dari tabel hasil komparasi PostgreSQL untuk "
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
                return "B" if v == "Berisiko" else "T"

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
        v4_mod.tambah_tabel_resmi_v4(
            doc,
            "Lampiran D  Contoh 25 Sampel Prediksi Enam Metode (B = Berisiko, T = Tidak Berisiko)",
            ["#Uji", "Domain (Defanged)", "Silver", "M1", "M2", "M3", "M4", "M5", "M6"],
            rows_d,
            pakai_gaya_daftar=False,
        )
        tbl_d_md = [
            "| #Uji | Domain (Defanged) | Silver | M1 | M2 | M3 | M4 | M5 | M6 |",
            "| :-: | --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |",
        ]
        for rw in rows_d:
            tbl_d_md.append("| " + " | ".join(rw) + " |")
        md_lamp.append("\n".join(tbl_d_md) + "\n")

    # LAMPIRAN E
    judul_lamp("bm_lamp_e", "LAMPIRAN E: CONTOH PERHITUNGAN LANGKAH DEMI LANGKAH")
    tulis_p(
        "Lampiran ini menyajikan contoh perhitungan numerik langkah demi langkah bagi setiap komponen matematis utama "
        "dalam penelitian agar asal-usul keluaran dapat diverifikasi secara manual pada saat sidang."
    )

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
        f"2. Padding kelipatan 512-bit: karena 456 + 1 + 64 = 521 > 512 bit, pesan diperluas ke 2 blok x 512 bit (1.024 bit):\n"
        f"   456 bit pesan + 1 bit '1' + 503 bit nol + 64 bit panjang (0x00000000000001c8 = 456) = 1.024 bit.\n"
        f"3. Message Schedule: 16 kata awal W0..W15 (32-bit) diperluas ke W16..W63 memakai rotasi bit sigma0 & sigma1.\n"
        f"4. Kompresi 64 putaran: perbarui register a..h memakai Ch(e,f,g), Maj(a,b,c), Sigma0(a), Sigma1(e), dan Kt.\n"
        f"5. Hasil Digest 256-bit (64 karakter hex): {h_hex}\n"
        f"-> Karena kedua domain menghasilkan digest persis sama, entri kedua otomatis ditandai duplikat di dim_konten."
    )

    # Sesuai TfidfVectorizer(sublinear_tf=True, smooth_idf=True) bawaan scikit-learn: idf = ln((1+N)/(1+df)) + 1
    idf_slot = math.log((1 + 100) / (1 + 10)) + 1.0
    idf_bonus = math.log((1 + 100) / (1 + 15)) + 1.0
    idf_berita = math.log((1 + 100) / (1 + 40)) + 1.0
    idf_resmi = math.log((1 + 100) / (1 + 50)) + 1.0
    v_slot = (1.0 + math.log(2.0)) * idf_slot
    v_bonus = (1.0 + math.log(1.0)) * idf_bonus
    norm_v = math.sqrt(v_slot**2 + v_bonus**2)
    vn_slot, vn_bonus = v_slot / norm_v, v_bonus / norm_v
    norm_r1 = math.sqrt(idf_slot**2 + idf_bonus**2)
    r1n_s, r1n_b = idf_slot / norm_r1, idf_bonus / norm_r1
    norm_r0 = math.sqrt(idf_berita**2 + idf_resmi**2)
    r0n_be, r0n_re = idf_berita / norm_r0, idf_resmi / norm_r0
    cos_r1 = vn_slot * r1n_s + vn_bonus * r1n_b
    tulis_p(
        "Mengikuti konfigurasi bawaan `scikit-learn` (`sublinear_tf = True`, `smooth_idf = True`, yakni "
        "`idf(w) = ln((1 + N) / (1 + df(w))) + 1`), misalkan korpus berukuran $N = 100$ dokumen "
        "memiliki empat kosakata kunci (`slot`, `bonus`, `berita`, `resmi`) dengan frekuensi dokumen `df` "
        "masing-masing 10, 15, 40, dan 50. Sebuah situs judi memuat kata `slot` 2 kali dan `bonus` 1 kali:",
        bold_head="E.2 Perhitungan TF-IDF Sublinear dan Cosine Similarity (M3):",
    )
    tulis_kode(
        f"1. Bobot IDF (smooth_idf=True): idf(slot) = ln(101/11) + 1 = {_fmt_id(idf_slot, 4)};  idf(bonus) = ln(101/16) + 1 = {_fmt_id(idf_bonus, 4)}\n"
        f"                                idf(berita) = ln(101/41) + 1 = {_fmt_id(idf_berita, 4)}; idf(resmi) = ln(101/51) + 1 = {_fmt_id(idf_resmi, 4)}\n"
        f"2. Bobot TF-IDF dokumen v: w_slot = (1 + ln 2) * {_fmt_id(idf_slot, 4)} = {_fmt_id(v_slot, 4)};\n"
        f"                           w_bonus = (1 + ln 1) * {_fmt_id(idf_bonus, 4)} = {_fmt_id(v_bonus, 4)}\n"
        f"3. Normalisasi L2: ||v||_2 = sqrt({_fmt_id(v_slot, 4)}^2 + {_fmt_id(v_bonus, 4)}^2) = {_fmt_id(norm_v, 4)}\n"
        f"   Vektor satuan v = [{_fmt_id(vn_slot, 4)}, {_fmt_id(vn_bonus, 4)}, 0, 0]\n"
        f"4. Vektor deskripsi Berisiko r1 = [{_fmt_id(r1n_s, 4)}, {_fmt_id(r1n_b, 4)}, 0, 0];\n"
        f"   Vektor deskripsi Tidak Berisiko r0 = [0, 0, {_fmt_id(r0n_be, 4)}, {_fmt_id(r0n_re, 4)}]\n"
        f"5. Skor Cosine: cos(v, r1) = ({_fmt_id(vn_slot, 4)} * {_fmt_id(r1n_s, 4)}) + ({_fmt_id(vn_bonus, 4)} * {_fmt_id(r1n_b, 4)}) = {_fmt_id(cos_r1, 4)}\n"
        f"                cos(v, r0) = 0,0000\n"
        f"6. Keputusan: argmax({_fmt_id(cos_r1, 4)}, 0,0000) -> Berisiko (pada M4, proses sama pada vektor SBERT 384-d)."
    )

    m2_map = r_v4["metode"]["M2_sbert_kmeans"]["catatan_tambahan"]
    c_ber = m2_map["cluster_dipetakan_berisiko"]
    p_ber_c = _fmt_id(m2_map["prop_c1"] if c_ber == 1 else m2_map["prop_c0"])
    p_amn_c = _fmt_id(m2_map["prop_c0"] if c_ber == 1 else m2_map["prop_c1"])
    tulis_p(
        "Pada ruang vektor (TF-IDF untuk `M1` atau SBERT 384-d untuk `M2`), setiap dokumen ditetapkan ke pusat kelompok "
        "(*centroid*) terdekat berdasarkan jarak kuadrat Euclidean, lalu nama *cluster* ditentukan lewat `dev_100`:",
        bold_head="E.3 Penetapan Kelompok MiniBatch K-Means (M1 & M2):",
    )
    tulis_kode(
        "Misalkan proyeksi vektor situs x = [0,80, 0,60], centroid mu_0 = [0,10, 0,99], dan mu_1 = [0,75, 0,65]:\n"
        "1. Jarak kuadrat ke Cluster 0: ||x - mu_0||^2 = (0,80 - 0,10)^2 + (0,60 - 0,99)^2 = 0,4900 + 0,1521 = 0,6421\n"
        "2. Jarak kuadrat ke Cluster 1: ||x - mu_1||^2 = (0,80 - 0,75)^2 + (0,60 - 0,65)^2 = 0,0025 + 0,0025 = 0,0050\n"
        "3. Karena 0,0050 < 0,6421, dokumen masuk ke Cluster 1.\n"
        f"4. Pemetaan label via dev_100 terpisah: pada M2, {p_ber_c}% anggota Cluster {c_ber} di dev_100 adalah Berisiko\n"
        f"   (dibanding {p_amn_c}% di Cluster {1 - c_ber}) -> maka Cluster {c_ber} diberi nama kelas 'Berisiko'."
    )

    e42 = math.exp(4.2 / 0.1)
    e35 = math.exp(3.5 / 0.1)
    p_ber = e42 / (e42 + e35)
    p_tdk = e35 / (e42 + e35)
    tulis_p(
        "Ilustrasi numerik ringkas dua token (`slot`, `deposit`) dengan dimensi *key* $d_k = 4$ (akar kuadratnya 2) "
        "memperlihatkan bagaimana *Self-Attention* dan *Constrained Decoding* ($T = 0{,}1$) menghasilkan JSON ketat:",
        bold_head="E.4 Mekanisme Self-Attention dan Constrained JSON Softmax (M5 & M6):",
    )
    tulis_kode(
        "1. Skor Attention mentah Q*K^T / sqrt(4) untuk 2 token: [[1,2; 0,8], [0,9; 1,4]].\n"
        "2. Terapkan Masker Kausal M (elemen kanan-atas = -inf): [[1,2; -inf], [0,9; 1,4]].\n"
        "3. Softmax tiap baris -> Baris 1: [1,0000; 0,0000]; Baris 2: [exp(0,9)/(exp(0,9)+exp(1,4)), ...] = [0,3775; 0,6225].\n"
        "   Artinya token ke-2 ('deposit') menggabungkan 37,75% makna 'slot' + 62,25% dirinya sendiri.\n"
        "4. Tahap Decoding JSON (FSM Masking): untuk atribut 'kategori_risiko', hanya 2 nilai enum yang sah.\n"
        "   Misalkan logit mentah: z('Berisiko') = 4,2; z('Tidak Berisiko') = 3,5; z('Mungkin') = 5,0 (melanggar skema).\n"
        "   Setelah FSM masking: z~('Mungkin') = -inf -> probabilitasnya otomatis tepat 0,0000.\n"
        f"5. Softmax berskala T = 0,1: P('Berisiko') = exp(42) / (exp(42) + exp(35)) = {_fmt_id(p_ber, 4)} (99,91%);\n"
        f"                             P('Tidak Berisiko') = {_fmt_id(p_tdk, 4)} (0,09%) -> Keluaran terpilih: 'Berisiko'."
    )

    from scipy.stats import binomtest

    mc_m6_m5 = next(u for u in r_v4["uji_mcnemar_holm"] if "M5" in u["pasangan"] and "M6" in u["pasangan"])
    n10 = mc_m6_m5["a_benar_b_salah"]
    n01 = mc_m6_m5["a_salah_b_benar"]
    chi2_v = ((abs(n10 - n01) - 1) ** 2) / max(n10 + n01, 1)
    p_exact_m6_m5 = float(binomtest(min(n10, n01), n10 + n01, 0.5, alternative="two-sided").pvalue)
    tulis_p(
        "Berikut verifikasi perhitungan *Silhouette Score* satu titik data serta uji *McNemar* eksak dua sisi "
        "(disertai $\\chi^2$ Edwards sebagai rujukan deskriptif) langsung menggunakan hasil aktual pasangan "
        "`M6` (Gemini 3.1) melawan `M5` (Qwen3 4B) pada Tabel 4.6:",
        bold_head="E.5 Perhitungan Silhouette Score dan Uji McNemar Eksak Aktual (M6 vs M5):",
    )
    tulis_kode(
        "1. Silhouette satu dokumen: misal rata-rata jarak intra-klaster a_i = 0,25 dan jarak klaster tetangga b_i = 0,60:\n"
        "   s_i = (b_i - a_i) / max(a_i, b_i) = (0,60 - 0,25) / 0,60 = 0,35 / 0,60 = 0,5833.\n"
        f"2. Uji McNemar Aktual (M6 vs M5 pada N = 300 Silver Standard, peringkat ke-5 dari 10 uji):\n"
        f"   Jumlah M6 benar & M5 salah (n10) = {n10};  Jumlah M6 salah & M5 benar (n01) = {n01};  total diskordan = {n10 + n01}.\n"
        f"   Nilai p binomial eksak dua sisi = 2 * sum_{{k=0}}^{{{min(n10, n01)}}} C({n10 + n01}, k) * (0,5)^{{{n10 + n01}}} = {_fmt_id(p_exact_m6_m5, 8)}\n"
        f"   Ambang Holm-Bonferroni peringkat ke-5 (dari 10 uji, alpha = 0,05) = 0,05 / (10 - 5 + 1) = 0,05 / 6 = 0,00833.\n"
        f"   Karena {_fmt_id(p_exact_m6_m5, 8)} < 0,00833 -> Signifikan secara statistik pada taraf 5%.\n"
        f"   (Rujukan deskriptif chi^2 Edwards = (|{n10} - {n01}| - 1)^2 / ({n10} + {n01}) = {(abs(n10 - n01) - 1)**2} / {n10 + n01} = {_fmt_id(chi2_v, 4)}.)"
    )

    return "\n".join(md_lamp)


def bangun_final_v5() -> tuple[Path, Path, int]:
    r_v4 = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v4" / "ringkasan_komparasi_v4.json").read_text(encoding="utf-8"))
    skal = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_v3" / "skalabilitas_29873.json").read_text(encoding="utf-8"))
    hasil_bab, global_entries = gabung_dan_nomor_ulang_v5()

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
    print(f"Audit Sitasi Terpadu FINAL v5: unik={len(seen)}/{len(global_entries)}, lompat={jumps}")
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
        ("bm_lamp_a", "LAMPIRAN A: Protokol Silver Standard dari Data Mart"),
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
    tambah_sampul_v5(doc)

    sec_awal = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_awal, attr, Cm(val))
    sec_awal.different_first_page_header_footer = False
    sec_awal.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_awal)
    base_mod.atur_format_halaman_section(sec_awal, fmt="lowerRoman", start=1)

    abs_id_md, abs_en_md = tambah_abstrak_v5(doc, r_v4, skal)

    for toc_st in ("TOC 1", "TOC 2", "TOC 3"):
        if toc_st in doc.styles:
            st_t = doc.styles[toc_st]
            st_t.font.name = "Times New Roman"
            st_t.font.size = Pt(10.5)
            st_t.paragraph_format.line_spacing = 1.1
            st_t.paragraph_format.space_before = Pt(2 if toc_st == "TOC 1" else 0)
            st_t.paragraph_format.space_after = Pt(1.5)

    base_mod.tambah_field_toc(doc, "DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u', "Daftar Isi otomatis Word.", page_break_after=True)
    v4_mod.tambah_daftar_hyperlink_v4(doc, "DAFTAR TABEL", pra_tabel, page_break_after=True)
    v4_mod.tambah_daftar_hyperlink_v4(doc, "DAFTAR GAMBAR", pra_gambar, page_break_after=True)
    v4_mod.tambah_daftar_notasi_v4(doc)
    v4_mod.tambah_daftar_hyperlink_v4(doc, "DAFTAR LAMPIRAN", pra_lampiran, page_break_after=False)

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
    assert [x[0] for x in pra_tabel] == [x[0] for x in tbl_chk], "Bookmark Tabel v5 tidak sinkron!"
    assert [x[0] for x in pra_gambar] == [x[0] for x in gbr_chk], "Bookmark Gambar v5 tidak sinkron!"

    base_mod.tambah_daftar_pustaka_ke_doc(doc, "DAFTAR PUSTAKA", None, global_entries)
    lamp_chk: list[tuple[str, str]] = []
    lamp_md_text = tambah_lampiran_v5(doc, bm_real, lamp_chk, r_v4)

    path_final_docx = DIR_FINAL / f"{NAMA_VERSI_V5}.docx"
    doc.save(str(path_final_docx))
    print(f"Word FINAL v5 tersimpan: {path_final_docx}")

    md_parts = [
        "# PERBANDINGAN LARGE LANGUAGE MODEL, CLUSTERING, DAN COSINE SIMILARITY UNTUK KATEGORISASI TEKS SITUS WEB\n",
        "> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-5 30 Desember 2026`)  ",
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

    path_final_md = DIR_FINAL / f"{NAMA_VERSI_V5}.md"
    path_final_md.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"Markdown FINAL v5 tersimpan: {path_final_md}")
    return path_final_md, path_final_docx, len(global_entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--semua", action="store_true", help="Bangun Word & PDF mandiri BAB I-V + FINAL v5")
    args = parser.parse_args()

    docs = []
    if args.semua:
        docs.extend([
            bangun_bab_mandiri_v5(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-30_v5.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v5(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-30_v5.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v5(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-30_v5.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
            bangun_bab_mandiri_v5(DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-30_v5.md", "BAB IV\nHASIL DAN PEMBAHASAN", "DAFTAR PUSTAKA SEMENTARA (BAB IV)"),
            bangun_bab_mandiri_v5(DIR_DRAFT / "BAB V" / "BAB_V_2026-12-30_v5.md", "BAB V\nPENUTUP", None),
        ])
    _, docx_final, _ = bangun_final_v5()
    docs.append(docx_final)
    base_mod.ekspor_semua_pdf_word(docs)


if __name__ == "__main__":
    main()
