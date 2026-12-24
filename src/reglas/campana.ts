// La campaña de la versión piloto y el progreso del jugador.
import { HEROES, NIVEL_MAX } from './heroes.ts';
import { ESTRELLAS_MAX, FRAGMENTOS_POR_VICTORIA, GRADO_MAX, PIEZAS, indicePieza, mejorasEnemigo, miembro, recompensa } from './progresion.ts';
import type { Miembro } from './combate.ts';

export interface BatallaDeCampana {
  nombre: string;
  /** El primero es el líder. */
  enemigos: string[];
  nivel: number;
  /** Héroe que se une al jugador al ganar por primera vez. */
  premio?: string;
  escenario: 'Mitología' | 'Historia';
}

export const CAMPANA: BatallaDeCampana[] = [
  { nombre: 'El paso de las Termópilas', enemigos: ['leonidas', 'cleopatra', 'juana'], nivel: 1, premio: 'leonidas', escenario: 'Historia' },
  { nombre: 'El sitio de Orleans', enemigos: ['juana', 'leonidas', 'gengis', 'cleopatra'], nivel: 2, premio: 'juana', escenario: 'Historia' },
  { nombre: 'La corte de Alejandría', enemigos: ['cesar', 'aquiles', 'hercules', 'cleopatra', 'isis'], nivel: 3, premio: 'cleopatra', escenario: 'Mitología' },
  { nombre: 'La estepa sin fin', enemigos: ['atenea', 'gengis', 'leonidas', 'medusa', 'juana'], nivel: 4, premio: 'gengis', escenario: 'Historia' },
  { nombre: 'El espejo del Olimpo', enemigos: ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'], nivel: 5, premio: 'cesar', escenario: 'Mitología' },
  { nombre: 'Las legiones de César', enemigos: ['cesar', 'gengis', 'leonidas', 'cleopatra', 'juana'], nivel: 6, premio: 'legionario', escenario: 'Historia' },
  { nombre: 'La fragua de Hefesto', enemigos: ['atenea', 'aquiles', 'hercules', 'hefesto', 'isis'], nivel: 7, premio: 'hefesto', escenario: 'Mitología' },
  { nombre: 'El muro de Adriano', enemigos: ['cesar', 'gengis', 'leonidas', 'adriano', 'legionario'], nivel: 8, premio: 'adriano', escenario: 'Historia' },
  { nombre: 'Los mirmidones de Aquiles', enemigos: ['atenea', 'aquiles', 'hercules', 'medusa', 'mirmidon'], nivel: 9, premio: 'mirmidon', escenario: 'Mitología' },
  // Sin premio: sacan como enemigos a los personajes que llegaron después, para que todos aparezcan en alguna batalla.
  { nombre: 'La resistencia de Viriato', enemigos: ['trajano', 'viriato', 'dama', 'legionario', 'adriano'], nivel: 10, escenario: 'Historia' },
  { nombre: 'Covadonga', enemigos: ['isabel', 'pelayo', 'almogavar', 'cid', 'templario'], nivel: 10, escenario: 'Historia' },
  { nombre: 'Los tercios de Flandes', enemigos: ['capitan', 'quijote', 'lezo', 'tercio', 'agustina'], nivel: 10, escenario: 'Historia' },
  { nombre: 'Las arenas de Qadesh', enemigos: ['ramses', 'anubis', 'momia', 'arquero', 'cleopatra'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La Mesa Redonda', enemigos: ['arturo', 'cid', 'templario', 'jinete', 'ragnar'], nivel: 10, escenario: 'Historia' },
  { nombre: 'El puente Bifröst', enemigos: ['odin', 'thor', 'loki', 'valquiria', 'escudera'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'El sol naciente', enemigos: ['amaterasu', 'tomoe', 'musashi', 'samurai', 'ninja'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'El ocaso de los dioses', enemigos: ['odin', 'thor', 'aquiles', 'samurai', 'amaterasu'], nivel: 10, escenario: 'Mitología' },
  // Al final, para no mover de sitio las estrellas de batalla ya guardadas.
  { nombre: 'La Horda de Oro', enemigos: ['batu', 'gengis', 'subotai', 'khutulun', 'chamana'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La caída de Tenochtitlan', enemigos: ['moctezuma', 'cuauhtemoc', 'jaguar', 'huitzilopochtli', 'tezcatlipoca'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La asamblea de los dioses', enemigos: ['zeus', 'quetzalcoatl', 'thor', 'isis', 'anubis'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'Las puertas de Persépolis', enemigos: ['ciro', 'jerjes', 'artemisia', 'inmortal', 'simurgh'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La Gran Muralla', enemigos: ['suntzu', 'guanyu', 'mulan', 'terracota', 'nuwa'], nivel: 10, escenario: 'Historia' },
  { nombre: 'Las murallas de Uruk', enemigos: ['gilgamesh', 'enkidu', 'hammurabi', 'enheduanna', 'ishtar'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'La rebelión de Boudica', enemigos: ['boudica', 'vercingetorix', 'cuchulainn', 'druida', 'merlin'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La Bandera Roja', enemigos: ['chingshih', 'barbanegra', 'bonny', 'grace', 'matasanos'], nivel: 10, escenario: 'Historia' },
  { nombre: 'Leyendas de los confines', enemigos: ['rostam', 'wukong', 'marduk', 'morrigan', 'drake'], nivel: 10, escenario: 'Mitología' },
];

export const TAM_EQUIPO = 5;

export interface Progreso {
  version: 3;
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
  /** Piezas sin poner, por grado y tipo: la posición la da `indicePieza`. */
  piezas: number[];
  /** Número de batallas de la campaña ya ganadas. */
  ganadas: number;
  /** Estrellas de cada batalla, de 0 (sin ganar) a 3. Se guarda el mejor resultado. No son las de los héroes. */
  estrellasBatalla: number[];
  /** Último equipo elegido. El primero es el líder. */
  equipo: string[];
}

const INICIALES = ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'];

// Mientras se prueban las mecánicas, el jugador tiene todos los héroes desde el principio y los premios no entregan nada.
// Para volver a ganarlos en la campaña, que devuelva solo los iniciales cuando `niveles` venga vacío.
const todos = (niveles: Record<string, number>) => ({ niveles: { ...Object.fromEntries(Object.keys(HEROES).map((id) => [id, 1])), ...niveles } });

const sinMejoras = () => ({ estrellas: {}, grados: {}, fragmentos: {}, puestas: {}, oro: 0, piezas: Array<number>(GRADO_MAX * PIEZAS.length).fill(0) });

export const progresoNuevo = (): Progreso => ({
  version: 3,
  ...todos({}),
  ...sinMejoras(),
  ganadas: 0,
  estrellasBatalla: CAMPANA.map(() => 0),
  equipo: [...INICIALES],
});

export const equipoDe = (p: Progreso): Miembro[] => p.equipo.map((id) => miembro(p, id));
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

/** Aplica una victoria en la batalla `i` con ese número de bajas. Devuelve lo ganado, para la pantalla de resultado. */
export function ganar(p: Progreso, i: number, bajas: number): ReturnType<typeof recompensa> & { premio?: string } {
  const b = CAMPANA[i], r = recompensa(b, i, CAMPANA.length);
  p.estrellasBatalla[i] = Math.max(p.estrellasBatalla[i], estrellasPorBajas(bajas));
  p.oro += r.oro;
  for (const id of r.fragmentos) p.fragmentos[id] = (p.fragmentos[id] ?? 0) + FRAGMENTOS_POR_VICTORIA;
  PIEZAS.forEach((_, tipo) => (p.piezas[indicePieza(r.grado, tipo)] += r.cantidad));
  let premio: string | undefined;
  // El premio llega con el nivel que tenía como enemigo, para que sirva desde el primer día.
  if (b.premio && !(b.premio in p.niveles)) { premio = b.premio; p.niveles[premio] = b.nivel; }
  p.ganadas = Math.max(p.ganadas, i + 1);
  return { ...r, premio };
}

/** Cobra la batalla `i` sin jugarla. Solo vale con tres estrellas, y entonces no se puede perder. Devuelve null si no se puede simular. */
export const simular = (p: Progreso, i: number) => (p.estrellasBatalla[i] === ESTRELLAS_BATALLA ? ganar(p, i, 0) : null);

const TOPE = 1e9;
const entero = (x: unknown, min: number, max: number): x is number => Number.isInteger(x) && (x as number) >= min && (x as number) <= max;
/** Un dato por héroe de un guardado. Devuelve null si trae un héroe desconocido o un valor que `vale` rechaza. */
function porHeroe<T>(o: unknown, vale: (v: unknown) => v is T): Record<string, T> | null {
  if (typeof o !== 'object' || o === null) return null;
  const pares = Object.entries(o);
  return pares.every(([id, v]) => Object.hasOwn(HEROES, id) && vale(v)) ? Object.fromEntries(pares) : null;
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
    if (p?.version !== 3) return null;
    const niveles = porHeroe(p.niveles, entre(1, NIVEL_MAX));
    const estrellas = porHeroe(p.estrellas, entre(1, ESTRELLAS_MAX)), grados = porHeroe(p.grados, entre(1, GRADO_MAX));
    const fragmentos = porHeroe(p.fragmentos, entre(0, TOPE)), puestas = porHeroe(p.puestas, huecos);
    if (!niveles || !estrellas || !grados || !fragmentos || !puestas || Object.keys(niveles).length < TAM_EQUIPO) return null;
    if (!entero(p.oro, 0, TOPE) || !Array.isArray(p.piezas) || p.piezas.length !== GRADO_MAX * PIEZAS.length || !p.piezas.every(entre(0, TOPE))) return null;
    // Los seis huecos llenos solo se quedan así en el último grado: en los demás ya habría subido.
    if (Object.entries(puestas).some(([id, v]) => v.length === PIEZAS.length && grados[id] !== GRADO_MAX)) return null;
    if (!entero(p.ganadas, 0, CAMPANA.length)) return null;
    // Los guardados anteriores a estas estrellas no dicen cuántas bajas hubo: sus batallas ganadas valen una.
    const eb: unknown = p.estrellasBatalla ?? CAMPANA.map((_, i) => (i < p.ganadas ? 1 : 0));
    if (!Array.isArray(eb) || eb.length > CAMPANA.length || !eb.every(entre(0, ESTRELLAS_BATALLA))) return null;
    if (!Array.isArray(p.equipo) || p.equipo.length !== TAM_EQUIPO || new Set(p.equipo).size !== TAM_EQUIPO) return null;
    if (!p.equipo.every((id: unknown) => typeof id === 'string' && Object.hasOwn(niveles, id))) return null;
    return { version: 3, ...todos(niveles), estrellas, grados, fragmentos, puestas, oro: p.oro, piezas: p.piezas, ganadas: p.ganadas, estrellasBatalla: CAMPANA.map((_, i) => eb[i] ?? 0), equipo: p.equipo };
  } catch {
    return null;
  }
}
