// Persia, China, Mesopotamia, Celtas y Piratas: cada personaje hace lo que dice su texto.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { FRENESI_MAX, actuar, crearBatalla, empezarTurno, type Batalla, type Evento, type Miembro, type Unidad } from './combate.ts';
import { CAMPANA } from './campana.ts';
import { HEROES } from './heroes.ts';
import { estadisticas } from './progresion.ts';

const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel }));
// Con 0,5 no sale ningún crítico ni ninguna probabilidad, y el daño no varía. Con 0 salen todos.
const SIN_SUERTE = () => 0.5, CON_SUERTE = () => 0;
const bat = (a: string, b: string, rnd = SIN_SUERTE, nivel = 1) => {
  const x = crearBatalla(eq(a, nivel), eq(b, nivel), rnd);
  for (const u of x.unidades) u.barra = 0;
  return x;
};
/** `u` actúa ya, aunque no le toque ni tenga la habilidad lista. */
const usa = (b: Batalla, u: Unidad, habilidad: number, objetivo: Unidad): Evento[] => {
  b.activa = u;
  u.recargas = u.recargas.map(() => 0);
  return actuar(b, habilidad, objetivo);
};
const golpes = (ev: Evento[], de: Unidad) => ev.filter((e) => e.tipo === 'golpe' && e.de === de.n).map((e) => (e.tipo === 'golpe' ? e.cantidad : 0));
/** Daño del primer golpe del primero de `a` al último de `b`. `prepara` deja la batalla como haga falta. */
const golpe = (a: string, b: string, habilidad = 0, prepara?: (us: Unidad[]) => void) => {
  const x = bat(a, b);
  prepara?.(x.unidades);
  return golpes(usa(x, x.unidades[0], habilidad, x.unidades.at(-1)!), x.unidades[0])[0];
};
const cerca = (x: number, y: number, que: string) => assert.ok(Math.abs(x / y - 1) < 0.02, `${que}: ${x} frente a ${y}`);
const asiste = (ev: Evento[], u: Unidad) => ev.some((e) => e.tipo === 'habilidad' && e.u === u.n && e.nombre === 'Asistencia');

test('las seis batallas nuevas van al final de la campaña y sacan a los treinta personajes', () => {
  const nuevas = CAMPANA.slice(20);
  assert.equal(nuevas.length, 6);
  const ids = Object.keys(HEROES);
  assert.deepEqual([...new Set(nuevas.flatMap((x) => x.enemigos))].sort(), ids.slice(ids.indexOf('ciro')).sort());
  for (const etiqueta of ['Persia', 'Mesopotamia', 'Celtas', 'Piratas'] as const) assert.equal(ids.filter((id) => HEROES[id].etiquetas.includes(etiqueta)).length, 6);
  assert.deepEqual(HEROES.chingshih.etiquetas, ['Edad Moderna', 'China', 'Piratas']);
  assert.deepEqual(HEROES.anahita.etiquetas, ['Deidad', 'Persia']);
  assert.deepEqual(HEROES.artemisia.etiquetas, ['Antigüedad', 'Grecia', 'Persia']);
});

test('Persia: vuelven de la muerte y se crecen mientras son muchos', () => {
  // Ciro: 10 % de vida a los suyos y un 4 % de daño por cada otro persa en pie.
  let b = bat('ciro inmortal aquiles', 'hercules');
  let [ciro, inmortal, aquiles, hercules] = b.unidades;
  assert.deepEqual([ciro.vidaMax, inmortal.vidaMax, aquiles.vidaMax], [1100, 1595, 900]);
  const deArtemisia = (equipo: string) => { const x = bat(equipo, 'hercules'); return golpes(usa(x, x.unidades[1], 0, x.unidades.at(-1)!), x.unidades[1])[0]; };
  cerca(deArtemisia('ciro artemisia inmortal') / deArtemisia('ciro artemisia aquiles'), 1.08 / 1.04, 'Rey de reyes');
  // Cilindro de Ciro limpia a todos y da Égida a los de Persia.
  for (const u of [ciro, inmortal, aquiles]) u.efectos = { veneno: 2, marca: 2 };
  usa(b, ciro, 1, ciro);
  assert.deepEqual([ciro.efectos, inmortal.efectos, aquiles.efectos], [{ egida: 2 }, { egida: 2 }, {}]);
  // El Inmortal vuelve una sola vez, con el 30 % de su vida.
  inmortal.vida = 1;
  assert.ok(usa(b, hercules, 0, inmortal).some((e) => e.tipo === 'revive' && e.a === inmortal.n));
  assert.equal(inmortal.vida, Math.round(1595 * 0.3));
  inmortal.vida = 1;
  usa(b, hercules, 0, inmortal);
  assert.equal(inmortal.vida, 0);
  usa(b, ciro, 0, hercules);
  b = bat('inmortal', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[0]);
  assert.deepEqual(b.unidades[0].efectos, { provocacion: 2, egida: 2 });

  // Jerjes aturde al que está peor que él, y cada aliado caído adelanta a los demás persas.
  b = bat('jerjes artemisia aquiles', 'hercules leonidas');
  const [jerjes, artemisia, aq, herc, leonidas] = b.unidades;
  usa(b, jerjes, 1, herc);
  assert.equal(herc.efectos.aturdimiento, 1);
  jerjes.vida = 1;
  usa(b, jerjes, 1, leonidas);
  assert.equal(leonidas.efectos.aturdimiento, undefined);
  jerjes.barra = 0; aq.vida = 1;
  usa(b, leonidas, 0, aq);
  assert.deepEqual([aq.vida, jerjes.barra, artemisia.barra], [0, 15, 15]);
  // Artemisia: Brecha con el Espolón y un 25 % más a los griegos. Leónidas y el Legionario tienen la misma defensa.
  usa(b, artemisia, 1, herc);
  assert.equal(herc.efectos.brecha, 2);
  cerca(golpe('artemisia', 'leonidas') / golpe('artemisia', 'legionario'), 1.25, 'Salamina');

  // Rostam: ni Veneno ni Brecha, y su maza le devuelve vida.
  b = bat('rostam', 'medusa artemisia');
  const [rostam, medusa, art] = b.unidades;
  usa(b, medusa, 0, rostam);
  usa(b, art, 1, rostam);
  assert.deepEqual(rostam.efectos, {});
  rostam.vida = 500;
  usa(b, rostam, 1, medusa);
  assert.equal(rostam.vida, 600);

  // Anahita: cura, devuelve a la vida al caído con más ataque y da Égida a todo el que vuelve.
  b = bat('anahita aquiles inmortal hercules', 'leonidas');
  const [anahita, aq2, inm, herc2, leo] = b.unidades;
  aq2.vida = 0; herc2.vida = 0; inm.vida = 1;
  usa(b, anahita, 1, anahita);
  assert.equal(inm.vida, 1 + Math.round(1450 * 0.3));
  usa(b, anahita, 2, anahita);
  assert.deepEqual([aq2.vida, aq2.efectos.egida, herc2.vida], [270, 2, 0]);
  herc2.vida = 1500; anahita.vida = aq2.vida = 1;
  usa(b, anahita, 2, anahita);
  assert.deepEqual([anahita.vida, aq2.vida], [1 + Math.round(1050 * 0.15), 136]);
  inm.vida = 1;
  usa(b, leo, 0, inm);
  assert.deepEqual([inm.vida, inm.efectos.egida], [435, 2]);
});

test('China: los aliados asisten con su básico', () => {
  // Sun Tzu marca y manda asistir al aliado con más ataque. Guan Yu pega un 30 % más cuando asiste, y la Marca otro 25 %.
  let b = bat('suntzu guanyu mulan', 'hercules');
  let [suntzu, guanyu, mulan, hercules] = b.unidades;
  let ev = usa(b, suntzu, 1, hercules);
  assert.ok(asiste(ev, guanyu) && !asiste(ev, mulan));
  assert.equal(hercules.efectos.marca, 2);
  cerca(golpes(ev, guanyu)[0], 290 * 1.3 * 1.25 * 100 / 170, 'asistencia de Guan Yu');
  // Dragón Verde: asiste otro aliado, y Mulan gana barra tanto si asiste como si la asisten.
  b = bat('guanyu mulan', 'hercules');
  [guanyu, mulan, hercules] = b.unidades;
  ev = usa(b, guanyu, 1, hercules);
  assert.ok(asiste(ev, mulan));
  assert.equal(mulan.barra, 15);
  // El arte de la guerra: solo con Sun Tzu de líder, solo a los de China y solo con suerte.
  b = bat('suntzu mulan aquiles', 'hercules', CON_SUERTE);
  [suntzu, mulan, , hercules] = b.unidades;
  assert.ok(asiste(usa(b, mulan, 0, hercules), suntzu));
  assert.equal(mulan.barra, 15);
  assert.ok(!usa(b, b.unidades[2], 0, hercules).some((e) => e.tipo === 'habilidad'));
  b = bat('suntzu mulan', 'hercules');
  assert.ok(!usa(b, b.unidades[1], 0, b.unidades[2]).some((e) => e.tipo === 'habilidad'));
  // Un aturdido no asiste.
  b = bat('guanyu mulan', 'hercules');
  b.unidades[1].efectos.aturdimiento = 1;
  assert.equal(usa(b, b.unidades[0], 1, b.unidades[2]).filter((e) => e.tipo === 'golpe').length, 1);
  // Por su padre da Égida a Mulan.
  b = bat('mulan', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[0].efectos.egida, 2);

  // Sun Wukong: su bastón retrasa, y con suerte su básico golpea dos veces.
  b = bat('wukong', 'hercules');
  b.unidades[1].barra = 50;
  assert.equal(golpes(usa(b, b.unidades[0], 0, b.unidades[1]), b.unidades[0]).length, 1);
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[1].barra, 20);
  b = bat('wukong', 'hercules', CON_SUERTE);
  assert.equal(golpes(usa(b, b.unidades[0], 0, b.unidades[1]), b.unidades[0]).length, 2);

  // Nüwa cura y repone protección, y quien asiste recupera un 5 %. En el nivel 13 ya hay protección.
  b = bat('nuwa guanyu mulan', 'hercules', SIN_SUERTE, 13);
  const [nuwa, gy, mu, herc] = b.unidades;
  mu.vida = 1; mu.proteccion = 0;
  usa(b, nuwa, 1, nuwa);
  const aguante = mu.vidaMax + mu.proteccionMax;
  assert.deepEqual([mu.vida, mu.proteccion], [1 + Math.round(aguante * 0.15), Math.round(mu.proteccionMax * 0.1)]);
  const antes = mu.vida;
  usa(b, gy, 1, herc);
  assert.equal(mu.vida, antes + Math.round(aguante * 0.05));

  // Guerrero de terracota: con suerte, otro de China devuelve el golpe. Su guardia provoca y repone protección.
  b = bat('terracota guanyu aquiles', 'leonidas', CON_SUERTE, 13);
  const [terracota, gy2, , leo] = b.unidades;
  ev = usa(b, leo, 0, terracota);
  assert.ok(asiste(ev, gy2));
  assert.equal(golpes(ev, gy2).length, 1);
  terracota.proteccion = 0;
  usa(b, terracota, 1, terracota);
  assert.deepEqual([terracota.efectos.provocacion, terracota.proteccion], [2, Math.round(terracota.proteccionMax * 0.3)]);
});

test('Mesopotamia: devuelven el daño y los efectos negativos', () => {
  // Gilgamesh: 10 % de ataque a los suyos, que devuelven el 20 % del daño. A los de fuera, nada.
  let b = bat('gilgamesh enkidu aquiles', 'hercules');
  const [gilgamesh, enkidu, aquiles, hercules] = b.unidades;
  assert.deepEqual([Math.round(gilgamesh.ataque), aquiles.ataque], [Math.round(285 * 1.1), 330]);
  let ev = usa(b, hercules, 0, enkidu);
  assert.equal(hercules.vida, 1500 - Math.round(golpes(ev, hercules)[0] * 0.2));
  hercules.vida = 1500;
  usa(b, hercules, 0, aquiles);
  assert.equal(hercules.vida, 1500);
  // Gilgamesh y Enkidu se refuerzan mientras los dos sigan en pie.
  const sinEnkidu = (us: Unidad[]) => { us[1].vida = 0; };
  cerca(golpe('gilgamesh enkidu', 'hercules') / golpe('gilgamesh enkidu', 'hercules', 0, sinEnkidu), 1.2, 'Amigo del alma');
  const aEnkidu = (prepara?: (us: Unidad[]) => void) => golpe('hercules', 'gilgamesh enkidu', 0, prepara);
  cerca(aEnkidu() / aEnkidu((us) => { us[1].vida = 0; }), 0.8, 'Hermano de armas');
  // Toro del Cielo: 160 %, o 200 % a una Deidad.
  cerca(golpe('gilgamesh', 'hercules', 1) / golpe('gilgamesh', 'hercules'), 1.6, 'Toro del Cielo');
  cerca(golpe('gilgamesh', 'thor', 1) / golpe('gilgamesh', 'thor'), 2, 'Toro del Cielo a una Deidad');
  usa(b, enkidu, 1, enkidu);
  assert.equal(enkidu.efectos.provocacion, 2);

  // Hammurabi: el Veneno, la Brecha y la Marca vuelven a quien los pone a un mesopotámico. El aturdimiento, no.
  b = bat('hammurabi enkidu aquiles', 'medusa artemisia');
  const [hammurabi, enk, aq, medusa, artemisia] = b.unidades;
  usa(b, medusa, 0, enk);
  assert.deepEqual([enk.efectos.veneno, medusa.efectos.veneno], [2, 2]);
  usa(b, artemisia, 1, aq);
  assert.deepEqual([aq.efectos.brecha, artemisia.efectos.brecha], [2, undefined]);
  usa(b, medusa, 1, enk);
  assert.deepEqual([enk.efectos.aturdimiento, medusa.efectos.aturdimiento], [1, undefined]);
  // Código de Hammurabi: Égida a todos, y los suyos quedan limpios.
  aq.efectos = { veneno: 2 };
  usa(b, hammurabi, 1, hammurabi);
  assert.deepEqual([enk.efectos, aq.efectos, hammurabi.efectos], [{ egida: 2 }, { veneno: 2, egida: 2 }, { egida: 2 }]);

  // Enheduanna cura a los dos más heridos y, al empezar su turno, a Deidades y mesopotámicos.
  b = bat('enheduanna thor enkidu aquiles', 'hercules');
  const [enheduanna, thor, enk2, aq2] = b.unidades;
  thor.vida = 1; enk2.vida = 2; aq2.vida = 800;
  usa(b, enheduanna, 1, enheduanna);
  assert.deepEqual([thor.vida, enk2.vida, aq2.vida], [1 + Math.round(950 * 0.25), 2 + 375, 800]);
  thor.vida = enk2.vida = 1; enheduanna.barra = 99;
  empezarTurno(b);
  assert.equal(b.activa, enheduanna);
  assert.deepEqual([thor.vida, enk2.vida, aq2.vida], [1 + 48, 1 + 75, 800]);

  // Ishtar vuelve al enemigo contra el suyo con menos vida; si está solo, le pega ella. Su básico retrasa.
  b = bat('ishtar', 'aquiles juana hercules');
  const [ishtar, aq3, juana, herc] = b.unidades;
  juana.vida = 500;
  ev = usa(b, ishtar, 1, aq3);
  assert.deepEqual([golpes(ev, aq3).length, golpes(ev, ishtar).length, juana.vida < 500, herc.vida], [1, 0, true, 1500]);
  herc.barra = 50;
  usa(b, ishtar, 0, herc);
  assert.equal(herc.barra, 40);
  cerca(golpe('ishtar', 'hercules', 1) / golpe('ishtar', 'hercules'), 1.3 / 0.9, 'Hechizo a un enemigo solo');

  // Marduk: un 10 % más por cada efecto negativo, y los siete vientos golpean a todos.
  cerca(golpe('marduk', 'hercules', 0, (us) => { us[1].efectos = { veneno: 2, aturdimiento: 1, egida: 2 }; }) /
    golpe('marduk', 'hercules', 0, (us) => { us[1].efectos = { egida: 2 }; }), 1.2, 'Tabla de los destinos');
  b = bat('marduk', 'aquiles juana hercules');
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[0]), b.unidades[0]).length, 3);
});

test('Celtas: el Frenesí se acumula, no caduca y no se puede quitar', () => {
  // Boudica: los Celtas ganan Frenesí al empezar su turno, y su carro da otro a cada uno.
  let b = bat('boudica druida aquiles', 'hercules loki');
  const [boudica, druida, aquiles, hercules, loki] = b.unidades;
  boudica.barra = 99;
  empezarTurno(b);
  assert.equal(b.activa, boudica);
  actuar(b, 1, hercules);
  assert.deepEqual([boudica.efectos.frenesi, druida.efectos.frenesi, aquiles.efectos.frenesi], [2, 1, undefined]);
  aquiles.barra = 99;
  empezarTurno(b);
  assert.equal(aquiles.efectos.frenesi, undefined);
  // Ni caduca, ni pasa del máximo, ni lo quita Loki.
  for (let i = 0; i < 8; i++) { hercules.vida = 1500; usa(b, boudica, 1, hercules); }
  assert.equal(boudica.efectos.frenesi, FRENESI_MAX);
  boudica.efectos.furia = 2;
  usa(b, loki, 1, boudica);
  assert.deepEqual(boudica.efectos, { frenesi: FRENESI_MAX });
  cerca(golpe('boudica', 'hercules', 0, (us) => { us[0].efectos.frenesi = 5; }) / golpe('boudica', 'hercules'), 1.3, 'Frenesí');
  // Muérdago cura y da Frenesí; el roble cura un 1 % por cada Frenesí a los Celtas.
  aquiles.vida = 1;
  usa(b, druida, 1, druida);
  assert.deepEqual([aquiles.vida, aquiles.efectos.frenesi], [271, 1]);
  boudica.vida = aquiles.vida = 100; druida.barra = 99;
  empezarTurno(b);
  assert.equal(b.activa, druida);
  assert.deepEqual([boudica.vida, aquiles.vida], [100 + Math.round(950 * 0.05), 100]);

  // Vercingétorix: cada golpe le da Frenesí, que le sube la defensa; Alesia provoca y da 2.
  b = bat('vercingetorix', 'aquiles');
  const [vercingetorix, aq] = b.unidades;
  const primero = golpes(usa(b, aq, 0, vercingetorix), aq)[0];
  assert.equal(vercingetorix.efectos.frenesi, 1);
  usa(b, vercingetorix, 1, vercingetorix);
  assert.deepEqual(vercingetorix.efectos, { frenesi: 3, provocacion: 2 });
  cerca(golpes(usa(b, aq, 0, vercingetorix), aq)[0] / primero, 168 / 180, 'Rey de los guerreros');

  // Cú Chulainn: el ríastrad lo lleva al máximo una sola vez, y la Gáe Bulg crece con el Frenesí.
  b = bat('cuchulainn', 'hercules');
  const [cuchulainn, herc] = b.unidades;
  cuchulainn.vida = 460;
  usa(b, herc, 0, cuchulainn);
  assert.deepEqual([cuchulainn.efectos.frenesi, cuchulainn.unaVez], [FRENESI_MAX, false]);
  cerca(golpe('cuchulainn', 'hercules', 1, (us) => { us[0].efectos.frenesi = 5; }) / golpe('cuchulainn', 'hercules', 0, (us) => { us[0].efectos.frenesi = 5; }), 2.5, 'Gáe Bulg');

  // Morrigan: Frenesí a los Celtas con cada caído, del bando que sea, y aturde cuando tiene 3 o más.
  b = bat('morrigan boudica aquiles', 'hercules juana');
  const [morrigan, bou, aq2, herc2, juana] = b.unidades;
  usa(b, morrigan, 1, herc2);
  assert.deepEqual([herc2.efectos.marca, herc2.efectos.aturdimiento], [2, undefined]);
  aq2.vida = 1;
  usa(b, herc2, 0, aq2);
  juana.vida = 1; juana.unaVez = false;
  usa(b, bou, 0, juana);
  assert.deepEqual([morrigan.efectos.frenesi, bou.efectos.frenesi], [2, 2]);
  morrigan.efectos.frenesi = 3;
  usa(b, morrigan, 1, herc2);
  assert.equal(herc2.efectos.aturdimiento, 1);

  // Merlín adelanta al líder y reparte Frenesí a los Celtas y Furia a los demás.
  b = crearBatalla(eq('arturo merlin boudica'), eq('hercules'), CON_SUERTE);
  const [arturo, merlin, bou2] = b.unidades;
  assert.deepEqual([arturo.barra, merlin.barra], [50, 0]);
  usa(b, merlin, 1, merlin);
  assert.deepEqual([arturo.efectos, merlin.efectos, bou2.efectos], [{ furia: 2 }, { frenesi: 2 }, { frenesi: 2 }]);
});

test('Piratas: roban vida, protección, barra de turno y efectos', () => {
  // Ching Shih: 10 % de ataque y un 25 % del daño de vuelta a los Piratas; Barbanegra suma su 20 %.
  let b = bat('chingshih barbanegra aquiles', 'hercules leonidas', SIN_SUERTE, 13);
  const [chingshih, barbanegra, aquiles, hercules, leonidas] = b.unidades;
  cerca(barbanegra.ataque, estadisticas(HEROES.barbanegra, { nivel: 13 }).ataque * 1.1, 'ataque de Barbanegra');
  barbanegra.vida = aquiles.vida = 1;
  let ev = usa(b, barbanegra, 0, hercules);
  assert.equal(barbanegra.vida, 1 + Math.round(golpes(ev, barbanegra)[0] * 0.45));
  usa(b, aquiles, 0, hercules);
  assert.equal(aquiles.vida, 1);
  // Con la vida entera, el botín repone protección.
  barbanegra.vida = barbanegra.vidaMax; barbanegra.proteccion = 0;
  ev = usa(b, barbanegra, 0, hercules);
  assert.equal(barbanegra.proteccion, Math.round(golpes(ev, barbanegra)[0] * 0.45));
  // Ley de la flota: Furia a los Piratas y barra robada al enemigo más rápido (a igual velocidad, el primero). Mechas encendidas roba otro 25 %.
  for (const u of b.unidades) u.barra = 50;
  chingshih.barra = barbanegra.barra = 0;
  usa(b, chingshih, 1, chingshih);
  assert.deepEqual([chingshih.efectos.furia, barbanegra.efectos.furia, aquiles.efectos.furia], [2, 2, undefined]);
  assert.deepEqual([chingshih.barra, hercules.barra, leonidas.barra], [20, 30, 50]);
  usa(b, barbanegra, 1, hercules);
  assert.deepEqual([barbanegra.barra, hercules.barra], [25, 5]);

  // Anne Bonny: 20 % de crítico, barra robada con cada uno y un efecto positivo robado con su especial.
  b = bat('bonny', 'hercules', CON_SUERTE);
  const [bonny, herc] = b.unidades;
  assert.equal(bonny.critico, 0.2);
  herc.barra = 50;
  usa(b, bonny, 0, herc);
  assert.deepEqual([bonny.barra, herc.barra], [15, 35]);
  b = bat('bonny', 'hercules');
  b.unidades[1].efectos = { provocacion: 2, egida: 2, veneno: 2 };
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[0].efectos, b.unidades[1].efectos], [{ provocacion: 2 }, { egida: 2, veneno: 2 }]);

  // Drake: los brulotes envenenan a todos, y pega un 20 % más a los de España. El Cid y el Legionario tienen la misma defensa.
  b = bat('drake', 'hercules juana');
  usa(b, b.unidades[0], 1, b.unidades[0]);
  assert.deepEqual([b.unidades[1].efectos.veneno, b.unidades[2].efectos.veneno], [2, 2]);
  cerca(golpe('drake', 'cid') / golpe('drake', 'legionario'), 1.2, 'El Draque');

  // Grace O'Malley: su básico le devuelve la mitad del daño, y al provocar roba barra a cada enemigo.
  b = bat('grace', 'hercules juana');
  const [grace, herc2, juana] = b.unidades;
  grace.vida = 1;
  ev = usa(b, grace, 0, herc2);
  assert.equal(grace.vida, 1 + Math.round(golpes(ev, grace)[0] / 2));
  herc2.barra = juana.barra = 50;
  usa(b, grace, 1, grace);
  assert.deepEqual([grace.efectos.provocacion, grace.barra, herc2.barra, juana.barra], [2, 20, 40, 40]);

  // Matasanos: cura al más herido y algo a los demás Piratas, y reparte botín con cada enemigo caído.
  b = bat('matasanos grace aquiles bonny', 'hercules');
  const [matasanos, gr, aq, bo, herc3] = b.unidades;
  gr.vida = 1; aq.vida = bo.vida = 100;
  usa(b, matasanos, 1, matasanos);
  assert.deepEqual([gr.vida, aq.vida, bo.vida], [1 + Math.round(1450 * 0.35), 100, 100 + 132]);
  gr.vida = aq.vida = 100; herc3.vida = 1;
  usa(b, aq, 0, herc3);
  assert.deepEqual([gr.vida, aq.vida], [245, 100]);
});
