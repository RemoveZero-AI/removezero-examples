import { readFile, writeFile } from "node:fs/promises";
import { randomUUID } from "node:crypto";

const BASE_URL = (process.env.REMOVEZERO_BASE_URL || "https://removezero.com").replace(/\/+$/, "");
const API_KEY = process.env.REMOVEZERO_API_KEY || "";

if (!API_KEY) {
  console.error("Missing REMOVEZERO_API_KEY. Create one at https://removezero.com/account/api-tokens");
  process.exit(1);
}

const args = process.argv.slice(2);

if (args.includes("--quota")) {
  const res = await fetch(`${BASE_URL}/api/v1/quota`, {
    headers: { Authorization: `Bearer ${API_KEY}`, Accept: "application/json" },
  });
  const data = await res.json();
  if (!res.ok) {
    console.error("Quota check failed:", res.status, data);
    process.exit(1);
  }
  console.log(JSON.stringify(data, null, 2));
  process.exit(0);
}

const [inputPath, outputPath, ...rest] = args;
if (!inputPath || !outputPath) {
  console.error("Usage: node remove_background.mjs <input> <output> [--preset <name>] [--format png|webp|jpeg] [--background <#RRGGBB|transparent>] [--defringe 0..3] [--clear-faint] [--outline-width 0..24] [--outline-color <#RRGGBB>] [--print-sheet 4x6_300dpi]");
  process.exit(1);
}

const outputOpts = {};
for (let i = 0; i < rest.length; i += 1) {
  const flag = rest[i];
  if (flag === "--preset") outputOpts.preset = rest[++i];
  else if (flag === "--format") outputOpts.format = rest[++i];
  else if (flag === "--background") outputOpts.background = rest[++i];
  else if (flag === "--defringe") outputOpts.defringe = Number(rest[++i]);
  else if (flag === "--clear-faint") outputOpts.clear_faint_pixels = true;
  else if (flag === "--outline-width") outputOpts.outline_width = Number(rest[++i]);
  else if (flag === "--outline-color") outputOpts.outline_color = rest[++i];
  else if (flag === "--print-sheet") outputOpts.print_sheet = rest[++i];
}

const image_base64 = (await readFile(inputPath)).toString("base64");
const input = { image_base64 };
if (Object.keys(outputOpts).length > 0) input.output = outputOpts;

const res = await fetch(`${BASE_URL}/api/v1/remove-background`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${API_KEY}`,
    "Content-Type": "application/json",
    "Idempotency-Key": randomUUID(),
  },
  body: JSON.stringify({ input }),
});

const payload = await res.json();
if (!res.ok || !payload?.ok || !payload?.output?.output_base64) {
  console.error("RemoveZero API error:", res.status, payload);
  process.exit(1);
}

await writeFile(outputPath, Buffer.from(payload.output.output_base64, "base64"));
console.log(
  JSON.stringify(
    {
      id: payload.id,
      outputPath,
      width: payload.output.width,
      height: payload.output.height,
      content_type: payload.output.content_type,
      remaining: res.headers.get("x-removezero-quota-remaining"),
    },
    null,
    2,
  ),
);
