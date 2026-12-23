// Sonido del juego. Todo se sintetiza con Web Audio al momento: no hay archivos de sonido ni licencias de terceros.
// Los efectos salen de los eventos de las reglas, así que un héroe o una habilidad nuevos suenan sin tocar este archivo.
import type { Evento } from './reglas/combate.ts';

const CLAVE = 'eones-de-gloria-sonido';
const CANALES = ['musica', 'efectos'] as const;
type Canal = (typeof CANALES)[number];
type Pista = 'menu' | 'batalla';

const volumen: Record<Canal, number> = { musica: 0.5, efectos: 0.8 };
try {
  const guardado = JSON.parse(localStorage.getItem(CLAVE) ?? '{}');
  for (const c of CANALES) if (typeof guardado?.[c] === 'number' && guardado[c] >= 0 && guardado[c] <= 1) volumen[c] = guardado[c];
} catch { /* sin guardado: valen los volúmenes de fábrica */ }
// Al cuadrado: así el cambio se oye repartido por todo el recorrido del control.
const ganancia = (c: Canal) => volumen[c] ** 2;

let ctx: AudioContext | undefined;
let ruidoBlanco: AudioBuffer;
const buses = {} as Record<Canal, GainNode>;
let pista: Pista | null = null, paso = 0, siguiente = 0;

// Los navegadores solo dejan sonar tras un gesto del jugador: el audio se abre con el primero.
function abrir() {
  // Algunos móviles crean el audio parado o lo paran al cambiar de aplicación: cada gesto lo reanuda.
  if (ctx?.state === 'suspended') void ctx.resume();
  if (ctx || !window.AudioContext) return;
  ctx = new AudioContext();
  const limitador = ctx.createDynamicsCompressor(); // red de seguridad si coinciden muchos sonidos
  limitador.connect(ctx.destination);
  for (const c of CANALES) {
    buses[c] = ctx.createGain();
    buses[c].gain.value = ganancia(c);
    buses[c].connect(limitador);
  }
  ruidoBlanco = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
  const datos = ruidoBlanco.getChannelData(0);
  for (let i = 0; i < datos.length; i++) datos[i] = Math.random() * 2 - 1;
  setInterval(programar, 50);
}
for (const gesto of ['pointerdown', 'keydown']) addEventListener(gesto, abrir, { capture: true });
// Con la pestaña oculta el juego calla, y la música no se descuadra con los temporizadores frenados.
document.addEventListener('visibilitychange', () => void (document.hidden ? ctx?.suspend() : ctx?.resume()));

const hz = (midi: number) => 440 * 2 ** ((midi - 69) / 12);

/** Una nota: ataque rápido y caída exponencial. `hasta` desliza el tono. */
function nota(canal: Canal, onda: OscillatorType, tono: number, cuando: number, dura: number, vol: number, hasta = tono) {
  const o = ctx!.createOscillator();
  o.type = onda;
  o.frequency.setValueAtTime(tono, cuando);
  o.frequency.exponentialRampToValueAtTime(hasta, cuando + dura);
  o.connect(envolvente(canal, cuando, dura, vol));
  o.start(cuando);
  o.stop(cuando + dura);
}

/** Un soplo de ruido filtrado alrededor de `tono`: golpes y tambores. */
function ruido(canal: Canal, tono: number, cuando: number, dura: number, vol: number) {
  const f = ctx!.createBufferSource(), filtro = ctx!.createBiquadFilter();
  f.buffer = ruidoBlanco;
  filtro.type = 'bandpass';
  filtro.frequency.value = tono;
  f.connect(filtro).connect(envolvente(canal, cuando, dura, vol));
  f.start(cuando, Math.random() * 0.5, dura);
}

function envolvente(canal: Canal, cuando: number, dura: number, vol: number) {
  const g = ctx!.createGain();
  g.gain.setValueAtTime(0, cuando);
  g.gain.linearRampToValueAtTime(vol, cuando + 0.01);
  g.gain.exponentialRampToValueAtTime(0.001, cuando + dura);
  g.connect(buses[canal]);
  return g;
}

// ---- Efectos ----

const PENTATONICA = [0, 3, 5, 7, 10, 12, 15];
const huella = (texto: string) => [...texto].reduce((n, c) => (n * 31 + c.charCodeAt(0)) >>> 0, 7);

/** Suena un evento de la batalla. Los tipos de evento sin sonido propio quedan en silencio. */
export function sonar(e: Evento) {
  if (!ctx) return;
  const t = ctx.currentTime, v = 0.94 + Math.random() * 0.12; // pequeña variación para que los golpes seguidos no suenen idénticos
  const fx = (onda: OscillatorType, tono: number, tras: number, dura: number, vol: number, hasta?: number) => nota('efectos', onda, tono, t + tras, dura, vol, hasta);
  switch (e.tipo) {
    case 'habilidad': {
      // Motivo de tres notas propio de cada habilidad, sacado de su nombre.
      let n = huella(e.nombre);
      for (let i = 0; i < 3; i++, n = Math.floor(n / 7)) fx('triangle', hz(62 + PENTATONICA[n % 7]), i * 0.09, 0.4, 0.25);
      break;
    }
    case 'golpe':
      ruido('efectos', (e.critico ? 2400 : 1200) * v, t, 0.2, 0.6);
      fx('sine', 150 * v, 0, 0.2, 0.5, 50);
      if (e.critico) fx('square', 880 * v, 0, 0.35, 0.1);
      break;
    case 'veneno': fx('sawtooth', 300 * v, 0, 0.3, 0.1, 120); break;
    case 'cura': fx('sine', hz(72), 0, 0.3, 0.2); fx('sine', hz(79), 0.1, 0.45, 0.2); break;
    case 'proteccion': fx('triangle', 1400 * v, 0, 0.15, 0.2); fx('triangle', 2100 * v, 0.04, 0.3, 0.12); break;
    case 'efecto': fx('square', hz(57 + PENTATONICA[huella(e.efecto) % 7]), 0, 0.15, 0.07); break;
    case 'aturdido': fx('sine', 500, 0, 0.5, 0.2, 200); break;
    case 'resiste': fx('triangle', hz(81), 0, 0.5, 0.22); fx('triangle', hz(88), 0.08, 0.6, 0.22); break;
    case 'derrota': fx('sawtooth', 200, 0, 0.6, 0.15, 50); ruido('efectos', 400, t, 0.4, 0.4); break;
    case 'revive': [62, 69, 74, 81].forEach((m, i) => fx('triangle', hz(m), i * 0.08, 0.5, 0.2)); break;
  }
}

/** Fanfarria del resultado. La música de los menús vuelve cuando termina. */
export function fanfarria(victoria: boolean) {
  musica('menu');
  if (!ctx) return;
  const t = ctx.currentTime;
  siguiente = t + 2.4;
  (victoria ? [62, 66, 69, 74, 78, 81] : [62, 60, 57, 53, 50]).forEach((m, i, todas) =>
    nota('efectos', 'triangle', hz(m), t + i * (victoria ? 0.13 : 0.3), i === todas.length - 1 ? 1.4 : 0.5, 0.25));
}

addEventListener('click', (e) => {
  if (ctx && (e.target as Element).closest?.('button:not([aria-disabled=true])')) nota('efectos', 'triangle', 660, ctx.currentTime, 0.06, 0.1);
});

// ---- Música ----
// Cada pista es un bucle de 64 pasos (corcheas) en re dórico. `programar` adelanta las notas unas décimas
// sobre el reloj del audio, que no se atrasa como los temporizadores.

const ARPEGIO = [0, 7, 12, 15, 19, 15, 12, 7];
// Menú: arpegios de lira sobre re menor, do, sol y la menor (fundamental y si la tercera es mayor), con una nota larga encima.
const ACORDES_MENU = [[50, 0], [48, 1], [43, 1], [45, 0]];
const CANTO_MENU = [77, 76, 74, 72, 81, 79, 74, 76];
// Batalla: bajo al galope, tambores y melodía. 0 es silencio.
const BAJO_BATALLA = [38, 38, 36, 33, 38, 38, 41, 33];
const CANTO_BATALLA = [
  74, 0, 77, 76, 74, 0, 69, 0, 72, 0, 74, 0, 76, 77, 76, 0,
  79, 0, 77, 76, 74, 0, 72, 0, 69, 0, 72, 0, 74, 0, 0, 0,
  74, 0, 77, 76, 74, 0, 81, 0, 79, 0, 77, 0, 76, 77, 79, 0,
  81, 0, 79, 77, 76, 0, 77, 0, 76, 0, 73, 0, 74, 0, 0, 0,
];
const PISTAS: Record<Pista, { paso: number; toca: (p: number, t: number) => void }> = {
  menu: {
    paso: 0.4,
    toca(p, t) {
      const compas = p >> 3, [raiz, mayor] = ACORDES_MENU[compas % 4], n = ARPEGIO[p % 8];
      nota('musica', 'triangle', hz(raiz + n + (n % 12 === 3 ? mayor : 0)), t, 1.2, 0.14);
      if (p % 8 === 0) nota('musica', 'sine', hz(CANTO_MENU[compas]), t, 3.2, 0.1);
    },
  },
  batalla: {
    paso: 0.21,
    toca(p, t) {
      nota('musica', 'triangle', hz(BAJO_BATALLA[p >> 3] + (p % 4 === 2 ? 12 : 0)), t, 0.2, 0.3);
      if (p % 4 === 0) nota('musica', 'sine', 120, t, 0.15, 0.4, 40);
      if (p % 8 === 4 || p % 16 === 15) ruido('musica', 1800, t, 0.12, 0.25);
      if (CANTO_BATALLA[p]) nota('musica', 'triangle', hz(CANTO_BATALLA[p]), t, 0.35, 0.16);
    },
  },
};

/** Elige la música de fondo. Pedir la que ya suena no la reinicia. */
export function musica(p: Pista | null) {
  if (p === pista) return;
  pista = p;
  paso = siguiente = 0;
}

function programar() {
  if (!ctx || !pista || ctx.state !== 'running') return;
  if (siguiente < ctx.currentTime) siguiente = ctx.currentTime + 0.05;
  for (; siguiente < ctx.currentTime + 0.2; siguiente += PISTAS[pista].paso, paso = (paso + 1) % 64) PISTAS[pista].toca(paso, siguiente);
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
  if (canal === 'efectos') nota('efectos', 'triangle', 660, ctx.currentTime, 0.1, 0.2);
});
