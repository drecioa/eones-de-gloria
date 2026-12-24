// Lo que se ve en cada acción. Las reglas la resuelven de golpe y devuelven sucesos; aquí se reparten sobre la animación.
import * as THREE from 'three';
import type { Evento, Unidad } from '../../src/reglas/combate.ts';
import { sonar } from '../../src/sonido.ts';
import { alAire, atardecer, columna, enSuelo, estela, flecha, fogonazo, haz, martillo, orbe, polvo, relampago, soltar, subir, v3 } from './efectos.ts';
import { EFECTOS, type Luchador } from './luchador.ts';
import { cadaCuadro, congelar, durante, espera, mundo } from './tiempo.ts';

/** Segundo de la animación de ataque en el que el arma llega o sale el disparo. */
const IMPACTO = 0.7;
const COLOR: Record<string, string> = {
  aquiles: '#ffb03a', juana: '#ffe9a8', cleopatra: '#5dff8a', thor: '#8cc4ff', merlin: '#6fa8ff', samurai: '#ff5a4a', jaguar: '#ffb24a', medusa: '#8dff4a', gengis: '#ffe0a0', anubis: '#b06cff',
};
const color = (l: Luchador) => COLOR[l.u.heroe.id];

/** El campo de esta batalla: lo rellena main.ts. */
export const campo = { luchadores: [] as Luchador[], anunciar: (_: string, __: 0 | 1) => {}, decir: (_: string) => {} };
/** A quién ha convertido en piedra Medusa: los demás aturdidos se tambalean. */
const petrificados = new Set<number>();
export const empezarCampo = () => petrificados.clear();
const de = (n: number) => campo.luchadores[n];
const unidades = () => campo.luchadores.map((l) => l.u);

// ---- Sucesos ----

type Golpe = Extract<Evento, { tipo: 'golpe' }>;
const oidos = new WeakSet<Evento>();
/** El sonido de un golpe tarda 0,15 s en llegar al impacto: se pide antes. Con muchos a la vez bastan dos. */
const adelantar = (evs: Evento[]) => { for (const e of evs.filter((x) => x.tipo === 'golpe').slice(0, 2)) { oidos.add(e); sonar(e, unidades()); } };
/** Espera al segundo `t` de una animación que empezó en `inicio`. */
async function hasta(inicio: number, t: number, evs: Evento[] = []) {
  await espera(inicio + t - 0.15 * mundo.velocidad - mundo.t);
  adelantar(evs);
  await espera(inicio + t - mundo.t);
}

function golpear(e: Golpe) {
  const a = de(e.a), quien = de(e.de), p = a.pecho(), c = color(quien);
  const hacia = p.clone().sub(quien.pecho()).normalize();
  a.encajar(e.critico);
  a.ponerVida(e.vida, e.proteccion);
  a.flotar(e.critico ? `¡${e.cantidad}!` : String(e.cantidad), e.critico ? '#ffd24a' : '#fff', e.critico ? 'critico' : 'golpe');
  campo.decir(`${quien.u.heroe.nombre} golpea a ${a.u.heroe.nombre}: ${e.cantidad}${e.critico ? ', crítico' : ''}.`);
  p.addScaledVector(hacia, -0.3);
  void alAire('DESTELLO', p, c, 0.4, e.critico ? 2.6 : 1.5, 0.2);
  soltar(p, { color: c, n: e.critico ? 34 : 14, fuerza: e.critico ? 6 : 4, vida: 0.45, tam: 0.09, peso: 8, freno: 1.5, hacia });
  if (e.proteccion > 0) soltar(p, { color: '#cfe4ff', n: 8, fuerza: 3, vida: 0.35, tam: 0.12, peso: 5 });
  polvo(a.raiz.position, e.critico ? 10 : 4);
  void fogonazo(p, c, e.critico ? 45 : 18, 0.25);
  if (e.critico) void enSuelo('ONDA', a.raiz.position, c, 0.4, 3, 0.45);
  congelar(e.critico ? 0.12 : 0.05);
}

/** Enseña una tanda de sucesos. `quien` es el que actúa, para saber si el aturdido se queda de piedra. */
export async function aplicar(evs: Evento[], quien?: Luchador) {
  for (const e of evs) {
    if (!oidos.has(e)) sonar(e, unidades());
    switch (e.tipo) {
      case 'golpe': golpear(e); await espera(0.06); break;
      case 'veneno': {
        const l = de(e.a);
        l.ponerVida(e.vida, e.proteccion);
        l.flotar(String(e.cantidad), '#8dff5a', 'golpe');
        l.encajar(false);
        soltar(l.pecho(1), { color: '#7dff4a', n: 26, fuerza: 1.2, sube: 1, vida: 0.9, tam: 0.16, radio: 0.4 });
        soltar(l.pecho(0.7), { color: '#3f7a2a', n: 8, fuerza: 0.6, sube: 0.6, vida: 1.1, tam: 0.3, hasta: 0.9, alfa: 0.35, humo: true });
        await espera(0.6);
        break;
      }
      case 'cura': {
        const l = de(e.a);
        l.ponerVida(e.vida);
        l.flotar(`+${e.cantidad}`, '#7dff9a', 'golpe');
        l.bañar('#4dff7a');
        subir(l.raiz.position, '#7dff9a', 26, 0.5);
        await espera(0.1);
        break;
      }
      case 'proteccion': {
        const l = de(e.a);
        l.ponerVida(l.vida, e.proteccion);
        l.flotar(`+${e.cantidad}`, '#bfe0ff', 'golpe');
        break;
      }
      case 'efecto': {
        const l = de(e.a), p = l.raiz.position;
        l.efectos[e.efecto] = l.u.efectos[e.efecto] ?? 1;
        l.flotar(EFECTOS[e.efecto], '#f1ead8', 'aviso');
        if (e.efecto === 'egida') void l.escudo();
        if (e.efecto === 'veneno') soltar(l.pecho(1), { color: '#7dff4a', n: 22, fuerza: 1.4, vida: 0.8, tam: 0.14, radio: 0.4 });
        if (e.efecto === 'brecha') { soltar(l.pecho(), { color: '#d8c8a8', n: 18, fuerza: 3.4, vida: 0.7, tam: 0.07, peso: 9 }); void alAire('ONDA', l.pecho(), '#ff8a5a', 0.4, 1.4, 0.3, 0.6); }
        if (e.efecto === 'furia') { subir(p, '#ff6a2a', 24, 0.5); l.bañar('#ff3a10'); }
        if (e.efecto === 'frenesi') { subir(p, '#7fb4ff', 24, 0.5); l.bañar('#3a6aff'); }
        if (e.efecto === 'provocacion') void enSuelo('ONDA', p, '#ff5a3a', 0.6, 2.6, 0.7);
        if (e.efecto === 'marca') void l.diana();
        if (e.efecto === 'aturdimiento') {
          if (quien?.u.heroe.id === 'medusa') { petrificados.add(e.a); l.petrificar(true); } else l.descansar();
        }
        await espera(0.12);
        break;
      }
      case 'aturdido': de(e.u).flotar('Pierde el turno', '#ffe27a', 'aviso'); await espera(0.7); break;
      case 'resiste': {
        const l = de(e.a);
        l.flotar('¡Resiste!', '#ffe9a8', 'critico');
        void columna(l.raiz.position, '#ffe9a8', 0.7, 6, 1);
        break;
      }
      case 'derrota': campo.decir(`${de(e.a).u.heroe.nombre} cae.`); void de(e.a).caer(); await espera(0.25); break;
    }
  }
}

/** Junta los sucesos seguidos que caen sobre el mismo personaje. */
function porObjetivo(evs: Evento[]) {
  const grupos: Evento[][] = [];
  let ultimo: number | null = null;
  for (const e of evs) {
    const a = 'a' in e ? e.a : null;
    if (a !== ultimo || !grupos.length || e.tipo === 'golpe') grupos.push([]);
    grupos.at(-1)!.push(e);
    ultimo = a;
  }
  return grupos;
}
/** Aparta los contragolpes: van desde que otro anuncia su habilidad hasta el siguiente golpe de quien actúa. */
export function separar(evs: Evento[], quien: number): [Evento[], Evento[][]] {
  const suyos: Evento[] = [], contras: Evento[][] = [];
  let contra: Evento[] | null = null;
  for (const e of evs) {
    if (e.tipo === 'habilidad' && e.u !== quien) contras.push((contra = []));
    else if (e.tipo === 'golpe' && e.de === quien) contra = null;
    if (e.tipo !== 'fin') (contra ?? suyos).push(e);
  }
  return [suyos, contras];
}

// ---- Ataques básicos ----

const ARMA: Record<string, ['r' | 'l', number]> = { aquiles: ['r', 0.25], juana: ['r', 0.85], thor: ['r', 0.35], cleopatra: ['r', 0.7], samurai: ['r', 0.85], jaguar: ['r', 0.6], anubis: ['r', 0.35] };
async function basico(l: Luchador, a: Luchador, evs: Evento[]) {
  const { alcance } = l.ficha, id = l.u.heroe.id;
  if (alcance) await l.correr(a.raiz.position, alcance); else await l.mirar(a.raiz.position);
  const inicio = mundo.t;
  l.animar('ataque');
  if (alcance) {
    const [mano, parte] = ARMA[id];
    void espera(IMPACTO - 0.3).then(() => l.blandir(mano, color(l), 0.5, parte));
    await hasta(inicio, IMPACTO, evs);
  } else {
    await espera(inicio + IMPACTO - mundo.t);
    adelantar(evs);
    const sale = id === 'gengis' ? l.hueso('punta_l') : id === 'merlin' ? l.hueso('punta_r') : l.hueso('head').add(v3(Math.sin(l.raiz.rotation.y) * 0.2, 0.05, 0));
    if (id === 'gengis') await flecha(sale, a.pecho());
    else await orbe(sale, a.pecho(), color(l), id === 'merlin' ? 0.9 : 0.6, 13, id === 'medusa' ? 0.25 : 0);
  }
  await aplicar(evs, l);
  await espera(inicio + l.duracion('ataque') * 0.82 - mundo.t);
}

/** El que contragolpea devuelve su básico: en el sitio si le tiene al lado, o corriendo hasta él. */
async function contragolpear([anuncio, ...evs]: Evento[]) {
  const l = de((anuncio as Extract<Evento, { tipo: 'habilidad' }>).u), a = de((evs[0] as Golpe).a);
  sonar(anuncio, unidades());
  l.flotar((anuncio as Extract<Evento, { tipo: 'habilidad' }>).nombre, '#ff9a7a', 'aviso');
  await l.mirar(a.raiz.position);
  await basico(l, a, evs);
  await l.volver();
}

// ---- Habilidades especiales, por su id en src/reglas/heroes.ts ----

type Poder = (l: Luchador, a: Luchador, evs: Evento[]) => Promise<void>;
const suelo = (l: Luchador) => l.raiz.position;
/** Grietas en las losas que primero arden y luego quedan negras. */
function abrirGrietas(p: THREE.Vector3, brasa: string, tam: number) {
  void enSuelo('GRIETAS', p, '#070605', tam * 0.9, tam, 2.4, 0, 0.85);
  void enSuelo('GRIETAS', p, brasa, tam * 0.9, tam, 0.9);
}
const PODERES: Record<string, Poder> = {
  // Cólera: salta y cae con todo el peso sobre la lanza.
  async aquiles(l, a, evs) {
    await l.correr(suelo(a), 1.95);
    const t = mundo.t;
    l.animar('aquiles');
    subir(suelo(l), '#ff5a2a', 40, 0.6, 0.8, 0.13);
    void fogonazo(l.pecho(), '#ff5a2a', 20, 0.6);
    polvo(suelo(l), 10);
    void espera(0.6).then(() => l.blandir('r', '#ff8a3a', 0.45, 0.45));
    await hasta(t, 0.95, evs);
    const p = suelo(a);
    abrirGrietas(p, '#ffb03a', 2.8);
    void enSuelo('ONDA', p, '#ffb03a', 0.5, 4, 0.5);
    polvo(p, 22, 3.4);
    soltar(v3(p.x, 0.15, p.z), { color: '#6e655b', n: 24, fuerza: 3, sube: 3, vida: 0.9, tam: 0.12, hasta: 0.08, peso: 11, freno: 0.5, humo: true, alfa: 1 });
    await aplicar(evs, l);
    await hasta(t, 1.6);
  },
  // Estandarte: lo alza y su luz va al aliado que más la necesita.
  async juana(l, _a, evs) {
    const t = mundo.t;
    l.animar('juana');
    await hasta(t, 0.75);
    const p = l.hueso('punta_l');
    void alAire('DESTELLO', p, '#ffe9a8', 0.5, 2.4, 0.5);
    void fogonazo(p, '#ffe9a8', 30, 0.6);
    void enSuelo('ONDA', suelo(l), '#ffe9a8', 0.5, 6, 0.7, 0, 0.7);
    for (const g of porObjetivo(evs)) {
      const quien = de((g[0] as { a: number }).a);
      await orbe(p, quien.pecho(1.6), '#ffe9a8', 0.6, 11);
      void columna(suelo(quien), '#a8ffb0', 0.6, 7, 1.1);
      await aplicar(g, l);
    }
    await hasta(t, 1.7);
  },
  // Voces del cielo: rodilla en tierra, la espada arriba y luz para todos.
  async juana1(l, _a, evs) {
    const t = mundo.t;
    l.animar('juana1');
    void atardecer(1.3, 0.7);
    await hasta(t, 0.8);
    void columna(suelo(l), '#fff0c0', 0.9, 9, 1.8);
    void fogonazo(l.hueso('punta_r'), '#fff0c0', 40, 1.2);
    void alAire('DESTELLO', l.hueso('punta_r'), '#fff0c0', 0.6, 3, 0.6);
    void enSuelo('RUNAS', suelo(l), '#ffe9a8', 1, 3, 1.6, 0.05);
    await hasta(t, 1.15);
    for (const g of porObjetivo(evs)) {
      const quien = de((g[0] as { a: number }).a);
      if (quien !== l) void columna(suelo(quien), '#fff0c0', 0.55, 8, 1.2);
      await aplicar(g, l);
    }
    await hasta(t, 2.3);
  },
  // Áspid: del cetro sale una serpiente de luz que muerde.
  async cleopatra(l, a, evs) {
    const t = mundo.t;
    void l.mirar(suelo(a));
    l.animar('cleopatra');
    await hasta(t, 0.4);
    void enSuelo('ONDA', suelo(l), '#5dff8a', 1.8, 0.4, 0.4);
    await hasta(t, 0.8);
    const p = l.hueso('punta_l');
    void alAire('HALO', p, '#5dff8a', 0.4, 1.6, 0.3);
    void fogonazo(p, '#5dff8a', 25);
    void espera(p.distanceTo(a.pecho()) / 9 - 0.15).then(() => adelantar(evs));
    await orbe(p, a.pecho(), '#5dff8a', 0.75, 9, 0.6);
    soltar(a.pecho(0.8), { color: '#2f6a2a', n: 14, fuerza: 1.4, sube: 0.6, vida: 1.2, tam: 0.35, hasta: 1.1, alfa: 0.4, humo: true });
    await aplicar(evs, l);
    await hasta(t, 1.7);
  },
  // Mjölnir: lo lanza, golpea entre rayos y vuelve a la mano.
  async thor(l, a, evs) {
    const t = mundo.t;
    void l.mirar(suelo(a));
    l.animar('thor');
    void espera(0.1).then(() => soltar(l.hueso('punta_r'), { color: '#8cc4ff', n: 20, fuerza: 1.6, vida: 0.5, tam: 0.1 }));
    await hasta(t, 0.66);
    const vuela = async (desde: () => THREE.Vector3, meta: () => THREE.Vector3, dura: number) => {
      const o = desde(), d = v3(0, 0.16, 0);
      martillo.position.copy(o);
      void estela(() => [martillo.position.clone().add(d), martillo.position.clone().sub(d)], '#8cc4ff', dura, 0.2);
      await durante(dura, (k) => {
        martillo.position.lerpVectors(o, meta(), k).y += Math.sin(k * Math.PI) * 0.25;
        martillo.rotation.set(0.3, l.raiz.rotation.y, mundo.t * -26);
        soltar(martillo.position, { color: '#8cc4ff', n: 2, fuerza: 1, vida: 0.35, tam: 0.12 });
      });
    };
    l.soltarArma(true);
    martillo.visible = true;
    void espera(0.32 - 0.15 * mundo.velocidad).then(() => adelantar(evs));
    await vuela(() => l.hueso('punta_r'), () => a.pecho(), 0.32);
    relampago(a.pecho(), '#8cc4ff', 0.6);
    const efectos = aplicar(evs, l);
    await vuela(() => a.pecho(), () => l.hueso('punta_r'), Math.max(0.2, t + 1.38 - mundo.t));
    martillo.visible = false;
    l.soltarArma(false);
    void alAire('DESTELLO', l.hueso('punta_r'), '#8cc4ff', 0.3, 1, 0.2);
    await efectos;
    await hasta(t, 1.95);
  },
  // Tormenta: carga el martillo con el cielo y lo descarga sobre todos.
  async thor1(l, _a, evs) {
    const t = mundo.t;
    l.animar('thor1');
    void atardecer(1.7);
    await hasta(t, 0.45);
    const punta = () => l.hueso('punta_r'), cielo = v3(suelo(l).x - 0.6, 9, suelo(l).z - 1);
    for (const x of [0, 0.22]) void espera(x).then(() => { void haz(() => cielo, punta, '#7fb6ff', 0.55, 0.45, 0.4); void fogonazo(punta(), '#7fb6ff', 50, 0.35); });
    const carga = cadaCuadro(() => { soltar(punta(), { color: '#a8d0ff', n: 3, fuerza: 2, vida: 0.3, tam: 0.11 }); return mundo.t > t + 1.35; });
    await hasta(t, 1.4, evs);
    await carga;
    abrirGrietas(suelo(l), '#8cc4ff', 3.4);
    void enSuelo('ONDA', suelo(l), '#8cc4ff', 0.5, 9, 0.8);
    polvo(suelo(l), 24, 4);
    for (const g of porObjetivo(evs)) {
      if (g[0].tipo === 'golpe') relampago(de(g[0].a).pecho(0.9), '#7fb6ff', 0.6);
      await aplicar(g, l);
      await espera(0.16); // no más de tres fogonazos por segundo, por la fotosensibilidad
    }
    await hasta(t, 2.3);
  },
  // Encantamiento: un círculo de runas bajo Merlín y otro bajo cada aliado.
  async merlin(l, _a, evs) {
    const t = mundo.t;
    l.animar('merlin');
    void atardecer(1.4, 0.7);
    void enSuelo('RUNAS', suelo(l), '#7fa8ff', 0.6, 3.6, 2.3, 0.12);
    const vaso = () => l.hueso('punta_r');
    const giro = cadaCuadro(() => {
      const a = mundo.t * 9, r = 1.1;
      for (const s of [0, 3.14]) soltar(v3(suelo(l).x + Math.cos(a + s) * r, 0.2 + ((mundo.t - t) / 1.2) * 2, suelo(l).z + Math.sin(a + s) * r), { color: s ? '#b48cff' : '#7fb4ff', n: 1, fuerza: 0.2, vida: 0.7, tam: 0.16 });
      return mundo.t > t + 1.2;
    });
    await giro;
    void alAire('DESTELLO', vaso(), '#a8c4ff', 0.6, 3.4, 0.5);
    void fogonazo(vaso(), '#7fa8ff', 50, 0.7);
    void enSuelo('ONDA', suelo(l), '#7fa8ff', 0.5, 8, 0.8);
    for (const g of porObjetivo(evs)) {
      const p = suelo(de((g[0] as { a: number }).a));
      void enSuelo('RUNAS', p, '#7fa8ff', 0.4, 1.9, 1.3, 0.2);
      void columna(p, '#7fa8ff', 0.5, 3, 0.8);
      await aplicar(g, l);
    }
    await hasta(t, 2.3);
  },
  // Bushido: el filo destella y se planta entre los suyos y el rival.
  async samurai(l, _a, evs) {
    const t = mundo.t;
    l.animar('samurai');
    await hasta(t, 0.45);
    await durante(0.3, (k) => { soltar(l.hueso('hand_r').lerp(l.hueso('punta_r'), k), { color: '#fff', n: 2, fuerza: 0.3, vida: 0.35, tam: 0.16 }); });
    void alAire('DESTELLO', l.hueso('punta_r'), '#ffffff', 0.2, 1.8, 0.3);
    void l.blandir('r', '#ff7a5a', 0.3, 0.85);
    await hasta(t, 0.95);
    void enSuelo('ONDA', suelo(l), '#ff5a3a', 0.5, 4, 0.6);
    void fogonazo(l.pecho(), '#ff5a3a', 25, 0.5);
    polvo(suelo(l), 14, 2.4);
    await aplicar(evs, l);
    await hasta(t, 1.7);
  },
  // Rugido: la voz se ve en ondas y señala a la presa.
  async jaguar(l, _a, evs) {
    const t = mundo.t;
    l.animar('jaguar');
    await hasta(t, 0.68);
    const boca = l.hueso('head');
    for (const x of [0, 0.14, 0.28, 0.42]) void espera(x).then(() => alAire('ONDA', boca, '#ffb24a', 0.4, 4.6, 0.6, 0.55));
    void enSuelo('ONDA', suelo(l), '#ffb24a', 0.5, 7, 0.8);
    soltar(suelo(l), { color: '#8f8577', n: 26, fuerza: 4, vida: 0.9, tam: 0.3, hasta: 0.9, alfa: 0.25, humo: true });
    await aplicar(evs, l);
    await hasta(t, 1.75);
  },
  // Mirada pétrea: dos haces de los ojos y el rival se vuelve piedra.
  async medusa(l, a, evs) {
    const t = mundo.t;
    void l.mirar(suelo(a));
    l.animar('medusa');
    void atardecer(1.4, 0.85);
    const ojos = (s: number) => () => { const g = l.raiz.rotation.y; return l.hueso('head').add(v3(Math.sin(g) * 0.13 + Math.cos(g) * s, 0.09, Math.cos(g) * 0.13 - Math.sin(g) * s)); };
    const brillo = cadaCuadro(() => { for (const s of [-0.035, 0.035]) soltar(ojos(s)(), { color: '#b4ff6a', n: 1, fuerza: 0.1, vida: 0.2, tam: 0.2, radio: 0 }); return mundo.t > t + 1.55; });
    await hasta(t, 0.82);
    for (const s of [-0.035, 0.035]) void haz(ojos(s), () => a.pecho(1.45), '#8dff4a', 0.2, 0.05, 0.75);
    void cadaCuadro(() => { soltar(a.pecho(1.2), { color: '#a8ff6a', n: 2, fuerza: 1.6, vida: 0.4, tam: 0.12, radio: 0.4 }); return mundo.t > t + 1.45; });
    void fogonazo(a.pecho(), '#8dff4a', 30, 0.9);
    await hasta(t, 1.2, evs);
    void enSuelo('ONDA', suelo(a), '#c8d0b8', 0.4, 2.6, 0.5);
    await aplicar(evs, l);
    await brillo;
    await hasta(t, 2);
  },
  // Horda: dispara al cielo y responde toda la estepa.
  async gengis(l, _a, evs) {
    const t = mundo.t;
    l.animar('gengis');
    await hasta(t, 0.88);
    const arco = l.hueso('punta_l');
    for (const x of [-0.3, 0, 0.3]) void flecha(arco.clone().add(v3(0, x * 0.2, x * 0.2)), arco.clone().add(v3(-4 + x, 8, x)), 20);
    await hasta(t, 1.3);
    const metas = porObjetivo(evs).filter((g) => g[0].tipo === 'golpe').map((g) => suelo(de((g[0] as Golpe).a)));
    for (let i = 0; i < 33; i++) {
      const m = metas[i % metas.length], fin = v3(m.x + (Math.random() - 0.5) * 1.5, 0.3, m.z + (Math.random() - 0.5) * 1.5);
      void espera(Math.random() * 0.7).then(async () => { await flecha(v3(fin.x + 3.4, 8, fin.z - 1), fin, 22, 1.6); polvo(fin, 1, 0.8); });
    }
    await hasta(t, 1.75, evs);
    for (const g of porObjetivo(evs)) await aplicar(g, l);
    await hasta(t, 2.5);
  },
  // Peso del corazón: se lo arranca, lo sostiene en la palma y lo juzga.
  async anubis(l, a, evs) {
    const t = mundo.t;
    void l.mirar(suelo(a));
    l.animar('anubis');
    void atardecer(1.4, 0.9);
    void enSuelo('RUNAS', suelo(a), '#b06cff', 0.6, 2.6, 1.8, -0.1);
    await hasta(t, 0.8, evs);
    const palma = () => l.hueso('hand_l').add(v3(0, 0.22, 0));
    void haz(() => a.pecho(), palma, '#b06cff', 0.28, 0.16, 0.85);
    soltar(a.pecho(), { color: '#3a1a5a', n: 18, fuerza: 1.6, vida: 1.1, tam: 0.3, hasta: 1, alfa: 0.5, humo: true });
    await aplicar(evs, l);
    await orbe(a.pecho(), palma(), '#ff5ab0', 0.7, 9);
    void alAire('DESTELLO', palma(), '#ff8ad0', 0.4, 1.8, 0.4);
    void fogonazo(palma(), '#b06cff', 30, 0.5);
    soltar(palma(), { color: '#ff8ad0', n: 24, fuerza: 1.8, vida: 0.7, tam: 0.1 });
    await hasta(t, 2.1);
  },
};
/** Representa una acción completa: el ataque o la habilidad, los contragolpes y la vuelta a su sitio. */
export async function jugar(evs: Evento[], u: Unidad, habilidad: number, objetivo: Unidad) {
  const l = de(u.n), [suyos, contras] = separar(evs, u.n), especial = u.heroe.especiales[habilidad - 1];
  if (especial) {
    sonar(suyos.shift()!, unidades());
    campo.anunciar(especial.nombre, u.bando);
    campo.decir(`${u.heroe.nombre} usa ${especial.nombre}.`);
  }
  await (especial ? PODERES[especial.id] : basico)(l, de(objetivo.n), suyos);
  for (const c of contras) await contragolpear(c);
  await l.volver();
  sincronizar();
}
export function sincronizar() {
  for (const l of campo.luchadores) {
    if (!l.u.efectos.aturdimiento) petrificados.delete(l.u.n);
    l.sincronizar(petrificados.has(l.u.n));
  }
}
