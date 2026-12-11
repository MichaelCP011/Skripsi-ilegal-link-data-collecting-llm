package main

import (
	"net/url"
	"regexp"
	"strings"
	"unicode"

	"golang.org/x/text/unicode/norm"
)

var (
	reURLStandar    = regexp.MustCompile(`(?i)\bhttps?://[^\s<>"'\)\]\},]+`)
	reEmail         = regexp.MustCompile(`(?i)\b[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}\b`)
	reDomainTerbuka = regexp.MustCompile(`(?i)\b([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.(?:com|net|org|id|co\.id|go\.id|ac\.id|xyz|site|online|vip|top|live|cc|gg|me|io|ly|link|click|shop|club|fun|win|bet|pro|info|biz|tv|my\.id|web\.id)(?:/[^\s<>"'\)\]\},]*)?)\b`)
	reDotObfuskasi  = regexp.MustCompile(`(?i)\b([a-z0-9-]{3,30})\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\[\.\])\s*(com|net|org|id|xyz|site|online|vip|top|live|cc|me|io|link|click|bet|win|pro)\b`)
	reSpasiGanda    = regexp.MustCompile(`\s+`)
	reBrandJudol    = regexp.MustCompile(`(?i)\b([a-z]{3,16}(?:77|88|99|138|168|188|288|303|365|368|4d|55|66|69|777|888|999|slot|bet|win|gacor|toto|togel|hoki|jp|maxwin|zeus|olympus))\b`)
)

// daftarShortener berisi domain pemendek tautan / link-in-bio populer yang sering menyamarkan URL ilegal.
var daftarShortener = map[string]bool{
	"bit.ly": true, "tinyurl.com": true, "t.co": true, "s.id": true,
	"linktr.ee": true, "heylink.me": true, "cutt.ly": true, "rb.gy": true,
	"shorturl.at": true, "tiny.cc": true, "is.gd": true, "rebrand.ly": true,
	"ow.ly": true, "buff.ly": true, "shrtco.de": true, "bio.link": true,
	"beacons.ai": true, "lnk.bio": true, "taplink.cc": true, "campsite.bio": true,
	"t.me": true, "wa.me": true, "youtu.be": true, "goo.gl": true,
}

// daftarDomainAbaikan adalah domain infrastruktur/CDN/login sosmed/email yang tidak perlu di-crawl
// (catatan: sites.google.com, forms.gle, bit.ly, linktr.ee, heylink.me, s.id, t.me tetap DIIZINKAN).
var daftarDomainAbaikan = map[string]bool{
	"fonts.googleapis.com": true, "fonts.gstatic.com": true, "ajax.googleapis.com": true,
	"www.w3.org": true, "w3.org": true, "schema.org": true, "creativecommons.org": true,
	"www.googletagmanager.com": true, "www.google-analytics.com": true,
	"google.com": true, "www.google.com": true, "accounts.google.com": true,
	"mail.google.com": true, "policies.google.com": true, "support.google.com": true,
	"gmail.com": true, "yahoo.com": true, "outlook.com": true, "hotmail.com": true, "icloud.com": true,
	"play.google.com": true, "apps.apple.com": true, "itunes.apple.com": true,
	"www.facebook.com": true, "facebook.com": true, "m.facebook.com": true, "fb.com": true, "fb.me": true,
	"twitter.com": true, "www.twitter.com": true, "x.com": true, "www.x.com": true,
	"www.instagram.com": true, "instagram.com": true, "threads.net": true, "www.threads.net": true,
	"www.youtube.com": true, "youtube.com": true, "m.youtube.com": true, "youtu.be": true,
	"www.tiktok.com": true, "tiktok.com": true, "vt.tiktok.com": true,
	"www.linkedin.com": true, "linkedin.com": true, "pinterest.com": true, "www.pinterest.com": true,
	"api.whatsapp.com": true, "whatsapp.com": true, "www.whatsapp.com": true,
	"discord.com": true, "discord.gg": true,
	"cloudflare.com": true, "www.cloudflare.com": true, "cdn.jsdelivr.net": true,
	"cdnjs.cloudflare.com": true, "unpkg.com": true, "github.com": true,
	"wordpress.org": true, "gravatar.com": true, "doubleclick.net": true,
}

// ApakahDomainAbaikan mengecek apakah domain termasuk halaman login sosmed/email/CDN yang memboroskan kuota crawl.
func ApakahDomainAbaikan(domain string) bool {
	dom := strings.ToLower(strings.TrimSpace(domain))
	if dom == "" {
		return true
	}
	return daftarDomainAbaikan[dom] || daftarDomainAbaikan[strings.TrimPrefix(dom, "www.")]
}

// ekstensiBukanHalaman untuk menyaring URL file statis saat mengambil tautan keluar.
var ekstensiBukanHalaman = []string{
	".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".bmp",
	".css", ".js", ".woff", ".woff2", ".ttf", ".eot", ".otf",
	".mp3", ".mp4", ".avi", ".mov", ".webm", ".mkv", ".wav",
	".pdf", ".zip", ".rar", ".7z", ".tar", ".gz", ".exe", ".msi", ".dmg", ".apk",
}

// NormalisasiUnicode mengubah huruf dekoratif Unicode (mis. "𝐆𝐀𝐑𝐔𝐃𝐀𝟖𝟖") menjadi ASCII standar ("GARUDA88").
func NormalisasiUnicode(teks string) string {
	hasil := norm.NFKD.String(teks)
	var b strings.Builder
	b.Grow(len(hasil))
	for _, r := range hasil {
		if unicode.Is(unicode.Mn, r) {
			continue
		}
		// Abaikan karakter zero-width tersembunyi yang biasa dipakai untuk mengelabui filter
		if r == '\u200b' || r == '\u200c' || r == '\u200d' || r == '\ufeff' {
			continue
		}
		b.WriteRune(r)
	}
	return b.String()
}

// EkstrakURLDariTeks menangkap URL standar, domain tanpa skema, maupun domain terobfuskasi ("[dot]"),
// sambil mengabaikan alamat email (mis. kontak@gmail.com) agar tidak salah dianggap website.
func EkstrakURLDariTeks(teks string) []string {
	normTeks := NormalisasiUnicode(teks)
	tanpaEmail := reEmail.ReplaceAllString(normTeks, " ")
	terlihat := make(map[string]bool)
	var hasil []string

	tambah := func(raw string) {
		bersih := NormalisasiURL(raw)
		if bersih == "" {
			return
		}
		if !terlihat[bersih] {
			terlihat[bersih] = true
			hasil = append(hasil, bersih)
		}
	}

	for _, m := range reURLStandar.FindAllString(tanpaEmail, -1) {
		tambah(m)
	}
	for _, m := range reDotObfuskasi.FindAllStringSubmatch(tanpaEmail, -1) {
		if len(m) >= 3 {
			tambah("https://" + m[1] + "." + m[2])
		}
	}
	for _, m := range reDomainTerbuka.FindAllStringSubmatch(tanpaEmail, -1) {
		if len(m) >= 2 {
			kandidat := m[1]
			if !strings.HasPrefix(strings.ToLower(kandidat), "http") {
				kandidat = "https://" + kandidat
			}
			tambah(kandidat)
		}
	}
	return hasil
}

// EkstrakBrandTerobfuskasi mendeteksi pola nama brand judi online (mis. "𝐆𝐀𝐑𝐔𝐃𝐀𝟖𝟖" -> "garuda88") dari komentar YouTube.
func EkstrakBrandTerobfuskasi(teks string) []string {
	// Hanya tandai sebagai kandidat kuat jika komentar asli memakai karakter non-ASCII dekoratif atau kata kunci pancingan
	punyaDekoratif := teks != NormalisasiUnicode(teks)
	normTeks := strings.ToLower(NormalisasiUnicode(teks))

	terlihat := make(map[string]bool)
	var hasil []string
	for _, m := range reBrandJudol.FindAllStringSubmatch(normTeks, -1) {
		if len(m) < 2 {
			continue
		}
		brand := strings.TrimSpace(m[1])
		if len(brand) < 5 || len(brand) > 22 {
			continue
		}
		// Kurangi false positive jika komentar biasa tanpa huruf dekoratif & tanpa angka/kata kunci kuat
		if !punyaDekoratif && !strings.ContainsAny(brand, "0123456789") &&
			!strings.Contains(brand, "slot") && !strings.Contains(brand, "gacor") &&
			!strings.Contains(brand, "togel") && !strings.Contains(brand, "maxwin") {
			continue
		}
		if !terlihat[brand] {
			terlihat[brand] = true
			hasil = append(hasil, brand)
		}
	}
	return hasil
}

// NormalisasiURL membersihkan tanda baca ujung, menghapus fragment (#...), dan memvalidasi skema http/https.
func NormalisasiURL(raw string) string {
	raw = strings.TrimSpace(raw)
	raw = strings.TrimRight(raw, ".,;:!?\"')]>}")
	if raw == "" {
		return ""
	}
	if !strings.HasPrefix(strings.ToLower(raw), "http://") && !strings.HasPrefix(strings.ToLower(raw), "https://") {
		raw = "https://" + raw
	}
	u, err := url.Parse(raw)
	if err != nil || u.Host == "" {
		return ""
	}
	if u.Scheme != "http" && u.Scheme != "https" {
		return ""
	}
	host := strings.ToLower(u.Hostname())
	if host == "" || !strings.Contains(host, ".") || host == "localhost" {
		return ""
	}
	u.Host = strings.ToLower(u.Host)
	u.Fragment = ""
	return u.String()
}

// AmbilDomain mengekstrak nama host tanpa port dalam huruf kecil.
func AmbilDomain(rawURL string) string {
	u, err := url.Parse(rawURL)
	if err != nil {
		return ""
	}
	return strings.ToLower(u.Hostname())
}

// ApakahShortener mengecek apakah domain termasuk layanan pemendek tautan / link-in-bio.
func ApakahShortener(domain string) bool {
	domain = strings.TrimPrefix(strings.ToLower(domain), "www.")
	return daftarShortener[domain]
}

// LayakEkspansiSnowball menyaring tautan keluar agar crawler tidak membuang kuota pada file gambar/CSS/CDN/widget sosial.
func LayakEkspansiSnowball(rawURL string) bool {
	u, err := url.Parse(rawURL)
	if err != nil || u.Host == "" {
		return false
	}
	if u.Scheme != "http" && u.Scheme != "https" {
		return false
	}
	host := strings.ToLower(u.Hostname())
	if daftarDomainAbaikan[host] || daftarDomainAbaikan[strings.TrimPrefix(host, "www.")] {
		return false
	}
	pathRendah := strings.ToLower(u.Path)
	for _, ext := range ekstensiBukanHalaman {
		if strings.HasSuffix(pathRendah, ext) {
			return false
		}
	}
	return true
}

// RapikanSpasi menyederhanakan spasi, tab, dan baris baru berlebih serta memotong teks panjang.
func RapikanSpasi(teks string, maksKarakter int) string {
	bersih := strings.TrimSpace(reSpasiGanda.ReplaceAllString(teks, " "))
	if maksKarakter > 0 && len(bersih) > maksKarakter {
		// Potong secara aman di batas UTF-8 rune
		runes := []rune(bersih)
		if len(runes) > maksKarakter {
			return string(runes[:maksKarakter])
		}
	}
	return bersih
}
