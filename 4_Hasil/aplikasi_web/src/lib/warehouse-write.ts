import type { HasilCrawlLangsung } from "./crawler";
import { ambilPool } from "./db";

export interface HasilKlasifikasiLlm {
  metode_kode?: "M1" | "M2" | "M3" | "M4" | "M5" | "M6";
  kategori_risiko?: "Berisiko" | "Tidak Berisiko";
  kode_kategori:
    | "judi_online"
    | "pinjol_ilegal"
    | "phishing_scam"
    | "bajakan"
    | "malware"
    | "pornografi"
    | "legal_aman"
    | "parkir_mati"
    | "lainnya"
    | "berisiko"
    | "tidak_berisiko";
  status_legalitas: "ilegal" | "legal" | "tidak_pasti";
  status_keamanan: "tidak_aman" | "aman" | "mencurigakan";
  skor_risiko: number;
  tingkat_keyakinan: number;
  nama_brand: string | null;
  indikator_terdeteksi: string[];
  ringkasan_analisis: string;
  detail_metode?: Record<string, unknown>;
}

export interface InfoSimpanCrawl {
  tersimpan_db: boolean;
  stg_id: number | null;
  id_situs: number | null;
  id_konten: number | null;
  id_fakta_crawl: number | null;
  masuk_mart_bersih: boolean;
  konten_sudah_ada: boolean;
  catatan: string;
}

export interface InfoSimpanLlm {
  tersimpan_db: boolean;
  id_analisis: number | null;
  catatan: string;
}

const NAMA_HARI = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];

function buatInfoWaktu(isoStr: string) {
  const dt = new Date(isoStr);
  const y = dt.getUTCFullYear();
  const m = dt.getUTCMonth() + 1;
  const d = dt.getUTCDate();
  const idWaktu = y * 10000 + m * 100 + d;
  const tanggal = `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
  const kuartal = Math.floor((m - 1) / 3) + 1;
  const namaHari = NAMA_HARI[dt.getUTCDay()];
  return { idWaktu, tanggal, tahun: y, bulan: m, hari: d, kuartal, namaHari };
}

/**
 * Menyimpan hasil crawling asli dari web langsung ke PostgreSQL Data Warehouse:
 * stg_hasil_crawl -> dim_waktu -> dim_sumber -> dim_situs -> dim_konten -> fakta_crawl_situs
 * (+ mart_situs_siap_model bila halaman aktif >= 20 kata).
 */
export async function simpanCrawlKeWarehouse(
  crawl: HasilCrawlLangsung
): Promise<InfoSimpanCrawl> {
  const pool = ambilPool();
  const client = await pool.connect();
  try {
    await client.query("BEGIN");

    // 1. Layer Staging (stg_hasil_crawl)
    const resStg = await client.query<{ stg_id: string }>(
      `INSERT INTO stg_hasil_crawl (
        batch_id, sumber_bibit, kategori_awal, detail_sumber,
        url_awal, url_akhir, domain_akhir, status_http,
        rantai_redirect, judul_mentah, deskripsi_meta, teks_konten,
        tautan_keluar, metadata_teknis, kedalaman_crawl,
        waktu_respon_ms, status_crawl, pesan_error, waktu_crawl, sudah_diproses
      ) VALUES (
        $1, $2, $3, $4,
        $5, $6, $7, $8,
        $9::jsonb, $10, $11, $12,
        $13::jsonb, $14::jsonb, 0,
        $15, $16, $17, $18, TRUE
      ) RETURNING stg_id`,
      [
        "web_live_interaktif",
        "web_interaktif",
        "tidak_diketahui",
        "input_pengguna_web",
        crawl.url_awal,
        crawl.url_akhir,
        crawl.domain.slice(0, 255),
        crawl.status_http,
        JSON.stringify(crawl.rantai_redirect),
        crawl.judul,
        crawl.deskripsi_meta,
        crawl.teks_bersih,
        JSON.stringify(crawl.tautan_keluar),
        JSON.stringify({
          ip_address: crawl.ip_address,
          ssl_valid: crawl.ssl_valid,
          ssl_issuer: crawl.ssl_issuer,
          ssl_kadaluarsa: crawl.ssl_kadaluarsa,
          server_header: crawl.server_header,
        }),
        crawl.waktu_respon_ms,
        crawl.status_crawl,
        crawl.pesan_error,
        crawl.waktu_crawl,
      ]
    );
    const stgId = Number(resStg.rows[0].stg_id);

    // 2. dim_waktu
    const w = buatInfoWaktu(crawl.waktu_crawl);
    await client.query(
      `INSERT INTO dim_waktu (id_waktu, tanggal, tahun, bulan, hari, kuartal, nama_hari)
       VALUES ($1, $2, $3, $4, $5, $6, $7)
       ON CONFLICT (id_waktu) DO NOTHING`,
      [w.idWaktu, w.tanggal, w.tahun, w.bulan, w.hari, w.kuartal, w.namaHari]
    );

    // 3. dim_sumber
    const resSumber = await client.query<{ id_sumber: number }>(
      `INSERT INTO dim_sumber (tipe_sumber, kategori_awal, detail_sumber)
       VALUES ('web_interaktif', 'tidak_diketahui', 'input_pengguna_web')
       ON CONFLICT (tipe_sumber, kategori_awal, detail_sumber)
       DO UPDATE SET detail_sumber = EXCLUDED.detail_sumber
       RETURNING id_sumber`
    );
    const idSumber = Number(resSumber.rows[0].id_sumber);

    // 4. dim_situs
    const resSitus = await client.query<{ id_situs: string }>(
      `INSERT INTO dim_situs (
        domain, url_kanonikal, tld, ip_address, ssl_valid,
        ssl_issuer, ssl_kadaluarsa, server_header, adalah_shortener, terakhir_diperbarui
      ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, NOW())
      ON CONFLICT (url_kanonikal) DO UPDATE SET
        ip_address = COALESCE(EXCLUDED.ip_address, dim_situs.ip_address),
        ssl_valid = COALESCE(EXCLUDED.ssl_valid, dim_situs.ssl_valid),
        ssl_issuer = COALESCE(EXCLUDED.ssl_issuer, dim_situs.ssl_issuer),
        server_header = COALESCE(EXCLUDED.server_header, dim_situs.server_header),
        terakhir_diperbarui = NOW()
      RETURNING id_situs`,
      [
        crawl.domain.slice(0, 255),
        crawl.url_kanonikal,
        crawl.tld.slice(0, 32),
        crawl.ip_address,
        crawl.ssl_valid,
        crawl.ssl_issuer ? crawl.ssl_issuer.slice(0, 255) : null,
        crawl.ssl_kadaluarsa,
        crawl.server_header ? crawl.server_header.slice(0, 255) : null,
        crawl.adalah_shortener,
      ]
    );
    const idSitus = Number(resSitus.rows[0].id_situs);

    // 5. dim_konten (deduplikasi SHA-256)
    const cekKonten = await client.query<{ id_konten: string }>(
      "SELECT id_konten FROM dim_konten WHERE hash_konten = $1",
      [crawl.hash_konten]
    );
    const kontenSudahAda = cekKonten.rows.length > 0;
    let idKonten: number;
    if (kontenSudahAda) {
      idKonten = Number(cekKonten.rows[0].id_konten);
    } else {
      const resKonten = await client.query<{ id_konten: string }>(
        `INSERT INTO dim_konten (
          hash_konten, judul, deskripsi_meta, teks_bersih, bahasa, jumlah_kata, panjang_karakter
        ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        ON CONFLICT (hash_konten) DO UPDATE SET judul = EXCLUDED.judul
        RETURNING id_konten`,
        [
          crawl.hash_konten,
          crawl.judul,
          crawl.deskripsi_meta,
          crawl.teks_bersih,
          crawl.bahasa.slice(0, 16),
          crawl.jumlah_kata,
          crawl.panjang_karakter,
        ]
      );
      idKonten = Number(resKonten.rows[0].id_konten);
    }

    // 6. fakta_crawl_situs
    const resFakta = await client.query<{ id_fakta_crawl: string }>(
      `INSERT INTO fakta_crawl_situs (
        id_situs, id_konten, id_sumber, id_waktu,
        url_awal, status_http, jumlah_redirect, rantai_redirect,
        panjang_url, jumlah_tautan_keluar, kedalaman_crawl,
        waktu_respon_ms, status_crawl, waktu_crawl
      ) VALUES (
        $1, $2, $3, $4,
        $5, $6, $7, $8::jsonb,
        $9, $10, 0,
        $11, $12, $13
      ) RETURNING id_fakta_crawl`,
      [
        idSitus,
        idKonten,
        idSumber,
        w.idWaktu,
        crawl.url_awal,
        crawl.status_http,
        crawl.rantai_redirect.length,
        JSON.stringify(crawl.rantai_redirect),
        crawl.url_kanonikal.length,
        crawl.tautan_keluar.length,
        crawl.waktu_respon_ms,
        crawl.status_crawl,
        crawl.waktu_crawl,
      ]
    );
    const idFaktaCrawl = Number(resFakta.rows[0].id_fakta_crawl);

    // 7. Jika halaman aktif & >= 20 kata, ikut perbarui mart_situs_siap_model
    let masukMartBersih = false;
    if (crawl.status_crawl === "sukses" && crawl.jumlah_kata >= 20) {
      await client.query(
        `INSERT INTO mart_situs_siap_model (
          id_situs, id_konten, hash_konten, domain, url_kanonikal, tld,
          ip_address, ssl_valid, ssl_issuer, adalah_shortener,
          status_http, jumlah_redirect, jumlah_tautan_keluar,
          tipe_sumber, kategori_awal, judul, deskripsi_meta, teks_bersih,
          bahasa, jumlah_kata, panjang_karakter,
          adalah_konten_unik, punya_deskripsi_meta, perlu_imputasi_label,
          perlu_pengayaan_teks, waktu_crawl
        ) VALUES (
          $1, $2, $3, $4, $5, $6,
          $7, $8, $9, $10,
          $11, $12, $13,
          'web_interaktif', 'tidak_diketahui', $14, $15, $16,
          $17, $18, $19,
          $20, $21, TRUE,
          $22, $23
        )
        ON CONFLICT (id_situs) DO UPDATE SET
          id_konten = EXCLUDED.id_konten,
          hash_konten = EXCLUDED.hash_konten,
          judul = EXCLUDED.judul,
          deskripsi_meta = EXCLUDED.deskripsi_meta,
          teks_bersih = EXCLUDED.teks_bersih,
          jumlah_kata = EXCLUDED.jumlah_kata,
          waktu_crawl = EXCLUDED.waktu_crawl`,
        [
          idSitus,
          idKonten,
          crawl.hash_konten,
          crawl.domain.slice(0, 255),
          crawl.url_kanonikal,
          crawl.tld.slice(0, 32),
          crawl.ip_address,
          crawl.ssl_valid,
          crawl.ssl_issuer ? crawl.ssl_issuer.slice(0, 255) : null,
          crawl.adalah_shortener,
          crawl.status_http,
          crawl.rantai_redirect.length,
          crawl.tautan_keluar.length,
          crawl.judul,
          crawl.deskripsi_meta,
          crawl.teks_bersih,
          crawl.bahasa.slice(0, 16),
          crawl.jumlah_kata,
          crawl.panjang_karakter,
          !kontenSudahAda,
          crawl.deskripsi_meta.trim().length > 0,
          crawl.jumlah_kata < 50,
          crawl.waktu_crawl,
        ]
      );
      masukMartBersih = true;
    }

    await client.query("COMMIT");
    return {
      tersimpan_db: true,
      stg_id: stgId,
      id_situs: idSitus,
      id_konten: idKonten,
      id_fakta_crawl: idFaktaCrawl,
      masuk_mart_bersih: masukMartBersih,
      konten_sudah_ada: kontenSudahAda,
      catatan: masukMartBersih
        ? "Tersimpan ke Staging, Star Schema, dan Data Mart bersih PostgreSQL."
        : "Tersimpan ke Staging dan Star Schema PostgreSQL.",
    };
  } catch (err) {
    try {
      await client.query("ROLLBACK");
    } catch {
      // ignore rollback error
    }
    return {
      tersimpan_db: false,
      stg_id: null,
      id_situs: null,
      id_konten: null,
      id_fakta_crawl: null,
      masuk_mart_bersih: false,
      konten_sudah_ada: false,
      catatan: `Mode tanpa DB lokal (${err instanceof Error ? err.message : "koneksi terputus"})`,
    };
  } finally {
    client.release();
  }
}

/**
 * Menyimpan hasil klasifikasi LLM ke tabel fakta `fakta_hasil_analisis_llm`.
 */
export async function simpanAnalisisLlmKeWarehouse(params: {
  id_situs: number;
  id_konten: number | null;
  nama_model: string;
  versi_prompt: string;
  hasil: HasilKlasifikasiLlm;
  latensi_ms: number;
  token_input: number | null;
  token_output: number | null;
}): Promise<InfoSimpanLlm> {
  const pool = ambilPool();
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const waktuIso = new Date().toISOString();
    const w = buatInfoWaktu(waktuIso);

    await client.query(
      `INSERT INTO dim_waktu (id_waktu, tanggal, tahun, bulan, hari, kuartal, nama_hari)
       VALUES ($1, $2, $3, $4, $5, $6, $7)
       ON CONFLICT (id_waktu) DO NOTHING`,
      [w.idWaktu, w.tanggal, w.tahun, w.bulan, w.hari, w.kuartal, w.namaHari]
    );

    const resKat = await client.query<{ id_kategori: number }>(
      "SELECT id_kategori FROM dim_kategori WHERE kode_kategori = $1",
      [params.hasil.kode_kategori]
    );
    const idKategori = resKat.rows[0]?.id_kategori ?? 9;

    const resIns = await client.query<{ id_analisis: string }>(
      `INSERT INTO fakta_hasil_analisis_llm (
        id_situs, id_konten, id_kategori, id_waktu,
        nama_model, versi_prompt,
        status_legalitas, status_keamanan, skor_risiko, tingkat_keyakinan,
        nama_brand, indikator_terdeteksi, ringkasan_analisis,
        output_json_lengkap, latensi_ms, token_input, token_output, dianalisis_pada
      ) VALUES (
        $1, $2, $3, $4,
        $5, $6,
        $7, $8, $9, $10,
        $11, $12::jsonb, $13,
        $14::jsonb, $15, $16, $17, NOW()
      )
      ON CONFLICT (id_situs, id_konten, nama_model, versi_prompt) DO UPDATE SET
        id_kategori = EXCLUDED.id_kategori,
        status_legalitas = EXCLUDED.status_legalitas,
        status_keamanan = EXCLUDED.status_keamanan,
        skor_risiko = EXCLUDED.skor_risiko,
        tingkat_keyakinan = EXCLUDED.tingkat_keyakinan,
        nama_brand = EXCLUDED.nama_brand,
        indikator_terdeteksi = EXCLUDED.indikator_terdeteksi,
        ringkasan_analisis = EXCLUDED.ringkasan_analisis,
        output_json_lengkap = EXCLUDED.output_json_lengkap,
        latensi_ms = EXCLUDED.latensi_ms,
        token_input = EXCLUDED.token_input,
        token_output = EXCLUDED.token_output,
        dianalisis_pada = NOW()
      RETURNING id_analisis`,
      [
        params.id_situs,
        params.id_konten,
        idKategori,
        w.idWaktu,
        params.nama_model,
        params.versi_prompt,
        params.hasil.status_legalitas,
        params.hasil.status_keamanan,
        Math.max(0, Math.min(100, Math.round(params.hasil.skor_risiko))),
        Math.max(0, Math.min(1, Number(params.hasil.tingkat_keyakinan))),
        params.hasil.nama_brand ? params.hasil.nama_brand.slice(0, 255) : null,
        JSON.stringify(params.hasil.indikator_terdeteksi || []),
        params.hasil.ringkasan_analisis || "",
        JSON.stringify(params.hasil),
        params.latensi_ms,
        params.token_input,
        params.token_output,
      ]
    );

    await client.query("COMMIT");
    return {
      tersimpan_db: true,
      id_analisis: Number(resIns.rows[0].id_analisis),
      catatan: "Hasil klasifikasi LLM tersimpan ke fakta_hasil_analisis_llm (JSONB).",
    };
  } catch (err) {
    try {
      await client.query("ROLLBACK");
    } catch {
      // ignore
    }
    return {
      tersimpan_db: false,
      id_analisis: null,
      catatan: err instanceof Error ? err.message : "Gagal menyimpan hasil LLM ke database.",
    };
  } finally {
    client.release();
  }
}
