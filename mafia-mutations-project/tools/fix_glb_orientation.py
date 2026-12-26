#!/usr/bin/env python3
"""Fix TripoSR GLB orientation: TripoSR exports Z-up, glTF/Godot expect Y-up.

TripoSR's marching-cubes volume axes are (front, lateral, up), so its GLBs
have the character's height along +Z and the face pointing +X. In a Y-up
viewer (model-viewer, Godot) such a model lies on its back/side and
auto-rotation makes it tumble instead of turning around its own axis.

This script applies the proper rotation  new = (oldY, oldZ, oldX)
(cyclic permutation, determinant +1 - no mirroring), then normalizes:
  * bounding-box center on X/Z moved to 0
  * feet (min Y) moved to 0
  * total height scaled to --height (default 1.0)

Already-upright files (Y is the dominant axis and minY ~ 0) are skipped
unless --force is given, so it is safe to run over a whole directory.

Pure stdlib. Usage:
  python3 fix_glb_orientation.py <path-or-dir> [...more paths]
  python3 fix_glb_orientation.py --force generated/
Exit codes: 0 ok, 2 malformed file, 3 file is not Z-up and not Y-up (ambiguous).
"""
import argparse
import json
import struct
import sys
from array import array
from pathlib import Path

# new = (oldY, oldZ, oldX): X_new = old lateral, Y_new = old up, Z_new = old front.
PERM = (1, 2, 0)

COMP_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
TYPE_COUNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def load_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[0:4] != b"glTF":
        raise ValueError("not a GLB file (bad magic)")
    version, _length = struct.unpack_from("<II", data, 4)
    if version != 2:
        raise ValueError(f"unsupported GLB version {version}")
    doc, bin_data, offset = None, b"", 12
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        if chunk_type == 0x4E4F534A:  # JSON
            doc = json.loads(data[offset + 8: offset + 8 + chunk_len].decode("utf-8"))
        elif chunk_type == 0x004E4942:  # BIN\0
            bin_data = data[offset + 8: offset + 8 + chunk_len]
        offset += 8 + chunk_len
    if doc is None:
        raise ValueError("GLB has no JSON chunk")
    return doc, bytearray(bin_data)


def write_glb(path: Path, doc: dict, bin_data: bytearray) -> None:
    bin_pad = (4 - len(bin_data) % 4) % 4
    bin_data = bytes(bin_data) + b"\x00" * bin_pad
    if doc.get("buffers"):
        doc["buffers"][0]["byteLength"] = len(bin_data)
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * ((4 - len(json_bytes) % 4) % 4)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    out = bytearray()
    out += struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    out += struct.pack("<II", len(bin_data), 0x004E4942) + bin_data
    path.write_bytes(bytes(out))


def accessor_positions(doc, bin_data, acc_idx):
    """Decode a VEC3 float accessor (honoring byteStride) -> (array, stride, base)."""
    acc = doc["accessors"][acc_idx]
    if acc.get("componentType") != 5126 or acc.get("type") != "VEC3":
        raise ValueError(f"accessor {acc_idx} is not float VEC3")
    bv = doc["bufferViews"][acc["bufferView"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", 12)
    return base, stride, acc["count"]


def read_vec3s(bin_data, base, stride, count):
    vals = array("f")
    vals.frombytes(bytes(bin_data[base: base + stride * count])) if stride == 12 else None
    if stride == 12:
        return vals
    vals = array("f", bytes(12 * count))
    for i in range(count):
        vals[i * 3: i * 3 + 3] = array("f", bytes(bin_data[base + i * stride: base + i * stride + 12]))
    return vals


def write_vec3s(bin_data, base, stride, vals):
    if stride == 12:
        bin_data[base: base + len(vals) * 4] = vals.tobytes()
        return
    for i in range(len(vals) // 3):
        bin_data[base + i * stride: base + i * stride + 12] = vals[i * 3: i * 3 + 3].tobytes()


def collect_position_accessors(doc):
    """All (accessor_index) used as POSITION, deduped."""
    seen = []
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            idx = prim.get("attributes", {}).get("POSITION")
            if idx is not None and idx not in seen:
                seen.append(idx)
    return seen


def bbox_of(bin_data, doc, acc_indices):
    mn = [float("inf")] * 3
    mx = [float("-inf")] * 3
    for idx in acc_indices:
        base, stride, count = accessor_positions(doc, bin_data, idx)
        vals = read_vec3s(bin_data, base, stride, count)
        for i in range(0, len(vals), 3):
            for a in range(3):
                v = vals[i + a]
                if v < mn[a]:
                    mn[a] = v
                if v > mx[a]:
                    mx[a] = v
    return mn, mx


def read_indices(doc, bin_data, prim):
    """Index array for a primitive (array('H'/'I')), or sequential range if none."""
    if "indices" not in prim:
        count = doc["accessors"][prim["attributes"]["POSITION"]]["count"]
        return array("I", range(count))
    acc = doc["accessors"][prim["indices"]]
    bv = doc["bufferViews"][acc["bufferView"]]
    fmt = {5123: "H", 5125: "I"}.get(acc["componentType"])
    if fmt is None:
        raise ValueError(f"unsupported index componentType {acc['componentType']}")
    elem = 2 if fmt == "H" else 4
    stride = bv.get("byteStride", elem)
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    if stride == elem:
        vals = array(fmt)
        vals.frombytes(bytes(bin_data[base: base + elem * acc["count"]]))
        return vals
    vals = array(fmt, bytes(elem * acc["count"]))
    for i in range(acc["count"]):
        vals[i:i + 1] = array(fmt, bytes(bin_data[base + i * stride: base + i * stride + elem]))
    return vals


def write_indices(doc, bin_data, prim, vals):
    acc = doc["accessors"][prim["indices"]]
    bv = doc["bufferViews"][acc["bufferView"]]
    elem = 2 if acc["componentType"] == 5123 else 4
    stride = bv.get("byteStride", elem)
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    if stride == elem:
        bin_data[base: base + len(vals) * elem] = vals.tobytes()
        return
    fmt = "H" if elem == 2 else "I"
    for i, v in enumerate(vals):
        bin_data[base + i * stride: base + i * stride + elem] = array(fmt, [v]).tobytes()


def signed_volume(doc, bin_data):
    """Signed mesh volume; negative means faces are wound inside-out."""
    total = 0.0
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            pidx = prim.get("attributes", {}).get("POSITION")
            if pidx is None:
                continue
            base, stride, count = accessor_positions(doc, bin_data, pidx)
            pos = read_vec3s(bin_data, base, stride, count)
            idx = read_indices(doc, bin_data, prim)
            for t in range(0, len(idx) - 2, 3):
                a, b, c = idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3
                ax, ay, az = pos[a], pos[a + 1], pos[a + 2]
                bx, by, bz = pos[b], pos[b + 1], pos[b + 2]
                cx, cy, cz = pos[c], pos[c + 1], pos[c + 2]
                total += (ax * (by * cz - bz * cy)
                          + ay * (bz * cx - bx * cz)
                          + az * (bx * cy - by * cx)) / 6.0
    return total


def flip_winding_and_normals(doc, bin_data):
    """Reverse triangle winding and negate vertex normals (inside-out -> outward)."""
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if "indices" in prim:
                idx = read_indices(doc, bin_data, prim)
                for t in range(0, len(idx) - 2, 3):
                    idx[t + 1], idx[t + 2] = idx[t + 2], idx[t + 1]
                write_indices(doc, bin_data, prim, idx)
            nidx = prim.get("attributes", {}).get("NORMAL")
            if nidx is not None and doc["accessors"][nidx].get("componentType") == 5126:
                base, stride, count = accessor_positions(doc, bin_data, nidx)
                vals = read_vec3s(bin_data, base, stride, count)
                neg = array("f", bytes(len(vals) * 4))
                for i in range(len(vals)):
                    neg[i] = -vals[i]
                write_vec3s(bin_data, base, stride, neg)


def fix_file(path: Path, target_height: float, force: bool) -> str:
    doc, bin_data = load_glb(path)
    if not doc.get("meshes"):
        return "SKIP (no meshes)"
    pos_accs = collect_position_accessors(doc)
    if not pos_accs:
        return "SKIP (no POSITION)"
    if doc.get("skins"):
        return "SKIP (already skinned - fix orientation before rigging)"
    mn, mx = bbox_of(bin_data, doc, pos_accs)
    size = [mx[a] - mn[a] for a in range(3)]
    already_upright = size[1] >= size[0] and size[1] >= size[2] * 0.98 and abs(mn[1]) < 0.02 * max(size[1], 1e-9)
    volume = signed_volume(doc, bin_data)
    needs_rotate = force or not already_upright
    if not needs_rotate and volume >= 0:
        return f"SKIP (already Y-upright, size XYZ={[round(s, 3) for s in size]})"
    if needs_rotate and not force and size[2] < size[0] * 0.98 and not already_upright:
        return "ERROR ambiguous axes (neither Z-up nor Y-up dominant)"

    notes = []
    if needs_rotate:
        # Transform: rotate (y,z,x), then translate/scale into normalized pose.
        # New bbox: x' = old y, y' = old z, z' = old x.
        new_size = [size[1], size[2], size[0]]
        scale = target_height / new_size[1] if new_size[1] > 0 else 1.0
        off = [
            -((mn[1] + mx[1]) / 2.0) * scale,
            -mn[2] * scale,
            -((mn[0] + mx[0]) / 2.0) * scale,
        ]
        new_min = [mn[1] * scale + off[0], mn[2] * scale + off[1], mn[0] * scale + off[2]]
        new_max = [mx[1] * scale + off[0], mx[2] * scale + off[1], mx[0] * scale + off[2]]

        for idx in pos_accs:
            base, stride, count = accessor_positions(doc, bin_data, idx)
            vals = read_vec3s(bin_data, base, stride, count)
            out = array("f", bytes(len(vals) * 4))
            for i in range(0, len(vals), 3):
                x, y, z = vals[i], vals[i + 1], vals[i + 2]
                out[i] = y * scale + off[0]
                out[i + 1] = z * scale + off[1]
                out[i + 2] = x * scale + off[2]
            write_vec3s(bin_data, base, stride, out)
            doc["accessors"][idx]["min"] = [float(v) for v in new_min]
            doc["accessors"][idx]["max"] = [float(v) for v in new_max]

        # NORMAL accessors: same rotation, no translation/scale (renormalize).
        for mesh in doc.get("meshes", []):
            for prim in mesh.get("primitives", []):
                nidx = prim.get("attributes", {}).get("NORMAL")
                if nidx is None:
                    continue
                acc = doc["accessors"][nidx]
                if acc.get("componentType") != 5126 or acc.get("type") != "VEC3":
                    continue
                base, stride, count = accessor_positions(doc, bin_data, nidx)
                vals = read_vec3s(bin_data, base, stride, count)
                out = array("f", bytes(len(vals) * 4))
                for i in range(0, len(vals), 3):
                    x, y, z = vals[i], vals[i + 1], vals[i + 2]
                    nx, ny, nz = y, z, x
                    length = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
                    out[i], out[i + 1], out[i + 2] = nx / length, ny / length, nz / length
                write_vec3s(bin_data, base, stride, out)
        notes.append(f"rotated XYZ {[round(s, 3) for s in size]} -> height={target_height}")

    if volume < 0:
        # Inside-out mesh (TripoSR patch dropped the [2,1,0] mirror swap):
        # flip winding and negate normals so faces point outward.
        flip_winding_and_normals(doc, bin_data)
        notes.append(f"flipped winding+normals (signed volume {volume:.4f} -> outward)")

    write_glb(path, doc, bin_data)
    return "FIXED " + "; ".join(notes)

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
    ap = argparse.ArgumentParser(description="Rotate TripoSR Z-up GLBs to Y-up (glTF standard).")
    ap.add_argument("paths", nargs="+", help="GLB files or directories")
    ap.add_argument("--height", type=float, default=1.0, help="normalize total height to this (default 1.0)")
    ap.add_argument("--force", action="store_true", help="rotate even if the file looks Y-upright already")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        print("No .glb files found.")
        return 0
    failed = False
    for f in files:
        try:
            result = fix_file(f, args.height, args.force)
        except Exception as e:  # noqa: BLE001
            result = f"ERROR {e}"
        if result.startswith("ERROR"):
            failed = True
        print(f"- {f}: {result}")
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
