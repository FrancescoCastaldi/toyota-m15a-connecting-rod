#!/usr/bin/env python3
"""
Technical Drawing Generator for Toyota Yaris Mk4 Connecting Rod.
Produces ISO standard orthographic engineering drawings with GD&T,
tolerances, section A-A, roughness annotations, and ISO title block.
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
PLOTS_DIR = PROJECT_ROOT / "plots"


def create_technical_drawing():
    # Setup A3 Drawing Sheet proportions (420 x 297 mm, aspect 1.414)
    fig, ax = plt.subplots(figsize=(17, 12), dpi=300)
    ax.set_xlim(0, 420)
    ax.set_ylim(0, 297)
    ax.axis("off")

    # 1. Outer Border and Drawing Margin (ISO 5457: 20mm left margin for binding, 10mm other sides)
    outer_border = patches.Rectangle((5, 5), 410, 287, fill=False, edgecolor="#111111", lw=1.5)
    inner_border = patches.Rectangle((20, 10), 390, 277, fill=False, edgecolor="#111111", lw=2.0)
    ax.add_patch(outer_border)
    ax.add_patch(inner_border)

    # Drawing Grid References (A-F, 1-8)
    for i, char in enumerate(["F", "E", "D", "C", "B", "A"]):
        y_pos = 10 + i * (277 / 6) + (277 / 12)
        ax.text(12, y_pos, char, fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")
        ax.text(415, y_pos, char, fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")

    for i in range(8):
        x_pos = 20 + i * (390 / 8) + (390 / 16)
        ax.text(x_pos, 7, str(i + 1), fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")
        ax.text(x_pos, 291, str(i + 1), fontsize=9, ha="center", va="center", fontweight="bold", color="#444444")

    # 2. ISO 7200 Title Block (Cartiglio in lower-right corner: 180mm x 55mm)
    tb_x, tb_y, tb_w, tb_h = 230, 10, 180, 55
    cartiglio = patches.Rectangle((tb_x, tb_y), tb_w, tb_h, fill=True, facecolor="#f8f9fa", edgecolor="#111111", lw=1.5)
    ax.add_patch(cartiglio)

    # Cartiglio internal lines
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 35, tb_y + 35], color="#111111", lw=1.0)
    ax.plot([tb_x, tb_x + tb_w], [tb_y + 20, tb_y + 20], color="#111111", lw=1.0)
    ax.plot([tb_x + 90, tb_x + 90], [tb_y + 20, tb_y + tb_h], color="#111111", lw=1.0)
    ax.plot([tb_x + 135, tb_x + 135], [tb_y + 20, tb_y + 35], color="#111111", lw=1.0)

    # Cartiglio Text
    ax.text(tb_x + 5, tb_y + 47, "PROGETTO MECCANICO ACCADEMICO", fontsize=8, color="#555555")
    ax.text(tb_x + 5, tb_y + 39, "TOYOTA YARIS MK4 - BIELLA M15A", fontsize=11, fontweight="bold")
    ax.text(tb_x + 95, tb_y + 47, "DENOMINAZIONE COMPONENTE:", fontsize=8, color="#555555")
    ax.text(tb_x + 95, tb_y + 39, "BIELLA FORGIATA (CONNECTING ROD)", fontsize=9, fontweight="bold")

    ax.text(tb_x + 5, tb_y + 28, "MATERIALE: 42CrMo4 Bonificato", fontsize=8, fontweight="bold")
    ax.text(tb_x + 5, tb_y + 23, "TRATTAMENTO: Shot Peening (Almen 0.30A)", fontsize=7.5)
    ax.text(tb_x + 95, tb_y + 28, "SCALA: 1:1", fontsize=8, fontweight="bold")
    ax.text(tb_x + 140, tb_y + 28, "FOGLIO: 1 / 1", fontsize=8)
    ax.text(tb_x + 95, tb_y + 23, "TOLL. GEN.: ISO 2768-mK", fontsize=7.5)
    ax.text(tb_x + 140, tb_y + 23, "STATO: ESECUTIVO", fontsize=7.5, fontweight="bold", color="#006600")

    ax.text(tb_x + 5, tb_y + 13, "DISEGNATO DA: Ing. Meccanico", fontsize=7.5)
    ax.text(tb_x + 70, tb_y + 13, "VERIFICATO DA: Prof. Costruzione Macchine", fontsize=7.5)
    ax.text(tb_x + 5, tb_y + 5, "CODICE DISEGNO: TY-M15A-ROD-001-REV0", fontsize=8, fontweight="bold")

    # 3. DRAWING VIEWS
    # Scale: 1 unit on plot = 1 mm on component
    # Center big end at (X=140, Y=75) and small end at (X=140, Y=220) -> L = 145 mm
    cx = 140
    cy_be = 75
    cy_se = cy_be + 145  # 220

    # Main Centerline
    ax.plot([cx, cx], [cy_be - 45, cy_se + 28], color="#0066cc", linestyle="-.", lw=0.9)
    ax.plot([cx - 45, cx + 45], [cy_be, cy_be], color="#0066cc", linestyle="-.", lw=0.9)
    ax.plot([cx - 25, cx + 25], [cy_se, cy_se], color="#0066cc", linestyle="-.", lw=0.9)

    # --- FRONT VIEW (Vista Frontale) ---
    # Big End Outer contour (D_be = 62 mm, R = 31 mm)
    be_outer_arc = patches.Arc((cx, cy_be), 62, 62, angle=0, theta1=180, theta2=360, color="#111111", lw=1.8)
    ax.add_patch(be_outer_arc)
    # Big End Journal Bore (d_be = 44.0 mm H6)
    be_bore = patches.Circle((cx, cy_be), 22, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.8)
    ax.add_patch(be_bore)

    # Big End Split Line (Piano di frattura / taglio a 0 gradi)
    ax.plot([cx - 36, cx + 36], [cy_be, cy_be], color="#cc0000", linestyle="--", lw=1.0)
    ax.text(cx + 38, cy_be, "PIANO DI FRATTURA", fontsize=7, color="#cc0000", va="center")

    # Big end bolt bosses & ears (Boss width: 68 mm, ears extending)
    # Bolt holes at x = cx +/- 31 mm
    bolt_left_x = cx - 31
    bolt_right_x = cx + 31
    ax.plot([bolt_left_x, bolt_left_x], [cy_be - 25, cy_be + 20], color="#0066cc", linestyle="-.", lw=0.7)
    ax.plot([bolt_right_x, bolt_right_x], [cy_be - 25, cy_be + 20], color="#0066cc", linestyle="-.", lw=0.7)
    # Bolt threads 2x M8x1.0
    ax.plot([bolt_left_x - 4, bolt_left_x - 4], [cy_be - 15, cy_be + 15], color="#111111", lw=1.2)
    ax.plot([bolt_left_x + 4, bolt_left_x + 4], [cy_be - 15, cy_be + 15], color="#111111", lw=1.2)
    ax.plot([bolt_right_x - 4, bolt_right_x - 4], [cy_be - 15, cy_be + 15], color="#111111", lw=1.2)
    ax.plot([bolt_right_x + 4, bolt_right_x + 4], [cy_be - 15, cy_be + 15], color="#111111", lw=1.2)

    # Outer ears profile
    ax.plot([cx - 38, cx - 38, cx - 25], [cy_be - 25, cy_be + 15, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 38, cx + 25], [cy_be - 25, cy_be + 15, cy_be + 32], color="#111111", lw=1.8)
    ax.plot([cx - 38, cx - 22], [cy_be - 25, cy_be - 31], color="#111111", lw=1.8)
    ax.plot([cx + 38, cx + 22], [cy_be - 25, cy_be - 31], color="#111111", lw=1.8)

    # Small End (Piede)
    # Outer circle D_se = 32 mm, Inner pin bore d_se = 22.0 mm H6
    se_outer = patches.Circle((cx, cy_se), 16, fill=False, edgecolor="#111111", lw=1.8)
    se_bore = patches.Circle((cx, cy_se), 11, fill=True, facecolor="#ffffff", edgecolor="#111111", lw=1.8)
    ax.add_patch(se_outer)
    ax.add_patch(se_bore)

    # Shank Body Profile (Height H = 24.5 mm at midspan, width = 13.5 mm)
    # Shank profile lines in front view (tapering slightly from 26mm near big end to 23mm near small end)
    shank_h_top = 23.0 / 2.0
    shank_h_bot = 26.0 / 2.0
    ax.plot([cx - shank_h_bot, cx - shank_h_top], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([cx + shank_h_bot, cx + shank_h_top], [cy_be + 32, cy_se - 16], color="#111111", lw=1.8)

    # I-beam inner recess lines in front view
    recess_w_bot = (26.0 - 2 * 4.0) / 2.0
    recess_w_top = (23.0 - 2 * 4.0) / 2.0
    ax.plot([cx - recess_w_bot, cx - recess_w_top], [cy_be + 36, cy_se - 20], color="#555555", linestyle="-", lw=1.0)
    ax.plot([cx + recess_w_bot, cx + recess_w_top], [cy_be + 36, cy_se - 20], color="#555555", linestyle="-", lw=1.0)
    # Fillet blends
    ax.plot([cx - recess_w_bot, cx + recess_w_bot], [cy_be + 36, cy_be + 36], color="#555555", lw=1.0)
    ax.plot([cx - recess_w_top, cx + recess_w_top], [cy_se - 20, cy_se - 20], color="#555555", lw=1.0)

    # Section Line A-A
    y_sec = cy_be + 72.5
    ax.plot([cx - 30, cx + 30], [y_sec, y_sec], color="#008800", lw=1.5, linestyle="--")
    ax.annotate("A", xy=(cx - 30, y_sec), xytext=(cx - 38, y_sec - 2), fontsize=11, fontweight="bold", color="#008800",
                arrowprops=dict(arrowstyle="->", color="#008800", lw=1.5))
    ax.annotate("A", xy=(cx + 30, y_sec), xytext=(cx + 34, y_sec - 2), fontsize=11, fontweight="bold", color="#008800",
                arrowprops=dict(arrowstyle="->", color="#008800", lw=1.5))

    # --- SIDE VIEW (Vista Laterale) ---
    sx = 55
    ax.plot([sx, sx], [cy_be - 45, cy_se + 28], color="#0066cc", linestyle="-.", lw=0.9)
    # Big end eye thickness B_be = 20.0 mm (-10 to +10 from sx)
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_be - 31, cy_be - 31, cy_be + 31, cy_be + 31, cy_be - 31], color="#111111", lw=1.8)
    # Bore hole hidden lines in side view
    ax.plot([sx - 10, sx + 10], [cy_be - 22, cy_be - 22], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx - 10, sx + 10], [cy_be + 22, cy_be + 22], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx - 12, sx + 12], [cy_be, cy_be], color="#cc0000", linestyle="--", lw=1.0)

    # Small end eye thickness B_se = 20.0 mm
    ax.plot([sx - 10, sx + 10, sx + 10, sx - 10, sx - 10],
            [cy_se - 16, cy_se - 16, cy_se + 16, cy_se + 16, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx - 10, sx + 10], [cy_se - 11, cy_se - 11], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx - 10, sx + 10], [cy_se + 11, cy_se + 11], color="#777777", linestyle=":", lw=1.0)

    # Shank flange thickness in side view (B = 13.5 mm -> -6.75 to +6.75)
    ax.plot([sx - 6.75, sx - 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    ax.plot([sx + 6.75, sx + 6.75], [cy_be + 31, cy_se - 16], color="#111111", lw=1.8)
    # Web hidden lines (s = 3.2 mm -> -1.6 to +1.6)
    ax.plot([sx - 1.6, sx - 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)
    ax.plot([sx + 1.6, sx + 1.6], [cy_be + 31, cy_se - 16], color="#777777", linestyle=":", lw=1.0)

    # --- SECTION A-A (Sezione A-A del Fusto Quotata) ---
    sec_cx = 285
    sec_cy = 210
    sec_H = 24.5 * 1.5  # Scale 1.5x for detail clarity
    sec_B = 13.5 * 1.5
    sec_s = 3.2 * 1.5
    sec_t = 4.0 * 1.5

    ax.text(sec_cx, sec_cy + sec_H/2 + 16, "SEZIONE A-A (SCALA 2:1)", fontsize=10, fontweight="bold", ha="center")
    # Section axes
    ax.plot([sec_cx - sec_B/2 - 8, sec_cx + sec_B/2 + 8], [sec_cy, sec_cy], color="#0066cc", linestyle="-.", lw=0.8)
    ax.plot([sec_cx, sec_cx], [sec_cy - sec_H/2 - 8, sec_cy + sec_H/2 + 8], color="#0066cc", linestyle="-.", lw=0.8)

    # Draw I-beam hatching and contour
    i_beam_x = [
        -sec_B/2, sec_B/2, sec_B/2, sec_s/2, sec_s/2, sec_B/2, sec_B/2,
        -sec_B/2, -sec_B/2, -sec_s/2, -sec_s/2, -sec_B/2, -sec_B/2
    ]
    i_beam_y = [
        sec_H/2, sec_H/2, sec_H/2 - sec_t, sec_H/2 - sec_t, -sec_H/2 + sec_t, -sec_H/2 + sec_t, -sec_H/2,
        -sec_H/2, -sec_H/2 + sec_t, -sec_H/2 + sec_t, sec_H/2 - sec_t, sec_H/2 - sec_t, sec_H/2
    ]
    i_poly = patches.Polygon(np.column_stack([np.array(i_beam_x) + sec_cx, np.array(i_beam_y) + sec_cy]),
                             fill=True, facecolor="#e0ecf8", edgecolor="#111111", hatch="//", lw=1.5)
    ax.add_patch(i_poly)

    # Dimension annotations on Section A-A
    ax.annotate(f"H = 24.5 ±0.1", xy=(sec_cx - sec_B/2 - 2, sec_cy), xytext=(sec_cx - sec_B/2 - 25, sec_cy),
                ha="center", va="center", fontsize=8.5, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))
    ax.plot([sec_cx - sec_B/2 - 4, sec_cx - sec_B/2 - 4], [sec_cy - sec_H/2, sec_cy + sec_H/2], color="#111111", lw=0.8)

    ax.annotate(f"B = 13.5 ±0.1", xy=(sec_cx, sec_cy + sec_H/2 + 2), xytext=(sec_cx, sec_cy + sec_H/2 + 8),
                ha="center", va="center", fontsize=8.5, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))

    ax.annotate(f"s = 3.2 ±0.1", xy=(sec_cx + sec_s/4, sec_cy), xytext=(sec_cx + sec_B/2 + 18, sec_cy + 8),
                ha="left", va="center", fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))

    ax.annotate(f"t = 4.0 ±0.1", xy=(sec_cx + sec_B/4, sec_cy + sec_H/2 - sec_t/2), xytext=(sec_cx + sec_B/2 + 18, sec_cy + sec_H/2 - sec_t/2),
                ha="left", va="center", fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#111111", lw=0.8))

    ax.text(sec_cx + sec_s/2 + 2, sec_cy - sec_H/4, "Raggio raccordo\nr = 1.5 mm", fontsize=7.5, color="#555555")

    # --- KEY DIMENSIONS & GD&T ANNOTATIONS ON MAIN VIEWS ---
    # Center-to-center distance L = 145.00 +/- 0.02
    ax.plot([cx - 48, cx - 48], [cy_be, cy_se], color="#111111", lw=1.0)
    ax.annotate("145.00 ±0.02", xy=(cx - 48, cy_be + 72.5), xytext=(cx - 75, cy_be + 72.5),
                ha="center", va="center", fontsize=9.5, fontweight="bold", rotation=90,
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.2))
    ax.plot([cx - 45, cx - 52], [cy_be, cy_be], color="#111111", lw=0.8)
    ax.plot([cx - 25, cx - 52], [cy_se, cy_se], color="#111111", lw=0.8)

    # Small end bore dimension: Ø 22 H6 (+0.013 / 0)
    ax.annotate("Ø 22.000 H6 (+0.013/0)\nRa 0.4 µm [Boccola CuSn8P]",
                xy=(cx + 8, cy_se + 8), xytext=(cx + 35, cy_se + 24),
                fontsize=8, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#111111", lw=1.0))

    # Big end bore dimension: Ø 44 H6 (+0.016 / 0)
    ax.annotate("Ø 44.000 H6 (+0.016/0)\nRa 0.4 µm [Perno Manovella]\nCilindricità: // 0.005",
                xy=(cx - 15, cy_be - 15), xytext=(cx - 85, cy_be - 45),
                fontsize=8, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#111111", lw=1.0))

    # Big end bolt spec: 2x M8x1.0 - 6H
    ax.annotate("2x Viti M8x1.0 - 6H cl. 12.9\nInterasse 62.00 ±0.03 mm\nCoppia Mt = 35.2 Nm",
                xy=(bolt_right_x, cy_be - 15), xytext=(bolt_right_x + 18, cy_be - 25),
                fontsize=8, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#111111", lw=1.0))

    # Side view thickness dimensions: 20.0 h7 (-0.021 / 0)
    ax.annotate("20.00 h7\n(0/-0.021)\nRa 0.8",
                xy=(sx, cy_se + 16), xytext=(sx, cy_se + 28),
                fontsize=8, ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))

    ax.annotate("20.00 h7\n(0/-0.021)\nRa 0.8",
                xy=(sx, cy_be - 31), xytext=(sx, cy_be - 45),
                fontsize=8, ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="#111111", lw=1.0))

    # --- 4. MANUFACTURING & QUALITY CONTROL NOTES (Tabella Note di Officina) ---
    notes_x = 230
    notes_y = 70
    ax.text(notes_x, notes_y + 60, "NOTE TECNICHE DI FABBRICAZIONE E COLLAUDO:", fontsize=9, fontweight="bold")
    notes = [
        "1. MATERIALE: Acciaio legato 42CrMo4 (UNI EN 10083-3), forgiato a caldo.",
        "2. TRATTAMENTO TERMICO: Bonifica a durezza 290 - 320 HB (Rm >= 1000 MPa, Rp0.2 >= 750 MPa).",
        "3. PALLINATURA (Shot Peening): Eseguire su tutto il fusto e raccordi. Sfera S230, Almen 0.28-0.32A, cop. 200%.",
        "4. DIVISIONE CAPPELLO: Ottenuta mediante frattura guidata (Fracture-Splitting) con intaglio laser.",
        "5. TOLLERANZA DI PARALLELISMO: Assi fori testa e piede paralleli entro 0.010 mm su 100 mm di lunghezza.",
        "6. TOLLERANZA DI SVERGOLAMENTO (Torsione): Entro 0.012 mm su 100 mm.",
        "7. CONTROLLO NON DISTRUTTIVO (NDT): Controllo magnetoscopico (MT) al 100% per ricerca cricche superficiali.",
        "8. BILANCIAMENTO MASSE: Massa testa biella entro ±1.0 g, massa piede entro ±0.5 g rispetto alla serie motore.",
        "9. SERRAGGIO VITI: Viti M8x1.0 cl. 12.9 lubrificate con olio motore, Mt = 35.2 Nm (oppure 20 Nm + 65° angolo)."
    ]
    for i, note in enumerate(notes):
        ax.text(notes_x, notes_y + 52 - i * 6.0, note, fontsize=7.2, color="#222222")

    # Output paths
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    CAD_DIR.mkdir(parents=True, exist_ok=True)

    png_out = CAD_DIR / "tavola_tecnica_quotata.png"
    svg_out = CAD_DIR / "tavola_tecnica_iso.svg"
    plt.savefig(png_out, bbox_inches="tight", dpi=300)
    plt.savefig(svg_out, bbox_inches="tight")
    plt.close()
    print(f"[DRAWING] Technical Drawing PNG created: {png_out}")
    print(f"[DRAWING] Technical Drawing SVG created: {svg_out}")


if __name__ == "__main__":
    create_technical_drawing()
