import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import type { HasilCrawlLangsung } from "./crawler";
import type { ResponKlasifikasiGemini } from "./gemini";

export const MODEL_LOKAL_TERSEDIA = new Set([
  "m1-tfidf-kmeans",
  "m2-sbert-kmeans",
  "m3-tfidf-cosine",
  "m4-sbert-cosine",
  "m5-qwen3-4b",
]);

function cariRootProyek(): string {
  const cwd = process.cwd();
  const kandidat = [
    path.resolve(cwd, "..", ".."),
    cwd,
    "D:\\SKRIPSI",
  ];
  for (const dir of kandidat) {
    if (fs.existsSync(path.join(dir, "3_Modelling", "simpan_dan_inferensi_6metode.py"))) {
      return dir;
    }
  }
  return path.resolve(cwd, "..", "..");
}

function cariPythonExe(rootDir: string): string {
  const kandidat = [
    process.env.SKRIPSI_PYTHON_EXE,
    path.join(rootDir, ".venv", "Scripts", "python.exe"),
    "python",
  ].filter(Boolean) as string[];
  for (const exe of kandidat) {
    if (exe === "python" || fs.existsSync(exe)) {
      return exe;
    }
  }
  return "python";
}

export async function klasifikasiSatuSitusLokal(
  crawl: HasilCrawlLangsung,
  opsi: { model: string; sertakanMetadata?: boolean }
): Promise<ResponKlasifikasiGemini> {
  const modelId = opsi.model.trim();
  if (!MODEL_LOKAL_TERSEDIA.has(modelId)) {
    throw new Error(`Model lokal tidak dikenal: ${modelId}`);
  }

  const rootDir = cariRootProyek();
  const scriptPath = path.join(rootDir, "3_Modelling", "simpan_dan_inferensi_6metode.py");
  if (!fs.existsSync(scriptPath)) {
    throw new Error("Skrip inferensi lokal (simpan_dan_inferensi_6metode.py) tidak ditemukan.");
  }
  const pythonExe = cariPythonExe(rootDir);

  const payload = JSON.stringify({
    domain: crawl.domain,
    judul: crawl.judul.slice(0, 280),
    deskripsi_meta: crawl.deskripsi_meta.slice(0, 350),
    teks_bersih: crawl.teks_bersih.slice(0, 2000),
    sertakan_metadata: opsi.sertakanMetadata !== false,
  });

  const timeoutMs = modelId === "m5-qwen3-4b" ? 95000 : 45000;

  return new Promise<ResponKlasifikasiGemini>((resolve, reject) => {
    const child = spawn(
      pythonExe,
      [scriptPath, "--prediksi", "--model", modelId],
      {
        cwd: rootDir,
        env: {
          ...process.env,
          PYTHONIOENCODING: "utf-8",
          HF_HOME: path.join(rootDir, ".hf_cache"),
          HF_HUB_DISABLE_SYMLINKS_WARNING: "1",
        },
        windowsHide: true,
      }
    );

    let stdout = "";
    let stderr = "";
    let selesai = false;

    const timer = setTimeout(() => {
      if (selesai) return;
      selesai = true;
      try {
        child.kill();
      } catch {
        // ignore
      }
      reject(
        new Error(
          `Inferensi model ${modelId} melebihi batas waktu (${Math.round(timeoutMs / 1000)} detik).`
        )
      );
    }, timeoutMs);

    child.stdout.setEncoding("utf-8");
    child.stderr.setEncoding("utf-8");
    child.stdout.on("data", (chunk: string) => {
      stdout += chunk;
    });
    child.stderr.on("data", (chunk: string) => {
      stderr += chunk;
    });

    child.on("error", (err) => {
      if (selesai) return;
      selesai = true;
      clearTimeout(timer);
      reject(new Error(`Gagal menjalankan runtime Python lokal: ${err.message}`));
    });

    child.on("close", (code) => {
      if (selesai) return;
      selesai = true;
      clearTimeout(timer);
      if (code !== 0) {
        const detail = (stderr || stdout).trim().slice(-280);
        reject(new Error(`Inferensi ${modelId} gagal (kode ${code}): ${detail}`));
        return;
      }
      try {
        const teks = stdout.trim();
        const idxObj = teks.indexOf("{");
        const jsonStr = idxObj >= 0 ? teks.slice(idxObj) : teks;
        const parsed = JSON.parse(jsonStr) as ResponKlasifikasiGemini;
        resolve(parsed);
      } catch (err) {
        reject(
          new Error(
            `Output JSON model ${modelId} tidak valid: ${
              err instanceof Error ? err.message : "parse error"
            }`
          )
        );
      }
    });

    child.stdin.write(payload);
    child.stdin.end();
  });
}
