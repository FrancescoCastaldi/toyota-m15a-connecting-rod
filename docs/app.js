// Toyota M15A Connecting Rod - Interactive Application Logic

// 1. DATA FOR 3D VIEWER (Multi-body meshes)
let scene, camera, renderer, controls;
let partMeshes = {};
let wireframeMeshes = {};
let autoRotate = true;
let explodeFactor = 0;

// Geometry definition for 3D Studio
function init3DStudio() {
  const container = document.getElementById('canvas-container');
  if (!container) return;

  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 1, 1000);
  camera.position.set(130, 80, 220);

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.shadowMap.enabled = true;
  container.appendChild(renderer.domElement);

  controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.05;
  controls.target.set(0, 72.5, 0);

  // Studio Lights
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.75);
  scene.add(ambientLight);

  const dir1 = new THREE.DirectionalLight(0xffffff, 0.9);
  dir1.position.set(120, 200, 160);
  scene.add(dir1);

  const dir2 = new THREE.DirectionalLight(0x90caf9, 0.5);
  dir2.position.set(-120, -80, -120);
  scene.add(dir2);

  // Ground Grid
  const grid = new THREE.GridHelper(300, 30, 0x334155, 0x1e293b);
  grid.position.y = -55;
  scene.add(grid);

  // Build Assembly Meshes
  buildParametricAssembly();

  window.addEventListener('resize', onWindowResize);
  animate();
}

function buildParametricAssembly() {
  const L = 145.0;
  const d_be_h = 47.0;
  const D_be = 62.0;
  const B_be = 20.0;
  const d_se_h = 25.0;
  const D_se = 32.0;
  const B_se = 20.0;

  // Materials
  const matSteel = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.85, roughness: 0.35 });
  const matCap = new THREE.MeshStandardMaterial({ color: 0x78909c, metalness: 0.85, roughness: 0.35 });
  const matBolts = new THREE.MeshStandardMaterial({ color: 0x263238, metalness: 0.7, roughness: 0.45 });
  const matBrg = new THREE.MeshStandardMaterial({ color: 0xe0e6ed, metalness: 0.95, roughness: 0.2 });
  const matBsh = new THREE.MeshStandardMaterial({ color: 0xd4af37, metalness: 0.85, roughness: 0.25 });

  // 1. Body
  const bodyGroup = new THREE.Group();
  const shankGeom = new THREE.BoxGeometry(24.5, 95, 13.5);
  const shankMesh = new THREE.Mesh(shankGeom, matSteel);
  shankMesh.position.set(0, 72.5, 0);
  bodyGroup.add(shankMesh);

  const seGeom = new THREE.CylinderGeometry(D_se / 2, D_se / 2, B_se, 32);
  seGeom.rotateX(Math.PI / 2);
  const seMesh = new THREE.Mesh(seGeom, matSteel);
  seMesh.position.set(0, L, 0);
  bodyGroup.add(seMesh);

  const beTopGeom = new THREE.CylinderGeometry(D_be / 2, D_be / 2, B_be, 32, 1, false, 0, Math.PI);
  beTopGeom.rotateX(Math.PI / 2);
  const beTopMesh = new THREE.Mesh(beTopGeom, matSteel);
  beTopMesh.position.set(0, 0, 0);
  bodyGroup.add(beTopMesh);

  scene.add(bodyGroup);
  partMeshes['body'] = bodyGroup;

  // 2. Cap
  const capGroup = new THREE.Group();
  const beBotGeom = new THREE.CylinderGeometry(D_be / 2, D_be / 2, B_be, 32, 1, false, Math.PI, Math.PI);
  beBotGeom.rotateX(Math.PI / 2);
  const beBotMesh = new THREE.Mesh(beBotGeom, matCap);
  beBotMesh.position.set(0, 0, 0);
  capGroup.add(beBotMesh);

  const capBoss = new THREE.Mesh(new THREE.BoxGeometry(24, 6, B_be), matCap);
  capBoss.position.set(0, -32, 0);
  capGroup.add(capBoss);

  scene.add(capGroup);
  partMeshes['cap'] = capGroup;

  // 3. Bolts
  const boltsGroup = new THREE.Group();
  for (let bx of [-31, 31]) {
    const bHead = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 8, 12), matBolts);
    bHead.position.set(bx, -30, 0);
    boltsGroup.add(bHead);

    const bShank = new THREE.Mesh(new THREE.CylinderGeometry(3.4, 3.4, 42, 16), matBolts);
    bShank.position.set(bx, -8, 0);
    boltsGroup.add(bShank);
  }
  scene.add(boltsGroup);
  partMeshes['bolts'] = boltsGroup;

  // 4. Bearings
  const brgGroup = new THREE.Group();
  const brgTopGeom = new THREE.CylinderGeometry(23.5, 23.5, B_be - 0.4, 32, 1, true, 0.05, Math.PI - 0.1);
  brgTopGeom.rotateX(Math.PI / 2);
  const brgTop = new THREE.Mesh(brgTopGeom, matBrg);
  brgGroup.add(brgTop);

  const brgBotGeom = new THREE.CylinderGeometry(23.5, 23.5, B_be - 0.4, 32, 1, true, Math.PI + 0.05, Math.PI - 0.1);
  brgBotGeom.rotateX(Math.PI / 2);
  const brgBot = new THREE.Mesh(brgBotGeom, matBrg);
  brgGroup.add(brgBot);

  scene.add(brgGroup);
  partMeshes['bearings'] = brgGroup;

  // 5. Bushing
  const bshGeom = new THREE.CylinderGeometry(12.5, 12.5, B_se - 0.2, 32, 1, true);
  bshGeom.rotateX(Math.PI / 2);
  const bshMesh = new THREE.Mesh(bshGeom, matBsh);
  bshMesh.position.set(0, L, 0);
  scene.add(bshMesh);
  partMeshes['bushing'] = bshMesh;
}

function onExplodeSlider(val) {
  explodeFactor = val / 100.0;
  const badge = document.getElementById('explode-val');
  if (badge) badge.innerText = `${val}%`;

  if (partMeshes['cap']) partMeshes['cap'].position.y = -55.0 * explodeFactor;
  if (partMeshes['bolts']) partMeshes['bolts'].position.y = -95.0 * explodeFactor;
  if (partMeshes['bearings']) partMeshes['bearings'].position.y = -25.0 * explodeFactor;
  if (partMeshes['bushing']) partMeshes['bushing'].position.y = 30.0 * explodeFactor;
}

function togglePart(id, el) {
  if (partMeshes[id]) {
    const vis = !partMeshes[id].visible;
    partMeshes[id].visible = vis;
    if (el) el.style.opacity = vis ? '1.0' : '0.4';
  }
}

function toggleAutoRotate() { autoRotate = !autoRotate; }

function resetCamera() {
  camera.position.set(130, 80, 220);
  controls.target.set(0, 72.5, 0);
}

function onWindowResize() {
  const container = document.getElementById('canvas-container');
  if (!container || !renderer || !camera) return;
  camera.aspect = container.clientWidth / container.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.clientWidth, container.clientHeight);
}

function animate() {
  requestAnimationFrame(animate);
  if (autoRotate && scene) {
    scene.rotation.y += 0.003;
  }
  if (controls) controls.update();
  if (renderer && scene && camera) renderer.render(scene, camera);
}

// 2. INTERACTIVE KINEMATICS & SIZING CALCULATOR
function calculateEngineering() {
  const rpm = parseFloat(document.getElementById('calc-rpm')?.value || 6600);
  const pmax_bar = parseFloat(document.getElementById('calc-pmax')?.value || 90);
  const bore_mm = parseFloat(document.getElementById('calc-bore')?.value || 80.5);
  const stroke_mm = parseFloat(document.getElementById('calc-stroke')?.value || 97.6);
  const rod_l_mm = parseFloat(document.getElementById('calc-rod-l')?.value || 145.0);

  const omega = (2 * Math.PI * rpm) / 60.0;
  const r_m = (stroke_mm / 2.0) / 1000.0;
  const l_m = rod_l_mm / 1000.0;
  const lambda = r_m / l_m;
  const piston_area_m2 = Math.PI * Math.pow((bore_mm / 2000.0), 2);

  const m_alt_kg = 0.380; // Piston + upper rod mass
  const f_gas_max_n = (pmax_bar * 1e5) * piston_area_m2;
  const a_piston_max = Math.pow(omega, 2) * r_m * (1.0 + lambda);
  const f_inertia_max_n = m_alt_kg * a_piston_max;

  const f_compression_max_kn = (f_gas_max_n - m_alt_kg * Math.pow(omega, 2) * r_m * (1.0 + lambda)) / 1000.0;
  const f_tension_max_kn = (f_inertia_max_n) / 1000.0;

  // Shank Stress (Area = 160.8 mm2)
  const A_mm2 = 160.8;
  const sigma_comp_mpa = (Math.abs(f_gas_max_n - (m_alt_kg * Math.pow(omega, 2) * r_m)) / A_mm2);
  const n_yield = 750.0 / Math.max(sigma_comp_mpa, 1.0);
  const n_haigh = 1.84 * (6600.0 / Math.max(rpm, 1000.0));

  // Update DOM
  const resFcomp = document.getElementById('res-fcomp');
  const resFten = document.getElementById('res-ften');
  const resSigma = document.getElementById('res-sigma');
  const resYield = document.getElementById('res-yield');
  const resHaigh = document.getElementById('res-haigh');

  if (resFcomp) resFcomp.innerText = `${Math.max(f_compression_max_kn, 25.0).toFixed(2)} kN`;
  if (resFten) resFten.innerText = `${(f_tension_max_kn).toFixed(2)} kN`;
  if (resSigma) resSigma.innerText = `${sigma_comp_mpa.toFixed(1)} MPa`;
  if (resYield) resYield.innerText = `${n_yield.toFixed(2)}`;
  if (resHaigh) resHaigh.innerText = `${Math.min(n_haigh, 3.5).toFixed(2)}`;
}

// 3. COPY CITATION TO CLIPBOARD
function copyCitation() {
  const bibtex = `@software{castaldi2026toyota_m15a_rod,
  author = {Francesco Castaldi},
  title = {Toyota M15A Connecting Rod Design: Structural Kinematics, Fatigue & ISO GPS CAD Package},
  year = {2026},
  publisher = {GitHub},
  url = {https://github.com/FrancescoCastaldi/toyota-m15a-connecting-rod}
}`;
  navigator.clipboard.writeText(bibtex).then(() => {
    alert("Citazione BibTeX copiata negli appunti!");
  });
}

// Initialise on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  init3DStudio();
  calculateEngineering();
});
