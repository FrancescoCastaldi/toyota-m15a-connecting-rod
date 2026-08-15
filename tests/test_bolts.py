"""
Unit tests for big end cap bolt calculations (VDI 2230).
"""

import pytest
from yaris_connecting_rod.engine_specs import load_engine_specs
from yaris_connecting_rod.bolts import BoltAnalysis


def test_bolt_calculations():
    specs = load_engine_specs("yaris_mk4_m15a")
    bolt_res = BoltAnalysis.evaluate(
        engine_specs=specs,
        max_tension_force_n=15584.0,
        rpm=6600.0,
        bolt_key="M8_12.9",
    )

    assert bolt_res.number_of_bolts == 2
    assert bolt_res.preload_force_f0_n > 20000.0
    assert bolt_res.tightening_torque_nm > 25.0 and bolt_res.tightening_torque_nm < 45.0
    assert bolt_res.safety_factor_separation >= 1.50
    assert bolt_res.safety_factor_yielding >= 1.25
    assert bolt_res.safety_factor_fatigue >= 1.50
    assert bolt_res.is_safe is True
