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
};

// El escenario, quieto: un río separa el territorio de cada bando, verde el del jugador y ocre el del rival.
const azar = (a, b) => a + Math.random() * (b - a);
{
  const SUELO = -14, TIERRAS = [{ lado: -1, suelo: '#6f9a58', monte: ['#4f7d4a', '#5f8c55'], casa: ['#b8b2a2', '#9aa3ad'] }, { lado: 1, suelo: '#c2a468', monte: ['#a87c4a', '#b98d58'], casa: ['#d8c090', '#a8583c'] }];
  scene.add(caja('#3f7fb0', [16, 1, 400], [0, SUELO - 0.8, -90]));
  for (const { lado, suelo, monte, casa } of TIERRAS) {
    scene.add(caja(suelo, [200, 1, 400], [lado * 106, SUELO - 0.5, -90]));
    // Montañas escalonadas a los lados y al fondo, y pueblos junto al río.
    for (let i = 0; i < 13; i++) {
      const x = lado * azar(26, 80), z = azar(-120, -25), alto = azar(4, 13), ancho = azar(9, 16);
      for (let k = 0; k < 3; k++) scene.add(caja(k === 2 && alto > 9 ? '#f2f4f8' : monte[i % 2], [ancho * (1 - k * 0.3), alto / 3, ancho * (1 - k * 0.3)], [x, SUELO + (alto * (k + 0.5)) / 3, z]));
    }
    for (let i = 0; i < 26; i++) { const alto = azar(0.7, 2.6), ancho = azar(1, 2.2); scene.add(caja(casa[i % 2], [ancho, alto, ancho], [lado * azar(10, 30), SUELO + alto / 2, azar(-70, 4)])); }
  }
  for (let i = 0; i < 12; i++) {
    const g = new THREE.Group();
    for (let k = 0; k < 5; k++) g.add(bola('#ffffff', azar(1.2, 2.6), [k * 1.9 - 4, azar(-0.4, 0.5), azar(-1, 1)]));
    g.scale.y = 0.6; g.position.set((i % 2 ? 1 : -1) * azar(6, 50), azar(5, 13), azar(-90, -14)); scene.add(g);
  }
}

// ---- Unidades ----
// Cada bando forma en cuña hacia el centro: el primero en punta, dos a los lados, uno al fondo y otro cerca, y el último detrás.
const CUNA = [[3.3, 0], [6.5, -2.4], [8.2, 1.8], [11.6, -0.6]], ANCHO_FICHA = 2.65;
const Y = (alt) => (alt - 1) * 3.25 + 0.6;
const sitio = (u, alt) => { const [x, z] = CUNA[u.puesto]; return v3(u.bando ? x : -x, Y(alt), z); };
let b, naves = [], objetivo = null, datos, ocupado = true, velocidad = 1, auto = false;
const indicador = caja('#ffd24a', [0.26, 0.26, 0.26], [0, 0, 0]); scene.add(indicador);

function crear() {
  for (const n of naves) { scene.remove(n.raiz); n.el.remove(); }
  naves = b.unidades.map((u) => {
    const raiz = new THREE.Group(), cuerpo = new THREE.Group();
    cuerpo.add(...FORMAS[u.id]()); raiz.add(cuerpo); raiz.scale.setScalar(u.id === 'lincoln' ? 0.8 : 0.92);
    // Encarados, con el morro apenas girado hacia la cámara para que se les vea la cara.
    raiz.rotation.y = u.bando ? Math.PI + 0.25 : -0.25;
    raiz.position.copy(sitio(u, u.alt)); scene.add(raiz);
    const el = document.createElement('button');
    el.className = 'ficha ' + (u.bando ? 'enemigo' : 'suyo'); el.title = u.montura;
    el.innerHTML = `<b><span>${u.nombre}</span><span class="mult" hidden></span></b><span class="barra prot"><i></i></span><span class="barra vida"><i></i></span><span class="barra turno"><i></i></span>`;
    el.onclick = () => elegir(u.n);
    $('capa').append(el);
    return { u, raiz, cuerpo, el, vida: u.vida, prot: u.prot, alt: u.alt, fase: Math.random() * 6, maniobra: false };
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
    n.cuerpo.rotation.z = (baja ? -0.45 : 0.55) * Math.sin(k * Math.PI);
    n.cuerpo.rotation.x = causa === 'barrena' ? k * Math.PI * 4 : 0;
    if (causa === 'barrena' && Math.random() < 0.3) chispas(n.raiz.position, '#4a4a52', 1, 0.6, 0.3);
  });
  n.cuerpo.rotation.set(0, 0, 0); n.maniobra = false;
}
/** Cae sobre el objetivo, golpea al llegar y sale por debajo hasta su altura nueva. */
async function picar(n, m, alt, golpear) {
  const ida = n.raiz.position.clone(), alto = ida.clone().add(v3(n.u.bando ? 0.8 : -0.8, 1.1, 0)), choque = m.raiz.position.clone().add(v3(n.u.bando ? 1.3 : -1.3, 0.55, 0.9)), vuelta = sitio(n.u, alt);
  n.maniobra = true;
  await durante(0.32, (k) => { n.raiz.position.lerpVectors(ida, alto, suave(k)); n.cuerpo.rotation.z = 0.5 * k; });
  const cae = Math.atan2(alto.y - choque.y, Math.abs(choque.x - alto.x));
  await durante(0.34, (k) => { n.raiz.position.lerpVectors(alto, choque, k * k); n.cuerpo.rotation.z = 0.5 + (-cae - 0.5) * Math.min(1, k * 2.5); });
  golpear();
  const medio = v3((choque.x + vuelta.x) / 2, Math.min(choque.y, vuelta.y) - 1.1, 2.6);
  const curva = new THREE.QuadraticBezierCurve3(choque, medio, vuelta);
  await durante(0.85, (k) => { curva.getPoint(suave(k), n.raiz.position); n.cuerpo.rotation.z = -cae * (1 - Math.min(1, k * 2)); n.cuerpo.rotation.x = Math.PI * 2 * suave(k); });
  n.cuerpo.rotation.set(0, 0, 0); n.maniobra = false; n.alt = alt;
}
async function caer(n) {
  chispas(n.raiz.position, '#ff8a2a', 18, 3.4, 0.28); n.maniobra = true;
  const de = n.raiz.position.clone();
  await durante(1, (k) => { n.raiz.position.set(de.x, de.y - 12 * k * k, de.z); n.cuerpo.rotation.set(k * 9, 0, -k); if (Math.random() < 0.4) chispas(n.raiz.position, '#33333a', 1, 0.5, 0.35); });
  n.raiz.visible = false; n.el.hidden = true;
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
    if (e.t === 'altura') espera.push(cambiarAltura(n, e.alt, e.causa));
    if (e.t === 'cae') espera.push(caer(n));
  }
  pintar();
  return Promise.all(espera);
}
const COLOR = { baron: '#ffe08a', odin: '#9ad0ff', lincoln: '#ffe08a', wukong: '#ffd040', thor: '#a0d8ff', rostam: '#ffb050', eisenhower: '#ffe08a', abderraman: '#c0ffd0' };
async function representar(x, accion, y, ev) {
  const n = naves[x.n], p = n.raiz.position, color = COLOR[x.id], mia = ev.find((e) => e.t === 'altura' && e.a === x.n && e.causa !== 'empuja');
  numero(p, accion === 'especial' ? x.especial.nombre : accion === 'basica' ? x.basica : accion === 'picado' ? 'Picado' : 'Remontar', '#fff', true);
  if (accion === 'picado') {
    let despues;
    await picar(n, naves[y], mia.alt, () => { despues = mostrar(ev.filter((e) => e !== mia)); });
    return despues;
  }
  if (apunta(x, accion)) {
    const meta = naves[y].raiz.position;
    for (let i = 0; i < 2; i++) { void proyectil(p.clone(), meta.clone(), color); await durante(0.09); }
    await proyectil(p.clone(), meta.clone(), color, 0.28, accion === 'especial' ? 0.3 : 0.14);
  } else if (x.especial.tipo === 'bombardeo' && accion === 'especial') {
    await Promise.all(ev.filter((e) => e.t === 'golpe').map((e) => proyectil(p.clone().add(v3(0, -0.4, 0)), naves[e.a].raiz.position.clone(), '#2a2c24', 0.55, 0.28)));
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
    n.el.classList.toggle('activa', u.n === b.activa); n.el.classList.toggle('blanco', toca && u.n === objetivo);
    n.el.classList.toggle('prohibida', toca && u.bando === 1 && !posibles.includes(u));
    const m = n.el.querySelector('.mult'), f = toca && u.bando === 1 ? factor(b, x, u) : 0;
    m.hidden = !f; if (f) { m.textContent = `×${f.toLocaleString('es', { maximumFractionDigits: 2 })}`; m.className = 'mult ' + (f > 1 ? 'mas' : f < 1 ? 'menos' : ''); }
    n.el.setAttribute('aria-label', `${u.nombre}, ${ALTURAS[n.alt]}, vida ${n.vida} de ${u.vidaMax}, protección ${n.prot}`);
  }
  const c = cielo(b.turno);
  $('cielo').className = c.activo ? 'activo' : '';
  $('cielo').innerHTML = `<b>${c.activo ? c.nombre : `${c.nombre} en ${c.faltan} turno${c.faltan > 1 ? 's' : ''}`}</b><small>${c.texto}${c.activo ? `. Quedan ${c.faltan}` : ''}</small>`;
  const orden = b.unidades.filter((u) => u.vida > 0 && u !== x).sort((p, q) => (100 - p.barra) / p.vel - (100 - q.barra) / q.vel).slice(0, 5);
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
$('ayuda').onclick = () => $('intro').showModal();
renderer.domElement.onclick = (e) => {
  const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2), camera);
  const n = naves.find((q) => q.raiz.visible && q.u.bando === 1 && r.intersectObject(q.raiz, true).length); if (n) elegir(n.u.n);
};

// ---- Partida ----
async function partida() {
  b = nueva(Math.floor(Math.random() * 2e9) + 1); datos = { basica: 0, picado: 0, especial: 0, remontar: 0, arriba: 0, golpes: 0, auto: 0, empieza: Date.now() };
  objetivo = null; ocupado = true; crear(); pintar();
  if ($('intro').open) await new Promise((r) => $('intro').addEventListener('close', r, { once: true }));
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
  await new Promise((r) => $('fin').addEventListener('close', r, { once: true }));
}

// ---- Encuadre y bucle ----
const niveles = ALTURAS.map((nombre) => { const el = document.createElement('div'); el.className = 'nivel'; el.innerHTML = `<span>${nombre}</span>`; $('capa').append(el); return el; });
function encuadrar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  // Caben las cuatro columnas de cada lado y, en alto, las tres alturas con sitio para los botones.
  const t = Math.tan((camera.fov * Math.PI) / 360), d = Math.max(8.2 / t, 13.2 / (t * camera.aspect));
  camera.position.set(0, 5.5, d); camera.lookAt(0, 0.05, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const paso = enPantalla(v3(ANCHO_FICHA, 0, 0))[0] - enPantalla(v3(0, 0, 0))[0];
  $('capa').style.setProperty('--ficha', `${paso - 4}px`);
  niveles.forEach((el, alt) => { el.style.top = `${enPantalla(v3(0, Y(alt) - 1.15, 0))[1]}px`; });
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
    if (!n.maniobra) { n.cuerpo.position.y = Math.sin(reloj * 1.7 + n.fase) * 0.09; n.cuerpo.rotation.z = Math.sin(reloj * 1.1 + n.fase) * 0.04; }
    for (const p of n.cuerpo.children) { const q = p.userData.que; if (q === 'helice') p.rotation.x += dt * 25; else if (q === 'alaA' || q === 'alaB') p.rotation.x = Math.sin(reloj * 6 + n.fase) * (q === 'alaA' ? -0.35 : 0.35); else if (q === 'pata') p.rotation.z = Math.sin(reloj * 9 + p.position.x * 5) * 0.5; }
    const [x, y] = enPantalla(v3(n.raiz.position.x, n.raiz.position.y + 1.35, n.raiz.position.z));
    n.el.style.transform = `translate(${x}px, ${y}px) translateY(-100%)`;
  }
  const a = b && naves[b.activa];
  indicador.visible = !!a && a.raiz.visible;
  if (indicador.visible) { indicador.position.copy(a.raiz.position).add(v3(0, -1.05, 0.6)); indicador.rotation.set(0.6, reloj * 3, 0.6); }
  renderer.render(scene, camera);
});
encuadrar();
$('intro').showModal();
for (;;) await partida();
