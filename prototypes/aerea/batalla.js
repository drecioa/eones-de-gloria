// Lo que se ve de la batalla aérea. Todo son esferas y prismas cuadrangulares, y ni la cámara ni el escenario se mueven.
import * as THREE from 'three';
import { ACCIONES, ALTURAS, K, actuar, apunta, cielo, decidir, estima, factor, ganador, impide, nueva, objetivos, siguiente } from './reglas.js';

const $ = (id) => document.getElementById(id);
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---- Escena ----
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.1, 260);
const AZUL = new THREE.Color('#7fb2dc'), GRIS = new THREE.Color('#4a5668'), DORADO = new THREE.Color('#e8b878');
scene.background = AZUL.clone(); scene.fog = new THREE.Fog(AZUL.clone(), 45, 170);
const sol = new THREE.DirectionalLight('#fff2d8', 2.6); sol.position.set(-6, 12, 9);
const ambiente = new THREE.HemisphereLight('#dcecff', '#6f7f5a', 1.7);
scene.add(sol, ambiente);

const CUBO = new THREE.BoxGeometry(1, 1, 1), ESFERA = new THREE.SphereGeometry(1, 20, 14);
const mat = (color, mas) => new THREE.MeshStandardMaterial({ color, roughness: 0.75, ...mas });
const pieza = (geo, color, t, p, giro = 0) => { const m = new THREE.Mesh(geo, mat(color)); m.scale.set(...t); m.position.set(...p); m.rotation.z = giro; return m; };
const caja = (color, t, p, giro) => pieza(CUBO, color, t, p, giro);
const bola = (color, r, p) => pieza(ESFERA, color, [r, r, r], p);
const jinete = (ropa, piel, x, y) => [caja(ropa, [0.34, 0.5, 0.34], [x, y + 0.25, 0]), bola(piel, 0.19, [x, y + 0.68, 0])];

// Todas las monturas miran hacia +x. `helice` y `ala` marcan las piezas que se mueven.
const marca = (m, que) => { m.userData.que = que; return m; };
const FORMAS = {
  baron: () => [caja('#b3202a', [1.9, 0.36, 0.36], [0, 0, 0]), ...[-0.3, 0.12, 0.54].map((y) => caja('#c8303a', [0.42, 0.06, 2.3], [0.35, y, 0])), caja('#8f1a22', [0.3, 0.5, 0.06], [-0.9, 0.25, 0]), caja('#c8303a', [0.3, 0.05, 0.9], [-0.9, 0.08, 0]), marca(caja('#5b3a20', [0.05, 1.2, 0.1], [1, 0, 0]), 'helice'), bola('#3a2a20', 0.17, [-0.15, 0.32, 0])],
  odin: () => [caja('#a9b4c4', [1.4, 0.5, 0.45], [0, 0, 0]), caja('#a9b4c4', [0.3, 0.7, 0.3], [0.75, 0.4, 0], -0.5), caja('#8d99ab', [0.5, 0.25, 0.25], [1.05, 0.68, 0]), ...[-0.55, -0.25, 0.25, 0.55].flatMap((x) => [0.17, -0.17].map((z) => marca(caja('#8d99ab', [0.13, 0.65, 0.13], [x, -0.5, z]), 'pata'))), ...jinete('#2f4a7a', '#e7c3a0', -0.1, 0.25), caja('#d9b24a', [1.7, 0.06, 0.06], [0.3, 0.6, 0.3], 0.15)],
  lincoln: () => [bola('#e8dcc0', 1.02, [0, 0.75, 0]), caja('#2f4a8a', [1.95, 0.16, 1.95], [0, 0.75, 0]), ...[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([x, z]) => caja('#5a4630', [0.04, 0.8, 0.04], [x * 0.3, -0.4, z * 0.3])), caja('#8a6238', [0.8, 0.45, 0.8], [0, -0.9, 0]), bola('#e7c3a0', 0.18, [0, -0.5, 0]), caja('#14161c', [0.3, 0.4, 0.3], [0, -0.2, 0])],
  wukong: () => [bola('#fff6e0', 0.5, [0, -0.2, 0]), bola('#fff0d0', 0.4, [0.55, -0.25, 0.1]), bola('#fff0d0', 0.42, [-0.55, -0.25, -0.1]), bola('#ffe9c0', 0.3, [-0.95, -0.2, 0]), ...jinete('#d8492a', '#c98a4a', 0, 0.2), caja('#f0c040', [1.8, 0.09, 0.09], [0.2, 0.6, 0.28], 0.4)],
  thor: () => [caja('#6a4a2a', [0.8, 0.45, 0.8], [-0.45, 0, 0]), bola('#d9b24a', 0.3, [-0.45, -0.2, 0.48]), bola('#d9b24a', 0.3, [-0.45, -0.2, -0.48]), ...[0.25, -0.25].flatMap((z) => [caja('#e8e0d0', [0.7, 0.34, 0.26], [0.7, 0, z]), bola('#e8e0d0', 0.18, [1.15, 0.2, z]), caja('#7a6a50', [0.06, 0.35, 0.06], [1.1, 0.45, z], 0.5)]), ...jinete('#8a2a2a', '#e7c3a0', -0.45, 0.2), caja('#aab4c0', [0.4, 0.25, 0.25], [-0.1, 0.95, 0.3])],
  rostam: () => [caja('#c86a2a', [1.2, 0.42, 0.42], [0, 0, 0]), bola('#e89a3a', 0.27, [0.8, 0.28, 0]), caja('#f0d060', [0.3, 0.1, 0.1], [1.1, 0.25, 0]), ...[1, -1].map((z) => marca(caja('#e0a030', [0.7, 0.07, 1.3], [0, 0.12, z * 0.8]), z > 0 ? 'alaA' : 'alaB')), ...['#2a8a7a', '#c03a5a', '#e0a030'].map((c, i) => caja(c, [1, 0.06, 0.16], [-1, 0, (i - 1) * 0.2])), ...jinete('#3a5a8a', '#d8a880', -0.1, 0.2)],
  eisenhower: () => [caja('#6a7248', [2.4, 0.42, 0.42], [0, 0, 0]), caja('#6a7248', [0.5, 0.09, 3.2], [0.25, 0.08, 0]), caja('#59613c', [0.35, 0.75, 0.07], [-1.05, 0.4, 0]), caja('#59613c', [0.35, 0.06, 1.2], [-1.05, 0.12, 0]), bola('#bcd8e8', 0.22, [1.2, 0, 0]), ...[-1.1, -0.55, 0.55, 1.1].flatMap((z) => [caja('#4a5030', [0.45, 0.2, 0.2], [0.5, 0.05, z]), marca(caja('#22241c', [0.04, 0.6, 0.07], [0.76, 0.05, z]), 'helice')])],
  abderraman: () => [...[1, -1].map((z) => caja('#f2ead2', [0.7, 0.06, 1.4], [0, 0.35, z * 0.72])), caja('#8a6238', [0.08, 0.1, 2.9], [0.36, 0.35, 0]), caja('#8a6238', [1.3, 0.07, 0.07], [-0.3, 0.3, 0]), caja('#2f7a52', [0.85, 0.28, 0.32], [-0.1, 0, 0]), bola('#d8a880', 0.18, [0.5, 0.08, 0]), caja('#f8f4e8', [0.26, 0.14, 0.3], [0.48, 0.25, 0])],
  // El zepelín, por partes: cada una se coloca con PARTES para que juntas formen la nave.
  globo: () => [pieza(ESFERA, '#b9b2a0', [5.1, 1.65, 1.65], [0, 0, 0]), ...[-3, -1.5, 0, 1.5, 3].map((x) => { const r = 1.18 * Math.sqrt(1 - (x / 5.1) ** 2); return caja('#8f8876', [0.12, 2 * r, 2 * r], [x, 0, 0]); }), ...[[0, 1.1, 0], [0, -1.1, 0], [0, 0, 1.1], [0, 0, -1.1]].map(([, y, z]) => caja('#3a3d44', [1.3, y ? 1.4 : 0.1, z ? 1.4 : 0.1], [-4.3, y, z])), caja('#f4f1e8', [1.5, 0.9, 0.06], [1.5, 0.35, 1.62]), caja('#17181c', [1.1, 0.16, 0.07], [1.5, 0.35, 1.65]), caja('#17181c', [0.16, 0.7, 0.07], [1.5, 0.35, 1.65])],
  proa: () => [caja('#4a4d55', [1.8, 0.65, 0.8], [0, 0, 0]), caja('#9ec4d8', [0.5, 0.3, 0.84], [0.62, 0.08, 0]), caja('#22242a', [0.7, 0.09, 0.09], [1.1, -0.2, 0.2]), caja('#22242a', [0.7, 0.09, 0.09], [1.1, -0.2, -0.2]), bola('#e7c3a0', 0.2, [0.1, 0.1, 0.55]), caja('#17181c', [0.34, 0.14, 0.34], [0.1, 0.3, 0.55]), caja('#d9b24a', [0.06, 0.24, 0.06], [0.1, 0.45, 0.55])],
  popa: () => [caja('#4a4d55', [1.7, 0.55, 0.8], [0, 0, 0]), ...[-0.5, 0, 0.5].map((x) => bola('#22242a', 0.2, [x, -0.36, 0.1]))],
  motor1: () => [caja('#5b5f68', [0.95, 0.45, 0.45], [0, 0, 0]), caja('#3a3d44', [0.1, 0.1, 0.9], [0, 0.1, -0.5]), marca(caja('#5b3a20', [0.06, 1.4, 0.13], [0.52, 0, 0]), 'helice')],
};
FORMAS.motor2 = FORMAS.motor1;

/** Cuánto gira la línea de batalla: los bandos se miran en diagonal, no de lado a lado. */
const OBLICUA = 0.5;
// El escenario, quieto: un río separa el territorio de cada bando, verde el del jugador y ocre el del rival.
const azar = (a, b) => a + Math.random() * (b - a);
{
  const SUELO = -14, TIERRAS = [{ lado: -1, suelo: '#6f9a58', monte: ['#4f7d4a', '#5f8c55'], casa: ['#b8b2a2', '#9aa3ad'] }, { lado: 1, suelo: '#c2a468', monte: ['#a87c4a', '#b98d58'], casa: ['#d8c090', '#a8583c'] }];
  const tierra = new THREE.Group(); tierra.rotation.y = OBLICUA; scene.add(tierra);
  // El suelo está muy por debajo: se adelanta para que el río se vea justo entre los dos bandos.
  tierra.position.set(Math.cos(OBLICUA) * 20, 0, -Math.sin(OBLICUA) * 20);
  tierra.add(caja('#3f7fb0', [16, 1, 400], [0, SUELO - 0.8, -90]));
  for (const { lado, suelo, monte, casa } of TIERRAS) {
    tierra.add(caja(suelo, [200, 1, 400], [lado * 106, SUELO - 0.5, -90]));
    // Montañas escalonadas a los lados y al fondo, y pueblos junto al río.
    for (let i = 0; i < 13; i++) {
      const x = lado * azar(26, 80), z = azar(-120, -25), alto = azar(4, 13), ancho = azar(9, 16);
      for (let k = 0; k < 3; k++) tierra.add(caja(k === 2 && alto > 9 ? '#f2f4f8' : monte[i % 2], [ancho * (1 - k * 0.3), alto / 3, ancho * (1 - k * 0.3)], [x, SUELO + (alto * (k + 0.5)) / 3, z]));
    }
    for (let i = 0; i < 26; i++) { const alto = azar(0.7, 2.6), ancho = azar(1, 2.2); tierra.add(caja(casa[i % 2], [ancho, alto, ancho], [lado * azar(10, 30), SUELO + alto / 2, azar(-70, 4)])); }
  }
  for (let i = 0; i < 12; i++) {
    const g = new THREE.Group();
    for (let k = 0; k < 5; k++) g.add(bola('#ffffff', azar(1.2, 2.6), [k * 1.9 - 4, azar(-0.4, 0.5), azar(-1, 1)]));
    g.scale.y = 0.6; g.position.set((i % 2 ? 1 : -1) * azar(6, 50), azar(1, 9), azar(-100, -35)); scene.add(g);
  }
}

// ---- Unidades ----
// La oblicua de las batallas de tierra: los nuestros cerca y a la izquierda, casi de espaldas; el rival, al fondo a la derecha.
// Sitios [x, z] buscados para que ni las etiquetas ni las naves se tapen a ninguna altura.
const SITIOS = [[[-6.1, 0.4], [-3.3, 5.4], [-9, -2.7], [-11.2, 4.2]], [[6.1, -1.5], [5.3, -8.1], [10, 2], [11.1, -5.6]]];
const PISO = 2.7, BASE = -PISO - 1.35, ANCHO_FICHA = 2.55;
const Y = (alt) => (alt - 1) * PISO - 0.2;
/** Rumbo de cada bando, a lo largo de la diagonal que los enfrenta. */
const RUMBO = [OBLICUA, Math.PI + OBLICUA], ARRIBA = v3(0, 1, 0);
// Las partes del zepelín, vistas desde su centro: `p` es [hacia el morro, arriba, hacia la cámara] y `ficha`, dónde va su etiqueta.
const CENTRO = v3(8, 1, -3.2), RUMBO_ZEPELIN = Math.PI + 0.22; // casi de costado, para que se distingan sus partes
const PARTES = { globo: { p: [0, 0, 0], ficha: 2.35 }, proa: { p: [2.1, -1.85, 0.5], ficha: -0.55 }, popa: { p: [-1.7, -1.8, 0.5], ficha: -0.6 }, motor1: { p: [2.6, -0.5, 1.9], ficha: 1.45 }, motor2: { p: [-2.4, -0.5, 1.9], ficha: 1.45 } };
function sitio(u, alt) {
  if (!u.parte) { const [x, z] = SITIOS[u.bando][u.puesto]; return v3(x, Y(alt), z); }
  const [x, y, z] = PARTES[u.id].p;
  // Baja menos que los demás en cada altura, porque es enorme y tiene que caber entero.
  return v3(x, y, -z).applyAxisAngle(ARRIBA, RUMBO_ZEPELIN).add(CENTRO).add(v3(0, (alt - 1) * 2, 0));
}

// ---- Alturas a la vista ----
// Con profundidad, la altura no se ve en la pantalla: la dice una plomada que baja de cada nave hasta una base común, con una muesca por altura.
const COLOR_BANDO = ['#3f8cff', '#ff5a4a'];
const luz = (color, opacity) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false });
function plomada(u) {
  const g = new THREE.Group(), de = (t, y, m) => { const c = new THREE.Mesh(CUBO, m); c.scale.set(...t); c.position.y = y; g.add(c); return c; };
  const base = u.parte ? [6, 0.05, 2.4] : [1.5, 0.05, 1.5];
  de(base, BASE, luz(COLOR_BANDO[u.bando], 0.4));
  const hilo = de([0.05, 1, 0.05], 0, luz('#ffffff', 0.75)), muescas = [0, 1, 2].map((alt) => de([0.55, 0.07, 0.55], Y(alt) - 1.05, luz(COLOR_BANDO[u.bando], 0.85)));
  g.rotation.y = RUMBO[u.bando]; scene.add(g);
  /** `y`: altura de la nave; `alt`: su piso. */
  return { g, pon(p, alt) { const alto = Math.max(0.01, p.y - 0.4 - BASE); g.position.set(p.x, 0, p.z); hilo.scale.y = alto; hilo.position.y = BASE + alto / 2; muescas.forEach((m, k) => { m.visible = k <= alt; }); } };
}
/** La losa roja que cubre la altura marcada, sobre los nuestros. */
const losa = new THREE.Mesh(CUBO, luz('#ff2a1a', 0.3)); losa.scale.set(12.5, PISO - 0.5, 12.5); losa.visible = false; scene.add(losa);
function marcar(alt) { losa.visible = alt !== null; if (alt !== null) losa.position.set(-7.3, Y(alt) + 0.15, 1.6); niveles.forEach((el, k) => el.classList.toggle('marcada', k === alt)); }
let b, naves = [], objetivo = null, datos, ocupado = true, velocidad = 1, auto = false;
const indicador = caja('#ffd24a', [0.26, 0.26, 0.26], [0, 0, 0]); scene.add(indicador);

function crear() {
  for (const n of naves) { scene.remove(n.raiz); n.el.remove(); if (n.plomada) scene.remove(n.plomada.g); }
  naves = b.unidades.map((u) => {
    const raiz = new THREE.Group(), cuerpo = new THREE.Group();
    cuerpo.add(...FORMAS[u.id]()); raiz.add(cuerpo); if (!u.parte) raiz.scale.setScalar(u.id === 'lincoln' ? 0.8 : 0.92);
    raiz.rotation.y = u.parte ? RUMBO_ZEPELIN : RUMBO[u.bando];
    raiz.position.copy(sitio(u, u.alt)); scene.add(raiz);
    const el = document.createElement('button');
    el.className = 'ficha ' + (u.bando ? 'enemigo' : 'suyo'); el.title = u.montura;
    el.innerHTML = `<b><span>${u.nombre}</span>${u.parte ? '' : '<span class="pisos"><u></u><u></u><u></u></span>'}<span class="mult" hidden></span></b><span class="barra prot" ${u.protMax ? '' : 'hidden'}><i></i></span><span class="barra vida"><i></i></span><span class="barra turno" ${u.parte?.startsWith('motor') ? 'hidden' : ''}><i></i></span>`;
    el.onclick = () => elegir(u.n);
    $('capa').append(el);
    return { u, raiz, cuerpo, el, vida: u.vida, prot: u.prot, alt: u.alt, fase: u.parte ? 0 : Math.random() * 6, ficha: PARTES[u.id]?.ficha ?? 1.35, maniobra: false, plomada: !u.parte || u.parte === 'globo' ? plomada(u) : null };
  });
}
function elegir(n) {
  const x = b.unidades[b.activa];
  if (ocupado || !objetivos(b, x).some((y) => y.n === n)) return;
  objetivo = n; pintar();
}

// ---- Tiempo ----
const tareas = new Set();
/** Llama a `f` con el avance, de 0 a 1, durante `s` segundos de batalla. */
const durante = (s, f = () => {}) => new Promise((fin) => { let t = 0; const tarea = (dt) => { t += dt; const k = Math.min(1, t / s); f(k); if (k === 1) { tareas.delete(tarea); fin(); } }; f(0); tareas.add(tarea); });
const suave = (k) => k * k * (3 - 2 * k);

// ---- Efectos ----
function chispas(p, color, n = 8, fuerza = 2.4, tam = 0.16) {
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(i % 2 ? CUBO : ESFERA, new THREE.MeshBasicMaterial({ color, transparent: true })), v = v3(azar(-1, 1), azar(-1, 1), azar(-1, 1)).normalize().multiplyScalar(azar(0.4, 1) * fuerza);
    scene.add(m);
    void durante(0.6, (k) => { m.position.copy(p).addScaledVector(v, k); m.scale.setScalar(tam * (1 - k * 0.8)); m.material.opacity = 1 - k; }).then(() => { scene.remove(m); m.material.dispose(); });
  }
}
async function proyectil(de, a, color, s = 0.28, tam = 0.14) {
  const m = new THREE.Mesh(ESFERA, new THREE.MeshBasicMaterial({ color })); m.scale.setScalar(tam); scene.add(m);
  await durante(s, (k) => m.position.lerpVectors(de, a, k));
  scene.remove(m); m.material.dispose();
}
const enPantalla = (p) => { const q = p.clone().project(camera); return [((q.x + 1) / 2) * innerWidth, ((1 - q.y) / 2) * innerHeight]; };
function numero(p, texto, color, chico) {
  const el = document.createElement('div'), [x, y] = enPantalla(p);
  el.className = 'num' + (chico ? ' texto' : ''); el.textContent = texto; el.style.cssText = `left:${x}px;top:${y + (chico ? 34 : -10)}px;color:${color}`;
  el.onanimationend = () => el.remove(); $('capa').append(el);
}

// ---- Movimientos ----
async function cambiarAltura(n, alt, causa) {
  const de = n.raiz.position.clone(), a = sitio(n.u, alt), baja = alt < n.alt;
  n.alt = alt; n.maniobra = true;
  if (causa === 'barrena') numero(de, '¡Barrena!', '#ffb08a', true);
  await durante(causa === 'barrena' ? 0.8 : 0.6, (k) => {
    n.raiz.position.lerpVectors(de, a, suave(k));
    if (!n.u.parte) n.cuerpo.rotation.z = (baja ? -0.45 : 0.55) * Math.sin(k * Math.PI);
    n.cuerpo.rotation.x = causa === 'barrena' ? k * Math.PI * 4 : 0;
    if (causa === 'barrena' && Math.random() < 0.3) chispas(n.raiz.position, '#4a4a52', 1, 0.6, 0.3);
  });
  n.cuerpo.rotation.set(0, 0, 0); n.maniobra = false;
}
/** Cae sobre el objetivo, golpea al llegar y sale por debajo hasta su altura nueva. */
async function picar(n, m, alt, golpear) {
  const ida = n.raiz.position.clone(), hacia = m.raiz.position.clone().sub(ida).setY(0).normalize(), vuelta = sitio(n.u, alt);
  const alto = ida.clone().addScaledVector(hacia, -0.8).add(v3(0, 1.1, 0)), choque = m.raiz.position.clone().addScaledVector(hacia, -1.4).add(v3(0, 0.55, 0.5));
  n.raiz.rotation.y = Math.atan2(-hacia.z, hacia.x);
  n.maniobra = true;
  await durante(0.32, (k) => { n.raiz.position.lerpVectors(ida, alto, suave(k)); n.cuerpo.rotation.z = 0.5 * k; });
  const cae = Math.atan2(alto.y - choque.y, Math.hypot(choque.x - alto.x, choque.z - alto.z));
  await durante(0.34, (k) => { n.raiz.position.lerpVectors(alto, choque, k * k); n.cuerpo.rotation.z = 0.5 + (-cae - 0.5) * Math.min(1, k * 2.5); });
  golpear();
  const medio = v3((choque.x + vuelta.x) / 2, Math.min(choque.y, vuelta.y) - 0.6, (choque.z + vuelta.z) / 2 + 3);
  const curva = new THREE.QuadraticBezierCurve3(choque, medio, vuelta);
  await durante(0.85, (k) => { curva.getPoint(suave(k), n.raiz.position); n.cuerpo.rotation.z = -cae * (1 - Math.min(1, k * 2)); n.cuerpo.rotation.x = Math.PI * 2 * suave(k); });
  n.cuerpo.rotation.set(0, 0, 0); n.maniobra = false; n.alt = alt; n.raiz.rotation.y = RUMBO[n.u.bando]; pintar();
}
async function caer(n) {
  const enorme = n.u.parte === 'globo';
  if (enorme) for (let i = 0; i < 12; i++) { chispas(n.raiz.position.clone().add(v3(azar(-4, 4), azar(-1, 1), 1.2)), i % 2 ? '#ff8a2a' : '#ffd070', 14, 4, 0.5); await durante(0.12); }
  chispas(n.raiz.position, '#ff8a2a', 18, 3.4, 0.28); n.maniobra = true;
  const de = n.raiz.position.clone();
  await durante(enorme ? 1.8 : 1, (k) => { n.raiz.position.set(de.x, de.y - 14 * k * k, de.z); n.cuerpo.rotation.set(enorme ? 0 : k * 9, 0, enorme ? k * 0.5 : -k); if (Math.random() < 0.4) chispas(n.raiz.position, '#33333a', 1, 0.5, 0.35); });
  n.raiz.visible = false; n.el.hidden = true; if (n.plomada) n.plomada.g.visible = false;
}

// ---- Sucesos de las reglas ----
/** Lo que dejan los sucesos: números, barras y caídas de altura. Los que salen a la vez se ven a la vez. */
function mostrar(ev) {
  const espera = [];
  for (const e of ev) {
    const n = naves[e.a], p = n.raiz.position;
    if (e.vida !== undefined) { n.vida = e.vida; n.prot = e.prot; }
    if (e.t === 'golpe') { numero(p, String(e.puntos), e.f > 1 ? '#8dff9a' : e.f < 1 ? '#ffb3a6' : '#fff'); chispas(p, '#ffd070', 9); }
    if (e.t === 'rayo') { const r = new THREE.Mesh(CUBO, new THREE.MeshBasicMaterial({ color: '#fffbd0' })); r.scale.set(0.14, 9, 0.14); r.position.copy(p).add(v3(0, 4.5, 0)); scene.add(r); espera.push(durante(0.3, (k) => { r.visible = Math.floor(k * 6) % 2 === 0; }).then(() => scene.remove(r))); numero(p, String(e.puntos), '#ffe95a'); chispas(p, '#fff6a0', 12, 3); }
    if (e.t === 'cura') { numero(p, `+${e.puntos}`, '#8dff9a'); chispas(p, '#8dff9a', 10, 1.6); }
    if (e.t === 'provoca') { numero(p, 'Provoca', '#ffe08a', true); chispas(p, '#d8b070', 8, 2); }
    if (e.t === 'aturde') numero(p, 'Pierde medidor', '#a8d0ff', true);
    if (e.t === 'altura') { espera.push(cambiarAltura(n, e.alt, e.causa)); if (n.u.parte === 'globo') numero(p, 'Pierde altura', '#8dff9a', true); }
    if (e.t === 'marca') { marcar(e.alt); if (e.alt === null && ev.some((x) => x.t === 'cae' && x.a === e.a)) numero(p, 'Bombardeo cancelado', '#8dff9a', true); }
    if (e.t === 'expuesto') { numero(p, '¡Globo al descubierto!', '#ffe08a', true); n.ardiendo = true; }
    if (e.t === 'cae') espera.push(caer(n));
  }
  pintar();
  return Promise.all(espera);
}
const COLOR = { baron: '#ffe08a', odin: '#9ad0ff', lincoln: '#ffe08a', wukong: '#ffd040', thor: '#a0d8ff', rostam: '#ffb050', eisenhower: '#ffe08a', abderraman: '#c0ffd0', proa: '#ffe08a', globo: '#ff8a2a' };
async function representar(x, accion, y, ev) {
  const n = naves[x.n], p = n.raiz.position, color = COLOR[x.id], mia = ev.find((e) => e.t === 'altura' && e.a === x.n && e.causa !== 'empuja');
  numero(p, { especial: x.especial?.nombre, basica: x.basica, picado: 'Picado', remontar: 'Remontar', apuntar: `Apunta a: ${ALTURAS[ev[0].alt]}`, bombas: '¡Bombas!', llamas: 'Hidrógeno en llamas' }[accion], '#fff', true);
  if (accion === 'picado') {
    let despues;
    await picar(n, naves[y], mia.alt, () => { despues = mostrar(ev.filter((e) => e !== mia)); });
    return despues;
  }
  if (apunta(x, accion)) {
    const meta = naves[y].raiz.position;
    for (let i = 0; i < 2; i++) { void proyectil(p.clone(), meta.clone(), color); await durante(0.09); }
    await proyectil(p.clone(), meta.clone(), color, 0.28, accion === 'especial' ? 0.3 : 0.14);
  } else if (accion === 'bombas' || accion === 'llamas' || (accion === 'especial' && ['bombardeo', 'cortina'].includes(x.especial.tipo))) {
    await Promise.all(ev.filter((e) => e.t === 'golpe').map((e) => proyectil(p.clone().add(v3(0, -0.4, 0)), naves[e.a].raiz.position.clone(), COLOR[x.id] && x.parte ? COLOR[x.id] : '#2a2c24', accion === 'bombas' ? 0.75 : 0.55, accion === 'bombas' ? 0.42 : 0.26)));
  } else if (accion === 'especial') chispas(p, color, 14, 3);
  await durante(0.08);
  return mostrar(ev);
}

// ---- Interfaz ----
const TEXTO = { picado: `Un ${K.picado * 100}% de daño. Bajas una altura`, remontar: 'Subes una altura y conservas medio turno' };
function pintar() {
  const x = b.unidades[b.activa], toca = !ocupado && x && x.bando === 0, posibles = toca ? objetivos(b, x) : [];
  if (toca && !posibles.some((y) => y.n === objetivo)) objetivo = decidir(b)[1] ?? posibles[0].n;
  for (const n of naves) {
    const u = n.u, [prot, vida, turno] = n.el.querySelectorAll('i');
    prot.style.width = `${(n.prot / u.protMax) * 100}%`; vida.style.width = `${(n.vida / u.vidaMax) * 100}%`; turno.style.width = `${Math.min(100, n.u.n === b.activa ? 100 : u.barra)}%`;
    n.el.querySelectorAll('u').forEach((el, k) => el.classList.toggle('si', 2 - k === n.alt));
    n.el.classList.toggle('en-peligro', u.bando === 0 && n.alt === b.marcada);
    n.el.classList.toggle('activa', u.n === b.activa); n.el.classList.toggle('blanco', toca && u.n === objetivo);
    n.el.classList.toggle('prohibida', toca && u.bando === 1 && !posibles.includes(u));
    const m = n.el.querySelector('.mult'), f = toca && u.bando === 1 ? factor(b, x, u) : 0;
    const cubierto = toca && u.parte === 'globo' && !posibles.includes(u);
    m.hidden = !f; if (cubierto) { m.textContent = 'Protegido'; m.className = 'mult'; } else if (f) { m.textContent = `×${f.toLocaleString('es', { maximumFractionDigits: 2 })}`; m.className = 'mult ' + (f > 1 ? 'mas' : f < 1 ? 'menos' : ''); }
    n.el.setAttribute('aria-label', `${u.nombre}, ${ALTURAS[n.alt]}, vida ${n.vida} de ${u.vidaMax}, protección ${n.prot}`);
  }
  const c = cielo(b.turno);
  $('cielo').className = c.activo ? 'activo' : '';
  $('cielo').innerHTML = `<b>${c.activo ? c.nombre : `${c.nombre} en ${c.faltan} turno${c.faltan > 1 ? 's' : ''}`}</b><small>${c.texto}${c.activo ? `. Quedan ${c.faltan}` : ''}</small>`;
  const orden = b.unidades.filter((u) => u.vida > 0 && u.vel && u !== x).sort((p, q) => (100 - p.barra) / p.vel - (100 - q.barra) / q.vel).slice(0, 5);
  $('orden').innerHTML = `<b>Siguen</b>${orden.map((u) => `<span class="${u.bando ? 'e' : ''}">${u.nombre}</span>`).join('')}`;
  $('acciones').classList.toggle('espera', !toca);
  if (!toca) return;
  $('acciones').innerHTML = ACCIONES.map((a) => {
    const no = impide(b, x, a), nombre = { basica: x.basica, picado: 'Picado', especial: x.especial.nombre, remontar: 'Remontar' }[a];
    const texto = { basica: 'Ataque básico', especial: x.especial.texto, ...TEXTO }[a];
    return `<button data-a="${a}" ${no ? 'disabled' : ''}><b>${nombre}</b><small>${texto}</small><em>${no || (apunta(x, a) ? `≈ ${estima(b, x, a, b.unidades[objetivo])} de daño` : '')}</em></button>`;
  }).join('');
}
let pulsada = null;
$('acciones').onclick = (e) => { const a = e.target.closest('button')?.dataset.a; if (a && pulsada) pulsada([a, apunta(b.unidades[b.activa], a) ? objetivo : null]); };
$('auto').onclick = () => { auto = !auto; $('auto').setAttribute('aria-pressed', auto); if (auto && pulsada) pulsada(decidir(b)); };
$('rapido').onclick = () => { velocidad = velocidad === 1 ? 2 : 1; $('rapido').setAttribute('aria-pressed', velocidad === 2); };
$('ayuda').onclick = () => $('ayudas').showModal();
renderer.domElement.onclick = (e) => {
  const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2), camera);
  const tocados = r.intersectObjects(naves.filter((q) => q.raiz.visible && q.u.bando === 1).map((q) => q.raiz), true);
  if (tocados.length) elegir(naves.find((q) => q.cuerpo === tocados[0].object.parent).u.n);
};

// ---- Partida ----
/** Qué batalla se elige al cerrar el aviso; con Escape, `otra`. */
const cierre = (id, otra) => new Promise((r) => { $(id).returnValue = ''; $(id).addEventListener('close', () => r($(id).returnValue || otra), { once: true }); });
async function partida(cual) {
  b = nueva(Math.floor(Math.random() * 2e9) + 1, cual); datos = { basica: 0, picado: 0, especial: 0, remontar: 0, arriba: 0, golpes: 0, auto: 0, empieza: Date.now() };
  objetivo = null; ocupado = true; marcar(null); crear(); pintar();
  while (ganador(b) === null) {
    await mostrar(siguiente(b));
    if (ganador(b) !== null) break;
    const x = b.unidades[b.activa], mio = x.bando === 0;
    let jugada;
    if (mio && !auto) {
      ocupado = false; pintar();
      jugada = await new Promise((r) => { pulsada = r; }); pulsada = null; ocupado = true;
    } else { await durante(0.35); jugada = decidir(b); }
    const ev = actuar(b, ...jugada);
    if (mio) { datos[jugada[0]]++; if (auto) datos.auto++; for (const e of ev) if (e.t === 'golpe') { datos.golpes++; if (e.f > 1) datos.arriba++; } }
    pintar();
    await representar(x, ...jugada, ev);
    await durante(0.25);
  }
  const gana = ganador(b) === 0, total = datos.basica + datos.picado + datos.especial + datos.remontar, s = Math.round((Date.now() - datos.empieza) / 1000);
  $('fin').querySelector('h1').textContent = gana ? 'Victoria' : 'Derrota';
  $('fin').querySelector('p').textContent = `${b.turno} turnos en ${Math.floor(s / 60)} min ${s % 60} s`;
  $('fin').querySelector('ul').innerHTML = [`De tus ${total} acciones: ${datos.basica} básicas, ${datos.picado} picados, ${datos.especial} especiales y ${datos.remontar} veces remontar`, `Golpes desde más altura: ${datos.arriba} de ${datos.golpes}`, ...(datos.auto ? [`Acciones en automático: ${datos.auto}`] : [])].map((t) => `<li>${t}</li>`).join('');
  $('fin').showModal();
  return cierre('fin', cual);
}

// ---- Encuadre y bucle ----
const niveles = ALTURAS.map((nombre) => { const el = document.createElement('div'); el.className = 'nivel'; el.innerHTML = `<span>${nombre}</span>`; $('capa').append(el); return el; });
function encuadrar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  // Alta y algo detrás de los nuestros, como en tierra. Se aleja hasta que caben los dos equipos.
  const t = Math.tan((camera.fov * Math.PI) / 360), d = Math.max(8.6 / t, 14.5 / (t * camera.aspect));
  camera.position.copy(v3(-2.8, 4.4, 12.6).setLength(d)); camera.lookAt(0, 0, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const paso = enPantalla(v3(ANCHO_FICHA, 0, 0))[0] - enPantalla(v3(0, 0, 0))[0];
  $('capa').style.setProperty('--ficha', `${paso - 4}px`);
  niveles.forEach((el, alt) => { el.style.top = `${enPantalla(v3(-11.2, Y(alt), 4.2))[1]}px`; });
}
addEventListener('resize', encuadrar);
let antes = performance.now(), reloj = 0;
const fondo = new THREE.Color();
renderer.setAnimationLoop((ahora) => {
  const dt = Math.min(0.05, (ahora - antes) / 1000); antes = ahora; reloj += dt;
  for (const t of [...tareas]) t(dt * velocidad);
  const c = b ? cielo(b.turno) : null;
  fondo.copy(!c?.activo || c.id === 'termica' ? AZUL : c.id === 'tormenta' ? GRIS : DORADO);
  scene.background.lerp(fondo, dt * 2); scene.fog.color.copy(scene.background);
  sol.intensity += ((c?.activo && c.id === 'tormenta' ? 1.1 : 2.6) - sol.intensity) * dt * 2;
  for (const n of naves) {
    if (!n.maniobra) { n.cuerpo.position.y = Math.sin(reloj * 1.7 + n.fase) * 0.09; if (!n.u.parte) n.cuerpo.rotation.z = Math.sin(reloj * 1.1 + n.fase) * 0.04; }
    for (const p of n.cuerpo.children) { const q = p.userData.que; if (q === 'helice') p.rotation.x += dt * 25; else if (q === 'alaA' || q === 'alaB') p.rotation.x = Math.sin(reloj * 6 + n.fase) * (q === 'alaA' ? -0.35 : 0.35); else if (q === 'pata') p.rotation.z = Math.sin(reloj * 9 + p.position.x * 5) * 0.5; }
    n.plomada?.pon(n.raiz.position, n.maniobra ? Math.min(2, Math.floor((n.raiz.position.y - Y(0)) / PISO + 0.1)) : n.alt);
    const [x, y] = enPantalla(v3(n.raiz.position.x, n.raiz.position.y + n.ficha, n.raiz.position.z));
    n.el.style.transform = `translate(${x}px, ${y}px) translateY(${n.ficha < 0 ? 0 : -100}%)`;
    if (n.ardiendo && n.vida && Math.random() < dt * 9) chispas(n.raiz.position.clone().add(v3(azar(-4, 4), azar(0, 1.4), 1)), '#ff8a2a', 2, 1.6, 0.4);
  }
  const a = b && naves[b.activa];
  indicador.visible = !!a && a.raiz.visible;
  if (indicador.visible) { indicador.position.copy(a.raiz.position).add(v3(0, -1.05, 0.6)); indicador.rotation.set(0.6, reloj * 3, 0.6); }
  renderer.render(scene, camera);
});
encuadrar();
b = nueva(1, 'zepelin'); b.activa = null; crear();
let sigue = cierre('intro', 'escuadra'); $('intro').showModal();
for (;;) sigue = partida(await sigue);
