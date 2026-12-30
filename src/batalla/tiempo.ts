// Reloj de la batalla. Todo lo que se mueve cuelga de él, así que la doble velocidad y la congelación del impacto valen para todo a la vez.
export const calma = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const mundo = { t: 0, velocidad: 1 };
let parado = 0;
type Tarea = (dt: number) => boolean; // devuelve true cuando ha terminado
const tareas = new Set<{ paso: Tarea; fin: () => void }>();

/** Repite `paso` en cada cuadro hasta que devuelve true. */
export const cadaCuadro = (paso: Tarea) => new Promise<void>((fin) => tareas.add({ paso, fin }));
/** Llama a `paso` con la parte recorrida, de 0 a 1, durante unos segundos. Siempre acaba en 1. */
export function durante(segundos: number, paso: (k: number) => void) {
  let t = 0;
  return cadaCuadro((dt) => {
    t += dt;
    const k = segundos > 0 ? Math.min(1, t / segundos) : 1; // un cuadro lento puede dejar atrás el momento en que debía acabar
    paso(k);
    return k === 1;
  });
}
export const espera = (segundos: number) => (segundos > 0 ? durante(segundos, () => {}) : Promise.resolve());
/** Congela la escena un instante para que se note el impacto. Si coinciden varios, vale el más largo. */
export const congelar = (segundos: number) => void (parado = calma ? 0 : Math.max(parado, segundos));

/** Olvida todo lo que quedara a medias de la batalla anterior. */
export function reiniciarTiempo() {
  tareas.clear();
  parado = 0;
  mundo.velocidad = 1;
}

/** Avanza el reloj con los segundos reales del cuadro y devuelve los que pasan en la batalla. */
export function avanzarTiempo(real: number) {
  parado -= real;
  if (parado > 0) return 0;
  const dt = real * mundo.velocidad;
  mundo.t += dt;
  for (const tarea of [...tareas]) if (tarea.paso(dt)) { tareas.delete(tarea); tarea.fin(); }
  return dt;
}
