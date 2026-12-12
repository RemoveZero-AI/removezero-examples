# Drop-in `remove.bg` v1.0 Migration

Replace `https://api.remove.bg/v1.0/removebg` with `https://removezero.com/v1.0/removebg` (also aliased at `https://removezero.com/api/v1.0/removebg`) and keep your existing `X-Api-Key` header and `multipart/form-data` `image_file` upload.

## What Stays the Same

- **Authentication**: `X-Api-Key: <REMOVEZERO_API_KEY>` (also accepts `Authorization: Bearer <REMOVEZERO_API_KEY>`). Generate keys at https://removezero.com/account/api-tokens.
- **Content Types**: `multipart/form-data`, `application/json`, and `application/x-www-form-urlencoded`.
- **Image Sources (provide one)**:
  - `image_file` (multipart file upload)
  - `image_file_b64` (Base64 string)
  - `image_url` (public `https://` URL on port `443`)
  - Input limits: `<= 10 MiB`, `32-12,000 px`, `<= 40 MP` (`png`, `jpeg`, or `webp`).
- **Supported Parameters**:
  - `format`: `auto` (default, outputs `png` preserving transparency), `png`, `jpg`, `jpeg`, `webp` (`zip` is not supported and returns `400 unsupported_format`).
  - `bg_color`: `#rrggbb`, `rrggbb`, `#rgb`, `white`, `black`, `transparent`, or `none`.
  - `size`: `auto`, `preview`, `small`, `regular`, `medium`, `hd`, `4k`, `full`, or `original` (`png` preserves full source dimensions; `jpeg` and `webp` auto-clamp proportionally within a `4096 px` edge and `4,194,304 px` total when the source exceeds compose bounds).
  - `crop`: `true` or `false` (`true` fits the output tightly to the foreground subject).
  - `Idempotency-Key` header: optional (`1-128 ASCII chars`). If omitted, the server generates one automatically; if provided, conflicting reuse returns `409`.
- **Response Behavior**:
  - **Default (`Accept: */*` or `image/*`)**: returns raw `image/png`, `image/jpeg`, or `image/webp` binary bytes directly.
  - **JSON mode (`Accept: application/json`)**: returns `{ "data": { "id", "result_b64", "foreground_top", "foreground_left", "foreground_width", "foreground_height", "result_type", "credits_charged" } }`.
  - **Response headers**: `X-Credits-Charged`, `X-Width`, `X-Height`, `X-RemoveZero-Request-Id`, `X-RemoveZero-Plan`, `X-RemoveZero-Quota-Limit`, `X-RemoveZero-Quota-Remaining`, and `X-RemoveZero-Quota-Reset`.
  - **Errors**: `{ "errors": [{ "title": "...", "code": "..." }] }`.
- **Server-side only**: Browser requests carrying an `Origin` header are rejected with `403 origin_denied`.

## Quick Examples

### cURL

```bash
export REMOVEZERO_API_KEY="rz_live_your_api_key_here"

# Default binary PNG output via multipart/form-data
curl -sS -X POST "https://removezero.com/v1.0/removebg" \
  -H "X-Api-Key: ${REMOVEZERO_API_KEY}" \
  -F "image_file=@input.jpg" \
  -F "size=auto" \
  -o output.png

# Pure white background JPEG with subject crop and JSON response
curl -sS -X POST "https://removezero.com/v1.0/removebg" \
  -H "X-Api-Key: ${REMOVEZERO_API_KEY}" \
  -H "Accept: application/json" \
  -F "image_file=@product.jpg" \
  -F "format=jpeg" \
  -F "bg_color=#ffffff" \
  -F "crop=true"
```

See [curl.sh](./curl.sh) for additional `image_url` and `Idempotency-Key` invocations.

### Node.js (Node 20+, zero dependencies)

```bash
export REMOVEZERO_API_KEY="rz_live_your_api_key_here"

# Binary PNG output (drop-in multipart/form-data)
node remove-bg-drop-in/remove_bg_compat.mjs input.jpg output.png

# Pure white JPEG with crop and optional Idempotency-Key
node remove-bg-drop-in/remove_bg_compat.mjs product.jpg white.jpg \
  --format jpeg --bg-color "#ffffff" --size full --crop true --idempotency-key req-001

# JSON mode (Accept: application/json) from HTTPS image_url
node remove-bg-drop-in/remove_bg_compat.mjs --image-url "https://example.com/item.jpg" out.png --json
```

### Python (Python 3.9+, stdlib only)

```bash
export REMOVEZERO_API_KEY="rz_live_your_api_key_here"

# Binary PNG output (drop-in multipart/form-data)
python3 remove-bg-drop-in/remove_bg_compat.py input.jpg output.png

# Pure white JPEG with crop and optional Idempotency-Key
python3 remove-bg-drop-in/remove_bg_compat.py product.jpg white.jpg \
  --format jpeg --bg-color "#ffffff" --size full --crop true --idempotency-key req-001

# JSON mode (Accept: application/json) from Base64 input
python3 remove-bg-drop-in/remove_bg_compat.py input.jpg out.png --b64 --json
```
