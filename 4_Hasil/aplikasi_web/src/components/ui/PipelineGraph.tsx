"use client";

import { motion, useReducedMotion } from "motion/react";
import {
  Activity,
  AlertCircle,
  Check,
  Cpu,
  Database,
  FileSearch,
  Globe,
  Link2,
  Loader2,
  RotateCcw,
} from "lucide-react";
import { cn } from "@/lib/cn";

export type StatusNode = "menunggu" | "berjalan" | "selesai" | "gagal";

export interface StatePipelineNodes {
  input: StatusNode;
  crawl: StatusNode;
  storage: StatusNode;
  collecting: StatusNode;
  llm: StatusNode;
  output: StatusNode;
}

export interface MetrikPipelineNodes {
  domain?: string;
  crawlInfo?: string;
  storageInfo?: string;
  collectingInfo?: string;
  llmInfo?: string;
  outputInfo?: string;
  umpanBalikAktif?: boolean;
}

interface Props {
  status: StatePipelineNodes;
  metrik: MetrikPipelineNodes;
  nodeTerpilih: string | null;
  onPilihNode: (id: string) => void;
}

type NodeId = keyof StatePipelineNodes;

interface DefinisiNode {
  id: NodeId;
  nomor: string;
  judul: string;
  sub: string;
  ikon: typeof Link2;
  /** Penempatan grid serpentine pada desktop (5 kolom x 3 baris) */
  desktopGridClass: string;
}

const DAFTAR_NODE: readonly DefinisiNode[] = [
  {
    id: "input",
    nomor: "01",
    judul: "Input URL Target",
    sub: "Validasi & anti-SSRF",
    ikon: Link2,
    desktopGridClass: "md:col-start-1 md:row-start-1",
  },
  {
    id: "crawl",
    nomor: "02",
    judul: "Crawler & Scanner",
    sub: "HTTP GET, IP, SSL, redirect",
    ikon: Globe,
    desktopGridClass: "md:col-start-3 md:row-start-1",
  },
  {
    id: "storage",
    nomor: "03",
    judul: "Data Warehouse",
    sub: "ETL, SHA-256 & PostgreSQL",
    ikon: Database,
    desktopGridClass: "md:col-start-5 md:row-start-1",
  },
  {
    id: "collecting",
    nomor: "04",
    judul: "Hasil Collecting",
    sub: "Teks bersih & info teknis",
    ikon: FileSearch,
    desktopGridClass: "md:col-start-5 md:row-start-3",
  },
  {
    id: "llm",
    nomor: "05",
    judul: "Pemodelan LLM",
    sub: "Klasifikasi Gemini API",
    ikon: Cpu,
    desktopGridClass: "md:col-start-3 md:row-start-3",
  },
  {
    id: "output",
    nomor: "06",
    judul: "Output & Tabel Fakta",
    sub: "Skor risiko & simpan JSONB",
    ikon: Activity,
    desktopGridClass: "md:col-start-1 md:row-start-3",
  },
];

function warnaJalur(active: boolean, done: boolean): string {
  if (active) return "#D97757";
  if (done) return "#788C5D";
  return "#C2C0B6";
}

function HorizontalConnector({
  direction,
  active,
  done,
  reduce,
  gridClass,
}: {
  direction: "right" | "left";
  active: boolean;
  done: boolean;
  reduce: boolean;
  gridClass: string;
}) {
  const stroke = warnaJalur(active, done);
  const pathD = direction === "right" ? "M 2 12 L 38 12" : "M 42 12 L 6 12";
  const arrowD =
    direction === "right"
      ? "M 32 7 L 39 12 L 32 17"
      : "M 12 7 L 5 12 L 12 17";

  return (
    <div
      aria-hidden
      className={cn(
        "hidden items-center justify-center md:flex",
        gridClass
      )}
    >
      <svg
        viewBox="0 0 44 24"
        className="h-6 w-full overflow-visible"
        fill="none"
      >
        <path
          d={pathD}
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
          style={{ transition: "stroke 220ms ease, stroke-width 220ms ease" }}
        />
        <path
          d={arrowD}
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
          strokeLinejoin="round"
          style={{ transition: "stroke 220ms ease" }}
        />
        {active && !reduce && (
          <>
            <circle r="3.8" fill="#D97757">
              <animateMotion dur="0.9s" repeatCount="indefinite" path={pathD} />
            </circle>
            <circle r="7.5" fill="#D97757" opacity="0.24">
              <animateMotion dur="0.9s" repeatCount="indefinite" path={pathD} />
            </circle>
          </>
        )}
      </svg>
    </div>
  );
}

function VerticalDownConnector({
  active,
  done,
  reduce,
  gridClass,
}: {
  active: boolean;
  done: boolean;
  reduce: boolean;
  gridClass: string;
}) {
  const stroke = warnaJalur(active, done);
  const pathD = "M 12 2 L 12 58";
  const arrowD = "M 7 52 L 12 59 L 17 52";

  return (
    <div
      aria-hidden
      className={cn(
        "relative z-10 hidden items-center justify-center md:flex",
        gridClass
      )}
    >
      <svg
        viewBox="0 0 24 64"
        className="h-16 w-6 overflow-visible"
        fill="none"
      >
        <path
          d={pathD}
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
          style={{ transition: "stroke 220ms ease, stroke-width 220ms ease" }}
        />
        <path
          d={arrowD}
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
          strokeLinejoin="round"
          style={{ transition: "stroke 220ms ease" }}
        />
        {active && !reduce && (
          <>
            <circle r="3.8" fill="#D97757">
              <animateMotion dur="0.9s" repeatCount="indefinite" path={pathD} />
            </circle>
            <circle r="7.5" fill="#D97757" opacity="0.24">
              <animateMotion dur="0.9s" repeatCount="indefinite" path={pathD} />
            </circle>
          </>
        )}
      </svg>
    </div>
  );
}

function MobileVerticalConnector({
  active,
  done,
}: {
  active: boolean;
  done: boolean;
}) {
  const stroke = warnaJalur(active, done);
  return (
    <div aria-hidden className="flex justify-center py-0.5 md:hidden">
      <svg viewBox="0 0 20 22" className="h-[22px] w-5" fill="none">
        <path
          d="M 10 1 L 10 18"
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
        />
        <path
          d="M 6 14 L 10 19 L 14 14"
          stroke={stroke}
          strokeWidth={active ? 2 : 1.5}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}

export default function PipelineGraph({
  status,
  metrik,
  nodeTerpilih,
  onPilihNode,
}: Props) {
  const reduce = useReducedMotion() ?? false;

  const badgePerNode: Record<NodeId, string | undefined> = {
    input: metrik.domain,
    crawl: metrik.crawlInfo,
    storage: metrik.storageInfo,
    collecting: metrik.collectingInfo,
    llm: metrik.llmInfo,
    output: metrik.outputInfo,
  };

  const edge12Active = status.crawl === "berjalan";
  const edge12Done = status.crawl === "selesai";

  const edge23Active = status.storage === "berjalan";
  const edge23Done = status.storage === "selesai";

  const edge34Active =
    status.collecting === "berjalan" ||
    (status.storage === "selesai" && status.collecting === "menunggu");
  const edge34Done = status.collecting === "selesai";

  const edge45Active = status.llm === "berjalan";
  const edge45Done = status.llm === "selesai";

  const edge56Active =
    status.output === "berjalan" ||
    (status.llm === "selesai" && status.output !== "selesai");
  const edge56Done = status.output === "selesai";

  const feedbackActive =
    Boolean(metrik.umpanBalikAktif) && status.output === "selesai";
  const feedbackDone = Boolean(metrik.umpanBalikAktif);
  const feedbackStroke = feedbackActive
    ? "#D97757"
    : feedbackDone
    ? "#788C5D"
    : "#DEDCD1";

  // Jalur balik ortogonal halus dari atas Tahap 06 (kiri bawah) -> koridor tengah -> masuk sisi kiri bawah Tahap 03 (kanan atas)
  // Tanpa menyilang jalur turun lurus 03 -> 04 di tengah kolom 5 (x=850)
  const feedbackPath =
    "M 148 64 L 148 44 Q 148 32 162 32 L 748 32 Q 762 32 762 20 L 762 5";

  const mobileEdgeStates: Array<{ active: boolean; done: boolean }> = [
    { active: edge12Active, done: edge12Done },
    { active: edge23Active, done: edge23Done },
    { active: edge34Active, done: edge34Done },
    { active: edge45Active, done: edge45Done },
    { active: edge56Active, done: edge56Done },
  ];

  return (
    <section
      aria-label="Grafik alur kerja pipeline real-time"
      className="editorial-card relative overflow-hidden p-5 sm:p-7"
    >
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Alur Eksekusi Langsung (Workflow Graph)
          </p>
          <p className="mt-0.5 text-sm text-[#30302E]">
            Alur berurutan dari Tahap 01 → 03, turun lurus ke Tahap 04, lalu lanjut ke kiri hingga Tahap 06 dan tersimpan balik ke PostgreSQL.
          </p>
        </div>
        <div className="flex items-center gap-3 font-mono text-[11px] text-[#5E5D59]">
          <span className="inline-flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-[#D97757]" /> Berjalan
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-[#788C5D]" /> Selesai
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-[#DEDCD1]" /> Menunggu
          </span>
        </div>
      </div>

      {/* Desktop: Serpentine 5-kolom x 3-baris | Mobile: Tumpukan vertikal 01 -> 06 */}
      <div className="relative grid grid-cols-1 gap-0 md:grid-cols-[minmax(0,1fr)_44px_minmax(0,1fr)_44px_minmax(0,1fr)] md:grid-rows-[auto_64px_auto]">
        {/* Konektor Desktop Horizontal Baris Atas: 01 -> 02 -> 03 */}
        <HorizontalConnector
          direction="right"
          active={edge12Active}
          done={edge12Done}
          reduce={reduce}
          gridClass="md:col-start-2 md:row-start-1"
        />
        <HorizontalConnector
          direction="right"
          active={edge23Active}
          done={edge23Done}
          reduce={reduce}
          gridClass="md:col-start-4 md:row-start-1"
        />

        {/* Koridor Tengah Desktop: Jalur Balik Putus-Putus (06 -> 03) tanpa menyilang 03 -> 04 */}
        <div
          aria-hidden
          className="pointer-events-none relative hidden md:col-start-1 md:col-end-6 md:row-start-2 md:block"
        >
          <svg
            viewBox="0 0 1000 64"
            preserveAspectRatio="none"
            className="h-full w-full overflow-visible"
            fill="none"
          >
            <path
              d={feedbackPath}
              stroke={feedbackStroke}
              strokeWidth={feedbackActive ? 1.8 : 1.4}
              strokeDasharray="5 5"
              strokeLinecap="round"
              vectorEffect="non-scaling-stroke"
              style={{ transition: "stroke 250ms ease" }}
            />
            {feedbackActive && !reduce && (
              <circle r="4" fill="#D97757">
                <animateMotion
                  dur="1.8s"
                  repeatCount="indefinite"
                  path={feedbackPath}
                />
              </circle>
            )}
          </svg>

          {/* Panah atas masuk ke sisi kiri bawah Tahap 03 (tidak melar karena fixed aspect) */}
          <svg
            viewBox="0 0 16 14"
            className="absolute top-0 left-[76.2%] h-3.5 w-4 -translate-x-1/2"
            fill="none"
          >
            <path
              d="M 3 10 L 8 3 L 13 10"
              stroke={feedbackStroke}
              strokeWidth={feedbackActive ? 1.9 : 1.5}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>

          {/* Label kecil di tengah garis balik */}
          <div className="absolute top-1/2 left-[45.5%] -translate-x-1/2 -translate-y-1/2">
            <span
              className={cn(
                "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[10px] tracking-[0.02em] transition-colors",
                feedbackActive
                  ? "border-[#EBC9B7] bg-[#FAF0EB] text-[#C6613F]"
                  : feedbackDone
                  ? "border-[#CBD8BE] bg-[#EFF4EA] text-[#4E6136]"
                  : "border-[#DEDCD1] bg-[#F5F4EF] text-[#5E5D59]"
              )}
            >
              <RotateCcw className="size-2.5" strokeWidth={1.8} />
              Simpan balik JSONB ke Data Warehouse
            </span>
          </div>
        </div>

        {/* Konektor Desktop Turun Lurus: 03 -> 04 (tepat di bawah Tahap 03) */}
        <VerticalDownConnector
          active={edge34Active}
          done={edge34Done}
          reduce={reduce}
          gridClass="md:col-start-5 md:row-start-2"
        />

        {/* Konektor Desktop Horizontal Baris Bawah (Kanan ke Kiri): 04 -> 05 -> 06 */}
        <HorizontalConnector
          direction="left"
          active={edge45Active}
          done={edge45Done}
          reduce={reduce}
          gridClass="md:col-start-4 md:row-start-3"
        />
        <HorizontalConnector
          direction="left"
          active={edge56Active}
          done={edge56Done}
          reduce={reduce}
          gridClass="md:col-start-2 md:row-start-3"
        />

        {/* 6 Node Kartu (Urutan semantik 01 -> 06 untuk mobile & screen reader) */}
        {DAFTAR_NODE.map((node, index) => {
          const st = status[node.id];
          const Icon = node.ikon;
          const info = badgePerNode[node.id];
          const isSelected = nodeTerpilih === node.id;
          const mobileNext = mobileEdgeStates[index];

          return (
            <div
              key={node.id}
              className={cn("relative z-10 flex flex-col", node.desktopGridClass)}
            >
              <motion.button
                type="button"
                onClick={() => onPilihNode(node.id)}
                initial={false}
                animate={
                  st === "berjalan" && !reduce ? { y: -2 } : { y: 0 }
                }
                transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
                className={cn(
                  "group relative flex min-h-[126px] w-full flex-1 flex-col justify-between rounded-xl border p-4 text-left transition-colors",
                  st === "berjalan"
                    ? "border-[#D97757] bg-[#FFFFFF] ring-2 ring-[#D97757]/20"
                    : st === "selesai"
                    ? "border-[#B9CAA9] bg-[#FFFFFF] hover:border-[#788C5D]"
                    : st === "gagal"
                    ? "border-[#E3B7AF] bg-[#FDF6F5]"
                    : "border-[#DEDCD1] bg-[#FAF9F5] hover:border-[#C2C0B6]",
                  isSelected && "border-[#141413]"
                )}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-[11px] font-medium tracking-[0.06em] text-[#5E5D59]">
                    TAHAP {node.nomor}
                  </span>

                  <span
                    className={cn(
                      "inline-flex size-6 items-center justify-center rounded-full border",
                      st === "berjalan"
                        ? "border-[#D97757] bg-[#FAF0EB] text-[#D97757]"
                        : st === "selesai"
                        ? "border-[#CBD8BE] bg-[#EFF4EA] text-[#4E6136]"
                        : st === "gagal"
                        ? "border-[#E8C5BE] bg-[#F9ECE9] text-[#B84A39]"
                        : "border-[#DEDCD1] bg-[#F0EEE6] text-[#87867F]"
                    )}
                  >
                    {st === "berjalan" ? (
                      <Loader2 className="size-3.5 animate-spin" aria-hidden />
                    ) : st === "selesai" ? (
                      <Check className="size-3.5" strokeWidth={2} aria-hidden />
                    ) : st === "gagal" ? (
                      <AlertCircle className="size-3.5" aria-hidden />
                    ) : (
                      <Icon className="size-3.5" strokeWidth={1.6} aria-hidden />
                    )}
                  </span>
                </div>

                <div className="mt-2">
                  <p className="text-[15px] font-medium text-[#141413]">
                    {node.judul}
                  </p>
                  <p className="mt-0.5 text-xs text-[#5E5D59]">{node.sub}</p>
                </div>

                <div className="mt-3 flex items-center justify-between border-t border-[#ECEAE1] pt-2">
                  <span className="truncate font-mono text-[11px] text-[#30302E]">
                    {info || (st === "berjalan" ? "Sedang memproses..." : "Siap")}
                  </span>
                </div>
              </motion.button>

              {mobileNext && (
                <MobileVerticalConnector
                  active={mobileNext.active}
                  done={mobileNext.done}
                />
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
