import { GoogleGenAI } from "@google/genai";
import type { HasilCrawlLangsung } from "./crawler";
import { ambilKonfigGemini } from "./env";
import type { HasilKlasifikasiLlm } from "./warehouse-write";

const INSTRUKSI_SISTEM = `
Anda adalah analis keamanan siber dan klasifikasi konten web untuk sistem Threat Intelligence Indonesia.
Tugas Anda menganalisis satu situs web yang diberikan lalu mengembalikan JSON terstruktur yang ketat.

Aturan klasifikasi penting:
1. Bedakan dengan teliti antara situs PELAKU ilegal vs situs BERITA/EDUKASI/PEMERINTAH yang hanya memberitakan topik ilegal (mis. berita Kompas/Antara tentang judi online atau halaman OJK tentang daftar pinjol ilegal adalah \`legal_aman\`, BUKAN \`judi_online\` atau \`pinjol_ilegal\`).
2. Bedakan pinjaman online resmi/berizin OJK (\`legal_aman\`) vs pinjaman online ilegal (\`pinjol_ilegal\`).
3. Jika konten halaman kosong/hanya halaman error/parkir/WAF tanpa informasi cukup untuk menentukan legalitas pasti, gunakan \`kode_kategori: "parkir_mati"\` dan \`status_legalitas: "tidak_pasti"\`, KECUALI domain tersebut sangat jelas merupakan situs resmi dikenal luas (mis. domain \`.go.id\` / \`.ac.id\` resmi yang terverifikasi SSL valid, tetap catat keterbatasan konten pada \`indikator_terdeteksi\` dan \`tingkat_keyakinan\`).
4. Semua \`ringkasan_analisis\` dan \`indikator_terdeteksi\` ditulis dalam Bahasa Indonesia yang ringkas, jelas, dan faktual.
`.trim();

const SKEMA_JSON_SATU_SITUS = {
  type: "object",
  properties: {
    kode_kategori: {
      type: "string",
      enum: [
        "judi_online",
        "pinjol_ilegal",
        "phishing_scam",
        "bajakan",
        "malware",
        "pornografi",
        "legal_aman",
        "parkir_mati",
        "lainnya",
      ],
    },
    status_legalitas: {
      type: "string",
      enum: ["ilegal", "legal", "tidak_pasti"],
    },
    status_keamanan: {
      type: "string",
      enum: ["tidak_aman", "aman", "mencurigakan"],
    },
    skor_risiko: {
      type: "integer",
      minimum: 0,
      maximum: 100,
    },
    tingkat_keyakinan: {
      type: "number",
      minimum: 0,
      maximum: 1,
    },
    nama_brand: {
      type: "string",
      nullable: true,
    },
    indikator_terdeteksi: {
      type: "array",
      items: { type: "string" },
    },
    ringkasan_analisis: {
      type: "string",
    },
  },
  required: [
    "kode_kategori",
    "status_legalitas",
    "status_keamanan",
    "skor_risiko",
    "tingkat_keyakinan",
    "indikator_terdeteksi",
    "ringkasan_analisis",
  ],
};

export interface ResponKlasifikasiGemini {
  nama_model: string;
  hasil: HasilKlasifikasiLlm;
  latensi_ms: number;
  token_input: number | null;
  token_output: number | null;
}

export const MODEL_GEMINI_TERSEDIA = new Set([
  "gemini-3.5-flash-lite",
  "gemini-3.1-flash-lite",
]);

export async function klasifikasiSatuSitusGemini(
  crawl: HasilCrawlLangsung,
  opsi?: { model?: string; sertakanMetadata?: boolean }
): Promise<ResponKlasifikasiGemini> {
  const { apiKey, model: modelDefault } = ambilKonfigGemini();
  if (!apiKey) {
    throw new Error("GEMINI_API_KEY belum terkonfigurasi di lingkungan server (.env).");
  }

  const kandidatModel = (opsi?.model || "").trim();
  const model = MODEL_GEMINI_TERSEDIA.has(kandidatModel) ? kandidatModel : modelDefault;
  const sertakanMetadata = opsi?.sertakanMetadata !== false;

  const ai = new GoogleGenAI({ apiKey });
  const payload: Record<string, unknown> = {
    judul: crawl.judul.slice(0, 280),
    deskripsi_meta: crawl.deskripsi_meta.slice(0, 350),
    potongan_teks: crawl.teks_bersih.slice(0, 2500),
    status_crawl: crawl.status_crawl,
    pesan_error: crawl.pesan_error,
  };
  if (sertakanMetadata) {
    payload.metadata_teknis = {
      domain: crawl.domain,
      url_kanonikal: crawl.url_kanonikal.slice(0, 300),
      tld: crawl.tld,
      status_http: crawl.status_http,
      ssl_valid: crawl.ssl_valid,
      ssl_issuer: crawl.ssl_issuer,
      jumlah_redirect: crawl.rantai_redirect.length,
      adalah_shortener: crawl.adalah_shortener,
      bahasa: crawl.bahasa,
      jumlah_kata: crawl.jumlah_kata,
    };
  }

  const prompt =
    "Analisis situs web berikut dan kembalikan hasil klasifikasi JSON sesuai skema:\n\n" +
    JSON.stringify(payload, null, 2);

  const mulai = Date.now();
  const interaction = await ai.interactions.create({
    model,
    system_instruction: INSTRUKSI_SISTEM,
    input: prompt,
    store: false,
    generation_config: { temperature: 0.1 },
    response_format: {
      type: "text",
      mime_type: "application/json",
      schema: SKEMA_JSON_SATU_SITUS,
    },
  });
  const latensiMs = Date.now() - mulai;

  const teksJson = interaction.output_text || "";
  if (!teksJson.trim()) {
    throw new Error("Gemini API mengembalikan respons kosong.");
  }

  const parsed = JSON.parse(teksJson) as HasilKlasifikasiLlm;
  const usage = interaction.usage as
    | { total_input_tokens?: number; total_output_tokens?: number }
    | undefined;

  return {
    nama_model: model,
    hasil: {
      kode_kategori: parsed.kode_kategori || "lainnya",
      status_legalitas: parsed.status_legalitas || "tidak_pasti",
      status_keamanan: parsed.status_keamanan || "mencurigakan",
      skor_risiko: Math.max(0, Math.min(100, Math.round(Number(parsed.skor_risiko) || 0))),
      tingkat_keyakinan: Math.max(0, Math.min(1, Number(parsed.tingkat_keyakinan) || 0.5)),
      nama_brand: parsed.nama_brand || null,
      indikator_terdeteksi: Array.isArray(parsed.indikator_terdeteksi)
        ? parsed.indikator_terdeteksi.slice(0, 8).map(String)
        : [],
      ringkasan_analisis: String(parsed.ringkasan_analisis || ""),
    },
    latensi_ms: latensiMs,
    token_input: usage?.total_input_tokens ?? null,
    token_output: usage?.total_output_tokens ?? null,
  };
}
