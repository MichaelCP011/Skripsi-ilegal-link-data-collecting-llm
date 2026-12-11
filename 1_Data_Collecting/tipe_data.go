package main

import "time"

// BibitURL merepresentasikan satu URL awal yang akan di-crawl beserta asal sumbernya.
type BibitURL struct {
	URL          string `json:"url"`
	SumberBibit  string `json:"sumber_bibit"`  // youtube_komentar, youtube_bio, youtube_deskripsi, pencarian_api, urlhaus, openphish, tranco, ekspansi_tautan, manual
	KategoriAwal string `json:"kategori_awal"` // judi_online, pinjol_ilegal, bajakan, phishing_scam, legal_aman, tidak_diketahui
	DetailSumber string `json:"detail_sumber"` // mis. video_id, kata kunci pencarian, atau URL induk
	Kedalaman    int    `json:"kedalaman"`
}

// MetadataTeknis menyimpan hasil passive scanning tanpa probing invasif.
type MetadataTeknis struct {
	IPAddress      string `json:"ip_address,omitempty"`
	SSLValid       *bool  `json:"ssl_valid,omitempty"`
	SSLIssuer      string `json:"ssl_issuer,omitempty"`
	SSLKadaluarsa  string `json:"ssl_kadaluarsa,omitempty"`
	ServerHeader   string `json:"server_header,omitempty"`
	ContentType    string `json:"content_type,omitempty"`
	AdalahShortner bool   `json:"adalah_shortener"`
	PanjangHTML    int    `json:"panjang_html,omitempty"`
}

// HasilCrawl adalah struktur satu baris JSONL yang cocok 1-ke-1 dengan tabel stg_hasil_crawl di PostgreSQL.
type HasilCrawl struct {
	BatchID        string         `json:"batch_id"`
	SumberBibit    string         `json:"sumber_bibit"`
	KategoriAwal   string         `json:"kategori_awal"`
	DetailSumber   string         `json:"detail_sumber"`
	URLAwal        string         `json:"url_awal"`
	URLAkhir       string         `json:"url_akhir"`
	DomainAkhir    string         `json:"domain_akhir"`
	StatusHTTP     int            `json:"status_http"`
	RantaiRedirect []string       `json:"rantai_redirect"`
	JudulMentah    string         `json:"judul_mentah"`
	DeskripsiMeta  string         `json:"deskripsi_meta"`
	TeksKonten     string         `json:"teks_konten"`
	TautanKeluar   []string       `json:"tautan_keluar"`
	MetadataTeknis MetadataTeknis `json:"metadata_teknis"`
	KedalamanCrawl int            `json:"kedalaman_crawl"`
	WaktuResponMs  int64          `json:"waktu_respon_ms"`
	StatusCrawl    string         `json:"status_crawl"` // sukses, timeout, error_jaringan, error_http, bukan_html, kosong
	PesanError     string         `json:"pesan_error,omitempty"`
	WaktuCrawl     time.Time      `json:"waktu_crawl"`
}

// KonfigurasiCollector menyimpan parameter eksekusi dari CLI dan environment (.env).
type KonfigurasiCollector struct {
	BatchID          string
	Mode             string
	MaksSitus        int
	JumlahWorker     int
	KedalamanMaks    int
	MaksPerDomain    int
	FileOutput       string
	FileBibitManual  string
	FileKataKunci    string
	Lanjutkan        bool
	YouTubeAPIKey    string
	SerperAPIKey     string
	BatasBibitPublik int
	OffsetPublik     int
}

// DaftarKataKunci memuat konfigurasi kata kunci pencarian per kategori dari file JSON.
type DaftarKataKunci struct {
	PencarianYouTube   []string            `json:"pencarian_youtube"`
	PencarianWeb       map[string][]string `json:"pencarian_web"`
	SitusAmanIndonesia []string            `json:"situs_aman_indonesia"`
}
