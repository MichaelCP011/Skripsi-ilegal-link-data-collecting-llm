import fs from "node:fs";
import path from "node:path";
import { NextRequest } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/**
 * Menyajikan file PNG screenshot Gold Standard secara dinamis dari disk.
 * Wajib memakai API route karena Next.js mode produksi (`next start`) hanya
 * mengindeks file di `public/` yang sudah ada saat `next build` dijalankan.
 */
export async function GET(req: NextRequest) {
  const idRaw = (req.nextUrl.searchParams.get("id") || "").trim();
  if (!/^\d+$/.test(idRaw)) {
    return new Response("Invalid id", { status: 400 });
  }

  const filePath = path.join(process.cwd(), "public", "gold_screenshots", `situs_${idRaw}.png`);
  if (!fs.existsSync(filePath)) {
    return new Response("Not found", { status: 404 });
  }

  const buf = fs.readFileSync(filePath);
  return new Response(buf, {
    status: 200,
    headers: {
      "Content-Type": "image/png",
      "Cache-Control": "no-store, max-age=0",
    },
  });
}
