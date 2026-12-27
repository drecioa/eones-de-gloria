// El águila de Zeus: un águila real construida pluma a pluma. Mira hacia +z, como las flechas, para apuntarla con lookAt.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { scene } from './escenario.ts';

const PLUMA = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.82, side: THREE.DoubleSide }), CUERNO = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.32 });
const OSCURA = '#2b1a0e', PARDA = '#5a3a1e', DORADA = '#a8743a', PICO = '#e0a52a', NEGRO = '#17130f';

const mezcla = (a: string, b: string, k: number) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;

/** Pinta cada vértice con la mezcla de dos colores que diga `k`, de 0 a 1, y una veta que cambia de uno a otro. */
function pintar(g: THREE.BufferGeometry, uno: string, otro: string, k: (x: number, y: number, z: number) => number, veta = 0.25) {
  const p = g.getAttribute('position'), a = new THREE.Color(uno), b = new THREE.Color(otro), c = new THREE.Color(), color: number[] = [];
  for (let i = 0; i < p.count; i++) color.push(...c.lerpColors(a, b, THREE.MathUtils.clamp(k(p.getX(i), p.getY(i), p.getZ(i)), 0, 1)).multiplyScalar(1 + veta * Math.sin(p.getX(i) * 91 + p.getZ(i) * 57 + i)).toArray());
  return g.setAttribute('color', new THREE.Float32BufferAttribute(color, 3));
}
/** Una pluma que nace en el origen y apunta a -z: abombada, con el cañón oscuro y acabada en punta redonda. */
function pluma(largo: number, ancho: number, base: string, punta: string, sube = 0) {
  const g = new THREE.PlaneGeometry(1, 1, 2, 5).rotateX(-Math.PI / 2).translate(0, 0, -0.5), p = g.getAttribute('position');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) * 2, k = -p.getZ(i);
    p.setXYZ(i, x * ancho * 0.5 * Math.min(1, 0.45 + k * 2) * Math.sqrt(Math.max(0, 1 - Math.max(0, (k - 0.6) / 0.4) ** 2)), ancho * 0.16 * (1 - x * x) + sube * k * k, -k * largo);
  }
  return pintar(g, base, punta, (x, _y, z) => (-z / largo) ** 1.3 + (Math.abs(x) < 1e-4 ? 0.3 : 0), 0.12);
}
const bola = (x: number, y: number, z: number, rx: number, ry: number, rz: number) => new THREE.SphereGeometry(1, 12, 9).scale(rx, ry, rz).translate(x, y, z);
/** Cono hacia +z que se curva hacia abajo: pico y garras. */
function gancho(radio: number, largo: number, cae: number) {
  const g = new THREE.ConeGeometry(radio, largo, 8, 5).rotateX(Math.PI / 2).translate(0, 0, largo / 2), p = g.getAttribute('position');
  for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) - cae * (p.getZ(i) / largo) ** 2);
  g.computeVertexNormals();
  return g;
}
const malla = (gs: THREE.BufferGeometry[], m = PLUMA) => { const o = new THREE.Mesh(mergeGeometries(gs), m); o.castShadow = true; return o; };
const grupo = (x: number, y: number, z: number, ...hijos: THREE.Object3D[]) => { const g = new THREE.Group(); g.position.set(x, y, z); if (hijos.length) g.add(...hijos); return g; };

export const aguila = new THREE.Group();
// Cuerpo: un huso cubierto de plumas pequeñas en espiral, con la nuca dorada.
const PERFIL = [[0.02, -0.44], [0.1, -0.3], [0.16, -0.1], [0.175, 0.08], [0.14, 0.24], [0.1, 0.36], [0.086, 0.46], [0.08, 0.54], [0.05, 0.6]], cuerpo: THREE.BufferGeometry[] = [];
const alza = (z: number) => 0.03 * THREE.MathUtils.smoothstep(z, 0.12, 0.42); // el cuello sube hasta la cabeza
const huso = new THREE.LatheGeometry(PERFIL.map(([r, z]) => new THREE.Vector2(r, z)), 14).rotateX(Math.PI / 2), pv = huso.getAttribute('position');
for (let i = 0; i < pv.count; i++) pv.setY(i, pv.getY(i) + alza(pv.getZ(i)));
cuerpo.push(pintar(huso, OSCURA, PARDA, (_x, y) => 0.5 - y * 3));
const grueso = (z: number) => { const i = Math.max(1, PERFIL.findIndex(([, h]) => h >= z)), [a, b] = [PERFIL[i - 1], PERFIL[i]]; return a[0] + ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]); };
for (let i = 0; i < 190; i++) {
  const z = -0.26 + (0.83 * i) / 190, a = i * 2.4, r = grueso(z), nuca = alza(z) / 0.03;
  cuerpo.push(pluma(0.15 - z * 0.14, 0.085 - z * 0.07, mezcla(OSCURA, PARDA, nuca), mezcla(i % 3 ? OSCURA : PARDA, DORADA, nuca * (0.8 + 0.2 * (i % 2))), 0.01).rotateX(-0.12).translate(0, r, z).rotateZ(a).translate(0, alza(z), 0));
}
cuerpo.push(pintar(bola(0, 0.032, 0.5, 0.08, 0.078, 0.11), PARDA, DORADA, (_x, y) => 0.4 + y * 5));
for (const x of [-1, 1]) cuerpo.push(pintar(bola(x * 0.055, 0.082, 0.565, 0.02, 0.01, 0.04).rotateZ(-x * 0.1), PARDA, OSCURA, () => 0.5)); // cejas: le dan la mirada
aguila.add(malla(cuerpo), malla([
  pintar(gancho(0.042, 0.115, 0.07).scale(0.75, 1.1, 1).translate(0, 0.035, 0.585), PICO, NEGRO, (_x, _y, z) => (z - 0.63) * 14, 0),
  ...[-1, 1].map((x) => pintar(bola(x * 0.066, 0.056, 0.565, 0.015, 0.015, 0.015), '#ffb020', NEGRO, (_x, _y, z) => (z > 0.57 ? 1 : 0), 0)),
], CUERNO));

const cola = grupo(0, 0.01, -0.36, malla([-4, 4, -3, 3, -2, 2, -1, 1, 0].map((i) => pluma(0.42 - Math.abs(i) * 0.008, 0.11, DORADA, NEGRO).translate(0, 0.02 - Math.abs(i) * 0.004, 0).rotateY(-i * 0.11))));
aguila.add(cola);

/** Alas, manos y patas de cada lado. El lado izquierdo es el derecho con la x del revés. */
const lados = [1, -1].map((s) => {
  const fila = (n: number, hace: (i: number, k: number) => THREE.BufferGeometry) => Array.from({ length: n }, (_, i) => hace(i, i / (n - 1)));
  // Cada fila tapa el nacimiento de la siguiente, como las tejas.
  const mano = grupo(0.6, 0, 0.09, malla([
    ...fila(9, (i, k) => pluma(0.56 + 0.24 * Math.sin(k * 2.2), 0.105, PARDA, NEGRO, 0.09).rotateY(-0.12 - k * 1.25).translate(0.02 + 0.2 * k, 0.004 * i, -0.02)),
    ...fila(8, (_i, k) => pluma(0.3, 0.085, PARDA, OSCURA, 0.02).rotateY(-0.1 - k * 1.2).translate(0.01 + 0.2 * k, 0.045, 0)),
    ...fila(8, (_i, k) => pluma(0.16, 0.07, DORADA, PARDA).rotateY(-0.1 - k * 1.1).translate(0.2 * k, 0.06, 0.02)),
    pintar(bola(0.1, 0.025, 0.005, 0.15, 0.035, 0.045), PARDA, DORADA, (_x, y) => y * 18),
  ]));
  const ala = grupo(0.1, 0.07, 0.16, mano, malla([
    ...fila(10, (i, k) => pluma(0.5 - 0.06 * k, 0.115, PARDA, OSCURA, 0.03).translate(0.02 + 0.6 * k, 0.003 * (i % 2), 0.08 * k - 0.04)),
    ...fila(10, (_i, k) => pluma(0.3, 0.095, PARDA, OSCURA).translate(0.02 + 0.59 * k, 0.03, 0.08 * k - 0.01)),
    ...fila(11, (_i, k) => pluma(0.17, 0.08, DORADA, PARDA).translate(0.6 * k, 0.045, 0.09 * k + 0.02)),
    pintar(bola(0.3, 0.015, 0, 0.34, 0.04, 0.055).rotateY(-0.14), PARDA, DORADA, (_x, y) => y * 18),
  ]));
  const dedo = (giro: number) => [pintar(new THREE.CylinderGeometry(0.012, 0.016, 0.09, 7).rotateX(Math.PI / 2).translate(0, 0, 0.045).rotateY(giro).translate(0, -0.27, 0), PICO, PARDA, () => 0.15), pintar(gancho(0.014, 0.085, 0.06).translate(0, 0, 0.085).rotateY(giro).translate(0, -0.27, 0), NEGRO, NEGRO, () => 0, 0)];
  const pata = grupo(0.075, -0.08, -0.08, malla([pintar(bola(0, -0.05, 0, 0.055, 0.11, 0.065), PARDA, DORADA, (_x, y) => -y * 5)]),
    malla([pintar(new THREE.CylinderGeometry(0.018, 0.015, 0.16, 8).translate(0, -0.2, 0), PICO, PARDA, () => 0.15), ...[-0.5, 0, 0.5, Math.PI].flatMap(dedo)], CUERNO));
  const lado = grupo(0, 0, 0, ala, pata);
  lado.scale.x = s;
  aguila.add(lado);
  return { ala, mano, pata };
});

/** Pone la postura. `aleteo`: alas de -1 (abajo) a 1 (arriba). `plegada`, de 0 a 1: recogidas para el picado. `garras`, de 0 a 1: patas de recogidas a echadas hacia delante. */
export function posarAguila(aleteo: number, plegada: number, garras: number) {
  for (const { ala, mano, pata } of lados) {
    ala.rotation.set(0, 0.5 * plegada, 0.12 + 0.62 * aleteo * (1 - plegada) + 0.2 * plegada);
    mano.rotation.set(0, 0.95 * plegada, 0.1 + 0.4 * aleteo * (1 - plegada));
    pata.rotation.x = 1.35 - 2.3 * garras; // recogidas van hacia la cola
  }
  cola.rotation.x = -0.5 * garras;
  cola.scale.x = 0.55 + 0.75 * garras;
}
aguila.visible = false;
scene.add(aguila);
