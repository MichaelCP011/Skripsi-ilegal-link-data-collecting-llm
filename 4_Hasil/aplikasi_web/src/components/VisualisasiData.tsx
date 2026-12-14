"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ArrowRight, RefreshCw } from "lucide-react";
import { formatAngka, labelKategori, WARNA_KATEGORI } from "@/lib/format";
import type { FilterAwalDb } from "./EksplorasiDatabase";

export interface DataStatistik {
  sumber_data: string;
  koneksi_db: { terhubung: boolean; pesan: string };
  ringkasan: {
    total_mentah: number;
    total_situs_unik: number;
    total_konten_unik_all: number;
    situs_sukses: number;
    total_mart_bersih: number;
    mart_konten_unik: number;
    total_dianalisis_llm: number;
    ukuran_db: string;
  };
  corong: { tahap: string; jumlah: number }[];
  status_crawl: { status_crawl: string; jumlah: number }[];
  mart_per_kategori: {
    kategori_awal: string;
    total: number;
    konten_unik: number;
    bahasa_id: number;
    meta_kosong: number;
  }[];
  mart_per_sumber: { tipe_sumber: string; total: number; konten_unik: number }[];
  mart_bahasa: { bahasa: string; jumlah: number }[];
  mart_tld: { tld: string; jumlah: number }[];
  mart_ssl: { status_ssl: string; jumlah: number }[];
  imputasi: {
    total_mart: number;
    meta_kosong: number;
    meta_terisi: number;
    label_tidak_diketahui: number;
    teks_singkat: number;
    konten_duplikat: number;
    rata_rata_kata: number;
  };
  llm_per_kategori: {
    kode_kategori: string;
    nama_kategori: string;
    status_legalitas: string;
    jumlah: number;
    rata_risiko: number;
    rata_keyakinan: number;
  }[];
  llm_legalitas: { status_legalitas: string; jumlah: number }[];
  llm_distribusi_risiko: { rentang: string; jumlah: number }[];
  pergeseran_label: { kategori_awal: string; kategori_llm: string; jumlah: number }[];
  riwayat_web_live: {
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
  }[];
}

interface Props {
  data: DataStatistik | null;
  memuat: boolean;
  onRefresh: () => void;
  onBukaFilterDb: (filter: FilterAwalDb) => void;
}

const WARNA_STATUS: Record<string, string> = {
  sukses: "#788C5D",
  error_jaringan: "#B84A39",
  error_http: "#D97757",
  timeout: "#D4A259",
  kosong: "#87867F",
  bukan_html: "#5E5D59",
};

const TOOLTIP_STYLE = {
  backgroundColor: "#FFFFFF",
  borderColor: "#DEDCD1",
  borderRadius: "10px",
  fontSize: "12px",
  color: "#141413",
};

export default function VisualisasiData({
  data,
  memuat,
  onRefresh,
  onBukaFilterDb,
}: Props) {
  if (!data) {
    return (
      <div className="editorial-card p-10 text-center text-sm text-[#5E5D59]">
        {memuat ? "Memuat statistik dari PostgreSQL..." : "Data statistik belum tersedia."}
      </div>
    );
  }

  const r = data.ringkasan;
  const imp = data.imputasi;
  const persenBersih = r.total_mentah > 0 ? ((r.total_mart_bersih / r.total_mentah) * 100).toFixed(1) : "0";
  const persenUnikMart = r.total_mart_bersih > 0 ? ((r.mart_konten_unik / r.total_mart_bersih) * 100).toFixed(1) : "0";

  const chartKategoriMart = data.mart_per_kategori.map((item) => ({
    ...item,
    label: labelKategori(item.kategori_awal),
  }));

  const chartLlmKat = data.llm_per_kategori.map((item) => ({
    ...item,
    label: item.nama_kategori,
  }));

  const kartuImputasi = [
    {
      judul: "Deskripsi Meta Kosong",
      jumlah: imp.meta_kosong,
      persen: imp.total_mart > 0 ? ((imp.meta_kosong / imp.total_mart) * 100).toFixed(1) : "0",
      ket: "Situs aktif yang tag meta description-nya kosong — kandidat ringkasan otomatis LLM.",
      filter: "meta_kosong",
    },
    {
      judul: "Label Awal tidak_diketahui",
      jumlah: imp.label_tidak_diketahui,
      persen: imp.total_mart > 0 ? ((imp.label_tidak_diketahui / imp.total_mart) * 100).toFixed(1) : "0",
      ket: "Tautan dari YouTube dan ekspansi halaman keluar yang belum memiliki kategori sumber.",
      filter: "label_kosong",
    },
    {
      judul: "Teks Singkat (20–49 Kata)",
      jumlah: imp.teks_singkat,
      persen: imp.total_mart > 0 ? ((imp.teks_singkat / imp.total_mart) * 100).toFixed(1) : "0",
      ket: "Halaman dengan informasi teks terbatas — kandidat pengayaan fitur dan metadata.",
      filter: "teks_singkat",
    },
  ];

  return (
    <div className="space-y-10">
      {/* Header Editorial */}
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#DEDCD1] pb-5">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Analitik Big Data &amp; 30% Data Mart Bersih
          </p>
          <h2 className="font-serif-editorial mt-1 text-[34px] font-normal leading-[1.12] tracking-[-0.02em] text-[#141413]">
            Visualisasi persebaran database &amp; hasil klasifikasi
          </h2>
        </div>
        <button
          type="button"
          onClick={onRefresh}
          className="btn-secondary inline-flex items-center gap-1.5"
        >
          <RefreshCw className={`size-3.5 ${memuat ? "animate-spin" : ""}`} strokeWidth={1.75} />
          <span>Segarkan Angka Live</span>
        </button>
      </div>

      {/* Baris KPI Tonal (tanpa garis warna tebal di kiri, tanpa shadow berat) */}
      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="editorial-card p-5">
          <p className="text-xs font-medium text-[#5E5D59]">Total Rekaman Big Data</p>
          <p className="font-serif-editorial mt-2 text-4xl font-normal tabular-nums text-[#141413]">
            {formatAngka(r.total_mentah)}
          </p>
          <p className="mt-2 font-mono text-xs text-[#5E5D59]">
            {formatAngka(r.total_situs_unik)} situs unik · {r.ukuran_db}
          </p>
        </div>

        <div className="editorial-card-elevated p-5">
          <p className="text-xs font-medium text-[#4E6136]">Data Mart Bersih (≥20 Kata)</p>
          <p className="font-serif-editorial mt-2 text-4xl font-normal tabular-nums text-[#788C5D]">
            {formatAngka(r.total_mart_bersih)}
          </p>
          <p className="mt-2 font-mono text-xs text-[#5E5D59]">
            {persenBersih}% dari total · rata {imp.rata_rata_kata} kata
          </p>
        </div>

        <div className="editorial-card p-5">
          <p className="text-xs font-medium text-[#5E5D59]">Konten Unik SHA-256</p>
          <p className="font-serif-editorial mt-2 text-4xl font-normal tabular-nums text-[#141413]">
            {formatAngka(r.mart_konten_unik)}
          </p>
          <p className="mt-2 font-mono text-xs text-[#5E5D59]">
            {persenUnikMart}% unik ({formatAngka(imp.konten_duplikat)} kloning)
          </p>
        </div>

        <div className="editorial-card-elevated p-5">
          <p className="text-xs font-medium text-[#C6613F]">Terklasifikasi LLM</p>
          <p className="font-serif-editorial mt-2 text-4xl font-normal tabular-nums text-[#D97757]">
            {formatAngka(r.total_dianalisis_llm)}
          </p>
          <p className="mt-2 font-mono text-xs text-[#5E5D59]">
            fakta_hasil_analisis_llm
          </p>
        </div>
      </div>

      {/* Split Asimetris 5/7: Corong Penyaringan & Status Crawl */}
      <div className="grid gap-6 lg:grid-cols-12">
        <section className="editorial-card-elevated p-6 lg:col-span-5">
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Tahap 1 ke Tahap 3
          </p>
          <h3 className="font-serif-editorial mt-1 text-2xl font-normal text-[#141413]">
            Corong penyaringan data
          </h3>
          <p className="mt-1 text-xs leading-relaxed text-[#5E5D59]">
            Penyusutan dari 107 ribu rekaman mentah hingga ~30% data aktif siap pemodelan.
          </p>
          <div className="mt-5 space-y-3.5">
            {data.corong.map((c, idx) => {
              const pct = r.total_mentah > 0 ? Math.max(2, (c.jumlah / r.total_mentah) * 100) : 0;
              const warna =
                idx === 3 || idx === 4
                  ? "#788C5D"
                  : idx === 5
                  ? "#D97757"
                  : "#30302E";
              return (
                <div key={c.tahap}>
                  <div className="mb-1 flex items-baseline justify-between text-xs">
                    <span className="font-medium text-[#141413]">{c.tahap}</span>
                    <span className="font-mono font-medium tabular-nums text-[#141413]">
                      {formatAngka(c.jumlah)}{" "}
                      <span className="text-[#5E5D59]">
                        ({r.total_mentah > 0 ? ((c.jumlah / r.total_mentah) * 100).toFixed(1) : 0}%)
                      </span>
                    </span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-[#ECEAE1]">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{ width: `${pct}%`, backgroundColor: warna }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        <section className="editorial-card-elevated p-6 lg:col-span-7">
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Audit Ketersediaan Halaman
          </p>
          <h3 className="font-serif-editorial mt-1 text-2xl font-normal text-[#141413]">
            Sebaran status crawl pada 107.830 rekaman
          </h3>
          <p className="mt-1 text-xs text-[#5E5D59]">
            Menunjukkan mengapa sekitar 70% tautan dari daftar ilegal sudah mati, diblokir, atau timeout.
          </p>
          <div className="mt-5 h-[250px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.status_crawl}
                layout="vertical"
                margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#ECEAE1" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: "#5E5D59" }} />
                <YAxis
                  type="category"
                  dataKey="status_crawl"
                  width={110}
                  tick={{ fontSize: 11, fill: "#141413" }}
                />
                <Tooltip
                  formatter={(v) => [formatAngka(Number(v)), "Jumlah Baris"]}
                  contentStyle={TOOLTIP_STYLE}
                />
                <Bar dataKey="jumlah" radius={[0, 5, 5, 0]}>
                  {data.status_crawl.map((entry) => (
                    <Cell
                      key={entry.status_crawl}
                      fill={WARNA_STATUS[entry.status_crawl] || "#5E5D59"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* Persebaran 31.955 Data Bersih per Kategori Awal */}
      <section className="editorial-card-elevated p-6 sm:p-7">
        <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
          Dasar Proportional Stratified Sampling
        </p>
        <h3 className="font-serif-editorial mt-1 text-2xl font-normal text-[#141413]">
          Persebaran 31.955 data bersih per kategori awal
        </h3>
        <p className="mt-1 max-w-[66ch] text-xs leading-relaxed text-[#5E5D59]">
          Perbandingan total situs aktif, konten unik SHA-256, dan situs berbahasa Indonesia di
          dalam <code className="font-mono text-[#141413]">mart_situs_siap_model</code>.
        </p>
        <div className="mt-5 h-[310px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartKategoriMart} margin={{ top: 8, right: 20, left: 4, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#ECEAE1" vertical={false} />
              <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#141413" }} />
              <YAxis tick={{ fontSize: 11, fill: "#5E5D59" }} />
              <Tooltip formatter={(v) => formatAngka(Number(v))} contentStyle={TOOLTIP_STYLE} />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="total" name="Total Bersih" fill="#141413" radius={[4, 4, 0, 0]} />
              <Bar dataKey="konten_unik" name="Unik SHA-256" fill="#788C5D" radius={[4, 4, 0, 0]} />
              <Bar dataKey="bahasa_id" name="Bahasa Indonesia" fill="#D97757" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      {/* Audit Kandidat Data Imputation (Soft Oat Band) */}
      <section className="editorial-card p-6 sm:p-7">
        <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#8E6521]">
          Rencana Tahap Berikutnya · Data Imputation LLM
        </p>
        <h3 className="font-serif-editorial mt-1 text-2xl font-normal text-[#141413]">
          Bagian data bersih yang masih kosong atau belum kaya
        </h3>

        <div className="mt-5 grid gap-5 md:grid-cols-3">
          {kartuImputasi.map((k) => (
            <div
              key={k.filter}
              className="flex flex-col justify-between rounded-xl border border-[#DEDCD1] bg-[#FFFFFF] p-5"
            >
              <div>
                <div className="flex items-baseline justify-between gap-2">
                  <p className="text-xs font-semibold text-[#141413]">{k.judul}</p>
                  <span className="rounded-full bg-[#FAF3E4] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#8E6521]">
                    {k.persen}%
                  </span>
                </div>
                <p className="font-serif-editorial mt-2 text-3xl font-normal tabular-nums text-[#141413]">
                  {formatAngka(k.jumlah)}
                </p>
                <p className="mt-2 text-xs leading-relaxed text-[#5E5D59]">{k.ket}</p>
              </div>
              <button
                type="button"
                onClick={() => onBukaFilterDb({ tabel: "mart", imputasi: k.filter })}
                className="mt-4 inline-flex items-center gap-1 text-xs font-medium text-[#D97757] hover:text-[#C6613F]"
              >
                <span>Inspeksi baris di database</span>
                <ArrowRight className="size-3.5" strokeWidth={1.75} aria-hidden />
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Profil Bahasa, TLD, & SSL */}
      <div className="grid gap-6 lg:grid-cols-12">
        <section className="editorial-card-elevated p-5 lg:col-span-5">
          <h3 className="font-serif-editorial text-xl font-normal text-[#141413]">
            Top 10 bahasa halaman
          </h3>
          <div className="mt-4 h-[240px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.mart_bahasa} margin={{ top: 4, right: 12, left: -12, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ECEAE1" vertical={false} />
                <XAxis dataKey="bahasa" tick={{ fontSize: 11, fill: "#141413" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5E5D59" }} />
                <Tooltip
                  formatter={(v) => [formatAngka(Number(v)), "Situs"]}
                  contentStyle={TOOLTIP_STYLE}
                />
                <Bar dataKey="jumlah" fill="#6A9BCC" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="editorial-card-elevated p-5 lg:col-span-4">
          <h3 className="font-serif-editorial text-xl font-normal text-[#141413]">
            Top 10 ekstensi domain
          </h3>
          <div className="mt-4 h-[240px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.mart_tld}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 4, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#ECEAE1" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: "#5E5D59" }} />
                <YAxis
                  type="category"
                  dataKey="tld"
                  width={56}
                  tick={{ fontSize: 11, fill: "#141413" }}
                />
                <Tooltip
                  formatter={(v) => [formatAngka(Number(v)), "Situs"]}
                  contentStyle={TOOLTIP_STYLE}
                />
                <Bar dataKey="jumlah" fill="#788C5D" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="editorial-card p-5 lg:col-span-3">
          <h3 className="font-serif-editorial text-xl font-normal text-[#141413]">
            Validitas SSL/TLS
          </h3>
          <p className="mt-0.5 text-xs text-[#5E5D59]">Pada 31.955 situs bersih</p>
          <div className="mt-4 divide-y divide-[#DEDCD1]">
            {data.mart_ssl.map((s) => {
              const pct = r.total_mart_bersih > 0 ? (s.jumlah / r.total_mart_bersih) * 100 : 0;
              return (
                <div key={s.status_ssl} className="py-3 first:pt-0 last:pb-0">
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-[#141413]">{s.status_ssl}</span>
                    <span className="font-mono text-[#5E5D59] tabular-nums">
                      {pct.toFixed(1)}%
                    </span>
                  </div>
                  <p className="mt-1 font-mono text-lg font-medium tabular-nums text-[#141413]">
                    {formatAngka(s.jumlah)}
                  </p>
                </div>
              );
            })}
          </div>
        </section>
      </div>

      {/* Hasil Klasifikasi LLM & Histogram Risiko (Pita Gelap Kontras!) */}
      <section className="dark-showcase-band px-6 py-9 sm:px-9">
        <div className="mb-6 flex flex-wrap items-end justify-between gap-3 border-b border-[#353431] pb-4">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.08em] text-[#A8A69E]">
              Hasil Pemodelan Semantik (Live PostgreSQL)
            </p>
            <h3 className="font-serif-editorial mt-1 text-[30px] font-normal leading-tight text-[#FAF9F5]">
              Distribusi 9 kategori &amp; skor risiko pada {formatAngka(r.total_dianalisis_llm)} situs
            </h3>
          </div>
        </div>

        <div className="grid gap-6 lg:grid-cols-12">
          <div className="dark-panel p-5 lg:col-span-7">
            <p className="text-xs font-medium text-[#A8A69E]">
              Jumlah Situs per Kategori Putusan Gemini
            </p>
            <div className="mt-4 h-[290px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartLlmKat}
                  layout="vertical"
                  margin={{ top: 4, right: 24, left: 10, bottom: 4 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A2926" horizontal={false} />
                  <XAxis type="number" tick={{ fontSize: 11, fill: "#A8A69E" }} />
                  <YAxis
                    type="category"
                    dataKey="label"
                    width={150}
                    tick={{ fontSize: 11, fill: "#FAF9F5" }}
                  />
                  <Tooltip
                    formatter={(v) => [formatAngka(Number(v)), "Situs"]}
                    contentStyle={{
                      backgroundColor: "#1F1E1C",
                      borderColor: "#353431",
                      borderRadius: "8px",
                      fontSize: "12px",
                      color: "#FAF9F5",
                    }}
                  />
                  <Bar dataKey="jumlah" radius={[0, 4, 4, 0]}>
                    {chartLlmKat.map((entry) => (
                      <Cell
                        key={entry.kode_kategori}
                        fill={WARNA_KATEGORI[entry.kode_kategori] || "#D97757"}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="dark-panel p-5 lg:col-span-5">
            <p className="text-xs font-medium text-[#A8A69E]">
              Sebaran Skor Risiko (0–100)
            </p>
            <div className="mt-4 h-[290px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={data.llm_distribusi_risiko}
                  margin={{ top: 8, right: 12, left: -12, bottom: 20 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A2926" vertical={false} />
                  <XAxis
                    dataKey="rentang"
                    tick={{ fontSize: 10, fill: "#A8A69E" }}
                    interval={0}
                    angle={-14}
                    textAnchor="end"
                  />
                  <YAxis tick={{ fontSize: 11, fill: "#A8A69E" }} />
                  <Tooltip
                    formatter={(v) => [formatAngka(Number(v)), "Situs"]}
                    contentStyle={{
                      backgroundColor: "#1F1E1C",
                      borderColor: "#353431",
                      borderRadius: "8px",
                      fontSize: "12px",
                      color: "#FAF9F5",
                    }}
                  />
                  <Bar dataKey="jumlah" fill="#D97757" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </section>

      {/* Tabel Hairline Pergeseran Label (Kategori Awal -> Putusan LLM) */}
      {data.pergeseran_label.length > 0 && (
        <section>
          <div className="mb-4 border-b border-[#DEDCD1] pb-3">
            <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
              Bukti Kontribusi Analisis Semantik
            </p>
            <h3 className="font-serif-editorial mt-1 text-2xl font-normal text-[#141413]">
              Pergeseran label awal sumber menuju putusan akhir LLM
            </h3>
          </div>
          <div
            tabIndex={0}
            role="region"
            aria-label="Tabel pergeseran label awal ke kategori LLM"
            className="table-wrapper"
          >
            <table>
              <thead>
                <tr>
                  <th>Kategori Awal (Sumber)</th>
                  <th>Putusan Kategori LLM</th>
                  <th>Jumlah Situs</th>
                </tr>
              </thead>
              <tbody>
                {data.pergeseran_label.slice(0, 15).map((p, i) => (
                  <tr key={`${p.kategori_awal}-${p.kategori_llm}-${i}`}>
                    <th className="text-xs text-[#5E5D59]">{labelKategori(p.kategori_awal)}</th>
                    <td data-label="Putusan LLM" className="text-xs font-medium text-[#141413]">
                      {labelKategori(p.kategori_llm)}
                    </td>
                    <td data-label="Jumlah" className="font-mono text-xs font-medium tabular-nums">
                      {formatAngka(p.jumlah)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
