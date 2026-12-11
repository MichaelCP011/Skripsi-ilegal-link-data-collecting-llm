"""
Modul pembersihan teks, normalisasi URL, ekstraksi TLD, deteksi bahasa,
dan pembuatan sidik jari SHA-256 untuk deduplikasi konten di Data Warehouse.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import tldextract
from langdetect import DetectorFactory, LangDetectException, detect

# Pastikan hasil deteksi bahasa konsisten (deterministik) setiap kali dijalankan
DetectorFactory.seed = 0

# Gunakan snapshot lokal agar tidak melakukan request jaringan saat ekstrak TLD
_EKSTRAKTOR_TLD = tldextract.TLDExtract(suffix_list_urls=())

_RE_SPASI = re.compile(r"\s+")
_RE_ZERO_WIDTH = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_PARAM_PELACAK = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "fbclid", "gclid", "mc_cid", "mc_eid", "ref",
}


def bersihkan_teks(teks: str | None) -> str:
    """Normalisasi Unicode, hapus karakter NUL/tak terlihat, dan rapikan spasi."""
    if not teks:
        return ""
    hasil = teks.replace("\x00", "")
    hasil = unicodedata.normalize("NFKC", hasil)
    hasil = _RE_ZERO_WIDTH.sub("", hasil)
    hasil = _RE_SPASI.sub(" ", hasil).strip()
    return hasil


def normalisasi_url_kanonikal(raw_url: str | None) -> str:
    """
    Menghasilkan URL kanonikal agar URL identik (mis. beda huruf besar/kecil
    atau beda parameter utm_*) dikenali sebagai satu situs yang sama.
    """
    if not raw_url:
        return ""
    raw_url = raw_url.strip()
    if not raw_url.lower().startswith(("http://", "https://")):
        raw_url = "https://" + raw_url

    p = urlparse(raw_url)
    scheme = p.scheme.lower()
    netloc = p.netloc.lower()
    if netloc.endswith(":80") and scheme == "http":
        netloc = netloc[:-3]
    elif netloc.endswith(":443") and scheme == "https":
        netloc = netloc[:-4]

    path = p.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")

    # Hapus parameter tracking seperti utm_*, fbclid, gclid
    query_bersih = [
        (k, v)
        for k, v in parse_qsl(p.query, keep_blank_values=False)
        if k.lower() not in _PARAM_PELACAK
    ]
    query_str = urlencode(sorted(query_bersih))
    return urlunparse((scheme, netloc, path, "", query_str, ""))


def ekstrak_domain_dan_tld(raw_url: str | None, fallback_domain: str = "") -> tuple[str, str]:
    """Mengembalikan pasangan (domain_lengkap, tld), mendukung TLD majemuk seperti co.id / go.id / ac.id."""
    domain = (fallback_domain or "").strip().lower()
    if not domain and raw_url:
        domain = (urlparse(raw_url).hostname or "").lower()
    if not domain:
        return "", ""

    ext = _EKSTRAKTOR_TLD(domain)
    tld = ext.suffix.lower() if ext.suffix else domain.rsplit(".", 1)[-1]
    return domain, tld


def deteksi_bahasa(judul: str, deskripsi: str, teks: str) -> str:
    """Mendeteksi kode bahasa ISO-639-1 (mis. 'id', 'en') dari gabungan judul, deskripsi, dan teks."""
    sampel = " ".join(part for part in (judul, deskripsi, teks[:1500]) if part).strip()
    if len(sampel) < 20:
        return "unknown"
    try:
        return detect(sampel)[:16]
    except LangDetectException:
        return "unknown"


def buat_hash_konten(judul: str, deskripsi: str, teks: str) -> str | None:
    """
    Membuat sidik jari SHA-256 (64 karakter hex) dari teks bersih huruf kecil.
    Mengembalikan None jika halaman tidak memiliki konten teks sama sekali.
    """
    gabungan = f"{judul}\n{deskripsi}\n{teks}".strip().lower()
    if not gabungan:
        return None
    return hashlib.sha256(gabungan.encode("utf-8")).hexdigest()


def hitung_kata(teks: str) -> int:
    """Menghitung jumlah kata pada teks bersih."""
    if not teks:
        return 0
    return len(teks.split())
