#!/usr/bin/env python3
"""
Native CAD DXF Generator for Toyota Yaris Mk4 Connecting Rod.

Creates authentic AutoCAD / ISO-standard DXF files (Release R2010 / R2000 compatible)
with true CAD entities:
- Layers: CONTOUR, HIDDEN, CENTERLINES, DIMENSIONS, HATCH, TEXT, TITLE_BLOCK
- Standard lineweights and colors (ByLayer)
- Orthographic views (Front View 1:1, Side View 1:1, Section A-A 2:1)
- Standard ANSI31 Cross-Hatching on section
- Dimension entities with extension lines, arrows, and tolerance text
- Full ISO 7200 Drawing Sheet Border and Title Block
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


def create_cad_dxf(output_filepath):
    # Create a new DXF document (AutoCAD R2010 / R2013 compatible)
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()

    # 1. SETUP CAD LAYERS (Color index according to AutoCAD standard palette)
    # Color 7: White/Black, Color 1: Red, Color 2: Yellow, Color 3: Green, Color 4: Cyan, Color 5: Blue, Color 6: Magenta
    doc.layers.new("BORDER", dxfattribs={"color": colors.WHITE, "lineweight": 70})
    doc.layers.new("CONTOUR", dxfattribs={"color": colors.WHITE, "lineweight": 50})
    doc.layers.new("HIDDEN", dxfattribs={"color": colors.YELLOW, "linetype": "DASHED", "lineweight": 25})
    doc.layers.new("CENTERLINES", dxfattribs={"color": colors.RED, "linetype": "CENTER", "lineweight": 18})
    doc.layers.new("DIMENSIONS", dxfattribs={"color": colors.CYAN, "lineweight": 25})
    doc.layers.new("HATCH", dxfattribs={"color": colors.BLUE, "lineweight": 18})
    doc.layers.new("TEXT", dxfattribs={"color": colors.GREEN, "lineweight": 25})
    doc.layers.new("SPLIT_LINE", dxfattribs={"color": colors.MAGENTA, "linetype": "PHANTOM", "lineweight": 35})
    doc.layers.new("TITLE_BLOCK", dxfattribs={"color": colors.WHITE, "lineweight": 35})

    # 2. DRAWING SHEET (ISO 5457 A3: 420 x 297 mm)
    # Outer sheet border
    msp.add_lwpolyline([(0, 0), (420, 0), (420, 297), (0, 297), (0, 0)], dxfattribs={"layer": "BORDER"})
    # Inner drawing frame (20mm left margin for binding, 10mm top/bottom/right)
    msp.add_lwpolyline([(20, 10), (410, 10), (410, 287), (20, 287), (20, 10)], dxfattribs={"layer": "BORDER"})

    # Grid marks
    for i, ch in enumerate(["F", "E", "D", "C", "B", "A"]):
        y = 10 + i * (277.0 / 6.0) + (277.0 / 12.0)
        msp.add_text(ch, height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((13, y), align=TextEntityAlignment.MIDDLE_CENTER)
        msp.add_text(ch, height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((415, y), align=TextEntityAlignment.MIDDLE_CENTER)

    for i in range(8):
        x = 20 + i * (390.0 / 8.0) + (390.0 / 16.0)
        msp.add_text(str(i + 1), height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((x, 5), align=TextEntityAlignment.MIDDLE_CENTER)
        msp.add_text(str(i + 1), height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((x, 292), align=TextEntityAlignment.MIDDLE_CENTER)

    # 3. ISO 7200 TITLE BLOCK (CARTIGLIO) at (230, 10) -> width 180mm, height 55mm
    tb_x, tb_y = 230, 10
    msp.add_lwpolyline([(tb_x, tb_y), (tb_x + 180, tb_y), (tb_x + 180, tb_y + 55), (tb_x, tb_y + 55), (tb_x, tb_y)], dxfattribs={"layer": "TITLE_BLOCK"})
    msp.add_line((tb_x, tb_y + 35), (tb_x + 180, tb_y + 35), dxfattribs={"layer": "TITLE_BLOCK"})
    msp.add_line((tb_x, tb_y + 20), (tb_x + 180, tb_y + 20), dxfattribs={"layer": "TITLE_BLOCK"})
    msp.add_line((tb_x + 90, tb_y + 20), (tb_x + 90, tb_y + 55), dxfattribs={"layer": "TITLE_BLOCK"})
    msp.add_line((tb_x + 135, tb_y + 20), (tb_x + 135, tb_y + 35), dxfattribs={"layer": "TITLE_BLOCK"})

    # Title Block Text
    msp.add_text("PROGETTO MECCANICO ACCADEMICO", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 5, tb_y + 47))
    msp.add_text("TOYOTA YARIS MK4 - BIELLA M15A", height=3.8, dxfattribs={"layer": "TEXT", "style": "OpenSans" if "OpenSans" in doc.styles else "Standard"}).set_placement((tb_x + 5, tb_y + 39))
    msp.add_text("DENOMINAZIONE COMPONENTE:", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 95, tb_y + 47))
    msp.add_text("BIELLA FORGIATA (CONNECTING ROD)", height=3.0, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 95, tb_y + 39))

    msp.add_text("MATERIALE: 42CrMo4 Bonificato (290-320 HB)", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 5, tb_y + 28))
    msp.add_text("TRATTAMENTO: Shot Peening (Almen 0.30A)", height=2.3, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 5, tb_y + 23))
    msp.add_text("SCALA: 1:1 / 2:1", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 95, tb_y + 28))
    msp.add_text("TOLL. GEN.: ISO 2768-mK", height=2.3, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 95, tb_y + 23))
    msp.add_text("FOGLIO: 1 / 1", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 140, tb_y + 28))
    msp.add_text("STATO: ESECUTIVO CNC", height=2.3, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 140, tb_y + 23))

    msp.add_text("CODICE DISEGNO: TY-M15A-ROD-001-REV0", height=3.0, dxfattribs={"layer": "TEXT"}).set_placement((tb_x + 5, tb_y + 8))

    # =========================================================================
    # 4. VISTA FRONTALE (FRONT VIEW) at Scale 1:1
    # Center Big End at (cx=115, cy=70), Small End at (cx=115, cy=215) -> L = 145.0 mm
    # =========================================================================
    cx = 115.0
    cy_be = 70.0
    cy_se = cy_be + 145.0  # 215.0

    # Centerlines
    msp.add_line((cx, cy_be - 45), (cx, cy_se + 30), dxfattribs={"layer": "CENTERLINES"})
    msp.add_line((cx - 45, cy_be), (cx + 45, cy_be), dxfattribs={"layer": "CENTERLINES"})
    msp.add_line((cx - 25, cy_se), (cx + 25, cy_se), dxfattribs={"layer": "CENTERLINES"})

    # Big End Inner Bore Ø 44.0 mm H6 (Radius = 22.0 mm)
    msp.add_circle((cx, cy_be), radius=22.0, dxfattribs={"layer": "CONTOUR"})
    # Big End Outer Lower Cap Arc Ø 62.0 mm (Radius = 31.0 mm from 180 to 360 deg)
    msp.add_arc((cx, cy_be), radius=31.0, start_angle=180.0, end_angle=360.0, dxfattribs={"layer": "CONTOUR"})

    # Big End Fracture-Splitting Line at Y = cy_be
    msp.add_line((cx - 40, cy_be), (cx + 40, cy_be), dxfattribs={"layer": "SPLIT_LINE"})
    msp.add_text("PIANO DI FRATTURA GUIDATA (CRACKING)", height=2.2, dxfattribs={"layer": "TEXT"}).set_placement((cx + 42, cy_be), align=TextEntityAlignment.MIDDLE_LEFT)

    # Big End Bolt Bosses & Outer Contour
    # Left Ear: from (-38, -25) up to (-38, 15) then blend to (-25, 32)
    # Right Ear: from (+38, -25) up to (+38, 15) then blend to (+25, 32)
    msp.add_line((cx - 38, cy_be - 25), (cx - 38, cy_be + 15), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx - 38, cy_be + 15), (cx - 25, cy_be + 32), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx - 38, cy_be - 25), (cx - 22, cy_be - 31), dxfattribs={"layer": "CONTOUR"})

    msp.add_line((cx + 38, cy_be - 25), (cx + 38, cy_be + 15), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx + 38, cy_be + 15), (cx + 25, cy_be + 32), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx + 38, cy_be - 25), (cx + 22, cy_be - 31), dxfattribs={"layer": "CONTOUR"})

    # Big End Bolt Holes at X = cx +/- 31.0 mm (M8x1.0 threads)
    for bx in [cx - 31.0, cx + 31.0]:
        msp.add_line((bx, cy_be - 28), (bx, cy_be + 22), dxfattribs={"layer": "CENTERLINES"})
        # Thread drill Ø 6.8 mm (radius 3.4) and nominal Ø 8.0 mm (radius 4.0)
        msp.add_line((bx - 3.4, cy_be - 22), (bx - 3.4, cy_be + 18), dxfattribs={"layer": "HIDDEN"})
        msp.add_line((bx + 3.4, cy_be - 22), (bx + 3.4, cy_be + 18), dxfattribs={"layer": "HIDDEN"})
        msp.add_line((bx - 4.0, cy_be - 22), (bx - 4.0, cy_be + 18), dxfattribs={"layer": "HIDDEN"})
        msp.add_line((bx + 4.0, cy_be - 22), (bx + 4.0, cy_be + 18), dxfattribs={"layer": "HIDDEN"})

    # Small End Inner Bore Ø 22.0 mm H6 (Radius = 11.0 mm)
    msp.add_circle((cx, cy_se), radius=11.0, dxfattribs={"layer": "CONTOUR"})
    # Small End Outer Contour Ø 32.0 mm (Radius = 16.0 mm)
    msp.add_circle((cx, cy_se), radius=16.0, dxfattribs={"layer": "CONTOUR"})
    # Small End Bronze Bushing Outer Diameter Ø 25.0 mm (Radius = 12.5 mm)
    msp.add_circle((cx, cy_se), radius=12.5, dxfattribs={"layer": "HIDDEN"})

    # Shank Body Profile (Height H = 24.5 mm, slight taper from 26mm bottom to 23mm top)
    h_bot_half = 13.0
    h_top_half = 11.5
    y_shank_bot = cy_be + 32.0
    y_shank_top = cy_se - 16.0

    msp.add_line((cx - h_bot_half, y_shank_bot), (cx - h_top_half, y_shank_top), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx + h_bot_half, y_shank_bot), (cx + h_top_half, y_shank_top), dxfattribs={"layer": "CONTOUR"})

    # I-Beam inner cavity recess contour (Flange thickness t = 4.0 mm)
    rec_bot_half = h_bot_half - 4.0
    rec_top_half = h_top_half - 4.0
    y_rec_bot = y_shank_bot + 4.0
    y_rec_top = y_shank_top - 4.0

    msp.add_line((cx - rec_bot_half, y_rec_bot), (cx - rec_top_half, y_rec_top), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx + rec_bot_half, y_rec_bot), (cx + rec_top_half, y_rec_top), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx - rec_bot_half, y_rec_bot), (cx + rec_bot_half, y_rec_bot), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((cx - rec_top_half, y_rec_top), (cx + rec_top_half, y_rec_top), dxfattribs={"layer": "CONTOUR"})

    # Section Line A-A at midspan
    y_sec = cy_be + 72.5
    msp.add_line((cx - 30, y_sec), (cx + 30, y_sec), dxfattribs={"layer": "SPLIT_LINE"})
    msp.add_text("A", height=4.0, dxfattribs={"layer": "TEXT"}).set_placement((cx - 36, y_sec), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text("A", height=4.0, dxfattribs={"layer": "TEXT"}).set_placement((cx + 36, y_sec), align=TextEntityAlignment.MIDDLE_CENTER)

    # =========================================================================
    # 5. VISTA LATERALE (SIDE VIEW) at Scale 1:1
    # Placed at sx = 48.0 mm
    # =========================================================================
    sx = 48.0
    msp.add_line((sx, cy_be - 45), (sx, cy_se + 30), dxfattribs={"layer": "CENTERLINES"})

    # Big End Journal Width B_be = 20.0 mm (-10 to +10 mm from sx)
    msp.add_lwpolyline([(sx - 10, cy_be - 31), (sx + 10, cy_be - 31),
                        (sx + 10, cy_be + 31), (sx - 10, cy_be + 31),
                        (sx - 10, cy_be - 31)], dxfattribs={"layer": "CONTOUR"})
    # Big End Bore Hidden Lines (Ø 44.0 mm -> +/- 22 mm from cy_be)
    msp.add_line((sx - 10, cy_be - 22), (sx + 10, cy_be - 22), dxfattribs={"layer": "HIDDEN"})
    msp.add_line((sx - 10, cy_be + 22), (sx + 10, cy_be + 22), dxfattribs={"layer": "HIDDEN"})
    msp.add_line((sx - 12, cy_be), (sx + 12, cy_be), dxfattribs={"layer": "SPLIT_LINE"})

    # Small End Journal Width B_se = 20.0 mm (-10 to +10 mm from sx)
    msp.add_lwpolyline([(sx - 10, cy_se - 16), (sx + 10, cy_se - 16),
                        (sx + 10, cy_se + 16), (sx - 10, cy_se + 16),
                        (sx - 10, cy_se - 16)], dxfattribs={"layer": "CONTOUR"})
    # Small End Bore Hidden Lines (Ø 22.0 mm -> +/- 11 mm from cy_se)
    msp.add_line((sx - 10, cy_se - 11), (sx + 10, cy_se - 11), dxfattribs={"layer": "HIDDEN"})
    msp.add_line((sx - 10, cy_se + 11), (sx + 10, cy_se + 11), dxfattribs={"layer": "HIDDEN"})

    # Shank Flange Width in Side View (B = 13.5 mm -> +/- 6.75 mm from sx)
    msp.add_line((sx - 6.75, y_shank_bot), (sx - 6.75, y_shank_top), dxfattribs={"layer": "CONTOUR"})
    msp.add_line((sx + 6.75, y_shank_bot), (sx + 6.75, y_shank_top), dxfattribs={"layer": "CONTOUR"})
    # Shank Web Hidden Lines (s = 3.2 mm -> +/- 1.6 mm from sx)
    msp.add_line((sx - 1.6, y_shank_bot), (sx - 1.6, y_shank_top), dxfattribs={"layer": "HIDDEN"})
    msp.add_line((sx + 1.6, y_shank_bot), (sx + 1.6, y_shank_top), dxfattribs={"layer": "HIDDEN"})

    # =========================================================================
    # 6. SEZIONE A-A (SECTION A-A OF SHANK) at Scale 2:1
    # Placed at (sec_x = 300, sec_y = 200)
    # =========================================================================
    sec_x, sec_y = 300.0, 200.0
    sec_H = 24.5 * 2.0  # 49.0 mm
    sec_B = 13.5 * 2.0  # 27.0 mm
    sec_s = 3.2 * 2.0   # 6.4 mm
    sec_t = 4.0 * 2.0   # 8.0 mm

    msp.add_text("SEZIONE A-A (SCALA 2:1)", height=3.5, dxfattribs={"layer": "TEXT"}).set_placement((sec_x, sec_y + sec_H/2 + 15), align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_line((sec_x - sec_B/2 - 10, sec_y), (sec_x + sec_B/2 + 10, sec_y), dxfattribs={"layer": "CENTERLINES"})
    msp.add_line((sec_x, sec_y - sec_H/2 - 10), (sec_x, sec_y + sec_H/2 + 10), dxfattribs={"layer": "CENTERLINES"})

    # I-Beam 2:1 Polyline Contour
    ib_pts = [
        (-sec_B/2, sec_H/2),
        (sec_B/2, sec_H/2),
        (sec_B/2, sec_H/2 - sec_t),
        (sec_s/2, sec_H/2 - sec_t),
        (sec_s/2, -sec_H/2 + sec_t),
        (sec_B/2, -sec_H/2 + sec_t),
        (sec_B/2, -sec_H/2),
        (-sec_B/2, -sec_H/2),
        (-sec_B/2, -sec_H/2 + sec_t),
        (-sec_s/2, -sec_H/2 + sec_t),
        (-sec_s/2, sec_H/2 - sec_t),
        (-sec_B/2, sec_H/2 - sec_t),
        (-sec_B/2, sec_H/2)
    ]
    ib_pts_world = [(pt[0] + sec_x, pt[1] + sec_y) for pt in ib_pts]
    i_beam_poly = msp.add_lwpolyline(ib_pts_world, dxfattribs={"layer": "CONTOUR"})

    # Add Standard ANSI31 Hatch to Section A-A
    hatch = msp.add_hatch(dxfattribs={"layer": "HATCH"})
    hatch.set_pattern_fill("ANSI31", scale=1.5, angle=45)
    hatch.paths.add_polyline_path(ib_pts_world, is_closed=True)

    # =========================================================================
    # 7. CAD DIMENSIONS AND ANNOTATIONS
    # =========================================================================
    # Linear Dimension: Center-to-center distance L = 145.00 +/- 0.02
    msp.add_aligned_dim(
        p1=(cx, cy_be),
        p2=(cx, cy_se),
        distance=45.0,
        text="145.00 \\P±0.02",
        dxfattribs={"layer": "DIMENSIONS"}
    )

    # Linear Dimension: Side View Big End Thickness 20.00 h7 (0 / -0.021)
    msp.add_aligned_dim(
        p1=(sx - 10, cy_be - 31),
        p2=(sx + 10, cy_be - 31),
        distance=15.0,
        text="20.00 h7 (0/-0.021)",
        dxfattribs={"layer": "DIMENSIONS"}
    )

    # Linear Dimension: Side View Small End Thickness 20.00 h7
    msp.add_aligned_dim(
        p1=(sx - 10, cy_se + 16),
        p2=(sx + 10, cy_se + 16),
        distance=15.0,
        text="20.00 h7",
        dxfattribs={"layer": "DIMENSIONS"}
    )

    # Section A-A Dimensions
    msp.add_aligned_dim(
        p1=(sec_x - sec_B/2, sec_y - sec_H/2),
        p2=(sec_x - sec_B/2, sec_y + sec_H/2),
        distance=22.0,
        text="H = 24.50 ±0.1",
        dxfattribs={"layer": "DIMENSIONS"}
    )
    msp.add_aligned_dim(
        p1=(sec_x - sec_B/2, sec_y + sec_H/2),
        p2=(sec_x + sec_B/2, sec_y + sec_H/2),
        distance=12.0,
        text="B = 13.50 ±0.1",
        dxfattribs={"layer": "DIMENSIONS"}
    )
    msp.add_aligned_dim(
        p1=(sec_x - sec_s/2, sec_y),
        p2=(sec_x + sec_s/2, sec_y),
        distance=12.0,
        text="s = 3.20 ±0.1",
        dxfattribs={"layer": "DIMENSIONS"}
    )

    # Bore Annotations with leaders/text
    msp.add_leader(vertices=[(cx, cy_se), (cx + 25, cy_se + 25)], dxfattribs={"layer": "DIMENSIONS"})
    msp.add_text("%%c 22.000 H6 (+0.013/0)\\PRa 0.4 \\U+00B5m [Boccola CuSn8P]", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((cx + 27, cy_se + 25))

    msp.add_leader(vertices=[(cx - 15, cy_be - 15), (cx - 45, cy_be - 45)], dxfattribs={"layer": "DIMENSIONS"})
    msp.add_text("%%c 44.000 H6 (+0.016/0)\\PRa 0.4 \\U+00B5m [Perno Manovella]\\PCilindricit\\U+00E0: // 0.005", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((cx - 45, cy_be - 50))

    msp.add_leader(vertices=[(cx + 31, cy_be - 15), (cx + 50, cy_be - 35)], dxfattribs={"layer": "DIMENSIONS"})
    msp.add_text("2x M8x1.0 - 6H cl. 12.9\\PInterasse 62.00 \\P\\U+00B10.03 mm\\PMt = 35.2 Nm", height=2.5, dxfattribs={"layer": "TEXT"}).set_placement((cx + 52, cy_be - 35))

    # Save DXF
    CAD_DIR.mkdir(parents=True, exist_ok=True)
    doc.saveas(output_filepath)
    print(f"[CAD] Native CAD DXF Drawing generated: {output_filepath}")


if __name__ == "__main__":
    out_file = str(CAD_DIR / "biella_yaris_mk4_drawing.dxf")
    create_cad_dxf(out_file)
