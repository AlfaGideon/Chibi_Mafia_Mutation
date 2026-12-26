#!/usr/bin/env python3
"""Assemble the GitHub Pages site (_site/) from repo sources. Stdlib only.

- copies site/index.html, styles.css, app.js
- copies mafia-mutations-project/assets/models -> _site/models
- copies key docs -> _site/docs
- scans PNG references and writes _site/data.json for the gallery
Run: python3 site/build_site.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_SRC = ROOT / "site"
OUT = ROOT / "_site"
MODELS_SRC = ROOT / "mafia-mutations-project" / "assets" / "models"
DOCS_SRC = ROOT / "mafia-mutations-project" / "docs"

VIEW_ORDER = ["front", "back", "left", "right"]


def copy_tree(src: Path, dst: Path):
    shutil.copytree(src, dst, dirs_exist_ok=True)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for name in ("index.html", "styles.css", "app.js"):
        shutil.copy2(SITE_SRC / name, OUT / name)

    if MODELS_SRC.exists():
        copy_tree(MODELS_SRC, OUT / "models")

    docs_out = OUT / "docs"
    docs_out.mkdir(exist_ok=True)
    for name in ("MODELS_GODOT_RUST.md", "ROLES_EXPANSION.md"):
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
                    views[view] = f"models/characters/{slug_dir.name}/{view}.png"
                    char_png_total += 1
            if views:
                characters.append({"slug": slug_dir.name, "views": views})

    items = []
    items_dir = OUT / "models" / "items"
    if items_dir.exists():
        for f in sorted(items_dir.glob("*.png")):
            items.append({"name": f.stem, "file": f"models/items/{f.name}"})

    data = {
        "characters_total_png": char_png_total,
        "items_total_png": len(items),
        "characters": characters,
        "items": items,
    }
    (OUT / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Site assembled in {OUT}")
    print(f"Characters: {len(characters)} slugs, {char_png_total} PNG views")
    print(f"Items: {len(items)} PNG")


if __name__ == "__main__":
    main()
