#!/usr/bin/env python3
"""
Generates production-ready, high-resolution PDF printables for the workshop / machine shop.

Creates:
- cad/tavola_tecnica_master_da_stampare.pdf (Tavola tecnica quotata A3/A4 pronta per stampa)
"""

import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = PROJECT_ROOT / "cad"


def export_pdf():
    # 1. Master Drawing PDF (from PNG / SVG)
    png_path = CAD_DIR / "tavola_tecnica_quotata_completa.png"
    pdf_out = CAD_DIR / "tavola_tecnica_master_da_stampare.pdf"

    if png_path.exists():
        img = mpimg.imread(str(png_path))
        fig, ax = plt.subplots(figsize=(16.54, 11.69), dpi=300)  # ISO A3 Landscape
        ax.imshow(img)
        ax.axis("off")
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
        plt.savefig(str(pdf_out), format="pdf", dpi=300, bbox_inches="tight", pad_inches=0)
        plt.close()
        print(f"[PDF] Printable Master Technical Drawing PDF generated: {pdf_out}")


if __name__ == "__main__":
    export_pdf()
