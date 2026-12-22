import fs from "node:fs";
import path from "node:path";

let sudahDimuat = false;

function parseEnvFile(filePath: string): void {
  if (!fs.existsSync(filePath)) return;
  const raw = fs.readFileSync(filePath, "utf-8");
  for (const line of raw.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const eqIdx = trimmed.indexOf("=");
    if (eqIdx === -1) continue;
    const key = trimmed.slice(0, eqIdx).trim();
    let val = trimmed.slice(eqIdx + 1).trim();
    if (
      (val.startsWith('"') && val.endsWith('"')) ||
      (val.startsWith("'") && val.endsWith("'"))
    ) {
      val = val.slice(1, -1);
    }
    if (!process.env[key]) {
      process.env[key] = val;
    }
  }
}

/**
 * Membaca variabel lingkungan dari D:\SKRIPSI\.env secara otomatis saat dijalankan lokal,
 * sambil tetap menghormati environment variables dari Netlify/Cloud jika sudah disetel.
 */
export function muatEnvProyek(): void {
  if (sudahDimuat) return;
  sudahDimuat = true;
  const cwd = process.cwd();
  const kandidat = [
    path.join(cwd, ".env.local"),
    path.join(cwd, ".env"),
    path.resolve(cwd, "..", "..", ".env"),
  ];
  for (const p of kandidat) {
    parseEnvFile(p);
  }
}

export function ambilKonfigDb() {
  muatEnvProyek();
  if (process.env.DATABASE_URL) {
    return { connectionString: process.env.DATABASE_URL };
  }
  return {
    host: process.env.DB_HOST || "127.0.0.1",
    port: Number(process.env.DB_PORT || "5433"),
    database: process.env.DB_NAME || "skripsi_warehouse",
    user: process.env.DB_USER || "skripsi_admin",
    password: process.env.DB_PASSWORD || "skripsi_rahasia_2026",
  };
}

export function ambilKonfigGemini() {
  muatEnvProyek();
  return {
    apiKey: (process.env.GEMINI_API_KEY || "").trim(),
    model: (process.env.GEMINI_MODEL || "gemini-3.5-flash-lite").trim(),
  };
}

/**
 * Mengambil kunci API layanan verifikasi independen (VirusTotal & urlscan.io).
 * Jika kunci belum terbaca di memori, fungsi membaca ulang file `.env` proyek
 * agar pengguna tidak perlu me-restart server Next.js setelah menambahkan API key.
 */
export function ambilKonfigVerifikasi() {
  muatEnvProyek();
  if (!process.env.VIRUSTOTAL_API_KEY || !process.env.URLSCAN_API_KEY) {
    const cwd = process.cwd();
    const kandidat = [
      path.join(cwd, ".env.local"),
      path.join(cwd, ".env"),
      path.resolve(cwd, "..", "..", ".env"),
    ];
    for (const p of kandidat) {
      parseEnvFile(p);
    }
  }
  return {
    virusTotalApiKey: (process.env.VIRUSTOTAL_API_KEY || "").trim(),
    urlscanApiKey: (process.env.URLSCAN_API_KEY || "").trim(),
  };
}
