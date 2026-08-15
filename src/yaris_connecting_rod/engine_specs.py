"""
Engine Specifications Module for Toyota Yaris Mk4.

Contains thermodynamic, kinematic, and geometric data for:
- Standard M15A-FKS / M15A-FXE (1.5L Dynamic Force 3-cyl)
- High-performance G16E-GTS (1.6L Turbo GR Yaris 3-cyl)
"""

from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np


@dataclass
class EngineSpecs:
    engine_name: str
    vehicle: str
    configuration: str
    bore_mm: float
    stroke_mm: float
    connecting_rod_length_mm: float
    compression_ratio: float
    nominal_speed_rpm: float
    max_speed_rpm: float
    peak_combustion_pressure_mpa: float
    angle_peak_pressure_deg: float
    piston_assembly_mass_kg: float
    rod_total_mass_estimate_kg: float
    rod_reciprocating_mass_ratio: float
    piston_pin_diameter_mm: float
    piston_pin_bearing_width_mm: float
    crankpin_diameter_mm: float
    crankpin_bearing_width_mm: float
    polytropic_exponent_compression: float = 1.35
    polytropic_exponent_expansion: float = 1.30
    description: str = ""

    @property
    def bore_m(self) -> float:
        return self.bore_mm / 1000.0

    @property
    def stroke_m(self) -> float:
        return self.stroke_mm / 1000.0

    @property
    def crank_radius_m(self) -> float:
        return self.stroke_m / 2.0

    @property
    def connecting_rod_length_m(self) -> float:
        return self.connecting_rod_length_mm / 1000.0

    @property
    def lambda_ratio(self) -> float:
        """Connecting rod obliquity ratio lambda = r / L."""
        return self.crank_radius_m / self.connecting_rod_length_m

    @property
    def piston_area_m2(self) -> float:
        return np.pi * (self.bore_m ** 2) / 4.0

    @property
    def unit_displacement_m3(self) -> float:
        return self.piston_area_m2 * self.stroke_m

    @property
    def unit_displacement_cm3(self) -> float:
        return self.unit_displacement_m3 * 1e6

    @property
    def rod_reciprocating_mass_kg(self) -> float:
        return self.rod_total_mass_estimate_kg * self.rod_reciprocating_mass_ratio

    @property
    def rod_rotating_mass_kg(self) -> float:
        return self.rod_total_mass_estimate_kg * (1.0 - self.rod_reciprocating_mass_ratio)

    @property
    def total_reciprocating_mass_kg(self) -> float:
        """Total reciprocating mass (piston group + small end of connecting rod)."""
        return self.piston_assembly_mass_kg + self.rod_reciprocating_mass_kg

    def max_angular_velocity_rad_s(self) -> float:
        return (2.0 * np.pi * self.max_speed_rpm) / 60.0

    def nominal_angular_velocity_rad_s(self) -> float:
        return (2.0 * np.pi * self.nominal_speed_rpm) / 60.0


def load_engine_specs(filepath_or_name: str = "yaris_mk4_m15a") -> EngineSpecs:
    """Load engine specifications from a JSON file or default shorthand."""
    if not filepath_or_name.endswith(".json"):
        # Look in data/engine_specs/
        base_dir = Path(__file__).resolve().parent.parent.parent / "data" / "engine_specs"
        filepath = base_dir / f"{filepath_or_name}.json"
    else:
        filepath = Path(filepath_or_name)

    if not filepath.exists():
        # Fallback to standard hardcoded values for Toyota Yaris Mk4 M15A
        return EngineSpecs(
            engine_name="Toyota M15A-FKS / M15A-FXE Dynamic Force",
            vehicle="Toyota Yaris Mk4 (XP210)",
            configuration="Inline-3, 4-stroke DOHC 12V",
            bore_mm=80.5,
            stroke_mm=97.6,
            connecting_rod_length_mm=145.0,
            compression_ratio=14.0,
            nominal_speed_rpm=5500,
            max_speed_rpm=6600,
            peak_combustion_pressure_mpa=9.0,
            angle_peak_pressure_deg=15.0,
            piston_assembly_mass_kg=0.360,
            rod_total_mass_estimate_kg=0.420,
            rod_reciprocating_mass_ratio=0.333,
            piston_pin_diameter_mm=20.0,
            piston_pin_bearing_width_mm=20.0,
            crankpin_diameter_mm=44.0,
            crankpin_bearing_width_mm=20.0,
            polytropic_exponent_compression=1.35,
            polytropic_exponent_expansion=1.30,
            description="Standard 1.5-litre Dynamic Force engine for Toyota Yaris Mk4."
        )

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return EngineSpecs(**data)
