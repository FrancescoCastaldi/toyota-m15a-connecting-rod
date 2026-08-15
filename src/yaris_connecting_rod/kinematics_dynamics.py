"""
Kinematics and Dynamics Module for Toyota Yaris Mk4 Connecting Rod.

Computes:
- Slider-crank kinematics (displacement, velocity, acceleration)
- 4-stroke indicator cycle pressure p(theta)
- Piston gas forces F_gas(theta)
- Reciprocating inertia forces F_in(theta)
- Total connecting rod axial load F_rod(theta)
- Normal cylinder side thrust F_N(theta)
- Crankshaft indicated instantaneous torque T(theta)
"""

from dataclasses import dataclass
from typing import Tuple, Dict, Any
import numpy as np
from .engine_specs import EngineSpecs


@dataclass
class DynamicResults:
    theta_deg: np.ndarray
    theta_rad: np.ndarray
    piston_displacement_m: np.ndarray
    piston_velocity_m_s: np.ndarray
    piston_acceleration_m_s2: np.ndarray
    gas_pressure_mpa: np.ndarray
    gas_force_n: np.ndarray
    inertia_force_rec_n: np.ndarray
    total_piston_force_n: np.ndarray
    rod_axial_force_n: np.ndarray
    normal_wall_force_n: np.ndarray
    tangential_force_n: np.ndarray
    instantaneous_torque_nm: np.ndarray
    max_compression_force_n: float
    max_tension_force_n: float
    max_lateral_force_n: float
    peak_pressure_mpa: float
    rpm: float


class KinematicsDynamics:
    """Analytical solver for connecting rod kinematics and dynamic loads."""

    def __init__(self, specs: EngineSpecs):
        self.specs = specs

    def solve(
        self,
        rpm: float,
        num_points: int = 720,
        atmospheric_pressure_mpa: float = 0.1013,
    ) -> DynamicResults:
        """
        Solves complete 720-degree (4-stroke) thermodynamic and dynamic cycle.
        """
        r = self.specs.crank_radius_m
        L = self.specs.connecting_rod_length_m
        lam = self.specs.lambda_ratio
        Ap = self.specs.piston_area_m2
        m_rec = self.specs.total_reciprocating_mass_kg

        omega = (2.0 * np.pi * rpm) / 60.0

        # Theta from 0 to 720 degrees (4-stroke cycle)
        theta_deg = np.linspace(0.0, 720.0, num_points, endpoint=False)
        theta_rad = np.radians(theta_deg)

        # Obliquity angle beta
        sin_beta = lam * np.sin(theta_rad)
        # Numerical protection against |sin_beta| > 1
        sin_beta = np.clip(sin_beta, -0.999999, 0.999999)
        cos_beta = np.sqrt(1.0 - sin_beta ** 2)
        tan_beta = sin_beta / cos_beta

        # Kinematics
        # x(theta) displacement from TDC: x=0 at TDC
        x = r * ((1.0 - np.cos(theta_rad)) + (1.0 / lam) * (1.0 - cos_beta))
        # v(theta)
        v = r * omega * (np.sin(theta_rad) + (lam * np.sin(2.0 * theta_rad)) / (2.0 * cos_beta))
        # a(theta) exact acceleration
        term_num = lam * np.cos(2.0 * theta_rad) + (lam ** 3) * (np.sin(theta_rad) ** 4)
        term_den = cos_beta ** 3
        a = r * (omega ** 2) * (np.cos(theta_rad) + term_num / term_den)

        # Gas Pressure Model p(theta) across 4 strokes:
        # Stroke 1: Intake (0 to 180 deg) -> ~ 0.10 MPa
        # Stroke 2: Compression (180 to 360 deg) -> polytropic compression
        # Stroke 3: Combustion & Expansion (360 to 540 deg) -> peak at 360 + angle_peak_pressure_deg, then expansion
        # Stroke 4: Exhaust (540 to 720 deg) -> ~ 0.11 MPa
        p_gas = np.full_like(theta_deg, atmospheric_pressure_mpa)

        # Clearance volume and cylinder volume function
        eps = self.specs.compression_ratio
        V_disp = self.specs.unit_displacement_m3
        V_c = V_disp / (eps - 1.0)
        V_theta = V_c + Ap * x

        p_0 = atmospheric_pressure_mpa
        p_peak = self.specs.peak_combustion_pressure_mpa
        kc = self.specs.polytropic_exponent_compression
        ke = self.specs.polytropic_exponent_expansion
        theta_peak = 360.0 + self.specs.angle_peak_pressure_deg

        for i, th in enumerate(theta_deg):
            if 0.0 <= th < 180.0:
                # Intake
                p_gas[i] = p_0 * 0.98
            elif 180.0 <= th < 360.0:
                # Compression
                p_gas[i] = p_0 * ((V_c + V_disp) / V_theta[i]) ** kc
            elif 360.0 <= th <= theta_peak:
                # Rapid combustion pressure rise
                p_comp_tdc = p_0 * (eps ** kc)
                progress = (th - 360.0) / (theta_peak - 360.0)
                # S-curve transition
                s_curve = 3.0 * (progress ** 2) - 2.0 * (progress ** 3)
                p_gas[i] = p_comp_tdc + (p_peak - p_comp_tdc) * s_curve
            elif theta_peak < th < 540.0:
                # Expansion
                V_at_peak = V_c + Ap * x[i]
                p_gas[i] = p_peak * (V_theta[np.argmin(np.abs(theta_deg - theta_peak))] / V_theta[i]) ** ke
            else:
                # Exhaust (540 to 720)
                p_gas[i] = p_0 * 1.08

        # Forces in Newtons
        # Gas Force on Piston Crown
        F_gas = (p_gas - atmospheric_pressure_mpa) * 1e6 * Ap

        # Reciprocating Inertia Force: F_in = - m_rec * a
        F_in_rec = - m_rec * a

        # Total axial force on piston pin (positive downwards towards crank)
        F_piston_total = F_gas + F_in_rec

        # Rod Axial Force F_rod: F_rod = F_piston_total / cos_beta
        # Positive = Compression on connecting rod, Negative = Tension
        F_rod = F_piston_total / cos_beta

        # Normal side thrust force on cylinder wall: F_N = F_piston_total * tan_beta
        F_N = F_piston_total * tan_beta

        # Tangential crankpin force: F_T = F_piston_total * sin(theta + beta) / cos_beta
        sin_th_plus_beta = np.sin(theta_rad + np.arcsin(sin_beta))
        F_T = F_piston_total * (sin_th_plus_beta / cos_beta)

        # Instantaneous engine torque
        T_inst = F_T * r

        max_comp = float(np.max(F_rod))  # Peak compression force
        max_tens = float(np.abs(np.min(F_rod)))  # Peak tension force (inertia at TDC overlap)
        max_lateral = float(np.max(np.abs(F_N)))
        peak_p = float(np.max(p_gas))

        return DynamicResults(
            theta_deg=theta_deg,
            theta_rad=theta_rad,
            piston_displacement_m=x,
            piston_velocity_m_s=v,
            piston_acceleration_m_s2=a,
            gas_pressure_mpa=p_gas,
            gas_force_n=F_gas,
            inertia_force_rec_n=F_in_rec,
            total_piston_force_n=F_piston_total,
            rod_axial_force_n=F_rod,
            normal_wall_force_n=F_N,
            tangential_force_n=F_T,
            instantaneous_torque_nm=T_inst,
            max_compression_force_n=max_comp,
            max_tension_force_n=max_tens,
            max_lateral_force_n=max_lateral,
            peak_pressure_mpa=peak_p,
            rpm=rpm,
        )
