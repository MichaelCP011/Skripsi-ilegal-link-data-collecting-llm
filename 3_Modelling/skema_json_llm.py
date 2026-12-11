"""
Skema output JSON terstruktur (Pydantic v2) untuk hasil klasifikasi situs oleh Gemini API.
Setiap field dirancang cocok 1-ke-1 dengan tabel `fakta_hasil_analisis_llm` di PostgreSQL.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

StatusLegalitas = Literal["ilegal", "legal", "tidak_pasti"]
StatusKeamanan = Literal["tidak_aman", "aman", "mencurigakan"]
KodeKategori = Literal[
    "judi_online",
    "pinjol_ilegal",
    "phishing_scam",
    "bajakan",
    "malware",
    "pornografi",
    "legal_aman",
    "parkir_mati",
    "lainnya",
]


class HasilAnalisisSatuSitus(BaseModel):
    id_situs: int = Field(
        description="ID situs persis seperti yang diberikan pada data input."
    )
    status_legalitas: StatusLegalitas = Field(
        description="Status legalitas situs berdasarkan regulasi Indonesia: ilegal, legal, atau tidak_pasti."
    )
    status_keamanan: StatusKeamanan = Field(
        description="Tingkat keamanan bagi pengguna: tidak_aman, aman, atau mencurigakan."
    )
    kode_kategori: KodeKategori = Field(
        description=(
            "Kategori paling spesifik: judi_online, pinjol_ilegal, phishing_scam, "
            "bajakan, malware, pornografi, legal_aman, parkir_mati, atau lainnya."
        )
    )
    skor_risiko: int = Field(
        ge=0,
        le=100,
        description="Skor risiko bahaya/ilegalitas 0 (sangat aman) hingga 100 (sangat berbahaya/ilegal).",
    )
    tingkat_keyakinan: float = Field(
        ge=0.0,
        le=1.0,
        description="Tingkat keyakinan klasifikasi antara 0.0 hingga 1.0.",
    )
    nama_brand: str = Field(
        default="",
        description="Nama brand, organisasi, atau nama situs yang terdeteksi (kosongkan jika tidak jelas).",
    )
    indikator_terdeteksi: list[str] = Field(
        default_factory=list,
        description="Daftar 1-5 bukti atau indikator utama dari teks/URL/metadata yang mendasari klasifikasi.",
    )
    ringkasan_analisis: str = Field(
        description="Ringkasan singkat 1-2 kalimat dalam Bahasa Indonesia mengenai isi situs dan alasan klasifikasinya."
    )


class BatchHasilAnalisis(BaseModel):
    hasil: list[HasilAnalisisSatuSitus] = Field(
        description="Daftar hasil analisis terurut sesuai setiap situs yang dikirim dalam batch input."
    )
