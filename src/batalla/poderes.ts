// Lo que se ve en cada acción. Las reglas la resuelven de golpe y devuelven sucesos; aquí se reparten sobre la animación.
import * as THREE from 'three';
import { NEGATIVOS, porAtaque, separar, type Efecto, type Evento, type Unidad } from '../reglas/combate.ts';
import { sonar, sonarImpacto, suena } from '../sonido.ts';
import { aguila, posarAguila } from './aguila.ts';
import { balanza, corazon, inclinar } from './balanza.ts';
import { emplazarBateria } from './bateria.ts';
import { emplazar } from './canon.ts';
import { desvanecerCuenco, romperCuenco } from './cuenco.ts';
import { cogerBandera, retirarBandera, sacarBandera } from './bandera.ts';
import { arcabuceros, espartanos, granaderos, marines, piqueros } from './escolta.ts';
import { carro, recorrido, rocinante } from './carro.ts';
import { ESLABONES, acero, alAire, atardecer, bala, balazo, bolaDePlomo, barra, bombas, cadenas, columna, enSuelo, estallido, estela, flecha, fogonazo, haz, lanza, martillo, orbe, polvo, relampago, soltar, sombraAvion, subir, tender, tocon, trazadora, v3, yunque } from './efectos.ts';
import { desembarcar, FUEGO, GOLPE, RAMPA } from './lancha.ts';
import { abrirMapa } from './mapa.ts';
import { bajarPanel } from './panel.ts';
import { levantarMolino } from './molino.ts';
import { cogerRamo, deshojar, LLUVIA } from './muerdago.ts';
import { cogerTratado, retirarTratado, tirarTratado } from './tratado.ts';
import { bocaTanque, llevarTanque, retirarTanque } from './tanque.ts';
import { bocaTriplano, retirarTriplano, volar } from './triplano.ts';
import { scene } from './escenario.ts';
import { EFECTOS, type Combatiente } from './combatiente.ts';
import { PRIMERO, QUIETO, type Luchador } from './luchador.ts';
import { VUELO, sueltas } from './serpientes.ts';
import { cadaCuadro, congelar, durante, espera, mundo } from './tiempo.ts';
import { travesia } from './trirreme.ts';

/** Segundo de la animación de ataque en el que el arma llega o sale el disparo. */
const IMPACTO = 0.7;
export const COLOR: Record<string, string> = {
  aquiles: '#ffb03a', juana: '#ffe9a8', cleopatra: '#5dff8a', thor: '#8cc4ff', merlin: '#6fa8ff', samurai: '#ff5a4a', jaguar: '#ffb24a', medusa: '#8dff4a', gengis: '#ffe0a0', anubis: '#b06cff',
  zeus: '#ffd75a', cesar: '#ff6a4a', arturo: '#6fb0ff', valquiria: '#cfe4ff', barbanegra: '#ff7a2a', wukong: '#ffc23a',
  atenea: '#ffe08a', hercules: '#ffb060', isis: '#5fe0d0', leonidas: '#ff6a4a', hefesto: '#ff8a2a', adriano: '#d9a0ff', legionario: '#ff5a4a', ramses: '#ffd24a', momia: '#b8d070', cid: '#ffcf6a', templario: '#ffffff', jinete: '#ffc27a', odin: '#8fb8ff', loki: '#5dff7a',
  ragnar: '#ff7a4a', escudera: '#7fb0ff', amaterasu: '#ffd76a', tomoe: '#ff8aa0', musashi: '#bfe0ff', ninja: '#b48cff', viriato: '#ffb86a', isabel: '#ffd98a', capitan: '#ff6a5a', quijote: '#ffe6b0', lezo: '#ffa04a', tercio: '#ff7a5a',
  cuauhtemoc: '#ffb24a', moctezuma: '#4affc0', quetzalcoatl: '#4aff9a', inmortal: '#e0a8ff', guanyu: '#5dff8a', mulan: '#ff8a7a', terracota: '#e0a070', gilgamesh: '#ffc85a', boudica: '#ff9a4a', druida: '#9aff6a', morrigan: '#c06aff', bonny: '#ff7a5a',
  mirmidon: '#ffb87a', arquero: '#ffdf8a', trajano: '#c88aff', dama: '#ffd98a', pelayo: '#6fb8ff', almogavar: '#ffb05a', agustina: '#ff7a4a', batu: '#7ab8ff', subotai: '#ffd08a', khutulun: '#7ae0ff', chamana: '#8ae0ff', huitzilopochtli: '#4ac8ff',
  tezcatlipoca: '#b8b0d8', ciro: '#ffd86a', jerjes: '#e0a0ff', artemisia: '#5ad0d8', rostam: '#ffa04a', anahita: '#6ad8ff', suntzu: '#ff9a5a', nuwa: '#7affc8', enkidu: '#c8d06a', hammurabi: '#6a9aff', enheduanna: '#c0a8ff', ishtar: '#ff6a9a',
  marduk: '#7ac0ff', vercingetorix: '#8ad86a', cuchulainn: '#ff5a5a', chingshih: '#ff5a6a', drake: '#ff9a3a', grace: '#5ae0a0', matasanos: '#a0ff8a', balduino: '#fff0b0', godofredo: '#ffe08a', molay: '#ff7a3a', ricardo: '#ff6a5a', hospitalario: '#ff9a9a',
  guillermo: '#ffb05a', bismarck: '#c0d0e0', federico: '#7aa0ff', baronrojo: '#ff4a3a', hildegarda: '#9aff8a', teutonico: '#e8f0ff', constantino: '#ffe07a', belisario: '#ffb86a', justiniano: '#d08aff', teodora: '#e06aff', varego: '#ff6a4a', ana: '#ff9ad0',
  ivan: '#ff5a3a', nevski: '#a0e0ff', pedro: '#6ad0a0', catalina: '#8ab0ff', rasputin: '#b88aff', ilia: '#ffc06a', lincoln: '#ffe0a0', grant: '#7ab0ff', sherman: '#ff8a3a', tubman: '#ffd87a', brigada: '#6aa0ff', eisenhower: '#d8c87a',
  patton: '#ffd06a', macarthur: '#e0d09a', marine: '#a8d06a', rosie: '#ff7a6a', napoleon: '#7a9aff', luis: '#ffe06a', carlomagno: '#ffd87a', richelieu: '#ff5a5a', dartagnan: '#6a9aff', tudor: '#ffb0d0', enrique: '#ff6a5a', nelson: '#6ab0ff',
  wellington: '#ff6a6a', nightingale: '#ffe8a8', soliman: '#6ae0c0', mehmed: '#ff7a4a', jenizaro: '#ff6a5a', barbarroja: '#ff8a5a', derviche: '#f0f0ff', abderraman: '#8affa0', almanzor: '#7ad87a', tariq: '#ffa85a', wallada: '#ff9ae0', averroes: '#7ac8ff',
};
const color = (l: Combatiente) => COLOR[l.u.heroe.id];

/** El campo de esta batalla: lo rellena batalla.ts. */
export const campo = { luchadores: [] as Combatiente[], anunciar: (_: string, __: 0 | 1) => {}, decir: (_: string) => {} };
/** A quién ha convertido en piedra Medusa: los demás aturdidos se tambalean. */
const petrificados = new Set<number>();
export const empezarCampo = () => petrificados.clear();
const en = (n: number) => campo.luchadores[n];
/** En las batallas de tierra todos son personajes. */
const de = (n: number) => en(n) as Luchador;
const unidades = () => campo.luchadores.map((l) => l.u);

// ---- Sucesos ----

/** Color de las chispas y del humo de cada daño que no viene de un golpe. */
const MAL = { veneno: ['#8dff5a', '#3f7a2a'], quemadura: ['#ff8a3a', '#4a3a34'], sangrado: ['#ff4a4a', '#5a1a1a'], condena: ['#b98aff', '#2a1a3a'], rayo: ['#ffe95a', '#4a4a3a'] } as const;
/** Color del destello al ganar un efecto que no tiene animación propia. */
const BRILLO: Partial<Record<Efecto, string>> = {
  celeridad: '#7fe0ff', regeneracion: '#7dff9a', acierto: '#ffd24a', represalia: '#ff9a4a', presagio: '#c9b4ff', bendicion: '#fff0c0',
  lentitud: '#8ab4d8', debilidad: '#9a8a7a', silencio: '#8a8aa0', herida: '#d84a5a', maldicion: '#9a4ad8', miedo: '#6a5aa0', quemadura: '#ff8a3a', condena: '#b98aff', sangrado: '#ff2a3a',
};
type Golpe = Extract<Evento, { tipo: 'golpe' }>;
const oidos = new WeakSet<Evento>();
/** El arma se oye salir 0,15 s antes de dar. Con muchos golpes a la vez bastan dos. */
export const adelantar = (evs: Evento[]) => { for (const e of evs.filter((x) => x.tipo === 'golpe').slice(0, 2)) { oidos.add(e); sonar(e, unidades()); } };
/** Espera al segundo `t` de una animación que empezó en `inicio`. */
export async function hasta(inicio: number, t: number, evs: Evento[] = []) {
  await espera(inicio + t - 0.15 * mundo.velocidad - mundo.t);
  adelantar(evs);
  await espera(inicio + t - mundo.t);
}

/** `mordisco`: sin destello ni chispas en el pecho, tampoco los de sus efectos, porque la herida está en el tobillo. */
function golpear(e: Golpe, mordisco = false) {
  const a = en(e.a), quien = en(e.de), p = a.pecho(), c = color(quien);
  sonarImpacto(e, unidades());
  if (e.esquiva) {
    a.flotar('Esquiva', '#d9c8ff', 'nota');
    campo.decir(`${a.u.heroe.nombre} esquiva a ${quien.u.heroe.nombre}.`);
    soltar(p, { color: '#c9b4ff', n: 18, fuerza: 2, vida: 0.5, tam: 0.12, radio: 0.4 });
    return;
  }
  const hacia = p.clone().sub(quien.pecho()).normalize();
  a.encajar(e.critico, hacia);
  a.ponerVida(e.vida, e.proteccion);
  a.flotar(e.critico ? `¡${e.cantidad}!` : String(e.cantidad), e.critico ? '#ffd24a' : '#fff', e.critico ? 'critico' : 'golpe');
  campo.decir(`${quien.u.heroe.nombre} ${e.reflejo ? 'alcanza' : 'golpea'} a ${a.u.heroe.nombre}: ${e.cantidad}${e.critico ? ', crítico' : ''}.`);
  congelar(e.critico ? 0.12 : 0.05);
  if (mordisco) return;
  p.addScaledVector(hacia, -0.3);
  void alAire('DESTELLO', p, c, 0.4, e.critico ? 2.6 : 1.5, 0.2);
  soltar(p, { color: c, n: e.critico ? 34 : 14, fuerza: e.critico ? 6 : 4, vida: 0.45, tam: 0.09, peso: 8, freno: 1.5, hacia });
  if (e.proteccion > 0) soltar(p, { color: '#cfe4ff', n: 8, fuerza: 3, vida: 0.35, tam: 0.12, peso: 5 });
  polvo(a.raiz.position, e.critico ? 10 : 4);
  void fogonazo(p, c, e.critico ? 45 : 18, 0.25);
  if (e.critico) void enSuelo('ONDA', a.raiz.position, c, 0.4, 3, 0.45);
}

/** Enseña una tanda de sucesos. `quien` es el que actúa, para saber si el aturdido se queda de piedra. */
export async function aplicar(evs: Evento[], quien?: Combatiente, mordisco = false) {
  for (const [i, e] of evs.entries()) {
    if (!oidos.has(e)) sonar(e, unidades());
    switch (e.tipo) {
      case 'golpe': golpear(e, mordisco && !e.reflejo); await espera(0.06); break;
      case 'veneno': {
        const l = en(e.a), [claro, humo] = MAL[e.causa];
        l.ponerVida(e.vida, e.proteccion);
        l.flotar(String(e.cantidad), claro, 'golpe');
        l.encajar(false);
        soltar(l.pecho(1), { color: claro, n: 26, fuerza: 1.2, sube: 1, vida: 0.9, tam: 0.16, radio: 0.4 });
        soltar(l.pecho(0.7), { color: humo, n: 8, fuerza: 0.6, sube: 0.6, vida: 1.1, tam: 0.3, hasta: 0.9, alfa: 0.35, humo: true });
        await espera(0.6);
        break;
      }
      case 'cura': {
        const l = en(e.a);
        l.ponerVida(e.vida);
        l.flotar(`+${e.cantidad}`, '#7dff9a', 'golpe');
        l.bañar('#4dff7a');
        subir(l.raiz.position, '#7dff9a', 26, 0.5);
        await espera(0.1);
        break;
      }
      case 'proteccion': {
        const l = en(e.a);
        l.ponerVida(undefined, e.proteccion);
        l.flotar(`+${e.cantidad}`, '#bfe0ff', 'golpe');
        break;
      }
      case 'efecto': {
        const l = en(e.a), p = l.raiz.position;
        l.efectos[e.efecto] = l.u.efectos[e.efecto] ?? 1;
        l.flotar(EFECTOS[e.efecto], '#f1ead8', 'nota');
        if (e.efecto === 'egida') void l.escudo();
        if (e.efecto === 'veneno') soltar(l.pecho(mordisco ? 0.2 : 1), { color: '#7dff4a', n: 22, fuerza: 1.4, vida: 0.8, tam: 0.14, radio: 0.4 });
        if (e.efecto === 'brecha' && !mordisco) { soltar(l.pecho(), { color: '#d8c8a8', n: 18, fuerza: 3.4, vida: 0.7, tam: 0.07, peso: 9 }); void alAire('ONDA', l.pecho(), '#ff8a5a', 0.4, 1.4, 0.3, 0.6); }
        if (e.efecto === 'furia') { subir(p, '#ff6a2a', 24, 0.5); l.bañar('#ff3a10'); }
        if (e.efecto === 'frenesi') { subir(p, '#7fb4ff', 24, 0.5); l.bañar('#3a6aff'); }
        if (e.efecto === 'provocacion') void enSuelo('ONDA', p, '#ff5a3a', 0.6, 2.6, 0.7);
        if (e.efecto === 'marca') void l.diana();
        const brillo = BRILLO[e.efecto];
        if (brillo && !mordisco) { if (NEGATIVOS.includes(e.efecto)) soltar(l.pecho(1), { color: brillo, n: 22, fuerza: 1.4, vida: 0.8, tam: 0.14, radio: 0.4 }); else subir(p, brillo, 24, 0.5); }
        if (e.efecto === 'sigilo') soltar(l.pecho(0.8), { color: '#5a5470', n: 26, fuerza: 1.4, sube: 0.3, vida: 1.3, tam: 0.35, hasta: 1.1, alfa: 0.4, humo: true, radio: 0.4 });
        if (e.efecto === 'aturdimiento') {
          if (quien?.u.heroe.id === 'medusa') { petrificados.add(e.a); l.petrificar(true); } else l.descansar();
        }
        await espera(0.12);
        break;
      }
      case 'pierde': {
        const l = en(e.a);
        delete l.efectos[e.efecto];
        l.flotar(`− ${EFECTOS[e.efecto]}`, '#b9b3a6', 'nota');
        await espera(0.12);
        break;
      }
      case 'aturdido': en(e.u).flotar('Pierde el turno', '#ffe27a', 'nota'); await espera(0.7); break;
      case 'resiste': {
        const l = en(e.a);
        l.flotar('¡Resiste!', '#ffe9a8', 'critico');
        void columna(l.raiz.position, '#ffe9a8', 0.7, 6, 1);
        break;
      }
      case 'sacrificio': {
        const l = en(e.a);
        l.ponerVida(e.vida);
        l.flotar(`-${e.cantidad}`, '#ff6a6a', 'golpe');
        soltar(l.pecho(), { color: '#ff2a3a', n: 24, fuerza: 1.6, sube: 0.8, vida: 0.9, tam: 0.1, radio: 0.3 });
        break;
      }
      case 'derrota': {
        const l = en(e.a), sigue = evs[i + 1];
        campo.decir(`${l.u.heroe.nombre} cae.`);
        l.ponerVida(0); // quien abandona cae sin recibir ningún golpe
        if (sigue?.tipo === 'revive' && sigue.a === e.a) await l.desplomarse(); // no llega a deshacerse: se levanta en el suceso siguiente
        else { void l.caer(); await espera(0.25); }
        break;
      }
      case 'revive': {
        const l = en(e.a);
        void columna(l.raiz.position, '#fff0c0', 0.8, 9, 1.4);
        subir(l.raiz.position, '#ffe9a8', 40, 0.6);
        l.levantarse();
        l.ponerVida(e.vida);
        l.flotar('¡Vuelve a la vida!', '#ffe9a8', 'critico');
        campo.decir(`${l.u.heroe.nombre} vuelve a la vida.`);
        await espera(0.6);
        break;
      }
    }
  }
}

/** Las reglas no mandan sucesos al mover los medidores de turno: se ve comparándolos con los de la última vez que se miraron. */
export function avisarTurnos() {
  for (const l of campo.luchadores) {
    const cambia = Math.round(l.u.barra - l.barra);
    l.barra = l.u.barra;
    if (l.caido || l.u.vida <= 0 || l.u.puesto === 'reserva' || Math.abs(cambia) < 5) continue;
    l.flotar(l.u.barra >= 100 ? '¡Actúa ya!' : `${cambia > 0 ? '+' : '−'}${Math.abs(cambia)}% de turno`, cambia > 0 ? '#ffd98a' : '#c0a8ff', 'nota');
    if (cambia > 0) subir(l.raiz.position, '#ffb35a', 18, 0.5, 0.9, 0.1);
  }
}

/** Junta los sucesos seguidos que caen sobre el mismo personaje. */
export function porObjetivo(evs: Evento[]) {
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

/** Si es el bando rival el que responde, y no un compañero que asiste: entonces quien atacó acaba antes su gesto y vuelve a su sitio. */
export const responde = ([anuncio]: Evento[], a: Unidad) => anuncio.tipo === 'habilidad' && unidades()[anuncio.u].bando !== a.bando;

// ---- Ataques básicos ----

/** Mano con la que golpea y parte del brazo que no deja estela. Sin dato, la derecha con toda la hoja; a los de asta solo les brilla la punta. */
const ARMA: Record<string, ['r' | 'l', number]> = { thor: ['r', 0.35], cleopatra: ['r', 0.7], jaguar: ['r', 0.6], anubis: ['r', 0.35], wukong: ['r', 0.5], hefesto: ['r', 0.35], ragnar: ['r', 0.35], escudera: ['r', 0.35], gilgamesh: ['r', 0.35], tomoe: ['r', 0.3], guanyu: ['r', 0.35] };
for (const id of ['aquiles', 'valquiria', 'atenea', 'leonidas', 'odin', 'quijote', 'tercio', 'inmortal', 'terracota', 'boudica', 'mirmidon', 'teutonico', 'almogavar', 'ciro', 'constantino', 'tariq', 'cuchulainn', 'brigada']) ARMA[id] = ['r', 0.25];
for (const id of ['rostam', 'ilia', 'enkidu', 'ricardo', 'marduk', 'varego', 'lincoln', 'hospitalario']) ARMA[id] = ['r', 0.35];
const arma = (l: Luchador) => ARMA[l.u.heroe.id] ?? ['r', 0.85];
const ARCO = ['gengis', 'ramses', 'jinete', 'arquero', 'subotai', 'ishtar'], BACULO = ['merlin', 'isis', 'isabel', 'moctezuma', 'quetzalcoatl', 'amaterasu',
  'huitzilopochtli', 'tezcatlipoca', 'jerjes', 'hammurabi', 'enheduanna', 'justiniano', 'teodora', 'ivan', 'catalina', 'tudor', 'abderraman', 'soliman', 'ana', 'wallada'];
/** Metros por segundo de cada proyectil: más cuanto más moderna es el arma y más pequeña la bala. Los de verdad no se verían. */
const RAPIDEZ = { arcabuz: 26, chispa: 30, mosquete: 34, granadero: 38, remache: 40, tanque: 42, percusion: 46, revolver: 50, pistola: 58, ametralladora: 72, garand: 80 };
/** Los que disparan: qué sale del cañón, a qué velocidad y cuántas balas en cada ataque (una, si no se dice). */
const POLVORA: Record<string, [vuela: (a: THREE.Vector3, b: THREE.Vector3, rapidez: number) => Promise<void>, rapidez: number, balas?: number]> = {
  drake: [bolaDePlomo, RAPIDEZ.chispa], lezo: [bolaDePlomo, RAPIDEZ.chispa], jenizaro: [bolaDePlomo, RAPIDEZ.mosquete], sherman: [balazo, RAPIDEZ.percusion], patton: [balazo, RAPIDEZ.revolver],
  eisenhower: [balazo, RAPIDEZ.pistola], macarthur: [balazo, RAPIDEZ.pistola], rosie: [balazo, RAPIDEZ.remache, 3], marine: [trazadora, RAPIDEZ.garand],
};
/** Segundos entre dos balas de una misma ráfaga: en Rosie, los mismos que en animar.py. */
const cadencia = (l: Luchador) => (l.u.heroe.id === 'rosie' ? 0.15 : 0.08);
/** Segundos en los que dispara el Marine, uno por golpe: los mismos que en animar.py. */
const RAFAGA = [1.05, 1.4, 1.75];
/** Fogonazo y humo de la pólvora en la boca del cañón. */
function polvora(boca: THREE.Vector3, a: THREE.Vector3, destello = true) {
  if (destello) void alAire('DESTELLO', boca, '#ffd08a', 0.3, 1.6, 0.14);
  if (destello) void fogonazo(boca, '#ffa04a', 35, 0.2);
  soltar(boca, { color: '#ffb35a', n: 16, fuerza: 5, vida: 0.25, tam: 0.09, hacia: a.clone().sub(boca).normalize() });
  soltar(boca, { color: '#b8b0a8', n: 14, fuerza: 1.2, sube: 0.4, vida: 1.2, tam: 0.2, hasta: 0.9, alfa: 0.4, humo: true });
}
/** Disparo de pólvora: fogonazo, humo y la bala de su arma. */
function disparar(l: Luchador, mano: 'r' | 'l', a: THREE.Vector3, destello = true) {
  const boca = l.hueso(`punta_${mano}`), [vuela, rapidez, balas = 1] = POLVORA[l.u.heroe.id];
  for (let i = 1; i < balas; i++) void espera(i * cadencia(l)).then(() => vuela(l.hueso(`punta_${mano}`), a, rapidez)); // un solo fogonazo por ráfaga, por la fotosensibilidad
  polvora(boca, a, destello);
  return vuela(boca, a, rapidez);
}
/** Tajo solar: mientras Balduino apunta, la luz se recoge a lo largo de la hoja, y en el golpe salta en chispas de sol. */
async function encender(l: Luchador, da: number) {
  const hoja = () => l.hueso('punta_r').lerp(l.hueso('hand_r'), Math.random() * 0.85);
  await hasta(da, -0.6);
  await cadaCuadro(() => { soltar(hoja(), { color: '#ffd06a', n: 3, fuerza: 0.35, sube: 0.3, vida: 0.5, tam: 0.1, radio: 0.08 }); return mundo.t > da; });
  for (let i = 0; i < 6; i++) soltar(hoja(), { color: i % 2 ? '#fff0b0' : '#ffb84a', n: 14, fuerza: 3, sube: 0.6, vida: 0.7, tam: 0.09, peso: 4, radio: 0.1 });
}
/** Dónde empieza el segundo golpe del que ataca, si lo hay. */
const segundo = (evs: Evento[], l: Luchador) => evs.findIndex((e, i) => i > 0 && e.tipo === 'golpe' && e.de === l.u.n && !e.reflejo);
async function basico(l: Luchador, a: Luchador, evs: Evento[]) {
  const { alcance } = l.ficha, id = l.u.heroe.id;
  if (alcance && l.raiz.position.distanceTo(a.raiz.position) <= alcance + 0.05) { /* repite el ataque: ya está a su lado */ }
  else if (id === 'tercio') { // cala la pica y echa a andar poco a poco, que pesa
    l.animar('cala');
    void l.mirar(a.raiz.position);
    await espera(QUIETO);
    await l.correr(a.raiz.position, alcance!, 1, PRIMERO);
  } else if (id === 'capitan' || id === 'guillermo') { // desenvainan antes de echar a correr
    l.animar('desenvaina');
    void l.mirar(a.raiz.position);
    await espera(0.85);
    await l.correr(a.raiz.position, alcance!);
  } else if (alcance) await l.correr(a.raiz.position, alcance); else if (id !== 'dama' && id !== 'isabel') await l.mirar(a.raiz.position);
  let inicio = mundo.t;
  l.animar('ataque');
  if (id === 'momia') {
    await hasta(inicio, IMPACTO, evs);
    void morder(l, a, inicio);
    await aplicar(evs, l, true);
    if (a.caido) return hasta(inicio, 1.2); // ya no queda a quien dar el segundo bocado
  } else if (alcance) {
    const [suya, parte] = arma(l), mano = id === 'musashi' && (evs[0] as Golpe).otra ? 'l' : suya, impacto = l.ficha.impacto ?? IMPACTO; // la otra espada de Musashi
    void espera(impacto - 0.3).then(() => l.blandir(mano, color(l), 0.5, parte));
    if (id === 'balduino') void encender(l, inicio + impacto);
    await hasta(inicio, impacto, evs);
    const otra = segundo(evs, l);
    if (otra > 0) { // un ataque de varios golpes, como el de Tomoe, o los dos de Hércules
      const enlaza = id === 'hercules' && espera(inicio + REMATE.sale - mundo.t).then(() => { // sin esperar a los efectos del primero, o se perdería la inercia
        inicio = mundo.t - impacto + REMATE.da;
        l.animar('remate');
        void espera(REMATE.da - 0.25).then(() => l.blandir(mano, color(l), 0.45, parte));
      });
      await aplicar(evs.slice(0, otra), l);
      evs = evs.slice(otra);
      soltar(l.pecho(), { color: color(l), n: 20, fuerza: 2, vida: 0.6, tam: 0.14, radio: 0.5 });
      if (enlaza) await enlaza;
      else {
        inicio = mundo.t - 0.3;
        l.animar('ataque', 0.3);
        void l.blandir(mano, color(l), 0.5, parte);
      }
      await hasta(inicio, impacto, evs);
    }
  } else if (id === 'dama') {
    return estrellar(l, a, evs, inicio);
  } else if (id === 'isabel') {
    const barras = [l, ...companeros(l)].map((x) => x.barras).filter((b) => b.visible);
    for (const b of barras) b.visible = false; // taparían el brazo, que va paralelo al suelo
    await cetroDeLuz(l, a, evs, inicio, l.hueso('upperarm_r').y);
    for (const b of barras) b.visible = true;
    return;
  } else if (id === 'zeus') {
    await hasta(inicio, IMPACTO, evs);
    void arrojarRayo(l, a);
  } else if (id === 'baronrojo') {
    return rafaga(l, a, evs, inicio);
  } else if (id === 'marine') { // rodilla en tierra, una bala por golpe
    const golpes = evs.flatMap((e, i) => (e.tipo === 'golpe' && e.de === l.u.n && !e.reflejo ? [i] : []));
    let dichos = Promise.resolve();
    for (const [n, i] of golpes.entries()) {
      const tanda = evs.slice(n ? i : 0, golpes[n + 1]);
      await espera(inicio + (RAFAGA[n] ?? RAFAGA[2]) - mundo.t);
      adelantar(tanda);
      const bala = disparar(l, 'r', a.pecho(), !n); // un solo fogonazo por ráfaga, por la fotosensibilidad
      dichos = Promise.all([dichos, bala]).then(() => aplicar(tanda, l));
    }
    await dichos;
    if (golpes.length) evs = []; // ya los ha aplicado con cada bala
  } else if (l.serpientes) {
    await lanzarVibora(l, a, evs, inicio);
    evs = []; // ya los ha aplicado al morder
  } else {
    await espera(inicio + (l.ficha.impacto ?? IMPACTO) - mundo.t);
    const otra = segundo(evs, l);
    adelantar(otra > 0 ? evs.slice(0, otra) : evs);
    const sale = ARCO.includes(id) ? l.hueso('punta_l') : BACULO.includes(id) || id === 'ninja' ? l.hueso('punta_r') : l.hueso('head').add(v3(Math.sin(l.raiz.rotation.y) * 0.2, 0.05, 0));
    if (ARCO.includes(id) || id === 'ninja') await flecha(sale, a.pecho(), id === 'ninja' ? 24 : 17, 0, id === 'ishtar');
    else if (POLVORA[id]) {
      const mano = id === 'lezo' ? 'l' : 'r'; // su brazo derecho no se mueve
      await disparar(l, mano, a.pecho());
      if (otra > 0) { // otro golpe del mismo ataque: vuelve a disparar sin bajar el brazo
        await aplicar(evs.slice(0, otra), l);
        evs = evs.slice(otra);
        const antes = (l.ficha.impacto ?? IMPACTO) - 0.3;
        inicio = mundo.t - antes;
        l.animar('ataque', antes);
        await espera(0.3);
        adelantar(evs);
        await disparar(l, mano, a.pecho());
      }
    }
    else await orbe(sale, a.pecho(), color(l), BACULO.includes(id) ? 0.9 : 0.6);
  }
  await aplicar(evs, l);
  await espera(inicio + (l.recula ? 0.86 : l.duracion('ataque') * 0.82) - mundo.t); // el que recula sale de la estocada antes de que «ataque» empiece a levantar la pica
}

const REMATE = { sale: 1.34, da: 1.21 }; // el segundo clavazo de Hércules: el segundo de «ataque» en que empieza y el de «remate» en que da, los de animar.py
const OTRO_BOCADO = 1.5; // cuándo vuelve a morder la momia: el mismo segundo que en animar.py
/** Mordisco de la momia: estalla en verde al cerrar la boca, el vapor se le pega mientras aguanta y salpica al arrancar. El segundo bocado solo se ve: el daño ya está hecho. */
async function morder(l: Luchador, a: Luchador, inicio: number) {
  const verde = '#7dff4a', boca = () => l.hueso('mandibula').lerp(a.pecho(1.45), 0.35), p = boca();
  void alAire('DESTELLO', p, verde, 0.5, 2.6, 0.22);
  void alAire('ONDA', p, verde, 0.3, 1.7, 0.3, 0.7);
  void fogonazo(p, verde, 24, 0.35);
  soltar(p, { color: verde, n: 34, fuerza: 5, vida: 0.5, tam: 0.1, peso: 7, freno: 1.5 });
  await cadaCuadro(() => {
    soltar(boca(), { color: '#4f9a34', n: 1, fuerza: 0.5, sube: 0.9, vida: 0.9, tam: 0.22, hasta: 0.7, alfa: 0.4, humo: true, radio: 0.3 });
    soltar(l.pecho(1.3), { color: verde, n: 1, fuerza: 0.4, sube: 0.8, vida: 0.6, tam: 0.12, radio: 0.4 });
    return mundo.t > inicio + 1.08;
  });
  soltar(boca(), { color: verde, n: 26, fuerza: 4, sube: 1.5, vida: 0.6, tam: 0.11, peso: 9, hacia: l.pecho().sub(a.pecho()).normalize() });
  await espera(inicio + OTRO_BOCADO - mundo.t);
  if (a.caido || l.caido) return; // un golpe devuelto puede tumbarla a ella
  a.encajar(false);
  void alAire('DESTELLO', boca(), '#ff9a4a', 0.3, 1.3, 0.16);
  soltar(boca(), { color: verde, n: 16, fuerza: 3, vida: 0.5, tam: 0.1, peso: 7 });
}

/** La luz baja del cielo hasta los pies de `x` y se queda un momento sobre él. La promesa acaba cuando llega al suelo. */
async function caeLuz(x: Luchador, c: string, ancho: number, dura: number) {
  const p = suelo(x).clone(), cielo = v3(p.x, 9, p.z);
  let k = 0;
  void haz(() => cielo, () => v3(p.x, 9 * (1 - k * k), p.z), c, 0.4 * ancho, 0, 0.4);
  await durante(0.18, (q) => { k = q; });
  void columna(p, c, ancho, 9, dura);
  void columna(p, '#fffdf2', 0.4 * ancho, 9, 0.8 * dura);
  void enSuelo('HALO', p, c, 1.6 * ancho, 3.2 * ancho, dura, 0, 0.8);
  void fogonazo(x.pecho(1.8), c, 40 * ancho, 0.8 * dura);
  const fin = mundo.t + 0.7 * dura;
  void cadaCuadro(() => { soltar(v3(p.x, 1.5 + 2.5 * Math.random(), p.z), { color: '#fff0c4', n: 1, fuerza: 0.2, sube: -1.6, vida: 1, tam: 0.07, freno: 0.3, radio: 0.7 * ancho }); return mundo.t > fin; });
}

/** Plegaria de la Dama de Elche: estrella el cuenco contra el suelo, señala al rival mientras le cae la luz y otro cuenco le nace en las manos. Los tiempos son los de su «ataque» en animar.py. */
async function estrellar(l: Luchador, a: Luchador, evs: Evento[], t: number) {
  const SUELTA = 0.66, ROMPE = 0.8, frente = v3(Math.sin(l.raiz.rotation.y), 0, Math.cos(l.raiz.rotation.y)), TAM = 1.5; // desde la cámara, a su tamaño no se distinguiría
  await hasta(t, SUELTA);
  const mano = l.hueso('arma'), cae = mano.clone().addScaledVector(frente, 0.35).setY(0);
  l.vuelo = (sitio, giro) => {
    const k = Math.min(1, (mundo.t - t - SUELTA) / (ROMPE - SUELTA));
    sitio.lerpVectors(mano, cae, k);
    giro.premultiply(new THREE.Quaternion().setFromAxisAngle(v3(frente.z, 0, -frente.x), 0.7 * k));
    l.arma(1 + (TAM - 1) * k);
  };
  await hasta(t, ROMPE);
  l.vuelo = null;
  l.arma(0.001);
  romperCuenco(cae, frente, TAM);
  suena('ceramica');
  polvo(cae, 7, 1.4);
  soltar(cae.setY(0.1), { color: '#ffd98a', n: 16, fuerza: 2.2, sube: 1, vida: 0.45, tam: 0.07, peso: 7 });
  await hasta(t, 0.88);
  const senala = (l.senala = { a: a.pecho(1.3), k: 0 }), suave = THREE.MathUtils.smoothstep;
  void cadaCuadro(() => {
    senala.k = suave(mundo.t - t, 0.88, 1.5) * (1 - suave(mundo.t - t, 2.06, 2.42));
    if (mundo.t - t < 2.42) return false;
    l.senala = null;
    return true;
  });
  await hasta(t, 1.4);
  const luz = caeLuz(a, color(l), 0.75, 0.9);
  await hasta(t, 1.58, evs);
  await luz;
  void enSuelo('ONDA', suelo(a), color(l), 0.4, 3, 0.45);
  const efectos = aplicar(evs, l);
  await hasta(t, 2.15);
  void desvanecerCuenco(0.4);
  await hasta(t, 2.5);
  soltar(l.hueso('arma').add(v3(0, 0.07, 0)), { color: '#ffe9b8', n: 14, fuerza: 0.6, vida: 0.5, tam: 0.08, radio: 0.12 });
  await durante(0.25, (k) => l.arma(Math.max(0.001, k)));
  await efectos;
  await hasta(t, 2.85);
}

/** Mandato real de Isabel: la luz se junta en el rubí del cetro, que apunta al rival y lo deja señalado. Los tiempos son los de «ataque» e «isabel1» en animar.py. */
async function cetroDeLuz(l: Luchador, a: Luchador, evs: Evento[], t: number, alto = 1.8) {
  const c = color(l), rubi = () => l.hueso('punta_r'), senala = (l.senala = { a: a.pecho(alto), k: 0 }), suave = THREE.MathUtils.smoothstep;
  void durante(1.75, () => { senala.k = suave(mundo.t - t, 0.4, 0.64) * (1 - suave(mundo.t - t, 1.3, 1.7)); }).then(() => { l.senala = null; });
  await hasta(t, 0.2);
  void cadaCuadro(() => { const p = v3().randomDirection().multiplyScalar(0.55); soltar(rubi().add(p), { color: c, n: 2, fuerza: 2.2, vida: 0.24, tam: 0.08, hacia: p.negate().normalize(), radio: 0.02 }); return mundo.t > t + 0.6; });
  await hasta(t, 0.66);
  suena('luz');
  await hasta(t, 0.8);
  chispas(a.pecho(), l, 22);
  void alAire('HALO', a.pecho(), c, 0.6, 1.9, 0.5);
  void enSuelo('CRUZ', suelo(a), c, 1.1, 2.1, 1.1, 0.06);
  await aplicar(evs, l);
  await hasta(t, 1.6);
}

const TRAZA = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.045, 1.1).translate(0, 0, 0.55), new THREE.MeshBasicMaterial({ color: '#ffa22a', toneMapped: false })); // opaca: un rastro de luz no se ve sobre un suelo claro
/** Los disparos de su triplano: balas a pares que salpican donde dan. Un solo fogonazo por ráfaga, por la fotosensibilidad. */
function ametrallar(cae: THREE.Vector3, lado: number, destello: boolean, tierra = false) {
  const sale = bocaTriplano(lado);
  if (destello) void fogonazo(sale, '#ffa04a', 30, 0.2);
  soltar(sale, { color: '#ffb35a', n: 7, fuerza: 5, vida: 0.16, tam: 0.16, hacia: cae.clone().sub(sale).normalize() });
  const bala = TRAZA.clone();
  bala.position.copy(sale);
  bala.lookAt(cae);
  scene.add(bala);
  return durante(sale.distanceTo(cae) / RAPIDEZ.ametralladora, (k) => bala.position.lerpVectors(sale, cae, k)).then(() => {
    scene.remove(bala);
    if (tierra) { polvo(cae, 8, 2.4); soltar(cae, { color: '#6e655b', n: 9, fuerza: 1.6, sube: 3, vida: 0.5, tam: 0.13, hasta: 0.05, peso: 11, humo: true, alfa: 1 }); }
    soltar(cae, { color: '#ffd08a', n: 8, fuerza: 3, sube: 1.4, vida: 0.3, tam: 0.1, peso: 8 });
  });
}
/** Aparece a los mandos del triplano, que recorre `sitio` en `dura` segundos, y al salir de la pantalla lo devuelve a su puesto, aún sin mostrarlo. */
async function pilotar(l: Luchador, dura: number, sitio: (k: number) => THREE.Vector3, alabeo: (k: number) => number, dispara?: () => void) {
  const t = mundo.t;
  suena('avion', { ritmo: mundo.velocidad });
  l.animar('pilota');
  l.arma(0.001); // el mapa se queda en tierra
  void l.desvanecer(false, 0.03);
  await cadaCuadro((dt) => {
    const k = (mundo.t - t) / dura;
    l.barras.visible = false;
    volar(sitio(k), sitio(k + 0.02), alabeo(k), dt, l);
    dispara?.();
    return k >= 1;
  });
  retirarTriplano();
  l.raiz.visible = false;
  l.raiz.position.copy(l.casa);
  l.raiz.rotation.set(0, l.giro, 0);
  l.raiz.scale.setScalar(1);
  l.arma(1);
}
const humareda = (l: Luchador) => soltar(l.pecho(1), { color: '#d8d2c8', n: 22, fuerza: 1.6, sube: 0.6, vida: 0.8, tam: 0.4, hasta: 1, alfa: 0.4, humo: true, radio: 0.4 });

/** Señala al rival y se desvanece; su triplano cruza el fondo de lado a lado, con él a los mandos, y suelta una ráfaga por golpe. */
async function rafaga(l: Luchador, a: Luchador, evs: Evento[], t: number) {
  const s = l.u.bando ? -1 : 1, p = suelo(a).clone(), tapan = companeros(l).filter((x) => x.barras.visible), suave = THREE.MathUtils.smoothstep;
  for (const x of [l, ...tapan]) x.barras.visible = false; // taparían el brazo
  const senala = (l.senala = { a: a.pecho(l.hueso('upperarm_r').y), k: 0 });
  await cadaCuadro(() => { senala.k = suave(mundo.t - t, 0.3, 0.55); return mundo.t > t + 0.95; });
  humareda(l);
  await l.desvanecer(true);
  l.senala = null;
  for (const x of tapan) x.barras.visible = true;
  const t1 = mundo.t, vuelo = pilotar(l, 1.5, (k) => v3(p.x + s * (16 * k - 10.5), 2.8 + 7 * (k - 0.6) ** 2, -4 - 0.8 * k), (k) => s * (0.3 + 0.25 * suave(k, 0.5, 1)));
  const golpes = evs.flatMap((e, i) => (e.tipo === 'golpe' && e.de === l.u.n && !e.reflejo ? [i] : []));
  let dichos = Promise.resolve();
  for (const [n, i] of golpes.entries()) {
    const tanda = evs.slice(n ? i : 0, golpes[n + 1]);
    await hasta(t1, 0.35 + 0.17 * n, tanda);
    for (const b of [1, 2]) void espera(b * 0.055).then(() => ametrallar(a.pecho(0.6 + 0.4 * b), b % 2 ? 1 : -1, false));
    const bala = ametrallar(a.pecho(), -1, !n);
    dichos = Promise.all([dichos, bala]).then(() => aplicar(tanda, l));
  }
  if (!golpes.length) await aplicar(evs, l);
  await Promise.all([dichos, vuelo]);
  if (l.caido) return; // un reflejo puede derribarlo en pleno vuelo
  l.descansar();
  humareda(l);
  await l.desvanecer(false);
}

/** El rayo salta de la mano de Zeus al rival, y otro nace en su puño. */
async function arrojarRayo(l: Luchador, a: Luchador) {
  const mano = l.hueso('hand_r'), pecho = a.pecho();
  l.arma(0.001);
  void haz(() => mano, () => pecho, '#ffd75a', 0.28, 0.32, 0.3);
  void alAire('DESTELLO', mano, '#ffe9a0', 0.4, 1.6, 0.2);
  await espera(0.75);
  void alAire('DESTELLO', l.hueso('hand_r'), '#ffe9a0', 0.3, 1.2, 0.25);
  l.arma(1);
}

/** Una víbora sale de la cabellera de Medusa, le recorre el brazo, se encoge en su mano y salta con la boca abierta a morder al rival en el pecho. */
async function lanzarVibora(l: Luchador, a: Luchador, evs: Evento[], inicio: number) {
  const vibora = sueltas.vibora, frente = a.pecho().sub(l.pecho()).setY(0).normalize(), presa = a.pecho(1.3).addScaledVector(frente, -0.16);
  const curva = (p: THREE.Vector3[]) => new THREE.CatmullRomCurve3(p, false, 'centripetal'), { lerp, smoothstep } = THREE.MathUtils;
  const brazo = () => curva([l.hueso('head').add(v3(0, 0.1, 0)), l.hueso('upperarm_l').add(v3(0, 0.12, 0)), l.hueso('lowerarm_l').add(v3(0, 0.08, 0)), l.hueso('middle_01_l').add(v3(0, 0.05, 0))]);
  /** La víbora entera en el aire: entre dos posturas, con el morro en `morro` y la cola vencida por su peso (`cae`). */
  const postura = (de: [number, number][], hacia: [number, number][], k: number, morro: THREE.Vector3, cae = 0) => de.map(([atras, alto], i) => {
    const d = lerp(atras, hacia[i][0], k);
    return morro.clone().addScaledVector(frente, -d).add(v3(0, lerp(alto, hacia[i][1], k) - cae * d * d, 0));
  });
  const LARGO = 1.55, FINA = 0.5, { contraida, desplegada, ataque, cierre } = VUELO; // sale del pelo con el grosor de las demás y crece por el brazo
  const mano = () => l.hueso('middle_01_l').addScaledVector(frente, 0.32).add(v3(0, 0.35, 0)); // encogida, el cuerpo descansa en la palma
  await hasta(inicio, 0.18);
  await durante(0.27, (k) => { const c = brazo(); vibora.reptar(c, c.getLength() * k * (2 - k), { talla: FINA }); });
  await durante(0.13, (k) => {
    const c = brazo(), total = c.getLength(), largo = LARGO * FINA, en = postura(contraida, contraida, 0, mano());
    const p = curva(en.map((q, i) => c.getPointAt(Math.max(0, 1 - (largo * (1 - i / (en.length - 1))) / total)).lerp(q, k)));
    vibora.reptar(p, p.getLength(), { talla: Math.min(1, p.getLength() / LARGO) });
  });
  const volar = (p: THREE.Vector3[], resto = {}) => { // entre dos posturas el camino mengua: se estira hasta el largo del cuerpo para que quepa la cola
    const morro = p.at(-1)!, k = (LARGO + 0.01) / curva(p).getLength(), c = curva(p.map((q) => q.clone().sub(morro).multiplyScalar(k).add(morro)));
    vibora.reptar(c, c.getLength(), resto);
  };
  await durante(inicio + IMPACTO - 0.03 - mundo.t, () => volar(postura(contraida, contraida, 0, mano())));
  adelantar(evs);
  const sale = mano(), lejos = sale.distanceTo(presa);
  await durante(lejos / 7.5, (k) => {
    const morro = sale.clone().lerp(presa, k).add(v3(0, 0.05 * lejos * Math.sin(k * Math.PI), 0));
    volar(k < 0.35 ? postura(contraida, desplegada, k / 0.35, morro) : postura(desplegada, ataque, smoothstep(k, 0.35, 0.8), morro), { boca: smoothstep(k, 0.08, 0.45) });
  });
  soltar(presa, { color: '#9dff5a', n: 14, fuerza: 2, vida: 0.5, tam: 0.07, peso: 7 });
  const efectos = aplicar(evs, l);
  let fin: THREE.Vector3[] = [];
  await durante(0.45, (k) => { // cierra la boca y sacude, sin soltar la presa
    fin = postura(ataque, cierre, Math.min(1, k * 5), presa.clone().addScaledVector(frente, 0.05 - 0.07 * Math.sin(k * Math.PI * 3) ** 2), 0.3 * k * k);
    volar(fin, { boca: lerp(1, 0.3, Math.min(1, k * 6)) });
  });
  for (const p of fin.filter((_, i) => i % 3 === 1)) soltar(p, { color: '#7fae4a', n: 7, fuerza: 0.5, sube: 0.4, vida: 0.7, tam: 0.16, hasta: 0.5, alfa: 0.4, humo: true });
  await durante(0.25, (k) => volar(fin, { boca: 0.3, opacidad: 1 - k }));
  vibora.guardar();
  await efectos;
}

/** El que contragolpea devuelve su básico, una vez por ataque: en el sitio si le tiene al lado, o corriendo hasta él. */
async function contragolpear(grupo: Evento[][]) {
  const { u } = grupo[0][0] as Extract<Evento, { tipo: 'habilidad' }>, l = de(u), a = de((grupo[0][1] as Golpe).a);
  await l.mirar(a.raiz.position);
  for (const [anuncio, ...evs] of grupo) {
    await l.acabar();
    sonar(anuncio, unidades());
    l.flotar((anuncio as Extract<Evento, { tipo: 'habilidad' }>).nombre, '#ff9a7a', 'nota');
    await basico(l, a, evs);
  }
  await l.volver();
}

// ---- Habilidades especiales, por su id en src/reglas/heroes.ts ----

type Poder = (l: Luchador, a: Luchador, evs: Evento[]) => Promise<void>;
const companeros = (l: Luchador) => (campo.luchadores as Luchador[]).filter((x) => x !== l && x.u.bando === l.u.bando && !x.caido);
const suelo = (l: Luchador) => l.raiz.position;
/** A quiénes golpea `l` en esta jugada, sin repetir. */
const rivalesDe = (l: Luchador, evs: Evento[]) => [...new Set(evs.flatMap((e) => (e.tipo === 'golpe' && e.de === l.u.n && !e.reflejo ? [de(e.a)] : [])))];
/** Grietas en las losas que primero arden y luego quedan negras. */
function abrirGrietas(p: THREE.Vector3, brasa: string, tam: number) {
  void enSuelo('GRIETAS', p, '#070605', tam * 0.9, tam, 2.4, 0, 0.85);
  void enSuelo('GRIETAS', p, brasa, tam * 0.9, tam, 0.9);
}
/** Treinta y tres flechas repartidas entre los que reciben un golpe. */
/** Las flechas caen desde delante de los que las reciben, que es de donde las disparan. */
function lluvia(evs: Evento[]) {
  const metas = evs.filter((e) => e.tipo === 'golpe').map((e) => de(e.a));
  for (let i = 0; metas.length && i < 33; i++) {
    const x = metas[i % metas.length], m = suelo(x), delante = x.u.bando ? -3.4 : 3.4, fin = v3(m.x + (Math.random() - 0.5) * 1.5, 0.3, m.z + (Math.random() - 0.5) * 1.5);
    void espera(Math.random() * 0.7).then(async () => { await flecha(v3(fin.x + delante, 8, fin.z - 1), fin, 22, 1.6); polvo(fin, 1, 0.8); });
  }
}
/** Punto del suelo a `m` metros por delante. */
const frente = (l: Luchador, m: number) => suelo(l).clone().add(v3(Math.sin(l.raiz.rotation.y) * m, 0, Math.cos(l.raiz.rotation.y) * m));
/** Coloca el yunque con el cuerno hacia `giro`: el de la fragua, sobre su tocón, o el que cae del cielo, más grande y apoyado en el suelo. */
function ponerYunque(p: THREE.Vector3, giro: number, cae: 0 | 1) {
  tocon.visible = barra.visible = !cae;
  acero.emissiveIntensity = 0;
  yunque.scale.setScalar(cae ? 2.1 : 1);
  yunque.position.copy(p).setY(cae ? 9 : -0.95);
  yunque.rotation.y = giro;
  yunque.visible = true;
}
/** El yunque se deshace en brasas. */
async function fundirYunque(dura: number) {
  const e = yunque.scale.x, y = yunque.position.y, de = acero.emissiveIntensity;
  await durante(dura, (k) => {
    acero.emissiveIntensity = de + (1.6 - de) * k;
    yunque.scale.setScalar(e * (1 - 0.9 * k * k));
    yunque.position.y = y * (1 - 0.9 * k * k);
    soltar(yunque.position.clone().setY(0.5), { color: '#ff8a2a', n: 3, fuerza: 0.8, sube: 1.2, vida: 0.7, tam: 0.12, radio: 0.3 });
  });
  yunque.visible = false;
}
/** Chispas del hierro al rojo, que saltan hacia fuera y caen. */
const chispas = (p: THREE.Vector3, l: Luchador, n: number) => {
  soltar(p, { color: '#ffd9a0', n, fuerza: 5, sube: 2, vida: 0.55, tam: 0.07, peso: 9 });
  soltar(p, { color: color(l), n: n / 2, fuerza: 3, sube: 2.4, vida: 0.7, tam: 0.12, peso: 6 });
};
const PODERES: Record<string, Poder> = {
  // Carga de Qadesh: llama al carro con el arco y se desvanece, entra montado por detrás de los suyos, atraviesa al rival y se pierde fuera de la pantalla.
  async ramses(l, a, evs) {
    const t0 = mundo.t, s = l.u.bando ? -1 : 1, { casa } = l, calle = l.u.bando ? -4.8 : -4, meta = a.casa; // la calle pasa por el fondo, detrás de su equipo
    const via = recorrido([[1.1, -14 * s, calle], [2, -5.2 * s, calle], [2.9, meta.x, meta.z - 0.5], [4, 15 * s, meta.z]]);
    l.animar('ramses');
    l.barras.visible = false; // taparía el arco en alto
    const golpes = hasta(t0, 2.9, evs).then(() => aplicar(evs, l));
    void espera(2.55).then(() => l.blandir('r', color(l), 0.5));
    await hasta(t0, 0.75);
    subir(casa, '#ffd98a', 26, 0.5);
    await l.desvanecer(true);
    void l.desvanecer(false, 0.05);
    await cadaCuadro(() => {
      const t = mundo.t - t0, r = via.rumbo(t);
      carro.llevar(via.en(t), r).getWorldPosition(l.raiz.position);
      l.raiz.rotation.y = Math.atan2(r.x, r.z);
      return t > 4;
    });
    carro.retirar();
    l.raiz.position.copy(casa);
    l.raiz.rotation.y = l.giro;
    if (!l.caido) { subir(casa, '#ffd98a', 26, 0.5); await l.desvanecer(false); }
    await golpes;
  },
  // Contra los gigantes: toma por uno al molino que se levanta tras el rival, lo reta y se desvanece; vuelve sobre Rocinante lanza en ristre, alancea al rival al pasar y el encontronazo lo echa a él hacia atrás.
  async quijote(l, a, evs) {
    const t0 = mundo.t, s = l.u.bando ? -1 : 1, { casa } = l, calle = l.u.bando ? -4.8 : -4, meta = a.casa; // la calle pasa por el fondo, detrás de su equipo
    const SALE = 1.35, MONTA = 1.7, HIERE = 3.44, CAE = 4.35, FIN = 4.75; // los mismos tiempos que su gesto en animar.py
    const fondo = Math.min(...campo.luchadores.filter((x) => x.u.bando !== l.u.bando).map((x) => x.casa.z)); // el molino sale detrás de todos, para no tapar a nadie
    const lado = meta.z - 0.85 * s; // la lanza va a su derecha, así que deja al rival a ese lado
    const via = recorrido([[MONTA, -14 * s, calle], [2.6, -5.4 * s, calle + (lado - calle) * 0.3], [HIERE, meta.x - 2 * s, lado], [HIERE + 0.2, meta.x, lado], [FIN, 14 * s, lado]]);
    void l.mirar(suelo(a));
    l.animar('quijote');
    l.barras.visible = false; // taparía la lanza en alto
    const golpes = hasta(t0, HIERE, evs).then(() => aplicar(evs, l));
    await hasta(t0, 0.1);
    const derribar = levantarMolino(v3(meta.x + 0.6 * s, 0, fondo - 2), -0.3 * s);
    await hasta(t0, SALE);
    subir(casa, '#ffe6b0', 26, 0.5);
    await l.desvanecer(true);
    await hasta(t0, MONTA + 0.04);
    void l.desvanecer(false, 0.05).then(() => { l.barras.visible = false; });
    const caida = hasta(t0, CAE).then(derribar); // cuando él ya ha salido de la pantalla
    await cadaCuadro(() => {
      const t = mundo.t - t0, silla = rocinante.llevar(via.en(t), via.rumbo(t));
      silla.getWorldPosition(l.raiz.position);
      silla.getWorldQuaternion(l.raiz.quaternion);
      return t > FIN;
    });
    rocinante.retirar();
    l.raiz.position.copy(casa);
    l.raiz.rotation.set(0, l.giro, 0);
    if (!l.caido) { subir(casa, '#ffe6b0', 26, 0.5); await l.desvanecer(false); }
    await Promise.all([golpes, caida]);
  },
  // Tercer Ejército: manda avanzar y se desvanece; llega su Sherman con él asomado a la escotilla y, ya parado, señala al rival; la torreta gira hacia él, baja el cañón, dispara y se retira marcha atrás.
  async patton(l, a, evs) {
    const t0 = mundo.t, s = l.u.bando ? -1 : 1, { casa } = l, rumbo = (s * Math.PI) / 2, meta = suelo(a), alto = v3(-4.9 * s, 0, l.u.bando ? -5.2 : -4.3);
    const LLEGA = 0.9, PARA = 3.2, FUEGO = 5.05, VUELVE = 6.4, FIN = 8.4, LEJOS = 8.2; // los mismos tiempos que su gesto en animar.py
    const giro = Math.atan2(meta.x - alto.x, meta.z - alto.z) - rumbo, baja = Math.atan2(1.92 - a.pecho(1).y, meta.distanceTo(alto)); // el cañón cuelga a 1,92 m
    // El peso: casco y torreta van colgados de un muelle, así que cabecean al frenar, al arrancar y con el culatazo, y tardan en asentarse.
    const casco = { x: 0, v: 0 }, torre = { x: 0, v: 0 }, canon = { x: 0, v: 0 };
    const muelle = (m: { x: number; v: number }, meta: number, w: number, freno: number, dt: number) => { m.v += (w * w * (meta - m.x) - 2 * freno * w * m.v) * dt; m.x += m.v * dt; };
    let antes = LLEGA, disparado = false;
    const llevar = (t: number) => {
      const llega = Math.min(1, (t - LLEGA) / (PARA - LLEGA)), sale = Math.max(0, (t - VUELVE) / (FIN - VUELVE)), tras = Math.max(0, t - FUEGO);
      const lejos = LEJOS * ((1 - llega) ** 2 + sale ** 2) + 0.12 * Math.min(1, tras * 6), empuje = -2 * LEJOS * (llega < 1 ? (PARA - LLEGA) ** -2 : sale > 0 ? (FIN - VUELVE) ** -2 : 0); // frena y acelera sin tirones; el disparo lo arrastra un palmo
      if (tras && !disparado) { disparado = true; casco.v += 0.42; }
      const baches = llega < 1 || sale > 0 ? 0.012 * Math.sin(lejos * 2.6) : 0;
      for (; antes < t; antes += 0.01) {
        muelle(casco, 0.013 * empuje + baches, 5.5, 0.2, 0.01);
        muelle(torre, giro * (THREE.MathUtils.clamp((antes - 3.3) / 0.9, 0, 1) - THREE.MathUtils.clamp((antes - VUELVE - 0.3) / 1.5, 0, 1)), 11, 0.35, 0.01); // gira a velocidad fija: arranca tarde y se pasa un poco al parar
        muelle(canon, antes > 4.3 && antes < VUELVE ? baja : 0, 9, 0.7, 0.01); // con la torreta ya quieta
      }
      const p = llevarTanque(v3(alto.x - s * lejos, 0, alto.z), rumbo, torre.x, canon.x, casco.x, 0.34 * Math.min(1, tras * 14) * Math.exp(-tras * 3));
      l.raiz.position.copy(p);
      l.raiz.rotation.y = rumbo + (t < VUELVE ? giro * THREE.MathUtils.smoothstep(t, 2.9, 3.5) : torre.x); // se vuelve hacia el rival antes que la torreta
    };
    l.animar('patton');
    l.barras.visible = false;
    const golpes = hasta(t0, FUEGO, evs).then(async () => {
      const boca = bocaTanque(), blanco = a.pecho(1), hacia = blanco.clone().sub(boca).normalize();
      void alAire('DESTELLO', boca, '#ffd08a', 0.6, 3, 0.16);
      void fogonazo(boca, '#ffa04a', 60, 0.25);
      soltar(boca, { color: '#ffb35a', n: 34, fuerza: 8, vida: 0.28, tam: 0.18, hacia });
      soltar(boca, { color: '#b8b0a8', n: 34, fuerza: 3, sube: 0.5, vida: 1.6, tam: 0.35, hasta: 1.6, alfa: 0.4, humo: true, hacia });
      polvo(v3(boca.x, 0, boca.z), 14, 2.6);
      await balazo(boca, blanco, RAPIDEZ.tanque, 2.2);
      explotar(l, a, color(l));
      polvo(meta, 20, 3.4);
      soltar(v3(meta.x, 0.15, meta.z), { color: '#6e655b', n: 26, fuerza: 3.4, sube: 3.4, vida: 0.9, tam: 0.12, hasta: 0.08, peso: 11, freno: 0.5, humo: true, alfa: 1 });
      avisarTurnos();
      await aplicar(evs, l);
    });
    void hasta(t0, VUELVE).then(() => { // acelera el motor para irse
      suena('tanque');
      soltar(v3(alto.x - 2.6 * s, 0.9, alto.z), { color: '#4a4642', n: 22, fuerza: 1.2, sube: 0.7, vida: 1.5, tam: 0.3, hasta: 1.3, alfa: 0.4, humo: true, radio: 0.4 });
    });
    await hasta(t0, 0.72);
    subir(casa, '#ffd06a', 22, 0.5);
    await l.desvanecer(true, 0.26);
    void l.desvanecer(false, 0.03);
    await cadaCuadro(() => {
      l.barras.visible = false;
      const t = mundo.t - t0;
      llevar(t);
      return t > FIN - (l.u.bando ? 0 : 0.4); // por la izquierda sale antes del encuadre
    });
    retirarTanque();
    l.raiz.position.copy(casa);
    l.raiz.rotation.y = l.giro;
    if (!l.caido) { l.descansar(); subir(casa, '#ffd06a', 22, 0.5); await l.desvanecer(false); }
    await golpes;
  },
  // Día D: estudia el mapa, lo dobla y da la orden con el puño; una lancha encalla junto a los suyos, deja caer la rampa y tres marines salen agachados y disparando a todos los rivales.
  async eisenhower(l, _a, evs) {
    const t = mundo.t, metas = rivalesDe(l, evs), LLEGA = 2; // cuando alza el puño, en animar.py
    l.animar('eisenhower');
    void abrirMapa((n) => l.hueso(n));
    await hasta(t, LLEGA);
    suena('silbato');
    void hasta(t, LLEGA + 0.5).then(() => suena('chapoteo'));
    void hasta(t, LLEGA + RAMPA).then(() => suena('cadenas'));
    void hasta(t, LLEGA + GOLPE).then(() => suena('madera'));
    let tiros = 0;
    const lancha = desembarcar(l.u.bando ? -1 : 1, (boca) => {
      if (!metas.length) return;
      const x = metas[tiros % metas.length], p = x.pecho(0.7).add(v3(0, 0.3 * Math.random() - 0.15, 0.3 * Math.random() - 0.15));
      if (tiros++ % 3) soltar(boca, { color: '#ffb35a', n: 5, fuerza: 3, vida: 0.12, tam: 0.06, hacia: p.clone().sub(boca).normalize() }); // un fogonazo de cada tres, por la fotosensibilidad
      else polvora(boca, p);
      void trazadora(boca, p, RAPIDEZ.garand).then(() => soltar(p, { color: '#ffd08a', n: 6, fuerza: 2.4, vida: 0.25, tam: 0.06 }));
    });
    await hasta(t, LLEGA + FUEGO + 0.1, evs);
    avisarTurnos();
    await repartir(l, evs, () => {});
    await lancha;
  },
  // ¡Podemos hacerlo!: la grúa le baja un panel de ala, lo remacha, cuelga la remachadora y alza el brazo como en el cartel. Los tiempos, en animar.py
  async rosie(l, _a, evs) {
    const t = mundo.t, c = color(l), p = suelo(l).clone();
    l.animar('rosie');
    suena('cadenas');
    const panel = bajarPanel(l, 0.95);
    for (let i = 0; i < 4; i++) {
      await hasta(t, 1.31 + 0.32 * i);
      panel.remachar(l.hueso('punta_r'));
      suena('remache');
    }
    await hasta(t, 2.55);
    suena('cadenas');
    void panel.llevar(0.95);
    await hasta(t, 4.1, evs);
    void alAire('DESTELLO', l.hueso('hand_r'), c, 0.4, 2.2, 0.5);
    void enSuelo('ONDA', p, c, 0.5, 8, 0.8);
    subir(p, '#ffd76a', 24, 0.7);
    avisarTurnos();
    await repartir(l, evs, (x) => { void columna(suelo(x), c, 0.5, 7, 1.1); });
    await hasta(t, 6);
  },
  // Salto de isla en isla: señala el blanco y la sombra del bombardero cruza el campo soltando una ristra de bombas, una por rival, que recibe lo suyo cuando estalla. La del blanco lo daña; las demás solo sacuden y queman.
  async macarthur(l, a, evs) {
    const t = mundo.t, x = rivalesDe(l, evs)[0] ?? a, s = l.u.bando ? -1 : 1, PRIMERA = 2.1, CADA = 0.36, TARDA = 0.9; // no más de tres fogonazos por segundo, por la fotosensibilidad
    // Caen en el orden en que el avión pasa por encima, detrás de cada uno: así el fuego no tapa cómo encaja el golpe.
    const metas = (campo.luchadores as Luchador[]).filter((y) => y.u.bando !== l.u.bando && !y.caido).sort((y, z) => s * (suelo(y).x - suelo(z).x));
    const caen = metas.map((y) => ({ y: y as Luchador | null, p: suelo(y).clone().add(v3(-0.5 * s, 0, -0.55)) }));
    for (const d of [1.8, -1.5]) if (caen.length < 3) caen[d > 0 ? 'push' : 'unshift']({ y: null, p: suelo(x).clone().add(v3(d * s, 0, -0.9)) }); // con pocos rivales, las que faltan dan en el suelo
    const medio = caen.reduce((n, { p }) => n + p.x / caen.length, 0), FIN = PRIMERA + CADA * (caen.length - 1);
    void l.mirar(suelo(x));
    l.animar('macarthur');
    void hasta(t, 0.3).then(async () => { // va por el centro del campo cuando cae la primera
      suena('avion', { ritmo: 0.85 * mundo.velocidad });
      sombraAvion.visible = true;
      sombraAvion.rotation.y = s > 0 ? 0 : Math.PI;
      await durante(3.6, (k) => { sombraAvion.position.set(medio + s * 15 * (2 * k - 1), 0.035, suelo(x).z - 0.4); });
      sombraAvion.visible = false;
    });
    const suyos = (y: Luchador) => evs.filter((e) => 'a' in e && e.a === y.u.n);
    const estallan = caen.map(({ y, p }, i) => hasta(t, PRIMERA + i * CADA - TARDA).then(async () => {
      const bomba = bombas[i], via = (k: number) => v3(p.x - s * 4.6 * (1 - k), 0.2 + 9.5 * (1 - k ** 1.6), p.z - 0.8 * (1 - k)); // la suelta en marcha: avanza mientras cae
      suena('silbido');
      bomba.visible = true;
      await durante(t + PRIMERA + i * CADA - mundo.t, (k) => { bomba.position.copy(via(k)); bomba.lookAt(via(k + 0.03)); bomba.rotateZ(k * 1.4); });
      bomba.visible = false;
      estallido(p);
      abrirGrietas(p, '#ff8a2a', 2);
      if (!y) return;
      const tanda = suyos(y);
      if (!tanda.some((e) => e.tipo === 'golpe')) {
        suena('explosion', { vol: 0.7 });
        y.encajar(false, suelo(y).clone().sub(p).normalize());
      }
      await aplicar(tanda, l);
    }));
    await Promise.all(estallan);
    avisarTurnos();
    const dichos = new Set(metas.flatMap(suyos));
    await repartir(l, evs.filter((e) => !dichos.has(e)), () => {});
    await hasta(t, Math.max(4.1, FIN + 0.9));
  },
  // Los cañones de agosto: sin moverse del sitio señala a los rivales, y la batería que tiene a la espalda les tira una bala a cada uno.
  async guillermo(l, _a, evs) {
    const t = mundo.t, metas = rivalesDe(l, evs), FUEGO = 1.35, CADA = 0.34; // «FUEGO», con el brazo ya en alto en animar.py
    l.animar('guillermo');
    const barras = [l, ...companeros(l)].map((x) => x.barras).filter((b) => b.visible);
    for (const b of barras) b.visible = false; // taparían el brazo con el que señala
    const centro = metas.reduce((s, x) => s.add(suelo(x)), v3()).divideScalar(metas.length || 1);
    await hasta(t, 0.2);
    const bateria = emplazarBateria(l.u.bando, centro);
    const caen = new Map(metas.map((x, i) => [x, hasta(t, FUEGO + i * CADA).then(() => {
      const boca = bateria.boca(i), b = x.pecho(0.6);
      polvora(boca, b, !i); // un solo fogonazo, por la fotosensibilidad
      soltar(boca, { color: '#b8b0a8', n: 26, fuerza: 3.4, sube: 0.3, vida: 1.5, tam: 0.35, hasta: 1.5, alfa: 0.4, humo: true, hacia: b.clone().sub(boca).normalize() });
      void bateria.recular(i).then(() => bateria.humear(i));
      return bala(boca, b, 19, 1.1, undefined, 2.4);
    })]));
    await hasta(t, FUEGO + 0.4, evs);
    avisarTurnos();
    await repartir(l, evs, async (x) => {
      if (!caen.has(x)) return;
      await caen.get(x);
      explotar(l, x, '#ffb35a');
      polvo(suelo(x), 14, 2.8);
      soltar(suelo(x), { color: '#6e655b', n: 24, fuerza: 2.6, sube: 3.6, vida: 0.9, tam: 0.11, hasta: 0.06, peso: 11, freno: 0.5, humo: true, alfa: 1 });
    });
    await hasta(t, 3.8);
    void bateria.retirar();
    for (const b of barras) b.visible = true;
    await hasta(t, 4.5);
  },
  // Andanada: guarda la pistola, desenvaina, señala con la espada y los cañones del barco tiran desde detrás de los suyos: una bala para cada rival y otras que levantan la tierra a su alrededor.
  async lezo(l, _a, evs) {
    const t = mundo.t, metas = rivalesDe(l, evs), TIRO = 2.2, CADA = 0.34;
    const cañonazo = (cae: THREE.Vector3) => bala(v3(cae.x + (l.u.bando ? 13 : -13), 2.6, cae.z - 0.8), cae, 20, 1.6, undefined, 2.1);
    l.animar('lezo');
    void espera(1.2).then(() => alAire('DESTELLO', l.hueso('arma'), '#fff1c8', 0.15, 0.9, 0.2));
    const caen = new Map(metas.map((x, i) => [x, espera(TIRO + i * CADA).then(() => cañonazo(x.pecho(0.7)))]));
    metas.forEach((x, i) => void espera(TIRO + (i + 0.5) * CADA).then(async () => {
      const p = suelo(x).clone().add(v3((l.u.bando ? -1 : 1) * -0.9, 0.05, i % 2 ? 0.7 : -0.7));
      await cañonazo(p);
      polvo(p, 14, 2.4);
      soltar(p, { color: '#6e655b', n: 20, fuerza: 2.4, sube: 3.2, vida: 0.8, tam: 0.1, hasta: 0.06, peso: 11, freno: 0.5, humo: true, alfa: 1 });
    }));
    await hasta(t, TIRO + 0.5, evs);
    avisarTurnos();
    await repartir(l, evs, async (x) => { if (caen.has(x)) { await caen.get(x); explotar(l, x, '#ffb35a'); polvo(suelo(x), 12, 2.6); } });
    await hasta(t, 6.5);
  },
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
  // Áspid: señala al rival con el cetro y una cobra sale de debajo de su vestido, repta hasta él, se enrosca, se yergue con la capucha abierta y le muerde el tobillo.
  async cleopatra(l, a, evs) {
    const t = mundo.t, aspid = sueltas.aspid, SUELO = 0.055, ROSCA = 0.3; // metros: del suelo al centro del cuerpo, y radio del aro en que se enrosca
    void l.mirar(suelo(a));
    l.animar('cleopatra');
    await hasta(t, 0.6);
    const sale = suelo(l), meta = a.casa.clone().setY(sale.y), hacia = meta.clone().sub(sale).normalize(), lado = v3(-hacia.z, 0, hacia.x), lejos = sale.distanceTo(meta) - 1.25;
    const en = (f: number, x: number, y: number) => sale.clone().addScaledVector(hacia, f).addScaledVector(lado, x).add(v3(0, y, 0));
    const n = Math.ceil(lejos / 0.16), rastro = Array.from({ length: n }, (_, i) => { const f = (lejos * i) / n; return en(f, Math.sin(f * 5) * 0.2 * Math.min(1, f, lejos - f), SUELO); });
    for (let i = 0; i <= 12; i++) { const g = (i / 12) * Math.PI * 2, r = ROSCA - (0.12 * i) / 12; rastro.push(en(lejos + Math.sin(g) * r, ROSCA - Math.cos(g) * r, SUELO)); }
    /** Los últimos puntos del camino, el cuello: metros hacia el rival y de alto. Pasa por encima de su propio aro. */
    const TIENDE = [[0.13, 0.09], [0.28, 0.15], [0.42, 0.16], [0.55, 0.13], [0.7, 0.13], [0.85, 0.15]], ALZA = [[0.13, 0.05], [0.22, 0.19], [0.19, 0.38], [0.14, 0.56], [0.2, 0.72], [0.44, 0.76]], MUERDE = [[0.17, 0.14], [0.38, 0.27], [0.58, 0.29], [0.75, 0.24], [0.92, 0.17], [1.09, 0.13]];
    const camino = (de: number[][], a_: number[][], k: number) => new THREE.CatmullRomCurve3([...rastro, ...de.map(([f, y], i) => en(lejos + f + (a_[i][0] - f) * k, 0.12 * (1 - i / 5), y + (a_[i][1] - y) * k))], false, 'centripetal');
    const mover = (de: number[][], a_: number[][], k: number, resto = {}, atras = 0) => { const c = camino(de, a_, k); c.arcLengthDivisions = 400; aspid.reptar(c, c.getLength() - atras, resto); };
    const llega = camino(TIENDE, TIENDE, 0), total = llega.getLength();
    await durante(total / 7, (k) => {
      aspid.reptar(llega, total * k);
      if (Math.random() < 0.25) soltar(llega.getPointAt(k), { color: '#b8a888', n: 1, fuerza: 0.3, vida: 0.5, tam: 0.1, hasta: 0.3, alfa: 0.25, humo: true });
    });
    await durante(0.28, (k) => mover(TIENDE, ALZA, k * (2 - k), { capucha: k }));
    await durante(0.3, () => mover(ALZA, ALZA, 0, { capucha: 1 }));
    adelantar(evs);
    await durante(0.14, (k) => mover(ALZA, MUERDE, k * k, { capucha: 1 - 0.7 * k, boca: Math.min(1, k * 2) }));
    const efectos = aplicar(evs, l, true);
    await durante(0.5, (k) => mover(MUERDE, MUERDE, 0, { capucha: 0.3 * (1 - k), boca: Math.max(0.3, 1 - k * 6) }, 0.08 * Math.sin(k * Math.PI * 3) ** 2)); // tira sin soltar la presa
    await durante(0.25, (k) => mover(MUERDE, TIENDE, k * (2 - k), { boca: 0.3 * (1 - k) }));
    await durante(0.35, (k) => mover(TIENDE, TIENDE, 0, { opacidad: 1 - k }));
    aspid.guardar();
    await efectos;
  },
  // Abre los brazos y con ellos la capa de plumas, como dos alas que cubren a los suyos.
  async isis(l, _a, evs) {
    const t = mundo.t, c = color(l), p = suelo(l);
    void l.mirar(v3(p.x + (l.u.bando ? -0.8 : 0.8), 0, p.z - 0.6)); // hacia los rivales del fondo: de perfil, las alas se verían de canto
    l.animar('isis');
    void atardecer(1.4, 0.6);
    await hasta(t, 0.45);
    const plumas = () => soltar(l.pecho(1.4), { color: '#ffd977', n: 2, fuerza: 1.6, sube: 0.3, vida: 0.9, tam: 0.1, radio: 1.1 });
    await durante(0.5, (k) => { l.abrirCapa(k * k * (3 - 2 * k)); plumas(); });
    void enSuelo('ONDA', p, '#ffd977', 0.5, 9, 0.8);
    const cura = repartir(l, evs, (x) => { void columna(suelo(x), c, 0.5, 6, 1); x.bañar(c); });
    await durante(0.95, (k) => { l.abrirCapa(1 - 0.07 * Math.sin(k * Math.PI * 2) ** 2); plumas(); });
    await durante(0.5, (k) => l.abrirCapa(1 - k * k * (3 - 2 * k)));
    await cura;
    await hasta(t, 2.4);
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
    l.arma(0.001);
    martillo.visible = true;
    void espera(0.32 - 0.15 * mundo.velocidad).then(() => adelantar(evs));
    await vuela(() => l.hueso('punta_r'), () => a.pecho(), 0.32);
    relampago(a.pecho(), '#8cc4ff', 0.6);
    const efectos = aplicar(evs, l);
    await vuela(() => a.pecho(), () => l.hueso('punta_r'), Math.max(0.2, t + 1.38 - mundo.t));
    martillo.visible = false;
    l.arma(1);
    void alAire('DESTELLO', l.hueso('punta_r'), '#8cc4ff', 0.3, 1, 0.2);
    await efectos;
    await hasta(t, 1.95);
  },
  // Lanza de Palas: la arroja como una jabalina, atraviesa al rival y vuelve a la mano hecha luz.
  async atenea1(l, a, evs) {
    const t = mundo.t, c = color(l), mano = () => l.hueso('hand_r');
    void l.mirar(suelo(a));
    l.animar('atenea1');
    void espera(0.2).then(() => soltar(mano(), { color: c, n: 18, fuerza: 1.2, vida: 0.5, tam: 0.09 }));
    await hasta(t, 0.7);
    const o = mano(), meta = a.pecho(1.05), punta = () => lanza.localToWorld(v3(0, 0, 0.9)), dura = o.distanceTo(meta) / 24;
    l.arma(0.001);
    lanza.position.copy(o);
    lanza.lookAt(meta);
    lanza.visible = true;
    // La punta llega al pecho con el golpe; el asta queda detrás.
    const clava = meta.clone().sub(meta.clone().sub(o).normalize().multiplyScalar(0.75));
    void estela(() => [punta().add(v3(0, 0.03, 0)), punta().sub(v3(0, 0.03, 0))], c, dura + 0.1, 0.22);
    void espera(Math.max(0, dura - 0.15 * mundo.velocidad)).then(() => adelantar(evs));
    await durante(dura, (k) => { lanza.position.lerpVectors(o, clava, k).y += 0.1 * Math.sin(k * Math.PI); });
    void alAire('DESTELLO', meta, c, 0.4, 2.2, 0.3);
    void fogonazo(meta, c, 30, 0.3);
    soltar(meta, { color: c, n: 24, fuerza: 4, vida: 0.45, tam: 0.09, peso: 6 });
    const efectos = aplicar(evs, l);
    await hasta(t, 1.3);
    lanza.visible = false;
    await orbe(clava, mano(), c, 0.35, 26);
    l.arma(1);
    void alAire('DESTELLO', mano(), c, 0.3, 1.2, 0.25);
    await efectos;
    await hasta(t, 2.1);
  },
  // Égida: alza el escudo del búho y su luz cubre a cada aliado.
  async atenea(l, _a, evs) {
    const t = mundo.t, c = color(l), escudo = () => l.hueso('hand_l').lerp(l.hueso('lowerarm_l'), 0.5), cubre = (x: Luchador) => { if (x !== l) void haz(escudo, () => x.pecho(), c, 0.16, 0.02, 0.5); x.bañar(c); };
    l.animar('atenea');
    void atardecer(1.2, 0.6);
    await hasta(t, 0.8, evs);
    void alAire('DESTELLO', escudo(), c, 0.6, 3, 0.5);
    void alAire('ONDA', escudo(), c, 0.4, 4.5, 0.7);
    void fogonazo(escudo(), c, 35, 0.7);
    void enSuelo('RUNAS', suelo(l), c, 0.8, 3, 1.3, 0.08);
    if (!evs.length) for (const x of companeros(l)) cubre(x);
    avisarTurnos();
    await repartir(l, evs, cubre);
    await hasta(t, 2);
  },
  // Martillo y yunque: llama con las tenazas a un yunque al rojo, que cae del cielo ante el rival, y lo golpea en cuanto toca el suelo.
  async hefesto1(l, a, evs) {
    await l.correr(suelo(a), 1.9);
    const t = mundo.t, c = color(l), p = frente(l, 0.97), cara = p.clone().setY(0.82);
    l.animar('hefesto1');
    void espera(0.26).then(() => alAire('DESTELLO', l.hueso('punta_l'), c, 0.3, 1.6, 0.4));
    await hasta(t, 0.58);
    ponerYunque(p, l.raiz.rotation.y, 1);
    acero.emissiveIntensity = 0.9;
    void espera(0.24).then(() => l.blandir('r', c, 0.5, 0.35));
    await durante(0.44, (k) => { yunque.position.y = 9 * (1 - k * k) - 0.92; soltar(yunque.position.clone().setY(yunque.position.y + 1.6), { color: c, n: 3, fuerza: 0.6, vida: 0.5, tam: 0.22 }); });
    await hasta(t, 1.04, evs);
    abrirGrietas(p, c, 2.8);
    polvo(p, 20, 3.4);
    chispas(cara, l, 60);
    void fogonazo(cara, c, 30, 0.35);
    void alAire('DESTELLO', cara, c, 0.5, 3, 0.35);
    void enSuelo('ONDA', p, c, 0.5, 7, 0.6);
    const efectos = aplicar(evs, l);
    await espera(0.4);
    await fundirYunque(0.45);
    await efectos;
    await hasta(t, 1.9);
  },
  // Forja divina: saca el yunque del suelo y templa en tres golpes la armadura de los suyos.
  async hefesto(l, _a, evs) {
    const t = mundo.t, c = color(l), p = frente(l, 0.97), cara = p.clone().setY(0.85);
    l.animar('hefesto');
    void atardecer(1.8, 0.5);
    ponerYunque(p, l.raiz.rotation.y, 0);
    void enSuelo('RUNAS', p, c, 0.5, 2.6, 2.2, 0.08);
    await durante(0.36, (k) => { yunque.position.y = -0.95 * (1 - k); soltar(p, { color: c, n: 2, fuerza: 1.4, sube: 1, vida: 0.5, tam: 0.1, radio: 0.3 }); });
    for (const s of [0.64, 1.18, 1.72]) {
      await hasta(t, s);
      chispas(cara, l, 34);
      void fogonazo(cara, c, 16, 0.25);
    }
    void alAire('ONDA', cara, c, 0.4, 5, 0.7);
    void enSuelo('ONDA', suelo(l), c, 0.5, 8, 0.8);
    const forjar = async (x: Luchador) => { await orbe(cara, x.pecho(), c, 0.45, 14, 0.4); subir(suelo(x), c, 26, 0.55, 0.9, 0.1); x.bañar(c); };
    if (!evs.length) for (const x of companeros(l)) void forjar(x);
    avisarTurnos();
    void espera(0.7).then(() => fundirYunque(0.4));
    await repartir(l, evs, forjar);
    await hasta(t, 2.9);
  },
  // Ofrenda: sin dejar de mirar al frente, alza el cuenco al cielo y una luz cae sobre el aliado más herido.
  async dama(l, _a, evs) {
    const t = mundo.t, e = evs.find((x) => x.tipo === 'cura'), x = e ? de(e.a) : l, ofrenda = () => l.hueso('arma').add(v3(0, 0.14, 0));
    l.animar('dama');
    await hasta(t, 0.82);
    void alAire('DESTELLO', ofrenda(), color(l), 0.3, 1.3, 0.4);
    void cadaCuadro(() => { soltar(ofrenda(), { color: '#ffe9b8', n: 1, fuerza: 0.3, sube: 0.9, vida: 0.7, tam: 0.07, radio: 0.12 }); return mundo.t > t + 1.8; });
    await hasta(t, 1);
    await caeLuz(x, color(l), 0.95, 1.4);
    await hasta(t, 1.32);
    avisarTurnos();
    await repartir(l, evs, () => {});
    await hasta(t, 2.3);
  },
  // Tanto monta: alza el cetro sin dejar de mirar al frente y la luz ciñe al aliado.
  async isabel(l, _a, evs) {
    const t = mundo.t, c = color(l), salto = (q: Luchador) => q.u.barra - q.barra, x = companeros(l).sort((p, q) => salto(q) - salto(p))[0] ?? l; // el elegido es a quien le ha saltado la barra de turno
    l.animar('isabel');
    void atardecer(1.3, 0.5);
    await hasta(t, 1.1);
    void fogonazo(x.pecho(), c, 32, 0.6);
    void columna(suelo(x), c, 0.7, 8, 1.1);
    void enSuelo('ONDA', suelo(x), c, 0.5, 3.6, 0.7);
    avisarTurnos();
    await repartir(l, evs, (q) => q.bañar(c));
    await hasta(t, 2.2);
  },
  // Santa Hermandad: adelanta el cetro en alto hacia el rival elegido, y la cruz sale como en Mandato real y también a los pies de los demás.
  async isabel1(l, a, evs) {
    const t = mundo.t, rivales = (campo.luchadores as Luchador[]).filter((x) => x.u.bando !== l.u.bando && !x.caido && x !== a);
    l.animar('isabel1');
    void hasta(t, 0.8).then(() => { for (const x of rivales) void enSuelo('CRUZ', suelo(x), color(l), 1.1, 2.1, 1.1, 0.06); });
    await cetroDeLuz(l, a, evs, t);
  },
  // Muro de escudos: dos espartanos llegan a sus lados, los tres se plantan de un pisotón y golpean las lanzas contra los escudos para que vayan a por él.
  async leonidas(l, _a, evs) {
    const t = mundo.t, c = color(l), rey = () => l.hueso('hand_l').lerp(l.hueso('hand_r'), 0.4);
    l.animar('leonidas');
    void espartanos.llegar(l.raiz);
    await hasta(t, 0.5, evs);
    for (const p of [rey(), ...espartanos.huesos('hand_l')]) { polvo(p.clone().setY(0), 10, 2); chispas(p, l, 8); }
    void enSuelo('ONDA', suelo(l), c, 0.5, 6, 0.7);
    if (!evs.length) for (const x of companeros(l)) x.bañar(c);
    avisarTurnos();
    const efectos = hasta(t, 1.26).then(() => repartir(l, evs, (x) => { if (x !== l) void enSuelo('ONDA', suelo(x), c, 1.8, 0.5, 0.5); }));
    for (const s of [1.26, 1.58]) {
      await hasta(t, s);
      for (const p of [rey(), ...espartanos.huesos('hand_l')]) chispas(p, l, 18);
      void alAire('ONDA', l.pecho(1.2), c, 0.4, 3.8, 0.6, 0.5);
      void fogonazo(l.pecho(), c, 18, 0.3);
    }
    await efectos;
    await hasta(t, 2.15);
    await espartanos.retirar('#ffd98a');
  },
  // Cuadro de picas: dos piqueros llegan andando a sus lados, los tres ponen la pica en oblicuo a la vez y aguantan la guardia para que vayan a por él.
  async tercio(l, _a, evs) {
    const c = color(l);
    await piqueros.llegar(l.raiz);
    const t = mundo.t;
    l.animar('tercio');
    await hasta(t, 0.8, evs);
    for (const p of [suelo(l), ...piqueros.huesos('foot_l')]) polvo(p.setY(0), 10, 2);
    void enSuelo('ONDA', suelo(l), c, 0.5, 6, 0.7);
    if (!evs.length) for (const x of companeros(l)) x.bañar(c);
    avisarTurnos();
    await repartir(l, evs, (x) => { if (x !== l) void enSuelo('ONDA', suelo(x), c, 1.8, 0.5, 0.5); });
    await hasta(t, 2.1);
    await piqueros.retirar('#ffd98a');
  },
  // Iwo Jima: corre hasta la bandera, tirada en el suelo, y prueba a alzarla solo; otros cinco marines la cogen y la levantan con él en dos tirones, como en el monumento.
  async marine(l, _a, evs) {
    const s = l.u.bando ? -1 : 1, c = color(l), FRENA = 0.45, LEJOS = 0.95; // los metros de la frenada y los que avanza al alzarla, como en animar.py
    const sitio = l.u.bando ? v3(1.1, 0, 0.55) : v3(-0.2, 0, 1.3); // por delante de los suyos: el asta mide cuatro metros y ahí no toca a nadie
    const lleva = async (dx: number, dura: number, curva = (k: number) => k) => { const de = l.raiz.position.clone(), a = de.clone().setX(de.x + dx * s); await durante(dura, (k) => l.raiz.position.lerpVectors(de, a, curva(k))); };
    void sacarBandera(sitio, (s * Math.PI) / 2, 0.3);
    await l.correr(sitio.clone().setX(sitio.x - FRENA * s), 0);
    const t = mundo.t;
    void l.mirar(sitio.clone().setX(9 * s));
    l.animar('marine');
    void lleva(FRENA, 0.3, (k) => 1 - (1 - k) ** 2);
    await hasta(t, 1);
    cogerBandera(l.raiz.getObjectByName('mastil')!); // ya en cuclillas: antes el hueso aún viene de la carrera
    await hasta(t, 1.7);
    void marines.llegar(l.raiz);
    await hasta(t, 2.35);
    void lleva(LEJOS, 1.4);
    for (const paso of [2.65, 3.48]) { // clavan los pies en cada tirón
      await hasta(t, paso);
      for (const p of [suelo(l).clone(), ...marines.huesos('foot_l')]) polvo(p.setY(0), 4, 1.2);
    }
    await hasta(t, 3.8, evs); // el pie del asta entra en su hoyo
    const pie = l.raiz.getObjectByName('mastil')!.getWorldPosition(v3()).setY(0);
    polvo(pie, 16, 2.4);
    void enSuelo('ONDA', pie, c, 0.5, 7, 0.8);
    if (!evs.length) for (const x of companeros(l)) x.bañar(c);
    avisarTurnos();
    await repartir(l, evs, (x) => { if (x !== l) void enSuelo('ONDA', suelo(x), c, 1.8, 0.5, 0.5); });
    await hasta(t, 4.85);
    await Promise.all([marines.retirar(c), retirarBandera(0.35)]);
    await hasta(t, 5.4); // salta con el fusil aún a la espalda: se lo descuelga en «salto»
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
    void fogonazo(a.pecho(), '#8dff4a', 14, 0.9);
    await hasta(t, 1.2, evs);
    void enSuelo('ONDA', suelo(a), '#c8d0b8', 0.4, 2.6, 0.5);
    soltar(a.pecho(0.8), { color: '#8d8f86', n: 30, fuerza: 1.6, vida: 0.9, tam: 0.2, hasta: 0.6, alfa: 0.5, humo: true, radio: 0.5 }); // la piedra brota entre polvo
    await aplicar(evs, l);
    await brillo;
    await hasta(t, 2);
  },
  // Horda (y Carga de Qadesh): dispara al cielo y responde toda la estepa.
  async gengis(l, _a, evs) {
    const suelta = l.u.heroe.id === 'arquero' ? 1.27 : 0.88, t = mundo.t + suelta - 0.88; // el arquero saca antes la flecha del carcaj
    l.animar(l.u.heroe.id);
    await hasta(t, 0.88);
    const arco = l.hueso('punta_l'), haciaRival = l.u.bando ? -4 : 4;
    for (const x of [-0.3, 0, 0.3]) void flecha(arco.clone().add(v3(0, x * 0.2, x * 0.2)), arco.clone().add(v3(haciaRival + x, 8, x)), 20);
    await hasta(t, 1.3);
    lluvia(evs);
    await hasta(t, 1.75, evs);
    for (const g of porObjetivo(evs)) await aplicar(g, l);
    await hasta(t, 2.5);
  },
  // Peso del corazón: se lo arranca al rival, lo pesa contra la pluma de Maat y, como pesa más, dicta sentencia.
  async anubis(l, a, evs) {
    const t = mundo.t, sitio = suelo(l).clone().add(v3(l.u.bando ? -1.95 : 1.95, 3.7, -0.5)); // la balanza flota ante él, por encima de las barras de vida
    void l.mirar(suelo(a));
    l.animar('anubis');
    void atardecer(1.8, 0.9);
    void enSuelo('RUNAS', suelo(a), '#b06cff', 0.6, 2.6, 2.1, -0.1);
    await hasta(t, 0.7);
    void haz(() => a.pecho(), () => l.hueso('hand_l'), '#b06cff', 0.24, 0.14, 0.5);
    soltar(a.pecho(), { color: '#3a1a5a', n: 18, fuerza: 1.6, vida: 1.1, tam: 0.3, hasta: 1, alfa: 0.5, humo: true });
    balanza.visible = true;
    corazon.visible = false;
    const coloca = (tam = 1) => { balanza.position.copy(sitio); balanza.scale.setScalar(2.1 * Math.max(0.01, tam)); };
    const plato = () => corazon.getWorldPosition(v3());
    inclinar(-0.12);
    coloca();
    const destino = plato(), vuela = orbe(a.pecho(), destino, '#ff3a5a', 0.7, a.pecho().distanceTo(destino) / 0.4);
    await durante(0.4, (k) => coloca(k * (2 - k)));
    await vuela;
    corazon.visible = true;
    void alAire('DESTELLO', plato(), '#ff8a9a', 0.4, 1.4, 0.3);
    await durante(0.62, (k) => { coloca(); inclinar(-0.12 + 0.44 * k * k * (3 - 2 * k) + 0.07 * Math.sin(k * 14) * (1 - k)); corazon.scale.setScalar(1 + 0.12 * Math.max(0, Math.sin(k * 19))); });
    await hasta(t, 1.92, evs);
    soltar(plato(), { color: '#ff5a6a', n: 26, fuerza: 2.4, vida: 0.6, tam: 0.1 });
    corazon.visible = false;
    void fogonazo(a.pecho(), '#b06cff', 35, 0.5);
    void columna(suelo(a), '#b06cff', 0.7, 6, 0.9);
    const golpe = aplicar(evs, l);
    await durante(0.35, (k) => { coloca(1 - k * k); inclinar(0.32 - 0.44 * k); });
    balanza.visible = false;
    await golpe;
    await hasta(t, 2.7);
  },
  // Águila de Zeus: la llama con la mano en alto y señala al rival; ella baja en picado, le clava las garras y vuelve al cielo.
  async zeus(l, a, evs) {
    const t = mundo.t, lado = l.u.bando ? -1 : 1, p = suelo(a), presa = v3(p.x - lado * 0.7, 1.6, p.z + 0.35), COGE = 2.15, SUELTA = 2.8, SUBE = 1.2;
    const baja = new THREE.CubicBezierCurve3(v3(p.x - lado * 0.5, 6.6, p.z - 13), v3(p.x - lado * 7, 5.4, p.z - 9), v3(p.x - lado * 5, 3.8, p.z), presa), marcha = new THREE.QuadraticBezierCurve3(presa, v3(p.x + lado * 1.5, 3, p.z - 1), v3(p.x + lado * 3.5, 9, p.z - 7));
    void l.mirar(p);
    l.animar('zeus');
    await hasta(t, 0.6);
    void alAire('HALO', l.hueso('hand_l'), '#ffe28a', 0.3, 1.6, 0.5, 0.7);
    aguila.visible = true;
    const vuela = (curva: THREE.Curve<THREE.Vector3>, k: number, cabeceo: number) => {
      curva.getPoint(k, aguila.position);
      aguila.lookAt(aguila.position.clone().add(curva.getTangent(k)));
      aguila.rotateX(cabeceo);
    };
    const golpe = hasta(t, COGE, evs), T = THREE.MathUtils;
    // Vuela, recoge las alas para el picado y, sobre el rival, las abre de golpe y echa las garras por delante.
    await durante(COGE - 0.6, (k) => {
      const frena = T.smoothstep(k, 0.8, 0.97), picado = T.smoothstep(k, 0.4, 0.62) * (1 - frena);
      vuela(baja, k ** 1.15, -0.4 * frena);
      posarAguila(mundo.t * 11, 0.85 * (1 - frena) * (1 - picado), frena, picado, frena);
      if (picado > 0.5) soltar(aguila.position, { color: '#ffe28a', n: 1, fuerza: 0.3, vida: 0.4, tam: 0.08, radio: 0.5 });
    });
    await golpe;
    const efectos = aplicar(evs, l);
    const plumas = (n: number) => soltar(presa, { color: '#6b4524', n, fuerza: 1.8, sube: 0.6, vida: 1.1, tam: 0.09, hasta: 0.06, peso: 1.2, freno: 2.5, humo: true, radio: 0.3, alfa: 0.9 });
    plumas(14);
    fogonazo(presa, '#ffd75a', 25, 0.3);
    // Aletea sin soltar la presa y remonta.
    await durante(SUELTA - COGE, (k) => {
      vuela(baja, 1, -0.4);
      aguila.position.y += 0.08 * Math.sin(k * 19);
      posarAguila(k * 19 + 1.57, 0.9, 0.35 * (1 - k), 0, 1);
    });
    plumas(6);
    polvo(p, 10, 2.2);
    await durante(SUBE, (k) => {
      const s = T.smoothstep(k, 0, 0.35);
      vuela(marcha, k ** 1.4, -0.4 * (1 - s));
      posarAguila(k * 21 + 1.57, 1, 0, 0, 1 - s);
    });
    aguila.visible = false;
    await efectos;
  },
  // Cólera del Olimpo: se eleva, el cielo se cierra y cae un rayo sobre cada enemigo.
  async zeus1(l, _a, evs) {
    const t = mundo.t;
    l.animar('zeus1');
    void atardecer(1.9);
    await hasta(t, 0.7);
    void enSuelo('RUNAS', suelo(l), '#ffd75a', 0.8, 3.4, 1.2, 0.12);
    const manos = ['r', 'l'].map((m) => () => l.hueso(`hand_${m}`)), cielo = v3(suelo(l).x, 9, suelo(l).z - 1);
    for (const mano of manos) void haz(() => cielo, mano, '#ffd75a', 0.35, 0.5, 0.6);
    void fogonazo(l.pecho(2), '#ffd75a', 50, 0.7);
    const carga = cadaCuadro(() => { for (const mano of manos) soltar(mano(), { color: '#ffe28a', n: 2, fuerza: 1.8, vida: 0.35, tam: 0.11 }); return mundo.t > t + 1.45; });
    await hasta(t, 1.5, evs);
    await carga;
    void enSuelo('ONDA', suelo(l), '#ffd75a', 0.5, 9, 0.8);
    polvo(suelo(l), 20, 3.5);
    for (const g of porObjetivo(evs)) {
      if (g[0].tipo === 'golpe') relampago(de(g[0].a).pecho(0.9), '#ffd75a', 0.6);
      await aplicar(g, l);
      await espera(0.16); // no más de tres fogonazos por segundo, por la fotosensibilidad
    }
    await hasta(t, 2.5);
  },
  // Alea iacta est: señala el frente y los suyos avanzan. Solo mueve los turnos, así que las reglas no mandan sucesos.
  async cesar(l, _a, evs) {
    const t = mundo.t;
    l.animar('cesar');
    await hasta(t, 0.45);
    void alAire('DESTELLO', l.hueso('punta_r'), '#ffd98a', 0.4, 2.2, 0.35);
    void fogonazo(l.hueso('punta_r'), '#ffb35a', 30, 0.5);
    await hasta(t, 0.86);
    void l.blandir('r', '#ff8a5a', 0.3, 0.8);
    void enSuelo('ONDA', suelo(l), '#ff6a4a', 0.5, 9, 0.8, 0, 0.8);
    avisarTurnos();
    for (const x of companeros(l)) {
      x.bañar('#ff7a3a');
      subir(suelo(x), '#ffb35a', 26, 0.5, 0.9, 0.11);
      void enSuelo('ONDA', suelo(x), '#ffb35a', 1.8, 0.5, 0.5);
      await espera(0.1);
    }
    await aplicar(evs, l);
    await hasta(t, 1.8);
  },
  // Divide et impera: aparta la guardia de un revés y clava el gladio.
  async cesar1(l, a, evs) {
    await l.correr(suelo(a), 1.4);
    const t = mundo.t;
    l.animar('cesar1');
    void espera(0.34).then(() => l.blandir('r', '#ff8a5a', 0.7, 0.8));
    await hasta(t, 0.5);
    soltar(a.pecho(1.3), { color: '#ffd9a0', n: 16, fuerza: 4, vida: 0.4, tam: 0.07, peso: 8 });
    void alAire('DESTELLO', a.pecho(1.3), '#ffd9a0', 0.3, 1.1, 0.18);
    await hasta(t, 0.88, evs);
    void alAire('ONDA', a.pecho(), '#ff6a4a', 0.3, 2.2, 0.35);
    void enSuelo('ONDA', suelo(a), '#ff6a4a', 0.5, 8, 0.8, 0, 0.6);
    await aplicar(evs, l);
    await hasta(t, 1.7);
  },
  // Excalibur: la hoja recoge la luz del cielo y la descarga en un tajo.
  async arturo(l, a, evs) {
    await l.correr(suelo(a), 1.75);
    const t = mundo.t;
    l.animar('arturo');
    void atardecer(1, 0.8);
    await hasta(t, 0.4);
    void columna(suelo(l), '#8cc0ff', 0.5, 9, 0.9);
    void alAire('DESTELLO', l.hueso('punta_r'), '#d8ecff', 0.5, 2.8, 0.5);
    void fogonazo(l.hueso('punta_r'), '#8cc0ff', 45, 0.7);
    const hoja = cadaCuadro(() => { soltar(l.hueso('hand_r').lerp(l.hueso('punta_r'), 0.2 + 0.8 * Math.random()), { color: '#a8d0ff', n: 3, fuerza: 0.4, vida: 0.35, tam: 0.16 }); return mundo.t > t + 1.2; });
    await hasta(t, 0.95);
    void l.blandir('r', '#8cc0ff', 0.4, 0.9);
    await hasta(t, 1.2, evs);
    await hoja;
    abrirGrietas(suelo(a), '#8cc0ff', 2.6);
    void enSuelo('ONDA', suelo(a), '#8cc0ff', 0.5, 5, 0.6);
    soltar(a.pecho(), { color: '#a8d0ff', n: 40, fuerza: 5, vida: 0.6, tam: 0.12, freno: 2 });
    polvo(suelo(a), 14, 3);
    await aplicar(evs, l);
    await hasta(t, 1.95);
  },
  // Elegida de Odín: se eleva y una lluvia de plumas de luz baja sobre el elegido.
  async valquiria(l, _a, evs) {
    const t = mundo.t;
    l.animar('valquiria');
    polvo(suelo(l), 10, 2);
    await hasta(t, 0.66);
    void alAire('DESTELLO', l.hueso('punta_r'), '#e8f2ff', 0.5, 2.6, 0.5);
    void fogonazo(l.hueso('punta_r'), '#cfe4ff', 35, 0.8);
    void enSuelo('ONDA', suelo(l), '#cfe4ff', 0.5, 5, 0.7);
    for (const g of porObjetivo(evs)) {
      const quien = de((g[0] as { a: number }).a), p = suelo(quien);
      void columna(p, '#dfeaff', 0.7, 9, 1.4);
      const fin = mundo.t + 0.9;
      void cadaCuadro(() => { soltar(v3(p.x, 3, p.z), { color: '#f4f8ff', n: 1, fuerza: 0.5, vida: 1.6, tam: 0.2, hasta: 0.08, peso: 0.9, radio: 1 }); return mundo.t > fin; });
      await espera(0.35);
      await aplicar(g, l);
    }
    await hasta(t, 2.2);
  },
  // Mechas encendidas: el humo de la barba lo envuelve y sale de él con dos tajos.
  async barbanegra(l, a, evs) {
    await l.correr(suelo(a), 1.4);
    const t = mundo.t;
    l.animar('barbanegra');
    const cara = l.hueso('head');
    soltar(cara, { color: '#ff8a2a', n: 40, fuerza: 2.2, sube: 1, vida: 0.7, tam: 0.1, radio: 0.3 });
    soltar(cara, { color: '#2a2420', n: 26, fuerza: 1.8, vida: 1.5, tam: 0.35, hasta: 1.3, alfa: 0.5, humo: true, radio: 0.3 });
    void fogonazo(cara, '#ff7a2a', 35, 0.6);
    await hasta(t, 0.5);
    void l.blandir('r', '#ff7a2a', 0.75, 0.85);
    await hasta(t, 0.68);
    soltar(a.pecho(1.1), { color: '#ffb35a', n: 16, fuerza: 4, vida: 0.4, tam: 0.08, peso: 8 });
    a.encajar(false);
    await hasta(t, 1, evs);
    soltar(a.pecho(), { color: '#ff6a1a', n: 34, fuerza: 4, sube: 1.5, vida: 0.7, tam: 0.14 });
    await aplicar(evs, l);
    await hasta(t, 1.8);
  },
  // Ruyi Jingu Bang: salta, y el bastón crece mientras cae.
  async wukong(l, a, evs) {
    await l.correr(suelo(a), 2);
    const t = mundo.t;
    l.animar('wukong');
    await hasta(t, 0.28);
    polvo(suelo(l), 12, 2.4);
    subir(suelo(l), '#ffc23a', 24, 0.6, 0.8, 0.12);
    await hasta(t, 0.6);
    void alAire('DESTELLO', l.hueso('punta_r'), '#ffd98a', 0.4, 2.2, 0.35);
    void l.blandir('r', '#ffc23a', 0.5, 0.6);
    adelantar(evs);
    await durante(0.42, (k) => l.arma(1 + 0.9 * k));
    abrirGrietas(suelo(a), '#ffc23a', 3.2);
    void enSuelo('ONDA', suelo(a), '#ffc23a', 0.5, 6, 0.6);
    polvo(suelo(a), 24, 3.6);
    await aplicar(evs, l);
    await hasta(t, 1.5);
    await durante(0.3, (k) => l.arma(1.9 - 0.9 * k));
    await hasta(t, 1.95);
  },
};
// Los demás comparten los gestos de animar.py (GESTOS): cada uno pone el arma, la postura, el color y, si hace falta, un adorno en el impacto.
type Adorno = (l: Luchador, a: Luchador, c: string) => void;
/** Corre hasta el rival, blande el arma de `desde` a `impacto` y golpea. */
const melé = (gesto: { impacto: number; fin: number; desde: number }, fuerte: boolean, adorno?: Adorno): Poder => async (l, a, evs) => {
  await l.correr(suelo(a), l.ficha.alcance!);
  const t = mundo.t, c = color(l), [mano, parte] = arma(l), { impacto, fin, desde } = gesto;
  l.animar(cual(l));
  subir(suelo(l), c, 20, 0.6, 0.8, 0.11);
  void espera(desde).then(() => l.blandir(mano, c, impacto - desde + 0.25, parte));
  if (gesto === COMBO) {
    await hasta(t, 0.66);
    soltar(a.pecho(1.1), { color: c, n: 16, fuerza: 4, vida: 0.4, tam: 0.08, peso: 8 });
    a.encajar(false);
    if (l.u.heroe.id === 'musashi') void l.blandir('l', c, 0.5, parte);
  }
  await hasta(t, impacto, evs);
  void enSuelo('ONDA', suelo(a), c, 0.5, fuerte ? 5 : 3.5, 0.5);
  void alAire('ONDA', a.pecho(), c, 0.3, 2, 0.3);
  if (fuerte) { abrirGrietas(suelo(a), c, 2.6); polvo(suelo(a), 18, 3.2); }
  adorno?.(l, a, c);
  const otra = segundo(evs, l);
  await aplicar(otra > 0 ? evs.slice(0, otra) : evs, l);
  if (otra > 0) { // la naginata vuelve por el otro lado
    void l.blandir(mano, c, 0.3, parte);
    await espera(0.22);
    await aplicar(evs.slice(otra), l);
  }
  await hasta(t, fin);
};
/** El gesto de la habilidad en curso. Quien cura con su básica hace el de su especial. */
const cual = (l: Luchador) => l.u.heroe.especiales[Math.max(0, l.habilidad - 1)].id;
const SALTO = { desde: 0.75, impacto: 1.1, fin: 1.8 }, COMBO = { desde: 0.46, impacto: 1, fin: 1.7 }, ESTOCADA = { desde: 0.6, impacto: 0.8, fin: 1.5 }, GIRO = { desde: 0.4, impacto: 0.85, fin: 1.6 };
/** Reparte los sucesos entre los afectados, cada uno con su luz. */
async function repartir(l: Luchador, evs: Evento[], luz: (x: Luchador) => unknown) {
  const vistos = new Set<Luchador>();
  for (const g of porObjetivo(evs)) {
    const x = de((g[0] as { a: number }).a);
    if (!vistos.has(x) && g[0].tipo !== 'derrota') await luz(x);
    vistos.add(x);
    await aplicar(g, l);
    if (g[0].tipo === 'golpe') await espera(0.16); // no más de tres fogonazos por segundo, por la fotosensibilidad
  }
}
/** Se planta y ruge: la voz se ve en ondas. */
const grito: Poder = async (l, _a, evs) => {
  const t = mundo.t, c = color(l);
  l.animar(cual(l));
  await hasta(t, 0.66);
  for (const x of [0, 0.16, 0.32]) void espera(x).then(() => alAire('ONDA', l.pecho(1.5), c, 0.4, 3.8, 0.6, 0.5));
  void enSuelo('ONDA', suelo(l), c, 0.5, 7, 0.8);
  void fogonazo(l.pecho(), c, 25, 0.5);
  polvo(suelo(l), 16, 2.6);
  await repartir(l, evs, (x) => { if (x !== l) void enSuelo('ONDA', suelo(x), c, 1.8, 0.5, 0.5); });
  await hasta(t, 1.7);
};
/** Hércules deja la clava hincada en el suelo, arroja las cadenas a los rivales, como a Cerbero, y los arrastra de un solo tirón que los provoca. Los tiempos son los de «hercules» en animar.py. */
const duodecimo: Poder = async (l, _a, evs) => {
  const t = mundo.t, c = color(l), rivales = (campo.luchadores as Luchador[]).filter((x) => x.u.bando !== l.u.bando && !x.caido).slice(0, 5);
  const HINCA = 0.74, SALE = 1.12, SUELTA = 1.68, LLEGA = 2.06, CEDEN = 3.24, AFLOJA = 4.4, COGE = 4.82;
  const sube = THREE.MathUtils.smoothstep;
  l.animar(cual(l));
  await hasta(t, HINCA);
  const p = l.hueso('punta_r').setY(0.02), hincada = l.hueso('arma'), giroHincada = l.giroHueso('arma');
  l.vuelo = (sitio, giro) => { const k = sube(mundo.t - t, COGE, COGE + 0.12); sitio.lerpVectors(hincada, sitio, k); giro.slerpQuaternions(giroHincada, giro, k); if (k === 1) l.vuelo = null; };
  abrirGrietas(p, c, 2.8);
  void enSuelo('ONDA', p, c, 0.4, 6, 0.7);
  void fogonazo(p, c, 25, 0.4);
  polvo(p, 18, 2.8);
  soltar(p, { color: '#8a7a66', n: 22, fuerza: 3, sube: 2.4, peso: 9, vida: 0.8, tam: 0.09 });
  await hasta(t, SALE);
  suena('cadenas');
  const mano = () => l.hueso('hand_l').lerp(l.hueso('hand_r'), 0.3), m = mano(), cabos = rivales.map(() => mano().setY(0.05)), salen: THREE.Vector3[] = [], casas = rivales.map((x) => x.raiz.position.clone());
  void cadaCuadro((dt) => { // arrastran por el suelo, vuelan, se enroscan, caen a plomo, se levantan poco a poco al tensarse y vuelven a caer
    const s = mundo.t - t, tensa = sube(s, 2.4, 2.86) * (1 - sube(s, AFLOJA, AFLOJA + 0.2)), cae = Math.max(0, (s - AFLOJA - 0.15) / 0.35), cede = 0.95 * (sube(s, CEDEN - 0.05, 4.2) - sube(s, AFLOJA, AFLOJA + 0.4));
    if (cae) m.y = Math.max(0.05, m.y - 5 * dt); else m.copy(mano()); // al soltarlas, caen donde estaban
    rivales.forEach((x, i) => {
      if (!x.petrificado && !x.caido) x.raiz.position.copy(casas[i]).addScaledVector(suelo(l).clone().sub(casas[i]).normalize(), cede);
      const cabo = cabos[i], k = THREE.MathUtils.clamp((s - SUELTA - 0.02 * i) / (LLEGA - SUELTA - 0.08), 0, 1), pecho = x.pecho(1.1);
      if (!k) cabo.lerp(v3(m.x + 0.14 * (i - 2), 0.05, m.z + 0.14 * (i - 2)), 1 - Math.exp(-7 * dt)); // el cabo va a rastras de la mano
      else { salen[i] ??= cabo.clone(); cabo.lerpVectors(salen[i], pecho, k).y += 1.3 * Math.sin(Math.PI * k); }
      if (cae) cabo.lerp(m, cae * cae).y = Math.max(0.05, cabo.y * (1 - 3 * cae));
      const plomo = sube(s, LLEGA - 0.1, LLEGA + 0.2) * (1 - tensa);
      tender(i, m, cabo, k < 1 ? 0.3 * k : 0.06 + 1.9 * plomo, k < 1 ? 0.16 * k : 0.012 * tensa, cae ? 0 : sube(s, LLEGA - 0.08, LLEGA + 0.16));
    });
    cadenas.count = ESLABONES * rivales.length;
    return !(cadenas.visible = cae < 1);
  });
  await hasta(t, LLEGA + 0.14);
  suena('cadenas');
  for (const x of rivales) for (const k of [0.35, 0.6]) polvo(suelo(l).clone().lerp(suelo(x), k), 3, 0.8); // las cadenas dan en el suelo
  await hasta(t, CEDEN, evs);
  suena('cadenas');
  void enSuelo('ONDA', suelo(l), c, 0.6, 5, 0.6);
  void columna(suelo(l), c, 0.5, 6, 0.9);
  for (const x of rivales) if (!x.petrificado && !x.caido) x.animar('golpe');
  for (const d of [0, 0.2, 0.4, 0.6, 0.8]) void espera(d).then(() => { for (const x of [l, ...rivales]) polvo(x.raiz.position, 3, 0.9); });
  await repartir(l, evs, () => {});
  await hasta(t, COGE + 0.2);
};
/** Alza el arma y la luz cae sobre cada afectado; si las reglas no mandan sucesos, sobre sus compañeros. */
const alza = (luz?: (x: Luchador, c: string, l: Luchador) => void): Poder => async (l, _a, evs) => {
  const t = mundo.t, c = color(l), cae = luz ?? ((x: Luchador) => { void columna(suelo(x), c, 0.5, 7, 1.1); });
  l.animar(cual(l));
  void atardecer(1.2, 0.6);
  await hasta(t, 0.8, evs);
  const p = l.hueso('hand_r').add(v3(0, 0.3, 0));
  void alAire('DESTELLO', p, c, 0.5, 2.6, 0.5);
  void fogonazo(p, c, 35, 0.7);
  void enSuelo('RUNAS', suelo(l), c, 0.8, 3, 1.3, 0.08);
  void enSuelo('ONDA', suelo(l), c, 0.5, 8, 0.8);
  if (!evs.length) for (const x of companeros(l)) { cae(x, c, l); x.bañar(c); }
  avisarTurnos();
  await repartir(l, evs, (x) => cae(x, c, l));
  await hasta(t, 1.9);
};
/** Carga la magia en la mano libre y la suelta: una bola para cada afectado. `cuantas` por cabeza, `ondula` como un vuelo. */
const conjuro = (cuantas = 1, ondula = 0, adorno?: Adorno): Poder => async (l, a, evs) => {
  const t = mundo.t, c = color(l), mano = () => l.hueso('hand_l');
  if (a !== l && a.u.bando !== l.u.bando && evs.some((e) => 'a' in e && e.a === a.u.n)) void l.mirar(suelo(a));
  l.animar(cual(l));
  void atardecer(1.3, 0.7);
  void enSuelo('RUNAS', suelo(l), c, 0.8, 2.8, 1.6, 0.1);
  await cadaCuadro(() => { soltar(mano(), { color: c, n: 2, fuerza: 0.8, vida: 0.4, tam: 0.13, radio: 0.2 }); return mundo.t > t + 0.98; });
  void alAire('DESTELLO', mano(), c, 0.4, 2, 0.35);
  const tocados = [...new Set(evs.flatMap((e) => ('a' in e && e.a !== l.u.n ? [de(e.a)] : [])))];
  const metas = tocados.length ? tocados : companeros(l), dura = Math.max(0, ...metas.map((x) => mano().distanceTo(x.pecho()) / 11));
  void espera(dura - 0.15 * mundo.velocidad).then(() => adelantar(evs));
  await Promise.all(metas.flatMap((x) => Array.from({ length: cuantas }, (_, i) => espera(i * 0.12).then(() => orbe(mano().add(v3(0, i * 0.15, 0)), x.pecho(), c, 0.65, 11, ondula)))));
  avisarTurnos();
  await repartir(l, evs, (x) => { adorno?.(l, x, c); if (x.u.bando === l.u.bando) void columna(suelo(x), c, 0.5, 6, 1); });
  await hasta(t, 2);
};
/** Dispara `n` proyectiles seguidos. */
const disparo = (n: number, rapidez: number): Poder => async (l, a, evs) => {
  const t = mundo.t, c = color(l);
  void l.mirar(suelo(a));
  l.animar(cual(l));
  const sale = () => l.hueso(ARCO.includes(l.u.heroe.id) ? 'punta_l' : 'punta_r');
  const carga = cadaCuadro(() => { soltar(sale(), { color: c, n: 2, fuerza: 0.6, vida: 0.3, tam: 0.1 }); return mundo.t > t + 0.93; });
  await hasta(t, 0.8);
  adelantar(evs);
  await carga;
  void alAire('ONDA', sale(), c, 0.2, 1.4, 0.3);
  await Promise.all(Array.from({ length: n }, (_, i) => espera(i * 0.05).then(() => flecha(sale(), a.pecho(1 + 0.25 * i), rapidez))));
  void alAire('ONDA', a.pecho(), c, 0.3, 2, 0.35);
  avisarTurnos();
  await aplicar(evs, l);
  await hasta(t, 1.6);
};
const explotar: Adorno = (_l, x) => {
  const p = suelo(x);
  void fogonazo(x.pecho(0.6), '#ff8a2a', 50, 0.35);
  soltar(v3(p.x, 0.4, p.z), { color: '#ff9a3a', n: 30, fuerza: 5, sube: 2, vida: 0.6, tam: 0.18, peso: 5 });
  soltar(v3(p.x, 0.4, p.z), { color: '#3a3430', n: 18, fuerza: 2.2, sube: 1, vida: 1.4, tam: 0.4, hasta: 1.4, alfa: 0.5, humo: true });
  abrirGrietas(p, '#ff8a2a', 2);
};
/** Dispara pólvora contra quien digan las reglas, que no siempre es el elegido. */
const tiros = (adorno?: Adorno): Poder => async (l, a, evs) => {
  const golpe = evs.find((e) => e.tipo === 'golpe' && e.de === l.u.n) as Golpe | undefined, x = golpe ? de(golpe.a) : a, t = mundo.t;
  void l.mirar(suelo(x));
  l.animar(cual(l));
  await hasta(t, 0.95, evs);
  await disparar(l, 'r', x.pecho());
  adorno?.(l, x, color(l));
  avisarTurnos();
  await repartir(l, evs, () => {});
  await hasta(t, 1.7);
};
/** Alza el arma, señala al frente y todos responden. */
const ordena = (responde?: (l: Luchador, evs: Evento[], t: number) => Promise<void>): Poder => async (l, _a, evs) => {
  const t = mundo.t, c = color(l);
  l.animar(cual(l));
  await hasta(t, 0.8);
  const p = l.hueso('hand_r');
  void alAire('DESTELLO', p, c, 0.4, 2.2, 0.35);
  void fogonazo(p, c, 25, 0.5);
  void enSuelo('ONDA', suelo(l), c, 0.5, 8, 0.8);
  if (responde) await responde(l, evs, t);
  else {
    if (!evs.length) for (const x of companeros(l)) x.bañar(c);
    avisarTurnos();
    await repartir(l, evs, (x) => { if (x !== l) { subir(suelo(x), c, 22, 0.5, 0.9, 0.11); void enSuelo('ONDA', suelo(x), c, 1.8, 0.5, 0.5); } });
  }
  await hasta(t, 1.9);
};
/** Una bala de cañón, disparada desde detrás de los suyos, para cada uno que reciba un golpe, a tres por segundo. */
const canones = ordena(async (l, evs, t) => {
  const metas = rivalesDe(l, evs);
  const caen = new Map(metas.map((x, i) => [x, espera(i * 0.33).then(() => { const p = suelo(x); return bala(v3(p.x + (l.u.bando ? 9 : -9), 2.5, p.z - 1), x.pecho(0.4), 16, 2.2); })]));
  await hasta(t, 1.25, evs);
  avisarTurnos();
  await repartir(l, evs, async (x) => { if (caen.has(x)) { await caen.get(x); explotar(l, x, '#ffb35a'); } });
});
const luces: Adorno = (_l, a, c) => { void columna(suelo(a), c, 0.5, 8, 0.9); };
const brasas: Adorno = (_l, a, c) => soltar(a.pecho(), { color: c, n: 34, fuerza: 4.5, sube: 1.5, vida: 0.7, tam: 0.13 });
Object.assign(PODERES, {
  templario: melé(SALTO, true, (l) => { void columna(suelo(l), '#ffffff', 0.6, 8, 1); }), ragnar: melé(SALTO, true), cuauhtemoc: melé(SALTO, true, brasas), gilgamesh: melé(SALTO, true, brasas),
  cid: melé(COMBO, false), loki: melé(COMBO, false, brasas), musashi: melé(COMBO, false, brasas), viriato: melé(COMBO, false), mulan: melé(COMBO, false), bonny: melé(COMBO, false, (l, a) => { void disparar(l, 'l', a.pecho()); }),
  tomoe1: melé(ESTOCADA, false), boudica: melé(ESTOCADA, true, brasas), tomoe: melé(GIRO, false), guanyu: melé(GIRO, true, brasas),
  hercules: duodecimo, legionario: grito, momia: grito, escudera: grito, inmortal: grito, terracota: grito,
  isis1: alza(), adriano: alza(), odin1: alza(), quetzalcoatl1: alza(),
  ragnar1: alza((x) => { for (let i = 0; i < 6; i++) void espera(i * 0.06).then(() => soltar(suelo(x), { color: '#7dff4a', n: 8, fuerza: 1.2, sube: 1.4, vida: 0.8, tam: 0.14, radio: 0.6 })); }),
  amaterasu1: alza((x, c) => { void haz(() => v3(suelo(x).x - 1, 9, suelo(x).z - 2), () => x.pecho(), c, 0.7, 0.03, 0.4); }),
  amaterasu: conjuro(), moctezuma: conjuro(), quetzalcoatl: conjuro(1, 0.35), odin: conjuro(2, 0.5), morrigan: conjuro(3, 0.5, brasas),
  mirmidon: melé(ESTOCADA, false), almogavar: melé(ESTOCADA, true, brasas), cuchulainn: melé(ESTOCADA, true, brasas), constantino: melé(ESTOCADA, false, luces), grant: melé(ESTOCADA, true), napoleon: melé(ESTOCADA, false, brasas), nelson: melé(ESTOCADA, false),
  rostam: melé(SALTO, true, brasas), godofredo: melé(SALTO, true, luces), varego: melé(SALTO, true), ilia: melé(SALTO, true, brasas), carlomagno: melé(SALTO, true, luces),
  molay: melé(COMBO, false, (l, a, c) => { brasas(l, a, c); subir(suelo(a), '#ff6a1a', 40, 0.5, 1, 0.14); }), ricardo: melé(COMBO, false), belisario: melé(COMBO, false), pedro: melé(COMBO, true), almanzor: melé(COMBO, false, brasas),
  pelayo: grito, khutulun: grito, enkidu: grito, vercingetorix: grito, grace: grito, teutonico: grito, ivan: grito, nevski: grito, brigada: grito, wellington: grito, tariq: grito,
  trajano: alza(), ciro: alza(), anahita: alza(), hammurabi: alza(), justiniano: alza(), catalina: alza(), lincoln: alza(), luis: alza(), nightingale: alza(), soliman: alza(), abderraman: alza(),
  marduk: alza((x, c) => { for (let i = 0; i < 16; i++) void espera(i * 0.035).then(() => { const g = i * 0.9, p = suelo(x); soltar(v3(p.x + Math.cos(g) * 0.7, 0.2 + i * 0.13, p.z + Math.sin(g) * 0.7), { color: i % 2 ? c : '#d8e4f0', n: 5, fuerza: 1.4, sube: 1, vida: 0.7, tam: 0.24, hasta: 0.6, alfa: 0.5, humo: true }); }); }),
  huitzilopochtli: conjuro(2, 0.4, brasas), tezcatlipoca: conjuro(1, 0.5), jerjes: conjuro(), anahita1: conjuro(3, 0.3), nuwa: conjuro(1, 0.3), enheduanna: conjuro(), matasanos: conjuro(), hospitalario: conjuro(), hildegarda: conjuro(1, 0.2), teodora: conjuro(1, 0.6), ana: conjuro(), rasputin: conjuro(1, 0.4),
  tubman: conjuro(), richelieu: conjuro(), wallada: conjuro(2, 0.3), averroes: conjuro(),
  drake: canones, sherman: canones, mehmed: canones, barbarroja: canones, batu: ordena(), suntzu: ordena(), chingshih: ordena(), tudor: ordena(),
  enrique: ordena(async (l, evs, t) => { lluvia(evs); await hasta(t, 1.45, evs); await repartir(l, evs, () => {}); }), arquero: PODERES.gengis, subotai: PODERES.gengis,
  jenizaro: tiros((_l, a) => polvo(suelo(a), 14, 2.6)),
  // Hierro y sangre: le enseña un tratado al rival, lo tira al suelo y carga con el sable, que cae de arriba abajo.
  async bismarck(l, a, evs) {
    const t = mundo.t, GOLPE = 0.62, meta = suelo(a), c = color(l), [mano, parte] = arma(l); // los mismos tiempos que sus gestos en animar.py
    void l.mirar(meta);
    l.animar('bismarck');
    await hasta(t, 0.56); // la mano está detrás de la espalda
    const barras = [l, ...companeros(l)].map((x) => x.barras).filter((b) => b.visible);
    for (const b of barras) b.visible = false; // taparían el tratado
    void cogerTratado(l);
    await hasta(t, 2.02);
    void tirarTratado(l, meta, 1.7);
    await hasta(t, 2.62);
    for (const b of barras) b.visible = true;
    await l.correr(meta, l.ficha.alcance!);
    const carga = mundo.t;
    l.animar('hierro');
    void hasta(carga, 0.46).then(() => l.blandir(mano, c, 0.4, parte));
    await hasta(carga, GOLPE, evs);
    const herida = a.pecho(1);
    soltar(herida, { color: '#ffb861', n: 34, fuerza: 5.5, vida: 0.45, tam: 0.07, peso: 9 }); // hierro
    soltar(herida, { color: '#a3121c', n: 22, fuerza: 3.4, vida: 0.6, tam: 0.1, peso: 9 }); // y sangre
    polvo(suelo(a), 16, 3);
    await aplicar(evs, l);
    await hasta(carga, 1.1);
    void retirarTratado();
    await hasta(carga, 1.35);
  },
  // Muérdago: saca el ramo de bajo el manto, lo alza ante los suyos y lo sacude; las hojas y las bayas caen sobre los que cura
  async druida(l, _a, evs) {
    const t = mundo.t, tocados = [...new Set(evs.flatMap((e) => ('a' in e ? [de(e.a)] : [])))].filter((x) => x.u.bando === l.u.bando);
    l.animar('druida');
    await hasta(t, 0.52); // la mano está bajo el manto
    const guardar = await cogerRamo(l);
    void hasta(t, 2.98).then(guardar);
    await hasta(t, 1.56);
    for (const x of tocados.length ? tocados : [l]) deshojar(x);
    await hasta(t, 1.56 + LLUVIA + 0.25, evs);
    avisarTurnos();
    await repartir(l, evs, () => {});
    await hasta(t, 3.6);
  },
  // Cañonazo: se mete el sable en la faja, un cañón aparece ante ella, lo ceba con la mecha y la bala vuela hasta el rival.
  async agustina(l, a, evs) {
    const t = mundo.t, CEBA = 2.42, FUEGO = 2.64; // el oído prende y el cañón dispara, en animar.py
    void l.mirar(suelo(a));
    l.animar('agustina');
    await hasta(t, 0.9); // ya de cara al rival
    const canon = emplazar(l);
    void hasta(t, CEBA).then(() => cadaCuadro(() => { soltar(canon.oido(), { color: '#ffd890', n: 3, fuerza: 1.1, sube: 2.4, vida: 0.25, tam: 0.06, radio: 0.01 }); return mundo.t > t + FUEGO; }));
    await hasta(t, FUEGO, evs);
    canon.apagarMecha();
    const boca = canon.boca(), blanco = a.pecho(1), hacia = blanco.clone().sub(boca).normalize();
    void alAire('DESTELLO', boca, '#ffd08a', 0.5, 2.6, 0.16);
    void fogonazo(boca, '#ffa04a', 55, 0.25);
    soltar(boca, { color: '#ffb35a', n: 30, fuerza: 7, vida: 0.26, tam: 0.15, hacia });
    soltar(boca, { color: '#b8b0a8', n: 32, fuerza: 2.6, sube: 0.5, vida: 1.6, tam: 0.3, hasta: 1.5, alfa: 0.4, humo: true, hacia });
    polvo(v3(boca.x, 0, boca.z), 12, 2.2);
    void canon.recular();
    await canon.bala(blanco);
    explotar(l, a, '#ffb35a');
    polvo(suelo(a), 18, 3);
    avisarTurnos();
    await repartir(l, evs, (x) => { if (x !== a) brasas(l, x, color(l)); }); // la metralla
    await hasta(t, 3.45);
    await canon.retirar();
    await hasta(t, 4.75);
  },
  // Ceriñola: alza la bengala, dos arcabuceros llegan al paso a sus lados y encaran, y al bajarla disparan los dos a la vez.
  async capitan(l, a, evs) {
    const t = mundo.t, FUEGO = 2.05; // la voz de fuego y el retroceso, en animar.py
    void l.mirar(suelo(a));
    l.animar('capitan');
    await hasta(t, 0.3); // ya de cara al rival, para que ellos también lo encaren
    await arcabuceros.llegar(l.raiz);
    await hasta(t, FUEGO, evs);
    const p = a.pecho(), balas = arcabuceros.huesos('punta_r').map((boca) => { polvora(boca, p); return bolaDePlomo(boca, p, RAPIDEZ.arcabuz); });
    await Promise.all(balas);
    polvo(suelo(a), 10, 2);
    await aplicar(evs, l);
    await hasta(t, 2.75);
    await arcabuceros.retirar('#ffd98a');
  },
  // Montgisard: reza rodilla en tierra ante la cruz de su espada, que se enciende, y al alzarla cae sobre cada uno de los suyos la luz de la cruz de Jerusalén.
  async balduino(l, _a, evs) {
    const t = mundo.t, c = color(l), ORO = '#ffc85a', ALZA = 2.2; // los tiempos, en animar.py
    const cae = (x: Luchador) => {
      void columna(suelo(x), c, 0.55, 7, 1.2);
      void enSuelo('JERUSALEN', suelo(x), ORO, 0.9, 2.2, 1.8);
      soltar(x.pecho(2.4), { color: ORO, n: 26, fuerza: 0.5, vida: 1.3, tam: 0.09, peso: 1.6, radio: 0.7 });
    };
    l.animar('balduino');
    await hasta(t, 0.55);
    const cruz = l.hueso('punta_r').setY(0);
    void atardecer(2, 0.6);
    void enSuelo('JERUSALEN', cruz, ORO, 1.4, 2.6, 2.1);
    await cadaCuadro(() => {
      subir(cruz, ORO, 1, 0.75, 1.3);
      soltar(l.hueso('punta_r').lerp(l.hueso('hand_r'), Math.random()), { color: c, n: 1, fuerza: 0.25, sube: 0.5, vida: 0.7, tam: 0.11, radio: 0.06 });
      return mundo.t > t + ALZA;
    });
    const p = l.hueso('punta_r');
    void fogonazo(p, c, 35, 0.8);
    void alAire('DESTELLO', p, c, 0.5, 2.6, 0.6);
    void enSuelo('ONDA', suelo(l), ORO, 0.5, 9, 0.9);
    if (!evs.length) for (const x of companeros(l)) { cae(x); x.bañar(c); }
    avisarTurnos();
    await repartir(l, evs, cae);
    await hasta(t, 3.6);
  },
  // Orden oblicuo: planta el bastón y señala al rival. Cuatro granaderos forman al sesgo en el centro, apuntan al frente y, cuando baja el brazo, el fuego recorre la línea. Las balas van rectas: solo acusan el golpe los que dicen las reglas.
  async federico(l, a, evs) {
    const t = mundo.t, FUEGO = 2.72, CADA = 0.08, bando = l.u.bando; // el brazo que cae y el retroceso, en animar.py; CADA es el escalón de `granaderos`
    const centro = new THREE.Object3D();
    centro.position.set(bando ? 0.7 : -1.2, 0, bando ? -0.35 : -1); // entre los puestos de los suyos, para no atravesarlos al llegar
    centro.rotation.y = bando ? -Math.PI / 2 : Math.PI / 2;
    void l.mirar(suelo(a));
    l.animar('federico');
    await hasta(t, FUEGO - 1.66);
    await granaderos.llegar(centro);
    await hasta(t, FUEGO, evs);
    const frente = v3(bando ? -1 : 1, 0, 0), balas = [0, 1, 2, 3].map(async (i) => {
      await hasta(t, FUEGO + (3 - i) * CADA);
      const boca = granaderos.huesos('punta_r')[i], p = boca.clone().addScaledVector(frente, 9);
      polvora(boca, p, i === 3); // un solo fogonazo por descarga, por la fotosensibilidad
      soltar(boca, { color: '#e8e4dc', n: 34, fuerza: 1.7, sube: 0.35, vida: 1.7, tam: 0.22, hasta: 1.15, alfa: 0.5, humo: true, hacia: frente }); // la humareda de la pólvora negra
      await bolaDePlomo(boca, p, RAPIDEZ.granadero);
    });
    await hasta(t, FUEGO + 0.2); // a mitad de la descarga
    await aplicar(evs, l);
    await Promise.all(balas);
    await hasta(t, 3.7);
    await granaderos.retirar('#7aa0ff');
  },
  // Las cuentas: tiende la bengala a los suyos, de un lado a otro, y sobre cada uno cae un puñado de monedas de oro.
  async capitan1(l, _a, evs) {
    const t = mundo.t, c = color(l), paga = (x: Luchador) => { soltar(x.pecho(2.5), { color: '#ffc94a', n: 34, fuerza: 1.1, sube: 0.6, vida: 1.1, tam: 0.1, hasta: 0.08, peso: 7, radio: 0.4 }); };
    l.animar('capitan1');
    await hasta(t, 0.8, evs);
    if (!evs.length) for (const x of companeros(l)) { paga(x); x.bañar(c); }
    avisarTurnos();
    await repartir(l, evs, paga);
    await hasta(t, 1.9);
  },
  // Espolón: desenvaina, apunta al rival y su trirreme entra por detrás de los suyos, sobre su propia ola, y lo embiste.
  async artemisia(l, a, evs) {
    const t = mundo.t, c = color(l), p = suelo(a).clone(), GOLPE = 1.95, trirreme = travesia(p, l.u.bando ? -1 : 1);
    void l.mirar(p);
    l.animar('artemisia');
    void espera(0.1).then(() => l.blandir('r', c, 0.7));
    const golpe = hasta(t, GOLPE, evs).then(() => {
      suena('chapoteo');
      void alAire('DESTELLO', a.pecho(0.6), c, 0.5, 2.6, 0.22);
      // La ola revienta contra el rival: gotas gruesas que vuelan con el barco y vuelven a caer, y una cortina de agua pulverizada.
      const b = v3(p.x, 0.3, p.z);
      soltar(b, { color: '#ffffff', n: 170, fuerza: 4.4, sube: 6, vida: 1.2, tam: 0.15, hasta: 0.05, peso: 11, freno: 0.3, humo: true, radio: 0.5, hacia: trirreme.rumbo });
      soltar(b, { color: '#e4f3f6', n: 45, fuerza: 2.8, sube: 4.4, vida: 1, tam: 0.35, hasta: 0.95, alfa: 0.6, peso: 7, freno: 0.6, humo: true, radio: 0.6 });
      void durante(0.7, (k) => { suelo(a).copy(p).addScaledVector(trirreme.rumbo, 0.5 * Math.sin(k * Math.PI)); });
      return aplicar(evs, l);
    });
    await hasta(t, 0.75);
    await trirreme.embestir(GOLPE - 0.75);
    await golpe;
    await hasta(t, 2.9);
  },
  // Picado: se cala las gafas y se desvanece; su triplano baja del cielo, recorre las filas rivales de atrás adelante y su ráfaga pasa por cada uno. Al volver se sube las gafas.
  async baronrojo(l, _a, evs) {
    const t = mundo.t, s = l.u.bando ? -1 : 1, suave = THREE.MathUtils.smoothstep;
    l.animar('baronrojo');
    await hasta(t, 1.1);
    humareda(l);
    await l.desvanecer(true);
    const grupos = porObjetivo(evs), suyo = (g: Evento[]) => g[0].tipo === 'golpe' && g[0].de === l.u.n && !g[0].reflejo, victima = (g: Evento[]) => de((g[0] as Golpe).a);
    const golpes = grupos.filter(suyo).sort((g, h) => suelo(victima(g)).z - suelo(victima(h)).z), puntos = golpes.map((g) => suelo(victima(g)).clone());
    const t1 = mundo.t, DURA = 1.9, ABRE = 0.5, CADA = 0.2; // la ráfaga tarda CADA de un punto del barrido al siguiente: entra por detrás del último y sale por delante del primero
    const barrido = new THREE.CatmullRomCurve3([puntos[0].clone().add(v3(-0.4 * s, 0, -2)), ...puntos, puntos.at(-1)!.clone().add(v3(0.4 * s, 0, 2))]), pasos = puntos.length + 1;
    const x = puntos.reduce((n, p) => n + p.x, 0) / puntos.length;
    let balas = 0, tiros = 0;
    const vuelo = pilotar(l, DURA, (k) => v3(x, 3 + (k < 0.59 ? 0.02 : 0.06) * (22 * k - 13) ** 2, 22 * k - 16), (k) => s * 0.35 * suave(k, 0.6, 1), () => {
      const av = (mundo.t - t1 - ABRE) / (CADA * pasos);
      if (av < 0 || av > 1 || mundo.t < balas) return;
      balas = mundo.t + 0.05;
      void ametrallar(barrido.getPoint(av).setY(0.05), tiros % 2 ? 1 : -1, !tiros++, true);
    });
    await Promise.all(golpes.map(async (g, i) => {
      await hasta(t1, ABRE + CADA * (i + 1), g);
      await ametrallar(victima(g).pecho(), i % 2 ? 1 : -1, false);
      await aplicar(g, l);
    }));
    avisarTurnos();
    for (const g of grupos) if (!suyo(g)) await aplicar(g, l);
    await vuelo;
    if (l.caido) return; // un reflejo puede derribarlo en pleno vuelo
    l.animar('aterriza');
    humareda(l);
    await l.desvanecer(false);
    await espera(0.9);
  },
  // Uno para todos: tres estocadas, y cada una enseña su golpe.
  async dartagnan(l, a, evs) {
    await l.correr(suelo(a), l.ficha.alcance!);
    const t = mundo.t, c = color(l);
    l.animar('dartagnan');
    for (const x of [0.5, 0.9, 1.3]) {
      void espera(t + x - 0.15 - mundo.t).then(() => l.blandir('r', c, 0.25, 0.6));
      const otra = segundo(evs, l), suyos = otra > 0 && x < 1.3 ? evs.slice(0, otra) : evs;
      evs = evs.slice(suyos.length);
      await hasta(t, x, suyos);
      void alAire('ONDA', a.pecho(), c, 0.2, 1.4, 0.25);
      await aplicar(suyos, l);
    }
    await hasta(t, 1.85);
  },
  // Hechizo de Ishtar: el arco se le deshace en luz, se lleva los dedos a los labios y le manda un beso al rival, que embrujado golpea a su compañero. Si está solo, solo le hiere.
  async ishtar(l, a, evs) {
    const t = mundo.t, c = color(l), golpe = evs.find((e) => e.tipo === 'golpe') as Golpe | undefined, BESO = 1.74;
    void l.mirar(suelo(a));
    l.animar('ishtar');
    await hasta(t, 0.3);
    soltar(l.hueso('hand_l'), { color: '#ffd27a', n: 26, fuerza: 0.9, vida: 0.7, tam: 0.1, radio: 0.4, sube: 0.5 });
    await hasta(t, 1);
    await cadaCuadro(() => { soltar(l.hueso('punta_l'), { color: c, n: 2, fuerza: 0.35, vida: 0.4, tam: 0.09 }); return mundo.t > t + BESO; });
    void alAire('HALO', l.hueso('punta_l'), c, 0.3, 1.1, 0.4, 0.7);
    await orbe(l.hueso('punta_l'), a.pecho(), c, 0.6, 13, 0.3);
    void enSuelo('RUNAS', suelo(a), c, 0.6, 2.4, 1.4, 0.1);
    a.bañar(c);
    if (golpe && golpe.de !== l.u.n) {
      await a.mirar(suelo(de(golpe.a)));
      const g = mundo.t;
      a.animar('ataque');
      await hasta(g, a.ficha.impacto ?? IMPACTO, evs);
      await aplicar(evs, l);
      await hasta(g, 1.4);
      await a.volver();
    } else await aplicar(evs, l);
    await hasta(t, 3.5);
  },
  // Sema: gira con una mano al cielo y otra a la tierra, y la calma llega a todos.
  async derviche(l, _a, evs) {
    const t = mundo.t, c = color(l);
    l.animar('derviche');
    void atardecer(1.8, 0.75);
    void enSuelo('RUNAS', suelo(l), '#ffe8b0', 0.8, 3.2, 2, 0.4);
    const giro = cadaCuadro(() => {
      for (const s of [0, 2.1, 4.2]) { const g = mundo.t * 7 + s, p = suelo(l); soltar(v3(p.x + Math.cos(g) * 1.2, 0.2 + (mundo.t - t) * 0.9, p.z + Math.sin(g) * 1.2), { color: s ? c : '#ffe8b0', n: 1, fuerza: 0.2, vida: 0.8, tam: 0.15 }); }
      return mundo.t > t + 1.9;
    });
    await hasta(t, 1.1);
    void enSuelo('ONDA', suelo(l), c, 0.5, 8, 0.9);
    avisarTurnos();
    await repartir(l, evs, (x) => { void columna(suelo(x), '#ffe8b0', 0.5, 6, 1); });
    await giro;
    await hasta(t, 2.25);
  },
  // Cielo Eterno: dos golpes de tambor, y al alzar la maza baja el cielo sobre el aliado.
  async chamana(l, _a, evs) {
    const t = mundo.t, c = color(l);
    l.animar('chamana');
    void atardecer(1.4, 0.75);
    for (const x of [0.38, 0.66]) { await hasta(t, x); void alAire('ONDA', l.hueso('hand_l'), c, 0.3, 3.4, 0.6, 0.6); void enSuelo('ONDA', suelo(l), c, 0.5, 5, 0.6); }
    await hasta(t, 0.98);
    void alAire('DESTELLO', l.hueso('punta_r'), c, 0.4, 2.2, 0.4);
    avisarTurnos();
    await repartir(l, evs, (x) => { void columna(suelo(x), c, 0.7, 9, 1.4); void enSuelo('RUNAS', suelo(x), c, 0.5, 2.2, 1.2, 0.1); });
    await hasta(t, 1.95);
  },
  jinete: disparo(1, 20), ninja: disparo(3, 24),
} satisfies Record<string, Poder>);
let proximo = 0;
/** Lo que desprenden siempre algunos: humo y brasas de las mechas de Barbanegra, chispas del rayo de Zeus. */
export function ambiente() {
  if (mundo.t < proximo) return;
  proximo = mundo.t + 0.14;
  for (const l of campo.luchadores as Luchador[]) {
    if (l.caido || petrificados.has(l.u.n)) continue;
    if (l.u.heroe.id === 'zeus') soltar(l.hueso('hand_r'), { color: '#ffe28a', n: 2, fuerza: 0.7, vida: 0.35, tam: 0.08, radio: 0.45 });
    if (l.u.heroe.id === 'barbanegra') {
      const c = l.hueso('head').add(v3(0, 0.1, 0));
      soltar(c, { color: '#ff7a2a', n: 1, fuerza: 0.2, sube: 0.3, vida: 0.6, tam: 0.07, radio: 0.22 });
      soltar(c, { color: '#6a625c', n: 1, fuerza: 0.1, sube: 0.5, vida: 1.6, tam: 0.1, hasta: 0.45, alfa: 0.2, humo: true, freno: 0.4, radio: 0.2 });
    }
  }
}
/** Lo que hacen con la básica quienes nunca atacan. */
const sanar = alza();
/** Anuncia la habilidad, si no es el ataque básico, y la devuelve. */
export function anunciar(evs: Evento[], u: Unidad, habilidad: number) {
  const especial = u.heroe.especiales[habilidad - 1];
  if (especial || u.heroe.cura) {
    const nombre = especial?.nombre ?? u.heroe.basica.nombre;
    sonar(evs.shift()!, unidades());
    campo.anunciar(nombre, u.bando);
    campo.decir(`${u.heroe.nombre} usa ${nombre}.`);
  }
  return especial;
}
/** Representa una acción completa: el ataque o la habilidad, los contragolpes y la vuelta a su sitio. */
export async function jugar(evs: Evento[], u: Unidad, habilidad: number, objetivo: Unidad) {
  const l = de(u.n), [suyos, contras] = separar(evs, u.n), especial = anunciar(suyos, u, habilidad);
  l.habilidad = habilidad;
  for (const ataque of !especial && u.heroe.id === 'hercules' ? [suyos] : porAtaque(suyos)) { // Hércules enlaza los dos clavazos en basico(); los demás, si atacan otra vez, repiten la animación sin volver a su sitio
    await l.acabar();
    await (especial ? PODERES[especial.id] : u.heroe.cura ? sanar : basico)(l, de(objetivo.n), ataque);
  }
  avisarTurnos();
  for (const c of contras) {
    if (responde(c[0], u)) { await l.acabar(); await l.volver(); }
    await contragolpear(c);
  }
  await l.volver();
  sincronizar();
}
export function sincronizar() {
  for (const l of campo.luchadores) {
    if (!l.u.efectos.aturdimiento) petrificados.delete(l.u.n);
    l.sincronizar(petrificados.has(l.u.n));
    l.barra = l.u.barra;
  }
}
