package main

import (
	"bufio"
	"context"
	"crypto/tls"
	"encoding/json"
	"errors"
	"io"
	"log"
	"net"
	"net/http"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"golang.org/x/net/html"
)

const (
	batasUkuranHTML   = 1536 * 1024 // Maks 1.5 MB HTML per halaman agar RAM tetap aman
	batasTeksKonten   = 10000       // Maks 10.000 karakter teks bersih per halaman
	batasTautanKeluar = 40          // Maks 40 tautan eksternal disimpan per halaman
	maksHopRedirect   = 10
)

// MesinCrawler mengelola worker pool goroutine, redirect resolver, passive scanner, snowball expansion, dan penulis JSONL.
type MesinCrawler struct {
	cfg            KonfigurasiCollector
	muStatus       sync.Mutex
	urlDikunjungi  map[string]bool
	hitungDomain   map[string]int
	antrean        []BibitURL
	muTulis        sync.Mutex
	fileOut        *os.File
	writerOut      *bufio.Writer
	totalTersimpan atomic.Int64
	totalSukses    atomic.Int64
	totalGagal     atomic.Int64
}

func BuatMesinCrawler(cfg KonfigurasiCollector) (*MesinCrawler, error) {
	if err := os.MkdirAll(filepath.Dir(cfg.FileOutput), 0o755); err != nil {
		return nil, err
	}

	m := &MesinCrawler{
		cfg:           cfg,
		urlDikunjungi: make(map[string]bool),
		hitungDomain:  make(map[string]int),
	}

	// Jika mode --lanjutkan aktif, muat URL yang sudah pernah di-crawl agar tidak mengulang
	if cfg.Lanjutkan {
		m.muatRiwayatSebelumnya(cfg.FileOutput)
	}

	flagFile := os.O_CREATE | os.O_WRONLY
	if cfg.Lanjutkan {
		flagFile |= os.O_APPEND
	} else {
		flagFile |= os.O_TRUNC
	}
	f, err := os.OpenFile(cfg.FileOutput, flagFile, 0o644)
	if err != nil {
		return nil, err
	}
	m.fileOut = f
	m.writerOut = bufio.NewWriterSize(f, 128*1024)
	return m, nil
}

func (m *MesinCrawler) Tutup() {
	m.muTulis.Lock()
	defer m.muTulis.Unlock()
	if m.writerOut != nil {
		_ = m.writerOut.Flush()
	}
	if m.fileOut != nil {
		_ = m.fileOut.Close()
	}
}

func (m *MesinCrawler) muatRiwayatSebelumnya(path string) {
	f, err := os.Open(path)
	if err != nil {
		return
	}
	defer f.Close()
	scanner := bufio.NewScanner(f)
	scanner.Buffer(make([]byte, 1024*1024), 4*1024*1024)
	jumlah := 0
	for scanner.Scan() {
		var h HasilCrawl
		if err := json.Unmarshal(scanner.Bytes(), &h); err != nil {
			continue
		}
		if h.URLAwal != "" {
			m.urlDikunjungi[h.URLAwal] = true
		}
		if h.URLAkhir != "" {
			m.urlDikunjungi[h.URLAkhir] = true
		}
		if h.DomainAkhir != "" {
			m.hitungDomain[h.DomainAkhir]++
		}
		jumlah++
	}
	m.totalTersimpan.Store(int64(jumlah))
	log.Printf("[Resume] Memuat %d rekaman sebelumnya dari %s", jumlah, path)
}

func (m *MesinCrawler) TambahAntrean(bibit []BibitURL) int {
	m.muStatus.Lock()
	defer m.muStatus.Unlock()
	// Pengaman RAM VPS: batasi ukuran antrean di memori agar VPS 1-2 GB RAM tidak pernah OOM
	batasAntrean := 60000
	if m.cfg.MaksSitus > 0 && m.cfg.MaksSitus*2 > batasAntrean {
		batasAntrean = m.cfg.MaksSitus * 2
	}
	ditambahkan := 0
	for _, b := range bibit {
		if len(m.antrean) >= batasAntrean {
			break
		}
		u := NormalisasiURL(b.URL)
		if u == "" || m.urlDikunjungi[u] {
			continue
		}
		dom := AmbilDomain(u)
		if m.cfg.MaksPerDomain > 0 && m.hitungDomain[dom] >= m.cfg.MaksPerDomain {
			continue
		}
		b.URL = u
		m.urlDikunjungi[u] = true
		m.hitungDomain[dom]++
		m.antrean = append(m.antrean, b)
		ditambahkan++
	}
	return ditambahkan
}

func (m *MesinCrawler) ambilTugas() (BibitURL, bool) {
	m.muStatus.Lock()
	defer m.muStatus.Unlock()
	if len(m.antrean) == 0 {
		return BibitURL{}, false
	}
	item := m.antrean[0]
	m.antrean = m.antrean[1:]
	return item, true
}

func (m *MesinCrawler) simpanHasil(h HasilCrawl) {
	baris, err := json.Marshal(h)
	if err != nil {
		return
	}
	m.muTulis.Lock()
	_, _ = m.writerOut.Write(baris)
	_ = m.writerOut.WriteByte('\n')
	tersimpan := m.totalTersimpan.Add(1)
	if tersimpan%25 == 0 {
		_ = m.writerOut.Flush()
	}
	m.muTulis.Unlock()
}

// Jalankan memulai worker pool goroutine sampai antrean habis atau batas MaksSitus tercapai.
func (m *MesinCrawler) Jalankan(ctx context.Context) {
	pekerja := m.cfg.JumlahWorker
	if pekerja <= 0 {
		pekerja = 20
	}

	var wg sync.WaitGroup
	sedangAktif := atomic.Int64{}

	// Pelapor progres berkala setiap 5 detik
	ctxLapor, batalLapor := context.WithCancel(ctx)
	defer batalLapor()
	go func() {
		ticker := time.NewTicker(5 * time.Second)
		defer ticker.Stop()
		for {
			select {
			case <-ctxLapor.Done():
				return
			case <-ticker.C:
				m.muStatus.Lock()
				sisa := len(m.antrean)
				m.muStatus.Unlock()
				log.Printf("[Progres] Tersimpan: %d/%d | Sukses: %d | Gagal: %d | Sisa Antrean: %d",
					m.totalTersimpan.Load(), m.cfg.MaksSitus, m.totalSukses.Load(), m.totalGagal.Load(), sisa)
			}
		}
	}()

	for i := 0; i < pekerja; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for {
				if ctx.Err() != nil {
					return
				}
				if m.cfg.MaksSitus > 0 && int(m.totalTersimpan.Load()) >= m.cfg.MaksSitus {
					return
				}
				tugas, ada := m.ambilTugas()
				if !ada {
					if sedangAktif.Load() == 0 {
						return
					}
					time.Sleep(150 * time.Millisecond)
					continue
				}

				sedangAktif.Add(1)
				hasil := m.crawlSatuSitus(ctx, tugas)
				m.simpanHasil(hasil)

				if hasil.StatusCrawl == "sukses" {
					m.totalSukses.Add(1)
					// Ekspansi Snowball: panen tautan keluar (1..KedalamanMaks hop) jika kuota belum penuh
					if tugas.Kedalaman < m.cfg.KedalamanMaks &&
						(m.cfg.MaksSitus <= 0 || int(m.totalTersimpan.Load()) < m.cfg.MaksSitus) {
						var anak []BibitURL
						for _, link := range hasil.TautanKeluar {
							if LayakEkspansiSnowball(link) {
								anak = append(anak, BibitURL{
									URL:          link,
									SumberBibit:  "ekspansi_tautan",
									KategoriAwal: "tidak_diketahui",
									DetailSumber: hasil.DomainAkhir,
									Kedalaman:    tugas.Kedalaman + 1,
								})
							}
						}
						if len(anak) > 0 {
							m.TambahAntrean(anak)
						}
					}
				} else {
					m.totalGagal.Add(1)
				}
				sedangAktif.Add(-1)
			}
		}()
	}

	wg.Wait()
	m.muTulis.Lock()
	_ = m.writerOut.Flush()
	m.muTulis.Unlock()
	log.Printf("[Selesai] Total tersimpan: %d | Sukses: %d | Gagal/Non-HTML: %d | Output: %s",
		m.totalTersimpan.Load(), m.totalSukses.Load(), m.totalGagal.Load(), m.cfg.FileOutput)
}

func (m *MesinCrawler) crawlSatuSitus(ctx context.Context, bibit BibitURL) HasilCrawl {
	mulai := time.Now()
	hasil := HasilCrawl{
		BatchID:        m.cfg.BatchID,
		SumberBibit:    bibit.SumberBibit,
		KategoriAwal:   bibit.KategoriAwal,
		DetailSumber:   bibit.DetailSumber,
		URLAwal:        bibit.URL,
		URLAkhir:       bibit.URL,
		DomainAkhir:    AmbilDomain(bibit.URL),
		RantaiRedirect: []string{},
		TautanKeluar:   []string{},
		MetadataTeknis: MetadataTeknis{
			AdalahShortner: ApakahShortener(AmbilDomain(bibit.URL)),
		},
		KedalamanCrawl: bibit.Kedalaman,
		WaktuCrawl:     time.Now().UTC(),
	}

	// Catat rantai redirect secara transparan
	rantai := []string{}
	transport := &http.Transport{
		DialContext: (&net.Dialer{
			Timeout:   6 * time.Second,
			KeepAlive: 10 * time.Second,
		}).DialContext,
		TLSHandshakeTimeout:   6 * time.Second,
		ResponseHeaderTimeout: 10 * time.Second,
		DisableKeepAlives:     true,
		TLSClientConfig: &tls.Config{
			// Tetap izinkan koneksi agar situs ilegal dengan SSL self-signed/expired tetap terbaca,
			// sementara validitas SSL aslinya kita verifikasi secara terpisah di bawah.
			InsecureSkipVerify: true,
		},
	}

	client := &http.Client{
		Transport: transport,
		Timeout:   16 * time.Second,
		CheckRedirect: func(req *http.Request, via []*http.Request) error {
			if len(via) >= maksHopRedirect {
				return errors.New("terlalu banyak redirect")
			}
			rantai = append(rantai, req.URL.String())
			return nil
		},
	}

	req, err := http.NewRequestWithContext(ctx, http.MethodGet, bibit.URL, nil)
	if err != nil {
		hasil.StatusCrawl = "error_jaringan"
		hasil.PesanError = err.Error()
		hasil.WaktuResponMs = time.Since(mulai).Milliseconds()
		return hasil
	}
	req.Header.Set("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
	req.Header.Set("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8")
	req.Header.Set("Accept-Language", "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7")

	resp, err := client.Do(req)
	hasil.WaktuResponMs = time.Since(mulai).Milliseconds()
	hasil.RantaiRedirect = rantai
	if err != nil {
		if errors.Is(err, context.DeadlineExceeded) || os.IsTimeout(err) || strings.Contains(strings.ToLower(err.Error()), "timeout") {
			hasil.StatusCrawl = "timeout"
		} else {
			hasil.StatusCrawl = "error_jaringan"
		}
		hasil.PesanError = RapikanSpasi(err.Error(), 240)
		return hasil
	}
	defer resp.Body.Close()

	hasil.StatusHTTP = resp.StatusCode
	if resp.Request != nil && resp.Request.URL != nil {
		hasil.URLAkhir = resp.Request.URL.String()
		hasil.DomainAkhir = AmbilDomain(hasil.URLAkhir)
	}
	hasil.MetadataTeknis.ServerHeader = resp.Header.Get("Server")
	hasil.MetadataTeknis.ContentType = resp.Header.Get("Content-Type")

	// Passive Scan 1: Informasi sertifikat TLS/SSL langsung dari koneksi HTTPS
	if resp.TLS != nil && len(resp.TLS.PeerCertificates) > 0 {
		cert := resp.TLS.PeerCertificates[0]
		now := time.Now()
		validWaktu := now.After(cert.NotBefore) && now.Before(cert.NotAfter)
		cocokHost := cert.VerifyHostname(hasil.DomainAkhir) == nil
		sslValid := validWaktu && cocokHost
		hasil.MetadataTeknis.SSLValid = &sslValid
		hasil.MetadataTeknis.SSLIssuer = RapikanSpasi(cert.Issuer.CommonName, 200)
		hasil.MetadataTeknis.SSLKadaluarsa = cert.NotAfter.UTC().Format(time.RFC3339)
	}

	// Passive Scan 2: Resolusi IP cepat (timeout 2 detik)
	hasil.MetadataTeknis.IPAddress = resolusiIPCepat(ctx, hasil.DomainAkhir)

	// Hanya parse konten jika tipe HTML/XHTML/text
	ct := strings.ToLower(hasil.MetadataTeknis.ContentType)
	if ct != "" && !strings.Contains(ct, "text/html") && !strings.Contains(ct, "application/xhtml") && !strings.Contains(ct, "text/plain") {
		hasil.StatusCrawl = "bukan_html"
		return hasil
	}

	bodyBytes, err := io.ReadAll(io.LimitReader(resp.Body, batasUkuranHTML))
	if err != nil && len(bodyBytes) == 0 {
		hasil.StatusCrawl = "error_jaringan"
		hasil.PesanError = RapikanSpasi(err.Error(), 240)
		return hasil
	}
	hasil.MetadataTeknis.PanjangHTML = len(bodyBytes)

	judul, descMeta, teksBersih, tautanKeluar := ekstrakKontenHTML(string(bodyBytes), hasil.URLAkhir)
	hasil.JudulMentah = judul
	hasil.DeskripsiMeta = descMeta
	hasil.TeksKonten = teksBersih
	hasil.TautanKeluar = tautanKeluar

	if resp.StatusCode >= 400 {
		hasil.StatusCrawl = "error_http"
	} else if judul == "" && teksBersih == "" {
		hasil.StatusCrawl = "kosong"
	} else {
		hasil.StatusCrawl = "sukses"
	}
	return hasil
}

func resolusiIPCepat(ctx context.Context, host string) string {
	if host == "" {
		return ""
	}
	ctxDNS, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()
	ips, err := net.DefaultResolver.LookupIPAddr(ctxDNS, host)
	if err != nil || len(ips) == 0 {
		return ""
	}
	return ips[0].IP.String()
}

// ekstrakKontenHTML mengekstrak judul, meta description, teks isi bersih (tanpa script/style), dan tautan keluar eksternal.
func ekstrakKontenHTML(rawHTML, baseRawURL string) (string, string, string, []string) {
	doc, err := html.Parse(strings.NewReader(rawHTML))
	if err != nil {
		return "", "", "", []string{}
	}

	baseURL, _ := url.Parse(baseRawURL)
	baseDomain := AmbilDomain(baseRawURL)

	var judul, descMeta, ogDesc string
	var teksBuilder strings.Builder
	tautanMap := make(map[string]bool)
	var tautanKeluar []string

	var telusuri func(*html.Node, bool)
	telusuri = func(n *html.Node, abaikanTeks bool) {
		if n.Type == html.ElementNode {
			tag := strings.ToLower(n.Data)
			switch tag {
			case "script", "style", "noscript", "svg", "iframe", "template":
				abaikanTeks = true
			case "title":
				if judul == "" && n.FirstChild != nil && n.FirstChild.Type == html.TextNode {
					judul = RapikanSpasi(n.FirstChild.Data, 400)
				}
			case "meta":
				var nama, prop, konten string
				for _, a := range n.Attr {
					k := strings.ToLower(a.Key)
					switch k {
					case "name":
						nama = strings.ToLower(strings.TrimSpace(a.Val))
					case "property":
						prop = strings.ToLower(strings.TrimSpace(a.Val))
					case "content":
						konten = strings.TrimSpace(a.Val)
					}
				}
				if nama == "description" && descMeta == "" && konten != "" {
					descMeta = RapikanSpasi(konten, 600)
				} else if prop == "og:description" && ogDesc == "" && konten != "" {
					ogDesc = RapikanSpasi(konten, 600)
				}
			case "a":
				if len(tautanKeluar) < batasTautanKeluar {
					for _, a := range n.Attr {
						if strings.EqualFold(a.Key, "href") {
							href := strings.TrimSpace(a.Val)
							if href == "" || strings.HasPrefix(href, "#") ||
								strings.HasPrefix(strings.ToLower(href), "javascript:") ||
								strings.HasPrefix(strings.ToLower(href), "mailto:") ||
								strings.HasPrefix(strings.ToLower(href), "tel:") {
								break
							}
							var targetURL string
							if parsed, err := url.Parse(href); err == nil && baseURL != nil {
								resolved := baseURL.ResolveReference(parsed)
								targetURL = NormalisasiURL(resolved.String())
							} else {
								targetURL = NormalisasiURL(href)
							}
							if targetURL != "" {
								domTarget := AmbilDomain(targetURL)
								// Prioritaskan tautan eksternal (domain berbeda) untuk ekspansi jaringan situs
								if domTarget != "" && domTarget != baseDomain && !tautanMap[targetURL] {
									tautanMap[targetURL] = true
									tautanKeluar = append(tautanKeluar, targetURL)
								}
							}
							break
						}
					}
				}
			}
		} else if n.Type == html.TextNode && !abaikanTeks {
			if teksBuilder.Len() < batasTeksKonten*2 {
				potongan := strings.TrimSpace(n.Data)
				if potongan != "" {
					teksBuilder.WriteString(potongan)
					teksBuilder.WriteByte(' ')
				}
			}
		}

		for c := n.FirstChild; c != nil; c = c.NextSibling {
			telusuri(c, abaikanTeks)
		}
	}

	telusuri(doc, false)

	if descMeta == "" {
		descMeta = ogDesc
	}
	teksBersih := RapikanSpasi(teksBuilder.String(), batasTeksKonten)
	if tautanKeluar == nil {
		tautanKeluar = []string{}
	}
	return judul, descMeta, teksBersih, tautanKeluar
}
