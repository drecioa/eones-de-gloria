import { test } from 'node:test';
import assert from 'node:assert/strict';
import { actuar, batallaAutomatica, crearBatalla, decidir, empezarTurno, objetivoInicial, objetivos, vivos, type Miembro, type Unidad } from './combate.ts';
import { CAMPANA, COSTE_BATALLA, ENERGIA_MAX, MS_POR_ENERGIA, colocar, energia, esperaEnergia, nivelPedido, puedeLuchar, enemigosDe, equipoDe, estrellasPorBajas, ganar, leerProgreso, progresoNuevo, simular } from './campana.ts';
import { HEROES, NIVEL_MAX, afinidad, nivelDeAntes } from './heroes.ts';
import { HABILIDAD_MAX, textoDe } from './habilidades.ts';
import { FRAGMENTOS_CARTA, PIEZAS_CARTA, RAREZAS, SOBRES, abrirSobre, hayGratis, puedeAbrir } from './tienda.ts';
import { CRITERIOS, FRAGMENTOS, GRADO_MAX, PIEZAS, costeHabilidad, costeNivel, habilidadesDe, estadisticas, subirHabilidad, topeHabilidad, indicePieza, miembro, ordenar, poder, ponerPieza, recompensa, subirEstrella, subirNivel } from './progresion.ts';

// Aquí se prueban las pasivas y las especiales: con básicas que solo golpean, lo que se mide es suyo. Las básicas se prueban en habilidades.test.ts.
for (const h of Object.values(HEROES)) if (!h.cura) h.basica.plantilla = '{obj.dano:100} % de daño a un enemigo.';

// Generador con semilla (mulberry32): las pruebas dan siempre el mismo resultado.
export function azar(semilla: number) {
  return () => {
    let t = (semilla += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Los niveles de estas pruebas van en escalones, los diez niveles de antes: cada uno son tres de los de ahora.
// Con las habilidades al nivel 6, el que dice lo que hacen cuando están completas.
const SEIS = Array<number>(6).fill(6);
const eq = (ids: string, escalon = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel: nivelDeAntes(escalon), habilidades: SEIS }));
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
  // Leónidas no es de Mitología, pero Atenea también manda a los de Grecia.
  assert.equal(leonidas.velocidad, 110);
  assert.equal(Math.round(gengis.ataque), Math.round(310 * 1.16));
  assert.equal(Math.round(cesar.ataque), Math.round(220 * 1.16));
  assert.equal(hercules.ataque, 200);
});

test('la provocación obliga a atacar al que provoca y caduca', () => {
  const b = crearBatalla(eq('hercules isis'), eq('aquiles'), azar(3));
  const [hercules, isis, aquiles] = b.unidades;
  isis.barra = -1e6; // fuera de juego: solo se turnan Hércules y Aquiles
  while (empezarTurno(b), b.activa !== hercules) actuar(b, 0, isis);
  actuar(b, 1, aquiles);
  let turnosDeHercules = 0;
  for (empezarTurno(b); hercules.efectos.provocacion; empezarTurno(b)) {
    if (b.activa === hercules) turnosDeHercules++;
    else {
      assert.deepEqual(objetivos(b, aquiles), [hercules]);
      assert.throws(() => actuar(b, 0, isis), /Objetivo no válido/);
    }
    actuar(b, 0, b.activa === hercules ? aquiles : hercules);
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
  assert.deepEqual(golpes(actuar(b, 0, leonidas)), [[aquiles.n, leonidas.n], [leonidas.n, aquiles.n]]);
  hercules.efectos.provocacion = 2;
  b.activa = aquiles;
  assert.deepEqual(golpes(actuar(b, 0, leonidas)), [[aquiles.n, leonidas.n], [leonidas.n, hercules.n]]);
});

test('un aturdido pierde el turno y el veneno quita el 5 % de la vida', () => {
  const b = crearBatalla(eq('medusa'), eq('hercules'), azar(4));
  const [medusa, hercules] = b.unidades;
  hercules.barra = -1000; // Medusa actúa varias veces antes
  empezarTurno(b);
  actuar(b, 1, hercules);
  assert.equal(hercules.efectos.aturdimiento, 1);
  empezarTurno(b);
  actuar(b, 0, hercules);
  assert.equal(hercules.efectos.veneno, 2);
  hercules.barra = 1000;
  const ev = empezarTurno(b);
  assert.ok(ev.some((e) => e.tipo === 'veneno' && e.cantidad === 75));
  assert.ok(ev.some((e) => e.tipo === 'aturdido'));
  assert.equal(b.activa, medusa);
});

test('quien cae y revive cuenta como derrotado, y Juana, que no llega a caer, no', () => {
  const golpeMortal = (a: string, enemigos: string, habilidad: number) => {
    const b = crearBatalla(eq(a, 24).map((m) => ({ ...m, habilidades: Array<number>(6).fill(7) })), eq(enemigos, 24), () => 0.5);
    const [yo, victima] = [b.unidades[0], b.unidades.find((u) => u.bando === 1)!];
    Object.assign(victima, { vida: 1, proteccion: 0 });
    for (const u of b.unidades) { u.barra = 0; delete u.efectos.provocacion; }
    yo.recargas = yo.recargas.map(() => 0);
    b.activa = yo;
    const antes = { velocidad: yo.velocidad }, ev = actuar(b, habilidad, victima);
    assert.ok(victima.vida > 0, `${victima.heroe.id} sigue en pie`);
    return { b, yo, victima, antes, ev };
  };
  for (const [enemigos, cuenta] of [['hercules isis', true], ['inmortal aquiles', true], ['juana aquiles', false]] as const) {
    // «Si lo derrota»: Ragnar vuelve a actuar.
    assert.equal(golpeMortal('ragnar', enemigos, 1).yo.barra >= 100, cuenta, `Ragnar contra ${enemigos}`);
    // «Cuando cae un enemigo»: Gengis gana velocidad.
    const g = golpeMortal('gengis', enemigos, 0);
    assert.equal(g.yo.velocidad > g.antes.velocidad, cuenta, `Gengis contra ${enemigos}`);
    // «Cuando derrota a un enemigo en su turno»: el Barón Rojo gana Furia.
    assert.equal(!!golpeMortal('baronrojo', enemigos, 0).yo.efectos.furia, cuenta, `Barón Rojo contra ${enemigos}`);
    // En pantalla, quien revive se levanta nada más caer.
    const cae = g.ev.findIndex((e) => e.tipo === 'derrota');
    assert.equal(cae >= 0 && g.ev[cae + 1].tipo === 'revive', cuenta);
  }
  // También para los suyos: el Cid reparte su Victoria póstuma aunque Isis lo devuelva, y él, que estaba en el suelo, no la recibe.
  const { b, victima } = golpeMortal('hercules', 'cid isis', 0);
  assert.ok(b.unidades[2].barra > 0);
  assert.equal(victima.efectos.furia, undefined);
});

test('Isis devuelve a un aliado una sola vez y Juana resiste un golpe mortal', () => {
  const b = crearBatalla(eq('isis hercules'), eq('aquiles juana'), azar(5));
  const [isis, hercules, aquiles, juana] = b.unidades;
  hercules.vida = 1;
  juana.vida = 1;
  aquiles.barra = 99;
  empezarTurno(b);
  const ev = actuar(b, 0, hercules);
  assert.ok(ev.some((e) => e.tipo === 'revive'));
  assert.equal(hercules.vida, 375);
  assert.equal(isis.unaVez, false);
  isis.barra = 99;
  empezarTurno(b);
  assert.ok(actuar(b, 0, juana).some((e) => e.tipo === 'resiste'));
  // Y con Fe inquebrantable recupera el 12 % de su vida.
  assert.equal(juana.vida, 1 + Math.round(juana.vidaMax * 0.12));
});

test('la protección aparece en el nivel 3, recibe el daño antes que la vida y las curaciones no la reponen', () => {
  assert.deepEqual([1, 2, 3, 5].map((n) => crearBatalla(eq('hercules', n), eq('aquiles')).unidades[0].proteccionMax),
    [0, 0, Math.round(1500 * 1.16 * 0.15), Math.round(1500 * 1.32 * 0.45)]);
  const b = crearBatalla(eq('aquiles', 3), eq('hercules', 3), azar(4));
  const [aquiles, hercules] = b.unidades;
  hercules.proteccion = 10;
  b.activa = aquiles;
  const golpe = actuar(b, 0, hercules).find((e) => e.tipo === 'golpe')!;
  assert.equal(golpe.proteccion, 0);
  assert.equal(hercules.proteccion, 0);
  assert.equal(hercules.vida, hercules.vidaMax - (golpe.cantidad - 10));
  b.activa = hercules;
  assert.ok(actuar(b, 1, aquiles).some((e) => e.tipo === 'cura'));
  assert.equal(hercules.proteccion, 0);
  hercules.vida = hercules.vidaMax - 1;
  hercules.recargas[0] = 0;
  b.activa = hercules;
  actuar(b, 1, aquiles);
  assert.equal(hercules.vida, hercules.vidaMax);
  assert.equal(hercules.proteccion, 0);
});

test('la decisión automática usa la especial disponible contra el rival con menos vida', () => {
  const b = crearBatalla(eq('aquiles'), eq('hercules isis'), azar(6));
  b.unidades[0].barra = 99;
  b.unidades[2].vida = 10;
  empezarTurno(b);
  const d = decidir(b, b.activa!);
  assert.equal(d.habilidad, 1);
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
  const ev = actuar(b, 1, hercules).filter((e) => e.tipo === 'proteccion');
  assert.deepEqual(ev.map((e) => e.cantidad), [1, Math.round(aquiles.proteccionMax * 0.25)]);
  assert.equal(hefesto.proteccion, hefesto.proteccionMax);
  // Adriano: los suyos empiezan con un 8 % más, y su especial sube el máximo un 15 % cada vez (un 25 % a los del Imperio Romano, como él), pero nunca más allá del doble del que da el nivel.
  b = crearBatalla(eq('adriano', 3), eq('hercules', 3), azar(9));
  const adriano = b.unidades[0];
  for (let i = 1; i <= 8; i++) {
    adriano.recargas[0] = 0;
    b.activa = adriano;
    actuar(b, 1, b.unidades[1]);
    if (i === 1) assert.equal(adriano.proteccionMax, Math.round(Math.round(base('adriano') * 1.08) * 1.25));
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
  actuar(b, 1, legionario);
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
    return actuar(b, 0, defensor).find((e) => e.tipo === 'golpe')!.cantidad;
  };
  const casi = (real: number, esperado: number) => assert.ok(Math.abs(real - esperado) <= 1, `${real}, se esperaba ${esperado}`);
  casi(dano('mirmidon', 'hercules', 1, 0), dano('mirmidon', 'hercules', 0, 0) * 1.2);
  casi(dano('aquiles', 'adriano', 0, 1), dano('aquiles', 'adriano', 0, 0) * 0.8);
  const b = crearBatalla(eq('legionario', 3), eq('aquiles', 3), azar(12));
  const [legionario, aquiles] = b.unidades;
  legionario.proteccion = 0;
  b.activa = legionario;
  actuar(b, 1, aquiles);
  assert.equal(legionario.proteccion, Math.round(legionario.proteccionMax * 0.5));
  assert.equal(legionario.efectos.provocacion, 2);
});

test('campaña: se empieza con todos los héroes, y ganar da oro, fragmentos y piezas y desbloquea la siguiente', () => {
  const p = progresoNuevo();
  assert.deepEqual(Object.keys(p.niveles).sort(), Object.keys(HEROES).sort());
  assert.deepEqual(ganar(p, 0, 2, 0), { oro: 50, gemas: 55, experiencia: 10, fragmentos: ['leonidas', 'cleopatra', 'juana'], planos: [], grado: 1, cantidad: 2, premio: undefined, subidas: 1 });
  assert.equal(p.niveles.atenea, 1);
  assert.deepEqual([p.oro, p.gemas, p.fragmentos.leonidas, p.piezas.slice(0, 7)], [50, 55, 2, [2, 2, 2, 2, 2, 2, 0]]);
  assert.equal(p.ganadas, 1);
  ganar(p, 0, 0, 0);
  assert.equal(p.ganadas, 1);
  assert.equal(enemigosDe(CAMPANA[5]).length, 5);
  for (const b of CAMPANA) for (const id of [...b.enemigos, ...(b.premio ? [b.premio] : [])]) assert.ok(id in HEROES, id);
  // Entre todas las batallas salen las piezas de los diez grados, de menor a mayor, y cada tipo tiene nombre en todos.
  const grados = CAMPANA.map((b, i) => recompensa(b, i, CAMPANA.length).grado);
  assert.deepEqual([...new Set(grados)], Array.from({ length: GRADO_MAX }, (_, g) => g + 1));
  assert.deepEqual(grados, grados.toSorted((a, b) => a - b));
  assert.equal(new Set(PIEZAS.flatMap((x) => x.grados)).size, GRADO_MAX * PIEZAS.length);
});

test('progresión: nivel, estrellas y piezas se pagan con lo ganado y no se pasan del máximo', () => {
  const p = progresoNuevo();
  assert.equal(subirNivel(p, 'atenea'), false);
  // Una victoria paga justo un nivel a cinco héroes del nivel de la batalla.
  for (const b of CAMPANA) assert.equal(recompensa(b, 0, CAMPANA.length).oro, 5 * costeNivel(b.nivel));
  p.oro = 1e6;
  assert.equal(subirNivel(p, 'atenea'), false, 'ningún héroe pasa del nivel del jugador');
  p.jugador = NIVEL_MAX;
  while (subirNivel(p, 'cesar'));
  assert.equal(p.niveles.cesar, NIVEL_MAX);
  // El nivel 28 es el 10 de antes: las cuentas de abajo son las de entonces.
  p.jugador = 28;
  p.oro = 1e6;
  while (subirNivel(p, 'atenea'));
  assert.equal(p.niveles.atenea, 28);
  assert.equal(1e6 - p.oro, 10 * (27 * 28) / 2);

  p.fragmentos.atenea = FRAGMENTOS[0] - 1;
  assert.equal(subirEstrella(p, 'atenea'), false);
  p.fragmentos.atenea = 1000;
  while (subirEstrella(p, 'atenea'));
  assert.equal(p.estrellas.atenea, 7);
  assert.equal(p.fragmentos.atenea, 1000 - 120);

  assert.equal(ponerPieza(p, 'atenea', 0), false);
  p.piezas.fill(1);
  assert.equal(ponerPieza(p, 'atenea', 0), true);
  assert.equal(ponerPieza(p, 'atenea', 0), false, 'el hueco ya está lleno');
  const antes = estadisticas(HEROES.atenea, miembro(p, 'atenea'));
  for (let t = 1; t < 6; t++) assert.equal(ponerPieza(p, 'atenea', t), true);
  // El sexto hueco sube el grado sin cambiar lo que ya daban las piezas puestas.
  assert.deepEqual([p.grados.atenea, p.puestas.atenea, p.piezas.slice(0, 7)], [2, [], [0, 0, 0, 0, 0, 0, 1]]);
  assert.equal(ponerPieza(p, 'atenea', 0), false, 'en el grado 2 cada hueco pide 2 piezas');
  // Las piezas de otro grado no valen: cada hueco pide la del suyo.
  p.piezas.fill(1000, 0, 6);
  assert.equal(ponerPieza(p, 'atenea', 0), false);
  p.piezas.fill(1000);
  for (let n = 0; n < 48; n++) ponerPieza(p, 'atenea', n % 6);
  assert.deepEqual([p.grados.atenea, p.puestas.atenea], [GRADO_MAX, []]);
  assert.deepEqual([2, 9, 10].map((g) => p.piezas[indicePieza(g, 0)]), [998, 991, 1000]);

  const base = estadisticas(HEROES.atenea, { nivel: 28 }), tope = estadisticas(HEROES.atenea, miembro(p, 'atenea'));
  assert.ok(antes.ataque > base.ataque && antes.vida === Math.round(base.vida * 1.48));
  assert.equal(tope.vida, Math.round(1000 * 1.72 * 1.48 * 1.72));
  assert.equal(tope.proteccion, Math.round(tope.vida * 1.2));
  assert.ok(Math.abs(tope.ataque / base.ataque - 1.48 * 1.54) < 1e-9);
  assert.deepEqual([tope.defensa, tope.velocidad], [40 + 54, 125 + 18]);
  // La batalla usa esas mismas cifras, y un enemigo de nivel alto llega con estrellas y grado.
  const [u, e] = crearBatalla([miembro(p, 'hercules'), miembro(p, 'atenea')], enemigosDe(CAMPANA[8]), azar(3)).unidades.filter((x) => x.heroe.id === 'atenea');
  assert.deepEqual([u.vidaMax, u.proteccionMax, u.defensa], [tope.vida, tope.proteccion, 94]);
  // Las habilidades no tocan las estadísticas.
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
  ganar(p, 0, 0, 0);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  p.estrellas.leonidas = 2;
  p.puestas.atenea = [0, 1];
  p.favoritos = ['isis'];
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, favoritos: undefined }))?.favoritos, []);
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, equipos: undefined }))?.equipos, [p.equipo]);
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, equipos: [] }))?.equipos, []);
  const malos = [null, '', '{', '[]', '{"version":2}', '{"version":3}', '{"version":4}',
    JSON.stringify({ ...p, gemas: -1 }),
    JSON.stringify({ ...p, favoritos: ['nadie'] }),
    JSON.stringify({ ...p, equipos: [['atenea', 'aquiles']] }),
    JSON.stringify({ ...p, equipos: Array(11).fill(p.equipo) }),
    JSON.stringify({ ...p, favoritos: ['isis', 'isis'] }),
    JSON.stringify({ ...p, energia: 1.5 }),
    JSON.stringify({ ...p, energiaEn: 'ayer' }),
    JSON.stringify({ ...p, sobreGratis: null }),
    JSON.stringify({ ...p, oro: -1 }),
    JSON.stringify({ ...p, piezas: [1, 2] }),
    JSON.stringify({ ...p, puestas: { atenea: [0, 1, 2, 3, 4, 5] } }),
    JSON.stringify({ ...p, estrellas: { atenea: 8 } }),
    JSON.stringify({ ...p, grados: { constructor: 1 } }),
    JSON.stringify({ ...p, puestas: { atenea: [0, 0] } }),
    JSON.stringify({ ...p, fragmentos: { atenea: 1.5 } }),
    JSON.stringify({ ...p, niveles: { ...p.niveles, atenea: 99 } }),
    JSON.stringify({ ...p, niveles: { ...p.niveles, hades: 1 } }),
    JSON.stringify({ ...p, equipo: ['atenea', 'atenea', 'isis', 'medusa', 'aquiles'] }),
    JSON.stringify({ ...p, equipo: ['hades', 'aquiles', 'isis', 'medusa', 'hercules'] }),
    JSON.stringify({ ...p, ganadas: CAMPANA.length + 1 }),
    JSON.stringify({ ...p, estrellasBatalla: [4] }),
    JSON.stringify({ ...p, estrellasBatalla: 'x' })];
  for (const m of malos) assert.equal(leerProgreso(m), null, String(m));
});

test('etiquetas: cada héroe tiene las suyas y las habilidades distinguen a los aliados que las comparten', () => {
  for (const h of Object.values(HEROES)) assert.ok(h.etiquetas.length, h.id);
  assert.deepEqual(HEROES.leonidas.etiquetas, ['Antigüedad', 'Grecia']);
  assert.deepEqual(HEROES.juana.etiquetas, ['Edad Media', 'Francia']);

  // Isis cura más a Egipto; Leónidas da Égida solo a los demás de Grecia.
  let b = crearBatalla(eq('isis cleopatra leonidas aquiles'), eq('hercules'), azar(20));
  const [isis, cleopatra, leonidas, aquiles] = b.unidades;
  for (const u of [isis, cleopatra, leonidas]) u.vida = 1;
  b.activa = isis;
  actuar(b, 1, isis);
  assert.equal(cleopatra.vida, 1 + Math.round(950 * 0.25));
  assert.equal(leonidas.vida, 1 + Math.round(1500 * 0.15));
  b.activa = leonidas;
  actuar(b, 1, leonidas);
  assert.equal(aquiles.efectos.egida, 1);
  assert.equal(cleopatra.efectos.egida, undefined);

  // Imperio Romano: Testudo devuelve protección a Adriano y no a Gengis. Edad Media: Estandarte cura también a Gengis.
  b = crearBatalla(eq('legionario adriano gengis juana', 5), eq('hercules', 5), azar(21));
  const [legionario, adriano, gengis, juana] = b.unidades;
  for (const u of [legionario, adriano, gengis]) u.proteccion = 0;
  b.activa = legionario;
  actuar(b, 1, legionario);
  assert.equal(adriano.proteccion, Math.round(adriano.proteccionMax * 0.2));
  assert.equal(gengis.proteccion, 0);
  legionario.vida = gengis.vida = 1;
  b.activa = juana;
  actuar(b, 2, juana);
  assert.ok(legionario.vida > 1 && gengis.vida > 1);
  assert.equal(adriano.vida, adriano.vidaMax);

  // Horda de Oro: cada enemigo derrotado da 10 de velocidad a Gengis, 5 al Jinete y nada a los demás.
  b = crearBatalla(eq('gengis jinete juana'), eq('isis'), azar(24));
  b.unidades[3].vida = 1;
  b.unidades[3].unaVez = false;
  b.activa = b.unidades[0];
  actuar(b, 0, b.unidades[3]);
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => u.velocidad), [140, 133, 110]);

  // Grecia: la Égida de Atenea devuelve además protección a los suyos.
  b = crearBatalla(eq('atenea aquiles juana', 5), eq('hercules', 5), azar(23));
  for (const u of b.unidades) u.proteccion = 0;
  b.activa = b.unidades[0];
  actuar(b, 2, b.unidades[0]);
  assert.equal(b.unidades[1].proteccion, Math.round(b.unidades[1].proteccionMax * 0.15));
  assert.equal(b.unidades[2].proteccion, 0);
});

test('nivel 10: la protección sigue creciendo y un progreso guardado antiguo sigue valiendo y recibe los héroes que le faltan', () => {
  const [u] = crearBatalla(eq('hercules', 10), eq('aquiles', 10), azar(22)).unidades;
  assert.equal(u.vidaMax, Math.round(1500 * 1.72));
  assert.equal(u.proteccionMax, Math.round(u.vidaMax * 1.2));
  const viejo = { version: 1, niveles: { atenea: 5, aquiles: 5, hercules: 5, medusa: 5, isis: 5, mirmidon: 5 }, ganadas: 9, equipo: ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'] };
  const p = leerProgreso(JSON.stringify(viejo))!;
  assert.deepEqual(p, { ...progresoNuevo(), ...viejo, version: 5, estrellasBatalla: CAMPANA.map((_, i) => (i < 9 ? 1 : 0)), jugador: 13, niveles: { ...progresoNuevo().niveles, ...Object.fromEntries(Object.keys(viejo.niveles).map((id) => [id, 13])) } });
  assert.equal(p.niveles.cesar, 1);
  assert.equal(ganar(p, 8, 0, 0)!.oro, 1250);
  assert.equal(p.niveles.atenea, 13);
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
  // Un 20 % de Hefesto y un 8 % de él mismo.
  assert.equal(adriano.proteccion, Math.round(Math.round(adriano.proteccionBase * 1.2) * 1.08));
});

test('Egipto y Edad Media: los ocho personajes nuevos hacen lo que dice su texto', () => {
  // Líderes de etiqueta: Ramsés acelera a Egipto y Arturo endurece a la Edad Media, sin tocar al resto.
  let b = crearBatalla(eq('ramses momia aquiles'), eq('arturo cid hercules'), azar(30));
  assert.deepEqual(b.unidades.map((u) => u.velocidad), [132, 105, 120, 115, 100, 100]);
  assert.deepEqual(b.unidades.slice(3).map((u) => u.defensa), [45, 80, 70]);

  // La Momia envenena a quien la golpea, y Anubis aturde al envenenado y le abre Brecha.
  b = crearBatalla(eq('momia anubis'), eq('hercules aquiles'), azar(31));
  const [momia, anubis, hercules, aquiles] = b.unidades;
  b.activa = hercules;
  actuar(b, 0, momia);
  assert.equal(hercules.efectos.veneno, 2); // puesto con 3: ya ha gastado el turno del golpe
  b.activa = anubis;
  actuar(b, 1, aquiles);
  assert.ok(aquiles.efectos.condena && !aquiles.efectos.aturdimiento);
  anubis.recargas[0] = 0;
  b.activa = anubis;
  actuar(b, 1, hercules);
  assert.ok(hercules.efectos.condena && hercules.efectos.aturdimiento);

  // Guía de almas: al caer un enemigo, Anubis cura a los de Egipto y no a los demás.
  b = crearBatalla(eq('anubis cleopatra aquiles'), eq('medusa hercules'), azar(32));
  for (const u of b.unidades.slice(0, 4)) u.vida = 1;
  b.activa = b.unidades[2];
  actuar(b, 0, b.unidades[3]);
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => u.vida), [144, 144, 1]);

  // Carga de Qadesh y Lluvia de flechas alcanzan a todos; el Arquero pega más al que tiene Brecha.
  b = crearBatalla(eq('ramses arquero'), eq('hercules leonidas legionario'), azar(33));
  b.activa = b.unidades[0];
  let ev = actuar(b, 1, b.unidades[2]);
  assert.deepEqual(ev.filter((e) => e.tipo === 'golpe').map((e) => e.tipo === 'golpe' && e.a), [2, 3, 4]);
  const dano = (semilla: number, brecha: boolean) => {
    const x = crearBatalla(eq('arquero'), eq('hercules'), azar(semilla));
    if (brecha) x.unidades[1].efectos.brecha = 2;
    x.activa = x.unidades[0];
    const g = actuar(x, 1, x.unidades[1]).find((e) => e.tipo === 'golpe');
    return g?.tipo === 'golpe' ? g.cantidad : 0;
  };
  // Brecha deja la defensa de 70 en 35, y Punto débil añade un 25 %.
  assert.ok(Math.abs(dano(34, true) / dano(34, false) - 1.25 * 170 / 135) < 0.02);

  // El Cid golpea y provoca; al caer adelanta a los suyos y da Égida a la Edad Media.
  b = crearBatalla(eq('cid juana aquiles'), eq('hercules'), azar(35));
  const [cid, juana, aq] = b.unidades;
  b.activa = cid;
  actuar(b, 1, b.unidades[3]);
  assert.equal(cid.efectos.provocacion, 2);
  cid.vida = 1;
  juana.barra = aq.barra = 0;
  b.activa = b.unidades[3];
  actuar(b, 0, cid);
  assert.deepEqual([juana.barra, aq.barra, juana.efectos.egida, aq.efectos.egida], [20, 20, 2, undefined]);

  // Templario: 8 % más de daño por compañero de la Edad Media, y Bendición si tiene alguno. Arturo reparte Égida con Excalibur.
  b = crearBatalla(eq('templario gengis arturo aquiles'), eq('hercules'), azar(36));
  b.activa = b.unidades[0];
  actuar(b, 1, b.unidades[4]);
  assert.equal(b.unidades[0].efectos.bendicion, 2);
  b.activa = b.unidades[2];
  actuar(b, 1, b.unidades[4]);
  assert.deepEqual(b.unidades.slice(0, 4).map((u) => u.efectos.egida), [1, 1, 1, undefined]);
  const fijo = () => 0.5; // sin azar: los dos golpes solo difieren en los compañeros
  const solo = crearBatalla(eq('templario'), eq('hercules'), fijo), conDos = crearBatalla(eq('templario gengis juana'), eq('hercules'), fijo);
  for (const x of [solo, conDos]) x.activa = x.unidades[0];
  const golpe = (x: typeof solo) => { const g = actuar(x, 0, x.unidades.at(-1)!)[0]; return g.tipo === 'golpe' ? g.cantidad : 0; };
  assert.ok(Math.abs(golpe(conDos) / golpe(solo) - 1.16) < 0.02);
  assert.equal(solo.unidades[0].efectos.egida, undefined);

  // Jinete mongol: su básico le adelanta la barra y su especial retrasa la del enemigo.
  b = crearBatalla(eq('jinete'), eq('hercules'), azar(38));
  b.activa = b.unidades[0];
  b.unidades[0].barra = 0;
  actuar(b, 0, b.unidades[1]);
  assert.equal(b.unidades[0].barra, 15);
  b.unidades[1].barra = 50;
  b.activa = b.unidades[0];
  actuar(b, 1, b.unidades[1]);
  assert.equal(b.unidades[1].barra, 20);
});

test('varias habilidades: cada especial tiene su recarga y la decisión automática usa la última disponible', () => {
  for (const h of Object.values(HEROES)) assert.ok(h.especiales.length && h.talentos.length, h.id);
  const b = crearBatalla(eq('thor'), eq('hercules medusa'), azar(40));
  const [thor, hercules, medusa] = b.unidades;
  b.activa = thor;
  assert.equal(decidir(b, thor).habilidad, 2);
  const ev = actuar(b, 2, hercules);
  assert.deepEqual(ev.filter((e) => e.tipo === 'golpe').map((e) => e.tipo === 'golpe' && e.a), [1, 2]);
  assert.ok(hercules.efectos.lentitud && medusa.efectos.lentitud);
  assert.deepEqual(thor.recargas, [0, 5]);
  b.activa = thor;
  assert.equal(decidir(b, thor).habilidad, 1);
  assert.throws(() => actuar(b, 2, hercules), /recarga/);
  assert.throws(() => actuar(b, 3, hercules), /desconocida/);
  actuar(b, 1, hercules);
  assert.deepEqual(thor.recargas, [3, 4]);
  b.activa = thor;
  assert.equal(decidir(b, thor).habilidad, 0);
});

test('Furia, Marca y Sigilo cambian el daño y a quién se puede atacar', () => {
  const fijo = () => 0.5;
  const dano = (prepara: (de: Unidad, a: Unidad) => void) => {
    const x = crearBatalla(eq('aquiles'), eq('hercules'), fijo);
    prepara(x.unidades[0], x.unidades[1]);
    x.activa = x.unidades[0];
    const g = actuar(x, 0, x.unidades[1])[0];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  const base = dano(() => {});
  assert.ok(Math.abs(dano((de) => { de.efectos.furia = 2; }) / base - 1.3) < 0.02);
  assert.ok(Math.abs(dano((_, a) => { a.efectos.marca = 2; }) / base - 1.25) < 0.02);

  // Loki empieza en Sigilo: no se le puede elegir mientras Thor esté a la vista, pero sí cuando se queda solo o alguien provoca.
  const b = crearBatalla(eq('loki thor'), eq('aquiles'), azar(41));
  const [loki, thor, aquiles] = b.unidades;
  assert.deepEqual(objetivos(b, aquiles), [thor]);
  b.activa = aquiles;
  assert.throws(() => actuar(b, 0, loki), /Objetivo no válido/);
  thor.vida = 0;
  assert.deepEqual(objetivos(b, aquiles), [loki]);

  // Engaño copia los efectos positivos del enemigo y Amanecer los negativos de los aliados.
  aquiles.efectos = { egida: 2, furia: 2, veneno: 2 };
  b.activa = loki;
  actuar(b, 1, aquiles);
  assert.deepEqual(aquiles.efectos, { egida: 2, furia: 2, veneno: 2 });
  assert.deepEqual(loki.efectos, { egida: 2, furia: 2, sigilo: 2 });
  const c = crearBatalla(eq('amaterasu tomoe'), eq('hercules'), azar(42));
  c.unidades[1].efectos = { marca: 2, veneno: 2, furia: 2 };
  c.unidades[1].vida = 1;
  c.activa = c.unidades[0];
  actuar(c, 1, c.unidades[2]);
  assert.deepEqual(c.unidades[1].efectos, { furia: 2 });
  assert.equal(c.unidades[1].vida, 1 + Math.round(900 * 0.12));
  assert.equal(c.unidades[1].critico, 0.18);
});

test('Nórdicos y Japón: los personajes nuevos hacen lo que dice su texto', () => {
  // Odín manda: más ataque para los Nórdicos y él empieza con media barra. La Escudera marca a quien la golpea y Thor aturde al marcado.
  let b = crearBatalla(eq('odin thor escudera aquiles'), eq('hercules'), () => 0);
  const [odin, thor, escudera, aquiles, hercules] = b.unidades;
  assert.deepEqual([odin, thor, aquiles].map((u) => Math.round(u.ataque)), [Math.round(215 * 1.12), Math.round(290 * 1.12), 330]);
  assert.deepEqual([odin.barra, thor.barra], [50, 0]);
  b.activa = hercules;
  actuar(b, 0, escudera);
  assert.equal(hercules.efectos.marca, 1);
  b.activa = thor;
  actuar(b, 1, hercules);
  assert.equal(hercules.efectos.aturdimiento, 1);
  // Llamada del Valhalla: Furia a todos y barra solo a los Nórdicos.
  thor.barra = aquiles.barra = 0;
  b.activa = odin;
  actuar(b, 2, hercules);
  assert.deepEqual([thor.efectos.furia, aquiles.efectos.furia, thor.barra, aquiles.barra], [2, 2, 15, 0]);

  // Ragnar vuelve a actuar si su Incursión derrota al enemigo, y su Foso envenena a todos.
  b = crearBatalla(eq('ragnar valquiria escudera'), eq('hercules medusa'), azar(43));
  const ragnar = b.unidades[0];
  b.unidades[4].vida = 1;
  b.activa = ragnar;
  actuar(b, 1, b.unidades[4]);
  assert.equal(ragnar.barra, 100);
  assert.equal(empezarTurno(b).find((e) => e.tipo === 'turno')?.u, 0);
  actuar(b, 2, b.unidades[3]);
  assert.equal(b.unidades[3].efectos.veneno, 2);
  // Camino al Valhalla: al caer un Nórdico con la Valquiria en pie, los demás ganan Furia.
  b.unidades[2].vida = 1;
  b.activa = b.unidades[3];
  actuar(b, 0, b.unidades[2]);
  assert.deepEqual([ragnar.efectos.furia, b.unidades[1].efectos.furia], [2, 2]);

  // Musashi golpea dos veces con el básico y adelanta su recarga; Corte del vacío pega más a quien está por debajo de la mitad.
  b = crearBatalla(eq('musashi'), eq('hercules'), azar(44));
  const [musashi, her] = b.unidades;
  musashi.recargas[0] = 3;
  b.activa = musashi;
  assert.equal(actuar(b, 0, her).filter((e) => e.tipo === 'golpe').length, 2);
  assert.equal(musashi.recargas[0], 1);
  const corte = (vida: number) => {
    const x = crearBatalla(eq('musashi'), eq('hercules'), () => 0.5);
    x.unidades[1].vida = vida;
    x.activa = x.unidades[0];
    const g = actuar(x, 1, x.unidades[1])[1];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  assert.ok(Math.abs(corte(700) / corte(1500) - 2.5 / 1.7) < 0.02);

  // Tomoe golpea dos veces y marca con su flecha; el Ninja pega más al marcado y se esconde.
  b = crearBatalla(eq('tomoe ninja'), eq('hercules'), () => 0.5);
  const [tomoe, ninja, h3] = b.unidades;
  b.activa = tomoe;
  assert.equal(actuar(b, 1, h3).filter((e) => e.tipo === 'golpe').length, 2);
  b.activa = tomoe;
  actuar(b, 2, h3);
  assert.equal(h3.efectos.marca, 2);
  b.activa = ninja;
  const g = actuar(b, 1, h3)[1];
  assert.equal(g.tipo === 'golpe' && g.cantidad, Math.round(235 * 0.38 * 100 / 170 * 1.25 * 1.35));
  assert.ok(ninja.efectos.sigilo && h3.efectos.veneno);

  // El Samurái solo devuelve golpes mientras provoca.
  b = crearBatalla(eq('samurai'), eq('hercules'), () => 0);
  b.activa = b.unidades[1];
  assert.equal(actuar(b, 0, b.unidades[0]).filter((e) => e.tipo === 'golpe').length, 1);
  b.activa = b.unidades[0];
  actuar(b, 1, b.unidades[1]);
  assert.ok(b.unidades[0].efectos.provocacion && b.unidades[0].efectos.furia);
  b.activa = b.unidades[1];
  assert.equal(actuar(b, 0, b.unidades[0]).filter((e) => e.tipo === 'golpe').length, 2);

  // Todos los personajes salen como enemigos en alguna batalla de la campaña.
  const enCampana = new Set(CAMPANA.flatMap((x) => x.enemigos));
  assert.deepEqual(Object.keys(HEROES).filter((id) => !enCampana.has(id)), []);
});

test('España: los once personajes hacen lo que dice su texto', () => {
  assert.deepEqual(HEROES.cid.etiquetas, ['Edad Media', 'España']);
  assert.deepEqual(HEROES.trajano.etiquetas, ['Antigüedad', 'Imperio Romano', 'España']);

  // Líderes: Isabel da ataque y velocidad a España; Trajano, vida a España y al Imperio Romano.
  let b = crearBatalla(eq('isabel cid aquiles'), eq('trajano legionario viriato hercules'), azar(50));
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => [Math.round(u.ataque), u.velocidad]), [[Math.round(215 * 1.1), 127], [220, 105], [330, 120]]);
  assert.deepEqual(b.unidades.slice(3).map((u) => u.vidaMax), [1208, 1725, 1035, 1500]);

  // Tanto monta: el aliado con más ataque gana Furia y actúa enseguida. Santa Hermandad marca a todos.
  const [isabel, cid, aquiles] = b.unidades;
  b.activa = isabel;
  actuar(b, 1, b.unidades[3]);
  assert.deepEqual([aquiles.barra, aquiles.efectos.furia, cid.efectos.furia], [100, 2, undefined]);
  b.activa = isabel;
  actuar(b, 2, b.unidades[3]);
  assert.ok(b.unidades.slice(3).every((u) => u.efectos.marca === 2));

  // Ceriñola aturde al marcado, pero a Don Quijote no se le puede aturdir.
  b = crearBatalla(eq('capitan pelayo'), eq('quijote hercules'), azar(51));
  const [capitan, , quijote, hercules] = b.unidades;
  quijote.efectos.marca = hercules.efectos.marca = 2;
  b.activa = capitan;
  actuar(b, 1, hercules);
  assert.equal(hercules.efectos.aturdimiento, 1);
  capitan.recargas[0] = 0;
  b.activa = capitan;
  actuar(b, 1, quijote);
  assert.equal(quijote.efectos.aturdimiento, undefined);
  // Las cuentas: un turno menos de recarga para los demás, dos para España.
  const c = crearBatalla(eq('capitan pelayo aquiles'), eq('hercules'), azar(52));
  c.unidades[1].recargas[0] = c.unidades[2].recargas[0] = 3;
  c.activa = c.unidades[0];
  actuar(c, 2, c.unidades[3]);
  assert.deepEqual([c.unidades[1].recargas[0], c.unidades[2].recargas[0]], [1, 2]);

  // Sancho Panza cura a Don Quijote una sola vez al bajar de la mitad; contra quien provoca, su carga pega más.
  quijote.vida = 560;
  b.activa = capitan;
  assert.equal(actuar(b, 0, quijote).filter((e) => e.tipo === 'cura').length, 1);
  quijote.vida = 560;
  b.activa = capitan;
  assert.equal(actuar(b, 0, quijote).filter((e) => e.tipo === 'cura').length, 0);
  const carga = (provoca: boolean) => {
    const x = crearBatalla(eq('quijote'), eq('hercules'), () => 0.5);
    if (provoca) x.unidades[1].efectos.provocacion = 2;
    x.activa = x.unidades[0];
    const g = actuar(x, 1, x.unidades[1])[1];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  assert.ok(Math.abs(carga(true) / carga(false) - 1.3) < 0.01);

  // Covadonga provoca y aturde al más rápido; Reconquista adelanta a España cuando cae un enemigo.
  b = crearBatalla(eq('pelayo viriato aquiles'), eq('hercules gengis'), azar(53));
  b.activa = b.unidades[0];
  actuar(b, 1, b.unidades[3]);
  assert.ok(b.unidades[0].efectos.provocacion && b.unidades[4].efectos.aturdimiento && !b.unidades[3].efectos.aturdimiento);
  // Emboscada esconde a Viriato, que pega más a quien está más entero que él.
  b.unidades[4].vida = 1;
  for (const u of b.unidades.slice(0, 3)) u.barra = 0;
  b.activa = b.unidades[1];
  actuar(b, 1, b.unidades[4]);
  assert.equal(b.unidades[1].efectos.sigilo, 2);
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => u.barra), [10, 10, 0]);
  const emboscada = (vida: number) => {
    const x = crearBatalla(eq('viriato'), eq('hercules'), () => 0.5);
    x.unidades[0].vida = vida;
    x.activa = x.unidades[0];
    const g = actuar(x, 0, x.unidades[1])[0];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  assert.ok(Math.abs(emboscada(100) / emboscada(900) - 1.25) < 0.01);

  // La Dama cura en su turno al español más herido y su Ofrenda le limpia; a quien no es de España no le limpia.
  b = crearBatalla(eq('dama cid aquiles'), eq('hercules'), azar(54));
  const [dama, elCid, aq] = b.unidades;
  elCid.vida = 100;
  dama.barra = 99;
  assert.ok(empezarTurno(b).some((e) => e.tipo === 'cura' && e.a === 1));
  elCid.efectos.veneno = 2;
  actuar(b, 1, b.unidades[3]);
  assert.equal(elCid.efectos.veneno, undefined);
  elCid.vida = elCid.vidaMax;
  aq.vida = 1;
  aq.efectos.veneno = 2;
  dama.recargas[0] = 0;
  b.activa = dama;
  actuar(b, 1, b.unidades[3]);
  assert.equal(aq.efectos.veneno, 2);

  // El Almogávar abre Brecha con el básico; el Piquero de Tercio y Blas de Lezo reciben menos daño provocando o malheridos.
  b = crearBatalla(eq('almogavar agustina'), eq('hercules'), azar(55));
  b.activa = b.unidades[0];
  actuar(b, 0, b.unidades[2]);
  assert.equal(b.unidades[2].efectos.brecha, 1);
  // Agustina gana Furia cuando cae un aliado y su cañonazo aturde al que deja malherido.
  b.unidades[0].vida = 1;
  b.activa = b.unidades[2];
  actuar(b, 0, b.unidades[0]);
  assert.equal(b.unidades[1].efectos.furia, 2);
  b.unidades[2].vida = 800;
  b.activa = b.unidades[1];
  actuar(b, 1, b.unidades[2]);
  assert.equal(b.unidades[2].efectos.aturdimiento, 1);
  const recibe = (id: string, prepara: (u: Unidad) => void) => {
    const x = crearBatalla(eq('aquiles'), eq(id), () => 0.5);
    prepara(x.unidades[1]);
    x.activa = x.unidades[0];
    const g = actuar(x, 0, x.unidades[1])[0];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  assert.ok(Math.abs(recibe('tercio', (u) => { u.efectos.provocacion = 2; }) / recibe('tercio', () => {}) - 0.8) < 0.01);
  assert.ok(Math.abs(recibe('lezo', (u) => { u.vida = 400; }) / recibe('lezo', () => {}) - 0.7) < 0.01);
  // Andanada golpea a todos y los retrasa; Cuadro de picas hace sangrar a todos.
  b = crearBatalla(eq('lezo tercio agustina cid'), eq('hercules medusa'), azar(56));
  b.unidades[4].barra = b.unidades[5].barra = 50;
  b.activa = b.unidades[0];
  actuar(b, 1, b.unidades[4]);
  assert.deepEqual([b.unidades[4].barra, b.unidades[5].barra], [35, 35]);
  b.activa = b.unidades[1];
  actuar(b, 1, b.unidades[4]);
  assert.deepEqual(b.unidades.slice(4).map((u) => u.efectos.sangrado), [1, 1]);
});

test('rebalanceo de los originales: las habilidades nuevas hacen lo que dice su texto', () => {
  // Las nuevas de Atenea y Juana van delante para que el automático las use después, pero conservan su id y su icono.
  assert.deepEqual(['atenea', 'juana', 'cesar'].flatMap((id) => HEROES[id].especiales.map((e) => e.id)), ['atenea1', 'atenea', 'juana1', 'juana', 'cesar', 'cesar1']);

  // Limes: con Adriano todos empiezan con Égida. Lanza de Palas marca y Martillo y yunque abre Brecha.
  let b = crearBatalla(eq('atenea hefesto adriano'), eq('hercules momia'), azar(40));
  const [atenea, hefesto, , hercules, momia] = b.unidades;
  assert.deepEqual(b.unidades.map((u) => u.efectos.egida), [2, 2, 2, undefined, undefined]);
  b.activa = atenea;
  actuar(b, 1, hercules);
  assert.equal(hercules.efectos.marca, 1);
  b.activa = hefesto;
  actuar(b, 2, hercules);
  assert.equal(hercules.efectos.brecha, 2);

  // Divide et impera: Brecha al objetivo y fuera los efectos positivos de todos los enemigos.
  b = crearBatalla(eq('cesar'), eq('hercules momia'), azar(41));
  for (const u of b.unidades.slice(1)) { u.efectos.provocacion = 2; u.efectos.egida = 2; }
  b.activa = b.unidades[0];
  actuar(b, 2, b.unidades[1]);
  assert.deepEqual(b.unidades.slice(1).map((u) => u.efectos), [{ brecha: 2 }, {}]);

  // Voces del cielo cura y da Égida; Nudo de Isis limpia y devuelve protección.
  b = crearBatalla(eq('juana isis aquiles', 5), eq('hercules', 5), azar(42));
  const [juana, isis, aquiles] = b.unidades;
  aquiles.vida = 1;
  aquiles.proteccion = 0;
  aquiles.efectos.veneno = aquiles.efectos.marca = 2;
  b.activa = juana;
  actuar(b, 1, juana);
  assert.deepEqual([aquiles.vida, aquiles.proteccion, aquiles.efectos.egida], [1 + Math.round((aquiles.vidaMax + aquiles.proteccionMax) * 0.1), Math.round(aquiles.proteccionMax * 0.1), 1]);
  b.activa = isis;
  actuar(b, 2, isis);
  assert.deepEqual([aquiles.proteccion, aquiles.efectos.veneno, aquiles.efectos.marca], [Math.round(aquiles.proteccionMax * 0.1) + Math.round(aquiles.proteccionMax * 0.15), undefined, undefined]);

  // Con el azar fijo todo golpe es crítico: el talón de Aquiles le cuesta un 25 % frente a Loki, que tiene su misma defensa.
  const golpe = (de: string, a: string, vida = 1) => {
    const x = crearBatalla(eq(de), eq(a), () => 0);
    x.unidades[1].vida = Math.round(x.unidades[1].vidaMax * vida);
    x.activa = x.unidades[0];
    const g = actuar(x, 0, x.unidades[1])[0];
    return g.tipo === 'golpe' ? g.cantidad : 0;
  };
  assert.ok(Math.abs(golpe('hercules', 'aquiles') / golpe('hercules', 'loki') - 1.25) < 0.02);
  // Chacal: Anubis pega un 30 % más al que está por debajo de la mitad de la vida.
  assert.ok(Math.abs(golpe('anubis', 'hercules', 0.4) / golpe('anubis', 'hercules') - 1.3) < 0.02);
});

test('la afinidad con el líder dice quién recibe su habilidad, y todo héroe tiene descripción', () => {
  assert.equal(afinidad(HEROES.isabel, HEROES.cid), 'toda');
  assert.equal(afinidad(HEROES.isabel, HEROES.atenea), 'ninguna');
  assert.equal(afinidad(HEROES.trajano, HEROES.legionario), 'toda', 'a Trajano le vale España o el Imperio Romano');
  assert.equal(afinidad(HEROES.aquiles, HEROES.atenea), 'ninguna', 'sin habilidad de líder no hay afinidad');
  for (const h of Object.values(HEROES)) {
    assert.ok(h.descripcion, `${h.id} no tiene descripción`);
    // Un líder sin condiciones no mejoraría a nadie, ni a sí mismo.
    if (h.talentos.some((t) => t.lider)) assert.notEqual(afinidad(h, h), 'ninguna', `${h.id} no dice a quién mejora`);
  }
});

test('una partida guardada con el antiguo grado máximo sigue valiendo y puede seguir subiendo', () => {
  const p = progresoNuevo();
  p.grados.atenea = 6;
  const leida = leerProgreso(JSON.stringify(p))!;
  assert.equal(leida.grados.atenea, 6);
  leida.piezas.fill(6);
  assert.equal(ponerPieza(leida, 'atenea', 0), true);
});

test('piezas por grado: un guardado de la versión 2 conserva sus piezas como grado I, y en el grado X los huecos se llenan sin pasar al XI', () => {
  const p = progresoNuevo();
  const leida = leerProgreso(JSON.stringify({ ...p, version: 2, piezas: [1, 2, 3, 4, 5, 6] }))!;
  assert.deepEqual([leida.version, leida.piezas.length, leida.piezas.slice(0, 7)], [5, 60, [1, 2, 3, 4, 5, 6, 0]]);
  p.grados.atenea = GRADO_MAX;
  p.piezas.fill(GRADO_MAX);
  const antes = estadisticas(HEROES.atenea, miembro(p, 'atenea'));
  for (let t = 0; t < 6; t++) assert.equal(ponerPieza(p, 'atenea', t), true);
  assert.equal(ponerPieza(p, 'atenea', 0), false);
  assert.deepEqual([p.grados.atenea, p.puestas.atenea.length], [GRADO_MAX, 6]);
  assert.ok(estadisticas(HEROES.atenea, miembro(p, 'atenea')).vida > antes.vida);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
});

test('estrellas de batalla: salen de las bajas, se guarda la mejor y solo con tres se puede simular', () => {
  assert.deepEqual([0, 1, 2, 5].map(estrellasPorBajas), [3, 2, 1, 1]);
  const p = progresoNuevo();
  assert.equal(simular(p, 0, 0), null);
  ganar(p, 0, 1, 0);
  assert.equal(p.estrellasBatalla[0], 2);
  assert.equal(simular(p, 0, 0), null);
  ganar(p, 0, 0, 0);
  ganar(p, 0, 3, 0);
  assert.equal(p.estrellasBatalla[0], 3);
  const oro = p.oro;
  assert.deepEqual(simular(p, 0, 0), { oro: 50, gemas: 10, experiencia: 10, fragmentos: ['leonidas', 'cleopatra', 'juana'], planos: [], grado: 1, cantidad: 2, premio: undefined, subidas: 0 });
  assert.deepEqual([p.oro, p.ganadas, p.estrellasBatalla[0], p.estrellasBatalla[1]], [oro + 50, 1, 3, 0]);
  // Un guardado con menos batallas que la campaña actual se completa con ceros.
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, estrellasBatalla: [3] })), p);
});

test('cada héroe tiene un ataque básico con nombre propio', () => {
  const nombres = Object.values(HEROES).map((h) => h.basica.nombre);
  assert.ok(nombres.every(Boolean));
  assert.equal(new Set(nombres).size, nombres.length);
});

test('energía: cada victoria o simulación la gasta, vuelve con el tiempo hasta el tope y sin ella no se cobra', () => {
  const p = progresoNuevo(), T = 1e12;
  assert.equal(energia(p, T), ENERGIA_MAX);
  for (let n = 0; n < ENERGIA_MAX / COSTE_BATALLA; n++) assert.ok(ganar(p, 0, 0, T));
  assert.deepEqual([energia(p, T), puedeLuchar(p, T), esperaEnergia(p, T)], [0, false, MS_POR_ENERGIA]);
  const antes = structuredClone(p);
  assert.equal(ganar(p, 0, 0, T), null);
  assert.equal(simular(p, 0, T), null);
  assert.deepEqual(p, antes);
  // Un reloj atrasado no da energía ni la quita.
  assert.equal(energia(p, T - 1e9), 0);
  const t = T + COSTE_BATALLA * MS_POR_ENERGIA + 1000;
  assert.deepEqual([energia(p, t - 1001), energia(p, t), esperaEnergia(p, t)], [COSTE_BATALLA - 1, COSTE_BATALLA, MS_POR_ENERGIA - 1000]);
  // Al gastar, el segundo ya contado hacia la siguiente unidad no se pierde.
  assert.ok(simular(p, 0, t));
  assert.deepEqual([energia(p, t), energia(p, t + MS_POR_ENERGIA - 1000)], [0, 1]);
  assert.deepEqual([energia(p, t + 1e12), esperaEnergia(p, t + 1e12)], [ENERGIA_MAX, 0]);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
});

test('modo de pruebas: se lucha y se simula sin energía y sin gastarla, y se guarda', () => {
  const p = { ...progresoNuevo(), energia: 3, energiaEn: 1e12, pruebas: true };
  assert.ok(puedeLuchar(p, 1e12) && ganar(p, 0, 0, 1e12) && simular(p, 0, 1e12));
  assert.deepEqual([p.energia, p.energiaEn], [3, 1e12]);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  assert.equal(puedeLuchar({ ...p, pruebas: false }, 1e12), false);
  // Los guardados anteriores al modo lo tienen apagado.
  assert.equal(leerProgreso(JSON.stringify({ ...p, pruebas: undefined }))!.pruebas, false);
});

test('gemas: cada victoria da unas pocas, y cada estrella de batalla nueva y cada nivel de jugador pagan una sola vez', () => {
  const p = progresoNuevo();
  // La primera victoria sube al jugador al nivel 2 y la tercera al 3.
  assert.deepEqual([ganar(p, 0, 1, 0)!.gemas, ganar(p, 0, 0, 0)!.gemas, ganar(p, 0, 0, 0)!.gemas, ganar(p, 0, 5, 0)!.gemas, p.gemas], [80, 35, 30, 10, 155]);
});

test('nivel de jugador: sube con la experiencia, varios de golpe si da para ello, y se queda en el máximo', () => {
  const p = progresoNuevo();
  assert.deepEqual([ganar(p, 0, 0, 0)!.subidas, p.jugador, p.experiencia], [1, 2, 0]);
  assert.deepEqual([ganar(p, 0, 0, 0)!.subidas, p.jugador, p.experiencia], [0, 2, 10]);
  // La última batalla da 280: con los 10 que había, paga los niveles del 2 al 7 (270) y sobran 20.
  assert.deepEqual([ganar(p, CAMPANA.length - 1, 0, 0)!.subidas, p.jugador, p.experiencia], [6, 8, 20]);
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  assert.deepEqual([nivelPedido(CAMPANA[0]), nivelPedido(CAMPANA[1]), nivelPedido(CAMPANA.at(-1)!)], [1, 1, 22]);
  p.jugador = NIVEL_MAX - 1;
  p.experiencia = 1e6;
  p.energia = 1e6;
  assert.deepEqual([ganar(p, 0, 0, 0)!.subidas, p.jugador, p.experiencia, ganar(p, 0, 0, 0)!.subidas, p.experiencia], [1, NIVEL_MAX, 0, 0, 0]);
  // Un guardado de diez niveles conserva la fuerza de cada héroe, y el jugador empieza con el nivel del mejor.
  const { jugador: _, experiencia: __, ...viejo } = progresoNuevo();
  const leido = leerProgreso(JSON.stringify({ ...viejo, version: 4, niveles: { ...viejo.niveles, atenea: 10, isis: 3 } }))!;
  assert.deepEqual([leido.version, leido.jugador, leido.niveles.atenea, leido.niveles.isis, leido.niveles.cesar], [5, 28, 28, 7, 1]);
  assert.deepEqual([estadisticas(HEROES.atenea, { nivel: 28 }).vida, estadisticas(HEROES.atenea, { nivel: 7 }).proteccion], [1720, Math.round(1160 * 0.15)]);
  assert.equal(leerProgreso(JSON.stringify({ ...p, jugador: NIVEL_MAX + 1 })), null);
});

test('tienda: los sobres se pagan, hay uno gratis al día y las cartas dan lo que dicen', () => {
  for (const s of SOBRES) assert.deepEqual([s.pesos.length, s.pesos.reduce((a, b) => a + b)], [RAREZAS.length, 100], s.id);
  const [bronce, plata, oro] = SOBRES, DIA = 86_400_000, p = progresoNuevo();
  p.jugador = plata.nivel;
  // El de bronce sale gratis una vez al día; después cuesta oro.
  assert.deepEqual([hayGratis(p, DIA), puedeAbrir(p, plata, DIA)], [true, false]);
  assert.equal(abrirSobre(p, bronce, DIA, azar(1))!.length, bronce.cartas);
  assert.deepEqual([hayGratis(p, DIA), abrirSobre(p, bronce, DIA), abrirSobre(p, plata, DIA), hayGratis(p, 2 * DIA)], [false, null, null, true]);
  p.oro = bronce.precio;
  assert.ok(abrirSobre(p, bronce, DIA, azar(2)));
  assert.equal(p.oro, 0);
  // Lo que traen las cartas es justo lo que se suma al progreso, y nunca piezas de un grado que la campaña aún no da.
  const q = progresoNuevo();
  q.sobreGratis = 1;
  q.gemas = 100 * oro.precio;
  // El sobre de oro pide nivel de jugador.
  q.jugador = oro.nivel - 1;
  assert.equal(abrirSobre(q, oro, DIA), null);
  q.jugador = oro.nivel;
  const frag: Record<string, number> = {}, piezas = q.piezas.map(() => 0), rarezas = RAREZAS.map(() => 0), r = azar(7);
  for (let n = 0; n < 100; n++) for (const c of abrirSobre(q, oro, DIA, r)!) {
    rarezas[c.rareza]++;
    if ('heroe' in c) { assert.equal(c.cantidad, FRAGMENTOS_CARTA[c.rareza]); frag[c.heroe] = (frag[c.heroe] ?? 0) + c.cantidad; }
    else { assert.deepEqual([c.cantidad, c.grado], [PIEZAS_CARTA[c.rareza], 1]); piezas[indicePieza(c.grado, c.tipo)] += c.cantidad; }
  }
  assert.deepEqual([q.gemas, q.fragmentos, q.piezas], [0, frag, piezas]);
  // El sobre de oro no trae comunes, y las legendarias salen más o menos una de cada siete cartas.
  assert.ok(rarezas[0] === 0 && rarezas[3] > 60 && rarezas[3] < 120, String(rarezas));
  // A un héroe con todos los fragmentos que necesita no le salen más: si no queda ninguno, todo son piezas.
  for (const id of Object.keys(q.niveles)) q.fragmentos[id] = 120;
  q.gemas = plata.precio;
  q.ganadas = CAMPANA.length;
  const cartas = abrirSobre(q, plata, DIA, r)!;
  assert.ok(cartas.every((c) => 'grado' in c && c.grado >= GRADO_MAX - 2));
  assert.deepEqual(leerProgreso(JSON.stringify(q)), q);
});

test('Horda de Oro, Aztecas y Deidades: los personajes nuevos hacen lo que dice su texto', () => {
  const DEIDADES = 'atenea hefesto isis anubis odin thor loki amaterasu zeus huitzilopochtli quetzalcoatl tezcatlipoca wukong nuwa ishtar marduk morrigan anahita'.split(' ');
  assert.deepEqual(Object.values(HEROES).filter((h) => h.etiquetas.includes('Deidad')).map((h) => h.id).sort(), DEIDADES.sort());
  assert.deepEqual(HEROES.gengis.etiquetas, ['Edad Media', 'Horda de Oro']);
  assert.deepEqual(HEROES.huitzilopochtli.etiquetas, ['Aztecas', 'Deidad']);
  /** Media del golpe de `de` a `a` con el básico, sin críticos. `prepara` deja la batalla como haga falta. */
  const golpe = (equipo: string, rival: string, prepara: (us: Unidad[]) => void = () => {}) => {
    let suma = 0;
    for (let i = 0; i < 200; i++) {
      const b = crearBatalla(eq(equipo), eq(rival), azar(i));
      const de = b.unidades[0], a = b.unidades.find((u) => u.bando === 1)!;
      de.critico = 0;
      prepara(b.unidades);
      b.activa = de;
      const vida = a.vida;
      actuar(b, 0, a);
      suma += vida - a.vida;
    }
    return suma / 200;
  };
  const cerca = (x: number, y: number, que: string) => assert.ok(Math.abs(x / y - 1) < 0.03, `${que}: ${x / y}`);

  // Batu: 8 de velocidad a la Horda y un 10 % de barra tras el básico, que se suma al 15 % del Jinete. A los de fuera, nada.
  let b = crearBatalla(eq('batu jinete juana'), eq('hercules'), azar(1));
  let [batu, jinete, juana, hercules] = b.unidades;
  assert.deepEqual([batu.velocidad, jinete.velocidad, juana.velocidad], [132, 136, 110]);
  for (const u of b.unidades) u.barra = 0;
  b.activa = jinete; actuar(b, 0, hercules);
  assert.equal(jinete.barra, 25);
  b.activa = juana; actuar(b, 0, hercules);
  assert.equal(juana.barra, 0);
  // Marcha de invierno: 15 % de barra a todos, y Celeridad solo a la Horda.
  jinete.barra = juana.barra = 0;
  b.activa = batu; actuar(b, 1, batu);
  assert.deepEqual([jinete.barra, juana.barra, jinete.efectos.celeridad, juana.efectos.celeridad, batu.efectos.celeridad], [15, 15, 2, undefined, 2]);

  // Subotai: la Horda pega un 15 % más al que es más lento, y Tenaza abre Brecha solo a los más lentos que él.
  cerca(golpe('gengis subotai', 'hercules') / golpe('gengis', 'hercules'), 1.15, 'Perro de guerra');
  cerca(golpe('aquiles subotai', 'hercules') / golpe('aquiles', 'hercules'), 1, 'Perro de guerra fuera de la Horda');
  cerca(golpe('gengis subotai', 'hercules', (us) => { us[2].velocidad = 999; }) / golpe('gengis', 'hercules'), 1, 'Perro de guerra contra uno más rápido');
  b = crearBatalla(eq('subotai'), eq('hercules gengis'), azar(2));
  b.activa = b.unidades[0]; actuar(b, 1, b.unidades[0]);
  assert.deepEqual([b.unidades[1].efectos.brecha, b.unidades[2].efectos.brecha], [1, undefined]);

  // Khutulun: quien la golpea pierde un 10 % de barra. Desafío provoca, debilita al más fuerte y adelanta a la Horda.
  b = crearBatalla(eq('khutulun gengis juana'), eq('aquiles'), azar(3));
  let khutulun = b.unidades[0];
  const aquiles = b.unidades[3];
  aquiles.barra = 0;
  b.activa = aquiles; actuar(b, 0, khutulun);
  assert.equal(aquiles.barra, -10);
  for (const u of b.unidades) u.barra = 0;
  b.activa = khutulun; actuar(b, 1, khutulun);
  assert.deepEqual([khutulun.efectos.provocacion, aquiles.efectos.debilidad, khutulun.barra, b.unidades[1].barra, b.unidades[2].barra], [2, 2, 30, 10, 0]);

  // Chamana: Cielo Eterno cura al más herido y lo adelanta; su tambor adelanta a los demás de la Horda al empezar su turno.
  b = crearBatalla(eq('chamana gengis juana'), eq('hercules'), azar(4));
  const [chamana, gengis] = b.unidades;
  gengis.vida = 1; gengis.barra = 0;
  b.activa = chamana; actuar(b, 1, chamana);
  assert.deepEqual([gengis.vida, gengis.barra], [1 + Math.round(850 * 0.35), 20]);
  for (const u of b.unidades) u.barra = 0;
  chamana.barra = 99;
  empezarTurno(b);
  assert.equal(b.activa, chamana);
  assert.ok(b.unidades[1].barra > b.unidades[2].barra + 7);

  // Moctezuma: 10 % de ataque a los Aztecas, que recuperan vida cuando cae un enemigo. Tributo de sangre le cuesta vida a él.
  b = crearBatalla(eq('moctezuma cuauhtemoc aquiles'), eq('isis hercules'), azar(5));
  const [moctezuma, cuauhtemoc, aq, isis] = b.unidades;
  assert.equal(Math.round(cuauhtemoc.ataque), Math.round(300 * 1.1));
  assert.equal(aq.ataque, 330);
  cuauhtemoc.barra = 0;
  b.activa = moctezuma; actuar(b, 1, moctezuma);
  assert.deepEqual([moctezuma.vida, cuauhtemoc.barra === 20, cuauhtemoc.efectos.furia, aq.efectos.furia], [900, true, 2, undefined]);
  // Águila que desciende: si derrota, Cuauhtémoc se cura un 20 %, más el 8 % de Moctezuma.
  cuauhtemoc.vida = aq.vida = 1; isis.vida = 1; isis.unaVez = false;
  b.activa = cuauhtemoc; actuar(b, 1, isis);
  assert.deepEqual([isis.vida, cuauhtemoc.vida, aq.vida], [0, 1 + 72 + 180, 1]);
  // Último tlatoani: un 10 % más por cada aliado caído.
  cerca(golpe('cuauhtemoc aquiles juana', 'hercules', (us) => { us[1].vida = us[2].vida = 0; }) / golpe('cuauhtemoc aquiles juana', 'hercules'), 1.2, 'Último tlatoani');

  // Guerrero jaguar: Rugido asusta a todos los enemigos, y cada enemigo caído da Égida a los Aztecas.
  b = crearBatalla(eq('jaguar huitzilopochtli aquiles'), eq('hercules gengis'), azar(6));
  const [jaguar, huitzi, aq2, herc, gen] = b.unidades;
  b.activa = jaguar; actuar(b, 1, jaguar);
  assert.deepEqual([jaguar.efectos.provocacion, gen.efectos.miedo, herc.efectos.miedo], [2, 2, 2]);
  // Serpiente de fuego cuesta el 10 % de la vida y nunca mata; Sol hambriento da Furia al caer un enemigo, y el jaguar cura un 5 % a los Aztecas.
  gen.vida = 1;
  b.activa = huitzi; actuar(b, 1, gen);
  assert.deepEqual([huitzi.vida, gen.vida, huitzi.efectos.furia, jaguar.efectos.egida, huitzi.efectos.egida, aq2.efectos.egida], [855 + 48, 0, 2, 2, 2, undefined]);
  huitzi.vida = 1; huitzi.recargas = [0];
  b.activa = huitzi; actuar(b, 1, herc);
  assert.equal(huitzi.vida, 1);
  // Matador de dioses: un 25 % más a las Deidades.
  cerca(golpe('huitzilopochtli', 'thor') / golpe('huitzilopochtli', 'ragnar') * (100 + 32) / (100 + 30), 1.25, 'Matador de dioses');

  // Quetzalcóatl: las Deidades empiezan con un 15 % de barra; su sangre cura a los demás, y su viento da Égida solo a las Deidades.
  b = crearBatalla(eq('quetzalcoatl thor aquiles'), eq('hercules'), () => 0);
  const [quetzal, thor, aq3] = b.unidades;
  assert.deepEqual([quetzal.barra, thor.barra, aq3.barra], [15, 15, 0]);
  thor.vida = aq3.vida = 1;
  b.activa = quetzal; actuar(b, 1, quetzal);
  assert.deepEqual([quetzal.vida, thor.vida, aq3.vida], [1050 - 105, 1 + Math.round(950 * 0.15), 1 + Math.round(900 * 0.15)]);
  thor.barra = aq3.barra = 0;
  b.activa = quetzal; actuar(b, 2, quetzal);
  assert.deepEqual([thor.barra, aq3.barra, thor.efectos.celeridad, aq3.efectos.celeridad, quetzal.efectos.celeridad], [10, 10, 2, undefined, 2]);

  // Tezcatlipoca roba los efectos positivos, y gana barra cuando otra Deidad usa una especial, sea de quien sea.
  b = crearBatalla(eq('tezcatlipoca aquiles'), eq('thor hercules'), azar(8));
  const [tezca, aq4, thor2, herc2] = b.unidades;
  herc2.efectos = { provocacion: 2, egida: 1, veneno: 2 };
  b.activa = tezca; actuar(b, 1, herc2);
  assert.deepEqual(herc2.efectos, { veneno: 2 });
  assert.deepEqual(tezca.efectos, { provocacion: 2, egida: 1 });
  tezca.barra = 0;
  b.activa = thor2; actuar(b, 1, tezca);
  assert.equal(tezca.barra, 10 - 10, 'lo que gana, menos lo que le quita Mjölnir');
  b.activa = aq4; actuar(b, 1, thor2);
  b.activa = tezca; tezca.recargas = [0]; actuar(b, 1, thor2);
  assert.equal(tezca.barra, 0, 'ni un mortal ni él mismo le dan barra');

  // Zeus: su mando llega a las Deidades de cualquier panteón, y Cólera del Olimpo crece con cada una.
  b = crearBatalla(eq('zeus amaterasu aquiles'), eq('hercules'), azar(9));
  assert.deepEqual(b.unidades.slice(0, 3).map((u) => [Math.round(u.ataque), u.vidaMax]), [[Math.round(285 * 1.1), 1045], [231, 1100], [330, 900]]);
  const colera = (equipo: string) => {
    let suma = 0;
    for (let i = 0; i < 200; i++) {
      const c = crearBatalla(eq(equipo), eq('hercules'), azar(i));
      c.unidades[0].critico = 0;
      c.activa = c.unidades[0];
      actuar(c, 2, c.unidades[0]);
      suma += 1500 - c.unidades.at(-1)!.vida;
    }
    return suma / 200;
  };
  cerca(colera('zeus thor isis') / colera('zeus aquiles juana'), 0.8 / 0.6, 'Cólera del Olimpo');
  b.activa = b.unidades[0]; actuar(b, 1, b.unidades[3]);
  assert.equal(b.unidades[3].efectos.marca, 2);

  // Hefesto arma mejor a las Deidades.
  b = crearBatalla(eq('hefesto atenea aquiles', 5), eq('hercules', 5), azar(10));
  const base = (id: string) => estadisticas(HEROES[id], { nivel: nivelDeAntes(5) }).proteccion;
  assert.deepEqual([b.unidades[1].proteccion, b.unidades[2].proteccion], [Math.round(base('atenea') * 1.3), Math.round(base('aquiles') * 1.2)]);

  // Las tres batallas nuevas van al final de la campaña.
  assert.deepEqual(CAMPANA.slice(17, 20).map((x) => x.nombre), ['La Horda de Oro', 'La caída de Tenochtitlan', 'La asamblea de los dioses']);
});

test('colección: ordena por el criterio y el sentido elegidos, con los favoritos delante', () => {
  const p = progresoNuevo(), tres = ['atenea', 'aquiles', 'leonidas'].map((id) => HEROES[id]);
  const ids = (criterio: string, desc: boolean) => ordenar(tres, p, criterio, desc).map((h) => h.id);
  assert.deepEqual(ids('Salud', true), ['leonidas', 'atenea', 'aquiles']);
  assert.deepEqual(ids('Salud', false), ['aquiles', 'atenea', 'leonidas']);
  assert.deepEqual(ids('Daño', true), ['aquiles', 'atenea', 'leonidas']);
  assert.deepEqual(ids('Velocidad', true), ['atenea', 'aquiles', 'leonidas']);
  // Con todo igual, el orden no cambia; una mejora lo cambia.
  assert.deepEqual(ids('Nivel', true), ['atenea', 'aquiles', 'leonidas']);
  p.niveles.leonidas = 5;
  assert.deepEqual(ids('Nivel', true), ['leonidas', 'atenea', 'aquiles']);
  p.puestas.aquiles = [0];
  assert.deepEqual(ids('Nivel de equipo', true), ['aquiles', 'atenea', 'leonidas']);
  assert.ok(poder(HEROES.leonidas, miembro(p, 'leonidas')) > poder(HEROES.leonidas, { nivel: 1 }));
  // El favorito va delante en los dos sentidos.
  p.favoritos = ['atenea'];
  assert.deepEqual(ids('Salud', true), ['atenea', 'leonidas', 'aquiles']);
  assert.deepEqual(ids('Salud', false), ['atenea', 'aquiles', 'leonidas']);
  for (const c of Object.keys(CRITERIOS)) assert.equal(ids(c, true).length, 3);
});

test('habilidades: suben de 0 a 7 con oro, sin pasar de lo que deja el nivel, y refuerzan lo que hacen', () => {
  const p = progresoNuevo();
  p.oro = 1e6;
  // Al nivel 1 no sube ninguna: el nivel 1 de habilidad pide el nivel 4 del personaje.
  assert.equal(subirHabilidad(p, 'aquiles', 0), false);
  p.niveles.aquiles = 8;
  assert.equal(topeHabilidad(p, 'aquiles', 0), 2);
  assert.ok(subirHabilidad(p, 'aquiles', 0) && subirHabilidad(p, 'aquiles', 0));
  assert.equal(p.oro, 1e6 - costeHabilidad(HEROES.aquiles.basica, 0) - costeHabilidad(HEROES.aquiles.basica, 1));
  assert.equal(subirHabilidad(p, 'aquiles', 0), false);
  assert.deepEqual(p.habilidades.aquiles, [2, ...Array(habilidadesDe(HEROES.aquiles).length - 1).fill(0)]);
  p.niveles.aquiles = NIVEL_MAX;
  while (subirHabilidad(p, 'aquiles', 0));
  assert.equal(p.habilidades.aquiles[0], HABILIDAD_MAX);
  // Sin oro no sube.
  p.oro = 0;
  assert.equal(subirHabilidad(p, 'aquiles', 1), false);
  // El guardado las conserva, y rechaza un nivel imposible.
  assert.deepEqual(leerProgreso(JSON.stringify(p))?.habilidades, p.habilidades);
  assert.equal(leerProgreso(JSON.stringify({ ...p, habilidades: { aquiles: [8] } })), null);
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, habilidades: undefined }))?.habilidades, {});
});

test('la básica de los sanadores pacíficos cura al aliado más herido y no golpea', () => {
  const b = crearBatalla([{ id: 'nightingale', nivel: 10 }, { id: 'hercules', nivel: 10 }], [{ id: 'adriano', nivel: 10 }], azar(2));
  const [enfermera, herido] = b.unidades;
  herido.vida = Math.round(herido.vidaMax / 2);
  for (empezarTurno(b); b.activa !== enfermera; empezarTurno(b)) actuar(b, 0, objetivos(b, b.activa!)[0]);
  const antes = herido.vida, ev = actuar(b, 0, b.unidades[2]);
  assert.ok(herido.vida > antes);
  assert.ok(ev.some((e) => e.tipo === 'cura' && e.a === herido.n) && !ev.some((e) => e.tipo === 'golpe'));
  assert.deepEqual(Object.values(HEROES).filter((h) => h.cura).map((h) => h.id).sort(), ['averroes', 'enheduanna', 'hildegarda', 'nightingale']);
});

test('quien no ataca abandona la batalla cuando no le queda ningún aliado que luche', () => {
  const b = crearBatalla([{ id: 'nightingale', nivel: 10 }, { id: 'hildegarda', nivel: 10 }, { id: 'hercules', nivel: 10 }], [{ id: 'adriano', nivel: 10 }], azar(4));
  const [enfermera, abadesa, hercules, adriano] = b.unidades;
  for (empezarTurno(b); b.activa !== adriano; empezarTurno(b)) actuar(b, 0, adriano);
  // Cae Hércules, el único que luchaba: las dos se retiran y la batalla acaba.
  hercules.vida = 1; hercules.proteccion = 0;
  const ev = actuar(b, 0, hercules);
  assert.deepEqual([enfermera.vida, abadesa.vida, b.ganador], [0, 0, 1]);
  assert.equal(ev.filter((e) => e.tipo === 'derrota').length, 3);
  assert.equal(ev.filter((e) => e.tipo === 'fin').length, 1);
  assert.match(textoDe(HEROES.nightingale.talentos[0]), /abandona la batalla/);
  // Y nunca golpean, ni con la fatiga.
  const c = batallaAutomatica(crearBatalla([{ id: 'averroes', nivel: 10 }, { id: 'teutonico', nivel: 10 }], [{ id: 'enheduanna', nivel: 10 }, { id: 'adriano', nivel: 10 }], azar(4)));
  assert.notEqual(c.ganador, null);
});
