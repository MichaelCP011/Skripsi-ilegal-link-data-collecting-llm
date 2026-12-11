package main

import "testing"

func TestNormalisasiUnicodeDanBrand(t *testing.T) {
	input := "Ayo main di 𝐆𝐀𝐑𝐔𝐃𝐀𝟖𝟖 dijamin gacor cek bio!"
	norm := NormalisasiUnicode(input)
	if norm != "Ayo main di GARUDA88 dijamin gacor cek bio!" {
		t.Fatalf("hasil normalisasi tidak sesuai: %q", norm)
	}

	brands := EkstrakBrandTerobfuskasi(input)
	ditemukan := false
	for _, b := range brands {
		if b == "garuda88" {
			ditemukan = true
		}
	}
	if !ditemukan {
		t.Fatalf("brand garuda88 gagal terdeteksi, hasil: %v", brands)
	}
}

func TestEkstrakURLObfuskasi(t *testing.T) {
	input := "Kunjungi contohslot [dot] xyz atau https://bit.ly/abc123 dan s.id/test."
	urls := EkstrakURLDariTeks(input)
	if len(urls) < 3 {
		t.Fatalf("diharapkan minimal 3 URL, dapat: %v", urls)
	}
	if !ApakahShortener("bit.ly") || !ApakahShortener("heylink.me") {
		t.Fatalf("deteksi shortener gagal")
	}
}

func TestFilterEmailDanDomainSosmed(t *testing.T) {
	input := "Hubungi admin@gmail.com atau cek https://linktr.ee/promo dan https://sites.google.com/view/test"
	urls := EkstrakURLDariTeks(input)
	for _, u := range urls {
		if AmbilDomain(u) == "gmail.com" {
			t.Fatalf("alamat email tidak boleh diekstrak sebagai URL: %v", urls)
		}
	}
	if !ApakahDomainAbaikan("www.facebook.com") || !ApakahDomainAbaikan("instagram.com") || !ApakahDomainAbaikan("www.google.com") {
		t.Fatalf("domain sosmed/login seharusnya disaring")
	}
	if ApakahDomainAbaikan("linktr.ee") || ApakahDomainAbaikan("sites.google.com") || ApakahDomainAbaikan("bit.ly") {
		t.Fatalf("shortlink dan sites.google.com tidak boleh diblokir")
	}
}
