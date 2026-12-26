#!/usr/bin/env python3
"""Assemble the GitHub Pages site (_site/) from repo sources. Stdlib only.

- copies site/index.html, styles.css, app.js
- copies mafia-mutations-project/assets/models -> _site/models (reference PNGs)
- copies mafia-mutations-project/assets/models3d/raw/*.glb -> _site/models3d
- copies key docs -> _site/docs
- scans PNG references and writes _site/data.json for the gallery
Run: python3 site/build_site.py
"""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_SRC = ROOT / "site"
OUT = ROOT / "_site"
MODELS_SRC = ROOT / "mafia-mutations-project" / "assets" / "models"
MODELS3D_RAW = ROOT / "mafia-mutations-project" / "assets" / "models3d" / "raw"
MODELS3D_RIGGED = ROOT / "mafia-mutations-project" / "assets" / "models3d" / "rigged"
DOCS_SRC = ROOT / "mafia-mutations-project" / "docs"

VIEW_ORDER = ["front", "back", "left", "right"]


def vurl(rel: str, path: Path) -> str:
    """URL with a content-hash query: changed files get a new URL, so phone
    browsers can never serve a stale cached GLB/PNG after a redeploy."""
    digest = hashlib.md5(path.read_bytes()).hexdigest()[:10]
    return f"{rel}?v={digest}"


def copy_tree(src: Path, dst: Path):
    shutil.copytree(src, dst, dirs_exist_ok=True)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for name in ("index.html", "styles.css", "app.js", "astra.html", "astra.js", "astra.css"):
        shutil.copy2(SITE_SRC / name, OUT / name)

    if MODELS_SRC.exists():
        copy_tree(MODELS_SRC, OUT / "models")

    # Generated GLB models (flip-card back side, <model-viewer>).
    # Prefer rigged copies: same geometry/texture + skeleton + idle/wave/walk
    # animation clips, so the viewer can play a living idle on the card.
    models3d_src = MODELS3D_RIGGED if list(MODELS3D_RIGGED.glob("*.glb")) else MODELS3D_RAW
    models3d_out = OUT / "models3d"
    models3d_out.mkdir(parents=True, exist_ok=True)
    glb_by_name = {}
    if models3d_src.exists():
        for f in sorted(models3d_src.glob("*.glb")):
            shutil.copy2(f, models3d_out / f.name)
            glb_by_name[f.stem] = vurl(f"models3d/{f.name}", f)

    docs_out = OUT / "docs"
    docs_out.mkdir(exist_ok=True)
    for name in ("MODELS_GODOT_RUST.md", "ROLES_EXPANSION.md", "ANTIGRAVITY_LACHUGA_RU.md", "MOBILE_AGENT_RU.md"):
        src = DOCS_SRC / name
        if src.exists():
            shutil.copy2(src, docs_out / name)

    characters = []
    char_png_total = 0
    chars_dir = OUT / "models" / "characters"
    if chars_dir.exists():
        for slug_dir in sorted(p for p in chars_dir.iterdir() if p.is_dir()):
            views = {}
            for view in VIEW_ORDER:
                f = slug_dir / f"{view}.png"
                if f.exists():
                    views[view] = vurl(f"models/characters/{slug_dir.name}/{view}.png", f)
                    char_png_total += 1
            if views:
                entry = {"slug": slug_dir.name, "views": views}
                if slug_dir.name in glb_by_name:
                    entry["model"] = glb_by_name[slug_dir.name]
                characters.append(entry)

    items = []
    items_dir = OUT / "models" / "items"
    if items_dir.exists():
        for f in sorted(items_dir.glob("*.png")):
            entry = {"name": f.stem, "file": vurl(f"models/items/{f.name}", f)}
            if f.stem in glb_by_name:
                entry["model"] = glb_by_name[f.stem]
            items.append(entry)

    data = {
        "characters_total_png": char_png_total,
        "items_total_png": len(items),
        "models_total": len(glb_by_name),
        "characters": characters,
        "items": items,
    }
    (OUT / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Site assembled in {OUT}")
    print(f"Characters: {len(characters)} slugs, {char_png_total} PNG views")
    print(f"Items: {len(items)} PNG")
    print(f"GLB models: {len(glb_by_name)}")


if __name__ == "__main__":
    main()
