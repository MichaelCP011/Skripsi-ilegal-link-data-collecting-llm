"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  AlertCircle,
  ArrowUp,
  Check,
  ChevronDown,
  Cpu,
  Loader2,
  Search,
  SlidersHorizontal,
  Star,
} from "lucide-react";
import { cn } from "@/lib/cn";

export type ModeAnalisis = "penuh" | "tanpa_metadata";

export interface ModelKlasifikasi {
  id: string;
  nama: string;
  sub: string;
  kuota: string;
  tersedia: boolean;
  favorit: boolean;
}

const MODEL_AWAL: ModelKlasifikasi[] = [
  {
    id: "gemini-3.5-flash-lite",
    nama: "Gemini 3.5 Flash Lite",
    sub: "Utama · Structured JSON",
    kuota: "500 RPD",
    tersedia: true,
    favorit: true,
  },
  {
    id: "gemini-3.1-flash-lite",
    nama: "Gemini 3.1 Flash Lite",
    sub: "Alternatif · Structured JSON",
    kuota: "500 RPD",
    tersedia: true,
    favorit: true,
  },
  {
    id: "svm-tfidf",
    nama: "SVM + TF-IDF Baseline",
    sub: "Tahap ML Tradisional Berikutnya",
    kuota: "Segera",
    tersedia: false,
    favorit: false,
  },
];

const OPSI_MODE: { id: ModeAnalisis; label: string; ket: string }[] = [
  {
    id: "penuh",
    label: "Analisis Penuh",
    ket: "Konten bersih + metadata URL, TLD & SSL",
  },
  {
    id: "tanpa_metadata",
    label: "Tanpa Metadata",
    ket: "Uji banding BAB IV (teks halaman saja)",
  },
];

const CONTOH_CEPAT = [
  { label: "kompas.com", url: "https://www.kompas.com" },
  { label: "ojk.go.id", url: "https://www.ojk.go.id" },
  { label: "itb.ac.id", url: "https://www.itb.ac.id" },
];

interface Props {
  sedangJalan: boolean;
  onSubmit: (payload: { url: string; model: string; tanpaMetadata: boolean }) => void;
}

export default function UrlComposer({ sedangJalan, onSubmit }: Props) {
  const [urlInput, setUrlInput] = useState("");
  const [mode, setMode] = useState<ModeAnalisis>("penuh");
  const [modeOpen, setModeOpen] = useState(false);

  const [models, setModels] = useState<ModelKlasifikasi[]>(MODEL_AWAL);
  const [activeModelId, setActiveModelId] = useState("gemini-3.5-flash-lite");
  const [modelOpen, setModelOpen] = useState(false);
  const [filterTab, setFilterTab] = useState<"fav" | "all">("fav");
  const [cariModel, setCariModel] = useState("");

  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    try {
      const saved = localStorage.getItem("skripsi_fav_models");
      if (saved) {
        const ids = JSON.parse(saved) as string[];
        if (Array.isArray(ids)) {
          setModels((prev) => prev.map((m) => ({ ...m, favorit: ids.includes(m.id) })));
        }
      }
    } catch {
      // ignore storage errors
    }
  }, []);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setModeOpen(false);
        setModelOpen(false);
      }
    };
    document.addEventListener("click", onDocClick);
    return () => document.removeEventListener("click", onDocClick);
  }, []);

  const modelAktif = useMemo(
    () => models.find((m) => m.id === activeModelId) || models[0],
    [models, activeModelId]
  );

  const daftarModelTampil = useMemo(() => {
    const q = cariModel.trim().toLowerCase();
    return models.filter((m) => {
      const cocokTab = filterTab === "fav" ? m.favorit : true;
      const cocokCari = !q || m.nama.toLowerCase().includes(q) || m.sub.toLowerCase().includes(q);
      return cocokTab && cocokCari;
    });
  }, [models, filterTab, cariModel]);

  const toggleFavorit = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    setModels((prev) => {
      const next = prev.map((m) => (m.id === id ? { ...m, favorit: !m.favorit } : m));
      try {
        localStorage.setItem(
          "skripsi_fav_models",
          JSON.stringify(next.filter((x) => x.favorit).map((x) => x.id))
        );
      } catch {
        // ignore
      }
      return next;
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const bersih = urlInput.trim();
    if (!bersih || sedangJalan) return;
    setModeOpen(false);
    setModelOpen(false);
    onSubmit({
      url: bersih,
      model: modelAktif.id,
      tanpaMetadata: mode === "tanpa_metadata",
    });
  };

  const modeInfo = OPSI_MODE.find((m) => m.id === mode) || OPSI_MODE[0];

  return (
    <div ref={containerRef} className="w-full">
      <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Pengujian Pipeline Langsung · 1 Panggilan API Asli
          </p>
          <h2 className="font-serif-editorial mt-1 text-[28px] font-normal leading-[1.15] tracking-[-0.02em] text-[#141413] sm:text-[32px]">
            Tempel tautan situs untuk dianalisis
          </h2>
        </div>
        <p id="composer-hint" className="text-xs text-[#5E5D59]">
          Format <code className="rounded bg-[#E8E6DC] px-1.5 py-0.5 font-mono text-[11px] text-[#141413]">https://domain.com</code> · tersimpan asli ke PostgreSQL
        </p>
      </div>

      {/* Kotak Composer Bergaya SEARCH-LINK.md + DESIGN-CLAUDE.md */}
      <form onSubmit={handleSubmit} className="prompt-input relative p-4 sm:p-5">
        <div>
          <label htmlFor="url-composer-field" className="sr-only">
            Alamat URL target
          </label>
          <input
            id="url-composer-field"
            type="url"
            required
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            placeholder="Tempel tautan situs di sini (misal https://www.kompas.com)..."
            aria-describedby="composer-hint"
            disabled={sedangJalan}
            className="url-field w-full bg-transparent font-mono text-[15px] text-[#141413] placeholder:font-sans placeholder:text-[#87867F] focus:outline-none disabled:opacity-60"
          />
          <div className="field-error-msg mt-1.5 items-center gap-1.5 text-xs font-medium text-[#B84A39]">
            <AlertCircle className="size-3.5 shrink-0" strokeWidth={1.75} aria-hidden />
            <span>Masukkan alamat lengkap diawali https:// atau http://</span>
          </div>
        </div>

        {/* Baris Kontrol Bawah (Mode Selector + Model Selector + Submit Terracotta) */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2.5 border-t border-[#ECEAE1] pt-3.5">
          <div className="flex flex-wrap items-center gap-2">
            {/* 1. Pemilih Mode (Analisis Penuh vs Tanpa Metadata) */}
            <div className="relative">
              <button
                type="button"
                disabled={sedangJalan}
                onClick={(e) => {
                  e.stopPropagation();
                  setModelOpen(false);
                  setModeOpen((v) => !v);
                }}
                className="oat-pill inline-flex h-9 items-center gap-2 border border-[#DEDCD1] bg-[#F5F4EF] px-3 text-xs font-medium text-[#141413]"
              >
                <SlidersHorizontal className="size-3.5 text-[#5E5D59]" strokeWidth={1.75} aria-hidden />
                <span>{modeInfo.label}</span>
                <ChevronDown className="size-3.5 text-[#5E5D59]" strokeWidth={1.75} aria-hidden />
              </button>

              {modeOpen && (
                <div
                  role="menu"
                  className="absolute bottom-[calc(100%+8px)] left-0 z-40 w-64 rounded-xl border border-[#C2C0B6] bg-[#FFFFFF] p-1.5 shadow-[0_12px_32px_rgba(20,20,19,0.1)]"
                >
                  <p className="px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
                    Mode Pengujian
                  </p>
                  {OPSI_MODE.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      role="menuitemradio"
                      aria-checked={mode === item.id}
                      onClick={(e) => {
                        e.stopPropagation();
                        setMode(item.id);
                        setModeOpen(false);
                      }}
                      className="flex w-full items-start justify-between gap-2 rounded-lg px-2.5 py-2 text-left transition hover:bg-[#F5F4EF]"
                    >
                      <div>
                        <p className="text-xs font-medium text-[#141413]">{item.label}</p>
                        <p className="mt-0.5 text-[11px] text-[#5E5D59]">{item.ket}</p>
                      </div>
                      {mode === item.id && (
                        <Check className="mt-0.5 size-4 shrink-0 text-[#D97757]" strokeWidth={2} />
                      )}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* 2. Pemilih Model (Gemini 3.5, Gemini 3.1, SVM Baseline) */}
            <div className="relative">
              <button
                type="button"
                disabled={sedangJalan}
                onClick={(e) => {
                  e.stopPropagation();
                  setModeOpen(false);
                  setModelOpen((v) => !v);
                }}
                className="oat-pill inline-flex h-9 items-center gap-2 border border-transparent bg-transparent px-3 text-xs font-medium text-[#141413] hover:border-[#DEDCD1] hover:bg-[#F5F4EF]"
              >
                <Cpu className="size-3.5 text-[#D97757]" strokeWidth={1.75} aria-hidden />
                <span>{modelAktif.nama}</span>
                <ChevronDown className="size-3.5 text-[#5E5D59]" strokeWidth={1.75} aria-hidden />
              </button>

              {modelOpen && (
                <div
                  onClick={(e) => e.stopPropagation()}
                  className="absolute bottom-[calc(100%+8px)] left-0 z-40 w-[300px] rounded-xl border border-[#C2C0B6] bg-[#FFFFFF] p-2 shadow-[0_12px_32px_rgba(20,20,19,0.11)]"
                >
                  {/* Pencarian Model */}
                  <div className="relative mb-2">
                    <Search className="pointer-events-none absolute left-2.5 top-1/2 size-3.5 -translate-y-1/2 text-[#87867F]" />
                    <input
                      type="search"
                      value={cariModel}
                      onChange={(e) => setCariModel(e.target.value)}
                      placeholder="Cari model..."
                      aria-label="Cari model klasifikasi"
                      className="w-full rounded-lg border border-[#DEDCD1] bg-[#FAF9F5] py-1.5 pl-8 pr-2.5 text-xs text-[#141413] placeholder:text-[#87867F] focus:border-[#D97757] focus:outline-none"
                    />
                  </div>

                  {/* Segmented Filter Favorit / Semua */}
                  <div className="mb-2 flex rounded-full border border-[#DEDCD1] bg-[#F5F4EF] p-0.5">
                    <button
                      type="button"
                      onClick={() => setFilterTab("fav")}
                      className={cn(
                        "flex-1 rounded-full py-1 text-[11px] font-medium transition",
                        filterTab === "fav"
                          ? "bg-[#FFFFFF] text-[#141413] shadow-xs"
                          : "text-[#5E5D59] hover:text-[#141413]"
                      )}
                    >
                      Favorit ({models.filter((m) => m.favorit).length})
                    </button>
                    <button
                      type="button"
                      onClick={() => setFilterTab("all")}
                      className={cn(
                        "flex-1 rounded-full py-1 text-[11px] font-medium transition",
                        filterTab === "all"
                          ? "bg-[#FFFFFF] text-[#141413] shadow-xs"
                          : "text-[#5E5D59] hover:text-[#141413]"
                      )}
                    >
                      Semua ({models.length})
                    </button>
                  </div>

                  {/* Daftar Model */}
                  <div className="space-y-1">
                    {daftarModelTampil.map((m) => (
                      <div
                        key={m.id}
                        className={cn(
                          "flex items-center justify-between gap-2 rounded-lg px-2 py-2 transition",
                          m.tersedia
                            ? "cursor-pointer hover:bg-[#F5F4EF]"
                            : "cursor-not-allowed opacity-60",
                          activeModelId === m.id && "bg-[#F0EEE6]"
                        )}
                        onClick={() => {
                          if (!m.tersedia) return;
                          setActiveModelId(m.id);
                          setModelOpen(false);
                        }}
                      >
                        <div className="flex min-w-0 items-center gap-2">
                          <button
                            type="button"
                            aria-label={`Tandai favorit ${m.nama}`}
                            onClick={(e) => toggleFavorit(e, m.id)}
                            className="shrink-0 p-0.5 text-[#87867F] hover:text-[#D4A259]"
                          >
                            <Star
                              className="size-3.5"
                              fill={m.favorit ? "#D4A259" : "none"}
                              stroke={m.favorit ? "#D4A259" : "currentColor"}
                              strokeWidth={1.75}
                            />
                          </button>
                          <div className="min-w-0">
                            <p className="truncate text-xs font-medium text-[#141413]">{m.nama}</p>
                            <p className="truncate text-[11px] text-[#5E5D59]">{m.sub}</p>
                          </div>
                        </div>

                        <div className="flex shrink-0 items-center gap-1.5">
                          <span
                            className={cn(
                              "rounded-full px-2 py-0.5 font-mono text-[10px]",
                              m.tersedia
                                ? "bg-[#EFF4EA] text-[#4E6136]"
                                : "bg-[#E8E6DC] text-[#5E5D59]"
                            )}
                          >
                            {m.kuota}
                          </span>
                          {activeModelId === m.id && (
                            <Check className="size-3.5 text-[#D97757]" strokeWidth={2} />
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Kanan: Tombol Kirim Terracotta (btn-clay) */}
          <div className="flex items-center gap-2">
            <span className="hidden font-mono text-[11px] text-[#87867F] sm:inline">
              Enter ↵
            </span>
            <button
              type="submit"
              disabled={sedangJalan || !urlInput.trim()}
              aria-label="Jalankan pipeline analisis"
              className="btn-clay inline-flex h-9 items-center gap-2 px-4"
            >
              {sedangJalan ? (
                <>
                  <Loader2 className="size-4 animate-spin" aria-hidden />
                  <span>Memproses</span>
                </>
              ) : (
                <>
                  <span>Analisis URL</span>
                  <ArrowUp className="size-4" strokeWidth={1.75} aria-hidden />
                </>
              )}
            </button>
          </div>
        </div>
      </form>

      {/* Contoh Uji Cepat (oat-pill) */}
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <span className="text-xs text-[#5E5D59]">Contoh uji cepat:</span>
        {CONTOH_CEPAT.map((c) => (
          <button
            key={c.url}
            type="button"
            disabled={sedangJalan}
            onClick={() => setUrlInput(c.url)}
            className="oat-pill py-1 text-xs"
          >
            {c.label}
          </button>
        ))}
      </div>
    </div>
  );
}
