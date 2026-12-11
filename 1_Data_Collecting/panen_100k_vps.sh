#!/usr/bin/env bash
# Script otomatis panen 100.000 situs (4 batch x 25.000) di VPS Azure menggunakan --mode bigdata.
# Jalankan di dalam tmux:
#   chmod +x collector_linux panen_100k_vps.sh
#   ./panen_100k_vps.sh

set -e
mkdir -p data_mentah

jalankan_batch() {
  local NOMOR="$1"
  local OFFSET="$2"
  local OUT="data_mentah/vps_batch_${NOMOR}.jsonl"

  echo ""
  echo "============================================================"
  echo "  MEMULAI BATCH ${NOMOR} (offset=${OFFSET}, target=25.000 situs)"
  echo "============================================================"

  ./collector_linux \
    --mode bigdata \
    --offset-publik "${OFFSET}" \
    --batas-publik 6000 \
    --maks-situs 25000 \
    --worker 45 \
    --kedalaman 0 \
    --maks-per-domain 1 \
    --output "${OUT}" \
    --lanjutkan

  echo "[Kompres] Mengompres ${OUT} -> ${OUT}.gz ..."
  gzip -kf "${OUT}"
  ls -lh "${OUT}.gz"
}

jalankan_batch "03" 0
jalankan_batch "04" 6000
jalankan_batch "05" 12000
jalankan_batch "06" 18000

echo ""
echo "=== SELESAI! SEMUA 4 BATCH (100.000 SITUS) SIAP DITARIK KE PC LOKAL ==="
ls -lh data_mentah/vps_batch_0*.jsonl.gz
