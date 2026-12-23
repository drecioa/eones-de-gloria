import { test } from 'node:test';
import assert from 'node:assert/strict';
import { actuar, batallaAutomatica, crearBatalla, decidir, empezarTurno, objetivoInicial, objetivos, vivos, type Miembro } from './combate.ts';
import { CAMPANA, colocar, enemigosDe, equipoDe, ganar, leerProgreso, progresoNuevo } from './campana.ts';
import { HEROES } from './heroes.ts';
import { FRAGMENTOS, GRADO_MAX, PIEZAS, costeNivel, estadisticas, miembro, ponerPieza, recompensa, subirEstrella, subirNivel } from './progresion.ts';

// Generador con semilla (mulberry32): las pruebas dan siempre el mismo resultado.
export function azar(semilla: number) {
  return () => {
    let t = (semilla += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel }));
const MITO = 'atenea aquiles hercules medusa isis', HISTORIA = 'cesar gengis leonidas cleopatra juana';

test('toda batalla automática termina con un ganador y sin vidas imposibles', () => {
  const ids = Object.keys(HEROES);
  const rnd = azar(1);
  for (let i = 0; i < 300; i++) {
    const baraja = [...ids].sort(() => rnd() - 0.5);
    const b = batallaAutomatica(crearBatalla(eq(baraja.slice(0, 5).join(' ')), eq(baraja.slice(5, 10).join(' ')), azar(i)));
    assert.notEqual(b.ganador, null);
    assert.ok(b.acciones < 200, `batalla demasiado larga: ${b.acciones}`);
    for (const u of b.unidades) assert.ok(u.vida >= 0 && u.vida <= u.vidaMax && u.proteccion >= 0 && u.proteccion <= u.proteccionMax);
    assert.equal(vivos(b, (1 - b.ganador!) as 0 | 1).length, 0);
  }
});

test('el líder solo mejora a los aliados de su bando', () => {
  const b = crearBatalla(eq('atenea aquiles leonidas'), eq('cesar gengis hercules'), azar(2));
  const [atenea, aquiles, leonidas, cesar, gengis, hercules] = b.unidades;
  assert.equal(atenea.velocidad, 135);
  assert.equal(aquiles.velocidad, 130);
  assert.equal(leonidas.velocidad, 100);
  assert.equal(Math.round(gengis.ataque), Math.round(310 * 1.16));
  assert.equal(Math.round(cesar.ataque), Math.round(220 * 1.16));
  assert.equal(hercules.ataque, 200);
});

test('la provocación obliga a atacar al que provoca y caduca', () => {
  const b = crearBatalla(eq('hercules isis'), eq('aquiles'), azar(3));
  const [hercules, isis, aquiles] = b.unidades;
  isis.barra = -1e6; // fuera de juego: solo se turnan Hércules y Aquiles
  while (empezarTurno(b), b.activa !== hercules) actuar(b, false, isis);
  actuar(b, true, aquiles);
  let turnosDeHercules = 0;
  for (empezarTurno(b); hercules.efectos.provocacion; empezarTurno(b)) {
    if (b.activa === hercules) turnosDeHercules++;
    else {
      assert.deepEqual(objetivos(b, aquiles), [hercules]);
      assert.throws(() => actuar(b, false, isis), /Objetivo no válido/);
    }
    actuar(b, false, b.activa === hercules ? aquiles : hercules);
  }
  assert.equal(turnosDeHercules, 2);
  assert.equal(objetivos(b, aquiles).length, 2);
});

test('el contragolpe vuelve contra quien golpeó, salvo que un compañero suyo provoque', () => {
  // Con 0,4 fijo no hay críticos y el contragolpe (50 %) salta siempre.
  const b = crearBatalla(eq('leonidas'), eq('aquiles hercules'), () => 0.4);
  const [leonidas, aquiles, hercules] = b.unidades;
  const golpes = (ev: ReturnType<typeof actuar>) => ev.flatMap((e) => (e.tipo === 'golpe' ? [[e.de, e.a]] : []));
  b.activa = aquiles;
  assert.deepEqual(golpes(actuar(b, false, leonidas)), [[aquiles.n, leonidas.n], [leonidas.n, aquiles.n]]);
  hercules.efectos.provocacion = 2;
  b.activa = aquiles;
  assert.deepEqual(golpes(actuar(b, false, leonidas)), [[aquiles.n, leonidas.n], [leonidas.n, hercules.n]]);
});

test('un aturdido pierde el turno y el veneno quita el 5 % de la vida', () => {
  const b = crearBatalla(eq('medusa'), eq('hercules'), azar(4));
  const [medusa, hercules] = b.unidades;
  hercules.barra = -1000; // Medusa actúa varias veces antes
  empezarTurno(b);
  actuar(b, true, hercules);
  assert.equal(hercules.efectos.aturdimiento, 1);
  empezarTurno(b);
  actuar(b, false, hercules);
  assert.equal(hercules.efectos.veneno, 2);
  hercules.barra = 1000;
  const ev = empezarTurno(b);
  assert.ok(ev.some((e) => e.tipo === 'veneno' && e.cantidad === 75));
  assert.ok(ev.some((e) => e.tipo === 'aturdido'));
  assert.equal(b.activa, medusa);
});

test('Isis devuelve a un aliado una sola vez y Juana resiste un golpe mortal', () => {
  const b = crearBatalla(eq('isis hercules'), eq('aquiles juana'), azar(5));
  const [isis, hercules, aquiles, juana] = b.unidades;
  hercules.vida = 1;
  juana.vida = 1;
  aquiles.barra = 99;
  empezarTurno(b);
  const ev = actuar(b, false, hercules);
  assert.ok(ev.some((e) => e.tipo === 'revive'));
  assert.equal(hercules.vida, 375);
  assert.equal(isis.unaVez, false);
  isis.barra = 99;
  empezarTurno(b);
  assert.ok(actuar(b, false, juana).some((e) => e.tipo === 'resiste'));
  assert.equal(juana.vida, 1);
});

test('la protección aparece en el nivel 3, recibe el daño antes que la vida y las curaciones no la reponen', () => {
  assert.deepEqual([1, 2, 3, 5].map((n) => crearBatalla(eq('hercules', n), eq('aquiles')).unidades[0].proteccionMax),
    [0, 0, Math.round(1500 * 1.16 * 0.15), Math.round(1500 * 1.32 * 0.45)]);
  const b = crearBatalla(eq('aquiles', 3), eq('hercules', 3), azar(4));
  const [aquiles, hercules] = b.unidades;
  hercules.proteccion = 10;
  b.activa = aquiles;
  const golpe = actuar(b, false, hercules).find((e) => e.tipo === 'golpe')!;
  assert.equal(golpe.proteccion, 0);
  assert.equal(hercules.proteccion, 0);
  assert.equal(hercules.vida, hercules.vidaMax - (golpe.cantidad - 10));
  b.activa = hercules;
  assert.ok(actuar(b, true, aquiles).some((e) => e.tipo === 'cura'));
  assert.equal(hercules.proteccion, 0);
  hercules.vida = hercules.vidaMax - 1;
  hercules.recarga = 0;
  b.activa = hercules;
  actuar(b, true, aquiles);
  assert.equal(hercules.vida, hercules.vidaMax);
  assert.equal(hercules.proteccion, 0);
});

test('la decisión automática usa la especial disponible contra el rival con menos vida', () => {
  const b = crearBatalla(eq('aquiles'), eq('hercules isis'), azar(6));
  b.unidades[0].barra = 99;
  b.unidades[2].vida = 10;
  empezarTurno(b);
  const d = decidir(b, b.activa!);
  assert.equal(d.especial, true);
  assert.equal(d.objetivo, b.unidades[2]);
});

test('las habilidades de protección la recuperan o la aumentan, y no hacen nada en los niveles sin protección', () => {
  const base = (id: string) => Math.round(Math.round(HEROES[id].vida * 1.16) * 0.15);
  // Hefesto: todo su equipo empieza con un 20 % más, y su especial devuelve el 25 % sin pasar del máximo.
  let b = crearBatalla(eq('hefesto aquiles', 3), eq('hercules', 3), azar(8));
  const [hefesto, aquiles, hercules] = b.unidades;
  assert.equal(aquiles.proteccionMax, Math.round(base('aquiles') * 1.2));
  assert.equal(hercules.proteccionMax, base('hercules'));
  aquiles.proteccion = 0;
  hefesto.proteccion -= 1;
  b.activa = hefesto;
  const ev = actuar(b, true, hercules).filter((e) => e.tipo === 'proteccion');
  assert.deepEqual(ev.map((e) => e.cantidad), [1, Math.round(aquiles.proteccionMax * 0.25)]);
  assert.equal(hefesto.proteccion, hefesto.proteccionMax);
  // Adriano: sube el máximo un 15 % cada vez (un 25 % a los del Imperio Romano, como él), pero nunca más allá del doble del que da el nivel.
  b = crearBatalla(eq('adriano', 3), eq('hercules', 3), azar(9));
  const adriano = b.unidades[0];
  for (let i = 1; i <= 8; i++) {
    adriano.recarga = 0;
    b.activa = adriano;
    actuar(b, true, b.unidades[1]);
    if (i === 1) assert.equal(adriano.proteccionMax, base('adriano') + Math.round(base('adriano') * 0.25));
  }
  assert.equal(adriano.proteccionMax, Math.round(adriano.vidaMax * 0.15 * 2));
  assert.equal(adriano.proteccion, adriano.proteccionMax);
  // Legionario: recupera al empezar su turno. Mirmidón: recupera al cargar.
  b = crearBatalla(eq('legionario', 3), eq('mirmidon', 3), azar(10));
  const [legionario, mirmidon] = b.unidades;
  legionario.proteccion = mirmidon.proteccion = 0;
  legionario.barra = 99;
  assert.ok(empezarTurno(b).some((e) => e.tipo === 'proteccion' && e.a === 0));
  assert.equal(legionario.proteccion, Math.round(legionario.proteccionMax * 0.1));
  b.activa = mirmidon;
  actuar(b, true, legionario);
  assert.equal(mirmidon.proteccion, Math.round(mirmidon.proteccionMax * 0.3));
  // En el nivel 1 nadie tiene protección y estas habilidades no la crean.
  b = batallaAutomatica(crearBatalla(eq('hefesto mirmidon'), eq('adriano legionario'), azar(11)));
  assert.ok(b.unidades.every((u) => u.proteccionMax === 0 && u.proteccion === 0));
});

test('la protección cambia el daño del Mirmidón y de Adriano, y Testudo provoca y la recupera', () => {
  const dano = (de: string, a: string, protDe: number, protA: number) => {
    const b = crearBatalla(eq(de, 3), eq(a, 3), () => 0.5); // sin críticos ni variación
    const [atacante, defensor] = b.unidades;
    atacante.proteccion = protDe;
    defensor.proteccion = protA;
    b.activa = atacante;
    return actuar(b, false, defensor).find((e) => e.tipo === 'golpe')!.cantidad;
  };
  const casi = (real: number, esperado: number) => assert.ok(Math.abs(real - esperado) <= 1, `${real}, se esperaba ${esperado}`);
  casi(dano('mirmidon', 'hercules', 1, 0), dano('mirmidon', 'hercules', 0, 0) * 1.2);
  casi(dano('aquiles', 'adriano', 0, 1), dano('aquiles', 'adriano', 0, 0) * 0.8);
  const b = crearBatalla(eq('legionario', 3), eq('aquiles', 3), azar(12));
  const [legionario, aquiles] = b.unidades;
  legionario.proteccion = 0;
  b.activa = legionario;
  actuar(b, true, aquiles);
  assert.equal(legionario.proteccion, Math.round(legionario.proteccionMax * 0.5));
  assert.equal(legionario.efectos.provocacion, 2);
});

// Bandas de equilibrio de la propuesta, con los dos equipos en automático.
test('equilibrio: equipos equivalentes cerca del 50 % y batallas de 30 a 100 acciones de media', () => {
  const medir = (a: string, c: string, n = 1500) => {
    let gana = 0, acciones = 0;
    const rnd = azar(7);
    for (let i = 0; i < n; i++) {
      const b = batallaAutomatica(crearBatalla(eq(a), eq(c), rnd));
      gana += b.ganador === 0 ? 1 : 0;
      acciones += b.acciones;
    }
    return { gana: gana / n, acciones: acciones / n };
  };
  for (const [a, c] of [[MITO, HISTORIA], [MITO, MITO], [HISTORIA, HISTORIA]]) {
    const r = medir(a, c);
    assert.ok(r.gana > 0.4 && r.gana < 0.6, `${a} contra ${c}: ${r.gana}`);
    assert.ok(r.acciones > 30 && r.acciones < 100, `${a} contra ${c}: ${r.acciones} acciones`);
  }
});

test('campaña: se empieza con todos los héroes, y ganar da oro, fragmentos y piezas y desbloquea la siguiente', () => {
  const p = progresoNuevo();
  assert.deepEqual(Object.keys(p.niveles).sort(), Object.keys(HEROES).sort());
  assert.deepEqual(ganar(p, 0), { oro: 100, fragmentos: ['leonidas', 'cleopatra', 'juana'], piezas: [0, 1], cantidad: 2, premio: undefined });
  assert.equal(p.niveles.atenea, 1);
  assert.deepEqual([p.oro, p.fragmentos.leonidas, p.piezas], [100, 5, [2, 2, 0, 0, 0, 0]]);
  assert.equal(p.ganadas, 1);
  ganar(p, 0);
  assert.equal(p.ganadas, 1);
  assert.equal(enemigosDe(CAMPANA[5]).length, 5);
  for (const b of CAMPANA) for (const id of [...b.enemigos, ...(b.premio ? [b.premio] : [])]) assert.ok(id in HEROES, id);
  // Entre todas las batallas salen los seis tipos de pieza.
  assert.deepEqual([...new Set(CAMPANA.flatMap((b, i) => recompensa(b, i).piezas))].sort(), PIEZAS.map((_, i) => i));
});

test('progresión: nivel, estrellas y piezas se pagan con lo ganado y no se pasan del máximo', () => {
  const p = progresoNuevo();
  assert.equal(subirNivel(p, 'atenea'), false);
  // Una victoria paga justo un nivel a cinco héroes del nivel de la batalla.
  for (const b of CAMPANA) assert.equal(recompensa(b, 0).oro, 5 * costeNivel(b.nivel));
  p.oro = 1e6;
  while (subirNivel(p, 'atenea'));
  assert.equal(p.niveles.atenea, 10);
  assert.equal(1e6 - p.oro, 20 * 45);

  p.fragmentos.atenea = FRAGMENTOS[0] - 1;
  assert.equal(subirEstrella(p, 'atenea'), false);
  p.fragmentos.atenea = 1000;
  while (subirEstrella(p, 'atenea'));
  assert.equal(p.estrellas.atenea, 7);
  assert.equal(p.fragmentos.atenea, 1000 - 120);

  assert.equal(ponerPieza(p, 'atenea', 0), false);
  p.piezas = PIEZAS.map(() => 1);
  assert.equal(ponerPieza(p, 'atenea', 0), true);
  assert.equal(ponerPieza(p, 'atenea', 0), false, 'el hueco ya está lleno');
  const antes = estadisticas(HEROES.atenea, miembro(p, 'atenea'));
  for (let t = 1; t < 6; t++) assert.equal(ponerPieza(p, 'atenea', t), true);
  // El sexto hueco sube el grado sin cambiar lo que ya daban las piezas puestas.
  assert.deepEqual([p.grados.atenea, p.puestas.atenea, p.piezas], [2, [], [0, 0, 0, 0, 0, 0]]);
  p.piezas = PIEZAS.map(() => 1);
  assert.equal(ponerPieza(p, 'atenea', 0), false, 'en el grado 2 cada hueco pide 2 piezas');
  p.piezas = PIEZAS.map(() => 1000);
  for (let n = 0; n < 40; n++) ponerPieza(p, 'atenea', n % 6);
  assert.deepEqual([p.grados.atenea, p.puestas.atenea], [GRADO_MAX, []]);
  assert.equal(p.piezas[0], 1000 - (2 + 3 + 4 + 5));

  const base = estadisticas(HEROES.atenea, { nivel: 10 }), tope = estadisticas(HEROES.atenea, miembro(p, 'atenea'));
  assert.ok(antes.ataque > base.ataque && antes.vida === Math.round(base.vida * 1.48));
  assert.equal(tope.vida, Math.round(1000 * 1.72 * 1.48 * 1.4));
  assert.equal(tope.proteccion, Math.round(tope.vida * 1.2));
  assert.ok(Math.abs(tope.ataque / base.ataque - 1.48 * 1.3) < 1e-9);
  assert.deepEqual([tope.defensa, tope.velocidad], [40 + 30, 125 + 10]);
  // La batalla usa esas mismas cifras, y un enemigo de nivel alto llega con estrellas y grado.
  const [u, e] = crearBatalla([miembro(p, 'hercules'), miembro(p, 'atenea')], enemigosDe(CAMPANA[8]), azar(3)).unidades.filter((x) => x.heroe.id === 'atenea');
  assert.deepEqual([u.vidaMax, u.proteccionMax, u.defensa], [tope.vida, tope.proteccion, 70]);
  assert.equal(e.vidaMax, Math.round(1000 * 1.64 * 1.16 * 1.16));
});

test('equipo: colocar llena un hueco, sustituye o intercambia, sin repetir héroes', () => {
  assert.deepEqual(colocar(['a', null, 'c'], 'b', 1), ['a', 'b', 'c']);
  assert.deepEqual(colocar(['a', 'b', 'c'], 'd', 1), ['a', 'd', 'c']);
  assert.deepEqual(colocar(['a', 'b', 'c'], 'c', 0), ['c', 'b', 'a']);
  assert.deepEqual(colocar(['a', null, 'c'], 'a', 1), [null, 'a', 'c']);
  assert.deepEqual(colocar(['a', 'b', 'c'], 'b', 1), ['a', 'b', 'c']);
});

test('guardado: se recupera lo guardado y se rechaza lo corrupto o manipulado', () => {
  const p = progresoNuevo();
  ganar(p, 0);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  p.estrellas.leonidas = 2;
  p.puestas.atenea = [0, 1];
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  const malos = [null, '', '{', '[]', '{"version":2}', '{"version":3}',
    JSON.stringify({ ...p, oro: -1 }),
    JSON.stringify({ ...p, piezas: [1, 2] }),
    JSON.stringify({ ...p, estrellas: { atenea: 8 } }),
    JSON.stringify({ ...p, grados: { constructor: 1 } }),
    JSON.stringify({ ...p, puestas: { atenea: [0, 0] } }),
    JSON.stringify({ ...p, fragmentos: { atenea: 1.5 } }),
    JSON.stringify({ ...p, niveles: { ...p.niveles, atenea: 99 } }),
    JSON.stringify({ ...p, niveles: { ...p.niveles, zeus: 1 } }),
    JSON.stringify({ ...p, equipo: ['atenea', 'atenea', 'isis', 'medusa', 'aquiles'] }),
    JSON.stringify({ ...p, equipo: ['zeus', 'aquiles', 'isis', 'medusa', 'hercules'] }),
    JSON.stringify({ ...p, ganadas: CAMPANA.length + 1 })];
  for (const m of malos) assert.equal(leerProgreso(m), null, String(m));
});

test('etiquetas: cada héroe tiene las suyas y las habilidades distinguen a los aliados que las comparten', () => {
  for (const h of Object.values(HEROES)) assert.ok(h.etiquetas.length, h.id);
  assert.deepEqual(HEROES.leonidas.etiquetas, ['Antigüedad', 'Grecia']);
  assert.deepEqual(HEROES.juana.etiquetas, ['Edad Media']);

  // Isis cura más a Egipto; Leónidas da Égida solo a los demás de Grecia.
  let b = crearBatalla(eq('isis cleopatra leonidas aquiles'), eq('hercules'), azar(20));
  const [isis, cleopatra, leonidas, aquiles] = b.unidades;
  for (const u of [isis, cleopatra, leonidas]) u.vida = 1;
  b.activa = isis;
  actuar(b, true, isis);
  assert.equal(cleopatra.vida, 1 + Math.round(950 * 0.25));
  assert.equal(leonidas.vida, 1 + Math.round(1500 * 0.15));
  b.activa = leonidas;
  actuar(b, true, leonidas);
  assert.equal(aquiles.efectos.egida, 1);
  assert.equal(cleopatra.efectos.egida, undefined);

  // Imperio Romano: Testudo devuelve protección a Adriano y no a Gengis. Edad Media: Estandarte cura también a Gengis.
  b = crearBatalla(eq('legionario adriano gengis juana', 5), eq('hercules', 5), azar(21));
  const [legionario, adriano, gengis, juana] = b.unidades;
  for (const u of [legionario, adriano, gengis]) u.proteccion = 0;
  b.activa = legionario;
  actuar(b, true, legionario);
  assert.equal(adriano.proteccion, Math.round(adriano.proteccionMax * 0.2));
  assert.equal(gengis.proteccion, 0);
  legionario.vida = gengis.vida = 1;
  b.activa = juana;
  actuar(b, true, juana);
  assert.ok(legionario.vida > 1 && gengis.vida > 1);
  assert.equal(adriano.vida, adriano.vidaMax);

  // Edad Media: cada enemigo derrotado da 10 de velocidad a Gengis, 5 a Juana y nada a los demás.
  b = crearBatalla(eq('gengis juana cesar'), eq('isis'), azar(24));
  b.unidades[3].vida = 1;
  b.unidades[3].unaVez = false;
  b.activa = b.unidades[0];
  actuar(b, false, b.unidades[3]);
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => u.velocidad), [140, 115, 125]);

  // Grecia: la Égida de Atenea devuelve además protección a los suyos.
  b = crearBatalla(eq('atenea aquiles juana', 5), eq('hercules', 5), azar(23));
  for (const u of b.unidades) u.proteccion = 0;
  b.activa = b.unidades[0];
  actuar(b, true, b.unidades[0]);
  assert.equal(b.unidades[1].proteccion, Math.round(b.unidades[1].proteccionMax * 0.15));
  assert.equal(b.unidades[2].proteccion, 0);
});

test('nivel 10: la protección sigue creciendo y un progreso guardado antiguo sigue valiendo y recibe los héroes que le faltan', () => {
  const [u] = crearBatalla(eq('hercules', 10), eq('aquiles', 10), azar(22)).unidades;
  assert.equal(u.vidaMax, Math.round(1500 * 1.72));
  assert.equal(u.proteccionMax, Math.round(u.vidaMax * 1.2));
  const viejo = { version: 1, niveles: { atenea: 5, aquiles: 5, hercules: 5, medusa: 5, isis: 5, mirmidon: 5 }, ganadas: 9, equipo: ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'] };
  const p = leerProgreso(JSON.stringify(viejo))!;
  assert.deepEqual(p, { ...progresoNuevo(), ...viejo, version: 2, niveles: { ...progresoNuevo().niveles, ...viejo.niveles } });
  assert.equal(p.niveles.cesar, 1);
  assert.equal(ganar(p, 8).oro, 900);
  assert.equal(p.niveles.atenea, 5);
});

test('el enemigo fijado se mantiene de un turno a otro, salvo que otro provoque o haya caído', () => {
  const b = crearBatalla(eq(MITO), eq(HISTORIA), azar(3));
  const [atenea, aquiles] = b.unidades, [cesar, gengis, leonidas] = vivos(b, 1);
  assert.equal(objetivoInicial(b, atenea, cesar), cesar);
  assert.equal(objetivoInicial(b, aquiles, cesar), cesar);
  leonidas.efectos.provocacion = 2;
  assert.equal(objetivoInicial(b, aquiles, cesar), leonidas);
  delete leonidas.efectos.provocacion;
  assert.equal(objetivoInicial(b, aquiles, cesar), cesar);
  cesar.vida = 0;
  gengis.vida = 1;
  assert.equal(objetivoInicial(b, aquiles, cesar), gengis);
  assert.equal(objetivoInicial(b, aquiles, null), gengis);
});

test('la protección extra es la que pasa de la del nivel', () => {
  const b = crearBatalla(eq('hefesto adriano', 3), eq('aquiles', 3), azar(1));
  const adriano = b.unidades[1];
  assert.equal(adriano.proteccionBase, Math.round(adriano.vidaMax * 0.15));
  assert.equal(adriano.proteccion, Math.round(adriano.proteccionBase * 1.2));
});

test('Egipto y Edad Media: los ocho personajes nuevos hacen lo que dice su texto', () => {
  // Líderes de etiqueta: Ramsés acelera a Egipto y Arturo endurece a la Edad Media, sin tocar al resto.
  let b = crearBatalla(eq('ramses momia aquiles'), eq('arturo cid hercules'), azar(30));
  assert.deepEqual(b.unidades.map((u) => u.velocidad), [132, 105, 120, 115, 100, 100]);
  assert.deepEqual(b.unidades.slice(3).map((u) => u.defensa), [50, 85, 70]);

  // La Momia envenena a quien la golpea, y Anubis aturde al envenenado y le abre Brecha.
  b = crearBatalla(eq('momia anubis'), eq('hercules aquiles'), azar(31));
  const [momia, anubis, hercules, aquiles] = b.unidades;
  b.activa = hercules;
  actuar(b, false, momia);
  assert.equal(hercules.efectos.veneno, 2); // puesto con 3: ya ha gastado el turno del golpe
  b.activa = anubis;
  actuar(b, true, aquiles);
  assert.ok(aquiles.efectos.brecha && !aquiles.efectos.aturdimiento);
  anubis.recarga = 0;
  b.activa = anubis;
  actuar(b, true, hercules);
  assert.ok(hercules.efectos.brecha && hercules.efectos.aturdimiento);

  // Guía de almas: al caer un enemigo, Anubis cura a los de Egipto y no a los demás.
  b = crearBatalla(eq('anubis cleopatra aquiles'), eq('medusa hercules'), azar(32));
  for (const u of b.unidades.slice(0, 4)) u.vida = 1;
  b.activa = b.unidades[2];
  actuar(b, false, b.unidades[3]);
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => u.vida), [96, 96, 1]);

  // Carga de Qadesh y Lluvia de flechas alcanzan a todos; el Arquero pega más al que tiene Brecha.
  b = crearBatalla(eq('ramses arquero'), eq('hercules leonidas legionario'), azar(33));
  b.activa = b.unidades[0];
  let ev = actuar(b, true, b.unidades[2]);
  assert.deepEqual(ev.filter((e) => e.tipo === 'golpe').map((e) => e.tipo === 'golpe' && e.a), [2, 3, 4]);
  const dano = (semilla: number, brecha: boolean) => {
    const x = crearBatalla(eq('arquero'), eq('hercules'), azar(semilla));
    if (brecha) x.unidades[1].efectos.brecha = 2;
    x.activa = x.unidades[0];
    const g = actuar(x, true, x.unidades[1]).find((e) => e.tipo === 'golpe');
    return g?.tipo === 'golpe' ? g.cantidad : 0;
  };
  // Brecha deja la defensa de 70 en 35, y Punto débil añade un 25 %.
  assert.ok(Math.abs(dano(34, true) / dano(34, false) - 1.25 * 170 / 135) < 0.02);

  // El Cid golpea y provoca; al caer adelanta a los suyos y da Égida a la Edad Media.
  b = crearBatalla(eq('cid juana aquiles'), eq('hercules'), azar(35));
  const [cid, juana, aq] = b.unidades;
  b.activa = cid;
  actuar(b, true, b.unidades[3]);
  assert.equal(cid.efectos.provocacion, 2);
  cid.vida = 1;
  juana.barra = aq.barra = 0;
  b.activa = b.unidades[3];
  actuar(b, false, cid);
  assert.deepEqual([juana.barra, aq.barra, juana.efectos.egida, aq.efectos.egida], [20, 20, 2, undefined]);

  // Templario: 8 % más de daño por compañero de la Edad Media, y Égida si tiene alguno. Arturo la reparte con Excalibur.
  b = crearBatalla(eq('templario gengis arturo aquiles'), eq('hercules'), azar(36));
  b.activa = b.unidades[0];
  actuar(b, true, b.unidades[4]);
  assert.equal(b.unidades[0].efectos.egida, 2);
  b.activa = b.unidades[2];
  actuar(b, true, b.unidades[4]);
  assert.deepEqual(b.unidades.slice(0, 4).map((u) => u.efectos.egida), [2, 1, 1, undefined]);
  const fijo = () => 0.5; // sin azar: los dos golpes solo difieren en los compañeros
  const solo = crearBatalla(eq('templario'), eq('hercules'), fijo), conDos = crearBatalla(eq('templario gengis juana'), eq('hercules'), fijo);
  for (const x of [solo, conDos]) x.activa = x.unidades[0];
  const golpe = (x: typeof solo) => { const g = actuar(x, false, x.unidades.at(-1)!)[0]; return g.tipo === 'golpe' ? g.cantidad : 0; };
  assert.ok(Math.abs(golpe(conDos) / golpe(solo) - 1.16) < 0.02);
  assert.equal(solo.unidades[0].efectos.egida, undefined);

  // Jinete mongol: su básico le adelanta la barra y su especial retrasa la del enemigo.
  b = crearBatalla(eq('jinete'), eq('hercules'), azar(38));
  b.activa = b.unidades[0];
  b.unidades[0].barra = 0;
  actuar(b, false, b.unidades[1]);
  assert.equal(b.unidades[0].barra, 15);
  b.unidades[1].barra = 50;
  b.activa = b.unidades[0];
  actuar(b, true, b.unidades[1]);
  assert.equal(b.unidades[1].barra, 20);
});
