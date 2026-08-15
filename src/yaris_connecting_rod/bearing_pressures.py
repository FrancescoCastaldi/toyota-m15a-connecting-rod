"""
Bearing Pressure and Hydrodynamic Tribological Verification Module.

Computes projected area contact pressures and (p * v) factors for:
- Small end bushing (Piede di biella - spinotto)
- Big end hydrodynamic bearing shells (Testa di biella - perno di manovella)
"""

from dataclasses import dataclass
import numpy as np
from .engine_specs import EngineSpecs


@dataclass
class SmallEndBearingResult:
    pin_diameter_mm: float
    bearing_width_mm: float
    projected_area_mm2: float
    max_pressure_mpa: float
    max_allowable_pressure_mpa: float
    safety_factor_pressure: float
    oscillation_angle_deg: float
    mean_sliding_velocity_m_s: float
    pv_factor_mpa_m_s: float
    is_safe: bool


@dataclass
class BigEndBearingResult:
    crankpin_diameter_mm: float
    bearing_width_mm: float
    projected_area_mm2: float
    max_combustion_pressure_mpa: float
    max_inertia_tension_pressure_mpa: float
    max_allowable_pressure_mpa: float
    safety_factor_combustion: float
    safety_factor_inertia: float
    journal_sliding_velocity_m_s: float
    pv_factor_mpa_m_s: float
    is_safe: bool


@dataclass
class BearingVerificationSummary:
    small_end: SmallEndBearingResult
    big_end: BigEndBearingResult
    is_all_bearings_safe: bool


class BearingPressureAnalysis:
    """Evaluates specific contact pressures on engine bearings."""

    @staticmethod
    def evaluate(
        specs: EngineSpecs,
        max_compression_force_n: float,
        max_tension_force_n: float,
        rpm: float,
        allowable_pressure_small_end_mpa: float = 70.0,
        allowable_pressure_big_end_mpa: float = 38.0,
    ) -> BearingVerificationSummary:
        """
        Evaluates small end and big end bearing pressures against automotive design thresholds.
        """
        # 1. Small End
        d_pin = specs.piston_pin_diameter_mm
        b_pin = specs.piston_pin_bearing_width_mm
        A_proj_pin = d_pin * b_pin  # mm^2

        p_pin_max = (max_compression_force_n / A_proj_pin) / 1.0  # N/mm^2 = MPa
        n_pin = allowable_pressure_small_end_mpa / p_pin_max if p_pin_max > 0 else 999.0

        # Small end mean velocity (oscillating motion)
        # beta_max = arcsin(lambda)
        beta_max_rad = np.arcsin(specs.lambda_ratio)
        beta_max_deg = np.degrees(beta_max_rad)
        v_pin_mean = (4.0 * beta_max_rad * (d_pin / 2000.0) * rpm) / 60.0  # m/s
        pv_pin = p_pin_max * v_pin_mean

        small_res = SmallEndBearingResult(
            pin_diameter_mm=d_pin,
            bearing_width_mm=b_pin,
            projected_area_mm2=A_proj_pin,
            max_pressure_mpa=p_pin_max,
            max_allowable_pressure_mpa=allowable_pressure_small_end_mpa,
            safety_factor_pressure=n_pin,
            oscillation_angle_deg=beta_max_deg,
            mean_sliding_velocity_m_s=v_pin_mean,
            pv_factor_mpa_m_s=pv_pin,
            is_safe=bool(n_pin >= 1.0),
        )

        # 2. Big End
        d_crank = specs.crankpin_diameter_mm
        b_crank = specs.crankpin_bearing_width_mm
        A_proj_crank = d_crank * b_crank  # mm^2

        p_crank_comb = (max_compression_force_n / A_proj_crank)  # MPa
        n_crank_comb = allowable_pressure_big_end_mpa / p_crank_comb if p_crank_comb > 0 else 999.0

        # Rotating inertia of big end adds to tension load on crankpin
        omega = (2.0 * np.pi * rpm) / 60.0
        F_rot = specs.rod_rotating_mass_kg * specs.crank_radius_m * (omega ** 2)
        total_tension_crank = max_tension_force_n + F_rot
        p_crank_tens = total_tension_crank / A_proj_crank
        n_crank_tens = allowable_pressure_big_end_mpa / p_crank_tens if p_crank_tens > 0 else 999.0

        # Crankpin continuous sliding velocity
        v_crank = (np.pi * (d_crank / 1000.0) * rpm) / 60.0  # m/s
        pv_crank = ((p_crank_comb + p_crank_tens) / 2.0) * v_crank

        big_res = BigEndBearingResult(
            crankpin_diameter_mm=d_crank,
            bearing_width_mm=b_crank,
            projected_area_mm2=A_proj_crank,
            max_combustion_pressure_mpa=p_crank_comb,
            max_inertia_tension_pressure_mpa=p_crank_tens,
            max_allowable_pressure_mpa=allowable_pressure_big_end_mpa,
            safety_factor_combustion=n_crank_comb,
            safety_factor_inertia=n_crank_tens,
            journal_sliding_velocity_m_s=v_crank,
            pv_factor_mpa_m_s=pv_crank,
            is_safe=bool(n_crank_comb >= 1.0 and n_crank_tens >= 1.0),
        )

        return BearingVerificationSummary(
            small_end=small_res,
            big_end=big_res,
            is_all_bearings_safe=bool(small_res.is_safe and big_res.is_safe),
        )
