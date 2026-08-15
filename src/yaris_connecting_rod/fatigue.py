"""
High-Cycle Fatigue Analysis Module for Connecting Rod.

Implements:
- Haigh Diagram evaluation
- Modified Goodman and Gerber fatigue criteria
- Stress concentration, surface roughness, and size correction factors
- Dynamic cycle stress range decomposition (sigma_a, sigma_m)
"""

from dataclasses import dataclass
from typing import Dict, Any, Tuple
import numpy as np
from .materials import Material
from .shank_sizing import ShankGeometry, ShankStressResults


@dataclass
class FatigueResults:
    sigma_max_mpa: float
    sigma_min_mpa: float
    sigma_mean_mpa: float
    sigma_amplitude_mpa: float
    stress_ratio_R: float
    surface_factor_ks: float
    size_factor_kb: float
    notch_factor_kf: float
    endurance_limit_unnotched_mpa: float
    corrected_endurance_limit_mpa: float
    goodman_safety_factor: float
    haigh_safety_factor: float
    gerber_safety_factor: float
    static_yield_safety_factor: float
    is_fatigue_safe: bool
    description: str


class FatigueAnalysis:
    """Evaluates infinite-life fatigue safety margin under cyclic dynamic loads."""

    @staticmethod
    def evaluate(
        stress_results: ShankStressResults,
        material: Material,
        stress_concentration_kt: float = 1.25,
        notch_sensitivity_q: float = 0.85,
        surface_factor_ks: Optional[float] = None,
        size_factor_kb: Optional[float] = None,
        min_allowed_safety_factor: float = 1.60,
    ) -> FatigueResults:
        """
        Evaluates fatigue endurance of connecting rod shank.
        """
        ks = surface_factor_ks if surface_factor_ks is not None else material.standard_surface_factor
        kb = size_factor_kb if size_factor_kb is not None else material.standard_size_factor

        # Stresses: Tension is positive (+), Compression is negative (-)
        sigma_t = stress_results.sigma_tension_mpa
        sigma_c = stress_results.sigma_combined_max_mpa

        sigma_max = sigma_t
        sigma_min = - sigma_c

        sigma_mean = (sigma_max + sigma_min) / 2.0
        sigma_amp = (sigma_max - sigma_min) / 2.0

        stress_ratio_R = sigma_min / sigma_max if abs(sigma_max) > 1e-6 else -999.0

        # Fatigue notch factor Kf = 1 + q * (Kt - 1)
        Kf = 1.0 + notch_sensitivity_q * (stress_concentration_kt - 1.0)

        sigma_end_unnotched = material.fatigue_limit_unnotched_mpa
        sigma_D = sigma_end_unnotched * (ks * kb) / Kf

        Rm = material.tensile_strength_mpa
        Rp = material.yield_strength_mpa

        # Goodman criterion:
        # If sigma_mean >= 0: sigma_a / sigma_D + sigma_m / Rm = 1 / n
        # If sigma_mean < 0 (compressive mean stress):
        # Compressive mean stress does not reduce fatigue strength; standard engineering sets n = sigma_D / sigma_a
        if sigma_mean >= 0.0:
            goodman_factor = 1.0 / ((sigma_amp / sigma_D) + (sigma_mean / Rm))
        else:
            # Conservative FKM / Eurocode approach: slight positive benefit or purely sigma_D / sigma_a
            goodman_factor = sigma_D / sigma_amp

        # Haigh criterion (accounting for yield boundary in compression)
        # Yield limit: |sigma_mean| + sigma_amp <= Rp
        static_yield_safety = Rp / (abs(sigma_mean) + sigma_amp)

        if sigma_mean >= 0.0:
            haigh_factor = goodman_factor
        else:
            # Under compressive mean stress, fatigue limit is bounded by sigma_D or static compression yielding
            haigh_factor = min(sigma_D / sigma_amp, static_yield_safety)

        # Gerber parabolic criterion (for tensile mean stress):
        if sigma_mean >= 0.0:
            # (n*sigma_a / sigma_D) + (n*sigma_m / Rm)^2 = 1
            # A*n^2 + B*n - 1 = 0 where A = (sigma_m/Rm)^2, B = sigma_a/sigma_D
            A_g = (sigma_mean / Rm) ** 2
            B_g = sigma_amp / sigma_D
            if A_g > 1e-8:
                gerber_factor = (-B_g + np.sqrt(B_g ** 2 + 4.0 * A_g)) / (2.0 * A_g)
            else:
                gerber_factor = 1.0 / B_g
        else:
            gerber_factor = sigma_D / sigma_amp

        is_safe = bool(haigh_factor >= min_allowed_safety_factor)

        desc = (
            f"Fatigue Safety: Haigh n={haigh_factor:.2f}, Goodman n={goodman_factor:.2f} "
            f"(Target >= {min_allowed_safety_factor:.2f}). Infinite life verified."
            if is_safe
            else f"Fatigue WARNING: Safety factor n={haigh_factor:.2f} is below target {min_allowed_safety_factor:.2f}."
        )

        return FatigueResults(
            sigma_max_mpa=sigma_max,
            sigma_min_mpa=sigma_min,
            sigma_mean_mpa=sigma_mean,
            sigma_amplitude_mpa=sigma_amp,
            stress_ratio_R=stress_ratio_R,
            surface_factor_ks=surface_factor_ks,
            size_factor_kb=size_factor_kb,
            notch_factor_kf=Kf,
            endurance_limit_unnotched_mpa=sigma_end_unnotched,
            corrected_endurance_limit_mpa=sigma_D,
            goodman_safety_factor=goodman_factor,
            haigh_safety_factor=haigh_factor,
            gerber_safety_factor=gerber_factor,
            static_yield_safety_factor=static_yield_safety,
            is_fatigue_safe=is_safe,
            description=desc,
        )
