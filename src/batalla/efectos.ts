// Partículas, estelas, ondas, rayos y proyectiles. Sin imágenes que descargar: las texturas se dibujan en un lienzo.
import * as THREE from 'three';
import { aguila } from './aguila.ts';
import { balanza } from './balanza.ts';
import { camera, luzEfectos, oscurecer, renderer, scene } from './escenario.ts';
import { cadaCuadro, calma, durante, espera, mundo } from './tiempo.ts';

type V = THREE.Vector3;
export const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const azar = (a: number, b: number) => a + Math.random() * (b - a);
const suave = (k: number) => k * k * (3 - 2 * k);

/** Cómo es el campo: a qué altura van los dibujos del suelo, de qué color es lo que se levanta y cuánto crecen partículas y destellos. En el mar la cámara está más lejos. */
export const piso = { y: 0.02, polvo: '#8f8577', k: 1, /** En una batalla aérea no hay suelo: lo que iría en él sale bajo cada aeronave. */ aire: false };
const base = (p: V) => (piso.aire ? p.y - 1 : 0);

// ---- Partículas: la tarjeta gráfica calcula el vuelo a partir de cómo salió cada una, así que aquí solo se escriben al nacer ----

const MAX = 2600;
/** Ruido sin costuras: los bultos y jirones del fuego y del humo de las explosiones. */
const NUBES = (() => {
  const L = 128, datos = new Uint8Array(L * L * 4), capas = [4, 8, 16, 32].map((n) => ({ n, v: Array.from({ length: n * n }, () => Math.random()) }));
  for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) {
    let suma = 0;
    capas.forEach(({ n, v }, i) => {
      const u = (x / L) * n, w = (y / L) * n, a = Math.floor(u), b = Math.floor(w), p = suave(u - a), q = suave(w - b), en = (c: number, d: number) => v[(d % n) * n + (c % n)];
      suma += ((en(a, b) * (1 - p) + en(a + 1, b) * p) * (1 - q) + (en(a, b + 1) * (1 - p) + en(a + 1, b + 1) * p) * q) / 2 ** (i + 1);
    });
    datos.fill(suma * 272, (y * L + x) * 4, (y * L + x) * 4 + 4);
  }
  const t = new THREE.DataTexture(datos, L, L);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
})();
/** Bocanada con bultos que arde y se vuelve humo. `v`: lo que lleva de vida, lo que lleva de fuego (1 = apagada) y su semilla. `densa`: su opacidad. */
const LLAMA = `uniform sampler2D nubes; varying vec4 c; varying vec3 v; varying float densa;
  void main() {
    vec2 q = gl_PointCoord - .5;
    float g = (v.z - .5) * (5. + v.x * 1.6), d = length(q) * 2.;
    vec2 r = mat2(cos(g), sin(g), -sin(g), cos(g)) * q * .55 + v.z * vec2(7.3, 3.1);
    float n = texture2D(nubes, r).r, m = texture2D(nubes, r * 2.3 + v.x * .12).r;
    float a = smoothstep(0., .3, 1. - d - (1. - n) * .55 - (1. - m) * .2 - v.x * .22);
    float calor = clamp(1.25 - v.y + (n - .5) * 1.5 + (m - .5) * .9 - d * .4, 0., 1.);
    vec3 humo = c.rgb * (.55 + .75 * m + .5 * (n - .5) - q.y * .7);
    vec3 fuego = mix(vec3(.5, .05, .01), vec3(1., .3, .03), smoothstep(.1, .45, calor));
    fuego = mix(fuego, vec3(1., .85, .45), smoothstep(.5, 1., calor));
    gl_FragColor = vec4(mix(humo, fuego, smoothstep(.03, .3, calor)), a * (1. - v.x * v.x) * max(densa, smoothstep(.03, .3, calor) * .92));
    #include <colorspace_fragment>
  }`;
class Nube {
  puntos: THREE.Points;
  private a: Record<'position' | 'vel' | 'datos' | 'tinte' | 'fuerza', THREE.BufferAttribute>;
  private n = 0;
  constructor(mezcla: THREE.Blending, arde = false) {
    const atributo = (lado: number) => new THREE.BufferAttribute(new Float32Array(MAX * lado), lado).setUsage(THREE.DynamicDrawUsage);
    this.a = { position: atributo(3), vel: atributo(3), datos: atributo(4), tinte: atributo(4), fuerza: atributo(3) };
    const g = new THREE.BufferGeometry();
    for (const [n, at] of Object.entries(this.a)) g.setAttribute(n, at);
    this.puntos = new THREE.Points(g, new THREE.ShaderMaterial({
      uniforms: { t: { value: 0 }, alto: { value: 1 }, suelo: { value: 0.03 }, nubes: { value: arde ? NUBES : null } },
      vertexShader: `uniform float t, alto, suelo; attribute vec3 vel; attribute vec4 datos, tinte; attribute vec3 fuerza; varying vec4 c; varying vec3 v; varying float densa;
        void main() {
          float e = t - datos.x, k = e / max(datos.y, .001);
          if (k < 0. || k >= 1.) { gl_Position = vec4(2., 2., 2., 1.); gl_PointSize = 0.; return; }
          vec3 p = position + vel * (fuerza.y > 0. ? (1. - exp(-fuerza.y * e)) / fuerza.y : e);
          p.y = max(suelo, p.y - .5 * fuerza.x * e * e);
          vec4 m = viewMatrix * vec4(p, 1.);
          gl_Position = projectionMatrix * m;
          gl_PointSize = mix(datos.z, datos.w, k) * alto * projectionMatrix[1][1] / -m.z * .5;
          densa = fuerza.z;
          v = vec3(k, e / max(tinte.a, .001), fract(dot(position, vec3(127.1, 311.7, 74.7))));
          c = vec4(tinte.rgb, tinte.a * smoothstep(0., .08, k) * (1. - k * k));
        }`,
      fragmentShader: arde ? LLAMA : `varying vec4 c;
        void main() {
          float d = length(gl_PointCoord - .5) * 2., a = pow(max(0., 1. - d), 1.6);
          gl_FragColor = vec4(${mezcla === THREE.AdditiveBlending ? 'c.rgb + a * a * a * .8' : 'c.rgb'}, a * c.a);
          #include <colorspace_fragment>
        }`,
      transparent: true, depthWrite: false, blending: mezcla,
    }));
    this.puntos.frustumCulled = false;
    this.puntos.renderOrder = 5;
    scene.add(this.puntos);
  }
  /** `tam` y `hasta` son el diámetro en metros al nacer y al morir; `peso`, la gravedad (negativa sube); `freno`, el rozamiento; `denso`, lo opaco que es el humo de las que arden. */
  nace(p: V, vel: V, vida: number, tam: number, hasta: number, color: THREE.Color, alfa: number, peso: number, freno: number, denso = 0.92) {
    const i = this.n++ % MAX, { position, vel: ve, datos, tinte, fuerza } = this.a;
    position.setXYZ(i, p.x, p.y, p.z);
    ve.setXYZ(i, vel.x, vel.y, vel.z);
    datos.setXYZW(i, mundo.t, vida, tam, hasta);
    tinte.setXYZW(i, color.r, color.g, color.b, alfa);
    fuerza.setXYZ(i, peso, freno, denso);
    for (const at of Object.values(this.a)) at.needsUpdate = true;
  }
}
const luces = new Nube(THREE.AdditiveBlending), humos = new Nube(THREE.NormalBlending), fuegos = new Nube(THREE.NormalBlending, true);
const tono = new THREE.Color(), sale = v3(), rumbo = v3();

interface Chorro { color: string; n: number; fuerza?: number; vida?: number; tam?: number; hasta?: number; peso?: number; freno?: number; radio?: number; sube?: number; alfa?: number; humo?: boolean; /** Bocanada que arde `alfa` segundos y luego es humo de su color. */ fuego?: boolean; /** Opacidad de ese humo. */ denso?: number; hacia?: V }
/** Suelta `n` partículas alrededor de un punto, en todas direcciones o hacia `hacia`. */
export function soltar(p: V, { color, n, fuerza = 2, vida = 0.6, tam = 0.1, hasta = 0, peso = 0, freno = 2, radio = 0.05, sube = 0, alfa = 1, humo = false, fuego = false, denso, hacia }: Chorro) {
  tono.set(color);
  for (let i = 0; i < n; i++) {
    rumbo.randomDirection();
    sale.copy(p).addScaledVector(rumbo, radio * Math.random());
    rumbo.multiplyScalar(fuerza * azar(0.35, 1));
    if (hacia) rumbo.multiplyScalar(0.5).addScaledVector(hacia, fuerza * azar(0.5, 1));
    rumbo.y += sube * azar(0.6, 1);
    (fuego ? fuegos : humo ? humos : luces).nace(sale, rumbo, vida * azar(0.6, 1), tam * piso.k * azar(0.6, 1.2), hasta * piso.k, tono, alfa, peso, freno, denso);
  }
}
/** Motas que nacen en un aro del suelo y suben: curas, auras y caídas. */
export function subir(p: V, color: string, n: number, radio = 0.5, vida = 1.1, tam = 0.09) {
  for (let i = 0; i < n; i++) {
    const a = azar(0, 6.283);
    soltar(sale.clone().set(p.x + Math.cos(a) * radio, base(p) + azar(0.05, 0.7), p.z + Math.sin(a) * radio), { color, n: 1, fuerza: 0.15, sube: 1.5, vida, tam, freno: 0.6 });
  }
}
export const polvo = (p: V, n = 8, fuerza = 1.6) => void (piso.aire || soltar(v3(p.x, 0.1, p.z), { color: piso.polvo, n, fuerza, vida: 0.9, tam: 0.25, hasta: 0.8, sube: 0.4, alfa: 0.28, freno: 3, humo: true, radio: 0.2 }));

/** En los móviles salen menos bocanadas: lo que cuesta es pintar humo sobre humo. */
const DENSIDAD = matchMedia('(pointer: coarse)').matches ? 0.6 : 1;
const bocanadas = (n: number) => Math.max(1, Math.round(n * DENSIDAD));

/** Cómo es un tiro. `k`: tamaño, 1 en las armas de mano; `negra`: pólvora negra, de humareda blanca que tarda en irse; `destello`: si alumbra; `vaina`: metros de la boca a la recámara de las que escupen el casquillo. */
export interface Tiro { k?: number; negra?: boolean; destello?: boolean; vaina?: number }
/** Lo que sale de la boca de un arma de fuego que tira hacia `a`: fogonazo, lengua de fuego, granos de pólvora encendidos, humo y casquillo. */
export function detonar(boca: V, a: V, { k = 1, negra = false, destello = true, vaina = 0 }: Tiro = {}) {
  const hacia = a.clone().sub(boca).normalize(), en = (d: number) => boca.clone().addScaledVector(hacia, d * k), raiz = Math.sqrt(k);
  if (destello) {
    void alAire('DESTELLO', en(0.1), '#ffd08a', 0.3 * k, 1.7 * k, 0.14);
    void alAire('HALO', en(0.2), '#ff9a40', 0.5 * k, 1.4 * k, 0.18, 0.8);
    void fogonazo(boca, '#ffa04a', 38 * raiz, 0.22);
  }
  for (let i = 0; i < 5; i++) soltar(en(0.06 + 0.12 * i), { color: '#4d463f', n: 2, fuerza: 1.4 * k, hacia, vida: 0.2, tam: (0.34 - 0.05 * i) * k, hasta: 0.12 * k, alfa: 0.3, freno: 6, radio: 0.03 * k, fuego: true }); // la lengua
  soltar(boca, { color: '#ffb35a', n: Math.round(16 * k), fuerza: 6 * raiz, hacia, vida: 0.32, tam: 0.06 * raiz, hasta: 0.02, peso: 5, freno: 1.5 });
  soltar(en(0.2), { color: negra ? '#dcd6cc' : '#a8a29a', n: bocanadas((negra ? 20 : destello ? 12 : 7) * raiz), fuerza: (negra ? 2.6 : 1.8) * raiz, hacia, sube: 0.3, vida: negra ? 2.8 : 1.6, tam: 0.26 * k, hasta: (negra ? 1.75 : 1.05) * k ** 0.6, alfa: 0.05, denso: negra ? 0.8 : 0.55, peso: -0.15, freno: 3.2, radio: 0.05 * k, fuego: true });
  if (k > 1.5) for (const l of [-1, 1]) soltar(boca, { color: '#c8c0b6', n: bocanadas(5 * raiz), fuerza: 2.6 * raiz, hacia: v3(-hacia.z * l, 0.1, hacia.x * l), vida: 1.1, tam: 0.16 * k, hasta: 0.5 * k, alfa: 0.07, denso: 0.4, freno: 4, fuego: true }); // lo que escapa a los lados
  if (vaina) soltar(boca.clone().addScaledVector(hacia, -vaina), { color: '#e0a845', n: 1, fuerza: 0.9, hacia: v3(-hacia.z, 0, hacia.x), sube: 2.4, vida: 0.9, tam: 0.07, hasta: 0.07, peso: 9.8, freno: 0.2, humo: true });
}
/** El hilo de humo que sigue saliendo de la boca después del tiro. */
export function humear(boca: () => V, dura = 0.9, k = 1) {
  let cada = 0;
  return durante(dura, (e) => {
    if (e * dura < cada) return;
    cada += 0.05 + 0.12 * e;
    soltar(boca(), { color: '#cfc9c0', n: 1, fuerza: 0.08, sube: 0.5, vida: 1.1, tam: 0.07 * k, hasta: 0.35 * k, alfa: 0, denso: 0.3 * (1 - e), freno: 0.6, radio: 0.01, fuego: true });
  });
}
/** Donde da una bala de mano: chispas y una nubecilla que saltan hacia atrás. */
export function impacto(p: V, desde: V) {
  const hacia = desde.clone().sub(p).normalize(), cerca = p.clone().addScaledVector(hacia, 0.25);
  soltar(cerca, { color: '#ffd08a', n: 12, fuerza: 3.6, hacia, sube: 0.8, vida: 0.32, tam: 0.06, hasta: 0.02, peso: 8, freno: 1 });
  soltar(cerca, { color: '#9a9084', n: bocanadas(4), fuerza: 1.1, hacia, vida: 0.7, tam: 0.14, hasta: 0.5, alfa: 0, denso: 0.35, fuego: true });
}

/** Bola de fuego que sube y se enrolla en humo, con brasas. Sin luz ni destello: los pone quien la usa. */
export function bolaDeFuego(p: V, k = 1) {
  const HUMO = '#4d463f', v = k ** 0.6;
  soltar(p, { color: HUMO, n: bocanadas(10 * k), fuerza: 0.7 * v, sube: 1.5 * v, vida: 3.6, tam: 0.8 * k, hasta: 2.6 * k, alfa: 0.1, denso: 0.3, peso: -0.2, freno: 1.2, radio: 0.5 * k, fuego: true }); // el humo que se queda
  soltar(p, { color: HUMO, n: bocanadas(46 * k), fuerza: 1.5 * v, sube: 4.6 * v, vida: 2.6 * v, tam: 0.7 * k, hasta: 2.1 * k, alfa: 0.35, peso: -0.5, freno: 2, radio: 0.4 * k, fuego: true }); // la columna
  soltar(p, { color: HUMO, n: bocanadas(95 * k), fuerza: 5.8 * v, sube: 2.4 * v, vida: 1.5 * v, tam: 0.55 * k, hasta: 1.35 * k, alfa: 0.55 * v, peso: -1.2, freno: 4, radio: 0.4 * k, fuego: true });
  soltar(p, { color: '#ffa040', n: Math.round(120 * k), fuerza: 8 * v, sube: 4 * v, vida: 1.1 * v, tam: 0.07 * v, hasta: 0.02, peso: 7, freno: 1 / v ** 2, radio: 0.3 * k }); // brasas
}
/** Estalla algo en el suelo: bola de fuego, polvo a ras de suelo, tierra que salta y cascotes que dejan estela. `k`: 1 una bomba de aviación, dos tercios un cañonazo. */
export function estallido(p: V, k = 1) {
  const en = (y: number) => v3(p.x, y * k, p.z), v = k ** 0.6;
  void alAire('HALO', en(0.6), '#ffd9a0', 1.5 * k, 5 * k, 0.16);
  void fogonazo(en(1), '#ff9a40', 90 * v, 0.55 * v);
  for (let i = bocanadas(44 * k); i > 0; i--) { // el polvo que barre la onda
    const a = azar(0, 6.283), f = azar(3, 8) * v;
    fuegos.nace(v3(p.x + Math.cos(a) * 0.3 * k, 0.12, p.z + Math.sin(a) * 0.3 * k), v3(Math.cos(a) * f, azar(0.1, 0.7), Math.sin(a) * f), azar(0.9, 1.7), 0.35 * k, azar(0.9, 1.5) * k, tono.set(piso.polvo), 0, 0, 3.6);
  }
  bolaDeFuego(en(0.48), k);
  soltar(en(0.2), { color: '#4a3f35', n: Math.round(220 * k), fuerza: 4.8 * v, sube: 7.5 * v, vida: 1.5 * v, tam: 0.13 * v, hasta: 0.09 * v, peso: 11, freno: 0.5, humo: true, radio: 0.4 * k }); // tierra
  for (let i = 0; i < 6 * k; i++) { // cascotes humeantes
    const a = (i + azar(0, 0.8)) * (1.047 / k), f = azar(2.4, 4.8) * v, alza = azar(5, 8) * v, dura = azar(0.5, 0.8) * v, va = v3();
    let cada = 0.2 * v; // ya fuera de la bola de fuego
    void durante(dura, (x) => {
      const e = x * dura;
      for (; cada <= e; cada += 0.01) fuegos.nace(va.set(p.x + Math.cos(a) * f * cada, Math.max(0.05, 0.3 * k + alza * cada - 5.5 * cada * cada), p.z + Math.sin(a) * f * cada), rumbo.randomDirection().multiplyScalar(0.3), azar(0.4, 1), azar(0.2, 0.36) * v * (1 - x * 0.4), azar(0.5, 0.85) * v, tono.set('#4d463f'), 0.04, 0, 2);
    });
  }
}

// ---- Texturas ----

function dibujo(lado: number, pinta: (g: CanvasRenderingContext2D, r: number) => void) {
  const c = document.createElement('canvas');
  c.width = c.height = lado;
  const g = c.getContext('2d')!;
  g.translate(lado / 2, lado / 2);
  pinta(g, lado / 2);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
const degradado = (g: CanvasRenderingContext2D, r: number, pasos: [number, string][]) => {
  const d = g.createRadialGradient(0, 0, 0, 0, 0, r);
  for (const [en, c] of pasos) d.addColorStop(en, c);
  g.fillStyle = d;
  g.fillRect(-r, -r, 2 * r, 2 * r);
};
const circulo = (g: CanvasRenderingContext2D, r: number) => { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); };
const HALO = dibujo(128, (g, r) => degradado(g, r, [[0, '#fff'], [0.18, '#fffd'], [0.45, '#fff5'], [1, '#fff0']]));
const ONDA = dibujo(256, (g, r) => degradado(g, r, [[0, '#fff0'], [0.62, '#fff0'], [0.88, '#fffa'], [0.93, '#fff'], [1, '#fff0']]));
const DESTELLO = dibujo(256, (g, r) => {
  degradado(g, r, [[0, '#fff'], [0.12, '#fffa'], [0.4, '#fff1'], [1, '#fff0']]);
  for (let i = 0; i < 11; i++) {
    g.rotate(0.571 + (i % 3) * 0.12);
    const l = r * (i % 2 ? 0.62 : 0.97);
    g.fillStyle = '#fffc';
    g.beginPath(); g.moveTo(0, -r * 0.045); g.lineTo(l, 0); g.lineTo(0, r * 0.045); g.fill();
  }
});
const RUNAS = dibujo(512, (g, r) => {
  g.strokeStyle = g.fillStyle = '#fff';
  g.shadowColor = '#fff';
  g.shadowBlur = 10;
  g.lineWidth = 5; circulo(g, r * 0.93);
  g.lineWidth = 2.5; circulo(g, r * 0.74); circulo(g, r * 0.4);
  g.beginPath();
  for (let i = 0; i <= 7; i++) { const a = (i * 3 * 6.2832) / 7; g.lineTo(Math.cos(a) * r * 0.74, Math.sin(a) * r * 0.74); }
  g.stroke();
  // Muescas del alfabeto ogámico, el de los druidas, dibujadas a mano para no depender de una fuente.
  for (let i = 0; i < 28; i++) {
    g.rotate(6.2832 / 28);
    for (let j = 0; j <= i % 4; j++) { g.beginPath(); g.moveTo(j * 7 - 10, -r * (i % 3 ? 0.88 : 0.84)); g.lineTo(j * 7 - 10 + (i % 5 ? 0 : 6), -r * 0.79); g.stroke(); }
  }
});
const GRIETAS = dibujo(512, (g, r) => {
  g.strokeStyle = '#fff';
  const rama = (x: number, y: number, a: number, l: number, w: number) => {
    if (l < 8 || w < 0.6) return;
    const x1 = x + Math.cos(a) * l, y1 = y + Math.sin(a) * l;
    g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x1, y1); g.stroke();
    rama(x1, y1, a + azar(-0.5, 0.5), l * azar(0.7, 0.95), w * 0.78);
    if (Math.random() < 0.45) rama(x1, y1, a + azar(-1.2, 1.2), l * 0.6, w * 0.6);
  };
  for (let i = 0; i < 11; i++) rama(0, 0, (i * 6.283) / 11 + azar(-0.2, 0.2), r * 0.26, 15);
});
const MIRA = dibujo(128, (g, r) => {
  g.strokeStyle = '#fff'; g.lineWidth = 8; circulo(g, r * 0.66);
  for (let i = 0; i < 4; i++) { g.rotate(1.5708); g.beginPath(); g.moveTo(r * 0.45, 0); g.lineTo(r * 0.95, 0); g.stroke(); }
});
/** Cruz flordelisada dentro de un aro, la señal de Isabel. */
const CRUZ = dibujo(256, (g, r) => {
  g.strokeStyle = g.fillStyle = '#fff'; g.shadowColor = '#fff'; g.shadowBlur = 8;
  g.lineWidth = 6; circulo(g, r * 0.92);
  for (let i = 0; i < 4; i++) {
    g.rotate(1.5708);
    g.fillRect(-r * 0.075, 0, r * 0.15, r * 0.56);
    g.beginPath(); g.moveTo(0, r * 0.8); g.quadraticCurveTo(r * 0.17, r * 0.62, 0, r * 0.48); g.quadraticCurveTo(-r * 0.17, r * 0.62, 0, r * 0.8); g.fill();
    g.lineWidth = r * 0.085;
    for (const x of [-1, 1]) { g.beginPath(); g.moveTo(0, r * 0.46); g.quadraticCurveTo(x * r * 0.12, r * 0.66, x * r * 0.27, r * 0.55); g.stroke(); }
  }
});
/** Cruz de Jerusalén: una potenzada grande y cuatro pequeñas entre sus brazos. */
const JERUSALEN = dibujo(256, (g, r) => {
  g.fillStyle = '#fff';
  g.shadowColor = '#fff';
  g.shadowBlur = r * 0.05;
  const barra = (x: number, y: number, a: number, b: number) => { g.fillRect((x - a) * r, (y - b) * r, 2 * a * r, 2 * b * r); g.fillRect((y - b) * r, (x - a) * r, 2 * b * r, 2 * a * r); };
  barra(0, 0, 0.8, 0.085);
  for (const s of [-1, 1]) {
    barra(0, s * 0.8, 0.3, 0.08);
    for (const z of [-1, 1]) barra(s * 0.45, z * 0.45, 0.2, 0.05);
  }
});
/** Perfil de las cintas: centro casi blanco y bordes que se pierden. */
const FILO = dibujo(64, (g, r) => {
  const d = g.createLinearGradient(0, -r, 0, r);
  for (const [en, c] of [[0, '#0000'], [0.35, '#fff6'], [0.5, '#fff'], [0.65, '#fff6'], [1, '#0000']]) d.addColorStop(en as number, c as string);
  g.fillStyle = d;
  g.fillRect(-r, -r, 2 * r, 2 * r);
});
const COLUMNA = dibujo(128, (g, r) => {
  const d = g.createLinearGradient(-r, 0, r, 0), v = g.createLinearGradient(0, -r, 0, r);
  for (const [en, c] of [[0, '#fff0'], [0.3, '#fff5'], [0.5, '#fffd'], [0.7, '#fff5'], [1, '#fff0']]) d.addColorStop(en as number, c as string);
  for (const [en, c] of [[0, '#0000'], [0.75, '#000c'], [0.95, '#000'], [1, '#0000']]) v.addColorStop(en as number, c as string);
  g.fillStyle = d;
  g.fillRect(-r, -r, 2 * r, 2 * r);
  g.globalCompositeOperation = 'destination-in';
  g.fillStyle = v;
  g.fillRect(-r, -r, 2 * r, 2 * r);
});
const DIBUJOS = { HALO, ONDA, DESTELLO, RUNAS, GRIETAS, MIRA, CRUZ, JERUSALEN };
type Dibujo = keyof typeof DIBUJOS;

// ---- Figuras sueltas: nacen, duran lo suyo y se retiran ----

const plano = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
const brillante = (map: THREE.Texture, color: string) =>
  new THREE.MeshBasicMaterial({ map, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false, fog: false });
function calcomania(dibujo: Dibujo, color: string) {
  const m = brillante(DIBUJOS[dibujo], color);
  if (dibujo === 'GRIETAS') m.blending = THREE.NormalBlending;
  m.polygonOffset = true;
  m.polygonOffsetFactor = -2;
  const o = new THREE.Mesh(plano, m);
  o.renderOrder = 2;
  return o;
}
/** Dibujo en el suelo que crece de `de` a `a` metros y se apaga. `gira` en vueltas por segundo. */
export async function enSuelo(dibujo: Dibujo, p: V, color: string, de: number, a: number, dura: number, gira = 0, alfa = 1) {
  const o = calcomania(dibujo, color);
  o.position.set(p.x, base(p) + piso.y, p.z);
  scene.add(o);
  await durante(dura, (k) => {
    o.scale.setScalar(de + (a - de) * (1 - (1 - k) ** 3));
    o.rotation.y = gira * k * dura * 6.283;
    o.material.opacity = alfa * Math.min(1, k * 8) * (1 - k ** 3);
  });
  scene.remove(o);
  o.material.dispose();
}
/** Aro o señal que se queda en el suelo hasta que se le quita la visibilidad. */
export function marcaFija(dibujo: Dibujo, color: string, tam: number) {
  const o = calcomania(dibujo, color);
  o.scale.setScalar(tam);
  o.visible = false;
  scene.add(o);
  return o;
}
/** Dibujo que mira a la cámara: destellos, ondas de rugido, dianas. */
export async function alAire(dibujo: Dibujo, p: V, color: string, de: number, a: number, dura: number, alfa = 1) {
  const o = new THREE.Sprite(new THREE.SpriteMaterial({ map: DIBUJOS[dibujo], color, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false, rotation: dibujo === 'DESTELLO' ? azar(0, 6) : 0 }));
  o.position.copy(p);
  o.renderOrder = 6;
  scene.add(o);
  await durante(dura, (k) => {
    o.scale.setScalar(piso.k * (de + (a - de) * (1 - (1 - k) ** 2)));
    o.material.opacity = alfa * (1 - k * k);
  });
  scene.remove(o);
  o.material.dispose();
}
const pie = new THREE.PlaneGeometry(2.6, 1).translate(0, 0.5, 0);
/** Columna de luz que baja del cielo. Es un plano de cara a la cámara, que no se mueve. */
export async function columna(p: V, color: string, radio: number, alto: number, dura: number) {
  const m = brillante(COLUMNA, color), o = new THREE.Mesh(pie, m);
  o.position.set(p.x, base(p) - 0.1, p.z);
  o.rotation.y = Math.atan2(camera.position.x - p.x, camera.position.z - p.z);
  o.renderOrder = 4;
  scene.add(o);
  await durante(dura, (k) => {
    const r = radio * (0.4 + 0.6 * suave(Math.min(1, k * 4))) * (1 - 0.6 * k * k);
    o.scale.set(r, alto, r);
    m.opacity = 0.75 * Math.min(1, k * 7) * (1 - k * k);
  });
  scene.remove(o);
  m.dispose();
}
const bola = new THREE.IcosahedronGeometry(1, 3);
/** Escudo que envuelve a un personaje: solo se ve el borde. */
export async function burbuja(p: V, color: string, dura: number, alto = 1.15, ancho = 0.72) {
  const m = new THREE.ShaderMaterial({
    uniforms: { color: { value: new THREE.Color(color) }, alfa: { value: 0 } },
    vertexShader: 'varying float b; void main() { vec4 m = modelViewMatrix * vec4(position, 1.); b = 1. - abs(dot(normalize(normalMatrix * normal), normalize(-m.xyz))); gl_Position = projectionMatrix * m; }',
    fragmentShader: 'uniform vec3 color; uniform float alfa; varying float b; void main() { gl_FragColor = vec4(color, alfa * (.06 + b * b * b)); }',
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  }), o = new THREE.Mesh(bola, m);
  o.position.set(p.x, base(p) + 0.95, p.z);
  o.renderOrder = 4;
  scene.add(o);
  await durante(dura, (k) => {
    const s = 0.75 + 0.25 * suave(Math.min(1, k * 5));
    o.scale.set(ancho * s, alto * s, ancho * s);
    m.uniforms.alfa.value = Math.min(1, k * 8) * (1 - k * k);
  });
  scene.remove(o);
  m.dispose();
}
let turnoLuz = 0;
/** Ilumina de golpe a los personajes cercanos. */
export function fogonazo(p: V, color: string, fuerza: number, dura = 0.3) {
  const mio = ++turnoLuz;
  luzEfectos.color.set(color);
  luzEfectos.position.set(p.x, Math.max(0.8, p.y), p.z + 0.5);
  return durante(dura, (k) => { if (mio === turnoLuz) luzEfectos.intensity = (calma ? 0.4 : 1) * fuerza * (1 - k) ** 1.5; });
}
let penumbra = 0;
/** Baja la luz del campo, espera y la devuelve. */
export async function atardecer(dura: number, k = 1) {
  if (calma) return;
  const mio = ++penumbra;
  await durante(0.35, (x) => mio === penumbra && oscurecer(k * x));
  await espera(dura);
  await durante(0.45, (x) => mio === penumbra && oscurecer(k * (1 - x)));
}

// ---- Cintas: estelas de las armas, rayos y haces ----

class Cinta {
  malla: THREE.Mesh<THREE.BufferGeometry, THREE.MeshBasicMaterial>;
  private pos: THREE.BufferAttribute;
  private col: THREE.BufferAttribute;
  private c = new THREE.Color();
  private max: number;
  constructor(max: number, color: string) {
    this.max = max;
    const g = new THREE.BufferGeometry(), uv = new Float32Array(max * 4), idx: number[] = [];
    for (let i = 0; i < max; i++) uv.set([0.5, 0, 0.5, 1], i * 4);
    for (let i = 0; i < max - 1; i++) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    this.pos = new THREE.BufferAttribute(new Float32Array(max * 6), 3);
    this.col = new THREE.BufferAttribute(new Float32Array(max * 6), 3);
    g.setAttribute('position', this.pos).setAttribute('color', this.col).setAttribute('uv', new THREE.BufferAttribute(uv, 2)).setIndex(idx);
    this.malla = new THREE.Mesh(g, brillante(FILO, '#fff'));
    this.malla.material.vertexColors = true;
    this.malla.frustumCulled = false;
    this.malla.renderOrder = 5;
    this.c.set(color);
    scene.add(this.malla);
  }
  /** Dos bordes por punto; `brillo` apaga cada tramo, de 0 a 1. */
  bordes(lados: [V, V][], brillo: (i: number) => number) {
    lados.slice(0, this.max).forEach(([a, b], i) => {
      const k = brillo(i);
      this.pos.setXYZ(2 * i, a.x, a.y, a.z).setXYZ(2 * i + 1, b.x, b.y, b.z);
      this.col.setXYZ(2 * i, this.c.r * k, this.c.g * k, this.c.b * k).setXYZ(2 * i + 1, this.c.r * k, this.c.g * k, this.c.b * k);
    });
    this.pos.needsUpdate = this.col.needsUpdate = true;
    this.malla.geometry.setDrawRange(0, Math.max(0, Math.min(lados.length, this.max) - 1) * 6);
  }
  /** Línea con grosor que siempre mira a la cámara. */
  linea(pts: V[], ancho: (i: number) => number, brillo: (i: number) => number) {
    const d = v3(), n = v3();
    this.bordes(pts.map((p, i) => {
      d.copy(pts[Math.min(i + 1, pts.length - 1)]).sub(pts[Math.max(i - 1, 0)]);
      n.copy(camera.position).sub(p).cross(d).setLength(ancho(i) / 2);
      return [p.clone().add(n), p.clone().sub(n)] as [V, V];
    }), brillo);
  }
  quitar() {
    scene.remove(this.malla);
    this.malla.geometry.dispose();
    this.malla.material.dispose();
  }
}
/** Estela que deja un arma: `bordes` da la punta y la base en cada cuadro. Se apaga sola al pasar `dura` segundos. */
export function estela(bordes: () => [V, V], color: string, dura: number, cola = 0.16) {
  const cinta = new Cinta(40, color), muestras: { t: number; b: [V, V] }[] = [], fin = mundo.t + dura;
  return cadaCuadro(() => {
    if (mundo.t < fin) muestras.unshift({ t: mundo.t, b: bordes() });
    while (muestras.length > 40 || (muestras.length && mundo.t - muestras.at(-1)!.t > cola)) muestras.pop();
    cinta.bordes(muestras.map((m) => m.b), (i) => (1 - (mundo.t - muestras[i].t) / cola) ** 1.5 * 0.9);
    if (mundo.t < fin || muestras.length) return false;
    cinta.quitar();
    return true;
  });
}
/** Línea entre dos puntos que pueden moverse. `temblor` son los metros que se desvía: 0 es un haz recto. */
export async function haz(a: () => V, b: () => V, color: string, ancho: number, temblor: number, dura: number) {
  const fuera = new Cinta(16, color), dentro = new Cinta(16, '#ffffff');
  let desvios: V[] = [], cambio = 0;
  await durante(dura, (k) => {
    const de = a(), hasta = b();
    if (mundo.t >= cambio) {
      cambio = mundo.t + 0.05;
      desvios = Array.from({ length: 16 }, (_, i) => v3().randomDirection().multiplyScalar(temblor * Math.random() * Math.sin((i / 15) * Math.PI) ** 0.5));
    }
    const pts = desvios.map((d, i) => de.clone().lerp(hasta, i / 15).add(d)), luz = Math.min(1, k * 10) * (1 - k ** 4);
    fuera.linea(pts, () => ancho * (0.8 + 0.3 * Math.random()), () => luz);
    dentro.linea(pts, () => ancho * 0.28, () => luz);
  });
  fuera.quitar();
  dentro.quitar();
}
export function relampago(b: V, color = '#7fb6ff', ancho = 0.5) {
  const a = v3(b.x + azar(-1.5, 1.5), 9, b.z - 1);
  void haz(() => a, () => b, color, ancho, 0.5, 0.4);
  void alAire('DESTELLO', b, color, 0.6, 2.2, 0.25);
  void enSuelo('ONDA', b, color, 0.3, 2.4, 0.4);
  soltar(b, { color, n: 26, fuerza: 5, vida: 0.5, tam: 0.09, peso: 9, freno: 1 });
  void fogonazo(b, color, 60, 0.35);
}

// ---- Proyectiles ----

const metal = new THREE.MeshStandardMaterial({ color: '#c08a48', metalness: 1, roughness: 0.35 }), madera = new THREE.MeshStandardMaterial({ color: '#5a3a24', roughness: 0.8 }), pluma = new THREE.MeshStandardMaterial({ color: '#d8d2c2', roughness: 0.9, side: THREE.DoubleSide });
function hacerFlecha() {
  const f = new THREE.Group(), punta = new THREE.Mesh(new THREE.OctahedronGeometry(1).scale(0.03, 0.01, 0.075).translate(0, 0, 0.45), metal);
  f.add(punta, new THREE.Mesh(new THREE.CylinderGeometry(0.013, 0.013, 0.8, 6).rotateX(Math.PI / 2), madera));
  for (const z of [0, Math.PI / 2]) f.add(new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.16).rotateX(Math.PI / 2).translate(0, 0, -0.32).rotateZ(z), pluma));
  return f;
}
/** La flecha de luz de Ishtar, con la cola en el origen y la punta hacia +z. */
export function hacerFlechaLuz() {
  const f = new THREE.Group(), luz = (color: string, opacity: number) => new THREE.MeshBasicMaterial({ color, opacity, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, side: THREE.DoubleSide });
  const vara = (r: number, m: THREE.Material) => new THREE.Mesh(new THREE.CylinderGeometry(r * 0.7, r, 0.8, 8).rotateX(Math.PI / 2).translate(0, 0, 0.4), m), nucleo = luz('#fff3c4', 1), aura = luz('#ffb52e', 0.35);
  f.add(vara(0.009, nucleo), vara(0.026, aura), new THREE.Mesh(new THREE.OctahedronGeometry(1).scale(0.036, 0.012, 0.1).translate(0, 0, 0.84), nucleo), new THREE.Mesh(new THREE.OctahedronGeometry(1).scale(0.065, 0.03, 0.14).translate(0, 0, 0.84), aura));
  for (const z of [0, Math.PI / 2]) f.add(new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.16).rotateX(Math.PI / 2).translate(0, 0, 0.1).rotateZ(z), aura));
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: HALO, color: '#ffc65a', opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
  halo.position.z = 0.84;
  halo.scale.setScalar(0.42);
  f.add(halo);
  return f;
}
const flechaLuz = hacerFlechaLuz();
flechaLuz.visible = false;
scene.add(flechaLuz);
const flechas = Array.from({ length: 36 }, () => { const f = hacerFlecha(); f.visible = false; scene.add(f); return f; });
let nFlecha = 0;
/** Flecha de `a` a `b`. Con `clavada` se queda en el sitio esos segundos, y con `luz` es la de Ishtar. */
export async function flecha(a: V, b: V, rapidez = 17, clavada = 0, luz = false) {
  const f = luz ? flechaLuz : flechas[nFlecha++ % flechas.length];
  f.position.copy(a);
  f.lookAt(b);
  f.visible = true;
  const lados = () => { const o = v3(0, 0.012, 0).add(f.position); return [o, f.position.clone().sub(v3(0, 0.012, 0))] as [V, V]; };
  const dura = a.distanceTo(b) / rapidez;
  if (!clavada) void estela(lados, luz ? '#ffc03a' : '#ffe9b0', dura, luz ? 0.2 : 0.12);
  await durante(dura, (k) => {
    f.position.lerpVectors(a, b, k);
    if (luz) soltar(f.position, { color: '#ffd46a', n: 1, fuerza: 0.3, vida: 0.35, tam: 0.08 });
  });
  if (clavada) void espera(clavada).then(() => { f.visible = false; });
  else f.visible = false;
}
/** La bala de cobre de revólveres y pistolas, más grande de lo que sería para que se vea volar. Con más talla es el proyectil del Sherman de Patton. */
const plomos = Array.from({ length: 4 }, () => new THREE.Mesh(
  new THREE.LatheGeometry([[0, -0.075], [0.026, -0.075], [0.028, -0.07], [0.028, 0.012], [0.026, 0.034], [0.02, 0.055], [0.011, 0.069], [0, 0.074]].map(([r, z]) => new THREE.Vector2(r, z)), 14).rotateX(Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: '#c4703a', metalness: 0.9, roughness: 0.32 }),
));
for (const p of plomos) { p.visible = false; scene.add(p); }
let nPlomo = 0;
export async function balazo(a: V, b: V, rapidez: number, talla = 1.3) {
  const plomo = plomos[nPlomo++ % plomos.length], dura = a.distanceTo(b) / rapidez;
  plomo.scale.setScalar(talla);
  plomo.position.copy(a);
  plomo.lookAt(b);
  plomo.visible = true;
  void estela(() => [plomo.position.clone().add(v3(0, 0.014, 0)), plomo.position.clone().sub(v3(0, 0.014, 0))], '#ffcf9a', dura, 0.07);
  await durante(dura, (k) => plomo.position.lerpVectors(a, b, k));
  plomo.visible = false;
}
/** Bala de fusil de la que solo se ve el rastro; puede haber varias a la vez. */
export async function trazadora(a: V, b: V, rapidez: number) {
  const p = a.clone(), dura = a.distanceTo(b) / rapidez;
  void estela(() => [p.clone().add(v3(0, 0.014, 0)), p.clone().sub(v3(0, 0.014, 0))], '#ffe9b0', dura, 0.07);
  await durante(dura, (k) => p.lerpVectors(a, b, k));
}
/** Bola de energía con cola de chispas. `ondula` en metros la hace serpentear. */
export async function orbe(a: V, b: V, color: string, tam: number, rapidez = 13, ondula = 0) {
  const o = new THREE.Sprite(new THREE.SpriteMaterial({ map: HALO, color, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
  o.scale.setScalar(tam);
  o.position.copy(a);
  scene.add(o);
  const lado = b.clone().sub(a).setY(0).normalize().cross(v3(0, 1, 0)), dura = a.distanceTo(b) / rapidez, d = v3(0, tam * 0.16, 0);
  void estela(() => [o.position.clone().add(d), o.position.clone().sub(d)], color, dura, ondula ? 0.42 : 0.22);
  await durante(dura, (k) => {
    o.position.lerpVectors(a, b, k).addScaledVector(lado, Math.sin(k * 22) * ondula * (1 - k));
    soltar(o.position, { color, n: 2, fuerza: 0.5, vida: 0.4, tam: tam * 0.18 });
  });
  scene.remove(o);
  o.material.dispose();
}
const balas = Array.from({ length: 24 }, () => { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.055, 1), new THREE.MeshStandardMaterial({ color: '#17171b', metalness: 0.6, roughness: 0.5 })); b.visible = false; scene.add(b); return b; });
let nBala = 0;
/** Bala de cañón que cae en parábola. `alza` son los metros que sube a mitad de camino. */
export async function bala(a: V, b: V, rapidez = 16, alza = 0.6, humo = '#b9b2ac', talla = 1) {
  const o = balas[nBala++ % balas.length], antes = v3();
  o.visible = true;
  o.scale.setScalar(talla);
  o.position.copy(a);
  void estela(() => [o.position.clone().add(v3(0, 0.03, 0)), o.position.clone().sub(v3(0, 0.03, 0))], '#ffcf9a', a.distanceTo(b) / rapidez, 0.1);
  await durante(a.distanceTo(b) / rapidez, (k) => {
    antes.copy(o.position);
    o.position.lerpVectors(a, b, k).y += alza * 4 * k * (1 - k);
    if (antes.distanceTo(o.position) > 0.12) soltar(o.position, { color: humo, n: 1, fuerza: 0.1, vida: 0.5, tam: 0.1, hasta: 0.3, alfa: 0.3, humo: true });
  });
  o.visible = false;
}
/** Bola de plomo de arcabuces, mosquetes y pistolas de chispa: va recta y deja un hilo de humo. */
export const bolaDePlomo = (a: V, b: V, rapidez: number) => bala(a, b, rapidez, 0, undefined, 0.8);
/** Copia suelta del martillo de Thor, para lanzarlo. */
export const martillo = new THREE.Group();
{
  const hierro = new THREE.MeshStandardMaterial({ color: '#8d929c', metalness: 0.9, roughness: 0.35 }), bronce = new THREE.MeshStandardMaterial({ color: '#b98a3a', metalness: 1, roughness: 0.35 }), cuero = new THREE.MeshStandardMaterial({ color: '#4a2f1e' });
  martillo.add(new THREE.Mesh(new THREE.BoxGeometry(0.27, 0.135, 0.135), hierro), new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.017, 0.46, 8).translate(0, -0.27, 0), cuero));
  for (const x of [-0.1, 0.1]) martillo.add(new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.143, 0.143).translate(x, 0, 0), bronce));
  martillo.visible = false;
  scene.add(martillo);
}
scene.add(balanza);
/** La lanza de Atenea suelta, para arrojarla. Mira hacia +z y el puño está en el origen. */
export const lanza = new THREE.Group();
{
  const oro = new THREE.MeshStandardMaterial({ color: '#d9a441', metalness: 1, roughness: 0.3, flatShading: true }), fresno = new THREE.MeshStandardMaterial({ color: '#4a2616', roughness: 0.6 });
  const pieza = (r1: number, r2: number, largo: number, z: number, m: THREE.Material, plana = 1, lados = 10) => lanza.add(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, largo, lados).rotateX(Math.PI / 2).scale(1, plana, 1).translate(0, 0, z), m));
  pieza(0.0145, 0.0145, 1.74, -0.28, fresno);
  pieza(0.02, 0.02, 0.06, 0.59, oro);
  pieza(0.041, 0.016, 0.1, 0.665, oro, 0.4, 4);
  pieza(0, 0.041, 0.185, 0.8075, oro, 0.4, 4);
  lanza.visible = false;
  scene.add(lanza);
}
/** `fondo` moteado de manchas oscuras: hierro forjado o madera quemada. */
export const cascarilla = (fondo: string, mota: string) => dibujo(256, (g, r) => {
  g.fillStyle = fondo; g.fillRect(-r, -r, 2 * r, 2 * r);
  g.filter = 'blur(3px)'; g.fillStyle = mota;
  for (let i = 0; i < 260; i++) { g.globalAlpha = 0.3 + 0.5 * Math.random(); g.beginPath(); g.ellipse((Math.random() * 2 - 1) * r, (Math.random() * 2 - 1) * r, 4 + 14 * Math.random(), 2 + 7 * Math.random(), 3 * Math.random(), 0, 7); g.fill(); }
});
/** El yunque de Hefesto. El cuerno mira hacia +z y el origen está en el suelo. `tocon` y `barra` se esconden cuando cae solo. */
export const yunque = new THREE.Group();
export const tocon = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.25, 0.44, 12).translate(0, 0.22, 0), new THREE.MeshStandardMaterial({ map: cascarilla('#6b4830', '#24140b'), roughness: 0.95 }));
export const barra = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.03, 0.34).translate(0, 0.84, 0), new THREE.MeshStandardMaterial({ color: '#40180a', emissive: '#ff5a14', emissiveIntensity: 2.6 }));
export const acero = new THREE.MeshStandardMaterial({ map: cascarilla('#4d4843', '#1e1a18'), metalness: 0.8, roughness: 0.5, emissive: '#ffffff', emissiveMap: cascarilla('#ff4a0a', '#0c0100'), emissiveIntensity: 0, flatShading: true });
{
  // Perfil de costado: la base se estrecha en el talle y se abre en la mesa.
  const bloque = new THREE.LatheGeometry([[0, 0.44], [0.24, 0.44], [0.24, 0.5], [0.13, 0.55], [0.11, 0.62], [0.17, 0.69], [0.17, 0.82], [0, 0.82]].map(([x, y]) => new THREE.Vector2(x, y)), 4, Math.PI / 4).scale(0.9, 1, 1.35);
  yunque.add(tocon, barra, new THREE.Mesh(bloque, acero), new THREE.Mesh(new THREE.ConeGeometry(0.075, 0.24, 10).rotateX(Math.PI / 2).translate(0, 0.765, 0.27), acero));
  yunque.visible = false;
  scene.add(yunque);
}
/** Cadenas de bronce al rojo: hasta cinco a la vez, una por rival. */
export const ESLABONES = 84; // por cadena
const CADENAS = 5, PASO = 0.17;
export const cadenas = new THREE.InstancedMesh(new THREE.TorusGeometry(0.066, 0.027, 6, 12).scale(1.65, 1, 1), new THREE.MeshStandardMaterial({ map: cascarilla('#8a6a44', '#2a1a10'), metalness: 0.8, roughness: 0.45, emissive: '#ffffff', emissiveMap: cascarilla('#ff6a10', '#140500'), emissiveIntensity: 0.5 }), CADENAS * ESLABONES);
cadenas.visible = false;
cadenas.frustumCulled = false;
scene.add(cadenas);
/** Tiende la cadena `i` de `a` a `b`. `comba`: lo que cuelga en el centro; `onda`: lo que culebrea; `lazo`: la parte de la vuelta que da alrededor de `b`. */
export function tender(i: number, a: V, b: V, comba: number, onda = 0, lazo = 0) {
  const eslabon = new THREE.Object3D(), RADIO = 0.36, lado = v3(a.z - b.z, 0, b.x - a.x).normalize();
  const recta = (k: number) => {
    const p = v3().lerpVectors(a, b, k).addScaledVector(lado, onda * Math.sin(Math.PI * k) * Math.sin(9 * k - 13 * mundo.t + i));
    p.y = Math.max(0.05, p.y - 4 * comba * k * (1 - k) + onda * 0.6 * Math.sin(Math.PI * k) * Math.cos(8 * k - 12 * mundo.t));
    return p;
  };
  const TRAMOS = 48, puntos = Array.from({ length: TRAMOS + 1 }, (_, j) => recta(j / TRAMOS)), hechos = [0]; // metros de cadena hasta cada punto: colgando mide más que en línea recta
  for (let j = 1; j <= TRAMOS; j++) hechos.push(hechos[j - 1] + puntos[j].distanceTo(puntos[j - 1]));
  const n = Math.min(ESLABONES, Math.ceil(hechos[TRAMOS] / PASO)), vuelta = Math.min(ESLABONES - n, Math.ceil((2 * Math.PI * RADIO * lazo) / PASO));
  let tramo = 1;
  const anillo = (g: number) => v3(b.x + RADIO * Math.cos(g), b.y + 0.1 * Math.sin(g + i), b.z + RADIO * Math.sin(g));
  for (let j = 0; j < ESLABONES; j++) {
    while (tramo < TRAMOS && hechos[tramo] < j * PASO) tramo++;
    const de = puntos[tramo - 1], hacia = puntos[tramo], g = ((j - n) * PASO) / RADIO;
    eslabon.scale.setScalar(j < n + vuelta ? 1 : 0);
    eslabon.position.copy(j < n ? v3().lerpVectors(de, hacia, (j * PASO - hechos[tramo - 1]) / (hechos[tramo] - hechos[tramo - 1] || 1)) : anillo(g));
    eslabon.lookAt(j < n ? eslabon.position.clone().add(hacia).sub(de) : anillo(g + 0.05));
    eslabon.rotateY(Math.PI / 2);
    eslabon.rotateX((j % 2) * Math.PI / 2 + 0.6);
    eslabon.updateMatrix();
    cadenas.setMatrixAt(i * ESLABONES + j, eslabon.matrix);
  }
  cadenas.instanceMatrix.needsUpdate = true;
}
/** Las bombas de MacArthur, una por rival. El morro mira hacia +z, como las flechas, para apuntarlas con lookAt. */
export const bombas = Array.from({ length: 5 }, () => new THREE.Group());
/** La sombra del bombardero que las suelta, que vuela por encima del encuadre. El morro mira hacia +x. */
export const sombraAvion = new THREE.Mesh(new THREE.PlaneGeometry(5, 5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#0c0f16', transparent: true, opacity: 0.42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, map: dibujo(256, (g, r) => {
  g.filter = 'blur(2px)';
  g.fillStyle = '#fff';
  for (const [x, y, a, b] of [[0, 0, 0.8, 0.09], [0.12, 0, 0.15, 0.94], [0.26, 0.3, 0.2, 0.075], [0.26, -0.3, 0.2, 0.075], [-0.68, 0, 0.1, 0.34], [-0.7, 0.32, 0.14, 0.03], [-0.7, -0.32, 0.14, 0.03]]) { g.beginPath(); g.ellipse(x * r, y * r, a * r, b * r, 0, 0, 7); g.fill(); }
}) }));
{
  const [bomba] = bombas, verde = new THREE.MeshStandardMaterial({ map: cascarilla('#56553a', '#3f3d28'), roughness: 0.55, metalness: 0.25, side: THREE.DoubleSide }), amarillo = new THREE.MeshStandardMaterial({ map: cascarilla('#d3a51e', '#8a702a'), roughness: 0.6, side: THREE.DoubleSide });
  const pieza = (g: THREE.BufferGeometry, m = verde) => { const o = new THREE.Mesh(g, m); o.castShadow = true; bomba.add(o); };
  // Perfil de las vistas: distancia al morro y radio, en metros. El centro queda en el origen.
  const PERFIL = [[0, 0], [0.024, 0.084], [0.075, 0.15], [0.165, 0.204], [0.3, 0.237], [0.465, 0.246], [0.63, 0.234], [0.795, 0.192], [0.96, 0.129], [1.155, 0.096], [1.155, 0]], MEDIO = 0.6;
  const torno = (puntos: number[][]) => new THREE.LatheGeometry(puntos.map(([z, r]) => new THREE.Vector2(r, MEDIO - z)), 24).rotateX(Math.PI / 2);
  pieza(torno(PERFIL));
  pieza(torno([[0.15, 0.2], [0.152, 0.206], [0.2, 0.22], [0.202, 0.214]]), amarillo);
  for (let i = 0; i < 4; i++) {
    pieza(new THREE.BoxGeometry(0.49, 0.014, 0.19).translate(0, 0.245, MEDIO - 1.25).rotateZ((i * Math.PI) / 2)); // cajón de cola
    pieza(new THREE.BufferGeometry().setFromPoints([[0.12, 0.95], [0.34, 1.17], [0.34, 1.34], [0.09, 1.155]].map(([r, z]) => v3(0, r, MEDIO - z))).setIndex([0, 1, 2, 0, 2, 3]).rotateZ(Math.PI / 4 + (i * Math.PI) / 2)); // aletas
  }
  bomba.children.forEach((o) => { const g = (o as THREE.Mesh<THREE.BufferGeometry>).geometry; if (g.attributes.normal) return; g.computeVertexNormals(); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); });
  for (const b of bombas) {
    if (b !== bomba) b.copy(bomba);
    b.scale.setScalar(0.55);
    b.visible = false;
  }
  sombraAvion.visible = false;
  sombraAvion.renderOrder = 2; // sobre el suelo, como las calcomanías
  scene.add(...bombas, sombraAvion);
}

/** Prepara de antemano los programas de la tarjeta gráfica, para que el primer poder no dé un tirón. */
export async function calentar() {
  const p = v3(0, -5, 0), nada = Promise.all([
    enSuelo('RUNAS', p, '#fff', 1, 1, 0.01), alAire('HALO', p, '#fff', 1, 1, 0.01), columna(p, '#fff', 1, 1, 0.01), burbuja(p, '#fff', 0.01), haz(() => p, () => v3(1, -5, 0), '#fff', 1, 0, 0.01),
  ]);
  await renderer.compileAsync(scene, camera); // también compila lo que está oculto: mostrarlo mientras tanto lo hacía asomar un instante en el centro del campo
  return nada;
}
export function actualizarEfectos() {
  for (const nube of [luces, humos, fuegos]) {
    const { t, alto, suelo } = (nube.puntos.material as THREE.ShaderMaterial).uniforms;
    suelo.value = piso.aire ? -100 : 0.03; // volando bajo se está por debajo de cero
    t.value = mundo.t;
    alto.value = renderer.domElement.height;
  }
}
