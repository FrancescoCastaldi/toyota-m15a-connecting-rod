"""
Unit tests for high-cycle fatigue analysis (Haigh, Goodman).
"""

import pytest
import numpy as np
from yaris_connecting_rod.shank_sizing import ShankGeometry, ShankSizing
from yaris_connecting_rod.materials import load_materials_database
from yaris_connecting_rod.fatigue import FatigueAnalysis
from yaris_connecting_rod.engine_specs import load_engine_specs


def test_fatigue_analysis():
    geo = ShankSizing.create_optimal_geometry_for_m15a()
    mats = load_materials_database()
    mat = mats["42CrMo4"]
    specs = load_engine_specs("yaris_mk4_m15a")

    stress_res = ShankSizing.calculate_stresses(
        geometry=geo,
        max_compression_force_n=30715.0,
        max_tension_force_n=15584.0,
        connecting_rod_length_m=specs.connecting_rod_length_m,
        crank_radius_m=specs.crank_radius_m,
        max_angular_velocity_rad_s=specs.max_angular_velocity_rad_s(),
        material=mat,
    )

    fat_res = FatigueAnalysis.evaluate(
        stress_results=stress_res,
        material=mat,
    )

    assert fat_res.haigh_safety_factor >= 1.60
    assert fat_res.goodman_safety_factor >= 1.60
    assert fat_res.is_fatigue_safe is True
    assert fat_res.corrected_endurance_limit_mpa > 250.0
