// Sonido del juego. Todo son grabaciones de Freesound con licencia CC0 o Atribución (public/sonidos/CREDITOS.md), que prepara scripts/sonidos.py.
// Qué suena con cada arma, habilidad y campo está en partitura.ts. Los efectos salen de los eventos de las reglas y de lo que se ve en la batalla,
// así que un héroe o una habilidad nuevos suenan sin tocar este archivo.
import tomas from './tomas.json' with { type: 'json' };
import { ARMAS, ARMA_DE, EFECTOS_DE, FILOS, HABILIDADES, MALES, MUJERES, MUSICA, VOZ_DE, type Arma, type Grabacion, type Sonido } from './partitura.ts';
import type { Evento } from './reglas/combate.ts';
import { BARCOS } from './reglas/barcos.ts';
import { HEROES } from './reglas/heroes.ts';

const CLAVE = 'eones-de-gloria-sonido';
const CANALES = ['musica', 'efectos'] as const;
type Canal = (typeof CANALES)[number];
type Pista = keyof typeof MUSICA;

const volumen: Record<Canal, number> = { musica: 0.5, efectos: 0.8 };
try {
  const guardado = JSON.parse(localStorage.getItem(CLAVE) ?? '{}');
  for (const c of CANALES) if (typeof guardado?.[c] === 'number' && guardado[c] >= 0 && guardado[c] <= 1) volumen[c] = guardado[c];
} catch { /* sin guardado: valen los volúmenes de fábrica */ }
// Al cuadrado: así el cambio se oye repartido por todo el recorrido del control.
const ganancia = (c: Canal) => volumen[c] ** 2;

let ctx: AudioContext | undefined;
const buses = {} as Record<Canal, GainNode>;

// Los navegadores solo dejan sonar tras un gesto del jugador: el audio se abre con el primero. Con el dedo cuenta el levantarlo, no el posarlo.
function abrir() {
  // Algunos móviles crean el audio parado o lo paran al cambiar de aplicación: cada gesto lo reanuda.
  if (ctx?.state === 'suspended') void ctx.resume();
  if (cancion?.paused) void cancion.play().catch(() => {});
  if (ctx || !window.AudioContext) return;
  ctx = new AudioContext();
  const limitador = ctx.createDynamicsCompressor(); // red de seguridad si coinciden muchos sonidos: solo toca los picos, para que la música no suba y baje
  limitador.threshold.value = -6;
  limitador.knee.value = 4;
  limitador.ratio.value = 14;
  limitador.release.value = 0.15;
  limitador.connect(ctx.destination);
  for (const c of CANALES) {
    buses[c] = ctx.createGain();
    buses[c].gain.value = ganancia(c);
    buses[c].connect(limitador);
  }
  // Los de los menús, primero.
  for (const [nombre, cuantas] of Object.entries(tomas).sort(([a], [b]) => Number(b.startsWith('ui-')) - Number(a.startsWith('ui-')))) for (let i = 1; i <= cuantas; i++) void bajar(`${nombre}-${i}`);
  clearTimeout(espera);
  void ambientar();
}
for (const gesto of ['pointerdown', 'pointerup', 'keydown']) addEventListener(gesto, abrir, { capture: true });
// Con la pestaña oculta el juego calla.
document.addEventListener('visibilitychange', () => {
  void (document.hidden ? ctx?.suspend() : ctx?.resume());
  if (document.hidden) cancion?.pause(); else if (ctx) void cancion?.play().catch(() => {});
});

// ---- Grabaciones ----

/** Comprimidas hasta la primera vez que suenan: abiertas todas ocuparían unos 80 MB. */
const grabaciones = new Map<string, ArrayBuffer | Promise<AudioBuffer>>();
const bajar = (nombre: string) => fetch(`sonidos/${nombre}.mp3`).then((r) => { if (!r.ok) throw new Error(nombre); return r.arrayBuffer(); })
  .then((datos) => { grabaciones.set(nombre, datos); }).catch(() => { /* sin la grabación, silencio */ });
async function leer(nombre: string) {
  let datos = grabaciones.get(nombre);
  if (datos instanceof ArrayBuffer) grabaciones.set(nombre, (datos = ctx!.decodeAudioData(datos)));
  return datos;
}

const huella = (texto: string) => [...texto].reduce((n, c) => (n * 31 + c.charCodeAt(0)) >>> 0, 7);
const ultima = new Map<string, number>(), cuando = new Map<string, number>();
interface Ajustes {
  vol?: number;
  /** La acelera o la frena, y con ello la hace más aguda o más grave. */
  ritmo?: number;
  /** Segundos que tienen que pasar antes de que vuelva a sonar otra igual: varios golpes a la vez no se amontonan. */
  hueco?: number;
  /** De qué lado se oye: -1 es la izquierda. */
  lado?: number;
  /** Segundos que tarda en empezar. */
  tras?: number;
}
/** Hace sonar una toma al azar de una grabación, nunca la misma dos veces seguidas, con el tono y el volumen un poco cambiados. */
export function suena(nombre: Grabacion, { vol = 1, ritmo = 1, hueco = 0.07, lado = 0, tras = 0 }: Ajustes = {}) {
  if (!ctx || ctx.state !== 'running') return;
  const t = ctx.currentTime + tras, n = tomas[nombre];
  if (Math.abs(t - (cuando.get(nombre) ?? -9)) < hueco) return;
  cuando.set(nombre, t);
  const antes = ultima.get(nombre) ?? 0, toma = n < 2 ? 1 : ((antes + Math.floor(Math.random() * (n - 1))) % n) + 1;
  ultima.set(nombre, toma);
  void leer(`${nombre}-${toma}`).then((buffer) => {
    if (!buffer) return;
    const f = ctx!.createBufferSource(), g = ctx!.createGain(), p = ctx!.createStereoPanner();
    f.buffer = buffer;
    f.playbackRate.value = ritmo * (0.95 + Math.random() * 0.1);
    g.gain.value = vol * (0.85 + Math.random() * 0.2);
    p.pan.value = lado;
    f.connect(g).connect(p).connect(buses.efectos);
    f.start(t);
  }).catch(() => { /* una grabación estropeada no suena */ });
}

// ---- Batalla ----

interface Quien { heroe: { id: string; papel: string; especiales: { nombre: string }[] }; bando: number }
const ladoDe = (q: Quien) => (q.bando ? 0.35 : -0.35);
/** Un sonido de un personaje. Si es una voz, la suya: de hombre o de mujer, y algo más grave o más aguda que las demás según su id. */
function deQuien(q: Quien, s: Sonido, a: Ajustes = {}) {
  const { id } = q.heroe, todo = { lado: ladoDe(q), ...a };
  if (s !== 'grito' && s !== 'esfuerzo' && s !== 'dolor' && s !== 'muerte') return suena(s, todo);
  if (!HEROES[id]) return; // ni los barcos ni las aeronaves gritan
  suena(VOZ_DE[id] ?? `${s}-${MUJERES.has(id) ? 'm' : 'h'}`, { ...todo, ritmo: (a.ritmo ?? 1) * (0.92 + (huella(id) % 17) / 100) });
}

/** Habilidad que se está usando y quién la usa: sus golpes suenan como diga la partitura hasta el turno siguiente. */
let enUso: { u: number; arma?: Arma } | null = null;
const armaDe = (n: number, { heroe }: Quien): Arma => (enUso?.u === n && enUso.arma) || ARMA_DE[heroe.id] || (heroe.papel === 'Control' || heroe.papel === 'Sanadora' ? 'magia' : 'espada');

/** Suena un evento de la batalla. De un golpe, lo que se oye al salir: el impacto lo pone `sonarImpacto` cuando se ve. */
export function sonar(e: Evento, unidades: Quien[]) {
  switch (e.tipo) {
    case 'turno': enUso = null; break;
    case 'habilidad': {
      const q = unidades[e.u], propia = q.heroe.especiales.some((x) => x.nombre === e.nombre) ? HABILIDADES[e.nombre] ?? { suena: ['grito'] } : undefined;
      enUso = { u: e.u, arma: propia?.arma };
      if (!propia) deQuien(q, 'esfuerzo'); // una asistencia o un contragolpe
      propia?.suena.forEach((s, i) => deQuien(q, s, { tras: i * 0.25, vol: i ? 0.8 : 1 }));
      break;
    }
    case 'golpe': {
      if (e.reflejo) break;
      const q = unidades[e.de], arma = armaDe(e.de, q);
      suena(ARMAS[arma][0], { lado: ladoDe(q) });
      if (FILOS.has(arma) && Math.random() < 0.4) deQuien(q, 'esfuerzo', { vol: 0.8, hueco: 0.6 });
      break;
    }
    case 'veneno': deQuien(unidades[e.a], MALES[e.causa]); break;
    case 'sacrificio': deQuien(unidades[e.a], 'sangre'); break;
    case 'cura': deQuien(unidades[e.a], 'cura', { hueco: 0.5 }); break;
    case 'proteccion': deQuien(unidades[e.a], 'escudo', { vol: 0.5, ritmo: 0.8, hueco: 0.5 }); break;
    case 'efecto': {
      const [s, ritmo] = EFECTOS_DE[e.efecto];
      deQuien(unidades[e.a], s, { ritmo, vol: 0.7, hueco: 0.5 });
      break;
    }
    case 'aturdido': deQuien(unidades[e.u], 'mareo'); break;
    case 'resiste': deQuien(unidades[e.a], 'burbuja', { ritmo: 1.3 }); break;
    case 'refuerzo': deQuien(unidades[e.a], 'contramaestre'); deQuien(unidades[e.a], 'remos', { tras: 0.4 }); break;
    case 'derrota': {
      const q = unidades[e.a];
      if (HEROES[q.heroe.id]) { deQuien(q, 'muerte', { hueco: 0.3 }); break; }
      deQuien(q, 'explosion');
      if (!BARCOS[q.heroe.id]) { deQuien(q, 'silbido', { tras: 0.4, ritmo: 0.7 }); break; }
      // Un barco, además, cruje y se hunde.
      deQuien(q, 'madera', { tras: 0.3 });
      deQuien(q, 'crujido', { tras: 0.8 });
      deQuien(q, 'chapoteo', { tras: 1.6, ritmo: 0.7 });
      break;
    }
    case 'altura': deQuien(unidades[e.a], e.causa === 'pica' || e.causa === 'barrena' ? 'silbido' : 'viento', { hueco: 0.5, vol: 0.8, ritmo: e.causa === 'sube' ? 1.25 : 0.8 }); break;
    case 'marca': if (e.altura !== null) suena('silbato', { lado: 0.35 }); break; // el zepelín siempre es del rival
    case 'revive': deQuien(unidades[e.a], 'revive'); break;
  }
}

/** El golpe al dar en el rival. Contra la protección suena a metal; sin ella, a carne; y en un barco, a madera. */
export function sonarImpacto(e: Extract<Evento, { tipo: 'golpe' }>, unidades: Quien[]) {
  const a = unidades[e.a], arma = armaDe(e.de, unidades[e.de]), lado = ladoDe(a);
  if (e.esquiva) { suena('vuelo', { lado, ritmo: 1.3 }); return; }
  if (BARCOS[a.heroe.id]) suena('madera', { lado, vol: 0.8 });
  const metal = e.proteccion > 0 && !BARCOS[a.heroe.id];
  if (metal) suena(FILOS.has(arma) ? 'acero' : 'escudo', { lado });
  suena(ARMAS[arma][1], { lado, vol: metal ? 0.6 : 1 });
  if (!e.critico) { if (Math.random() < 0.25) deQuien(a, 'dolor', { vol: 0.7, hueco: 1 }); return; }
  suena('critico', { lado });
  if (e.vida > 0) deQuien(a, 'dolor', { hueco: 0.4, tras: 0.05 });
}

/** Una nota de cada carta de un sobre, al ritmo con el que aparecen; las mejores, con brillo. */
export function sonarCartas(rarezas: number[]) {
  suena('ui-sobre');
  rarezas.forEach((r, i) => {
    suena('ui-carta', { tras: 0.1 + i * 0.15, ritmo: 1 + r * 0.08 });
    if (r > 1) suena(r > 2 ? 'ui-mejora' : 'luz', { tras: 0.2 + i * 0.15, vol: 0.7 });
  });
}
/** Suena solo si la mejora se ha hecho, y devuelve si se ha hecho. */
export function alLograr(hecho: boolean, nombre: Grabacion) {
  if (hecho) suena(nombre);
  return hecho;
}

addEventListener('click', (e) => {
  if ((e.target as Element).closest?.('button:not([aria-disabled=true])')) suena('ui-toque');
});

// ---- Música y ambiente ----

let pista: Pista | null = null, vez = 0, cancion: HTMLAudioElement | undefined, espera = 0;
let salidas: { g: GainNode; calla: () => void }[] = [];

/** Conecta al canal algo que entra poco a poco y se apagará con lo demás al cambiar de pista. */
function entrar(fuente: AudioNode, canal: Canal, vol: number, calla: () => void) {
  const g = ctx!.createGain();
  g.gain.setValueAtTime(0, ctx!.currentTime);
  g.gain.linearRampToValueAtTime(vol, ctx!.currentTime + 1.2);
  fuente.connect(g).connect(buses[canal]);
  salidas.push({ g, calla });
}
/** Pone la siguiente pieza de la pista. Se oye según baja, sin abrirla entera en la memoria. */
function siguiente() {
  if (!ctx || !pista) return;
  const piezas = MUSICA[pista], a = new Audio(`sonidos/mus-${piezas[vez++ % piezas.length]}.mp3`), fuente = ctx.createMediaElementSource(a);
  cancion = a;
  a.onended = () => { fuente.disconnect(); if (cancion === a) siguiente(); };
  entrar(fuente, 'musica', 1, () => { a.pause(); fuente.disconnect(); });
  if (!document.hidden) void a.play().catch(() => { /* sin la pieza, solo efectos */ });
}
async function ambientar() {
  if (!ctx || !pista) return;
  const mia = pista;
  siguiente();
  if (mia === 'menu') return;
  if (!grabaciones.has(`amb-${mia}`)) await bajar(`amb-${mia}`);
  const buffer = await leer(`amb-${mia}`)?.catch(() => undefined);
  if (!buffer || pista !== mia) return;
  const f = ctx.createBufferSource();
  f.buffer = buffer;
  f.loop = true;
  f.start();
  entrar(f, 'efectos', 0.35, () => f.stop());
}

/** Elige la música de fondo, y con la de un campo, su ambiente. Pedir la que ya suena no la reinicia. `tras`: segundos de silencio antes de que entre. */
export function musica(p: Pista, tras = 0) {
  if (p === pista) return;
  pista = p;
  cancion = undefined;
  clearTimeout(espera);
  for (const { g, calla } of salidas) {
    g.gain.cancelScheduledValues(ctx!.currentTime);
    g.gain.setTargetAtTime(0, ctx!.currentTime, 0.25);
    setTimeout(calla, 1500);
  }
  salidas = [];
  vez = 0;
  espera = window.setTimeout(ambientar, tras * 1000);
}

/** Fanfarria del resultado. La música de los menús vuelve cuando termina. */
export function fanfarria(victoria: boolean) {
  musica('menu', victoria ? 4 : 5);
  suena(victoria ? 'victoria' : 'derrota');
  if (victoria) suena('tropa', { vol: 0.6, tras: 0.3 });
}

// ---- Volumen ----

/** Controles de volumen para cualquier pantalla. Funcionan solos: los atiende el escucha de abajo. */
export const controlesSonido = () => `<div class="fila volumen">${CANALES.map((c) =>
  `<label>${c === 'musica' ? 'Música' : 'Efectos'} <input type="range" min="0" max="1" step="0.1" value="${volumen[c]}" data-volumen="${c}"></label>`).join('')}</div>`;

addEventListener('input', (e) => {
  const control = e.target as HTMLInputElement, canal = control.dataset?.volumen as Canal | undefined;
  if (!canal) return;
  volumen[canal] = Number(control.value);
  try {
    localStorage.setItem(CLAVE, JSON.stringify(volumen));
  } catch { /* sin guardado: el volumen vale hasta cerrar la pestaña */ }
  if (!ctx) return;
  buses[canal].gain.value = ganancia(canal);
  if (canal === 'efectos') suena('acero');
});
