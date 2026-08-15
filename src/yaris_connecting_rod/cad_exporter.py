"""
CAD Exporter Module for Connecting Rod Parametric Modeling.

Exports geometric parameters to JSON, CSV, and FreeCAD macro scripts.
"""

from dataclasses import dataclass, asdict
import json
import csv
from pathlib import Path
from typing import Dict, Any, Optional
from .engine_specs import EngineSpecs
from .shank_sizing import ShankGeometry


@dataclass
class CADConnectingRodParameters:
    # General
    center_to_center_length_L_mm: float
    # Small end (Piede)
    small_end_pin_diameter_d_mm: float
    small_end_outer_diameter_D_mm: float
    small_end_width_B_mm: float
    small_end_fillet_radius_R_mm: float
    # Big end (Testa)
    big_end_journal_diameter_d_mm: float
    big_end_outer_diameter_D_mm: float
    big_end_width_B_mm: float
    big_end_fillet_radius_R_mm: float
    big_end_bolt_center_distance_mm: float
    big_end_bolt_diameter_mm: float
    # Shank (Fusto a I)
    shank_height_H_mm: float
    shank_width_B_mm: float
    shank_web_thickness_s_mm: float
    shank_flange_thickness_t_mm: float
    shank_inner_fillet_radius_r_mm: float
    # Engine Metadata
    engine_name: str
    vehicle: str


class CADExporter:
    """Manages geometric parameter extraction and CAD model scripting."""

    @staticmethod
    def build_parameters(
        specs: EngineSpecs,
        shank_geo: ShankGeometry,
    ) -> CADConnectingRodParameters:
        """Derives all CAD dimensions consistently from engine specs and sized shank."""
        L = specs.connecting_rod_length_mm
        d_se = specs.piston_pin_diameter_mm
        D_se = d_se + 10.0  # 5 mm wall thickness
        B_se = specs.piston_pin_bearing_width_mm

        d_be = specs.crankpin_diameter_mm
        D_be = d_be + 18.0  # 9 mm wall thickness around bearing
        B_be = specs.crankpin_bearing_width_mm

        bolt_center_dist = d_be + 18.0
        bolt_d = 8.0

        return CADConnectingRodParameters(
            center_to_center_length_L_mm=L,
            small_end_pin_diameter_d_mm=d_se,
            small_end_outer_diameter_D_mm=D_se,
            small_end_width_B_mm=B_se,
            small_end_fillet_radius_R_mm=12.0,
            big_end_journal_diameter_d_mm=d_be,
            big_end_outer_diameter_D_mm=D_be,
            big_end_width_B_mm=B_be,
            big_end_fillet_radius_R_mm=16.0,
            big_end_bolt_center_distance_mm=bolt_center_dist,
            big_end_bolt_diameter_mm=bolt_d,
            shank_height_H_mm=shank_geo.height_H_mm,
            shank_width_B_mm=shank_geo.width_B_mm,
            shank_web_thickness_s_mm=shank_geo.web_thickness_s_mm,
            shank_flange_thickness_t_mm=shank_geo.flange_thickness_t_mm,
            shank_inner_fillet_radius_r_mm=1.5,
            engine_name=specs.engine_name,
            vehicle=specs.vehicle,
        )

    @classmethod
    def export_json(cls, params: CADConnectingRodParameters, output_path: str) -> None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(asdict(params), f, indent=2)

    @classmethod
    def export_csv(cls, params: CADConnectingRodParameters, output_path: str) -> None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = asdict(params)
        with open(p, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Parameter", "Value", "Unit"])
            for k, v in data.items():
                unit = "mm" if "_mm" in k else "-"
                writer.writerow([k, v, unit])
