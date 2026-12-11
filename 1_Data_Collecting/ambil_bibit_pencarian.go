package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"strings"
	"time"

	"golang.org/x/net/html"
)

type serperResp struct {
	Organic []struct {
		Title string `json:"title"`
		Link  string `json:"link"`
	} `json:"organic"`
}

// AmbilBibitPencarian mengubah daftar kata kunci per kategori (serta brand temuan YouTube) menjadi URL aktif
// menggunakan Serper.dev API jika SERPER_API_KEY tersedia, atau fallback otomatis ke DuckDuckGo HTML.
func AmbilBibitPencarian(ctx context.Context, serperKey string, kataKunciPerKategori map[string][]string, brandYouTube []string, maksHasilPerQuery int) []BibitURL {
	if maksHasilPerQuery <= 0 {
		maksHasilPerQuery = 10
	}
	client := &http.Client{Timeout: 20 * time.Second}
	terlihat := make(map[string]bool)
	var hasil []BibitURL

	jalankanQuery := func(kategori, query string) {
		if ctx.Err() != nil {
			return
		}
		var links []string
		var sumber string
		if strings.TrimSpace(serperKey) != "" {
			links = cariViaSerper(ctx, client, serperKey, query, maksHasilPerQuery)
			sumber = "pencarian_serper"
		} else {
			links = cariViaDuckDuckGo(ctx, client, query, maksHasilPerQuery)
			sumber = "pencarian_duckduckgo"
			// Jeda sopan untuk fallback DuckDuckGo agar tidak kena rate-limit
			time.Sleep(1200 * time.Millisecond)
		}

		for _, link := range links {
			bersih := NormalisasiURL(link)
			if bersih == "" || terlihat[bersih] || ApakahDomainAbaikan(AmbilDomain(bersih)) {
				continue
			}
			terlihat[bersih] = true
			hasil = append(hasil, BibitURL{
				URL:          bersih,
				SumberBibit:  sumber,
				KategoriAwal: kategori,
				DetailSumber: query,
				Kedalaman:    0,
			})
		}
	}

	// 1. Cari kata kunci per kategori dari daftar_katakunci.json
	for kategori, daftarQ := range kataKunciPerKategori {
		for _, q := range daftarQ {
			jalankanQuery(kategori, q)
		}
	}

	// 2. Cari domain aktif dari nama brand terobfuskasi yang ditemukan di komentar YouTube (maks 25 brand per sesi)
	batasBrand := len(brandYouTube)
	if batasBrand > 25 {
		batasBrand = 25
	}
	for i := 0; i < batasBrand; i++ {
		jalankanQuery("judi_online", brandYouTube[i]+" link alternatif")
	}

	log.Printf("[Pencarian Web] Total terkumpul %d URL bibit.", len(hasil))
	return hasil
}

func cariViaSerper(ctx context.Context, client *http.Client, apiKey, query string, maks int) []string {
	payload := map[string]any{
		"q":   query,
		"gl":  "id",
		"hl":  "id",
		"num": maks,
	}
	bodyBytes, _ := json.Marshal(payload)

	req, err := http.NewRequestWithContext(ctx, http.MethodPost, "https://google.serper.dev/search", bytes.NewReader(bodyBytes))
	if err != nil {
		return nil
	}
	req.Header.Set("X-API-KEY", apiKey)
	req.Header.Set("Content-Type", "application/json")

	resp, err := client.Do(req)
	if err != nil {
		log.Printf("[Serper] Gagal query '%s': %v", query, err)
		return nil
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		log.Printf("[Serper] HTTP %d untuk query '%s'", resp.StatusCode, query)
		return nil
	}

	var data serperResp
	if err := json.NewDecoder(resp.Body).Decode(&data); err != nil {
		return nil
	}
	var links []string
	for _, item := range data.Organic {
		if item.Link != "" {
			links = append(links, item.Link)
		}
	}
	return links
}

// cariViaDuckDuckGo adalah fallback gratis tanpa API key menggunakan endpoint HTML ringan DuckDuckGo.
func cariViaDuckDuckGo(ctx context.Context, client *http.Client, query string, maks int) []string {
	form := url.Values{}
	form.Set("q", query)
	form.Set("kl", "id-id")

	req, err := http.NewRequestWithContext(ctx, http.MethodPost, "https://html.duckduckgo.com/html/", strings.NewReader(form.Encode()))
	if err != nil {
		return nil
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.Header.Set("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

	resp, err := client.Do(req)
	if err != nil {
		log.Printf("[DuckDuckGo] Gagal query '%s': %v", query, err)
		return nil
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		log.Printf("[DuckDuckGo] HTTP %d untuk query '%s'", resp.StatusCode, query)
		return nil
	}

	doc, err := html.Parse(io.LimitReader(resp.Body, 2*1024*1024))
	if err != nil {
		return nil
	}

	var links []string
	terlihat := make(map[string]bool)
	var telusuri func(*html.Node)
	telusuri = func(n *html.Node) {
		if len(links) >= maks {
			return
		}
		if n.Type == html.ElementNode && n.Data == "a" {
			var href, kelas string
			for _, a := range n.Attr {
				if a.Key == "href" {
					href = a.Val
				} else if a.Key == "class" {
					kelas = a.Val
				}
			}
			if strings.Contains(kelas, "result__a") && href != "" {
				asli := ekstrakTargetDuckDuckGo(href)
				if asli != "" && !terlihat[asli] {
					terlihat[asli] = true
					links = append(links, asli)
				}
			}
		}
		for c := n.FirstChild; c != nil; c = c.NextSibling {
			telusuri(c)
		}
	}
	telusuri(doc)
	return links
}

func ekstrakTargetDuckDuckGo(href string) string {
	if strings.HasPrefix(href, "//") {
		href = "https:" + href
	}
	u, err := url.Parse(href)
	if err != nil {
		return ""
	}
	if uddg := u.Query().Get("uddg"); uddg != "" {
		if decoded, err := url.QueryUnescape(uddg); err == nil {
			return NormalisasiURL(decoded)
		}
	}
	return NormalisasiURL(fmt.Sprintf("%s", href))
}
