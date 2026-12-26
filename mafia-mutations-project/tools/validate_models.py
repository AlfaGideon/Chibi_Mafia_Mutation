#!/usr/bin/env python3
"""Validate GLB models for the Chibi Mafia pipeline ("на нормальность").

Checks per file (pure stdlib, no dependencies):
  * GLB structure: magic/version, JSON chunk, BIN chunk length vs buffer
  * scene/nodes reference existing meshes; POSITION accessor present
  * positions finite; accessor min/max match the real vertex data
  * upright pose (glTF Y-up): height is the largest dimension, feet at y=0,
    bounding box centered on X/Z        (--no-upright disables)
  * indices in range; mode is TRIANGLES
  * degenerate (zero-area) triangles; boundary/non-manifold edges (warning)
  * normals roughly unit length; texcoords inside [0, 1] (warning)
  * material has a base-color texture whose image bytes look like PNG/JPEG
  * triangle budget                                (--max-triangles, default 120000)
  * if skinned: JOINTS_0/WEIGHTS_0 present, weights sum to ~1, inverse-bind
    matrices match the joint count, and every joint sits inside the mesh
    bounding box (bones must not stick out)       (--require-skin / --no-skin-check)

Exit codes: 0 = all good (warnings allowed), 1 = errors found, 2 = malformed input.
CI-friendly: prints ::error/::warning annotations and a Markdown summary block.

Usage:
  python3 validate_models.py mafia-mutations-project/assets/models3d/raw
  python3 validate_models.py --require-texture --require-skin .../rigged
"""
import argparse
import json
import math
import struct
import sys
from array import array
from collections import Counter
from pathlib import Path

COMP_FMT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
TYPE_COUNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
MODEL_SUFFIXES = {".glb", ".gltf"}


class Issue:
    def __init__(self, level, msg):
        self.level = level  # "error" | "warning"
        self.msg = msg


def load_glb_raw(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[0:4] != b"glTF":
        raise ValueError("bad magic (not a GLB)")
    version, _total = struct.unpack_from("<II", data, 4)
    if version != 2:
        raise ValueError(f"unsupported GLB version {version}")
    doc, bin_data, offset = None, b"", 12
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        if chunk_type == 0x4E4F534A:
            doc = json.loads(data[offset + 8: offset + 8 + chunk_len].decode("utf-8"))
        elif chunk_type == 0x004E4942:
            bin_data = data[offset + 8: offset + 8 + chunk_len]
        offset += 8 + chunk_len
    if doc is None:
        raise ValueError("no JSON chunk")
    return doc, bin_data


def load_doc(path: Path):
    if path.suffix.lower() == ".glb":
        return load_glb_raw(path)
    return json.loads(path.read_text(encoding="utf-8")), b""


def read_accessor(doc, bin_data, idx):
    """Return (flat array of numbers, accessor dict). Handles byteStride."""
    acc = doc["accessors"][idx]
    bv = doc["bufferViews"][acc["bufferView"]]
    fmt = COMP_FMT[acc["componentType"]]
    ncomp = TYPE_COUNT[acc["type"]]
    elem = struct.calcsize("<" + fmt) * ncomp
    stride = bv.get("byteStride", elem)
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    count = acc["count"]
    if stride == elem:
        arr = array(fmt)
        arr.frombytes(bin_data[base: base + elem * count])
        if sys.byteorder == "big":
            arr.byteswap()
        return arr, acc
    arr = array(fmt, bytes(elem * count))
    for i in range(count):
        arr[i * ncomp:(i + 1) * ncomp] = array(
            fmt, bin_data[base + i * stride: base + i * stride + elem])
    return arr, acc


def node_global_positions(doc):
    """Global translation of every node (bind pose, rotations honored)."""
    parents = {}
    for i, node in enumerate(doc.get("nodes", [])):
        for c in node.get("children", []):
            parents[c] = i
    cache = {}

    def local_matrix(node):
        # returns (3x3 rotation rows, translation) from TRS or matrix
        if "matrix" in node:
            m = node["matrix"]  # column-major
            rot = [[m[0], m[4], m[8]], [m[1], m[5], m[9]], [m[2], m[6], m[10]]]
            return rot, [m[12], m[13], m[14]]
        t = node.get("translation", [0.0, 0.0, 0.0])
        q = node.get("rotation", [0.0, 0.0, 0.0, 1.0])  # x,y,z,w
        x, y, z, w = q
        rot = [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
        s = node.get("scale", [1.0, 1.0, 1.0])
        rot = [[rot[r][c] * s[c] for c in range(3)] for r in range(3)]
        return rot, list(t)

    def global_pos(idx):
        if idx in cache:
            return cache[idx]
        rot, t = local_matrix(doc["nodes"][idx])
        p = idx
        pos = list(t)
        while p in parents:
            p = parents[p]
            prot, pt = local_matrix(doc["nodes"][p])
            pos = [sum(prot[r][c] * pos[c] for c in range(3)) + pt[r] for r in range(3)]
        cache[idx] = pos
        return pos

    return {i: global_pos(i) for i in range(len(doc.get("nodes", [])))}


def validate_file(path: Path, opts) -> list:
    issues = []
    try:
        doc, bin_data = load_doc(path)
    except Exception as e:  # noqa: BLE001
        return [Issue("error", f"malformed GLB: {e}")], {"malformed": True}

    stats = {}
    buffers = doc.get("buffers", [])
    if path.suffix.lower() == ".glb" and buffers:
        declared = buffers[0].get("byteLength", 0)
        if declared != len(bin_data):
            issues.append(Issue("error",
                                  f"buffers[0].byteLength={declared} but BIN chunk is {len(bin_data)} bytes"))
    if not doc.get("meshes"):
        issues.append(Issue("error", "no meshes"))
        return issues, stats
    total_tris = 0
    all_min = [float("inf")] * 3
    all_max = [float("-inf")] * 3
    has_texture = False
    skinned = bool(doc.get("skins"))

    for mi, mesh in enumerate(doc.get("meshes", [])):
        for pi, prim in enumerate(mesh.get("primitives", [])):
            where = f"mesh{mi}.prim{pi}"
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs:
                issues.append(Issue("error", f"{where}: no POSITION attribute"))
                continue
            if prim.get("mode", 4) != 4:
                issues.append(Issue("error", f"{where}: mode={prim.get('mode', 4)} is not TRIANGLES(4)"))
            pos, pos_acc = read_accessor(doc, bin_data, attrs["POSITION"])
            nverts = pos_acc["count"]
            stats["vertices"] = stats.get("vertices", 0) + nverts

            # finite + real min/max
            mn = [float("inf")] * 3
            mx = [float("-inf")] * 3
            nonfinite = 0
            for i in range(0, len(pos), 3):
                for a in range(3):
                    v = pos[i + a]
                    if not math.isfinite(v):
                        nonfinite += 1
                    elif v < mn[a]:
                        mn[a] = v
                    elif v > mx[a]:
                        mx[a] = v
            if nonfinite:
                issues.append(Issue("error", f"{where}: {nonfinite} non-finite position components"))
            if "min" in pos_acc and "max" in pos_acc:
                for a, axis in enumerate("XYZ"):
                    if abs(pos_acc["min"][a] - mn[a]) > 1e-4 + 1e-4 * abs(mn[a]) or \
                       abs(pos_acc["max"][a] - mx[a]) > 1e-4 + 1e-4 * abs(mx[a]):
                        issues.append(Issue("error",
                                            f"{where}: accessor {axis} min/max {pos_acc['min']}..{pos_acc['max']} "
                                            f"!= real {mn}..{mx}"))
                        break
            else:
                issues.append(Issue("warning", f"{where}: POSITION accessor has no min/max (glTF requires them)"))
            for a in range(3):
                all_min[a] = min(all_min[a], mn[a])
                all_max[a] = max(all_max[a], mx[a])

            # indices
            if "indices" in prim:
                idata, iacc = read_accessor(doc, bin_data, prim["indices"])
                tris = len(idata) // 3
                bad_idx = sum(1 for v in idata if v >= nverts)
                if bad_idx:
                    issues.append(Issue("error", f"{where}: {bad_idx} indices out of range (>= {nverts} verts)"))
                idx_list = idata
            else:
                tris = nverts // 3
                idx_list = range(nverts)
            total_tris += tris

            # degenerate triangles (+ optional edge manifold check).
            # Vertices are duplicated at UV/normal seams, so weld by rounded
            # position, not by index, before counting shared edges.
            degenerate = 0
            vol6 = 0.0
            dot_sum = 0.0
            dot_count = 0
            nrm_pre = None
            if "NORMAL" in attrs:
                try:
                    nrm_pre, _na = read_accessor(doc, bin_data, attrs["NORMAL"])
                except Exception:
                    nrm_pre = None
            edges = Counter() if opts.check_edges else None
            pos_keys = None
            if edges is not None:
                pos_keys = [(round(pos[i], 5), round(pos[i + 1], 5), round(pos[i + 2], 5))
                            for i in range(0, len(pos), 3)]
            idx_list = list(idx_list) if not isinstance(idx_list, range) else idx_list
            for t in range(0, len(idx_list) - 2, 3):
                a, b, c = idx_list[t], idx_list[t + 1], idx_list[t + 2]
                if a >= nverts or b >= nverts or c >= nverts:
                    continue
                ax, ay, az = pos[a * 3], pos[a * 3 + 1], pos[a * 3 + 2]
                ux, uy, uz = pos[b * 3] - ax, pos[b * 3 + 1] - ay, pos[b * 3 + 2] - az
                vx, vy, vz = pos[c * 3] - ax, pos[c * 3 + 1] - ay, pos[c * 3 + 2] - az
                cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                if cx * cx + cy * cy + cz * cz <= 1e-20:
                    degenerate += 1
                vol6 += (ax * (pos[b * 3 + 1] * pos[c * 3 + 2] - pos[b * 3 + 2] * pos[c * 3 + 1])
                         + ay * (pos[b * 3 + 2] * pos[c * 3] - pos[b * 3] * pos[c * 3 + 2])
                         + az * (pos[b * 3] * pos[c * 3 + 1] - pos[b * 3 + 1] * pos[c * 3]))
                if nrm_pre is not None:
                    fl = (cx * cx + cy * cy + cz * cz) ** 0.5
                    if fl > 0:
                        dot_sum += (cx * (nrm_pre[a * 3] + nrm_pre[b * 3] + nrm_pre[c * 3])
                                    + cy * (nrm_pre[a * 3 + 1] + nrm_pre[b * 3 + 1] + nrm_pre[c * 3 + 1])
                                    + cz * (nrm_pre[a * 3 + 2] + nrm_pre[b * 3 + 2] + nrm_pre[c * 3 + 2])) / (3 * fl)
                        dot_count += 1
                if edges is not None:
                    ka, kb, kc = pos_keys[a], pos_keys[b], pos_keys[c]
                    for e in ((ka, kb), (kb, kc), (kc, ka)):
                        edges[e if e[0] < e[1] else (e[1], e[0])] += 1
            if tris:
                if vol6 / 6.0 < -1e-9:
                    issues.append(Issue("error",
                                        f"{where}: inverted winding (signed volume {vol6 / 6.0:.4f} < 0) - "
                                        f"run fix_glb_orientation.py"))
                if dot_count and dot_sum / dot_count < 0:
                    issues.append(Issue("error",
                                        f"{where}: vertex normals oppose face orientation (inside-out mesh)"))
            if degenerate:
                frac = degenerate / max(tris, 1)
                lvl = "error" if frac > 0.01 else "warning"
                issues.append(Issue(lvl, f"{where}: {degenerate} degenerate triangles ({frac:.2%})"))
            if edges is not None:
                boundary = sum(1 for n in edges.values() if n == 1)
                nonmanifold = sum(1 for n in edges.values() if n > 2)
                if boundary:
                    issues.append(Issue("warning",
                                        f"{where}: {boundary} boundary edges (mesh is not watertight)"))
                if nonmanifold:
                    issues.append(Issue("warning",
                                        f"{where}: {nonmanifold} non-manifold edges (shared by >2 triangles)"))

            # normals ~unit
            if "NORMAL" in attrs:
                nrm, _ = read_accessor(doc, bin_data, attrs["NORMAL"])
                worst = 0.0
                for i in range(0, len(nrm), 3):
                    ln = math.sqrt(nrm[i] ** 2 + nrm[i + 1] ** 2 + nrm[i + 2] ** 2)
                    worst = max(worst, abs(ln - 1.0))
                if worst > 0.05:
                    issues.append(Issue("warning", f"{where}: normals deviate from unit length by up to {worst:.3f}"))
            else:
                issues.append(Issue("error", f"{where}: no NORMAL attribute"))

            # texcoords in [0,1]
            if "TEXCOORD_0" in attrs:
                uv, _ = read_accessor(doc, bin_data, attrs["TEXCOORD_0"])
                lo, hi = min(uv) if len(uv) else 0.0, max(uv) if len(uv) else 0.0
                if lo < -0.01 or hi > 1.01:
                    issues.append(Issue("warning", f"{where}: TEXCOORD_0 range {lo:.3f}..{hi:.3f} outside [0,1]"))
            elif opts.require_texture:
                issues.append(Issue("error", f"{where}: no TEXCOORD_0 but --require-texture is set"))

            # material texture
            mat_idx = prim.get("material")
            if mat_idx is not None:
                mat = doc.get("materials", [])[mat_idx] if mat_idx < len(doc.get("materials", [])) else {}
                pbr = mat.get("pbrMetallicRoughness", {})
                factor = pbr.get("baseColorFactor")
                if factor and max(factor[:3]) < 0.9:
                    issues.append(Issue("warning",
                                        f"{where}: baseColorFactor {factor[:3]} darkens the texture "
                                        f"(TripoSR export trap - run fix_glb_materials.py)"))
                if mat.get("alphaMode") == "BLEND":
                    issues.append(Issue("warning", f"{where}: alphaMode=BLEND (atlas alpha may punch holes)"))
                tex = pbr.get("baseColorTexture")
                if tex is not None:
                    has_texture = True
                    t_idx = tex.get("index", -1)
                    textures = doc.get("textures", [])
                    if not (0 <= t_idx < len(textures)):
                        issues.append(Issue("error", f"{where}: material texture index {t_idx} out of range"))
                    else:
                        img_idx = textures[t_idx].get("source")
                        images = doc.get("images", [])
                        if img_idx is None or not (0 <= img_idx < len(images)):
                            issues.append(Issue("error", f"{where}: texture {t_idx} has no valid image source"))
                        else:
                            img = images[img_idx]
                            if "bufferView" in img:
                                bv = doc["bufferViews"][img["bufferView"]]
                                off = bv.get("byteOffset", 0)
                                head = bytes(bin_data[off:off + 8])
                                if not (head.startswith(b"\x89PNG") or head.startswith(b"\xff\xd8\xff")):
                                    issues.append(Issue("error", f"{where}: embedded image is neither PNG nor JPEG"))
                            elif "uri" not in img:
                                issues.append(Issue("error", f"{where}: image {img_idx} has neither bufferView nor uri"))

    stats["triangles"] = total_tris
    size = [all_max[a] - all_min[a] for a in range(3)]
    stats["size"] = size
    if opts.max_triangles and total_tris > opts.max_triangles:
        lvl = "error" if total_tris > 2 * opts.max_triangles else "warning"
        issues.append(Issue(lvl, f"over triangle budget {opts.max_triangles}: {total_tris} triangles "
                                 f"(raw masters may exceed it; optimized copies must not)"))

    if opts.upright and all(math.isfinite(s) for s in size) and max(size) > 0:
        h = size[1]
        if h < size[0] or h < size[2]:
            issues.append(Issue("error",
                                f"not upright: height(Y)={h:.3f} is not the largest dimension; "
                                f"size XYZ={[round(s, 3) for s in size]} - run fix_glb_orientation.py"))
        if abs(all_min[1]) > 0.05 * h:
            issues.append(Issue("error", f"feet not on ground: minY={all_min[1]:.3f} (expected ~0)"))
        for a, axis in ((0, "X"), (2, "Z")):
            center = (all_min[a] + all_max[a]) / 2
            if abs(center) > 0.05 * h:
                issues.append(Issue("error", f"off-center on {axis}: bbox center={center:.3f} (expected ~0)"))
        if size[0] > 0.9 * h:
            issues.append(Issue("warning", f"very wide model (width {size[0]:.2f} vs height {h:.2f}) - T-pose/props?"))

    if opts.require_texture and not has_texture:
        issues.append(Issue("error", "no base-color texture on any material (--require-texture)"))

    # ---- skin checks ----
    if skinned and not opts.no_skin_check:
        for si, skin in enumerate(doc.get("skins", [])):
            joints = skin.get("joints", [])
            if len(joints) < 4:
                issues.append(Issue("error", f"skin{si}: only {len(joints)} joints"))
            if "inverseBindMatrices" in skin:
                ibm_acc = doc["accessors"][skin["inverseBindMatrices"]]
                if ibm_acc["count"] != len(joints):
                    issues.append(Issue("error",
                                        f"skin{si}: inverseBindMatrices count {ibm_acc['count']} != joints {len(joints)}"))
            else:
                issues.append(Issue("error", f"skin{si}: no inverseBindMatrices"))
            # joints inside bbox (bind pose, expanded by 5% margin)
            gpos = node_global_positions(doc)
            margin = 0.05 * (max(size) if size else 1.0)
            for j in joints:
                if not (0 <= j < len(doc.get("nodes", []))):
                    issues.append(Issue("error", f"skin{si}: joint node index {j} out of range"))
                    continue
                p = gpos.get(j, [0, 0, 0])
                for a in range(3):
                    if p[a] < all_min[a] - margin or p[a] > all_max[a] + margin:
                        issues.append(Issue("error",
                                            f"skin{si}: joint '{doc['nodes'][j].get('name', j)}' at "
                                            f"{[round(x, 3) for x in p]} sticks out of the mesh bbox "
                                            f"{[round(x, 3) for x in all_min]}..{[round(x, 3) for x in all_max]}"))
                        break
        # per-primitive JOINTS/WEIGHTS
        for mi, mesh in enumerate(doc.get("meshes", [])):
            for pi, prim in enumerate(mesh.get("primitives", [])):
                attrs = prim.get("attributes", {})
                if "JOINTS_0" not in attrs or "WEIGHTS_0" not in attrs:
                    issues.append(Issue("error", f"mesh{mi}.prim{pi}: skinned mesh lacks JOINTS_0/WEIGHTS_0"))
                    continue
                wdata, _ = read_accessor(doc, bin_data, attrs["WEIGHTS_0"])
                ncomp = TYPE_COUNT[doc["accessors"][attrs["WEIGHTS_0"]]["type"]]
                worst = 0.0
                for i in range(0, len(wdata), ncomp):
                    s = sum(wdata[i:i + ncomp])
                    worst = max(worst, abs(s - 1.0))
                if worst > 0.02:
                    issues.append(Issue("error",
                                        f"mesh{mi}.prim{pi}: skin weights sum deviates from 1 by up to {worst:.3f}"))
    elif opts.require_skin and not skinned:
        issues.append(Issue("error", "no skin found (--require-skin)"))

    if stats.get("size"):
        stats["size"] = [round(s, 3) for s in stats["size"]]
    return issues, stats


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
    ap = argparse.ArgumentParser(description="Validate GLB models (orientation, geometry, textures, skin).")
    ap.add_argument("paths", nargs="+", help="GLB/GLTF files or directories")
    ap.add_argument("--max-triangles", type=int, default=120000)
    ap.add_argument("--no-upright", action="store_true", help="skip Y-up/ground/center checks (for props lying flat)")
    ap.add_argument("--require-texture", action="store_true", help="error if no base-color texture")
    ap.add_argument("--require-skin", action="store_true", help="error if the model has no skin/skeleton")
    ap.add_argument("--no-skin-check", action="store_true", help="skip skin consistency checks")
    ap.add_argument("--no-edges", dest="check_edges", action="store_false",
                    help="skip watertight/manifold edge counting (faster)")
    ap.set_defaults(check_edges=True)
    opts = ap.parse_args()
    opts.upright = not opts.no_upright

    files = collect(opts.paths)
    if not files:
        print("No .glb/.gltf models found.")
        return 0

    lines = ["### Model validation", ""]
    n_err = n_warn = 0
    for f in files:
        issues, stats = validate_file(f, opts)
        errs = [i for i in issues if i.level == "error"]
        warns = [i for i in issues if i.level == "warning"]
        n_err += len(errs)
        n_warn += len(warns)
        status = "OK" if not issues else ("FAIL" if errs else "OK (warnings)")
        size_txt = stats.get("size", [])
        lines.append(f"- `{f.name}`: {stats.get('triangles', 0)} tris, {stats.get('vertices', 0)} verts, "
                     f"size XYZ={size_txt} — **{status}**")
        for i in issues:
            lines.append(f"  - {i.level}: {i.msg}")
            print(f"::{i.level} title=Model validation::{f.name}: {i.msg}")
    lines.append("")
    lines.append(f"Files: {len(files)} | errors: {n_err} | warnings: {n_warn}")
    print("\n".join(lines))
    print("\n".join(lines), file=sys.stderr)  # into CI log tail too
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
