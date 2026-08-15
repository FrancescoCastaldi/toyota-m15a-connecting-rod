"""
Connecting Rod Shank (Fusto di Biella) Cross-Section Sizing Module.

Calculates geometric, inertial, and stress properties of the standard
automotive I-beam (doppio T) section.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import numpy as np
from .materials import Material


@dataclass
class ShankGeometry:
    height_H_mm: float      # Total height in oscillation plane (x-axis)
    width_B_mm: float       # Flange width in transverse plane (y-axis)
    web_thickness_s_mm: float   # Web thickness (anima)
    flange_thickness_t_mm: float  # Flange thickness (ali)

    @property
    def height_H_m(self) -> float:
        return self.height_H_mm / 1000.0

    @property
    def width_B_m(self) -> float:
        return self.width_B_mm / 1000.0

    @property
    def web_thickness_s_m(self) -> float:
        return self.web_thickness_s_mm / 1000.0

    @property
    def flange_thickness_t_m(self) -> float:
        return self.flange_thickness_t_mm / 1000.0

    @property
    def area_m2(self) -> float:
        """Cross sectional area A = B*H - (B - s)*(H - 2t)."""
        H = self.height_H_m
        B = self.width_B_m
        s = self.web_thickness_s_m
        t = self.flange_thickness_t_m
        return B * H - (B - s) * (H - 2.0 * t)

    @property
    def area_mm2(self) -> float:
        return self.area_m2 * 1e6

    @property
    def moment_inertia_xx_m4(self) -> float:
        """Moment of inertia I_xx (bending in oscillation plane xy)."""
        H = self.height_H_m
        B = self.width_B_m
        s = self.web_thickness_s_m
        t = self.flange_thickness_t_m
        return (B * (H ** 3) - (B - s) * ((H - 2.0 * t) ** 3)) / 12.0

    @property
    def moment_inertia_yy_m4(self) -> float:
        """Moment of inertia I_yy (bending in transverse plane xz)."""
        H = self.height_H_m
        B = self.width_B_m
        s = self.web_thickness_s_m
        t = self.flange_thickness_t_m
        return (2.0 * t * (B ** 3) + (H - 2.0 * t) * (s ** 3)) / 12.0

    @property
    def section_modulus_xx_m3(self) -> float:
        """Section modulus W_xx = 2 * I_xx / H."""
        return 2.0 * self.moment_inertia_xx_m4 / self.height_H_m

    @property
    def section_modulus_yy_m3(self) -> float:
        """Section modulus W_yy = 2 * I_yy / B."""
        return 2.0 * self.moment_inertia_yy_m4 / self.width_B_m

    @property
    def radius_gyration_x_m(self) -> float:
        """Radius of gyration i_x = sqrt(I_xx / A)."""
        return np.sqrt(self.moment_inertia_xx_m4 / self.area_m2)

    @property
    def radius_gyration_y_m(self) -> float:
        """Radius of gyration i_y = sqrt(I_yy / A)."""
        return np.sqrt(self.moment_inertia_yy_m4 / self.area_m2)

    @property
    def inertia_ratio(self) -> float:
        """Ratio I_xx / I_yy (ideal between 3.0 and 4.5 for equal buckling safety)."""
        return self.moment_inertia_xx_m4 / self.moment_inertia_yy_m4


@dataclass
class ShankStressResults:
    geometry: ShankGeometry
    sigma_compression_mpa: float
    sigma_tension_mpa: float
    bending_stress_transverse_mpa: float
    sigma_combined_max_mpa: float
    yield_safety_compression: float
    yield_safety_tension: float
    mass_shank_kg: float


class ShankSizing:
    """Performs geometric sizing, section properties, and nominal stress calculations."""

    @staticmethod
    def calculate_stresses(
        geometry: ShankGeometry,
        max_compression_force_n: float,
        max_tension_force_n: float,
        connecting_rod_length_m: float,
        crank_radius_m: float,
        max_angular_velocity_rad_s: float,
        material: Material,
    ) -> ShankStressResults:
        """
        Calculates direct compression, direct tension, and transverse bending inertia stresses.
        """
        A = geometry.area_m2
        W_xx = geometry.section_modulus_xx_m3
        rho = material.density_kg_m3

        # Direct stresses
        sigma_c = (max_compression_force_n / A) / 1e6
        sigma_t = (max_tension_force_n / A) / 1e6

        # Shank mass estimate
        shank_mass = rho * A * connecting_rod_length_m

        # Transverse inertia bending moment at max lateral acceleration (approx at theta ~ 90 deg)
        # M_b_max = (sqrt(3) / 27) * m_shank * r * omega^2 * L
        omega = max_angular_velocity_rad_s
        M_b_max = (np.sqrt(3.0) / 27.0) * shank_mass * crank_radius_m * (omega ** 2) * connecting_rod_length_m
        sigma_b = (M_b_max / W_xx) / 1e6

        sigma_combined = sigma_c + sigma_b

        # Safety factors against yielding
        n_yield_c = material.yield_strength_mpa / sigma_combined if sigma_combined > 0 else 999.0
        n_yield_t = material.yield_strength_mpa / sigma_t if sigma_t > 0 else 999.0

        return ShankStressResults(
            geometry=geometry,
            sigma_compression_mpa=sigma_c,
            sigma_tension_mpa=sigma_t,
            bending_stress_transverse_mpa=sigma_b,
            sigma_combined_max_mpa=sigma_combined,
            yield_safety_compression=n_yield_c,
            yield_safety_tension=n_yield_t,
            mass_shank_kg=shank_mass,
        )

    @staticmethod
    def create_optimal_geometry_for_m15a() -> ShankGeometry:
        """
        Generates standard well-proportioned I-beam geometry suited for Toyota M15A 1.5L.
        H = 24.5 mm, B = 13.5 mm, s = 3.2 mm, t = 4.0 mm
        """
        return ShankGeometry(
            height_H_mm=24.5,
            width_B_mm=13.5,
            web_thickness_s_mm=3.2,
            flange_thickness_t_mm=4.0,
        )
