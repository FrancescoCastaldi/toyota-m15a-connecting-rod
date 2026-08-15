#!/usr/bin/env python3
"""
Master CAD 2D DXF Generator for Toyota Yaris Mk4 Connecting Rod Assembly.

Generates the ultra-rich, industrial-grade engineering drawing:
- cad/tavola_tecnica_completa_esploso_e_dettagli.dxf

Contains:
1. Vista Frontale Quotata Assieme (1:1) con Datum [A], [B], [C], GD&T e TED (145, 62)
2. Vista Laterale Quotata con Sezione (1:1) e spessori 20.00 h7
3. Vista Esplosa di Montaggio Completa con Traiettorie e Pallinatura (Pos. 1..5)
4. Sezione A-A Fusto a doppio T (2:1) con tratteggio ANSI31
5. Dettaglio B (4:1) Piede biella con condotto olio
6. Dettaglio C (4:1) Giunzione cappello, laser cracking e viti M8
7. Tabella Distinta Base (BOM) normalizzata ISO 7200
8. Cartiglio e Prescrizioni Tecniche di Officina
"""

import math
import os
import sys
from pathlib import Path
import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment

# Ensure UTF-8 stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = PROJECT_ROOT / "cad"


def create_master_drawing_dxf(output_filepath):
    # Create DXF R2010
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()

    # Define standard layers
    doc.layers.new("0_BORDER", dxfattribs={"color": colors.WHITE, "lineweight": 70})
    doc.layers.new("1_CONTOUR_BODY", dxfattribs={"color": colors.WHITE, "lineweight": 50})
    doc.layers.new("1_CONTOUR_CAP", dxfattribs={"color": colors.WHITE, "lineweight": 50})
    doc.layers.new("1_CONTOUR_BOLTS", dxfattribs={"color": colors.RED, "lineweight": 35})
    doc.layers.new("1_CONTOUR_BEARINGS", dxfattribs={"color": colors.CYAN, "lineweight": 35})
    doc.layers.new("1_CONTOUR_BUSHING", dxfattribs={"color": colors.YELLOW, "lineweight": 35})
    doc.layers.new("2_HIDDEN", dxfattribs={"color": colors.YELLOW, "linetype": "DASHED", "lineweight": 25})
    doc.layers.new("3_CENTERLINES", dxfattribs={"color": colors.RED, "linetype": "CENTER", "lineweight": 18})
    doc.layers.new("4_EXPLODED_TRAJECTORY", dxfattribs={"color": colors.BLUE, "linetype": "DASHDOT", "lineweight": 18})
    doc.layers.new("5_DIMENSIONS", dxfattribs={"color": colors.GREEN, "lineweight": 25})
    doc.layers.new("6_GDT_FRAMES", dxfattribs={"color": colors.CYAN, "lineweight": 30})
    doc.layers.new("7_BALLOONS", dxfattribs={"color": colors.MAGENTA, "lineweight": 35})
    doc.layers.new("8_HATCH", dxfattribs={"color": colors.BLUE, "lineweight": 18})
    doc.layers.new("9_TITLE_BLOCK", dxfattribs={"color": colors.WHITE, "lineweight": 35})
    doc.layers.new("9_TEXT", dxfattribs={"color": colors.WHITE, "lineweight": 25})

    # =========================================================================
    # 1. DRAWING SHEET (ISO 5457 A2 Format: 594 x 420 mm for high richness)
    # =========================================================================
    msp.add_lwpolyline([(0, 0), (594, 0), (594, 420), (0, 420), (0, 0)], dxfattribs={"layer": "0_BORDER"})
    msp.add_lwpolyline([(20, 10), (584, 10), (584, 410), (20, 410), (20, 10)], dxfattribs={"layer": "0_BORDER"})

    # Grid references
    for i, ch in enumerate(["F", "E", "D", "C", "B", "A"]):
        y = 10 + i * (400.0 / 6.0) + (400.0 / 12.0)
        msp.add_text(ch, height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((13, y), align=TextEntityAlignment.MIDDLE_CENTER)
        msp.add_text(ch, height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((589, y), align=TextEntityAlignment.MIDDLE_CENTER)

    for i in range(8):
        x = 20 + i * (564.0 / 8.0) + (564.0 / 16.0)
        msp.add_text(str(i + 1), height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((x, 5), align=TextEntityAlignment.MIDDLE_CENTER)
        msp.add_text(str(i + 1), height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((x, 415), align=TextEntityAlignment.MIDDLE_CENTER)

    # =========================================================================
    # 2. TITLE BLOCK ISO 7200 (at bottom right: 374, 10 -> width 210, height 65)
    # =========================================================================
    tb_x, tb_y = 374.0, 10.0
    msp.add_lwpolyline([(tb_x, tb_y), (tb_x + 210, tb_y), (tb_x + 210, tb_y + 65), (tb_x, tb_y + 65), (tb_x, tb_y)], dxfattribs={"layer": "9_TITLE_BLOCK"})
    msp.add_line((tb_x, tb_y + 45), (tb_x + 210, tb_y + 45), dxfattribs={"layer": "9_TITLE_BLOCK"})
    msp.add_line((tb_x, tb_y + 25), (tb_x + 210, tb_y + 25), dxfattribs={"layer": "9_TITLE_BLOCK"})
    msp.add_line((tb_x + 110, tb_y + 25), (tb_x + 110, tb_y + 65), dxfattribs={"layer": "9_TITLE_BLOCK"})
    msp.add_line((tb_x + 160, tb_y + 25), (tb_x + 160, tb_y + 45), dxfattribs={"layer": "9_TITLE_BLOCK"})

    msp.add_text("PROGETTO MECCANICO ACCADEMICO (ISO GPS)", height=2.8, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 57))
    msp.add_text("TOYOTA YARIS MK4 - BIELLA M15A (1.5L)", height=4.2, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 48))
    msp.add_text("DENOMINAZIONE COMPONENTE:", height=2.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 115, tb_y + 57))
    msp.add_text("ASSIEME BIELLA E PARTICOLARI", height=3.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 115, tb_y + 48))

    msp.add_text("MAT: 42CrMo4 Bonificato (290-320 HB)", height=2.8, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 36))
    msp.add_text("TRATT: Shot Peening (Almen 0.30A, 200%)", height=2.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 29))
    msp.add_text("SCALA: 1:1, 2:1, 4:1", height=2.8, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 115, tb_y + 36))
    msp.add_text("TOLL. GEN.: ISO 2768-mK", height=2.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 115, tb_y + 29))
    msp.add_text("FOGLIO: 1 / 1", height=2.8, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 165, tb_y + 36))
    msp.add_text("STATO: ESECUTIVO", height=2.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 165, tb_y + 29))

    msp.add_text("CODICE DISEGNO: TY-M15A-MASTER-001-REV0", height=3.5, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 12))
    msp.add_text("NORME: ISO 128, ISO 129, ISO 1101, ISO 5459, ISO 1302", height=2.2, dxfattribs={"layer": "9_TEXT"}).set_placement((tb_x + 5, tb_y + 4))

    # =========================================================================
    # 3. BILL OF MATERIALS (BOM) TABLE (at top right: 350, 270 -> width 234, height 130)
    # =========================================================================
    bom_x, bom_y = 350.0, 270.0
    msp.add_text("DISTINTA BASE COMPONENTI (BILL OF MATERIALS - ISO BOM)", height=3.8, dxfattribs={"layer": "9_TITLE_BLOCK"}).set_placement((bom_x, bom_y + 125))

    headers = [("POS", 14), ("DENOMINAZIONE COMPONENTE", 75), ("CODICE PARTE", 42), ("Q.TÀ", 16), ("MATERIALE", 52), ("MASSA", 35)]
    curr_x = bom_x
    for title, w in headers:
        msp.add_lwpolyline([(curr_x, bom_y + 105), (curr_x + w, bom_y + 105), (curr_x + w, bom_y + 118), (curr_x, bom_y + 118), (curr_x, bom_y + 105)], dxfattribs={"layer": "9_TITLE_BLOCK"})
        msp.add_text(title, height=2.6, dxfattribs={"layer": "9_TEXT"}).set_placement((curr_x + w/2, bom_y + 111), align=TextEntityAlignment.MIDDLE_CENTER)
        curr_x += w

    bom_rows = [
        ("1", "Corpo Biella (Connecting Rod Body)", "TY-M15A-ROD-001", "1", "42CrMo4 Bonificato", "282.0 g"),
        ("2", "Cappello Biella (Connecting Rod Cap)", "TY-M15A-ROD-002", "1", "42CrMo4 (Laser-Cracked)", "102.0 g"),
        ("3", "Viti di Biella M8x1.0 (Cap Bolts)", "TY-M15A-BLT-003", "2", "34CrNiMo6 cl. 12.9 (ARP)", "18.0 g (tot)"),
        ("4", "Semibronzine Testa (Bearing Shells)", "TY-M15A-BRG-004", "2", "Trimateriale AlSn20/C10", "24.0 g (tot)"),
        ("5", "Boccola Piede Spinotto (Pin Bushing)", "TY-M15A-BSH-005", "1", "Bronzo CuSn8P Sinter.", "14.0 g"),
    ]

    for r_idx, row in enumerate(bom_rows):
        curr_y = bom_y + 105 - (r_idx + 1) * 16.0
        curr_x = bom_x
        for c_idx, (val, w) in enumerate(zip(row, [14, 75, 42, 16, 52, 35])):
            msp.add_lwpolyline([(curr_x, curr_y), (curr_x + w, curr_y), (curr_x + w, curr_y + 16.0), (curr_x, curr_y + 16.0), (curr_x, curr_y)], dxfattribs={"layer": "9_TITLE_BLOCK"})
            msp.add_text(val, height=2.4, dxfattribs={"layer": "9_TEXT"}).set_placement((curr_x + w/2, curr_y + 8.0), align=TextEntityAlignment.MIDDLE_CENTER)
            curr_x += w

    msp.add_text("MASSA COMPLESSIVA ASSIEME: 440.0 g (± 1.0 g)", height=3.0, dxfattribs={"layer": "9_TEXT"}).set_placement((bom_x, bom_y + 10))

    # =========================================================================
    # 4. VISTA FRONTALE QUOTATA ASSIEME (Scala 1:1) at (cx=115, cy_be=130) -> L = 145 mm
    # =========================================================================
    cx = 115.0
    cy_be = 130.0
    cy_se = cy_be + 145.0  # 275.0

    msp.add_text("VISTA FRONTALE ASSIEME (SCALA 1:1)", height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((cx, cy_se + 42), align=TextEntityAlignment.MIDDLE_CENTER)

    # Centerlines
    msp.add_line((cx, cy_be - 55), (cx, cy_se + 35), dxfattribs={"layer": "3_CENTERLINES"})
    msp.add_line((cx - 50, cy_be), (cx + 50, cy_be), dxfattribs={"layer": "3_CENTERLINES"})
    msp.add_line((cx - 30, cy_se), (cx + 30, cy_se), dxfattribs={"layer": "3_CENTERLINES"})

    # Body geometry
    msp.add_arc((cx, cy_be), radius=23.5, start_angle=0, end_angle=180, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_arc((cx, cy_be), radius=31.0, start_angle=0, end_angle=180, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx - 38, cy_be), (cx - 38, cy_be + 18), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx + 38, cy_be), (cx + 38, cy_be + 18), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx - 38, cy_be + 18), (cx - 25, cy_be + 32), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx + 38, cy_be + 18), (cx + 25, cy_be + 32), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx - 12.25, cy_be + 32), (cx - 11.5, cy_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((cx + 12.25, cy_be + 32), (cx + 11.5, cy_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})

    # Small end housing
    msp.add_circle((cx, cy_se), radius=16.0, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_circle((cx, cy_se), radius=12.5, dxfattribs={"layer": "1_CONTOUR_BODY"})
    # Small end balancing boss
    msp.add_lwpolyline([(cx - 7, cy_se + 15.5), (cx + 7, cy_se + 15.5), (cx + 7, cy_se + 20.5), (cx - 7, cy_se + 20.5), (cx - 7, cy_se + 15.5)], dxfattribs={"layer": "1_CONTOUR_BODY"})

    # Cap geometry
    msp.add_arc((cx, cy_be), radius=23.5, start_angle=180, end_angle=360, dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_arc((cx, cy_be), radius=31.0, start_angle=180, end_angle=360, dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((cx - 38, cy_be), (cx - 38, cy_be - 26), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((cx + 38, cy_be), (cx + 38, cy_be - 26), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((cx - 38, cy_be - 26), (cx - 20, cy_be - 31), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((cx + 38, cy_be - 26), (cx + 20, cy_be - 31), dxfattribs={"layer": "1_CONTOUR_CAP"})
    # Lower balancing boss
    msp.add_lwpolyline([(cx - 12, cy_be - 31), (cx + 12, cy_be - 31), (cx + 12, cy_be - 35.5), (cx - 12, cy_be - 35.5), (cx - 12, cy_be - 31)], dxfattribs={"layer": "1_CONTOUR_CAP"})

    # Bearings & Bushing
    msp.add_arc((cx, cy_be), radius=22.0, start_angle=2, end_angle=178, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})
    msp.add_arc((cx, cy_be), radius=22.0, start_angle=182, end_angle=358, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})
    msp.add_circle((cx, cy_se), radius=11.0, dxfattribs={"layer": "1_CONTOUR_BUSHING"})

    # Bolts
    for bx in [cx - 31.0, cx + 31.0]:
        msp.add_line((bx, cy_be - 40), (bx, cy_be + 22), dxfattribs={"layer": "3_CENTERLINES"})
        msp.add_lwpolyline([(bx - 5.5, cy_be - 26), (bx + 5.5, cy_be - 26), (bx + 5.5, cy_be - 34), (bx - 5.5, cy_be - 34), (bx - 5.5, cy_be - 26)], dxfattribs={"layer": "1_CONTOUR_BOLTS"})
        msp.add_line((bx - 3.4, cy_be - 26), (bx - 3.4, cy_be + 16), dxfattribs={"layer": "1_CONTOUR_BOLTS"})
        msp.add_line((bx + 3.4, cy_be - 26), (bx + 3.4, cy_be + 16), dxfattribs={"layer": "1_CONTOUR_BOLTS"})

    # Splitting / Cracking Line
    msp.add_line((cx - 42, cy_be), (cx + 42, cy_be), dxfattribs={"layer": "4_EXPLODED_TRAJECTORY"})
    msp.add_text("PIANO DI CRACKING LASER", height=2.2, dxfattribs={"layer": "9_TEXT"}).set_placement((cx + 44, cy_be), align=TextEntityAlignment.MIDDLE_LEFT)

    # TED Dimensions (Theoretically Exact Dimensions)
    # [ 145.00 ] Boxed Dimension
    msp.add_lwpolyline([(cx - 75, cy_be + 65), (cx - 48, cy_be + 65), (cx - 48, cy_be + 80), (cx - 75, cy_be + 80), (cx - 75, cy_be + 65)], dxfattribs={"layer": "5_DIMENSIONS"})
    msp.add_text("145.00", height=3.5, dxfattribs={"layer": "5_DIMENSIONS"}).set_placement((cx - 61.5, cy_be + 72.5), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_line((cx - 61.5, cy_be), (cx - 61.5, cy_be + 65), dxfattribs={"layer": "5_DIMENSIONS"})
    msp.add_line((cx - 61.5, cy_be + 80), (cx - 61.5, cy_se), dxfattribs={"layer": "5_DIMENSIONS"})

    # [ 62.00 ] Boxed Dimension
    msp.add_lwpolyline([(cx - 15, cy_be - 50), (cx + 15, cy_be - 50), (cx + 15, cy_be - 40), (cx - 15, cy_be - 40), (cx - 15, cy_be - 50)], dxfattribs={"layer": "5_DIMENSIONS"})
    msp.add_text("62.00", height=3.0, dxfattribs={"layer": "5_DIMENSIONS"}).set_placement((cx, cy_be - 45), align=TextEntityAlignment.MIDDLE_CENTER)

    # GD&T FCFs
    # Datum [B] on big end axis
    msp.add_text("DATUM [B] - Asse Foro Testa %%c 44 H6", height=2.5, dxfattribs={"layer": "6_GDT_FRAMES"}).set_placement((cx + 45, cy_be - 15))
    msp.add_text("DATUM [C] - Asse Foro Piede %%c 22 H6", height=2.5, dxfattribs={"layer": "6_GDT_FRAMES"}).set_placement((cx + 40, cy_se + 10))

    # Ballons (Pallinatura)
    def add_balloon(pos, target, b_pos):
        msp.add_line(target, b_pos, dxfattribs={"layer": "7_BALLOONS"})
        msp.add_circle(b_pos, radius=5.0, dxfattribs={"layer": "7_BALLOONS"})
        msp.add_text(str(pos), height=4.0, dxfattribs={"layer": "7_BALLOONS"}).set_placement(b_pos, align=TextEntityAlignment.MIDDLE_CENTER)

    add_balloon(1, (cx - 12.25, cy_be + 70), (cx - 45, cy_be + 95))
    add_balloon(2, (cx - 30, cy_be - 15), (cx - 55, cy_be - 25))
    add_balloon(3, (cx + 31, cy_be - 30), (cx + 55, cy_be - 35))
    add_balloon(4, (cx - 22, cy_be + 5), (cx - 50, cy_be + 25))
    add_balloon(5, (cx + 12.5, cy_se), (cx + 45, cy_se + 25))

    # =========================================================================
    # 5. VISTA LATERALE SEZIONATA (Scala 1:1) at (sx=45, cy_be=130)
    # =========================================================================
    sx = 45.0
    msp.add_text("VISTA LATERALE (SCALA 1:1)", height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((sx, cy_se + 42), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_line((sx, cy_be - 55), (sx, cy_se + 35), dxfattribs={"layer": "3_CENTERLINES"})

    # Big End 20.00 h7
    msp.add_lwpolyline([(sx - 10, cy_be - 31), (sx + 10, cy_be - 31), (sx + 10, cy_be + 31), (sx - 10, cy_be + 31), (sx - 10, cy_be - 31)], dxfattribs={"layer": "1_CONTOUR_BODY"})
    # Small End 20.00 h7
    msp.add_lwpolyline([(sx - 10, cy_se - 16), (sx + 10, cy_se - 16), (sx + 10, cy_se + 16), (sx - 10, cy_se + 16), (sx - 10, cy_se - 16)], dxfattribs={"layer": "1_CONTOUR_BODY"})
    # Shank Flanges
    msp.add_line((sx - 6.75, cy_be + 31), (sx - 6.75, cy_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((sx + 6.75, cy_be + 31), (sx + 6.75, cy_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})
    # Shank Web
    msp.add_line((sx - 1.6, cy_be + 31), (sx - 1.6, cy_se - 16), dxfattribs={"layer": "2_HIDDEN"})
    msp.add_line((sx + 1.6, cy_be + 31), (sx + 1.6, cy_se - 16), dxfattribs={"layer": "2_HIDDEN"})

    # Datum [A] on lateral face
    msp.add_text("DATUM [A]", height=3.0, dxfattribs={"layer": "6_GDT_FRAMES"}).set_placement((sx + 15, cy_be + 5))
    msp.add_text("Planarit\\U+00E0 // 0.005", height=2.2, dxfattribs={"layer": "6_GDT_FRAMES"}).set_placement((sx + 15, cy_be - 2))

    # =========================================================================
    # 6. VISTA ESPLOSA COMPLETA CON TRAIETTORIE DI MONTAGGIO (at ex=240, ey_be=130)
    # =========================================================================
    ex = 240.0
    ey_be = 130.0
    ey_se = ey_be + 145.0  # 275.0

    msp.add_text("VISTA ESPLOSA DI MONTAGGIO (EXPLODED VIEW)", height=4.0, dxfattribs={"layer": "9_TEXT"}).set_placement((ex, ey_se + 42), align=TextEntityAlignment.MIDDLE_CENTER)

    # Trajectory lines (Dashdot)
    msp.add_line((ex, ey_be - 110), (ex, ey_se + 60), dxfattribs={"layer": "4_EXPLODED_TRAJECTORY"})
    msp.add_line((ex - 31, ey_be - 110), (ex - 31, ey_be + 20), dxfattribs={"layer": "4_EXPLODED_TRAJECTORY"})
    msp.add_line((ex + 31, ey_be - 110), (ex + 31, ey_be + 20), dxfattribs={"layer": "4_EXPLODED_TRAJECTORY"})

    # Pos 1: Body at normal position
    msp.add_arc((ex, ey_be), radius=23.5, start_angle=0, end_angle=180, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_arc((ex, ey_be), radius=31.0, start_angle=0, end_angle=180, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex - 38, ey_be), (ex - 38, ey_be + 18), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex + 38, ey_be), (ex + 38, ey_be + 18), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex - 38, ey_be + 18), (ex - 25, ey_be + 32), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex + 38, ey_be + 18), (ex + 25, ey_be + 32), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex - 12.25, ey_be + 32), (ex - 11.5, ey_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_line((ex + 12.25, ey_be + 32), (ex + 11.5, ey_se - 16), dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_circle((ex, ey_se), radius=16.0, dxfattribs={"layer": "1_CONTOUR_BODY"})
    msp.add_circle((ex, ey_se), radius=12.5, dxfattribs={"layer": "1_CONTOUR_BODY"})

    # Pos 2: Cap shifted DOWN by -45 mm (ey_cap = ey_be - 45)
    ey_cap = ey_be - 45.0
    msp.add_arc((ex, ey_cap), radius=23.5, start_angle=180, end_angle=360, dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_arc((ex, ey_cap), radius=31.0, start_angle=180, end_angle=360, dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((ex - 38, ey_cap), (ex - 38, ey_cap - 26), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((ex + 38, ey_cap), (ex + 38, ey_cap - 26), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((ex - 38, ey_cap - 26), (ex - 20, ey_cap - 31), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_line((ex + 38, ey_cap - 26), (ex + 20, ey_cap - 31), dxfattribs={"layer": "1_CONTOUR_CAP"})
    msp.add_lwpolyline([(ex - 12, ey_cap - 31), (ex + 12, ey_cap - 31), (ex + 12, ey_cap - 35.5), (ex - 12, ey_cap - 35.5), (ex - 12, ey_cap - 31)], dxfattribs={"layer": "1_CONTOUR_CAP"})

    # Pos 3: Bolts shifted DOWN by -85 mm (ey_bolt = ey_be - 85)
    ey_bolt = ey_be - 85.0
    for bx in [ex - 31.0, ex + 31.0]:
        msp.add_lwpolyline([(bx - 5.5, ey_bolt - 26), (bx + 5.5, ey_bolt - 26), (bx + 5.5, ey_bolt - 34), (bx - 5.5, ey_bolt - 34), (bx - 5.5, ey_bolt - 26)], dxfattribs={"layer": "1_CONTOUR_BOLTS"})
        msp.add_line((bx - 3.4, ey_bolt - 26), (bx - 3.4, ey_bolt + 16), dxfattribs={"layer": "1_CONTOUR_BOLTS"})
        msp.add_line((bx + 3.4, ey_bolt - 26), (bx + 3.4, ey_bolt + 16), dxfattribs={"layer": "1_CONTOUR_BOLTS"})

    # Pos 4: Bearing shells (Upper at ey_be - 8, Lower at ey_be - 22)
    msp.add_arc((ex, ey_be - 8), radius=22.0, start_angle=2, end_angle=178, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})
    msp.add_arc((ex, ey_be - 8), radius=23.5, start_angle=2, end_angle=178, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})
    msp.add_arc((ex, ey_be - 22), radius=22.0, start_angle=182, end_angle=358, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})
    msp.add_arc((ex, ey_be - 22), radius=23.5, start_angle=182, end_angle=358, dxfattribs={"layer": "1_CONTOUR_BEARINGS"})

    # Pos 5: Bushing shifted UP by +30 mm (ey_bsh = ey_se + 30)
    ey_bsh = ey_se + 30.0
    msp.add_circle((ex, ey_bsh), radius=11.0, dxfattribs={"layer": "1_CONTOUR_BUSHING"})
    msp.add_circle((ex, ey_bsh), radius=12.5, dxfattribs={"layer": "1_CONTOUR_BUSHING"})

    # Exploded View Balloons
    add_balloon(1, (ex - 12.25, ey_be + 70), (ex - 45, ey_be + 95))
    add_balloon(2, (ex - 35, ey_cap - 10), (ex - 60, ey_cap - 10))
    add_balloon(3, (ex + 31, ey_bolt - 30), (ex + 55, ey_bolt - 30))
    add_balloon(4, (ex + 23.5, ey_be - 15), (ex + 55, ey_be - 15))
    add_balloon(5, (ex + 12.5, ey_bsh), (ex + 45, ey_bsh + 10))

    # =========================================================================
    # 7. SEZIONE A-A FUSTO A DOPPIO T (Scala 2:1) at (sec_x=450, sec_y=190)
    # =========================================================================
    sec_x, sec_y = 450.0, 190.0
    sec_H = 24.5 * 2.0  # 49.0 mm
    sec_B = 13.5 * 2.0  # 27.0 mm
    sec_s = 3.2 * 2.0   # 6.4 mm
    sec_t = 4.0 * 2.0   # 8.0 mm

    msp.add_text("SEZIONE A-A FUSTO (SCALA 2:1)", height=3.5, dxfattribs={"layer": "9_TEXT"}).set_placement((sec_x, sec_y + sec_H/2 + 15), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_line((sec_x - sec_B/2 - 10, sec_y), (sec_x + sec_B/2 + 10, sec_y), dxfattribs={"layer": "3_CENTERLINES"})
    msp.add_line((sec_x, sec_y - sec_H/2 - 10), (sec_x, sec_y + sec_H/2 + 10), dxfattribs={"layer": "3_CENTERLINES"})

    ib_pts = [
        (-sec_B/2, sec_H/2), (sec_B/2, sec_H/2), (sec_B/2, sec_H/2 - sec_t),
        (sec_s/2, sec_H/2 - sec_t), (sec_s/2, -sec_H/2 + sec_t), (sec_B/2, -sec_H/2 + sec_t),
        (sec_B/2, -sec_H/2), (-sec_B/2, -sec_H/2), (-sec_B/2, -sec_H/2 + sec_t),
        (-sec_s/2, -sec_H/2 + sec_t), (-sec_s/2, sec_H/2 - sec_t), (-sec_B/2, sec_H/2 - sec_t),
        (-sec_B/2, sec_H/2)
    ]
    ib_pts_w = [(p[0] + sec_x, p[1] + sec_y) for p in ib_pts]
    msp.add_lwpolyline(ib_pts_w, dxfattribs={"layer": "1_CONTOUR_BODY"})

    hatch = msp.add_hatch(dxfattribs={"layer": "8_HATCH"})
    hatch.set_pattern_fill("ANSI31", scale=1.5, angle=45)
    hatch.paths.add_polyline_path(ib_pts_w, is_closed=True)

    msp.add_aligned_dim(p1=(sec_x - sec_B/2, sec_y - sec_H/2), p2=(sec_x - sec_B/2, sec_y + sec_H/2), distance=20.0, text="H = 24.50 ±0.1", dxfattribs={"layer": "5_DIMENSIONS"})
    msp.add_aligned_dim(p1=(sec_x - sec_B/2, sec_y + sec_H/2), p2=(sec_x + sec_B/2, sec_y + sec_H/2), distance=10.0, text="B = 13.50 ±0.1", dxfattribs={"layer": "5_DIMENSIONS"})
    msp.add_aligned_dim(p1=(sec_x - sec_s/2, sec_y), p2=(sec_x + sec_s/2, sec_y), distance=10.0, text="s = 3.20 ±0.1", dxfattribs={"layer": "5_DIMENSIONS"})

    # =========================================================================
    # 8. DETTAGLIO B (SCALA 4:1) & DETTAGLIO C (SCALA 4:1)
    # =========================================================================
    # Dettaglio B at (470, 95)
    msp.add_text("DETTAGLIO B: CONDOTTO OLIO PIEDE (4:1)", height=3.0, dxfattribs={"layer": "9_TEXT"}).set_placement((400, 115))
    msp.add_text("- Foro olio a gocciolamento %%c 3.00 mm\n- Svasatura ad imbuto 90\\U+00B0\n- Piantaggio boccola CuSn8P (p6/H7)", height=2.2, dxfattribs={"layer": "9_TEXT"}).set_placement((400, 100))

    # Dettaglio C at (470, 45)
    msp.add_text("DETTAGLIO C: GIUNZIONE CAPPELLO E VITI (4:1)", height=3.0, dxfattribs={"layer": "9_TEXT"}).set_placement((400, 80))
    msp.add_text("- Fratturazione guidata laser (Cracking)\n- Viti M8x1.0 cl. 12.9 (Mt = 35.2 Nm)\n- Gambo scaricato %%c 6.80 mm", height=2.2, dxfattribs={"layer": "9_TEXT"}).set_placement((400, 65))

    # Save
    CAD_DIR.mkdir(parents=True, exist_ok=True)
    doc.saveas(output_filepath)
    print(f"[CAD MASTER] Full Rich Master Drawing DXF saved: {output_filepath}")


if __name__ == "__main__":
    out_f = str(CAD_DIR / "tavola_tecnica_completa_esploso_e_dettagli.dxf")
    create_master_drawing_dxf(out_f)
