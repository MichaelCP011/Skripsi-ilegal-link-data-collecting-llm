package main

import (
	"bufio"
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

// AmbilBibitPublik menarik URL aktif gratis tanpa API Key dari URLhaus, OpenPhish, dan daftar situs aman Indonesia.
func AmbilBibitPublik(ctx context.Context, batasPerSumber int, situsAman []string) []BibitURL {
	if batasPerSumber <= 0 {
		batasPerSumber = 200
	}
	client := &http.Client{Timeout: 25 * time.Second}
	var semua []BibitURL

	// 1. URLhaus (abuse.ch) - malware & URL berbahaya terbaru
	urlhaus := tarikBarisTeksFeed(ctx, client, "https://urlhaus.abuse.ch/downloads/text_recent/", batasPerSumber)
	for _, u := range urlhaus {
		semua = append(semua, BibitURL{
			URL:          u,
			SumberBibit:  "urlhaus",
			KategoriAwal: "malware",
			DetailSumber: "urlhaus_text_recent",
			Kedalaman:    0,
		})
	}
	log.Printf("[Bibit Publik] URLhaus: %d URL", len(urlhaus))

	// 2. OpenPhish - feed phishing aktif terbaru
	openphish := tarikBarisTeksFeed(ctx, client, "https://openphish.com/feed.txt", batasPerSumber)
	for _, u := range openphish {
		semua = append(semua, BibitURL{
			URL:          u,
			SumberBibit:  "openphish",
			KategoriAwal: "phishing_scam",
			DetailSumber: "openphish_feed",
			Kedalaman:    0,
		})
	}
	log.Printf("[Bibit Publik] OpenPhish: %d URL", len(openphish))

	// 3. Situs legal/aman Indonesia (termasuk pinjol resmi berizin OJK sebagai hard negatives)
	for _, u := range situsAman {
		bersih := NormalisasiURL(u)
		if bersih == "" {
			continue
		}
		semua = append(semua, BibitURL{
			URL:          bersih,
			SumberBibit:  "daftar_aman_id",
			KategoriAwal: "legal_aman",
			DetailSumber: "situs_aman_indonesia",
			Kedalaman:    0,
		})
	}
	log.Printf("[Bibit Publik] Situs Aman Indonesia: %d URL", len(situsAman))

	return semua
}

// tarikBarisTeksFeed mengunduh daftar URL per baris dari feed teks publik.
func tarikBarisTeksFeed(ctx context.Context, client *http.Client, endpoint string, batas int) []string {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, endpoint, nil)
	if err != nil {
		log.Printf("[Peringatan] Gagal membuat request %s: %v", endpoint, err)
		return nil
	}
	req.Header.Set("User-Agent", "SkripsiResearchCollector/1.0 (+academic-research)")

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
	scanner := bufio.NewScanner(io.LimitReader(resp.Body, 10*1024*1024))
	for scanner.Scan() {
		baris := strings.TrimSpace(scanner.Text())
		if baris == "" || strings.HasPrefix(baris, "#") {
			continue
		}
		bersih := NormalisasiURL(baris)
		if bersih == "" || terlihat[bersih] {
			continue
		}
		terlihat[bersih] = true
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
			// Lewati header CSV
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
