"""
Big End Cap Bolts (Viti di Biella) Sizing and Verification Module.

Computes:
- Peak inertia tensile separation force on bearing cap at max RPM
- Bolt preload force (F_0) and tightening torque (M_t)
- Joint load partitioning (stiffness factor Phi)
- Safety factors against joint separation, yielding, and fatigue
"""

from dataclasses import dataclass
from typing import Dict, Any
import numpy as np
from .engine_specs import EngineSpecs


@dataclass
class BoltSpecs:
    thread_designation: str
    nominal_diameter_mm: float
    pitch_mm: float
    stress_area_mm2: float
    strength_class: str
    yield_strength_mpa: float
    tensile_strength_mpa: float
    fatigue_limit_mpa: float
    tightening_friction_coeff: float = 0.15


@dataclass
class BoltResults:
    specs: BoltSpecs
    number_of_bolts: int
    max_cap_inertia_force_total_n: float
    external_force_per_bolt_n: float
    preload_force_f0_n: float
    tightening_torque_nm: float
    joint_load_factor_phi: float
    max_bolt_operating_force_n: float
    min_residual_clamping_force_n: float
    max_operating_stress_mpa: float
    stress_amplitude_mpa: float
    stress_mean_mpa: float
    safety_factor_yielding: float
    safety_factor_separation: float
    safety_factor_fatigue: float
    is_safe: bool


class BoltAnalysis:
    """Performs VDI 2230-inspired bolt sizing and joint security verification."""

    STANDARD_BOLTS: Dict[str, BoltSpecs] = {
        "M8_10.9": BoltSpecs(
            thread_designation="M8x1.0",
            nominal_diameter_mm=8.0,
            pitch_mm=1.0,
            stress_area_mm2=39.2,
            strength_class="10.9",
            yield_strength_mpa=900.0,
            tensile_strength_mpa=1000.0,
            fatigue_limit_mpa=60.0,
        ),
        "M8_12.9": BoltSpecs(
            thread_designation="M8x1.0",
            nominal_diameter_mm=8.0,
            pitch_mm=1.0,
            stress_area_mm2=39.2,
            strength_class="12.9",
            yield_strength_mpa=1080.0,
            tensile_strength_mpa=1200.0,
            fatigue_limit_mpa=75.0,
        ),
        "M9_10.9": BoltSpecs(
            thread_designation="M9x1.0",
            nominal_diameter_mm=9.0,
            pitch_mm=1.0,
            stress_area_mm2=50.3,
            strength_class="10.9",
            yield_strength_mpa=900.0,
            tensile_strength_mpa=1000.0,
            fatigue_limit_mpa=60.0,
        ),
        "M9_12.9": BoltSpecs(
            thread_designation="M9x1.0",
            nominal_diameter_mm=9.0,
            pitch_mm=1.0,
            stress_area_mm2=50.3,
            strength_class="12.9",
            yield_strength_mpa=1080.0,
            tensile_strength_mpa=1200.0,
            fatigue_limit_mpa=75.0,
        ),
    }

    @classmethod
    def evaluate(
        cls,
        engine_specs: EngineSpecs,
        max_tension_force_n: float,
        rpm: float,
        bolt_key: str = "M8_12.9",
        number_of_bolts: int = 2,
        joint_load_factor_phi: float = 0.18,
        preload_yield_ratio: float = 0.65,
    ) -> BoltResults:
        """
        Evaluates connecting rod cap bolts against separation, yielding, and fatigue.
        """
        bolt = cls.STANDARD_BOLTS.get(bolt_key, cls.STANDARD_BOLTS["M8_12.9"])

        # Inertia force of big end cap itself at crankpin
        omega = (2.0 * np.pi * rpm) / 60.0
        m_cap = engine_specs.rod_rotating_mass_kg * 0.40  # ~40% of rotating mass in cap
        F_cap_rot = m_cap * engine_specs.crank_radius_m * (omega ** 2)

        # Total separation load at TDC overlap
        F_ext_total = max_tension_force_n + F_cap_rot
        F_e = F_ext_total / float(number_of_bolts)

        # Preload force F0 target (e.g. 65% of yield capacity)
        F_yield = bolt.yield_strength_mpa * bolt.stress_area_mm2
        F_0 = preload_yield_ratio * F_yield

        # Ensure F_0 is at least 1.8 * (1 - phi) * F_e to prevent separation
        min_f0_for_sep = 1.8 * (1.0 - joint_load_factor_phi) * F_e
        F_0 = max(F_0, min_f0_for_sep)

        # Maximum bolt operating tension: F_bolt_max = F_0 + phi * F_e
        F_bolt_max = F_0 + joint_load_factor_phi * F_e

        # Residual clamping force on parting line: F_clamp = F_0 - (1 - phi) * F_e
        F_clamp_min = F_0 - (1.0 - joint_load_factor_phi) * F_e

        # Operating stress
        sigma_op = F_bolt_max / bolt.stress_area_mm2

        # Fatigue stress components
        # Dynamic alternating load on bolt is only phi * F_e / 2
        sigma_amp = (joint_load_factor_phi * F_e) / (2.0 * bolt.stress_area_mm2)
        sigma_mean = (F_0 + (joint_load_factor_phi * F_e) / 2.0) / bolt.stress_area_mm2

        # Safety factors
        n_yield = bolt.yield_strength_mpa / sigma_op
        n_sep = F_0 / ((1.0 - joint_load_factor_phi) * F_e) if F_e > 0 else 999.0
        n_fat = bolt.fatigue_limit_mpa / sigma_amp if sigma_amp > 0 else 999.0

        # Tightening torque M_t = K * F_0 * d
        # K ~ 0.16 for lubricated engine bolts
        K = 0.16
        M_t = K * F_0 * (bolt.nominal_diameter_mm / 1000.0)

        is_safe = bool(n_yield >= 1.25 and n_sep >= 1.50 and n_fat >= 1.50)

        return BoltResults(
            specs=bolt,
            number_of_bolts=number_of_bolts,
            max_cap_inertia_force_total_n=F_ext_total,
            external_force_per_bolt_n=F_e,
            preload_force_f0_n=F_0,
            tightening_torque_nm=M_t,
            joint_load_factor_phi=joint_load_factor_phi,
            max_bolt_operating_force_n=F_bolt_max,
            min_residual_clamping_force_n=F_clamp_min,
            max_operating_stress_mpa=sigma_op,
            stress_amplitude_mpa=sigma_amp,
            stress_mean_mpa=sigma_mean,
            safety_factor_yielding=n_yield,
            safety_factor_separation=n_sep,
            safety_factor_fatigue=n_fat,
            is_safe=is_safe,
        )
