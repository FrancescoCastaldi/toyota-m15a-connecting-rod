#!/usr/bin/env python3
"""
Technical Drawing Generator conforming to ISO GPS standards (ISO 128, ISO 129, ISO 1101, ISO 5459).

Embeds:
- Datums [A], [B], [C]
- ISO 1101 Feature Control Frames (Parallelism, Perpendicularity, Position, Cylindricity, Planarity)
- Boxed Theoretically Exact Dimensions (TED [145.00], [62.00])
- ISO 1302 Surface Roughness symbols
- Front view, Side view, Section A-A (2:1 scale), Detail view
- Title block ISO 7200 and manufacturing routing instructions
"""

import os
import sys
from pathlib import Path

# Ensure UTF-8 stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = PROJECT_ROOT / "cad"


def draw_fcf_box(ax, x, y, symbol, tol, datums, label="", width=None):
    """Draws an ISO 1101 Feature Control Frame (Riquadro di Tolleranza Geometrica)."""
    h = 6.0
    w_sym = 8.0
    w_tol = 24.0
    w_dat = len(datums) * 8.0
    w_total = w_sym + w_tol + w_dat if width is None else width

    # Outer frame
    fcf = patches.Rectangle((x, y), w_total, h, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.0)
    ax.add_patch(fcf)

    # Dividers
    ax.plot([x + w_sym, x + w_sym], [y, y + h], color="#111111", lw=1.0)
    ax.plot([x + w_sym + w_tol, x + w_sym + w_tol], [y, y + h], color="#111111", lw=1.0)

    # Symbols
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
    """Draws an ISO 5459 Datum Feature Symbol ([A], [B], [C]) with filled triangle."""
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


def draw_roughness_symbol(ax, x, y, ra_value):
    """Draws an ISO 1302 surface roughness check symbol."""
    pts = [(x, y), (x + 3, y - 6), (x + 7, y + 3)]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#111111", lw=1.0)
    ax.plot([x + 7, x + 18], [y + 3, y + 3], color="#111111", lw=1.0)
    ax.text(x + 8, y + 5.5, f"Ra {ra_value}", fontsize=6.5, color="#111111")


def create_complete_iso_gps_drawing():
    # Setup A3 Sheet (420 x 297 mm)
    fig, ax = plt.subplots(figsize=(17, 12), dpi=300)
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 297)
    ax.axis("off")

    # 1. Outer Border and Drawing Margin (ISO 5457)
    outer_border = patches.Rectangle((5, 5), 410, 287, fill=False, edgecolor="#111111", lw=1.5)
    inner_border = patches.Rectangle((20, 10), 390, 277, fill=False, edgecolor="#111111", lw=2.0)
    ax.add_patch(outer_border)
    ax.add_patch(inner_border)

    # Grid references
    for i, char in enumerate(["F", "E", "D", "C", "B", "A"]):
        y_pos = 10 + i * (277 / 6) + (277 / 12)
        ax.text(12, y_pos, char, fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")
        ax.text(415, y_pos, char, fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")

    for i in range(8):
        x_pos = 20 + i * (390 / 8) + (390 / 16)
        ax.text(x_pos, 7, str(i + 1), fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")
        ax.text(x_pos, 291, str(i + 1), fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")

    # 2. ISO 7200 TITLE BLOCK at (225, 10)
    tb_x, tb_y, tb_w, tb_h = 225, 10, 185, 55
    cartiglio = patches.Rectangle((tb_x, tb_y), tb_w, tb_h, fill=True, facecolor="#f8f9fa", edgecolor="#111111", lw=1.5)
    ax.add_patch(cartiglio)
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 35, tb_y + 35], color="#111111", lw=1.0)
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 20, tb_y + 20], color="#111111", lw=1.0)
    ax.plot([tb_x + 95, tb_x + 95], [tb_y + 20, tb_y + tb_h], color="#111111", lw=1.0)
    ax.plot([tb_x + 140, tb_x + 140], [tb_y + 20, tb_y + 35], color="#111111", lw=1.0)

    ax.text(tb_x + 5, tb_y + 47, "PROGETTO MECCANICO ACCADEMICO (ISO GPS)", fontsize=8, color="#555555")
    ax.text(tb_x + 5, tb_y + 39, "TOYOTA YARIS MK4 - BIELLA M15A", fontsize=11, fontweight="bold")
    ax.text(tb_x + 100, tb_y + 47, "DENOMINAZIONE COMPONENTE:", fontsize=7.5, color="#555555")
    ax.text(tb_x + 100, tb_y + 39, "BIELLA FORGIATA (CONNECTING ROD)", fontsize=8.5, fontweight="bold")

    ax.text(tb_x + 5, tb_y + 28, "MATERIALE: 42CrMo4 Bonificato (290-320 HB)", fontsize=8, fontweight="bold")
    ax.text(tb_x + 5, tb_y + 23, "TRATTAMENTO: Shot Peening (Almen 0.30A, cop. 200%)", fontsize=7.5)
    ax.text(tb_x + 100, tb_y + 28, "SCALA: 1:1 / 2:1", fontsize=8, fontweight="bold")
    ax.text(tb_x + 145, tb_y + 28, "FOGLIO: 1 / 1", fontsize=8)
    ax.text(tb_x + 100, tb_y + 23, "TOLL. GEN.: ISO 2768-mK", fontsize=7.5)
    ax.text(tb_x + 145, tb_y + 23, "STATO: ESECUTIVO", fontsize=7.5, fontweight="bold", color="#006600")

    ax.text(tb_x + 5, tb_y + 12, "NORMATIVE APPLICATE: ISO 128, ISO 129, ISO 1101, ISO 5459, ISO 1302", fontsize=7.5, color="#333333")
    ax.text(tb_x + 5, tb_y + 5, "CODICE DISEGNO: TY-M15A-ROD-001-REV0", fontsize=8, fontweight="bold")

    # =========================================================================
    # 3. VISTA FRONTALE (FRONT VIEW) Scale 1:1 at (cx=120, cy_be=72) -> L = 145 mm
    # =========================================================================
    cx = 120.0
    cy_be = 72.0
    cy_se = cy_be + 145.0  # 217.0

    # Centerlines
    ax.plot([cx, cx], [cy_be - 45, cy_se + 32], color="#cc0000", linestyle="-.", lw=0.9)
    ax.plot([cx - 48, cx + 48], [cy_be, cy_be], color="#cc0000", linestyle="-.", lw=0.9)
    ax.plot([cx - 28, cx + 28], [cy_se, cy_se], color="#cc0000", linestyle="-.", lw=0.9)

    # Big End Eye: Bore Ø 44.0 mm H6 (Radius 22 mm), Housing Ø 47 mm (Radius 23.5), Outer Ø 62 mm (Radius 31 mm)
    be_outer_arc = patches.Arc((cx, cy_be), 62, 62, angle=0, theta1=180, theta2=360, color="#111111", lw=1.8)
    ax.add_patch(be_outer_arc)
    be_bore = patches.Circle((cx, cy_be), 22, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.8)
    ax.add_patch(be_bore)

    # Splitting plane line
    ax.plot([cx - 40, cx + 40], [cy_be, cy_be], color="#cc0000", linestyle="--", lw=1.1)
    ax.text(cx + 42, cy_be, "PIANO DI FRATTURA (CRACKING)", fontsize=7, color="#cc0000", va="center")

    # Bolt bosses & ears
    ax.plot([cx - 38, cx - 38, cx - 25], [cy_be - 26, cy_be + 18, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 38, cx + 25], [cy_be - 26, cy_be + 18, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx - 38, cx - 20], [cy_be - 26, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 20], [cy_be - 26, cy_be - 31], color="#111111", lw=1.8)

    # Lower balancing boss on cap
    ax.plot([cx - 12, cx + 12, cx + 12, cx - 12, cx - 12],
            [cy_be - 31, cy_be - 31, cy_be - 35.5, cy_be - 35.5, cy_be - 31], color="#111111", lw=1.5)
    ax.text(cx, cy_be - 38, "Risalto equilibratura inferiore", fontsize=6.5, ha="center", color="#555555")

    # Bolt axes and threads at x = cx +/- 31 mm
    for bx in [cx - 31.0, cx + 31.0]:
        ax.plot([bx, bx], [cy_be - 38, cy_be + 22], color="#cc0000", linestyle="-.", lw=0.7)
        ax.plot([bx - 4, bx - 4], [cy_be - 22, cy_be + 16], color="#111111", lw=1.1)
        ax.plot([bx + 4, bx + 4], [cy_be - 22, cy_be + 16], color="#111111", lw=1.1)

    # Small End Eye: Bore Ø 22.0 mm H6 (Radius 11), Outer Ø 32.0 mm (Radius 16)
    se_outer = patches.Circle((cx, cy_se), 16, fill=False, edgecolor="#111111", lw=1.8)
    se_bore = patches.Circle((cx, cy_se), 11, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.8)
    ax.add_patch(se_outer)
    ax.add_patch(se_bore)

    # Top balancing boss & oil hole
    ax.plot([cx - 7, cx + 7, cx + 7, cx - 7, cx - 7],
            [cy_se + 15.5, cy_se + 15.5, cy_se + 20.5, cy_se + 20.5, cy_se + 15.5], color="#111111", lw=1.5)
    # Oil hole on top
    ax.plot([cx - 1.5, cx + 1.5], [cy_se + 11, cy_se + 11], color="#111111", lw=1.0)
    ax.plot([cx - 1.5, cx - 1.5], [cy_se + 11, cy_se + 20.5], color="#111111", lw=1.0)
    ax.plot([cx + 1.5, cx + 1.5], [cy_se + 11, cy_se + 20.5], color="#111111", lw=1.0)
    ax.text(cx, cy_se + 23, "Ø 3.0 Foro Olio + Risalto Equilibratura", fontsize=6.5, ha="center", color="#555555")

    # Shank Body Profile
    ax.plot([cx - 12.25, cx - 11.5], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([cx + 12.25, cx + 11.5], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)
    # I-Beam inner cavity
    ax.plot([cx - 8.25, cx - 7.5], [cy_be + 36, cy_se - 20], color="#555555", lw=1.0)
    ax.plot([cx + 8.25, cx + 7.5], [cy_be + 36, cy_se - 20], color="#555555", lw=1.0)
    ax.plot([cx - 8.25, cx + 8.25], [cy_be + 36, cy_be + 36], color="#555555", lw=1.0)
    ax.plot([cx - 7.5, cx + 7.5], [cy_se - 20, cy_se - 20], color="#555555", lw=1.0)

    # Section Line A-A
    y_sec = cy_be + 72.5
    ax.plot([cx - 30, cx + 30], [y_sec, y_sec], color="#008800", lw=1.5, linestyle="--")
    ax.annotate("A", xy=(cx - 30, y_sec), xytext=(cx - 38, y_sec - 2), fontsize=11, fontweight="bold", color="#008800",
                arrowprops=dict(arrowstyle="->", color="#008800", lw=1.5))
    ax.annotate("A", xy=(cx + 30, y_sec), xytext=(cx + 34, y_sec - 2), fontsize=11, fontweight="bold", color="#008800",
                arrowprops=dict(arrowstyle="->", color="#008800", lw=1.5))

    # =========================================================================
    # 4. VISTA LATERALE (SIDE VIEW) Scale 1:1 at sx = 48.0 mm
    # =========================================================================
    sx = 48.0
    ax.plot([sx, sx], [cy_be - 45, cy_se + 32], color="#cc0000", linestyle="-.", lw=0.9)

    # Big End Eye width B_be = 20.00 mm (h7)
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_be - 31, cy_be - 31, cy_be + 31, cy_be + 31, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([sx - 10, sx + 10], [cy_be - 22, cy_be - 22], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx - 10, sx + 10], [cy_be + 22, cy_be + 22], color="#777777", linestyle=":", lw=1.0)

    # DATUM [A] applied on side face of big end
    draw_datum_symbol(ax, sx + 10, cy_be, "A", side="top", length=14)
    # Planarity FCF on Datum A
    draw_fcf_box(ax, sx + 16, cy_be + 11, "⏥", "0.005", [], label="Planarità")

    # Small End Eye width B_se = 20.00 mm (h7)
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_se - 16, cy_se - 16, cy_se + 16, cy_se + 16, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx - 10, sx + 10], [cy_se - 11, cy_se - 11], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx - 10, sx + 10], [cy_se + 11, cy_se + 11], color="#777777", linestyle=":", lw=1.0)

    # Shank Flanges in side view (width B = 13.5 mm -> +/- 6.75)
    ax.plot([sx - 6.75, sx - 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx + 6.75, sx + 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    # Shank Web in side view (s = 3.2 mm -> +/- 1.6)
    ax.plot([sx - 1.6, sx - 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx + 1.6, sx + 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)

    # =========================================================================
    # 5. SEZIONE A-A (SECTION A-A) Scale 2:1 at (sec_cx=295, sec_cy=205)
    # =========================================================================
    sec_cx, sec_cy = 295.0, 205.0
    sec_H = 24.5 * 2.0  # 49.0 mm
    sec_B = 13.5 * 2.0  # 27.0 mm
    sec_s = 3.2 * 2.0   # 6.4 mm
    sec_t = 4.0 * 2.0   # 8.0 mm

    ax.text(sec_cx, sec_cy + sec_H/2 + 18, "SEZIONE A-A (SCALA 2:1)", fontsize=10, fontweight="bold", ha="center")
    ax.plot([sec_cx - sec_B/2 - 10, sec_cx + sec_B/2 + 10], [sec_cy, sec_cy], color="#cc0000", linestyle="-.", lw=0.8)
    ax.plot([sec_cx, sec_cx], [sec_cy - sec_H/2 - 10, sec_cy + sec_H/2 + 10], color="#cc0000", linestyle="-.", lw=0.8)

    ib_x = [-sec_B/2, sec_B/2, sec_B/2, sec_s/2, sec_s/2, sec_B/2, sec_B/2,
            -sec_B/2, -sec_B/2, -sec_s/2, -sec_s/2, -sec_B/2, -sec_B/2]
    ib_y = [sec_H/2, sec_H/2, sec_H/2 - sec_t, sec_H/2 - sec_t, -sec_H/2 + sec_t, -sec_H/2 + sec_t, -sec_H/2,
            -sec_H/2, -sec_H/2 + sec_t, -sec_H/2 + sec_t, sec_H/2 - sec_t, sec_H/2 - sec_t, sec_H/2]

    i_poly = patches.Polygon(np.column_stack([np.array(ib_x) + sec_cx, np.array(ib_y) + sec_cy]),
                             fill=True, facecolor="#e1f5fe", edgecolor="#111111", hatch="//", lw=1.5)
    ax.add_patch(i_poly)

    # Section A-A Dimensions
    ax.annotate("H = 24.5 ±0.1", xy=(sec_cx - sec_B/2 - 2, sec_cy), xytext=(sec_cx - sec_B/2 - 28, sec_cy),
                ha="center", va="center", fontsize=8.5, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))
    ax.plot([sec_cx - sec_B/2 - 4, sec_cx - sec_B/2 - 4], [sec_cy - sec_H/2, sec_cy + sec_H/2], color="#111111", lw=0.8)

    ax.annotate("B = 13.5 ±0.1", xy=(sec_cx, sec_cy + sec_H/2 + 2), xytext=(sec_cx, sec_cy + sec_H/2 + 8),
                ha="center", va="center", fontsize=8.5, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))

    ax.annotate("s = 3.2 ±0.1", xy=(sec_cx + sec_s/4, sec_cy), xytext=(sec_cx + sec_B/2 + 22, sec_cy + 10),
                ha="left", va="center", fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))

    ax.annotate("t = 4.0 ±0.1", xy=(sec_cx + sec_B/4, sec_cy + sec_H/2 - sec_t/2), xytext=(sec_cx + sec_B/2 + 22, sec_cy + sec_H/2 - sec_t/2),
                ha="left", va="center", fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))

    draw_roughness_symbol(ax, sec_cx + sec_B/2 + 8, sec_cy - 15, "1.6")

    # =========================================================================
    # 6. ISO GPS GD&T CONTROL FRAMES & BOXED DIMENSIONS (TED)
    # =========================================================================
    # Boxed TED Dimension for Center-to-center L = 145.00
    ted_box = patches.Rectangle((cx - 72, cy_be + 66), 26, 12, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.2)
    ax.add_patch(ted_box)
    ax.text(cx - 59, cy_be + 72, "145.00", fontsize=9, fontweight="bold", ha="center", va="center")
    ax.plot([cx - 48, cx - 48], [cy_be, cy_se], color="#111111", lw=1.0)
    ax.plot([cx - 45, cx - 52], [cy_be, cy_be], color="#111111", lw=0.8)
    ax.plot([cx - 25, cx - 52], [cy_se, cy_se], color="#111111", lw=0.8)

    # Boxed TED Dimension for Bolt Center Distance = 62.00
    ted_bolt = patches.Rectangle((cx + 18, cy_be - 46), 22, 10, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.2)
    ax.add_patch(ted_bolt)
    ax.text(cx + 29, cy_be - 41, "62.00", fontsize=8.5, fontweight="bold", ha="center", va="center")

    # DATUM [B] on Big End Bore Axis
    draw_datum_symbol(ax, cx, cy_be - 22, "B", side="top", length=14)
    # FCF for Big End Bore Ø 44.000 H6
    ax.text(cx - 15, cy_be - 56, "Ø 44.000 H6 (+0.016 / 0)", fontsize=8.5, fontweight="bold")
    draw_fcf_box(ax, cx - 15, cy_be - 64, "⊥", "Ø 0.008", ["A"], label="Perpendicolarità")
    draw_fcf_box(ax, cx - 15, cy_be - 72, "○", "0.003", [], label="Cilindricità")
    draw_roughness_symbol(ax, cx - 35, cy_be - 60, "0.4")

    # DATUM [C] on Small End Bore Axis
    draw_datum_symbol(ax, cx, cy_se + 16, "C", side="top", length=14)
    # FCF for Small End Bore Ø 22.000 H6
    ax.text(cx + 25, cy_se + 28, "Ø 22.000 H6 (+0.013 / 0)", fontsize=8.5, fontweight="bold")
    draw_fcf_box(ax, cx + 25, cy_se + 20, "POS", "Ø 0.020", ["A", "B"], label="Posizione (TED 145)")
    draw_fcf_box(ax, cx + 25, cy_se + 12, "//", "0.010", ["A", "B"], label="Parallelismo Assi")
    draw_fcf_box(ax, cx + 25, cy_se + 4, "○", "0.003", [], label="Cilindricità")
    draw_roughness_symbol(ax, cx + 25, cy_se - 6, "0.4")

    # FCF for 2x M8x1.0 Bolt Holes
    ax.text(cx + 42, cy_be - 22, "2x M8x1.0 - 6H cl. 12.9", fontsize=8.5, fontweight="bold")
    draw_fcf_box(ax, cx + 42, cy_be - 30, "POS", "Ø 0.030", ["A", "B"], label="Posizione Fori Viti")
    draw_fcf_box(ax, cx + 42, cy_be - 38, "⊥", "0.015", ["A"], label="Perpendicolare Lamature")

    # Side view thickness dimensions: 20.00 h7
    ax.annotate("20.00 h7 (0/-0.021)\nRa 0.8 µm", xy=(sx, cy_se + 16), xytext=(sx, cy_se + 28),
                fontsize=8, ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))
    ax.annotate("20.00 h7 (0/-0.021)\nRa 0.8 µm", xy=(sx, cy_be - 31), xytext=(sx, cy_be - 45),
                fontsize=8, ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))

    # =========================================================================
    # 7. MANUFACTURING NOTES & PROCEDURE (ISO GPS COMPLIANT)
    # =========================================================================
    notes_x = 225
    notes_y = 68
    ax.text(notes_x, notes_y + 54, "PRESCRIZIONI TECNICHE E CONTROLLO QUALITÀ (ISO GPS):", fontsize=8.5, fontweight="bold")
    notes = [
        "1. MATERIALE: Acciaio legato 42CrMo4 (UNI EN 10083-3) forgiato e bonificato a 290 - 320 HB.",
        "2. PALLINATURA (Shot Peening): Su tutto il fusto e raccordi. Sfera S230, Almen 0.28-0.32A, cop. 200%.",
        "3. CRACKING CAPPELLO: Ottenuto per fratturazione guidata laser. Superficie di spacco non lavorata.",
        "4. SERRAGGIO VITI: 2x Viti M8x1.0 cl. 12.9 lubrificate. Mt = 35.2 Nm (oppure 20 Nm + 65° angolo).",
        "5. BARENATURA ACCOPPIATA: Alesatura fori testa Ø 44 H6 e piede Ø 22 H6 eseguita a cappello chiuso.",
        "6. CONTROLLO NON DISTRUTTIVO: Controllo magnetoscopico (MT) al 100% per ricerca difetti superficiali.",
        "7. BILANCIAMENTO DINAMICO: Massa testa ±1.0 g, massa piede ±0.5 g rispetto alla serie motore.",
        "8. STATO SUPERFICI: Rugosità non indicate Ra 3.2 µm. Spigoli non quotati smussati 0.5x45°."
    ]
    for i, note in enumerate(notes):
        ax.text(notes_x, notes_y + 46 - i * 6.2, note, fontsize=7.2, color="#222222")

    # Output
    png_out = CAD_DIR / "tavola_tecnica_quotata.png"
    svg_out = CAD_DIR / "tavola_tecnica_iso.svg"
    plt.savefig(png_out, bbox_inches="tight", dpi=300)
    plt.savefig(svg_out, bbox_inches="tight")
    plt.close()
    print(f"[DRAWING] Upgraded ISO GPS Technical Drawing PNG: {png_out}")
    print(f"[DRAWING] Upgraded ISO GPS Technical Drawing SVG: {svg_out}")


if __name__ == "__main__":
    create_complete_iso_gps_drawing()
