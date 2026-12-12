#!/usr/bin/env python3
"""Drop-in Python client for RemoveZero's remove.bg v1.0 compatible endpoint."""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

ENDPOINT = os.environ.get(
    "REMOVEZERO_COMPAT_URL", "https://removezero.com/v1.0/removebg"
)


def get_api_key() -> str:
    key = os.environ.get("REMOVEZERO_API_KEY", "").strip()
    if not key:
        print(
            "Missing REMOVEZERO_API_KEY. Create one at https://removezero.com/account/api-tokens",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def build_multipart(fields: dict[str, str], file_field: tuple[str, str, bytes] | None) -> tuple[bytes, str]:
    boundary = f"----RemoveZeroBoundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields.items():
        chunks.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )

    if file_field is not None:
        field_name, filename, raw_bytes = file_field
        mime_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        chunks.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
                f"Content-Type: {mime_type}\r\n\r\n"
            ).encode("utf-8")
        )
        chunks.append(raw_bytes)
        chunks.append(b"\r\n")

    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Drop-in remove.bg v1.0 Python example for RemoveZero"
    )
    parser.add_argument("input", nargs="?", help="Local image file path")
    parser.add_argument("output", help="Output image file path")
    parser.add_argument("--image-url", help="Public HTTPS image URL")
    parser.add_argument("--b64", action="store_true", help="Send image_file_b64 instead of image_file")
    parser.add_argument("--json", action="store_true", help="Request Accept: application/json output")
    parser.add_argument("--format", choices=["auto", "png", "jpg", "jpeg", "webp"], help="Output format")
    parser.add_argument("--bg-color", help="#rrggbb, rrggbb, #rgb, white, black, transparent, none")
    parser.add_argument(
        "--size",
        choices=["auto", "preview", "small", "regular", "medium", "hd", "4k", "full", "original"],
        help="Size token",
    )
    parser.add_argument("--crop", choices=["true", "false"], help="Fit output tightly to subject")
    parser.add_argument("--idempotency-key", help="Optional Idempotency-Key (1-128 ASCII chars)")
    args = parser.parse_args()

    if not args.input and not args.image_url:
        parser.error("Provide an input file path or --image-url.")

    api_key = get_api_key()
    fields: dict[str, str] = {}
    file_field: tuple[str, str, bytes] | None = None

    if args.image_url:
        fields["image_url"] = args.image_url
    else:
        with open(args.input, "rb") as f:
            raw_bytes = f.read()
        if args.b64:
            fields["image_file_b64"] = base64.b64encode(raw_bytes).decode("ascii")
        else:
            file_field = ("image_file", os.path.basename(args.input), raw_bytes)

    if args.format:
        fields["format"] = args.format
    if args.bg_color:
        fields["bg_color"] = args.bg_color
    if args.size:
        fields["size"] = args.size
    if args.crop:
        fields["crop"] = args.crop

    body, content_type = build_multipart(fields, file_field)
    headers = {
        "X-Api-Key": api_key,
        "Content-Type": content_type,
        "Accept": "application/json" if args.json else "*/*",
    }
    if args.idempotency_key:
        headers["Idempotency-Key"] = args.idempotency_key

    req = urllib.request.Request(ENDPOINT, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            resp_bytes = resp.read()
            resp_headers = resp.headers
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        payload = json.loads(resp_bytes.decode("utf-8"))
        b64_data = payload.get("data", {}).get("result_b64")
        if not b64_data:
            print(f"Unexpected JSON response: {payload}", file=sys.stderr)
            sys.exit(1)
        with open(args.output, "wb") as f:
            f.write(base64.b64decode(b64_data))
        print(json.dumps({
            "id": payload["data"].get("id"),
            "output": args.output,
            "result_type": payload["data"].get("result_type"),
            "foreground_width": payload["data"].get("foreground_width"),
            "foreground_height": payload["data"].get("foreground_height"),
            "credits_charged": payload["data"].get("credits_charged"),
            "remaining": resp_headers.get("X-RemoveZero-Quota-Remaining"),
        }, indent=2))
    else:
        with open(args.output, "wb") as f:
            f.write(resp_bytes)
        print(json.dumps({
            "output": args.output,
            "content_type": resp_headers.get("Content-Type"),
            "width": resp_headers.get("X-Width"),
            "height": resp_headers.get("X-Height"),
            "credits_charged": resp_headers.get("X-Credits-Charged"),
            "remaining": resp_headers.get("X-RemoveZero-Quota-Remaining"),
            "request_id": resp_headers.get("X-RemoveZero-Request-Id"),
        }, indent=2))


if __name__ == "__main__":
    main()
