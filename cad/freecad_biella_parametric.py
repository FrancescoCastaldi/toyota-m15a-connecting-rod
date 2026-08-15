"""
FreeCAD Parametric Connecting Rod 3D Model Generator.

This macro creates the complete 3D solid geometry of the Toyota Yaris Mk4
connecting rod inside FreeCAD using the Part Workbench and CSG operations.

How to run:
1. Open FreeCAD
2. Open Macro -> Macros -> Select this file and click Execute.
Or via terminal: freecad freecad_biella_parametric.py
"""

import json
import os
from pathlib import Path

try:
    import FreeCAD
    import Part
    from FreeCAD import Vector
    FREECAD_AVAILABLE = True
except ImportError:
    FREECAD_AVAILABLE = False


def create_connecting_rod_in_freecad(params_path="parameters.json"):
    if not FREECAD_AVAILABLE:
        print("[WARNING] FreeCAD module not detected. Run this script directly inside FreeCAD.")
        return

    # Load parameters
    if os.path.exists(params_path):
        with open(params_path, "r", encoding="utf-8") as f:
            p = json.load(f)
    else:
        # Default M15A parameters
        p = {
            "center_to_center_length_L_mm": 145.0,
            "small_end_pin_diameter_d_mm": 20.0,
            "small_end_outer_diameter_D_mm": 30.0,
            "small_end_width_B_mm": 20.0,
            "big_end_journal_diameter_d_mm": 44.0,
            "big_end_outer_diameter_D_mm": 62.0,
            "big_end_width_B_mm": 20.0,
            "shank_height_H_mm": 22.5,
            "shank_width_B_mm": 12.0,
            "shank_web_thickness_s_mm": 3.0,
            "shank_flange_thickness_t_mm": 3.8,
        }

    L = p["center_to_center_length_L_mm"]
    d_se = p["small_end_pin_diameter_d_mm"]
    D_se = p["small_end_outer_diameter_D_mm"]
    B_se = p["small_end_width_B_mm"]

    d_be = p["big_end_journal_diameter_d_mm"]
    D_be = p["big_end_outer_diameter_D_mm"]
    B_be = p["big_end_width_B_mm"]

    H_shank = p["shank_height_H_mm"]
    B_shank = p["shank_width_B_mm"]
    s_shank = p["shank_web_thickness_s_mm"]
    t_shank = p["shank_flange_thickness_t_mm"]

    doc = FreeCAD.newDocument("Toyota_Yaris_Mk4_Biella")

    # 1. Big End Cylinder (located at (0,0,0))
    cyl_be_out = Part.makeCylinder(D_be / 2.0, B_be, Vector(0, 0, -B_be/2.0), Vector(0, 0, 1))
    cyl_be_in = Part.makeCylinder(d_be / 2.0, B_be + 2.0, Vector(0, 0, -B_be/2.0 - 1.0), Vector(0, 0, 1))
    big_end = cyl_be_out.cut(cyl_be_in)

    # 2. Small End Cylinder (located at (0, L, 0))
    cyl_se_out = Part.makeCylinder(D_se / 2.0, B_se, Vector(0, L, -B_se/2.0), Vector(0, 0, 1))
    cyl_se_in = Part.makeCylinder(d_se / 2.0, B_se + 2.0, Vector(0, L, -B_se/2.0 - 1.0), Vector(0, 0, 1))
    small_end = cyl_se_out.cut(cyl_se_in)

    # 3. Shank Solid Body
    shank_start_y = D_be / 2.0 - 4.0
    shank_end_y = L - D_se / 2.0 + 4.0
    shank_length = shank_end_y - shank_start_y

    # Main outer box for shank
    box_outer = Part.makeBox(H_shank, shank_length, B_shank, Vector(-H_shank/2.0, shank_start_y, -B_shank/2.0))

    # Recesses to form the I-beam (doppio T)
    recess_depth = (B_shank - s_shank) / 2.0
    recess_height = H_shank - 2.0 * t_shank

    # Positive z recess
    rec_pos = Part.makeBox(recess_height, shank_length - 8.0, recess_depth + 1.0,
                           Vector(-recess_height/2.0, shank_start_y + 4.0, s_shank/2.0))
    # Negative z recess
    rec_neg = Part.makeBox(recess_height, shank_length - 8.0, recess_depth + 1.0,
                           Vector(-recess_height/2.0, shank_start_y + 4.0, -B_shank/2.0 - 1.0))

    shank = box_outer.cut(rec_pos).cut(rec_neg)

    # 4. Fuse all parts
    rod_solid = big_end.fuse(shank).fuse(small_end)
    # Refine and clean internal edges
    rod_solid = rod_solid.removeSplitter()

    # Add to active document
    obj = doc.addObject("Part::Feature", "ConnectingRod_M15A")
    obj.Shape = rod_solid
    doc.recompute()

    print("[FreeCAD] Parametric 3D solid model successfully created!")


if __name__ == "__main__":
    current_dir = Path(__file__).resolve().parent
    params_file = str(current_dir / "parameters.json")
    if FREECAD_AVAILABLE:
        create_connecting_rod_in_freecad(params_file)
    else:
        print("[INFO] Script ready for FreeCAD execution. Import into FreeCAD to generate 3D solid.")
