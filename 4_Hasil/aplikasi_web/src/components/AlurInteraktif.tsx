"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import {
  AlertCircle,
  ArrowRight,
  Lock,
  ShieldAlert,
  ShieldCheck,
  ShieldQuestion,
} from "lucide-react";
import SystemStackHero from "@/components/ui/SystemStackHero";
import UrlComposer from "@/components/ui/UrlComposer";
import PipelineGraph, {
  type MetrikPipelineNodes,
  type StatePipelineNodes,
} from "@/components/ui/PipelineGraph";
import { formatAngka, labelKategori } from "@/lib/format";

interface CrawlData {
  url_awal: string;
  url_akhir: string;
  url_kanonikal: string;
  domain: string;
  tld: string;
  ip_address: string | null;
  ssl_valid: boolean | null;
  ssl_issuer: string | null;
  status_http: number | null;
  rantai_redirect: string[];
  judul: string;
  deskripsi_meta: string;
  teks_pratinjau?: string;
  tautan_keluar: string[];
  bahasa: string;
  jumlah_kata: number;
  hash_konten: string;
  waktu_respon_ms: number;
  status_crawl: string;
  pesan_error: string | null;
}

interface StorageData {
  tersimpan_db: boolean;
  stg_id: number | null;
  id_situs: number | null;
  id_konten: number | null;
  id_fakta_crawl: number | null;
  masuk_mart_bersih: boolean;
  konten_sudah_ada: boolean;
  catatan: string;
}

interface LlmData {
  nama_model: string;
  latensi_ms: number;
  token_input: number | null;
  token_output: number | null;
  hasil: {
    metode_kode?: string;
    kategori_risiko?: "Berisiko" | "Tidak Berisiko";
    kode_kategori: string;
    status_legalitas: string;
    status_keamanan: string;
    skor_risiko: number;
    tingkat_keyakinan: number;
    nama_brand: string | null;
    indikator_terdeteksi: string[];
    ringkasan_analisis: string;
    detail_metode?: Record<string, unknown>;
  };
}

interface SimpanLlmData {
  tersimpan_db: boolean;
  id_analisis: number | null;
  catatan: string;
}

export interface RiwayatWebItem {
  id_analisis: number;
  id_situs: number;
  domain: string;
  url_kanonikal: string;
  kode_kategori: string;
  nama_kategori: string;
  status_legalitas: string;
  skor_risiko: number;
  tingkat_keyakinan: number;
  dianalisis_pada: string;
}

interface Props {
  totalCrawl: number;
  totalMartBersih: number;
  totalLlm: number;
  onSelesaiAnalisis: () => void;
  onBukaDatabaseWeb: () => void;
  onBukaVisualisasi: () => void;
}

export default function AlurInteraktif({
  totalCrawl,
  totalMartBersih,
  totalLlm,
  onSelesaiAnalisis,
  onBukaDatabaseWeb,
  onBukaVisualisasi,
}: Props) {
  const [sedangJalan, setSedangJalan] = useState(false);
  const [errorPesan, setErrorPesan] = useState<string | null>(null);
  const [tabGelap, setTabGelap] = useState<"putusan" | "collecting" | "json">("putusan");
  const [nodeTerpilih, setNodeTerpilih] = useState<string | null>(null);

  const [nodeStatus, setNodeStatus] = useState<StatePipelineNodes>({
    input: "menunggu",
    crawl: "menunggu",
    storage: "menunggu",
    collecting: "menunggu",
    llm: "menunggu",
    output: "menunggu",
  });
  const [nodeMetrik, setNodeMetrik] = useState<MetrikPipelineNodes>({});

  const [crawlData, setCrawlData] = useState<CrawlData | null>(null);
  const [storageData, setStorageData] = useState<StorageData | null>(null);
  const [llmData, setLlmData] = useState<LlmData | null>(null);
  const [simpanLlmData, setSimpanLlmData] = useState<SimpanLlmData | null>(null);
  const [logAktivitas, setLogAktivitas] = useState<string[]>([]);

  function tambahLog(teks: string) {
    const jam = new Date().toLocaleTimeString("id-ID", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
    setLogAktivitas((prev) => [...prev, `[${jam}] ${teks}`]);
  }

  async function jalankanAlur(payload: {
    url: string;
    model: string;
    tanpaMetadata: boolean;
  }) {
    setSedangJalan(true);
    setErrorPesan(null);
    setCrawlData(null);
    setStorageData(null);
    setLlmData(null);
    setSimpanLlmData(null);
    setLogAktivitas([]);
    setTabGelap("putusan");
    setNodeMetrik({ domain: payload.url.replace(/^https?:\/\//, "").slice(0, 32) });
    setNodeStatus({
      input: "selesai",
      crawl: "menunggu",
      storage: "menunggu",
      collecting: "menunggu",
      llm: "menunggu",
      output: "menunggu",
    });

    try {
      const resp = await fetch("/api/analisis-url", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!resp.ok) {
        const errJson = (await resp.json().catch(() => ({}))) as { error?: string };
        throw new Error(errJson.error || `Gagal memulai analisis (HTTP ${resp.status})`);
      }

      const reader = resp.body?.getReader();
      if (!reader) throw new Error("Stream respons tidak tersedia.");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed) continue;
          const ev = JSON.parse(trimmed) as Record<string, unknown>;
          const tahap = String(ev.tahap || "");

          if (tahap === "crawl_mulai") {
            setNodeStatus((s) => ({ ...s, crawl: "berjalan" }));
            tambahLog(String(ev.pesan || "Crawling..."));
          } else if (tahap === "crawl_selesai") {
            const c = ev.crawl as CrawlData;
            setCrawlData(c);
            setNodeStatus((s) => ({ ...s, crawl: "selesai" }));
            setNodeMetrik((m) => ({
              ...m,
              domain: c.domain,
              crawlInfo: `HTTP ${c.status_http ?? "—"} · ${c.waktu_respon_ms} ms`,
            }));
            tambahLog(
              `Crawl OK: ${c.domain} (HTTP ${c.status_http ?? "—"}, ${c.jumlah_kata} kata)`
            );
          } else if (tahap === "storage_mulai") {
            setNodeStatus((s) => ({ ...s, storage: "berjalan" }));
            tambahLog("Menyimpan ke PostgreSQL...");
          } else if (tahap === "storage_selesai") {
            const st = ev.storage as StorageData;
            setStorageData(st);
            setNodeStatus((s) => ({ ...s, storage: "selesai", collecting: "berjalan" }));
            setNodeMetrik((m) => ({
              ...m,
              storageInfo: st.tersimpan_db
                ? `id_situs #${st.id_situs}`
                : "Snapshot",
            }));
            tambahLog(
              st.tersimpan_db
                ? `PostgreSQL OK (#${st.id_situs}, stg #${st.stg_id})`
                : st.catatan
            );
          } else if (tahap === "collecting_siap") {
            const rc = ev.ringkasan_collecting as { jumlah_kata?: number; bahasa?: string } | undefined;
            setNodeStatus((s) => ({ ...s, collecting: "selesai" }));
            setNodeMetrik((m) => ({
              ...m,
              collectingInfo: rc
                ? `${String(rc.bahasa || "—").toUpperCase()} · ${formatAngka(rc.jumlah_kata)} kata`
                : "Siap",
            }));
            tambahLog("Ekstraksi selesai.");
          } else if (tahap === "llm_mulai") {
            setNodeStatus((s) => ({ ...s, llm: "berjalan" }));
            setNodeMetrik((m) => ({
              ...m,
              llmInfo: String(ev.model || payload.model),
            }));
            tambahLog(`Memanggil ${String(ev.model || payload.model)}...`);
          } else if (tahap === "llm_selesai") {
            const l = ev.llm as LlmData;
            const sl = ev.simpan_llm as SimpanLlmData;
            setLlmData(l);
            setSimpanLlmData(sl);
            setNodeStatus((s) => ({ ...s, llm: "selesai", output: "selesai" }));
            const labelPutusan =
              l.hasil.kategori_risiko || labelKategori(l.hasil.kode_kategori);
            setNodeMetrik((m) => ({
              ...m,
              llmInfo: `${l.latensi_ms} ms`,
              outputInfo: `${labelPutusan} · ${l.hasil.skor_risiko}/100`,
              umpanBalikAktif: sl.tersimpan_db,
            }));
            tambahLog(
              `Putusan ${l.nama_model} (${l.latensi_ms} ms): ${labelPutusan} · risiko ${l.hasil.skor_risiko}/100`
            );
            if (sl.tersimpan_db && sl.id_analisis) {
              tambahLog(`Tersimpan di fakta_hasil_analisis_llm (#${sl.id_analisis}).`);
            }
          } else if (tahap === "selesai") {
            onSelesaiAnalisis();
          } else if (tahap === "error") {
            const msg = String(ev.pesan || "Proses gagal.");
            setErrorPesan(msg);
            tambahLog(`ERROR: ${msg}`);
            setNodeStatus((s) => ({
              input: s.input,
              crawl: s.crawl === "berjalan" ? "gagal" : s.crawl,
              storage: s.storage === "berjalan" ? "gagal" : s.storage,
              collecting: s.collecting === "berjalan" ? "gagal" : s.collecting,
              llm: s.llm === "berjalan" ? "gagal" : s.llm,
              output: s.output === "berjalan" ? "gagal" : s.output,
            }));
          }
        }
      }
    } catch (err) {
      setErrorPesan(err instanceof Error ? err.message : "Gagal menghubungi server.");
    } finally {
      setSedangJalan(false);
    }
  }

  const tampilkanPanelHasil =
    sedangJalan || logAktivitas.length > 0 || Boolean(crawlData) || Boolean(llmData);

  const risiko = llmData?.hasil.skor_risiko ?? 0;
  const warnaRisiko =
    risiko >= 70 ? "#B84A39" : risiko >= 35 ? "#D4A259" : "#788C5D";

  return (
    <div>
      {/* 1. HERO SEARCH ENGINE — Fokus utama langsung pada tempelan URL dengan ruang lega */}
      <section className="mx-auto max-w-[740px] pt-10 pb-20 sm:pt-20 sm:pb-28">
        <h1 className="font-serif-editorial text-center text-[36px] font-normal leading-[1.1] tracking-[-0.025em] text-[#141413] sm:text-[48px]">
          Periksa keamanan situs
        </h1>

        <div className="mt-8">
          <UrlComposer sedangJalan={sedangJalan} onSubmit={jalankanAlur} />
        </div>

        {errorPesan && (
          <div
            role="alert"
            className="mt-4 flex items-start gap-2.5 rounded-xl border border-[#E8C5BE] bg-[#F9ECE9] px-4 py-3 text-sm text-[#9E3A2B]"
          >
            <AlertCircle className="mt-0.5 size-4 shrink-0" strokeWidth={1.75} aria-hidden />
            <span>{errorPesan}</span>
          </div>
        )}

        <p className="mt-7 text-center font-mono text-[11px] tabular-nums text-[#87867F]">
          {formatAngka(totalCrawl)} crawl · {formatAngka(totalMartBersih)} data bersih ·{" "}
          {formatAngka(totalLlm)} analisis LLM
        </p>
      </section>

      {/* 2. ALUR EKSEKUSI — Jarak lapang dari kotak search */}
      <div className="border-t border-[#ECEAE1] py-20 sm:py-28">
        <PipelineGraph
          status={nodeStatus}
          metrik={nodeMetrik}
          nodeTerpilih={nodeTerpilih}
          onPilihNode={(id) => {
            setNodeTerpilih(id);
            if (id === "collecting" || id === "crawl") setTabGelap("collecting");
            else if (id === "output") setTabGelap("json");
            else setTabGelap("putusan");
          }}
        />

        {/* Panel Hasil Langsung (Dark Showcase) — muncul bersih hanya saat ada eksekusi */}
        <AnimatePresence>
          {tampilkanPanelHasil && (
            <motion.section
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.24, ease: [0.16, 1, 0.3, 1] }}
              className="dark-showcase-band mt-10 px-6 py-8 sm:px-9 sm:py-10"
            >
              <div className="grid gap-8 lg:grid-cols-12">
                {/* Kiri (5 kolom): Log & Bukti ID PostgreSQL */}
                <div className="flex flex-col gap-5 lg:col-span-5">
                  <div className="dark-panel p-4">
                    <div className="mb-2.5 flex items-center justify-between border-b border-[#353431] pb-2">
                      <span className="font-mono text-[11px] uppercase tracking-[0.06em] text-[#A8A69E]">
                        Log Eksekusi
                      </span>
                      <span className="font-mono text-[11px] text-[#788C5D]">
                        {sedangJalan ? "BERJALAN" : "SELESAI"}
                      </span>
                    </div>
                    <div className="max-h-52 space-y-1.5 overflow-auto font-mono text-xs leading-relaxed text-[#D8D6CE]">
                      {logAktivitas.map((line, i) => (
                        <p key={i} className="break-words">
                          {line}
                        </p>
                      ))}
                    </div>
                  </div>

                  {storageData?.tersimpan_db && (
                    <div className="dark-panel space-y-2 p-4 font-mono text-xs">
                      <div className="flex justify-between text-[#A8A69E]">
                        <span>stg_hasil_crawl</span>
                        <span className="text-[#FAF9F5]">#{storageData.stg_id}</span>
                      </div>
                      <div className="flex justify-between text-[#A8A69E]">
                        <span>dim_situs</span>
                        <span className="text-[#FAF9F5]">#{storageData.id_situs}</span>
                      </div>
                      <div className="flex justify-between text-[#A8A69E]">
                        <span>dim_konten</span>
                        <span className="text-[#FAF9F5]">
                          #{storageData.id_konten}
                          {storageData.konten_sudah_ada ? " (duplikat)" : " (baru)"}
                        </span>
                      </div>
                      {simpanLlmData?.id_analisis && (
                        <div className="flex justify-between border-t border-[#353431] pt-2 text-[#A8A69E]">
                          <span>fakta_hasil_analisis_llm</span>
                          <span className="text-[#D97757]">#{simpanLlmData.id_analisis}</span>
                        </div>
                      )}
                      <button
                        type="button"
                        onClick={onBukaDatabaseWeb}
                        className="mt-2 inline-flex w-full items-center justify-center gap-1.5 rounded-lg border border-[#353431] bg-[#2A2926] px-3 py-2 font-sans text-xs font-medium text-[#FAF9F5] transition hover:border-[#D97757]"
                      >
                        <span>Lihat di Database</span>
                        <ArrowRight className="size-3.5" strokeWidth={1.75} aria-hidden />
                      </button>
                    </div>
                  )}
                </div>

                {/* Kanan (7 kolom): Hasil Putusan / Collecting / JSONB */}
                <div className="dark-panel flex flex-col justify-between p-5 sm:p-6 lg:col-span-7">
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#353431] pb-4">
                    <div role="tablist" aria-label="Hasil analisis" className="flex flex-wrap gap-1.5">
                      {[
                        { id: "putusan" as const, label: "Putusan" },
                        { id: "collecting" as const, label: "Collecting" },
                        { id: "json" as const, label: "JSONB" },
                      ].map((t) => (
                        <button
                          key={t.id}
                          type="button"
                          role="tab"
                          aria-selected={tabGelap === t.id}
                          onClick={() => setTabGelap(t.id)}
                          className={`rounded-full px-3.5 py-1.5 text-xs font-medium transition ${
                            tabGelap === t.id
                              ? "bg-[#FAF9F5] text-[#141413]"
                              : "bg-[#2A2926] text-[#A8A69E] hover:text-[#FAF9F5]"
                          }`}
                        >
                          {t.label}
                        </button>
                      ))}
                    </div>
                    {llmData && (
                      <span className="font-mono text-[11px] text-[#A8A69E]">
                        {llmData.nama_model} · {formatAngka(llmData.latensi_ms)} ms
                      </span>
                    )}
                  </div>

                  <div className="mt-5 flex-1">
                    {tabGelap === "putusan" && (
                      <>
                        {llmData ? (
                          <div className="space-y-5">
                            <div className="flex flex-wrap items-start justify-between gap-4">
                              <div className="flex items-start gap-3">
                                {llmData.hasil.kategori_risiko === "Tidak Berisiko" ||
                                (!llmData.hasil.kategori_risiko &&
                                  llmData.hasil.status_legalitas === "legal") ? (
                                  <ShieldCheck className="mt-1 size-6 text-[#788C5D]" strokeWidth={1.75} />
                                ) : llmData.hasil.kategori_risiko === "Berisiko" ||
                                  llmData.hasil.status_legalitas === "ilegal" ? (
                                  <ShieldAlert className="mt-1 size-6 text-[#D97757]" strokeWidth={1.75} />
                                ) : (
                                  <ShieldQuestion className="mt-1 size-6 text-[#D4A259]" strokeWidth={1.75} />
                                )}
                                <div>
                                  <p className="font-mono text-xs text-[#A8A69E]">
                                    {crawlData?.domain}
                                  </p>
                                  <h3 className="font-serif-editorial mt-0.5 text-[28px] font-normal leading-tight text-[#FAF9F5]">
                                    {llmData.hasil.kategori_risiko ||
                                      labelKategori(llmData.hasil.kode_kategori)}
                                  </h3>
                                </div>
                              </div>

                              <div className="text-right">
                                <p className="font-mono text-[11px] uppercase tracking-[0.06em] text-[#A8A69E]">
                                  Risiko
                                </p>
                                <p
                                  className="font-mono text-3xl font-medium tabular-nums"
                                  style={{ color: warnaRisiko }}
                                >
                                  {llmData.hasil.skor_risiko}
                                  <span className="text-sm text-[#78766E]">/100</span>
                                </p>
                              </div>
                            </div>

                            <div className="h-2 w-full overflow-hidden rounded-full bg-[#2A2926]">
                              <motion.div
                                initial={{ width: 0 }}
                                animate={{ width: `${llmData.hasil.skor_risiko}%` }}
                                transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
                                className="h-full rounded-full"
                                style={{ backgroundColor: warnaRisiko }}
                              />
                            </div>

                            <div className="flex flex-wrap gap-2">
                              {llmData.hasil.metode_kode && (
                                <span className="rounded-full border border-[#D97757]/50 bg-[#D97757]/15 px-3 py-1 font-mono text-xs text-[#EBC9B7]">
                                  Metode {llmData.hasil.metode_kode}
                                </span>
                              )}
                              <span className="rounded-full border border-[#353431] bg-[#2A2926] px-3 py-1 font-mono text-xs text-[#FAF9F5]">
                                {llmData.hasil.status_keamanan.replace("_", " ")}
                              </span>
                              <span className="rounded-full border border-[#353431] bg-[#2A2926] px-3 py-1 font-mono text-xs text-[#A8A69E]">
                                Keyakinan {(llmData.hasil.tingkat_keyakinan * 100).toFixed(0)}%
                              </span>
                            </div>

                            <p className="border-t border-[#353431] pt-4 text-sm leading-[1.65] text-[#FAF9F5]">
                              {llmData.hasil.ringkasan_analisis}
                            </p>

                            {llmData.hasil.indikator_terdeteksi.length > 0 && (
                              <ul className="flex flex-wrap gap-2">
                                {llmData.hasil.indikator_terdeteksi.map((ind, idx) => (
                                  <li
                                    key={idx}
                                    className="rounded-md border border-[#353431] bg-[#141413] px-2.5 py-1 text-xs text-[#D8D6CE]"
                                  >
                                    {ind}
                                  </li>
                                ))}
                              </ul>
                            )}
                          </div>
                        ) : (
                          <p className="py-16 text-center font-mono text-xs text-[#A8A69E]">
                            Menunggu hasil kategorisasi model...
                          </p>
                        )}
                      </>
                    )}

                    {tabGelap === "collecting" && (
                      <>
                        {crawlData ? (
                          <div className="space-y-4 text-xs">
                            <dl className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                              <div className="rounded-lg border border-[#353431] bg-[#141413] p-3">
                                <dt className="text-[#A8A69E]">IP</dt>
                                <dd className="mt-1 font-mono text-[#FAF9F5]">
                                  {crawlData.ip_address || "—"}
                                </dd>
                              </div>
                              <div className="rounded-lg border border-[#353431] bg-[#141413] p-3">
                                <dt className="text-[#A8A69E]">SSL</dt>
                                <dd className="mt-1 flex items-center gap-1 font-mono text-[#FAF9F5]">
                                  <Lock className="size-3 text-[#788C5D]" />
                                  {crawlData.ssl_valid ? "Valid" : "Invalid"}
                                </dd>
                              </div>
                              <div className="rounded-lg border border-[#353431] bg-[#141413] p-3">
                                <dt className="text-[#A8A69E]">HTTP</dt>
                                <dd className="mt-1 font-mono text-[#FAF9F5]">
                                  {crawlData.status_http ?? "—"} · {crawlData.waktu_respon_ms} ms
                                </dd>
                              </div>
                            </dl>

                            <div>
                              <p className="text-[#A8A69E]">Judul</p>
                              <p className="mt-1 text-sm text-[#FAF9F5]">
                                {crawlData.judul || "(Kosong)"}
                              </p>
                            </div>

                            <div>
                              <p className="text-[#A8A69E]">SHA-256</p>
                              <p className="mt-1 break-all rounded-md border border-[#353431] bg-[#141413] px-3 py-2 font-mono text-[11px] text-[#D8D6CE]">
                                {crawlData.hash_konten}
                              </p>
                            </div>

                            {crawlData.teks_pratinjau && (
                              <div>
                                <p className="text-[#A8A69E]">
                                  Teks ({formatAngka(crawlData.jumlah_kata)} kata ·{" "}
                                  {crawlData.bahasa.toUpperCase()})
                                </p>
                                <p className="mt-1 max-h-36 overflow-auto rounded-md border border-[#353431] bg-[#141413] p-3 leading-relaxed text-[#D8D6CE]">
                                  {crawlData.teks_pratinjau}
                                </p>
                              </div>
                            )}
                          </div>
                        ) : (
                          <p className="py-16 text-center font-mono text-xs text-[#A8A69E]">
                            Menunggu hasil crawling...
                          </p>
                        )}
                      </>
                    )}

                    {tabGelap === "json" && (
                      <pre className="max-h-[340px] overflow-auto rounded-lg border border-[#353431] bg-[#141413] p-4 font-mono text-xs leading-relaxed text-[#D8D6CE]">
                        {llmData
                          ? JSON.stringify(llmData.hasil, null, 2)
                          : "// Menunggu JSONB..."}
                      </pre>
                    )}
                  </div>
                </div>
              </div>
            </motion.section>
          )}
        </AnimatePresence>
      </div>

      {/* 3. ARSITEKTUR — Visualisasi 3D Stack ditempatkan di bagian bawah */}
      <div className="border-t border-[#ECEAE1] pt-20 pb-8 sm:pt-28">
        <SystemStackHero onKlikVisualisasi={onBukaVisualisasi} />
      </div>
    </div>
  );
}
