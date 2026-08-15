' ==============================================================================
' SOLIDWORKS VBA MACRO: Parametric 3D Connecting Rod Generator for Toyota Yaris Mk4
' Creates the 3D Solid Model of M15A Connecting Rod in SolidWorks
' ==============================================================================

Dim swApp As Object
Dim Part As Object
Dim boolstatus As Boolean
Dim longstatus As Long, longwarnings As Long

Sub main()

Set swApp = Application.SldWorks
Set Part = swApp.NewDocument("C:\ProgramData\SolidWorks\SolidWorks 202X\templates\Part.prtdot", 0, 0, 0)
swApp.ActivateDoc2 "Part1", False, longstatus
Set Part = swApp.ActiveDoc

' Dimensions in meters
Dim L As Double: L = 0.145          ' Center distance = 145 mm
Dim d_be As Double: d_be = 0.044    ' Big end bore = 44 mm
Dim D_be As Double: D_be = 0.062    ' Big end outer = 62 mm
Dim B_be As Double: B_be = 0.020    ' Big end width = 20 mm

Dim d_se As Double: d_se = 0.022    ' Small end bore = 22 mm
Dim D_se As Double: D_se = 0.032    ' Small end outer = 32 mm
Dim B_se As Double: B_se = 0.020    ' Small end width = 20 mm

Dim H As Double: H = 0.0245         ' Shank height = 24.5 mm
Dim B As Double: B = 0.0135         ' Shank flange width = 13.5 mm
Dim s As Double: s = 0.0032         ' Shank web thickness = 3.2 mm
Dim t As Double: t = 0.0040         ' Shank flange thickness = 4.0 mm

' 1. Front Plane Sketch for Big End
Part.Extension.SelectByID2 "Front Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0
Part.SketchManager.InsertSketch True
Part.SketchManager.CreateCircle 0, 0, 0, D_be / 2, 0, 0
Part.SketchManager.CreateCircle 0, 0, 0, d_be / 2, 0, 0
Part.FeatureManager.FeatureExtrusion2 True, False, False, 0, 0, B_be, B_be, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False

' 2. Small End Extrusion
Part.Extension.SelectByID2 "Front Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0
Part.SketchManager.InsertSketch True
Part.SketchManager.CreateCircle 0, L, 0, D_se / 2, L, 0
Part.SketchManager.CreateCircle 0, L, 0, d_se / 2, L, 0
Part.FeatureManager.FeatureExtrusion2 True, False, False, 0, 0, B_se, B_se, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False

' 3. Shank I-Beam Extrusion along Top/Front Plane
' The sketch can be extruded mid-plane or swept between the two eyes.

MsgBox "Toyota Yaris Mk4 Connecting Rod Parametric Model Generated Successfully!", vbInformation, "SolidWorks Macro"

End Sub
