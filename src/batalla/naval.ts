// Lo que se ve en cada acción de una batalla naval. Como en poderes.ts: las reglas la resuelven y aquí se reparten sus sucesos.
import * as THREE from 'three';
import { separar, type Evento, type Unidad } from '../reglas/combate.ts';
import { sonar } from '../sonido.ts';
import { alAire, atardecer, bala, columna, enSuelo, flecha, fogonazo, haz, orbe, polvo, soltar, subir, v3 } from './efectos.ts';
import { scene } from './escenario.ts';
import { manchar } from './mar.ts';
import { astillas, cañonazo, surtidor, type Nave } from './nave.ts';
import { adelantar, anunciar, aplicar, avisarTurnos, campo, COLOR, hasta, porObjetivo, responde, sincronizar } from './poderes.ts';
import { cadaCuadro, durante, espera, mundo } from './tiempo.ts';

type V = THREE.Vector3;
Object.assign(COLOR, {
  galicia: '#ffc85a', juncorojo: '#ff5a3a', trirreme: '#c08aff', venganza: '#ff7a3a', goldenhind: '#ffd24a', clewbay: '#6ae08a', drakkar: '#ff8a4a', naglfar: '#5dff7a', argo: '#ffd06a', dromon: '#7dff4a', barcasolar: '#ffe07a', shtandart: '#ffe06a',
});
const de = (n: number) => campo.luchadores[n] as Nave, naves = () => campo.luchadores as Nave[];
const color = (l: Nave) => COLOR[l.u.heroe.id];
const azar = (a: number, b: number) => a + Math.random() * (b - a);
const enLinea = (bando: number) => naves().filter((x) => x.u.bando === bando && !x.caido && !x.u.puesto);
/** Un punto del casco, cada vez distinto, para que no den todas las balas en el mismo sitio. */
const blanco = (a: Nave) => a.punto(azar(-1.1, 1.1), azar(0.25, 0.6), 0.2);
/** Una bala que da en el casco: llamarada, astillas y humo. */
function estalla(b: V, k = 1) {
  astillas(b, 9);
  soltar(b, { color: '#ff8a2a', n: 9, fuerza: 2.4, vida: 0.35, tam: 0.24 * k, hasta: 0.04 });
  soltar(b, { color: '#3a3430', n: 3, fuerza: 0.7, sube: 0.7, vida: 1.2, tam: 0.2, hasta: 0.7 * k, alfa: 0.4, humo: true });
}
type Accion = (l: Nave, a: Nave, evs: Evento[]) => Promise<void>;

// ---- Maniobras ----

/** Vira para enseñar los cañones y dispara `n`. Alguna bala se va al agua. Vuelve cuando llega la primera. */
async function andanada(l: Nave, a: Nave, n: number, dura: number, evs: Evento[] = [], humo?: string) {
  await l.virar(l.costado(a.raiz.position), 0.75);
  let llega: () => void;
  const primera = new Promise<void>((r) => { llega = r; });
  let i = 0;
  const fuego = l.andanada(a.raiz.position, n, dura, (boca) => {
    const k = i++, falla = k % 4 === 3, b = falla ? a.raiz.position.clone().add(v3(azar(-2, 2), 0, azar(0.7, 1.6))) : blanco(a);
    if (k === 0) adelantar(evs);
    void bala(boca, b, 19, 0.45, humo).then(() => {
      llega();
      if (falla) surtidor(b, 1.1); else if (k) estalla(b);
    });
  });
  await primera;
  return fuego;
}
/** Navega hasta el costado del rival y lo embiste con la proa. */
async function embestir(l: Nave, a: Nave, evs: Evento[], rapidez = 6, k = 1) {
  const de_ = l.raiz.position, hacia = a.raiz.position.clone().sub(de_).setY(0).normalize(), meta = a.raiz.position.clone().addScaledVector(hacia, -(l.eslora + 0.55));
  l.boga = 1.8;
  // Un poco hacia atrás antes de lanzarse, para que se vea venir.
  await l.navegar(de_.clone().addScaledVector(hacia, -0.35), l.rumboA(a.raiz.position), 1.6);
  adelantar(evs);
  await l.navegar(meta, Math.atan2(-hacia.z, hacia.x), rapidez, true);
  const p = l.proa();
  void alAire('DESTELLO', p, color(l), 0.5, 2.4 * k, 0.22);
  void enSuelo('ONDA', p, '#fff1dc', 0.6, 5 * k, 0.6, 0, 0.6);
  astillas(p, Math.round(26 * k), 1.2);
  for (const d of [-0.6, 0, 0.6]) surtidor(v3(p.x + d, 0, p.z + 0.5), 0.9 * k);
  l.sacudir(0, 1.6 * k);
  a.sacudir((l.u.bando ? -1 : 1) * 1.6 * k, 0.4);
  const empuje = a.raiz.position.clone();
  void durante(0.9, (x) => { a.raiz.position.copy(empuje).addScaledVector(hacia, 0.55 * k * Math.sin(x * Math.PI)); });
}
/** Enseña los sucesos barco a barco; `luz` se ve antes que lo suyo. */
async function repartir(l: Nave, evs: Evento[], luz: (x: Nave) => unknown = () => {}) {
  const vistos = new Set<Nave>();
  for (const g of porObjetivo(evs)) {
    const x = de((g[0] as { a: number }).a);
    if (!vistos.has(x) && g[0].tipo !== 'derrota') await luz(x);
    vistos.add(x);
    await aplicar(g, l);
    if (g[0].tipo === 'golpe') await espera(0.2); // no más de tres fogonazos por segundo, por la fotosensibilidad
  }
}
/** Cohete de señales: sube desde el palo y estalla en estrellas. */
async function cohete(l: Nave, c: string, x = 0) {
  const a = l.tope(), b = a.clone().add(v3(x, azar(1.6, 2.2), 0));
  await orbe(a, b, c, 0.4, 6);
  void alAire('DESTELLO', b, c, 0.4, 2, 0.3);
  soltar(b, { color: c, n: 34, fuerza: 2.6, vida: 1.1, tam: 0.14, peso: 1.4, freno: 1.6 });
}
/** Llamas y humo que recorren el camino entre dos puntos, como un sifón. */
function llamarada(a: () => V, b: () => V, dura: number, c1: string, c2: string) {
  const fin = mundo.t + dura;
  return cadaCuadro(() => {
    const p = a(), d = b().sub(p), largo = d.length();
    d.normalize();
    soltar(p, { color: c1, n: 3, fuerza: largo * 1.35, hacia: d, vida: 0.7, tam: 0.12, hasta: 0.55, alfa: 0.4, freno: 0.9, radio: 0.05 });
    soltar(p, { color: c2, n: 2, fuerza: largo * 1.3, hacia: d, vida: 0.65, tam: 0.1, hasta: 0.4, alfa: 0.5, freno: 0.9, radio: 0.05 });
    if (Math.random() < 0.4) soltar(p.addScaledVector(d, largo * Math.random()), { color: '#2c2a26', n: 1, fuerza: 0.4, sube: 1.2, vida: 1.4, tam: 0.4, hasta: 1.4, alfa: 0.35, humo: true, radio: 0.3 });
    return mundo.t > fin;
  });
}
/** Fuego que arde sobre el agua alrededor de un barco. */
function arder(x: Nave, c: string, dura: number) {
  const fin = mundo.t + dura;
  return cadaCuadro(() => {
    const a = azar(0, 6.283), p = x.raiz.position;
    soltar(v3(p.x + Math.cos(a) * 1.9, 0.15, p.z + Math.sin(a) * 1), { color: c, n: 2, fuerza: 0.2, sube: 1.3, vida: 0.7, tam: 0.38, hasta: 0.05, radio: 0.2 });
    return mundo.t > fin;
  });
}
/** Niebla que se arrastra por el agua. */
function niebla(p: V, c: string, n: number, radio: number) {
  soltar(v3(p.x, 0.45, p.z), { color: c, n, fuerza: 0.9, vida: 3, tam: 1, hasta: 2.8, alfa: 0.3, humo: true, freno: 0.6, radio });
}
/** Hacha que vuela dando vueltas. */
const HACHA = new THREE.Group();
{
  const hierro = new THREE.MeshStandardMaterial({ color: '#c3c8d0', metalness: 0.9, roughness: 0.3 }), madera = new THREE.MeshStandardMaterial({ color: '#6b4526' });
  HACHA.add(new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.024, 0.42, 6), madera), new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.05, 0.03, 12, 1, false, 0, 1.7).rotateX(Math.PI / 2).translate(0.02, 0.15, 0), hierro));
}
async function hacha(a: V, b: V) {
  const h = HACHA.clone();
  h.position.copy(a);
  scene.add(h);
  await durante(a.distanceTo(b) / 9, (k) => { h.position.lerpVectors(a, b, k).y += 0.9 * 4 * k * (1 - k) * 0.5; h.rotation.z = -k * 16 * Math.sign(b.x - a.x); });
  scene.remove(h);
  astillas(b, 6);
}

// ---- Ataques básicos ----

const cañonea = (n: number, dura: number): Accion => async (l, a, evs) => {
  const fuego = andanada(l, a, n, dura, evs);
  await espera(0.75 + a.raiz.position.distanceTo(l.raiz.position) / 19);
  await aplicar(evs, l);
  await fuego;
  await espera(0.35);
};
const BASICOS: Record<string, Accion> = {
  galicia: cañonea(7, 0.9), venganza: cañonea(6, 0.7), goldenhind: cañonea(4, 0.8), shtandart: cañonea(6, 0.55),
  // Lanzas de fuego: cohetes de pólvora desde la borda.
  async juncorojo(l, a, evs) {
    const t = mundo.t;
    for (let i = 0; i < 5; i++) { void espera(i * 0.12).then(() => { const s = l.punto(0.9 - i * 0.4, 0.9, 0); cañonazo(s, v3(0, 0.6, 0), 0.6); return orbe(s, blanco(a), '#ff8a3a', 0.34, 15, 0.12); }); }
    await hasta(t, l.raiz.position.distanceTo(a.raiz.position) / 15 + 0.05, evs);
    await aplicar(evs, l);
    await hasta(t, 1.5);
  },
  // Jabalinas de los hoplitas de cubierta.
  async trirreme(l, a, evs) {
    const t = mundo.t;
    for (let i = 0; i < 9; i++) void espera(i * 0.06).then(() => flecha(l.punto(azar(-1, 1.3), 0.95, azar(-0.2, 0.2)), blanco(a), 15, 0.8));
    await hasta(t, l.raiz.position.distanceTo(a.raiz.position) / 15 + 0.08, evs);
    await aplicar(evs, l);
    await hasta(t, 1.4);
  },
  // Abordaje: se arrima, engancha con garfios y saltan las espadas.
  async clewbay(l, a, evs) {
    const lado = a.raiz.position.clone().add(v3(l.u.bando ? 2.5 : -2.5, 0, 0.75));
    l.boga = 1.5;
    await l.navegar(lado, l.rumboA(a.raiz.position) , 6.2);
    for (const x of [0.9, 0.3]) void haz(() => l.punto(x, 0.7, 0), () => a.punto(azar(-0.1, 0.1) + x, 0.6, 0), '#c9b08a', 0.05, 0.03, 0.9);
    const t = mundo.t;
    for (let i = 0; i < 6; i++) void espera(0.1 + i * 0.09).then(() => soltar(a.cubierta(), { color: '#fff0c8', n: 5, fuerza: 1.8, vida: 0.25, tam: 0.08 }));
    await hasta(t, 0.4, evs);
    await aplicar(evs, l);
    await hasta(t, 0.8);
  },
  async argo(l, a, evs) { await embestir(l, a, evs, 6.4, 0.9); await aplicar(evs, l); await espera(0.3); },
  // Hachas: se acerca y las arroja la tripulación entera.
  async drakkar(l, a, evs) {
    const hacia = l.raiz.position.clone().sub(a.raiz.position).setLength(4.6);
    l.boga = 1.6;
    await l.navegar(a.raiz.position.clone().add(hacia), l.rumboA(a.raiz.position), 6.4);
    const t = mundo.t;
    for (let i = 0; i < 6; i++) void espera(i * 0.08).then(() => hacha(l.punto(azar(0, 1.3), 0.8, azar(-0.2, 0.2)), blanco(a)));
    await hasta(t, 0.45, evs);
    await aplicar(evs, l);
    await hasta(t, 1);
  },
  // Garfios de hueso con cadenas de luz verde, que tiran del casco.
  async naglfar(l, a, evs) {
    const t = mundo.t;
    for (const x of [1.2, 0.5, -0.2]) void haz(() => l.punto(x, 0.9, 0), () => a.punto(x * 0.7, 0.6, 0.1), '#5dff7a', 0.13, 0.12, 0.9);
    await hasta(t, 0.3, evs);
    void alAire('HALO', a.pecho(), '#5dff7a', 0.6, 2.6, 0.5, 0.7);
    a.sacudir(l.u.bando ? -1.3 : 1.3);
    await aplicar(evs, l);
    await hasta(t, 1.1);
  },
  // Ballesta de torno: un solo dardo enorme, que se queda clavado.
  async dromon(l, a, evs) {
    const s = l.punto(-0.3, 1.2, 0), b = blanco(a);
    l.sacudir(0, 0.6);
    soltar(s, { color: '#d8c8a8', n: 8, fuerza: 1, vida: 0.5, tam: 0.12, hasta: 0.3, alfa: 0.4, humo: true });
    adelantar(evs);
    for (const y of [-0.03, 0, 0.03]) void flecha(s.clone().add(v3(0, y, 0)), b.clone().add(v3(0, y, 0)), 24, 1.4);
    await espera(s.distanceTo(b) / 24);
    astillas(b, 14);
    await aplicar(evs, l);
    await espera(0.6);
  },
  async barcasolar(l, a, evs) {
    const t = mundo.t, sol = () => l.punto(...l.datos.faroles[0] as [number, number, number]);
    void alAire('DESTELLO', sol(), '#ffe07a', 0.4, 2.2, 0.5);
    await hasta(t, 0.3, evs);
    void haz(sol, () => a.pecho(0.6), '#ffd24a', 0.5, 0, 0.6);
    soltar(a.pecho(0.6), { color: '#ffd24a', n: 22, fuerza: 2.6, vida: 0.5, tam: 0.16 });
    await aplicar(evs, l);
    await hasta(t, 1.1);
  },
};

// ---- Habilidades y definitivas ----

/** Izar señales: gallardetes de luz que suben por el palo y una onda que llega a la flota. */
const señal = (c: string, luz: (x: Nave) => void, antes?: (l: Nave) => void): Accion => async (l, _a, evs) => {
  const t = mundo.t;
  void cohete(l, c, l.u.bando ? -0.5 : 0.5);
  antes?.(l);
  await hasta(t, 0.7, evs);
  void enSuelo('ONDA', l.raiz.position, c, 1, 14, 1.1, 0, 0.8);
  avisarTurnos();
  await repartir(l, evs, (x) => { if (x.u.bando === l.u.bando) luz(x); else void alAire('ONDA', x.pecho(), c, 3, 0.8, 0.5); });
  await hasta(t, 1.7);
};
const PODERES: Record<string, Accion> = {
  // Cerrar la bocana: una cadena de lado a lado delante de la flota, y cada barco tras su muro.
  galicia: async (l, _a, evs) => {
    const t = mundo.t, x = l.u.bando ? 1.2 : -1.2;
    void cohete(l, '#ffe08a');
    await hasta(t, 0.45);
    void haz(() => v3(x, 0.55, 5.5), () => v3(x, 0.55, -6.5), '#ffcf6a', 0.34, 0.06, 1.7);
    for (let z = -6; z <= 5; z += 1.4) surtidor(v3(x, 0, z), 0.8);
    await hasta(t, 0.8, evs);
    await repartir(l, evs, (n) => { void enSuelo('ONDA', n.raiz.position, '#ffe08a', 4.6, 2.4, 0.6); });
    await hasta(t, 2.1);
  },
  // Andanada de Cartagena: las dos baterías a la vez, y un rosario de impactos en toda la línea rival.
  galicia1: async (l, a, evs) => {
    const t = mundo.t;
    void atardecer(3.2, 0.8);
    void cohete(l, '#ffd24a', -0.6);
    void cohete(l, '#ff5a3a', 0.6);
    const fuego = andanada(l, a, 16, 1.9, evs);
    const rivales = enLinea(1 - l.u.bando);
    for (let i = 0; i < 12; i++) void espera(1.1 + i * 0.13).then(() => { const x = rivales[i % rivales.length], b = blanco(x); return bala(l.punto(azar(-1, 1), 0.6, 0.3), b, 20, 1.2).then(() => (i % 3 ? estalla(b, 1.5) : surtidor(b.add(v3(azar(-1, 1), 0, 0.9)), 1.6))); });
    await fuego;
    void enSuelo('ONDA', v3(l.u.bando ? -3.5 : 3.5, 0, 0), '#ffb45a', 2, 15, 0.8, 0, 0.7);
    await repartir(l, evs, (x) => { soltar(x.pecho(), { color: '#ff9a3a', n: 24, fuerza: 3, vida: 0.5, tam: 0.3, hasta: 0.05 }); });
    await hasta(t, 4);
  },
  juncorojo: señal('#ff4a3a', (x) => { subir(x.raiz.position, '#ff5a2a', 40, 1.5, 1.2, 0.16); }, (l) => { for (const i of [-1, 1]) void espera(0.25).then(() => cohete(l, '#ffd24a', i)); }),
  // Abordaje general: cae una lluvia de cohetes y los sampanes asaltan toda la línea.
  juncorojo1: async (l, _a, evs) => {
    const t = mundo.t, rivales = enLinea(1 - l.u.bando);
    void atardecer(2.8, 0.8);
    for (const i of [-1.2, 0, 1.2]) void cohete(l, i ? '#ff4a3a' : '#ffd24a', i);
    for (let i = 0; i < 24; i++) void espera(0.5 + i * 0.06).then(() => { const x = rivales[i % rivales.length], b = blanco(x); return orbe(b.clone().add(v3(l.u.bando ? 5 : -5, 6, -1)), b, i % 2 ? '#ff6a2a' : '#ffc24a', 0.3, 13, 0.1).then(() => soltar(b, { color: '#ff8a3a', n: 9, fuerza: 2.4, vida: 0.4, tam: 0.18 })); });
    await hasta(t, 1.3, evs);
    await repartir(l, evs, (x) => { if (x.u.bando === l.u.bando) subir(x.raiz.position, '#7dff9a', 26, 1.5, 1.1, 0.14); else for (const d of [-0.6, 0.6]) void haz(() => x.punto(d, 0.2, 1.4), () => x.punto(d, 0.8, 0), '#d8b890', 0.05, 0.02, 0.7); });
    await hasta(t, 3);
  },
  // Falsa bandera: se envuelve en bruma morada, cambia de colores y dispara cuando nadie lo espera.
  trirreme: async (l, a, evs) => {
    const t = mundo.t;
    niebla(l.raiz.position, '#8a5ab8', 16, 1.6);
    void alAire('RUNAS', l.tope().add(v3(0, -0.8, 0)), '#c08aff', 0.6, 2.4, 0.9, 0.7);
    await hasta(t, 0.8);
    niebla(a.raiz.position, '#8a5ab8', 10, 1.4);
    for (let i = 0; i < 12; i++) void espera(i * 0.04).then(() => flecha(a.pecho().add(v3(azar(-2.4, 2.4), azar(3, 5), azar(-1, 1))), blanco(a), 14, 1));
    await hasta(t, 1.15, evs);
    await aplicar(evs, l);
    await hasta(t, 1.9);
  },
  // Espolón de bronce: toda la boga, el espolón al rojo y el rival partido por la mitad.
  trirreme1: async (l, a, evs) => {
    void atardecer(2.6, 0.85);
    void enSuelo('RUNAS', l.raiz.position, '#c08aff', 1, 5, 1.2, 0.2);
    const brasa = cadaCuadro(() => { soltar(l.proa(), { color: '#ffb84a', n: 3, fuerza: 0.6, vida: 0.4, tam: 0.24 }); return l.boga === 1; });
    l.boga = 2.4;
    await espera(0.5);
    await embestir(l, a, evs, 9, 1.8);
    l.boga = 1;
    void fogonazo(a.pecho(), '#ffb84a', 80, 0.5);
    void enSuelo('GRIETAS', a.raiz.position, '#e8f2f5', 1, 5, 1.2, 0, 0.8);
    await aplicar(evs, l);
    await brasa;
    await espera(0.6);
  },
  // Fuego a discreción: la fragata desaparece en su propio humo mientras vacía la batería.
  venganza: async (l, a, evs) => {
    void atardecer(2, 0.7);
    for (let i = 0; i < 3; i++) niebla(l.raiz.position, '#2b2523', 6, 1.6);
    const fuego = andanada(l, a, 10, 1.5, evs, '#6fae5a');
    await fuego;
    soltar(a.pecho(), { color: '#ff7a2a', n: 30, fuerza: 3.2, vida: 0.6, tam: 0.35, hasta: 0.05 });
    niebla(a.raiz.position, '#4f7a35', 8, 1.2);
    await aplicar(evs, l);
    await espera(0.6);
  },
  // Golpe de mano: pasa rozando a toda vela, descarga y se lleva el oro.
  goldenhind: async (l, a, evs) => {
    const lado = l.u.bando ? 1 : -1, p = a.raiz.position, cerca = v3(p.x + lado * 2.6, 0, p.z + 1.9);
    await l.navegar(cerca, l.u.bando ? Math.PI + 0.15 : -0.15, 8.5);
    adelantar(evs);
    void l.andanada(p, 4, 0.45, (boca) => void bala(boca, blanco(a), 20, 0.1));
    await espera(0.25);
    await aplicar(evs, l);
    avisarTurnos();
    for (let i = 0; i < 9; i++) void espera(i * 0.06).then(() => bala(a.cubierta(), l.cubierta(), 6, 1.1, '#ffd24a').then(() => soltar(l.cubierta(), { color: '#ffd24a', n: 4, fuerza: 1, vida: 0.4, tam: 0.12 })));
    await espera(1);
  },
  // Muro de remos: la galera se planta, los remos baten a la vez y levantan un muro de agua.
  clewbay: async (l, _a, evs) => {
    const t = mundo.t;
    l.boga = 2.6;
    for (let i = 0; i < 12; i++) void espera(i * 0.05).then(() => { const g = (i / 12) * 6.283; surtidor(v3(l.raiz.position.x + Math.cos(g) * 2.3, 0, l.raiz.position.z + Math.sin(g) * 1.4), 1.3); });
    void enSuelo('RUNAS', l.raiz.position, '#6ae08a', 1.5, 6, 1.6, 0.12);
    await hasta(t, 0.7, evs);
    await aplicar(evs, l);
    await hasta(t, 1.7);
  },
  // Al abordaje: embiste y las hachas caen con el barco enganchado.
  drakkar: async (l, a, evs) => {
    await embestir(l, a, evs, 8, 1.2);
    for (let i = 0; i < 8; i++) void espera(i * 0.05).then(() => hacha(l.punto(1, 1, azar(-0.3, 0.3)), blanco(a)));
    await espera(0.25);
    await aplicar(evs, l);
    await espera(0.5);
  },
  // Niebla de Hel: verde, a ras de agua, con manos de luz que se llevan lo que protege al rival.
  naglfar: async (l, a, evs) => {
    const t = mundo.t;
    void atardecer(2.2, 0.85);
    for (let k = 0; k <= 6; k++) void espera(k * 0.12).then(() => niebla(l.raiz.position.clone().lerp(a.raiz.position, k / 6), '#2f8a45', 7, 1));
    soltar(l.proa(), { color: '#5dff7a', n: 26, fuerza: 1.6, vida: 0.9, tam: 0.2 });
    await hasta(t, 0.95, evs);
    void enSuelo('RUNAS', a.raiz.position, '#5dff7a', 5.5, 2.5, 1.4, -0.25);
    for (let i = 0; i < 5; i++) { const g = i * 1.257; void haz(() => v3(a.raiz.position.x + Math.cos(g) * 2, 0, a.raiz.position.z + Math.sin(g) * 1.2), () => a.pecho(1), '#5dff7a', 0.16, 0.25, 0.8); }
    await aplicar(evs, l);
    await hasta(t, 2.3);
  },
  // Remeros de leyenda: Hércules y los suyos a toda boga, bañados en oro.
  argo: async (l, _a, evs) => {
    const t = mundo.t;
    l.boga = 2.8;
    void columna(l.raiz.position, '#ffd06a', 1.5, 9, 1.6);
    subir(l.raiz.position, '#ffe08a', 50, 1.7, 1.3, 0.16);
    void enSuelo('ONDA', l.raiz.position, '#ffd06a', 1, 8, 0.9, 0, 0.8);
    await hasta(t, 0.7, evs);
    await aplicar(evs, l);
    await hasta(t, 1.7);
  },
  // Fuego griego: el sifón de la proa barre la línea rival y el agua arde.
  dromon: async (l, _a, evs) => {
    const t = mundo.t, rivales = enLinea(1 - l.u.bando), centro = rivales.reduce((s, x) => s.add(x.raiz.position), v3()).divideScalar(rivales.length);
    void atardecer(2.6, 0.8);
    l.boga = 1.6;
    await l.navegar(l.raiz.position.clone().lerp(centro, 0.12), l.rumboA(centro), 5);
    const orden = [...rivales].sort((x, y) => x.raiz.position.z - y.raiz.position.z), inicio = mundo.t, DURA = 1.5;
    const chorro = llamarada(() => l.proa(), () => { const k = Math.min(0.999, (mundo.t - inicio) / DURA) * orden.length, i = Math.floor(k); return orden[i].pecho(0.4).lerp(orden[Math.min(i + 1, orden.length - 1)].pecho(0.4), k - i); }, DURA, '#ff8a2a', '#8dff4a');
    void l.virar(l.rumboA(orden.at(-1)!.raiz.position), DURA);
    orden.forEach((x, i) => void espera((i / orden.length) * DURA + 0.4).then(() => arder(x, '#8dff4a', 1.6)));
    await espera(0.6);
    await repartir(l, evs);
    await chorro;
    await hasta(t, 3);
  },
  barcasolar: (l, a, evs) => amanecer(l, a, evs),
  shtandart: señal('#ffe06a', (x) => { const p = x.raiz.position, d = x.u.bando ? -1 : 1; polvo(p, 14, 2.4); for (let i = 0; i < 5; i++) soltar(x.punto(-1.4, azar(0.6, 2.2), azar(-0.4, 0.4)), { color: '#fff2c0', n: 3, fuerza: 5, hacia: v3(d, 0, 0), vida: 0.5, tam: 0.16 }); }),
};
/** Sale el sol sobre el barco y su luz repara la flota. */
async function amanecer(l: Nave, _a: Nave, evs: Evento[]) {
  const t = mundo.t, sol = l.punto(...l.datos.faroles[0] as [number, number, number]).add(v3(0, 1.4, 0));
  void alAire('HALO', sol, '#ffd45a', 1, 6.5, 1.9, 0.9);
  void alAire('DESTELLO', sol, '#ffe9a0', 1, 5, 1.2, 0.8);
  void enSuelo('ONDA', l.raiz.position, '#ffe07a', 1, 13, 1.3, 0, 0.8);
  await hasta(t, 0.6, evs);
  await repartir(l, evs, (x) => { void columna(x.raiz.position, '#ffe49a', 1.5, 9, 1.4); subir(x.raiz.position, '#ffe9a8', 20, 1.6, 1.2, 0.15); });
  await hasta(t, 2);
}

// ---- Turnos ----

/** Al entrar de refuerzo: los que hieren disparan sobre la marcha; los demás hacen su señal. */
async function alEntrar(l: Nave, evs: Evento[]) {
  const golpe = evs.find((e) => e.tipo === 'golpe') as Extract<Evento, { tipo: 'golpe' }> | undefined, id = l.u.heroe.id;
  avisarTurnos();
  if (!evs.length) { void enSuelo('ONDA', l.raiz.position, color(l), 1, 10, 0.9, 0, 0.8); return espera(0.6); }
  if (golpe) { for (let i = 0; i < 6; i++) void espera(i * 0.07).then(() => hacha(l.punto(azar(0, 1.3), 0.9, 0), blanco(de(golpe.a)))); await espera(0.6); return aplicar(evs, l); }
  if (id === 'barcasolar') return amanecer(l, l, evs);
  if (id === 'dromon') for (const x of enLinea(1 - l.u.bando)) void arder(x, '#8dff4a', 1.6);
  await repartir(l, evs, (x) => { if (x.u.bando === l.u.bando) subir(x.raiz.position, color(l), 26, 1.6, 1.1, 0.14); else void haz(() => l.proa(), () => x.pecho(), color(l), 0.2, 0.3, 0.5); });
}
/** El buque insignia llama a un barco de la reserva, que ocupa el hueco de la línea navegando. */
export async function entrarDeRefuerzo(evs: Evento[], insignia: Unidad, sitio: V) {
  const l = de((evs[0] as { a: number }).a);
  sonar(evs[0], campo.luchadores.map((x) => x.u));
  campo.anunciar(`¡${l.u.heroe.nombre}, a la línea!`, l.u.bando);
  campo.decir(`${l.u.heroe.nombre} entra de refuerzo.`);
  void cohete(de(insignia.n), color(l));
  l.entrar(sitio);
  l.boga = 1.7;
  await l.navegar(sitio, l.giro, 9);
  l.boga = 1;
  for (const d of [-0.8, 0.8]) surtidor(v3(sitio.x + d, 0, sitio.z + 0.6), 1);
  await alEntrar(l, evs.slice(1).filter((e) => e.tipo !== 'fin'));
  sincronizar();
}
/** Representa una acción completa: el ataque o la habilidad y la vuelta a su sitio. */
export async function jugarNaval(evs: Evento[], u: Unidad, habilidad: number, objetivo: Unidad) {
  const l = de(u.n);
  for (const [i, [suyos, contras]] of separar(evs, u.n).entries()) {
    if (i) await BASICOS[u.heroe.id](l, de((suyos[0] as { a: number }).a), suyos); // vuelve a atacar, ya contestado el ataque anterior
    else {
      const especial = anunciar(suyos, u, habilidad);
      await (especial ? PODERES[especial.id] : BASICOS[u.heroe.id])(l, de(objetivo.n), suyos);
      avisarTurnos();
    }
    // Los barcos que asisten o devuelven el golpe, con su básico.
    for (const c of contras) {
      if (responde(c, u)) await l.volver();
      const [anuncio, ...suyo] = c as [Extract<Evento, { tipo: 'habilidad' }>, ...Evento[]], x = de(anuncio.u);
      sonar(anuncio, campo.luchadores.map((y) => y.u));
      x.flotar(anuncio.nombre, '#ff9a7a', 'nota');
      await BASICOS[x.u.heroe.id](x, de((suyo[0] as { a: number }).a), suyo);
      await x.volver();
    }
  }
  await l.volver();
  sincronizar();
}
/** Crestas sueltas que rompen lejos de los barcos. */
export function oleaje() {
  if (Math.random() < 0.05) manchar(azar(-16, 16), azar(-14, 8), azar(0.8, 2), azar(0.2, 0.5), azar(-0.4, 0.4), azar(0.2, 0.45));
}
