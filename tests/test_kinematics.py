"""
Unit tests for kinematics and dynamic force calculations.
"""

import pytest
import numpy as np
from yaris_connecting_rod.engine_specs import load_engine_specs
from yaris_connecting_rod.kinematics_dynamics import KinematicsDynamics


def test_engine_specs_properties():
    specs = load_engine_specs("yaris_mk4_m15a")
    assert specs.bore_mm == 80.5
    assert specs.stroke_mm == 97.6
    assert specs.connecting_rod_length_mm == 145.0
    assert np.isclose(specs.crank_radius_m, 0.0488)
    assert np.isclose(specs.lambda_ratio, 0.0488 / 0.145, rtol=1e-3)
    assert specs.unit_displacement_cm3 > 490.0 and specs.unit_displacement_cm3 < 500.0


def test_kinematics_boundary_values():
    specs = load_engine_specs("yaris_mk4_m15a")
    solver = KinematicsDynamics(specs)
    results = solver.solve(rpm=6000, num_points=720)

    # At TDC (theta = 0, 360, 720), displacement x = 0
    # At BDC (theta = 180, 540), displacement x = stroke = 97.6 mm
    idx_0 = 0
    idx_180 = 180
    idx_360 = 360

    assert np.isclose(results.piston_displacement_m[idx_0], 0.0, atol=1e-5)
    assert np.isclose(results.piston_displacement_m[idx_180], specs.stroke_m, atol=1e-4)
    assert np.isclose(results.piston_displacement_m[idx_360], 0.0, atol=1e-5)

    # Velocity at TDC and BDC must be zero
    assert np.isclose(results.piston_velocity_m_s[idx_0], 0.0, atol=1e-3)
    assert np.isclose(results.piston_velocity_m_s[idx_180], 0.0, atol=1e-3)

    # Max compression force should occur near combustion peak (~15 deg ATDC -> theta=375)
    assert results.max_compression_force_n > 25000.0
    # Tension should be positive magnitude of max tensile inertia
    assert results.max_tension_force_n > 10000.0
