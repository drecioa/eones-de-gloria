// La campaña de la versión piloto y el progreso del jugador.
import { HEROES, NIVEL_MAX } from './heroes.ts';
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
  { nombre: 'Las arenas de Qadesh', enemigos: ['ramses', 'anubis', 'momia', 'arquero', 'cleopatra'], nivel: 10, escenario: 'Historia' },
  { nombre: 'La Mesa Redonda', enemigos: ['arturo', 'cid', 'templario', 'jinete', 'ragnar'], nivel: 10, escenario: 'Historia' },
  { nombre: 'El puente Bifröst', enemigos: ['odin', 'thor', 'loki', 'valquiria', 'escudera'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'El sol naciente', enemigos: ['amaterasu', 'tomoe', 'musashi', 'samurai', 'ninja'], nivel: 10, escenario: 'Mitología' },
  { nombre: 'El ocaso de los dioses', enemigos: ['odin', 'thor', 'anubis', 'amaterasu', 'aquiles'], nivel: 10, escenario: 'Mitología' },
];

export const TAM_EQUIPO = 5;

export interface Progreso {
  version: 1;
  /** Nivel de cada héroe que el jugador tiene. */
  niveles: Record<string, number>;
  /** Número de batallas de la campaña ya ganadas. */
  ganadas: number;
  /** Último equipo elegido. El primero es el líder. */
  equipo: string[];
}

const INICIALES = ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'];

// Mientras se prueban las mecánicas, el jugador tiene todos los héroes desde el principio y los premios no entregan nada.
// Para volver a ganarlos en la campaña, que devuelva solo los iniciales cuando `niveles` venga vacío.
const todos = (niveles: Record<string, number>) => ({ niveles: { ...Object.fromEntries(Object.keys(HEROES).map((id) => [id, 1])), ...niveles } });

export const progresoNuevo = (): Progreso => ({
  version: 1,
  ...todos({}),
  ganadas: 0,
  equipo: [...INICIALES],
});

export const equipoDe = (p: Progreso): Miembro[] => p.equipo.map((id) => ({ id, nivel: p.niveles[id] }));
export const enemigosDe = (b: BatallaDeCampana): Miembro[] => b.enemigos.map((id) => ({ id, nivel: b.nivel }));

/** Pone al héroe en una casilla del equipo. Si ya estaba en otra, los dos ocupantes se cambian el sitio. */
export function colocar(equipo: (string | null)[], id: string, casilla: number): (string | null)[] {
  const nuevo = [...equipo], antes = equipo.indexOf(id);
  if (antes >= 0) nuevo[antes] = equipo[casilla];
  nuevo[casilla] = id;
  return nuevo;
}

/** Aplica una victoria en la batalla `i`. Devuelve qué ha cambiado, para la pantalla de resultado. */
export function ganar(p: Progreso, i: number): { suben: string[]; premio?: string } {
  const suben = p.equipo.filter((id) => p.niveles[id] < NIVEL_MAX);
  for (const id of suben) p.niveles[id]++;
  const b = CAMPANA[i];
  let premio: string | undefined;
  // El premio llega con el nivel que tenía como enemigo, para que sirva desde el primer día.
  if (b.premio && !(b.premio in p.niveles)) { premio = b.premio; p.niveles[premio] = b.nivel; }
  p.ganadas = Math.max(p.ganadas, i + 1);
  return { suben, premio };
}

/** Lee un progreso guardado. Devuelve null si no es válido: el jugador controla ese texto. */
export function leerProgreso(texto: string | null): Progreso | null {
  if (!texto) return null;
  try {
    const p = JSON.parse(texto);
    if (p?.version !== 1 || typeof p.niveles !== 'object' || p.niveles === null) return null;
    const ids = Object.keys(p.niveles);
    const nivelOk = (id: string) => id in HEROES && Number.isInteger(p.niveles[id]) && p.niveles[id] >= 1 && p.niveles[id] <= NIVEL_MAX;
    if (ids.length < TAM_EQUIPO || !ids.every(nivelOk)) return null;
    if (!Number.isInteger(p.ganadas) || p.ganadas < 0 || p.ganadas > CAMPANA.length) return null;
    if (!Array.isArray(p.equipo) || p.equipo.length !== TAM_EQUIPO || new Set(p.equipo).size !== TAM_EQUIPO) return null;
    if (!p.equipo.every((id: unknown) => typeof id === 'string' && id in p.niveles)) return null;
    return { version: 1, ...todos(Object.fromEntries(ids.map((id) => [id, p.niveles[id]]))), ganadas: p.ganadas, equipo: p.equipo };
  } catch {
    return null;
  }
}
