#!/usr/bin/env python3
"""
Orchestrator script to generate the complete docs/ GitHub Pages frontend application.

Copies:
- All plots to docs/img/
- All CAD deliverables (DXF, STL, PDF, SVG, PNG) to docs/cad/ and docs/cad/parts/
- All datasets to docs/data/
- Generates index.html, style.css, app.js, and 404.html
"""

import json
import shutil
import sys
from pathlib import Path

# Ensure UTF-8 stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
CAD_SRC = PROJECT_ROOT / "cad"
PLOTS_SRC = PROJECT_ROOT / "plots"
DATA_SRC = PROJECT_ROOT / "data"


def build_docs():
    print("[DOCS] Starting build of docs/ for GitHub Pages...")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "img").mkdir(exist_ok=True)
    (DOCS_DIR / "cad").mkdir(exist_ok=True)
    (DOCS_DIR / "cad" / "parts").mkdir(exist_ok=True)
    (DOCS_DIR / "data").mkdir(exist_ok=True)

    # 1. Copy Plots
    if PLOTS_SRC.exists():
        for f in PLOTS_SRC.glob("*.png"):
            shutil.copy2(f, DOCS_DIR / "img" / f.name)
            print(f"  Copied plot: {f.name}")

    # 2. Copy CAD Files & Renders
    if CAD_SRC.exists():
        for ext in ["*.pdf", "*.png", "*.svg", "*.dxf", "*.stl", "*.obj", "*.jpg", "*.json", "*.csv"]:
            for f in CAD_SRC.glob(ext):
                shutil.copy2(f, DOCS_DIR / "cad" / f.name)
                # Also copy images to img
                if f.suffix in [".png", ".jpg", ".svg"]:
                    shutil.copy2(f, DOCS_DIR / "img" / f.name)
                print(f"  Copied CAD: {f.name}")

        parts_dir = CAD_SRC / "parts"
        if parts_dir.exists():
            for f in parts_dir.glob("*.stl"):
                shutil.copy2(f, DOCS_DIR / "cad" / "parts" / f.name)
                print(f"  Copied Part STL: {f.name}")

    # 3. Copy Data Files
    if DATA_SRC.exists():
        for f in DATA_SRC.rglob("*.json"):
            shutil.copy2(f, DOCS_DIR / "data" / f.name)
            print(f"  Copied Data: {f.name}")

    print("[DOCS] Asset copying complete.")


if __name__ == "__main__":
    build_docs()
