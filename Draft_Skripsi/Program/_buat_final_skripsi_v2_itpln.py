r"""
Kompiler Lengkap Skripsi Resmi Standar ITPLN 2025 — VERSI 2 (PD-A03-2-003-03):
1. Menghasilkan Word (.docx) dan PDF (.pdf) mandiri untuk setiap bab versi-2 (`BAB_I_2026-12-22_v2` .. `BAB_V_2026-12-22_v2`).
2. Menggabungkan seluruh naskah utuh menjadi:
   `D:\SKRIPSI\Draft_Skripsi\FINAL\versi-2 22 Desember 2026.{md,docx,pdf}`
   mencakup:
   - Halaman Sampul & Halaman Judul Dalam resmi ITPLN 2025
   - Abstrak (ID) & Abstract (EN) (1 paragraf 150-250 kata, spasi 1, 5 kata kunci urut abjad)
   - Daftar Isi, Daftar Tabel, Daftar Gambar, Daftar Notasi, dan Daftar Lampiran (live Word TOC & PAGEREF)
   - BAB I s.d. BAB V versi-2 dengan penomoran sitasi IEEE terpadu sekuensial [1]..[N]
   - 14 persamaan native Word Equation Editor (OMML) (3.1)-(3.14)
   - Daftar Pustaka Terpadu + Lampiran A, B, C, dan D (Reproduksibilitas Penuh!).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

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
    mfrac,
    mr,
    msub,
    tambah_nomor_halaman_tengah_bawah,
    tambah_persamaan_omml,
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

# Tambah Persamaan (3.14) Cohen's Kappa ke OMML_EQUATIONS
OMML_EQUATIONS["3.14"] = (
    mr("κ") + mr(" = ", False)
    + mfrac(
        msub(mr("P"), mr("o")) + mr(" − ", False) + msub(mr("P"), mr("e")),
        mr("1 − ", False) + msub(mr("P"), mr("e")),
    )
)

# Perluas INLINE_MATH_MAP untuk simbol v2 dan Daftar Notasi
INLINE_MATH_MAP.update({
    r"2 \times 2": [("2 × 2", False, False, False, False)],
    r"\kappa": [("κ", False, True, False, False)],
    r"P_o": [("P", False, True, False, False), ("o", False, True, True, False)],
    r"P_e": [("P", False, True, False, False), ("e", False, True, True, False)],
    r"K = 9": [("K", False, True, False, False), (" = 9", False, False, False, False)],
    r"N = 250": [("N", False, True, False, False), (" = 250", False, False, False, False)],
    r"N = 241": [("N", False, True, False, False), (" = 241", False, False, False, False)],
    r"N = 30": [("N", False, True, False, False), (" = 30", False, False, False, False)],
    r"B = 1": [("B", False, True, False, False), (" = 1", False, False, False, False)],
    r"p < 0{,}001": [("p", False, True, False, False), (" < 0,001", False, False, False, False)],
    r"p < 0{,}01": [("p", False, True, False, False), (" < 0,01", False, False, False, False)],
    r"p < 0{,}05": [("p", False, True, False, False), (" < 0,05", False, False, False, False)],
    r"\alpha = 0{,}05": [("α", False, True, False, False), (" = 0,05", False, False, False, False)],
    r"\alpha": [("α", False, True, False, False)],
    r"\chi^2": [("χ", False, True, False, False), ("2", False, False, False, True)],
    r"n_{10}": [("n", False, True, False, False), ("10", False, False, True, False)],
    r"n_{01}": [("n", False, True, False, False), ("01", False, False, True, False)],
    r"\Delta F1": [("ΔF1", False, True, False, False)],
    r"Q": [("Q", False, True, False, False)],
    r"K": [("K", False, True, False, False)],
    r"M": [("M", False, True, False, False)],
    r"Q, K": [("Q, K", False, True, False, False)],
    r"Q, K, V": [("Q, K, V", False, True, False, False)],
    r"\ge 3": [("≥ 3", False, False, False, False)],
    r"H^{(0)}, H^{(l)}": [
        ("H", False, True, False, False), ("(0)", False, False, False, True),
        (", ", False, False, False, False),
        ("H", False, True, False, False), ("(l)", False, True, False, True),
    ],
    r"d_k, d_{\text{model}}": [
        ("d", False, True, False, False), ("k", False, True, True, False),
        (", ", False, False, False, False),
        ("d", False, True, False, False), ("model", False, False, True, False),
    ],
    r"\tilde{z}_{t,v}, T": [
        ("z̃", False, True, False, False), ("t,v", False, True, True, False),
        (", ", False, False, False, False), ("T", False, True, False, False),
    ],
    r"N, K, N_c": [
        ("N, K, N", False, True, False, False), ("c", False, True, True, False),
    ],
    r"TP_c, FP_c, FN_c": [
        ("TP", False, False, False, False), ("c", False, True, True, False), (", ", False, False, False, False),
        ("FP", False, False, False, False), ("c", False, True, True, False), (", ", False, False, False, False),
        ("FN", False, False, False, False), ("c", False, True, True, False),
    ],
    r"\kappa, P_o, P_e": [
        ("κ, P", False, True, False, False), ("o", False, True, True, False),
        (", P", False, True, False, False), ("e", False, True, True, False),
    ],
    r"\chi^2, n_{10}, n_{01}, \alpha": [
        ("χ", False, True, False, False), ("2", False, False, False, True), (", ", False, False, False, False),
        ("n", False, True, False, False), ("10", False, False, True, False), (", ", False, False, False, False),
        ("n", False, True, False, False), ("01", False, False, True, False), (", α", False, True, False, False),
    ],
    r"N = 107.852": [("N", False, True, False, False), (" = 107.852", False, False, False, False)],
    r"\kappa = 0{,}7875": [("κ", False, True, False, False), (" = 0,7875", False, False, False, False)],
    r"0{,}0071": [("0,0071", False, False, False, False)],
    r"0{,}00714": [("0,00714", False, False, False, False)],
    r"n = 1": [("n", False, True, False, False), (" = 1", False, False, False, False)],
    r"n = 3": [("n", False, True, False, False), (" = 3", False, False, False, False)],
    r"n = 4": [("n", False, True, False, False), (" = 4", False, False, False, False)],
    r"n = 7": [("n", False, True, False, False), (" = 7", False, False, False, False)],
    r"n=0": [("n", False, True, False, False), (" = 0", False, False, False, False)],
    r"n=6": [("n", False, True, False, False), (" = 6", False, False, False, False)],
    r"n=55": [("n", False, True, False, False), (" = 55", False, False, False, False)],
    r"n=189": [("n", False, True, False, False), (" = 189", False, False, False, False)],
    r"n_{10} = 5": [("n", False, True, False, False), ("10", False, False, True, False), (" = 5", False, False, False, False)],
    r"n_{10} = 7": [("n", False, True, False, False), ("10", False, False, True, False), (" = 7", False, False, False, False)],
    r"n_{10} = 14": [("n", False, True, False, False), ("10", False, False, True, False), (" = 14", False, False, False, False)],
    r"n_{01} = 1": [("n", False, True, False, False), ("01", False, False, True, False), (" = 1", False, False, False, False)],
    r"n_{01} = 2": [("n", False, True, False, False), ("01", False, False, True, False), (" = 2", False, False, False, False)],
    r"n_{01} = 3": [("n", False, True, False, False), ("01", False, False, True, False), (" = 3", False, False, False, False)],
    r"p = 0{,}00150 < 0{,}00556": [("p", False, True, False, False), (" = 0,00150 < 0,00556", False, False, False, False)],
    r"p = 0{,}00418 < 0{,}00625": [("p", False, True, False, False), (" = 0,00418 < 0,00625", False, False, False, False)],
    r"p = 0{,}01921 < 0{,}05": [("p", False, True, False, False), (" = 0,01921 < 0,05", False, False, False, False)],
    r"p = 0{,}0192": [("p", False, True, False, False), (" = 0,0192", False, False, False, False)],
    r"p = 0{,}0703": [("p", False, True, False, False), (" = 0,0703", False, False, False, False)],
    r"p = 0{,}3877": [("p", False, True, False, False), (" = 0,3877", False, False, False, False)],
    r"p = 0{,}7266": [("p", False, True, False, False), (" = 0,7266", False, False, False, False)],
    r"N_{\text{strict}} = 241": [("N", False, True, False, False), ("strict", False, False, True, False), (" = 241", False, False, False, False)],
})

# Perbarui/tambah lebar kolom resmi (total persis 15,0 cm) untuk seluruh tabel v2
ALL_TABLE_WIDTHS.update({
    "Daftar Simbol": ([3.6, 11.4], 9.5),
    "Tabel 2.1": ([0.7, 2.7, 3.8, 3.6, 4.2], 9.0),
    "Tabel 2.2": ([3.8, 1.1, 1.5, 1.6, 1.1, 1.7, 1.4, 2.8], 8.5),
    "Tabel 3.8": ([0.8, 3.8, 10.4], 9.5),
    "Tabel 4.1": ([0.8, 9.2, 2.7, 2.3], 9.5),
    "Tabel 4.2": ([0.8, 9.2, 2.7, 2.3], 9.5),
    "Tabel 4.3": ([0.7, 2.4, 1.4, 1.6, 1.5, 1.6, 5.8], 8.8),
    "Tabel 4.4": ([0.7, 2.6, 3.6, 3.3, 2.5, 2.3], 9.5),
    "Tabel 4.5": ([0.8, 2.9, 2.3, 2.2, 1.2, 2.0, 1.5, 2.1], 7.8),
    "Tabel 4.6": ([2.5, 1.0, 1.6, 1.6, 1.6, 1.6, 1.6, 1.7, 1.8], 8.2),
    "Tabel 4.7": ([0.6, 3.7, 2.5, 0.9, 0.9, 1.5, 1.7, 1.7, 1.5], 7.8),
    "Tabel 4.8": ([2.3, 1.6, 2.6, 2.6, 2.9, 3.0], 8.6),
    "Tabel 4.9": ([3.0, 1.6, 2.4, 2.8, 2.6, 2.6], 8.2),
    "Tabel 4.10": ([1.2, 2.7, 3.2, 2.7, 3.5, 1.7], 8.0),
    "Tabel 4.11": ([0.7, 3.9, 1.3, 1.6, 7.5], 8.6),
})

NAMA_VERSI_V2 = "versi-2 22 Desember 2026"

DAFTAR_BAB_V2 = [
    ("BAB I", "BAB I\nPENDAHULUAN", DIR_DRAFT / "BAB I" / "BAB_I_2026-12-22_v2.md"),
    ("BAB II", "BAB II\nTINJAUAN PUSTAKA", DIR_DRAFT / "BAB II" / "BAB_II_2026-12-22_v2.md"),
    ("BAB III", "BAB III\nMETODOLOGI PENELITIAN", DIR_DRAFT / "BAB III" / "BAB_III_2026-12-22_v2.md"),
    ("BAB IV", "BAB IV\nHASIL DAN PEMBAHASAN", DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-22_v2.md"),
    ("BAB V", "BAB V\nPENUTUP", DIR_DRAFT / "BAB V" / "BAB_V_2026-12-22_v2.md"),
]


def gabung_dan_nomor_ulang_v2() -> tuple[list[tuple[str, str, str]], list[str]]:
    global_key_to_id: dict[str, int] = {}
    global_entries: list[str] = []
    hasil_bab: list[tuple[str, str, str]] = []
    pat_cite = re.compile(r"\[(\d+)\](?:\s*[–-]\s*\[(\d+)\])?")

    for kode_bab, judul_bab, path_md in DAFTAR_BAB_V2:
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


def bangun_bab_mandiri_v2(path_md: Path, judul_bab: str, label_dp: str | None) -> Path:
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
    print(f"Word mandiri v2 tersimpan: {path_docx}")
    return path_docx


def tambah_sampul_dan_judul_dalam_v2(doc: Document) -> None:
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

    # Halaman 1: Sampul Luar
    p_c("SKRIPSI", 16, True, before=6, after=26)
    p_c(
        "PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI\n"
        "OTOMATIS KATEGORI SITUS WEB BERDASARKAN\n"
        "URL DAN KONTEN HALAMAN",
        13.0, True, before=0, after=32,
    )
    p_c("DRAF GABUNGAN LENGKAP (VERSI 2, 22 DESEMBER 2026)", 11, False, before=0, after=42, italic=True)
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


def tambah_abstrak_dua_bahasa(doc: Document, r_v2: dict) -> tuple[str, str]:
    """Menambahkan Abstrak (ID) dan Abstract (EN) dalam 1 halaman (spasi 1,0, 1 paragraf 150-250 kata, maks 5 kata kunci abjad)."""
    c = r_v2["eksperimen"]["C_model31"]
    a = r_v2["eksperimen"]["A_utama"]
    m1 = r_v2["baseline_non_llm"]["M1_keyword"]
    m2 = r_v2["baseline_non_llm"]["M2_tfidf_svm"]
    acc_c = f"{c['level1_9kategori']['accuracy']*100:.2f}".replace(".", ",")
    mf1_c = f"{c['level1_9kategori']['macro_f1']*100:.2f}".replace(".", ",")
    wf1_c = f"{c['level1_9kategori']['weighted_f1']*100:.2f}".replace(".", ",")
    f1il_c = f"{c['level3_biner_dari_kategori']['f1_ilegal']*100:.2f}".replace(".", ",")
    acc_m1 = f"{m1['level1_9kategori']['accuracy']*100:.2f}".replace(".", ",")
    acc_m2 = f"{m2['level1_9kategori']['accuracy']*100:.2f}".replace(".", ",")
    b1_agr = f"{r_v2['konsistensi_batch1_vs_batch10']['kesepakatan_9kelas_persen']:.1f}".replace(".", ",")

    abstrak_id = (
        "Pertumbuhan situs web ilegal seperti perjudian daring, pinjaman daring tanpa izin, phishing, situs bajakan, malware, "
        "dan pornografi di Indonesia terus meningkat dengan perputaran domain cepat sehingga metode daftar hitam statis dan "
        "penyaringan kata kunci kerap tertinggal. Penelitian ini menerapkan siklus CRISP-DM secara menyeluruh untuk merancang, "
        "membangun, dan mengevaluasi sistem klasifikasi otomatis sembilan kategori situs web berbasis Large Language Model (LLM) "
        "dari kombinasi URL, metadata teknis pasif, dan konten halaman. Akuisisi konkuren berbahasa Go pada VPS Singapura "
        "menghimpun 107.830 rekaman mentah (101.109 situs unik) yang diproses melalui ETL dan deduplikasi SHA-256 pada Data "
        "Warehouse PostgreSQL 16 menjadi Data Mart bersih berisi 31.955 situs (29.873 konten unik multibahasa). Kriteria "
        "regulasi Indonesia dikodifikasikan ke dalam instruksi sistem v2 bersama keluaran terstruktur JSON Pydantic pada "
        f"model Google Gemini Flash-Lite. Evaluasi pada 250 sampel Gold Standard menunjukkan konfigurasi terbaik "
        f"gemini-3.1-flash-lite mencapai Accuracy sembilan kelas {acc_c}%, Macro-F1 {mf1_c}%, Weighted-F1 {wf1_c}%, "
        f"dan F1 biner ilegal {f1il_c}% dengan kepatuhan JSON 100%, melampaui baseline kata kunci ({acc_m1}%) secara "
        f"signifikan serta unggul Macro-F1 atas TF-IDF Linear SVM ({acc_m2}% Accuracy), disertai kesepakatan {b1_agr}% "
        "antar-mode batch dan portal web Next.js untuk penyaringan awal."
    )
    kata_kunci_id = "CRISP-DM, Data Warehouse, Klasifikasi Situs Web, Large Language Model, Structured Output."

    acc_c_en = f"{c['level1_9kategori']['accuracy']*100:.2f}"
    mf1_c_en = f"{c['level1_9kategori']['macro_f1']*100:.2f}"
    wf1_c_en = f"{c['level1_9kategori']['weighted_f1']*100:.2f}"
    f1il_c_en = f"{c['level3_biner_dari_kategori']['f1_ilegal']*100:.2f}"
    acc_m1_en = f"{m1['level1_9kategori']['accuracy']*100:.2f}"
    acc_m2_en = f"{m2['level1_9kategori']['accuracy']*100:.2f}"
    b1_agr_en = f"{r_v2['konsistensi_batch1_vs_batch10']['kesepakatan_9kelas_persen']:.1f}"

    abstract_en = (
        "The rapid proliferation of illegal websites such as online gambling, unlicensed lending, phishing, piracy, malware, "
        "and pornography in Indonesia outpaces static blacklists and simple keyword filters due to short domain lifespans. "
        "This study adopts the complete CRISP-DM lifecycle to design, implement, and evaluate an automated nine-category "
        "website classification system using Large Language Models (LLMs) over combined URLs, passive technical metadata, and "
        "webpage content. A concurrent Go crawler on a Singapore VPS collected 107,830 raw records (101,109 unique sites), "
        "transformed via Python ETL and SHA-256 deduplication in a PostgreSQL 16 Data Warehouse into a 31,955-site curated "
        "Data Mart (29,873 unique multilingual pages). Indonesian legal criteria were codified into v2 system prompts with "
        f"Pydantic JSON structured outputs on Gemini Flash-Lite models. On 250 Gold Standard sites, gemini-3.1-flash-lite "
        f"with v2 rules achieves {acc_c_en}% nine-class accuracy, {mf1_c_en}% Macro-F1, {wf1_c_en}% Weighted-F1, and "
        f"{f1il_c_en}% binary illegal F1 with 100% JSON schema compliance, significantly outperforming the keyword baseline "
        f"({acc_m1_en}%) and exceeding supervised TF-IDF Linear SVM ({acc_m2_en}% accuracy) on Macro-F1 without training labels, "
        f"with {b1_agr_en}% batch-to-single agreement in the deployed Next.js screening portal."
    )
    keywords_en = "CRISP-DM, Data Warehouse, Large Language Model, Structured Output, Website Classification."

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


def tambah_daftar_notasi(doc: Document) -> None:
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
        ["$x_i = (u_i, m_i, c_i)$", "Representasi masukan situs ke-$i$ meliputi URL ($u_i$), metadata teknis ($m_i$), dan konten ($c_i$)."],
        ["$H^{(0)}, H^{(l)}$", "Matriks representasi vektor token pada lapisan awal dan lapisan Transformer ke-$l$."],
        ["$Q, K, V$", "Matriks proyeksi *Query*, *Key*, dan *Value* pada mekanisme *Self-Attention*."],
        ["$d_k, d_{\\text{model}}$", "Dimensi vektor *key* per kepala perhatian dan dimensi tersembunyi model Transformer."],
        ["$M$", "Matriks masker kausal segitiga atas ($-\\infty$ untuk $i < j$) pada *decoder* autoregresif."],
        ["$\\tilde{z}_{t,v}, T$", "*Logit* termasking pada langkah ke-$t$ untuk token $v$ dan parameter *temperature* ($T = 0{,}1$)."],
        ["$N, K, N_c$", "Jumlah total sampel uji ($N = 250$), jumlah kelas ($K = 9$), dan jumlah dukungan kelas ke-$c$."],
        ["$TP_c, FP_c, FN_c$", "Jumlah prediksi benar positif, salah positif, dan salah negatif pada kategori ke-$c$."],
        ["$\\kappa, P_o, P_e$", "Koefisien *Cohen's Kappa*, proporsi kesepakatan aktual, dan kesepakatan kebetulan."],
        ["$\\chi^2, n_{10}, n_{01}, \\alpha$", "Statistik McNemar terkoreksi Edwards, pasangan diskordan, dan taraf signifikansi ($\\alpha = 0{,}05$)."],
    ]
    tambah_tabel_resmi(doc, "Daftar Simbol dan Notasi Matematis", ["Simbol", "Keterangan"], notasi_rows, pakai_gaya_daftar=False)
    doc.add_page_break()


def tambah_lampiran_lengkap(doc: Document, bm_counter: list[int], daftar_lampiran_bm: list[tuple[str, str]], r_v2: dict) -> str:
    """Menambahkan Lampiran A, B, C, dan D (reproduksibilitas penuh!) ke Word & mengembalikan teks MD-nya."""
    from klasifikasi_llm import INSTRUKSI_SISTEM_V1, INSTRUKSI_SISTEM_V2

    md_lamp: list[str] = ["# LAMPIRAN\n"]

    def judul_lamp(bm_name: str, judul: str):
        h = doc.add_heading(judul, level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.page_break_before = True
        bm_counter[0] += 1
        tambah_bookmark_pada_paragraf(h, bm_name, bm_counter[0])
        daftar_lampiran_bm.append((bm_name, judul))
        md_lamp.append(f"## {judul}\n")

    def tulis_blok_kode(teks_kode: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(8)
        r = p.add_run(teks_kode.strip())
        r.font.name = "Courier New"
        r.font.size = Pt(8.2)
        md_lamp.append("```text\n" + teks_kode.strip() + "\n```\n")

    def tulis_p(teks: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.first_line_indent = Cm(1.0)
        p.paragraph_format.space_after = Pt(5)
        tambah_teks_inline(p, teks, font_size=11.0)
        md_lamp.append(teks + "\n")

    # LAMPIRAN A: Pedoman Anotasi 9 Kategori & Prioritas Konflik
    judul_lamp("bm_lamp_a", "LAMPIRAN A: PEDOMAN ANOTASI SEMBILAN KATEGORI DAN PRIORITAS KONFLIK")
    tulis_p(
        "Pedoman ini digunakan untuk pelabelan *blind* 250 sampel *Gold Standard* tanpa memperlihatkan `kategori_awal` "
        "maupun prediksi model LLM. Setiap situs dinilai dari URL ter-*defang* (`hxxps://`), metadata HTTP/SSL, "
        "teks hasil *crawling*, tangkapan layar PNG *sandbox*, terjemahan literal non-LLM, dan skor reputasi VirusTotal v3."
    )
    tulis_p(
        "Urutan Prioritas Konflik Label Tunggal: (1) `malware` atau `phishing_scam` apabila terdapat ancaman keamanan "
        "langsung seperti pencurian kredensial, peringatan eksplisit *Suspected Phishing*, atau distribusi berkas berbahaya; "
        "(2) kategori ilegal konten spesifik (`judi_online`, `pinjol_ilegal`, `bajakan`, `pornografi`) sesuai muatan dominan; "
        "(3) `parkir_mati` bila halaman kosong/error/parkir tanpa bukti ilegal; `legal_aman` bila layanan sah atau artikel "
        "edukasi/berita sesuai R1/R2; serta `lainnya` khusus halaman aktif abu-abu yang memerlukan peninjauan manual."
    )

    # LAMPIRAN B: Teks Utuh System Prompt v1 & v2
    judul_lamp("bm_lamp_b", "LAMPIRAN B: TEKS LENGKAP SYSTEM PROMPT VERSI V1 DAN V2")
    tulis_p("1. Instruksi Sistem Versi Baseline (`v1_baseline`, sebelum kodifikasi definisi operasional BAB III):")
    tulis_blok_kode(INSTRUKSI_SISTEM_V1)
    tulis_p("2. Instruksi Sistem Versi Terkodifikasi (`v2_lengkap` & `v2_tanpa_metadata`, berbasis Tabel 3.2 & R1-R5):")
    tulis_blok_kode(INSTRUKSI_SISTEM_V2)

    # LAMPIRAN C: Skema Pydantic JSON Output
    judul_lamp("bm_lamp_c", "LAMPIRAN C: SKEMA PYDANTIC STRUCTURED JSON OUTPUT")
    tulis_p("Berikut adalah kode skema Pydantic v2 (`3_Modelling/skema_json_llm.py`) yang diteruskan ke parameter `response_format` Gemini API:")
    skema_src = (DIR_ROOT / "3_Modelling" / "skema_json_llm.py").read_text(encoding="utf-8")
    tulis_blok_kode(skema_src)

    # LAMPIRAN D: Daftar 25 Sampel Error Analysis Model Terbaik C (Teranonimisasi / Defanged)
    judul_lamp("bm_lamp_d", "LAMPIRAN D: DAFTAR 25 SAMPEL ANALISIS KESALAHAN MODEL TERBAIK C (TERANONIMISASI)")
    tulis_p(
        "Seluruh nama domain pada tabel berikut telah di-defang (`[.]`) dan sebagian domain bisnis sah disamarkan sebagian "
        "karakternya untuk keamanan serta mencegah salah atribusi terhadap pihak ketiga."
    )
    path_csv_c = DIR_ROOT / "4_Hasil" / "evaluasi_bab4" / "analisis_kesalahan_model_terbaik_C.csv"
    if path_csv_c.exists():
        label_akar_pendek = {
            "Ambiguitas Halaman Parkir, Error HTTP, atau Konten Sangat Minim": "Temporal Drift / Parkir / Error / Minim",
            "Perbedaan Interpretasi Lainnya": "Interpretasi Portal Unduhan & Lainnya",
            "Wilayah Abu-Abu Kategori Lainnya vs Kategori Spesifik": "Wilayah Abu-Abu Kategori Lainnya",
            "Disambiguasi Pelaku Ilegal vs Edukasi/Fintech Resmi (R1/R2)": "Ketidaksesuaian Label Fintech OJK vs Pinjol",
            "Situs Terinfeksi/Tersamar (Terdeteksi VirusTotal, Konten Statis Tampak Wajar)": "Situs Terinfeksi/Tersamar (VT >= 3)",
            "Nuansa Konteks Bahasa Asing / Situs Non-Indonesia": "Nuansa Konteks Bahasa Asing",
            "Tumpang Tindih Batas Kategori Ilegal (mis. Bajakan/Malware/Phishing/Judi)": "Tumpang Tindih Batas Kategori Ilegal",
        }
        rows_err = []
        with path_csv_c.open("r", encoding="utf-8-sig") as f:
            for idx, r in enumerate(csv.DictReader(f)):
                if idx >= 25:
                    break
                dom = r["domain"]
                if r["gold_kategori"] in ("legal_aman", "pinjol_ilegal") or int(r.get("vt_malicious") or 0) >= 3:
                    parts = dom.split(".")
                    if len(parts) >= 2 and len(parts[0]) > 4:
                        parts[0] = parts[0][:3] + "***" + parts[0][-1:]
                    dom_safe = "[.]".join(parts)
                else:
                    dom_safe = dom.replace(".", "[.]")
                rows_err.append([
                    f"#{r['urutan_uji']}",
                    dom_safe,
                    r["gold_kategori"],
                    r["pred_kategori"],
                    f"{r['vt_malicious']}/{r['vt_suspicious']}",
                    label_akar_pendek.get(r["akar_penyebab"], r["akar_penyebab"]),
                ])
        ALL_TABLE_WIDTHS["Lampiran D"] = ([1.1, 3.8, 2.3, 2.3, 1.4, 4.1], 8.0)
        tambah_tabel_resmi(
            doc,
            "Lampiran D  25 Sampel Ketidaksesuaian Model Terbaik C (Gemini 3.1 Flash-Lite, v2 Lengkap)",
            ["#Uji", "Domain (Defanged)", "Gold", "Prediksi C", "VT", "Kelompok Akar Penyebab"],
            rows_err,
            pakai_gaya_daftar=False,
        )
        md_lamp.append("| #Uji | Domain (Defanged) | Gold | Prediksi C | VT | Akar Penyebab |\n| --: | --- | --- | --- | :-: | --- |\n")
        for rw in rows_err:
            md_lamp.append("| " + " | ".join(rw) + " |\n")

    return "\n".join(md_lamp)


def bangun_final_v2() -> tuple[Path, Path, int]:
    r_v2 = json.loads((DIR_ROOT / "4_Hasil" / "evaluasi_bab4" / "ringkasan_evaluasi_gold_v2.json").read_text(encoding="utf-8"))
    hasil_bab, global_entries = gabung_dan_nomor_ulang_v2()

    # Validasi ketat sitasi terpadu [1]..[N]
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
            if c != mx + 1: jumps.append((c, mx + 1))
            if c > mx: mx = c
    print(f"Audit Sitasi Terpadu FINAL v2: unik={len(seen)}/{len(global_entries)}, lompat={jumps}")
    assert len(seen) == len(global_entries) and not jumps

    # Pra-ekstrak daftar Tabel & Gambar untuk PAGEREF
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
        ("bm_lamp_a", "LAMPIRAN A: Pedoman Anotasi Sembilan Kategori dan Prioritas Konflik"),
        ("bm_lamp_b", "LAMPIRAN B: Teks Lengkap System Prompt Versi v1 dan v2"),
        ("bm_lamp_c", "LAMPIRAN C: Skema Pydantic Structured JSON Output"),
        ("bm_lamp_d", "LAMPIRAN D: Daftar 25 Sampel Analisis Kesalahan Model Terbaik C (Teranonimisasi)"),
    ]

    # Bangun Word FINAL v2
    doc = Document()
    konfig_gaya_itpln_2025(doc)
    pastikan_gaya_caption_daftar(doc)

    # Section 0: Sampul Luar tanpa nomor halaman
    sec_cover = doc.sections[0]
    sec_cover.different_first_page_header_footer = True
    tambah_sampul_dan_judul_dalam_v2(doc)

    # Section 1: Bagian Awal bernomor Romawi kecil i, ii, iii...
    sec_awal = doc.add_section(WD_SECTION_START.NEW_PAGE)
    for attr, val in (("page_width", 21.0), ("page_height", 29.7), ("top_margin", 3.5), ("left_margin", 4.0), ("right_margin", 2.0), ("bottom_margin", 3.5)):
        setattr(sec_awal, attr, Cm(val))
    sec_awal.different_first_page_header_footer = False
    sec_awal.footer.is_linked_to_previous = False
    tambah_nomor_halaman_tengah_bawah(sec_awal)
    atur_format_halaman_section(sec_awal, fmt="lowerRoman", start=1)

    abs_id_md, abs_en_md = tambah_abstrak_dua_bahasa(doc, r_v2)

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
    tambah_daftar_notasi(doc)
    tambah_daftar_berbasis_pageref(doc, "DAFTAR LAMPIRAN", pra_lampiran, page_break_after=False)

    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    doc.settings.element.append(uf)

    # Section 2: Bagian Isi + Daftar Pustaka + Lampiran (nomor Arab mulai 1)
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
            doc, body_md, base_dir_gambar=DIR_GAMBAR, pakai_gaya_daftar=True,
            bm_counter=bm_real, daftar_tabel_out=tbl_chk, daftar_gambar_out=gbr_chk,
        )
    assert [x[0] for x in pra_tabel] == [x[0] for x in tbl_chk], "Bookmark Tabel v2 tidak sinkron!"
    assert [x[0] for x in pra_gambar] == [x[0] for x in gbr_chk], "Bookmark Gambar v2 tidak sinkron!"

    tambah_daftar_pustaka_ke_doc(doc, "DAFTAR PUSTAKA", None, global_entries)
    lamp_chk: list[tuple[str, str]] = []
    lamp_md_text = tambah_lampiran_lengkap(doc, bm_real, lamp_chk, r_v2)

    path_final_docx = DIR_FINAL / f"{NAMA_VERSI_V2}.docx"
    doc.save(str(path_final_docx))
    print(f"Word FINAL v2 tersimpan: {path_final_docx}")

    # Simpan Markdown FINAL v2 lengkap
    md_parts = [
        "# PENERAPAN LARGE LANGUAGE MODEL UNTUK KLASIFIKASI OTOMATIS KATEGORI SITUS WEB BERDASARKAN URL DAN KONTEN HALAMAN\n",
        "> **Dokumen:** Draf Gabungan Lengkap Skripsi S1 (`FINAL / versi-2 22 Desember 2026`)  ",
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

    path_final_md = DIR_FINAL / f"{NAMA_VERSI_V2}.md"
    path_final_md.write_text("\n".join(md_parts), encoding="utf-8")
    print(f"Markdown FINAL v2 tersimpan: {path_final_md}")
    return path_final_md, path_final_docx, len(global_entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bab123-saja", action="store_true", help="Hanya bangun Word & PDF mandiri BAB I, II, III v2")
    args = parser.parse_args()

    if args.bab123_saja:
        docs = [
            bangun_bab_mandiri_v2(DIR_DRAFT / "BAB I" / "BAB_I_2026-12-22_v2.md", "BAB I\nPENDAHULUAN", "DAFTAR PUSTAKA SEMENTARA (BAB I)"),
            bangun_bab_mandiri_v2(DIR_DRAFT / "BAB II" / "BAB_II_2026-12-22_v2.md", "BAB II\nTINJAUAN PUSTAKA", "DAFTAR PUSTAKA SEMENTARA (BAB II)"),
            bangun_bab_mandiri_v2(DIR_DRAFT / "BAB III" / "BAB_III_2026-12-22_v2.md", "BAB III\nMETODOLOGI PENELITIAN", "DAFTAR PUSTAKA SEMENTARA (BAB III)"),
        ]
        ekspor_semua_pdf_word(docs)
        return

    docs = [
        bangun_bab_mandiri_v2(DIR_DRAFT / "BAB IV" / "BAB_IV_2026-12-22_v2.md", "BAB IV\nHASIL DAN PEMBAHASAN", "DAFTAR PUSTAKA SEMENTARA (BAB IV)"),
        bangun_bab_mandiri_v2(DIR_DRAFT / "BAB V" / "BAB_V_2026-12-22_v2.md", "BAB V\nPENUTUP", None),
    ]
    _, docx_final, _ = bangun_final_v2()
    docs.append(docx_final)
    ekspor_semua_pdf_word(docs)


if __name__ == "__main__":
    main()
