// Simulación de equilibrio: `npm run simular`. Usa las reglas reales con los dos equipos en automático.
import { batallaAutomatica, crearBatalla, type Miembro } from '../src/reglas/combate.ts';
import { CAMPANA, enemigosDe } from '../src/reglas/campana.ts';
import { NIVEL_MAX } from '../src/reglas/heroes.ts';

const N = 5000;
const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel }));
const MITO = 'atenea aquiles hercules medusa isis', HISTORIA = 'cesar gengis leonidas cleopatra juana';
const MIXTO_A = 'atenea gengis leonidas medusa juana', MIXTO_B = 'cesar aquiles hercules cleopatra isis';

function medir(nombre: string, a: Miembro[], b: Miembro[]) {
  let gana = 0, acciones = 0, min = Infinity, max = 0;
  for (let i = 0; i < N; i++) {
    const r = batallaAutomatica(crearBatalla(a, b));
    gana += r.ganador === 0 ? 1 : 0;
    acciones += r.acciones;
    min = Math.min(min, r.acciones);
    max = Math.max(max, r.acciones);
  }
  console.log(`${nombre.padEnd(34)} gana el primero ${(100 * gana / N).toFixed(1).padStart(5)} %   acciones ${(acciones / N).toFixed(0).padStart(3)} (${min} a ${max})`);
}

console.log(`Equipos de nivel 1, ${N} batallas por fila`);
medir('Mitología contra Historia', eq(MITO), eq(HISTORIA));
medir('Mitología contra Mitología', eq(MITO), eq(MITO));
medir('Historia contra Historia', eq(HISTORIA), eq(HISTORIA));
medir('Mixto contra mixto', eq(MIXTO_A), eq(MIXTO_B));
medir('Mitología contra mixto', eq(MITO), eq(MIXTO_B));
medir('Historia contra mixto', eq(HISTORIA), eq(MIXTO_A));

console.log('\nCampaña: los cinco héroes iniciales en automático, con el nivel que tendrían al llegar');
CAMPANA.forEach((b, i) => medir(`${i + 1}. ${b.nombre}`, eq(MITO, Math.min(NIVEL_MAX, i + 1)), enemigosDe(b)));

// Con las tropas de protección: cada bando prueba todos los equipos de cinco que puede formar con su líder.
const equipos = (lider: string, resto: string[]): string[] =>
  resto.flatMap((a, i) => resto.slice(i + 1).map((b) => [lider, ...resto.filter((x) => x !== a && x !== b)].join(' ')));
const DE_MITO = equipos('atenea', 'aquiles hercules medusa isis hefesto mirmidon'.split(' '));
const DE_HISTORIA = equipos('cesar', 'gengis leonidas cleopatra juana adriano legionario'.split(' '));
const tasa = (a: Miembro[], b: Miembro[], n: number) => {
  let gana = 0;
  for (let i = 0; i < n; i++) gana += batallaAutomatica(crearBatalla(a, b)).ganador === 0 ? 1 : 0;
  return 100 * gana / n;
};
console.log('\nMitología contra Historia por nivel: los equipos de siempre, la media de todos los equipos posibles y el mejor de cada bando');
for (let nivel = 1; nivel <= NIVEL_MAX; nivel++) {
  const filas = DE_MITO.map((m) => DE_HISTORIA.map((h) => tasa(eq(m, nivel), eq(h, nivel), 150)));
  const media = (xs: number[]) => xs.reduce((a, x) => a + x, 0) / xs.length;
  const deMito = filas.map(media), deHistoria = DE_HISTORIA.map((_, j) => 100 - media(filas.map((f) => f[j])));
  const mejor = (xs: number[], nombres: string[]) => { const i = xs.indexOf(Math.max(...xs)); return `${nombres[i]} (${xs[i].toFixed(0)} %)`; };
  console.log(`Nivel ${nivel}: clásicos ${tasa(eq(MITO, nivel), eq(HISTORIA, nivel), N).toFixed(1)} %, media ${media(deMito).toFixed(1)} %`);
  console.log(`  mejor de Mitología: ${mejor(deMito, DE_MITO)}; mejor de Historia: ${mejor(deHistoria, DE_HISTORIA)}`);
}
