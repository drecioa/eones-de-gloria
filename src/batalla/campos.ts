// Los campos de tierra: suelo, ruedo, telón pintado, atrezo y ambiente de cada uno. Todo se dibuja o se modela aquí, sin descargas.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Campo } from '../reglas/campana.ts';
import { piso, soltar, v3 } from './efectos.ts';
import { fondo, lejos, scene, telon, tierra } from './escenario.ts';
import { calma, mundo } from './tiempo.ts';

type G = CanvasRenderingContext2D;
type Tierra = Exclude<Campo, 'mar'>;
type Mota = Parameters<typeof soltar>[1];

// Azar con semilla: cada campo sale siempre igual.
let semilla = 1;
const az = (a = 0, b = 1) => a + ((semilla = (semilla * 16807) % 2147483647) / 2147483647) * (b - a);

function textura(ancho: number, alto: number, pinta: (g: G) => void, repite = false) {
  const c = document.createElement('canvas');
  c.width = ancho;
  c.height = alto;
  pinta(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repite) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
/** Mancha redonda que se deshace hacia el borde. `color` va como #rrggbb. */
function borron(g: G, x: number, y: number, rx: number, ry: number, color: string, alfa = 1) {
  const d = g.createRadialGradient(0, 0, 0, 0, 0, 1);
  d.addColorStop(0, color);
  d.addColorStop(1, color + '00');
  g.save();
  g.translate(x, y);
  g.scale(rx, ry);
  g.globalAlpha = alfa;
  g.fillStyle = d;
  g.fillRect(-1, -1, 2, 2);
  g.restore();
}

// ---- Suelo: una baldosa que se repite ----

interface Suelo { base: string; manchas: string[]; juntas?: 'losas' | 'adoquin'; /** Briznas de hierba (de pie) u ondas de arena (tumbadas). */ trazos?: [color: string, n: number, largo: number, dePie: boolean]; /** Metros que cubre la baldosa. */ metros: number; relieve: number }
const L = 1024;
function pintarSuelo(g: G, { base, manchas, juntas, trazos }: Suelo) {
  g.fillStyle = base;
  g.fillRect(0, 0, L, L);
  for (let i = 0; i < 6000; i++) {
    const r = az() ** 6 * L * 0.09 + 0.6, x = az(0, L), y = az(0, L);
    g.fillStyle = manchas[i % manchas.length];
    g.globalAlpha = az(0, 0.1);
    // Lo que se sale por un lado entra por el otro, para que no se note dónde se repite.
    for (const dx of [0, -L]) for (const dy of [0, -L]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, 7); g.fill(); }
  }
  if (trazos) {
    const [color, n, largo, dePie] = trazos;
    g.strokeStyle = color;
    g.lineWidth = 1.6;
    for (let i = 0; i < n; i++) {
      const x = az(0, L), y = az(0, L), l = largo * az(0.5, 1);
      g.globalAlpha = az(0.1, 0.4);
      g.beginPath();
      g.moveTo(x, y);
      if (dePie) g.lineTo(x + az(-4, 4), y - l); else g.quadraticCurveTo(x + l / 2, y + az(-7, 7), x + l, y);
      g.stroke();
    }
  }
  g.globalAlpha = 1;
  if (juntas === 'losas') {
    g.strokeStyle = 'rgba(22,18,16,.8)';
    g.lineWidth = L / 170;
    for (let f = 0; f < 4; f++) {
      const y = (f * L) / 4;
      g.strokeRect(-9, y, L + 18, L / 4);
      for (let k = 0; k < 2; k++) {
        const x = ((k + (f % 2) / 2) * L) / 2 + 3;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x, y + L / 4);
        g.stroke();
      }
    }
  } else if (juntas === 'adoquin') {
    const lado = L / 8;
    g.strokeStyle = 'rgba(20,16,14,.75)';
    g.lineWidth = 5;
    for (let f = 0; f < 8; f++) for (let k = -1; k < 8; k++) {
      g.beginPath();
      g.roundRect((k + (f % 2) / 2) * lado + 3, f * lado + 3, lado - 6, lado - 6, 16);
      g.fillStyle = az() < 0.5 ? `rgba(0,0,0,${az(0, 0.16)})` : `rgba(255,255,255,${az(0, 0.12)})`;
      g.fill();
      g.stroke();
    }
  }
}

// ---- Ruedo: el dibujo del centro, donde se pelea. 16 m de lado ----

const R = 2048, U = (R / 16) * 0.85; // píxeles por unidad de radio
/** Coronas de piedra de dentro afuera: radios, color, y en cuántas dovelas se parte (alternando con `otro`). */
function anillos(g: G, lista: [r0: number, r1: number, color: string, n?: number, otro?: string][]) {
  g.lineWidth = 3;
  g.strokeStyle = 'rgba(20,15,10,.55)';
  for (const [r0, r1, color, n = 1, otro] of lista) for (let i = 0; i < n; i++) {
    const a = (i / n) * 6.2832, b = ((i + 1) / n) * 6.2832;
    g.beginPath();
    g.arc(R / 2, R / 2, r1 * U, a, b);
    g.arc(R / 2, R / 2, r0 * U, b, a, true);
    g.closePath();
    g.fillStyle = otro && i % 2 ? otro : color;
    g.fill();
    g.stroke();
  }
  // La piedra no es lisa: se mancha solo donde hay dibujo.
  g.globalCompositeOperation = 'source-atop';
  for (let i = 0; i < 1600; i++) borron(g, az(0, R), az(0, R), az(6, 60), az(6, 60), az() < 0.55 ? '#000000' : '#ffffff', az(0.03, 0.2));
  g.globalCompositeOperation = 'source-over';
}
/** Manchas sueltas alrededor del centro: tierra pisada, nieve apartada, barro. Con `borra`, se comen lo ya pintado, como el desgaste. */
function huella(g: G, color: string, radio: number, n: number, borra = false) {
  if (borra) g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < n; i++) {
    const d = radio * U * Math.sqrt(az()) * (borra ? 1.15 : 1), a = az(0, 6.2832), r = az(0.15, 1.1) * U * (1.15 - d / (radio * U * 1.2));
    borron(g, R / 2 + Math.cos(a) * d, R / 2 + Math.sin(a) * d * 0.8, r, r * az(0.5, 1), color, az(0.05, borra ? 0.8 : 0.3));
  }
  g.globalCompositeOperation = 'source-over';
}

// ---- Telón: lo lejano, pintado. Solo se ve su parte de abajo, y el pie se funde con la bruma ----

const W = 4096, H = 410; // las proporciones del telón
function cielo(g: G, ...colores: string[]) {
  const d = g.createLinearGradient(0, 0, 0, H * 0.8);
  colores.forEach((c, i) => d.addColorStop(i / (colores.length - 1), c));
  g.fillStyle = d;
  g.fillRect(0, 0, W, H);
}
function astro(g: G, x: number, y: number, r: number, color: string) {
  borron(g, x * W, y * H, r * 9, r * 9, color, 0.55);
  borron(g, x * W, y * H, r * 3, r * 3, '#ffffff', 0.5);
  g.fillStyle = color;
  g.beginPath();
  g.arc(x * W, y * H, r, 0, 7);
  g.fill();
}
function nubes(g: G, color: string, n: number, y0: number, y1: number) {
  for (let i = 0; i < n; i++) {
    const x = az(0, W), y = az(y0, y1) * H, ancho = az(90, 260);
    for (let k = 0; k < 7; k++) borron(g, x + az(-1, 1) * ancho, y + az(-10, 10), ancho * az(0.3, 0.7), az(10, 26), color, 0.5);
  }
}
/** Silueta de sierra, loma o duna de lado a lado: `y` es su cota media y `alto` lo que sube, en partes del telón; `f`, cuántas cumbres caben. */
function perfil(g: G, color: string, y: number, alto: number, f: number, picos = false) {
  const fases = [az(0, 7), az(0, 7), az(0, 7), az(0, 7), az(0, 7)];
  g.beginPath();
  g.moveTo(0, H);
  for (let x = 0; x <= W; x += 6) {
    let n = 0;
    fases.forEach((p, i) => { const s = Math.sin((x / W) * f * 1.9 ** i * 6.2832 + p); n += (picos ? 1 - Math.abs(s) : s * 0.5 + 0.5) / 1.8 ** i; });
    g.lineTo(x, (y - (alto * n) / 2.1) * H);
  }
  g.lineTo(W, H);
  g.fillStyle = color;
  g.fill();
}
/** Hilera de copas o de abetos en una cota. */
function arboleda(g: G, color: string, y: number, alto: number, abetos = false) {
  g.fillStyle = color;
  for (let x = -20; x < W; x += az(10, 26)) {
    const h = alto * H * az(0.55, 1), b = y * H + az(0, 6);
    g.beginPath();
    if (abetos) { g.moveTo(x - h * 0.28, b); g.lineTo(x, b - h); g.lineTo(x + h * 0.28, b); } else g.ellipse(x, b - h * 0.5, h * 0.6, h * 0.55, 0, 0, 7);
    g.fill();
  }
  g.fillRect(0, y * H, W, H);
}
/** Funde el pie del telón con la bruma del suelo. */
function bruma(g: G, color: string, desde = 0.5) {
  const d = g.createLinearGradient(0, desde * H, 0, H * 0.93);
  d.addColorStop(0, color + '00');
  d.addColorStop(1, color);
  g.fillStyle = d;
  g.fillRect(0, 0, W, H);
}
/** Polígono cerrado con puntos en píxeles, para templos, pirámides y tejados. */
function forma(g: G, color: string, ...p: number[]) {
  g.fillStyle = color;
  g.beginPath();
  for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]);
  g.fill();
}

// ---- Atrezo: piezas sencillas con el color en los vértices, fundidas en una sola malla ----

let piezas: THREE.BufferGeometry[] = [], sombras: THREE.BufferGeometry[] = [], fuegos: THREE.Vector3[] = [];
const tinta = new THREE.Color();
/** Añade una pieza en su sitio. Se oscurece hacia el pie, como si el suelo le quitara luz. */
function pon(geo: THREE.BufferGeometry, color: string, x: number, y: number, z: number, giro = 0) {
  const g = geo.index ? geo.toNonIndexed() : geo, pos = g.rotateY(giro).translate(x, y, z).getAttribute('position'), c = new Float32Array(pos.count * 3);
  tinta.set(color).multiplyScalar(az(0.9, 1.08));
  for (let i = 0; i < pos.count; i++) {
    const k = 0.55 + 0.45 * Math.min(1, pos.getY(i) / 1.1);
    c.set([tinta.r * k, tinta.g * k, tinta.b * k], i * 3);
  }
  piezas.push(g.setAttribute('color', new THREE.BufferAttribute(c, 3)));
  // Lo que toca el suelo lo oscurece a su alrededor: sin eso parece que flota. Los muros largos no lo necesitan.
  g.computeBoundingBox();
  const { min, max } = g.boundingBox!, r = Math.max(max.x - min.x, max.z - min.z) * 0.75;
  if (min.y < 0.2 && r < 3.5) sombras.push(new THREE.PlaneGeometry(2 * r, 2 * r).rotateX(-Math.PI / 2).translate((min.x + max.x) / 2, 0.012, (min.z + max.z) / 2));
}
// En todas, `y` es la cota del pie.
const caja = (ancho: number, alto: number, fondo: number, color: string, x: number, y: number, z: number, giro = 0) => pon(new THREE.BoxGeometry(ancho, alto, fondo), color, x, y + alto / 2, z, giro);
const cil = (r1: number, r2: number, alto: number, color: string, x: number, y: number, z: number, lados = 12) => pon(new THREE.CylinderGeometry(r1, r2, alto, lados), color, x, y + alto / 2, z);
const cono = (r: number, alto: number, color: string, x: number, y: number, z: number, lados = 8) => pon(new THREE.ConeGeometry(r, alto, lados), color, x, y + alto / 2, z, az(0, 6));
const bola = (r: number, color: string, x: number, y: number, z: number, chata = 1) => pon(new THREE.IcosahedronGeometry(r, 1).scale(1, chata, az(0.8, 1.1)), color, x, y, z, az(0, 6));
const roca = (x: number, z: number, r: number, color: string) => bola(r, color, x, r * 0.4, z, az(0.6, 0.95));

function brasero(x: number, z: number, alto = 1.1) {
  cil(0.07, 0.13, alto, '#3a2c20', x, 0, z, 6);
  cil(0.36, 0.13, 0.26, '#5a4630', x, alto, z, 10);
  bola(0.24, '#ffb04a', x, alto + 0.24, z, 0.45);
  fuegos.push(v3(x, alto + 0.4, z));
}
function hoguera(x: number, z: number) {
  for (let i = 0; i < 6; i++) roca(x + Math.cos(i) * 0.5, z + Math.sin(i) * 0.5, 0.16, '#6a655f');
  for (let i = 0; i < 3; i++) pon(new THREE.CylinderGeometry(0.06, 0.07, 0.8, 6).rotateZ(1.1), '#3d2b1c', x, 0.2, z, i * 2.1);
  fuegos.push(v3(x, 0.3, z));
}
/** Penacho de hojas largas que caen hacia fuera: la copa de una palmera o, a ras de suelo, un helecho. */
function penacho(x: number, y: number, z: number, largo: number, n: number, color: string, cae = 1.5) {
  for (let i = 0; i < n; i++) pon(new THREE.ConeGeometry(largo * 0.13, largo, 4).scale(1, 1, 0.25).translate(0, largo / 2, 0).rotateZ(-cae * az(0.7, 1.25)), color, x, y, z, (i / n) * 6.2832 + az(0, 0.5));
}
function palmera(x: number, z: number, alto: number, hoja = '#5c7a3a') {
  const cae = az(-0.25, 0.25);
  for (let i = 0; i < 5; i++) cil(0.1, 0.13, alto / 5 + 0.03, '#7a6248', x + cae * (i / 5) ** 2 * alto, (i * alto) / 5, z, 7);
  penacho(x + cae * alto * 0.8, alto, z, 1.5, 9, hoja);
}
function barril(x: number, z: number) {
  cil(0.3, 0.3, 0.8, '#6b4a2e', x, 0, z, 10);
  for (const y of [0.12, 0.62]) cil(0.315, 0.315, 0.06, '#3a3632', x, y, z, 10);
}
/** Tambor de columna acanalada, de un metro de alto. */
const fuste = new THREE.CylinderGeometry(0.4, 0.4, 1, 40, 1).toNonIndexed();
{
  const p = fuste.getAttribute('position');
  for (let i = 0; i < p.count; i++) {
    const k = 1 - 0.07 * Math.abs(Math.sin(Math.atan2(p.getZ(i), p.getX(i)) * 10));
    p.setX(i, p.getX(i) * k).setZ(i, p.getZ(i) * k);
  }
  fuste.computeVertexNormals();
}
function columna(x: number, z: number, alto: number, color: string) {
  cil(0.56, 0.62, 0.28, color, x, 0, z, 20);
  pon(fuste.clone().scale(1, alto, 1), color, x, 0.28 + alto / 2, z);
}

// ---- Los campos ----

/** Los campos de `MODELADOS` no dibujan ruedo ni atrezo: los traen en su modelo. */
interface Tema { suelo: Suelo; ruedo?: (g: G) => void; telon: (g: G) => void; atrezo?: () => void; motas: Mota; humo?: boolean; polvo: string }
const TEMAS: Record<Tierra, Tema> = {
  templo: {
    suelo: { base: '#a39a8c', manchas: ['#4a423c', '#d9cfbb'], juntas: 'losas', metros: 4.8, relieve: 3 },
    ruedo(g) {
      anillos(g, [[0, 2.2, '#c9b792'], [2.2, 2.9, '#8a3b2c', 24, '#d8c9a4'], [2.9, 5.6, '#bfae8d', 12], [5.6, 6.2, '#2f5d74', 48, '#d8c9a4'], [6.2, 6.6, '#8a3b2c']]);
      huella(g, '#000000', 6.6, 500, true);
      huella(g, '#3a322a', 6.5, 250);
    },
    telon(g) {
      cielo(g, '#5d7fb0', '#f0b98a', '#ffe2ae');
      astro(g, 0.63, 0.5, 15, '#fff3c8');
      nubes(g, '#ffd9b0', 16, 0.08, 0.42);
      perfil(g, '#a99cab', 0.6, 0.5, 2.2, true);
      perfil(g, '#8f8a9c', 0.63, 0.3, 4);
      // La acrópolis, en su cerro.
      const x = W * 0.4, y = H * 0.44;
      forma(g, '#7c7689', x - 300, H * 0.66, x - 140, y, x + 150, y, x + 330, H * 0.66);
      forma(g, '#e9d8c4', x - 70, y, x - 70, y - 26, x, y - 40, x + 70, y - 26, x + 70, y);
      g.fillStyle = '#7c7689';
      for (let k = -58; k < 60; k += 14) g.fillRect(x + k, y - 24, 6, 24);
      g.fillStyle = '#6f93a8';
      g.fillRect(0, H * 0.64, W, H);
      arboleda(g, '#55614f', 0.72, 0.1);
      bruma(g, '#e2c3a0');
    },
    atrezo() {
      const m = '#d9d0be';
      caja(46, 0.3, 4, m, 0, 0, -12.6);
      caja(44, 0.3, 3, m, 0, 0.3, -12.9);
      for (let x = -17.5; x <= 18; x += 3.5) columna(x, -12.4, x === -7 ? 1.4 : x === 10.5 ? 2.1 : 5, m);
      // Tambores caídos de las columnas rotas.
      pon(fuste.clone().rotateZ(1.5708), m, -8.4, 0.4, -10.4, 0.5);
      pon(fuste.clone().rotateZ(1.5708), m, 11.6, 0.4, -10.8, -0.9);
      roca(10.2, -10.2, 0.45, m);
      for (const x of [-14, -10.5, 6.5, 13.5, 16]) cono(0.7, az(3.4, 4.6), '#34503a', x, 0, -14.2, 9);
      for (const x of [-5.6, 5.6]) brasero(x, -9);
      for (const [x, z] of [[-12.5, -9.6], [-11.6, -9.9], [8.2, -9.4]]) { bola(0.38, '#a8563a', x, 0.42, z, 1.2); cil(0.14, 0.1, 0.3, '#a8563a', x, 0.78, z, 8); }
    },
    motas: { color: '#ffe9b0', n: 1, fuerza: 0.12, sube: 0.08, vida: 6, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.7 },
    polvo: '#9a9082',
  },
  desierto: {
    suelo: { base: '#d2b47c', manchas: ['#8f6f40', '#f0dcae'], trazos: ['#8a6a3c', 260, 150, false], metros: 5, relieve: 1.5 },
    telon(g) {
      cielo(g, '#7fb4d8', '#cfe0dc', '#f4e2b8');
      astro(g, 0.3, 0.2, 13, '#fffbe0');
      perfil(g, '#d9bf96', 0.6, 0.25, 2.5);
      for (const [x, a] of [[0.44, 150], [0.52, 110], [0.585, 70]]) {
        forma(g, '#cfae82', x * W - a * 1.2, H * 0.62, x * W, H * 0.62 - a, x * W + a * 1.2, H * 0.62);
        forma(g, '#b3916a', x * W, H * 0.62 - a, x * W + a * 1.2, H * 0.62, x * W + a * 0.35, H * 0.62);
      }
      perfil(g, '#dcc08e', 0.72, 0.16, 3.5);
      perfil(g, '#d8b982', 0.82, 0.12, 5);
      bruma(g, '#e6d3ae', 0.6);
    },
    motas: { color: '#c9a86a', n: 1, fuerza: 0.5, vida: 5, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.5, humo: true, hacia: v3(1, 0.05, 0.2) },
    polvo: '#c8a972',
  },
  estepa: {
    suelo: { base: '#8f9457', manchas: ['#5a6a34', '#c2b872', '#6f7a40'], trazos: ['#44582a', 5000, 18, true], metros: 4.5, relieve: 1.2 },
    ruedo(g) {
      huella(g, '#8a7350', 6.2, 1100);
      huella(g, '#6b5a40', 4.2, 300);
    },
    telon(g) {
      cielo(g, '#4f8fd0', '#a8cdea', '#e4eef2');
      nubes(g, '#ffffff', 22, 0.05, 0.4);
      perfil(g, '#f2f5f8', 0.56, 0.42, 3, true);
      perfil(g, '#8fa3b8', 0.6, 0.36, 3.1, true);
      perfil(g, '#8ea27a', 0.66, 0.16, 2.5);
      perfil(g, '#9aa868', 0.74, 0.1, 4);
      // Un campamento lejano.
      g.fillStyle = '#efe6d2';
      for (let i = 0; i < 14; i++) { const x = W * 0.3 + i * 34 + az(0, 18), y = H * 0.74 + az(-3, 6); g.beginPath(); g.ellipse(x, y, 11, 8, 0, 3.1416, 0); g.fill(); g.fillRect(x - 11, y, 22, 5); }
      bruma(g, '#c4d4de', 0.62);
    },
    atrezo() {
      const yurta = (x: number, z: number, r: number) => {
        cil(r, r, 1.25, '#e9e0cc', x, 0, z, 18);
        cil(r * 1.02, r * 1.02, 0.16, '#a8402e', x, 1.0, z, 18);
        cono(r * 1.1, 0.95, '#d8ccb2', x, 1.25, z, 18);
        cil(0.25, 0.3, 0.16, '#6b4a2e', x, 2.15, z, 10);
        caja(0.7, 1.1, 0.12, '#8a3b2c', x - 0.2, 0, z + r, -0.2);
      };
      yurta(-10, -11.5, 1.9);
      yurta(9.5, -12, 2.2);
      yurta(-15.5, -13.2, 1.6);
      yurta(15.5, -10.8, 1.7);
      // Estandartes de cola de caballo.
      for (const [x, z] of [[-5.6, -10.4], [5.2, -10.8], [0.4, -13]]) {
        cil(0.04, 0.05, 3, '#4a3626', x, 0, z, 6);
        caja(0.9, 0.06, 0.06, '#4a3626', x, 2.45, z);
        for (const dx of [-0.4, 0, 0.4]) pon(new THREE.ConeGeometry(0.09, 0.7, 6).rotateX(3.1416), dx ? '#2a2422' : '#e8e2d6', x + dx, 2.1, z);
      }
      hoguera(-6.2, -8.4);
      for (let x = 2; x < 8; x += 1.2) cil(0.05, 0.06, 1, '#5a4330', x, 0, -9.2 - x * 0.12, 6);
      caja(6.4, 0.07, 0.07, '#5a4330', 5, 0.75, -9.8, 0.12);
      for (let i = 0; i < 12; i++) roca(az(-18, 18), az(-14, -7.5), az(0.2, 0.55), '#8d8a80');
      for (let i = 0; i < 70; i++) penacho(az(-20, 20), 0, az(-14.5, -7), az(0.35, 0.7), 6, az() < 0.5 ? '#6d7c3e' : '#9a9a52', 0.45);
    },
    motas: { color: '#f4f2e0', n: 1, fuerza: 0.6, vida: 5, tam: 0.04, hasta: 0.04, freno: 0, alfa: 0.6, humo: true, hacia: v3(1, 0.1, 0) },
    polvo: '#8a7a58',
  },
  nieve: {
    suelo: { base: '#c9d6e6', manchas: ['#8fa6c4', '#ffffff'], metros: 6, relieve: 1 },
    ruedo(g) {
      anillos(g, [[3.6, 5.8, '#77808c', 14], [5.8, 6.3, '#5c6470', 28, '#8a929c']]);
      huella(g, '#000000', 6.4, 900, true);
      huella(g, '#6f7f96', 3.6, 500);
    },
    telon(g) {
      cielo(g, '#0e1a3a', '#274a72', '#7fa3b8');
      for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,255,255,${az(0.2, 0.9)})`; g.fillRect(az(0, W), az(0, H * 0.4), 2, 2); }
      // La aurora.
      for (let x = 0; x < W; x += 30) borron(g, x, H * (0.2 + 0.09 * Math.sin(x / 260) + 0.05 * Math.sin(x / 90)), 46, 60, x % 60 ? '#5cffb0' : '#7fd0ff', 0.2);
      perfil(g, '#e6eef8', 0.56, 0.5, 3.4, true);
      perfil(g, '#6f86a6', 0.6, 0.44, 3.5, true);
      perfil(g, '#4f6688', 0.68, 0.2, 5, true);
      arboleda(g, '#22384c', 0.76, 0.16, true);
      bruma(g, '#5d7290', 0.6);
    },
    atrezo() {
      const pino = (x: number, z: number, alto: number) => {
        cil(0.1, 0.14, alto * 0.3, '#3d2f26', x, 0, z, 6);
        for (let i = 0; i < 3; i++) {
          const r = alto * (0.3 - i * 0.07), y = alto * (0.2 + i * 0.24);
          cono(r, alto * 0.42, '#2c4a3c', x, y, z, 9);
          cono(r * 0.72, alto * 0.3, '#e8f0f8', x, y + alto * 0.13, z, 9);
        }
      };
      for (let i = 0; i < 26; i++) { const x = az(-20, 20); if (Math.abs(x - 1) > 3.5) pino(x, az(-14.4, -10 - Math.max(0, 6 - Math.abs(x)) * 0.5), az(2.6, 4.4)); }
      // Piedras rúnicas.
      for (const [x, z, g] of [[-6.4, -9.2, 0.3], [-4.6, -10.4, -0.2], [5.4, -10, 0.2], [7.3, -9, -0.4]]) {
        pon(new THREE.BoxGeometry(0.8, 2.2, 0.28).rotateZ(g * 0.3), '#6f7884', x, 1.05, z, g);
        caja(0.5, 0.08, 0.3, '#7fe0c0', x, 1.3, z + 0.02, g);
      }
      // Empalizada.
      for (let x = 10; x < 17; x += 0.42) { const h = az(1.5, 1.9); cil(0.17, 0.19, h, '#4a382a', x, 0, -11.4 + (x - 10) * 0.2, 7); cono(0.17, 0.35, '#4a382a', x, h, -11.4 + (x - 10) * 0.2, 7); }
      hoguera(-9.4, -8.8);
      for (let i = 0; i < 16; i++) bola(az(0.9, 2.2), '#dfe8f4', az(-20, 20), -0.15, az(-14.6, -8.5), 0.32);
      for (let i = 0; i < 8; i++) { const x = az(-18, 18), z = az(-13, -8), r = az(0.3, 0.6); roca(x, z, r, '#667080'); bola(r * 0.8, '#e8f0f8', x, r * 0.62, z, 0.4); }
    },
    motas: { color: '#ffffff', n: 3, fuerza: 0.8, vida: 6, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.9, hacia: v3(0.35, -1, 0.1) },
    polvo: '#dfe8f4',
  },
  castillo: {
    suelo: { base: '#857c70', manchas: ['#3c3632', '#b9ae9c', '#6a5a44'], juntas: 'adoquin', metros: 3.2, relieve: 4 },
    ruedo(g) {
      huella(g, '#a8935e', 6, 520);
      huella(g, '#5c4c38', 6.4, 420);
    },
    telon(g) {
      cielo(g, '#5f87b8', '#b9cfe0', '#e6e4da');
      nubes(g, '#ffffff', 18, 0.05, 0.4);
      nubes(g, '#c2c8d2', 10, 0.2, 0.45);
      perfil(g, '#8fa0b0', 0.55, 0.3, 2.5, true);
      perfil(g, '#7f957a', 0.62, 0.2, 3);
      // La torre del homenaje, a lo lejos.
      const x = W * 0.36, y = H * 0.6;
      g.fillStyle = '#8d8c8c';
      g.fillRect(x - 60, y - 110, 120, 130);
      g.fillRect(x - 130, y - 60, 270, 80);
      for (let k = -130; k < 140; k += 22) g.fillRect(x + k, y - 72, 12, 14);
      for (let k = -60; k < 60; k += 22) g.fillRect(x + k, y - 122, 12, 14);
      forma(g, '#a8402e', x + 200, y - 60, x + 222, y - 130, x + 244, y - 60);
      g.fillRect(x + 204, y - 60, 36, 80);
      arboleda(g, '#55704e', 0.7, 0.14);
      bruma(g, '#a9b3bc', 0.62);
    },
    atrezo() {
      const m = '#7f796f', z = -13;
      caja(46, 2.1, 1.2, m, 0, 0, z);
      for (let x = -22; x < 22.5; x += 1.5) caja(0.8, 0.55, 1.2, m, x, 2.1, z);
      for (const x of [-9, 10]) { cil(2.1, 2.3, 5, m, x, 0, z + 0.3, 18); caja(0.25, 0.9, 0.1, '#1c1816', x, 1.6, z + 2.5); }
      // La puerta y sus antorchas.
      caja(5.4, 5, 1.8, m, 0.5, 0, z + 0.2);
      caja(2.6, 2.3, 0.2, '#241a14', 0.5, 0, z + 1.12);
      pon(new THREE.CylinderGeometry(1.3, 1.3, 0.2, 16, 1, false, 0, 3.1416).rotateZ(1.5708).rotateY(1.5708), '#241a14', 0.5, 2.3, z + 1.12);
      for (let x = -0.6; x < 1.7; x += 0.36) caja(0.07, 3.3, 0.07, '#4a4642', x, 0, z + 1.25);
      for (const x of [-1.6, 2.6]) { cil(0.05, 0.05, 0.5, '#3a2c20', x, 1.6, z + 1.2, 6); fuegos.push(v3(x, 2.25, z + 1.2)); }
      // Pendones.
      for (const [x, c] of [[-5.5, '#a8402e'], [-3.2, '#2f4f86'], [4.2, '#2f4f86'], [6.5, '#a8402e'], [-13.5, '#c9a23a'], [14.5, '#c9a23a']] as const) {
        caja(0.95, 1.45, 0.06, c, x, 0.5, z + 0.64);
        caja(0.95, 0.14, 0.07, '#e6d9a8', x, 1.5, z + 0.64);
        pon(new THREE.ConeGeometry(0.48, 0.4, 4, 1).rotateX(3.1416).scale(1, 1, 0.08), c, x, 0.3, z + 0.64);
      }
      // El pozo, y lo que anda por el patio.
      cil(0.8, 0.85, 0.8, '#7d776e', -7, 0, -8.8, 14);
      for (const dx of [-0.75, 0.75]) cil(0.06, 0.06, 1.6, '#4a3626', -7 + dx, 0.8, -8.8, 6);
      pon(new THREE.ConeGeometry(1.25, 0.6, 4).rotateY(0.7854), '#6b3a2a', -7, 2.7, -8.8);
      for (const [x, zz] of [[6.6, -9], [7.3, -9.3], [6.9, -9.8], [-12.4, -10.6], [12.8, -9.6]]) barril(x, zz);
      for (const [x, zz, s] of [[8.6, -10, 0.8], [9.5, -10.2, 0.6], [-11.3, -10.9, 0.7], [-3.6, -11.4, 0.6]]) caja(s, s, s, '#7a5a38', x, 0, zz, az(0, 1));
      for (const [x, zz] of [[-14, -9.4], [3.8, -11.6]]) pon(new THREE.CylinderGeometry(0.5, 0.5, 1.1, 12).rotateZ(1.5708), '#c9a84e', x, 0.5, zz, az(0, 1));
      for (let i = 0; i < 4; i++) pon(new THREE.CylinderGeometry(0.025, 0.025, 2.3, 5).rotateX(-0.3), '#5a4330', 11.2 + i * 0.3, 1.1, -11.6);
    },
    motas: { color: '#fff0d0', n: 1, fuerza: 0.12, sube: 0.06, vida: 6, tam: 0.045, hasta: 0.045, freno: 0, alfa: 0.6 },
    polvo: '#8a8072',
  },
  selva: {
    suelo: { base: '#7d7f66', manchas: ['#3a4a30', '#a8a88a', '#4f6a3a'], juntas: 'losas', metros: 5.6, relieve: 3.5 },
    ruedo(g) {
      // Una piedra del sol.
      anillos(g, [[0, 1.3, '#a8563a'], [1.3, 2, '#c9b27a', 8, '#7d7f66'], [2, 3.6, '#96906e', 20], [3.6, 4.2, '#2e6b5a', 40, '#c9b27a'], [4.2, 5.9, '#8a8668', 16], [5.9, 6.5, '#a8563a', 52, '#96906e']]);
      huella(g, '#000000', 6.5, 520, true);
      huella(g, '#3f5a30', 6.8, 380);
    },
    telon(g) {
      cielo(g, '#5f9aa8', '#b8d8c4', '#e6ecc8');
      nubes(g, '#f4f6e6', 16, 0.05, 0.4);
      // El volcán y su humo.
      const x = W * 0.6;
      forma(g, '#7f97a0', x - 520, H * 0.66, x - 60, H * 0.14, x + 50, H * 0.14, x + 540, H * 0.66);
      forma(g, '#eef2f2', x - 120, H * 0.21, x - 60, H * 0.14, x + 50, H * 0.14, x + 120, H * 0.22, x + 40, H * 0.2, x - 20, H * 0.25);
      for (let i = 0; i < 12; i++) borron(g, x + i * 20, H * (0.12 - i * 0.012), 30 + i * 9, 18 + i * 3, '#d9d6cc', 0.5);
      perfil(g, '#7aa08c', 0.62, 0.2, 3);
      arboleda(g, '#4f7f5c', 0.68, 0.16);
      arboleda(g, '#356644', 0.76, 0.2);
      bruma(g, '#9db697', 0.6);
    },
    atrezo() {
      const m = '#8d8c74', rojo = '#a8402e';
      // El pie de la pirámide, con su escalinata.
      [[26, 0, -13.2], [22, 1, -13.8], [18, 2, -14.4]].forEach(([ancho, y, z]) => { caja(ancho, 1, 3, m, 0.5, y, z); caja(ancho + 0.1, 0.16, 3.1, rojo, 0.5, y + 0.78, z); });
      for (let i = 0; i < 9; i++) caja(4, 0.34, 0.5, '#a09e84', 0.5, i * 0.33, -11.2 - i * 0.36);
      for (const x of [-1.9, 2.9]) {
        caja(0.6, 3.2, 3.6, m, x, 0, -12.8);
        caja(0.8, 0.8, 1, '#6f8f6a', x, 0, -10.6);
        caja(0.5, 0.2, 0.3, '#e9e2c8', x, 0.1, -10.05);
        caja(0.82, 0.14, 0.4, rojo, x, 0.62, -10.6);
      }
      // Estelas labradas.
      for (const x of [-7.2, 8.2]) { caja(1, 2.4, 0.4, '#96947c', x, 0, -10.6); caja(1.02, 0.2, 0.42, '#2e6b5a', x, 1.7, -10.6); caja(1.02, 0.2, 0.42, rojo, x, 1.2, -10.6); }
      for (const x of [-4.4, 5.4]) brasero(x, -9.6, 0.8);
      for (const [x, z, a] of [[-10.6, -10, 2.7], [-13.5, -11.5, 3], [-16, -9.5, 2.5], [11.6, -10.2, 2.8], [14.4, -11.8, 3.1], [17, -9.8, 2.4]]) palmera(x, z, a, '#3f7a3c');
      for (let i = 0; i < 46; i++) { const x = az(-20, 20); if (Math.abs(x - 0.5) > 3.6) penacho(x, 0.05, az(-12.4, -8.6), az(0.6, 1.2), 7, az() < 0.5 ? '#3f7a3c' : '#5c8f3a'); }
      for (let i = 0; i < 14; i++) { const x = az(-20, 20); if (Math.abs(x - 0.5) > 4) bola(az(0.5, 0.9), '#2f6238', x, 0.3, az(-12, -9.5), 0.8); }
    },
    motas: { color: '#d8ff8a', n: 1, fuerza: 0.2, sube: 0.05, vida: 5, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.8 },
    polvo: '#7a7a62',
  },
  jardin: {
    suelo: { base: '#b9b2a4', manchas: ['#6a645c', '#e6e0d2'], trazos: ['#8a847a', 500, 90, false], metros: 4, relieve: 1.5 },
    ruedo(g) {
      // Grava rastrillada alrededor de una plataforma de piedra.
      g.strokeStyle = 'rgba(70,64,58,.5)';
      g.lineWidth = 5;
      for (let r = 5.2; r < 7.4; r += 0.2) { g.beginPath(); g.arc(R / 2, R / 2, r * U, 0, 7); g.stroke(); }
      anillos(g, [[0, 1.5, '#8f3a30'], [1.5, 1.8, '#d8c9a4'], [1.8, 4.5, '#9c968a', 8], [4.5, 5, '#5a5650', 36, '#9c968a']]);
      huella(g, '#000000', 5, 320, true);
      huella(g, '#f2b6c6', 7, 160);
    },
    telon(g) {
      cielo(g, '#8fa8d0', '#f2c4c0', '#ffe6d2');
      astro(g, 0.56, 0.36, 44, '#f26a4a');
      nubes(g, '#fff0ec', 14, 0.1, 0.45);
      // El monte nevado.
      const x = W * 0.38;
      forma(g, '#8d9cc0', x - 640, H * 0.68, x - 50, H * 0.1, x + 50, H * 0.1, x + 640, H * 0.68);
      forma(g, '#f6f4f6', x - 170, H * 0.24, x - 50, H * 0.1, x + 50, H * 0.1, x + 170, H * 0.24, x + 90, H * 0.2, x + 20, H * 0.27, x - 60, H * 0.2);
      perfil(g, '#a8a4c0', 0.64, 0.2, 3);
      for (let i = 0; i < 9; i++) borron(g, az(0, W), H * 0.62, az(200, 420), 14, '#fff0ec', 0.6);
      // Una pagoda entre los árboles.
      const p = W * 0.66;
      for (let i = 0; i < 4; i++) { const y = H * 0.7 - i * 30, a = 70 - i * 12; forma(g, '#4f4660', p - a, y, p - a * 0.55, y - 12, p + a * 0.55, y - 12, p + a, y); g.fillRect(p - a * 0.45, y, a * 0.9, 18); }
      arboleda(g, '#d896a8', 0.72, 0.12);
      arboleda(g, '#7f8f6f', 0.77, 0.1);
      bruma(g, '#e6c6ca', 0.62);
    },
    atrezo() {
      const rojo = '#b5342a', piedra = '#9a958c';
      // El torii.
      for (const x of [-1.2, 2.2]) { cil(0.17, 0.21, 2.75, rojo, x, 0, -11.2, 12); cil(0.28, 0.3, 0.3, '#2a2224', x, 0, -11.2, 12); }
      caja(4.2, 0.18, 0.24, rojo, 0.5, 2.15, -11.2);
      caja(4.9, 0.24, 0.34, rojo, 0.5, 2.72, -11.2);
      caja(5.4, 0.12, 0.46, '#2a2224', 0.5, 2.96, -11.2);
      // Faroles de piedra.
      for (const [x, z] of [[-4.4, -9.4], [5.4, -9.4], [-8.6, -10.8], [9.6, -10.8]]) {
        caja(0.6, 0.2, 0.6, piedra, x, 0, z);
        cil(0.13, 0.16, 0.9, piedra, x, 0.2, z, 8);
        caja(0.5, 0.42, 0.5, '#ffd9a0', x, 1.1, z);
        pon(new THREE.ConeGeometry(0.58, 0.4, 4).rotateY(0.7854), piedra, x, 1.72, z);
      }
      // Cerezos en flor.
      for (const [x, z] of [[-7, -12.6], [-12.4, -10.6], [-16.5, -12.8], [7.4, -12.8], [13, -10.4], [17.2, -12.6]]) {
        const cae = az(-0.3, 0.3);
        pon(new THREE.CylinderGeometry(0.13, 0.22, 1.9, 7).rotateZ(cae), '#3d2a26', x, 0.95, z);
        for (let i = 0; i < 7; i++) bola(az(0.7, 1.15), az() < 0.5 ? '#f2b6c6' : '#e79ab2', x - cae * 2 + az(-1.3, 1.3), az(2, 3), z + az(-0.7, 0.7), 0.75);
      }
      // La valla de bambú, las rocas y los pétalos caídos.
      for (let x = -22; x < 23; x += 0.9) cil(0.045, 0.045, 1, '#8a9a5c', x, 0, -14.2, 6);
      for (const y of [0.45, 0.85]) caja(46, 0.06, 0.06, '#6f7f4a', 0, y, -14.2);
      for (const [x, z, r] of [[-10.5, -8.8, 0.7], [-9.6, -9.1, 0.4], [11.6, -8.6, 0.55], [3.6, -13, 0.5]]) roca(x, z, r, '#77736c');
      for (let i = 0; i < 30; i++) bola(az(0.2, 0.5), '#5f7a4a', az(-20, 20), 0.12, az(-14, -12.4), 0.6);
    },
    motas: { color: '#f6bcd0', n: 2, fuerza: 0.7, vida: 6, tam: 0.07, hasta: 0.07, freno: 0, alfa: 0.9, humo: true, hacia: v3(0.5, -0.8, 0.2) },
    polvo: '#a8a092',
  },
  frente: {
    suelo: { base: '#5e5142', manchas: ['#2a241e', '#8a7a62', '#3f3a34'], trazos: ['#2e2822', 300, 120, false], metros: 5, relieve: 4 },
    ruedo(g) {
      huella(g, '#2e2620', 7, 700);
      // Charcos.
      for (let i = 0; i < 9; i++) { const a = az(0, 6.28), d = az(2, 6.6) * U; borron(g, R / 2 + Math.cos(a) * d, R / 2 + Math.sin(a) * d, az(60, 130), az(30, 60), '#7f8a94', 0.5); }
    },
    telon(g) {
      cielo(g, '#3a3f4c', '#8a6a5c', '#e0a06a');
      astro(g, 0.46, 0.56, 16, '#ffd08a');
      nubes(g, '#4a4650', 22, 0.02, 0.4);
      perfil(g, '#6f5f62', 0.62, 0.16, 3);
      // Un pueblo en ruinas y sus humaredas.
      for (let x = W * 0.2; x < W * 0.8; x += az(40, 110)) {
        const a = az(20, 60), h = az(24, 70), y = H * 0.68;
        forma(g, '#4a4042', x, y, x, y - h, x + a * 0.3, y - h * az(0.6, 1.2), x + a * 0.6, y - h * 0.7, x + a, y - h * az(0.3, 1), x + a, y);
        if (az() < 0.3) for (let i = 0; i < 14; i++) borron(g, x + i * 14, y - h - i * 11, 20 + i * 6, 16 + i * 4, '#3a3638', 0.45);
      }
      perfil(g, '#5c5046', 0.74, 0.08, 6);
      bruma(g, '#8c7a6a', 0.58);
    },
    atrezo() {
      const sacos = (x: number, z: number, n: number, giro: number) => {
        for (let f = 0; f < 3; f++) for (let i = 0; i < n - f; i++) {
          const d = (i - (n - f - 1) / 2) * 0.52;
          bola(0.3, '#8f8062', x + Math.cos(giro) * d, 0.17 + f * 0.3, z - Math.sin(giro) * d, 0.55);
        }
      };
      sacos(-7.5, -9.4, 8, 0.2);
      sacos(8.6, -9.8, 9, -0.15);
      sacos(-14.5, -11, 6, -0.3);
      sacos(15.5, -12, 6, 0.3);
      // La alambrada.
      for (let x = -21; x < 22; x += 1.7) pon(new THREE.CylinderGeometry(0.04, 0.05, 1.2, 5).rotateZ(az(-0.25, 0.25)), '#3a2e24', x, 0.6, -12.2 + az(-0.2, 0.2));
      for (const y of [0.4, 0.7, 1]) caja(44, 0.02, 0.02, '#2a2624', 0, y, -12.2);
      // Árboles quemados.
      for (const [x, z] of [[-11, -12.8], [-3.6, -13.4], [5, -13], [12.4, -13.6], [18, -10.8], [-18, -10.4]]) {
        const cae = az(-0.15, 0.15);
        pon(new THREE.CylinderGeometry(0.07, 0.2, 3.2, 6).rotateZ(cae), '#28221f', x, 1.6, z);
        for (const s of [-1, 1]) pon(new THREE.CylinderGeometry(0.03, 0.07, 1.1, 5).translate(0, 0.55, 0).rotateZ(s * az(0.7, 1.1)), '#28221f', x, az(1.2, 2.2), z);
      }
      // Un cañón de campaña.
      pon(new THREE.CylinderGeometry(0.11, 0.16, 1.9, 10).rotateZ(-1.35), '#3f443f', -2.6, 0.85, -10.4, 0.5);
      for (const s of [-0.55, 0.55]) pon(new THREE.CylinderGeometry(0.6, 0.6, 0.1, 14).rotateX(1.5708), '#4a3626', -2.6 + s * 0.48, 0.6, -10.4 + s * 0.88, 0.5);
      caja(0.3, 0.16, 1.7, '#4a3626', -3, 0.25, -10.1, 0.5 + 1.5708);
      for (const [x, z, s] of [[2.6, -10.6, 0.7], [3.4, -10.9, 0.55], [-10.4, -9.6, 0.6]]) caja(s * 1.4, s, s, '#5c5a3c', x, 0, z, az(0, 1));
      barril(4.4, -10.2);
      // Muros que quedan en pie.
      for (const [x, z, giro] of [[11.5, -11.4, 0.2], [-16.5, -13, -0.1]]) [2.6, 1.9, 2.9, 1.2, 0.6].forEach((h, i) => caja(0.9, h, 0.5, '#6e5548', x + Math.cos(giro) * i * 0.9, 0, z - Math.sin(giro) * i * 0.9, giro));
      for (const [x, z] of [[13.4, -10], [-5.2, -12.6]]) { for (let i = 0; i < 4; i++) roca(x + az(-0.4, 0.4), z + az(-0.3, 0.3), 0.2, '#2a2420'); fuegos.push(v3(x, 0.3, z)); }
    },
    motas: { color: '#ff9a4a', n: 1, fuerza: 0.3, sube: 0.4, vida: 4, tam: 0.05, freno: 0, alfa: 0.9 },
    humo: true,
    polvo: '#5a4e40',
  },
};

// ---- Montaje ----

/** Campos cuyo telón es una pintura de `public/campos/`, apaisada y con el horizonte a media altura. Los demás lo dibujan aquí. */
const PINTADOS: Tierra[] = ['templo', 'desierto', 'estepa', 'nieve', 'castillo', 'selva', 'jardin', 'frente'];
/** Campos con el decorado modelado y horneado en `public/modelos/campo-<campo>.glb` (scripts/modelos/campo.py): el atrezo, el estrado del ruedo, las sombras que caen al suelo y dónde arden los fuegos. */
const MODELADOS: Tierra[] = ['desierto'];
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
let maqueta: THREE.Object3D[] = [];

const suelo = new THREE.Mesh(new THREE.PlaneGeometry(180, 180, 90, 90).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 }));
{
  // El centro queda más claro, como si le diera la luz, y el resto se apaga hacia fuera.
  const p = suelo.geometry.getAttribute('position'), c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) c.fill(0.8 - 0.3 * THREE.MathUtils.smoothstep(Math.hypot(p.getX(i), p.getZ(i)), 4, 16), i * 3, i * 3 + 3);
  suelo.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3));
}
const ruedo = new THREE.Mesh(new THREE.PlaneGeometry(16, 16).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, roughness: 0.9, color: '#b8b8b8' }));
ruedo.position.set(0.3, 0.006, -0.3);
const grano = textura(256, 256, (g) => { g.fillStyle = '#d6d6d6'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${az() < 0.5 ? '0,0,0' : '255,255,255'},${az(0, 0.12)})`; g.beginPath(); g.arc(az(0, 256), az(0, 256), az(1, 14), 0, 7); g.fill(); } }, true);
const atrezo = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true, map: grano, roughness: 0.9 }));
suelo.receiveShadow = ruedo.receiveShadow = true;
tierra.add(suelo, ruedo);
const pie = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ map: textura(64, 64, (g) => borron(g, 32, 32, 32, 32, '#000000')), transparent: true, opacity: 0.85, depthWrite: false }));
fondo.add(atrezo, pie);

let montado: Campo | null = null, tema: Tema;
/** Decora el campo de tierra. Si ya es el que hay, no hace nada. */
export async function montarCampo(campo: Campo) {
  if (campo === 'mar') return;
  tema = TEMAS[campo];
  piso.polvo = tema.polvo; // una batalla naval por medio lo cambia
  if (campo === montado) return;
  montado = campo;
  semilla = 7;
  for (const m of [suelo.material, ruedo.material, telon.material]) m.map?.dispose();
  ruedo.material.map = null;
  const baldosa = (suelo.material.map = suelo.material.bumpMap = textura(L, L, (g) => pintarSuelo(g, tema.suelo), true));
  baldosa.repeat.setScalar(180 / tema.suelo.metros);
  suelo.material.bumpScale = tema.suelo.relieve;
  telon.material.map = textura(W, H, tema.telon);
  if (PINTADOS.includes(campo)) {
    // Mientras llega la pintura se ve el telón dibujado. De ella solo cabe la franja de cielo que hay sobre el horizonte.
    const foto = new Image(), color = '#' + scene.fog!.color.getHexString(THREE.SRGBColorSpace);
    foto.onload = () => {
      if (montado !== campo) return;
      telon.material.map!.dispose();
      telon.material.map = textura(W, H, (g) => { const alto = (foto.width * H) / W; g.drawImage(foto, 0, foto.height / 2 - alto * 0.86, foto.width, alto, 0, 0, W, H); bruma(g, color, 0.8); });
    };
    foto.src = `campos/${campo}.webp`;
  }
  suelo.material.needsUpdate = telon.material.needsUpdate = true;
  for (const o of maqueta) {
    o.removeFromParent();
    o.traverse((x) => {
      if (!(x instanceof THREE.Mesh)) return;
      x.geometry.dispose();
      for (const v of Object.values(x.material)) if (v instanceof THREE.Texture) v.dispose();
      x.material.dispose();
    });
  }
  maqueta = [];
  fuegos = [];
  const modelado = MODELADOS.includes(campo);
  ruedo.visible = atrezo.visible = pie.visible = !modelado;
  if (modelado) {
    // Si la descarga falla, que el reintento de la batalla vuelva a montar el campo.
    const m = (await cargador.loadAsync(`modelos/campo-${campo}.glb`).catch((e) => { montado = null; throw e; })).scene, losas = m.getObjectByName('Estrado') as THREE.Mesh, sombra = m.getObjectByName('Sombra') as THREE.Mesh<THREE.BufferGeometry, THREE.Material>;
    if (montado !== campo) return; // mientras cargaba se ha pedido otro campo
    losas.position.copy(ruedo.position);
    losas.receiveShadow = true;
    sombra.material.depthWrite = false;
    fuegos = m.children.filter((o) => o.name.startsWith('fuego')).map((o) => o.position);
    tierra.add(losas);
    fondo.add(m);
    maqueta = [losas, m];
    return;
  }
  ruedo.material.map = textura(R, R, tema.ruedo!);
  ruedo.material.needsUpdate = true;
  piezas = [];
  sombras = [];
  tema.atrezo!();
  atrezo.geometry.dispose();
  pie.geometry.dispose();
  atrezo.geometry = mergeGeometries(piezas);
  pie.geometry = mergeGeometries(sombras);
  for (const p of [...piezas, ...sombras]) p.dispose();
}

let proximo = 0;
const punto = v3();
/** Llamas de braseros y hogueras, y lo que flota en el aire. Se llama en cada cuadro de las batallas de tierra. */
export function ambientar() {
  if (mundo.t < proximo && mundo.t > proximo - 1) return; // el reloj vuelve a cero en cada batalla
  proximo = mundo.t + 0.12;
  for (const f of fuegos) {
    fondo.localToWorld(punto.copy(f));
    soltar(punto, { color: '#ff8a2a', n: 2, fuerza: 0.25 * lejos, sube: 1.1 * lejos, vida: 0.55, tam: 0.34 * lejos, hasta: 0.05, radio: 0.12 * lejos, freno: 1 });
    if (tema.humo) soltar(punto, { color: '#4a4644', n: 1, fuerza: 0.2 * lejos, sube: 0.9 * lejos, vida: 3, tam: 0.3 * lejos, hasta: 1.6 * lejos, alfa: 0.25, humo: true, freno: 0.3, radio: 0.2 });
  }
  if (!calma) soltar(punto.set(0.3 + (Math.random() - 0.5) * 20, 0.4 + Math.random() * 3.4, -9 + Math.random() * 14).multiplyScalar(lejos), tema.motas);
}
