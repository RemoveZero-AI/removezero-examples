# RemoveZero Background Removal API Examples

Official zero-dependency **Node.js** and **Python** examples for the [RemoveZero Background Removal API](https://removezero.com/api-docs).

- **API Docs**: https://removezero.com/api-docs
- **OpenAPI 3.1 Spec**: https://removezero.com/openapi.json
- **MCP Server & CLI**: https://github.com/RemoveZero-AI/removezero-mcp-server

## Transport & Authentication Rules

1. **Server-side only**: Browser `Origin` headers are rejected with `403 ORIGIN_DENIED`. Keep `REMOVEZERO_API_KEY` in environment variables on your backend.
2. **Create an API key**: Verify an account at https://removezero.com/account/api-keys (plan options at https://removezero.com/pricing).
3. **Required headers (`POST /api/v1/remove-background`)**:
   - `Authorization: Bearer <REMOVEZERO_API_KEY>`
   - `Content-Type: application/json` (omit `Content-Encoding` or keep `identity`)
   - `Idempotency-Key: <1-128 ASCII chars>` (reuse the same key + body on retries)
4. **Endpoints**:
   - `POST https://removezero.com/api/v1/remove-background` (add `Prefer: respond-async` for async `202 Accepted`)
   - `GET https://removezero.com/api/v1/requests/{id}` (poll async jobs)
   - `GET https://removezero.com/api/v1/quota` (check plan, remaining allowance, and reset timestamps)

## Node.js Example (Node 20+, zero dependencies)

```bash
export REMOVEZERO_API_KEY="rz_live_your_api_key_here"

# Transparent PNG with 2px POD edge defringe
node node/remove_background.mjs input.png output.png --defringe 2 --clear-faint

# Amazon 2000x2000 pure white JPEG preset
node node/remove_background.mjs product.jpg amazon.jpg --preset amazon

# Check current quota
node node/remove_background.mjs --quota
```

## Python Example (Python 3.9+, stdlib only)

```bash
export REMOVEZERO_API_KEY="rz_live_your_api_key_here"

# Die-cut sticker PNG with 10px white 2D EDT outline
python3 python/remove_background.py mascot.png sticker.png --outline-width 10 --outline-color "#ffffff"

# US passport 4x6 300DPI print sheet
python3 python/remove_background.py portrait.jpg passport-sheet.jpg --preset us_passport --print-sheet 4x6_300dpi

# Check current quota
python3 python/remove_background.py --quota
```

## License

MIT © RemoveZero
