"""
Toyota Yaris Mk4 Connecting Rod Engineering Design & Analysis Package.

A modular, reproducible, academic-grade Python suite for:
- Kinematic and dynamic analysis of slider-crank mechanisms
- Gas pressure and reciprocating/rotating inertia force computation
- Connecting rod shank I-beam cross-section sizing
- Buckling instability analysis (Euler, Rankine, Tetmajer)
- High-cycle fatigue analysis (Haigh & Modified Goodman criteria)
- Hydrodynamic bearing contact pressure evaluation
- Big end cap bolt preloading and safety margins
- Parametric CAD geometry export
"""

from .engine_specs import EngineSpecs, load_engine_specs
from .materials import Material, load_materials_database
from .kinematics_dynamics import KinematicsDynamics
from .shank_sizing import ShankGeometry, ShankSizing
from .buckling import BucklingAnalysis
from .fatigue import FatigueAnalysis
from .bearing_pressures import BearingPressureAnalysis
from .bolts import BoltAnalysis
from .cad_exporter import CADExporter
from .report_generator import ReportGenerator

__version__ = "1.0.0"
__author__ = "Academic Engineering Team"

__all__ = [
    "EngineSpecs",
    "load_engine_specs",
    "Material",
    "load_materials_database",
    "KinematicsDynamics",
    "ShankGeometry",
    "ShankSizing",
    "BucklingAnalysis",
    "FatigueAnalysis",
    "BearingPressureAnalysis",
    "BoltAnalysis",
    "CADExporter",
    "ReportGenerator",
]
