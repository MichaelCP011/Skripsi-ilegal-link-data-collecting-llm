export const LABEL_KATEGORI: Record<string, string> = {
  berisiko: "Berisiko",
  tidak_berisiko: "Tidak Berisiko",
  judi_online: "Judi Online",
  pinjol_ilegal: "Pinjol Ilegal",
  phishing_scam: "Phishing & Penipuan",
  bajakan: "Situs Bajakan",
  malware: "Malware & Bahaya",
  pornografi: "Pornografi Ilegal",
  legal_aman: "Legal & Aman",
  parkir_mati: "Parkir / Mati",
  lainnya: "Lainnya",
  tidak_diketahui: "Belum Berlabel",
};

// Palet visualisasi data selaras DESIGN-CLAUDE.md (warm editorial, tanpa ungu/neon)
export const WARNA_KATEGORI: Record<string, string> = {
  berisiko: "#B84A39",
  tidak_berisiko: "#788C5D",
  legal_aman: "#788C5D",
  judi_online: "#D97757",
  malware: "#8F392A",
  phishing_scam: "#B84A39",
  bajakan: "#D4A259",
  pinjol_ilegal: "#A85532",
  pornografi: "#7D4438",
  parkir_mati: "#87867F",
  lainnya: "#5E5D59",
  tidak_diketahui: "#6A9BCC",
};

export function labelKategori(kode: string | null | undefined): string {
  if (!kode) return "—";
  return LABEL_KATEGORI[kode] || kode;
}

export function gayaBadgeLegalitas(status: string | null | undefined): string {
  switch (status) {
    case "legal":
      return "bg-[#EFF4EA] text-[#4E6136] border-[#CBD8BE]";
    case "ilegal":
      return "bg-[#F9ECE9] text-[#9E3A2B] border-[#E8C5BE]";
    default:
      return "bg-[#FAF3E4] text-[#8E6521] border-[#E7D4A8]";
  }
}

export function gayaBadgeKeamanan(status: string | null | undefined): string {
  switch (status) {
    case "aman":
      return "bg-[#EFF4EA] text-[#4E6136] border-[#CBD8BE]";
    case "tidak_aman":
      return "bg-[#F9ECE9] text-[#9E3A2B] border-[#E8C5BE]";
    default:
      return "bg-[#FAF3E4] text-[#8E6521] border-[#E7D4A8]";
  }
}

export function formatAngka(n: number | null | undefined): string {
  if (n === null || n === undefined || Number.isNaN(n)) return "0";
  return new Intl.NumberFormat("id-ID").format(n);
}

export function formatWaktuSingkat(iso: string | null | undefined): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return new Intl.DateTimeFormat("id-ID", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(d);
}
