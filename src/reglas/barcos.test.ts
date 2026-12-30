// Batallas navales: el buque insignia, los refuerzos y la definitiva.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { actuar, batallaAutomatica, crearBatalla, decidir, empezarTurno, objetivos, ordenDeTurnos, reforzar, refuerzos, vivos, type Batalla, type Miembro, type Unidad } from './combate.ts';
import { BARCOS, EN_LINEA, EN_RESERVA } from './barcos.ts';
import { textoDe } from './habilidades.ts';
import { HEROES, afinidad } from './heroes.ts';
import { CAMPANA, CAMPANA_NAVAL, COSTE_BATALLA, enemigosDe, esFlota, flotaDe, ganar, leerProgreso, nivelPedido, progresoNuevo, simular } from './campana.ts';
import { ESTRELLAS_MAX, FRAGMENTOS, FRAGMENTOS_POR_VICTORIA, costeNivel, delCapitan, estadisticas, miembroBarco, subirHabilidad, topeHabilidad, recompensa, subirEstrellaBarco, subirNivelBarco } from './progresion.ts';

// Con las habilidades al nivel 6, el que dice lo que hacen cuando están completas.
const SEIS = Array<number>(6).fill(6);
const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel, habilidades: SEIS }));
const SIN_SUERTE = () => 0.5;
// Generador con semilla (mulberry32), como el de combate.test.ts.
const azar = (semilla: number) => () => {
  let t = (semilla += 0x6d2b79f5);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const A = 'galicia venganza clewbay barcasolar drakkar argo', B = 'trirreme goldenhind naglfar dromon shtandart clewbay';
const flotas = (a = A, b = B) => crearBatalla(eq(a), eq(b), SIN_SUERTE);
/** Deja a `u` como activa, sin esperar a su turno. */
const turnoDe = (b: Batalla, u: Unidad) => { b.activa = u; return u; };
const hundir = (u: Unidad) => { u.vida = 0; };

test('los datos de los barcos están completos', () => {
  const lista = Object.values(BARCOS);
  assert.equal(lista.filter((x) => x.insignia).length, 3);
  assert.ok(lista.length - 3 >= EN_LINEA + EN_RESERVA);
  for (const x of lista) {
    assert.ok(HEROES[x.capitan], `${x.id}: capitán desconocido`);
    assert.equal(HEROES[x.id], undefined, `${x.id}: el id ya es de un héroe`);
    assert.ok(x.descripcion && x.basica.nombre && textoDe(x.talentos[0]));
    assert.equal(x.especiales.filter((e) => e.definitiva).length, x.insignia ? 1 : 0);
  }
  // Un capitán, un barco.
  assert.equal(new Set(lista.map((x) => x.capitan)).size, lista.length);
});

test('el barco tiene nivel y estrellas propios, y lleva el equipamiento de su capitán', () => {
  const p = progresoNuevo();
  p.niveles.barbanegra = 3; p.estrellas.barbanegra = 4; p.grados.barbanegra = 2; p.puestas.barbanegra = [0];
  assert.deepEqual(miembroBarco(p, 'venganza'), { id: 'venganza', nivel: 1, estrellas: 1, grado: 2, puestas: [0], habilidades: [] });
  // Sube con oro, sin pasar del nivel de su capitán.
  p.oro = costeNivel(1) + costeNivel(2) + costeNivel(3);
  assert.ok(subirNivelBarco(p, 'venganza') && subirNivelBarco(p, 'venganza'));
  assert.ok(!subirNivelBarco(p, 'venganza'));
  assert.deepEqual([p.nivelesBarco.venganza, p.oro], [3, costeNivel(3)]);
  p.niveles.barbanegra = 4; p.oro = costeNivel(3) - 1;
  assert.ok(!subirNivelBarco(p, 'venganza'));
  // Las estrellas se pagan con planos, y los deja su capitán al caer en la campaña.
  assert.ok(!subirEstrellaBarco(p, 'venganza'));
  const i = CAMPANA.findIndex((b) => b.enemigos.includes('barbanegra'));
  assert.deepEqual(recompensa(CAMPANA[i], i, CAMPANA.length).planos, ['juncorojo', 'venganza', 'clewbay']);
  ganar(p, i, 0, 0);
  assert.equal(p.planos.venganza, FRAGMENTOS_POR_VICTORIA);
  p.planos.venganza = FRAGMENTOS[0];
  assert.ok(subirEstrellaBarco(p, 'venganza'));
  assert.deepEqual([p.estrellasBarco.venganza, p.planos.venganza], [2, 0]);
  p.estrellasBarco.venganza = ESTRELLAS_MAX; p.planos.venganza = 999;
  assert.ok(!subirEstrellaBarco(p, 'venganza'));
  const [, venganza] = crearBatalla([...eq('galicia'), miembroBarco(p, 'venganza'), ...eq('clewbay argo')], eq(B), SIN_SUERTE).unidades;
  // Con Lezo al mando, un 15 % más de vida.
  assert.equal(venganza.vidaMax, Math.round(estadisticas(BARCOS.venganza, miembroBarco(p, 'venganza')).vida * 1.15));
  // Todos los capitanes salen de enemigos en alguna batalla: todos los planos se pueden ganar.
  for (const x of Object.values(BARCOS)) assert.ok(CAMPANA.some((b) => b.enemigos.includes(x.capitan)), x.id);
});

test('cada barco lleva las etiquetas de su capitán, y la habilidad del insignia solo llega a los de la suya', () => {
  const reciben = (id: string) => Object.values(BARCOS).filter((x) => !x.insignia && afinidad(BARCOS[id], x) === 'toda').map((x) => x.id);
  assert.deepEqual(reciben('galicia'), ['venganza', 'goldenhind', 'clewbay', 'shtandart']);
  assert.deepEqual(reciben('juncorojo'), ['venganza', 'goldenhind', 'clewbay']);
  assert.deepEqual(reciben('trirreme'), ['argo', 'barcasolar']);
  const { unidades } = flotas('trirreme argo drakkar barcasolar', B);
  assert.deepEqual(unidades.slice(1, 4).map((u) => u.velocidad - BARCOS[u.heroe.id].velocidad), [12, 0, 12]);
});

test('el guardado conserva los barcos, admite los de antes y rechaza los falsos', () => {
  const p = progresoNuevo();
  p.nivelesBarco.argo = 1; p.estrellasBarco.argo = 3; p.planos.argo = 7;
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  const { nivelesBarco, estrellasBarco, planos, ...antiguo } = p;
  assert.deepEqual(leerProgreso(JSON.stringify(antiguo)), progresoNuevo());
  for (const mal of [{ nivelesBarco: { atenea: 2 } }, { nivelesBarco: { argo: 31 } }, { estrellasBarco: { argo: 8 } }, { planos: { argo: -1 } }, { planos: [1] }]) {
    assert.equal(leerProgreso(JSON.stringify({ ...p, ...mal })), null, JSON.stringify(mal));
  }
});

test('la flota se coloca: insignia, línea y reserva', () => {
  const b = flotas();
  assert.deepEqual(b.unidades.slice(0, 6).map((u) => u.puesto), ['insignia', undefined, undefined, undefined, 'reserva', 'reserva']);
  assert.equal(vivos(b, 0).length, EN_LINEA);
  assert.throws(() => crearBatalla(eq('venganza galicia clewbay argo'), eq(B)), /insignia/);
  assert.throws(() => crearBatalla(eq('galicia trirreme clewbay argo'), eq(B)), /insignia/);
});

test('al buque insignia no se le puede atacar, y la reserva no juega', () => {
  const b = flotas();
  const [insignia, , , , reserva] = b.unidades, enemigo = b.unidades[7];
  assert.ok(!objetivos(b, enemigo).includes(insignia) && !objetivos(b, enemigo).includes(reserva));
  turnoDe(b, enemigo);
  assert.throws(() => actuar(b, 0, insignia), /Objetivo/);
  // El Fuego griego del Dromón alcanza a la línea y a nadie más.
  b.unidades[9].recargas = [0];
  turnoDe(b, b.unidades[9]);
  actuar(b, 1, b.unidades[1]);
  assert.deepEqual(b.unidades.slice(0, 6).map((u) => !!u.efectos.quemadura), [false, true, true, true, false, false]);
  assert.ok(!ordenDeTurnos(b).includes(reserva) && ordenDeTurnos(b).includes(insignia));
  for (let i = 0; i < 40 && b.ganador === null; i++) {
    empezarTurno(b);
    if (!b.activa) break;
    assert.notEqual(b.activa.puesto, 'reserva');
    actuar(b, 0, decidir(b, b.activa).objetivo);
  }
});

test('el refuerzo entra con la barra llena y hace su efecto de entrada', () => {
  const b = flotas();
  const [galicia, venganza, clewbay, barcasolar, drakkar, argo] = b.unidades;
  turnoDe(b, galicia);
  // Sin hueco en la línea no hay a quién llamar.
  assert.deepEqual(refuerzos(b), []);
  assert.equal(decidir(b, galicia).refuerzo, undefined);
  assert.throws(() => reforzar(b, drakkar), /Refuerzo/);
  hundir(venganza);
  assert.deepEqual(refuerzos(b), [drakkar, argo]);
  assert.equal(decidir(b, galicia).refuerzo, drakkar);
  // Solo llama el buque insignia, y solo a los suyos.
  turnoDe(b, clewbay);
  assert.deepEqual(refuerzos(b), []);
  turnoDe(b, galicia);
  assert.throws(() => reforzar(b, b.unidades[10]), /Refuerzo/);
  const ev = reforzar(b, argo);
  assert.deepEqual(ev[0], { tipo: 'refuerzo', a: argo.n });
  assert.equal(argo.puesto, undefined);
  assert.equal(argo.barra, 100);
  // Argo: Égida a la línea al entrar.
  assert.deepEqual([clewbay, barcasolar, argo, drakkar].map((u) => u.efectos.egida), [2, 2, 2, undefined]);
  // Llamar gasta el turno del buque insignia, y el siguiente es del que entra.
  assert.equal(b.activa, null);
  empezarTurno(b);
  assert.equal(b.activa, argo);
});

test('cada barco hace al entrar lo que dice su texto', () => {
  const entra = (id: string, rival = B) => {
    const b = flotas(`galicia clewbay argo barcasolar ${id}`, rival);
    for (const u of b.unidades) u.barra = 50;
    hundir(b.unidades[1]);
    turnoDe(b, b.unidades[0]);
    return { b, ev: reforzar(b, b.unidades[4]), nuevo: b.unidades[4], aliados: b.unidades.slice(2, 4), enemigos: b.unidades.slice(6, 9) };
  };
  assert.equal(entra('venganza').nuevo.efectos.furia, 2);
  // Golden Hind es el más rápido de B y Naglfar el siguiente: se frena o se aturde al primero.
  assert.deepEqual(entra('goldenhind').enemigos.map((u) => u.barra), [10, 50, 50]);
  assert.equal(entra('clewbay', B).nuevo.efectos.provocacion, 2);
  let r = entra('drakkar');
  assert.ok(r.ev.some((e) => e.tipo === 'golpe' && e.de === r.nuevo.n));
  assert.deepEqual(entra('naglfar').enemigos.map((u) => u.efectos.aturdimiento), [1, undefined, undefined]);
  assert.deepEqual(entra('dromon').enemigos.map((u) => u.efectos.quemadura), [2, 2, 2]);
  r = entra('shtandart');
  assert.deepEqual([...r.aliados, r.nuevo].map((u) => u.barra), [90, 90, 100]);
  const b = flotas('galicia venganza clewbay argo barcasolar drakkar');
  for (const u of vivos(b, 0)) u.vida = Math.round(u.vidaMax / 2);
  const antes = b.unidades[2].vida;
  hundir(b.unidades[1]);
  turnoDe(b, b.unidades[0]);
  reforzar(b, b.unidades[4]);
  assert.equal(b.unidades[2].vida, antes + Math.round(b.unidades[2].vidaMax * 0.35));
});

test('la definitiva se carga con los turnos de los barcos de la flota', () => {
  const b = flotas();
  const [galicia, venganza] = b.unidades, trirreme = b.unidades[6], enemigo = b.unidades[7];
  const CARGA = BARCOS.galicia.especiales[1].recarga;
  for (const u of vivos(b, 1)) u.vida = u.vidaMax = 1e6;
  assert.deepEqual(galicia.recargas, [0, CARGA]);
  turnoDe(b, galicia);
  assert.throws(() => actuar(b, 2, enemigo), /recarga/);
  // Los turnos del buque insignia y los del enemigo no la cargan.
  actuar(b, 1, enemigo);
  turnoDe(b, enemigo);
  actuar(b, 0, venganza);
  assert.deepEqual([galicia.recargas[1], trirreme.recargas[1]], [CARGA, CARGA - 1]);
  for (let i = 1; i <= CARGA; i++) {
    turnoDe(b, venganza);
    actuar(b, 0, enemigo);
    assert.equal(galicia.recargas[1], CARGA - i);
  }
  assert.equal(decidir(b, turnoDe(b, galicia)).habilidad, 2);
  actuar(b, 2, enemigo);
  // Andanada de Cartagena: Brecha a toda la línea enemiga, y vuelta a cargar desde cero.
  assert.deepEqual(vivos(b, 1).map((u) => u.efectos.brecha), [2, 2, 2]);
  assert.equal(galicia.recargas[1], CARGA);
});

test('pierde la flota que se queda sin barcos en la línea, aunque tenga reserva', () => {
  const b = flotas();
  for (const u of b.unidades.slice(1, 3)) hundir(u);
  b.unidades[3].vida = 1;
  b.unidades[3].proteccion = 0;
  turnoDe(b, b.unidades[7]);
  const ev = actuar(b, 0, b.unidades[3]);
  assert.deepEqual(ev.at(-1), { tipo: 'fin', ganador: 1 });
  assert.equal(b.unidades[4].puesto, 'reserva');
});

test('toda batalla naval automática termina, y los refuerzos llegan a entrar', () => {
  const insignias = Object.keys(BARCOS).filter((id) => BARCOS[id].insignia), linea = Object.keys(BARCOS).filter((id) => !BARCOS[id].insignia);
  const rnd = azar(7);
  const flota = () => [insignias[Math.floor(rnd() * 3)], ...[...linea].sort(() => rnd() - 0.5).slice(0, EN_LINEA + EN_RESERVA)].join(' ');
  let entrados = 0;
  for (let i = 0; i < 300; i++) {
    const b = batallaAutomatica(crearBatalla(eq(flota(), 1 + (i % 28)), eq(flota(), 1 + (i % 28)), azar(i)));
    assert.notEqual(b.ganador, null);
    assert.ok(b.acciones < 250, `batalla demasiado larga: ${b.acciones}`);
    assert.equal(vivos(b, (1 - b.ganador!) as 0 | 1).length, 0);
    entrados += b.unidades.filter((u, n) => n % 6 > EN_LINEA && !u.puesto).length;
  }
  assert.ok(entrados > 300);
});

test('la campaña naval: flotas enemigas bien formadas, planos de botín y estrellas aparte', () => {
  for (const b of CAMPANA_NAVAL) assert.ok(esFlota(b.enemigos), b.nombre);
  assert.equal(nivelPedido(CAMPANA_NAVAL[0]), 1);
  const p = progresoNuevo();
  assert.ok(esFlota(p.flota));
  assert.deepEqual(flotaDe(p).map((m) => m.id), p.flota);
  // La flota inicial puede con la primera batalla en automático.
  let gana = 0;
  for (let i = 0; i < 200; i++) gana += batallaAutomatica(crearBatalla(flotaDe(p), enemigosDe(CAMPANA_NAVAL[0]), azar(i))).ganador === 0 ? 1 : 0;
  assert.ok(gana > 60 && gana < 190, `gana ${gana} de 200`);
  const r = ganar(p, 0, 1, 0, 'mar')!;
  assert.deepEqual([r.fragmentos, r.planos], [[], ['trirreme', 'clewbay', 'naglfar', 'argo', 'dromon', 'barcasolar']]);
  assert.equal(p.planos.argo, FRAGMENTOS_POR_VICTORIA);
  // No toca la campaña de tierra, y con dos estrellas no se puede simular.
  assert.deepEqual([p.estrellasNaval[0], p.estrellasBatalla[0], p.ganadas], [2, 0, 0]);
  assert.equal(simular(p, 0, 0, 'mar'), null);
  ganar(p, 0, 0, 0, 'mar');
  const energia = p.energia;
  assert.ok(simular(p, 0, 0, 'mar'));
  assert.equal(p.energia, energia - COSTE_BATALLA);
});

test('el guardado conserva la flota y rechaza las mal formadas', () => {
  const p = progresoNuevo();
  p.flota = ['trirreme', 'argo', 'dromon', 'barcasolar', 'clewbay', 'naglfar'];
  p.escuadras = [p.flota, progresoNuevo().flota];
  p.estrellasNaval[0] = 3;
  assert.deepEqual(leerProgreso(JSON.stringify(p)), p);
  const { escuadras, ...sinEscuadras } = p;
  assert.deepEqual(leerProgreso(JSON.stringify(sinEscuadras))?.escuadras, [p.flota]);
  assert.deepEqual(leerProgreso(JSON.stringify({ ...p, escuadras: [] }))?.escuadras, []);
  assert.equal(leerProgreso(JSON.stringify({ ...p, escuadras: Array(11).fill(p.flota) })), null);
  const { flota, estrellasNaval, ...antiguo } = sinEscuadras;
  assert.deepEqual(leerProgreso(JSON.stringify(antiguo)), { ...p, ...{ flota: progresoNuevo().flota, escuadras: progresoNuevo().escuadras, estrellasNaval: progresoNuevo().estrellasNaval } });
  const malas = [['argo', 'trirreme', 'dromon', 'barcasolar', 'clewbay', 'naglfar'], ['trirreme', 'galicia', 'dromon', 'barcasolar', 'clewbay', 'naglfar'],
    ['trirreme', 'argo', 'argo', 'barcasolar', 'clewbay', 'naglfar'], ['trirreme', 'argo', 'dromon'], ['trirreme', 'argo', 'dromon', 'barcasolar', 'clewbay', 'aquiles'], 'trirreme'];
  for (const f of malas) assert.equal(leerProgreso(JSON.stringify({ ...p, flota: f })) ?? leerProgreso(JSON.stringify({ ...p, escuadras: [f] })), null, JSON.stringify(f));
  assert.equal(leerProgreso(JSON.stringify({ ...p, estrellasNaval: [4] })), null);
});

test('la habilidad del barco que depende del capitán sube con el nivel y las estrellas de él', () => {
  const p = progresoNuevo();
  p.oro = 1e6;
  const i = delCapitan('venganza');
  assert.equal(BARCOS.venganza.especiales[i - 1].nombre, 'Fuego a discreción');
  assert.equal(BARCOS.galicia.especiales[delCapitan('galicia') - 1].definitiva, true);
  // Barbanegra al nivel 12 dejaría el nivel 3, pero con una estrella solo deja el 1.
  p.niveles.barbanegra = 12;
  assert.equal(topeHabilidad(p, 'venganza', i), 1);
  p.estrellas.barbanegra = 5;
  assert.equal(topeHabilidad(p, 'venganza', i), 3);
  // Las demás habilidades del barco van con el nivel del propio barco.
  assert.equal(topeHabilidad(p, 'venganza', 0), 0);
  p.nivelesBarco.venganza = 8;
  assert.equal(topeHabilidad(p, 'venganza', 0), 2);
  assert.ok(subirHabilidad(p, 'venganza', i));
  assert.deepEqual(miembroBarco(p, 'venganza').habilidades, [0, 1, 0]);
});
