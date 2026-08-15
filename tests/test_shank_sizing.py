"""
Unit tests for shank cross-section geometric and nominal stress calculations.
"""

import pytest
import numpy as np
from yaris_connecting_rod.shank_sizing import ShankGeometry, ShankSizing
from yaris_connecting_rod.materials import load_materials_database
from yaris_connecting_rod.engine_specs import load_engine_specs


def test_shank_geometry_properties():
    geo = ShankGeometry(
        height_H_mm=24.5,
        width_B_mm=13.5,
        web_thickness_s_mm=3.2,
        flange_thickness_t_mm=4.0,
    )

    # Hand calculation:
    # A = B*H - (B - s)*(H - 2t) = 13.5*24.5 - (10.3)*16.5 = 330.75 - 169.95 = 160.8 mm^2
    assert np.isclose(geo.area_mm2, 160.8, atol=1e-2)
    assert geo.moment_inertia_xx_m4 > geo.moment_inertia_yy_m4
    assert geo.inertia_ratio > 3.0
    assert geo.radius_gyration_x_m > geo.radius_gyration_y_m


def test_shank_stresses():
    geo = ShankSizing.create_optimal_geometry_for_m15a()
    mats = load_materials_database()
    mat = mats["42CrMo4"]
    specs = load_engine_specs("yaris_mk4_m15a")

    stress_res = ShankSizing.calculate_stresses(
        geometry=geo,
        max_compression_force_n=30000.0,
        max_tension_force_n=15000.0,
        connecting_rod_length_m=specs.connecting_rod_length_m,
        crank_radius_m=specs.crank_radius_m,
        max_angular_velocity_rad_s=specs.max_angular_velocity_rad_s(),
        material=mat,
    )

    assert stress_res.sigma_compression_mpa > 150.0
    assert stress_res.sigma_tension_mpa > 50.0
    assert stress_res.yield_safety_compression > 2.0
