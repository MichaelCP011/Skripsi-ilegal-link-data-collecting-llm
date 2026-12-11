package main

import (
	"archive/zip"
	"bufio"
	"bytes"
	"context"
	"encoding/csv"
	"fmt"
	"io"
	"log"
	"net/http"
	"os"
	"strings"
	"time"
)

// AmbilBibitPublik menarik URL aktif ringan (OpenPhish + Situs Aman Indonesia) untuk mode uji/semua.
func AmbilBibitPublik(ctx context.Context, batasPerSumber int, situsAman []string) []BibitURL {
	if batasPerSumber <= 0 {
		batasPerSumber = 200
	}
	client := &http.Client{Timeout: 30 * time.Second}
	var kelompok [][]BibitURL

	// 1. OpenPhish - phishing aktif terbaru
	openphish := tarikFeedBaris(ctx, client, "https://openphish.com/feed.txt", 0, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(openphish, "openphish", "phishing_scam", "openphish_feed"))
	log.Printf("[Bibit Publik] OpenPhish: %d URL", len(openphish))

	// 2. Hagezi Threat Intelligence (malware/phishing aktif)
	tif := tarikFeedBaris(ctx, client, "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/tif.mini-onlydomains.txt", 0, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(tif, "hagezi_tif", "malware", "hagezi_tif_mini"))
	log.Printf("[Bibit Publik] Hagezi TIF Malware: %d URL", len(tif))

	// 3. Situs legal/aman Indonesia (termasuk pinjol resmi berizin OJK)
	kelompok = append(kelompok, bungkusBibit(situsAman, "daftar_aman_id", "legal_aman", "situs_aman_indonesia"))
	log.Printf("[Bibit Publik] Situs Aman Indonesia: %d URL", len(situsAman))

	return gabungSelangSeling(kelompok)
}

// AmbilBibitBigData menarik puluhan ribu URL seimbang dari 6 feed keamanan siber & domain populer publik (GRATIS, tanpa API key).
// Parameter offset mendukung panen bertahap (mis. batch 1 offset=0, batch 2 offset=6000, dst.) agar tidak duplikat.
func AmbilBibitBigData(ctx context.Context, offset, batasPerSumber int, situsAman []string) []BibitURL {
	if batasPerSumber <= 0 {
		batasPerSumber = 6000
	}
	if offset < 0 {
		offset = 0
	}
	client := &http.Client{Timeout: 60 * time.Second}
	var kelompok [][]BibitURL

	// 1. Phishing.Database ACTIVE (phishing_scam) - ~400.000+ domain aktif
	phishDB := tarikFeedBaris(ctx, client, "https://raw.githubusercontent.com/mitchellkrogza/Phishing.Database/master/phishing-domains-ACTIVE.txt", offset, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(phishDB, "phishing_database", "phishing_scam", fmt.Sprintf("phishdb_off_%d", offset)))
	log.Printf("[BigData Feed] Phishing.Database (offset %d): %d URL", offset, len(phishDB))

	// 2. Hagezi Gambling (judi_online) - ratusan ribu domain judi online aktif
	gambling := tarikFeedBaris(ctx, client, "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/gambling-onlydomains.txt", offset, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(gambling, "hagezi_gambling", "judi_online", fmt.Sprintf("gambling_off_%d", offset)))
	log.Printf("[BigData Feed] Hagezi Gambling (offset %d): %d URL", offset, len(gambling))

	// 3. Hagezi Threat Intelligence Feed (malware) - puluhan ribu domain berbahaya aktif
	tif := tarikFeedBaris(ctx, client, "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/tif.mini-onlydomains.txt", offset, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(tif, "hagezi_tif", "malware", fmt.Sprintf("tif_off_%d", offset)))
	log.Printf("[BigData Feed] Hagezi TIF Malware (offset %d): %d URL", offset, len(tif))

	// 4. BlocklistProject Piracy (bajakan) - ribuan domain pembajakan/streaming/crack
	piracy := tarikFeedBaris(ctx, client, "https://raw.githubusercontent.com/blocklistproject/Lists/master/piracy.txt", offset/3, batasPerSumber/2)
	kelompok = append(kelompok, bungkusBibit(piracy, "blocklist_piracy", "bajakan", fmt.Sprintf("piracy_off_%d", offset/3)))
	log.Printf("[BigData Feed] Blocklist Piracy (offset %d): %d URL", offset/3, len(piracy))

	// 5. Tranco Top 1 Million (legal_aman) - 1.000.000 domain populer legal sebagai pembanding seimbang
	tranco := tarikTrancoTop1M(ctx, client, offset, batasPerSumber)
	kelompok = append(kelompok, bungkusBibit(tranco, "tranco_top1m", "legal_aman", fmt.Sprintf("tranco_off_%d", offset)))
	log.Printf("[BigData Feed] Tranco Top 1M (offset %d): %d URL", offset, len(tranco))

	// 6. OpenPhish & Situs Aman Indonesia pada batch pertama (offset == 0)
	if offset == 0 {
		openphish := tarikFeedBaris(ctx, client, "https://openphish.com/feed.txt", 0, 500)
		kelompok = append(kelompok, bungkusBibit(openphish, "openphish", "phishing_scam", "openphish_feed"))
		kelompok = append(kelompok, bungkusBibit(situsAman, "daftar_aman_id", "legal_aman", "situs_aman_indonesia"))
		log.Printf("[BigData Feed] OpenPhish: %d URL | Situs Aman ID: %d URL", len(openphish), len(situsAman))
	}

	// Gabungkan secara selang-seling (round-robin) agar setiap kategori tersebar merata sejak baris pertama
	hasil := gabungSelangSeling(kelompok)
	log.Printf("[BigData Feed] Total bibit seimbang siap antre: %d URL", len(hasil))
	return hasil
}

func bungkusBibit(urls []string, sumber, kategori, detail string) []BibitURL {
	out := make([]BibitURL, 0, len(urls))
	for _, u := range urls {
		bersih := NormalisasiURL(u)
		if bersih == "" {
			continue
		}
		out = append(out, BibitURL{
			URL:          bersih,
			SumberBibit:  sumber,
			KategoriAwal: kategori,
			DetailSumber: detail,
			Kedalaman:    0,
		})
	}
	return out
}

// gabungSelangSeling menggabungkan beberapa daftar kategori secara round-robin agar hasil batch seimbang.
func gabungSelangSeling(kelompok [][]BibitURL) []BibitURL {
	maksLen := 0
	total := 0
	for _, g := range kelompok {
		total += len(g)
		if len(g) > maksLen {
			maksLen = len(g)
		}
	}
	hasil := make([]BibitURL, 0, total)
	for idx := 0; idx < maksLen; idx++ {
		for _, g := range kelompok {
			if idx < len(g) {
				hasil = append(hasil, g[idx])
			}
		}
	}
	return hasil
}

// tarikFeedBaris mengunduh feed teks (mendukung format URL penuh, domain polos, maupun format hosts "0.0.0.0 domain.com").
func tarikFeedBaris(ctx context.Context, client *http.Client, endpoint string, offset, batas int) []string {
	if batas <= 0 {
		return nil
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, endpoint, nil)
	if err != nil {
		log.Printf("[Peringatan] Gagal membuat request %s: %v", endpoint, err)
		return nil
	}
	req.Header.Set("User-Agent", "SkripsiResearchCollector/1.1 (+academic-research)")

	resp, err := client.Do(req)
	if err != nil {
		log.Printf("[Peringatan] Gagal mengunduh %s: %v", endpoint, err)
		return nil
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		log.Printf("[Peringatan] HTTP %d dari %s", resp.StatusCode, endpoint)
		return nil
	}

	var hasil []string
	terlihat := make(map[string]bool)
	dilewati := 0
	// Streaming baca baris per baris (hemat RAM meskipun file feed 20+ MB)
	scanner := bufio.NewScanner(io.LimitReader(resp.Body, 40*1024*1024))
	scanner.Buffer(make([]byte, 64*1024), 512*1024)
	for scanner.Scan() {
		baris := strings.TrimSpace(scanner.Text())
		if baris == "" || strings.HasPrefix(baris, "#") || strings.HasPrefix(baris, "!") {
			continue
		}
		// Tangani format hosts file: "0.0.0.0 example.com" atau "127.0.0.1 example.com"
		if strings.HasPrefix(baris, "0.0.0.0 ") || strings.HasPrefix(baris, "127.0.0.1 ") {
			bagian := strings.Fields(baris)
			if len(bagian) < 2 {
				continue
			}
			baris = bagian[1]
		}
		// Hapus komentar di akhir baris jika ada
		if idxKomen := strings.Index(baris, "#"); idxKomen > 0 {
			baris = strings.TrimSpace(baris[:idxKomen])
		}
		baris = strings.TrimPrefix(baris, "*.")
		bersih := NormalisasiURL(baris)
		if bersih == "" || ApakahDomainAbaikan(AmbilDomain(bersih)) || terlihat[bersih] {
			continue
		}
		terlihat[bersih] = true
		if dilewati < offset {
			dilewati++
			continue
		}
		hasil = append(hasil, bersih)
		if len(hasil) >= batas {
			break
		}
	}
	return hasil
}

// tarikTrancoTop1M mengunduh dan mengekstrak daftar domain populer legal dari Tranco Top 1 Million (.csv.zip).
func tarikTrancoTop1M(ctx context.Context, client *http.Client, offset, batas int) []string {
	if batas <= 0 {
		return nil
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, "https://tranco-list.eu/top-1m.csv.zip", nil)
	if err != nil {
		return nil
	}
	req.Header.Set("User-Agent", "SkripsiResearchCollector/1.1 (+academic-research)")

	resp, err := client.Do(req)
	if err != nil {
		log.Printf("[Peringatan] Gagal mengunduh Tranco Top 1M: %v", err)
		return nil
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		log.Printf("[Peringatan] HTTP %d dari Tranco Top 1M", resp.StatusCode)
		return nil
	}

	zipBytes, err := io.ReadAll(io.LimitReader(resp.Body, 25*1024*1024))
	if err != nil {
		log.Printf("[Peringatan] Gagal membaca zip Tranco: %v", err)
		return nil
	}
	zr, err := zip.NewReader(bytes.NewReader(zipBytes), int64(len(zipBytes)))
	if err != nil || len(zr.File) == 0 {
		log.Printf("[Peringatan] File zip Tranco tidak valid: %v", err)
		return nil
	}

	rc, err := zr.File[0].Open()
	if err != nil {
		return nil
	}
	defer rc.Close()

	var hasil []string
	dilewati := 0
	scanner := bufio.NewScanner(rc)
	for scanner.Scan() {
		baris := strings.TrimSpace(scanner.Text())
		koma := strings.IndexByte(baris, ',')
		if koma < 0 || koma+1 >= len(baris) {
			continue
		}
		domain := strings.TrimSpace(baris[koma+1:])
		if domain == "" || ApakahDomainAbaikan(domain) {
			continue
		}
		bersih := NormalisasiURL("https://" + domain)
		if bersih == "" {
			continue
		}
		if dilewati < offset {
			dilewati++
			continue
		}
		hasil = append(hasil, bersih)
		if len(hasil) >= batas {
			break
		}
	}
	return hasil
}

// AmbilBibitDariFile membaca daftar URL manual dari file .txt (1 URL per baris) atau .csv (kolom: url,kategori,detail).
func AmbilBibitDariFile(pathFile string) ([]BibitURL, error) {
	if pathFile == "" {
		return nil, nil
	}
	f, err := os.Open(pathFile)
	if err != nil {
		return nil, fmt.Errorf("gagal membuka file bibit %s: %w", pathFile, err)
	}
	defer f.Close()

	var hasil []BibitURL
	if strings.HasSuffix(strings.ToLower(pathFile), ".csv") {
		reader := csv.NewReader(f)
		reader.FieldsPerRecord = -1
		barisKe := 0
		for {
			rec, err := reader.Read()
			if err == io.EOF {
				break
			}
			if err != nil {
				continue
			}
			barisKe++
			if len(rec) == 0 {
				continue
			}
			if barisKe == 1 && strings.EqualFold(strings.TrimSpace(rec[0]), "url") {
				continue
			}
			u := NormalisasiURL(rec[0])
			if u == "" {
				continue
			}
			kat := "tidak_diketahui"
			det := pathFile
			if len(rec) > 1 && strings.TrimSpace(rec[1]) != "" {
				kat = strings.TrimSpace(rec[1])
			}
			if len(rec) > 2 && strings.TrimSpace(rec[2]) != "" {
				det = strings.TrimSpace(rec[2])
			}
			hasil = append(hasil, BibitURL{
				URL:          u,
				SumberBibit:  "manual_csv",
				KategoriAwal: kat,
				DetailSumber: det,
				Kedalaman:    0,
			})
		}
		return hasil, nil
	}

	scanner := bufio.NewScanner(f)
	for scanner.Scan() {
		baris := strings.TrimSpace(scanner.Text())
		if baris == "" || strings.HasPrefix(baris, "#") {
			continue
		}
		u := NormalisasiURL(baris)
		if u == "" {
			continue
		}
		hasil = append(hasil, BibitURL{
			URL:          u,
			SumberBibit:  "manual_txt",
			KategoriAwal: "tidak_diketahui",
			DetailSumber: pathFile,
			Kedalaman:    0,
		})
	}
	return hasil, scanner.Err()
}
