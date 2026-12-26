#!/usr/bin/env python3
"""Fix baked-texture materials from TripoSR: too dark + black gutter patches.

TripoSR's OBJ->GLB export (trimesh) leaves three traps in the material/texture:
  * baseColorFactor [0.4, 0.4, 0.4] multiplies the texture, but the baked
    texture is ALREADY shaded dark (mean ~55/255 at the UVs) -> models look
    almost black in model-viewer/Godot ("все чёрные").
  * ~42% of the 2048 atlas is unfilled (alpha=0, RGB black) xatlas space;
    UV filtering/mip bleeding pulls that black into chart seams -> dark,
    apparently transparent patches.
  * single-sided material: any locally inverted triangle becomes a hole.

Fixes applied here:
  * baseColorFactor -> [1, 1, 1, 1], alphaMode removed (opaque), doubleSided=true
  * texture RGB gamma-lifted (--gamma, default 0.72) to undo baked shading
  * unfilled texels filled from neighbouring chart colours (multi-radius
    blur composite), alpha forced to 255 everywhere

Needs numpy + Pillow. Usage:
  python3 fix_glb_materials.py <path-or-dir> [...more] [--gamma 0.72]
Exit codes: 0 ok, 2 malformed input.
"""
import argparse
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def load_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[0:4] != b"glTF":
        raise ValueError("not a GLB file (bad magic)")
    doc, bin_data, offset = None, b"", 12
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        if chunk_type == 0x4E4F534A:
            doc = json.loads(data[offset + 8: offset + 8 + chunk_len].decode("utf-8"))
        elif chunk_type == 0x004E4942:
            bin_data = data[offset + 8: offset + 8 + chunk_len]
        offset += 8 + chunk_len
    if doc is None:
        raise ValueError("GLB has no JSON chunk")
    return doc, bytearray(bin_data)


def write_glb(path: Path, doc: dict, bin_data: bytearray) -> None:
    bin_data = bytes(bin_data) + b"\x00" * ((4 - len(bin_data) % 4) % 4)
    if doc.get("buffers"):
        doc["buffers"][0]["byteLength"] = len(bin_data)
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * ((4 - len(json_bytes) % 4) % 4)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    out = struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    out += struct.pack("<II", len(bin_data), 0x004E4942) + bin_data
    path.write_bytes(out)


def fill_unfilled(rgb: np.ndarray, filled: np.ndarray) -> np.ndarray:
    """Fill unfilled texels from nearby filled colour via blur composites."""
    out = rgb.astype(np.float32).copy()
    mask = filled.astype(np.float32)
    premult = out * mask[:, :, None]
    remaining = ~filled
    for radius in (2, 6, 18, 54):
        if not remaining.any():
            break
        pre_img = Image.fromarray(np.clip(premult, 0, 255).astype(np.uint8))
        m_img = Image.fromarray((mask * 255).astype(np.uint8))
        b_rgb = np.asarray(pre_img.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
        b_m = np.asarray(m_img.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255.0
        valid = remaining & (b_m > 0.03)
        if valid.any():
            out[valid] = b_rgb[valid] / np.maximum(b_m[valid][:, None], 1e-6)
            remaining = remaining & ~valid
    if remaining.any():  # pathological: whole atlas empty there, use global mean
        mean = out[filled].mean(axis=0) if filled.any() else np.zeros(3, np.float32)
        out[remaining] = mean
    return out


def fix_texture(png_bytes: bytes, gamma: float) -> bytes:
    im = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    rgb, alpha = a[:, :, :3], a[:, :, 3]
    filled = alpha > 0
    if gamma and gamma != 1.0:
        rgb = 255.0 * np.power(np.clip(rgb, 0, 255) / 255.0, gamma)
    rgb = fill_unfilled(rgb, filled)
    out = np.empty((a.shape[0], a.shape[1], 3), np.uint8)
    out[:] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(out, "RGB").save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def repack_bin(doc, bin_data, replacements: dict) -> bytearray:
    """Rebuild BIN chunk with replaced bufferView payloads (views must not overlap)."""
    views = doc["bufferViews"]
    order = sorted(range(len(views)), key=lambda i: views[i].get("byteOffset", 0))
    new_bin = bytearray()
    new_offsets = {}
    cursor = 0
    for vi in order:
        bv = views[vi]
        off = bv.get("byteOffset", 0)
        payload = replacements.get(vi)
        if payload is None:
            payload = bytes(bin_data[off:off + bv["byteLength"]])
        while len(new_bin) % 4:
            new_bin.append(0)
        new_offsets[vi] = len(new_bin)
        new_bin.extend(payload)
        if len(payload) != bv["byteLength"]:
            bv["byteLength"] = len(payload)
    for vi, off in new_offsets.items():
        views[vi]["byteOffset"] = off
    return new_bin


def fix_file(path: Path, gamma: float) -> str:
    doc, bin_data = load_glb(path)
    textures = doc.get("textures", [])
    images = doc.get("images", [])
    materials = doc.get("materials", [])
    if not textures or not images or not materials:
        return "SKIP (no textures/materials)"
    image_views = {textures[t].get("source") for t in range(len(textures))}
    replacements = {}
    changed = []
    for mi, mat in enumerate(materials):
        pbr = mat.setdefault("pbrMetallicRoughness", {})
        tex = pbr.get("baseColorTexture")
        if not tex:
            continue
        pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        mat.pop("alphaMode", None)
        mat["doubleSided"] = True
        img_idx = textures[tex["index"]].get("source") if tex.get("index", -1) < len(textures) else None
        if img_idx is None or img_idx not in image_views:
            continue
        if img_idx in replacements:
            continue
        img = images[img_idx]
        if "bufferView" not in img:
            return f"SKIP (image {img_idx} is external, not embedded)"
        # Idempotence guard: already-fixed exports have factor 1.0 and an
        # alpha-free texture; gamma must not be applied twice.
        if pbr.get("baseColorFactor") == [1.0, 1.0, 1.0, 1.0] and mat.get("doubleSided"):
            bv0 = doc["bufferViews"][img["bufferView"]]
            probe = Image.open(io.BytesIO(bytes(
                bin_data[bv0.get("byteOffset", 0): bv0.get("byteOffset", 0) + bv0["byteLength"]])))
            if probe.mode == "RGB":
                return "SKIP (already fixed)"
        bv_idx = img["bufferView"]
        bv = doc["bufferViews"][bv_idx]
        raw = bytes(bin_data[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]])
        replacements[bv_idx] = fix_texture(raw, gamma)
        changed.append(f"material[{mi}] texture[{tex['index']}]")
    if not replacements:
        return "SKIP (no embedded base-color textures)"
    new_bin = repack_bin(doc, bin_data, replacements)
    write_glb(path, doc, new_bin)
    return f"FIXED {', '.join(changed)} (gamma={gamma}, factor=1.0, opaque, doubleSided)"


def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(f for f in path.rglob("*.glb")))
        elif path.is_file():
            files.append(path)
        elif not path.exists():
            print(f"warning: path not found: {p}", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="Undo TripoSR baked-texture darkening and fill atlas gutters.")
    ap.add_argument("paths", nargs="+", help="GLB files or directories")
    ap.add_argument("--gamma", type=float, default=0.72, help="gamma lift for texture RGB (1.0 = off)")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        print("No .glb files found.")
        return 0
    failed = False
    for f in files:
        try:
            result = fix_file(f, args.gamma)
        except Exception as e:  # noqa: BLE001
            result = f"ERROR {e}"
            failed = True
        print(f"- {f}: {result}")
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
