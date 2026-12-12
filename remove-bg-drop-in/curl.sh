#!/usr/bin/env bash
set -euo pipefail

# Drop-in replacement for https://api.remove.bg/v1.0/removebg
# Keep X-Api-Key + multipart/form-data; only change the host to removezero.com.

API_KEY="${REMOVEZERO_API_KEY:?Set REMOVEZERO_API_KEY before running}"
INPUT_IMAGE="${1:-input.jpg}"
OUTPUT_IMAGE="${2:-output.png}"

# 1) Default binary image stream (image/png)
curl -fsS -X POST "https://removezero.com/v1.0/removebg" \
  -H "X-Api-Key: ${API_KEY}" \
  -F "image_file=@${INPUT_IMAGE}" \
  -F "size=auto" \
  -F "format=auto" \
  -o "${OUTPUT_IMAGE}"

echo "Saved binary output to ${OUTPUT_IMAGE}"

# 2) Optional JSON response + pure white background + crop + Idempotency-Key
# curl -fsS -X POST "https://removezero.com/v1.0/removebg" \
#   -H "X-Api-Key: ${API_KEY}" \
#   -H "Accept: application/json" \
#   -H "Idempotency-Key: dropin-demo-001" \
#   -F "image_file=@${INPUT_IMAGE}" \
#   -F "format=jpeg" \
#   -F "bg_color=#ffffff" \
#   -F "crop=true"

# 3) Public HTTPS image_url input
# curl -fsS -X POST "https://removezero.com/v1.0/removebg" \
#   -H "X-Api-Key: ${API_KEY}" \
#   -F "image_url=https://example.com/product.jpg" \
#   -F "format=png" \
#   -o "${OUTPUT_IMAGE}"
