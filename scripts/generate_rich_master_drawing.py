#!/usr/bin/env python3
"""
Rich Master Engineering Drawing Generator (300 DPI PNG & SVG) for Toyota Yaris Mk4.

Produces:
- cad/tavola_tecnica_quotata_completa.png
- cad/tavola_tecnica_quotata_completa.svg

Layout:
- Zone 1 (Left): Dimensioned Front View (1:1) with Datums [A], [B], [C], GD&T frames, TED [145.00], [62.00]
- Zone 2 (Center-Left): Side View (1:1) with Datum [A] face, sectioning and 20.00 h7
- Zone 3 (Center): Complete Exploded Assembly View with Assembly Trajectories & Balloons (1..5)
- Zone 4 (Top-Right): Standard ISO Bill of Materials (BOM) Table
- Zone 5 (Center-Right): Section A-A (2:1) of I-Beam Shank with ANSI31 Hatching
- Zone 6 (Bottom-Right): ISO 7200 Title Block & Workshop Quality Routing Notes
"""

import math
import os
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Ensure UTF-8 stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = PROJECT_ROOT / "cad"


def draw_fcf_box(ax, x, y, symbol, tol, datums, label="", width=None):
    h = 6.0
    w_sym = 8.0
    w_tol = 24.0
    w_dat = len(datums) * 8.0
    w_total = w_sym + w_tol + w_dat if width is None else width

    fcf = patches.Rectangle((x, y), w_total, h, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.0)
    ax.add_patch(fcf)

    ax.plot([x + w_sym, x + w_sym], [y, y + h], color="#111111", lw=1.0)
    ax.plot([x + w_sym + w_tol, x + w_sym + w_tol], [y, y + h], color="#111111", lw=1.0)

    display_sym = symbol
    if symbol in ["⟂", "\u27C2"]:
        display_sym = "⊥"

    ax.text(x + w_sym/2, y + h/2, display_sym, fontsize=8, fontweight="bold", ha="center", va="center")
    ax.text(x + w_sym + w_tol/2, y + h/2, tol, fontsize=7.5, ha="center", va="center")

    curr_d_x = x + w_sym + w_tol
    for i, d in enumerate(datums):
        if i > 0:
            ax.plot([curr_d_x, curr_d_x], [y, y + h], color="#111111", lw=1.0)
        ax.text(curr_d_x + 4.0, y + h/2, d, fontsize=7.5, fontweight="bold", ha="center", va="center")
        curr_d_x += 8.0

    if label:
        ax.text(x, y + h + 2.0, label, fontsize=7, color="#333333")


def draw_datum_symbol(ax, target_x, target_y, symbol_letter, side="top", length=12):
    if side == "top":
        p_triangle = [(target_x - 3, target_y), (target_x + 3, target_y), (target_x, target_y + 4.5)]
        ax.add_patch(patches.Polygon(p_triangle, fill=True, facecolor="#111111", edgecolor="#111111"))
        ax.plot([target_x, target_x], [target_y + 4.5, target_y + length], color="#111111", lw=1.0)
        box = patches.Rectangle((target_x - 4, target_y + length), 8, 6, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.0)
        ax.add_patch(box)
        ax.text(target_x, target_y + length + 3, symbol_letter, fontsize=8, fontweight="bold", ha="center", va="center")
    elif side == "left":
        p_triangle = [(target_x, target_y - 3), (target_x, target_y + 3), (target_x - 4.5, target_y)]
        ax.add_patch(patches.Polygon(p_triangle, fill=True, facecolor="#111111", edgecolor="#111111"))
        ax.plot([target_x - 4.5, target_x - length], [target_y, target_y], color="#111111", lw=1.0)
        box = patches.Rectangle((target_x - length - 8, target_y - 3), 8, 6, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.0)
        ax.add_patch(box)
        ax.text(target_x - length - 4, target_y, symbol_letter, fontsize=8, fontweight="bold", ha="center", va="center")


def draw_balloon(ax, pos, target_x, target_y, balloon_x, balloon_y):
    ax.annotate("", xy=(target_x, target_y), xytext=(balloon_x, balloon_y),
                arrowprops=dict(arrowstyle="->", color="#c2185b", lw=1.2))
    circle = patches.Circle((balloon_x, balloon_y), 4.5, fill=True, facecolor="#ffffff", edgecolor="#c2185b", lw=1.4)
    ax.add_patch(circle)
    ax.text(balloon_x, balloon_y, str(pos), fontsize=8.5, fontweight="bold", color="#c2185b", ha="center", va="center")


def create_master_drawing():
    # Setup A2 format proportions: 594 x 420 mm
    fig, ax = plt.subplots(figsize=(20, 14), dpi=300)
    ax.set_xlim(0, 594)
    ax.set_ylim(0, 420)
    ax.axis("off")

    # 1. Border
    outer = patches.Rectangle((5, 5), 584, 410, fill=False, edgecolor="#111111", lw=1.5)
    inner = patches.Rectangle((20, 10), 564, 400, fill=False, edgecolor="#111111", lw=2.0)
    ax.add_patch(outer)
    ax.add_patch(inner)

    # 2. BOM Table (Top Right: 345, 260 -> width 230)
    bom_x, bom_y = 345.0, 265.0
    ax.text(bom_x, bom_y + 132, "DISTINTA BASE COMPONENTI (ISO 7200 BOM)", fontsize=10, fontweight="bold", color="#0d47a1")

    headers = [("POS", 14), ("DENOMINAZIONE COMPONENTE", 75), ("CODICE", 38), ("Q.TÀ", 15), ("MATERIALE", 52), ("MASSA", 36)]
    curr_x = bom_x
    for title, w in headers:
        hdr_box = patches.Rectangle((curr_x, bom_y + 115), w, 14, fill=True, facecolor="#eceff1", edgecolor="#111111", lw=1.0)
        ax.add_patch(hdr_box)
        ax.text(curr_x + w/2, bom_y + 122, title, fontsize=7.5, fontweight="bold", ha="center", va="center")
        curr_x += w

    bom_rows = [
        ("1", "Corpo Biella (Connecting Rod Body)", "TY-M15A-ROD-001", "1", "42CrMo4 Bonificato", "282.0 g"),
        ("2", "Cappello Biella (Connecting Rod Cap)", "TY-M15A-ROD-002", "1", "42CrMo4 (Cracked)", "102.0 g"),
        ("3", "Viti di Biella M8x1.0 (Cap Bolts)", "TY-M15A-BLT-003", "2", "34CrNiMo6 cl. 12.9 (ARP)", "18.0 g"),
        ("4", "Semibronzine Testa (Bearing Shells)", "TY-M15A-BRG-004", "2", "Trimateriale AlSn20", "24.0 g"),
        ("5", "Boccola Piede Spinotto (Pin Bushing)", "TY-M15A-BSH-005", "1", "Bronzo CuSn8P Sinter.", "14.0 g"),
    ]

    for r_idx, row in enumerate(bom_rows):
        curr_y = bom_y + 115 - (r_idx + 1) * 16.0
        curr_x = bom_x
        for c_idx, (val, w) in enumerate(zip(row, [14, 75, 38, 15, 52, 36])):
            row_box = patches.Rectangle((curr_x, curr_y), w, 16.0, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=0.8)
            ax.add_patch(row_box)
            ax.text(curr_x + w/2, curr_y + 8.0, val, fontsize=7.2, ha="center", va="center")
            curr_x += w

    ax.text(bom_x, bom_y + 15, "MASSA COMPLESSIVA ASSIEME: 440.0 g (± 1.0 g)", fontsize=8.5, fontweight="bold", color="#1b5e20")

    # 3. Title Block & Quality Notes (Bottom Right: 345, 10 -> width 230)
    tb_x, tb_y, tb_w, tb_h = 345.0, 10.0, 230.0, 65.0
    tb = patches.Rectangle((tb_x, tb_y), tb_w, tb_h, fill=True, facecolor="#f8f9fa", edgecolor="#111111", lw=1.5)
    ax.add_patch(tb)
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 45, tb_y + 45], color="#111111", lw=1.0)
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 25, tb_y + 25], color="#111111", lw=1.0)
    ax.plot([tb_x + 120, tb_x + 120], [tb_y + 25, tb_y + tb_h], color="#111111", lw=1.0)
    ax.plot([tb_x + 175, tb_x + 175], [tb_y + 25, tb_y + 45], color="#111111", lw=1.0)

    ax.text(tb_x + 5, tb_y + 56, "PROGETTO MECCANICO ACCADEMICO (ISO GPS)", fontsize=8, color="#555555")
    ax.text(tb_x + 5, tb_y + 48, "TOYOTA YARIS MK4 - BIELLA M15A", fontsize=11, fontweight="bold")
    ax.text(tb_x + 125, tb_y + 56, "DENOMINAZIONE COMPONENTE:", fontsize=7.5, color="#555555")
    ax.text(tb_x + 125, tb_y + 48, "ASSIEME BIELLA & VISTA ESPLOSA", fontsize=8.5, fontweight="bold")

    ax.text(tb_x + 5, tb_y + 36, "MATERIALE: 42CrMo4 Bonificato (290-320 HB)", fontsize=8, fontweight="bold")
    ax.text(tb_x + 5, tb_y + 29, "TRATTAMENTO: Shot Peening (Almen 0.30A, 200%)", fontsize=7.5)
    ax.text(tb_x + 125, tb_y + 36, "SCALA: 1:1 / 2:1 / 4:1", fontsize=8, fontweight="bold")
    ax.text(tb_x + 180, tb_y + 36, "FOGLIO: 1 / 1", fontsize=8)
    ax.text(tb_x + 125, tb_y + 29, "TOLL. GEN.: ISO 2768-mK", fontsize=7.5)
    ax.text(tb_x + 180, tb_y + 29, "STATO: ESECUTIVO", fontsize=7.5, fontweight="bold", color="#1b5e20")

    ax.text(tb_x + 5, tb_y + 14, "PRESCRIZIONI: Barenatura a cappello chiuso (Mt=35.2 Nm) | Cracking Laser | Controllo MT 100%", fontsize=7.2, color="#333333")
    ax.text(tb_x + 5, tb_y + 5, "CODICE DISEGNO: TY-M15A-MASTER-001-REV0", fontsize=8.5, fontweight="bold")

    # =========================================================================
    # 4. ZONE 1: VISTA FRONTALE QUOTATA ASSIEME (Scala 1:1) at (cx=115, cy_be=130)
    # =========================================================================
    cx = 115.0
    cy_be = 130.0
    cy_se = cy_be + 145.0  # 275.0

    ax.text(cx, cy_se + 45, "VISTA FRONTALE ASSIEME (SCALA 1:1)", fontsize=10, fontweight="bold", ha="center")

    # Centerlines
    ax.plot([cx, cx], [cy_be - 55, cy_se + 35], color="#cc0000", linestyle="-.", lw=0.9)
    ax.plot([cx - 50, cx + 50], [cy_be, cy_be], color="#cc0000", linestyle="-.", lw=0.9)
    ax.plot([cx - 30, cx + 30], [cy_se, cy_se], color="#cc0000", linestyle="-.", lw=0.9)

    # Body geometry
    be_upper_arc = patches.Arc((cx, cy_be), 62, 62, angle=0, theta1=0, theta2=180, color="#111111", lw=1.8)
    ax.add_patch(be_upper_arc)
    ax.plot([cx - 38, cx - 38, cx - 25], [cy_be, cy_be + 18, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 38, cx + 25], [cy_be, cy_be + 18, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx - 12.25, cx - 11.5], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([cx + 12.25, cx + 11.5], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)

    # Small End
    se_outer = patches.Circle((cx, cy_se), 16, fill=False, edgecolor="#111111", lw=1.8)
    ax.add_patch(se_outer)
    # Small End Bushing in gold
    se_bushing = patches.Circle((cx, cy_se), 12.5, fill=True, facecolor="#fff9c4", edgecolor="#d4af37", lw=1.4)
    ax.add_patch(se_bushing)
    se_bore = patches.Circle((cx, cy_se), 11.0, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.6)
    ax.add_patch(se_bore)
    # Top balancing boss & oil hole
    ax.plot([cx - 7, cx + 7, cx + 7, cx - 7, cx - 7],
            [cy_se + 15.5, cy_se + 15.5, cy_se + 20.5, cy_se + 20.5, cy_se + 15.5], color="#111111", lw=1.4)

    # Cap geometry
    be_lower_arc = patches.Arc((cx, cy_be), 62, 62, angle=0, theta1=180, theta2=360, color="#111111", lw=1.8)
    ax.add_patch(be_lower_arc)
    ax.plot([cx - 38, cx - 38, cx - 20], [cy_be, cy_be - 26, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 38, cx + 20], [cy_be, cy_be - 26, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([cx - 12, cx + 12, cx + 12, cx - 12, cx - 12],
            [cy_be - 31, cy_be - 31, cy_be - 35.5, cy_be - 35.5, cy_be - 31], color="#111111", lw=1.4)

    # Big End Bearings in silver/cyan
    be_brg_housing = patches.Circle((cx, cy_be), 23.5, fill=True, facecolor="#e0f7fa", edgecolor="#00838f", lw=1.2)
    ax.add_patch(be_brg_housing)
    be_brg_bore = patches.Circle((cx, cy_be), 22.0, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.6)
    ax.add_patch(be_brg_bore)

    # Cracking line
    ax.plot([cx - 42, cx + 42], [cy_be, cy_be], color="#c62828", linestyle="--", lw=1.2)
    ax.text(cx + 44, cy_be, "CRACKING LASER", fontsize=7, color="#c62828", va="center")

    # Bolts in dark grey
    for bx in [cx - 31.0, cx + 31.0]:
        ax.plot([bx, bx], [cy_be - 40, cy_be + 22], color="#cc0000", linestyle="-.", lw=0.7)
        bolt_head = patches.Rectangle((bx - 5.5, cy_be - 34), 11.0, 8.0, fill=True, facecolor="#37474f", edgecolor="#111111", lw=1.2)
        ax.add_patch(bolt_head)
        ax.plot([bx - 3.4, bx - 3.4], [cy_be - 26, cy_be + 16], color="#37474f", lw=1.6)
        ax.plot([bx + 3.4, bx + 3.4], [cy_be - 26, cy_be + 16], color="#37474f", lw=1.6)

    # TED Dimensions
    ted_145 = patches.Rectangle((cx - 75, cy_be + 65), 26, 12, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.2)
    ax.add_patch(ted_145)
    ax.text(cx - 62, cy_be + 71, "145.00", fontsize=8.5, fontweight="bold", ha="center", va="center")
    ax.plot([cx - 48, cx - 48], [cy_be, cy_se], color="#111111", lw=1.0)
    ax.plot([cx - 45, cx - 52], [cy_be, cy_be], color="#111111", lw=0.8)
    ax.plot([cx - 25, cx - 52], [cy_se, cy_se], color="#111111", lw=0.8)

    # GD&T for Bores
    draw_datum_symbol(ax, cx, cy_be - 22, "B", side="top", length=14)
    ax.text(cx - 15, cy_be - 56, "Ø 44.000 H6 (+0.016 / 0)", fontsize=8, fontweight="bold")
    draw_fcf_box(ax, cx - 15, cy_be - 64, "⊥", "Ø 0.008", ["A"], label="Perpendicolarità")
    draw_fcf_box(ax, cx - 15, cy_be - 72, "○", "0.003", [], label="Cilindricità")

    draw_datum_symbol(ax, cx, cy_se + 16, "C", side="top", length=14)
    ax.text(cx + 25, cy_se + 28, "Ø 22.000 H6 (+0.013 / 0)", fontsize=8, fontweight="bold")
    draw_fcf_box(ax, cx + 25, cy_se + 20, "POS", "Ø 0.020", ["A", "B"], label="Posizione (TED 145)")
    draw_fcf_box(ax, cx + 25, cy_se + 12, "//", "0.010", ["A", "B"], label="Parallelismo Assi")

    # Front View Balloons
    draw_balloon(ax, 1, cx - 12.25, cy_be + 70, cx - 45, cy_be + 95)
    draw_balloon(ax, 2, cx - 30, cy_be - 15, cx - 55, cy_be - 25)
    draw_balloon(ax, 3, cx + 31, cy_be - 30, cx + 55, cy_be - 35)
    draw_balloon(ax, 4, cx - 22, cy_be + 5, cx - 50, cy_be + 25)
    draw_balloon(ax, 5, cx + 12.5, cy_se, cx + 45, cy_se + 25)

    # =========================================================================
    # 5. ZONE 2: VISTA LATERALE SEZIONATA (Scala 1:1) at (sx=45, cy_be=130)
    # =========================================================================
    sx = 45.0
    ax.text(sx, cy_se + 45, "VISTA LATERALE (1:1)", fontsize=10, fontweight="bold", ha="center")
    ax.plot([sx, sx], [cy_be - 55, cy_se + 35], color="#cc0000", linestyle="-.", lw=0.9)

    # Big End & Small End
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_be - 31, cy_be - 31, cy_be + 31, cy_be + 31, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_se - 16, cy_se - 16, cy_se + 16, cy_se + 16, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx - 6.75, sx - 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx + 6.75, sx + 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx - 1.6, sx - 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx + 1.6, sx + 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)

    # Datum [A] on lateral face
    draw_datum_symbol(ax, sx + 10, cy_be, "A", side="top", length=14)
    draw_fcf_box(ax, sx + 16, cy_be + 11, "⏥", "0.005", [], label="Planarità")

    ax.annotate("20.00 h7 (0/-0.021)", xy=(sx, cy_se + 16), xytext=(sx, cy_se + 28),
                fontsize=7.5, ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=0.9))

    # =========================================================================
    # 6. ZONE 3: VISTA ESPLOSA COMPLETA (EXPLODED VIEW) at (ex=235, ey_be=130)
    # =========================================================================
    ex = 235.0
    ey_be = 130.0
    ey_se = ey_be + 145.0  # 275.0

    ax.text(ex, ey_se + 45, "VISTA ESPLOSA DI MONTAGGIO (EXPLODED)", fontsize=10, fontweight="bold", color="#d81b60", ha="center")

    # Assembly trajectory guidelines (blue dashdot)
    ax.plot([ex, ex], [ey_be - 115, ey_se + 60], color="#1565c0", linestyle="-.", lw=1.0)
    ax.plot([ex - 31, ex - 31], [ey_be - 115, ey_be + 20], color="#1565c0", linestyle="-.", lw=0.9)
    ax.plot([ex + 31, ex + 31], [ey_be - 115, ey_be + 20], color="#1565c0", linestyle="-.", lw=0.9)

    # Pos 1: Body (Stay at base)
    be_upper_e = patches.Arc((ex, ey_be), 62, 62, angle=0, theta1=0, theta2=180, color="#111111", lw=1.8)
    ax.add_patch(be_upper_e)
    ax.plot([ex - 38, ex - 38, ex - 25], [ey_be, ey_be + 18, ey_be + 32], color="#111111", lw=1.8)
    ax.plot([ex + 38, ex + 38, ex + 25], [ey_be, ey_be + 18, ey_be + 32], color="#111111", lw=1.8)
    ax.plot([ex - 12.25, ex - 11.5], [ey_be + 32, ey_se - 16], color="#111111", lw=1.8)
    ax.plot([ex + 12.25, ex + 11.5], [ey_be + 32, ey_se - 16], color="#111111", lw=1.8)
    ax.add_patch(patches.Circle((ex, ey_se), 16, fill=False, edgecolor="#111111", lw=1.8))
    ax.add_patch(patches.Circle((ex, ey_se), 12.5, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.2))

    # Pos 2: Cap shifted DOWN by -48 mm
    ey_cap = ey_be - 48.0
    be_cap_e = patches.Arc((ex, ey_cap), 62, 62, angle=0, theta1=180, theta2=360, color="#111111", lw=1.8)
    ax.add_patch(be_cap_e)
    ax.plot([ex - 38, ex - 38, ex - 20], [ey_cap, ey_cap - 26, ey_cap - 31], color="#111111", lw=1.8)
    ax.plot([ex + 38, ex + 38, ex + 20], [ey_cap, ey_cap - 26, ey_cap - 31], color="#111111", lw=1.8)
    ax.plot([ex - 12, ex + 12, ex + 12, ex - 12, ex - 12],
            [ey_cap - 31, ey_cap - 31, ey_cap - 35.5, ey_cap - 35.5, ey_cap - 31], color="#111111", lw=1.4)

    # Pos 3: Bolts shifted DOWN by -90 mm
    ey_bolt = ey_be - 90.0
    for bx in [ex - 31.0, ex + 31.0]:
        bolt_h = patches.Rectangle((bx - 5.5, ey_bolt - 34), 11.0, 8.0, fill=True, facecolor="#37474f", edgecolor="#111111", lw=1.2)
        ax.add_patch(bolt_h)
        ax.plot([bx - 3.4, bx - 3.4], [ey_bolt - 26, ey_bolt + 16], color="#37474f", lw=1.6)
        ax.plot([bx + 3.4, bx + 3.4], [ey_bolt - 26, ey_bolt + 16], color="#37474f", lw=1.6)

    # Pos 4: Bearing Shells (Upper at ey_be - 8, Lower at ey_be - 24)
    ax.add_patch(patches.Arc((ex, ey_be - 8), 47, 47, angle=0, theta1=2, theta2=178, color="#00838f", lw=2.0))
    ax.add_patch(patches.Arc((ex, ey_be - 8), 44, 44, angle=0, theta1=2, theta2=178, color="#00838f", lw=2.0))
    ax.add_patch(patches.Arc((ex, ey_be - 24), 47, 47, angle=0, theta1=182, theta2=358, color="#00838f", lw=2.0))
    ax.add_patch(patches.Arc((ex, ey_be - 24), 44, 44, angle=0, theta1=182, theta2=358, color="#00838f", lw=2.0))

    # Pos 5: Bushing shifted UP by +32 mm
    ey_bsh = ey_se + 32.0
    ax.add_patch(patches.Circle((ex, ey_bsh), 12.5, fill=True, facecolor="#fff9c4", edgecolor="#d4af37", lw=1.5))
    ax.add_patch(patches.Circle((ex, ey_bsh), 11.0, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.5))

    # Exploded Balloons
    draw_balloon(ax, 1, ex - 12.25, ey_be + 70, ex - 45, ey_be + 95)
    draw_balloon(ax, 2, ex - 35, ey_cap - 10, ex - 60, ey_cap - 10)
    draw_balloon(ax, 3, ex + 31, ey_bolt - 30, ex + 55, ey_bolt - 30)
    draw_balloon(ax, 4, ex + 23.5, ey_be - 16, ex + 55, ey_be - 16)
    draw_balloon(ax, 5, ex + 12.5, ey_bsh, ex + 45, ey_bsh + 10)

    # =========================================================================
    # 7. ZONE 5: SEZIONE A-A FUSTO (Scala 2:1) at (sec_cx=450, sec_cy=185)
    # =========================================================================
    sec_cx, sec_cy = 450.0, 185.0
    sec_H = 24.5 * 2.0  # 49.0 mm
    sec_B = 13.5 * 2.0  # 27.0 mm
    sec_s = 3.2 * 2.0   # 6.4 mm
    sec_t = 4.0 * 2.0   # 8.0 mm

    ax.text(sec_cx, sec_cy + sec_H/2 + 18, "SEZIONE A-A FUSTO (SCALA 2:1)", fontsize=10, fontweight="bold", ha="center")
    ax.plot([sec_cx - sec_B/2 - 12, sec_cx + sec_B/2 + 12], [sec_cy, sec_cy], color="#cc0000", linestyle="-.", lw=0.8)
    ax.plot([sec_cx, sec_cx], [sec_cy - sec_H/2 - 12, sec_cy + sec_H/2 + 12], color="#cc0000", linestyle="-.", lw=0.8)

    ib_x = [-sec_B/2, sec_B/2, sec_B/2, sec_s/2, sec_s/2, sec_B/2, sec_B/2,
            -sec_B/2, -sec_B/2, -sec_s/2, -sec_s/2, -sec_B/2, -sec_B/2]
    ib_y = [sec_H/2, sec_H/2, sec_H/2 - sec_t, sec_H/2 - sec_t, -sec_H/2 + sec_t, -sec_H/2 + sec_t, -sec_H/2,
            -sec_H/2, -sec_H/2 + sec_t, -sec_H/2 + sec_t, sec_H/2 - sec_t, sec_H/2 - sec_t, sec_H/2]

    i_poly = patches.Polygon(np.column_stack([np.array(ib_x) + sec_cx, np.array(ib_y) + sec_cy]),
                             fill=True, facecolor="#e1f5fe", edgecolor="#111111", hatch="//", lw=1.5)
    ax.add_patch(i_poly)

    ax.annotate("H = 24.5 ±0.1", xy=(sec_cx - sec_B/2 - 2, sec_cy), xytext=(sec_cx - sec_B/2 - 28, sec_cy),
                ha="center", va="center", fontsize=8, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=0.9))
    ax.annotate("B = 13.5 ±0.1", xy=(sec_cx, sec_cy + sec_H/2 + 2), xytext=(sec_cx, sec_cy + sec_H/2 + 8),
                ha="center", va="center", fontsize=8, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=0.9))
    ax.annotate("s = 3.2 ±0.1", xy=(sec_cx + sec_s/4, sec_cy), xytext=(sec_cx + sec_B/2 + 22, sec_cy + 8),
                ha="left", va="center", fontsize=7.5,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))
    ax.annotate("t = 4.0 ±0.1", xy=(sec_cx + sec_B/4, sec_cy + sec_H/2 - sec_t/2), xytext=(sec_cx + sec_B/2 + 22, sec_cy + sec_H/2 - sec_t/2),
                ha="left", va="center", fontsize=7.5,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))

    # =========================================================================
    # 8. DETTAGLI B & C (SCALA 4:1)
    # =========================================================================
    # Dettaglio B
    det_b_box = patches.Rectangle((345, 105), 110, 30, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=0.8)
    ax.add_patch(det_b_box)
    ax.text(350, 130, "DETTAGLIO B: CONDOTTO OLIO (4:1)", fontsize=8, fontweight="bold", color="#0d47a1")
    ax.text(350, 118, "• Svasatura 90° + Foro Ø 3.0 mm\n• Piantaggio boccola CuSn8P p6/H7", fontsize=7, color="#222222")

    # Dettaglio C
    det_c_box = patches.Rectangle((465, 105), 110, 30, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=0.8)
    ax.add_patch(det_c_box)
    ax.text(470, 130, "DETTAGLIO C: SERRAGGIO VITI (4:1)", fontsize=8, fontweight="bold", color="#0d47a1")
    ax.text(470, 118, "• 2x M8x1.0 cl. 12.9 (Mt = 35.2 Nm)\n• Gambo scaricato Ø 6.8 mm", fontsize=7, color="#222222")

    # Save
    png_out = CAD_DIR / "tavola_tecnica_quotata_completa.png"
    svg_out = CAD_DIR / "tavola_tecnica_quotata_completa.svg"

    plt.savefig(png_out, bbox_inches="tight", dpi=300)
    plt.savefig(svg_out, bbox_inches="tight")
    plt.close()
    print(f"[MASTER DRAWING] Master PNG (300 DPI) saved: {png_out}")
    print(f"[MASTER DRAWING] Master SVG saved: {svg_out}")


if __name__ == "__main__":
    create_master_drawing()
