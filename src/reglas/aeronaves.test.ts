// Batallas aéreas: alturas, maniobras, el cielo y el zepelín.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { AERONAVES, COLOSOS, EN_VUELO, REBROTE, SALIDA, cielo } from './aeronaves.ts';
import { BARCOS } from './barcos.ts';
import { CAMPANA, CAMPANA_AEREA, enemigosDe, esEscuadrilla, escuadrillaDe, ganar, leerProgreso, progresoNuevo, simular } from './campana.ts';
import { PICADO, REMONTAR, actuar, batallaAutomatica, crearBatalla, empezarTurno, factorAltura, impide, objetivos, ordenDeTurnos, vivos, type Batalla, type Miembro, type Unidad } from './combate.ts';
import { HEROES } from './heroes.ts';
import { miembroBarco, subirNivelBarco } from './progresion.ts';

const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel, habilidades: Array<number>(6).fill(6) }));
const A = 'triplano sleipnir globo nube', B = 'carro simurgh b17 planeador';
const azar = (semilla: number) => () => (semilla = (semilla * 48271) % 2147483647) / 2147483647;
const nueva = (a = A, b = B) => crearBatalla(eq(a), eq(b), () => 0.5);
const turnoDe = (b: Batalla, u: Unidad) => { b.activa = u; return u; };
const de = (b: Batalla, id: string) => b.unidades.find((u) => u.heroe.id === id)!;
/** La primera acción en la que hay ese cielo. */
const conCielo = (id: string) => { let t = 0; while (!(cielo(t).activo && cielo(t).id === id)) t++; return t; };

test('los datos de las aeronaves están completos', () => {
  for (const x of Object.values(AERONAVES)) {
    assert.ok(HEROES[x.capitan] && !HEROES[x.id] && !BARCOS[x.id] && x.descripcion, x.id);
    assert.ok(CAMPANA.some((b) => b.enemigos.includes(x.capitan)), `${x.id}: sus planos no se pueden ganar`);
  }
  assert.equal(new Set([...Object.values(AERONAVES), ...Object.values(BARCOS)].map((x) => x.capitan)).size, Object.keys({ ...AERONAVES, ...BARCOS }).length);
});

test('la altura cambia el daño, y el sol de cara castiga atacar hacia arriba', () => {
  const b = nueva(), [x] = b.unidades, y = b.unidades[4];
  const dano = () => { const v = y.vida + y.proteccion; turnoDe(b, x); actuar(b, 0, y); const d = v - y.vida - y.proteccion; y.vida = y.vidaMax; y.proteccion = y.proteccionMax; return d; };
  assert.deepEqual(b.unidades.map((u) => u.altura), [...SALIDA, ...SALIDA]);
  x.altura = y.altura = 1;
  const base = dano();
  x.altura = 2;
  assert.ok(Math.abs(dano() / base - 1.15) < 0.01);
  y.altura = 0;
  assert.ok(Math.abs(dano() / base - 1.3) < 0.01);
  x.altura = 0; y.altura = 1;
  assert.ok(Math.abs(dano() / base - 0.85) < 0.01);
  b.acciones = conCielo('sol');
  assert.equal(factorAltura(b, x, y), 0.85 / 2);
  assert.equal(factorAltura(b, y, x), 1.15);
});

test('picar gasta altura y recarga; remontar la gana y deja medio medidor', () => {
  const b = nueva(), triplano = turnoDe(b, de(b, 'triplano')), globo = de(b, 'globo'), y = de(b, 'carro');
  actuar(b, PICADO, y);
  assert.deepEqual([triplano.altura, triplano.picado], [0, 2]);
  assert.throws(() => actuar(b, PICADO, y));
  turnoDe(b, triplano);
  assert.throws(() => actuar(b, PICADO, y), /Maniobra/);
  actuar(b, REMONTAR, y);
  assert.deepEqual([triplano.altura, triplano.barra, triplano.picado], [1, 50, 1]);
  b.acciones = conCielo('termica');
  turnoDe(b, triplano);
  actuar(b, REMONTAR, y);
  empezarTurno(b);
  assert.equal(b.activa, triplano);
  assert.throws(() => actuar(b, REMONTAR, y), /Maniobra/); // ya está en las nubes
  globo.altura = 2;
  assert.match(impide(globo, PICADO), /pesado/);
});

test('romper la protección mete en barrena: se cae una altura, o se pierde medidor a ras de suelo', () => {
  const b = nueva(), x = de(b, 'triplano'), y = de(b, 'carro');
  y.proteccion = 1; y.altura = 1; y.barra = 80;
  turnoDe(b, x);
  assert.ok(actuar(b, 0, y).some((e) => e.tipo === 'altura' && e.causa === 'barrena' && e.altura === 0));
  assert.deepEqual([y.altura, y.barra], [0, 80]);
  // Sin protección que romper no hay otra barrena.
  turnoDe(b, x);
  assert.ok(!actuar(b, 0, y).some((e) => e.tipo === 'altura'));
  y.proteccion = 1;
  turnoDe(b, x);
  actuar(b, 0, y);
  assert.deepEqual([y.altura, y.barra], [0, 30]);
});

test('la tormenta alcanza a quien empieza su turno en las nubes, y puede acabar la batalla', () => {
  const b = nueva();
  b.acciones = conCielo('tormenta');
  const x = de(b, 'sleipnir');
  x.barra = 99; x.proteccion = 0;
  const ev = empezarTurno(b);
  assert.ok(ev.some((e) => e.tipo === 'veneno' && e.causa === 'rayo'));
  assert.equal(x.vida, x.vidaMax - Math.round(x.vidaMax * 0.12));
  for (const u of b.unidades.slice(0, 4)) if (u !== x) u.vida = 0;
  x.vida = 1; x.barra = 200; b.activa = null; b.acciones = conCielo('tormenta');
  assert.deepEqual(empezarTurno(b).at(-1), { tipo: 'fin', ganador: 1 });
});

test('cada especial mueve de altura a quien dice', () => {
  const usa = (id: string, a = `${id} ${A.split(' ').filter((x) => x !== id).slice(0, 3).join(' ')}`) => {
    const b = nueva(a), x = turnoDe(b, de(b, id)), antes = b.unidades.map((u) => u.altura!);
    actuar(b, 1, objetivos(b, x)[0]);
    return b.unidades.flatMap((u, n) => (u.altura === antes[n] ? [] : [[u.n, u.altura! - antes[n]]]));
  };
  assert.deepEqual(usa('triplano'), [[0, 1]]);
  // Sleipnir va el primero y el que vuela más bajo es el tercer puesto.
  assert.deepEqual(usa('sleipnir'), [[0, 1], [2, 1]]);
  assert.deepEqual(usa('globo'), [[0, 1]]);
  assert.deepEqual(usa('nube'), [[4, -1]]);
  assert.deepEqual(usa('planeador'), [[5, -1]]);
  // El Bombardeo solo alcanza a los que vuelan más bajo.
  const b = nueva(B, A), b17 = turnoDe(b, de(b, 'b17'));
  b17.altura = 1;
  assert.deepEqual([...new Set(actuar(b, 1, b.unidades[4]).flatMap((e) => (e.tipo === 'golpe' ? [e.a] : [])))], [6]);
});

test('el zepelín: motores que lo bajan, bombas que se anuncian y un globo cubierto', () => {
  const b = nueva(A, 'zepelin'), [x] = b.unidades, [motor, , proa, popa, globo] = COLOSOS.zepelin.map(({ id }) => de(b, id));
  assert.equal(b.unidades.length, 9);
  assert.ok(!objetivos(b, x).includes(globo) && !ordenDeTurnos(b).includes(globo) && !ordenDeTurnos(b).includes(motor));
  const tirar = (u: Unidad) => { u.vida = 1; x.vida = x.vidaMax; turnoDe(b, x); return actuar(b, 0, u); };
  // Marca la altura con más enemigos, y al turno siguiente solo alcanza a los que siguen en ella.
  turnoDe(b, popa);
  actuar(b, 0, x);
  assert.equal(b.marcada, 1);
  x.altura = 0;
  turnoDe(b, popa);
  assert.deepEqual(actuar(b, 0, x).flatMap((e) => (e.tipo === 'golpe' ? [e.a] : [])), [3]);
  assert.equal(b.marcada, null);
  tirar(motor);
  assert.deepEqual([motor, proa, popa, globo].map((u) => u.altura), [2, 1, 1, 1]);
  // Romper la góndola anula el bombardeo anunciado, y sin las dos queda el globo al alcance.
  turnoDe(b, popa);
  actuar(b, 0, x);
  assert.ok(tirar(popa).some((e) => e.tipo === 'marca' && e.altura === null));
  assert.ok(!objetivos(b, x).includes(globo));
  tirar(proa);
  assert.ok(objetivos(b, x).includes(globo) && ordenDeTurnos(b).includes(globo));
  tirar(globo);
  assert.equal(b.ganador, 0);
  assert.equal(vivos(b, 1).length, 0);
});

test('el dragón: una cabeza a cada altura, que rebrota, y un tronco cubierto mientras le quede alguna', () => {
  const b = nueva(A, 'zmey'), [x] = b.unidades, [tronco, ...cabezas] = COLOSOS.zmey.map(({ id }) => de(b, id));
  assert.deepEqual(cabezas.map((u) => u.altura), [0, 1, 2]);
  assert.ok(!objetivos(b, x).includes(tronco) && !ordenDeTurnos(b).includes(tronco));
  // El fuego solo alcanza a los que vuelan a la altura de esa cabeza.
  turnoDe(b, cabezas[1]);
  assert.deepEqual([...new Set(actuar(b, 1, x).flatMap((e) => (e.tipo === 'golpe' ? [e.a] : [])))], [0, 3]);
  const cortar = (u: Unidad) => { u.vida = 1; turnoDe(b, x); actuar(b, 0, u); };
  /** Pasa turnos sin que nadie haga nada. */
  const esperar = (n: number) => Array.from({ length: n }, () => { b.activa = null; return empezarTurno(b); }).flat();
  cortar(cabezas[0]);
  esperar(1);
  cortar(cabezas[1]);
  assert.ok(!objetivos(b, x).includes(tronco));
  cortar(cabezas[2]);
  assert.deepEqual(objetivos(b, x), [tronco]);
  assert.equal(b.ganador, null);
  tronco.vida -= 10;
  assert.ok(!esperar(REBROTE - 2).some((e) => e.tipo === 'revive'));
  assert.ok(esperar(1).some((e) => e.tipo === 'revive' && e.a === cabezas[0].n));
  assert.deepEqual([cabezas[0].vida, cabezas[0].altura, tronco.vida], [Math.round(cabezas[0].vidaMax / 2), 0, tronco.vidaMax - 10]);
  assert.deepEqual(objetivos(b, x), [cabezas[0]]);
  cortar(cabezas[0]);
  esperar(1);
  assert.ok(cabezas[1].vida > 0);
  cabezas[2].vida = 0;
  cortar(cabezas[1]);
  cortar(tronco);
  assert.equal(b.ganador, 0);
});

test('toda batalla aérea automática termina, y probar jugadas no la cambia', () => {
  const ids = Object.keys(AERONAVES), rnd = azar(7);
  const escuadrilla = () => [...ids].sort(() => rnd() - 0.5).slice(0, EN_VUELO).join(' ');
  for (let i = 0; i < 150; i++) {
    const nivel = 1 + (i % 28), b = batallaAutomatica(crearBatalla(eq(escuadrilla(), nivel), eq(i % 5 ? escuadrilla() : i % 2 ? 'zepelin' : 'zmey', nivel), azar(i + 1)));
    assert.notEqual(b.ganador, null);
    assert.ok(b.acciones < 250, `batalla demasiado larga: ${b.acciones}`);
    for (const u of b.unidades) assert.ok(u.vida >= 0 && u.vida <= u.vidaMax && u.altura! >= 0 && u.altura! <= 2);
  }
});

test('la campaña aérea: escuadrillas bien formadas, planos de botín, estrellas aparte y guardados de antes', () => {
  for (const b of CAMPANA_AEREA) assert.ok(esEscuadrilla(b.enemigos) || b.enemigos[0] in COLOSOS, b.nombre);
  const p = progresoNuevo();
  let gana = 0;
  for (let i = 0; i < 100; i++) gana += batallaAutomatica(crearBatalla(escuadrillaDe(p), enemigosDe(CAMPANA_AEREA[0]), azar(i + 1))).ganador === 0 ? 1 : 0;
  assert.ok(gana > 30 && gana < 95, `gana ${gana} de 100`);
  assert.deepEqual(ganar(p, 0, 0, 0, 'aire')!.planos, ['triplano', 'globo', 'simurgh', 'planeador']);
  assert.deepEqual([p.estrellasAereas[0], p.estrellasNaval[0], p.ganadas], [3, 0, 0]);
  assert.ok(simular(p, 0, 0, 'aire'));
  const zepelin = ganar(p, 2, 0, 0, 'aire')!;
  assert.deepEqual([zepelin.fragmentos, zepelin.planos], [[], ['triplano', 'globo', 'b17']]);
  p.niveles.baronrojo = 2; p.oro = 1000;
  assert.ok(subirNivelBarco(p, 'triplano') && !subirNivelBarco(p, 'triplano'));
  assert.equal(miembroBarco(p, 'triplano').nivel, 2);
  p.escuadrilla = ['b17', 'carro', 'simurgh', 'planeador'];
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  const { escuadrilla, estrellasAereas, ...antiguo } = p, limpio = progresoNuevo();
  assert.deepEqual(leerProgreso(JSON.stringify(antiguo)), { ...p, escuadrilla: limpio.escuadrilla, estrellasAereas: limpio.estrellasAereas });
  for (const mal of [{ escuadrilla: ['b17', 'b17', 'carro', 'nube'] }, { escuadrilla: ['zepelin', 'b17', 'carro', 'nube'] }, { escuadrilla: ['argo', 'b17', 'carro', 'nube'] }, { estrellasAereas: [4] }]) {
    assert.equal(leerProgreso(JSON.stringify({ ...p, ...mal })), null, JSON.stringify(mal));
  }
});
