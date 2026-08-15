"""
Materials Database and Constitutive Models for Connecting Rod Design.

Includes mechanical properties, yield, ultimate tensile strength,
fatigue limits, and surface/size factors for automotive steels and titanium.
"""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Dict, Optional


@dataclass
class Material:
    name: str
    material_type: str
    density_kg_m3: float
    young_modulus_gpa: float
    poisson_ratio: float
    yield_strength_mpa: float
    tensile_strength_mpa: float
    fatigue_limit_unnotched_mpa: float
    thermal_expansion_coeff: float
    standard_surface_factor: float = 0.92
    standard_size_factor: float = 0.88
    description: str = ""

    @property
    def young_modulus_pa(self) -> float:
        return self.young_modulus_gpa * 1e9

    @property
    def yield_strength_pa(self) -> float:
        return self.yield_strength_mpa * 1e6

    @property
    def tensile_strength_pa(self) -> float:
        return self.tensile_strength_mpa * 1e6

    @property
    def fatigue_limit_unnotched_pa(self) -> float:
        return self.fatigue_limit_unnotched_mpa * 1e6

    def corrected_fatigue_limit_mpa(
        self,
        surface_factor: Optional[float] = None,
        size_factor: Optional[float] = None,
        notch_factor_kf: float = 1.0,
    ) -> float:
        """
        Calculates the modified endurance limit sigma_D:
        sigma_D = sigma_{-1} * (k_s * k_b) / K_f
        """
        ks = surface_factor if surface_factor is not None else self.standard_surface_factor
        kb = size_factor if size_factor is not None else self.standard_size_factor
        return self.fatigue_limit_unnotched_mpa * (ks * kb) / notch_factor_kf


def load_materials_database(filepath: Optional[str] = None) -> Dict[str, Material]:
    """Load materials database from JSON or default catalog."""
    if filepath is None:
        base_dir = Path(__file__).resolve().parent.parent.parent / "data"
        filepath = str(base_dir / "materials_database.json")

    p = Path(filepath)
    if not p.exists():
        # Built-in fallback database
        raw_dict = {
            "42CrMo4": {
                "name": "42CrMo4 (UNI EN 10083-3)",
                "material_type": "Quenched & Tempered Alloy Steel",
                "density_kg_m3": 7850.0,
                "young_modulus_gpa": 210.0,
                "poisson_ratio": 0.30,
                "yield_strength_mpa": 750.0,
                "tensile_strength_mpa": 1000.0,
                "fatigue_limit_unnotched_mpa": 450.0,
                "thermal_expansion_coeff": 1.15e-5,
                "standard_surface_factor": 0.88,
                "standard_size_factor": 0.85,
                "description": "Standard alloy steel for automotive forged connecting rods."
            },
            "39NiCrMo3": {
                "name": "39NiCrMo3 (UNI EN 10083-3)",
                "material_type": "High-Toughness Ni-Cr-Mo Steel",
                "density_kg_m3": 7850.0,
                "young_modulus_gpa": 210.0,
                "poisson_ratio": 0.30,
                "yield_strength_mpa": 830.0,
                "tensile_strength_mpa": 1050.0,
                "fatigue_limit_unnotched_mpa": 480.0,
                "thermal_expansion_coeff": 1.15e-5,
                "standard_surface_factor": 0.88,
                "standard_size_factor": 0.85,
                "description": "Nickel-chromium-molybdenum steel offering superior impact toughness."
            },
            "34CrNiMo6": {
                "name": "34CrNiMo6 (UNI EN 10083-3)",
                "material_type": "High-Performance Motorsport Steel",
                "density_kg_m3": 7850.0,
                "young_modulus_gpa": 210.0,
                "poisson_ratio": 0.30,
                "yield_strength_mpa": 950.0,
                "tensile_strength_mpa": 1200.0,
                "fatigue_limit_unnotched_mpa": 540.0,
                "thermal_expansion_coeff": 1.15e-5,
                "standard_surface_factor": 0.86,
                "standard_size_factor": 0.85,
                "description": "Premium alloy steel for extreme mechanical loads."
            },
            "Ti-6Al-4V": {
                "name": "Ti-6Al-4V (Grade 5 Titanium)",
                "material_type": "Titanium Aerospace / Racing Alloy",
                "density_kg_m3": 4430.0,
                "young_modulus_gpa": 114.0,
                "poisson_ratio": 0.34,
                "yield_strength_mpa": 880.0,
                "tensile_strength_mpa": 950.0,
                "fatigue_limit_unnotched_mpa": 510.0,
                "thermal_expansion_coeff": 8.6e-6,
                "standard_surface_factor": 0.90,
                "standard_size_factor": 0.85,
                "description": "Ultra-lightweight titanium alloy for high-revving racing engines."
            }
        }
    else:
        with open(p, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        raw_dict = {}
        for k, v in raw_data.items():
            raw_dict[k] = {
                "name": v.get("name", k),
                "material_type": v.get("type", "Steel"),
                "density_kg_m3": float(v["density_kg_m3"]),
                "young_modulus_gpa": float(v["young_modulus_gpa"]),
                "poisson_ratio": float(v["poisson_ratio"]),
                "yield_strength_mpa": float(v["yield_strength_mpa"]),
                "tensile_strength_mpa": float(v["tensile_strength_mpa"]),
                "fatigue_limit_unnotched_mpa": float(v["fatigue_limit_unnotched_mpa"]),
                "thermal_expansion_coeff": float(v["thermal_expansion_coeff"]),
                "standard_surface_factor": float(v.get("standard_surface_factor", 0.88)),
                "standard_size_factor": float(v.get("standard_size_factor", 0.85)),
                "description": v.get("description", ""),
            }

    materials = {}
    for key, d in raw_dict.items():
        materials[key] = Material(**d)
    return materials
