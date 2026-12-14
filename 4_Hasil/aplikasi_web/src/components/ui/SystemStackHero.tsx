"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import type { MouseEvent, PointerEvent as ReactPointerEvent, ReactNode, SVGProps } from "react";
import {
  LazyMotion,
  animate,
  domAnimation,
  m,
  useInView,
  useMotionValue,
  useReducedMotion,
  useSpring,
  useTransform,
} from "motion/react";
import type { MotionValue } from "motion/react";
import {
  ArrowRight,
  BarChart3,
  Cpu,
  Database,
  Globe,
  Layers,
  MousePointer2,
  ShieldCheck,
} from "lucide-react";
import { cn } from "@/lib/cn";
import { formatAngka } from "@/lib/format";

// =============================================================================
// ISOMETRIC GEOMETRY (Adapted from STACK.md to DESIGN-CLAUDE.md Terracotta #D97757)
// =============================================================================
const ISO_X = 0.866;
const ISO_Y = 0.5;
const CX = 500;
const CY = 500;
const RING_FLATTEN = 0.57;
const RING_RX = [395, 515] as const;
const ARTBOARD = 1000;
const CLAY = "#D97757";
const EASE = [0.22, 1, 0.36, 1] as const;

type SlabType = { half: number; radius: number; top: number; depth: number };
type Point = [number, number];

const BASE: SlabType = { half: 168, radius: 40, top: 475, depth: 34 };
const SEAM_GAP = 9;
const MID: SlabType = { half: 151, radius: 36, top: BASE.top - SEAM_GAP - 28, depth: 28 };
const CAP: SlabType = { half: 101, radius: 28, top: MID.top - 14, depth: 14 };

const PLATE_SLABS: SlabType[] = [
  { ...BASE, top: BASE.top + 17, depth: 17 },
  { ...BASE, top: BASE.top, depth: 17 },
  MID,
  { ...CAP, top: CAP.top + 7, depth: 7 },
  { ...CAP, top: CAP.top, depth: 7 },
];

const AI_PLATE = 2;

const EXPLODE = {
  spring: { stiffness: 105, damping: 25, mass: 1 },
  gap: 94,
  aiLift: 12,
  topPlateY: 228,
  stagger: 0.05,
  scales: [0.63, 0.62, 0.7, 1.07, 1.06],
};

const STAGE_CARDS = {
  left: { edge: -1, width: 32 },
  right: { edge: -1, width: 32 },
  restInset: 10,
  outward: 2,
  beadSeconds: 1.7,
};

// 5 Lapisan Nyata Sistem Penelitian Skripsi (Bawah ke Atas)
const STAGES = [
  {
    title: "1. Data Collecting",
    items: ["Go VPS", "YouTube", "6 Feed Publik"],
    tag: "107K+ Crawl",
    icon: Globe,
    side: "right" as const,
  },
  {
    title: "2. Data Warehouse",
    items: ["PostgreSQL 16", "ETL", "SHA-256"],
    tag: "Star Schema",
    icon: Database,
    side: "left" as const,
  },
  {
    title: "3. Pemodelan LLM",
    items: ["Gemini 3.5 / 3.1", "JSON 9 Kategori"],
    tag: "Lapisan Inti",
    icon: Cpu,
    side: "right" as const,
    main: true,
  },
  {
    title: "4. Data Mart Bersih",
    items: ["31.955 Aktif", "Audit Imputation"],
    tag: "Siap Model",
    icon: Layers,
    side: "left" as const,
  },
  {
    title: "5. Hasil & Penyajian",
    items: ["Tabel Fakta", "BAB IV", "Portal Web"],
    tag: "Output Akhir",
    icon: BarChart3,
    side: "right" as const,
  },
];

const TARGET_TOPS = PLATE_SLABS.map(
  (_, i) =>
    EXPLODE.topPlateY +
    (PLATE_SLABS.length - 1 - i) * EXPLODE.gap -
    (i === AI_PLATE ? EXPLODE.aiLift : 0)
);
const TRAVEL = PLATE_SLABS.map((slab, i) => TARGET_TOPS[i] - slab.top);

const clamp = (v: number) => Math.min(1, Math.max(0, v));
const round = (n: number) => Math.round(n * 100) / 100;
const project = (x: number, y: number, cx = CX, cy = CY): Point => [
  cx + (x - y) * ISO_X,
  cy + (x + y) * ISO_Y,
];

const footprint = (half: number, radius: number, steps = 14): Point[] => {
  const r = Math.min(radius, half);
  const c = half - r;
  const corners: [number, number, number][] = [
    [c, c, 0],
    [-c, c, 90],
    [-c, -c, 180],
    [c, -c, 270],
  ];
  const pts: Point[] = [];
  for (const [ox, oy, start] of corners) {
    for (let i = 0; i <= steps; i++) {
      const a = ((start + (90 * i) / steps) * Math.PI) / 180;
      pts.push([ox + r * Math.cos(a), oy + r * Math.sin(a)]);
    }
  }
  return pts;
};

const toPath = (pts: Point[]) =>
  `M${pts.map(([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`).join("L")}Z`;

const topPath = (slab: SlabType, inset = 0, cx = CX, dy = 0) => {
  const half = slab.half - inset;
  const radius = Math.max(slab.radius - inset, 1);
  return toPath(footprint(half, radius).map(([x, y]) => project(x, y, cx, slab.top + dy)));
};

const hull = (points: Point[]): Point[] => {
  const pts = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o: Point, a: Point, b: Point) =>
    (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const build = (list: Point[]) => {
    const out: Point[] = [];
    for (const p of list) {
      while (out.length >= 2 && cross(out[out.length - 2], out[out.length - 1], p) <= 0) out.pop();
      out.push(p);
    }
    out.pop();
    return out;
  };
  return [...build(pts), ...build([...pts].reverse())];
};

const bodyPath = (slab: SlabType, inset = 0) => {
  const half = slab.half - inset;
  const radius = Math.max(slab.radius - inset, 1);
  const outline = footprint(half, radius);
  const upper = outline.map(([x, y]) => project(x, y, CX, slab.top));
  const lower = outline.map(([x, y]) => project(x, y, CX, slab.top + slab.depth));
  return toPath(hull([...upper, ...lower]));
};

const facePoint = (slab: SlabType, side: "left" | "right", u: number, v: number): Point => {
  const { half, top, depth } = slab;
  if (side === "left") {
    const [x, y] = project(-half + 2 * half * u, half, CX, top);
    return [x, y + depth * v];
  }
  const [x, y] = project(half, half - 2 * half * u, CX, top);
  return [x, y + depth * v];
};

const FACE_MATRIX = {
  left: `${ISO_X} ${ISO_Y} 0 1`,
  right: `${ISO_X} ${-ISO_Y} 0 1`,
  top: `${ISO_X} ${ISO_Y} ${-ISO_X} ${ISO_Y}`,
};

const ringPoint = (rx: number, angleDeg: number): Point => {
  const a = (angleDeg * Math.PI) / 180;
  return [round(CX + rx * Math.cos(a)), round(CY + rx * RING_FLATTEN * Math.sin(a))];
};

const ringPath = (rx: number) => {
  const ry = rx * RING_FLATTEN;
  return `M${CX + rx} ${CY}A${rx} ${ry} 0 1 1 ${CX - rx} ${CY}A${rx} ${ry} 0 1 1 ${CX + rx} ${CY}Z`;
};

const plateProgress = (i: number, p: number) => {
  const delay = Math.abs(i - AI_PLATE) * EXPLODE.stagger;
  return clamp((p - delay) / (1 - delay));
};
const plateY = (i: number, p: number) => TRAVEL[i] * plateProgress(i, p);
const plateScale = (i: number, p: number) => 1 + (EXPLODE.scales[i] - 1) * plateProgress(i, p);
const tipOffset = (i: number) => {
  const { half, radius } = PLATE_SLABS[i];
  return 0.866 * (2 * half - 0.586 * radius) * EXPLODE.scales[i];
};
const tipX = (i: number, side: "left" | "right") =>
  CX + (side === "right" ? 1 : -1) * tipOffset(i);
const cornerY = (i: number) => TARGET_TOPS[i] + PLATE_SLABS[i].depth / 2;

// =============================================================================
// SVG PARTS
// =============================================================================
const LEAF = "M11 0H19A3 3 0 0 1 22 3V11A11 11 0 0 1 11 22H3A3 3 0 0 1 0 19V11A11 11 0 0 1 11 0Z";
const TURNS = [0, 90, 180, 270];

function EmblemLeaves({ fill, stroke }: { fill: string; stroke?: string }) {
  return (
    <>
      {TURNS.map((turn) => (
        <path
          key={turn}
          d={LEAF}
          transform={`rotate(${turn}) translate(-25 -25)`}
          fill={fill}
          stroke={stroke}
          strokeWidth={stroke ? 0.6 : undefined}
        />
      ))}
    </>
  );
}

function CoreDefs() {
  return (
    <defs>
      <linearGradient id="n3-side" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#F5F4EF" />
        <stop offset="0.46" stopColor="#ECEAE1" />
        <stop offset="0.5" stopColor="#DEDCD1" />
        <stop offset="1" stopColor="#E6E4DA" />
      </linearGradient>
      <linearGradient id="n3-side-shade" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0.45" stopColor="#5E5D59" stopOpacity="0" />
        <stop offset="1" stopColor="#5E5D59" stopOpacity="0.14" />
      </linearGradient>
      <linearGradient id="n3-bevel" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#FFFFFF" />
        <stop offset="1" stopColor="#E8E6DC" />
      </linearGradient>
      <linearGradient id="n3-top" x1="0.1" y1="0" x2="0.9" y2="1">
        <stop offset="0" stopColor="#FFFFFF" />
        <stop offset="1" stopColor="#F5F4EF" />
      </linearGradient>
      <linearGradient id="n3-inlay" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#F0EEE6" />
        <stop offset="1" stopColor="#FFFFFF" />
      </linearGradient>
      <linearGradient id="n3-seam" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#EBC9B7" />
        <stop offset="0.5" stopColor={CLAY} />
        <stop offset="1" stopColor="#E5A287" />
      </linearGradient>
      <linearGradient id="n3-slot" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#5E5D59" />
        <stop offset="1" stopColor="#87867F" />
      </linearGradient>
      <linearGradient id="n3-logo-top" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#E99B7F" />
        <stop offset="0.55" stopColor={CLAY} />
        <stop offset="1" stopColor="#C6613F" />
      </linearGradient>
      <clipPath id="n3-mark-clip">
        <EmblemLeaves fill="#000" />
      </clipPath>
      <radialGradient id="n3-hole" cx="0.5" cy="0.4" r="0.7">
        <stop offset="0" stopColor="#DEDCD1" />
        <stop offset="1" stopColor="#F5F4EF" />
      </radialGradient>
      <filter id="n3-blur-sm" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur stdDeviation="3.5" />
      </filter>
      <filter id="n3-blur-glow" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur stdDeviation="9" />
      </filter>
      <filter id="n3-blur-spill" x="-40%" y="-40%" width="180%" height="180%">
        <feGaussianBlur stdDeviation="18" />
      </filter>
    </defs>
  );
}

function FaceMark({
  slab,
  side,
  u,
  v,
  w,
  h,
  fill,
  glow,
}: {
  slab: SlabType;
  side: "left" | "right";
  u: number;
  v: number;
  w: number;
  h: number;
  fill: string;
  glow?: boolean;
}) {
  const [x, y] = facePoint(slab, side, u, v);
  return (
    <g transform={`translate(${x.toFixed(2)} ${y.toFixed(2)}) matrix(${FACE_MATRIX[side]} 0 0)`}>
      {glow && (
        <rect
          x={-w / 2 - 2}
          y={-h / 2 - 3}
          width={w + 4}
          height={h + 6}
          rx={h}
          fill={fill}
          filter="url(#n3-blur-sm)"
          opacity="0.7"
        />
      )}
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h / 2} fill={fill} />
    </g>
  );
}

function PanelLine({ slab, side, v }: { slab: SlabType; side: "left" | "right"; v: number }) {
  const [x1, y1] = facePoint(slab, side, 0.14, v);
  const [x2, y2] = facePoint(slab, side, 0.86, v);
  return <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#A8A69E" strokeWidth="0.9" opacity="0.5" />;
}

function Fastener({ slab, x, y }: { slab: SlabType; x: number; y: number }) {
  const [px, py] = project(x, y, CX, slab.top);
  return (
    <g transform={`translate(${px.toFixed(2)} ${py.toFixed(2)}) matrix(${FACE_MATRIX.top} 0 0)`}>
      <circle r="6" fill="url(#n3-hole)" stroke="#C2C0B6" strokeWidth="1" />
    </g>
  );
}

function SlabBody({ slab }: { slab: SlabType }) {
  return (
    <g>
      <path d={bodyPath(slab)} fill="url(#n3-side)" />
      <path d={bodyPath(slab)} fill="url(#n3-side-shade)" />
      <path d={bodyPath(slab)} fill="none" stroke="#CFCBC1" strokeWidth="1" opacity="0.85" />
    </g>
  );
}

function SlabTop({ slab, groove }: { slab: SlabType; groove?: number }) {
  return (
    <g>
      <path d={topPath(slab)} fill="url(#n3-bevel)" stroke="#DEDCD1" strokeWidth="1" />
      <path d={topPath(slab, 4.5)} fill="url(#n3-top)" stroke="#fff" strokeWidth="1" />
      {groove !== undefined && (
        <path d={topPath(slab, groove)} fill="none" stroke="#DEDCD1" strokeWidth="1.2" />
      )}
    </g>
  );
}

const LOGO_SIDE = ["#9E462A", "#B15233", "#C15D3B", "#CD6745", "#D5704E", "#D97757"];

function CoreLogo({ x, y }: { x: number; y: number }) {
  const plane = (lift: number) =>
    `translate(${x} ${y - lift}) matrix(${FACE_MATRIX.top} 0 0) scale(1.38)`;
  return (
    <g>
      <g transform={`${plane(0)} translate(2.4 2.4)`} opacity="0.2" filter="url(#n3-blur-sm)">
        <EmblemLeaves fill="#5E5D59" />
      </g>
      {LOGO_SIDE.map((fill, k) => (
        <g key={fill} transform={plane(k)}>
          <EmblemLeaves fill={fill} />
        </g>
      ))}
      <g transform={plane(LOGO_SIDE.length)}>
        <rect x="-27" y="-27" width="54" height="54" fill="url(#n3-logo-top)" clipPath="url(#n3-mark-clip)" />
        <EmblemLeaves fill="none" stroke="#F4D3C4" />
      </g>
    </g>
  );
}

function CoreRest(props: SVGProps<SVGSVGElement>) {
  const seam: SlabType = {
    half: MID.half - 2,
    radius: MID.radius - 2,
    top: MID.top + MID.depth - 1,
    depth: SEAM_GAP + 1,
  };
  return (
    <svg viewBox="0 0 1000 1000" role="img" aria-label="Arsitektur 5 lapis sistem" {...props}>
      <CoreDefs />
      <SlabBody slab={BASE} />
      <SlabTop slab={BASE} groove={10} />
      <PanelLine slab={BASE} side="left" v={0.3} />
      <PanelLine slab={BASE} side="right" v={0.3} />
      <FaceMark slab={BASE} side="right" u={0.5} v={0.62} w={4.5} h={4.5} fill="url(#n3-slot)" />
      <FaceMark slab={BASE} side="right" u={0.58} v={0.62} w={4.5} h={4.5} fill="url(#n3-slot)" />
      <FaceMark slab={BASE} side="left" u={0.34} v={0.62} w={4.5} h={4.5} fill="url(#n3-slot)" />

      <g className="n3-seam-pulse">
        <path
          d={topPath(MID, 4, CX, BASE.top - MID.top)}
          fill={CLAY}
          opacity="0.22"
          filter="url(#n3-blur-spill)"
        />
        <path d={bodyPath(seam)} fill={CLAY} opacity="0.55" filter="url(#n3-blur-glow)" />
      </g>
      <path d={bodyPath(seam)} fill="url(#n3-seam)" />

      <SlabBody slab={MID} />
      <SlabTop slab={MID} groove={11} />
      <PanelLine slab={MID} side="left" v={0.78} />
      <PanelLine slab={MID} side="right" v={0.78} />
      <FaceMark slab={MID} side="left" u={0.62} v={0.42} w={34} h={7} fill="url(#n3-slot)" />
      <FaceMark slab={MID} side="right" u={0.66} v={0.42} w={22} h={4.5} fill="url(#n3-slot)" />
      <g className="n3-seam-pulse">
        <FaceMark slab={MID} side="left" u={0.2} v={0.42} w={7} h={2.6} fill={CLAY} glow />
      </g>
      <Fastener slab={MID} x={0} y={-MID.half + 28} />
      <Fastener slab={MID} x={-MID.half + 28} y={0} />
      <Fastener slab={MID} x={MID.half - 28} y={0} />
      <Fastener slab={MID} x={0} y={MID.half - 28} />

      <SlabBody slab={CAP} />
      <SlabTop slab={CAP} />
      <path d={topPath(CAP, 19)} fill="url(#n3-inlay)" stroke="#DEDCD1" strokeWidth="1.2" />
      <CoreLogo x={CX} y={CAP.top} />
    </svg>
  );
}

const SKIRT = [0, 4, 0, 10, 10];

function Plate({
  index,
  progress,
  children,
}: {
  index: number;
  progress: MotionValue<number>;
  children: ReactNode;
}) {
  const y = useTransform(progress, (v) => plateY(index, v));
  const scale = useTransform(progress, (v) => plateScale(index, v));
  const apart = useTransform(progress, (v) => plateProgress(index, v));
  const shadow = useTransform(apart, (v) => v * 0.14);
  const slab = PLATE_SLABS[index];
  const skirt = SKIRT[index];
  return (
    <m.g style={{ y, scale }}>
      {index > 0 && (
        <m.path
          d={topPath(slab, -6, CX, slab.depth + 34)}
          fill="#5E5D59"
          filter="url(#n3-blur-spill)"
          style={{ opacity: shadow }}
        />
      )}
      {skirt > 0 && (
        <m.g style={{ opacity: apart }}>
          <SlabBody slab={{ ...slab, top: slab.top + slab.depth - 1, depth: skirt + 1 }} />
        </m.g>
      )}
      {children}
    </m.g>
  );
}

function PlateNumber({ slab, n, main = false }: { slab: SlabType; n: number; main?: boolean }) {
  const k = slab.half * 0.56;
  const [x, y] = project(k, k, CX, slab.top);
  const plane = `matrix(${FACE_MATRIX.top} 0 0) rotate(-45)`;
  const label = String(n).padStart(2, "0");
  return (
    <g transform={`translate(${x.toFixed(2)} ${y.toFixed(2)})`} aria-hidden>
      <text
        textAnchor="middle"
        dominantBaseline="central"
        fontSize={24}
        fontWeight={500}
        letterSpacing={2}
        transform={`translate(0 0.9) ${plane}`}
        fill="#FFFFFF"
        opacity="0.95"
      >
        {label}
      </text>
      <text
        textAnchor="middle"
        dominantBaseline="central"
        fontSize={24}
        fontWeight={500}
        letterSpacing={2}
        transform={plane}
        fill={main ? CLAY : "#C2C0B6"}
      >
        {label}
      </text>
    </g>
  );
}

function CoreExploded({
  progress,
  ...props
}: SVGProps<SVGSVGElement> & { progress: MotionValue<number> }) {
  const strongGlow = useTransform(progress, (v) => clamp((v - 0.4) / 0.5) * 0.55);
  const on = useTransform(progress, (v) => clamp((v - 0.5) / 0.4));
  const rim = useTransform(on, (v) => v * 0.85);
  const halo = useTransform(on, (v) => v * 0.5);
  const seam = {
    half: MID.half - 2,
    radius: MID.radius - 2,
    top: MID.top + MID.depth - 1,
    depth: SEAM_GAP + 1,
  };

  return (
    <svg viewBox="0 0 1000 1000" aria-hidden {...props}>
      <CoreDefs />
      <Plate index={0} progress={progress}>
        <SlabBody slab={PLATE_SLABS[0]} />
        <SlabTop slab={PLATE_SLABS[0]} groove={10} />
        <PlateNumber slab={PLATE_SLABS[0]} n={1} />
      </Plate>
      <Plate index={1} progress={progress}>
        <SlabBody slab={PLATE_SLABS[1]} />
        <SlabTop slab={PLATE_SLABS[1]} groove={10} />
        <PlateNumber slab={PLATE_SLABS[1]} n={2} />
      </Plate>
      <Plate index={AI_PLATE} progress={progress}>
        <g className="n3-seam-pulse">
          <path d={bodyPath(seam)} fill={CLAY} opacity="0.55" filter="url(#n3-blur-glow)" />
        </g>
        <m.path d={bodyPath(seam)} fill={CLAY} filter="url(#n3-blur-glow)" style={{ opacity: strongGlow }} />
        <path d={bodyPath(seam)} fill="url(#n3-seam)" />
        <SlabBody slab={MID} />
        <SlabTop slab={MID} groove={11} />
        <PlateNumber slab={MID} n={3} main />
        <g transform={`translate(${CX} ${MID.top}) matrix(${FACE_MATRIX.top} 0 0)`}>
          <m.circle r="54" fill="none" stroke={CLAY} strokeWidth="1.4" style={{ opacity: rim }} />
          <m.circle r="36" fill="none" stroke={CLAY} strokeWidth="1" strokeDasharray="3 6" style={{ opacity: halo }} />
          <m.circle r="8" fill={CLAY} style={{ opacity: rim }} />
        </g>
      </Plate>
      <Plate index={3} progress={progress}>
        <SlabBody slab={PLATE_SLABS[3]} />
        <SlabTop slab={PLATE_SLABS[3]} />
        <PlateNumber slab={PLATE_SLABS[3]} n={4} />
      </Plate>
      <Plate index={4} progress={progress}>
        <SlabBody slab={PLATE_SLABS[4]} />
        <SlabTop slab={PLATE_SLABS[4]} />
        <CoreLogo x={CX} y={CAP.top} />
      </Plate>
    </svg>
  );
}

const ORBIT_NODES = [
  { ring: 0, angle: 20, size: 6.5 },
  { ring: 0, angle: 120, size: 5.5 },
  { ring: 0, angle: 230, size: 7 },
  { ring: 1, angle: 65, size: 5.5 },
  { ring: 1, angle: 165, size: 7 },
  { ring: 1, angle: 280, size: 6 },
] as const;

function OrbitalParticles({
  half,
  animateMotion,
  paused,
  ...props
}: SVGProps<SVGSVGElement> & { half: "back" | "front"; animateMotion: boolean; paused: boolean }) {
  const ref = useRef<SVGSVGElement>(null);
  useEffect(() => {
    const svg = ref.current;
    if (!svg) return;
    if (paused) svg.pauseAnimations();
    else svg.unpauseAnimations();
  }, [paused]);

  return (
    <svg ref={ref} viewBox="0 0 1000 1000" aria-hidden {...props}>
      <defs>
        <clipPath id={`n3-clip-${half}`}>
          {half === "back" ? (
            <rect x="-200" y="-200" width="1400" height={CY + 200} />
          ) : (
            <rect x="-200" y={CY} width="1400" height="700" />
          )}
        </clipPath>
        <linearGradient id={`n3-bead-${half}`} x1="0.15" y1="0.1" x2="0.85" y2="0.95">
          <stop offset="0" stopColor="#F5DDD2" />
          <stop offset="0.5" stopColor={CLAY} />
          <stop offset="1" stopColor="#B84A39" />
        </linearGradient>
      </defs>
      <g clipPath={`url(#n3-clip-${half})`}>
        {ORBIT_NODES.map((node, i) => {
          const rx = RING_RX[node.ring];
          const [x, y] = ringPoint(rx, node.angle);
          const dur = node.ring === 0 ? 72 : 98;
          const reverse = node.ring === 1;
          const start = node.angle / 360;
          const begin = -dur * (reverse ? 1 - start : start);
          return (
            <g key={i} transform={animateMotion ? undefined : `translate(${x.toFixed(1)} ${y.toFixed(1)})`}>
              <circle r={node.size} fill={`url(#n3-bead-${half})`} opacity="0.92" />
              <circle cx={-node.size * 0.25} cy={-node.size * 0.28} r={node.size * 0.28} fill="#FFFFFF" opacity="0.8" />
              {animateMotion && (
                <animateMotion
                  dur={`${dur}s`}
                  begin={`${begin}s`}
                  repeatCount="indefinite"
                  path={ringPath(rx)}
                  {...(reverse && { keyPoints: "1;0", keyTimes: "0;1", calcMode: "linear" })}
                />
              )}
            </g>
          );
        })}
      </g>
    </svg>
  );
}

function StageConnector({
  plate,
  card,
  y,
  side,
  index,
  main,
  lit,
  active,
  progress,
}: {
  plate: number;
  card: number;
  y: number;
  side: "left" | "right";
  index: number;
  main: boolean;
  lit: boolean;
  active: boolean;
  progress: MotionValue<number>;
}) {
  const dir = side === "right" ? 1 : -1;
  const plateX = plate + dir * 7;
  const nodeX = card - dir * 10;

  const show = useTransform(progress, [0.52, 0.88], [0, 1]);
  const t = useMotionValue(0);
  const beadX = useTransform(t, (k) => nodeX + (plateX - nodeX) * k);
  const beadOpacity = useTransform([t, show], ([k, s]: number[]) => s * Math.sin(Math.PI * k));

  useEffect(() => {
    if (!active) return;
    const controls = animate(t, [0, 1], {
      duration: STAGE_CARDS.beadSeconds,
      ease: "easeInOut",
      repeat: Infinity,
      repeatDelay: 1.3,
      delay: 0.4 + index * 0.22,
    });
    return () => {
      controls.stop();
      t.set(0);
    };
  }, [active, index, t]);

  return (
    <m.svg
      aria-hidden
      viewBox={`0 0 ${ARTBOARD} ${ARTBOARD}`}
      style={{ opacity: show }}
      className="pointer-events-none absolute inset-0 size-full overflow-visible"
    >
      <line x1={plateX} x2={nodeX} y1={y} y2={y} stroke="#C2C0B6" strokeWidth="1" />
      <m.line
        x1={plateX}
        x2={nodeX}
        y1={y}
        y2={y}
        stroke={CLAY}
        strokeWidth="1.3"
        initial={false}
        animate={{ opacity: lit ? 0.95 : 0 }}
        transition={{ duration: 0.2 }}
      />
      <circle cx={plateX} cy={y} r="2.5" fill="#87867F" />
      <circle cx={nodeX} cy={y} r={main ? 9 : 7} fill={CLAY} opacity={lit || main ? 0.2 : 0.12} />
      <circle cx={nodeX} cy={y} r="3.4" fill={CLAY} />
      <m.circle cx={beadX} cy={y} r="2.6" fill={CLAY} style={{ opacity: beadOpacity }} />
    </m.svg>
  );
}

function FloorGrid({ id, stroke = "#DEDCD1", strokeWidth = 0.8, className }: { id: string; stroke?: string; strokeWidth?: number; className?: string }) {
  return (
    <svg aria-hidden width="100%" height="100%" className={className}>
      <defs>
        <pattern id={id} width={84} height={48} patternUnits="userSpaceOnUse">
          <path d="M0 24L42 0L84 24M0 24L42 48L84 24" fill="none" stroke={stroke} strokeWidth={strokeWidth} />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#${id})`} />
    </svg>
  );
}

function HeroFloor() {
  const ref = useRef<HTMLDivElement>(null);
  const spotRef = useRef<HTMLDivElement>(null);
  const litRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    const spot = spotRef.current;
    const lit = litRef.current;
    const section = el?.parentElement;
    if (!el || !spot || !lit || !section) return;

    const resize = new ResizeObserver(([entry]) => {
      lit.style.width = `${entry.contentRect.width}px`;
      lit.style.height = `${entry.contentRect.height}px`;
    });
    resize.observe(section);

    let frame = 0;
    const SPOT = 320;
    const onMove = (e: PointerEvent) => {
      if (e.pointerType !== "mouse") return;
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const box = section.getBoundingClientRect();
        const x = e.clientX - box.left - SPOT / 2;
        const y = e.clientY - box.top - SPOT / 2;
        spot.style.transform = `translate3d(${x}px, ${y}px, 0)`;
        lit.style.transform = `translate3d(${-x}px, ${-y}px, 0)`;
        el.dataset.spot = "on";
      });
    };
    const onLeave = () => {
      cancelAnimationFrame(frame);
      el.dataset.spot = "off";
    };

    section.addEventListener("pointermove", onMove);
    section.addEventListener("pointerleave", onLeave);
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      section.removeEventListener("pointermove", onMove);
      section.removeEventListener("pointerleave", onLeave);
    };
  }, []);

  return (
    <div ref={ref} aria-hidden data-spot="off" className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
      <FloorGrid id="n3-floor-base" className="n3-floor absolute inset-0" />
      <div ref={spotRef} style={{ width: 320, height: 320 }} className="n3-floor-spot">
        <div ref={litRef} className="n3-floor-lit">
          <FloorGrid id="n3-floor-lit" stroke={CLAY} strokeWidth={1} className="block size-full" />
        </div>
      </div>
    </div>
  );
}

function FlipLabel({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <span className="n3-flip-box">
      <span className={cn("n3-flip-face", className)}>{children}</span>
      <span aria-hidden className={cn("n3-flip-face n3-flip-back", className)}>
        {children}
      </span>
    </span>
  );
}

const subscribeVis = (cb: () => void) => {
  document.addEventListener("visibilitychange", cb);
  return () => document.removeEventListener("visibilitychange", cb);
};

interface Props {
  totalCrawl: number;
  totalMartBersih: number;
  totalLlm: number;
  onKlikUjiUrl: () => void;
  onKlikVisualisasi: () => void;
}

export default function SystemStackHero({
  totalCrawl,
  totalMartBersih,
  totalLlm,
  onKlikUjiUrl,
  onKlikVisualisasi,
}: Props) {
  const [open, setOpen] = useState(false);
  const [hovered, setHovered] = useState<number | null>(null);
  const pointerType = useRef("mouse");
  const visualRef = useRef<HTMLDivElement>(null);

  const reduce = useReducedMotion() ?? false;
  const onScreen = useInView(visualRef, { initial: true, margin: "40px" });
  const pageVisible = useSyncExternalStore(subscribeVis, () => !document.hidden, () => true);

  const px = useMotionValue(0);
  const py = useMotionValue(0);
  const x = useSpring(px, { stiffness: 55, damping: 18, mass: 0.9 });
  const y = useSpring(py, { stiffness: 55, damping: 18, mass: 0.9 });
  const rotateY = useTransform(x, (v) => v * 3.2);

  const target = useMotionValue(0);
  const progress = useSpring(target, reduce ? { duration: 0.01 } : EXPLODE.spring);
  const rotateX = useTransform([y, progress], ([v, p]: number[]) => v * -3.2 + p * 4);
  const restOpacity = useTransform(progress, [0, 0.04], [1, 0]);
  const explodedOpacity = useTransform(progress, [0, 0.03], [0, 1]);
  const orbitOpacity = useTransform(progress, [0, 0.6], [1, 0.16]);
  const hintOpacity = useTransform(progress, [0, 0.22], [1, 0]);
  const ringTx = useTransform(x, (v) => v * 10);
  const ringTy = useTransform(y, (v) => v * 10);

  const beadsPaused = open || !onScreen || !pageVisible;

  useEffect(() => {
    target.set(open ? 1 : 0);
  }, [open, target]);

  const floorShadow = { ...BASE, top: BASE.top + BASE.depth + 28 };

  return (
    <LazyMotion features={domAnimation}>
      <section className="relative isolate overflow-hidden rounded-[20px] border border-[#DEDCD1] bg-[#FAF9F5] px-6 py-10 sm:px-10 lg:py-12">
        <HeroFloor />

        <div className="grid items-center gap-8 lg:grid-cols-12 lg:gap-10">
          {/* Kolom Kiri (5 kolom): Editorial Serif Headline ala DESIGN-CLAUDE.md */}
          <div className="lg:col-span-5">
            <p className="flex items-center gap-2.5 text-xs font-semibold uppercase tracking-[0.08em] text-[#5E5D59]">
              <span
                aria-hidden
                className="inline-block size-2 rounded-full bg-[#D97757] shadow-[0_0_0_4px_rgba(217,119,87,0.16)]"
              />
              Riset Data Warehouse &amp; Klasifikasi LLM
            </p>

            <h1 className="font-serif-editorial mt-5 text-[38px] font-normal leading-[1.08] tracking-[-0.025em] text-[#141413] sm:text-[46px] lg:text-[50px]">
              Arsitektur deteksi situs ilegal dari{" "}
              <span className="italic text-[#D97757]">big data</span> ke putusan semantik.
            </h1>

            <p className="mt-5 max-w-[54ch] text-[15.5px] leading-[1.65] text-[#30302E]">
              Arahkan kursor pada tumpukan arsitektur di samping untuk melihat lima lapisan
              sistem secara rinci, atau masukkan URL nyata di bawah untuk menguji proses
              crawling, PostgreSQL, dan Gemini API secara langsung.
            </p>

            <div className="mt-7 flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={onKlikUjiUrl}
                className="n3-flip btn-clay inline-flex h-11 items-center gap-2"
              >
                <FlipLabel className="gap-2">
                  <span>Uji URL Langsung</span>
                  <ArrowRight className="size-4" strokeWidth={1.75} aria-hidden />
                </FlipLabel>
              </button>
              <button
                type="button"
                onClick={onKlikVisualisasi}
                className="n3-flip btn-secondary inline-flex h-11 items-center gap-2 bg-[#FAF9F5]/80"
              >
                <FlipLabel className="gap-2">
                  <span>Telusuri 30% Data Bersih</span>
                </FlipLabel>
              </button>
            </div>

            {/* Metrik Nyata dari PostgreSQL (bukan angka fiktif!) */}
            <dl className="mt-9 grid grid-cols-3 border-t border-[#DEDCD1] pt-5">
              <div className="pr-3">
                <dt className="text-[11px] font-medium uppercase tracking-[0.05em] text-[#5E5D59]">
                  Rekaman Crawl
                </dt>
                <dd className="mt-1 font-mono text-lg font-medium tabular-nums text-[#141413]">
                  {formatAngka(totalCrawl)}
                </dd>
              </div>
              <div className="border-l border-[#DEDCD1] px-3">
                <dt className="text-[11px] font-medium uppercase tracking-[0.05em] text-[#5E5D59]">
                  Mart Bersih
                </dt>
                <dd className="mt-1 font-mono text-lg font-medium tabular-nums text-[#788C5D]">
                  {formatAngka(totalMartBersih)}
                </dd>
              </div>
              <div className="border-l border-[#DEDCD1] pl-3">
                <dt className="text-[11px] font-medium uppercase tracking-[0.05em] text-[#5E5D59]">
                  Analisis LLM
                </dt>
                <dd className="mt-1 font-mono text-lg font-medium tabular-nums text-[#D97757]">
                  {formatAngka(totalLlm)}
                </dd>
              </div>
            </dl>
          </div>

          {/* Kolom Kanan (7 kolom): Tumpukan Isometrik 5 Lapis yang Mekar saat Hover/Tap */}
          <div className="lg:col-span-7">
            <div
              ref={visualRef}
              onPointerMove={(e: ReactPointerEvent<HTMLDivElement>) => {
                if (reduce || e.pointerType !== "mouse") return;
                const box = e.currentTarget.getBoundingClientRect();
                px.set(((e.clientX - box.left) / box.width - 0.5) * 2);
                py.set(((e.clientY - box.top) / box.height - 0.5) * 2);
              }}
              onPointerLeave={() => {
                px.set(0);
                py.set(0);
                setOpen(false);
                setHovered(null);
              }}
              className="@container relative mx-auto aspect-[1.06/1] w-full max-w-[640px]"
            >
              <div aria-hidden className="n3-halo pointer-events-none absolute inset-[8%]" />

              {/* Orbit & Partikel Belakang */}
              <m.div
                style={{ x: ringTx, y: ringTy, opacity: orbitOpacity }}
                className="pointer-events-none absolute inset-0"
              >
                <svg viewBox="0 0 1000 1000" aria-hidden className="absolute inset-0 size-full overflow-visible">
                  <g fill="none" stroke="#DEDCD1" strokeWidth="1.1">
                    <ellipse cx={CX} cy={CY} rx={RING_RX[0]} ry={RING_RX[0] * RING_FLATTEN} opacity="0.85" />
                    <ellipse cx={CX} cy={CY} rx={RING_RX[1]} ry={RING_RX[1] * RING_FLATTEN} opacity="0.6" />
                  </g>
                </svg>
                <OrbitalParticles
                  half="back"
                  animateMotion={!reduce}
                  paused={beadsPaused}
                  className="absolute inset-0 size-full overflow-visible"
                />
              </m.div>

              {/* Contact Shadow */}
              <svg viewBox="0 0 1000 1000" aria-hidden className="pointer-events-none absolute inset-0 size-full">
                <defs>
                  <filter id="n3-sh-lg" x="-30%" y="-30%" width="160%" height="160%">
                    <feGaussianBlur stdDeviation="24" />
                  </filter>
                </defs>
                <path d={topPath(floorShadow, -10)} fill="#87867F" opacity="0.16" filter="url(#n3-sh-lg)" />
              </svg>

              {/* Core + Exploded Plates + Connectors */}
              <div className="pointer-events-none absolute inset-0 [perspective:1400px]">
                <m.div style={{ rotateX, rotateY }} className="absolute inset-0">
                  <div className="n3-float absolute inset-0">
                    <m.div style={{ opacity: restOpacity }} className="absolute inset-0">
                      <CoreRest className="absolute inset-0 size-full overflow-visible" />
                    </m.div>
                    <m.div style={{ opacity: explodedOpacity }} className="absolute inset-0">
                      <CoreExploded progress={progress} className="absolute inset-0 size-full overflow-visible" />
                    </m.div>
                    <div className="pointer-events-none absolute inset-0 hidden md:block">
                      {STAGES.map((stage, i) => {
                        const { edge, width } = STAGE_CARDS[stage.side];
                        const cardEdge =
                          stage.side === "left" ? (edge + width) * 10 : (100 - edge - width) * 10;
                        return (
                          <StageConnector
                            key={stage.title}
                            plate={tipX(i, stage.side)}
                            card={cardEdge}
                            y={cornerY(i)}
                            side={stage.side}
                            index={i}
                            main={Boolean(stage.main)}
                            lit={hovered === i}
                            active={open && !reduce}
                            progress={progress}
                          />
                        );
                      })}
                    </div>
                  </div>
                </m.div>
              </div>

              {/* Partikel Orbit Depan */}
              <m.div
                style={{ x: ringTx, y: ringTy, opacity: orbitOpacity }}
                className="pointer-events-none absolute inset-0"
              >
                <OrbitalParticles
                  half="front"
                  animateMotion={!reduce}
                  paused={beadsPaused}
                  className="absolute inset-0 size-full overflow-visible"
                />
              </m.div>

              {/* Kartu Lapisan Mengambang (Desktop/Tablet) */}
              <div className="pointer-events-none absolute inset-0 [perspective:1400px]">
                <m.div style={{ rotateX, rotateY }} className="absolute inset-0">
                  <div className="n3-float absolute inset-0">
                    <ul
                      aria-label="Lima lapisan arsitektur sistem"
                      aria-hidden={!open}
                      className="pointer-events-none absolute inset-0 m-0 hidden list-none p-0 text-[clamp(10px,1.75cqw,13.5px)] md:block"
                    >
                      {STAGES.map((stage, i) => {
                        const { edge, width } = STAGE_CARDS[stage.side];
                        const leftPct = stage.side === "left" ? edge : 100 - edge - width;
                        const dir = stage.side === "left" ? -1 : 1;
                        const Icon = stage.icon;
                        return (
                          <StageCardItem
                            key={stage.title}
                            topPct={`${(cornerY(i) / ARTBOARD) * 100}%`}
                            leftPct={`${leftPct}%`}
                            widthPct={`${width}%`}
                            dir={dir}
                            index={i}
                            stage={stage}
                            Icon={Icon}
                            progress={progress}
                            open={open}
                            lit={hovered === i}
                            onHover={(idx) => {
                              setHovered(idx);
                              if (idx !== null && !reduce) setOpen(true);
                            }}
                          />
                        );
                      })}
                    </ul>
                  </div>
                </m.div>
              </div>

              {/* Petunjuk Hover / Tap */}
              <m.p
                aria-hidden
                style={{ opacity: hintOpacity }}
                className="pointer-events-none absolute top-[84%] left-1/2 m-0 flex -translate-x-1/2 items-center gap-1.5 whitespace-nowrap rounded-full border border-[#DEDCD1] bg-[#FAF9F5]/90 px-3 py-1 text-xs text-[#5E5D59]"
              >
                <MousePointer2 className="size-3.5 text-[#D97757]" strokeWidth={1.75} />
                <span>Arahkan kursor atau klik untuk membuka 5 lapis arsitektur</span>
              </m.p>

              <button
                type="button"
                aria-expanded={open}
                aria-label="Buka atau tutup visualisasi 5 lapisan arsitektur sistem"
                onPointerDown={(e) => {
                  pointerType.current = e.pointerType;
                }}
                onPointerEnter={(e) => {
                  if (e.pointerType === "mouse" && !reduce) setOpen(true);
                }}
                onClick={(e: MouseEvent<HTMLButtonElement>) => {
                  if (e.detail === 0 || pointerType.current !== "mouse") setOpen((v) => !v);
                  else setOpen((v) => !v);
                }}
                className="absolute top-[28%] left-[22%] h-[46%] w-[56%] cursor-pointer rounded-[2.5rem] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#D97757]"
              />
            </div>

            {/* Daftar Lapisan Versi Mobile */}
            <ul className="mt-4 grid list-none grid-cols-1 gap-2.5 p-0 sm:grid-cols-2 md:hidden">
              {STAGES.map((stage, i) => {
                const Icon = stage.icon;
                return (
                  <li key={stage.title} className="editorial-card p-3.5">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-mono text-[#5E5D59]">0{i + 1}</span>
                      <span className={cn("font-mono text-[11px]", stage.main ? "text-[#D97757]" : "text-[#5E5D59]")}>
                        {stage.tag}
                      </span>
                    </div>
                    <p className="mt-1 flex items-center gap-1.5 text-sm font-medium text-[#141413]">
                      <Icon className="size-3.5 text-[#D97757]" strokeWidth={1.75} aria-hidden />
                      {stage.title}
                    </p>
                    <p className="mt-0.5 text-xs text-[#5E5D59]">{stage.items.join(" · ")}</p>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>
      </section>
    </LazyMotion>
  );
}

function StageCardItem({
  topPct,
  leftPct,
  widthPct,
  dir,
  index,
  stage,
  Icon,
  progress,
  open,
  lit,
  onHover,
}: {
  topPct: string;
  leftPct: string;
  widthPct: string;
  dir: number;
  index: number;
  stage: (typeof STAGES)[number];
  Icon: typeof ShieldCheck;
  progress: MotionValue<number>;
  open: boolean;
  lit: boolean;
  onHover: (idx: number | null) => void;
}) {
  const opacity = useTransform(progress, [0.35, 0.88], [0, 1]);
  const x = useTransform(
    progress,
    [0, 1],
    [-dir * STAGE_CARDS.restInset, dir * STAGE_CARDS.outward]
  );

  return (
    <li
      style={{ top: topPct, left: leftPct, width: widthPct }}
      className="absolute -translate-y-1/2"
    >
      <m.div
        style={{ opacity, x }}
        transition={{ ease: EASE }}
        onPointerEnter={(e) => {
          if (e.pointerType === "mouse") onHover(index);
        }}
        onPointerLeave={() => onHover(null)}
        className={cn(
          "n3-stage-card px-[0.85em] py-[0.7em]",
          open && "pointer-events-auto",
          lit && "n3-stage-card-lit"
        )}
      >
        <div className="flex items-center justify-between gap-2">
          <span className="font-mono text-[0.78em] text-[#5E5D59]">
            {String(index + 1).padStart(2, "0")}
          </span>
          <span
            className={cn(
              "font-mono text-[0.72em] font-medium uppercase tracking-[0.06em]",
              stage.main ? "text-[#D97757]" : "text-[#5E5D59]"
            )}
          >
            {stage.tag}
          </span>
        </div>
        <p className="mt-1 flex items-center gap-1.5 text-[0.98em] font-semibold leading-tight text-[#141413]">
          <Icon className="size-[1.05em] shrink-0 text-[#D97757]" strokeWidth={1.75} aria-hidden />
          <span className="truncate">{stage.title}</span>
        </p>
        <p className="mt-1 text-[0.82em] leading-snug text-[#5E5D59]">
          {stage.items.join(" · ")}
        </p>
      </m.div>
    </li>
  );
}
