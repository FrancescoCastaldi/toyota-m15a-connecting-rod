"""
Buckling Instability (Carico di Punta) Analysis Module for Connecting Rod.

Calculates critical buckling loads and safety factors using:
- Euler theory (elastic buckling)
- Rankine-Gordon empirical formulation (elasto-plastic transition)
- Tetmajer formulation for low-to-medium slenderness ratios
in both oscillation plane (xy) and transverse plane (xz).
"""

from dataclasses import dataclass
from typing import Dict, Any
import numpy as np
from .materials import Material
from .shank_sizing import ShankGeometry


@dataclass
class BucklingPlaneResult:
    plane_name: str
    effective_length_factor: float
    effective_length_m: float
    moment_of_inertia_m4: float
    radius_of_gyration_m: float
    slenderness_lambda: float
    euler_critical_force_n: float
    euler_critical_stress_mpa: float
    rankine_critical_force_n: float
    rankine_critical_stress_mpa: float
    tetmajer_critical_stress_mpa: float
    tetmajer_critical_force_n: float
    governing_critical_force_n: float
    safety_factor_euler: float
    safety_factor_rankine: float
    safety_factor_governing: float
    is_safe: bool


@dataclass
class BucklingSummary:
    plane_x: BucklingPlaneResult
    plane_y: BucklingPlaneResult
    min_safety_factor: float
    critical_plane: str
    is_buckling_safe: bool


class BucklingAnalysis:
    """Evaluates stability against column buckling under peak compression force."""

    @staticmethod
    def evaluate(
        geometry: ShankGeometry,
        connecting_rod_length_m: float,
        max_compression_force_n: float,
        material: Material,
        effective_length_factor_y: float = 0.60,
        min_allowed_safety_factor: float = 2.5,
    ) -> BucklingSummary:
        """
        Analyzes buckling in:
        - Plane X (xy oscillation plane): pinned-pinned, k_x = 1.0, L_0x = L
        - Plane Y (xz transverse plane): partially clamped by bearing journals, k_y = 0.60 (conservative)
        """
        L = connecting_rod_length_m
        E = material.young_modulus_pa
        Rp = material.yield_strength_pa
        A = geometry.area_m2
        Fc = max_compression_force_n

        # --- Plane X (Oscillation Plane: Bending about xx axis, resisting via I_xx) ---
        kx = 1.0  # Pinned-pinned
        l0_x = kx * L
        I_xx = geometry.moment_inertia_xx_m4
        ix = geometry.radius_gyration_x_m
        lambda_x = l0_x / ix

        # Euler
        P_cr_euler_x = (np.pi ** 2) * E * I_xx / (l0_x ** 2)
        sigma_cr_euler_x_mpa = (P_cr_euler_x / A) / 1e6

        # Rankine constant a = Rp / (pi^2 * E)
        a_rankine = Rp / ((np.pi ** 2) * E)
        P_cr_rankine_x = (Rp * A) / (1.0 + a_rankine * (lambda_x ** 2))
        sigma_cr_rankine_x_mpa = (P_cr_rankine_x / A) / 1e6

        # Tetmajer empirical formula scaled to material yield (for structural steels)
        # sigma_cr_tetmajer = Rp * (1.0 - 0.0035 * lambda) if lambda < lambda_lim else Euler
        lambda_lim = np.pi * np.sqrt(E / Rp)
        if lambda_x < lambda_lim:
            sigma_cr_tet_x_mpa = (material.yield_strength_mpa * (1.0 - 0.0032 * lambda_x))
        else:
            sigma_cr_tet_x_mpa = sigma_cr_euler_x_mpa
        P_cr_tet_x = sigma_cr_tet_x_mpa * 1e6 * A

        # Governing is Rankine (most conservative and realistic for intermediate slenderness)
        P_gov_x = min(P_cr_euler_x, P_cr_rankine_x)
        n_euler_x = P_cr_euler_x / Fc
        n_rankine_x = P_cr_rankine_x / Fc
        n_gov_x = P_gov_x / Fc

        res_x = BucklingPlaneResult(
            plane_name="Oscillation Plane (xy - Bending about xx)",
            effective_length_factor=kx,
            effective_length_m=l0_x,
            moment_of_inertia_m4=I_xx,
            radius_of_gyration_m=ix,
            slenderness_lambda=lambda_x,
            euler_critical_force_n=P_cr_euler_x,
            euler_critical_stress_mpa=sigma_cr_euler_x_mpa,
            rankine_critical_force_n=P_cr_rankine_x,
            rankine_critical_stress_mpa=sigma_cr_rankine_x_mpa,
            tetmajer_critical_stress_mpa=sigma_cr_tet_x_mpa,
            tetmajer_critical_force_n=P_cr_tet_x,
            governing_critical_force_n=P_gov_x,
            safety_factor_euler=n_euler_x,
            safety_factor_rankine=n_rankine_x,
            safety_factor_governing=n_gov_x,
            is_safe=bool(n_gov_x >= min_allowed_safety_factor),
        )

        # --- Plane Y (Transverse Plane: Bending about yy axis, resisting via I_yy) ---
        ky = effective_length_factor_y  # Guided/clamped by journal pins
        l0_y = ky * L
        I_yy = geometry.moment_inertia_yy_m4
        iy = geometry.radius_gyration_y_m
        lambda_y = l0_y / iy

        # Euler
        P_cr_euler_y = (np.pi ** 2) * E * I_yy / (l0_y ** 2)
        sigma_cr_euler_y_mpa = (P_cr_euler_y / A) / 1e6

        # Rankine
        P_cr_rankine_y = (Rp * A) / (1.0 + a_rankine * (lambda_y ** 2))
        sigma_cr_rankine_y_mpa = (P_cr_rankine_y / A) / 1e6

        # Tetmajer
        if lambda_y < lambda_lim:
            sigma_cr_tet_y_mpa = (material.yield_strength_mpa * (1.0 - 0.0032 * lambda_y))
        else:
            sigma_cr_tet_y_mpa = sigma_cr_euler_y_mpa
        P_cr_tet_y = sigma_cr_tet_y_mpa * 1e6 * A

        P_gov_y = min(P_cr_euler_y, P_cr_rankine_y)
        n_euler_y = P_cr_euler_y / Fc
        n_rankine_y = P_cr_rankine_y / Fc
        n_gov_y = P_gov_y / Fc

        res_y = BucklingPlaneResult(
            plane_name="Transverse Plane (xz - Bending about yy)",
            effective_length_factor=ky,
            effective_length_m=l0_y,
            moment_of_inertia_m4=I_yy,
            radius_of_gyration_m=iy,
            slenderness_lambda=lambda_y,
            euler_critical_force_n=P_cr_euler_y,
            euler_critical_stress_mpa=sigma_cr_euler_y_mpa,
            rankine_critical_force_n=P_cr_rankine_y,
            rankine_critical_stress_mpa=sigma_cr_rankine_y_mpa,
            tetmajer_critical_stress_mpa=sigma_cr_tet_y_mpa,
            tetmajer_critical_force_n=P_cr_tet_y,
            governing_critical_force_n=P_gov_y,
            safety_factor_euler=n_euler_y,
            safety_factor_rankine=n_rankine_y,
            safety_factor_governing=n_gov_y,
            is_safe=bool(n_gov_y >= min_allowed_safety_factor),
        )

        min_n = min(n_gov_x, n_gov_y)
        crit_plane = "Plane X (Oscillation)" if n_gov_x <= n_gov_y else "Plane Y (Transverse)"

        return BucklingSummary(
            plane_x=res_x,
            plane_y=res_y,
            min_safety_factor=min_n,
            critical_plane=crit_plane,
            is_buckling_safe=bool(min_n >= min_allowed_safety_factor),
        )
