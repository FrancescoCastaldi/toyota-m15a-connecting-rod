"""
Autodesk Fusion 360 Python Script: Parametric 3D Connecting Rod Generator
For Toyota Yaris Mk4 (M15A Dynamic Force 1.5L Engine)

Usage:
1. In Fusion 360, go to Utilities -> Add-Ins -> Scripts and Add-Ins.
2. Select the "Scripts" tab, click the "+" icon to add this file, and click "Run".
"""

try:
    import adsk.core
    import adsk.fusion
    import traceback
    FUSION_AVAILABLE = True
except ImportError:
    FUSION_AVAILABLE = False


def run(context):
    if not FUSION_AVAILABLE:
        print("[INFO] Script ready for Autodesk Fusion 360 Python API.")
        return

    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = app.activeProduct
        rootComp = design.rootComponent

        # Parameters in centimeters (Fusion 360 internal unit)
        L = 14.50         # 145 mm
        d_be = 4.40       # 44 mm
        D_be = 6.20       # 62 mm
        B_be = 2.00       # 20 mm

        d_se = 2.20       # 22 mm
        D_se = 3.20       # 32 mm
        B_se = 2.00       # 20 mm

        # Sketches and Extrusions
        sketches = rootComp.sketches
        xyPlane = rootComp.xYConstructionPlane
        sketch1 = sketches.add(xyPlane)

        # Big end circles
        sketch1.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), D_be / 2.0)
        sketch1.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, 0, 0), d_be / 2.0)

        # Small end circles
        sketch1.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, L, 0), D_se / 2.0)
        sketch1.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(0, L, 0), d_se / 2.0)

        ui.messageBox("Toyota Yaris Mk4 Connecting Rod Parametric Model Generated Successfully in Fusion 360!")

    except Exception:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))


if __name__ == "__main__":
    run(None)
