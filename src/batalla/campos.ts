// Los campos de tierra: el suelo se dibuja aquí, el telón es una pintura de `public/campos/<campo>.webp`, y el decorado, un modelo de `public/modelos/campo-<campo>.glb` (scripts/modelos/campo.py).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { Campo } from '../reglas/campana.ts';
import { piso, soltar, v3 } from './efectos.ts';
import { fondo, lejos, scene, telon, tierra } from './escenario.ts';
import { calma, mundo } from './tiempo.ts';

type G = CanvasRenderingContext2D;
type Tierra = Exclude<Campo, 'mar' | 'cielo'>;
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

// ---- Los campos ----

interface Tema { suelo: Suelo; motas: Mota; humo?: boolean; polvo: string }
const TEMAS: Record<Tierra, Tema> = {
  templo: {
    suelo: { base: '#a39a8c', manchas: ['#4a423c', '#d9cfbb'], juntas: 'losas', metros: 4.8, relieve: 3 },
    motas: { color: '#ffe9b0', n: 1, fuerza: 0.12, sube: 0.08, vida: 6, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.7 },
    polvo: '#9a9082',
  },
  desierto: {
    suelo: { base: '#d2b47c', manchas: ['#8f6f40', '#f0dcae'], trazos: ['#8a6a3c', 260, 150, false], metros: 5, relieve: 1.5 },
    motas: { color: '#c9a86a', n: 1, fuerza: 0.5, vida: 5, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.5, humo: true, hacia: v3(1, 0.05, 0.2) },
    polvo: '#c8a972',
  },
  estepa: {
    suelo: { base: '#8f9457', manchas: ['#5a6a34', '#c2b872', '#6f7a40'], trazos: ['#44582a', 5000, 18, true], metros: 4.5, relieve: 1.2 },
    motas: { color: '#f4f2e0', n: 1, fuerza: 0.6, vida: 5, tam: 0.04, hasta: 0.04, freno: 0, alfa: 0.6, humo: true, hacia: v3(1, 0.1, 0) },
    polvo: '#8a7a58',
  },
  nieve: {
    suelo: { base: '#c9d6e6', manchas: ['#8fa6c4', '#ffffff'], metros: 6, relieve: 1 },
    motas: { color: '#ffffff', n: 3, fuerza: 0.8, vida: 6, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.9, hacia: v3(0.35, -1, 0.1) },
    polvo: '#dfe8f4',
  },
  castillo: {
    suelo: { base: '#857c70', manchas: ['#3c3632', '#b9ae9c', '#6a5a44'], juntas: 'adoquin', metros: 3.2, relieve: 4 },
    motas: { color: '#fff0d0', n: 1, fuerza: 0.12, sube: 0.06, vida: 6, tam: 0.045, hasta: 0.045, freno: 0, alfa: 0.6 },
    polvo: '#8a8072',
  },
  selva: {
    suelo: { base: '#7d7f66', manchas: ['#3a4a30', '#a8a88a', '#4f6a3a'], juntas: 'losas', metros: 5.6, relieve: 3.5 },
    motas: { color: '#d8ff8a', n: 1, fuerza: 0.2, sube: 0.05, vida: 5, tam: 0.05, hasta: 0.05, freno: 0, alfa: 0.8 },
    polvo: '#7a7a62',
  },
  jardin: {
    suelo: { base: '#b9b2a4', manchas: ['#6a645c', '#e6e0d2'], trazos: ['#8a847a', 500, 90, false], metros: 4, relieve: 1.5 },
    motas: { color: '#f6bcd0', n: 2, fuerza: 0.7, vida: 6, tam: 0.07, hasta: 0.07, freno: 0, alfa: 0.9, humo: true, hacia: v3(0.5, -0.8, 0.2) },
    polvo: '#a8a092',
  },
  frente: {
    suelo: { base: '#5e5142', manchas: ['#2a241e', '#8a7a62', '#3f3a34'], trazos: ['#2e2822', 300, 120, false], metros: 5, relieve: 4 },
    motas: { color: '#ff9a4a', n: 1, fuerza: 0.3, sube: 0.4, vida: 4, tam: 0.05, freno: 0, alfa: 0.9 },
    humo: true,
    polvo: '#5a4e40',
  },
};

// ---- Montaje ----

const W = 4096, H = 410; // las proporciones del telón
/** Funde el pie del telón con la niebla. */
function bruma(g: G, color: string, desde: number) {
  const d = g.createLinearGradient(0, desde * H, 0, H * 0.93);
  d.addColorStop(0, color + '00');
  d.addColorStop(1, color);
  g.fillStyle = d;
  g.fillRect(0, 0, W, H);
}
const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
let maqueta: THREE.Object3D[] = [], fuegos: THREE.Vector3[] = [];

const suelo = new THREE.Mesh(new THREE.PlaneGeometry(180, 180, 90, 90).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 }));
{
  // El centro queda más claro, como si le diera la luz, y el resto se apaga hacia fuera.
  const p = suelo.geometry.getAttribute('position'), c = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) c.fill(0.8 - 0.3 * THREE.MathUtils.smoothstep(Math.hypot(p.getX(i), p.getZ(i)), 4, 16), i * 3, i * 3 + 3);
  suelo.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3));
}
suelo.receiveShadow = true;
tierra.add(suelo);

let montado: Campo | null = null, tema: Tema;
/** Decora el campo de tierra. Si ya es el que hay, no hace nada. */
export async function montarCampo(campo: Campo) {
  if (campo === 'mar' || campo === 'cielo') return;
  tema = TEMAS[campo];
  piso.polvo = tema.polvo; // una batalla naval por medio lo cambia
  if (campo === montado) return;
  montado = campo;
  semilla = 7;
  suelo.material.map?.dispose();
  const baldosa = (suelo.material.map = suelo.material.bumpMap = textura(L, L, (g) => pintarSuelo(g, tema.suelo), true));
  baldosa.repeat.setScalar(180 / tema.suelo.metros);
  suelo.material.bumpScale = tema.suelo.relieve;
  suelo.material.needsUpdate = true;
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
  const color = '#' + scene.fog!.color.getHexString(THREE.SRGBColorSpace);
  // Si una descarga falla, que el reintento de la batalla vuelva a montar el campo.
  const [foto, { scene: decorado }] = await Promise.all([new THREE.ImageLoader().loadAsync(`campos/${campo}.webp`), cargador.loadAsync(`modelos/campo-${campo}.glb`)]).catch((e) => { montado = null; throw e; });
  if (montado !== campo) return; // mientras cargaba se ha pedido otro campo
  // La pintura es apaisada, con el horizonte a media altura: solo cabe la franja de cielo que hay encima.
  telon.material.map?.dispose();
  telon.material.map = textura(W, H, (g) => { const alto = (foto.width * H) / W; g.drawImage(foto, 0, foto.height / 2 - alto * 0.86, foto.width, alto, 0, 0, W, H); bruma(g, color, 0.8); });
  telon.material.needsUpdate = true;
  const [losas, sombra] = ['Estrado', 'Sombra'].map((n) => decorado.getObjectByName(n) as THREE.Mesh<THREE.BufferGeometry, THREE.Material>);
  losas.position.set(0.3, 0.006, -0.3);
  losas.receiveShadow = true;
  losas.material.depthWrite = sombra.material.depthWrite = false; // los dos se funden con el suelo por su transparencia
  fuegos = decorado.children.filter((o) => o.name.startsWith('fuego')).map((o) => o.position);
  tierra.add(losas);
  fondo.add(decorado);
  maqueta = [losas, decorado];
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
