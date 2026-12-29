import { GoogleGenAI } from "@google/genai";
import type { HasilCrawlLangsung } from "./crawler";
import { ambilKonfigGemini } from "./env";
import type { HasilKlasifikasiLlm } from "./warehouse-write";

const INSTRUKSI_SISTEM_2KELAS = `
Anda adalah analis kategorisasi teks situs web untuk pengayaan Data Warehouse.
Berdasarkan teks domain, judul, deskripsi, dan cuplikan konten situs (berbahasa Indonesia maupun bahasa asing), klasifikasikan situs ke dalam TEPAT SATU dari dua kategori risiko berikut:
1. 'Berisiko': Situs yang memuat indikasi perjudian/kasino/slot/taruhan daring, phishing atau penipuan pencurian kredensial/investasi bodong, penawaran pinjaman ilegal tanpa izin, pembajakan film/musik/software crack/mod apk, penyebaran malware, atau konten pornografi.
2. 'Tidak Berisiko': Situs resmi pemerintah, pendidikan, media berita, perusahaan bisnis wajar, teknologi, dokumentasi, perdagangan elektronik resmi, artikel edukasi/berita (meski membahas topik kejahatan siber), atau situs yang tidak menunjukkan indikasi risiko berdasarkan teks yang tersedia.
Aturan wajib:
(a) Bedakan pelaku aktivitas berisiko dari berita atau edukasi;
(b) Berikan alasan singkat 1 kalimat yang faktual dalam Bahasa Indonesia serta maksimal 4 indikator singkat;
(c) Kembalikan JSON ketat sesuai skema.
`.trim();

const SKEMA_JSON_2KELAS = {
  type: "object",
  properties: {
    kategori_risiko: {
      type: "string",
      enum: ["Berisiko", "Tidak Berisiko"],
    },
    tingkat_keyakinan: {
      type: "number",
      minimum: 0,
      maximum: 1,
    },
    indikator_terdeteksi: {
      type: "array",
      items: { type: "string" },
    },
    alasan_singkat: {
      type: "string",
    },
  },
  required: [
    "kategori_risiko",
    "tingkat_keyakinan",
    "indikator_terdeteksi",
    "alasan_singkat",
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
  "m6-gemini-3.1-flash-lite",
  "gemini-3.1-flash-lite",
  "gemini-3.5-flash-lite",
]);

export async function klasifikasiSatuSitusGemini(
  crawl: HasilCrawlLangsung,
  opsi?: { model?: string; sertakanMetadata?: boolean }
): Promise<ResponKlasifikasiGemini> {
  const { apiKey } = ambilKonfigGemini();
  if (!apiKey) {
    throw new Error("GEMINI_API_KEY belum terkonfigurasi di lingkungan server (.env).");
  }

  const kandidat = (opsi?.model || "").trim();
  const apiModel =
    kandidat === "gemini-3.5-flash-lite"
      ? "gemini-3.5-flash-lite"
      : "gemini-3.1-flash-lite";
  const sertakanMetadata = opsi?.sertakanMetadata !== false;

  const ai = new GoogleGenAI({ apiKey });
  const dokSeragam = sertakanMetadata
    ? `Domain: ${crawl.domain} | Judul: ${crawl.judul.slice(0, 280)} | Deskripsi: ${crawl.deskripsi_meta.slice(0, 350)} | Konten: ${crawl.teks_bersih.slice(0, 1500)}`
    : `Judul: ${crawl.judul.slice(0, 280)} | Konten: ${crawl.teks_bersih.slice(0, 1500)}`;

  const prompt =
    "Klasifikasikan situs web berikut menjadi 'Berisiko' atau 'Tidak Berisiko' sesuai skema JSON:\n\n" +
    dokSeragam;

  const mulai = Date.now();
  const interaction = await ai.interactions.create({
    model: apiModel,
    system_instruction: INSTRUKSI_SISTEM_2KELAS,
    input: prompt,
    store: false,
    generation_config: { temperature: 0.1 },
    response_format: {
      type: "text",
      mime_type: "application/json",
      schema: SKEMA_JSON_2KELAS,
    },
  });
  const latensiMs = Date.now() - mulai;

  const teksJson = interaction.output_text || "";
  if (!teksJson.trim()) {
    throw new Error("Gemini API mengembalikan respons kosong.");
  }

  const parsed = JSON.parse(teksJson) as {
    kategori_risiko?: "Berisiko" | "Tidak Berisiko";
    tingkat_keyakinan?: number;
    indikator_terdeteksi?: string[];
    alasan_singkat?: string;
  };
  const usage = interaction.usage as
    | { total_input_tokens?: number; total_output_tokens?: number }
    | undefined;

  const kategoriRisiko: "Berisiko" | "Tidak Berisiko" =
    parsed.kategori_risiko === "Berisiko" ? "Berisiko" : "Tidak Berisiko";
  const berisiko = kategoriRisiko === "Berisiko";
  const keyakinan = Math.max(0, Math.min(1, Number(parsed.tingkat_keyakinan) || 0.75));
  const skorRisiko = berisiko
    ? Math.max(50, Math.min(100, Math.round(keyakinan * 100)))
    : Math.max(0, Math.min(49, Math.round((1 - keyakinan) * 100)));

  return {
    nama_model: "M6 · Gemini 3.1 Flash-Lite",
    hasil: {
      metode_kode: "M6",
      kategori_risiko: kategoriRisiko,
      kode_kategori: berisiko ? "berisiko" : "legal_aman",
      status_legalitas: berisiko ? "tidak_pasti" : "legal",
      status_keamanan: berisiko ? "tidak_aman" : "aman",
      skor_risiko: skorRisiko,
      tingkat_keyakinan: Number(keyakinan.toFixed(4)),
      nama_brand: null,
      indikator_terdeteksi: Array.isArray(parsed.indikator_terdeteksi)
        ? parsed.indikator_terdeteksi.slice(0, 6).map(String)
        : [`Putusan 2 kelas: ${kategoriRisiko}`],
      ringkasan_analisis: String(parsed.alasan_singkat || ""),
      detail_metode: {
        api_model: apiModel,
        temperature: 0.1,
        schema: "2_kelas_risiko",
      },
    },
    latensi_ms: latensiMs,
    token_input: usage?.total_input_tokens ?? null,
    token_output: usage?.total_output_tokens ?? null,
  };
}
