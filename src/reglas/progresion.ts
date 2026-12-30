// Progresión de los héroes: nivel, estrellas y equipamiento. Lo que cuestan sale de ganar batallas y de los sobres de la tienda (tienda.ts).
import { HABILIDAD_MAX, tipoMejora, type Habilidad } from './habilidades.ts';
import { HEROES, NIVEL_MAX, factorAtaque, factorNivel, parteProteccion, type Heroe } from './heroes.ts';
import type { BatallaDeCampana, Progreso } from './campana.ts';
import type { Miembro } from './combate.ts';
import { AERONAVES, FUSELAJE, NAVES } from './aeronaves.ts';

export const ESTRELLAS_MAX = 7;
/** Fragmentos que cuesta pasar de la estrella n a la n + 1, en la posición n - 1. */
export const FRAGMENTOS = [5, 10, 15, 20, 30, 40];
/** Pocos, porque los fragmentos salen sobre todo de los sobres. */
export const FRAGMENTOS_POR_VICTORIA = 2;
export const GEMAS_POR_VICTORIA = 10;
/** Cada estrella por encima de la primera añade un 8 % de vida y de ataque. */
const POR_ESTRELLA = 0.08;

/** En el último grado los huecos también se llenan, pero ya no llevan a otro. */
export const GRADO_MAX = 10;
/**
 * Tipos de pieza, uno por hueco. Lo que da cada una: partes de ataque y de vida, y puntos de defensa y de velocidad.
 * `grados` nombra la pieza de ese tipo en cada grado, del I al X: son objetos distintos, y cada hueco pide la de su grado.
 */
export const PIEZAS = [
  { nombre: 'Arma', ataque: 0.04, vida: 0, defensa: 0, velocidad: 0, da: '+4 % de ataque',
    grados: ['Gladius de hierro', 'Jepesh de cobre', 'Falcata plateada', 'Macuahuitl de turquesa', 'Daga de Ur', 'Katana de empuñadura amatista', 'Spatha imperial', 'Joyosa de Carlomagno', 'Tridente atlante', 'Rayo de Zeus'] },
  { nombre: 'Casco', ataque: 0, vida: 0.04, defensa: 0, velocidad: 0, da: '+4 % de vida',
    grados: ['Yelmo de hierro con nasal', 'Yelmo corintio', 'Celada de plata', 'Diadema de turquesa', 'Nemes de lapislázuli', 'Kabuto amatista', 'Gálea de penacho púrpura', 'Máscara de Agamenón', 'Corona de los diez reyes', 'Yelmo de Hades'] },
  { nombre: 'Coraza', ataque: 0, vida: 0, defensa: 4, velocidad: 0, da: '+4 de defensa',
    grados: ['Cota de malla', 'Coraza musculada', 'Loriga de escamas de plata', 'Ichcahuipilli con turquesas', 'Pectoral del faraón', 'Brigantina amatista', 'Coraza del César', 'Vellocino de oro', 'Coraza de escamas de oricalco', 'Armadura de Hefesto'] },
  { nombre: 'Escudo', ataque: 0, vida: 0.02, defensa: 2, velocidad: 0, da: '+2 % de vida y +2 de defensa',
    grados: ['Rodela de hierro', 'Hoplón de cobre', 'Caetra de plata', 'Chimalli de turquesa', 'Escudo de Istar', 'Broquel de amatista', 'Clípeo imperial', 'Escudo de oro de Salomón', 'Escudo del templo de Poseidón', 'Égida de Atenea'] },
  { nombre: 'Calzado', ataque: 0, vida: 0, defensa: 0, velocidad: 2, da: '+2 de velocidad',
    grados: ['Cáligas claveteadas', 'Grebas de cobre', 'Espuelas de plata', 'Cactli de turquesa', 'Sandalias de cuentas azules', 'Babuchas de amatista', 'Botas púrpura del emperador', 'Sandalias de oro de Tutankamón', 'Grebas de oricalco', 'Sandalias aladas de Hermes'] },
  { nombre: 'Amuleto', ataque: 0.02, vida: 0.02, defensa: 0, velocidad: 0, da: '+2 % de ataque y de vida',
    grados: ['Martillo de Thor de hierro', 'Anj de cobre', 'Torques de plata', 'Serpiente bicéfala', 'Ojo de Horus', 'Amatista de Dioniso', 'Camafeo de pórfido', 'Bula de oro', 'Sello de la Atlántida', 'Ambrosía del Olimpo'] },
];
/** Dónde guarda `Progreso.piezas` las de un grado y un tipo. */
export const indicePieza = (grado: number, tipo: number) => (grado - 1) * PIEZAS.length + tipo;

/** Estadísticas con las que un héroe empieza la batalla. La pantalla enseña estas mismas. */
export function estadisticas(h: Heroe, m: Omit<Miembro, 'id'>) {
  // Las piezas de los grados ya completados siguen contando: un grado no es más que un juego entero de piezas.
  const suma = (k: 'ataque' | 'vida' | 'defensa' | 'velocidad') =>
    PIEZAS.reduce((s, p, i) => s + p[k] * ((m.grado ?? 1) - 1 + (m.puestas?.includes(i) ? 1 : 0)), 0);
  const estrellas = 1 + POR_ESTRELLA * ((m.estrellas ?? 1) - 1);
  const vida = Math.round(h.vida * factorNivel(m.nivel) * estrellas * (1 + suma('vida')));
  return {
    vida,
    proteccion: Math.round(vida * (parteProteccion(m.nivel) + (AERONAVES[h.id] ? FUSELAJE : 0))),
    ataque: h.ataque * factorAtaque(m.nivel) * estrellas * (1 + suma('ataque')),
    defensa: h.defensa + suma('defensa'),
    velocidad: h.velocidad + suma('velocidad'),
  };
}

/** Poder: una sola cifra para comparar héroes. Suma las estadísticas, con el ataque, la defensa y la velocidad pesados para que cuenten como la vida, y cada nivel de habilidad añade un 0,5 %. */
export function poder(h: Heroe, m: Omit<Miembro, 'id'>) {
  const e = estadisticas(h, m);
  const niveles = (m.habilidades ?? []).slice(0, habilidadesDe(h).length).reduce((s, n) => s + n, 0);
  return Math.round((e.vida + e.proteccion + 3 * e.ataque + 10 * (e.defensa + e.velocidad)) * (1 + 0.005 * niveles));
}

/** Criterios para ordenar la colección: el valor de un héroe en cada uno. */
export const CRITERIOS: Record<string, (h: Heroe, m: Omit<Miembro, 'id'>) => number> = {
  Poder: poder,
  Nivel: (_, m) => m.nivel,
  // Las piezas ya puestas desempatan dentro del mismo grado.
  'Nivel de equipo': (_, m) => (m.grado ?? 1) * PIEZAS.length + (m.puestas?.length ?? 0),
  Salud: (h, m) => estadisticas(h, m).vida,
  Protección: (h, m) => estadisticas(h, m).proteccion,
  Velocidad: (h, m) => estadisticas(h, m).velocidad,
  Daño: (h, m) => Math.round(estadisticas(h, m).ataque),
};

/** Los héroes ordenados por un criterio, con los favoritos siempre delante. Los empates conservan el orden de llegada. */
export function ordenar(heroes: Heroe[], p: Progreso, criterio: string, descendente: boolean): Heroe[] {
  const valor = new Map(heroes.map((h) => [h.id, CRITERIOS[criterio](h, miembro(p, h.id))]));
  return [...heroes].sort((a, b) => Number(p.favoritos.includes(b.id)) - Number(p.favoritos.includes(a.id))
    || (descendente ? -1 : 1) * (valor.get(a.id)! - valor.get(b.id)!));
}

/** El héroe del jugador con todas sus mejoras, listo para la batalla. */
export const miembro = (p: Progreso, id: string): Miembro =>
  ({ id, nivel: p.niveles[id], estrellas: p.estrellas[id] ?? 1, grado: p.grados[id] ?? 1, puestas: p.puestas[id] ?? [], habilidades: p.habilidades[id] ?? [] });

/** El barco del jugador, listo para la batalla: el nivel y las estrellas son suyos, y el equipamiento, el de su capitán. */
export const miembroBarco = (p: Progreso, id: string): Miembro =>
  ({ ...miembro(p, NAVES[id].capitan), id, nivel: p.nivelesBarco[id] ?? 1, estrellas: p.estrellasBarco[id] ?? 1, habilidades: p.habilidades[id] ?? [] });

/** Los enemigos mejoran con el nivel de la batalla: una estrella y un grado más cada nueve niveles, y sus habilidades, todo lo que les deja su nivel menos el último, que es ventaja del jugador. */
export function mejorasEnemigo(nivel: number) {
  const n = 1 + Math.floor((nivel - 1) / 9);
  return { estrellas: Math.min(ESTRELLAS_MAX, n), grado: Math.min(GRADO_MAX, n), puestas: [], habilidades: Array<number>(6).fill(Math.min(HABILIDAD_MAX - 1, porNivel(nivel))) };
}

/** Oro que cuesta pasar del nivel dado al siguiente. Una victoria paga un nivel a cinco héroes del nivel de la batalla. */
export const costeNivel = (nivel: number) => 10 * nivel;
/** Experiencia que pide el nivel de jugador dado para pasar al siguiente: una victoria en una batalla de su nivel, igual que el oro. */
export const experienciaPara = (nivel: number) => 10 * nivel;
/** Unidades de su pieza que pide un hueco en ese grado. */
export const costePieza = (grado: number) => grado;

/**
 * Lo que da ganar la batalla `i` de `total`, siempre lo mismo: oro, gemas, experiencia para el nivel de jugador, fragmentos de cada héroe enemigo, planos de cada barco o aeronave enemiga y de la de cada enemigo que sea capitán y `cantidad` piezas de cada tipo de un grado.
 * Los grados se reparten por la campaña, del I en las primeras batallas al X en la última.
 */
export function recompensa(b: BatallaDeCampana, i: number, total: number) {
  // shortcut: los seis tipos en cada batalla, porque 17 batallas no dan para repartir 60 piezas de dos en dos; con unas 30 batallas, volver a dos tipos por batalla.
  return { oro: 50 * b.nivel, gemas: GEMAS_POR_VICTORIA, experiencia: 10 * b.nivel, fragmentos: [...new Set(b.enemigos)].filter((id) => HEROES[id]), planos: Object.keys(NAVES).filter((id) => b.enemigos.includes(id) || b.enemigos.includes(NAVES[id].capitan) || b.planos?.includes(id)), grado: 1 + Math.floor((i * GRADO_MAX) / total), cantidad: 2 * Math.ceil(b.nivel / 3) };
}

/** La básica, las especiales y las pasivas, en el orden de `Progreso.habilidades`. */
export const habilidadesDe = (h: Heroe): Habilidad[] => [h.basica, ...h.especiales, ...h.talentos];
/** Oro que cuesta subir una habilidad del nivel dado al siguiente. El último nivel es más caro: 1000 si es especial y 2000 si es heroico. */
export const costeHabilidad = (h: Habilidad, nivel: number) => ({ normal: 50 * (nivel + 1), especial: 1000, heroica: 2000 })[tipoMejora(h, nivel + 1)];
/** Una habilidad sube un nivel cada cuatro niveles de quien la tiene. */
const CADA = 4;
export const porNivel = (nivel: number) => Math.min(HABILIDAD_MAX, Math.floor(nivel / CADA));
/** Nivel del personaje o del barco que pide el nivel `n` de una habilidad. */
export const nivelParaHabilidad = (n: number) => n * CADA;
/** La habilidad de un barco que depende de su capitán: la última especial, que en un buque insignia es la definitiva. Su puesto en `Miembro.habilidades`. */
export const delCapitan = (id: string) => (NAVES[id] ? NAVES[id].especiales.length : -1);
/** Hasta qué nivel puede subir ahora la habilidad `i`. La de un barco que depende de su capitán sube con el nivel y con las estrellas de él; las demás, con el nivel de su dueño. */
export function topeHabilidad(p: Progreso, id: string, i: number) {
  const barco = NAVES[id];
  if (!barco) return porNivel(p.niveles[id]);
  return i === delCapitan(id) ? Math.min(porNivel(p.niveles[barco.capitan]), p.estrellas[barco.capitan] ?? 1) : porNivel(p.nivelesBarco[id] ?? 1);
}
export function subirHabilidad(p: Progreso, id: string, i: number): boolean {
  const todas = habilidadesDe(HEROES[id] ?? NAVES[id]), niveles = todas.map((_, k) => p.habilidades[id]?.[k] ?? 0), nivel = niveles[i];
  if (!(nivel < topeHabilidad(p, id, i)) || p.oro < costeHabilidad(todas[i], nivel)) return false;
  p.oro -= costeHabilidad(todas[i], nivel);
  niveles[i]++;
  p.habilidades[id] = niveles;
  return true;
}

// Las mejoras devuelven false, sin cambiar nada, si no se puede pagar o ya está al máximo.
export function subirNivel(p: Progreso, id: string): boolean {
  const nivel = p.niveles[id];
  // Ningún héroe pasa del nivel del jugador.
  if (nivel >= Math.min(NIVEL_MAX, p.jugador) || p.oro < costeNivel(nivel)) return false;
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

// Los barcos suben como los héroes, con el mismo oro y con planos en vez de fragmentos.
export function subirNivelBarco(p: Progreso, id: string): boolean {
  const nivel = p.nivelesBarco[id] ?? 1;
  // Ningún barco pasa del nivel de su capitán.
  if (nivel >= p.niveles[NAVES[id].capitan] || p.oro < costeNivel(nivel)) return false;
  p.oro -= costeNivel(nivel);
  p.nivelesBarco[id] = nivel + 1;
  return true;
}

export function subirEstrellaBarco(p: Progreso, id: string): boolean {
  const estrellas = p.estrellasBarco[id] ?? 1, coste = FRAGMENTOS[estrellas - 1];
  if (estrellas >= ESTRELLAS_MAX || (p.planos[id] ?? 0) < coste) return false;
  p.planos[id] -= coste;
  p.estrellasBarco[id] = estrellas + 1;
  return true;
}

/** Llena un hueco con la pieza de su grado. Con el sexto, el héroe pasa al grado siguiente y los huecos se vacían, salvo en el último grado. */
export function ponerPieza(p: Progreso, id: string, tipo: number): boolean {
  const grado = p.grados[id] ?? 1, puestas = p.puestas[id] ?? [], i = indicePieza(grado, tipo);
  if (puestas.includes(tipo) || !(p.piezas[i] >= costePieza(grado))) return false;
  p.piezas[i] -= costePieza(grado);
  p.puestas[id] = [...puestas, tipo];
  if (p.puestas[id].length === PIEZAS.length && grado < GRADO_MAX) {
    p.grados[id] = grado + 1;
    p.puestas[id] = [];
  }
  return true;
}
