import crypto from "node:crypto";
import dns from "node:dns/promises";
import net from "node:net";
import tls from "node:tls";
import * as cheerio from "cheerio";

export interface HasilCrawlLangsung {
  url_awal: string;
  url_akhir: string;
  url_kanonikal: string;
  domain: string;
  tld: string;
  ip_address: string | null;
  ssl_valid: boolean | null;
  ssl_issuer: string | null;
  ssl_kadaluarsa: string | null;
  server_header: string | null;
  adalah_shortener: boolean;
  status_http: number | null;
  rantai_redirect: string[];
  judul: string;
  deskripsi_meta: string;
  teks_bersih: string;
  tautan_keluar: string[];
  bahasa: string;
  jumlah_kata: number;
  panjang_karakter: number;
  hash_konten: string;
  waktu_respon_ms: number;
  status_crawl: "sukses" | "error_http" | "error_jaringan" | "timeout" | "bukan_html" | "kosong";
  pesan_error: string | null;
  waktu_crawl: string;
}

const DOMAIN_SHORTENER = new Set([
  "bit.ly",
  "tinyurl.com",
  "s.id",
  "t.co",
  "linktr.ee",
  "heylink.me",
  "cutt.ly",
  "rb.gy",
  "rebrand.ly",
  "shorturl.at",
  "is.gd",
  "tiny.cc",
  "lnkd.in",
  "taplink.cc",
  "bio.link",
]);

const TLD_MAJEMUK = new Set([
  "co.id",
  "go.id",
  "ac.id",
  "or.id",
  "sch.id",
  "my.id",
  "web.id",
  "biz.id",
  "desa.id",
  "co.uk",
  "com.au",
  "com.sg",
  "com.my",
  "com.cn",
  "com.br",
  "co.jp",
  "co.kr",
]);

const KATA_ID = new Set([
  "yang", "dan", "untuk", "dengan", "dari", "ini", "tidak", "pada", "dalam",
  "atau", "juga", "adalah", "bisa", "daftar", "login", "situs", "resmi",
  "pinjaman", "slot", "gacor", "terbaru", "gratis", "berita", "indonesia",
]);

const KATA_EN = new Set([
  "the", "and", "for", "with", "from", "this", "that", "your", "have",
  "are", "not", "you", "all", "can", "more", "about", "home", "privacy",
  "terms", "policy", "login", "sign", "free", "online",
]);

function apakahIpPrivat(ip: string): boolean {
  if (net.isIPv4(ip)) {
    const p = ip.split(".").map(Number);
    if (p[0] === 10) return true;
    if (p[0] === 127) return true;
    if (p[0] === 0) return true;
    if (p[0] === 169 && p[1] === 254) return true;
    if (p[0] === 172 && p[1] >= 16 && p[1] <= 31) return true;
    if (p[0] === 192 && p[1] === 168) return true;
    if (p[0] === 100 && p[1] >= 64 && p[1] <= 127) return true;
    return false;
  }
  const low = ip.toLowerCase();
  return low === "::1" || low.startsWith("fc") || low.startsWith("fd") || low.startsWith("fe80:");
}

export function normalisasiInputUrl(input: string): string {
  const bersih = input.trim();
  if (!bersih) throw new Error("URL tidak boleh kosong.");
  const denganSkema = /^https?:\/\//i.test(bersih) ? bersih : `https://${bersih}`;
  let parsed: URL;
  try {
    parsed = new URL(denganSkema);
  } catch {
    throw new Error("Format URL tidak valid. Contoh: https://www.kompas.com");
  }
  if (!["http:", "https:"].includes(parsed.protocol)) {
    throw new Error("Hanya protokol http:// dan https:// yang diperbolehkan.");
  }
  const host = parsed.hostname.toLowerCase();
  if (
    host === "localhost" ||
    host.endsWith(".local") ||
    host.endsWith(".internal") ||
    (net.isIP(host) && apakahIpPrivat(host))
  ) {
    throw new Error("Alamat lokal/privat tidak diizinkan demi keamanan jaringan.");
  }
  if (!net.isIP(host)) {
    const validHost = /^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/i;
    if (!validHost.test(host)) {
      throw new Error("Format nama domain tidak valid. Contoh: https://www.kompas.com");
    }
  }
  return parsed.toString();
}

export function ekstrakTld(hostname: string): string {
  const bersih = hostname.toLowerCase().replace(/^www\./, "");
  const parts = bersih.split(".").filter(Boolean);
  if (parts.length < 2) return bersih;
  const duaAkhir = parts.slice(-2).join(".");
  if (TLD_MAJEMUK.has(duaAkhir)) return duaAkhir;
  return parts[parts.length - 1];
}

export function normalisasiUrlKanonikal(urlStr: string): string {
  try {
    const u = new URL(urlStr);
    u.hash = "";
    const hapus = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid", "ref"];
    for (const k of hapus) u.searchParams.delete(k);
    u.hostname = u.hostname.toLowerCase();
    let hasil = u.toString();
    if (hasil.endsWith("/") && u.pathname === "/") {
      hasil = hasil.slice(0, -1);
    }
    return hasil;
  } catch {
    return urlStr;
  }
}

function deteksiBahasaRingan(teks: string): string {
  const kata = teks.toLowerCase().match(/[a-z]{2,}/g) || [];
  if (kata.length < 8) return "unknown";
  let skorId = 0;
  let skorEn = 0;
  for (const w of kata.slice(0, 300)) {
    if (KATA_ID.has(w)) skorId++;
    if (KATA_EN.has(w)) skorEn++;
  }
  if (skorId === 0 && skorEn === 0) return "other";
  return skorId >= skorEn ? "id" : "en";
}

function cekSertifikatTls(
  hostname: string,
  port = 443
): Promise<{ valid: boolean | null; issuer: string | null; kadaluarsa: string | null }> {
  return new Promise((resolve) => {
    const socket = tls.connect(
      {
        host: hostname,
        port,
        servername: hostname,
        rejectUnauthorized: false,
        timeout: 4500,
      },
      () => {
        try {
          const cert = socket.getPeerCertificate();
          const authorized = socket.authorized;
          let issuer: string | null = null;
          if (cert && cert.issuer) {
            const rawIssuer = cert.issuer.O || cert.issuer.CN;
            issuer = Array.isArray(rawIssuer) ? rawIssuer.join(", ") : rawIssuer || null;
          }
          let kadaluarsa: string | null = null;
          if (cert && cert.valid_to) {
            const d = new Date(cert.valid_to);
            if (!Number.isNaN(d.getTime())) kadaluarsa = d.toISOString();
          }
          socket.end();
          resolve({ valid: Boolean(authorized), issuer, kadaluarsa });
        } catch {
          socket.destroy();
          resolve({ valid: null, issuer: null, kadaluarsa: null });
        }
      }
    );
    socket.on("timeout", () => {
      socket.destroy();
      resolve({ valid: null, issuer: null, kadaluarsa: null });
    });
    socket.on("error", () => {
      socket.destroy();
      resolve({ valid: null, issuer: null, kadaluarsa: null });
    });
  });
}

export async function crawlSitusLangsung(rawUrl: string): Promise<HasilCrawlLangsung> {
  const urlAwal = normalisasiInputUrl(rawUrl);
  const waktuMulai = Date.now();
  const waktuCrawl = new Date().toISOString();

  const hostAwal = new URL(urlAwal).hostname.toLowerCase().replace(/^www\./, "");
  let adalahShortener = DOMAIN_SHORTENER.has(hostAwal);

  const rantaiRedirect: string[] = [];
  let urlSaatIni = urlAwal;
  let statusHttp: number | null = null;
  let serverHeader: string | null = null;
  let contentType = "";
  let html = "";
  let statusCrawl: HasilCrawlLangsung["status_crawl"] = "sukses";
  let pesanError: string | null = null;

  try {
    for (let hop = 0; hop < 6; hop++) {
      const u = new URL(urlSaatIni);
      const h = u.hostname.toLowerCase();
      if (DOMAIN_SHORTENER.has(h.replace(/^www\./, ""))) {
        adalahShortener = true;
      }

      // Cek DNS anti-SSRF setiap hop redirect
      const dnsRes = await dns.lookup(h);
      if (apakahIpPrivat(dnsRes.address)) {
        throw new Error("Redirect mengarah ke alamat IP privat (diblokir demi keamanan).");
      }

      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 12_000);
      let resp: Response;
      try {
        resp = await fetch(urlSaatIni, {
          method: "GET",
          redirect: "manual",
          signal: controller.signal,
          headers: {
            "User-Agent":
              "Mozilla/5.0 (compatible; SkripsiResearchCrawler/1.0; +https://github.com/MichaelCP011)",
            Accept: "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
            "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
          },
        });
      } finally {
        clearTimeout(timer);
      }

      statusHttp = resp.status;
      serverHeader = resp.headers.get("server");

      if (resp.status >= 300 && resp.status < 400) {
        const loc = resp.headers.get("location");
        if (loc) {
          const berikutnya = new URL(loc, urlSaatIni).toString();
          rantaiRedirect.push(berikutnya);
          urlSaatIni = berikutnya;
          continue;
        }
      }

      contentType = (resp.headers.get("content-type") || "").toLowerCase();
      if (resp.status >= 400) {
        statusCrawl = "error_http";
        pesanError = `HTTP ${resp.status}`;
        // Tetap coba baca isi HTML singkat jika ada pesan error informatif
      }

      if (contentType && !contentType.includes("html") && !contentType.includes("text") && !contentType.includes("xml")) {
        statusCrawl = "bukan_html";
        pesanError = `Tipe konten bukan HTML (${contentType.split(";")[0]})`;
        break;
      }

      // Baca maksimal 600 KB body secara aman
      const reader = resp.body?.getReader();
      if (reader) {
        const chunks: Uint8Array[] = [];
        let totalBytes = 0;
        const batasBytes = 600 * 1024;
        while (totalBytes < batasBytes) {
          const { done, value } = await reader.read();
          if (done) break;
          if (value) {
            chunks.push(value);
            totalBytes += value.byteLength;
          }
        }
        try {
          await reader.cancel();
        } catch {
          // ignore
        }
        html = Buffer.concat(chunks).toString("utf-8");
      }
      break;
    }
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    if (msg.toLowerCase().includes("abort") || msg.toLowerCase().includes("timeout")) {
      statusCrawl = "timeout";
      pesanError = "Koneksi melebihi batas waktu 12 detik.";
    } else {
      statusCrawl = "error_jaringan";
      pesanError = msg.slice(0, 220);
    }
  }

  const parsedAkhir = new URL(urlSaatIni);
  const domainAkhir = parsedAkhir.hostname.toLowerCase().replace(/^www\./, "");
  const tld = ekstrakTld(domainAkhir);
  const urlKanonikal = normalisasiUrlKanonikal(urlSaatIni);

  // Passive scanning paralel: DNS IP + TLS SSL certificate
  let ipAddress: string | null = null;
  try {
    const res = await dns.lookup(parsedAkhir.hostname);
    ipAddress = res.address;
  } catch {
    ipAddress = null;
  }

  let sslValid: boolean | null = null;
  let sslIssuer: string | null = null;
  let sslKadaluarsa: string | null = null;
  if (parsedAkhir.protocol === "https:") {
    const port = parsedAkhir.port ? Number(parsedAkhir.port) : 443;
    const tlsInfo = await cekSertifikatTls(parsedAkhir.hostname, port);
    sslValid = tlsInfo.valid;
    sslIssuer = tlsInfo.issuer;
    sslKadaluarsa = tlsInfo.kadaluarsa;
  } else {
    sslValid = false;
  }

  // Ekstraksi konten HTML (tanpa eksekusi JavaScript)
  let judul = "";
  let deskripsiMeta = "";
  let teksBersih = "";
  const tautanSet = new Set<string>();

  if (html) {
    const $ = cheerio.load(html);
    judul = $("title").first().text().replace(/\s+/g, " ").trim().slice(0, 300);
    deskripsiMeta = (
      $('meta[name="description"]').attr("content") ||
      $('meta[property="og:description"]').attr("content") ||
      ""
    )
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 500);

    $("a[href]").each((_, el) => {
      if (tautanSet.size >= 40) return;
      const href = $(el).attr("href");
      if (!href || href.startsWith("#") || href.startsWith("javascript:") || href.startsWith("mailto:")) return;
      try {
        const abs = new URL(href, urlSaatIni);
        if (["http:", "https:"].includes(abs.protocol)) {
          const domLink = abs.hostname.toLowerCase().replace(/^www\./, "");
          if (domLink !== domainAkhir) {
            tautanSet.add(abs.toString());
          }
        }
      } catch {
        // ignore invalid href
      }
    });

    $("script, style, noscript, svg, iframe, template").remove();
    teksBersih = $("body")
      .text()
      .replace(/\u0000/g, "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 15_000);
  }

  if (statusCrawl === "sukses" && !judul && teksBersih.length < 15) {
    statusCrawl = "kosong";
  }

  const jumlahKata = teksBersih ? teksBersih.split(/\s+/).filter(Boolean).length : 0;
  const panjangKarakter = teksBersih.length;
  const bahasa = deteksiBahasaRingan(`${judul} ${deskripsiMeta} ${teksBersih}`);
  const hashKonten = crypto
    .createHash("sha256")
    .update(`${judul}\n${deskripsiMeta}\n${teksBersih}`)
    .digest("hex");

  return {
    url_awal: urlAwal,
    url_akhir: urlSaatIni,
    url_kanonikal: urlKanonikal,
    domain: domainAkhir,
    tld,
    ip_address: ipAddress,
    ssl_valid: sslValid,
    ssl_issuer: sslIssuer,
    ssl_kadaluarsa: sslKadaluarsa,
    server_header: serverHeader,
    adalah_shortener: adalahShortener,
    status_http: statusHttp,
    rantai_redirect: rantaiRedirect,
    judul,
    deskripsi_meta: deskripsiMeta,
    teks_bersih: teksBersih,
    tautan_keluar: Array.from(tautanSet),
    bahasa,
    jumlah_kata: jumlahKata,
    panjang_karakter: panjangKarakter,
    hash_konten: hashKonten,
    waktu_respon_ms: Date.now() - waktuMulai,
    status_crawl: statusCrawl,
    pesan_error: pesanError,
    waktu_crawl: waktuCrawl,
  };
}
