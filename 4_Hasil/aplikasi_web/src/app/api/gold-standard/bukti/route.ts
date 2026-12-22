import fs from "node:fs";
import path from "node:path";
import { NextRequest } from "next/server";
import { ambilPool, cekKoneksiDb } from "@/lib/db";
import { ambilKonfigVerifikasi } from "@/lib/env";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const HEADERS_UMUM = {
  "User-Agent": "Skripsi-ITPLN-ThreatIntel-Verifier/1.0 (Academic Research)",
  Accept: "application/json",
};

async function terjemahkanLiteralId(teks: string): Promise<string> {
  const bersih = (teks || "").trim();
  if (!bersih) return "";
  const potong = bersih.slice(0, 2200);
  try {
    const url = new URL("https://translate.googleapis.com/translate_a/single");
    url.searchParams.set("client", "gtx");
    url.searchParams.set("sl", "auto");
    url.searchParams.set("tl", "id");
    url.searchParams.set("dt", "t");
    url.searchParams.set("q", potong);

    const resp = await fetch(url.toString(), {
      headers: HEADERS_UMUM,
      signal: AbortSignal.timeout(12_000),
    });
    if (!resp.ok) return "";
    const json = (await resp.json()) as unknown;
    if (Array.isArray(json) && Array.isArray(json[0])) {
      return (json[0] as unknown[])
        .map((seg) => (Array.isArray(seg) && typeof seg[0] === "string" ? seg[0] : ""))
        .join("")
        .trim();
    }
  } catch {
    // ignore transient translate errors
  }
  return "";
}

async function cariScreenshotUrlscan(
  idSitus: number,
  domain: string,
  urlKanonikal: string,
  urlscanApiKey: string
) {
  const hasil = {
    screenshot_path: "",
    urlscan_uuid: "",
    urlscan_malicious: null as boolean | null,
    urlscan_skor: null as number | null,
    urlscan_ringkasan: "",
  };
  const dom = (domain || "").trim().toLowerCase();
  if (!dom) return hasil;

  const headers: Record<string, string> = { ...HEADERS_UMUM };
  if (urlscanApiKey) headers["API-Key"] = urlscanApiKey;

  let uuid = "";
  let entry: Record<string, unknown> | null = null;

  try {
    const searchUrl = `https://urlscan.io/api/v1/search/?q=${encodeURIComponent(`domain:${dom}`)}&size=5`;
    const r = await fetch(searchUrl, { headers, signal: AbortSignal.timeout(12_000) });
    if (r.ok) {
      const data = (await r.json()) as { results?: Record<string, unknown>[] };
      const first = (data.results || []).find((it) => {
        const task = it.task as Record<string, unknown> | undefined;
        return Boolean(task?.uuid || it._id);
      });
      if (first) {
        const task = first.task as Record<string, unknown> | undefined;
        uuid = String(task?.uuid || first._id || "");
        entry = first;
      }
    }
  } catch {
    // ignore
  }

  // Jika belum ada di arsip dan user memiliki URLSCAN_API_KEY, ajukan scan remote unlisted
  if (!uuid && urlscanApiKey && urlKanonikal) {
    try {
      const sub = await fetch("https://urlscan.io/api/v1/scan/", {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({ url: urlKanonikal, visibility: "unlisted" }),
        signal: AbortSignal.timeout(12_000),
      });
      if (sub.ok) {
        const sJson = (await sub.json()) as { uuid?: string };
        if (sJson.uuid) {
          uuid = sJson.uuid;
          await new Promise((res) => setTimeout(res, 15_000));
          const rRes = await fetch(`https://urlscan.io/api/v1/result/${uuid}/`, {
            headers,
            signal: AbortSignal.timeout(12_000),
          });
          if (rRes.ok) {
            entry = (await rRes.json()) as Record<string, unknown>;
          }
        }
      }
    } catch {
      // ignore
    }
  }

  const dirOut = path.join(process.cwd(), "public", "gold_screenshots");
  const simpanJikaPng = (buf: Buffer): boolean => {
    const isPng =
      buf.length > 3072 &&
      buf[0] === 0x89 &&
      buf[1] === 0x50 &&
      buf[2] === 0x4e &&
      buf[3] === 0x47;
    if (!isPng) return false;
    fs.mkdirSync(dirOut, { recursive: true });
    fs.writeFileSync(path.join(dirOut, `situs_${idSitus}.png`), buf);
    hasil.screenshot_path = `/gold_screenshots/situs_${idSitus}.png`;
    return true;
  };

  if (uuid) {
    hasil.urlscan_uuid = uuid;
    if (entry) {
      const verdicts = entry.verdicts as Record<string, unknown> | undefined;
      const overall = verdicts?.overall as Record<string, unknown> | undefined;
      if (overall && typeof overall.score === "number") {
        hasil.urlscan_skor = overall.score;
        hasil.urlscan_malicious = Boolean(overall.malicious);
      }
      const page = entry.page as Record<string, unknown> | undefined;
      const parts: string[] = [];
      if (page?.status) parts.push(`HTTP ${page.status}`);
      if (page?.country) parts.push(`Negara ${page.country}`);
      if (page?.server) parts.push(String(page.server));
      hasil.urlscan_ringkasan = parts.join(" · ").slice(0, 250);
    }

    try {
      const imgResp = await fetch(`https://urlscan.io/screenshots/${uuid}.png`, {
        headers: HEADERS_UMUM,
        signal: AbortSignal.timeout(16_000),
      });
      if (imgResp.ok) {
        simpanJikaPng(Buffer.from(await imgResp.arrayBuffer()));
      }
    } catch {
      // fallback ke thum.io di bawah
    }
  }

  // Fallback remote cloud screenshot (thum.io) tanpa API key — 0% risiko ke host lokal
  if (!hasil.screenshot_path && urlKanonikal) {
    try {
      const thumResp = await fetch(
        `https://image.thum.io/get/width/1200/crop/800/noanimate/${urlKanonikal}`,
        {
          headers: { "User-Agent": "Mozilla/5.0" },
          signal: AbortSignal.timeout(22_000),
        }
      );
      if (thumResp.ok && simpanJikaPng(Buffer.from(await thumResp.arrayBuffer()))) {
        if (!hasil.urlscan_ringkasan) {
          hasil.urlscan_ringkasan = "Render visual cloud (thum.io remote)";
        }
      }
    } catch {
      // ignore
    }
  }

  return hasil;
}

async function cekVirusTotal(urlKanonikal: string, domain: string, vtApiKey: string) {
  if (!vtApiKey) return null;
  const headers = { "x-apikey": vtApiKey, Accept: "application/json" };

  const ekstrak = (attr: Record<string, unknown>, sumber: string) => {
    const stats = (attr.last_analysis_stats as Record<string, number> | undefined) || {};
    const results = (attr.last_analysis_results as Record<string, Record<string, unknown>> | undefined) || {};
    const categories = (attr.categories as Record<string, string> | undefined) || {};

    const label: string[] = [];
    const seen = new Set<string>();
    for (const val of Object.values(results)) {
      const cat = String(val?.category || "").toLowerCase();
      const resTxt = String(val?.result || "").trim();
      if (
        (cat === "malicious" || cat === "suspicious") &&
        resTxt &&
        resTxt.toLowerCase() !== "clean" &&
        resTxt.toLowerCase() !== "unrated"
      ) {
        const k = resTxt.toLowerCase();
        if (!seen.has(k)) {
          seen.add(k);
          label.push(resTxt);
        }
      }
    }
    for (const vCat of Object.values(categories)) {
      const s = String(vCat || "").trim();
      if (s && !seen.has(s.toLowerCase())) {
        seen.add(s.toLowerCase());
        label.push(s);
      }
    }

    return {
      vt_malicious: Number(stats.malicious || 0),
      vt_suspicious: Number(stats.suspicious || 0),
      vt_harmless: Number(stats.harmless || 0),
      vt_undetected: Number(stats.undetected || 0),
      vt_kategori: label.slice(0, 8),
      vt_sumber: sumber,
    };
  };

  if (urlKanonikal) {
    const urlId = Buffer.from(urlKanonikal, "utf-8").toString("base64url");
    try {
      const r = await fetch(`https://www.virustotal.com/api/v3/urls/${urlId}`, {
        headers,
        signal: AbortSignal.timeout(15_000),
      });
      if (r.ok) {
        const json = (await r.json()) as { data?: { attributes?: Record<string, unknown> } };
        const attr = json.data?.attributes;
        if (attr?.last_analysis_stats) {
          return ekstrak(attr, "vt_url");
        }
      }
    } catch {
      // fallback to domain
    }
  }

  if (domain) {
    try {
      const rDom = await fetch(
        `https://www.virustotal.com/api/v3/domains/${encodeURIComponent(domain.trim().toLowerCase())}`,
        { headers, signal: AbortSignal.timeout(15_000) }
      );
      if (rDom.ok) {
        const json = (await rDom.json()) as { data?: { attributes?: Record<string, unknown> } };
        const attr = json.data?.attributes;
        if (attr?.last_analysis_stats) {
          return ekstrak(attr, "vt_domain");
        }
      }
    } catch {
      // ignore
    }
  }
  return null;
}

export async function POST(req: NextRequest) {
  const statusDb = await cekKoneksiDb();
  if (!statusDb.terhubung) {
    return Response.json({ error: "PostgreSQL belum terhubung." }, { status: 503 });
  }

  try {
    const body = (await req.json()) as { id_situs?: number; aksi?: "terjemah" | "cek_eksternal" | "semua" };
    const idSitus = Number(body.id_situs);
    const aksi = body.aksi || "semua";
    if (!Number.isInteger(idSitus) || idSitus <= 0) {
      return Response.json({ error: "id_situs tidak valid." }, { status: 400 });
    }

    const pool = ambilPool();
    await pool.query(`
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

    const situsRes = await pool.query<{
      domain: string;
      url_kanonikal: string;
      judul: string | null;
      teks_bersih: string | null;
    }>(
      `SELECT
         s.domain,
         s.url_kanonikal,
         k.judul,
         LEFT(COALESCE(k.teks_bersih, ''), 2200) AS teks_bersih
       FROM dim_situs s
       LEFT JOIN LATERAL (
         SELECT id_konten FROM fakta_crawl_situs
         WHERE id_situs = s.id_situs
         ORDER BY CASE WHEN status_crawl = 'sukses' THEN 0 ELSE 1 END, waktu_crawl DESC
         LIMIT 1
       ) fc ON TRUE
       LEFT JOIN dim_konten k ON fc.id_konten = k.id_konten
       WHERE s.id_situs = $1`,
      [idSitus]
    );

    if (situsRes.rows.length === 0) {
      return Response.json({ error: "Situs tidak ditemukan." }, { status: 404 });
    }

    const s = situsRes.rows[0];
    const konfig = ambilKonfigVerifikasi();

    let judulTr = "";
    let teksTr = "";
    if (aksi === "terjemah" || aksi === "semua") {
      [judulTr, teksTr] = await Promise.all([
        s.judul ? terjemahkanLiteralId(s.judul) : Promise.resolve(""),
        s.teks_bersih ? terjemahkanLiteralId(s.teks_bersih) : Promise.resolve(""),
      ]);
    }

    let ssData: Awaited<ReturnType<typeof cariScreenshotUrlscan>> | null = null;
    let vtData: Awaited<ReturnType<typeof cekVirusTotal>> = null;
    let vtDicoba = false;

    if (aksi === "cek_eksternal" || aksi === "semua") {
      vtDicoba = Boolean(konfig.virusTotalApiKey);
      [ssData, vtData] = await Promise.all([
        cariScreenshotUrlscan(idSitus, s.domain, s.url_kanonikal, konfig.urlscanApiKey),
        konfig.virusTotalApiKey
          ? cekVirusTotal(s.url_kanonikal, s.domain, konfig.virusTotalApiKey)
          : Promise.resolve(null),
      ]);
    }

    const saved = await pool.query(
      `INSERT INTO bukti_verifikasi_gold (
         id_situs, screenshot_path, urlscan_uuid, urlscan_malicious, urlscan_skor, urlscan_ringkasan,
         vt_malicious, vt_suspicious, vt_harmless, vt_undetected, vt_kategori, vt_sumber, vt_diperiksa_pada,
         judul_terjemahan_id, teks_terjemahan_id, diperbarui_pada
       )
       VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11::jsonb, $12, CASE WHEN $13 THEN NOW() ELSE NULL END, $14, $15, NOW())
       ON CONFLICT (id_situs) DO UPDATE SET
         screenshot_path     = CASE WHEN EXCLUDED.screenshot_path <> '' THEN EXCLUDED.screenshot_path ELSE bukti_verifikasi_gold.screenshot_path END,
         urlscan_uuid        = CASE WHEN EXCLUDED.urlscan_uuid <> '' THEN EXCLUDED.urlscan_uuid ELSE bukti_verifikasi_gold.urlscan_uuid END,
         urlscan_malicious   = COALESCE(EXCLUDED.urlscan_malicious, bukti_verifikasi_gold.urlscan_malicious),
         urlscan_skor        = COALESCE(EXCLUDED.urlscan_skor, bukti_verifikasi_gold.urlscan_skor),
         urlscan_ringkasan   = CASE WHEN EXCLUDED.urlscan_ringkasan <> '' THEN EXCLUDED.urlscan_ringkasan ELSE bukti_verifikasi_gold.urlscan_ringkasan END,
         vt_malicious        = COALESCE(EXCLUDED.vt_malicious, bukti_verifikasi_gold.vt_malicious),
         vt_suspicious       = COALESCE(EXCLUDED.vt_suspicious, bukti_verifikasi_gold.vt_suspicious),
         vt_harmless         = COALESCE(EXCLUDED.vt_harmless, bukti_verifikasi_gold.vt_harmless),
         vt_undetected       = COALESCE(EXCLUDED.vt_undetected, bukti_verifikasi_gold.vt_undetected),
         vt_kategori         = CASE WHEN jsonb_array_length(EXCLUDED.vt_kategori) > 0 THEN EXCLUDED.vt_kategori ELSE bukti_verifikasi_gold.vt_kategori END,
         vt_sumber           = CASE WHEN EXCLUDED.vt_sumber <> '' THEN EXCLUDED.vt_sumber ELSE bukti_verifikasi_gold.vt_sumber END,
         vt_diperiksa_pada   = COALESCE(EXCLUDED.vt_diperiksa_pada, bukti_verifikasi_gold.vt_diperiksa_pada),
         judul_terjemahan_id = CASE WHEN EXCLUDED.judul_terjemahan_id <> '' THEN EXCLUDED.judul_terjemahan_id ELSE bukti_verifikasi_gold.judul_terjemahan_id END,
         teks_terjemahan_id  = CASE WHEN EXCLUDED.teks_terjemahan_id <> '' THEN EXCLUDED.teks_terjemahan_id ELSE bukti_verifikasi_gold.teks_terjemahan_id END,
         diperbarui_pada     = NOW()
       RETURNING *`,
      [
        idSitus,
        ssData?.screenshot_path || "",
        ssData?.urlscan_uuid || "",
        ssData?.urlscan_malicious ?? null,
        ssData?.urlscan_skor ?? null,
        ssData?.urlscan_ringkasan || "",
        vtData?.vt_malicious ?? null,
        vtData?.vt_suspicious ?? null,
        vtData?.vt_harmless ?? null,
        vtData?.vt_undetected ?? null,
        JSON.stringify(vtData?.vt_kategori || []),
        vtData?.vt_sumber || "",
        vtDicoba,
        judulTr,
        teksTr,
      ]
    );

    const row = saved.rows[0];
    const absFile = path.join(process.cwd(), "public", "gold_screenshots", `situs_${idSitus}.png`);
    const ssDynamic = fs.existsSync(absFile) ? `/api/gold-standard/gambar?id=${idSitus}&t=${Date.now()}` : "";
    return Response.json({
      ok: true,
      vt_siap: Boolean(konfig.virusTotalApiKey),
      bukti: {
        screenshot_path: ssDynamic,
        urlscan_uuid: row.urlscan_uuid || "",
        urlscan_malicious: row.urlscan_malicious,
        urlscan_skor: row.urlscan_skor,
        urlscan_ringkasan: row.urlscan_ringkasan || "",
        vt_malicious: row.vt_malicious,
        vt_suspicious: row.vt_suspicious,
        vt_harmless: row.vt_harmless,
        vt_undetected: row.vt_undetected,
        vt_kategori: Array.isArray(row.vt_kategori) ? row.vt_kategori : [],
        vt_sumber: row.vt_sumber || "",
        vt_diperiksa_pada: row.vt_diperiksa_pada,
        judul_terjemahan_id: row.judul_terjemahan_id || "",
        teks_terjemahan_id: row.teks_terjemahan_id || "",
      },
    });
  } catch (err) {
    return Response.json(
      { error: err instanceof Error ? err.message : "Gagal memperkaya bukti situs." },
      { status: 500 }
    );
  }
}
