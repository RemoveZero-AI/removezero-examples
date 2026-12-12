import { readFile, writeFile } from "node:fs/promises";
import { basename } from "node:path";

const ENDPOINT =
  process.env.REMOVEZERO_COMPAT_URL || "https://removezero.com/v1.0/removebg";
const API_KEY = process.env.REMOVEZERO_API_KEY || "";

if (!API_KEY) {
  console.error(
    "Missing REMOVEZERO_API_KEY. Create one at https://removezero.com/account/api-tokens",
  );
  process.exit(1);
}

const args = process.argv.slice(2);
let inputPath = "";
let outputPath = "";
let imageUrl = "";
let useB64 = false;
let jsonMode = false;
let format = "";
let bgColor = "";
let size = "";
let crop = "";
let idempotencyKey = "";

for (let i = 0; i < args.length; i += 1) {
  const arg = args[i];
  if (arg === "--image-url") imageUrl = args[++i] || "";
  else if (arg === "--b64") useB64 = true;
  else if (arg === "--json") jsonMode = true;
  else if (arg === "--format") format = args[++i] || "";
  else if (arg === "--bg-color") bgColor = args[++i] || "";
  else if (arg === "--size") size = args[++i] || "";
  else if (arg === "--crop") crop = args[++i] || "true";
  else if (arg === "--idempotency-key") idempotencyKey = args[++i] || "";
  else if (!inputPath && !imageUrl) inputPath = arg;
  else if (!outputPath) outputPath = arg;
}

if ((!inputPath && !imageUrl) || !outputPath) {
  console.error(
    "Usage: node remove_bg_compat.mjs [<input> | --image-url <https://...>] <output> [--b64] [--json] [--format auto|png|jpg|jpeg|webp] [--bg-color <#rrggbb|white|black|transparent|none>] [--size auto|preview|small|regular|medium|hd|4k|full|original] [--crop true|false] [--idempotency-key <key>]",
  );
  process.exit(1);
}

const form = new FormData();
if (imageUrl) {
  form.set("image_url", imageUrl);
} else {
  const rawBytes = await readFile(inputPath);
  if (useB64) {
    form.set("image_file_b64", rawBytes.toString("base64"));
  } else {
    form.set("image_file", new Blob([rawBytes]), basename(inputPath));
  }
}

if (format) form.set("format", format);
if (bgColor) form.set("bg_color", bgColor);
if (size) form.set("size", size);
if (crop) form.set("crop", crop);

const headers = {
  "X-Api-Key": API_KEY,
  Accept: jsonMode ? "application/json" : "*/*",
};
if (idempotencyKey) {
  headers["Idempotency-Key"] = idempotencyKey;
}

const res = await fetch(ENDPOINT, {
  method: "POST",
  headers,
  body: form,
});

if (!res.ok) {
  const errText = await res.text();
  console.error(`HTTP ${res.status}:`, errText);
  process.exit(1);
}

if (jsonMode) {
  const payload = await res.json();
  const b64 = payload?.data?.result_b64;
  if (!b64) {
    console.error("Unexpected JSON response:", payload);
    process.exit(1);
  }
  await writeFile(outputPath, Buffer.from(b64, "base64"));
  console.log(
    JSON.stringify(
      {
        id: payload.data.id,
        outputPath,
        result_type: payload.data.result_type,
        foreground_width: payload.data.foreground_width,
        foreground_height: payload.data.foreground_height,
        credits_charged: payload.data.credits_charged,
        remaining: res.headers.get("x-removezero-quota-remaining"),
      },
      null,
      2,
    ),
  );
} else {
  const buf = Buffer.from(await res.arrayBuffer());
  await writeFile(outputPath, buf);
  console.log(
    JSON.stringify(
      {
        outputPath,
        content_type: res.headers.get("content-type"),
        width: res.headers.get("x-width"),
        height: res.headers.get("x-height"),
        credits_charged: res.headers.get("x-credits-charged"),
        remaining: res.headers.get("x-removezero-quota-remaining"),
        request_id: res.headers.get("x-removezero-request-id"),
      },
      null,
      2,
    ),
  );
}
