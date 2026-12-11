package main

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"net/url"
	"strings"
	"time"
)

// HasilBibitYouTube menampung URL langsung dari YouTube (deskripsi/komentar/bio) beserta nama brand yang ditemukan.
type HasilBibitYouTube struct {
	Bibit           []BibitURL
	BrandTerdeteksi []string
}

type ytSearchResp struct {
	Items []struct {
		ID struct {
			VideoID string `json:"videoId"`
		} `json:"id"`
	} `json:"items"`
}

type ytVideoResp struct {
	Items []struct {
		ID      string `json:"id"`
		Snippet struct {
			Title       string `json:"title"`
			Description string `json:"description"`
		} `json:"snippet"`
	} `json:"items"`
}

type ytCommentResp struct {
	Items []struct {
		Snippet struct {
			TopLevelComment struct {
				Snippet struct {
					TextOriginal    string `json:"textOriginal"`
					AuthorChannelID struct {
						Value string `json:"value"`
					} `json:"authorChannelId"`
				} `json:"snippet"`
			} `json:"topLevelComment"`
		} `json:"snippet"`
	} `json:"items"`
}

type ytChannelResp struct {
	Items []struct {
		ID      string `json:"id"`
		Snippet struct {
			Title       string `json:"title"`
			Description string `json:"description"`
		} `json:"snippet"`
	} `json:"items"`
}

// AmbilBibitYouTube mengambil URL multi-vektor dari YouTube Data API v3:
// 1. Deskripsi video target
// 2. Teks komentar (URL langsung + domain terobfuskasi + ekstrak nama brand seperti GARUDA88)
// 3. Bio / deskripsi profil channel milik akun komentator (diambil batch 50 channel sekaligus)
func AmbilBibitYouTube(ctx context.Context, apiKey string, daftarQuery []string, maksVideoPerQuery int, maksKomentarPerVideo int) HasilBibitYouTube {
	var hasil HasilBibitYouTube
	if strings.TrimSpace(apiKey) == "" {
		log.Println("[YouTube] YOUTUBE_API_KEY kosong — tahap YouTube dilewati.")
		return hasil
	}
	if maksVideoPerQuery <= 0 {
		maksVideoPerQuery = 5
	}
	if maksKomentarPerVideo <= 0 {
		maksKomentarPerVideo = 50
	}

	client := &http.Client{Timeout: 20 * time.Second}
	urlTerlihat := make(map[string]bool)
	brandTerlihat := make(map[string]bool)
	videoTerlihat := make(map[string]bool)
	var daftarVideoID []string

	tambahURL := func(u, sumber, detail string) {
		if u == "" || urlTerlihat[u] {
			return
		}
		// Abaikan link internal YouTube, halaman login sosmed umum, & domain email
		dom := AmbilDomain(u)
		if strings.HasSuffix(dom, "youtube.com") || ApakahDomainAbaikan(dom) {
			return
		}
		urlTerlihat[u] = true
		hasil.Bibit = append(hasil.Bibit, BibitURL{
			URL:          u,
			SumberBibit:  sumber,
			KategoriAwal: "tidak_diketahui",
			DetailSumber: detail,
			Kedalaman:    0,
		})
	}

	// 1. Cari video populer/relevan di Indonesia berdasarkan kata kunci
	for _, q := range daftarQuery {
		if ctx.Err() != nil {
			break
		}
		ids := cariVideoYouTube(ctx, client, apiKey, q, maksVideoPerQuery)
		for _, id := range ids {
			if !videoTerlihat[id] {
				videoTerlihat[id] = true
				daftarVideoID = append(daftarVideoID, id)
			}
		}
	}
	log.Printf("[YouTube] Ditemukan %d video target dari %d kata kunci.", len(daftarVideoID), len(daftarQuery))

	// 2. Ambil deskripsi video secara batch (maks 50 per request)
	for i := 0; i < len(daftarVideoID); i += 50 {
		akhir := i + 50
		if akhir > len(daftarVideoID) {
			akhir = len(daftarVideoID)
		}
		batchIDs := daftarVideoID[i:akhir]
		deskripsiMap := ambilDeskripsiVideoYouTube(ctx, client, apiKey, batchIDs)
		for vid, desc := range deskripsiMap {
			for _, u := range EkstrakURLDariTeks(desc) {
				tambahURL(u, "youtube_deskripsi", "video:"+vid)
			}
		}
	}

	// 3. Ambil komentar dari tiap video + kumpulkan authorChannelId untuk cek bio channel
	channelTerlihat := make(map[string]bool)
	var daftarChannelKomentator []string

	for _, vid := range daftarVideoID {
		if ctx.Err() != nil {
			break
		}
		komentarList := ambilKomentarVideoYouTube(ctx, client, apiKey, vid, maksKomentarPerVideo)
		for _, k := range komentarList {
			// Vektor A: URL langsung atau terobfuskasi di teks komentar
			for _, u := range EkstrakURLDariTeks(k.teks) {
				tambahURL(u, "youtube_komentar", "video:"+vid)
			}
			// Vektor B: Ekstrak nama brand terobfuskasi (mis. 𝐆𝐀𝐑𝐔𝐃𝐀𝟖𝟖 -> garuda88)
			brands := EkstrakBrandTerobfuskasi(k.teks)
			for _, b := range brands {
				if !brandTerlihat[b] {
					brandTerlihat[b] = true
					hasil.BrandTerdeteksi = append(hasil.BrandTerdeteksi, b)
				}
			}
			// Tandai channel komentator yang mencurigakan atau punya teks promosi untuk dicek bio-nya
			if k.channelID != "" && !channelTerlihat[k.channelID] {
				if len(brands) > 0 || k.teks != NormalisasiUnicode(k.teks) || mengandungIsyaratBio(k.teks) {
					channelTerlihat[k.channelID] = true
					daftarChannelKomentator = append(daftarChannelKomentator, k.channelID)
				}
			}
		}
	}

	// 4. Ambil bio/deskripsi profil channel komentator secara batch (maks 50 channel / 1 unit kuota!)
	for i := 0; i < len(daftarChannelKomentator); i += 50 {
		if ctx.Err() != nil {
			break
		}
		akhir := i + 50
		if akhir > len(daftarChannelKomentator) {
			akhir = len(daftarChannelKomentator)
		}
		bioMap := ambilBioChannelYouTube(ctx, client, apiKey, daftarChannelKomentator[i:akhir])
		for cid, bio := range bioMap {
			for _, u := range EkstrakURLDariTeks(bio) {
				tambahURL(u, "youtube_bio", "channel:"+cid)
			}
		}
	}

	log.Printf("[YouTube] Selesai: %d URL eksternal, %d kandidat brand terobfuskasi, %d bio channel diperiksa.",
		len(hasil.Bibit), len(hasil.BrandTerdeteksi), len(daftarChannelKomentator))
	return hasil
}

func mengandungIsyaratBio(teks string) bool {
	rendah := strings.ToLower(NormalisasiUnicode(teks))
	kata := []string{"cek bio", "cek profil", "link di bio", "link bio", "slot", "gacor", "maxwin", "pinjol", "dana cair", "cair cepat", "klik profil"}
	for _, k := range kata {
		if strings.Contains(rendah, k) {
			return true
		}
	}
	return false
}

func cariVideoYouTube(ctx context.Context, client *http.Client, apiKey, query string, maks int) []string {
	params := url.Values{}
	params.Set("part", "id")
	params.Set("type", "video")
	params.Set("regionCode", "ID")
	params.Set("relevanceLanguage", "id")
	params.Set("order", "relevance")
	params.Set("maxResults", fmt.Sprintf("%d", maks))
	params.Set("q", query)
	params.Set("key", apiKey)

	endpoint := "https://www.googleapis.com/youtube/v3/search?" + params.Encode()
	var data ytSearchResp
	if err := getJSON(ctx, client, endpoint, &data); err != nil {
		log.Printf("[YouTube] Gagal search '%s': %v", query, err)
		return nil
	}
	var ids []string
	for _, item := range data.Items {
		if item.ID.VideoID != "" {
			ids = append(ids, item.ID.VideoID)
		}
	}
	return ids
}

func ambilDeskripsiVideoYouTube(ctx context.Context, client *http.Client, apiKey string, videoIDs []string) map[string]string {
	res := make(map[string]string)
	if len(videoIDs) == 0 {
		return res
	}
	params := url.Values{}
	params.Set("part", "snippet")
	params.Set("id", strings.Join(videoIDs, ","))
	params.Set("key", apiKey)

	endpoint := "https://www.googleapis.com/youtube/v3/videos?" + params.Encode()
	var data ytVideoResp
	if err := getJSON(ctx, client, endpoint, &data); err != nil {
		log.Printf("[YouTube] Gagal ambil deskripsi video: %v", err)
		return res
	}
	for _, item := range data.Items {
		res[item.ID] = item.Snippet.Description
	}
	return res
}

type komentarRingkas struct {
	teks      string
	channelID string
}

func ambilKomentarVideoYouTube(ctx context.Context, client *http.Client, apiKey, videoID string, maks int) []komentarRingkas {
	params := url.Values{}
	params.Set("part", "snippet")
	params.Set("videoId", videoID)
	params.Set("maxResults", fmt.Sprintf("%d", maks))
	params.Set("order", "time")
	params.Set("textFormat", "plainText")
	params.Set("key", apiKey)

	endpoint := "https://www.googleapis.com/youtube/v3/commentThreads?" + params.Encode()
	var data ytCommentResp
	if err := getJSON(ctx, client, endpoint, &data); err != nil {
		// Video bisa saja menonaktifkan komentar (403 commentsDisabled) — wajar, cukup lanjut
		return nil
	}
	var hasil []komentarRingkas
	for _, item := range data.Items {
		sn := item.Snippet.TopLevelComment.Snippet
		hasil = append(hasil, komentarRingkas{
			teks:      sn.TextOriginal,
			channelID: sn.AuthorChannelID.Value,
		})
	}
	return hasil
}

func ambilBioChannelYouTube(ctx context.Context, client *http.Client, apiKey string, channelIDs []string) map[string]string {
	res := make(map[string]string)
	if len(channelIDs) == 0 {
		return res
	}
	params := url.Values{}
	params.Set("part", "snippet")
	params.Set("id", strings.Join(channelIDs, ","))
	params.Set("key", apiKey)

	endpoint := "https://www.googleapis.com/youtube/v3/channels?" + params.Encode()
	var data ytChannelResp
	if err := getJSON(ctx, client, endpoint, &data); err != nil {
		log.Printf("[YouTube] Gagal ambil bio channel: %v", err)
		return res
	}
	for _, item := range data.Items {
		res[item.ID] = item.Snippet.Title + " " + item.Snippet.Description
	}
	return res
}

func getJSON(ctx context.Context, client *http.Client, endpoint string, target any) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, endpoint, nil)
	if err != nil {
		return err
	}
	resp, err := client.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("HTTP %d", resp.StatusCode)
	}
	return json.NewDecoder(resp.Body).Decode(target)
}
