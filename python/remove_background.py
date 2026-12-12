#!/usr/bin/env python3
"""Minimal zero-dependency Python client for the RemoveZero Background Removal API."""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
import uuid

BASE_URL = os.environ.get("REMOVEZERO_BASE_URL", "https://removezero.com").rstrip("/")


def get_api_key() -> str:
    key = os.environ.get("REMOVEZERO_API_KEY", "").strip()
    if not key:
        print(
            "Missing REMOVEZERO_API_KEY. Create one at https://removezero.com/account/api-tokens",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def check_quota(api_key: str) -> None:
    req = urllib.request.Request(
        f"{BASE_URL}/api/v1/quota",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="RemoveZero API Python example")
    parser.add_argument("input", nargs="?", help="Path to input image (PNG/JPG/WebP)")
    parser.add_argument("output", nargs="?", help="Path to output image")
    parser.add_argument("--quota", action="store_true", help="Check current API quota")
    parser.add_argument("--preset", help="Preset name (e.g., amazon, shopify, us_passport)")
    parser.add_argument("--format", choices=["png", "webp", "jpeg"], help="Output format")
    parser.add_argument("--background", help="'transparent' or '#RRGGBB'")
    parser.add_argument("--defringe", type=int, help="POD edge defringe px (0..3)")
    parser.add_argument("--clear-faint", action="store_true", help="Zero alpha < 28")
    parser.add_argument("--outline-width", type=int, help="Sticker outline px (0..24)")
    parser.add_argument("--outline-color", help="Outline hex color (e.g., #ffffff)")
    parser.add_argument("--print-sheet", choices=["4x6_300dpi"], help="Tile ID photo sheet")
    args = parser.parse_args()

    api_key = get_api_key()
    if args.quota:
        check_quota(api_key)
        return

    if not args.input or not args.output:
        parser.error("Provide <input> and <output> paths, or use --quota.")

    with open(args.input, "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode("ascii")

    output_opts = {}
    if args.preset:
        output_opts["preset"] = args.preset
    if args.format:
        output_opts["format"] = args.format
    if args.background:
        output_opts["background"] = args.background
    if args.defringe is not None:
        output_opts["defringe"] = args.defringe
    if args.clear_faint:
        output_opts["clear_faint_pixels"] = True
    if args.outline_width is not None:
        output_opts["outline_width"] = args.outline_width
    if args.outline_color:
        output_opts["outline_color"] = args.outline_color
    if args.print_sheet:
        output_opts["print_sheet"] = args.print_sheet

    body = {"input": {"image_base64": image_base64}}
    if output_opts:
        body["input"]["output"] = output_opts

    req = urllib.request.Request(
        f"{BASE_URL}/api/v1/remove-background",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            remaining = resp.headers.get("X-RemoveZero-Quota-Remaining")
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}", file=sys.stderr)
        sys.exit(1)

    if not payload.get("ok") or not payload.get("output", {}).get("output_base64"):
        print(f"Unexpected API response: {payload}", file=sys.stderr)
        sys.exit(1)

    with open(args.output, "wb") as f:
        f.write(base64.b64decode(payload["output"]["output_base64"]))

    print(json.dumps({
        "id": payload.get("id"),
        "output": args.output,
        "width": payload["output"].get("width"),
        "height": payload["output"].get("height"),
        "content_type": payload["output"].get("content_type"),
        "remaining": remaining,
    }, indent=2))


if __name__ == "__main__":
    main()
