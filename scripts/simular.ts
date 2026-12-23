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
medir('Mito contra Historia', eq(MITO), eq(HISTORIA));
medir('Mito contra Mito', eq(MITO), eq(MITO));
medir('Historia contra Historia', eq(HISTORIA), eq(HISTORIA));
medir('Mixto contra mixto', eq(MIXTO_A), eq(MIXTO_B));
medir('Mito contra mixto', eq(MITO), eq(MIXTO_B));
medir('Historia contra mixto', eq(HISTORIA), eq(MIXTO_A));

console.log('\nCampaña: los cinco héroes iniciales en automático, con el nivel que tendrían al llegar');
CAMPANA.forEach((b, i) => medir(`${i + 1}. ${b.nombre}`, eq(MITO, Math.min(NIVEL_MAX, i + 1)), enemigosDe(b)));
