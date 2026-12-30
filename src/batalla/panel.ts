// El panel de ala que remacha Rosie: una chapa de aluminio curvada que la grúa del taller baja con dos cadenas y se vuelve a llevar.
import * as THREE from 'three';
import { fogonazo, soltar, v3 } from './efectos.ts';
import { scene } from './escenario.ts';
import type { Luchador } from './luchador.ts';
import { cadaCuadro, durante, mundo } from './tiempo.ts';

const ANCHO = 1.5, ALTO = 1.15, GRUESO = 0.035, CENTRO = 1.28; // metros, y la altura a la que queda
const ALEJADO = 0.622; // metros delante de ella: donde llega el punzón en su gesto de animar.py
const SESGO = 0.52; // radianes que cuelga girado en el primer bando: recto se vería de canto
const FUERA = 7; // metros que sube para salir de cuadro
const COMBA = 0.16; // metros que se curva hacia atrás en los cantos de arriba y de abajo

function dibujar() {
  const c = document.createElement('canvas'), g = c.getContext('2d')!, W = (c.width = 768), H = (c.height = 588), azar = (a: number, b: number) => a + Math.random() * (b - a);
  g.fillStyle = '#b4b9bd'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${Math.random() < 0.5 ? '70,76,82' : '235,238,240'},${azar(0.03, 0.1)})`; g.lineWidth = azar(0.5, 2); const y = azar(0, H), x = azar(-200, W); g.beginPath(); g.moveTo(x, y); g.lineTo(x + azar(80, 400), y + azar(-2, 2)); g.stroke(); }
  for (let i = 0; i < 26; i++) { const x = azar(0, W), y = azar(0, H), r = azar(30, 120), d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, 'rgba(84,78,68,.20)'); d.addColorStop(1, 'rgba(84,78,68,0)'); g.fillStyle = d; g.fillRect(0, 0, W, H); }
  g.strokeStyle = 'rgba(48,50,54,.75)'; g.lineWidth = 3;
  for (const x of [W * 0.34, W * 0.72]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } // juntas entre chapas
  g.beginPath(); g.moveTo(0, H * 0.5); g.lineTo(W, H * 0.5); g.stroke();
  const remache = (x: number, y: number) => {
    g.fillStyle = 'rgba(50,48,44,.6)'; g.beginPath(); g.arc(x + 1, y + 2, 7, 0, 7); g.fill();
    g.fillStyle = '#c9cdd0'; g.beginPath(); g.arc(x, y, 5.4, 0, 7); g.fill();
    g.fillStyle = '#eef0f2'; g.beginPath(); g.arc(x - 1.4, y - 1.6, 2, 0, 7); g.fill();
  };
  for (let y = 18; y < H; y += 32) for (const x of [16, W * 0.34 - 15, W * 0.34 + 15, W * 0.72 - 15, W * 0.72 + 15, W - 16]) remache(x, y);
  for (let x = 46; x < W; x += 32) for (const y of [16, H * 0.5 - 15, H * 0.5 + 15, H - 16]) remache(x, y);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
const comba = (y: number) => -COMBA * (y / (ALTO / 2)) ** 2;
function construir() {
  const chapa = new THREE.BoxGeometry(ANCHO, ALTO, GRUESO, 1, 16, 1), p = chapa.getAttribute('position');
  for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + comba(p.getY(i)));
  chapa.computeVertexNormals();
  const metal = { metalness: 0.75, roughness: 0.42 }, hierro = new THREE.MeshStandardMaterial({ color: '#4a4744', metalness: 0.7, roughness: 0.6 });
  const o = new THREE.Group(), cara = new THREE.MeshStandardMaterial({ map: dibujar(), ...metal }), canto = new THREE.MeshStandardMaterial({ color: '#8d9296', ...metal });
  o.add(new THREE.Mesh(chapa, [canto, canto, canto, canto, cara, cara]));
  for (const x of [-0.5, 0, 0.5]) { // costillas por detrás
    const c = new THREE.BoxGeometry(0.05, ALTO * 0.96, 0.07, 1, 12, 1), q = c.getAttribute('position');
    for (let i = 0; i < q.count; i++) q.setZ(i, q.getZ(i) + comba(q.getY(i)) - 0.05);
    c.computeVertexNormals();
    o.add(new THREE.Mesh(c.translate(x, 0, 0), canto));
  }
  const PASO = 0.062, n = Math.ceil((FUERA + 1) / PASO), eslabones = new THREE.InstancedMesh(new THREE.TorusGeometry(0.026, 0.0075, 6, 10).scale(0.72, 1.45, 1), hierro, n * 2), m = new THREE.Matrix4(), giro = new THREE.Matrix4();
  for (const [k, x] of [-0.52, 0.52].entries()) {
    for (let i = 0; i < n; i++) eslabones.setMatrixAt(k * n + i, m.makeTranslation(x, ALTO / 2 + 0.05 + i * PASO, comba(ALTO / 2)).multiply(giro.makeRotationY((i % 2) * Math.PI / 2)));
    o.add(new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.10, 0.06).translate(x, ALTO / 2, comba(ALTO / 2)), hierro)); // la mordaza que lo sujeta
  }
  o.add(eslabones);
  o.traverse((x) => { x.castShadow = x.receiveShadow = true; x.frustumCulled = false; });
  return o;
}
let panel: THREE.Group | undefined;
const cabeza = new THREE.SphereGeometry(0.02, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI / 2).scale(1, 1, 0.7);

/** La grúa se lo baja delante. Devuelve cómo clavar un remache y cómo llevárselo. */
export function bajarPanel(l: Luchador, dura: number) {
  const frente = l.raiz.rotation.y, rumbo = frente + (l.u.bando ? 0 : SESGO);
  const o = (panel ??= construir()), k = l.raiz.scale.y, sitio = l.raiz.position.clone().add(v3(Math.sin(frente), 0, Math.cos(frente)).multiplyScalar(ALEJADO * k)).setY(CENTRO * k);
  const puestos: THREE.Mesh<THREE.BufferGeometry, THREE.MeshStandardMaterial>[] = [], t0 = mundo.t;
  let alto = FUERA, golpe = 0, fuera = false;
  o.rotation.set(0, rumbo + Math.PI, 0, 'YXZ');
  scene.add(o);
  void durante(dura, (u) => { alto = FUERA * (1 - u) ** 2.2; });
  void cadaCuadro((dt) => { // cuelga de las cadenas: se mece al llegar y tiembla con cada remache
    const t = mundo.t - t0;
    golpe *= Math.exp(-14 * dt);
    o.position.copy(sitio).setY(sitio.y + alto);
    o.rotation.x = 0.05 * Math.exp(-2.2 * Math.max(0, t - dura * 0.7)) * Math.sin(7 * t) * Math.min(1, t) - golpe * 0.02;
    return fuera;
  });
  return {
    remachar(punta: THREE.Vector3) {
      const p = o.worldToLocal(punta.clone());
      p.set(THREE.MathUtils.clamp(p.x, -0.7, 0.7), THREE.MathUtils.clamp(p.y, -0.5, 0.5), 0);
      p.z = GRUESO / 2 + comba(p.y);
      const r = new THREE.Mesh(cabeza, new THREE.MeshStandardMaterial({ color: '#c9cdd0', metalness: 0.7, roughness: 0.4, emissive: '#ff6a1a', emissiveIntensity: 4 })), en = o.localToWorld(p.clone());
      r.position.copy(p);
      o.add(r);
      puestos.push(r);
      golpe = 1;
      void durante(1.1, (u) => { r.material.emissiveIntensity = 4 * (1 - u) ** 2; }); // sale al rojo y se enfría
      const hacia = v3(-Math.sin(rumbo), 0.5, -Math.cos(rumbo));
      soltar(en, { color: '#ffb35a', n: 14, fuerza: 3.4, vida: 0.4, tam: 0.05, peso: 9, freno: 0.6, hacia });
      if (puestos.length === 1) void fogonazo(en, '#ffa04a', 12, 0.25); // un solo destello, por la fotosensibilidad
    },
    async llevar(tarda: number) {
      await durante(tarda, (u) => { alto = FUERA * u ** 2.4; });
      fuera = true;
      scene.remove(o);
      for (const r of puestos) { o.remove(r); r.material.dispose(); }
    },
  };
}
