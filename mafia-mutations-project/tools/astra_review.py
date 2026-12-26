#!/usr/bin/env python3
"""Ask a vision model (default: OpenAI gpt-6.3-astra) to review the repaint.

For each model we render the current GLB texture from the same 4 orthographic
views as the reference drawings, build a contact sheet (reference | render
per view) and send it to the model's vision API. The model estimates, per
view, the numeric correction our painter should apply to its sampling
coordinates:

  dx_frac : (feature_x_in_render - feature_x_in_reference) / bbox_width
            positive = features sit too far RIGHT in the render (the painter
            sampling further right in the reference moves them left)
  dy_frac : same vertically (image y grows downward), positive = too LOW
  scale_x/scale_y : multiplier on sampling coords around the bbox center;
            >1 compresses painted features toward the center

Output JSON has exactly the shape paint_multiview.py --corrections accepts:
  {slug: {view: {dx_frac, dy_frac, scale_x, scale_y}}}

The API key is read from OPENAI_API_KEY env (in GitHub Actions: the repo
secret of the same name) - never hardcode or pass it on the command line.
Needs numpy + Pillow; network access to the OpenAI API endpoint.

Usage:
  OPENAI_API_KEY=... python3 astra_review.py raw/civilian.glb [more.glb ...]
  python3 astra_review.py raw/civilian.glb --contact-only   # sheets, no API
"""
import argparse
import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paint_multiview as pm  # noqa: E402

PROJECT = Path(__file__).resolve().parents[1]
VIEWS = ["front", "back", "left", "right"]
CELL = 360          # px per reference/render cell in the contact sheet
LABEL_H = 22


# ---------------------------------------------------------------- rendering
def vertex_colors(doc, bin_data):
    prim = doc["meshes"][0]["primitives"][0]
    attrs = prim["attributes"]
    pos = pm.read_accessor(doc, bin_data, attrs["POSITION"])
    uvs = pm.read_accessor(doc, bin_data, attrs["TEXCOORD_0"])
    tex_idx = doc["materials"][prim["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    img_idx = doc["textures"][tex_idx]["source"]
    bv = doc["bufferViews"][doc["images"][img_idx]["bufferView"]]
    tex = np.asarray(Image.open(io.BytesIO(bytes(
        bin_data[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
    ))).convert("RGB")).astype(np.float32)
    h, w = tex.shape[:2]
    ix = np.clip((uvs[:, 0] % 1.0) * (w - 1), 0, w - 1).astype(int)
    iy = np.clip((uvs[:, 1] % 1.0) * (h - 1), 0, h - 1).astype(int)
    return pos, tex[iy, ix]


def render_view(pos, cols, view, size=768):
    """Orthographic vertex-splat render matching the reference camera of `view`."""
    if view == "front":        # camera at +Z, screen right = +X
        horiz, depth = pos[:, 0], pos[:, 2]
    elif view == "back":       # camera at -Z, screen right = -X
        horiz, depth = -pos[:, 0], -pos[:, 2]
    elif view == "left":       # camera at +X (character left), face to screen-left
        horiz, depth = -pos[:, 2], pos[:, 0]
    else:                      # right: camera at -X, face to screen-right
        horiz, depth = pos[:, 2], -pos[:, 0]
    vert = pos[:, 1]
    span = max(np.ptp(vert), np.ptp(horiz), 1e-9)
    scale = (size - 48) / span
    cx = (horiz.min() + horiz.max()) / 2
    xs = np.clip(np.rint((horiz - cx) * scale + size / 2).astype(int), 1, size - 6)
    ys = np.clip(np.rint(size - 24 - (vert - vert.min()) * scale).astype(int), 1, size - 6)
    img = np.full((size, size, 3), 235, np.uint8)
    order = np.argsort(depth)            # far first, near overwrites
    xs_o, ys_o, cols_o = xs[order], ys[order], cols[order]
    for dx in range(5):                  # 5x5 splat at 768px, downscaled later -> solid
        for dy in range(5):
            img[ys_o + dy, xs_o + dx] = cols_o.astype(np.uint8)
    return Image.fromarray(img)


def crop_to_character(img_rgb, pad=18):
    _, bbox = pm.foreground_mask(img_rgb)
    x0, y0, x1, y1 = bbox
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(img_rgb.shape[1], x1 + pad), min(img_rgb.shape[0], y1 + pad)
    return Image.fromarray(img_rgb[y0:y1, x0:x1])


def fit_cell(img, cell=CELL):
    canvas = Image.new("RGB", (cell, cell), (235, 235, 235))
    thumb = img.copy()
    thumb.thumbnail((cell - 8, cell - 8))
    canvas.paste(thumb, ((cell - thumb.width) // 2, (cell - thumb.height) // 2))
    return canvas


def contact_sheet(glb_path: Path, refs_dir: Path) -> Image.Image:
    doc, bin_data = pm.load_glb(glb_path)
    pos, cols = vertex_colors(doc, bin_data)
    rows = []
    for view in VIEWS:
        ref_img = np.asarray(Image.open(refs_dir / f"{view}.png").convert("RGB"))
        left = fit_cell(crop_to_character(ref_img))
        right = fit_cell(render_view(pos, cols, view).resize((CELL, CELL), Image.LANCZOS))
        rows.append((view, left, right))
    sheet = Image.new("RGB", (CELL * 2 + 12, len(rows) * (CELL + LABEL_H) + 8), (60, 60, 60))
    draw = ImageDraw.Draw(sheet)
    y = 4
    for view, left, right in rows:
        draw.text((10, y + 4), f"{view}: REFERENCE drawing", fill=(255, 255, 255))
        draw.text((CELL + 16, y + 4), f"{view}: current 3D render", fill=(255, 255, 255))
        y += LABEL_H
        sheet.paste(left, (4, y))
        sheet.paste(right, (CELL + 8, y))
        y += CELL + 4
    return sheet


# ------------------------------------------------------------------ API call
PROMPT = """\
You are reviewing a texture repaint for a stylized 3D game character.

The image contains 4 stacked rows (front, back, left, right views). In each
row: LEFT = the original 2D reference drawing, RIGHT = the current 3D model
rendered from the same viewpoint. The 3D model's texture was painted by
projecting these drawings onto the mesh, but features may be misaligned
because the mesh proportions differ from the drawing.

For EACH view, compare salient features (eyes, eyebrows, nose, mouth, hat
brim/edge, collar, buttons, hands, shoes, hairline) between the reference and
the render, and estimate the correction our painter should apply to its
sampling coordinates (sampling point in the reference image, relative to the
character's bounding box):

- dx_frac: (feature_x_in_render - feature_x_in_reference) / bbox_width.
  Positive means features sit too far RIGHT in the render. (The painter
  sampling further right in the reference moves painted features left on the
  mesh, which fixes a rightward displacement.)
- dy_frac: (feature_y_in_render - feature_y_in_reference) / bbox_height,
  image y growing downward. Positive means features sit too LOW in the render.
- scale_x, scale_y: multiplier applied to sampling coordinates around the
  bbox center. 1.0 = no change. >1.0 compresses painted features toward the
  center (use when features are drawn too far apart / the render looks
  stretched); <1.0 spreads them outward.
- confidence: 0..1, how sure you are about this view's estimate.
- notes: one short phrase naming the worst misaligned feature.

Average over the salient features you can see. Keep |dx_frac|, |dy_frac| <= 0.25
and scales within 0.8..1.25. If a view is too ambiguous, set confidence < 0.35.

Reply with ONLY a JSON object (no markdown, no commentary):
{"front": {"dx_frac": 0.0, "dy_frac": 0.0, "scale_x": 1.0, "scale_y": 1.0,
           "confidence": 0.8, "notes": "..."},
 "back": {...}, "left": {...}, "right": {...},
 "quality": 0-100, "summary": "one sentence"}"""


def _text_from_responses(result):
    text = ""
    for item in result.get("output", []):
        for content in item.get("content", []):
            if content.get("type") == "output_text":
                text += content.get("text", "")
    return text


def _text_from_chat(result):
    choices = result.get("choices") or []
    if not choices:
        return ""
    content = (choices[0].get("message") or {}).get("content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):  # parts: [{type: text, text: ...}]
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return ""


def call_model(sheet, model, effort, base_url, api_key, api_style="chat", order_id="", extra_prompt=""):
    """One vision call. api_style='chat' = OpenAI-compatible /chat/completions
    (what aggregators like Lachuga expose); 'responses' = /responses."""
    prompt = PROMPT
    if extra_prompt and extra_prompt.strip():
        prompt += ("\n\nAdditional request from the user (may be in Russian; "
                   "follow it within the JSON-only format):\n" + extra_prompt.strip())
    buf = io.BytesIO()
    sheet.save(buf, format="JPEG", quality=88)
    data_url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    if order_id:  # some Lachuga cabinets require X-Lachuga-Order from the /me instruction
        headers["X-Lachuga-Order"] = order_id
    if api_style == "responses":
        payload = {
            "model": model,
            "reasoning": {"effort": effort},
            "input": [{"role": "user", "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url": data_url},
            ]}],
        }
        url = base_url.rstrip("/") + "/responses"
        parser = _text_from_responses
    else:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url}},
            ]}],
        }
        url = base_url.rstrip("/") + "/chat/completions"
        parser = _text_from_chat
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=600) as resp:
        result = json.loads(resp.read().decode())
    text = parser(result)
    if not text:
        raise RuntimeError(f"empty model output: {json.dumps(result)[:500]}")
    usage = result.get("usage") or {}
    return json.loads(text[text.index("{"): text.rindex("}") + 1]), usage


def list_models(base_url, api_key, order_id=""):
    """GET {base}/models -> model ids available to this key (free check)."""
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
    if order_id:
        headers["X-Lachuga-Order"] = order_id
    req = urllib.request.Request(base_url.rstrip("/") + "/models",
                                 headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode())
    ids = []
    for row in result.get("data", []) or []:
        mid = row if isinstance(row, str) else (row or {}).get("id")
        if mid and mid not in ids:
            ids.append(mid)
    return ids


def pick_model(requested, available):
    """Choose the vision model to actually call given ids present on the key.

    Exact requested id wins. Otherwise prefer the newest *astra* id, then a
    DeepSeek *flash* (vision) id, then any *vision* id; fall back to the
    requested id and let the API report the error.
    """
    if not available or requested in available:
        return requested

    def version_key(mid):
        return tuple(int(x) for x in re.findall(r"\d+", mid))

    astra = [m for m in available if "astra" in m.lower()]
    if astra:
        return max(astra, key=version_key)
    flash = [m for m in available if "deepseek" in m.lower() and "flash" in m.lower()]
    if flash:
        return max(flash, key=version_key)
    vision = [m for m in available if "vision" in m.lower()]
    if vision:
        return vision[0]
    return requested


def sanitize(raw: dict):
    """Clip/validate one model's raw review -> (corrections, report_entry)."""
    corrections, views_report = {}, {}
    for view in VIEWS:
        v = raw.get(view)
        if not isinstance(v, dict):
            continue
        try:
            conf = float(v.get("confidence", 0))
            dx = float(v.get("dx_frac", 0.0)); dy = float(v.get("dy_frac", 0.0))
            sx = float(v.get("scale_x", 1.0)); sy = float(v.get("scale_y", 1.0))
        except (TypeError, ValueError):
            continue
        if conf < 0.35:
            continue
        corr = {
            "dx_frac": round(min(max(dx, -0.25), 0.25), 4),
            "dy_frac": round(min(max(dy, -0.25), 0.25), 4),
            "scale_x": round(min(max(sx, 0.8), 1.25), 4),
            "scale_y": round(min(max(sy, 0.8), 1.25), 4),
        }
        corrections[view] = corr
        views_report[view] = {**corr, "confidence": round(conf, 3),
                              "notes": str(v.get("notes", ""))[:200]}
    report = {"quality": raw.get("quality"), "summary": str(raw.get("summary", ""))[:300],
              "views": views_report}
    return corrections, report


# ---------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description="AI vision review of multiview-repainted textures.")
    ap.add_argument("paths", nargs="*", help="GLB files (slug must match refs dir)")
    ap.add_argument("--refs-root", default=str(PROJECT / "assets" / "models" / "characters"))
    ap.add_argument("--wish", default="",
                    help="free-text user request appended to the model prompt (any language)")
    ap.add_argument("--out-json", default="astra_corrections.json",
                    help="corrections JSON consumed by paint_multiview.py --corrections")
    ap.add_argument("--report-json", default="astra_report.json")
    ap.add_argument("--sheet-dir", default="astra_sheets")
    ap.add_argument("--model", default=os.environ.get("ASTRA_MODEL", "gpt-6.3-astra"))
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--base-url", default=(os.environ.get("LLM_BASE_URL")
                    or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"),
                    help="OpenAI-compatible base (Lachuga: https://lachuga.shop/api/llm/v1)")
    ap.add_argument("--api-style", default=os.environ.get("LLM_API_STYLE", "chat"),
                    choices=["chat", "responses"],
                    help="chat=/chat/completions (aggregators), responses=/responses")
    ap.add_argument("--auto-pick-model", action="store_true",
                    help="query /models first; if the requested id is not on the key, "
                         "auto-pick the newest astra/flash vision id")
    ap.add_argument("--list-models", action="store_true",
                    help="print model ids available to the key (GET /models), then exit")
    ap.add_argument("--contact-only", action="store_true",
                    help="only render contact sheets (no API call / no key needed)")
    args = ap.parse_args()

    api_key = (os.environ.get("LLM_API_KEY") or os.environ.get("LACHUGA_API_KEY")
               or os.environ.get("OPENAI_API_KEY", ""))
    order_id = os.environ.get("LLM_ORDER_ID") or os.environ.get("LACHUGA_ORDER_ID", "")
    if not args.contact_only and not api_key:
        print("ERROR: no API key in env (LLM_API_KEY / LACHUGA_API_KEY / OPENAI_API_KEY). "
              "In GitHub Actions add the repo secret LACHUGA_API_KEY "
              "(Settings -> Secrets and variables -> Actions); locally export it. "
              "Never paste the key into chat or code.", file=sys.stderr)
        return 2
    if args.list_models:
        try:
            ids = list_models(args.base_url, api_key, order_id)
        except Exception as e:  # noqa: BLE001
            print(f"ERROR listing models from {args.base_url}: {e}", file=sys.stderr)
            return 1
        print(f"Models at {args.base_url}:")
        for mid in ids:
            print(f"  {mid}")
        return 0

    if args.auto_pick_model and not args.contact_only:
        try:
            available = list_models(args.base_url, api_key, order_id)
            chosen = pick_model(args.model, available)
            print(f"model: requested={args.model} available_on_key={available} -> using {chosen}")
            args.model = chosen
        except Exception as e:  # noqa: BLE001
            print(f"WARNING: could not list models ({e}); keeping requested id {args.model}")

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

    sheet_dir = Path(args.sheet_dir)
    sheet_dir.mkdir(parents=True, exist_ok=True)
    all_corrections, report = {}, {}
    total = len(files)
    for idx, f in enumerate(files, 1):
        refs = Path(args.refs_root) / f.stem
        if not (refs / "front.png").exists():
            print(f"- {f.name}: SKIP (no refs {refs})")
            continue
        print(f"[{idx}/{total}] {f.name}: rendering contact sheet...", flush=True)
        sheet = contact_sheet(f, refs)
        sheet_path = sheet_dir / f"{f.stem}_contact.jpg"
        sheet.save(sheet_path, format="JPEG", quality=88)
        print(f"- {f.name}: sheet -> {sheet_path}")
        if args.contact_only:
            continue
        print(f"[{idx}/{total}] {f.name}: asking {args.model} — one API call, "
              f"usually 20-90s (log is alive, not stuck)...", flush=True)
        t0 = time.time()
        try:
            raw, usage = call_model(sheet, args.model, args.effort, args.base_url, api_key,
                                    args.api_style, order_id, args.wish)
            corrections, entry = sanitize(raw)
        except (urllib.error.URLError, urllib.error.HTTPError) as e:
            print(f"- {f.name}: API ERROR {e}")
            return 1
        except Exception as e:  # noqa: BLE001
            print(f"- {f.name}: PARSE ERROR {e}")
            return 1
        if corrections:
            all_corrections[f.stem] = corrections
        report[f.stem] = entry
        elapsed = time.time() - t0
        print(f"[{idx}/{total}] {f.name}: done in {elapsed:.0f}s, "
              f"tokens in={usage.get('prompt_tokens', '?')} out={usage.get('completion_tokens', '?')} "
              f"total={usage.get('total_tokens', '?')}, quality={entry['quality']}", flush=True)
        print(f"  corrections={json.dumps(corrections)}", flush=True)

    if not args.contact_only:
        Path(args.out_json).write_text(json.dumps(all_corrections, indent=2, ensure_ascii=False))
        Path(args.report_json).write_text(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"Wrote {args.out_json} ({len(all_corrections)} models) and {args.report_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
