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

const DAFTAR_NODE = [
  {
    id: "input",
    nomor: "01",
    judul: "Input URL Target",
    sub: "Validasi & anti-SSRF",
    ikon: Link2,
    row: 0,
    col: 0,
  },
  {
    id: "crawl",
    nomor: "02",
    judul: "Crawler & Scanner",
    sub: "HTTP GET, IP, SSL, redirect",
    ikon: Globe,
    row: 0,
    col: 1,
  },
  {
    id: "storage",
    nomor: "03",
    judul: "Data Warehouse",
    sub: "ETL, SHA-256 & PostgreSQL",
    ikon: Database,
    row: 0,
    col: 2,
  },
  {
    id: "collecting",
    nomor: "04",
    judul: "Hasil Collecting",
    sub: "Teks bersih & info teknis",
    ikon: FileSearch,
    row: 1,
    col: 0,
  },
  {
    id: "llm",
    nomor: "05",
    judul: "Pemodelan LLM",
    sub: "Klasifikasi Gemini API",
    ikon: Cpu,
    row: 1,
    col: 1,
  },
  {
    id: "output",
    nomor: "06",
    judul: "Output & Tabel Fakta",
    sub: "Skor risiko & simpan JSONB",
    ikon: Activity,
    row: 1,
    col: 2,
  },
] as const;

function AnimatedBeamEdge({
  d,
  active,
  done,
  dashed = false,
  reduce,
  id,
}: {
  d: string;
  active: boolean;
  done: boolean;
  dashed?: boolean;
  reduce: boolean;
  id: string;
}) {
  const stroke = active ? "#D97757" : done ? "#788C5D" : "#DEDCD1";
  return (
    <g>
      <path
        id={id}
        d={d}
        fill="none"
        stroke={stroke}
        strokeWidth={active ? 2.2 : 1.5}
        strokeDasharray={dashed ? "5 5" : undefined}
        strokeLinecap="round"
        style={{ transition: "stroke 250ms ease, stroke-width 250ms ease" }}
      />
      {active && !reduce && (
        <>
          <circle r="4.5" fill="#D97757">
            <animateMotion dur="1.15s" repeatCount="indefinite" path={d} />
          </circle>
          <circle r="9" fill="#D97757" opacity="0.24">
            <animateMotion dur="1.15s" repeatCount="indefinite" path={d} />
          </circle>
        </>
      )}
    </g>
  );
}

export default function PipelineGraph({
  status,
  metrik,
  nodeTerpilih,
  onPilihNode,
}: Props) {
  const reduce = useReducedMotion() ?? false;

  const badgePerNode: Record<string, string | undefined> = {
    input: metrik.domain,
    crawl: metrik.crawlInfo,
    storage: metrik.storageInfo,
    collecting: metrik.collectingInfo,
    llm: metrik.llmInfo,
    output: metrik.outputInfo,
  };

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
            Setiap node menyala seiring aliran data asli dari crawling sampai penyimpanan balik ke PostgreSQL.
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

      {/* Desktop Workflow Graph dengan Jalur SVG & Paket Data Bergerak */}
      <div className="relative">
        {/* SVG Connectors (Desktop md+ — coordinate space 900 x 330) */}
        <svg
          aria-hidden
          viewBox="0 0 900 330"
          preserveAspectRatio="none"
          className="pointer-events-none absolute inset-0 hidden h-full w-full md:block"
        >
          {/* 01 -> 02 */}
          <AnimatedBeamEdge
            id="edge-1-2"
            d="M 272 72 L 318 72"
            active={status.crawl === "berjalan"}
            done={status.crawl === "selesai"}
            reduce={reduce}
          />
          {/* 02 -> 03 */}
          <AnimatedBeamEdge
            id="edge-2-3"
            d="M 582 72 L 628 72"
            active={status.storage === "berjalan"}
            done={status.storage === "selesai"}
            reduce={reduce}
          />
          {/* 03 -> 04 (S-curve dari kanan atas ke kiri bawah) */}
          <AnimatedBeamEdge
            id="edge-3-4"
            d="M 755 138 C 755 178, 145 152, 145 192"
            active={status.collecting === "berjalan" || (status.storage === "selesai" && status.collecting === "menunggu")}
            done={status.collecting === "selesai"}
            reduce={reduce}
          />
          {/* 04 -> 05 */}
          <AnimatedBeamEdge
            id="edge-4-5"
            d="M 272 256 L 318 256"
            active={status.llm === "berjalan"}
            done={status.llm === "selesai"}
            reduce={reduce}
          />
          {/* 05 -> 06 */}
          <AnimatedBeamEdge
            id="edge-5-6"
            d="M 582 256 L 628 256"
            active={status.output === "berjalan" || (status.llm === "selesai" && status.output !== "selesai")}
            done={status.output === "selesai"}
            reduce={reduce}
          />
          {/* Feedback Dashed Arc: 06 Output -> kembali ke 03 Data Warehouse */}
          <AnimatedBeamEdge
            id="edge-6-3-return"
            d="M 885 256 C 900 210, 900 118, 885 72"
            active={Boolean(metrik.umpanBalikAktif) && status.output === "selesai"}
            done={Boolean(metrik.umpanBalikAktif)}
            dashed
            reduce={reduce}
          />
        </svg>

        <ol className="relative z-10 grid list-none gap-4 p-0 md:grid-cols-3 md:gap-x-12 md:gap-y-14">
          {DAFTAR_NODE.map((node) => {
            const st = status[node.id];
            const Icon = node.ikon;
            const info = badgePerNode[node.id];
            const isSelected = nodeTerpilih === node.id;

            return (
              <li key={node.id}>
                <motion.button
                  type="button"
                  onClick={() => onPilihNode(node.id)}
                  initial={false}
                  animate={
                    st === "berjalan" && !reduce
                      ? { y: -2 }
                      : { y: 0 }
                  }
                  transition={{ duration: 0.22, ease: [0.16, 1, 0.3, 1] }}
                  className={cn(
                    "group relative flex min-h-[124px] w-full flex-col justify-between rounded-xl border p-4 text-left transition-colors",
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
                    <p className="text-[15px] font-medium text-[#141413]">{node.judul}</p>
                    <p className="mt-0.5 text-xs text-[#5E5D59]">{node.sub}</p>
                  </div>

                  <div className="mt-3 flex items-center justify-between border-t border-[#ECEAE1] pt-2">
                    <span className="truncate font-mono text-[11px] text-[#30302E]">
                      {info || (st === "berjalan" ? "Sedang memproses..." : "Siap")}
                    </span>
                  </div>
                </motion.button>
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}
