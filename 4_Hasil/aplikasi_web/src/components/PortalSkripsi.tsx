"use client";

import { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { ArrowRight } from "lucide-react";
import AlurInteraktif from "./AlurInteraktif";
import EksplorasiDatabase, { type FilterAwalDb } from "./EksplorasiDatabase";
import VisualisasiData, { type DataStatistik } from "./VisualisasiData";
import { formatAngka } from "@/lib/format";

type HalamanAktif = "alur" | "database" | "visualisasi";

function BrandMark() {
  return (
    <svg width="24" height="24" viewBox="-27 -27 54 54" aria-hidden>
      {[0, 90, 180, 270].map((turn, i) => (
        <path
          key={turn}
          d="M11 0H19A3 3 0 0 1 22 3V11A11 11 0 0 1 11 22H3A3 3 0 0 1 0 19V11A11 11 0 0 1 11 0Z"
          transform={`rotate(${turn}) translate(-25 -25)`}
          fill="#D97757"
          opacity={i === 0 ? 1 : i === 2 ? 0.78 : 0.9}
        />
      ))}
    </svg>
  );
}

export default function PortalSkripsi() {
  const [halaman, setHalaman] = useState<HalamanAktif>("alur");
  const [statistik, setStatistik] = useState<DataStatistik | null>(null);
  const [memuatStat, setMemuatStat] = useState(true);
  const [filterDb, setFilterDb] = useState<FilterAwalDb | null>(null);
  const [sinyalRefresh, setSinyalRefresh] = useState(0);
  const reduce = useReducedMotion() ?? false;

  const muatStatistik = useCallback(async () => {
    setMemuatStat(true);
    try {
      const resp = await fetch("/api/statistik", { cache: "no-store" });
      if (resp.ok) {
        const json = (await resp.json()) as DataStatistik;
        setStatistik(json);
      }
    } catch {
      // ignore transient error
    } finally {
      setMemuatStat(false);
    }
  }, []);

  useEffect(() => {
    muatStatistik();
  }, [muatStatistik]);

  const terhubungDb = statistik?.koneksi_db?.terhubung ?? false;

  const menuNav: { id: HalamanAktif; label: string }[] = [
    { id: "alur", label: "Alur & Sistem" },
    { id: "database", label: "Eksplorasi Database" },
    { id: "visualisasi", label: "Visualisasi Data" },
  ];

  return (
    <div className="flex min-h-screen flex-col bg-[#FAF9F5] text-[#141413]">
      {/* Top Nav (DESIGN-CLAUDE.md: tinggi 64px, sticky, rgba(250,249,245,0.92), 1px solid #DEDCD1) */}
      <header className="top-nav sticky top-0 z-40">
        <div className="mx-auto flex h-16 max-w-[1180px] items-center justify-between gap-4 px-5 sm:px-8 lg:px-10">
          <button
            type="button"
            onClick={() => setHalaman("alur")}
            className="flex items-center gap-2.5 text-left"
          >
            <BrandMark />
            <span className="font-serif-editorial text-xl font-medium tracking-[-0.02em] text-[#141413]">
              Arsip Situs Ilegal
            </span>
          </button>

          <nav aria-label="Navigasi utama" className="flex h-full items-center gap-1 sm:gap-2">
            {menuNav.map((m) => {
              const aktif = halaman === m.id;
              return (
                <button
                  key={m.id}
                  type="button"
                  aria-current={aktif ? "page" : undefined}
                  onClick={() => setHalaman(m.id)}
                  className={`nav-tab flex h-full items-center px-3 text-sm font-medium transition ${
                    aktif
                      ? "text-[#141413]"
                      : "text-[#5E5D59] hover:text-[#141413]"
                  }`}
                >
                  {m.label}
                </button>
              );
            })}
          </nav>

          <div className="hidden items-center gap-3 md:flex">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#F0EEE6] px-3 py-1 font-mono text-[11px] text-[#30302E]">
              <span
                className={`size-2 rounded-full ${
                  terhubungDb ? "bg-[#788C5D]" : "bg-[#D4A259]"
                }`}
              />
              {terhubungDb ? "PostgreSQL Live" : "Snapshot"}
            </span>
            <button
              type="button"
              onClick={() => setHalaman("alur")}
              className="btn-primary inline-flex items-center gap-1.5 py-2 text-xs"
            >
              <span>Uji URL</span>
              <ArrowRight className="size-3.5" strokeWidth={1.75} aria-hidden />
            </button>
          </div>
        </div>
      </header>

      {/* Konten Utama (maks 1180px) */}
      <main className="mx-auto w-full max-w-[1180px] flex-1 px-5 py-8 sm:px-8 sm:py-10 lg:px-10">
        <AnimatePresence mode="wait">
          <motion.div
            key={halaman}
            initial={reduce ? false : { opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={reduce ? undefined : { opacity: 0, y: -4 }}
            transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
          >
            {halaman === "alur" && (
              <AlurInteraktif
                totalCrawl={statistik?.ringkasan.total_mentah ?? 107830}
                totalMartBersih={statistik?.ringkasan.total_mart_bersih ?? 31955}
                totalLlm={statistik?.ringkasan.total_dianalisis_llm ?? 1010}
                riwayat={statistik?.riwayat_web_live || []}
                onSelesaiAnalisis={() => {
                  muatStatistik();
                  setSinyalRefresh((n) => n + 1);
                }}
                onBukaDatabaseWeb={() => {
                  setFilterDb({ tabel: "web_live" });
                  setSinyalRefresh((n) => n + 1);
                  setHalaman("database");
                }}
                onBukaVisualisasi={() => setHalaman("visualisasi")}
              />
            )}

            {halaman === "database" && (
              <EksplorasiDatabase filterAwal={filterDb} sinyalRefresh={sinyalRefresh} />
            )}

            {halaman === "visualisasi" && (
              <VisualisasiData
                data={statistik}
                memuat={memuatStat}
                onRefresh={muatStatistik}
                onBukaFilterDb={(f) => {
                  setFilterDb(f);
                  setHalaman("database");
                }}
              />
            )}
          </motion.div>
        </AnimatePresence>
      </main>

      {/* Editorial Dark Footer (#141413 — DESIGN-CLAUDE.md) */}
      <footer className="mt-16 border-t border-[#353431] bg-[#141413] text-[#A8A69E]">
        <div className="mx-auto flex max-w-[1180px] flex-wrap items-center justify-between gap-4 px-5 py-8 text-xs sm:px-8 lg:px-10">
          <div className="flex items-center gap-2.5">
            <BrandMark />
            <span className="font-serif-editorial text-base text-[#FAF9F5]">
              Arsip Situs Ilegal
            </span>
            <span className="text-[#78766E]">·</span>
            <span>Skripsi Big Data Warehouse &amp; Klasifikasi LLM</span>
          </div>
          {statistik && (
            <p className="font-mono text-[11px] tabular-nums text-[#A8A69E]">
              {formatAngka(statistik.ringkasan.total_mentah)} crawl ·{" "}
              {formatAngka(statistik.ringkasan.total_mart_bersih)} mart bersih ·{" "}
              {formatAngka(statistik.ringkasan.total_dianalisis_llm)} analisis LLM
            </p>
          )}
        </div>
      </footer>
    </div>
  );
}
