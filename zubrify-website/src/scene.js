// Zubrify 3D scene: the logo's four blades fall through a basalt canyon to still water.
// Everything here is generated in code; there are no downloaded models or textures.
import * as T from './vendor/three.module.min.js';
import { Reflector } from './vendor/Reflector.js';

const DEPTH = 44;                    // how far the mark falls, in world units
const WATER = -DEPTH - 1.75;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const hash = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
function noise(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z);
  const f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), m = (a, b, t) => a + (b - a) * t;
  const h = (a, b, c) => hash(i + a, j + b, k + c);
  return m(m(m(h(0,0,0), h(1,0,0), u), m(h(0,1,0), h(1,1,0), u), v), m(m(h(0,0,1), h(1,0,1), u), m(h(0,1,1), h(1,1,1), u), v), w);
}

// The logo paths only use M, L and C commands.
function shapeFrom(d) {
  const s = new T.Shape(), k = 1 / 214, X = x => (x - 500) * k, Y = y => (495 - y) * k;
  for (const [, c, a] of d.matchAll(/([MLC])([^MLCZ]*)/g)) {
    const n = a.match(/-?[\d.]+/g).map(Number);
    const step = c === 'C' ? 6 : 2;
    for (let i = 0; i < n.length; i += step) {
      if (c === 'M' && i === 0) s.moveTo(X(n[0]), Y(n[1]));
      else if (c === 'C') s.bezierCurveTo(X(n[i]), Y(n[i+1]), X(n[i+2]), Y(n[i+3]), X(n[i+4]), Y(n[i+5]));
      else s.lineTo(X(n[i]), Y(n[i+1]));
    }
  }
  return s;
}

function canvasTexture(size, paint) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  paint(c.getContext('2d'), size);
  const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.MirroredRepeatWrapping;
  return t;
}

export function createScene(canvas, blades, still) {
  const small = Math.min(innerWidth, innerHeight) < 600;
  const gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  gl.toneMapping = T.ACESFilmicToneMapping;
  const scene = new T.Scene(); scene.background = new T.Color('#06040c'); scene.fog = new T.Fog('#06040c', 9, 25);
  const cam = new T.PerspectiveCamera(42, 1, .1, 60);

  // Soft studio reflections
  const studio = new T.Scene(), pm = new T.PMREMGenerator(gl);
  const panel = (c, i, x, y, z, w, h) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); studio.add(m); };
  panel('#cfd6ff', 9, 0, 9, -5, 12, 3); panel('#7132ff', 5, -9, 1, 2, 3, 9); panel('#3b6dff', 3, 9, -1, 3, 2, 8);
  scene.environment = pm.fromScene(studio, .03).texture; scene.environmentIntensity = .32;

  // --- basalt canyon -------------------------------------------------------
  const grain = canvasTexture(256, (g, n) => {
    const im = g.createImageData(n, n);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const v = 120 + 80 * noise(x / 22, y / 60, 1) + 36 * noise(x / 5, y / 9, 7) + 14 * noise(x / 1.5, y / 1.5, 3), i = (y * n + x) * 4;
      im.data[i] = im.data[i+1] = im.data[i+2] = v; im.data[i+3] = 255;
    }
    g.putImageData(im, 0, 0);
  });
  const R = .62, SEG = 2.3, list = [];
  const put = (x, y, z, h, r) => list.push([x, y, z, h, r]);
  for (let q = -22; q <= 22; q++) for (let r = -17; r <= 3; r++) {
    const x = R * 1.75 * (q + (r & 1) / 2), z = R * 1.52 * r;
    const far = smooth(-9, -15, z);
    if (Math.abs(x) > 13 || (z > 0 && Math.abs(x) < 4.6)) continue;
    const rim = -.9 - 2.8 * hash(q, 1, r) + smooth(3, 11, Math.abs(x)) * 2.6;    // broken skyline
    for (let i = 0; i < Math.ceil((DEPTH + 6) / SEG); i++) {
      const y = rim - SEG * (i + .5);
      const gap = 2.75 + 2.5 * noise(x * .22 + 9, y * .13, z * .25) + z * -.04 - far * 6;
      const d = Math.abs(x) - gap;
      if (d < 0 || (d > 3.8 && i > 1 && z > -10)) continue;                       // hide what can't be seen
      put(x, y, z, SEG * (.97 + .03 * hash(q, i, r)), R * (.95 + .07 * hash(q, i, r + 5)));
    }
  }
  for (let i = 0; i < 46; i++) {                                                  // stepping stones in the water
    const a = hash(i, 2, 3) * 6.283, d = 2 + 3.4 * hash(i, 5, 1);
    const x = Math.cos(a) * d * 1.15, z = Math.sin(a) * d * .8 - 1.6;
    if (z < 2.2 && !(Math.abs(x) < 1.9 && z > -1.7)) put(x, WATER - .55 + .6 * hash(i, 9, 2), z, 1.3, R * (.62 + .3 * hash(i, 4, 4)));
  }
  const prism = new T.CylinderGeometry(.965, 1, 1, 6, 1).toNonIndexed(); prism.computeVertexNormals();
  const rock = new T.MeshStandardMaterial({ color: '#3b3942', roughness: .74, metalness: .08, bumpMap: grain, bumpScale: 1.3, roughnessMap: grain });
  const cols = new T.InstancedMesh(prism, rock, list.length), o = new T.Object3D(), tint = new T.Color();
  list.forEach(([x, y, z, h, r], i) => {
    o.position.set(x, y, z); o.scale.set(r, h, r);
    o.rotation.set((hash(i, 1, 1) - .5) * .03, Math.PI / 6 + (hash(i, 2, 1) - .5) * .12, (hash(i, 3, 1) - .5) * .03);
    o.updateMatrix(); cols.setMatrixAt(i, o.matrix); cols.setColorAt(i, tint.setScalar(.62 + .6 * hash(i, 4, 1)));
  });
  cols.frustumCulled = false; scene.add(cols);

  // --- the mark ------------------------------------------------------------
  const glow = canvasTexture(256, (g, n) => {
    const l = g.createLinearGradient(0, 0, n, n);
    [[0,'#5a1fff'],[.22,'#7132ff'],[.42,'#2b5cff'],[.6,'#8a4dff'],[.8,'#ff6fc4'],[1,'#5a1fff']].forEach(s => l.addColorStop(...s));
    g.fillStyle = l; g.fillRect(0, 0, n, n);
  });
  glow.colorSpace = T.SRGBColorSpace; glow.repeat.set(.34, .34);
  const skin = new T.MeshPhysicalMaterial({ color: '#0d0819', metalness: .55, roughness: .24, clearcoat: 1, clearcoatRoughness: .12, emissive: '#fff', emissiveMap: glow, emissiveIntensity: 0, envMapIntensity: 3.2 });
  const mark = new T.Group(), parts = blades.map((d, i) => {
    const g = new T.ExtrudeGeometry(shapeFrom(d), { depth: .26, bevelEnabled: true, bevelSize: .035, bevelThickness: .06, bevelSegments: 4, curveSegments: 20 });
    g.computeBoundingBox(); const c = g.boundingBox.getCenter(new T.Vector3()); g.translate(-c.x, -c.y, -c.z);
    const m = new T.Mesh(g, skin); m.userData = { home: c.setZ(0), i }; mark.add(m); return m;
  });
  scene.add(mark);
  const halo = new T.Sprite(new T.SpriteMaterial({ depthWrite: false, blending: T.AdditiveBlending, transparent: true, map: canvasTexture(128, (g, n) => {
    const r = g.createRadialGradient(n/2, n/2, 0, n/2, n/2, n/2);
    r.addColorStop(0, 'rgba(130,80,255,.75)'); r.addColorStop(.35, 'rgba(100,50,255,.24)'); r.addColorStop(1, 'rgba(60,20,200,0)');
    g.fillStyle = r; g.fillRect(0, 0, n, n);
  }) }));
  scene.add(halo);
  const lamp = new T.PointLight('#bda6ff', 0, 17, 1.55), key = new T.DirectionalLight('#b9c6ff', 1.1), front = new T.PointLight('#ff86c8', 0, 9, 1.7);
  key.position.set(-3, 9, -5); scene.add(lamp, key, front);

  // --- frames: the logo's rounded square, drawn as thin light ----------------
  const outline = (s, r) => { const p = new T.Shape(); p.moveTo(-s + r, -s); p.lineTo(s - r, -s); p.quadraticCurveTo(s, -s, s, -s + r); p.lineTo(s, s - r); p.quadraticCurveTo(s, s, s - r, s); p.lineTo(-s + r, s); p.quadraticCurveTo(-s, s, -s, s - r); p.lineTo(-s, -s + r); p.quadraticCurveTo(-s, -s, -s + r, -s); return p; };
  const fs = outline(1.72, .5); fs.holes.push(outline(1.665, .47));
  const fg = new T.ExtrudeGeometry(fs, { depth: .05, bevelEnabled: false, curveSegments: 16 });
  const frames = [.2, .38, .56, .74].map((at, i) => {
    const m = new T.Mesh(fg, new T.MeshBasicMaterial({ color: ['#b49aff', '#7fa2ff', '#ff9ad6', '#b49aff'][i] }));
    m.position.y = -DEPTH * at; m.userData.at = at; scene.add(m); return m;
  });

  // --- dust ------------------------------------------------------------------
  const N = small ? 220 : 480, dp = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) dp.set([(hash(i, 1, 0) - .5) * 11, (hash(i, 2, 0) - .5) * 14, hash(i, 3, 0) * -7 + 4], i * 3);
  const dust = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(dp, 3)), new T.PointsMaterial({ color: '#b7a4ff', size: .022, transparent: true, opacity: .55, depthWrite: false }));
  scene.add(dust);

  // --- water -----------------------------------------------------------------
  const water = new Reflector(new T.PlaneGeometry(34, 26), {
    textureWidth: small ? 384 : 768, textureHeight: small ? 384 : 768, clipBias: .003,
    shader: {
      name: 'Water', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, time: { value: 0 } },
      vertexShader: 'uniform mat4 textureMatrix;varying vec4 vUv;varying vec3 vP;void main(){vUv=textureMatrix*vec4(position,1.);vP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `uniform sampler2D tDiffuse;uniform float time;varying vec4 vUv;varying vec3 vP;
        void main(){vec2 p=vP.xz;float r=length(p);
        vec2 w=vec2(sin(p.y*7.+time*1.1+sin(p.x*3.)),cos(p.x*6.-time*.9+sin(p.y*4.)))*.011+normalize(p+.001)*sin(r*9.-time*2.4)*.012*exp(-r*.35);
        vec4 u=vUv;u.xy+=w*u.w;vec3 c=texture2DProj(tDiffuse,u).rgb*.82;
        c=mix(c,vec3(.022,.016,.046),smoothstep(5.,13.,r));gl_FragColor=vec4(c+vec3(.006,.003,.016),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        }`
    }
  });
  water.rotation.x = -Math.PI / 2; water.position.y = WATER; scene.add(water);

  // --- motion ------------------------------------------------------------------
  // x and y place the mark on screen, as a share of half the width and height
  const target = { p: 0, x: 0, y: 0, scatter: 0, dim: 0 }, now = { p: 0, x: 0, y: 0, scatter: 0, v: 0, set: false };
  let W = 0, H = 0, dpr = Math.min(devicePixelRatio || 1, small ? 1.5 : 1.75), last = 0, born = 0, slow = 0, mx = 0, my = 0, spin = 0;
  const resize = () => { W = canvas.clientWidth; H = canvas.clientHeight; gl.setPixelRatio(dpr); gl.setSize(W, H, false); cam.aspect = W / H; cam.fov = W < H ? 54 : 42; cam.updateProjectionMatrix(); };
  addEventListener('resize', () => { resize(); if (still) frame(last + 16, true); });
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; } });

  function frame(t, force) {
    if (!still) requestAnimationFrame(frame);
    if (!force && (document.hidden || target.dim > .97)) { last = t; return; }
    const ms = t - last, dt = Math.min(.05, ms / 1000); last = t; born ||= t;
    if (!still && t - born > 2500 && ms < 400) {                                   // ease resolution down on slow devices
      slow = slow * .95 + ms * .05;
      if (slow > 27 && dpr > .75) { dpr = Math.max(.75, dpr - .25); slow = 12; resize(); }
    }
    const k = still ? 1 : 1 - Math.exp(-dt * 4.5), was = now.p;
    now.p += (target.p - now.p) * k; if (!now.set) { now.set = true; now.p = target.p; now.x = target.x; now.y = target.y; }
    now.x += (target.x - now.x) * k * .7; now.y += (target.y - now.y) * k * .7; now.scatter += (target.scatter - now.scatter) * k * .7;
    now.v = now.v * .9 + Math.abs(now.p - was) * 6;
    const time = still ? 0 : (t - born) / 1000, wake = still ? 1 : smooth(.3, 2, time), p = now.p, land = smooth(.9, 1, p);
    const y = .55 - p * DEPTH - land * .3, tall = W < H;

    spin += dt * (.16 + now.v * 5) * (1 - land * .85);
    mark.position.set(0, y + Math.sin(time * .8) * .06, 0);
    mark.scale.setScalar(tall ? .74 : 1);
    mark.rotation.set(-.12 + my * .25, Math.sin(time * .45) * .28 * (1 - land * .6) + mx * .5 + Math.sin(p * 21) * .6 * (1 - land), 0);
    const turn = -spin * .5, quarter = Math.PI / 2;                                // four-fold logo: stop on the nearest quarter turn
    mark.rotation.z = turn + (Math.round(turn / quarter) * quarter - turn) * land;
    // settle upright and facing the viewer at the start and on landing
    const s = now.scatter;
    parts.forEach(m => {
      const h = m.userData.home, a = Math.atan2(h.y, h.x) + spin * s * 1.4, r = Math.hypot(h.x, h.y) * (1 + s * 1.15);
      m.position.set(Math.cos(a) * r, Math.sin(a) * r, s * Math.sin(time * .9 + m.userData.i * 1.7) * .5);
      m.rotation.set(s * (.5 + m.userData.i * .2) * Math.sin(time * .5 + m.userData.i), s * .9 * Math.cos(time * .4 + m.userData.i * 2), spin * s * 1.4);
    });
    glow.offset.set(time * .035 + p * .6, time * .02);
    const pulse = 1 + .06 * Math.sin(time * 1.7);
    skin.emissiveIntensity = wake * 1.15 * pulse; lamp.intensity = wake * 54 * pulse; front.intensity = wake * 11;
    lamp.position.set(0, y, .9); front.position.set(-1.4, y - 1.6, 1.6);
    halo.position.set(0, y, -.9); halo.scale.setScalar((6.4 + s * 2) * (tall ? .74 : 1)); halo.material.opacity = wake * .8;
    frames.forEach((f, i) => { const d = p - f.userData.at; f.rotation.set(1.25 + d * 5, d * 9 + i, d * 6 + time * .08); f.visible = Math.abs(d) < .16; });
    dust.position.y = cam.position.y + ((time * .12 + p * 9) % 2) - 1;
    water.visible = p > .7; water.material.uniforms.time.value = time;

    cam.position.set(mx * .5, y + .35 + land * .55 - my * .3, tall ? 9.4 : 8.1);
    cam.lookAt(0, y, 0);
    cam.setViewOffset(W, H, -now.x * W / 2, now.y * H / 2, W, H);
    gl.render(scene, cam);
  }
  resize();
  if (still) frame(16, true); else requestAnimationFrame(frame);
  return { target, draw: () => still && frame(last + 16, true), stats: () => ({ dpr, columns: list.length, p: now.p }) };
}
