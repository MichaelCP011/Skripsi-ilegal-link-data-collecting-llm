import { NextRequest } from "next/server";
import { crawlSitusLangsung, normalisasiInputUrl } from "@/lib/crawler";
import { klasifikasiSatuSitusGemini } from "@/lib/gemini";
import { klasifikasiSatuSitusLokal, MODEL_LOKAL_TERSEDIA } from "@/lib/model-lokal";
import {
  simpanAnalisisLlmKeWarehouse,
  simpanCrawlKeWarehouse,
} from "@/lib/warehouse-write";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

function jeda(ms: number) {
  return new Promise((r) => setTimeout(r, ms));
}

export async function POST(req: NextRequest) {
  let rawUrl = "";
  let modelDipilih = "m6-gemini-3.1-flash-lite";
  let tanpaMetadata = false;
  try {
    const body = (await req.json()) as {
      url?: string;
      model?: string;
      tanpaMetadata?: boolean;
    };
    rawUrl = String(body?.url || "").trim();
    if (body?.model) modelDipilih = String(body.model).trim();
    tanpaMetadata = Boolean(body?.tanpaMetadata);
    normalisasiInputUrl(rawUrl);
  } catch (err) {
    return Response.json(
      {
        error: err instanceof Error ? err.message : "Format URL tidak valid.",
      },
      { status: 400 }
    );
  }

  const encoder = new TextEncoder();

  const stream = new ReadableStream({
    async start(controller) {
      const kirim = (tahap: string, data: Record<string, unknown> = {}) => {
        const baris = JSON.stringify({
          tahap,
          waktu: new Date().toISOString(),
          ...data,
        });
        controller.enqueue(encoder.encode(baris + "\n"));
      };

      try {
        // TAHAP 1: CRAWLING & PASSIVE SCANNING (ASLI)
        kirim("crawl_mulai", {
          url_input: rawUrl,
          pesan: "Membuka halaman target, mengecek DNS/IP, sertifikat SSL/TLS, dan mengekstrak HTML...",
        });
        const hasilCrawl = await crawlSitusLangsung(rawUrl);
        kirim("crawl_selesai", {
          crawl: {
            ...hasilCrawl,
            teks_pratinjau: hasilCrawl.teks_bersih.slice(0, 750),
          },
        });

        // Jeda visual singkat agar transisi antar tahapan terbaca jelas oleh pengguna
        await jeda(450);

        // TAHAP 2: DATA WAREHOUSE STORAGE (ASLI KE POSTGRESQL)
        kirim("storage_mulai", {
          pesan: "Menjalankan ETL (normalisasi URL, deteksi bahasa, hash SHA-256) dan menyimpan ke PostgreSQL...",
        });
        const infoSimpan = await simpanCrawlKeWarehouse(hasilCrawl);
        kirim("storage_selesai", {
          storage: infoSimpan,
        });

        await jeda(450);

        // TAHAP 3: RINGKASAN HASIL DATA COLLECTING SIAP MODELLING
        kirim("collecting_siap", {
          ringkasan_collecting: {
            domain: hasilCrawl.domain,
            url_akhir: hasilCrawl.url_akhir,
            status_crawl: hasilCrawl.status_crawl,
            status_http: hasilCrawl.status_http,
            ip_address: hasilCrawl.ip_address,
            ssl_valid: hasilCrawl.ssl_valid,
            ssl_issuer: hasilCrawl.ssl_issuer,
            bahasa: hasilCrawl.bahasa,
            jumlah_kata: hasilCrawl.jumlah_kata,
            jumlah_tautan_keluar: hasilCrawl.tautan_keluar.length,
            jumlah_redirect: hasilCrawl.rantai_redirect.length,
            hash_konten: hasilCrawl.hash_konten,
            judul: hasilCrawl.judul,
            deskripsi_meta: hasilCrawl.deskripsi_meta,
            teks_pratinjau: hasilCrawl.teks_bersih.slice(0, 600),
          },
        });

        await jeda(450);

        // TAHAP 4: PEMODELAN KATEGORISASI (M1-M5 LOKAL ATAU M6 CLOUD GEMINI API)
        const pakaiLokal = MODEL_LOKAL_TERSEDIA.has(modelDipilih);
        kirim("llm_mulai", {
          model: modelDipilih,
          tanpa_metadata: tanpaMetadata,
          pesan: pakaiLokal
            ? `Menjalankan model lokal terlatih (${modelDipilih}) pada teks situs web...`
            : tanpaMetadata
              ? `Mengirim teks konten saja (tanpa metadata) ke ${modelDipilih}...`
              : `Mengirim teks seragam situs ke ${modelDipilih} untuk kategorisasi JSON 2 kelas...`,
        });
        const hasilModel = pakaiLokal
          ? await klasifikasiSatuSitusLokal(hasilCrawl, {
              model: modelDipilih,
              sertakanMetadata: !tanpaMetadata,
            })
          : await klasifikasiSatuSitusGemini(hasilCrawl, {
              model: modelDipilih,
              sertakanMetadata: !tanpaMetadata,
            });

        // TAHAP 5: SIMPAN HASIL KATEGORISASI KEMBALI KE DATA WAREHOUSE
        let infoSimpanLlm = {
          tersimpan_db: false,
          id_analisis: null as number | null,
          catatan: "Tidak disimpan karena koneksi PostgreSQL lokal tidak aktif.",
        };
        if (infoSimpan.tersimpan_db && infoSimpan.id_situs !== null) {
          infoSimpanLlm = await simpanAnalisisLlmKeWarehouse({
            id_situs: infoSimpan.id_situs,
            id_konten: infoSimpan.id_konten,
            nama_model: hasilModel.nama_model,
            versi_prompt: tanpaMetadata ? "v5_web_6metode_teks" : "v5_web_6metode",
            hasil: hasilModel.hasil,
            latensi_ms: hasilModel.latensi_ms,
            token_input: hasilModel.token_input,
            token_output: hasilModel.token_output,
          });
        }

        kirim("llm_selesai", {
          llm: hasilModel,
          simpan_llm: infoSimpanLlm,
        });

        kirim("selesai", {
          pesan: "Seluruh alur selesai dieksekusi secara langsung.",
        });
      } catch (err) {
        kirim("error", {
          pesan: err instanceof Error ? err.message : "Terjadi kesalahan saat memproses URL.",
        });
      } finally {
        controller.close();
      }
    },
  });

  return new Response(stream, {
    headers: {
      "Content-Type": "application/x-ndjson; charset=utf-8",
      "Cache-Control": "no-cache, no-transform",
    },
  });
}
