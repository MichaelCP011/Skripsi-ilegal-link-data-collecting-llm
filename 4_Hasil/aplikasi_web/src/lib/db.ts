import { Pool } from "pg";
import { ambilKonfigDb } from "./env";

declare global {
  // eslint-disable-next-line no-var
  var __skripsiPgPool: Pool | undefined;
}

export function ambilPool(): Pool {
  if (!globalThis.__skripsiPgPool) {
    const cfg = ambilKonfigDb();
    globalThis.__skripsiPgPool = new Pool({
      ...cfg,
      max: 8,
      idleTimeoutMillis: 30_000,
      connectionTimeoutMillis: 3_500,
    });
  }
  return globalThis.__skripsiPgPool;
}

export async function cekKoneksiDb(): Promise<{ terhubung: boolean; pesan: string }> {
  try {
    const pool = ambilPool();
    const res = await pool.query("SELECT current_database() AS db, NOW() AS waktu");
    return {
      terhubung: true,
      pesan: `Terhubung ke PostgreSQL (${res.rows[0].db})`,
    };
  } catch (err) {
    return {
      terhubung: false,
      pesan: err instanceof Error ? err.message : "Koneksi database tidak tersedia",
    };
  }
}
