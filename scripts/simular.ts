// Simulación de equilibrio: `npm run simular`. Usa las reglas reales con los dos equipos en automático.
import { batallaAutomatica, crearBatalla, type Miembro } from '../src/reglas/combate.ts';
import { CAMPANA, CAMPANA_AEREA, enemigosDe, progresoNuevo } from '../src/reglas/campana.ts';
import { SOBRES, abrirSobre } from '../src/reglas/tienda.ts';
import { HEROES, NIVEL_MAX } from '../src/reglas/heroes.ts';
import { AERONAVES, EN_VUELO } from '../src/reglas/aeronaves.ts';
import { BARCOS } from '../src/reglas/barcos.ts';
import { mejorasEnemigo, porNivel } from '../src/reglas/progresion.ts';

const N = 5000;
// Con las habilidades en todo lo que deja el nivel.
const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel, habilidades: Array<number>(6).fill(porNivel(nivel)) }));
const MITO = 'atenea aquiles hercules medusa isis', HISTORIA = 'cesar gengis leonidas cleopatra juana';
const MIXTO_A = 'atenea gengis leonidas medusa juana', MIXTO_B = 'cesar aquiles hercules cleopatra isis';

function medir(nombre: string, a: Miembro[], b: Miembro[], n = N) {
  let gana = 0, acciones = 0, min = Infinity, max = 0;
  for (let i = 0; i < n; i++) {
    const r = batallaAutomatica(crearBatalla(a, b));
    gana += r.ganador === 0 ? 1 : 0;
    acciones += r.acciones;
    min = Math.min(min, r.acciones);
    max = Math.max(max, r.acciones);
  }
  console.log(`${nombre.padEnd(34)} gana el primero ${(100 * gana / n).toFixed(1).padStart(5)} %   acciones ${(acciones / n).toFixed(0).padStart(3)} (${min} a ${max})`);
}

console.log(`Equipos de nivel 1, ${N} batallas por fila`);
medir('Mitología contra Historia', eq(MITO), eq(HISTORIA));
medir('Mitología contra Mitología', eq(MITO), eq(MITO));
medir('Historia contra Historia', eq(HISTORIA), eq(HISTORIA));
medir('Mixto contra mixto', eq(MIXTO_A), eq(MIXTO_B));
medir('Mitología contra mixto', eq(MITO), eq(MIXTO_B));
medir('Historia contra mixto', eq(HISTORIA), eq(MIXTO_A));

// Desde el nivel 10 los enemigos traen estrellas y grado. La primera columna es el jugador que solo ha subido de nivel;
// la segunda, el que además ha igualado esas mejoras.
console.log('\nCampaña: los cinco héroes iniciales en automático, al nivel de la batalla. Sin mejoras y con las mismas que el enemigo');
CAMPANA.forEach((b, i) => {
  medir(`${i + 1}. ${b.nombre}`, eq(MITO, b.nivel).map((m) => ({ ...m, habilidades: [] })), enemigosDe(b));
  medir('   con las mejoras del enemigo', eq(MITO, b.nivel).map((m) => ({ ...m, ...mejorasEnemigo(b.nivel) })), enemigosDe(b));
});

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
for (let nivel = 1; nivel <= NIVEL_MAX; nivel += 3) {
  const filas = DE_MITO.map((m) => DE_HISTORIA.map((h) => tasa(eq(m, nivel), eq(h, nivel), 150)));
  const media = (xs: number[]) => xs.reduce((a, x) => a + x, 0) / xs.length;
  const deMito = filas.map(media), deHistoria = DE_HISTORIA.map((_, j) => 100 - media(filas.map((f) => f[j])));
  const mejor = (xs: number[], nombres: string[]) => { const i = xs.indexOf(Math.max(...xs)); return `${nombres[i]} (${xs[i].toFixed(0)} %)`; };
  console.log(`Nivel ${nivel}: clásicos ${tasa(eq(MITO, nivel), eq(HISTORIA, nivel), N).toFixed(1)} %, media ${media(deMito).toFixed(1)} %`);
  console.log(`  mejor de Mitología: ${mejor(deMito, DE_MITO)}; mejor de Historia: ${mejor(deHistoria, DE_HISTORIA)}`);
}

// Cada personaje por separado: equipos al azar de toda la plantilla (el primero hace de líder) y cuánto gana el equipo que lo lleva.
// Lejos del 50 % es que sobra o falta fuerza; un líder puntúa bajo aquí porque casi nunca le toca mandar ni tiene a los suyos.
console.log('\nVictorias del equipo que lleva a cada personaje, en equipos al azar');
const TODOS = Object.keys(HEROES), AL_AZAR = 20000;
for (const nivel of [1, 13, NIVEL_MAX]) {
  const cuenta = Object.fromEntries(TODOS.map((id) => [id, [0, 0]]));
  for (let i = 0; i < AL_AZAR; i++) {
    const baraja = [...TODOS];
    for (let j = 0; j < 10; j++) { const k = j + Math.floor(Math.random() * (baraja.length - j)); [baraja[j], baraja[k]] = [baraja[k], baraja[j]]; }
    const gana = batallaAutomatica(crearBatalla(eq(baraja.slice(0, 5).join(' '), nivel), eq(baraja.slice(5, 10).join(' '), nivel))).ganador;
    baraja.slice(0, 10).forEach((id, j) => { cuenta[id][1]++; if ((j < 5 ? 0 : 1) === gana) cuenta[id][0]++; });
  }
  console.log(`Nivel ${nivel}: ` + TODOS.map((id) => [id, 100 * cuenta[id][0] / cuenta[id][1]] as const).sort((a, b) => b[1] - a[1])
    .map(([id, t]) => `${id} ${t.toFixed(0)}`).join(', '));
}

// Los equipos de cada etiqueta contra los clásicos.
console.log('\nEquipos de etiqueta contra los clásicos, nivel 1 y nivel máximo');
const DE_ETIQUETA = {
  Egipto: 'ramses cleopatra isis anubis momia', 'Edad Media': 'arturo gengis cid juana templario',
  'Nórdicos': 'odin thor loki valquiria escudera', 'Japón': 'amaterasu tomoe musashi samurai ninja',
  'España': 'isabel capitan viriato pelayo dama', 'Edad Moderna': 'isabel capitan quijote lezo tercio',
  'Horda de Oro': 'batu gengis subotai khutulun chamana', Aztecas: 'moctezuma cuauhtemoc jaguar huitzilopochtli quetzalcoatl',
  Deidad: 'zeus thor loki isis amaterasu',
  Persia: 'ciro jerjes artemisia inmortal anahita', China: 'suntzu guanyu mulan terracota nuwa',
  Mesopotamia: 'gilgamesh enkidu hammurabi enheduanna marduk', Celtas: 'boudica vercingetorix cuchulainn morrigan druida',
  Piratas: 'chingshih barbanegra bonny grace matasanos',
  Cruzados: 'balduino godofredo molay ricardo hospitalario', Alemania: 'guillermo bismarck federico teutonico hildegarda',
  Bizantinos: 'constantino belisario justiniano varego ana', Rusia: 'ivan nevski pedro catalina rasputin',
  'Guerra de Secesión': 'lincoln grant sherman brigada tubman', 'Guerras Mundiales': 'eisenhower patton macarthur marine rosie',
  Francia: 'napoleon luis carlomagno richelieu dartagnan', Inglaterra: 'tudor enrique nelson wellington nightingale',
  Otomanos: 'soliman mehmed jenizaro barbarroja derviche', 'Al-Ándalus': 'abderraman almanzor tariq wallada averroes',
};
for (const nivel of [1, NIVEL_MAX]) {
  for (const [etiqueta, equipo] of Object.entries(DE_ETIQUETA)) {
    medir(`${etiqueta} contra Mitología (${nivel})`, eq(equipo, nivel), eq(MITO, nivel));
    medir(`${etiqueta} contra Historia (${nivel})`, eq(equipo, nivel), eq(HISTORIA, nivel));
  }
}

// Sobres: lo que trae de media cada uno a un jugador que empieza, para comparar precios.
console.log(`\nSobres, media de ${N} aperturas`);
for (const s of SOBRES) {
  let fragmentos = 0, piezas = 0;
  for (let i = 0; i < N; i++) {
    const p = { ...progresoNuevo(), jugador: s.nivel, oro: s.precio, gemas: s.precio };
    for (const c of abrirSobre(p, s, 0)!) 'heroe' in c ? (fragmentos += c.cantidad) : (piezas += c.cantidad);
  }
  console.log(`${s.nombre.padEnd(34)} ${s.precio} ${s.moneda.padEnd(6)} fragmentos ${(fragmentos / N).toFixed(1).padStart(5)}   piezas ${(piezas / N).toFixed(1).padStart(5)}`);
}

// Batallas navales: flotas al azar (un buque insignia, tres barcos en línea y dos de reserva) y cuánto gana la flota que lleva a cada barco.
console.log('\nBatallas navales: victorias de la flota que lleva a cada barco, en flotas al azar');
const INSIGNIAS = Object.keys(BARCOS).filter((id) => BARCOS[id].insignia), DE_LINEA = Object.keys(BARCOS).filter((id) => !BARCOS[id].insignia);
const flotaAlAzar = () => {
  const baraja = [...DE_LINEA];
  for (let j = 0; j < 5; j++) { const k = j + Math.floor(Math.random() * (baraja.length - j)); [baraja[j], baraja[k]] = [baraja[k], baraja[j]]; }
  return [INSIGNIAS[Math.floor(Math.random() * INSIGNIAS.length)], ...baraja.slice(0, 5)];
};
for (const nivel of [1, 13, NIVEL_MAX]) {
  // Por barco: victorias y batallas de su flota, y lo mismo solo cuando empieza en la reserva.
  const cuenta = Object.fromEntries(Object.keys(BARCOS).map((id) => [id, [0, 0, 0, 0]]));
  let acciones = 0, primero = 0, entran = 0;
  for (let i = 0; i < AL_AZAR; i++) {
    const flotas = [flotaAlAzar(), flotaAlAzar()];
    const r = batallaAutomatica(crearBatalla(eq(flotas[0].join(' '), nivel), eq(flotas[1].join(' '), nivel)));
    acciones += r.acciones;
    primero += r.ganador === 0 ? 1 : 0;
    entran += r.unidades.filter((u, n) => n % 6 > 3 && !u.puesto).length;
    flotas.forEach((f, bando) => f.forEach((id, n) => {
      const c = cuenta[id], gana = bando === r.ganador ? 1 : 0;
      c[0] += gana; c[1]++;
      if (n > 3) { c[2] += gana; c[3]++; }
    }));
  }
  console.log(`Nivel ${nivel}: gana el primero ${(100 * primero / AL_AZAR).toFixed(1)} %, ${(acciones / AL_AZAR).toFixed(0)} acciones y ${(entran / AL_AZAR).toFixed(1)} refuerzos por batalla`);
  console.log('  ' + Object.keys(BARCOS).map((id) => [id, cuenta[id]] as const).sort((a, b) => b[1][0] / b[1][1] - a[1][0] / a[1][1])
    .map(([id, c]) => `${id} ${(100 * c[0] / c[1]).toFixed(0)}${c[3] ? ` (reserva ${(100 * c[2] / c[3]).toFixed(0)})` : ''}`).join(', '));
}

// Batallas aéreas: la campaña con la escuadrilla de salida, y cuánto gana la escuadrilla que lleva a cada aeronave. Menos batallas, porque el automático prueba cada jugada.
const VUELOS = 1000, SALEN = progresoNuevo().escuadrilla;
console.log(`\nCampaña aérea: la escuadrilla de salida en automático, al nivel de la batalla, ${VUELOS} batallas. Sin mejoras y con las mismas que el enemigo`);
for (const b of CAMPANA_AEREA) {
  medir(b.nombre, SALEN.map((id) => ({ id, nivel: b.nivel })), enemigosDe(b), VUELOS);
  medir('   con las mejoras del enemigo', SALEN.map((id) => ({ id, nivel: b.nivel, ...mejorasEnemigo(b.nivel) })), enemigosDe(b), VUELOS);
}
console.log('\nBatallas aéreas: victorias de la escuadrilla que lleva a cada aeronave, en escuadrillas al azar');
const AL_VUELO = Object.keys(AERONAVES);
for (const nivel of [1, 13, NIVEL_MAX]) {
  const cuenta = Object.fromEntries(AL_VUELO.map((id) => [id, [0, 0]]));
  let acciones = 0, primero = 0;
  for (let i = 0; i < 4 * VUELOS; i++) {
    const lados = [0, 1].map(() => { const x = [...AL_VUELO]; for (let j = 0; j < EN_VUELO; j++) { const k = j + Math.floor(Math.random() * (x.length - j)); [x[j], x[k]] = [x[k], x[j]]; } return x.slice(0, EN_VUELO); });
    const r = batallaAutomatica(crearBatalla(eq(lados[0].join(' '), nivel), eq(lados[1].join(' '), nivel)));
    acciones += r.acciones;
    primero += r.ganador === 0 ? 1 : 0;
    lados.forEach((l, bando) => l.forEach((id) => { cuenta[id][1]++; if (bando === r.ganador) cuenta[id][0]++; }));
  }
  console.log(`Nivel ${nivel}: gana el primero ${(100 * primero / (4 * VUELOS)).toFixed(1)} %, ${(acciones / (4 * VUELOS)).toFixed(0)} acciones por batalla`);
  console.log('  ' + AL_VUELO.map((id) => [id, 100 * cuenta[id][0] / cuenta[id][1]] as const).sort((a, b) => b[1] - a[1]).map(([id, t]) => `${id} ${t.toFixed(0)}`).join(', '));
}
