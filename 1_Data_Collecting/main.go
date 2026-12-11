package main

import (
	"bufio"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

func main() {
	// Muat file .env di folder induk (D:\SKRIPSI\.env) maupun folder saat ini jika tersedia
	muatFileEnv(".env")
	muatFileEnv(filepath.Join("..", ".env"))

	batchDefault := "batch_" + time.Now().Format("20060102_150405")
	outputDefault := filepath.Join("data_mentah", batchDefault+".jsonl")

	mode := flag.String("mode", "uji", "Mode sumber bibit: manual | uji | publik | bigdata | youtube | pencarian | semua")
	maksSitus := flag.Int("maks-situs", 50, "Batas maksimum total situs yang di-crawl pada sesi ini")
	worker := flag.Int("worker", 20, "Jumlah worker goroutine paralel")
	kedalaman := flag.Int("kedalaman", 1, "Kedalaman ekspansi tautan keluar (0=bibit saja, 1=1 hop, 2=2 hop)")
	maksPerDomain := flag.Int("maks-per-domain", 3, "Maksimum halaman per domain agar data bervariasi")
	batasPublik := flag.Int("batas-publik", 100, "Jumlah URL awal per feed publik")
	offsetPublik := flag.Int("offset-publik", 0, "Lewati N baris awal per feed publik (untuk panen multi-batch tanpa duplikat)")
	fileOutput := flag.String("output", outputDefault, "Lokasi file output JSONL")
	fileBibit := flag.String("file-bibit", "", "Opsional: file .txt/.csv berisi daftar URL bibit tambahan")
	fileKataKunci := flag.String("katakunci", "daftar_katakunci.json", "File JSON daftar kata kunci pencarian")
	lanjutkan := flag.Bool("lanjutkan", false, "Lanjutkan (resume) file output JSONL yang sudah ada")
	flag.Parse()

	cfg := KonfigurasiCollector{
		BatchID:          batchDefault,
		Mode:             strings.ToLower(strings.TrimSpace(*mode)),
		MaksSitus:        *maksSitus,
		JumlahWorker:     *worker,
		KedalamanMaks:    *kedalaman,
		MaksPerDomain:    *maksPerDomain,
		FileOutput:       *fileOutput,
		FileBibitManual:  *fileBibit,
		FileKataKunci:    *fileKataKunci,
		Lanjutkan:        *lanjutkan,
		YouTubeAPIKey:    os.Getenv("YOUTUBE_API_KEY"),
		SerperAPIKey:     os.Getenv("SERPER_API_KEY"),
		BatasBibitPublik: *batasPublik,
		OffsetPublik:     *offsetPublik,
	}

	log.Printf("=== COLLECTOR SITUS WEB ILEGAL (GO) ===")
	log.Printf("Mode: %s | Maks Situs: %d | Worker: %d | Kedalaman: %d | Output: %s",
		cfg.Mode, cfg.MaksSitus, cfg.JumlahWorker, cfg.KedalamanMaks, cfg.FileOutput)

	// Tangkap Ctrl+C agar buffer JSONL tetap ter-flush rapi tanpa data rusak
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	kataKunci := muatKataKunci(cfg.FileKataKunci)

	var semuaBibit []BibitURL
	var brandYouTube []string

	// 1. Bibit manual dari file (.txt / .csv) jika diberikan
	if cfg.FileBibitManual != "" {
		manual, err := AmbilBibitDariFile(cfg.FileBibitManual)
		if err != nil {
			log.Printf("[Peringatan] %v", err)
		} else {
			semuaBibit = append(semuaBibit, manual...)
			log.Printf("[Bibit Manual] Ditambahkan %d URL dari %s", len(manual), cfg.FileBibitManual)
		}
	}

	// 2. Jalankan pengambil bibit sesuai mode
	switch cfg.Mode {
	case "manual":
		// Hanya menggunakan bibit dari --file-bibit (cocok untuk uji aman lokal atau daftar OJK khusus)
		if cfg.FileBibitManual == "" {
			log.Fatal("Mode 'manual' membutuhkan parameter --file-bibit <path.txt/csv>")
		}
	case "uji":
		// Mode uji cepat lokal: ambil sedikit dari feed publik + situs aman Indonesia (tanpa perlu API key!)
		semuaBibit = append(semuaBibit, AmbilBibitPublik(ctx, 15, kataKunci.SitusAmanIndonesia)...)
	case "publik":
		semuaBibit = append(semuaBibit, AmbilBibitPublik(ctx, cfg.BatasBibitPublik, kataKunci.SitusAmanIndonesia)...)
	case "bigdata":
		// Mode Big Data 100k+: panen seimbang dari 6 feed publik gratis (Phishing.Database, Hagezi Gambling, Hagezi TIF, Piracy, Tranco 1M)
		semuaBibit = append(semuaBibit, AmbilBibitBigData(ctx, cfg.OffsetPublik, cfg.BatasBibitPublik, kataKunci.SitusAmanIndonesia)...)
	case "youtube":
		resYT := AmbilBibitYouTube(ctx, cfg.YouTubeAPIKey, kataKunci.PencarianYouTube, 6, 60)
		semuaBibit = append(semuaBibit, resYT.Bibit...)
		brandYouTube = resYT.BrandTerdeteksi
		if len(brandYouTube) > 0 {
			semuaBibit = append(semuaBibit, AmbilBibitPencarian(ctx, cfg.SerperAPIKey, nil, brandYouTube, 5)...)
		}
	case "pencarian":
		semuaBibit = append(semuaBibit, AmbilBibitPencarian(ctx, cfg.SerperAPIKey, kataKunci.PencarianWeb, nil, 10)...)
	case "semua":
		// Mode penuh untuk VPS Singapura: gabungkan seluruh sumber!
		semuaBibit = append(semuaBibit, AmbilBibitPublik(ctx, cfg.BatasBibitPublik, kataKunci.SitusAmanIndonesia)...)
		resYT := AmbilBibitYouTube(ctx, cfg.YouTubeAPIKey, kataKunci.PencarianYouTube, 8, 80)
		semuaBibit = append(semuaBibit, resYT.Bibit...)
		brandYouTube = resYT.BrandTerdeteksi
		semuaBibit = append(semuaBibit, AmbilBibitPencarian(ctx, cfg.SerperAPIKey, kataKunci.PencarianWeb, brandYouTube, 10)...)
	default:
		log.Fatalf("Mode '%s' tidak dikenal. Pilih: manual | uji | publik | bigdata | youtube | pencarian | semua", cfg.Mode)
	}

	if len(semuaBibit) == 0 {
		log.Fatal("Tidak ada bibit URL yang berhasil dikumpulkan. Periksa koneksi atau API key di .env.")
	}

	crawler, err := BuatMesinCrawler(cfg)
	if err != nil {
		log.Fatalf("Gagal menginisialisasi MesinCrawler: %v", err)
	}
	defer crawler.Tutup()

	masuk := crawler.TambahAntrean(semuaBibit)
	log.Printf("[Antrean] %d URL bibit unik siap di-crawl.", masuk)
	if masuk == 0 {
		log.Println("Semua URL bibit sudah ada di riwayat sebelumnya.")
		return
	}

	mulai := time.Now()
	crawler.Jalankan(ctx)
	fmt.Printf("\nSelesai dalam %s. File hasil: %s\n", time.Since(mulai).Round(time.Second), cfg.FileOutput)
}

func muatKataKunci(path string) DaftarKataKunci {
	var dk DaftarKataKunci
	data, err := os.ReadFile(path)
	if err != nil {
		log.Printf("[Peringatan] File kata kunci '%s' tidak ditemukan (%v), menggunakan default minimal.", path, err)
		dk.SitusAmanIndonesia = []string{"https://www.kompas.com", "https://www.ojk.go.id", "https://www.ui.ac.id"}
		return dk
	}
	if err := json.Unmarshal(data, &dk); err != nil {
		log.Printf("[Peringatan] Gagal parse '%s': %v", path, err)
	}
	return dk
}

// muatFileEnv memuat variabel KEY=VALUE dari file .env tanpa library eksternal.
func muatFileEnv(path string) {
	f, err := os.Open(path)
	if err != nil {
		return
	}
	defer f.Close()
	scanner := bufio.NewScanner(f)
	for scanner.Scan() {
		baris := strings.TrimSpace(scanner.Text())
		if baris == "" || strings.HasPrefix(baris, "#") {
			continue
		}
		bagian := strings.SplitN(baris, "=", 2)
		if len(bagian) != 2 {
			continue
		}
		kunci := strings.TrimSpace(bagian[0])
		nilai := strings.Trim(strings.TrimSpace(bagian[1]), `"'`)
		if kunci != "" && os.Getenv(kunci) == "" {
			_ = os.Setenv(kunci, nilai)
		}
	}
}
