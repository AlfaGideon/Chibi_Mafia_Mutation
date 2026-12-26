#!/usr/bin/env python3
"""Count triangles in GLB/GLTF models. Pure stdlib, no dependencies.

Usage:
  python3 check_glb.py <path-or-dir> [more paths...]
  python3 check_glb.py --max-triangles 120000 dist/

Exit codes: 0 ok, 2 malformed file, 3 over triangle budget.
If no model files are found, prints a notice and exits 0 (pilot not generated yet).
"""
import argparse
import json
import struct
import sys
from pathlib import Path

MODEL_SUFFIXES = {".glb", ".gltf"}


def load_glb_json(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20 or data[0:4] != b"glTF":
        raise ValueError("not a GLB file (bad magic)")
    offset = 12
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        if chunk_type == 0x4E4F534A:  # 'JSON'
            return json.loads(data[offset + 8: offset + 8 + chunk_len].decode("utf-8"))
        offset += 8 + chunk_len
    raise ValueError("GLB has no JSON chunk")


def load_doc(path: Path) -> dict:
    if path.suffix.lower() == ".glb":
        return load_glb_json(path)
    return json.loads(path.read_text(encoding="utf-8"))


def count_triangles(doc: dict):
    """Return (triangles, vertices, primitives) for modes: triangles only."""
    accessors = doc.get("accessors", [])
    triangles = 0
    vertices = 0
    primitives = 0
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            mode = prim.get("mode", 4)  # 4 = TRIANGLES
            primitives += 1
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs:
                continue
            pos_count = accessors[attrs["POSITION"]]["count"]
            vertices += pos_count
            if mode != 4:
                continue
            if "indices" in prim:
                idx_count = accessors[prim["indices"]]["count"]
                triangles += idx_count // 3
            else:
                triangles += pos_count // 3
    return triangles, vertices, primitives


def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(f for f in path.rglob("*") if f.suffix.lower() in MODEL_SUFFIXES))
        elif path.is_file() and path.suffix.lower() in MODEL_SUFFIXES:
            files.append(path)
        elif not path.exists():
            print(f"warning: path not found: {p}", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="Count triangles in GLB/GLTF files.")
    ap.add_argument("paths", nargs="+", help="GLB/GLTF files or directories")
    ap.add_argument("--max-triangles", type=int, default=None,
                    help="fail (exit 3) if any single model exceeds this many triangles")
    args = ap.parse_args()

    files = collect(args.paths)
    print("### GLB triangle check")
    if not files:
        print("No .glb/.gltf models found yet — generation pilot is still pending.")
        print("Drop raw models into mafia-mutations-project/assets/models3d/raw/ and re-run.")
        return 0

    worst = 0
    failed = False
    for f in files:
        try:
            doc = load_doc(f)
            tris, verts, prims = count_triangles(doc)
        except Exception as e:  # noqa: BLE001 - report and fail the check
            print(f"- `{f}`: ERROR {e}")
            failed = True
            continue
        worst = max(worst, tris)
        status = "OK"
        if args.max_triangles is not None and tris > args.max_triangles:
            status = f"OVER BUDGET ({args.max_triangles})"
            failed = True
        print(f"- `{f}`: {tris} triangles, {verts} vertices, {prims} primitives — {status}")
        print(f"::notice title=Triangles::{f}: {tris} triangles, {verts} vertices")

    print(f"\nTotal files: {len(files)} | Max triangles in one model: {worst}")
    if failed:
        return 3 if worst > (args.max_triangles or 0) and args.max_triangles else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
