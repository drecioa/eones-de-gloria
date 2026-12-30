// Comprueba las reglas y mide si la altura importa: `node prototypes/aerea/simular.js`.
import assert from 'node:assert/strict';
import { K, actuar, cielo, decidir, factor, ganador, jugadas, nueva, objetivos, siguiente } from './reglas.js';

// ---- Comprobaciones ----
{
  const b = nueva(1), [baron, , , wukong, thor] = b.unidades;
  for (const u of b.unidades) u.alt = 1;
  b.activa = 0; thor.alt = 0;
  assert.equal(factor(b, baron, thor), 1.15);
  thor.prot = 10; thor.alt = 1;
  let ev = actuar(b, 'picado', 4);
  assert.deepEqual([baron.alt, thor.alt], [0, 0]); // el que pica baja, y sin protección se entra en barrena
  assert.ok(ev.some((e) => e.causa === 'barrena'));
  assert.throws(() => actuar(b, 'picado', 4)); // recarga y sin altura
  actuar(b, 'remontar'); assert.deepEqual([baron.alt, baron.barra], [1, K.remontar]);
  b.turno = 6; assert.equal(cielo(6).activo, true); assert.equal(cielo(5).faltan, 1);
  wukong.alt = 2; wukong.barra = 200;
  ev = siguiente(b); assert.equal(ev[0].t, 'rayo');
  b.unidades[4].provoca = 1; b.activa = 0; assert.throws(() => actuar(b, 'basica', 5));
}
{
  const b = nueva(1, 'zepelin'), [baron, odin, , , motor1, , proa, popa, globo] = b.unidades;
  const pega = (y) => { b.activa = 0; y.vida = 1; return actuar(b, 'basica', y.n); };
  b.activa = 0; assert.throws(() => actuar(b, 'basica', globo.n)); // protegido por las góndolas
  pega(motor1); assert.deepEqual([globo.alt, popa.alt], [1, 1]); // sin un motor, todo baja una altura
  b.activa = popa.n; actuar(b, 'apuntar'); assert.equal(b.marcada, 1); // Barón y Wukong
  baron.alt = 2; const antes = baron.vida + baron.prot, o = odin.vida + odin.prot; odin.alt = 1;
  b.activa = popa.n; actuar(b, 'bombas'); assert.equal(baron.vida + baron.prot, antes); assert.ok(odin.vida + odin.prot < o); assert.equal(b.marcada, null);
  b.activa = popa.n; actuar(b, 'apuntar'); pega(popa); assert.equal(b.marcada, null); // romperla cancela el bombardeo
  assert.equal(globo.vel, 0); pega(proa); assert.ok(globo.vel > 0);
  assert.equal(ganador(b), null); pega(globo); assert.equal(ganador(b), 0);
}

// ---- Partidas ----
const lista = (b) => decidir(b);
const sinAltura = (b) => { const y = decidir(b, 0); if (y[0] !== 'picado' && y[0] !== 'remontar') return y; const js = jugadas(b, b.unidades[b.activa]).filter((j) => j[0] === 'basica'); return js.sort((p, q) => b.unidades[p[1]].vida - b.unidades[q[1]].vida)[0]; };
const siempreSube = (b) => (jugadas(b, b.unidades[b.activa]).some((j) => j[0] === 'remontar') ? ['remontar', null] : decidir(b));
const PARTIDAS = Number(process.argv[2] ?? 150);
function mide(nombre, jugador, rival = lista, batalla = 'escuadra') {
  let gana = 0, turnos = 0; const usos = {};
  for (let s = 1; s <= PARTIDAS; s++) {
    const b = nueva(s * 7919, batalla);
    while (ganador(b) === null) {
      siguiente(b); if (ganador(b) !== null) break;
      const mio = b.activa < 4, j = (mio ? jugador : rival)(b);
      if (mio) usos[j[0]] = (usos[j[0]] ?? 0) + 1;
      actuar(b, ...j);
    }
    gana += ganador(b) === 0; turnos += b.turno;
  }
  const total = Object.values(usos).reduce((p, q) => p + q);
  console.log(nombre.padEnd(34), `gana ${(gana / PARTIDAS * 100).toFixed(0)}%`.padEnd(10), `${(turnos / PARTIDAS).toFixed(0)} turnos`, Object.entries(usos).map(([k, v]) => `${k} ${(v / total * 100).toFixed(0)}%`).join(', '));
}
mide('Usa bien la altura', lista);
mide('Nunca pica ni remonta', sinAltura);
mide('Remonta siempre que puede', siempreSube);
mide('Rival que ignora la altura', lista, sinAltura);

const zepelin = (nombre, jugador) => mide(nombre, jugador, lista, 'zepelin');
/** Juega bien, pero como si no viera la altura marcada. */
const noEsquiva = (b) => decidir({ ...b, marcada: null });
/** Solo ataca a las partes en ese orden, con lo mejor que tenga contra ellas. */
const orden = (...ids) => (b) => { const j = decidir(b), x = b.unidades[b.activa], y = ids.map((id) => b.unidades.find((z) => z.id === id)).find((z) => z.vida > 0); return j[1] === null || !y || !objetivos(b, x).includes(y) ? j : [j[0], y.n]; };
console.log('\nZepelín');
zepelin('Usa bien la altura', lista);
zepelin('No esquiva las bombas', noEsquiva);
zepelin('Nunca pica ni remonta', sinAltura);
zepelin('Motores primero', orden('motor1', 'motor2', 'popa', 'proa', 'globo'));
zepelin('Bombas primero, sin motores', orden('popa', 'proa', 'globo'));
zepelin('Káiser primero, sin motores', orden('proa', 'popa', 'globo'));
