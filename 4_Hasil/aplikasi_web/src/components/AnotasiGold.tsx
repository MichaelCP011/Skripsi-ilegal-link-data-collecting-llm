"use client";

import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Check,
  Database,
  Download,
  Eye,
  EyeOff,
  Image as ImageIcon,
  Keyboard,
  Languages,
  Maximize2,
  RefreshCw,
  RotateCcw,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Trash2,
  X,
} from "lucide-react";
import {
  formatAngka,
  gayaBadgeKeamanan,
  gayaBadgeLegalitas,
  labelKategori,
} from "@/lib/format";

interface LabelGold {
  kode_kategori: string;
  status_legalitas: "ilegal" | "legal" | "tidak_pasti";
  status_keamanan: "tidak_aman" | "aman" | "mencurigakan";
  sumber_verifikasi: string;
  catatan: string;
  diverifikasi_pada: string | null;
}

interface BuktiVerifikasi {
  screenshot_path: string;
  urlscan_uuid: string;
  urlscan_malicious: boolean | null;
  urlscan_skor: number | null;
  urlscan_ringkasan: string;
  vt_malicious: number | null;
  vt_suspicious: number | null;
  vt_harmless: number | null;
  vt_undetected: number | null;
  vt_kategori: string[];
  vt_sumber: string;
  vt_diperiksa_pada: string | null;
  judul_terjemahan_id: string;
  teks_terjemahan_id: string;
}

interface ItemGold {
  urutan_uji: number;
  id_situs: number;
  domain_defanged: string;
  url_defanged: string;
  tld: string;
  ssl_valid: boolean | null;
  ssl_issuer: string;
  adalah_shortener: boolean;
  status_http: number | null;
  jumlah_redirect: number;
  status_crawl: string;
  judul: string;
  deskripsi_meta: string;
  teks_bersih: string;
  bahasa: string;
  jumlah_kata: number;
  catatan_otoritas: string;
  bukti: BuktiVerifikasi;
  label_gold: LabelGold | null;
}

interface ResponGold {
  koneksi_db: { terhubung: boolean; pesan: string };
  antrean_tersedia: boolean;
  vt_siap?: boolean;
  ringkasan: {
    total_antrean: number;
    total_terlabeli: number;
    sisa: number;
    distribusi_label: { kode_kategori: string; jumlah: number }[];
  };
  items: ItemGold[];
  error?: string;
}

type ModeFilter = "belum" | "semua" | "sudah";

interface OpsiKategoriGold {
  tombol: string;
  kode: string;
  nama: string;
  ringkas: string;
  legalitasDefault: "ilegal" | "legal" | "tidak_pasti";
  keamananDefault: "tidak_aman" | "aman" | "mencurigakan";
  aksen: string;
}

const DAFTAR_KATEGORI: OpsiKategoriGold[] = [
  {
    tombol: "1",
    kode: "judi_online",
    nama: "Judi Online",
    ringkas: "Slot, togel, kasino, taruhan bola, RTP/maxwin, agen atau susupan judi.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#D97757",
  },
  {
    tombol: "2",
    kode: "pinjol_ilegal",
    nama: "Pinjol Ilegal",
    ringkas: "Pinjaman tanpa izin OJK, cair instan tanpa verifikasi, APK luar toko, jasa galbay.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#A85532",
  },
  {
    tombol: "3",
    kode: "phishing_scam",
    nama: "Phishing & Penipuan",
    ringkas: "Login palsu bank/e-wallet, pencurian OTP, undian/bansos palsu, investasi bodong.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#B84A39",
  },
  {
    tombol: "4",
    kode: "bajakan",
    nama: "Situs Bajakan",
    ringkas: "Streaming film/olahraga tanpa lisensi, software crack, aktivator, mod APK.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#D4A259",
  },
  {
    tombol: "5",
    kode: "malware",
    nama: "Malware & Bahaya",
    ringkas: "Penyebar trojan, ransomware, skrip injeksi, atau APK/EXE unduhan berbahaya.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#8F392A",
  },
  {
    tombol: "6",
    kode: "pornografi",
    nama: "Pornografi Ilegal",
    ringkas: "Situs penyedia konten pornografi eksplisit yang melanggar UU Pornografi & ITE.",
    legalitasDefault: "ilegal",
    keamananDefault: "tidak_aman",
    aksen: "#7D4438",
  },
  {
    tombol: "7",
    kode: "legal_aman",
    nama: "Legal & Aman",
    ringkas: "Situs resmi, berita (termasuk berita tentang judol/pinjol), kampus, pemerintah, OJK.",
    legalitasDefault: "legal",
    keamananDefault: "aman",
    aksen: "#788C5D",
  },
  {
    tombol: "8",
    kode: "parkir_mati",
    nama: "Parkir / Mati",
    ringkas: "Domain parkir/dijual, error 403/404/500, hadangan WAF, atau konten kosong/minim.",
    legalitasDefault: "tidak_pasti",
    keamananDefault: "mencurigakan",
    aksen: "#87867F",
  },
  {
    tombol: "9",
    kode: "lainnya",
    nama: "Lainnya",
    ringkas: "Situs aktif dengan konten nyata yang tidak termasuk 8 kategori spesifik di atas.",
    legalitasDefault: "tidak_pasti",
    keamananDefault: "aman",
    aksen: "#5E5D59",
  },
];

export default function AnotasiGold() {
  const progressId = useId();
  const catatanId = useId();
  const dialogPanduanRef = useRef<HTMLDialogElement | null>(null);
  const dialogGambarRef = useRef<HTMLDialogElement | null>(null);

  const [data, setData] = useState<ResponGold | null>(null);
  const [memuat, setMemuat] = useState(true);
  const [sedangInisiasi, setSedangInisiasi] = useState(false);
  const [sedangSimpan, setSedangSimpan] = useState(false);
  const [sedangTerjemah, setSedangTerjemah] = useState(false);
  const [sedangCekBukti, setSedangCekBukti] = useState(false);
  const [modeTerjemah, setModeTerjemah] = useState(false);
  const [filter, setFilter] = useState<ModeFilter>("belum");
  const [idAktif, setIdAktif] = useState<number | null>(null);
  const [tampilkanOtoritas, setTampilkanOtoritas] = useState(false);
  const [catatan, setCatatan] = useState("");
  const [overrideLegalitas, setOverrideLegalitas] = useState<"ilegal" | "legal" | "tidak_pasti" | null>(null);
  const [overrideKeamanan, setOverrideKeamanan] = useState<"tidak_aman" | "aman" | "mencurigakan" | null>(null);
  const [pesanStatus, setPesanStatus] = useState("");
  const [riwayatId, setRiwayatId] = useState<number[]>([]);

  const muatData = useCallback(async () => {
    setMemuat(true);
    try {
      const resp = await fetch("/api/gold-standard", { cache: "no-store" });
      const json = (await resp.json()) as ResponGold;
      setData(json);
    } catch {
      setData({
        koneksi_db: { terhubung: false, pesan: "Gagal menghubungi API lokal." },
        antrean_tersedia: false,
        ringkasan: { total_antrean: 0, total_terlabeli: 0, sisa: 0, distribusi_label: [] },
        items: [],
      });
    } finally {
      setMemuat(false);
    }
  }, []);

  useEffect(() => {
    muatData();
  }, [muatData]);

  const daftarTersaring = useMemo(() => {
    if (!data?.items) return [];
    if (filter === "belum") return data.items.filter((it) => it.label_gold === null);
    if (filter === "sudah") return data.items.filter((it) => it.label_gold !== null);
    return data.items;
  }, [data, filter]);

  const indeksAktif = useMemo(() => {
    if (daftarTersaring.length === 0) return -1;
    if (idAktif !== null) {
      const found = daftarTersaring.findIndex((it) => it.id_situs === idAktif);
      if (found >= 0) return found;
    }
    return 0;
  }, [daftarTersaring, idAktif]);

  const itemAktif = indeksAktif >= 0 ? daftarTersaring[indeksAktif] : null;

  // Sinkronkan form catatan, override, dan mode terjemahan otomatis jika terjemahan sudah tersedia
  useEffect(() => {
    if (!itemAktif) {
      setCatatan("");
      setOverrideLegalitas(null);
      setOverrideKeamanan(null);
      setModeTerjemah(false);
      return;
    }
    setCatatan(itemAktif.label_gold?.catatan || "");
    setOverrideLegalitas(itemAktif.label_gold?.status_legalitas ?? null);
    setOverrideKeamanan(itemAktif.label_gold?.status_keamanan ?? null);
    // Jika situs berbahasa asing & sudah punya cache terjemahan, langsung tampilkan terjemahan ID
    setModeTerjemah(
      itemAktif.bahasa !== "id" && Boolean(itemAktif.bukti?.teks_terjemahan_id)
    );
  }, [itemAktif]);

  const perbaruiBuktiLokal = useCallback((idSitus: number, buktiBaru: BuktiVerifikasi, vtSiap?: boolean) => {
    setData((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        vt_siap: vtSiap !== undefined ? vtSiap : prev.vt_siap,
        items: prev.items.map((it) =>
          it.id_situs === idSitus ? { ...it, bukti: buktiBaru } : it
        ),
      };
    });
  }, []);

  const jalankanTerjemah = useCallback(async () => {
    if (!itemAktif || sedangTerjemah) return;
    if (itemAktif.bukti?.teks_terjemahan_id) {
      setModeTerjemah((v) => !v);
      return;
    }
    setSedangTerjemah(true);
    try {
      const resp = await fetch("/api/gold-standard/bukti", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id_situs: itemAktif.id_situs, aksi: "terjemah" }),
      });
      const json = await resp.json();
      if (resp.ok && json.bukti) {
        perbaruiBuktiLokal(itemAktif.id_situs, json.bukti, json.vt_siap);
        setModeTerjemah(true);
        setPesanStatus(`Teks #${itemAktif.urutan_uji} berhasil diterjemahkan secara literal ke Bahasa Indonesia (non-LLM).`);
      } else {
        setPesanStatus(`Gagal menerjemahkan: ${json.error || "layanan terjemahan sedang sibuk."}`);
      }
    } catch {
      setPesanStatus("Gagal menghubungi layanan terjemahan lokal.");
    } finally {
      setSedangTerjemah(false);
    }
  }, [itemAktif, perbaruiBuktiLokal, sedangTerjemah]);

  const jalankanCekEksternal = useCallback(async () => {
    if (!itemAktif || sedangCekBukti) return;
    setSedangCekBukti(true);
    try {
      const resp = await fetch("/api/gold-standard/bukti", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id_situs: itemAktif.id_situs, aksi: "cek_eksternal" }),
      });
      const json = await resp.json();
      if (resp.ok && json.bukti) {
        perbaruiBuktiLokal(itemAktif.id_situs, json.bukti, json.vt_siap);
        const b = json.bukti as BuktiVerifikasi;
        const infoParts: string[] = [];
        infoParts.push(b.screenshot_path ? "Screenshot urlscan.io ditemukan" : "Belum ada arsip PNG di urlscan.io");
        if (b.vt_malicious !== null && b.vt_malicious !== undefined) {
          infoParts.push(`VirusTotal: ${b.vt_malicious} malicious / ${b.vt_suspicious ?? 0} suspicious`);
        } else if (!json.vt_siap) {
          infoParts.push("VIRUSTOTAL_API_KEY belum diisi di .env");
        } else {
          infoParts.push("Domain/URL belum terdata di VirusTotal");
        }
        setPesanStatus(`#${itemAktif.urutan_uji}: ${infoParts.join(" · ")}.`);
      } else {
        setPesanStatus(`Gagal cek bukti eksternal: ${json.error || "kesalahan server"}`);
      }
    } catch {
      setPesanStatus("Gagal menghubungi API bukti eksternal.");
    } finally {
      setSedangCekBukti(false);
    }
  }, [itemAktif, perbaruiBuktiLokal, sedangCekBukti]);

  const pindahRelatif = useCallback(
    (delta: number) => {
      if (daftarTersaring.length === 0) return;
      const nextIdx = Math.max(0, Math.min(daftarTersaring.length - 1, indeksAktif + delta));
      setIdAktif(daftarTersaring[nextIdx].id_situs);
    },
    [daftarTersaring, indeksAktif]
  );

  const simpanLabel = useCallback(
    async (opsi: OpsiKategoriGold) => {
      if (!itemAktif || sedangSimpan) return;
      setSedangSimpan(true);

      const legalitasFinal = overrideLegalitas ?? opsi.legalitasDefault;
      const keamananFinal = overrideKeamanan ?? opsi.keamananDefault;
      const pakaiVt = itemAktif.bukti?.vt_malicious !== null && itemAktif.bukti?.vt_malicious !== undefined;
      const pakaiSs = Boolean(itemAktif.bukti?.screenshot_path);
      const sumberVerifikasi =
        pakaiVt || pakaiSs
          ? "triangulasi_visual_vt_manual"
          : tampilkanOtoritas && itemAktif.catatan_otoritas
          ? "manual_blind_dan_otoritas"
          : "manual_blind";

      // Hitung target berikutnya sebelum daftar berubah
      const berikutnya =
        filter === "belum"
          ? daftarTersaring[indeksAktif + 1]?.id_situs ?? daftarTersaring[indeksAktif - 1]?.id_situs ?? null
          : daftarTersaring[indeksAktif + 1]?.id_situs ?? itemAktif.id_situs;

      try {
        const resp = await fetch("/api/gold-standard", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            id_situs: itemAktif.id_situs,
            kode_kategori: opsi.kode,
            status_legalitas: legalitasFinal,
            status_keamanan: keamananFinal,
            sumber_verifikasi: sumberVerifikasi,
            catatan: catatan.trim(),
          }),
        });
        const json = await resp.json();
        if (!resp.ok) {
          setPesanStatus(`Gagal menyimpan: ${json.error || "kesalahan server"}`);
          return;
        }

        // Perbarui state lokal secara instan tanpa flicker reload
        setData((prev) => {
          if (!prev) return prev;
          const itemsBaru = prev.items.map((it) =>
            it.id_situs === itemAktif.id_situs ? { ...it, label_gold: json.label_gold } : it
          );
          const hitungan = new Map<string, number>();
          let totalTerlabeli = 0;
          for (const it of itemsBaru) {
            if (it.label_gold) {
              totalTerlabeli += 1;
              const k = it.label_gold.kode_kategori;
              hitungan.set(k, (hitungan.get(k) || 0) + 1);
            }
          }
          return {
            ...prev,
            items: itemsBaru,
            ringkasan: {
              total_antrean: itemsBaru.length,
              total_terlabeli: totalTerlabeli,
              sisa: Math.max(0, itemsBaru.length - totalTerlabeli),
              distribusi_label: Array.from(hitungan.entries())
                .map(([kode_kategori, jumlah]) => ({ kode_kategori, jumlah }))
                .sort((a, b) => b.jumlah - a.jumlah),
            },
          };
        });

        setRiwayatId((prev) => [itemAktif.id_situs, ...prev.filter((x) => x !== itemAktif.id_situs)].slice(0, 30));
        setPesanStatus(
          `#${itemAktif.urutan_uji} tersimpan sebagai ${opsi.nama} (${legalitasFinal} / ${keamananFinal}).`
        );
        setOverrideLegalitas(null);
        setOverrideKeamanan(null);
        setCatatan("");
        if (berikutnya !== null) {
          setIdAktif(berikutnya);
        }
      } catch {
        setPesanStatus("Gagal menghubungi server saat menyimpan label.");
      } finally {
        setSedangSimpan(false);
      }
    },
    [
      catatan,
      daftarTersaring,
      filter,
      indeksAktif,
      itemAktif,
      overrideKeamanan,
      overrideLegalitas,
      sedangSimpan,
      tampilkanOtoritas,
    ]
  );

  const hapusLabelAktif = useCallback(async () => {
    if (!itemAktif || !itemAktif.label_gold || sedangSimpan) return;
    setSedangSimpan(true);
    try {
      const resp = await fetch(`/api/gold-standard?id_situs=${itemAktif.id_situs}`, {
        method: "DELETE",
      });
      if (resp.ok) {
        setData((prev) => {
          if (!prev) return prev;
          const itemsBaru = prev.items.map((it) =>
            it.id_situs === itemAktif.id_situs ? { ...it, label_gold: null } : it
          );
          const hitungan = new Map<string, number>();
          let totalTerlabeli = 0;
          for (const it of itemsBaru) {
            if (it.label_gold) {
              totalTerlabeli += 1;
              hitungan.set(it.label_gold.kode_kategori, (hitungan.get(it.label_gold.kode_kategori) || 0) + 1);
            }
          }
          return {
            ...prev,
            items: itemsBaru,
            ringkasan: {
              total_antrean: itemsBaru.length,
              total_terlabeli: totalTerlabeli,
              sisa: Math.max(0, itemsBaru.length - totalTerlabeli),
              distribusi_label: Array.from(hitungan.entries())
                .map(([kode_kategori, jumlah]) => ({ kode_kategori, jumlah }))
                .sort((a, b) => b.jumlah - a.jumlah),
            },
          };
        });
        setPesanStatus(`Label #${itemAktif.urutan_uji} dihapus dan dikembalikan ke antrean belum berlabel.`);
      }
    } finally {
      setSedangSimpan(false);
    }
  }, [itemAktif, sedangSimpan]);

  const kembaliKeTerakhir = useCallback(() => {
    if (riwayatId.length === 0) return;
    const targetId = riwayatId[0];
    setFilter("semua");
    setIdAktif(targetId);
    setPesanStatus("Membuka kembali situs terakhir yang baru saja dilabeli untuk revisi.");
  }, [riwayatId]);

  const jalankanInisialisasi = async () => {
    setSedangInisiasi(true);
    setPesanStatus("");
    try {
      const resp = await fetch("/api/gold-standard", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ aksi: "inisialisasi", seed: 42 }),
      });
      const json = await resp.json();
      if (!resp.ok) {
        setPesanStatus(`Gagal inisialisasi: ${json.error || "kesalahan server"}`);
      } else {
        setPesanStatus(json.pesan || "Antrean 250 sampel berhasil disiapkan.");
        await muatData();
      }
    } catch {
      setPesanStatus("Gagal menghubungi server untuk menyiapkan sampel.");
    } finally {
      setSedangInisiasi(false);
    }
  };

  // Pintasan keyboard 1-9, Panah Kiri/Kanan, U (undo/revisi), H (hint), ? (panduan)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (dialogPanduanRef.current?.open || dialogGambarRef.current?.open) return;

      const target = e.target as HTMLElement | null;
      const sedangMengetik =
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable);
      if (sedangMengetik) return;

      if (e.key >= "1" && e.key <= "9") {
        const opsi = DAFTAR_KATEGORI.find((k) => k.tombol === e.key);
        if (opsi && itemAktif) {
          e.preventDefault();
          void simpanLabel(opsi);
        }
        return;
      }

      if (e.key === "ArrowRight") {
        e.preventDefault();
        pindahRelatif(1);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        pindahRelatif(-1);
      } else if (e.key === "u" || e.key === "U") {
        e.preventDefault();
        kembaliKeTerakhir();
      } else if (e.key === "h" || e.key === "H") {
        e.preventDefault();
        setTampilkanOtoritas((v) => !v);
      } else if (e.key === "t" || e.key === "T") {
        e.preventDefault();
        void jalankanTerjemah();
      } else if (e.key === "v" || e.key === "V") {
        e.preventDefault();
        void jalankanCekEksternal();
      } else if (e.key === "?") {
        e.preventDefault();
        dialogPanduanRef.current?.showModal();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [itemAktif, jalankanCekEksternal, jalankanTerjemah, kembaliKeTerakhir, pindahRelatif, simpanLabel]);

  const totalAntrean = data?.ringkasan.total_antrean ?? 0;
  const totalTerlabeli = data?.ringkasan.total_terlabeli ?? 0;
  const persen = totalAntrean > 0 ? (totalTerlabeli / totalAntrean) * 100 : 0;

  return (
    <div className="space-y-8">
      {/* Header Editorial & Progress Bar */}
      <section className="flex flex-col gap-5 border-b border-[#DEDCD1] pb-6">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="space-y-2">
            <p className="text-xs font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
              EVALUASI BAB IV · ZERO-CLICK BLIND ANNOTATION
            </p>
            <h1 className="font-serif-editorial text-3xl font-normal tracking-[-0.02em] text-[#141413] sm:text-4xl">
              Anotasi Gold Standard
            </h1>
            <p className="max-w-[64ch] text-sm leading-relaxed text-[#30302E]">
              Inspeksi bukti teks polos hasil pemindaian VPS tanpa membuka tautan asli. Jawaban LLM
              disembunyikan agar penilaian tetap objektif. Tekan tombol angka{" "}
              <kbd className="rounded border border-[#DEDCD1] bg-[#F0EEE6] px-1.5 py-0.5 font-mono text-xs text-[#141413]">
                1
              </kbd>
              –
              <kbd className="rounded border border-[#DEDCD1] bg-[#F0EEE6] px-1.5 py-0.5 font-mono text-xs text-[#141413]">
                9
              </kbd>{" "}
              untuk menyimpan langsung ke PostgreSQL.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => dialogPanduanRef.current?.showModal()}
              className="btn-secondary inline-flex items-center gap-2"
            >
              <BookOpen className="size-4" strokeWidth={1.6} aria-hidden />
              Panduan Kriteria
              <kbd className="rounded bg-[#F0EEE6] px-1.5 py-0.5 font-mono text-[11px] text-[#5E5D59]">
                ?
              </kbd>
            </button>
            <a
              href="/api/gold-standard?format=csv"
              className="btn-secondary inline-flex items-center gap-2"
            >
              <Download className="size-4" strokeWidth={1.6} aria-hidden />
              Ekspor CSV
            </a>
            <button
              type="button"
              onClick={() => void muatData()}
              className="btn-secondary inline-flex items-center gap-2"
              aria-label="Muat ulang antrean Gold Standard"
            >
              <RefreshCw className={`size-4 ${memuat ? "animate-spin" : ""}`} strokeWidth={1.6} aria-hidden />
              Muat Ulang
            </button>
          </div>
        </div>

        {/* Native Semantic <progress> + Ringkasan */}
        {data?.koneksi_db.terhubung && data.antrean_tersedia && (
          <div className="editorial-card flex flex-col gap-3 p-5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
              <label htmlFor={progressId} className="font-medium text-[#141413]">
                Progres Verifikasi Gold Standard
              </label>
              <span className="font-mono text-xs tabular-nums text-[#30302E]">
                {formatAngka(totalTerlabeli)} / {formatAngka(totalAntrean)} situs (
                {persen.toFixed(1).replace(".", ",")}%) · sisa {formatAngka(data.ringkasan.sisa)}
              </span>
            </div>
            <progress
              id={progressId}
              className="gold-progress h-2.5 w-full"
              value={totalTerlabeli}
              max={Math.max(1, totalAntrean)}
            />
            {data.ringkasan.distribusi_label.length > 0 && (
              <div className="flex flex-wrap items-center gap-1.5 pt-1">
                {data.ringkasan.distribusi_label.map((d) => (
                  <span
                    key={d.kode_kategori}
                    className="inline-flex items-center gap-1.5 rounded-full border border-[#DEDCD1] bg-[#FFFFFF] px-2.5 py-0.5 font-mono text-[11px] text-[#30302E]"
                  >
                    <span>{labelKategori(d.kode_kategori)}</span>
                    <strong className="text-[#141413]">{d.jumlah}</strong>
                  </span>
                ))}
              </div>
            )}
          </div>
        )}
      </section>

      {/* Polite Live Region untuk pengumuman simpan (Modern Web Guidance) */}
      <div
        role="status"
        aria-live="polite"
        className={`min-h-[24px] text-xs font-medium ${
          pesanStatus ? "text-[#4E6136]" : "text-transparent"
        }`}
      >
        {pesanStatus || "Siap."}
      </div>

      {/* State 1: Memuat */}
      {memuat && (
        <div className="editorial-card p-10 text-center text-sm text-[#5E5D59]">
          Menghubungkan ke PostgreSQL dan memuat antrean sampel uji...
        </div>
      )}

      {/* State 2: PostgreSQL Belum Aktif */}
      {!memuat && data && !data.koneksi_db.terhubung && (
        <div className="editorial-card-elevated mx-auto max-w-2xl space-y-4 p-8">
          <div className="flex items-center gap-3 text-[#B84A39]">
            <Database className="size-5 shrink-0" strokeWidth={1.6} aria-hidden />
            <h2 className="font-serif-editorial text-2xl font-medium text-[#141413]">
              PostgreSQL Belum Aktif
            </h2>
          </div>
          <p className="text-sm leading-relaxed text-[#30302E]">
            Halaman anotasi membaca data teks bersih langsung dari basis data lokal{" "}
            <code className="rounded bg-[#F0EEE6] px-1.5 py-0.5 text-xs">skripsi_warehouse</code>{" "}
            (port <code className="rounded bg-[#F0EEE6] px-1.5 py-0.5 text-xs">5433</code>) agar
            setiap label otomatis tersimpan ke{" "}
            <code className="rounded bg-[#F0EEE6] px-1.5 py-0.5 text-xs">tabel_evaluasi_gold</code>.
          </p>
          <ol className="list-decimal space-y-1.5 pl-5 text-sm text-[#30302E]">
            <li>Nyalakan aplikasi <strong>Docker Desktop</strong> di Windows.</li>
            <li>
              Pastikan kontainer <code className="rounded bg-[#F0EEE6] px-1 py-0.5 text-xs">skripsi_warehouse_db</code> berjalan (atau jalankan{" "}
              <code className="rounded bg-[#F0EEE6] px-1 py-0.5 text-xs">docker compose up -d</code>).
            </li>
            <li>Klik tombol <strong>Muat Ulang</strong> di bawah ini untuk langsung mulai melabeli.</li>
          </ol>
          <div className="pt-2">
            <button type="button" onClick={() => void muatData()} className="btn-clay">
              Cek Koneksi & Muat Ulang
            </button>
          </div>
        </div>
      )}

      {/* State 3: PostgreSQL Aktif tapi Antrean 250 Sampel Belum Dibangkitkan */}
      {!memuat && data && data.koneksi_db.terhubung && !data.antrean_tersedia && (
        <div className="editorial-card-elevated mx-auto max-w-2xl space-y-4 p-8">
          <h2 className="font-serif-editorial text-2xl font-medium text-[#141413]">
            Siapkan 250 Sampel Uji Terstratifikasi
          </h2>
          <p className="text-sm leading-relaxed text-[#30302E]">
            Tabel antrean uji (<code className="rounded bg-[#F0EEE6] px-1 py-0.5 text-xs">antrean_sampel_gold</code>)
            masih kosong. Sistem akan menarik tepat <strong>250 situs unik</strong> secara{" "}
            <em>Stratified Random Sampling</em> (<code className="rounded bg-[#F0EEE6] px-1 py-0.5 text-xs">seed = 42</code>)
            lintas seluruh kategori termasuk situs parkir/galat, lalu mengacak urutannya agar proses
            pelabelan benar-benar <em>blind</em>.
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-2">
            <button
              type="button"
              onClick={() => void jalankanInisialisasi()}
              disabled={sedangInisiasi}
              className="btn-clay"
            >
              {sedangInisiasi ? "Menyiapkan 250 Sampel..." : "Bangkitkan 250 Sampel Uji Sekarang"}
            </button>
            <span className="font-mono text-xs text-[#5E5D59]">
              Atau jalankan: 3_Modelling\buat_sampel_uji.py
            </span>
          </div>
        </div>
      )}

      {/* State 4: Workspace Anotasi Aktif */}
      {!memuat && data && data.koneksi_db.terhubung && data.antrean_tersedia && (
        <div className="space-y-5">
          {/* Baris Filter & Navigasi Situs */}
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2" role="group" aria-label="Filter antrean">
              {(
                [
                  { id: "belum", label: `Belum Dilabeli (${data.ringkasan.sisa})` },
                  { id: "sudah", label: `Sudah Dilabeli (${data.ringkasan.total_terlabeli})` },
                  { id: "semua", label: `Semua (${data.ringkasan.total_antrean})` },
                ] as { id: ModeFilter; label: string }[]
              ).map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  data-active={filter === tab.id}
                  onClick={() => {
                    setFilter(tab.id);
                    setIdAktif(null);
                  }}
                  className="oat-pill"
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => setTampilkanOtoritas((v) => !v)}
                aria-pressed={tampilkanOtoritas}
                className="btn-secondary inline-flex items-center gap-1.5 text-xs"
              >
                {tampilkanOtoritas ? (
                  <Eye className="size-3.5" strokeWidth={1.6} aria-hidden />
                ) : (
                  <EyeOff className="size-3.5" strokeWidth={1.6} aria-hidden />
                )}
                Referensi Otoritas
                <kbd className="rounded bg-[#F0EEE6] px-1 font-mono text-[10px] text-[#5E5D59]">H</kbd>
              </button>

              {riwayatId.length > 0 && (
                <button
                  type="button"
                  onClick={kembaliKeTerakhir}
                  className="btn-secondary inline-flex items-center gap-1.5 text-xs"
                >
                  <RotateCcw className="size-3.5" strokeWidth={1.6} aria-hidden />
                  Revisi Terakhir
                  <kbd className="rounded bg-[#F0EEE6] px-1 font-mono text-[10px] text-[#5E5D59]">U</kbd>
                </button>
              )}

              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => pindahRelatif(-1)}
                  disabled={indeksAktif <= 0}
                  className="btn-secondary inline-flex items-center px-2.5 py-2 disabled:opacity-40"
                  aria-label="Situs sebelumnya"
                >
                  <ArrowLeft className="size-4" strokeWidth={1.6} aria-hidden />
                </button>
                <span className="min-w-[76px] text-center font-mono text-xs tabular-nums text-[#5E5D59]">
                  {daftarTersaring.length > 0 ? `${indeksAktif + 1} / ${daftarTersaring.length}` : "0 / 0"}
                </span>
                <button
                  type="button"
                  onClick={() => pindahRelatif(1)}
                  disabled={indeksAktif < 0 || indeksAktif >= daftarTersaring.length - 1}
                  className="btn-secondary inline-flex items-center px-2.5 py-2 disabled:opacity-40"
                  aria-label="Situs berikutnya"
                >
                  <ArrowRight className="size-4" strokeWidth={1.6} aria-hidden />
                </button>
              </div>
            </div>
          </div>

          {!itemAktif ? (
            <div className="editorial-card-elevated space-y-3 p-10 text-center">
              <div className="mx-auto flex size-10 items-center justify-center rounded-full bg-[#EFF4EA] text-[#4E6136]">
                <Check className="size-5" strokeWidth={1.8} aria-hidden />
              </div>
              <h2 className="font-serif-editorial text-2xl font-medium text-[#141413]">
                {filter === "belum"
                  ? "Seluruh 250 Sampel Uji Sudah Terlabeli"
                  : "Tidak Ada Situs pada Filter Ini"}
              </h2>
              <p className="mx-auto max-w-md text-sm text-[#5E5D59]">
                {filter === "belum"
                  ? "Gold Standard dataset di PostgreSQL sudah lengkap. Kamu dapat meninjau ulang pada tab Sudah Dilabeli, mengekspor CSV, atau menjalankan skrip evaluasi BAB IV."
                  : "Ubah pilihan filter di atas untuk melihat daftar situs lainnya."}
              </p>
            </div>
          ) : (
            /* Layout Asimetris 7/5 (DESIGN-CLAUDE.md Bagian 5.3) */
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              {/* KOLOM KIRI (7/12): Panel Pembaca Bukti Offline Aman */}
              <article className="editorial-card-elevated flex flex-col gap-5 p-6 lg:col-span-7">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#DEDCD1] pb-4">
                  <div className="flex items-center gap-2.5">
                    <span className="rounded-md bg-[#141413] px-2.5 py-1 font-mono text-xs font-medium text-[#FAF9F5]">
                      #{itemAktif.urutan_uji}
                    </span>
                    <span className="font-mono text-xs text-[#5E5D59]">
                      ID Situs: {itemAktif.id_situs}
                    </span>
                  </div>

                  {itemAktif.label_gold ? (
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="rounded-full bg-[#141413] px-2.5 py-0.5 text-xs font-medium text-[#FAF9F5]">
                        {labelKategori(itemAktif.label_gold.kode_kategori)}
                      </span>
                      <span
                        className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${gayaBadgeLegalitas(
                          itemAktif.label_gold.status_legalitas
                        )}`}
                      >
                        {itemAktif.label_gold.status_legalitas}
                      </span>
                      <span
                        className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${gayaBadgeKeamanan(
                          itemAktif.label_gold.status_keamanan
                        )}`}
                      >
                        {itemAktif.label_gold.status_keamanan}
                      </span>
                      <button
                        type="button"
                        onClick={() => void hapusLabelAktif()}
                        disabled={sedangSimpan}
                        className="ml-1 inline-flex items-center gap-1 rounded px-2 py-0.5 text-[11px] text-[#B84A39] hover:bg-[#F9ECE9]"
                        aria-label="Hapus label situs ini"
                      >
                        <Trash2 className="size-3.5" strokeWidth={1.6} aria-hidden />
                        Hapus
                      </button>
                    </div>
                  ) : (
                    <span className="rounded-full bg-[#F0EEE6] px-2.5 py-0.5 font-mono text-[11px] text-[#5E5D59]">
                      Belum berlabel
                    </span>
                  )}
                </div>

                {/* URL & Domain Defanged (Teks Mati 100% Aman) */}
                <div className="space-y-1.5 rounded-xl border border-[#DEDCD1] bg-[#FAF9F5] p-4">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
                      URL Defanged (Teks Mati — Tidak Dapat Diklik)
                    </span>
                    <span className="font-mono text-[11px] text-[#5E5D59]">
                      TLD: .{itemAktif.tld}
                    </span>
                  </div>
                  <p className="font-mono text-sm font-medium break-all text-[#141413] select-text">
                    {itemAktif.domain_defanged}
                  </p>
                  <p className="font-mono text-xs break-all text-[#5E5D59] select-text">
                    {itemAktif.url_defanged}
                  </p>
                </div>

                {/* Strip Metadata Teknis Pasif */}
                <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <div className="rounded-lg border border-[#DEDCD1] bg-[#F5F4EF] px-3 py-2">
                    <dt className="text-[11px] text-[#5E5D59]">HTTP / Crawl</dt>
                    <dd className="mt-0.5 font-mono text-xs font-medium text-[#141413]">
                      {itemAktif.status_http ?? "—"} · {itemAktif.status_crawl}
                    </dd>
                  </div>
                  <div className="rounded-lg border border-[#DEDCD1] bg-[#F5F4EF] px-3 py-2">
                    <dt className="text-[11px] text-[#5E5D59]">SSL / TLS</dt>
                    <dd className="mt-0.5 flex items-center gap-1 font-mono text-xs font-medium text-[#141413]">
                      {itemAktif.ssl_valid === true ? (
                        <>
                          <ShieldCheck className="size-3.5 text-[#788C5D]" strokeWidth={1.7} aria-hidden />
                          Valid
                        </>
                      ) : itemAktif.ssl_valid === false ? (
                        <>
                          <ShieldAlert className="size-3.5 text-[#B84A39]" strokeWidth={1.7} aria-hidden />
                          Tidak Valid
                        </>
                      ) : (
                        "—"
                      )}
                    </dd>
                  </div>
                  <div className="rounded-lg border border-[#DEDCD1] bg-[#F5F4EF] px-3 py-2">
                    <dt className="text-[11px] text-[#5E5D59]">Redirect / Shortener</dt>
                    <dd className="mt-0.5 font-mono text-xs font-medium text-[#141413]">
                      {itemAktif.jumlah_redirect}× · {itemAktif.adalah_shortener ? "Ya" : "Tidak"}
                    </dd>
                  </div>
                  <div className="rounded-lg border border-[#DEDCD1] bg-[#F5F4EF] px-3 py-2">
                    <dt className="text-[11px] text-[#5E5D59]">Bahasa / Kata</dt>
                    <dd className="mt-0.5 font-mono text-xs font-medium text-[#141413]">
                      {itemAktif.bahasa} · {formatAngka(itemAktif.jumlah_kata)} kata
                    </dd>
                  </div>
                </dl>

                {itemAktif.ssl_issuer && itemAktif.ssl_issuer !== "—" && (
                  <p className="font-mono text-[11px] text-[#5E5D59]">
                    Penerbit SSL: <span className="text-[#30302E]">{itemAktif.ssl_issuer}</span>
                  </p>
                )}

                {/* Referensi Otoritas Opsional (Disembunyikan secara default untuk kemurnian blind) */}
                {tampilkanOtoritas && (
                  <div className="rounded-lg border border-[#E7D4A8] bg-[#FAF3E4] px-3.5 py-2.5 text-xs text-[#5E4718]">
                    <span className="font-semibold">Referensi Lintas-Sumber: </span>
                    {itemAktif.catatan_otoritas ||
                      "Tidak ada catatan otoritas khusus; putuskan murni dari isi teks dan URL."}
                  </div>
                )}

                {/* Panel Triangulasi Bukti Independen (VirusTotal + Screenshot Sandbox urlscan.io) */}
                <div className="space-y-3 rounded-xl border border-[#DEDCD1] bg-[#F5F4EF] p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Shield className="size-4 text-[#141413]" strokeWidth={1.6} aria-hidden />
                      <span className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#141413]">
                        Triangulasi Independen (VirusTotal & Sandbox urlscan.io)
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={() => void jalankanCekEksternal()}
                      disabled={sedangCekBukti}
                      className="btn-secondary inline-flex items-center gap-1.5 bg-[#FFFFFF] px-2.5 py-1.5 text-xs"
                    >
                      <RefreshCw
                        className={`size-3.5 ${sedangCekBukti ? "animate-spin" : ""}`}
                        strokeWidth={1.6}
                        aria-hidden
                      />
                      {sedangCekBukti ? "Memeriksa..." : "Cek VT & Screenshot"}
                      <kbd className="rounded bg-[#F0EEE6] px-1 font-mono text-[10px] text-[#5E5D59]">V</kbd>
                    </button>
                  </div>

                  {/* Baris Skor VirusTotal & urlscan */}
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    {itemAktif.bukti?.vt_malicious !== null && itemAktif.bukti?.vt_malicious !== undefined ? (
                      <>
                        <span
                          className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 font-mono text-[11px] font-medium ${
                            itemAktif.bukti.vt_malicious > 0
                              ? "border-[#E8C5BE] bg-[#F9ECE9] text-[#9E3A2B]"
                              : (itemAktif.bukti.vt_suspicious ?? 0) > 0
                              ? "border-[#E7D4A8] bg-[#FAF3E4] text-[#8E6521]"
                              : "border-[#CBD8BE] bg-[#EFF4EA] text-[#4E6136]"
                          }`}
                        >
                          VirusTotal: {itemAktif.bukti.vt_malicious} Malicious ·{" "}
                          {itemAktif.bukti.vt_suspicious ?? 0} Suspicious ·{" "}
                          {itemAktif.bukti.vt_harmless ?? 0} Harmless
                        </span>
                        {itemAktif.bukti.vt_kategori.map((tag) => (
                          <span
                            key={tag}
                            className="rounded-full border border-[#DEDCD1] bg-[#FFFFFF] px-2 py-0.5 font-mono text-[10px] text-[#30302E]"
                          >
                            {tag}
                          </span>
                        ))}
                      </>
                    ) : (
                      <span className="font-mono text-[11px] text-[#5E5D59]">
                        {data.vt_siap
                          ? "VirusTotal belum dicek untuk situs ini (tekan V untuk cek langsung)."
                          : "Isi VIRUSTOTAL_API_KEY di file .env untuk mengaktifkan skor 90+ antivirus."}
                      </span>
                    )}
                  </div>

                  {itemAktif.bukti?.urlscan_ringkasan && (
                    <p className="font-mono text-[11px] text-[#5E5D59]">
                      Sandbox urlscan.io: <span className="text-[#30302E]">{itemAktif.bukti.urlscan_ringkasan}</span>
                      {itemAktif.bukti.urlscan_skor !== null && (
                        <> · Skor risiko sandbox: <strong className="text-[#141413]">{itemAktif.bukti.urlscan_skor}</strong></>
                      )}
                    </p>
                  )}

                  {/* Pratinjau Gambar Screenshot PNG Statis */}
                  {itemAktif.bukti?.screenshot_path ? (
                    <div className="space-y-1.5">
                      <div className="relative overflow-hidden rounded-lg border border-[#DEDCD1] bg-[#FFFFFF]">
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        <img
                          src={itemAktif.bukti.screenshot_path}
                          alt={`Tangkapan layar statis sandbox untuk ${itemAktif.domain_defanged}`}
                          className="max-h-[260px] w-full object-cover object-top"
                        />
                        <button
                          type="button"
                          onClick={() => dialogGambarRef.current?.showModal()}
                          className="absolute right-2.5 bottom-2.5 inline-flex items-center gap-1.5 rounded-lg border border-[#DEDCD1] bg-[#FAF9F5]/95 px-2.5 py-1 text-xs font-medium text-[#141413] hover:bg-[#FFFFFF]"
                        >
                          <Maximize2 className="size-3.5" strokeWidth={1.6} aria-hidden />
                          Perbesar PNG
                        </button>
                      </div>
                      <p className="text-[11px] text-[#5E5D59]">
                        Gambar PNG statis diambil oleh server sandbox urlscan.io di luar negeri (aman, nol akses dari perangkat lokal).
                      </p>
                    </div>
                  ) : (
                    <div className="flex items-center gap-2 rounded-lg border border-dashed border-[#C2C0B6] bg-[#FAF9F5] px-3 py-2.5 text-xs text-[#5E5D59]">
                      <ImageIcon className="size-4 shrink-0" strokeWidth={1.5} aria-hidden />
                      <span>
                        Belum ada tangkapan layar PNG tersimpan. Tekan <kbd className="rounded border border-[#DEDCD1] bg-[#FFFFFF] px-1 font-mono text-[10px]">V</kbd> untuk mencari arsip screenshot di sandbox urlscan.io, atau jalankan skrip batch{" "}
                        <code className="text-[11px]">3_Modelling\perkaya_bukti_gold.py</code>.
                      </span>
                    </div>
                  )}
                </div>

                {/* Judul, Deskripsi Meta & Teks Polos (+ Tombol Terjemahan Non-LLM) */}
                <div className="space-y-4 border-t border-[#DEDCD1] pt-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
                      Judul & Konten Halaman ({modeTerjemah ? "Terjemahan ID — Non-LLM" : `Bahasa Asli: ${itemAktif.bahasa}`})
                    </h2>
                    <div className="flex items-center gap-1.5">
                      {itemAktif.bukti?.teks_terjemahan_id && (
                        <button
                          type="button"
                          onClick={() => setModeTerjemah((v) => !v)}
                          data-active={modeTerjemah}
                          className="oat-pill px-2.5 py-1 text-[11px]"
                        >
                          {modeTerjemah ? "Lihat Teks Asli" : "Lihat Terjemahan ID"}
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={() => void jalankanTerjemah()}
                        disabled={sedangTerjemah}
                        className="btn-secondary inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs"
                      >
                        <Languages className="size-3.5" strokeWidth={1.6} aria-hidden />
                        {sedangTerjemah
                          ? "Menerjemahkan..."
                          : itemAktif.bukti?.teks_terjemahan_id
                          ? "Ganti Bahasa"
                          : "Terjemahkan ke ID"}
                        <kbd className="rounded bg-[#F0EEE6] px-1 font-mono text-[10px] text-[#5E5D59]">T</kbd>
                      </button>
                    </div>
                  </div>

                  <div>
                    <p className="font-serif-editorial text-xl font-medium leading-snug text-[#141413]">
                      {modeTerjemah && itemAktif.bukti?.judul_terjemahan_id
                        ? itemAktif.bukti.judul_terjemahan_id
                        : itemAktif.judul || "(Judul halaman kosong)"}
                    </p>
                  </div>

                  {itemAktif.deskripsi_meta && (
                    <div>
                      <h3 className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
                        Deskripsi Meta
                      </h3>
                      <p className="mt-1 text-sm leading-relaxed text-[#30302E]">
                        {itemAktif.deskripsi_meta}
                      </p>
                    </div>
                  )}

                  <div>
                    <h3 className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
                      {modeTerjemah
                        ? "Terjemahan Literal Bahasa Indonesia (Non-LLM)"
                        : "Cuplikan Teks Bersih Halaman (Static Snapshot VPS)"}
                    </h3>
                    <div className="mt-1.5 max-h-[340px] overflow-y-auto rounded-xl border border-[#DEDCD1] bg-[#FAF9F5] p-4 text-sm leading-[1.7] whitespace-pre-wrap text-[#30302E]">
                      {modeTerjemah && itemAktif.bukti?.teks_terjemahan_id
                        ? itemAktif.bukti.teks_terjemahan_id
                        : itemAktif.teks_bersih ||
                          "(Tidak ada teks bersih yang terekstrak — periksa status HTTP/crawl untuk mempertimbangkan kategori Parkir / Mati.)"}
                    </div>
                  </div>
                </div>
              </article>

              {/* KOLOM KANAN (5/12): Panel Kontrol Keyboard 1-9 */}
              <aside className="editorial-card flex flex-col gap-5 p-6 lg:col-span-5">
                <div className="flex items-center justify-between gap-2 border-b border-[#DEDCD1] pb-3">
                  <div className="flex items-center gap-2">
                    <Keyboard className="size-4 text-[#D97757]" strokeWidth={1.7} aria-hidden />
                    <h2 className="text-sm font-semibold text-[#141413]">
                      Pilih Kategori (Tombol 1–9)
                    </h2>
                  </div>
                  <span className="font-mono text-[11px] text-[#5E5D59]">1 ketuk = simpan</span>
                </div>

                {/* Daftar 9 Kategori */}
                <div className="grid grid-cols-1 gap-2">
                  {DAFTAR_KATEGORI.map((kat) => {
                    const terpilih = itemAktif.label_gold?.kode_kategori === kat.kode;
                    return (
                      <button
                        key={kat.kode}
                        type="button"
                        disabled={sedangSimpan}
                        onClick={() => void simpanLabel(kat)}
                        className={`group flex min-h-[48px] items-start gap-3 rounded-xl border px-3.5 py-2.5 text-left transition ${
                          terpilih
                            ? "border-[#141413] bg-[#141413] text-[#FAF9F5]"
                            : "border-[#DEDCD1] bg-[#FFFFFF] text-[#141413] hover:border-[#C2C0B6] hover:bg-[#F0EEE6]"
                        }`}
                      >
                        <kbd
                          className={`mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-md border font-mono text-xs font-semibold ${
                            terpilih
                              ? "border-[#FAF9F5]/30 bg-[#FAF9F5]/15 text-[#FAF9F5]"
                              : "border-[#DEDCD1] bg-[#F5F4EF] text-[#141413]"
                          }`}
                        >
                          {kat.tombol}
                        </kbd>
                        <div className="min-w-0 flex-1">
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-sm font-medium">{kat.nama}</span>
                            <span
                              className={`font-mono text-[10px] ${
                                terpilih ? "text-[#FAF9F5]/80" : "text-[#5E5D59]"
                              }`}
                            >
                              {kat.legalitasDefault} · {kat.keamananDefault}
                            </span>
                          </div>
                          <p
                            className={`mt-0.5 text-xs leading-snug ${
                              terpilih ? "text-[#FAF9F5]/80" : "text-[#5E5D59]"
                            }`}
                          >
                            {kat.ringkas}
                          </p>
                        </div>
                      </button>
                    );
                  })}
                </div>

                {/* Penyesuaian Opsional (untuk kasus batas parkir_mati / lainnya) */}
                <div className="space-y-3 border-t border-[#DEDCD1] pt-4">
                  <p className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
                    Penyesuaian Opsional (Otomatis Mengikuti Kategori Jika Kosong)
                  </p>

                  <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                    <div>
                      <span className="mb-1 block text-xs text-[#5E5D59]">Status Legalitas</span>
                      <div className="flex flex-wrap gap-1">
                        {(["legal", "ilegal", "tidak_pasti"] as const).map((v) => (
                          <button
                            key={v}
                            type="button"
                            data-active={overrideLegalitas === v}
                            onClick={() => setOverrideLegalitas((cur) => (cur === v ? null : v))}
                            className="oat-pill px-2.5 py-1 text-[11px]"
                          >
                            {v}
                          </button>
                        ))}
                      </div>
                    </div>

                    <div>
                      <span className="mb-1 block text-xs text-[#5E5D59]">Status Keamanan</span>
                      <div className="flex flex-wrap gap-1">
                        {(["aman", "mencurigakan", "tidak_aman"] as const).map((v) => (
                          <button
                            key={v}
                            type="button"
                            data-active={overrideKeamanan === v}
                            onClick={() => setOverrideKeamanan((cur) => (cur === v ? null : v))}
                            className="oat-pill px-2.5 py-1 text-[11px]"
                          >
                            {v}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>

                  <div>
                    <label htmlFor={catatanId} className="mb-1 block text-xs text-[#5E5D59]">
                      Catatan Verifikasi (Opsional)
                    </label>
                    <input
                      id={catatanId}
                      type="text"
                      value={catatan}
                      onChange={(e) => setCatatan(e.target.value)}
                      placeholder="Contoh: Berita media resmi tentang judol -> legal_aman"
                      className="w-full rounded-lg border border-[#DEDCD1] bg-[#FFFFFF] px-3 py-2 text-xs text-[#141413] placeholder:text-[#87867F] focus:border-[#D97757] focus:outline-none"
                    />
                  </div>
                </div>

                {/* Petunjuk Pintasan Ringkas */}
                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-[#DEDCD1] pt-3 font-mono text-[11px] text-[#5E5D59]">
                  <span>1–9: Simpan</span>
                  <span>T: Terjemah</span>
                  <span>V: VT & PNG</span>
                  <span>← / →: Lewati</span>
                  <span>U: Revisi</span>
                  <span>?: Panduan</span>
                </div>
              </aside>
            </div>
          )}
        </div>
      )}

      {/* Native <dialog> Perbesar Screenshot PNG */}
      <dialog
        ref={dialogGambarRef}
        aria-labelledby="judul-zoom-ss"
        className="detail-dialog !max-w-[min(1040px,95vw)]"
      >
        <div className="flex items-center justify-between border-b border-[#DEDCD1] px-5 py-3.5">
          <div>
            <p className="font-mono text-[11px] text-[#5E5D59]">
              Tangkapan Layar Statis Sandbox urlscan.io
            </p>
            <h2 id="judul-zoom-ss" className="font-mono text-sm font-medium text-[#141413]">
              {itemAktif?.domain_defanged || "Pratinjau"}
            </h2>
          </div>
          <button
            type="button"
            onClick={() => dialogGambarRef.current?.close()}
            className="rounded-lg border border-[#DEDCD1] p-2 text-[#30302E] hover:bg-[#F0EEE6]"
            aria-label="Tutup pratinjau gambar"
          >
            <X className="size-4" strokeWidth={1.6} aria-hidden />
          </button>
        </div>
        <div className="max-h-[80vh] overflow-y-auto bg-[#F5F4EF] p-4">
          {itemAktif?.bukti?.screenshot_path && (
            /* eslint-disable-next-line @next/next/no-img-element */
            <img
              src={itemAktif.bukti.screenshot_path}
              alt={`Tangkapan layar penuh untuk ${itemAktif.domain_defanged}`}
              className="mx-auto w-full rounded-lg border border-[#DEDCD1]"
            />
          )}
        </div>
      </dialog>

      {/* Native <dialog> Panduan Kriteria BAB III (Modern Web Guidance) */}
      <dialog
        ref={dialogPanduanRef}
        aria-labelledby="judul-panduan-gold"
        className="detail-dialog"
      >
        <div className="flex items-center justify-between border-b border-[#DEDCD1] px-6 py-4">
          <div>
            <p className="text-[11px] font-semibold tracking-[0.06em] uppercase text-[#5E5D59]">
              ACUAN SUB-BAB 3.2 BAB III
            </p>
            <h2 id="judul-panduan-gold" className="font-serif-editorial text-2xl font-medium text-[#141413]">
              Panduan Kriteria Anotasi Gold Standard
            </h2>
          </div>
          <button
            type="button"
            onClick={() => dialogPanduanRef.current?.close()}
            className="rounded-lg border border-[#DEDCD1] p-2 text-[#30302E] hover:bg-[#F0EEE6]"
            aria-label="Tutup panduan"
          >
            <X className="size-4" strokeWidth={1.6} aria-hidden />
          </button>
        </div>

        <div className="max-h-[70vh] space-y-5 overflow-y-auto px-6 py-5 text-sm leading-relaxed text-[#30302E]">
          <div className="rounded-xl border border-[#DEDCD1] bg-[#F5F4EF] p-4">
            <h3 className="text-xs font-semibold tracking-[0.06em] uppercase text-[#141413]">
              4 Kaidah Kunci Disambiguasi (Anti-Bias)
            </h3>
            <ul className="mt-2 list-disc space-y-1.5 pl-5 text-xs">
              <li>
                <strong>Berita / Edukasi vs Pelaku Ilegal (R1):</strong> Artikel Kompas, Detik, Antara,
                OJK, atau Komdigi yang hanya <em>memberitakan</em> kasus judol/pinjol ilegal wajib
                dilabeli <strong>7 · Legal & Aman</strong>, bukan ilegal.
              </li>
              <li>
                <strong>Fintech Berizin OJK vs Pinjol Ilegal (R2):</strong> Layanan resmi berizin OJK
                (mis. Kredivo, Akulaku, Easycash, AdaKami, KreditPintar) adalah <strong>7 · Legal & Aman</strong>;
                klaim cair tanpa KTP/OJK, APK luar Play Store, atau jasa galbay adalah <strong>2 · Pinjol Ilegal</strong>.
              </li>
              <li>
                <strong>Halaman Kosong / Error / Parkir (R3):</strong> Jika teks hanya berisi error
                403/404, <em>domain for sale</em>, atau hadangan Cloudflare tanpa konten substansi,
                pilih <strong>8 · Parkir / Mati</strong> (meskipun domain pernah masuk daftar ancaman).
              </li>
              <li>
                <strong>Situs Legal Tersusupi Judol:</strong> Jika domain sah (mis. sekolah/kampus/toko)
                isi halamannya sudah dibajak menampilkan promosi slot gacor/RTP, pilih{" "}
                <strong>1 · Judi Online</strong> dan beri catatan <em>&quot;susupan/defacement&quot;</em>.
              </li>
            </ul>
          </div>

          <div className="space-y-2">
            <h3 className="text-xs font-semibold tracking-[0.06em] uppercase text-[#141413]">
              Ringkasan 9 Kategori & Tombol Pintasan
            </h3>
            <div className="divide-y divide-[#DEDCD1] rounded-xl border border-[#DEDCD1]">
              {DAFTAR_KATEGORI.map((k) => (
                <div key={k.kode} className="flex items-start gap-3 px-4 py-2.5 text-xs">
                  <kbd className="flex size-5 shrink-0 items-center justify-center rounded border border-[#DEDCD1] bg-[#F5F4EF] font-mono text-[11px] font-semibold text-[#141413]">
                    {k.tombol}
                  </kbd>
                  <div>
                    <strong className="text-[#141413]">{k.nama}</strong>{" "}
                    <span className="font-mono text-[11px] text-[#5E5D59]">
                      ({k.legalitasDefault} / {k.keamananDefault})
                    </span>
                    <p className="mt-0.5 text-[#30302E]">{k.ringkas}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </dialog>
    </div>
  );
}
