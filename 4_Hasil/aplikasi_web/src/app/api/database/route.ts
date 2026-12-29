import fs from "node:fs";
import path from "node:path";
import { NextRequest } from "next/server";
import { ambilPool, cekKoneksiDb } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

function escapeCsv(val: unknown): string {
  const s = val === null || val === undefined ? "" : String(val);
  if (s.includes(",") || s.includes('"') || s.includes("\n")) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
}

export async function GET(req: NextRequest) {
  const sp = req.nextUrl.searchParams;
  const tabel = sp.get("tabel") || "llm"; // llm | mart | web_live
  const q = (sp.get("q") || "").trim();
  const kategori = (sp.get("kategori") || "").trim();
  const legalitas = (sp.get("legalitas") || "").trim();
  const bahasa = (sp.get("bahasa") || "").trim();
  const imputasi = (sp.get("imputasi") || "").trim(); // meta_kosong | label_kosong | teks_singkat
  const halaman = Math.max(1, Number(sp.get("halaman") || "1"));
  const ukuran = Math.min(100, Math.max(10, Number(sp.get("ukuran") || "25")));
  const format = sp.get("format") || "json";
  const offset = (halaman - 1) * ukuran;

  const statusDb = await cekKoneksiDb();
  if (!statusDb.terhubung) {
    const snapPath = path.join(process.cwd(), "public", "data", "snapshot_sampel.json");
    if (fs.existsSync(snapPath)) {
      const snap = JSON.parse(fs.readFileSync(snapPath, "utf-8")) as {
        llm: Record<string, unknown>[];
        mart: Record<string, unknown>[];
      };
      const sumber = tabel === "mart" ? snap.mart || [] : snap.llm || [];
      const filtered = sumber.filter((item) => {
        if (q) {
          const hay = `${item.domain || ""} ${item.judul || ""} ${item.url_kanonikal || ""}`.toLowerCase();
          if (!hay.includes(q.toLowerCase())) return false;
        }
        if (kategori) {
          const kVal = String(item.kode_kategori || item.kategori_awal || "");
          if (kVal !== kategori) return false;
        }
        if (legalitas && String(item.status_legalitas || "") !== legalitas) return false;
        if (bahasa && String(item.bahasa || "") !== bahasa) return false;
        return true;
      });
      return Response.json({
        sumber_data: "snapshot_json",
        tabel,
        total: filtered.length,
        halaman,
        ukuran,
        baris: filtered.slice(offset, offset + ukuran),
      });
    }
    return Response.json({ error: "PostgreSQL tidak terhubung.", baris: [], total: 0 }, { status: 503 });
  }

  const pool = ambilPool();

  if (tabel === "mart") {
    const where: string[] = [];
    const params: unknown[] = [];

    if (q) {
      params.push(`%${q}%`);
      where.push(`(m.domain ILIKE $${params.length} OR m.url_kanonikal ILIKE $${params.length} OR COALESCE(m.judul,'') ILIKE $${params.length})`);
    }
    if (kategori) {
      params.push(kategori);
      where.push(`m.kategori_awal = $${params.length}`);
    }
    if (bahasa) {
      params.push(bahasa);
      where.push(`m.bahasa = $${params.length}`);
    }
    if (imputasi === "meta_kosong") {
      where.push("m.punya_deskripsi_meta = FALSE");
    } else if (imputasi === "label_kosong") {
      where.push("m.perlu_imputasi_label = TRUE");
    } else if (imputasi === "teks_singkat") {
      where.push("m.perlu_pengayaan_teks = TRUE");
    }

    const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
    const countRes = await pool.query<{ total: number }>(
      `SELECT COUNT(*)::int AS total FROM mart_situs_siap_model m ${whereSql}`,
      params
    );

    const limitParam = format === "csv" ? 2000 : ukuran;
    const offsetParam = format === "csv" ? 0 : offset;
    params.push(limitParam, offsetParam);

    const rowsRes = await pool.query(
      `SELECT
        m.id_situs, m.domain, m.url_kanonikal, m.tld, m.ssl_valid,
        m.status_http, m.tipe_sumber, m.kategori_awal, m.judul,
        m.deskripsi_meta, LEFT(m.teks_bersih, 1200) AS teks_pratinjau,
        m.bahasa, m.jumlah_kata, m.adalah_konten_unik,
        m.punya_deskripsi_meta, m.perlu_imputasi_label, m.perlu_pengayaan_teks,
        m.waktu_crawl,
        kat.kode_kategori AS kategori_llm,
        a.status_legalitas,
        a.skor_risiko
      FROM mart_situs_siap_model m
      LEFT JOIN LATERAL (
        SELECT id_kategori, status_legalitas, skor_risiko
        FROM fakta_hasil_analisis_llm
        WHERE id_situs = m.id_situs
        ORDER BY dianalisis_pada DESC
        LIMIT 1
      ) a ON TRUE
      LEFT JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
      ${whereSql}
      ORDER BY m.id_situs DESC
      LIMIT $${params.length - 1} OFFSET $${params.length}`,
      params
    );

    if (format === "csv") {
      const headers = [
        "id_situs", "domain", "url_kanonikal", "tld", "ssl_valid",
        "tipe_sumber", "kategori_awal", "bahasa", "jumlah_kata",
        "adalah_konten_unik", "punya_deskripsi_meta", "kategori_llm", "status_legalitas", "skor_risiko",
      ];
      const csvLines = [
        headers.join(","),
        ...rowsRes.rows.map((row) => headers.map((h) => escapeCsv(row[h])).join(",")),
      ];
      return new Response(csvLines.join("\n"), {
        headers: {
          "Content-Type": "text/csv; charset=utf-8",
          "Content-Disposition": 'attachment; filename="mart_situs_siap_model.csv"',
        },
      });
    }

    return Response.json({
      sumber_data: "postgresql_live",
      tabel: "mart",
      total: countRes.rows[0].total,
      halaman,
      ukuran,
      baris: rowsRes.rows,
    });
  }

  // Default: tabel === 'llm' atau 'web_live'
  const where: string[] = [];
  const params: unknown[] = [];

  if (tabel === "web_live") {
    where.push(
      `a.versi_prompt IN ('v1_web_interaktif', 'v1_web_tanpa_metadata', 'v5_web_6metode', 'v5_web_6metode_teks')`
    );
  }
  if (q) {
    params.push(`%${q}%`);
    where.push(`(s.domain ILIKE $${params.length} OR s.url_kanonikal ILIKE $${params.length} OR COALESCE(k.judul,'') ILIKE $${params.length} OR COALESCE(a.ringkasan_analisis,'') ILIKE $${params.length})`);
  }
  if (kategori) {
    params.push(kategori);
    where.push(`kat.kode_kategori = $${params.length}`);
  }
  if (legalitas) {
    params.push(legalitas);
    where.push(`a.status_legalitas = $${params.length}`);
  }
  if (bahasa) {
    params.push(bahasa);
    where.push(`k.bahasa = $${params.length}`);
  }

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";

  const countRes = await pool.query<{ total: number }>(
    `SELECT COUNT(*)::int AS total
     FROM fakta_hasil_analisis_llm a
     JOIN dim_situs s ON a.id_situs = s.id_situs
     LEFT JOIN dim_konten k ON a.id_konten = k.id_konten
     JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
     ${whereSql}`,
    params
  );

  const limitParam = format === "csv" ? 2000 : ukuran;
  const offsetParam = format === "csv" ? 0 : offset;
  params.push(limitParam, offsetParam);

  const rowsRes = await pool.query(
    `SELECT
      a.id_analisis,
      s.id_situs,
      s.domain,
      s.url_kanonikal,
      s.tld,
      s.ip_address,
      s.ssl_valid,
      s.ssl_issuer,
      k.judul,
      k.deskripsi_meta,
      LEFT(COALESCE(k.teks_bersih, ''), 1200) AS teks_pratinjau,
      k.bahasa,
      k.jumlah_kata,
      m.kategori_awal,
      m.tipe_sumber,
      kat.kode_kategori,
      kat.nama_kategori,
      a.status_legalitas,
      a.status_keamanan,
      a.skor_risiko,
      a.tingkat_keyakinan,
      a.nama_brand,
      a.indikator_terdeteksi,
      a.ringkasan_analisis,
      a.output_json_lengkap,
      a.nama_model,
      a.versi_prompt,
      a.latensi_ms,
      a.dianalisis_pada
    FROM fakta_hasil_analisis_llm a
    JOIN dim_situs s ON a.id_situs = s.id_situs
    LEFT JOIN dim_konten k ON a.id_konten = k.id_konten
    LEFT JOIN mart_situs_siap_model m ON a.id_situs = m.id_situs
    JOIN dim_kategori kat ON a.id_kategori = kat.id_kategori
    ${whereSql}
    ORDER BY a.dianalisis_pada DESC, a.id_analisis DESC
    LIMIT $${params.length - 1} OFFSET $${params.length}`,
    params
  );

  if (format === "csv") {
    const headers = [
      "id_analisis", "id_situs", "domain", "url_kanonikal", "tld", "ssl_valid",
      "bahasa", "kategori_awal", "kode_kategori", "nama_kategori",
      "status_legalitas", "status_keamanan", "skor_risiko", "tingkat_keyakinan",
      "nama_brand", "ringkasan_analisis", "nama_model", "dianalisis_pada",
    ];
    const csvLines = [
      headers.join(","),
      ...rowsRes.rows.map((row) => headers.map((h) => escapeCsv(row[h])).join(",")),
    ];
    return new Response(csvLines.join("\n"), {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="hasil_klasifikasi_llm.csv"',
      },
    });
  }

  return Response.json({
    sumber_data: "postgresql_live",
    tabel,
    total: countRes.rows[0].total,
    halaman,
    ukuran,
    baris: rowsRes.rows,
  });
}
