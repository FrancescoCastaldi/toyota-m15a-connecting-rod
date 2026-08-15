"""
Unit tests for buckling analysis (Euler, Rankine, Tetmajer).
"""

import pytest
import numpy as np
from yaris_connecting_rod.shank_sizing import ShankSizing
from yaris_connecting_rod.materials import load_materials_database
from yaris_connecting_rod.buckling import BucklingAnalysis


def test_buckling_safety_factors():
    geo = ShankSizing.create_optimal_geometry_for_m15a()
    mats = load_materials_database()
    mat = mats["42CrMo4"]

    res = BucklingAnalysis.evaluate(
        geometry=geo,
        connecting_rod_length_m=0.145,
        max_compression_force_n=30715.0,
        material=mat,
    )

    assert res.plane_x.euler_critical_force_n > res.plane_x.rankine_critical_force_n
    assert res.plane_y.euler_critical_force_n > res.plane_y.rankine_critical_force_n
    assert res.plane_x.safety_factor_governing >= 2.5
    assert res.plane_y.safety_factor_governing >= 2.5
    assert res.is_buckling_safe is True
