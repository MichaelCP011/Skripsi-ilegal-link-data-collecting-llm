"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  Download,
  Eye,
  RefreshCw,
  Search,
  X,
} from "lucide-react";
import {
  formatAngka,
  formatWaktuSingkat,
  gayaBadgeKeamanan,
  gayaBadgeLegalitas,
  labelKategori,
} from "@/lib/format";

export interface FilterAwalDb {
  tabel?: "llm" | "mart" | "web_live";
  imputasi?: string;
  kategori?: string;
}

interface BarisDb {
  id_analisis?: number;
  id_situs: number;
  domain: string;
  url_kanonikal: string;
  tld?: string;
  ip_address?: string;
  ssl_valid?: boolean | null;
  ssl_issuer?: string | null;
  judul?: string;
  deskripsi_meta?: string;
  teks_pratinjau?: string;
  bahasa?: string;
  jumlah_kata?: number;
  kategori_awal?: string;
  tipe_sumber?: string;
  kode_kategori?: string;
  kategori_llm?: string;
  nama_kategori?: string;
  status_legalitas?: string;
  status_keamanan?: string;
  skor_risiko?: number;
  tingkat_keyakinan?: number;
  nama_brand?: string | null;
  indikator_terdeteksi?: string[];
  ringkasan_analisis?: string;
  output_json_lengkap?: Record<string, unknown>;
  nama_model?: string;
  versi_prompt?: string;
  adalah_konten_unik?: boolean;
  punya_deskripsi_meta?: boolean;
  perlu_imputasi_label?: boolean;
  dianalisis_pada?: string;
  waktu_crawl?: string;
}

interface Props {
  filterAwal?: FilterAwalDb | null;
  sinyalRefresh: number;
}

export default function EksplorasiDatabase({ filterAwal, sinyalRefresh }: Props) {
  const [tabel, setTabel] = useState<"llm" | "mart" | "web_live">(filterAwal?.tabel || "llm");
  const [q, setQ] = useState("");
  const [qTerapan, setQTerapan] = useState("");
  const [kategori, setKategori] = useState(filterAwal?.kategori || "");
  const [legalitas, setLegalitas] = useState("");
  const [bahasa, setBahasa] = useState("");
  const [imputasi, setImputasi] = useState(filterAwal?.imputasi || "");
  const [halaman, setHalaman] = useState(1);
  const ukuran = 25;

  const [baris, setBaris] = useState<BarisDb[]>([]);
  const [total, setTotal] = useState(0);
  const [memuat, setMemuat] = useState(true);
  const [terpilih, setTerpilih] = useState<BarisDb | null>(null);
  const [tabModal, setTabModal] = useState<"detail" | "json">("detail");

  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    if (!filterAwal) return;
    if (filterAwal.tabel) setTabel(filterAwal.tabel);
    if (filterAwal.imputasi !== undefined) setImputasi(filterAwal.imputasi);
    if (filterAwal.kategori !== undefined) setKategori(filterAwal.kategori);
    setHalaman(1);
  }, [filterAwal]);

  const muatData = useCallback(async () => {
    setMemuat(true);
    try {
      const sp = new URLSearchParams({
        tabel,
        halaman: String(halaman),
        ukuran: String(ukuran),
      });
      if (qTerapan) sp.set("q", qTerapan);
      if (kategori) sp.set("kategori", kategori);
      if (legalitas && tabel !== "mart") sp.set("legalitas", legalitas);
      if (bahasa) sp.set("bahasa", bahasa);
      if (imputasi && tabel === "mart") sp.set("imputasi", imputasi);

      const resp = await fetch(`/api/database?${sp.toString()}`, { cache: "no-store" });
      const data = (await resp.json()) as { baris?: BarisDb[]; total?: number };
      setBaris(data.baris || []);
      setTotal(data.total || 0);
    } catch {
      setBaris([]);
      setTotal(0);
    } finally {
      setMemuat(false);
    }
  }, [tabel, halaman, qTerapan, kategori, legalitas, bahasa, imputasi]);

  useEffect(() => {
    muatData();
  }, [muatData, sinyalRefresh]);

  useEffect(() => {
    const dlg = dialogRef.current;
    if (!dlg) return;
    if (terpilih) {
      if (!dlg.open) dlg.showModal();
    } else if (dlg.open) {
      dlg.close();
    }
  }, [terpilih]);

  useEffect(() => {
    const dlg = dialogRef.current;
    if (!dlg) return;
    const onClose = () => setTerpilih(null);
    dlg.addEventListener("close", onClose);

    let pressedOutside = false;
    const outside = (e: PointerEvent) => {
      const r = dlg.getBoundingClientRect();
      return (
        e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom
      );
    };
    const onDown = (e: PointerEvent) => {
      pressedOutside = outside(e);
    };
    const onUp = (e: PointerEvent) => {
      if (!("closedBy" in HTMLDialogElement.prototype) && pressedOutside && outside(e)) {
        dlg.close();
      }
    };
    dlg.addEventListener("pointerdown", onDown);
    dlg.addEventListener("pointerup", onUp);
    return () => {
      dlg.removeEventListener("close", onClose);
      dlg.removeEventListener("pointerdown", onDown);
      dlg.removeEventListener("pointerup", onUp);
    };
  }, []);

  const totalHalaman = Math.max(1, Math.ceil(total / ukuran));

  const urlEksporCsv = () => {
    const sp = new URLSearchParams({ tabel, format: "csv" });
    if (qTerapan) sp.set("q", qTerapan);
    if (kategori) sp.set("kategori", kategori);
    if (legalitas && tabel !== "mart") sp.set("legalitas", legalitas);
    if (bahasa) sp.set("bahasa", bahasa);
    if (imputasi && tabel === "mart") sp.set("imputasi", imputasi);
    return `/api/database?${sp.toString()}`;
  };

  const opsiKategori =
    tabel === "mart"
      ? ["legal_aman", "judi_online", "malware", "tidak_diketahui", "phishing_scam", "bajakan", "pinjol_ilegal"]
      : ["legal_aman", "judi_online", "malware", "phishing_scam", "bajakan", "pinjol_ilegal", "pornografi", "parkir_mati", "lainnya"];

  return (
    <div className="space-y-6">
      {/* Header Editorial */}
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#DEDCD1] pb-5">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
            Basis Data PostgreSQL 16 · Star Schema &amp; Data Mart
          </p>
          <h2 className="font-serif-editorial mt-1 text-[34px] font-normal leading-[1.12] tracking-[-0.02em] text-[#141413]">
            Eksplorasi isi database penelitian
          </h2>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={muatData}
            className="btn-secondary inline-flex items-center gap-1.5"
          >
            <RefreshCw className={`size-3.5 ${memuat ? "animate-spin" : ""}`} strokeWidth={1.75} />
            <span>Segarkan</span>
          </button>
          <a href={urlEksporCsv()} className="btn-primary inline-flex items-center gap-1.5">
            <Download className="size-3.5" strokeWidth={1.75} />
            <span>Unduh CSV</span>
          </a>
        </div>
      </div>

      {/* Pilihan Tabel (oat-pill) & Panel Filter */}
      <section className="editorial-card p-5">
        <div className="flex flex-wrap gap-2 border-b border-[#DEDCD1] pb-4">
          {[
            { id: "llm" as const, label: "Hasil Klasifikasi LLM (fakta_hasil_analisis_llm)" },
            { id: "mart" as const, label: "Data Mart Bersih (mart_situs_siap_model)" },
            { id: "web_live" as const, label: "Input Uji Web Langsung" },
          ].map((item) => (
            <button
              key={item.id}
              type="button"
              data-active={tabel === item.id}
              onClick={() => {
                setTabel(item.id);
                setKategori("");
                setLegalitas("");
                setImputasi("");
                setHalaman(1);
              }}
              className="oat-pill"
            >
              {item.label}
            </button>
          ))}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            setQTerapan(q.trim());
            setHalaman(1);
          }}
          className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-12"
        >
          <div className="relative lg:col-span-5">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-[#87867F]"
              strokeWidth={1.75}
              aria-hidden
            />
            <input
              type="search"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Cari domain, URL, judul, atau ringkasan..."
              aria-label="Cari di database"
              className="w-full rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] py-2 pl-9 pr-3 text-sm text-[#141413] placeholder:text-[#87867F] focus:border-[#D97757] focus:outline-none"
            />
          </div>

          <select
            value={kategori}
            onChange={(e) => {
              setKategori(e.target.value);
              setHalaman(1);
            }}
            aria-label="Filter kategori"
            className="rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] px-3 py-2 text-sm text-[#141413] focus:border-[#D97757] focus:outline-none lg:col-span-2"
          >
            <option value="">Semua Kategori</option>
            {opsiKategori.map((k) => (
              <option key={k} value={k}>
                {labelKategori(k)}
              </option>
            ))}
          </select>

          {tabel !== "mart" ? (
            <select
              value={legalitas}
              onChange={(e) => {
                setLegalitas(e.target.value);
                setHalaman(1);
              }}
              aria-label="Filter legalitas"
              className="rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] px-3 py-2 text-sm text-[#141413] focus:border-[#D97757] focus:outline-none lg:col-span-2"
            >
              <option value="">Semua Legalitas</option>
              <option value="ilegal">Ilegal</option>
              <option value="legal">Legal</option>
              <option value="tidak_pasti">Tidak Pasti</option>
            </select>
          ) : (
            <select
              value={imputasi}
              onChange={(e) => {
                setImputasi(e.target.value);
                setHalaman(1);
              }}
              aria-label="Filter kandidat data imputation"
              className="rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] px-3 py-2 text-sm text-[#141413] focus:border-[#D97757] focus:outline-none lg:col-span-2"
            >
              <option value="">Semua Kualitas</option>
              <option value="meta_kosong">Deskripsi Meta Kosong</option>
              <option value="label_kosong">Label tidak_diketahui</option>
              <option value="teks_singkat">Teks Singkat (20–49 kata)</option>
            </select>
          )}

          <select
            value={bahasa}
            onChange={(e) => {
              setBahasa(e.target.value);
              setHalaman(1);
            }}
            aria-label="Filter bahasa"
            className="rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] px-3 py-2 text-sm text-[#141413] focus:border-[#D97757] focus:outline-none lg:col-span-2"
          >
            <option value="">Semua Bahasa</option>
            <option value="id">Indonesia (id)</option>
            <option value="en">Inggris (en)</option>
            <option value="pt">Portugis (pt)</option>
            <option value="zh-cn">Mandarin (zh-cn)</option>
            <option value="vi">Vietnam (vi)</option>
          </select>

          <button type="submit" className="btn-primary lg:col-span-1">
            Cari
          </button>
        </form>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-[#5E5D59]">
          <p className="tabular-nums">
            Menampilkan <strong className="font-semibold text-[#141413]">{formatAngka(baris.length)}</strong>{" "}
            dari <strong className="font-semibold text-[#141413]">{formatAngka(total)}</strong> baris
          </p>
          <p>Pilih &ldquo;Inspeksi&rdquo; pada baris mana pun untuk membaca teks bersih dan rincian JSONB.</p>
        </div>
      </section>

      {/* Tabel Data Semantik Responsif (Modern Web Guidance) */}
      <div
        tabIndex={0}
        role="region"
        aria-labelledby="caption-tabel-db"
        className="table-wrapper"
      >
        <table>
          <caption id="caption-tabel-db" className="sr-only">
            Daftar isi database penelitian
          </caption>
          <thead>
            <tr>
              <th>Domain</th>
              <th>Judul Halaman</th>
              {tabel === "mart" ? (
                <>
                  <th>Kategori Awal</th>
                  <th>Sumber</th>
                  <th>Bahasa / Kata</th>
                  <th>Penanda Kualitas</th>
                </>
              ) : (
                <>
                  <th>Kategori LLM</th>
                  <th>Legalitas</th>
                  <th>Risiko</th>
                  <th>Bahasa</th>
                </>
              )}
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            {memuat ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-sm text-[#5E5D59]">
                  Memuat baris dari PostgreSQL...
                </td>
              </tr>
            ) : baris.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-sm text-[#5E5D59]">
                  Tidak ada baris yang cocok dengan filter pencarian ini.
                </td>
              </tr>
            ) : (
              baris.map((b, idx) => (
                <tr key={`${b.id_situs}-${b.id_analisis ?? idx}`}>
                  <th className="max-w-[210px] truncate font-mono text-xs text-[#141413]">
                    <span title={b.url_kanonikal}>{b.domain}</span>
                  </th>
                  <td data-label="Judul" className="max-w-[260px] truncate text-xs text-[#30302E]">
                    <span title={b.judul || ""}>{b.judul || "(Tanpa judul)"}</span>
                  </td>

                  {tabel === "mart" ? (
                    <>
                      <td data-label="Kategori Awal" className="text-xs font-medium text-[#141413]">
                        {labelKategori(b.kategori_awal)}
                      </td>
                      <td data-label="Sumber" className="font-mono text-xs text-[#5E5D59]">
                        {b.tipe_sumber}
                      </td>
                      <td data-label="Bahasa / Kata" className="font-mono text-xs tabular-nums">
                        {(b.bahasa || "?").toUpperCase()} · {formatAngka(b.jumlah_kata)}
                      </td>
                      <td data-label="Kualitas" className="text-xs">
                        <div className="flex flex-wrap gap-1">
                          {b.kategori_llm && (
                            <span className="rounded-full border border-[#CBD8BE] bg-[#EFF4EA] px-2 py-0.5 text-[10px] font-medium text-[#4E6136]">
                              LLM: {labelKategori(b.kategori_llm)}
                            </span>
                          )}
                          {!b.punya_deskripsi_meta && (
                            <span className="rounded-full border border-[#E7D4A8] bg-[#FAF3E4] px-2 py-0.5 text-[10px] font-medium text-[#8E6521]">
                              Meta kosong
                            </span>
                          )}
                          {!b.adalah_konten_unik && (
                            <span className="rounded-full border border-[#DEDCD1] bg-[#F0EEE6] px-2 py-0.5 text-[10px] text-[#5E5D59]">
                              Duplikat SHA-256
                            </span>
                          )}
                        </div>
                      </td>
                    </>
                  ) : (
                    <>
                      <td data-label="Kategori LLM" className="text-xs font-medium text-[#141413]">
                        {b.nama_kategori || labelKategori(b.kode_kategori)}
                      </td>
                      <td data-label="Legalitas">
                        <span
                          className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-medium uppercase ${gayaBadgeLegalitas(
                            b.status_legalitas
                          )}`}
                        >
                          {(b.status_legalitas || "—").replace("_", " ")}
                        </span>
                      </td>
                      <td data-label="Risiko" className="font-mono text-xs font-medium tabular-nums">
                        {b.skor_risiko ?? "—"}/100
                      </td>
                      <td data-label="Bahasa" className="font-mono text-xs uppercase text-[#5E5D59]">
                        {b.bahasa || "—"}
                      </td>
                    </>
                  )}

                  <td data-label="Aksi">
                    <button
                      type="button"
                      onClick={() => {
                        setTabModal("detail");
                        setTerpilih(b);
                      }}
                      className="btn-secondary inline-flex items-center gap-1 px-2.5 py-1.5 text-xs"
                    >
                      <Eye className="size-3.5" strokeWidth={1.75} aria-hidden />
                      <span>Inspeksi</span>
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Paginasi */}
      <div className="flex items-center justify-between border-t border-[#DEDCD1] pt-4 text-xs">
        <span className="font-mono tabular-nums text-[#5E5D59]">
          Halaman {formatAngka(halaman)} dari {formatAngka(totalHalaman)}
        </span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={halaman <= 1}
            onClick={() => setHalaman((h) => Math.max(1, h - 1))}
            className="btn-secondary inline-flex items-center gap-1 disabled:opacity-40"
          >
            <ChevronLeft className="size-3.5" strokeWidth={1.75} aria-hidden />
            <span>Sebelumnya</span>
          </button>
          <button
            type="button"
            disabled={halaman >= totalHalaman}
            onClick={() => setHalaman((h) => Math.min(totalHalaman, h + 1))}
            className="btn-secondary inline-flex items-center gap-1 disabled:opacity-40"
          >
            <span>Berikutnya</span>
            <ChevronRight className="size-3.5" strokeWidth={1.75} aria-hidden />
          </button>
        </div>
      </div>

      {/* Native <dialog> Inspector (Modern Web Guidance + DESIGN-CLAUDE.md) */}
      <dialog
        ref={dialogRef}
        aria-labelledby="judul-dialog-inspeksi"
        className="detail-dialog"
        {...({ closedby: "any" } as Record<string, string>)}
      >
        {terpilih && (
          <div className="flex max-h-[86vh] flex-col">
            <div className="flex items-start justify-between gap-4 border-b border-[#DEDCD1] bg-[#FAF9F5] px-6 py-4">
              <div>
                <p className="font-mono text-[11px] uppercase tracking-[0.06em] text-[#5E5D59]">
                  id_situs #{terpilih.id_situs}
                  {terpilih.id_analisis ? ` · id_analisis #${terpilih.id_analisis}` : ""}
                </p>
                <h1
                  id="judul-dialog-inspeksi"
                  className="font-serif-editorial mt-0.5 text-2xl font-normal text-[#141413]"
                >
                  {terpilih.domain}
                </h1>
                <p className="mt-0.5 break-all font-mono text-xs text-[#5E5D59]">
                  {terpilih.url_kanonikal}
                </p>
              </div>
              <form method="dialog">
                <button
                  type="submit"
                  aria-label="Tutup panel inspeksi"
                  autoFocus
                  className="rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] p-1.5 text-[#5E5D59] hover:border-[#141413] hover:text-[#141413]"
                >
                  <X className="size-4" strokeWidth={1.75} aria-hidden />
                </button>
              </form>
            </div>

            {terpilih.output_json_lengkap && (
              <div
                role="tablist"
                aria-label="Mode tampilan detail"
                className="flex border-b border-[#DEDCD1] bg-[#FAF9F5] px-6"
              >
                <button
                  type="button"
                  role="tab"
                  aria-selected={tabModal === "detail"}
                  onClick={() => setTabModal("detail")}
                  className="nav-tab px-3 py-2.5 text-xs font-medium text-[#141413]"
                >
                  Detail &amp; Konten
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={tabModal === "json"}
                  onClick={() => setTabModal("json")}
                  className="nav-tab px-3 py-2.5 text-xs font-medium text-[#141413]"
                >
                  Output JSONB LLM
                </button>
              </div>
            )}

            <div className="overflow-y-auto p-6 text-sm">
              {tabModal === "json" && terpilih.output_json_lengkap ? (
                <pre className="overflow-auto rounded-xl border border-[#353431] bg-[#141413] p-4 font-mono text-xs leading-relaxed text-[#FAF9F5]">
                  {JSON.stringify(terpilih.output_json_lengkap, null, 2)}
                </pre>
              ) : (
                <div className="space-y-5">
                  {terpilih.kode_kategori && (
                    <div className="editorial-card p-4">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-serif-editorial text-lg font-medium text-[#141413]">
                          {terpilih.nama_kategori || labelKategori(terpilih.kode_kategori)}
                        </span>
                        <span
                          className={`rounded-full border px-2.5 py-0.5 text-[11px] font-medium uppercase ${gayaBadgeLegalitas(
                            terpilih.status_legalitas
                          )}`}
                        >
                          {terpilih.status_legalitas}
                        </span>
                        {terpilih.status_keamanan && (
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-[11px] font-medium uppercase ${gayaBadgeKeamanan(
                              terpilih.status_keamanan
                            )}`}
                          >
                            {terpilih.status_keamanan.replace("_", " ")}
                          </span>
                        )}
                        <span className="ml-auto font-mono text-xs font-medium tabular-nums text-[#141413]">
                          Risiko {terpilih.skor_risiko}/100 · Yakin{" "}
                          {((terpilih.tingkat_keyakinan || 0) * 100).toFixed(0)}%
                        </span>
                      </div>
                      {terpilih.ringkasan_analisis && (
                        <p className="mt-2 text-xs leading-relaxed text-[#30302E]">
                          {terpilih.ringkasan_analisis}
                        </p>
                      )}
                      {Array.isArray(terpilih.indikator_terdeteksi) &&
                        terpilih.indikator_terdeteksi.length > 0 && (
                          <div className="mt-2.5 flex flex-wrap gap-1.5">
                            {terpilih.indikator_terdeteksi.map((ind, i) => (
                              <span
                                key={i}
                                className="rounded-md border border-[#DEDCD1] bg-[#FFFFFF] px-2 py-0.5 text-[11px] text-[#30302E]"
                              >
                                {ind}
                              </span>
                            ))}
                          </div>
                        )}
                    </div>
                  )}

                  <dl className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-3">
                    <div className="rounded-lg bg-[#F5F4EF] p-3">
                      <dt className="text-[#5E5D59]">Kategori Awal Sumber</dt>
                      <dd className="mt-1 font-medium text-[#141413]">
                        {labelKategori(terpilih.kategori_awal)}
                      </dd>
                    </div>
                    <div className="rounded-lg bg-[#F5F4EF] p-3">
                      <dt className="text-[#5E5D59]">Bahasa &amp; Kata</dt>
                      <dd className="mt-1 font-mono font-medium text-[#141413]">
                        {(terpilih.bahasa || "—").toUpperCase()} · {formatAngka(terpilih.jumlah_kata)}
                      </dd>
                    </div>
                    <div className="rounded-lg bg-[#F5F4EF] p-3">
                      <dt className="text-[#5E5D59]">SSL / TLD</dt>
                      <dd className="mt-1 font-mono font-medium text-[#141413]">
                        {terpilih.ssl_valid ? "SSL Valid" : "Non-SSL/Invalid"} · .{terpilih.tld || "—"}
                      </dd>
                    </div>
                  </dl>

                  <div>
                    <h2 className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
                      Judul &amp; Deskripsi Meta
                    </h2>
                    <p className="mt-1 text-sm font-medium text-[#141413]">
                      {terpilih.judul || "(Tidak ada judul)"}
                    </p>
                    <p className="mt-1 text-xs text-[#5E5D59]">
                      {terpilih.deskripsi_meta || "(Deskripsi meta kosong — kandidat data imputation)"}
                    </p>
                  </div>

                  <div>
                    <h2 className="text-xs font-semibold uppercase tracking-[0.06em] text-[#5E5D59]">
                      Cuplikan Konten Teks Bersih
                    </h2>
                    <p className="mt-1 max-h-48 overflow-auto rounded-lg border border-[#DEDCD1] bg-[#FAF9F5] p-3 text-xs leading-relaxed text-[#30302E]">
                      {terpilih.teks_pratinjau || "(Teks kosong)"}
                    </p>
                  </div>

                  <p className="font-mono text-[11px] text-[#5E5D59]">
                    Waktu catat: {formatWaktuSingkat(terpilih.dianalisis_pada || terpilih.waktu_crawl)}
                  </p>
                </div>
              )}
            </div>
          </div>
        )}
      </dialog>
    </div>
  );
}
