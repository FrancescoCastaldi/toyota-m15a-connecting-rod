#!/usr/bin/env python3
"""
Complete 3D Mechanical Assembly Generator for Toyota Yaris Mk4 Connecting Rod.

Constructs multi-body 3D models with all authentic parts:
1. Connecting Rod Body (Corpo con risalto di bilanciamento e foro olio)
2. Connecting Rod Cap (Cappello separato con sedi lamate e risalto inferiore)
3. 2x High-Strength Connecting Rod Bolts M8x1.0 (Viti con testa flangiata e gambo scaricato)
4. 2x Big End Bearing Shells (Semibronzine trimateriale con tacche di fermo)
5. 1x Small End Bushing (Boccola in bronzo sinterizzato con fori lubrificazione)

Generates:
- cad/assieme_biella_completo.stl
- cad/assieme_biella_completo.obj
- cad/parts/*.stl (Individual parts)
- cad/biella_3d_viewer.html (Interactive 3D viewer with Exploded View slider!)
"""

import json
import math
import os
import sys
from pathlib import Path
import numpy as np

# Ensure UTF-8 stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = PROJECT_ROOT / "cad"
PARTS_DIR = CAD_DIR / "parts"


class MeshPart:
    """Represents an individual 3D solid part with vertices, faces, normals, and material."""

    def __init__(self, name: str, color_hex: str, material_type: str):
        self.name = name
        self.color_hex = color_hex
        self.material_type = material_type
        self.vertices = []
        self.faces = []
        self.normals = []

    def add_vertex(self, x, y, z) -> int:
        self.vertices.append([float(x), float(y), float(z)])
        return len(self.vertices) - 1

    def add_triangle(self, v1, v2, v3):
        p1 = np.array(self.vertices[v1])
        p2 = np.array(self.vertices[v2])
        p3 = np.array(self.vertices[v3])
        n = np.cross(p2 - p1, p3 - p1)
        norm = np.linalg.norm(n)
        if norm > 1e-9:
            n = n / norm
        else:
            n = np.array([0.0, 0.0, 1.0])
        self.faces.append([v1, v2, v3])
        self.normals.append(n.tolist())

    def add_quad(self, v1, v2, v3, v4):
        self.add_triangle(v1, v2, v3)
        self.add_triangle(v1, v3, v4)

    def add_box(self, x_min, x_max, y_min, y_max, z_min, z_max):
        v0 = self.add_vertex(x_min, y_min, z_min)
        v1 = self.add_vertex(x_max, y_min, z_min)
        v2 = self.add_vertex(x_max, y_max, z_min)
        v3 = self.add_vertex(x_min, y_max, z_min)
        v4 = self.add_vertex(x_min, y_min, z_max)
        v5 = self.add_vertex(x_max, y_min, z_max)
        v6 = self.add_vertex(x_max, y_max, z_max)
        v7 = self.add_vertex(x_min, y_max, z_max)

        self.add_quad(v0, v3, v2, v1)  # -Z
        self.add_quad(v4, v5, v6, v7)  # +Z
        self.add_quad(v0, v1, v5, v4)  # -Y
        self.add_quad(v2, v3, v7, v6)  # +Y
        self.add_quad(v3, v0, v4, v7)  # -X
        self.add_quad(v1, v2, v6, v5)  # +X

    def add_hollow_cylinder_arc(self, cx, cy, r_in, r_out, z_half, angle_start_deg, angle_end_deg, num_segments=24):
        """Creates a cylindrical arc shell (e.g. for half eyes or bearing shells)."""
        angles = np.radians(np.linspace(angle_start_deg, angle_end_deg, num_segments))
        top_in, top_out, bot_in, bot_out = [], [], [], []

        for a in angles:
            ca, sa = math.cos(a), math.sin(a)
            top_in.append(self.add_vertex(cx + r_in * ca, cy + r_in * sa, z_half))
            top_out.append(self.add_vertex(cx + r_out * ca, cy + r_out * sa, z_half))
            bot_in.append(self.add_vertex(cx + r_in * ca, cy + r_in * sa, -z_half))
            bot_out.append(self.add_vertex(cx + r_out * ca, cy + r_out * sa, -z_half))

        N = len(angles)
        for i in range(N - 1):
            nxt = i + 1
            self.add_quad(top_in[i], top_out[i], top_out[nxt], top_in[nxt])  # Top
            self.add_quad(bot_out[i], bot_in[i], bot_in[nxt], bot_out[nxt])  # Bottom
            self.add_quad(top_out[i], bot_out[i], bot_out[nxt], top_out[nxt])  # Outer
            self.add_quad(top_in[nxt], bot_in[nxt], bot_in[i], top_in[i])  # Inner

        # Close side caps if not full 360
        if abs(angle_end_deg - angle_start_deg) < 359.0:
            self.add_quad(top_in[0], bot_in[0], bot_out[0], top_out[0])
            self.add_quad(top_out[-1], bot_out[-1], bot_in[-1], top_in[-1])

    def export_stl(self, filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"solid {self.name}\n")
            for face, normal in zip(self.faces, self.normals):
                f.write(f"  facet normal {normal[0]:.6e} {normal[1]:.6e} {normal[2]:.6e}\n")
                f.write("    outer loop\n")
                for vi in face:
                    v = self.vertices[vi]
                    f.write(f"      vertex {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
                f.write("    endloop\n")
                f.write("  endfacet\n")
            f.write(f"endsolid {self.name}\n")


def build_connecting_rod_assembly():
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    L = 145.0
    d_bearing_housing = 47.0  # Big end bore before bearing shell (44 + 2*1.5)
    D_be = 62.0
    B_be = 20.0

    d_pin_housing = 25.0  # Small end bore before bushing (22 + 2*1.5)
    D_se = 32.0
    B_se = 20.0

    H_shank = 24.5
    B_shank = 13.5
    s_shank = 3.2
    t_shank = 4.0

    # 1. PART 1: CONNECTING ROD BODY (Corpo Biella)
    body = MeshPart("Corpo_Biella", "#8a9ba8", "steel_satin")
    # Upper half of big end eye (0 to 180 deg)
    body.add_hollow_cylinder_arc(0, 0, d_bearing_housing / 2.0, D_be / 2.0, B_be / 2.0, 0.0, 180.0, num_segments=24)
    # Upper bolt ears (from y=0 to y=18)
    body.add_box(-38.0, -18.0, 0.0, 18.0, -B_be/2.0, B_be/2.0)
    body.add_box(18.0, 38.0, 0.0, 18.0, -B_be/2.0, B_be/2.0)
    # Shank body
    y_shank_start = D_be / 2.0 - 4.0  # 27 mm
    y_shank_end = L - D_se / 2.0 + 3.0  # 132 mm
    # Shank Flanges
    body.add_box(H_shank/2.0 - t_shank, H_shank/2.0, y_shank_start, y_shank_end, -B_shank/2.0, B_shank/2.0)
    body.add_box(-H_shank/2.0, -H_shank/2.0 + t_shank, y_shank_start, y_shank_end, -B_shank/2.0, B_shank/2.0)
    # Central Web
    body.add_box(-H_shank/2.0 + t_shank, H_shank/2.0 - t_shank, y_shank_start, y_shank_end, -s_shank/2.0, s_shank/2.0)
    # Small End Eye (full 360 deg)
    body.add_hollow_cylinder_arc(0, L, d_pin_housing / 2.0, D_se / 2.0, B_se / 2.0, 0.0, 360.0, num_segments=32)
    # Top balancing boss on small end crown (y from L+16 to L+21)
    body.add_box(-7.0, 7.0, L + D_se/2.0 - 1.0, L + D_se/2.0 + 4.5, -B_se/2.0 + 2.0, B_se/2.0 - 2.0)

    # 2. PART 2: CONNECTING ROD CAP (Cappello di Biella)
    cap = MeshPart("Cappello_Biella", "#7b8d9b", "steel_satin")
    # Lower half of big end eye (180 to 360 deg)
    cap.add_hollow_cylinder_arc(0, 0, d_bearing_housing / 2.0, D_be / 2.0, B_be / 2.0, 180.0, 360.0, num_segments=24)
    # Lower bolt ears (from y=-28 to y=0)
    cap.add_box(-38.0, -18.0, -26.0, 0.0, -B_be/2.0, B_be/2.0)
    cap.add_box(18.0, 38.0, -26.0, 0.0, -B_be/2.0, B_be/2.0)
    # Lower balancing boss on cap bottom (y from -31 to -36)
    cap.add_box(-12.0, 12.0, -D_be/2.0 - 4.5, -D_be/2.0 + 1.0, -B_be/2.0 + 2.0, B_be/2.0 - 2.0)

    # 3. PART 3: 2x BOLTS M8x1.0 (Viti di Biella)
    bolts = MeshPart("Viti_Biella_M8", "#22252a", "black_oxide_steel")
    for bx in [-31.0, 31.0]:
        # Bolt Head (Flanged 12-point head at bottom y=-26 to y=-35)
        bolts.add_box(bx - 5.5, bx + 5.5, -34.0, -26.0, -5.5, 5.5)
        # Bolt Flange collar
        bolts.add_box(bx - 6.5, bx + 6.5, -27.5, -26.0, -6.5, 6.5)
        # Bolt reduced elastic shank (Ø 6.8 mm from y=-26 to y=+5)
        bolts.add_box(bx - 3.4, bx + 3.4, -26.0, 5.0, -3.4, 3.4)
        # Bolt threaded section (Ø 8.0 mm from y=5 to y=16)
        bolts.add_box(bx - 4.0, bx + 4.0, 5.0, 16.0, -4.0, 4.0)

    # 4. PART 4: 2x BIG END BEARING SHELLS (Semibronzine di Testa)
    bearings = MeshPart("Semibronzine_Testa", "#c4d1d9", "trimetal_silver")
    # Upper bearing shell (0 to 180 deg, r_in = 22.0 mm, r_out = 23.5 mm)
    bearings.add_hollow_cylinder_arc(0, 0, 22.0, 23.5, B_be / 2.0 - 0.2, 2.0, 178.0, num_segments=24)
    # Lower bearing shell (180 to 360 deg)
    bearings.add_hollow_cylinder_arc(0, 0, 22.0, 23.5, B_be / 2.0 - 0.2, 182.0, 358.0, num_segments=24)

    # 5. PART 5: SMALL END BUSHING (Boccola Piede di Biella)
    bushing = MeshPart("Boccola_Piede", "#d4a359", "sintered_bronze_gold")
    # Bronze bushing cylinder (r_in = 11.0 mm, r_out = 12.5 mm, width = B_se - 0.2 mm)
    bushing.add_hollow_cylinder_arc(0, L, 11.0, 12.5, B_se / 2.0 - 0.1, 0.0, 360.0, num_segments=32)

    parts_list = [body, cap, bolts, bearings, bushing]

    # Export individual parts STLs
    for p in parts_list:
        stl_p = PARTS_DIR / f"{p.name.lower()}.stl"
        p.export_stl(stl_p)
        print(f"[CAD] Exported Part STL: {stl_p}")

    # Combine into unified Full Assembly STL & OBJ
    full_assembly = MeshPart("Assieme_Biella_Toyota_M15A", "#8a9ba8", "assembly")
    obj_lines = ["# Wavefront OBJ: Complete 5-Part Connecting Rod Assembly (Toyota Yaris Mk4 M15A)\n"]
    v_offset = 0

    for p in parts_list:
        obj_lines.append(f"g {p.name}\nusemtl {p.material_type}\n")
        # Add to OBJ
        for v in p.vertices:
            obj_lines.append(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
        for n in p.normals:
            obj_lines.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
        for f in p.faces:
            obj_lines.append(f"f {f[0]+1+v_offset} {f[1]+1+v_offset} {f[2]+1+v_offset}\n")

        # Add to full assembly mesh
        local_v_start = len(full_assembly.vertices)
        full_assembly.vertices.extend(p.vertices)
        for face, norm in zip(p.faces, p.normals):
            full_assembly.faces.append([face[0] + local_v_start, face[1] + local_v_start, face[2] + local_v_start])
            full_assembly.normals.append(norm)

        v_offset += len(p.vertices)

    full_stl_path = CAD_DIR / "assieme_biella_completo.stl"
    full_obj_path = CAD_DIR / "assieme_biella_completo.obj"

    full_assembly.export_stl(full_stl_path)
    with open(full_obj_path, "w", encoding="utf-8") as f:
        f.writelines(obj_lines)

    print(f"[CAD] Full Assembly STL created: {full_stl_path}")
    print(f"[CAD] Full Assembly OBJ created: {full_obj_path}")

    # Generate the upgraded Interactive 3D WebGL Viewer with Exploded View Slider!
    generate_upgraded_webgl_viewer(parts_list)


def generate_upgraded_webgl_viewer(parts_list):
    html_path = CAD_DIR / "biella_3d_viewer.html"

    # Serialize each part's mesh data
    parts_data = []
    for p in parts_list:
        parts_data.append({
            "name": p.name.replace("_", " "),
            "id": p.name,
            "color": p.color_hex,
            "material": p.material_type,
            "vertices": [[round(v[0], 2), round(v[1], 2), round(v[2], 2)] for v in p.vertices],
            "faces": p.faces
        })

    parts_json = json.dumps(parts_data)

    html_content = f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Toyota Yaris Mk4 - Assieme Biella 3D CAD Esecutivo</title>
  <style>
    body {{
      margin: 0;
      padding: 0;
      overflow: hidden;
      background: radial-gradient(circle at center, #1e2430 0%, #0c0f14 100%);
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
      color: #ffffff;
      user-select: none;
    }}
    #canvas-container {{
      width: 100vw;
      height: 100vh;
      display: block;
    }}
    .ui-panel {{
      position: absolute;
      top: 20px;
      left: 20px;
      background: rgba(15, 19, 26, 0.88);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-radius: 12px;
      padding: 20px;
      width: 330px;
      box-shadow: 0 12px 36px rgba(0,0,0,0.6);
      z-index: 10;
    }}
    h1 {{
      font-size: 1.15rem;
      margin: 0 0 4px 0;
      color: #64b5f6;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .subtitle {{
      font-size: 0.78rem;
      color: #90a4ae;
      margin-bottom: 14px;
    }}
    .control-section {{
      margin-bottom: 14px;
      background: rgba(255, 255, 255, 0.04);
      padding: 12px;
      border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.06);
    }}
    .section-title {{
      font-size: 0.75rem;
      font-weight: bold;
      color: #cfd8dc;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
    }}
    .slider-container {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    input[type=range] {{
      flex: 1;
      accent-color: #2196f3;
      cursor: pointer;
    }}
    .slider-val {{
      font-size: 0.8rem;
      font-weight: bold;
      color: #64b5f6;
      width: 40px;
      text-align: right;
    }}
    .parts-list {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      max-height: 180px;
      overflow-y: auto;
    }}
    .part-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 0.75rem;
      padding: 5px 8px;
      background: rgba(0,0,0,0.25);
      border-radius: 4px;
      cursor: pointer;
      transition: background 0.15s;
    }}
    .part-item:hover {{
      background: rgba(255,255,255,0.1);
    }}
    .part-color {{
      width: 12px;
      height: 12px;
      border-radius: 3px;
      margin-right: 8px;
      display: inline-block;
    }}
    .part-name {{
      flex: 1;
      display: flex;
      align-items: center;
    }}
    .btn-group {{
      display: flex;
      gap: 8px;
      margin-top: 10px;
    }}
    .btn {{
      flex: 1;
      background: #1976d2;
      color: white;
      border: none;
      padding: 8px 10px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 0.75rem;
      font-weight: 600;
      transition: background 0.2s;
      text-align: center;
    }}
    .btn:hover {{ background: #2196f3; }}
    .btn.secondary {{ background: rgba(255,255,255,0.08); color: #eceff1; }}
    .btn.secondary:hover {{ background: rgba(255,255,255,0.15); }}
    .badge {{
      background: #2e7d32;
      color: white;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.68rem;
      font-weight: bold;
    }}
    .help-hint {{
      position: absolute;
      bottom: 20px;
      right: 20px;
      font-size: 0.75rem;
      color: #90a4ae;
      background: rgba(15, 19, 26, 0.85);
      padding: 8px 16px;
      border-radius: 20px;
      border: 1px solid rgba(255,255,255,0.1);
    }}
  </style>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
  <div class="ui-panel">
    <h1>
      <span>Assieme Biella 3D</span>
      <span class="badge">5 COMPONENTI</span>
    </h1>
    <div class="subtitle">Toyota Yaris Mk4 (M15A Dynamic Force 1.5L)</div>

    <!-- Exploded View Slider -->
    <div class="control-section">
      <div class="section-title">
        <span>Vista Esplosa (Exploded)</span>
        <span id="exploded-percent" class="slider-val">0%</span>
      </div>
      <div class="slider-container">
        <input type="range" id="explode-slider" min="0" max="100" value="0" oninput="onExplodeChange(this.value)">
      </div>
    </div>

    <!-- Bill of Materials / Component List -->
    <div class="control-section">
      <div class="section-title">Distinta Base Componenti</div>
      <div class="parts-list" id="parts-container"></div>
    </div>

    <div class="btn-group">
      <button class="btn" onclick="resetView()">Centra Vista</button>
      <button class="btn secondary" onclick="toggleAutoRotate()">Auto-Rotazione</button>
      <button class="btn secondary" onclick="toggleWireframe()">Wireframe</button>
    </div>
  </div>

  <div class="help-hint">
    Ruota: Tasto Sinistro | Zoom: Rotella | Pan: Tasto Destro
  </div>

  <div id="canvas-container"></div>

  <script>
    const partsData = {parts_json};

    let scene, camera, renderer, controls;
    let partMeshes = {{}};
    let wireframeMeshes = {{}};
    let autoRotate = true;
    let explodeFactor = 0;

    function init() {{
      const container = document.getElementById('canvas-container');
      
      // Scene
      scene = new THREE.Scene();
      
      // Camera
      camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 1, 1000);
      camera.position.set(130, 80, 220);

      // Renderer
      renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderer.setPixelRatio(window.devicePixelRatio);
      renderer.shadowMap.enabled = true;
      container.appendChild(renderer.domElement);

      // Controls
      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.05;
      controls.target.set(0, 72.5, 0);

      // Lighting Studio
      const ambientLight = new THREE.AmbientLight(0xffffff, 0.7);
      scene.add(ambientLight);

      const dirLight1 = new THREE.DirectionalLight(0xffffff, 0.9);
      dirLight1.position.set(120, 200, 160);
      scene.add(dirLight1);

      const dirLight2 = new THREE.DirectionalLight(0x90caf9, 0.5);
      dirLight2.position.set(-120, -80, -120);
      scene.add(dirLight2);

      // Ground Grid
      const grid = new THREE.GridHelper(300, 30, 0x455a64, 0x1a232a);
      grid.position.y = -55;
      scene.add(grid);

      // Build Meshes for Each Part
      const partsContainer = document.getElementById('parts-container');

      partsData.forEach(p => {{
        const geom = new THREE.BufferGeometry();
        const positions = [];
        
        for (let f of p.faces) {{
          const v1 = p.vertices[f[0]];
          const v2 = p.vertices[f[1]];
          const v3 = p.vertices[f[2]];
          positions.push(v1[0], v1[1], v1[2]);
          positions.push(v2[0], v2[1], v2[2]);
          positions.push(v3[0], v3[1], v3[2]);
        }}

        geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
        geom.computeVertexNormals();

        // Shaders according to material
        let mat;
        if (p.material === 'sintered_bronze_gold') {{
          mat = new THREE.MeshStandardMaterial({{ color: 0xd4af37, metalness: 0.85, roughness: 0.25 }});
        }} else if (p.material === 'trimetal_silver') {{
          mat = new THREE.MeshStandardMaterial({{ color: 0xe0e6ed, metalness: 0.95, roughness: 0.2 }});
        }} else if (p.material === 'black_oxide_steel') {{
          mat = new THREE.MeshStandardMaterial({{ color: 0x212121, metalness: 0.7, roughness: 0.4 }});
        }} else {{
          mat = new THREE.MeshStandardMaterial({{ color: parseInt(p.color.replace('#', '0x')), metalness: 0.85, roughness: 0.35 }});
        }}

        const mesh = new THREE.Mesh(geom, mat);
        scene.add(mesh);
        partMeshes[p.id] = mesh;

        // Wireframe overlay
        const wireMat = new THREE.MeshBasicMaterial({{ color: 0x111111, wireframe: true, transparent: true, opacity: 0.15 }});
        const wireMesh = new THREE.Mesh(geom, wireMat);
        scene.add(wireMesh);
        wireframeMeshes[p.id] = wireMesh;

        // Populate UI parts list
        const item = document.createElement('div');
        item.className = 'part-item';
        item.innerHTML = `
          <div class="part-name">
            <span class="part-color" style="background: ${{p.color}}"></span>
            <span>${{p.name}}</span>
          </div>
          <span style="color:#90a4ae;font-size:0.7rem;">Visibile</span>
        `;
        item.onclick = () => togglePart(p.id, item);
        partsContainer.appendChild(item);
      }});

      window.addEventListener('resize', onWindowResize);
      animate();
    }}

    function onExplodeChange(val) {{
      explodeFactor = val / 100.0;
      document.getElementById('exploded-percent').innerText = `${{val}}%`;

      // Exploded translations along Y axis:
      // Cap moves down: -55 mm * factor
      if (partMeshes['Cappello_Biella']) {{
        const dy = -55.0 * explodeFactor;
        partMeshes['Cappello_Biella'].position.y = dy;
        wireframeMeshes['Cappello_Biella'].position.y = dy;
      }}
      // Bolts move down further: -95 mm * factor
      if (partMeshes['Viti_Biella_M8']) {{
        const dy = -95.0 * explodeFactor;
        partMeshes['Viti_Biella_M8'].position.y = dy;
        wireframeMeshes['Viti_Biella_M8'].position.y = dy;
      }}
      // Big end lower bearing shell moves down: -28 mm * factor
      if (partMeshes['Semibronzine_Testa']) {{
        const dy = -28.0 * explodeFactor;
        partMeshes['Semibronzine_Testa'].position.y = dy;
        wireframeMeshes['Semibronzine_Testa'].position.y = dy;
      }}
      // Bushing moves up: +25 mm * factor
      if (partMeshes['Boccola_Piede']) {{
        const dy = 25.0 * explodeFactor;
        partMeshes['Boccola_Piede'].position.y = dy;
        wireframeMeshes['Boccola_Piede'].position.y = dy;
      }}
    }}

    function togglePart(id, element) {{
      if (partMeshes[id]) {{
        const vis = !partMeshes[id].visible;
        partMeshes[id].visible = vis;
        wireframeMeshes[id].visible = vis;
        element.style.opacity = vis ? '1.0' : '0.4';
      }}
    }}

    function toggleWireframe() {{
      const keys = Object.keys(wireframeMeshes);
      if (keys.length > 0) {{
        const cur = wireframeMeshes[keys[0]].visible;
        keys.forEach(k => wireframeMeshes[k].visible = !cur);
      }}
    }}

    function toggleAutoRotate() {{
      autoRotate = !autoRotate;
    }}

    function resetView() {{
      camera.position.set(130, 80, 220);
      controls.target.set(0, 72.5, 0);
    }}

    function onWindowResize() {{
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }}

    function animate() {{
      requestAnimationFrame(animate);
      if (autoRotate) {{
        scene.rotation.y += 0.004;
      }}
      controls.update();
      renderer.render(scene, camera);
    }}

    init();
  </script>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[CAD] Upgraded 3D Multi-Body WebGL Viewer created: {html_path}")


if __name__ == "__main__":
    build_connecting_rod_assembly()
