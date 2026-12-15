// 3D model viewer for the review sheet (three.js, loaded from a CDN through the import map in index.html).
// View modes: Shaded, Clay, Albedo, Normal map, Roughness, Metallic, AO, plus a Wireframe overlay.
// Lighting: Studio (soft environment) or Sun (one directional light with shadows, adjustable direction).
// The sheet redraws its HTML on every verdict change, so one viewer is kept and moved into the new container
// instead of reloading the model: Viewer3D.attach(container, url) and Viewer3D.release().
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const MODES = [
  ['shaded', 'Shaded'], ['clay', 'Clay'], ['albedo', 'Albedo'], ['normal', 'Normal'],
  ['roughness', 'Roughness'], ['metallic', 'Metallic'], ['ao', 'AO'],
];
// Which texture each data mode shows, and how to read it (glTF packs roughness in G, metallic in B, AO in R).
const MAP_OF = { albedo: ['map', 'rgb'], normal: ['normalMap', 'rgb'], roughness: ['roughnessMap', 'g'],
                 metallic: ['metalnessMap', 'b'], ao: ['aoMap', 'r'] };

function channelMaterial(tex, ch) {
  return new THREE.ShaderMaterial({
    uniforms: { t: { value: tex } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D t; varying vec2 vUv; void main(){ vec4 c = texture2D(t, vUv); ' +
      (ch === 'rgb' ? 'gl_FragColor = vec4(c.rgb, 1.0);' : `gl_FragColor = vec4(vec3(c.${ch}), 1.0);`) + ' }',
  });
}

const html = `
<div class="v3d-bar">
  <div class="v3d-seg" data-role="modes">${MODES.map(([k, l]) => `<button data-mode="${k}">${l}</button>`).join('')}</div>
  <label class="v3d-check"><input type="checkbox" data-role="wire"> Wireframe</label>
</div>
<div class="v3d-light">
  <div class="v3d-seg" data-role="lights"><button data-light="studio">Studio light</button><button data-light="sun">☀ Sun</button></div>
  <div class="v3d-sun" data-role="sun">
    <label>Direction <input type="range" min="0" max="360" step="1" data-k="az"></label>
    <label>Height <input type="range" min="3" max="90" step="1" data-k="el"></label>
    <label>Strength <input type="range" min="0" max="6" step="0.1" data-k="power"></label>
    <label>Fill <input type="range" min="0" max="1.5" step="0.05" data-k="fill"></label>
  </div>
  <div class="v3d-seg v3d-cam"><button data-cam="0">Front</button><button data-cam="90">Side</button><button data-cam="180">Back</button><button data-turn title="Turn the model 90° (if it faces sideways)">↻ 90°</button></div>
</div>
<div class="v3d-stats" data-role="stats">Loading model…</div>`;

class Viewer {
  constructor(url) {
    this.url = url;
    this.state = { mode: 'shaded', wire: false, light: 'studio', az: 35, el: 50, power: 3, fill: 0.35 };
    this.root = document.createElement('div');
    this.root.className = 'v3d';
    this.root.innerHTML = html;
    this.renderer = new THREE.WebGLRenderer({ antialias: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.root.prepend(this.renderer.domElement);

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xcecece);
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.camera = new THREE.PerspectiveCamera(30, 1, 0.01, 1000);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;

    this.sun = new THREE.DirectionalLight(0xfff4e0, 3);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.bias = -0.0005;
    this.sun.shadow.normalBias = 0.02;
    this.scene.add(this.sun, this.sun.target);
    this.ground = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.ShadowMaterial({ opacity: 0.3 }));
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.receiveShadow = true;
    this.scene.add(this.ground);

    this.pivot = new THREE.Group();
    this.scene.add(this.pivot);
    this.meshes = [];
    this.bindUi();
    this.resize = new ResizeObserver(() => this.fit());
    this.resize.observe(this.root);
    this.load();
    const loop = () => { if (this.dead) return; this.raf = requestAnimationFrame(loop); this.controls.update(); this.renderer.render(this.scene, this.camera); };
    loop();
  }

  load() {
    new GLTFLoader().load(this.url, gltf => {
      const model = gltf.scene;
      // Centre on the floor: the model's feet at y = 0, its middle on the vertical axis.
      const box = new THREE.Box3().setFromObject(model);
      const size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
      model.position.sub(new THREE.Vector3(c.x, box.min.y, c.z));
      this.pivot.add(model);
      this.radius = Math.max(size.x, size.y, size.z);
      this.height = size.y;
      let tris = 0, verts = 0; const textures = new Map(); const mats = new Set();
      model.traverse(o => {
        if (!o.isMesh) return;
        o.castShadow = o.receiveShadow = true;
        const m = o.material; mats.add(m);
        const idx = o.geometry.index;
        tris += (idx ? idx.count : o.geometry.attributes.position.count) / 3;
        verts += o.geometry.attributes.position.count;
        for (const [k, label] of [['map', 'albedo'], ['normalMap', 'normal'], ['roughnessMap', 'rough/metal'], ['aoMap', 'AO'], ['emissiveMap', 'emissive']])
          if (m[k]?.image) textures.set(m[k], `${label} ${m[k].image.width}×${m[k].image.height}`);
        const wire = new THREE.LineSegments(new THREE.WireframeGeometry(o.geometry),
          new THREE.LineBasicMaterial({ color: 0x111111, transparent: true, opacity: 0.35 }));
        wire.visible = false;
        o.add(wire);
        this.meshes.push({ mesh: o, original: m, wire, cache: {} });
      });
      const s = this.radius;
      this.ground.scale.setScalar(s * 1.5);
      this.sun.shadow.camera.left = this.sun.shadow.camera.bottom = -s;
      this.sun.shadow.camera.right = this.sun.shadow.camera.top = s;
      this.sun.shadow.camera.near = 0.01; this.sun.shadow.camera.far = s * 6;
      this.sun.shadow.camera.updateProjectionMatrix();
      this.controls.target.set(0, this.height / 2, 0);
      this.setCamera(0);
      // Disable the buttons of maps this model does not have.
      for (const b of this.root.querySelectorAll('[data-mode]')) {
        const need = MAP_OF[b.dataset.mode];
        b.disabled = !!need && !this.meshes.some(x => x.original[need[0]]);
        if (b.disabled) b.title = 'This model has no ' + b.textContent.toLowerCase() + ' map';
      }
      this.stats = `${Math.round(tris).toLocaleString()} triangles · ${verts.toLocaleString()} vertices · ` +
        `${mats.size} material${mats.size > 1 ? 's' : ''}` + (textures.size ? ' · ' + [...new Set(textures.values())].join(', ') : '');
      this.apply();
    }, undefined, err => { this.root.querySelector('[data-role=stats]').textContent = 'Could not load the model: ' + (err.message || err); });
  }

  bindUi() {
    const q = s => this.root.querySelector(s);
    this.root.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b || b.disabled) return;
      e.stopPropagation();
      if (b.dataset.mode) this.state.mode = b.dataset.mode;
      else if (b.dataset.light) this.state.light = b.dataset.light;
      else if (b.dataset.cam) { this.setCamera(+b.dataset.cam); return; }
      else if ('turn' in b.dataset) { this.pivot.rotation.y += Math.PI / 2; return; }
      this.apply();
    });
    q('[data-role=wire]').addEventListener('change', e => { this.state.wire = e.target.checked; this.apply(); });
    for (const r of this.root.querySelectorAll('input[type=range]')) {
      r.value = this.state[r.dataset.k];
      r.addEventListener('input', () => { this.state[r.dataset.k] = +r.value; this.apply(); });
    }
    // Keep the review sheet's shortcut keys (A/R/F/U, arrows) away from the viewer's own controls.
    this.root.addEventListener('keydown', e => e.stopPropagation());
  }

  materialFor(x, mode) {
    if (mode === 'shaded') return x.original;
    if (x.cache[mode]) return x.cache[mode];
    let m;
    if (mode === 'clay') m = new THREE.MeshStandardMaterial({ color: 0xb8b8b8, roughness: 0.65, metalness: 0 });
    else if (mode === 'albedo') m = new THREE.MeshBasicMaterial({ map: x.original.map || null, color: x.original.map ? 0xffffff : x.original.color });
    else {
      const [key, ch] = MAP_OF[mode]; const tex = x.original[key];
      m = tex ? channelMaterial(tex, ch) : new THREE.MeshBasicMaterial({ color: 0x808080 });
    }
    return (x.cache[mode] = m);
  }

  apply() {
    const st = this.state;
    for (const x of this.meshes) { x.mesh.material = this.materialFor(x, st.mode); x.wire.visible = st.wire; }
    const sun = st.light === 'sun';
    this.sun.visible = sun; this.ground.visible = sun;
    this.sun.intensity = st.power;
    this.scene.environmentIntensity = sun ? st.fill : 1;
    const r = (this.radius || 1) * 3, az = THREE.MathUtils.degToRad(st.az), el = THREE.MathUtils.degToRad(st.el);
    this.sun.position.set(Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r + (this.height || 0) / 2, Math.cos(az) * Math.cos(el) * r);
    this.sun.target.position.set(0, (this.height || 0) / 2, 0);
    for (const b of this.root.querySelectorAll('[data-mode]')) b.classList.toggle('on', b.dataset.mode === st.mode);
    for (const b of this.root.querySelectorAll('[data-light]')) b.classList.toggle('on', b.dataset.light === st.light);
    this.root.querySelector('[data-role=sun]').hidden = !sun;
    const lit = st.mode === 'shaded' || st.mode === 'clay';
    this.root.querySelector('[data-role=stats]').textContent = (this.stats || 'Loading model…') +
      (lit ? '' : ' · ' + MODES.find(m => m[0] === st.mode)[1] + ' shown unlit, as stored');
  }

  setCamera(deg) {
    const a = THREE.MathUtils.degToRad(deg), d = (this.radius || 1) * 2.3, h = (this.height || 1);
    this.camera.position.set(Math.sin(a) * d, h * 0.6, Math.cos(a) * d);
    this.camera.near = d / 100; this.camera.far = d * 20; this.camera.updateProjectionMatrix();
    this.controls.target.set(0, h / 2, 0);
    this.controls.update();
  }

  fit() {
    const w = this.root.clientWidth, h = this.root.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
  }

  dispose() {
    this.dead = true; cancelAnimationFrame(this.raf); this.resize.disconnect(); this.controls.dispose();
    this.scene.traverse(o => { o.geometry?.dispose(); });
    for (const x of this.meshes) Object.values(x.cache).forEach(m => m.dispose());
    this.renderer.dispose(); this.root.remove();
  }
}

let current = null;
window.Viewer3D = {
  attach(container, url) {
    if (!current || current.url !== url) { current?.dispose(); current = new Viewer(url); }
    container.appendChild(current.root);
    current.fit();
  },
  release() { current?.dispose(); current = null; },
};
window.dispatchEvent(new Event('viewer3d-ready'));
