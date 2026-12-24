// La tienda de sobres: cartas al azar con fragmentos de un personaje o piezas de equipo. Todos los números de los sobres están aquí.
import { CAMPANA, type Progreso } from './campana.ts';
import { ESTRELLAS_MAX, FRAGMENTOS, PIEZAS, indicePieza, recompensa } from './progresion.ts';

export const RAREZAS = ['Común', 'Rara', 'Épica', 'Legendaria'];
/** Lo que trae una carta según su rareza, en la misma posición que `RAREZAS`. */
export const FRAGMENTOS_CARTA = [5, 10, 25, 60], PIEZAS_CARTA = [2, 4, 8, 16];

export interface Sobre {
  id: string;
  nombre: string;
  /** Nivel de jugador desde el que se puede abrir. */
  nivel: number;
  moneda: 'oro' | 'gemas';
  precio: number;
  cartas: number;
  /** Probabilidad de cada rareza, en tantos por ciento. */
  pesos: number[];
}
export const SOBRES: Sobre[] = [
  { id: 'bronce', nombre: 'Sobre de bronce', nivel: 1, moneda: 'oro', precio: 400, cartas: 3, pesos: [80, 17, 3, 0] },
  { id: 'plata', nombre: 'Sobre de plata', nivel: 3, moneda: 'gemas', precio: 100, cartas: 5, pesos: [50, 35, 13, 2] },
  { id: 'oro', nombre: 'Sobre de oro', nivel: 8, moneda: 'gemas', precio: 250, cartas: 6, pesos: [0, 45, 40, 15] },
];
/** El primero se regala una vez al día. */
export const SOBRE_GRATIS = SOBRES[0];

export type Carta = { rareza: number; cantidad: number } & ({ heroe: string } | { grado: number; tipo: number });

// shortcut: el día cambia a medianoche UTC, no a la del jugador; pasar a su hora local si la tienda llega a tener ofertas con hora.
export const dia = (ahora: number) => Math.floor(ahora / 86_400_000);
export const hayGratis = (p: Progreso, ahora: number) => p.sobreGratis !== dia(ahora);
/** El jugador puede abrir ese sobre ahora, pagando o gratis. */
export const puedeAbrir = (p: Progreso, s: Sobre, ahora: number) => p.jugador >= s.nivel && ((s === SOBRE_GRATIS && hayGratis(p, ahora)) || p[s.moneda] >= s.precio);

/** Fragmentos que a ese héroe le faltan para llegar a todas las estrellas, contando los que tiene sin gastar. */
const faltan = (p: Progreso, id: string) =>
  FRAGMENTOS.slice((p.estrellas[id] ?? 1) - 1, ESTRELLAS_MAX - 1).reduce((a, b) => a + b, 0) - (p.fragmentos[id] ?? 0);
/** El grado más alto que dan las batallas abiertas: los sobres no adelantan a la campaña. */
const gradoAbierto = (p: Progreso) => { const i = Math.min(p.ganadas, CAMPANA.length - 1); return recompensa(CAMPANA[i], i, CAMPANA.length).grado; };

/** Saca una carta. `azar` devuelve números de 0 a 1 sin llegar a 1, como Math.random. */
function sacar(p: Progreso, s: Sobre, azar: () => number): Carta {
  let tirada = azar() * 100, rareza = 0;
  while (rareza < RAREZAS.length - 1 && tirada >= s.pesos[rareza]) tirada -= s.pesos[rareza++];
  const elegir = <T>(v: T[]) => v[Math.floor(azar() * v.length)];
  // Los fragmentos solo son de héroes a los que todavía les sirven. Si no queda ninguno, todas las cartas son piezas.
  const candidatos = Object.keys(p.niveles).filter((id) => faltan(p, id) > 0);
  if (candidatos.length && azar() < 0.5) return { rareza, cantidad: FRAGMENTOS_CARTA[rareza], heroe: elegir(candidatos) };
  // Piezas de los tres últimos grados abiertos, que son las que hacen falta.
  const tope = gradoAbierto(p);
  return { rareza, cantidad: PIEZAS_CARTA[rareza], grado: Math.max(1, tope - Math.floor(azar() * 3)), tipo: Math.floor(azar() * PIEZAS.length) };
}

/** Paga el sobre, o gasta el gratis del día, y guarda lo que trae. Devuelve las cartas, o null, sin cambiar nada, si no se puede pagar. */
export function abrirSobre(p: Progreso, s: Sobre, ahora: number, azar: () => number = Math.random): Carta[] | null {
  if (!puedeAbrir(p, s, ahora)) return null;
  if (s === SOBRE_GRATIS && hayGratis(p, ahora)) p.sobreGratis = dia(ahora);
  else p[s.moneda] -= s.precio;
  return Array.from({ length: s.cartas }, () => {
    const c = sacar(p, s, azar);
    if ('heroe' in c) p.fragmentos[c.heroe] = (p.fragmentos[c.heroe] ?? 0) + c.cantidad;
    else p.piezas[indicePieza(c.grado, c.tipo)] += c.cantidad;
    return c;
  });
}
