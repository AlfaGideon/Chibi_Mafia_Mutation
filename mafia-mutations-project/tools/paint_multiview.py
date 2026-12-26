#!/usr/bin/env python3
"""Repaint a baked GLB by projecting our exact 4-view reference PNGs onto it.

TripoSR's baked atlas smears features (painted from its own renders of the
hallucinated mesh, blended from many viewpoints) - faces drift. We already
have accurate front/back/left/right reference drawings, so instead:

  1. rasterize triangles into the existing UV atlas -> per-texel 3D pos/normal
  2. for each of the 4 orthographic reference views, project texels into the
     drawing (mesh bbox normalized onto the drawing's foreground bbox,
     per-axis), sample colour + foreground mask
  3. blend views by max(0, normal . viewdir)^2 - front texels get the front
     drawing, back texels the back drawing, etc.
  4. fill uncovered atlas texels from neighbours, write back as the texture

Mesh must be Y-upright, grounded, front facing +Z (fix_glb_orientation.py).
Needs numpy + Pillow. Usage:
  python3 paint_multiview.py <glb> [--refs characters/<slug>] [--out file]
  python3 paint_multiview.py raw/            (slug = file stem, refs auto)
"""
import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_glb_materials import fill_unfilled, load_glb, repack_bin, write_glb  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
VIEWS = {  # name: (view direction the camera looks FROM, axis mapping)
    "front": ((0.0, 0.0, 1.0), "x"),
    "back": ((0.0, 0.0, -1.0), "x_mirror"),
    "left": ((1.0, 0.0, 0.0), "z_mirror"),   # character's left side (+X), faces screen-left
    "right": ((-1.0, 0.0, 0.0), "z"),        # character's right side (-X), faces screen-right
}


def read_accessor(doc, bin_data, idx):
    acc = doc["accessors"][idx]
    bv = doc["bufferViews"][acc["bufferView"]]
    dt = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "<u1"}[acc["componentType"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", np.dtype(dt).itemsize * n)
    if stride == np.dtype(dt).itemsize * n:
        arr = np.frombuffer(bytes(bin_data), dtype=dt, count=acc["count"] * n, offset=base)
        return arr.reshape(-1, n).astype(np.float64)
    out = np.empty((acc["count"], n))
    raw = np.frombuffer(bytes(bin_data), dtype=np.uint8)
    for i in range(acc["count"]):
        out[i] = np.frombuffer(raw[base + i * stride: base + i * stride + stride].tobytes(), dtype=dt)[:n]
    return out


def foreground_mask(img_rgb: np.ndarray):
    """Mask of the drawn character vs the smooth dark-gradient background.

    Background per row is estimated from the left/right edge columns (pure
    background there); pixels far from their row's background are foreground.
    """
    h, w = img_rgb.shape[:2]
    edge = max(8, w // 12)
    row_bg = np.median(np.concatenate([img_rgb[:, :edge], img_rgb[:, -edge:]], axis=1), axis=1)
    dist = np.linalg.norm(img_rgb.astype(np.float32) - row_bg[:, None, :].astype(np.float32), axis=2)
    mask = dist > 22.0
    ys, xs = np.nonzero(mask)
    if len(xs) < 100:
        return mask, (0, 0, w, h)
    # robust bbox (ignore stray specks)
    x0, x1 = np.percentile(xs, [0.2, 99.8]).astype(int)
    y0, y1 = np.percentile(ys, [0.2, 99.8]).astype(int)
    return mask, (int(x0), int(y0), int(x1) + 1, int(y1) + 1)


def bilinear(img: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    x0 = np.clip(np.floor(xs).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(ys).astype(int), 0, h - 2)
    fx = np.clip(xs - x0, 0, 1)
    fy = np.clip(ys - y0, 0, 1)
    if img.ndim == 3:
        fx = fx[:, None]; fy = fy[:, None]
    top = img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx
    bot = img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx
    return top * (1 - fy) + bot * fy


def rasterize_atlas(pos, nrm, tris, uvs, W, H):
    """Per-texel 3D position/normal by barycentric interpolation in UV space."""
    idx_img = Image.new("I", (W, H), 0)
    draw = ImageDraw.Draw(idx_img)
    uv_px = np.column_stack([uvs[:, 0] * (W - 1), uvs[:, 1] * (H - 1)])
    for ti, (a, b, c) in enumerate(tris):
        draw.polygon([tuple(uv_px[a]), tuple(uv_px[b]), tuple(uv_px[c])], fill=ti + 1)
    tri_map = np.asarray(idx_img).astype(np.int64).ravel() - 1
    covered = tri_map >= 0
    tex_uv = np.column_stack([(np.arange(W * H) % W + 0.5) / W, (np.arange(W * H) // W + 0.5) / H])
    P = np.zeros((W * H, 3)); N = np.zeros((W * H, 3))
    order = np.argsort(tri_map[covered], kind="stable")
    covered_idx = np.nonzero(covered)[0][order]
    sorted_tris = tri_map[covered_idx]
    bounds = np.searchsorted(sorted_tris, np.arange(len(tris) + 1))
    for ti in range(len(tris)):
        sel = covered_idx[bounds[ti]:bounds[ti + 1]]
        if len(sel) == 0:
            continue
        a, b, c = tris[ti]
        v0, v1, v2 = uvs[a], uvs[b], uvs[c]
        t = tex_uv[sel]
        denom = (v1[1] - v2[1]) * (v0[0] - v2[0]) + (v2[0] - v1[0]) * (v0[1] - v2[1])
        if abs(denom) < 1e-12:
            w0 = np.full(len(sel), 1 / 3); w1 = w0.copy(); w2 = w0.copy()
        else:
            w0 = ((v1[1] - v2[1]) * (t[:, 0] - v2[0]) + (v2[0] - v1[0]) * (t[:, 1] - v2[1])) / denom
            w1 = ((v2[1] - v0[1]) * (t[:, 0] - v2[0]) + (v0[0] - v2[0]) * (t[:, 1] - v2[1])) / denom
            w2 = 1.0 - w0 - w1
        P[sel] = w0[:, None] * pos[a] + w1[:, None] * pos[b] + w2[:, None] * pos[c]
        N[sel] = w0[:, None] * nrm[a] + w1[:, None] * nrm[b] + w2[:, None] * nrm[c]
    ln = np.linalg.norm(N, axis=1, keepdims=True)
    N = N / np.maximum(ln, 1e-9)
    return P.reshape(H, W, 3), N.reshape(H, W, 3), covered.reshape(H, W)


def smooth1d(a, win=5):
    if len(a) < win:
        return a
    kernel = np.ones(win) / win
    return np.convolve(np.pad(a, win // 2, mode="edge"), kernel, mode="valid")[:len(a)]


def row_spans(mask):
    """Per-row foreground (xL, xR), interpolated over empty rows, smoothed."""
    h, w = mask.shape
    xl = np.full(h, np.nan); xr = np.full(h, np.nan)
    for r in range(h):
        xs = np.nonzero(mask[r])[0]
        if len(xs):
            xl[r], xr[r] = xs[0], xs[-1]
    good = ~np.isnan(xl)
    if good.sum() < 10:
        return np.zeros(h), np.full(h, w - 1.0)
    rows = np.arange(h)
    xl = np.interp(rows, rows[good], xl[good])
    xr = np.interp(rows, rows[good], xr[good])
    return smooth1d(xl, 7), smooth1d(xr, 7)


def neck_row(mask, bbox):
    """Row of the neck pinch (narrowest fg width between 32% and 58% from top)."""
    x0, y0, x1, y1 = bbox
    xl, xr = row_spans(mask)
    width = xr - xl
    lo, hi = int(y0 + 0.32 * (y1 - y0)), int(y0 + 0.58 * (y1 - y0))
    seg = width[lo:hi]
    return lo + int(np.argmin(seg)) if len(seg) else (y0 + y1) // 2


def mesh_band_halfwidths(pos, bands=256):
    """Per-height-band silhouette half-extents in X and Z (99th percentile)."""
    mn, mx = pos.min(0), pos.max(0)
    cx, cz = (mn[0] + mx[0]) / 2, (mn[2] + mx[2]) / 2
    edges = np.linspace(mn[1], mx[1], bands + 1)
    idx = np.clip(np.digitize(pos[:, 1], edges) - 1, 0, bands - 1)
    half_x = np.full(bands, (mx[0] - mn[0]) / 2)
    half_z = np.full(bands, (mx[2] - mn[2]) / 2)
    for b in range(bands):
        sel = idx == b
        if sel.sum() >= 20:
            half_x[b] = np.percentile(np.abs(pos[sel, 0] - cx), 99)
            half_z[b] = np.percentile(np.abs(pos[sel, 2] - cz), 99)
    return smooth1d(half_x, 5), smooth1d(half_z, 5), (mn, mx), (cx, cz)


def load_corrections(path):
    """Load AI-review corrections: {slug: {view: {dx_frac, dy_frac, scale_x, scale_y}}}.

    dx/dy are fractions of the reference bbox; applied to the sampling
    coordinates (positive dx samples further right -> painted features move
    left on the mesh, fixing a rightward displacement in the render).
    """
    if not path:
        return {}
    data = json.loads(Path(path).read_text())
    out = {}
    for slug, views in (data or {}).items():
        clean = {}
        for view, c in (views or {}).items():
            try:
                clean[view] = {
                    "dx_frac": min(max(float(c.get("dx_frac", 0.0)), -0.25), 0.25),
                    "dy_frac": min(max(float(c.get("dy_frac", 0.0)), -0.25), 0.25),
                    "scale_x": min(max(float(c.get("scale_x", 1.0)), 0.8), 1.25),
                    "scale_y": min(max(float(c.get("scale_y", 1.0)), 0.8), 1.25),
                }
            except (TypeError, ValueError, AttributeError):
                continue
        if clean:
            out[slug] = clean
    return out


def paint(doc, bin_data, refs_dir: Path, corrections=None):
    prim = doc["meshes"][0]["primitives"][0]
    attrs = prim["attributes"]
    pos = read_accessor(doc, bin_data, attrs["POSITION"])
    nrm = read_accessor(doc, bin_data, attrs["NORMAL"])
    uvs = read_accessor(doc, bin_data, attrs["TEXCOORD_0"])
    if "indices" in prim:
        tris = read_accessor(doc, bin_data, prim["indices"]).astype(int).reshape(-1, 3)
    else:
        tris = np.arange(len(pos)).reshape(-1, 3)

    tex_idx = doc["materials"][prim["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    img_idx = doc["textures"][tex_idx]["source"]
    bv = doc["bufferViews"][doc["images"][img_idx]["bufferView"]]
    orig = Image.open(io.BytesIO(bytes(bin_data[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]])))
    W, H = orig.size

    print("  rasterizing atlas...")
    P, N, covered = rasterize_atlas(pos, nrm, tris, uvs, W, H)
    mn, mx = pos.min(0), pos.max(0)

    acc_rgb = np.zeros((H, W, 3))
    acc_w = np.zeros((H, W))
    Pc, Nc = P[covered], N[covered]

    # vertical anchors on the mesh: bottom / neck pinch / top.
    # (fit_landmarks knows the neck height of this mesh; anchors stop the
    # whole-head proportions of mesh vs drawing from shifting features.)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import auto_rig as ar
    lm = ar.fit_landmarks(pos)
    mesh_neck_y = lm["_neck_y"]
    half_x, half_z, (mn, mx), (cx, cz) = mesh_band_halfwidths(pos)
    band_h = (mx[1] - mn[1]) / len(half_x)

    for view, (vdir, mode) in VIEWS.items():
        ref_path = refs_dir / f"{view}.png"
        if not ref_path.exists():
            print(f"  ! missing {ref_path}, skipping view")
            continue
        ref = np.asarray(Image.open(ref_path).convert("RGB")).astype(np.float32)
        mask, bbox = foreground_mask(ref)
        bx0, by0, bx1, by1 = bbox
        nrow = neck_row(mask, bbox)
        # piecewise-linear meshY -> imgY through (bottom, neck, top) anchors
        anchors_y = np.array([mn[1], mesh_neck_y, mx[1]])
        anchors_img = np.array([by1 - 1.0, float(nrow), float(by0)])
        sy = np.interp(Pc[:, 1], anchors_y, anchors_img)
        # horizontal: normalize within the silhouette at that mesh height,
        # then place inside the drawing's foreground span on that image row
        band = np.clip(((Pc[:, 1] - mn[1]) / band_h).astype(int), 0, len(half_x) - 1)
        if mode.startswith("x"):
            half = half_x[band]; c = cx; horiz = Pc[:, 0]
        else:
            half = half_z[band]; c = cz; horiz = Pc[:, 2]
        t_h = 0.5 + (horiz - c) / np.maximum(2 * half, 1e-9)
        if mode.endswith("mirror"):
            t_h = 1.0 - t_h
        xl_rows, xr_rows = row_spans(mask)
        rows_i = np.clip(np.rint(sy).astype(int), 0, mask.shape[0] - 1)
        sx = xl_rows[rows_i] + np.clip(t_h, 0.0, 1.0) * (xr_rows[rows_i] - xl_rows[rows_i])
        corr = (corrections or {}).get(view)
        if corr:
            ccx, ccy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
            sx = ccx + (sx - ccx) * corr["scale_x"] + corr["dx_frac"] * (bx1 - bx0)
            sy = ccy + (sy - ccy) * corr["scale_y"] + corr["dy_frac"] * (by1 - by0)
        rgb = bilinear(ref, sx, sy)
        m = bilinear(mask.astype(np.float32), sx, sy)
        ndv = np.clip(Nc @ np.array(vdir), 0.0, 1.0)
        w = (ndv ** 6 + 0.005) * np.clip(m, 0.0, 1.0)
        acc_rgb[covered] += rgb * w[:, None]
        acc_w[covered] += w
        print(f"  view {view}: bbox={bbox} neck_row={nrow} mean w={w.mean():.3f}")

    out = np.zeros((H, W, 3), np.float32)
    good = covered & (acc_w > 1e-6)
    filled = np.zeros((H, W), bool)
    filled[good] = True
    out[good] = acc_rgb[good] / acc_w[good][:, None]
    # keep already-painted texels, fill the rest from neighbours
    final = fill_unfilled(out, filled)
    buf = io.BytesIO()
    Image.fromarray(np.clip(np.rint(final), 0, 255).astype(np.uint8), "RGB").save(
        buf, format="PNG", compress_level=6)
    return buf.getvalue(), doc["images"][img_idx]["bufferView"]


def paint_file(path: Path, refs_dir: Path, out_path: Path, corrections=None):
    doc, bin_data = load_glb(path)
    if doc.get("skins"):
        print(f"- {path.name}: SKIP (skinned - paint the raw master, then re-rig)")
        return False
    png_bytes, bv_idx = paint(doc, bin_data, refs_dir, corrections)
    new_bin = repack_bin(doc, bin_data, {bv_idx: png_bytes})
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_glb(out_path, doc, new_bin)
    print(f"- {path.name} -> {out_path} ({out_path.stat().st_size} bytes)")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="Repaint GLB textures from 4-view reference drawings.")
    ap.add_argument("paths", nargs="+", help="GLB files (slug must match a characters/<slug> refs dir)")
    ap.add_argument("--refs-root", default=str(PROJECT / "assets" / "models" / "characters"))
    ap.add_argument("--out-dir", default=None, help="default: overwrite in place")
    ap.add_argument("--corrections", default=None,
                    help="AI-review JSON {slug:{view:{dx_frac,dy_frac,scale_x,scale_y}}} "
                         "(see astra_review.py)")
    args = ap.parse_args()

    files = []
    for p in args.paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(path.glob("*.glb")))
        elif path.is_file():
            files.append(path)
    if not files:
        print("No .glb files found.")
        return 2
    ok = True
    all_corr = load_corrections(args.corrections)
    if all_corr:
        print(f"  corrections loaded for: {', '.join(sorted(all_corr))}")
    for f in files:
        refs = Path(args.refs_root) / f.stem
        if not refs.is_dir():
            print(f"- {f.name}: SKIP (no refs dir {refs})")
            continue
        out = Path(args.out_dir) / f.name if args.out_dir else f
        try:
            ok = paint_file(f, refs, out, all_corr.get(f.stem)) and ok
        except Exception as e:  # noqa: BLE001
            import traceback; traceback.print_exc()
            print(f"- {f.name}: ERROR {e}")
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
