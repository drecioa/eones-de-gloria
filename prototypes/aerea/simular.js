// Comprueba las reglas y mide si la altura importa: `node prototypes/aerea/simular.js`.
import assert from 'node:assert/strict';
import { K, actuar, cielo, decidir, factor, ganador, jugadas, nueva, siguiente } from './reglas.js';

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

// ---- Partidas ----
const lista = (b) => decidir(b);
const sinAltura = (b) => { const y = decidir(b, 0); if (y[0] !== 'picado' && y[0] !== 'remontar') return y; const js = jugadas(b, b.unidades[b.activa]).filter((j) => j[0] === 'basica'); return js.sort((p, q) => b.unidades[p[1]].vida - b.unidades[q[1]].vida)[0]; };
const siempreSube = (b) => (jugadas(b, b.unidades[b.activa]).some((j) => j[0] === 'remontar') ? ['remontar', null] : decidir(b));
const PARTIDAS = Number(process.argv[2] ?? 150);
function mide(nombre, jugador, rival = lista) {
  let gana = 0, turnos = 0; const usos = {};
  for (let s = 1; s <= PARTIDAS; s++) {
    const b = nueva(s * 7919);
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
