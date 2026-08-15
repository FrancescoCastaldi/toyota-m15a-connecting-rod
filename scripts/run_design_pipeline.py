#!/usr/bin/env python3
"""
Full Engineering Pipeline Execution Script for Toyota Yaris Mk4 Connecting Rod.

Usage:
    python scripts/run_design_pipeline.py [--engine yaris_mk4_m15a] [--material 42CrMo4] [--rpm 6600]
"""

import argparse
import os
import sys
from pathlib import Path

# Ensure UTF-8 output encoding on all platforms
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Ensure src/ is in Python module search path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from yaris_connecting_rod import (
    EngineSpecs,
    load_engine_specs,
    Material,
    load_materials_database,
    KinematicsDynamics,
    ShankGeometry,
    ShankSizing,
    BucklingAnalysis,
    FatigueAnalysis,
    BearingPressureAnalysis,
    BoltAnalysis,
    CADExporter,
    ReportGenerator,
)


def plot_kinematics_and_dynamics(dyn: DynamicResults, specs: EngineSpecs, output_dir: Path):
    """Generates 4-panel indicator and kinematic dynamics figure."""
    fig, axs = plt.subplots(2, 2, figsize=(14, 10), dpi=300)
    plt.subplots_adjust(hspace=0.28, wspace=0.25)

    th = dyn.theta_deg

    # 1. Indicator Diagram (p - theta)
    ax1 = axs[0, 0]
    ax1.plot(th, dyn.gas_pressure_mpa * 10.0, color="#1f77b4", lw=2, label="Cylinder Pressure $p(\\theta)$")
    ax1.axvline(360, color="gray", linestyle="--", alpha=0.6, label="TDC Combustion (360°)")
    ax1.axvline(180, color="lightgray", linestyle=":", alpha=0.6)
    ax1.axvline(540, color="lightgray", linestyle=":", alpha=0.6)
    ax1.set_title("Cylinder Pressure (Indicator Diagram)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Crank Angle $\\theta$ [deg]")
    ax1.set_ylabel("Pressure [bar]")
    ax1.set_xlim(0, 720)
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper right")

    # 2. Kinematics (x, v, a normalized)
    ax2 = axs[0, 1]
    ax2.plot(th, dyn.piston_displacement_m * 1000, color="#2ca02c", lw=2, label="Displacement $x$ [mm]")
    ax2_v = ax2.twinx()
    ax2_v.plot(th, dyn.piston_velocity_m_s, color="#ff7f0e", lw=1.8, linestyle="--", label="Velocity $v$ [m/s]")
    ax2.set_title(f"Piston Kinematics @ {dyn.rpm:.0f} RPM", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Crank Angle $\\theta$ [deg]")
    ax2.set_ylabel("Displacement [mm]", color="#2ca02c")
    ax2_v.set_ylabel("Velocity [m/s]", color="#ff7f0e")
    ax2.set_xlim(0, 720)
    ax2.grid(True, linestyle="--", alpha=0.5)

    # 3. Forces (Gas, Inertia, Connecting Rod Axial)
    ax3 = axs[1, 0]
    ax3.plot(th, dyn.gas_force_n / 1000.0, color="#d62728", lw=1.8, label="Gas Force $F_{gas}$")
    ax3.plot(th, dyn.inertia_force_rec_n / 1000.0, color="#9467bd", lw=1.8, linestyle="-.", label="Reciprocating Inertia $F_{in}$")
    ax3.plot(th, dyn.rod_axial_force_n / 1000.0, color="#111111", lw=2.2, label="Axial Rod Load $F_{rod}$")
    ax3.axhline(0, color="black", lw=0.8)
    ax3.set_title("Crank-Angle Resolved Force Distribution", fontsize=12, fontweight="bold")
    ax3.set_xlabel("Crank Angle $\\theta$ [deg]")
    ax3.set_ylabel("Force [kN] (+Comp / -Tens)")
    ax3.set_xlim(0, 720)
    ax3.grid(True, linestyle="--", alpha=0.5)
    ax3.legend(loc="upper right", fontsize=9)

    # 4. Instantaneous Indicated Torque & Side Thrust
    ax4 = axs[1, 1]
    ax4.plot(th, dyn.instantaneous_torque_nm, color="#8c564b", lw=2, label="Indicated Torque $T(\\theta)$ [Nm]")
    ax4_fn = ax4.twinx()
    ax4_fn.plot(th, dyn.normal_wall_force_n / 1000.0, color="#e377c2", lw=1.8, linestyle=":", label="Side Thrust $F_N$ [kN]")
    ax4.axhline(0, color="black", lw=0.8)
    ax4.set_title("Instantaneous Torque & Cylinder Side Thrust", fontsize=12, fontweight="bold")
    ax4.set_xlabel("Crank Angle $\\theta$ [deg]")
    ax4.set_ylabel("Torque [Nm]", color="#8c564b")
    ax4_fn.set_ylabel("Side Thrust [kN]", color="#e377c2")
    ax4.set_xlim(0, 720)
    ax4.grid(True, linestyle="--", alpha=0.5)

    plot_path = output_dir / "indicator_diagram_and_kinematics.png"
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()
    print(f"[PLOT] Generated: {plot_path}")


def plot_haigh_diagram(
    materials: dict,
    stress_results: ShankStressResults,
    active_mat_key: str,
    output_dir: Path
):
    """Plots the Haigh fatigue limit diagram with candidate materials and working points."""
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)

    # Active material working point
    sigma_max = stress_results.sigma_tension_mpa
    sigma_min = - stress_results.sigma_combined_max_mpa
    sigma_m = (sigma_max + sigma_min) / 2.0
    sigma_a = (sigma_max - sigma_min) / 2.0

    colors = {
        "42CrMo4": "#1f77b4",
        "39NiCrMo3": "#2ca02c",
        "34CrNiMo6": "#d62728",
        "Ti-6Al-4V": "#ff7f0e",
        "C70S6": "#7f7f7f"
    }

    for key, mat in materials.items():
        c = colors.get(key, "#333333")
        sigma_D = mat.corrected_fatigue_limit_mpa(notch_factor_kf=1.25)
        Rm = mat.tensile_strength_mpa
        Rp = mat.yield_strength_mpa

        # Goodman Line: from (0, sigma_D) to (Rm, 0)
        ax.plot([0, Rm], [sigma_D, 0], label=f"{key} (Goodman)", color=c, lw=1.8, linestyle="--")

        # Yield boundary: |sigma_m| + sigma_a = Rp
        # In tension (sigma_m >= 0): sigma_a = Rp - sigma_m
        # In compression (sigma_m < 0): sigma_a = Rp + sigma_m
        m_tens = np.linspace(0, Rp, 100)
        a_tens = Rp - m_tens
        m_comp = np.linspace(-Rp, 0, 100)
        a_comp = Rp + m_comp
        ax.plot(np.concatenate([m_comp, m_tens]), np.concatenate([a_comp, a_tens]), color=c, alpha=0.3, lw=1)

    # Highlight active working point
    ax.scatter([sigma_m], [sigma_a], color="black", s=120, zorder=5, edgecolors="red", lw=2,
               label=f"Working Point P({sigma_m:.1f}, {sigma_a:.1f}) MPa")

    ax.axvline(0, color="gray", lw=1)
    ax.axhline(0, color="gray", lw=1)
    ax.set_title("Haigh Diagram & High-Cycle Fatigue Limits", fontsize=14, fontweight="bold")
    ax.set_xlabel("Mean Stress $\\sigma_m$ [MPa] (Compression < 0 < Tension)", fontsize=11)
    ax.set_ylabel("Stress Amplitude $\\sigma_a$ [MPa]", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.set_xlim(-600, 1300)
    ax.set_ylim(0, 700)
    ax.legend(loc="upper right", fontsize=9)

    plot_path = output_dir / "haigh_diagram.png"
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()
    print(f"[PLOT] Generated: {plot_path}")


def plot_safety_factors(
    stress_res: ShankStressResults,
    buck_res: BucklingSummary,
    fat_res: FatigueResults,
    bear_res: BearingVerificationSummary,
    bolt_res: BoltResults,
    output_dir: Path
):
    """Bar chart summary of design safety factors vs allowable thresholds."""
    fig, ax = plt.subplots(figsize=(11, 6), dpi=300)

    categories = [
        "Yielding (Shank)",
        "Buckling X (Oscill.)",
        "Buckling Y (Transv.)",
        "Fatigue (Haigh)",
        "Small End Bearing",
        "Big End Bearing",
        "Bolt Separation",
        "Bolt Yielding",
        "Bolt Fatigue",
    ]

    values = [
        stress_res.yield_safety_compression,
        buck_res.plane_x.safety_factor_governing,
        buck_res.plane_y.safety_factor_governing,
        fat_res.haigh_safety_factor,
        bear_res.small_end.safety_factor_pressure,
        bear_res.big_end.safety_factor_combustion,
        bolt_res.safety_factor_separation,
        bolt_res.safety_factor_yielding,
        bolt_res.safety_factor_fatigue,
    ]

    thresholds = [1.5, 2.5, 2.5, 1.8, 1.0, 1.0, 1.5, 1.25, 1.5]

    x = np.arange(len(categories))
    bar_width = 0.45

    colors = ["#2ca02c" if val >= thr else "#d62728" for val, thr in zip(values, thresholds)]

    bars = ax.bar(x, values, width=bar_width, color=colors, edgecolor="black", alpha=0.85)

    # Plot threshold markers
    for i, thr in enumerate(thresholds):
        ax.plot([i - bar_width/2, i + bar_width/2], [thr, thr], color="black", lw=2, linestyle="--")

    for bar, val in zip(bars, values):
        height = bar.get_height()
        ax.annotate(f"{val:.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9, fontweight='bold')

    ax.set_title("Structural Design Safety Factors vs. Minimum Design Limits", fontsize=13, fontweight="bold")
    ax.set_ylabel("Safety Factor $n$ [-]", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=25, ha="right", fontsize=9)
    ax.set_ylim(0, max(values) * 1.25)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        patches.Patch(facecolor='#2ca02c', edgecolor='black', label='Satisfied (n >= target)'),
        patches.Patch(facecolor='#d62728', edgecolor='black', label='Unsatisfied (n < target)'),
        Line2D([0], [0], color='black', linestyle='--', lw=2, label='Target Minimum Limit')
    ]
    ax.legend(handles=legend_elements, loc="upper right")

    plot_path = output_dir / "safety_factors_summary.png"
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()
    print(f"[PLOT] Generated: {plot_path}")


def plot_shank_geometry(geo: ShankGeometry, output_dir: Path):
    """Draws the I-beam cross section of the connecting rod shank."""
    fig, ax = plt.subplots(figsize=(6, 8), dpi=300)

    H = geo.height_H_mm
    B = geo.width_B_mm
    s = geo.web_thickness_s_mm
    t = geo.flange_thickness_t_mm

    # Outer bounding box centered at (0,0)
    # Flanges and web
    top_flange = patches.Rectangle((-B/2, H/2 - t), B, t, facecolor="#4682b4", edgecolor="black", lw=1.5)
    bottom_flange = patches.Rectangle((-B/2, -H/2), B, t, facecolor="#4682b4", edgecolor="black", lw=1.5)
    web = patches.Rectangle((-s/2, -H/2 + t), s, H - 2*t, facecolor="#4682b4", edgecolor="black", lw=1.5)

    ax.add_patch(top_flange)
    ax.add_patch(bottom_flange)
    ax.add_patch(web)

    # Annotations
    ax.annotate(f"H = {H:.1f} mm", xy=(-B/2 - 3.5, 0), xytext=(-B/2 - 6, 0),
                ha="center", va="center", fontsize=10, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))

    ax.annotate(f"B = {B:.1f} mm", xy=(0, H/2 + 2.5), xytext=(0, H/2 + 4.5),
                ha="center", va="center", fontsize=10, fontweight="bold",
                arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))

    ax.annotate(f"s = {s:.1f} mm", xy=(0, 0), xytext=(s/2 + 3.5, 0),
                ha="left", va="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="black", lw=1.0))

    ax.annotate(f"t = {t:.1f} mm", xy=(B/2 - 1, H/2 - t/2), xytext=(B/2 + 3.5, H/2 - t/2),
                ha="left", va="center", fontsize=9,
                arrowprops=dict(arrowstyle="->", color="black", lw=1.0))

    # Axis indicators
    ax.axhline(0, color="gray", linestyle="-.", lw=0.8, alpha=0.7)
    ax.axvline(0, color="gray", linestyle="-.", lw=0.8, alpha=0.7)
    ax.text(B/2 + 4, 0.5, "x (Oscillation axis)", fontsize=9, color="gray")
    ax.text(0.5, H/2 + 7, "y", fontsize=9, color="gray")

    ax.set_xlim(-B - 4, B + 10)
    ax.set_ylim(-H/2 - 6, H/2 + 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Connecting Rod Shank I-Beam Section", fontsize=12, fontweight="bold", pad=20)

    plot_path = output_dir / "shank_section_geometry.png"
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()
    print(f"[PLOT] Generated: {plot_path}")


def main():
    parser = argparse.ArgumentParser(description="Toyota Yaris Mk4 Connecting Rod Engineering Sizing Pipeline")
    parser.add_argument("--engine", default="yaris_mk4_m15a", help="Engine profile JSON name")
    parser.add_argument("--material", default="42CrMo4", help="Material selection from database")
    parser.add_argument("--rpm", type=float, default=None, help="Operating speed in RPM (defaults to engine max)")
    args = parser.parse_args()

    # Load data
    specs = load_engine_specs(args.engine)
    materials = load_materials_database()
    active_material = materials.get(args.material, materials["42CrMo4"])

    rpm = args.rpm if args.rpm is not None else specs.max_speed_rpm

    # 1. Kinematics & Dynamics
    solver = KinematicsDynamics(specs)
    dynamic_results = solver.solve(rpm=rpm)

    # 2. Shank Sizing
    shank_geo = ShankSizing.create_optimal_geometry_for_m15a()
    stress_results = ShankSizing.calculate_stresses(
        geometry=shank_geo,
        max_compression_force_n=dynamic_results.max_compression_force_n,
        max_tension_force_n=dynamic_results.max_tension_force_n,
        connecting_rod_length_m=specs.connecting_rod_length_m,
        crank_radius_m=specs.crank_radius_m,
        max_angular_velocity_rad_s=specs.max_angular_velocity_rad_s(),
        material=active_material,
    )

    # 3. Buckling Analysis
    buckling_results = BucklingAnalysis.evaluate(
        geometry=shank_geo,
        connecting_rod_length_m=specs.connecting_rod_length_m,
        max_compression_force_n=dynamic_results.max_compression_force_n,
        material=active_material,
    )

    # 4. Fatigue Analysis
    fatigue_results = FatigueAnalysis.evaluate(
        stress_results=stress_results,
        material=active_material,
    )

    # 5. Bearing Pressures
    bearing_results = BearingPressureAnalysis.evaluate(
        specs=specs,
        max_compression_force_n=dynamic_results.max_compression_force_n,
        max_tension_force_n=dynamic_results.max_tension_force_n,
        rpm=rpm,
    )

    # 6. Big End Bolts
    bolt_results = BoltAnalysis.evaluate(
        engine_specs=specs,
        max_tension_force_n=dynamic_results.max_tension_force_n,
        rpm=rpm,
    )

    # 7. Print Console Report
    summary_text = ReportGenerator.generate_text_summary(
        engine_specs=specs,
        material=active_material,
        dynamic_results=dynamic_results,
        shank_geo=shank_geo,
        stress_results=stress_results,
        buckling_results=buckling_results,
        fatigue_results=fatigue_results,
        bearing_results=bearing_results,
        bolt_results=bolt_results,
    )
    print(summary_text)

    # 8. Generate Plots
    plots_dir = PROJECT_ROOT / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    plot_kinematics_and_dynamics(dynamic_results, specs, plots_dir)
    plot_haigh_diagram(materials, stress_results, args.material, plots_dir)
    plot_safety_factors(stress_results, buckling_results, fatigue_results, bearing_results, bolt_results, plots_dir)
    plot_shank_geometry(shank_geo, plots_dir)

    # 9. Export CAD parameters
    cad_params = CADExporter.build_parameters(specs, shank_geo)
    cad_dir = PROJECT_ROOT / "cad"
    CADExporter.export_json(cad_params, str(cad_dir / "parameters.json"))
    CADExporter.export_csv(cad_params, str(cad_dir / "parameters.csv"))
    print(f"[CAD] Exported CAD parameters to {cad_dir / 'parameters.json'}")

    # 10. Save text summary
    summary_file = PROJECT_ROOT / "report" / "calculation_summary.txt"
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    with open(summary_file, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print(f"[REPORT] Saved summary to {summary_file}")


if __name__ == "__main__":
    main()
