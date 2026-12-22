import fs from "node:fs";
import path from "node:path";
import { NextRequest } from "next/server";
import { ambilPool, cekKoneksiDb } from "@/lib/db";
import { ambilKonfigVerifikasi } from "@/lib/env";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const KATEGORI_SAH = new Set([
  "judi_online",
  "pinjol_ilegal",
  "phishing_scam",
  "bajakan",
  "malware",
  "pornografi",
  "legal_aman",
  "parkir_mati",
  "lainnya",
]);

const LEGALITAS_SAH = new Set(["ilegal", "legal", "tidak_pasti"]);
const KEAMANAN_SAH = new Set(["tidak_aman", "aman", "mencurigakan"]);

const ALOKASI_DEFAULT: Record<string, number> = {
  legal_aman: 45,
  judi_online: 40,
  phishing_scam: 35,
  malware: 30,
  bajakan: 30,
  pinjol_ilegal: 30,
  tidak_diketahui: 25,
  kandidat_parkir_error: 15,
};

/**
 * Menjinakkan URL (defanging) agar 100% berupa teks mati yang tidak dapat diklik
 * maupun secara tidak sengaja memicu navigasi ke situs ilegal.
 */
function defangUrl(raw: string | null | undefined): string {
  if (!raw) return "—";
  const s = raw.trim();
  const protoFixed = s
    .replace(/^https:\/\//i, "hxxps://")
    .replace(/^http:\/\//i, "hxxp://");
  const idxSlash = protoFixed.indexOf("/", protoFixed.indexOf("://") + 3);
  if (idxSlash === -1) {
    return protoFixed.replace(/\./g, "[.]");
  }
  const hostPart = protoFixed.slice(0, idxSlash).replace(/\./g, "[.]");
  const pathPart = protoFixed.slice(idxSlash);
  return `${hostPart}${pathPart}`;
}

function defangDomain(domain: string | null | undefined): string {
  if (!domain) return "—";
  return domain.trim().replace(/\./g, "[.]");
}

/** PRNG deterministik (Mulberry32) untuk pengacakan urutan antrean dengan seed tetap (default 42). */
function buatRng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function acakArray<T>(arr: T[], seed: number): T[] {
  const copy = [...arr];
  const rng = buatRng(seed);
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function bentukPetunjukOtoritas(
  domain: string,
  tld: string,
  tipeSumber: string,
  sslValid: boolean | null
): string {
  const petunjuk: string[] = [];
  const dom = (domain || "").toLowerCase();
  const tldLow = (tld || "").toLowerCase();

  if (dom.endsWith(".go.id") || tldLow === "go.id") {
    petunjuk.push("Domain resmi pemerintah Indonesia (.go.id)");
  } else if (dom.endsWith(".ac.id") || tldLow === "ac.id") {
    petunjuk.push("Domain resmi perguruan tinggi Indonesia (.ac.id)");
  } else if (dom.endsWith(".or.id") || dom.endsWith(".sch.id")) {
    petunjuk.push("Domain organisasi/sekolah Indonesia (.or.id / .sch.id)");
  }

  const petaSumber: Record<string, string> = {
    tranco_top1m: "Tercatat pada daftar domain populer global Tranco Top 1M",
    daftar_aman_id: "Tercatat pada direktori situs resmi/fintech berizin OJK Indonesia",
    openphish: "Pernah tercatat pada umpan ancaman phishing publik OpenPhish",
    phishing_database: "Pernah tercatat pada repositori publik Phishing.Database",
    hagezi_gambling: "Pernah tercatat pada daftar blokir domain perjudian Hagezi",
    hagezi_tif: "Pernah tercatat pada umpan ancaman malware/keamanan Hagezi TIF",
    blocklist_piracy: "Pernah tercatat pada daftar situs pembajakan BlocklistProject",
    youtube_komentar: "Tautan diekstrak dari kolom komentar YouTube",
    youtube_deskripsi: "Tautan diekstrak dari deskripsi video YouTube",
    pencarian_serper: "Ditemukan melalui pencarian mesin pencari (cek pelaku vs berita)",
    ekspansi_tautan: "Ditemukan dari penelusuran tautan keluar halaman lain",
  };

  if (tipeSumber && petaSumber[tipeSumber]) {
    petunjuk.push(petaSumber[tipeSumber]);
  }
  if (sslValid === false) {
    petunjuk.push("Sertifikat SSL/TLS tidak valid saat pemindaian pasif");
  }
  return petunjuk.join(" | ");
}

function escapeCsv(val: unknown): string {
  const s = val === null || val === undefined ? "" : String(val);
  if (s.includes(",") || s.includes('"') || s.includes("\n")) {
    return `"${s.replace(/"/g, '""')}"`;
  }
  return s;
}

async function pastikanSkemaGold(): Promise<void> {
  const pool = ambilPool();
  await pool.query(`
    ALTER TABLE tabel_evaluasi_gold
      ADD COLUMN IF NOT EXISTS status_keamanan_sebenarnya VARCHAR(20) NOT NULL DEFAULT 'mencurigakan';

    CREATE TABLE IF NOT EXISTS antrean_sampel_gold (
      urutan_uji        INTEGER PRIMARY KEY,
      id_situs          BIGINT NOT NULL UNIQUE REFERENCES dim_situs(id_situs),
      strata_sampling   VARCHAR(50) NOT NULL,
      catatan_otoritas  TEXT DEFAULT '',
      seed_sampling     INTEGER NOT NULL DEFAULT 42,
      dibuat_pada       TIMESTAMPTZ DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS bukti_verifikasi_gold (
      id_situs              BIGINT PRIMARY KEY REFERENCES dim_situs(id_situs),
      screenshot_path       TEXT DEFAULT '',
      urlscan_uuid          VARCHAR(80) DEFAULT '',
      urlscan_malicious     BOOLEAN,
      urlscan_skor          INTEGER,
      urlscan_ringkasan     TEXT DEFAULT '',
      vt_malicious          INTEGER,
      vt_suspicious         INTEGER,
      vt_harmless           INTEGER,
      vt_undetected         INTEGER,
      vt_kategori           JSONB DEFAULT '[]'::jsonb,
      vt_sumber             VARCHAR(20) DEFAULT '',
      vt_diperiksa_pada     TIMESTAMPTZ,
      judul_terjemahan_id   TEXT DEFAULT '',
      teks_terjemahan_id    TEXT DEFAULT '',
      diperbarui_pada       TIMESTAMPTZ DEFAULT NOW()
    );
  `);
}

async function inisialisasiAntreanSampel(seed = 42): Promise<number> {
  const pool = ambilPool();
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const terpilih: { id_situs: number; strata: string; hint: string }[] = [];
    const sudahId = new Set<number>();
    let offsetSeed = seed;

    for (const [strata, kuota] of Object.entries(ALOKASI_DEFAULT)) {
      if (strata === "kandidat_parkir_error") continue;
      const res = await client.query<{
        id_situs: string;
        domain: string;
        tld: string;
        tipe_sumber: string;
        ssl_valid: boolean | null;
      }>(
        `SELECT id_situs, domain, COALESCE(tld, '') AS tld, tipe_sumber, ssl_valid
         FROM mart_situs_siap_model
         WHERE adalah_konten_unik = TRUE
           AND tipe_sumber <> 'web_interaktif'
           AND kategori_awal = $1
         ORDER BY id_situs ASC`,
        [strata]
      );
      const kandidat = res.rows.filter((r) => !sudahId.has(Number(r.id_situs)));
      offsetSeed += 17;
      const sampel = acakArray(kandidat, offsetSeed).slice(0, kuota);
      for (const r of sampel) {
        const sid = Number(r.id_situs);
        sudahId.add(sid);
        terpilih.push({
          id_situs: sid,
          strata,
          hint: bentukPetunjukOtoritas(r.domain, r.tld, r.tipe_sumber, r.ssl_valid),
        });
      }
    }

    const parkirRes = await client.query<{
      id_situs: string;
      domain: string;
      tld: string;
      tipe_sumber: string;
      ssl_valid: boolean | null;
    }>(`
      WITH terbaru AS (
        SELECT DISTINCT ON (f.id_situs)
          f.id_situs, s.domain, COALESCE(s.tld, '') AS tld,
          src.tipe_sumber, s.ssl_valid
        FROM fakta_crawl_situs f
        JOIN dim_situs s ON f.id_situs = s.id_situs
        JOIN dim_sumber src ON f.id_sumber = src.id_sumber
        LEFT JOIN dim_konten k ON f.id_konten = k.id_konten
        WHERE src.tipe_sumber <> 'web_interaktif'
          AND (
            f.status_crawl IN ('kosong', 'error_http')
            OR (f.status_crawl = 'sukses' AND COALESCE(k.jumlah_kata, 0) BETWEEN 1 AND 19)
          )
        ORDER BY f.id_situs, f.waktu_crawl DESC
      )
      SELECT id_situs, domain, tld, tipe_sumber, ssl_valid
      FROM terbaru
      ORDER BY id_situs ASC
    `);
    const kandidatParkir = parkirRes.rows.filter((r) => !sudahId.has(Number(r.id_situs)));
    const sampelParkir = acakArray(kandidatParkir, seed + 999).slice(
      0,
      ALOKASI_DEFAULT.kandidat_parkir_error
    );
    for (const r of sampelParkir) {
      const sid = Number(r.id_situs);
      sudahId.add(sid);
      terpilih.push({
        id_situs: sid,
        strata: "kandidat_parkir_error",
        hint: bentukPetunjukOtoritas(r.domain, r.tld, r.tipe_sumber, r.ssl_valid),
      });
    }

    const acakFinal = acakArray(terpilih, seed);
    await client.query("TRUNCATE TABLE antrean_sampel_gold;");
    for (let idx = 0; idx < acakFinal.length; idx += 1) {
      const it = acakFinal[idx];
      await client.query(
        `INSERT INTO antrean_sampel_gold (urutan_uji, id_situs, strata_sampling, catatan_otoritas, seed_sampling)
         VALUES ($1, $2, $3, $4, $5)`,
        [idx + 1, it.id_situs, it.strata, it.hint, seed]
      );
    }

    await client.query("COMMIT");
    return acakFinal.length;
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}

export async function GET(req: NextRequest) {
  const format = req.nextUrl.searchParams.get("format") || "json";
  const statusDb = await cekKoneksiDb();

  if (!statusDb.terhubung) {
    return Response.json(
      {
        koneksi_db: statusDb,
        antrean_tersedia: false,
        ringkasan: { total_antrean: 0, total_terlabeli: 0, sisa: 0, distribusi_label: [] },
        items: [],
      },
      { status: 503 }
    );
  }

  try {
    await pastikanSkemaGold();
    const pool = ambilPool();

    // PENTING: Query ini SENGAJA TIDAK mengambil `strata_sampling`, `kategori_awal`,
    // maupun tabel `fakta_hasil_analisis_llm` agar anotasi 100% BLIND & bebas bias!
    const res = await pool.query<{
      urutan_uji: number;
      id_situs: string;
      catatan_otoritas: string | null;
      domain: string;
      url_kanonikal: string;
      tld: string | null;
      ssl_valid: boolean | null;
      ssl_issuer: string | null;
      adalah_shortener: boolean | null;
      status_http: number | null;
      jumlah_redirect: number | null;
      status_crawl: string | null;
      judul: string | null;
      deskripsi_meta: string | null;
      teks_bersih: string | null;
      bahasa: string | null;
      jumlah_kata: number | null;
      gold_kategori: string | null;
      gold_legalitas: string | null;
      gold_keamanan: string | null;
      gold_sumber: string | null;
      gold_catatan: string | null;
      diverifikasi_pada: string | null;
      screenshot_path: string | null;
      urlscan_uuid: string | null;
      urlscan_malicious: boolean | null;
      urlscan_skor: number | null;
      urlscan_ringkasan: string | null;
      vt_malicious: number | null;
      vt_suspicious: number | null;
      vt_harmless: number | null;
      vt_undetected: number | null;
      vt_kategori: unknown;
      vt_sumber: string | null;
      vt_diperiksa_pada: string | null;
      judul_terjemahan_id: string | null;
      teks_terjemahan_id: string | null;
    }>(`
      SELECT
        q.urutan_uji,
        q.id_situs,
        q.catatan_otoritas,
        s.domain,
        s.url_kanonikal,
        s.tld,
        s.ssl_valid,
        s.ssl_issuer,
        s.adalah_shortener,
        fc.status_http,
        fc.jumlah_redirect,
        fc.status_crawl,
        k.judul,
        k.deskripsi_meta,
        LEFT(COALESCE(k.teks_bersih, ''), 2800) AS teks_bersih,
        k.bahasa,
        COALESCE(k.jumlah_kata, 0) AS jumlah_kata,
        dk.kode_kategori AS gold_kategori,
        g.status_legalitas_sebenarnya AS gold_legalitas,
        g.status_keamanan_sebenarnya AS gold_keamanan,
        g.sumber_verifikasi AS gold_sumber,
        g.catatan AS gold_catatan,
        g.diverifikasi_pada,
        b.screenshot_path,
        b.urlscan_uuid,
        b.urlscan_malicious,
        b.urlscan_skor,
        b.urlscan_ringkasan,
        b.vt_malicious,
        b.vt_suspicious,
        b.vt_harmless,
        b.vt_undetected,
        b.vt_kategori,
        b.vt_sumber,
        b.vt_diperiksa_pada,
        b.judul_terjemahan_id,
        b.teks_terjemahan_id
      FROM antrean_sampel_gold q
      JOIN dim_situs s ON q.id_situs = s.id_situs
      LEFT JOIN LATERAL (
        SELECT id_konten, status_http, jumlah_redirect, status_crawl
        FROM fakta_crawl_situs
        WHERE id_situs = q.id_situs
        ORDER BY
          CASE WHEN status_crawl = 'sukses' THEN 0 ELSE 1 END,
          waktu_crawl DESC
        LIMIT 1
      ) fc ON TRUE
      LEFT JOIN dim_konten k ON fc.id_konten = k.id_konten
      LEFT JOIN tabel_evaluasi_gold g ON g.id_situs = q.id_situs
      LEFT JOIN dim_kategori dk ON g.id_kategori_sebenarnya = dk.id_kategori
      LEFT JOIN bukti_verifikasi_gold b ON b.id_situs = q.id_situs
      ORDER BY q.urutan_uji ASC
    `);

    const konfigVerif = ambilKonfigVerifikasi();

    const items = res.rows.map((row) => {
      const idNum = Number(row.id_situs);
      const absFile = path.join(process.cwd(), "public", "gold_screenshots", `situs_${idNum}.png`);
      const ssValid = fs.existsSync(absFile) ? `/api/gold-standard/gambar?id=${idNum}` : "";
      return {
        urutan_uji: Number(row.urutan_uji),
        id_situs: Number(row.id_situs),
        domain_defanged: defangDomain(row.domain),
        url_defanged: defangUrl(row.url_kanonikal),
        tld: row.tld || "—",
        ssl_valid: row.ssl_valid,
        ssl_issuer: row.ssl_issuer || "—",
        adalah_shortener: Boolean(row.adalah_shortener),
        status_http: row.status_http,
        jumlah_redirect: row.jumlah_redirect ?? 0,
        status_crawl: row.status_crawl || "—",
        judul: row.judul || "",
        deskripsi_meta: row.deskripsi_meta || "",
        teks_bersih: row.teks_bersih || "",
        bahasa: row.bahasa || "—",
        jumlah_kata: Number(row.jumlah_kata ?? 0),
        catatan_otoritas: row.catatan_otoritas || "",
        bukti: {
          screenshot_path: ssValid,
          urlscan_uuid: row.urlscan_uuid || "",
          urlscan_malicious: row.urlscan_malicious,
          urlscan_skor: row.urlscan_skor,
          urlscan_ringkasan: row.urlscan_ringkasan || "",
          vt_malicious: row.vt_malicious,
          vt_suspicious: row.vt_suspicious,
          vt_harmless: row.vt_harmless,
          vt_undetected: row.vt_undetected,
          vt_kategori: Array.isArray(row.vt_kategori) ? (row.vt_kategori as string[]) : [],
          vt_sumber: row.vt_sumber || "",
          vt_diperiksa_pada: row.vt_diperiksa_pada,
          judul_terjemahan_id: row.judul_terjemahan_id || "",
          teks_terjemahan_id: row.teks_terjemahan_id || "",
        },
        label_gold: row.gold_kategori
          ? {
              kode_kategori: row.gold_kategori,
              status_legalitas: row.gold_legalitas || "tidak_pasti",
              status_keamanan: row.gold_keamanan || "mencurigakan",
              sumber_verifikasi: row.gold_sumber || "manual_blind",
              catatan: row.gold_catatan || "",
              diverifikasi_pada: row.diverifikasi_pada,
            }
          : null,
      };
    });

    if (format === "csv") {
      const terlabeli = items.filter((it) => it.label_gold !== null);
      const headers = [
        "urutan_uji",
        "id_situs",
        "domain_defanged",
        "url_defanged",
        "tld",
        "ssl_valid",
        "status_http",
        "kode_kategori_sebenarnya",
        "status_legalitas_sebenarnya",
        "status_keamanan_sebenarnya",
        "sumber_verifikasi",
        "catatan",
        "diverifikasi_pada",
      ];
      const csvLines = [
        headers.join(","),
        ...terlabeli.map((it) =>
          [
            it.urutan_uji,
            it.id_situs,
            it.domain_defanged,
            it.url_defanged,
            it.tld,
            it.ssl_valid,
            it.status_http,
            it.label_gold?.kode_kategori,
            it.label_gold?.status_legalitas,
            it.label_gold?.status_keamanan,
            it.label_gold?.sumber_verifikasi,
            it.label_gold?.catatan,
            it.label_gold?.diverifikasi_pada,
          ]
            .map(escapeCsv)
            .join(",")
        ),
      ];
      return new Response(csvLines.join("\n"), {
        headers: {
          "Content-Type": "text/csv; charset=utf-8",
          "Content-Disposition": 'attachment; filename="gold_standard_terverifikasi.csv"',
        },
      });
    }

    const hitungan = new Map<string, number>();
    let totalTerlabeli = 0;
    for (const it of items) {
      if (it.label_gold) {
        totalTerlabeli += 1;
        const k = it.label_gold.kode_kategori;
        hitungan.set(k, (hitungan.get(k) || 0) + 1);
      }
    }

    const distribusi_label = Array.from(hitungan.entries())
      .map(([kode_kategori, jumlah]) => ({ kode_kategori, jumlah }))
      .sort((a, b) => b.jumlah - a.jumlah);

    return Response.json({
      koneksi_db: statusDb,
      antrean_tersedia: items.length > 0,
      vt_siap: Boolean(konfigVerif.virusTotalApiKey),
      ringkasan: {
        total_antrean: items.length,
        total_terlabeli: totalTerlabeli,
        sisa: Math.max(0, items.length - totalTerlabeli),
        distribusi_label,
      },
      items,
    });
  } catch (err) {
    return Response.json(
      {
        error: err instanceof Error ? err.message : "Gagal membaca antrean Gold Standard",
      },
      { status: 500 }
    );
  }
}

export async function POST(req: NextRequest) {
  const statusDb = await cekKoneksiDb();
  if (!statusDb.terhubung) {
    return Response.json(
      { error: "PostgreSQL belum aktif. Nyalakan Docker Desktop terlebih dahulu." },
      { status: 503 }
    );
  }

  try {
    await pastikanSkemaGold();
    const body = (await req.json()) as {
      aksi?: string;
      seed?: number;
      id_situs?: number;
      kode_kategori?: string;
      status_legalitas?: string;
      status_keamanan?: string;
      sumber_verifikasi?: string;
      catatan?: string;
    };

    if (body.aksi === "inisialisasi") {
      const seed = Number.isInteger(body.seed) ? Number(body.seed) : 42;
      const total = await inisialisasiAntreanSampel(seed);
      return Response.json({
        ok: true,
        pesan: `Berhasil menyiapkan ${total} sampel uji terstratifikasi (seed=${seed}).`,
        total_antrean: total,
      });
    }

    const idSitus = Number(body.id_situs);
    const kodeKategori = String(body.kode_kategori || "").trim();
    const statusLegalitas = String(body.status_legalitas || "").trim();
    const statusKeamanan = String(body.status_keamanan || "").trim();
    const sumberVerifikasi = String(body.sumber_verifikasi || "manual_blind").trim().slice(0, 100);
    const catatan = String(body.catatan || "").trim().slice(0, 600);

    if (!Number.isInteger(idSitus) || idSitus <= 0) {
      return Response.json({ error: "id_situs tidak valid." }, { status: 400 });
    }
    if (!KATEGORI_SAH.has(kodeKategori)) {
      return Response.json({ error: "kode_kategori tidak valid." }, { status: 400 });
    }
    if (!LEGALITAS_SAH.has(statusLegalitas)) {
      return Response.json({ error: "status_legalitas tidak valid." }, { status: 400 });
    }
    if (!KEAMANAN_SAH.has(statusKeamanan)) {
      return Response.json({ error: "status_keamanan tidak valid." }, { status: 400 });
    }

    const pool = ambilPool();
    const katRes = await pool.query<{ id_kategori: number }>(
      "SELECT id_kategori FROM dim_kategori WHERE kode_kategori = $1 LIMIT 1",
      [kodeKategori]
    );
    if (katRes.rows.length === 0) {
      return Response.json({ error: "Kategori tidak ditemukan pada dim_kategori." }, { status: 400 });
    }
    const idKategori = katRes.rows[0].id_kategori;

    const saved = await pool.query<{ diverifikasi_pada: string }>(
      `INSERT INTO tabel_evaluasi_gold (
         id_situs, id_kategori_sebenarnya, status_legalitas_sebenarnya,
         status_keamanan_sebenarnya, sumber_verifikasi, catatan, diverifikasi_pada
       )
       VALUES ($1, $2, $3, $4, $5, $6, NOW())
       ON CONFLICT (id_situs) DO UPDATE SET
         id_kategori_sebenarnya = EXCLUDED.id_kategori_sebenarnya,
         status_legalitas_sebenarnya = EXCLUDED.status_legalitas_sebenarnya,
         status_keamanan_sebenarnya = EXCLUDED.status_keamanan_sebenarnya,
         sumber_verifikasi = EXCLUDED.sumber_verifikasi,
         catatan = EXCLUDED.catatan,
         diverifikasi_pada = NOW()
       RETURNING diverifikasi_pada`,
      [idSitus, idKategori, statusLegalitas, statusKeamanan, sumberVerifikasi, catatan]
    );

    return Response.json({
      ok: true,
      id_situs: idSitus,
      label_gold: {
        kode_kategori: kodeKategori,
        status_legalitas: statusLegalitas,
        status_keamanan: statusKeamanan,
        sumber_verifikasi: sumberVerifikasi,
        catatan,
        diverifikasi_pada: saved.rows[0]?.diverifikasi_pada || new Date().toISOString(),
      },
    });
  } catch (err) {
    return Response.json(
      { error: err instanceof Error ? err.message : "Gagal menyimpan label Gold Standard" },
      { status: 500 }
    );
  }
}

export async function DELETE(req: NextRequest) {
  const statusDb = await cekKoneksiDb();
  if (!statusDb.terhubung) {
    return Response.json({ error: "PostgreSQL tidak terhubung." }, { status: 503 });
  }
  const idSitus = Number(req.nextUrl.searchParams.get("id_situs"));
  if (!Number.isInteger(idSitus) || idSitus <= 0) {
    return Response.json({ error: "id_situs tidak valid." }, { status: 400 });
  }
  const pool = ambilPool();
  await pool.query("DELETE FROM tabel_evaluasi_gold WHERE id_situs = $1", [idSitus]);
  return Response.json({ ok: true, id_situs: idSitus });
}
