// El águila de Zeus: un águila real vestida pluma a pluma. Mira hacia +z, como las flechas, para apuntarla con lookAt.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { scene } from './escenario.ts';

type V = THREE.Vector3;
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), { clamp, lerp, smoothstep } = THREE.MathUtils;
/** Azar que sale siempre igual, para que el águila no cambie de una partida a otra. */
let semilla = 7;
const azar = (a = 0, b = 1) => { semilla = (semilla * 16807) % 2147483647; return a + ((b - a) * semilla) / 2147483647; };

// ---- Textura: cuatro plumas dibujadas barba a barba. El tono lo pone después el color de cada pluma ----

const PRIMARIA = 0, SECUNDARIA = 1, COBERTORA = 2, GOLA = 3;
/** Medio ancho de cada pluma según el largo recorrido, de 0 (cañón) a 1 (punta), en el lado estrecho y en el ancho. */
const SILUETA: ((k: number) => [number, number])[] = [
  (k) => { const f = Math.sqrt(Math.max(0, 1 - Math.max(0, (k - 0.72) / 0.28) ** 2)) * Math.min(1, 0.35 + k * 5); return [0.36 * f * (1 - 0.35 * smoothstep(k, 0.4, 0.6)), 0.92 * f * (1 - 0.3 * smoothstep(k, 0.45, 0.65))]; },
  (k) => { const f = Math.sqrt(Math.max(0, 1 - Math.max(0, (k - 0.78) / 0.22) ** 2)) * Math.min(1, 0.4 + k * 4); return [0.8 * f, 0.92 * f]; },
  (k) => { const f = Math.sqrt(Math.max(0, 1 - Math.max(0, (k - 0.55) / 0.45) ** 2)) * Math.min(1, 0.5 + k * 3); return [0.92 * f, 0.92 * f]; },
  (k) => { const f = Math.max(0, 1 - Math.max(0, (k - 0.25) / 0.75) ** 1.5) * Math.min(1, 0.5 + k * 3); return [0.8 * f, 0.8 * f]; },
];
const [COLOR, RECORTE] = (() => {
  const ancho = 160, alto = 512, [c, r] = [0, 1].map(() => { const x = document.createElement('canvas'); x.width = ancho * 4; x.height = alto; return x.getContext('2d')!; });
  SILUETA.forEach((silueta, tipo) => {
    const x0 = ancho * (tipo + 0.5), m = ancho * 0.46;
    c.save();
    c.beginPath(); c.rect(ancho * tipo, 0, ancho, alto); c.clip();
    c.fillStyle = '#b5b0aa'; c.fillRect(ancho * tipo, 0, ancho, alto);
    // Las barbas salen del cañón hacia la punta. Cada una lleva su tono, y las de vuelo, franjas borrosas.
    for (let y = -80; y < alto; y += 1.3) for (const s of [-1, 1]) {
      const k = y / alto, franja = tipo < 2 ? 0.2 * smoothstep(Math.sin(k * 34 + s * 0.5 + azar(-0.5, 0.5)), 0.1, 0.8) * (1 - smoothstep(k, 0.62, 0.8)) : 0, punta = tipo < 2 ? 0.3 * smoothstep(k, 0.6, 0.85) : -0.16 * smoothstep(k, 0.45, 0.85);
      const g = Math.round(255 * clamp(0.76 - franja - punta + azar(-0.1, 0.1), 0, 1));
      c.strokeStyle = `rgb(${g},${g},${Math.round(g * 0.97)})`; c.lineWidth = 1.8;
      c.beginPath(); c.moveTo(x0, y); c.quadraticCurveTo(x0 + s * m * 0.6, y + 34, x0 + s * m * 1.1, y + 78); c.stroke();
    }
    c.fillStyle = '#e6dccb'; c.beginPath(); c.moveTo(x0 - 3.5, 0); c.lineTo(x0 + 3.5, 0); c.lineTo(x0, alto * 0.95); c.fill();
    c.restore();
    // El borde lleva alguna barba suelta y alguna abierta, como las plumas usadas.
    r.fillStyle = '#fff'; r.beginPath();
    for (const s of [-1, 1]) for (let i = 0; i <= 90; i++) {
      const k = s < 0 ? i / 90 : 1 - i / 90, w = silueta(k)[s < 0 ? 0 : 1] * (1 - (azar() < 0.07 ? azar(0.1, 0.3) : azar(0, 0.03)));
      r.lineTo(x0 + s * w * m, 4 + k * (alto - 8));
    }
    r.fill();
  });
  return [c, r].map((x, i) => { const t = new THREE.CanvasTexture(x.canvas); if (!i) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; });
})();
const PLUMA = new THREE.MeshStandardMaterial({ map: COLOR, alphaMap: RECORTE, alphaTest: 0.4, alphaToCoverage: true, bumpMap: COLOR, bumpScale: 1.2, vertexColors: true, roughness: 0.86, side: THREE.DoubleSide });
const LISO = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.38 });

// ---- Piezas ----

const tono = (a: string, b = a, k = 0) => new THREE.Color(a).lerp(new THREE.Color(b), clamp(k, 0, 1));
const colorear = (g: THREE.BufferGeometry, color: (i: number) => THREE.Color) => g.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: g.getAttribute('position').count }, (_, i) => color(i).toArray()).flat(), 3));
/** Una pluma que nace en `p`, tumbada sobre una superficie de normal `n` y apuntando a `d`. `alza`: cuánto se levanta de ella. `comba`: cuánto se dobla hacia fuera la punta. */
function pluma(tipo: number, p: V, d: V, n: V, largo: number, ancho: number, tinte: THREE.Color, alza = 0.08, comba = 0, tramos = 2) {
  const g = new THREE.PlaneGeometry(1, 1, 2, tramos).rotateX(-Math.PI / 2).translate(0, 0, -0.5), q = g.getAttribute('position'), uv = g.getAttribute('uv'), claro = azar(0.82, 1.16);
  for (let i = 0; i < q.count; i++) {
    const x = q.getX(i) * 2, k = -q.getZ(i);
    uv.setXY(i, (tipo + 0.5 + x * 0.46) / 4, 1 - k);
    q.setXYZ(i, x * ancho * 0.54, ancho * 0.13 * (1 - x * x) + comba * k * k, -k * largo);
  }
  g.computeVertexNormals();
  // Más oscura donde la tapan las de delante.
  colorear(g, (i) => tinte.clone().multiplyScalar(claro * lerp(0.42, 1.08, smoothstep(-q.getZ(i) / largo, 0, 0.6))));
  const sale = d.clone().multiplyScalar(Math.cos(alza)).addScaledVector(n, Math.sin(alza)).normalize(), lado = n.clone().cross(sale.clone().negate()).normalize(), arriba = sale.clone().negate().cross(lado);
  g.applyMatrix4(new THREE.Matrix4().makeBasis(lado, arriba, sale.negate()).setPosition(p));
  // La luz ve sobre todo la forma del cuerpo y solo un poco cada pluma: así no parecen tejas.
  const luz = g.getAttribute('normal'), t = v(0, 0, 0);
  for (let i = 0; i < luz.count; i++) { t.fromBufferAttribute(luz, i).lerp(n, 0.6).normalize(); luz.setXYZ(i, t.x, t.y, t.z); }
  return g;
}
/** Tubo que pasa por unos puntos, con su grosor y su color en cada uno: pico, dedos y uñas. */
function tubo(puntos: [V, number, string][], achata = 1) {
  const curva = new THREE.CatmullRomCurve3(puntos.map(([p]) => p)), n = (puntos.length - 1) * 4, g = new THREE.TubeGeometry(curva, n, 1, 8), q = g.getAttribute('position'), t = v(0, 0, 0);
  const en = (i: number) => { const x = (Math.floor(i / 9) / n) * (puntos.length - 1), j = Math.min(puntos.length - 2, Math.floor(x)); return [j, x - j] as const; };
  for (let i = 0; i < q.count; i++) {
    const c = curva.getPoint(Math.floor(i / 9) / n), [j, k] = en(i), r = lerp(puntos[j][1], puntos[j + 1][1], k);
    t.fromBufferAttribute(q, i).sub(c).multiplyScalar(r); t.x *= achata; t.add(c);
    q.setXYZ(i, t.x, t.y, t.z);
  }
  g.computeVertexNormals();
  return colorear(g, (i) => { const [j, k] = en(i); return tono(puntos[j][2], puntos[j + 1][2], k).multiplyScalar(0.9 + 0.2 * Math.abs(Math.sin(i * 0.7))); });
}
/** Cuerpo de secciones ovaladas a lo largo de z. Cada sección: z, medio ancho, alto hacia arriba, alto hacia abajo y altura del centro. */
type Seccion = [number, number, number, number, number];
function forma(s: Seccion[]) {
  const curvas = [1, 2, 3, 4].map((c) => new THREE.SplineCurve(s.map((x) => new THREE.Vector2(x[0], x[c])))), z0 = s[0][0], z1 = s[s.length - 1][0];
  const punto = (z: number, a: number) => {
    const j = clamp(s.findIndex((x) => x[0] >= z), 1, s.length - 1), k = (j - 1 + (z - s[j - 1][0]) / (s[j][0] - s[j - 1][0])) / (s.length - 1), [w, u, d, c] = curvas.map((x) => x.getPoint(clamp(k, 0, 1)).y);
    return v(w * Math.sin(a), c + (Math.cos(a) > 0 ? u : d) * Math.cos(a), z);
  };
  const normal = (z: number, a: number) => punto(Math.min(z1, z + 0.01), a).sub(punto(Math.max(z0, z - 0.01), a)).cross(punto(z, a + 0.05).sub(punto(z, a - 0.05))).normalize().negate();
  return { punto, normal, z0, z1 };
}
/** Viste una forma con filas de plumas al tresbolillo que apuntan a -z, y la rellena por dentro. */
function vestir(f: ReturnType<typeof forma>, z0: number, z1: number, como: (z: number, a: number) => { sep: number; tipo: number; largo: number; ancho: number; tinte: THREE.Color; alza?: number }) {
  const gs: THREE.BufferGeometry[] = [];
  for (let z = z1, fila = 0; z > z0; z -= como(z, 0).sep, fila++) {
    const vuelta = Math.PI * (f.punto(z, 0).distanceTo(f.punto(z, Math.PI)) + 2 * f.punto(z, Math.PI / 2).x) / 2, n = Math.max(5, Math.round(vuelta / (como(z, 0).ancho * 0.56)));
    for (let i = 0; i < n; i++) {
      const a = ((i + (fila % 2) / 2) / n) * Math.PI * 2 + azar(-0.06, 0.06), { tipo, largo, ancho, tinte, alza = 0.1 } = como(z, a), p = f.punto(z, a), nor = f.normal(z, a);
      const d = f.punto(Math.max(f.z0, z - 0.02), a).sub(p).normalize();
      gs.push(pluma(tipo, p.addScaledVector(nor, -0.004), d, nor, largo * azar(0.9, 1.1), ancho, tinte, alza + azar(-0.02, 0.03)));
    }
  }
  return gs;
}
/** El relleno: tapa los huecos entre plumas. */
function relleno(f: ReturnType<typeof forma>, color: string) {
  const g = new THREE.PlaneGeometry(1, 1, 14, 22), q = g.getAttribute('position');
  for (let i = 0; i < q.count; i++) { const p = f.punto(lerp(f.z1, f.z0, 0.5 - q.getY(i)), -q.getX(i) * Math.PI * 2 + Math.PI); q.setXYZ(i, p.x * 0.96, p.y * 0.96, p.z); }
  g.computeVertexNormals();
  return colorear(g, () => tono(color));
}
const malla = (gs: THREE.BufferGeometry[], m: THREE.Material) => { const o = new THREE.Mesh(mergeGeometries(gs), m); o.castShadow = true; return o; };
const grupo = (p: V, ...hijos: THREE.Object3D[]) => { const g = new THREE.Group(); g.position.copy(p); if (hijos.length) g.add(...hijos); return g; };

// ---- El águila ----

const NEGRA = '#5c422f', PARDA = '#6a4a32', CANELA = '#855c3a', ORO = '#d19a55', GRIS = '#63534a', AMARILLO = '#d9a226', CUERNO = '#3c3d42', PUNTA = '#0f0f11';
export const aguila = new THREE.Group();
const CUERPO = forma([[-0.46, 0.03, 0.03, 0.03, 0.02], [-0.34, 0.08, 0.065, 0.07, 0.01], [-0.18, 0.13, 0.105, 0.125, 0], [0, 0.155, 0.12, 0.165, 0], [0.14, 0.145, 0.115, 0.17, 0.005], [0.27, 0.112, 0.095, 0.13, 0.025], [0.37, 0.08, 0.075, 0.09, 0.05], [0.45, 0.07, 0.066, 0.072, 0.07], [0.52, 0.064, 0.056, 0.062, 0.075], [0.58, 0.046, 0.038, 0.046, 0.068], [0.615, 0.024, 0.02, 0.026, 0.06]]);
const plumas = vestir(CUERPO, -0.42, 0.6, (z, a) => {
  const cabeza = smoothstep(z, 0.2, 0.4), cara = smoothstep(z, 0.5, 0.57), lomo = (1 + Math.cos(a)) / 2;
  return { sep: lerp(0.036, 0.017, cabeza), tipo: z > 0.18 ? GOLA : COBERTORA, largo: lerp(lerp(0.12, 0.1, cabeza), 0.035, cara), ancho: lerp(lerp(0.075, 0.034, cabeza), 0.018, cara), alza: lerp(0.1, 0.06, cabeza),
    tinte: tono(azar() < 0.25 ? PARDA : NEGRA, ORO, cabeza * (0.35 + 0.6 * lomo) * (1 - 0.55 * cara)) };
});
const cera = v(0, 0.066, 0.6), ojos = [-1, 1].flatMap((x) => {
  const ojo = new THREE.SphereGeometry(0.0135, 14, 10).translate(x * 0.0455, 0.083, 0.553), p = ojo.getAttribute('position');
  const mira = v(x * 0.88, 0.05, 0.47);
  return [colorear(ojo, (i) => { const k = v(p.getX(i) - x * 0.0455, p.getY(i) - 0.083, p.getZ(i) - 0.553).normalize().dot(mira); return tono(k > 0.86 ? '#050403' : k > 0.45 ? '#e08a1c' : '#120c08'); }),
    // La ceja, saliente y oscura, es lo que le da la mirada de rapaz.
    tubo([[v(x * 0.044, 0.096, 0.515), 0.003, NEGRA], [v(x * 0.046, 0.0975, 0.55), 0.007, PARDA], [v(x * 0.036, 0.088, 0.588), 0.003, NEGRA]])];
});
aguila.add(malla([relleno(CUERPO, '#1c120b'), ...ojos,
  tubo([[cera.clone().add(v(0, 0.004, -0.03)), 0.031, AMARILLO], [cera.clone().add(v(0, 0.007, 0.008)), 0.028, AMARILLO], [cera.clone().add(v(0, 0.003, 0.036)), 0.022, CUERNO], [cera.clone().add(v(0, -0.014, 0.058)), 0.013, PUNTA], [cera.clone().add(v(0, -0.043, 0.061)), 0.001, PUNTA]], 0.62),
  tubo([[cera.clone().add(v(0, -0.026, -0.03)), 0.016, AMARILLO], [cera.clone().add(v(0, -0.023, 0.012)), 0.013, CUERNO], [cera.clone().add(v(0, -0.021, 0.036)), 0.003, PUNTA]], 0.8),
  tubo([-1, 0, 1].map((x) => [v(x * 0.021, 0.047 - Math.abs(x) * 0.002, 0.632 - Math.abs(x) * 0.045), 0.0035, AMARILLO] as [V, number, string]))], LISO), malla(plumas, PLUMA));

const ARRIBA = v(0, 1, 0), ABAJO = v(0, -1, 0), rumbo = (g: number) => v(Math.sin(g), 0, -Math.cos(g));
const abanico = [-5, 5, -4, 4, -3, 3, -2, 2, -1, 1, 0].map((i) => pluma(SECUNDARIA, v(i * 0.007, -0.0035 * Math.abs(i), 0), rumbo(i * 0.085), ARRIBA, 0.42 - Math.abs(i) * 0.006, 0.105, tono(GRIS), 0, 0.01, 5));
const base = [1, -1].flatMap((s) => [-3, -2, -1, 0, 1, 2, 3].map((i) => pluma(COBERTORA, v(i * 0.012, s * 0.014, 0.02), rumbo(i * 0.1), s > 0 ? ARRIBA : ABAJO, 0.17, 0.08, tono(s > 0 ? PARDA : CANELA), 0.04)));
const cola = grupo(v(0, 0.02, -0.37), malla([...abanico, ...base], PLUMA));
aguila.add(cola);

/** Una fila de plumas del ala: `n` repartidas entre dos puntos del hueso, girando de un rumbo a otro. */
function fila(tipo: number, n: number, de: [number, number], a: [number, number], y: number, giro: [number, number], largo: (k: number) => number, ancho: number, tinte: string, alza = 0.03, comba = 0) {
  return Array.from({ length: n }, (_, i) => {
    const k = n > 1 ? i / (n - 1) : 0, vuelo = tipo < COBERTORA;
    return pluma(tipo, v(lerp(de[0], a[0], k), y + (vuelo ? i * 0.0022 : azar(0, 0.003)), lerp(de[1], a[1], k)), rumbo(lerp(giro[0], giro[1], k) + (vuelo ? 0 : azar(-0.09, 0.09))), y < 0 ? ABAJO : ARRIBA, largo(k), ancho, tono(tinte, azar() < 0.3 ? CANELA : tinte, 0.4), alza, comba, vuelo ? 6 : 2);
  });
}
/** Las cobertoras de un tramo de ala, por encima y por debajo: de las largas, que tapan el cañón de las de vuelo, a las menudas del borde. */
const cobertoras = (n: number, a: [number, number], giro: [number, number], largo: number) => [1, -1].flatMap((s) => [
  [0.0, 1, 0.012, 0.1, s > 0 ? NEGRA : GRIS], [0.022, 0.68, 0.018, 0.085, PARDA], [0.036, 0.5, 0.021, 0.07, s > 0 ? CANELA : PARDA], [0.05, 0.38, 0.019, 0.06, PARDA], [0.064, 0.28, 0.013, 0.05, NEGRA], [0.074, 0.24, 0.005, 0.045, PARDA],
].flatMap(([z, l, y, ancho, color], f) => fila(COBERTORA, n + f * 2, [0, z as number], [a[0], a[1] + (z as number)], (y as number) * s, giro, () => largo * (l as number), ancho as number, color as string, 0.05)));
/** El hueso y su carne, aplastados como el borde de un ala. */
const hueso = (a: [number, number], r: [number, number]) => { const g = tubo([[v(0, 0, 0.025), r[0], NEGRA], [v(a[0] / 2, 0, a[1] / 2 + 0.025), (r[0] + r[1]) / 2, NEGRA], [v(a[0], 0, a[1] + 0.025), r[1], NEGRA]]); return g.scale(1, 0.5, 1); };

/** Alas y patas de cada lado. El izquierdo es el derecho con la x del revés. */
const lados = [1, -1].map((s) => {
  const E: [number, number] = [0.25, -0.05], W: [number, number] = [0.34, 0.11], M: [number, number] = [0.22, -0.06];
  const PRIMARIAS = [0.45, 0.48, 0.53, 0.58, 0.63, 0.67, 0.68, 0.65, 0.57, 0.44];
  const mano = grupo(v(W[0], 0, W[1]), malla([hueso(M, [0.028, 0.016])], LISO), malla([
    ...fila(PRIMARIA, 10, [0, 0], M, 0, [0.1, 1.32], (k) => PRIMARIAS[Math.round(k * 9)], 0.1, GRIS, 0.02, 0.07),
    ...cobertoras(9, M, [0.12, 1.2], 0.2),
    ...fila(PRIMARIA, 3, [0.02, 0.05], [0.05, 0.045], 0.024, [1.0, 1.25], (k) => 0.17 - 0.03 * k, 0.05, NEGRA, 0.05), // el álula
  ], PLUMA));
  const codo = grupo(v(E[0], 0, E[1]), mano, malla([hueso(W, [0.032, 0.028])], LISO), malla([
    ...fila(SECUNDARIA, 12, [-0.02, -0.01], W, -0.002, [-0.04, 0.1], () => 0.41, 0.105, GRIS, 0.0, -0.025),
    ...cobertoras(12, W, [-0.04, 0.12], 0.21),
  ], PLUMA));
  const ala = grupo(v(0.085, 0.07, 0.15), codo, malla([hueso(E, [0.034, 0.032])], LISO), malla([
    ...fila(SECUNDARIA, 6, [0, -0.02], E, -0.004, [-0.1, -0.04], (k) => 0.33 + 0.07 * k, 0.11, PARDA, 0.0, -0.02),
    ...cobertoras(9, E, [-0.1, -0.04], 0.21),
  ], PLUMA));
  // El muslo va calzado de plumas hasta los dedos, como en el águila real.
  const MUSLO = forma([[-0.25, 0.018, 0.018, 0.018, 0], [-0.18, 0.024, 0.026, 0.026, 0], [-0.08, 0.045, 0.055, 0.055, 0], [0.02, 0.055, 0.07, 0.07, 0], [0.07, 0.03, 0.04, 0.04, 0]]);
  const dedo = (giro: number, largo: number) => [
    [[v(0, 0, 0), 0.0135, AMARILLO], [v(0, 0.012, largo * 0.45), 0.0125, AMARILLO], [v(0, 0, largo), 0.01, '#b98a22']],
    [[v(0, 0.002, largo * 0.94), 0.01, CUERNO], [v(0, 0.004, largo + 0.022), 0.0085, PUNTA], [v(0, -0.018, largo + 0.046), 0.005, PUNTA], [v(0, -0.046, largo + 0.046), 0.0008, PUNTA]],
  ].map((p) => tubo(p as [V, number, string][]).rotateX(0.35).rotateY(giro).translate(0, -0.25, 0));
  const pata = grupo(v(0.07, -0.07, -0.07), malla([relleno(MUSLO, NEGRA).rotateX(-Math.PI / 2), ...[[-0.55, 0.065], [0, 0.08], [0.55, 0.065], [Math.PI, 0.05]].flatMap(([g, l]) => dedo(g, l))], LISO),
    malla(vestir(MUSLO, -0.225, 0.06, (z) => ({ sep: 0.025, tipo: GOLA, largo: 0.075, ancho: 0.04, tinte: tono(CANELA, ORO, -z * 2) })).map((g) => g.rotateX(-Math.PI / 2)), PLUMA));
  const lado = grupo(v(0, 0, 0), ala, pata);
  lado.scale.x = s;
  aguila.add(lado);
  return { ala, codo, mano, pata };
});

/** Pone la postura. `fase`: por dónde va el aleteo, en radianes. `fuerza`: cuánto abarca, de 0 (planea) a 1. `alza`: alas levantadas, de 0 a 1. `plegada`: recogidas para el picado. `garras`: patas de recogidas (0) a echadas hacia delante (1). */
export function posarAguila(fase: number, fuerza: number, alza: number, plegada: number, garras: number) {
  const bate = Math.sin(fase) * fuerza, sube = Math.max(0, Math.cos(fase)) * fuerza; // al subir encoge el ala; al bajar la extiende
  const cierra = Math.max(plegada, 0.38 * sube);
  for (const { ala, codo, mano, pata } of lados) {
    ala.rotation.set(0.12 * Math.cos(fase) * fuerza, 0.55 * cierra, 0.1 + 0.6 * bate + 0.65 * alza);
    codo.rotation.set(0, -0.75 * cierra, 0.05 + 0.14 * bate - 0.12 * sube);
    mano.rotation.set(0, 1.35 * cierra, -0.04 - 0.35 * Math.cos(fase) * fuerza + 0.1 * alza); // la punta va siempre con retraso
    pata.rotation.x = 1.45 - 2.3 * garras;
  }
  cola.rotation.x = -0.45 * garras;
  cola.scale.x = 0.5 + 0.75 * garras;
}
aguila.visible = false;
scene.add(aguila);
