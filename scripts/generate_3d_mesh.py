#!/usr/bin/env python3
"""
3D Solid Mesh Generator and WebGL Interactive Viewer for Toyota Yaris Mk4 Connecting Rod.
Generates:
- cad/biella_yaris_mk4.stl (3D STL mesh)
- cad/biella_yaris_mk4.obj (3D Wavefront OBJ)
- cad/biella_3d_viewer.html (Interactive 3D WebGL viewer with orbit controls, section cut, and dimensions)
"""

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


class ConnectingRod3DBuilder:
    """Generates 3D triangulated boundary representation of the connecting rod."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.normals = []

    def add_vertex(self, x, y, z):
        self.vertices.append([float(x), float(y), float(z)])
        return len(self.vertices) - 1

    def add_triangle(self, v1, v2, v3):
        # Calculate normal
        p1 = np.array(self.vertices[v1])
        p2 = np.array(self.vertices[v2])
        p3 = np.array(self.vertices[v3])
        v12 = p2 - p1
        v13 = p3 - p1
        n = np.cross(v12, v13)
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

    def build_hollow_cylinder(self, center_x, center_y, r_in, r_out, z_half, num_segments=48):
        """Builds an annular cylinder (bearing eye) along Z axis."""
        angles = np.linspace(0, 2 * np.pi, num_segments, endpoint=False)
        top_in = []
        top_out = []
        bot_in = []
        bot_out = []

        for a in angles:
            ca = math.cos(a)
            sa = math.sin(a)
            # Top face (z = +z_half)
            top_in.append(self.add_vertex(center_x + r_in * ca, center_y + r_in * sa, z_half))
            top_out.append(self.add_vertex(center_x + r_out * ca, center_y + r_out * sa, z_half))
            # Bottom face (z = -z_half)
            bot_in.append(self.add_vertex(center_x + r_in * ca, center_y + r_in * sa, -z_half))
            bot_out.append(self.add_vertex(center_x + r_out * ca, center_y + r_out * sa, -z_half))

        N = num_segments
        for i in range(N):
            nxt = (i + 1) % N
            # Top annular ring
            self.add_quad(top_in[i], top_out[i], top_out[nxt], top_in[nxt])
            # Bottom annular ring
            self.add_quad(bot_out[i], bot_in[i], bot_in[nxt], bot_out[nxt])
            # Outer cylindrical wall
            self.add_quad(top_out[i], bot_out[i], bot_out[nxt], top_out[nxt])
            # Inner cylindrical bore
            self.add_quad(top_in[nxt], bot_in[nxt], bot_in[i], top_in[i])

    def build_box(self, x_min, x_max, y_min, y_max, z_min, z_max):
        """Adds an aligned rectangular block."""
        v0 = self.add_vertex(x_min, y_min, z_min)
        v1 = self.add_vertex(x_max, y_min, z_min)
        v2 = self.add_vertex(x_max, y_max, z_min)
        v3 = self.add_vertex(x_min, y_max, z_min)
        v4 = self.add_vertex(x_min, y_min, z_max)
        v5 = self.add_vertex(x_max, y_min, z_max)
        v6 = self.add_vertex(x_max, y_max, z_max)
        v7 = self.add_vertex(x_min, y_max, z_max)

        # Bottom face (z = z_min)
        self.add_quad(v0, v3, v2, v1)
        # Top face (z = z_max)
        self.add_quad(v4, v5, v6, v7)
        # Front face (y = y_min)
        self.add_quad(v0, v1, v5, v4)
        # Back face (y = y_max)
        self.add_quad(v2, v3, v7, v6)
        # Left face (x = x_min)
        self.add_quad(v3, v0, v4, v7)
        # Right face (x = x_max)
        self.add_quad(v1, v2, v6, v5)

    def build_i_beam_shank(self, y_start, y_end, H, B, s, t):
        """
        Builds an I-beam profile along Y axis.
        Flanges at +/- H/2, web at center.
        """
        z_flange_half = B / 2.0
        z_web_half = s / 2.0
        x_half = H / 2.0
        x_web_start = x_half - t

        # Left Flange (+X): x from x_web_start to x_half
        self.build_box(x_web_start, x_half, y_start, y_end, -z_flange_half, z_flange_half)
        # Right Flange (-X): x from -x_half to -x_web_start
        self.build_box(-x_half, -x_web_start, y_start, y_end, -z_flange_half, z_flange_half)
        # Central Web: x from -x_web_start to +x_web_start, z from -z_web_half to +z_web_half
        self.build_box(-x_web_start, x_web_start, y_start, y_end, -z_web_half, z_web_half)

    def build_bolt_bosses(self, cy_be, r_bolt_centers, boss_width, boss_z_half):
        """Adds the left and right bolt boss ears on the big end."""
        # Left bolt ear
        self.build_box(-38.0, -18.0, cy_be - 28.0, cy_be + 18.0, -boss_z_half, boss_z_half)
        # Right bolt ear
        self.build_box(18.0, 38.0, cy_be - 28.0, cy_be + 18.0, -boss_z_half, boss_z_half)

    def export_stl_ascii(self, filepath):
        """Exports 3D mesh in ASCII STL format."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("solid Toyota_Yaris_Mk4_Connecting_Rod\n")
            for face, normal in zip(self.faces, self.normals):
                f.write(f"  facet normal {normal[0]:.6e} {normal[1]:.6e} {normal[2]:.6e}\n")
                f.write("    outer loop\n")
                for vi in face:
                    v = self.vertices[vi]
                    f.write(f"      vertex {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
                f.write("    endloop\n")
                f.write("  endfacet\n")
            f.write("endsolid Toyota_Yaris_Mk4_Connecting_Rod\n")

    def export_obj(self, filepath):
        """Exports 3D mesh in Wavefront OBJ format."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("# Wavefront OBJ: Toyota Yaris Mk4 Connecting Rod (M15A Dynamic Force)\n")
            for v in self.vertices:
                f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
            for n in self.normals:
                f.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
            for i, face in enumerate(self.faces):
                f.write(f"f {face[0]+1}//{i+1} {face[1]+1}//{i+1} {face[2]+1}//{i+1}\n")


def generate_complete_3d_model():
    builder = ConnectingRod3DBuilder()

    # Dimensions
    L = 145.0
    cy_be = 0.0
    cy_se = L

    d_be = 44.0
    D_be = 62.0
    B_be = 20.0

    d_se = 22.0
    D_se = 32.0
    B_se = 20.0

    H_shank = 24.5
    B_shank = 13.5
    s_shank = 3.2
    t_shank = 4.0

    # 1. Big end eye cylinder
    builder.build_hollow_cylinder(0.0, cy_be, d_be/2.0, D_be/2.0, B_be/2.0, num_segments=48)
    # 2. Big end bolt ears
    builder.build_bolt_bosses(cy_be, 31.0, 16.0, B_be/2.0)
    # 3. Small end eye cylinder
    builder.build_hollow_cylinder(0.0, cy_se, d_se/2.0, D_se/2.0, B_se/2.0, num_segments=48)
    # 4. I-beam Shank
    builder.build_i_beam_shank(cy_be + D_be/2.0 - 5.0, cy_se - D_se/2.0 + 3.0, H_shank, B_shank, s_shank, t_shank)

    CAD_DIR.mkdir(parents=True, exist_ok=True)
    stl_path = CAD_DIR / "biella_yaris_mk4.stl"
    obj_path = CAD_DIR / "biella_yaris_mk4.obj"

    builder.export_stl_ascii(stl_path)
    builder.export_obj(obj_path)
    print(f"[3D] STL model generated: {stl_path} ({len(builder.faces)} triangles)")
    print(f"[3D] OBJ model generated: {obj_path}")

    # Build interactive HTML WebGL Viewer
    generate_html_viewer(builder.vertices, builder.faces)


def generate_html_viewer(vertices, faces):
    html_path = CAD_DIR / "biella_3d_viewer.html"

    # Convert vertices and faces to JSON strings for inline WebGL
    verts_json = [[round(v[0], 2), round(v[1], 2), round(v[2], 2)] for v in vertices]
    faces_json = faces

    html_content = f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Toyota Yaris Mk4 - Biella 3D Interactive Viewer</title>
  <style>
    body {{
      margin: 0;
      padding: 0;
      overflow: hidden;
      background: radial-gradient(circle at center, #242933 0%, #11141a 100%);
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
      color: #ffffff;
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
      background: rgba(18, 22, 30, 0.85);
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 12px;
      padding: 20px;
      max-width: 340px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }}
    h1 {{
      font-size: 1.15rem;
      margin: 0 0 8px 0;
      color: #64b5f6;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .subtitle {{
      font-size: 0.8rem;
      color: #90a4ae;
      margin-bottom: 15px;
    }}
    .spec-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      font-size: 0.78rem;
      margin-bottom: 16px;
      background: rgba(0,0,0,0.3);
      padding: 10px;
      border-radius: 8px;
    }}
    .spec-label {{ color: #78909c; }}
    .spec-val {{ color: #eceff1; font-weight: 600; text-align: right; }}
    .btn-group {{
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .btn {{
      background: #1976d2;
      color: white;
      border: none;
      padding: 8px 12px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 0.8rem;
      font-weight: 500;
      transition: background 0.2s;
      display: flex;
      justify-content: space-between;
    }}
    .btn:hover {{ background: #2196f3; }}
    .btn.secondary {{
      background: rgba(255,255,255,0.08);
      color: #cfd8dc;
    }}
    .btn.secondary:hover {{ background: rgba(255,255,255,0.15); }}
    .badge {{
      background: #2e7d32;
      color: white;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.7rem;
      font-weight: bold;
    }}
    .help-hint {{
      position: absolute;
      bottom: 20px;
      right: 20px;
      font-size: 0.75rem;
      color: #90a4ae;
      background: rgba(0,0,0,0.6);
      padding: 8px 14px;
      border-radius: 20px;
    }}
  </style>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
  <div class="ui-panel">
    <h1>
      <span>Toyota Yaris Mk4</span>
      <span class="badge">PROGETTO 3D</span>
    </h1>
    <div class="subtitle">Biella Forgiata Motore M15A Dynamic Force 1.5L</div>
    
    <div class="spec-grid">
      <div class="spec-label">Interasse (L):</div>
      <div class="spec-val">145.0 mm</div>
      <div class="spec-label">Foro Piede (d):</div>
      <div class="spec-val">Ø 22.0 mm H6</div>
      <div class="spec-label">Foro Testa (D):</div>
      <div class="spec-val">Ø 44.0 mm H6</div>
      <div class="spec-label">Sezione Fusto (HxB):</div>
      <div class="spec-val">24.5 x 13.5 mm</div>
      <div class="spec-label">Materiale:</div>
      <div class="spec-val">42CrMo4 Bonif.</div>
      <div class="spec-label">Massa Biella:</div>
      <div class="spec-val">~ 420 g</div>
    </div>

    <div class="btn-group">
      <button class="btn" onclick="resetCamera()">Riposiziona Vista <span>[R]</span></button>
      <button class="btn secondary" onclick="toggleWireframe()">Attiva / Disattiva Wireframe <span>[W]</span></button>
      <button class="btn secondary" onclick="toggleAutoRotate()">Rotazione Automatica <span>[Space]</span></button>
    </div>
  </div>

  <div class="help-hint">
    Trascina per ruotare | Rotella per Zoom | Tasto destro per Pan
  </div>

  <div id="canvas-container"></div>

  <script>
    const verts = {verts_json};
    const faces = {faces_json};

    let scene, camera, renderer, controls, mesh, wireframeMesh;
    let autoRotate = true;

    function init() {{
      const container = document.getElementById('canvas-container');
      
      // Scene
      scene = new THREE.Scene();
      
      // Camera
      camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 1, 1000);
      camera.position.set(120, 100, 200);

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

      // Lights
      const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
      scene.add(ambientLight);

      const dirLight1 = new THREE.DirectionalLight(0xffffff, 0.9);
      dirLight1.position.set(100, 200, 150);
      dirLight1.castShadow = true;
      scene.add(dirLight1);

      const dirLight2 = new THREE.DirectionalLight(0x64b5f6, 0.4);
      dirLight2.position.set(-100, -100, -100);
      scene.add(dirLight2);

      // Build Geometry from python-generated polygon data
      const geom = new THREE.BufferGeometry();
      const positions = [];
      
      for (let f of faces) {{
        const v1 = verts[f[0]];
        const v2 = verts[f[1]];
        const v3 = verts[f[2]];
        positions.push(v1[0], v1[1], v1[2]);
        positions.push(v2[0], v2[1], v2[2]);
        positions.push(v3[0], v3[1], v3[2]);
      }}

      geom.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geom.computeVertexNormals();

      // Metallic Steel Material Shader
      const material = new THREE.MeshStandardMaterial({{
        color: 0x90a4ae,
        metalness: 0.85,
        roughness: 0.35,
        side: THREE.DoubleSide
      }});

      mesh = new THREE.Mesh(geom, material);
      scene.add(mesh);

      // Wireframe overlay
      const wireMat = new THREE.MeshBasicMaterial({{ color: 0x263238, wireframe: true, transparent: true, opacity: 0.25 }});
      wireframeMesh = new THREE.Mesh(geom, wireMat);
      scene.add(wireframeMesh);

      // Add Dimension leader lines
      addDimensionAnnotation();

      // Grid ground
      const grid = new THREE.GridHelper(300, 30, 0x37474f, 0x1e272e);
      grid.position.y = -35;
      scene.add(grid);

      window.addEventListener('resize', onWindowResize);
      window.addEventListener('keydown', onKeyDown);
      animate();
    }}

    function addDimensionAnnotation() {{
      // Center line
      const lineMat = new THREE.LineDashedMaterial({{ color: 0x29b6f6, dashSize: 4, gapSize: 2 }});
      const points = [new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 145, 0)];
      const lineGeom = new THREE.BufferGeometry().setFromPoints(points);
      const line = new THREE.Line(lineGeom, lineMat);
      line.computeLineDistances();
      scene.add(line);
    }}

    function toggleWireframe() {{
      wireframeMesh.visible = !wireframeMesh.visible;
    }}

    function toggleAutoRotate() {{
      autoRotate = !autoRotate;
    }}

    function resetCamera() {{
      camera.position.set(120, 100, 200);
      controls.target.set(0, 72.5, 0);
    }}

    function onKeyDown(e) {{
      if (e.code === 'KeyW') toggleWireframe();
      if (e.code === 'KeyR') resetCamera();
      if (e.code === 'Space') toggleAutoRotate();
    }}

    function onWindowResize() {{
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }}

    function animate() {{
      requestAnimationFrame(animate);
      if (autoRotate) {{
        mesh.rotation.y += 0.005;
        wireframeMesh.rotation.y += 0.005;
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
    print(f"[3D] Interactive HTML WebGL Viewer created: {html_path}")


if __name__ == "__main__":
    generate_complete_3d_model()
