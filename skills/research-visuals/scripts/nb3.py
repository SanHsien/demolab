#!/usr/bin/env python3
# Copyright 2026 Google LLC
# SPDX-License-Identifier: Apache-2.0
"""Minimal stdlib CLI for Gemini Nano Banana 3 (generate, transparent, svg, restyle, upscale)."""

import argparse
import base64
import binascii
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"
MODEL = "gemini-nano-banana-3"
RETRYABLE_HTTP = {429, 500, 502, 503, 504}
MAX_RETRIES = 3
MIME_BY_EXT = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
VALID_RATIOS = {
    "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4",
    "9:16", "16:9", "21:9", "1:4", "4:1", "1:8", "8:1",
}


def image_part(path: pathlib.Path, reference_type: str | None = None) -> dict:
  mime = MIME_BY_EXT.get(path.suffix.lower())
  if not mime:
    raise SystemExit(f"Unsupported image extension '{path.suffix}'. Valid: {sorted(MIME_BY_EXT)}")
  part = {
      "type": "image",
      "mime_type": mime,
      "data": base64.b64encode(path.read_bytes()).decode("ascii"),
  }
  if reference_type:
    part["annotations"] = [{"type": "image_metadata", "reference_type": reference_type}]
  return part


def _canonical_path(path: pathlib.Path) -> str:
  return os.path.normcase(os.path.realpath(os.path.abspath(path)))


def _same_file(left: pathlib.Path, right: pathlib.Path) -> bool:
  try:
    return os.path.samefile(left, right)
  except (FileNotFoundError, OSError):
    return _canonical_path(left) == _canonical_path(right)


def _validate_output_argument(output: pathlib.Path, input_path: pathlib.Path | None,
                              mask_path: pathlib.Path | None) -> None:
  for label, protected in (("input", input_path), ("mask", mask_path)):
    if protected and _same_file(output, protected):
      raise SystemExit(f"--out must differ from {label}: {output}")


def _validate_explicit_output(output: pathlib.Path) -> None:
  if os.path.lexists(output):
    raise SystemExit(f"Output file already exists: {output}")


def _decode_image(item: dict, number: int) -> tuple[str, bytes]:
  encoded = item.get("data")
  if not isinstance(encoded, str) or not encoded:
    raise SystemExit(f"Image output #{number} has empty or invalid base64 data.")
  try:
    raw = base64.b64decode(encoded, validate=True)
  except (binascii.Error, TypeError, ValueError) as exc:
    raise SystemExit(f"Image output #{number} has invalid base64 data.") from exc
  if not raw:
    raise SystemExit(f"Image output #{number} has empty or invalid base64 data.")
  return str(item.get("mime_type") or "image/png"), raw


def _plan_outputs(data: dict, mode: str, output: pathlib.Path) -> list[tuple[pathlib.Path, bytes]]:
  images = []
  number = 0
  for step in data.get("steps") or []:
    if not isinstance(step, dict) or step.get("type") != "model_output":
      continue
    for item in step.get("content") or []:
      if isinstance(item, dict) and item.get("type") == "image":
        number += 1
        images.append(_decode_image(item, number))

  if not images:
    raise SystemExit("No image returned in response steps.")

  planned = []
  suffix_counts: dict[str, int] = {}
  for index, (mime, raw) in enumerate(images, start=1):
    if mode == "svg":
      suffix = ".svg" if "svg" in mime else ".png"
      count = suffix_counts.get(suffix, 0) + 1
      suffix_counts[suffix] = count
      base = output if count == 1 else output.with_stem(f"{output.stem}_{count}")
      destination = base.with_suffix(suffix)
    else:
      destination = output if index == 1 else output.with_stem(f"{output.stem}_{index}")
    planned.append((destination, raw))
  return planned


def _validate_output_paths(outputs: list[tuple[pathlib.Path, bytes]],
                           input_path: pathlib.Path | None,
                           mask_path: pathlib.Path | None) -> None:
  seen = set()
  for destination, _ in outputs:
    canonical = _canonical_path(destination)
    if canonical in seen:
      raise SystemExit(f"Response produced duplicate output path: {destination}")
    seen.add(canonical)
    for label, protected in (("input", input_path), ("mask", mask_path)):
      if protected and _same_file(destination, protected):
        raise SystemExit(f"Output must not overwrite {label}: {destination}")
    if os.path.lexists(destination):
      raise SystemExit(f"Output file already exists: {destination}")


def _write_outputs(outputs: list[tuple[pathlib.Path, bytes]]) -> list[str]:
  created = []
  try:
    for destination, raw in outputs:
      with destination.open("xb") as stream:
        created.append(destination)
        stream.write(raw)
  except OSError as exc:
    cleanup_failures = []
    for destination in reversed(created):
      try:
        destination.unlink()
      except OSError:
        cleanup_failures.append(str(destination))
    cleanup = f"; unable to clean up: {', '.join(cleanup_failures)}" if cleanup_failures else ""
    raise SystemExit(f"Unable to write image output: {exc}{cleanup}") from exc
  return [str(destination) for destination, _ in outputs]


def main() -> None:
  ap = argparse.ArgumentParser(description="Call gemini-nano-banana-3 via the Interactions API.")
  ap.add_argument("mode", choices=["generate", "transparent", "svg", "restyle", "upscale"])
  ap.add_argument("--prompt", default="", help="Text prompt or style/edit instruction.")
  ap.add_argument("--input", type=pathlib.Path, help="Input image path (required for restyle/upscale).")
  ap.add_argument("--mask", type=pathlib.Path, help="Optional binary PNG mask for hard mask editing.")
  ap.add_argument("--out", type=pathlib.Path, required=True, help="Output file path (.png or .svg).")
  ap.add_argument("--ratio", default="3:2", help="Aspect ratio (default: 3:2).")
  ap.add_argument("--size", default="2K", choices=["1K", "2K", "4K", "8K"], help="Output resolution.")
  ap.add_argument("--thinking", default=None, choices=["minimal", "medium", "high"])
  args = ap.parse_args()

  api_key = os.environ.get("GEMINI_API_KEY", "").strip()
  if not api_key:
    raise SystemExit("GEMINI_API_KEY is not set")
  if args.ratio not in VALID_RATIOS:
    raise SystemExit(f"Unsupported ratio '{args.ratio}'. Valid: {sorted(VALID_RATIOS)}")
  if args.mode in ("restyle", "upscale") and not args.input:
    raise SystemExit(f"--input is required for mode '{args.mode}'")
  if args.mask and not args.input:
    raise SystemExit("--input is required when passing --mask")
  if args.mask and args.mask.suffix.lower() != ".png":
    raise SystemExit("--mask must be a PNG file")
  if args.mode == "upscale" and args.size == "1K":
    raise SystemExit("upscale requires --size 2K, 4K, or 8K")
  if args.mode == "upscale" and args.prompt:
    raise SystemExit("upscale takes image-only input; omit --prompt")
  _validate_output_argument(args.out, args.input, args.mask)
  _validate_explicit_output(args.out)

  inputs = []
  if args.mask:
    inputs.append(image_part(args.input, "base_image"))
    inputs.append(image_part(args.mask, "mask"))
    if args.prompt:
      inputs.append({"type": "text", "text": args.prompt})
  else:
    if args.prompt:
      inputs.append({"type": "text", "text": args.prompt})
    if args.input:
      inputs.append(image_part(args.input))
  if not inputs:
    raise SystemExit("Provide --prompt and/or --input")

  resp_fmt: dict = {"type": "image", "image_size": args.size}
  if args.mode != "upscale" and not args.mask:
    resp_fmt["aspect_ratio"] = args.ratio
  if args.mode == "transparent":
    resp_fmt["background"] = "transparent"
    resp_fmt["mime_type"] = "image/png"
  elif args.mode != "svg":
    resp_fmt["mime_type"] = "image/png"

  gen_cfg: dict = {}
  thinking = args.thinking or (
      "high"
      if args.mode in ("restyle", "transparent")
      or (args.mode == "generate" and args.size != "1K")
      else "medium"
  )
  if args.mode != "upscale":
    gen_cfg["thinking_level"] = thinking
  if args.mode == "svg":
    gen_cfg["image_config"] = {"task": "svg_layering"}
  elif args.mode == "upscale":
    gen_cfg["image_config"] = {"task": "upscale"}

  payload: dict = {"model": MODEL, "input": inputs, "response_format": resp_fmt}
  if args.mode == "svg" or args.mask:
    payload["response_modalities"] = ["text", "image"]
  if gen_cfg:
    payload["generation_config"] = gen_cfg

  body = json.dumps(payload).encode("utf-8")
  headers = {
      "x-goog-api-key": api_key,
      "Content-Type": "application/json",
      "Api-Revision": API_REVISION,
  }
  data = None
  for attempt in range(MAX_RETRIES + 1):
    req = urllib.request.Request(URL, data=body, headers=headers, method="POST")
    try:
      with urllib.request.urlopen(req, timeout=300) as resp:
        data = json.loads(resp.read().decode("utf-8"))
      break
    except urllib.error.HTTPError as e:
      err_body = e.read().decode("utf-8", errors="replace")
      if e.code in RETRYABLE_HTTP and attempt < MAX_RETRIES:
        time.sleep(2 ** (attempt + 1))
        continue
      sys.exit(f"HTTP {e.code}: {err_body}")
    except (urllib.error.URLError, TimeoutError) as e:
      if attempt < MAX_RETRIES:
        time.sleep(2 ** (attempt + 1))
        continue
      sys.exit(f"Request failed: {e}")

  outputs = _plan_outputs(data, args.mode, args.out)
  _validate_output_paths(outputs, args.input, args.mask)
  args.out.parent.mkdir(parents=True, exist_ok=True)
  wrote = _write_outputs(outputs)
  print("\n".join(wrote))


if __name__ == "__main__":
  main()
