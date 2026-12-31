// La campaña de la versión piloto y el progreso del jugador.
import { HABILIDAD_MAX } from './habilidades.ts';
import { HEROES, NIVEL_MAX, nivelDeAntes } from './heroes.ts';
import { AERONAVES, EN_VUELO, NAVES } from './aeronaves.ts';
import { BARCOS, EN_LINEA, EN_RESERVA } from './barcos.ts';
import { ESTRELLAS_MAX, FRAGMENTOS_POR_VICTORIA, GRADO_MAX, PIEZAS, experienciaPara, indicePieza, mejorasEnemigo, miembro, miembroBarco, recompensa } from './progresion.ts';
import type { Miembro } from './combate.ts';

export interface BatallaDeCampana {
  nombre: string;
  /** El primero es el líder. */
  enemigos: string[];
  nivel: number;
  /** Héroe que se une al jugador al ganar por primera vez. */
  premio?: string;
  escenario: Campo;
  /** Planos que da además de los de sus enemigos. */
  planos?: string[];
}
/** Dónde se pelea: decide el decorado de la batalla. */
export type Campo = 'templo' | 'desierto' | 'estepa' | 'nieve' | 'castillo' | 'selva' | 'jardin' | 'frente' | 'mar' | 'cielo';
/** Las tres campañas. */
export type Frente = 'tierra' | 'mar' | 'aire';

export const CAMPANA: BatallaDeCampana[] = [
  { nombre: 'El paso de las Termópilas', enemigos: ['leonidas', 'cleopatra', 'juana'], nivel: 1, premio: 'leonidas', escenario: 'templo' },
  { nombre: 'El sitio de Orleans', enemigos: ['juana', 'leonidas', 'gengis', 'cleopatra'], nivel: 4, premio: 'juana', escenario: 'castillo' },
  { nombre: 'La corte de Alejandría', enemigos: ['cesar', 'aquiles', 'hercules', 'cleopatra', 'isis'], nivel: 7, premio: 'cleopatra', escenario: 'desierto' },
  { nombre: 'La estepa sin fin', enemigos: ['atenea', 'gengis', 'leonidas', 'medusa', 'juana'], nivel: 10, premio: 'gengis', escenario: 'estepa' },
  { nombre: 'El espejo del Olimpo', enemigos: ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'], nivel: 13, premio: 'cesar', escenario: 'templo' },
  { nombre: 'Las legiones de César', enemigos: ['cesar', 'gengis', 'leonidas', 'cleopatra', 'juana'], nivel: 16, premio: 'legionario', escenario: 'templo' },
  { nombre: 'La fragua de Hefesto', enemigos: ['atenea', 'aquiles', 'hercules', 'hefesto', 'isis'], nivel: 19, premio: 'hefesto', escenario: 'templo' },
  { nombre: 'El muro de Adriano', enemigos: ['cesar', 'gengis', 'leonidas', 'adriano', 'legionario'], nivel: 22, premio: 'adriano', escenario: 'castillo' },
  { nombre: 'Los mirmidones de Aquiles', enemigos: ['atenea', 'aquiles', 'hercules', 'medusa', 'mirmidon'], nivel: 25, premio: 'mirmidon', escenario: 'templo' },
  // Sin premio: sacan como enemigos a los personajes que llegaron después, para que todos aparezcan en alguna batalla.
  { nombre: 'La resistencia de Viriato', enemigos: ['trajano', 'viriato', 'dama', 'legionario', 'adriano'], nivel: 28, escenario: 'castillo' },
  { nombre: 'Covadonga', enemigos: ['isabel', 'pelayo', 'almogavar', 'cid', 'templario'], nivel: 28, escenario: 'castillo' },
  { nombre: 'Los tercios de Flandes', enemigos: ['capitan', 'quijote', 'lezo', 'tercio', 'agustina'], nivel: 28, escenario: 'frente' },
  { nombre: 'Las arenas de Qadesh', enemigos: ['ramses', 'anubis', 'momia', 'arquero', 'cleopatra'], nivel: 28, escenario: 'desierto' },
  { nombre: 'La Mesa Redonda', enemigos: ['arturo', 'cid', 'templario', 'jinete', 'ragnar'], nivel: 28, escenario: 'castillo' },
  { nombre: 'El puente Bifröst', enemigos: ['odin', 'thor', 'loki', 'valquiria', 'escudera'], nivel: 28, escenario: 'nieve' },
  { nombre: 'El sol naciente', enemigos: ['amaterasu', 'tomoe', 'musashi', 'samurai', 'ninja'], nivel: 28, escenario: 'jardin' },
  { nombre: 'El ocaso de los dioses', enemigos: ['odin', 'thor', 'aquiles', 'samurai', 'amaterasu'], nivel: 28, escenario: 'nieve' },
  // Al final, para no mover de sitio las estrellas de batalla ya guardadas.
  { nombre: 'La Horda de Oro', enemigos: ['batu', 'gengis', 'subotai', 'khutulun', 'chamana'], nivel: 28, escenario: 'estepa' },
  { nombre: 'La caída de Tenochtitlan', enemigos: ['moctezuma', 'cuauhtemoc', 'jaguar', 'huitzilopochtli', 'tezcatlipoca'], nivel: 28, escenario: 'selva' },
  { nombre: 'La asamblea de los dioses', enemigos: ['zeus', 'quetzalcoatl', 'thor', 'isis', 'anubis'], nivel: 28, escenario: 'templo' },
  { nombre: 'Las puertas de Persépolis', enemigos: ['ciro', 'jerjes', 'artemisia', 'inmortal', 'anahita'], nivel: 28, escenario: 'desierto' },
  { nombre: 'La Gran Muralla', enemigos: ['suntzu', 'guanyu', 'mulan', 'terracota', 'nuwa'], nivel: 28, escenario: 'jardin' },
  { nombre: 'Las murallas de Uruk', enemigos: ['gilgamesh', 'enkidu', 'hammurabi', 'enheduanna', 'ishtar'], nivel: 28, escenario: 'desierto' },
  { nombre: 'La rebelión de Boudica', enemigos: ['boudica', 'vercingetorix', 'cuchulainn', 'druida', 'merlin'], nivel: 28, escenario: 'castillo' },
  { nombre: 'La Bandera Roja', enemigos: ['chingshih', 'barbanegra', 'bonny', 'grace', 'matasanos'], nivel: 28, escenario: 'jardin' },
  { nombre: 'Leyendas de los confines', enemigos: ['rostam', 'wukong', 'marduk', 'morrigan', 'drake'], nivel: 28, escenario: 'templo' },
  { nombre: 'El reino de Jerusalén', enemigos: ['balduino', 'godofredo', 'molay', 'ricardo', 'hospitalario'], nivel: 28, escenario: 'desierto' },
  { nombre: 'Hierro y sangre', enemigos: ['guillermo', 'bismarck', 'federico', 'teutonico', 'hildegarda'], nivel: 28, escenario: 'frente' },
  { nombre: 'Las murallas de Constantinopla', enemigos: ['constantino', 'belisario', 'justiniano', 'varego', 'ana'], nivel: 28, escenario: 'castillo' },
  { nombre: 'El invierno ruso', enemigos: ['ivan', 'nevski', 'pedro', 'catalina', 'rasputin'], nivel: 28, escenario: 'nieve' },
  { nombre: 'La caída de las águilas', enemigos: ['guillermo', 'baronrojo', 'teodora', 'ilia', 'templario'], nivel: 28, escenario: 'frente' },
  { nombre: 'Una casa dividida', enemigos: ['lincoln', 'grant', 'sherman', 'brigada', 'tubman'], nivel: 28, escenario: 'frente' },
  { nombre: 'El día más largo', enemigos: ['eisenhower', 'patton', 'macarthur', 'marine', 'rosie'], nivel: 28, escenario: 'frente' },
  { nombre: 'El sol de Austerlitz', enemigos: ['napoleon', 'luis', 'carlomagno', 'richelieu', 'dartagnan'], nivel: 28, escenario: 'frente' },
  { nombre: 'Britania domina los mares', enemigos: ['tudor', 'enrique', 'nelson', 'wellington', 'nightingale'], nivel: 28, escenario: 'castillo' },
  { nombre: 'La Sublime Puerta', enemigos: ['soliman', 'mehmed', 'jenizaro', 'barbarroja', 'derviche'], nivel: 28, escenario: 'desierto' },
  { nombre: 'El califato de Córdoba', enemigos: ['abderraman', 'almanzor', 'tariq', 'wallada', 'averroes'], nivel: 28, escenario: 'desierto' },
];

/** La campaña naval: los enemigos son una flota, en su orden (barcos.ts). Se abre batalla a batalla, como la de tierra. */
export const CAMPANA_NAVAL: BatallaDeCampana[] = [
  { nombre: 'Salamina', enemigos: ['trirreme', 'argo', 'dromon', 'barcasolar', 'clewbay', 'naglfar'], nivel: 1, escenario: 'mar' },
  { nombre: 'El mar de la China', enemigos: ['juncorojo', 'goldenhind', 'clewbay', 'dromon', 'venganza', 'barcasolar'], nivel: 6, escenario: 'mar' },
  { nombre: 'La ruta del norte', enemigos: ['trirreme', 'drakkar', 'naglfar', 'shtandart', 'argo', 'dromon'], nivel: 12, escenario: 'mar' },
  { nombre: 'Cartagena de Indias', enemigos: ['galicia', 'goldenhind', 'venganza', 'clewbay', 'shtandart', 'barcasolar'], nivel: 18, escenario: 'mar' },
  { nombre: 'La Bandera Roja en alta mar', enemigos: ['juncorojo', 'venganza', 'goldenhind', 'naglfar', 'clewbay', 'dromon'], nivel: 24, escenario: 'mar' },
  { nombre: 'El ocaso de las flotas', enemigos: ['galicia', 'argo', 'drakkar', 'barcasolar', 'shtandart', 'venganza'], nivel: 28, escenario: 'mar' },
];

/** La campaña aérea: escuadrillas de cuatro, en el orden que da la altura de salida (aeronaves.ts), y los colosos, que pelean solos. */
export const CAMPANA_AEREA: BatallaDeCampana[] = [
  { nombre: 'Los cielos de Flandes', enemigos: ['triplano', 'planeador', 'globo', 'simurgh'], nivel: 1, escenario: 'cielo' },
  { nombre: 'El salto de la Arruzafa', enemigos: ['planeador', 'nube', 'globo', 'simurgh'], nivel: 6, escenario: 'cielo' },
  { nombre: 'El zepelín del Káiser', enemigos: ['zepelin'], nivel: 12, escenario: 'cielo', planos: ['triplano', 'globo', 'b17'] },
  { nombre: 'La cacería salvaje', enemigos: ['sleipnir', 'carro', 'b17', 'simurgh'], nivel: 18, escenario: 'cielo' },
  { nombre: 'El nido del Simurgh', enemigos: ['simurgh', 'sleipnir', 'globo', 'planeador'], nivel: 24, escenario: 'cielo' },
  { nombre: 'Fortalezas volantes', enemigos: ['b17', 'triplano', 'carro', 'sleipnir'], nivel: 28, escenario: 'cielo' },
  { nombre: 'Las tres cabezas de Zmey Gorýnich', enemigos: ['zmey'], nivel: 28, escenario: 'cielo', planos: ['nube', 'sleipnir', 'carro'] },
];
export const CAMPANAS: Record<Frente, BatallaDeCampana[]> = { tierra: CAMPANA, mar: CAMPANA_NAVAL, aire: CAMPANA_AEREA };

export const TAM_EQUIPO = 5;

export interface Progreso {
  version: 5;
  /** Nivel de jugador: sube con la experiencia de las victorias, y es el tope de nivel de los héroes. */
  jugador: number;
  /** Experiencia hacia el nivel siguiente. */
  experiencia: number;
  /** Nivel de cada héroe que el jugador tiene. */
  niveles: Record<string, number>;
  /** Estrellas y grado de equipamiento de cada héroe. El que no aparece tiene 1. */
  estrellas: Record<string, number>;
  grados: Record<string, number>;
  /** Fragmentos sin gastar de cada héroe. */
  fragmentos: Record<string, number>;
  /** Huecos del grado actual ya llenos, por tipo de pieza. */
  puestas: Record<string, number[]>;
  oro: number;
  /** Pagan los sobres de plata y de oro. */
  gemas: number;
  /** Energía que había en el instante `energiaEn` (milisegundos). La de ahora la da `energia`. */
  energia: number;
  energiaEn: number;
  /** Modo de pruebas: las batallas no gastan energía ni la piden. Se activa en los ajustes. */
  pruebas: boolean;
  /** Día, contado como `dia`, en que se abrió el último sobre gratis. */
  sobreGratis: number;
  /** Piezas sin poner, por grado y tipo: la posición la da `indicePieza`. */
  piezas: number[];
  /** Número de batallas de la campaña ya ganadas. */
  ganadas: number;
  /** Estrellas de cada batalla, de 0 (sin ganar) a 3. Se guarda el mejor resultado. No son las de los héroes. */
  estrellasBatalla: number[];
  /** Último equipo elegido. El primero es el líder. */
  equipo: string[];
  /** Equipos guardados en la colección, para cargarlos antes de una batalla. Cada uno está completo y empieza por su líder. */
  equipos: string[][];
  /** Héroes marcados como favoritos: la colección los pone los primeros. */
  favoritos: string[];
  /** Nivel y estrellas de cada barco y de cada aeronave, y sus planos sin gastar, que pagan las estrellas. El barco que no aparece tiene nivel 1, una estrella y ningún plano. */
  nivelesBarco: Record<string, number>;
  estrellasBarco: Record<string, number>;
  planos: Record<string, number>;
  /** Nivel de las habilidades de cada personaje y de cada barco, de 0 a 7: la básica, las especiales y las pasivas, en ese orden. Quien no aparece las tiene a 0. */
  habilidades: Record<string, number[]>;
  /** Última escuadra elegida: el buque insignia, los barcos en línea y la reserva. */
  flota: string[];
  /** Escuadras guardadas en la colección, completas, para cargarlas antes de una batalla naval. */
  escuadras: string[][];
  /** Estrellas de cada batalla de la campaña naval, como `estrellasBatalla`. Está abierta la que sigue a la última ganada. */
  estrellasNaval: number[];
  /** Última escuadrilla elegida, en su orden, que decide a qué altura sale cada una, y las estrellas de la campaña aérea. */
  escuadrilla: string[];
  estrellasAereas: number[];
}
/** Estrellas de cada batalla de una campaña. */
export const estrellasDe = (p: Progreso, f: Frente) => ({ tierra: p.estrellasBatalla, mar: p.estrellasNaval, aire: p.estrellasAereas })[f];

const INICIALES = ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'];

// Mientras se prueban las mecánicas, el jugador tiene todos los héroes desde el principio y los premios no entregan nada.
// Para volver a ganarlos en la campaña, que devuelva solo los iniciales cuando `niveles` venga vacío.
const todos = (niveles: Record<string, number>) => ({ niveles: { ...Object.fromEntries(Object.keys(HEROES).map((id) => [id, 1])), ...niveles } });

const INICIALES_MAR = ['galicia', 'venganza', 'clewbay', 'barcasolar', 'drakkar', 'argo'];
const sinBarcos = () => ({ habilidades: {} as Record<string, number[]>, nivelesBarco: {}, estrellasBarco: {}, planos: {}, flota: [...INICIALES_MAR], escuadras: [[...INICIALES_MAR]], estrellasNaval: CAMPANA_NAVAL.map(() => 0) });
const sinAeronaves = () => ({ escuadrilla: ['triplano', 'sleipnir', 'globo', 'nube'], estrellasAereas: CAMPANA_AEREA.map(() => 0) });
const sinMejoras = () => ({ estrellas: {}, grados: {}, fragmentos: {}, puestas: {}, oro: 0, piezas: Array<number>(GRADO_MAX * PIEZAS.length).fill(0) });

/** Equipos que caben guardados en la colección, y otras tantas escuadras. */
export const EQUIPOS_MAX = 10;
export const ENERGIA_MAX = 120, COSTE_BATALLA = 10, MS_POR_ENERGIA = 5 * 60_000;
/** Cada estrella de batalla que se consigue por primera vez. */
export const GEMAS_POR_ESTRELLA = 25;
/** Cada nivel de jugador que se sube. */
export const GEMAS_POR_NIVEL = 20;
/** Nivel de jugador que pide una batalla: hasta seis por debajo del de sus enemigos. */
export const nivelPedido = (b: BatallaDeCampana) => Math.max(1, b.nivel - 6);
const sinEconomia = () => ({ jugador: 1, experiencia: 0, gemas: 0, energia: ENERGIA_MAX, energiaEn: 0, pruebas: false, sobreGratis: 0 });

/** Energía en el instante `ahora`: sube una cada `MS_POR_ENERGIA` hasta el tope. Lo que pasa del tope (un guardado antiguo no lo tiene) se conserva. */
export function energia(p: Progreso, ahora: number) {
  // Un reloj atrasado no da ni quita nada.
  return Math.max(p.energia, Math.min(ENERGIA_MAX, p.energia + Math.max(0, Math.floor((ahora - p.energiaEn) / MS_POR_ENERGIA))));
}
/** Milisegundos hasta la próxima unidad de energía, o 0 si está llena. */
export const esperaEnergia = (p: Progreso, ahora: number) =>
  energia(p, ahora) >= ENERGIA_MAX ? 0 : MS_POR_ENERGIA - (ahora < p.energiaEn ? 0 : (ahora - p.energiaEn) % MS_POR_ENERGIA);
/** Cobra una batalla, salvo en el modo de pruebas. Devuelve false, sin cobrar, si no llega la energía. */
function gastarEnergia(p: Progreso, ahora: number): boolean {
  if (p.pruebas) return true;
  const antes = energia(p, ahora);
  if (antes < COSTE_BATALLA) return false;
  // El tiempo ya contado hacia la siguiente unidad no se pierde, salvo que estuviera llena o el reloj haya ido hacia atrás.
  const sobra = antes >= ENERGIA_MAX || ahora < p.energiaEn ? 0 : (ahora - p.energiaEn) % MS_POR_ENERGIA;
  p.energia = antes - COSTE_BATALLA;
  p.energiaEn = ahora - sobra;
  return true;
}
export const puedeLuchar = (p: Progreso, ahora: number) => p.pruebas || energia(p, ahora) >= COSTE_BATALLA;

export const progresoNuevo = (): Progreso => ({
  version: 5,
  ...todos({}),
  ...sinMejoras(),
  ...sinEconomia(),
  ganadas: 0,
  estrellasBatalla: CAMPANA.map(() => 0),
  equipo: [...INICIALES],
  equipos: [[...INICIALES]],
  favoritos: [],
  ...sinBarcos(),
  ...sinAeronaves(),
});

export const equipoDe = (p: Progreso): Miembro[] => p.equipo.map((id) => miembro(p, id));
export const flotaDe = (p: Progreso): Miembro[] => p.flota.map((id) => miembroBarco(p, id));
export const escuadrillaDe = (p: Progreso): Miembro[] => p.escuadrilla.map((id) => miembroBarco(p, id));
export const esEscuadrilla = (e: unknown): e is string[] => Array.isArray(e) && e.length === EN_VUELO && new Set(e).size === e.length && e.every((id) => typeof id === 'string' && Object.hasOwn(AERONAVES, id));
/** Una flota bien formada: todos los puestos con barcos distintos, y el buque insignia, y solo él, el primero. */
export const esFlota = (f: unknown): f is string[] => Array.isArray(f) && f.length === 1 + EN_LINEA + EN_RESERVA && new Set(f).size === f.length
  && f.every((id, n) => typeof id === 'string' && Object.hasOwn(BARCOS, id) && !!BARCOS[id].insignia === (n === 0));
export const enemigosDe = (b: BatallaDeCampana): Miembro[] => b.enemigos.map((id) => ({ id, nivel: b.nivel, ...mejorasEnemigo(b.nivel) }));

/** Pone al héroe en una casilla del equipo. Si ya estaba en otra, los dos ocupantes se cambian el sitio. */
export function colocar(equipo: (string | null)[], id: string, casilla: number): (string | null)[] {
  const nuevo = [...equipo], antes = equipo.indexOf(id);
  if (antes >= 0) nuevo[antes] = equipo[casilla];
  nuevo[casilla] = id;
  return nuevo;
}

export const ESTRELLAS_BATALLA = 3;
/** Estrellas de una victoria según los aliados caídos al acabar: 3 sin bajas (heroica), 2 con una (ajustada) y 1 con dos o más (pírrica). */
export const estrellasPorBajas = (bajas: number) => Math.max(1, ESTRELLAS_BATALLA - bajas);

/**
 * Aplica una victoria en la batalla `i` de una campaña con ese número de bajas y cobra su energía. Devuelve lo ganado, para la pantalla de resultado,
 * o null, sin cambiar nada, si no hay energía: quien empieza una batalla comprueba antes `puedeLuchar`.
 */
export function ganar(p: Progreso, i: number, bajas: number, ahora: number, frente: Frente = 'tierra'): (ReturnType<typeof recompensa> & { premio?: string; subidas: number }) | null {
  if (!gastarEnergia(p, ahora)) return null;
  const batallas = CAMPANAS[frente], estrellas = estrellasDe(p, frente);
  const b = batallas[i], r = recompensa(b, i, batallas.length), n = estrellasPorBajas(bajas);
  // Las estrellas nuevas pagan una sola vez.
  r.gemas += GEMAS_POR_ESTRELLA * Math.max(0, n - estrellas[i]);
  estrellas[i] = Math.max(estrellas[i], n);
  let subidas = 0;
  p.experiencia += r.experiencia;
  for (; p.jugador < NIVEL_MAX && p.experiencia >= experienciaPara(p.jugador); subidas++) p.experiencia -= experienciaPara(p.jugador++);
  // En el último nivel la experiencia ya no sirve.
  if (p.jugador >= NIVEL_MAX) p.experiencia = 0;
  r.gemas += GEMAS_POR_NIVEL * subidas;
  p.oro += r.oro;
  p.gemas += r.gemas;
  for (const id of r.fragmentos) p.fragmentos[id] = (p.fragmentos[id] ?? 0) + FRAGMENTOS_POR_VICTORIA;
  for (const id of r.planos) p.planos[id] = (p.planos[id] ?? 0) + FRAGMENTOS_POR_VICTORIA;
  PIEZAS.forEach((_, tipo) => (p.piezas[indicePieza(r.grado, tipo)] += r.cantidad));
  let premio: string | undefined;
  // El premio llega con el nivel que tenía como enemigo, para que sirva desde el primer día.
  if (b.premio && !(b.premio in p.niveles)) { premio = b.premio; p.niveles[premio] = b.nivel; }
  if (frente === 'tierra') p.ganadas = Math.max(p.ganadas, i + 1);
  return { ...r, premio, subidas };
}

/** Cobra la batalla `i` sin jugarla. Solo vale con tres estrellas, y entonces no se puede perder. Devuelve null si no se puede simular o falta energía. */
export const simular = (p: Progreso, i: number, ahora: number, frente: Frente = 'tierra') => (estrellasDe(p, frente)[i] === ESTRELLAS_BATALLA ? ganar(p, i, 0, ahora, frente) : null);

const TOPE = 1e9;
const entero = (x: unknown, min: number, max: number): x is number => Number.isInteger(x) && (x as number) >= min && (x as number) <= max;
/** Un dato por héroe (o por barco, con `de`) de un guardado. Devuelve null si trae uno desconocido o un valor que `vale` rechaza. */
function porHeroe<T>(o: unknown, vale: (v: unknown) => v is T, de: object = HEROES): Record<string, T> | null {
  if (typeof o !== 'object' || o === null) return null;
  const pares = Object.entries(o);
  return pares.every(([id, v]) => Object.hasOwn(de, id) && vale(v)) ? Object.fromEntries(pares) : null;
}
const entre = (min: number, max: number) => (v: unknown): v is number => entero(v, min, max);
const huecos = (v: unknown): v is number[] =>
  Array.isArray(v) && v.length <= PIEZAS.length && new Set(v).size === v.length && v.every((t) => entero(t, 0, PIEZAS.length - 1));

/** Lee un progreso guardado. Devuelve null si no es válido: el jugador controla ese texto. */
export function leerProgreso(texto: string | null): Progreso | null {
  if (!texto) return null;
  try {
    let p = JSON.parse(texto);
    // Versión 1: solo niveles, uno por victoria. Conserva lo que tenía y empieza sin mejoras.
    if (p?.version === 1) p = { ...p, ...sinMejoras(), version: 3 };
    // Versión 2: una pieza genérica por tipo. Las que tenía sin poner pasan a ser las del grado I.
    if (p?.version === 2 && Array.isArray(p.piezas) && p.piezas.length === PIEZAS.length) p = { ...p, piezas: [...p.piezas, ...sinMejoras().piezas.slice(PIEZAS.length)], version: 3 };
    // Versión 3: sin gemas, energía ni tienda. Empieza con la energía llena.
    if (p?.version === 3) p = { ...p, ...sinEconomia(), version: 4 };
    // Versión 4: diez niveles y sin nivel de jugador. Cada héroe conserva su fuerza en la escala de treinta, y el jugador empieza con el nivel de su mejor héroe.
    if (p?.version === 4 && porHeroe(p.niveles, entre(1, 10))) {
      const niveles = Object.fromEntries(Object.entries<number>(p.niveles).map(([id, n]) => [id, nivelDeAntes(n)]));
      p = { ...p, niveles, jugador: Math.max(1, ...Object.values(niveles)), experiencia: 0, version: 5 };
    }
    if (p?.version !== 5) return null;
    const niveles = porHeroe(p.niveles, entre(1, NIVEL_MAX));
    const estrellas = porHeroe(p.estrellas, entre(1, ESTRELLAS_MAX)), grados = porHeroe(p.grados, entre(1, GRADO_MAX));
    const fragmentos = porHeroe(p.fragmentos, entre(0, TOPE)), puestas = porHeroe(p.puestas, huecos);
    if (!niveles || !estrellas || !grados || !fragmentos || !puestas || Object.keys(niveles).length < TAM_EQUIPO) return null;
    if (!entero(p.oro, 0, TOPE) || !Array.isArray(p.piezas) || p.piezas.length !== GRADO_MAX * PIEZAS.length || !p.piezas.every(entre(0, TOPE))) return null;
    // Los seis huecos llenos solo se quedan así en el último grado: en los demás ya habría subido.
    if (Object.entries(puestas).some(([id, v]) => v.length === PIEZAS.length && grados[id] !== GRADO_MAX)) return null;
    if (!entero(p.jugador, 1, NIVEL_MAX) || !entero(p.experiencia, 0, TOPE)) return null;
    if (!entero(p.gemas, 0, TOPE) || !entero(p.energia, 0, TOPE) || !entero(p.energiaEn, 0, Number.MAX_SAFE_INTEGER) || !entero(p.sobreGratis, 0, TOPE)) return null;
    if (!entero(p.ganadas, 0, CAMPANA.length)) return null;
    // Los guardados anteriores a estas estrellas no dicen cuántas bajas hubo: sus batallas ganadas valen una.
    const eb: unknown = p.estrellasBatalla ?? CAMPANA.map((_, i) => (i < p.ganadas ? 1 : 0));
    if (!Array.isArray(eb) || eb.length > CAMPANA.length || !eb.every(entre(0, ESTRELLAS_BATALLA))) return null;
    const esEquipo = (e: unknown) => Array.isArray(e) && e.length === TAM_EQUIPO && new Set(e).size === TAM_EQUIPO && e.every((id) => typeof id === 'string' && Object.hasOwn(niveles, id));
    if (!esEquipo(p.equipo)) return null;
    // Los guardados anteriores a los equipos de la colección empiezan con el último que usaron.
    const equipos: unknown = p.equipos ?? [p.equipo];
    if (!Array.isArray(equipos) || equipos.length > EQUIPOS_MAX || !equipos.every(esEquipo)) return null;
    // Los guardados anteriores a los favoritos no tienen ninguno.
    const favoritos: unknown = p.favoritos ?? [];
    if (!Array.isArray(favoritos) || new Set(favoritos).size !== favoritos.length || !favoritos.every((id) => typeof id === 'string' && Object.hasOwn(niveles, id))) return null;
    // Los guardados anteriores a los barcos los tienen todos sin mejorar.
    const nivelesBarco = porHeroe(p.nivelesBarco ?? {}, entre(1, NIVEL_MAX), NAVES), estrellasBarco = porHeroe(p.estrellasBarco ?? {}, entre(1, ESTRELLAS_MAX), NAVES), planos = porHeroe(p.planos ?? {}, entre(0, TOPE), NAVES);
    if (!nivelesBarco || !estrellasBarco || !planos) return null;
    // Los guardados anteriores a la mejora de habilidades las tienen todas a 0.
    const habilidades = porHeroe(p.habilidades ?? {}, (v): v is number[] => Array.isArray(v) && v.length <= 8 && v.every(entre(0, HABILIDAD_MAX)), { ...HEROES, ...NAVES });
    if (!habilidades) return null;
    const flota: unknown = p.flota ?? sinBarcos().flota, en: unknown = p.estrellasNaval ?? [];
    if (!esFlota(flota) || !Array.isArray(en) || en.length > CAMPANA_NAVAL.length || !en.every(entre(0, ESTRELLAS_BATALLA))) return null;
    // Los guardados anteriores a las escuadras de la colección empiezan con la flota que usaban.
    const escuadras: unknown = p.escuadras ?? [flota];
    if (!Array.isArray(escuadras) || escuadras.length > EQUIPOS_MAX || !escuadras.every(esFlota)) return null;
    // Los guardados anteriores a la campaña aérea la empiezan con la escuadrilla de salida.
    const escuadrilla: unknown = p.escuadrilla ?? sinAeronaves().escuadrilla, ea: unknown = p.estrellasAereas ?? [];
    if (!esEscuadrilla(escuadrilla) || !Array.isArray(ea) || ea.length > CAMPANA_AEREA.length || !ea.every(entre(0, ESTRELLAS_BATALLA))) return null;
    return { version: 5, ...todos(niveles), jugador: p.jugador, experiencia: p.experiencia, estrellas, grados, fragmentos, puestas, oro: p.oro, gemas: p.gemas, energia: p.energia, energiaEn: p.energiaEn, pruebas: p.pruebas === true, sobreGratis: p.sobreGratis, piezas: p.piezas, ganadas: p.ganadas, estrellasBatalla: CAMPANA.map((_, i) => eb[i] ?? 0), equipo: p.equipo, equipos, favoritos, habilidades, nivelesBarco, estrellasBarco, planos, flota, escuadras, estrellasNaval: CAMPANA_NAVAL.map((_, i) => en[i] ?? 0), escuadrilla, estrellasAereas: CAMPANA_AEREA.map((_, i) => ea[i] ?? 0) };
  } catch {
    return null;
  }
}
