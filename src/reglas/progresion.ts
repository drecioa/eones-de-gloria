// Progresión de los héroes: nivel, estrellas y equipamiento. Todo sale de ganar batallas, sin azar ni compras.
import { NIVEL_MAX, factorAtaque, factorNivel, parteProteccion, type Heroe } from './heroes.ts';
import type { BatallaDeCampana, Progreso } from './campana.ts';
import type { Miembro } from './combate.ts';

export const ESTRELLAS_MAX = 7;
/** Fragmentos que cuesta pasar de la estrella n a la n + 1, en la posición n - 1. */
export const FRAGMENTOS = [5, 10, 15, 20, 30, 40];
export const FRAGMENTOS_POR_VICTORIA = 5;
/** Cada estrella por encima de la primera añade un 8 % de vida y de ataque. */
const POR_ESTRELLA = 0.08;

/** En el último grado ya no hay huecos que llenar. */
export const GRADO_MAX = 10;
/** Tipos de pieza, uno por hueco. Lo que da cada una: partes de ataque y de vida, y puntos de defensa y de velocidad. */
export const PIEZAS = [
  { nombre: 'Arma', plural: 'armas', ataque: 0.04, vida: 0, defensa: 0, velocidad: 0, da: '+4 % de ataque' },
  { nombre: 'Casco', plural: 'cascos', ataque: 0, vida: 0.04, defensa: 0, velocidad: 0, da: '+4 % de vida' },
  { nombre: 'Coraza', plural: 'corazas', ataque: 0, vida: 0, defensa: 4, velocidad: 0, da: '+4 de defensa' },
  { nombre: 'Escudo', plural: 'escudos', ataque: 0, vida: 0.02, defensa: 2, velocidad: 0, da: '+2 % de vida y +2 de defensa' },
  { nombre: 'Sandalias', plural: 'sandalias', ataque: 0, vida: 0, defensa: 0, velocidad: 2, da: '+2 de velocidad' },
  { nombre: 'Amuleto', plural: 'amuletos', ataque: 0.02, vida: 0.02, defensa: 0, velocidad: 0, da: '+2 % de ataque y de vida' },
];

/** Estadísticas con las que un héroe empieza la batalla. La pantalla enseña estas mismas. */
export function estadisticas(h: Heroe, m: Omit<Miembro, 'id'>) {
  // Las piezas de los grados ya completados siguen contando: un grado no es más que un juego entero de piezas.
  const suma = (k: 'ataque' | 'vida' | 'defensa' | 'velocidad') =>
    PIEZAS.reduce((s, p, i) => s + p[k] * ((m.grado ?? 1) - 1 + (m.puestas?.includes(i) ? 1 : 0)), 0);
  const estrellas = 1 + POR_ESTRELLA * ((m.estrellas ?? 1) - 1);
  const vida = Math.round(h.vida * factorNivel(m.nivel) * estrellas * (1 + suma('vida')));
  return {
    vida,
    proteccion: Math.round(vida * parteProteccion(m.nivel)),
    ataque: h.ataque * factorAtaque(m.nivel) * estrellas * (1 + suma('ataque')),
    defensa: h.defensa + suma('defensa'),
    velocidad: h.velocidad + suma('velocidad'),
  };
}

/** El héroe del jugador con todas sus mejoras, listo para la batalla. */
export const miembro = (p: Progreso, id: string): Miembro =>
  ({ id, nivel: p.niveles[id], estrellas: p.estrellas[id] ?? 1, grado: p.grados[id] ?? 1, puestas: p.puestas[id] ?? [] });

/** Los enemigos mejoran con el nivel de la batalla: una estrella y un grado más cada tres niveles. */
export function mejorasEnemigo(nivel: number) {
  const n = 1 + Math.floor((nivel - 1) / 3);
  return { estrellas: Math.min(ESTRELLAS_MAX, n), grado: Math.min(GRADO_MAX, n), puestas: [] };
}

/** Oro que cuesta pasar del nivel dado al siguiente. Una victoria paga un nivel a cinco héroes del nivel de la batalla. */
export const costeNivel = (nivel: number) => 20 * nivel;
/** Piezas de un tipo que pide un hueco en ese grado. */
export const costePieza = (grado: number) => grado;

/** Lo que da ganar la batalla `i`, siempre lo mismo: oro, fragmentos de cada enemigo y dos tipos de pieza. */
export function recompensa(b: BatallaDeCampana, i: number) {
  return { oro: 100 * b.nivel, fragmentos: [...new Set(b.enemigos)], piezas: [(i % 3) * 2, (i % 3) * 2 + 1], cantidad: 2 * b.nivel };
}

// Las mejoras devuelven false, sin cambiar nada, si no se puede pagar o ya está al máximo.
export function subirNivel(p: Progreso, id: string): boolean {
  const nivel = p.niveles[id];
  if (nivel >= NIVEL_MAX || p.oro < costeNivel(nivel)) return false;
  p.oro -= costeNivel(nivel);
  p.niveles[id]++;
  return true;
}

export function subirEstrella(p: Progreso, id: string): boolean {
  const estrellas = p.estrellas[id] ?? 1, coste = FRAGMENTOS[estrellas - 1];
  if (estrellas >= ESTRELLAS_MAX || (p.fragmentos[id] ?? 0) < coste) return false;
  p.fragmentos[id] -= coste;
  p.estrellas[id] = estrellas + 1;
  return true;
}

/** Llena un hueco. Con el sexto, el héroe pasa al grado siguiente y los huecos se vacían. */
export function ponerPieza(p: Progreso, id: string, tipo: number): boolean {
  const grado = p.grados[id] ?? 1, puestas = p.puestas[id] ?? [];
  if (grado >= GRADO_MAX || puestas.includes(tipo) || !(p.piezas[tipo] >= costePieza(grado))) return false;
  p.piezas[tipo] -= costePieza(grado);
  p.puestas[id] = [...puestas, tipo];
  if (p.puestas[id].length === PIEZAS.length) {
    p.grados[id] = grado + 1;
    p.puestas[id] = [];
  }
  return true;
}
