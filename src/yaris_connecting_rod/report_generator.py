"""
Report Generator Module for Toyota Yaris Mk4 Connecting Rod Engineering Calculations.

Produces formatted console tables, Markdown summaries, and LaTeX calculation appendices.
"""

from typing import Dict, Any, List
from tabulate import tabulate
from .engine_specs import EngineSpecs
from .materials import Material
from .kinematics_dynamics import DynamicResults
from .shank_sizing import ShankGeometry, ShankStressResults
from .buckling import BucklingSummary
from .fatigue import FatigueResults
from .bearing_pressures import BearingVerificationSummary
from .bolts import BoltResults


class ReportGenerator:
    """Generates structured engineering reports."""

    @staticmethod
    def generate_text_summary(
        engine_specs: EngineSpecs,
        material: Material,
        dynamic_results: DynamicResults,
        shank_geo: ShankGeometry,
        stress_results: ShankStressResults,
        buckling_results: BucklingSummary,
        fatigue_results: FatigueResults,
        bearing_results: BearingVerificationSummary,
        bolt_results: BoltResults,
    ) -> str:
        lines: List[str] = []

        lines.append("=" * 80)
        lines.append(f"  TOYOTA YARIS MK4 - ICE CONNECTING ROD DESIGN REPORT")
        lines.append(f"  Engine: {engine_specs.engine_name} | Material: {material.name}")
        lines.append("=" * 80)

        # 1. Engine & Kinematic Data
        engine_table = [
            ["Bore x Stroke", f"{engine_specs.bore_mm:.1f} mm x {engine_specs.stroke_mm:.1f} mm"],
            ["Displacement (Unit / Total)", f"{engine_specs.unit_displacement_cm3:.1f} cm3 / {engine_specs.unit_displacement_cm3*3:.1f} cm3"],
            ["Connecting Rod Length (L)", f"{engine_specs.connecting_rod_length_mm:.1f} mm (lambda = {engine_specs.lambda_ratio:.4f})"],
            ["Compression Ratio (eps)", f"{engine_specs.compression_ratio:.1f} : 1"],
            ["Max Speed (n_max)", f"{engine_specs.max_speed_rpm:.0f} rpm (omega = {engine_specs.max_angular_velocity_rad_s():.1f} rad/s)"],
            ["Peak Gas Pressure", f"{dynamic_results.peak_pressure_mpa:.2f} MPa ({dynamic_results.peak_pressure_mpa*10:.1f} bar)"],
            ["Total Reciprocating Mass", f"{engine_specs.total_reciprocating_mass_kg*1000:.1f} g"],
        ]
        lines.append("\n[1] ENGINE & THERMOMECHANICAL BOUNDARY CONDITIONS")
        lines.append(tabulate(engine_table, headers=["Parameter", "Value"], tablefmt="grid"))

        # 2. Dynamic Loads
        dynamic_table = [
            ["Peak Axial Compression Load (F_c,max)", f"{dynamic_results.max_compression_force_n:.1f} N ({dynamic_results.max_compression_force_n/1000:.2f} kN)"],
            ["Peak Axial Tension Load (F_t,max)", f"{dynamic_results.max_tension_force_n:.1f} N ({dynamic_results.max_tension_force_n/1000:.2f} kN)"],
            ["Peak Cylinder Wall Side Thrust (F_N,max)", f"{dynamic_results.max_lateral_force_n:.1f} N"],
        ]
        lines.append("\n[2] DYNAMIC LOADS AT CRITICAL CRANK ANGLES")
        lines.append(tabulate(dynamic_table, headers=["Load Component", "Magnitude"], tablefmt="grid"))

        # 3. Shank Geometry & Nominal Stresses
        shank_table = [
            ["Height H x Width B", f"{shank_geo.height_H_mm:.1f} mm x {shank_geo.width_B_mm:.1f} mm"],
            ["Web s x Flange t", f"{shank_geo.web_thickness_s_mm:.1f} mm x {shank_geo.flange_thickness_t_mm:.1f} mm"],
            ["Cross-Section Area (A)", f"{shank_geo.area_mm2:.2f} mm2"],
            ["Moments of Inertia (I_xx / I_yy)", f"{shank_geo.moment_inertia_xx_m4*1e12:.1f} mm4 / {shank_geo.moment_inertia_yy_m4*1e12:.1f} mm4"],
            ["Inertia Ratio (I_xx / I_yy)", f"{shank_geo.inertia_ratio:.2f}"],
            ["Direct Compression Stress (sigma_c)", f"{stress_results.sigma_compression_mpa:.1f} MPa"],
            ["Direct Tension Stress (sigma_t)", f"{stress_results.sigma_tension_mpa:.1f} MPa"],
            ["Transverse Inertia Bending (sigma_b)", f"{stress_results.bending_stress_transverse_mpa:.1f} MPa"],
            ["Combined Peak Stress (sigma_comb)", f"{stress_results.sigma_combined_max_mpa:.1f} MPa"],
            ["Static Yield Safety Factor (n_y)", f"{stress_results.yield_safety_compression:.2f}"],
        ]
        lines.append("\n[3] SHANK (FUSTO) GEOMETRY & STRESSES")
        lines.append(tabulate(shank_table, headers=["Property", "Value"], tablefmt="grid"))

        # 4. Buckling Verification
        buckling_table = [
            ["Plane X (Oscillation xy)", f"{buckling_results.plane_x.slenderness_lambda:.1f}", f"{buckling_results.plane_x.euler_critical_force_n/1000:.2f} kN", f"{buckling_results.plane_x.rankine_critical_force_n/1000:.2f} kN", f"{buckling_results.plane_x.safety_factor_governing:.2f}", "SAFE" if buckling_results.plane_x.is_safe else "FAIL"],
            ["Plane Y (Transverse xz)", f"{buckling_results.plane_y.slenderness_lambda:.1f}", f"{buckling_results.plane_y.euler_critical_force_n/1000:.2f} kN", f"{buckling_results.plane_y.rankine_critical_force_n/1000:.2f} kN", f"{buckling_results.plane_y.safety_factor_governing:.2f}", "SAFE" if buckling_results.plane_y.is_safe else "FAIL"],
        ]
        lines.append("\n[4] BUCKLING INSTABILITY (CARICO DI PUNTA)")
        lines.append(tabulate(buckling_table, headers=["Plane", "Slenderness (lambda)", "P_cr Euler", "P_cr Rankine", "Safety n", "Status"], tablefmt="grid"))

        # 5. Fatigue Analysis
        fatigue_table = [
            ["Stress Range (sigma_min / sigma_max)", f"{fatigue_results.sigma_min_mpa:.1f} MPa / +{fatigue_results.sigma_max_mpa:.1f} MPa"],
            ["Stress Components (sigma_m / sigma_a)", f"{fatigue_results.sigma_mean_mpa:.1f} MPa / {fatigue_results.sigma_amplitude_mpa:.1f} MPa"],
            ["Corrected Endurance Limit (sigma_D)", f"{fatigue_results.corrected_endurance_limit_mpa:.1f} MPa (Kf={fatigue_results.notch_factor_kf:.2f})"],
            ["Haigh Safety Factor (n_Haigh)", f"{fatigue_results.haigh_safety_factor:.2f}"],
            ["Goodman Safety Factor (n_Goodman)", f"{fatigue_results.goodman_safety_factor:.2f}"],
            ["Fatigue Status", "SAFE (Infinite Life)" if fatigue_results.is_fatigue_safe else "FAIL"],
        ]
        lines.append("\n[5] HIGH-CYCLE FATIGUE ENDURANCE (HAIGH & GOODMAN)")
        lines.append(tabulate(fatigue_table, headers=["Metric", "Value"], tablefmt="grid"))

        # 6. Bearing Contact Pressures
        bearing_table = [
            ["Small End (Spinotto)", f"d={bearing_results.small_end.pin_diameter_mm:.1f} mm, b={bearing_results.small_end.bearing_width_mm:.1f} mm", f"{bearing_results.small_end.max_pressure_mpa:.1f} MPa", f"{bearing_results.small_end.max_allowable_pressure_mpa:.1f} MPa", f"{bearing_results.small_end.safety_factor_pressure:.2f}", "SAFE" if bearing_results.small_end.is_safe else "FAIL"],
            ["Big End (Manovella)", f"d={bearing_results.big_end.crankpin_diameter_mm:.1f} mm, b={bearing_results.big_end.bearing_width_mm:.1f} mm", f"{bearing_results.big_end.max_combustion_pressure_mpa:.1f} MPa", f"{bearing_results.big_end.max_allowable_pressure_mpa:.1f} MPa", f"{bearing_results.big_end.safety_factor_combustion:.2f}", "SAFE" if bearing_results.big_end.is_safe else "FAIL"],
        ]
        lines.append("\n[6] HYDRODYNAMIC BEARING PRESSURES")
        lines.append(tabulate(bearing_table, headers=["Bearing Location", "Dimensions", "Max Contact Pressure", "Allowable Limit", "Safety n", "Status"], tablefmt="grid"))

        # 7. Cap Bolts
        bolt_table = [
            ["Bolt Specification", f"{bolt_results.specs.thread_designation} Class {bolt_results.specs.strength_class} (Qty: {bolt_results.number_of_bolts})"],
            ["Max Separation Force / Bolt", f"{bolt_results.external_force_per_bolt_n:.1f} N"],
            ["Preload Force (F_0)", f"{bolt_results.preload_force_f0_n:.1f} N ({bolt_results.preload_force_f0_n/1000:.2f} kN)"],
            ["Tightening Torque (M_t)", f"{bolt_results.tightening_torque_nm:.1f} Nm"],
            ["Separation Safety Factor", f"{bolt_results.safety_factor_separation:.2f}"],
            ["Bolt Yield Safety Factor", f"{bolt_results.safety_factor_yielding:.2f}"],
            ["Bolt Fatigue Safety Factor", f"{bolt_results.safety_factor_fatigue:.2f}"],
            ["Bolt Verification Status", "SAFE" if bolt_results.is_safe else "FAIL"],
        ]
        lines.append("\n[7] BIG END CAP BOLTS (VITI DI BIELLA VDI 2230)")
        lines.append(tabulate(bolt_table, headers=["Parameter", "Value"], tablefmt="grid"))

        lines.append("\n" + "=" * 80)
        all_passed = (
            stress_results.yield_safety_compression >= 1.5 and
            buckling_results.is_buckling_safe and
            fatigue_results.is_fatigue_safe and
            bearing_results.is_all_bearings_safe and
            bolt_results.is_safe
        )
        verdict = ">>> OVERALL STRUCTURAL DESIGN VERDICT: FULLY SATISFIED AND APPROVED <<<" if all_passed else ">>> OVERALL DESIGN VERDICT: REQUIRES GEOMETRIC ADJUSTMENT <<<"
        lines.append(f"  {verdict}")
        lines.append("=" * 80)

        return "\n".join(lines)
