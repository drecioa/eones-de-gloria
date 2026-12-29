// Sonido del juego. Las armas, las voces y varios efectos son grabaciones de Freesound con licencia CC0 o Atribución (public/sonidos/CREDITOS.md).
// La música y el resto se sintetizan con Web Audio al momento.
// Los efectos salen de los eventos de las reglas, así que un héroe o una habilidad nuevos suenan sin tocar este archivo.
import type { Evento } from './reglas/combate.ts';
import { BARCOS } from './reglas/barcos.ts';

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
  for (const nombre of GRABACIONES) {
    fetch(`sonidos/${nombre}.mp3`).then((r) => r.arrayBuffer()).then((datos) => ctx!.decodeAudioData(datos))
      .then((buffer) => grabaciones.set(nombre, buffer)).catch(() => { /* sin la grabación suena la versión sintetizada */ });
  }
  setInterval(programar, 50);
}
for (const gesto of ['pointerdown', 'keydown']) addEventListener(gesto, abrir, { capture: true });
// Con la pestaña oculta el juego calla, y la música no se descuadra con los temporizadores frenados.
document.addEventListener('visibilitychange', () => void (document.hidden ? ctx?.suspend() : ctx?.resume()));

const hz = (midi: number) => 440 * 2 ** ((midi - 69) / 12);
const huella = (texto: string) => [...texto].reduce((n, c) => (n * 31 + c.charCodeAt(0)) >>> 0, 7);

// ---- Instrumentos ----
// Imitan cosas de verdad (metal, cuerda, voz, tambor, trompa) en vez de pitidos, para que el juego no suene a máquina recreativa.

function envolvente(canal: Canal, cuando: number, dura: number, vol: number, ataque = 0.01) {
  const g = ctx!.createGain();
  g.gain.setValueAtTime(0, cuando);
  g.gain.linearRampToValueAtTime(vol, cuando + ataque);
  g.gain.exponentialRampToValueAtTime(0.001, cuando + dura);
  g.connect(buses[canal]);
  return g;
}

/** Un tono puro que se desliza de `tono` a `hasta`: el cuerpo de tambores y golpes, o una flauta si el ataque es lento. */
function tono(canal: Canal, desde: number, hasta: number, cuando: number, dura: number, vol: number, ataque?: number) {
  const o = ctx!.createOscillator();
  o.frequency.setValueAtTime(desde, cuando);
  o.frequency.exponentialRampToValueAtTime(hasta, cuando + dura);
  o.connect(envolvente(canal, cuando, dura, vol, ataque));
  o.start(cuando);
  o.stop(cuando + dura);
}

/** Ruido filtrado que barre de `desde` a `hasta`: el silbido de un arma, un siseo o el parche de un tambor. */
function soplo(canal: Canal, desde: number, hasta: number, cuando: number, dura: number, vol: number, filtro: BiquadFilterType = 'bandpass') {
  const f = ctx!.createBufferSource(), paso = ctx!.createBiquadFilter();
  f.buffer = ruidoBlanco;
  paso.type = filtro;
  paso.frequency.setValueAtTime(desde, cuando);
  paso.frequency.exponentialRampToValueAtTime(hasta, cuando + dura);
  f.connect(paso).connect(envolvente(canal, cuando, dura, vol, Math.min(0.03, dura / 3)));
  f.start(cuando, Math.random() * 0.5, dura);
}

/** Metal golpeado: parciales que no guardan proporción entre sí, y los agudos se apagan antes. */
function metal(canal: Canal, base: number, cuando: number, dura: number, vol: number) {
  [1, 2.32, 3.85, 5.1, 6.7].forEach((parcial, i) => tono(canal, base * parcial, base * parcial, cuando, dura / (1 + i * 0.6), vol / (1 + i), 0.002));
}

const cuerdas = new Map<number, AudioBuffer>();
/** Cuerda pulsada (Karplus-Strong): un chasquido de ruido que da vueltas por un retardo y se va suavizando. Lira y arpa. */
function cuerda(canal: Canal, midi: number, cuando: number, vol: number) {
  let buffer = cuerdas.get(midi);
  if (!buffer) {
    const n = Math.round(ctx!.sampleRate / hz(midi)), datos = new Float32Array(ctx!.sampleRate * 1.5);
    for (let i = 0; i < n; i++) datos[i] = Math.random() * 2 - 1;
    for (let i = n; i < datos.length; i++) datos[i] = (datos[i - n] + datos[i - n + 1]) * 0.497;
    buffer = ctx!.createBuffer(1, datos.length, ctx!.sampleRate);
    buffer.copyToChannel(datos, 0);
    cuerdas.set(midi, buffer);
  }
  const f = ctx!.createBufferSource(), g = ctx!.createGain();
  f.buffer = buffer;
  g.gain.value = vol;
  f.connect(g).connect(buses[canal]);
  f.start(cuando);
}

/** Voz que grita «¡ah!»: dos dientes de sierra algo desafinados pasan por los tres formantes de la vocal. */
function voz(canal: Canal, altura: number, cuando: number, dura: number, vol: number, aguda: boolean) {
  const salida = envolvente(canal, cuando, dura, vol, 0.04);
  const formantes = [[750, 1], [1150, 0.6], [2700, 0.3]].map(([f, peso]) => {
    const paso = ctx!.createBiquadFilter(), g = ctx!.createGain();
    paso.type = 'bandpass';
    paso.frequency.value = f * (aguda ? 1.2 : 1);
    paso.Q.value = 6;
    g.gain.value = peso;
    paso.connect(g).connect(salida);
    return paso;
  });
  for (const desafino of [1, 1.012]) {
    const o = ctx!.createOscillator();
    o.type = 'sawtooth';
    o.frequency.setValueAtTime(altura * 0.8 * desafino, cuando);
    o.frequency.linearRampToValueAtTime(altura * desafino, cuando + dura * 0.25);
    o.frequency.linearRampToValueAtTime(altura * 0.75 * desafino, cuando + dura);
    for (const paso of formantes) o.connect(paso);
    o.start(cuando);
    o.stop(cuando + dura);
  }
  soplo(canal, 1500, 1500, cuando, dura, vol * 0.15);
}

/** Trompa o cuerno: diente de sierra apagado con un filtro y de ataque lento. */
function trompa(canal: Canal, midi: number, cuando: number, dura: number, vol: number) {
  const paso = ctx!.createBiquadFilter();
  paso.frequency.value = 900;
  paso.connect(envolvente(canal, cuando, dura, vol, 0.06));
  for (const desafino of [1, 1.006]) {
    const o = ctx!.createOscillator();
    o.type = 'sawtooth';
    o.frequency.value = hz(midi) * desafino;
    o.connect(paso);
    o.start(cuando);
    o.stop(cuando + dura);
  }
}

function tambor(canal: Canal, cuando: number, vol: number, grave = 90) {
  tono(canal, grave, grave / 2, cuando, 0.25, vol, 0.003);
  soplo(canal, 500, 200, cuando, 0.12, vol * 0.6, 'lowpass');
}

// ---- Efectos ----

const GRABACIONES = ['espada', 'lanza', 'maza', 'martillo', 'arco', 'magia', 'siseo', 'grito', 'grito-agudo', 'voz', 'voz-aguda', 'derrota', 'revive', 'escudo', 'cura', 'veneno',
  'galope', 'relincho', 'momia', 'dados', 'alas', 'piedra', 'silbido', 'desenvainar',
  'cuervo', 'aguila', 'cuerno', 'trueno', 'hacha', 'risa', 'shuriken', 'canon', 'mosquete'] as const;
type Grabacion = (typeof GRABACIONES)[number];
const grabaciones = new Map<string, AudioBuffer>();
/** Reproduce una grabación y dice si pudo: mientras carga, o si falló la descarga, quien llama pone el sonido sintetizado. `ritmo` la acelera o frena, y con ello la hace más aguda o grave. */
function grabacion(nombre: Grabacion, cuando: number, vol: number, ritmo = 1) {
  const buffer = grabaciones.get(nombre);
  if (!buffer) return false;
  const f = ctx!.createBufferSource(), g = ctx!.createGain();
  f.buffer = buffer;
  f.playbackRate.value = ritmo;
  g.gain.value = vol;
  f.connect(g).connect(buses.efectos);
  f.start(cuando);
  return true;
}

// Versión sintetizada de cada arma, por si falta su grabación: `t` es el momento en que sale el golpe y `g` el del impacto. `v` desafina un poco cada golpe.
const ARMAS = {
  espada(t: number, g: number, v: number) { soplo('efectos', 600, 2500, t, 0.15, 0.25); metal('efectos', 1100 * v, g, 0.4, 0.22); soplo('efectos', 2000, 600, g, 0.08, 0.4); },
  lanza(t: number, g: number, v: number) { soplo('efectos', 400, 1500, t, 0.15, 0.25); soplo('efectos', 700, 150, g, 0.15, 0.6, 'lowpass'); metal('efectos', 700 * v, g, 0.12, 0.12); },
  maza(t: number, g: number, v: number) { soplo('efectos', 200, 600, t, 0.15, 0.3); tambor('efectos', g, 0.7, 80 * v); },
  martillo(t: number, g: number, v: number) { soplo('efectos', 200, 600, t, 0.15, 0.3); tambor('efectos', g, 0.5, 80); metal('efectos', 480 * v, g, 0.7, 0.25); },
  arco(t: number, g: number, v: number) { cuerda('efectos', 40, t, 0.4); soplo('efectos', 2500, 4500, t, 0.15, 0.12, 'highpass'); soplo('efectos', 900 * v, 200, g, 0.1, 0.5, 'lowpass'); },
  magia(t: number, g: number, v: number) { tono('efectos', 500 * v, 1300 * v, t, 0.25, 0.12, 0.08); metal('efectos', 1900 * v, g, 0.5, 0.08); soplo('efectos', 3500, 400, g, 0.3, 0.3); },
  siseo(t: number, g: number, v: number) { soplo('efectos', 6000 * v, 4000, t, 0.35, 0.25, 'highpass'); soplo('efectos', 800, 200, g, 0.1, 0.4, 'lowpass'); },
};
// Grabaciones que incluyen el vuelo del arma: empiezan al salir el golpe. Las demás son solo el golpe seco y empiezan en el impacto.
const CON_VUELO = new Set<Grabacion>(['espada', 'arco', 'magia', 'siseo', 'shuriken', 'canon', 'mosquete']);
// Arma del ataque básico de cada personaje, y de las habilidades que no digan otra cosa en HABILIDADES. Quien no esté aquí suena por su papel: magia si es de control o sanador, y espada el resto.
const ARMA_DE: Record<string, Grabacion> = {
  atenea: 'lanza', aquiles: 'espada', hercules: 'maza', medusa: 'siseo', isis: 'magia', cesar: 'espada', gengis: 'arco',
  leonidas: 'lanza', cleopatra: 'espada', juana: 'espada', hefesto: 'martillo', mirmidon: 'lanza', adriano: 'espada', legionario: 'espada',
  anubis: 'maza', ramses: 'arco', momia: 'maza', arquero: 'arco', jinete: 'arco',
  odin: 'lanza', thor: 'martillo', loki: 'espada', valquiria: 'lanza', ragnar: 'hacha', escudera: 'hacha',
  amaterasu: 'magia', tomoe: 'lanza', musashi: 'espada', samurai: 'espada', ninja: 'shuriken',
  dama: 'magia', isabel: 'magia', almogavar: 'lanza', quijote: 'lanza', tercio: 'lanza', lezo: 'mosquete',
  subotai: 'arco', khutulun: 'maza', cuauhtemoc: 'maza', jaguar: 'maza', huitzilopochtli: 'lanza', quetzalcoatl: 'magia', zeus: 'magia',
  ciro: 'lanza', jerjes: 'maza', inmortal: 'lanza', rostam: 'maza', anahita: 'magia', guanyu: 'lanza', wukong: 'maza', nuwa: 'magia', terracota: 'lanza',
  gilgamesh: 'hacha', enkidu: 'maza', hammurabi: 'maza', enheduanna: 'magia', ishtar: 'arco', marduk: 'maza', boudica: 'lanza', cuchulainn: 'lanza', morrigan: 'cuervo',
  druida: 'magia', merlin: 'magia', bonny: 'mosquete', drake: 'mosquete',
  molay: 'espada', ricardo: 'hacha', hospitalario: 'maza', bismarck: 'espada', federico: 'maza', baronrojo: 'mosquete', teutonico: 'lanza',
  justiniano: 'maza', teodora: 'espada', varego: 'hacha', ivan: 'maza', ilia: 'maza',
  lincoln: 'hacha', sherman: 'mosquete', brigada: 'lanza', eisenhower: 'mosquete', patton: 'mosquete', macarthur: 'mosquete', marine: 'mosquete', rosie: 'martillo',
  // Barcos: cañones, espolones y lo que tire cada uno.
  galicia: 'canon', venganza: 'canon', goldenhind: 'canon', shtandart: 'canon', juncorojo: 'mosquete', trirreme: 'lanza', clewbay: 'maza', drakkar: 'hacha',
  naglfar: 'lanza', argo: 'maza', dromon: 'arco', barcasolar: 'magia',
  luis: 'maza', tudor: 'maza', nelson: 'espada', soliman: 'maza', barbarroja: 'espada', abderraman: 'maza', tariq: 'lanza',
};
// Personajes de voz aguda. El resto grita con voz grave.
const VOZ_AGUDA = new Set(['atenea', 'medusa', 'isis', 'cleopatra', 'juana', 'valquiria', 'escudera', 'amaterasu', 'tomoe', 'dama', 'isabel', 'agustina', 'khutulun', 'chamana',
  'artemisia', 'mulan', 'nuwa', 'enheduanna', 'ishtar', 'boudica', 'morrigan', 'druida', 'chingshih', 'bonny', 'grace', 'hildegarda', 'teodora', 'ana', 'catalina', 'anahita',
  'tubman', 'rosie', 'tudor', 'nightingale', 'wallada']);

// Voz propia de quien no grita como una persona.
const VOZ_DE: Record<string, Grabacion> = { momia: 'momia' };

// Sonido propio de cada habilidad, por su nombre. `suena` son las grabaciones que se oyen al usarla, en lugar del grito del personaje;
// `golpe`, la grabación de sus golpes, en lugar del arma del ataque básico. La habilidad que no esté aquí suena con la voz y el arma del personaje.
const HABILIDADES: Record<string, { suena?: Grabacion[]; golpe?: Grabacion }> = {
  'Carga de Qadesh': { suena: ['galope', 'relincho'], golpe: 'maza' }, // el carro arrolla: los golpes no son flechas
  Horda: { suena: ['galope'] },
  'Carga de Arsuf': { suena: ['galope', 'relincho'] }, Reconquista: { suena: ['galope'] }, Opríchnina: { suena: ['galope'] },
  'Los cañones de agosto': { golpe: 'canon' }, Poltava: { golpe: 'canon' }, 'Orden oblicuo': { golpe: 'mosquete' },
  'Día D': { golpe: 'canon' }, 'Tercer Ejército': { golpe: 'canon' }, Austerlitz: { golpe: 'canon' }, 'El toque de Nelson': { golpe: 'canon' },
  'Gran bombarda': { golpe: 'canon' }, Preveza: { golpe: 'canon' }, 'Descarga cerrada': { golpe: 'mosquete' }, Azincourt: { golpe: 'arco' },
  Aceifa: { suena: ['galope'] },
  'Alea iacta est': { suena: ['dados'] },
  'Alas protectoras': { suena: ['alas'] },
  'Mirada pétrea': { golpe: 'piedra' },
  Áspid: { golpe: 'siseo' },
  'Forja divina': { suena: ['martillo'] },
  'Muro de Adriano': { suena: ['piedra'] },
  'Peso del corazón': { golpe: 'magia' },
  Excalibur: { suena: ['desenvainar'] },
  'Deus vult': { suena: ['grito'] },
  'Flecha silbante': { suena: ['silbido'] },
  'Optimus Princeps': { suena: ['cuerno'] },
  'Desperta ferro': { suena: ['grito'] },
  'Contra los gigantes': { suena: ['galope', 'relincho'] },
  Andanada: { golpe: 'canon' },
  'Cañonazo': { golpe: 'canon' },
  Ceriñola: { golpe: 'mosquete' }, // la ganaron los arcabuceros
  'Hugin y Munin': { suena: ['cuervo'], golpe: 'alas' },
  'Águila de Zeus': { suena: ['aguila'], golpe: 'alas' },
  'Llamada del Valhalla': { suena: ['cuerno'] },
  Mjölnir: { suena: ['trueno'] },
  Tormenta: { suena: ['trueno'], golpe: 'magia' },
  Engaño: { suena: ['risa'] },
  Incursión: { suena: ['grito'] },
  'Foso de serpientes': { suena: ['siseo'] },
  Amanecer: { suena: ['revive'] },
  'Flecha a caballo': { suena: ['galope'], golpe: 'arco' },
  'Corte del vacío': { suena: ['desenvainar'] },
  // Barcos. Las definitivas de los buques insignia se anuncian con el cuerno.
  'Andanada de Cartagena': { suena: ['cuerno'], golpe: 'canon' }, 'Abordaje general': { suena: ['cuerno', 'grito'] }, 'Espolón de bronce': { suena: ['cuerno'], golpe: 'maza' },
  'Fuego a discreción': { golpe: 'canon' }, 'Golpe de mano': { golpe: 'mosquete' }, 'Al abordaje': { suena: ['grito'] }, 'Niebla de Hel': { suena: ['risa'], golpe: 'magia' },
  'Fuego griego': { golpe: 'siseo' }, Zafarrancho: { suena: ['silbido'] },
};
/** Habilidad que se está usando y quién la usa: sus golpes suenan como diga HABILIDADES hasta el turno siguiente. */
let enUso: { u: number; golpe?: Grabacion } | null = null;

interface Quien { heroe: { id: string; papel: string } }
/** Cada personaje tiene la voz algo más grave o más aguda que los demás: sale de su id. */
const timbre = (id: string) => 0.9 + (huella(id) % 21) / 100;
/** Grito de un personaje: corto al usar una habilidad y de guerra, largo, al provocar. */
function gritar(id: string, t: number, largo: boolean) {
  const aguda = VOZ_AGUDA.has(id);
  const nombre = VOZ_DE[id] ?? (largo ? (aguda ? 'grito-agudo' : 'grito') : aguda ? 'voz-aguda' : 'voz');
  if (!grabacion(nombre, t, largo ? 0.8 : 0.5, timbre(id))) voz('efectos', (aguda ? 290 : 140) * timbre(id), t, largo ? 0.8 : 0.3, 0.5, aguda);
}

/** Suena un evento de la batalla. Los tipos de evento sin sonido propio quedan en silencio. */
export function sonar(e: Evento, unidades: Quien[]) {
  if (!ctx) return;
  const t = ctx.currentTime, v = 0.94 + Math.random() * 0.12; // pequeña variación para que los golpes seguidos no suenen idénticos
  const id = (n: number) => unidades[n].heroe.id;
  const arpa = (notas: number[]) => notas.forEach((m, i) => cuerda('efectos', m, t + i * 0.06, 0.3));
  switch (e.tipo) {
    case 'turno': enUso = null; break;
    case 'habilidad': { // el sonido propio de la habilidad o, si no tiene, un grito corto de quien la usa; y un golpe de tambor
      const propia = HABILIDADES[e.nombre];
      enUso = { u: e.u, golpe: propia?.golpe };
      let sono = false;
      for (const nombre of propia?.suena ?? []) sono = grabacion(nombre, t, 0.7) || sono;
      if (!sono) gritar(id(e.u), t, false);
      tambor('efectos', t, 0.5);
      break;
    }
    case 'golpe': {
      // shortcut: el impacto se da por hecho 0,15 s después de salir el golpe, lo que tarda el héroe en llegar; a doble velocidad suena unas centésimas tarde.
      if (e.esquiva) { soplo('efectos', 1200, 3200, t, 0.18, 0.3); break; }
      const g = t + 0.15, h = unidades[e.de].heroe;
      const arma = ARMA_DE[h.id] ?? (h.papel === 'Control' || h.papel === 'Sanadora' ? 'magia' : 'espada');
      const nombre = (enUso?.u === e.de && enUso.golpe) || arma;
      // Las armas sin versión sintetizada (hacha, shuriken) caen en la de la espada.
      if (!grabacion(nombre, CON_VUELO.has(nombre) ? t : g, 0.7, v)) (ARMAS[arma as keyof typeof ARMAS] ?? ARMAS.espada)(t, g, v);
      if (e.proteccion > 0 && !grabacion('escudo', g, 0.5, v)) metal('efectos', 340 * v, g, 0.15, 0.15); // la protección para el golpe: suena a escudo
      if (e.critico) { tono('efectos', 70, 30, g, 0.45, 0.7); soplo('efectos', 3000, 300, g, 0.3, 0.4); }
      break;
    }
    case 'veneno': if (e.causa !== 'veneno' || !grabacion('veneno', t, 0.5, v)) { soplo('efectos', 5000 * v, 3000, t, 0.3, 0.2, 'highpass'); tono('efectos', 220 * v, 110, t, 0.25, 0.12); } break;
    case 'sacrificio': tambor('efectos', t, 0.6, 70); break;
    case 'cura': if (!grabacion('cura', t, 0.6)) arpa([69, 74, 78, 81]); break;
    case 'proteccion': metal('efectos', 420 * v, t, 0.3, 0.2); metal('efectos', 630 * v, t + 0.05, 0.25, 0.12); break;
    case 'efecto':
      // Por nombre y no por tipo: así un efecto nuevo de las reglas compila aquí aunque aún no tenga sonido, y cae en el tambor.
      switch (e.efecto as string) {
        case 'provocacion': gritar(id(e.a), t, true); break;
        case 'egida': if (!grabacion('escudo', t, 0.6, 0.8)) metal('efectos', 520 * v, t, 0.5, 0.2); break;
        case 'veneno': if (!grabacion('siseo', t, 0.4)) soplo('efectos', 6000, 3500, t, 0.3, 0.2, 'highpass'); break;
        case 'brecha': soplo('efectos', 2500, 500, t, 0.1, 0.4); metal('efectos', 250, t, 0.12, 0.2); break;
        case 'aturdimiento': tambor('efectos', t, 0.4, 140); metal('efectos', 200, t, 0.4, 0.12); break;
        case 'furia': tambor('efectos', t, 0.6, 70); tambor('efectos', t + 0.12, 0.7, 70); break;
        case 'marca': metal('efectos', 1500, t, 0.25, 0.15); break;
        case 'sigilo': soplo('efectos', 900, 250, t, 0.4, 0.2, 'lowpass'); break;
        default: tambor('efectos', t, 0.3, 160);
      }
      break;
    case 'aturdido': tono('efectos', 300, 150, t, 0.4, 0.15, 0.05); break;
    case 'resiste': metal('efectos', 880, t, 1.2, 0.25); break;
    case 'refuerzo': if (!grabacion('cuerno', t, 0.6, 1.2)) tono('efectos', 220, 330, t, 0.5, 0.3); tambor('efectos', t + 0.3, 0.6, 70); break;
    case 'derrota': // el mismo grito para todos: acelerado suena a voz de mujer
      if (BARCOS[id(e.a)]) { tambor('efectos', t, 0.7, 60); soplo('efectos', 1800, 200, t, 0.9, 0.5, 'lowpass'); break; } // un barco no grita: cruje y se hunde
      if (!grabacion(VOZ_DE[id(e.a)] ?? 'derrota', t, 0.8, timbre(id(e.a)) * (VOZ_AGUDA.has(id(e.a)) ? 1.4 : 1))) tambor('efectos', t, 0.6, 70);
      break;
    case 'revive': if (!grabacion('revive', t, 0.6)) { arpa([62, 69, 74, 78, 81, 86]); metal('efectos', 1320, t + 0.3, 1, 0.12); } break;
  }
}

/** El motor del triplano del Barón: se acerca subiendo de tono y se aleja bajando, como se oye pasar un avión. */
export function sonarAvion(dura: number) {
  if (!ctx) return;
  const t = ctx.currentTime, m = dura / 2;
  for (const f of [1, 1.5]) { tono('efectos', 85 * f, 130 * f, t, m, 0.25, m * 0.8); tono('efectos', 130 * f, 60 * f, t + m, m, 0.25, 0.02); }
  soplo('efectos', 300, 900, t, m, 0.25, 'lowpass'); soplo('efectos', 900, 200, t + m, m, 0.25, 'lowpass');
}

/** Una nota de arpa por carta de un sobre, al ritmo con el que aparecen y más aguda cuanto más rara. */
export function sonarCartas(rarezas: number[]) {
  if (!ctx) return;
  const t = ctx.currentTime;
  rarezas.forEach((r, i) => cuerda('efectos', 62 + [0, 4, 7, 12][r], t + i * 0.15, 0.3));
}

/** Fanfarria del resultado. La música de los menús vuelve cuando termina. */
export function fanfarria(victoria: boolean) {
  musica('menu');
  if (!ctx) return;
  const t = ctx.currentTime;
  siguiente = t + 2.6;
  // Victoria: llamada de trompas hacia arriba. Derrota: trompas que bajan sobre un tambor lento.
  const notas = victoria ? [[62, 0, 0.25], [62, 0.2, 0.25], [69, 0.4, 0.4], [74, 0.8, 1.6], [66, 0.8, 1.6]] : [[57, 0, 0.7], [53, 0.6, 0.7], [50, 1.2, 1.4]];
  for (const [m, tras, dura] of notas) trompa('efectos', m, t + tras, dura, 0.22);
  for (const tras of victoria ? [0, 0.4, 0.8] : [0, 0.6, 1.2]) tambor('efectos', t + tras, 0.5);
}

addEventListener('click', (e) => {
  // Un toque seco, como de madera.
  if (ctx && (e.target as Element).closest?.('button:not([aria-disabled=true])')) soplo('efectos', 1200, 500, ctx.currentTime, 0.05, 0.3, 'lowpass');
});

// ---- Música ----
// Cada pista es un bucle de 64 pasos (corcheas) en re dórico. `programar` adelanta las notas unas décimas
// sobre el reloj del audio, que no se atrasa como los temporizadores.

const ARPEGIO = [0, 7, 12, 15, 19, 15, 12, 7];
// Menú: arpegios de lira sobre re menor, do, sol y la menor (fundamental y si la tercera es mayor), con una flauta encima.
const ACORDES_MENU = [[50, 0], [48, 1], [43, 1], [45, 0]];
const CANTO_MENU = [77, 76, 74, 72, 81, 79, 74, 76];
// Batalla: trompas graves, tambores de guerra y melodía de lira. 0 es silencio.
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
      cuerda('musica', raiz + n + (n % 12 === 3 ? mayor : 0), t, 0.22);
      if (p % 8 === 0) tono('musica', hz(CANTO_MENU[compas]), hz(CANTO_MENU[compas]), t, 3.2, 0.08, 0.4);
    },
  },
  batalla: {
    paso: 0.21,
    toca(p, t) {
      if (p % 8 === 0) { trompa('musica', BAJO_BATALLA[p >> 3], t, 1.7, 0.16); trompa('musica', BAJO_BATALLA[p >> 3] + 7, t, 1.7, 0.08); }
      if (p % 4 === 0) tambor('musica', t, 0.45);
      if (p % 8 === 3 || p % 8 === 6 || p % 16 === 15) tambor('musica', t, 0.25, 150);
      if (CANTO_BATALLA[p]) { cuerda('musica', CANTO_BATALLA[p], t, 0.25); cuerda('musica', CANTO_BATALLA[p] - 12, t, 0.15); }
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
  if (canal === 'efectos') metal('efectos', 1100, ctx.currentTime, 0.4, 0.22);
});
