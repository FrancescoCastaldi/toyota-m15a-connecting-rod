"""
Unit tests for materials database and property retrieval.
"""

import pytest
from yaris_connecting_rod.materials import load_materials_database, Material


def test_materials_database_loading():
    db = load_materials_database()
    assert "42CrMo4" in db
    assert "39NiCrMo3" in db
    assert "34CrNiMo6" in db
    assert "Ti-6Al-4V" in db

    mat_42cr = db["42CrMo4"]
    assert mat_42cr.yield_strength_mpa == 750.0
    assert mat_42cr.tensile_strength_mpa == 1000.0
    assert mat_42cr.young_modulus_gpa == 210.0

    sigma_D = mat_42cr.corrected_fatigue_limit_mpa(notch_factor_kf=1.2)
    assert sigma_D > 250.0 and sigma_D < 450.0
