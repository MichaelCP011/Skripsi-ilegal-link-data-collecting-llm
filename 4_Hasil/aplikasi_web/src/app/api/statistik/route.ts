import fs from "node:fs";
import path from "node:path";
import { ambilPool, cekKoneksiDb } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  const statusDb = await cekKoneksiDb();

  if (!statusDb.terhubung) {
    // Fallback otomatis saat dijalankan di hosting statis (Netlify) tanpa PostgreSQL lokal
    const snapPath = path.join(process.cwd(), "public", "data", "snapshot_statistik.json");
    if (fs.existsSync(snapPath)) {
      const snap = JSON.parse(fs.readFileSync(snapPath, "utf-8"));
      return Response.json({
        ...snap,
        sumber_data: "snapshot_json",
        koneksi_db: statusDb,
      });
    }
    return Response.json(
      {
        error: "Database PostgreSQL tidak terhubung dan snapshot JSON belum tersedia.",
        koneksi_db: statusDb,
      },
      { status: 503 }
    );
  }

  const pool = ambilPool();

  const [
    ringkasanRes,
    statusCrawlRes,
    martKatRes,
    martSumberRes,
    martBahasaRes,
    martTldRes,
    martSslRes,
    imputasiRes,
    llmKatRes,
    llmLegalRes,
    llmRisikoRes,
    pergeseranRes,
    riwayatWebRes,
  ] = await Promise.all([
    pool.query(`
      SELECT
        (SELECT COUNT(*)::int FROM stg_hasil_crawl) AS total_mentah,
        (SELECT COUNT(*)::int FROM dim_situs) AS total_situs_unik,
        (SELECT COUNT(*)::int FROM dim_konten) AS total_konten_unik_all,
        (SELECT COUNT(DISTINCT id_situs)::int FROM fakta_crawl_situs WHERE status_crawl = 'sukses') AS situs_sukses,
        (SELECT COUNT(*)::int FROM mart_situs_siap_model) AS total_mart_bersih,
        (SELECT COUNT(*)::int FROM mart_situs_siap_model WHERE adalah_konten_unik) AS mart_konten_unik,
        (SELECT COUNT(*)::int FROM fakta_hasil_analisis_llm) AS total_dianalisis_llm,
        pg_size_pretty(pg_database_size(current_database())) AS ukuran_db
    `),
    pool.query(`
      SELECT status_crawl, COUNT(*)::int AS jumlah
      FROM fakta_crawl_situs
      GROUP BY 1
      ORDER BY jumlah DESC
    `),
    pool.query(`
      SELECT
        kategori_awal,
        COUNT(*)::int AS total,
        COUNT(*) FILTER (WHERE adalah_konten_unik)::int AS konten_unik,
        COUNT(*) FILTER (WHERE bahasa = 'id')::int AS bahasa_id,
        COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta)::int AS meta_kosong
      FROM mart_situs_siap_model
      GROUP BY 1
      ORDER BY total DESC
    `),
    pool.query(`
      SELECT
        tipe_sumber,
        COUNT(*)::int AS total,
        COUNT(*) FILTER (WHERE adalah_konten_unik)::int AS konten_unik
      FROM mart_situs_siap_model
      GROUP BY 1
      ORDER BY total DESC
    `),
    pool.query(`
      SELECT COALESCE(NULLIF(bahasa, ''), 'unknown') AS bahasa, COUNT(*)::int AS jumlah
      FROM mart_situs_siap_model
      GROUP BY 1
      ORDER BY jumlah DESC
      LIMIT 10
    `),
    pool.query(`
      SELECT COALESCE(NULLIF(tld, ''), 'lainnya') AS tld, COUNT(*)::int AS jumlah
      FROM mart_situs_siap_model
      GROUP BY 1
      ORDER BY jumlah DESC
      LIMIT 10
    `),
    pool.query(`
      SELECT
        CASE
          WHEN ssl_valid = TRUE THEN 'SSL Valid'
          WHEN ssl_valid = FALSE THEN 'SSL Tidak Valid / HTTP'
          ELSE 'Tidak Terdeteksi'
        END AS status_ssl,
        COUNT(*)::int AS jumlah
      FROM mart_situs_siap_model
      GROUP BY 1
      ORDER BY jumlah DESC
    `),
    pool.query(`
      SELECT
        COUNT(*)::int AS total_mart,
        COUNT(*) FILTER (WHERE NOT punya_deskripsi_meta)::int AS meta_kosong,
        COUNT(*) FILTER (WHERE punya_deskripsi_meta)::int AS meta_terisi,
        COUNT(*) FILTER (WHERE perlu_imputasi_label)::int AS label_tidak_diketahui,
        COUNT(*) FILTER (WHERE perlu_pengayaan_teks)::int AS teks_singkat,
        COUNT(*) FILTER (WHERE NOT adalah_konten_unik)::int AS konten_duplikat,
        ROUND(AVG(jumlah_kata), 1)::float AS rata_rata_kata
      FROM mart_situs_siap_model
    `),
    pool.query(`
      SELECT
        kat.kode_kategori,
        kat.nama_kategori,
        kat.status_legalitas_default AS status_legalitas,
        COUNT(*)::int AS jumlah,
        ROUND(AVG(a.skor_risiko), 1)::float AS rata_risiko,
        ROUND(AVG(a.tingkat_keyakinan), 3)::float AS rata_keyakinan
      FROM fakta_hasil_analisis_llm a
      JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
      GROUP BY 1, 2, 3
      ORDER BY jumlah DESC
    `),
    pool.query(`
      SELECT status_legalitas, COUNT(*)::int AS jumlah
      FROM fakta_hasil_analisis_llm
      GROUP BY 1
      ORDER BY jumlah DESC
    `),
    pool.query(`
      SELECT
        CASE
          WHEN skor_risiko <= 20 THEN '0–20 (Sangat Rendah)'
          WHEN skor_risiko <= 40 THEN '21–40 (Rendah)'
          WHEN skor_risiko <= 60 THEN '41–60 (Sedang)'
          WHEN skor_risiko <= 80 THEN '61–80 (Tinggi)'
          ELSE '81–100 (Sangat Tinggi)'
        END AS rentang,
        CASE
          WHEN skor_risiko <= 20 THEN 1
          WHEN skor_risiko <= 40 THEN 2
          WHEN skor_risiko <= 60 THEN 3
          WHEN skor_risiko <= 80 THEN 4
          ELSE 5
        END AS urutan,
        COUNT(*)::int AS jumlah
      FROM fakta_hasil_analisis_llm
      GROUP BY 1, 2
      ORDER BY urutan ASC
    `),
    pool.query(`
      SELECT
        COALESCE(m.kategori_awal, 'lainnya') AS kategori_awal,
        kat.kode_kategori AS kategori_llm,
        COUNT(*)::int AS jumlah
      FROM fakta_hasil_analisis_llm a
      JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
      LEFT JOIN mart_situs_siap_model m ON a.id_situs = m.id_situs
      GROUP BY 1, 2
      ORDER BY jumlah DESC
      LIMIT 30
    `),
    pool.query(`
      SELECT
        a.id_analisis,
        s.id_situs,
        s.domain,
        s.url_kanonikal,
        kat.kode_kategori,
        kat.nama_kategori,
        a.status_legalitas,
        a.skor_risiko,
        a.tingkat_keyakinan,
        a.dianalisis_pada
      FROM fakta_hasil_analisis_llm a
      JOIN dim_situs s ON a.id_situs = s.id_situs
      JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
      WHERE a.versi_prompt IN ('v1_web_interaktif', 'v1_web_tanpa_metadata')
      ORDER BY a.dianalisis_pada DESC
      LIMIT 12
    `),
  ]);

  const r = ringkasanRes.rows[0];
  return Response.json({
    sumber_data: "postgresql_live",
    koneksi_db: statusDb,
    ringkasan: r,
    corong: [
      { tahap: "Total Rekaman Crawl", jumlah: r.total_mentah },
      { tahap: "Situs Unik (dim_situs)", jumlah: r.total_situs_unik },
      { tahap: "Crawl Sukses Aktif", jumlah: r.situs_sukses },
      { tahap: "Data Mart Bersih (>=20 Kata)", jumlah: r.total_mart_bersih },
      { tahap: "Konten Unik SHA-256", jumlah: r.mart_konten_unik },
      { tahap: "Sudah Dianalisis LLM", jumlah: r.total_dianalisis_llm },
    ],
    status_crawl: statusCrawlRes.rows,
    mart_per_kategori: martKatRes.rows,
    mart_per_sumber: martSumberRes.rows,
    mart_bahasa: martBahasaRes.rows,
    mart_tld: martTldRes.rows,
    mart_ssl: martSslRes.rows,
    imputasi: imputasiRes.rows[0],
    llm_per_kategori: llmKatRes.rows,
    llm_legalitas: llmLegalRes.rows,
    llm_distribusi_risiko: llmRisikoRes.rows,
    pergeseran_label: pergeseranRes.rows,
    riwayat_web_live: riwayatWebRes.rows,
  });
}
