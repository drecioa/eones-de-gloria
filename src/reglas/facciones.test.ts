// Persia, China, Mesopotamia, Celtas y Piratas: cada personaje hace lo que dice su texto.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { FRENESI_MAX, actuar, crearBatalla, empezarTurno, porAtaque, separar, type Batalla, type Evento, type Miembro, type Unidad } from './combate.ts';
import { CAMPANA } from './campana.ts';
import { HEROES } from './heroes.ts';
import { estadisticas } from './progresion.ts';
import { reglasDe } from './habilidades.ts';

// Aquí se prueban las pasivas y las especiales: con básicas que solo golpean, lo que se mide es suyo. Las básicas se prueban en habilidades.test.ts.
for (const h of Object.values(HEROES)) if (!h.cura) h.basica.plantilla = '{obj.dano:100} % de daño a un enemigo.';

// Con las habilidades al nivel 6, el que dice lo que hacen cuando están completas.
const SEIS = Array<number>(6).fill(6);
const eq = (ids: string, nivel = 1): Miembro[] => ids.split(' ').map((id) => ({ id, nivel, habilidades: SEIS }));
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
  const nuevas = CAMPANA.slice(20, 26);
  assert.equal(nuevas.length, 6);
  const ids = Object.keys(HEROES);
  assert.deepEqual([...new Set(nuevas.flatMap((x) => x.enemigos))].sort(), ids.slice(ids.indexOf('ciro'), ids.indexOf('balduino')).sort());
  for (const etiqueta of ['Persia', 'Mesopotamia', 'Celtas', 'Piratas'] as const) assert.equal(ids.filter((id) => HEROES[id].etiquetas.includes(etiqueta)).length, etiqueta === 'Piratas' ? 7 : 6);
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
  // Cilindro de Ciro limpia a todos y da Bendición a los de Persia.
  for (const u of [ciro, inmortal, aquiles]) u.efectos = { veneno: 2, marca: 2 };
  usa(b, ciro, 1, ciro);
  assert.deepEqual([ciro.efectos, inmortal.efectos, aquiles.efectos], [{ bendicion: 2 }, { bendicion: 2 }, {}]);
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
  assert.deepEqual(b.unidades[0].efectos, { provocacion: 2, regeneracion: 3 });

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
  const [maza] = golpes(usa(b, rostam, 1, medusa), rostam);
  assert.equal(rostam.vida, 500 + Math.round(maza * 0.35));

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
  // Por su padre da Presagio a Mulan.
  b = bat('mulan', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[0].efectos.presagio, 2);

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
  // Toro del Cielo: 150 %, o 200 % a una Deidad.
  cerca(golpe('gilgamesh', 'hercules', 1) / golpe('gilgamesh', 'hercules'), 1.5, 'Toro del Cielo');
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
  // Código de Hammurabi: Represalia a todos, y los suyos quedan limpios y con Égida.
  aq.efectos = { veneno: 2 };
  usa(b, hammurabi, 1, hammurabi);
  assert.deepEqual([enk.efectos, aq.efectos, hammurabi.efectos], [{ represalia: 1, egida: 2 }, { veneno: 2, represalia: 1 }, { represalia: 1, egida: 2 }]);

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
  cerca(golpe('ishtar', 'hercules', 1) / golpe('ishtar', 'hercules'), 1.3, 'Hechizo a un enemigo solo');

  // Marduk: un 10 % más por cada efecto negativo, y los siete vientos golpean a todos y uno, además, a otro al azar.
  cerca(golpe('marduk', 'hercules', 0, (us) => { us[1].efectos = { veneno: 2, aturdimiento: 1, egida: 2 }; }) /
    golpe('marduk', 'hercules', 0, (us) => { us[1].efectos = { egida: 2 }; }), 1.2, 'Tabla de los destinos');
  b = bat('marduk', 'aquiles juana hercules');
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[0]), b.unidades[0]).length, 4);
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
  assert.equal(loki.efectos.frenesi, undefined);
  assert.equal(loki.efectos.furia, 2);
  delete boudica.efectos.furia;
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
  assert.deepEqual([herc2.efectos.condena, herc2.efectos.aturdimiento], [2, undefined]);
  aq2.vida = 1;
  usa(b, herc2, 0, aq2);
  juana.vida = 1; juana.unaVez = false;
  usa(b, bou, 0, juana);
  assert.deepEqual([morrigan.efectos.frenesi, bou.efectos.frenesi], [2, 2]);
  morrigan.efectos.frenesi = 3;
  usa(b, morrigan, 1, herc2);
  assert.equal(herc2.efectos.aturdimiento, 1);

  // Merlín adelanta al líder y reparte Frenesí a los Celtas y Acierto a los demás.
  b = crearBatalla(eq('arturo merlin boudica'), eq('hercules'), CON_SUERTE);
  const [arturo, merlin, bou2] = b.unidades;
  assert.deepEqual([arturo.barra, merlin.barra], [50, 0]);
  usa(b, merlin, 1, merlin);
  assert.deepEqual([arturo.efectos, merlin.efectos, bou2.efectos], [{ furia: 2, acierto: 2 }, { furia: 1, frenesi: 2 }, { frenesi: 2 }]);
});

test('Piratas: roban vida, protección, medidor de turno y efectos', () => {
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

  // Drake: los brulotes queman a todos, y pega un 20 % más a los de España. El Cid y el Legionario tienen la misma defensa.
  b = bat('drake', 'hercules juana');
  usa(b, b.unidades[0], 1, b.unidades[0]);
  assert.deepEqual([b.unidades[1].efectos.quemadura, b.unidades[2].efectos.quemadura], [2, 2]);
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

// Cruzados, Alemania, Bizantinos y Rusia.
const turnoDe = (b: Batalla, u: Unidad): Evento[] => { b.activa = null; for (const x of b.unidades) x.barra = x === u ? 100 : 0; return empezarTurno(b); };
const con = (b: Batalla, id: string) => b.unidades.find((u) => u.heroe.id === id)!;

test('las cinco batallas de los imperios van al final de la campaña y sacan a los veintitrés personajes', () => {
  const nuevas = CAMPANA.slice(26, 31);
  assert.equal(nuevas.length, 5);
  const ids = Object.keys(HEROES), salen = new Set(nuevas.flatMap((x) => x.enemigos));
  assert.deepEqual(ids.slice(ids.indexOf('balduino'), ids.indexOf('lincoln')).filter((id) => !salen.has(id)), []);
  const cuantos = (etiqueta: string) => ids.filter((id) => (HEROES[id].etiquetas as string[]).includes(etiqueta)).length;
  assert.deepEqual(['Cruzados', 'Alemania', 'Bizantinos', 'Rusia', 'Imperio Romano'].map(cuantos), [7, 7, 6, 6, 5]);
  assert.deepEqual(HEROES.templario.etiquetas, ['Edad Media', 'Cruzados']);
  assert.deepEqual(HEROES.teutonico.etiquetas, ['Edad Media', 'Cruzados', 'Alemania']);
  assert.deepEqual(HEROES.constantino.etiquetas, ['Antigüedad', 'Imperio Romano', 'Bizantinos']);
  assert.deepEqual(HEROES.varego.etiquetas, ['Edad Media', 'Nórdicos', 'Bizantinos']);
  assert.deepEqual(HEROES.guillermo.etiquetas, ['Edad Contemporánea', 'Alemania', 'Guerras Mundiales']);
});

test('Cruzados: se cubren con Égida y pegan más mientras la llevan', () => {
  // Balduino: vida para los Cruzados, y un 15 % más de daño con Égida.
  let b = bat('balduino ricardo aquiles', 'hercules');
  let [bal, ric, aqu, her] = b.unidades;
  assert.equal(ric.vidaMax, Math.round(estadisticas(HEROES.ricardo, { nivel: 1 }).vida * 1.1));
  assert.equal(aqu.vidaMax, estadisticas(HEROES.aquiles, { nivel: 1 }).vida);
  const sin = golpes(usa(b, ric, 0, her), ric)[0];
  ric.efectos.egida = 2;
  cerca(golpes(usa(b, ric, 0, her), ric)[0], sin * 1.15, 'Rey leproso');
  usa(b, bal, 1, her);
  assert.deepEqual([bal, ric, aqu].map((u) => u.efectos.bendicion), [2, 2, 2]);
  assert.deepEqual([bal.barra, ric.barra, aqu.barra], [15, 15, 0]);

  // Godofredo: golpea, provoca y se cubre; con él en pie los demás Cruzados reciben un 10 % menos.
  b = bat('godofredo', 'hercules');
  const ev = usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(golpes(ev, b.unidades[0]).length, 1);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[0].efectos.egida], [2, 2]);
  cerca(golpe('hercules', 'godofredo ricardo'), golpe('hercules', 'ricardo') * 0.9, 'Defensor del Santo Sepulcro');
  cerca(golpe('hercules', 'godofredo aquiles'), golpe('hercules', 'aquiles'), 'solo a los Cruzados');

  // Molay: Quemadura y Condena, y al caer maldice a los dos enemigos con más ataque.
  b = bat('molay', 'hercules aquiles medusa');
  const [mol, h2, a2, m2] = b.unidades;
  usa(b, mol, 1, h2);
  assert.deepEqual([h2.efectos.quemadura, h2.efectos.condena], [3, 2]);
  mol.vida = 1;
  usa(b, h2, 0, mol);
  assert.deepEqual([a2.efectos.marca, a2.efectos.veneno, m2.efectos.marca, m2.efectos.veneno], [3, 3, 3, 3]);
  assert.equal(h2.efectos.marca, undefined);

  // Ricardo: sus críticos quitan los efectos positivos, y su carga le da Regeneración.
  b = bat('ricardo', 'hercules', CON_SUERTE);
  b.unidades[1].efectos.egida = 2;
  usa(b, b.unidades[0], 0, b.unidades[1]);
  assert.equal(b.unidades[1].efectos.egida, undefined);
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[0].efectos.regeneracion, 2);

  // Hospitalario: cura y cubre al más herido, y en su turno cura a los Cruzados con Égida.
  b = bat('hospitalario ricardo templario', 'hercules');
  const [hos, r3, t3] = b.unidades;
  r3.vida = 100; t3.vida = 500;
  usa(b, hos, 1, b.unidades[3]);
  assert.equal(r3.vida, 100 + Math.round(r3.vidaMax * 0.3));
  assert.equal(r3.efectos.egida, 2);
  const antes = [r3.vida, t3.vida];
  turnoDe(b, hos);
  assert.deepEqual([r3.vida, t3.vida], [antes[0] + Math.round(r3.vidaMax * 0.05), antes[1]]);
});

test('Alemania: abren Brecha y castigan a quien la lleva', () => {
  // Guillermo: 10 % de ataque, y un 15 % más contra la Brecha.
  const conBrecha = (us: Unidad[]) => { us.at(-1)!.efectos.brecha = 2; };
  cerca(golpe('federico guillermo', 'hercules'), golpe('federico', 'hercules'), 'sin Guillermo de líder no hay nada');
  let b = bat('guillermo federico', 'hercules medusa');
  cerca(golpes(usa(b, b.unidades[1], 0, b.unidades[3]), b.unidades[1])[0], golpe('federico', 'medusa') * 1.1, 'Un lugar bajo el sol');
  b.unidades[3].efectos.brecha = 2;
  b.unidades[3].vida = b.unidades[3].vidaMax;
  cerca(golpes(usa(b, b.unidades[1], 0, b.unidades[3]), b.unidades[1])[0], golpe('federico', 'medusa', 0, conBrecha) * 1.1 * 1.15, 'contra la Brecha');
  b = bat('guillermo', 'hercules medusa');
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]).length, 2);
  assert.deepEqual([b.unidades[1].efectos.brecha, b.unidades[2].efectos.brecha], [2, 2]);

  // Bismarck: aturde a quien ya tenía Brecha, y quien la lleva le pega menos.
  b = bat('bismarck', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[1].efectos.brecha, b.unidades[1].efectos.aturdimiento], [2, undefined]);
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[1].efectos.aturdimiento, 1);
  cerca(golpe('hercules', 'bismarck', 0, (us) => { us[0].efectos.brecha = 2; }), golpe('hercules', 'bismarck') * 0.7, 'Canciller de Hierro');

  // El bastonazo de Federico da todo su daño al mismo enemigo.
  b = bat('federico', 'hercules medusa');
  assert.deepEqual(usa(b, b.unidades[0], 0, b.unidades[1]).flatMap((e) => (e.tipo === 'golpe' && e.de === 0 ? [e.a] : [])), [1]);

  // Federico: en la especial, el segundo golpe va al que menos vida tenga de los demás, y gana barra.
  b = bat('federico', 'hercules medusa isis');
  b.unidades[3].vida = 300;
  const ev = usa(b, b.unidades[0], 1, b.unidades[1]).filter((e) => e.tipo === 'golpe');
  assert.deepEqual(ev.map((e) => e.tipo === 'golpe' && e.a), [1, 3]);
  assert.equal(b.unidades[0].barra, 20);

  // El Barón Rojo: su Picado hiere a todos, y cada derribo le da Furia y barra.
  b = bat('baronrojo', 'hercules medusa');
  b.unidades[1].efectos.provocacion = 2;
  b.unidades[2].vida = 1;
  const picado = usa(b, b.unidades[0], 1, b.unidades[1]).filter((e) => e.tipo === 'golpe');
  assert.deepEqual(picado.map((e) => e.tipo === 'golpe' && e.a), [1, 2]);
  assert.equal(b.unidades[2].vida, 0);
  assert.deepEqual([b.unidades[0].efectos.furia, b.unidades[0].barra], [2, 30]);
  usa(b, b.unidades[0], 0, b.unidades[1]);
  assert.equal(b.unidades[0].barra, 30, 'sin derribo no hay premio');

  // Hildegarda: cura y limpia, y en su turno cura a los de Alemania.
  b = bat('hildegarda federico aquiles', 'hercules');
  const [hil, fed, aqu] = b.unidades;
  fed.vida = 100; fed.efectos.veneno = 2; aqu.vida = 400;
  usa(b, hil, 1, b.unidades[3]);
  assert.deepEqual([fed.vida, fed.efectos.veneno], [100 + Math.round(fed.vidaMax * 0.3), undefined]);
  const antes = [fed.vida, aqu.vida];
  turnoDe(b, hil);
  assert.deepEqual([fed.vida, aqu.vida], [antes[0] + Math.round(fed.vidaMax * 0.04), antes[1]]);

  // El caballero teutónico: Brecha a quien lo golpea y al enemigo con más ataque.
  b = bat('teutonico', 'hercules aquiles');
  usa(b, b.unidades[1], 0, b.unidades[0]);
  assert.equal(b.unidades[1].efectos.brecha, 1);
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[2].efectos.brecha], [2, 2]);
});

test('Bizantinos: retrasan las habilidades del enemigo y adelantan las suyas', () => {
  // Constantino: ataque a Bizantinos y romanos, vida solo a los Bizantinos.
  let b = bat('constantino belisario cesar aquiles', 'hercules');
  const base = (id: string) => estadisticas(HEROES[id], { nivel: 1 });
  assert.deepEqual(b.unidades.slice(1, 4).map((u) => [Math.round(u.ataque), u.vidaMax]), [
    [Math.round(base('belisario').ataque * 1.1), Math.round(base('belisario').vida * 1.1)],
    [Math.round(base('cesar').ataque * 1.1), base('cesar').vida], [base('aquiles').ataque, base('aquiles').vida]]);
  usa(b, b.unidades[0], 1, b.unidades[4]);
  assert.equal(b.unidades[4].efectos.silencio, 2);

  // Belisario: un 5 % más por cada enemigo en pie, y al derrotar adelanta las recargas de los suyos.
  cerca(golpe('belisario', 'medusa isis hercules'), golpe('belisario', 'hercules') * 1.15 / 1.05, 'Con pocos basta');
  b = bat('belisario teodora aquiles', 'hercules medusa');
  b.unidades[1].recargas = [3]; b.unidades[2].recargas = [3];
  b.unidades[4].vida = 1;
  usa(b, b.unidades[0], 1, b.unidades[4]);
  assert.deepEqual([b.unidades[1].recargas, b.unidades[2].recargas], [[2], [3]]);

  // Justiniano: las especiales del enemigo tardan un turno más; Santa Sofía cura, protege y da Presagio a los suyos.
  b = bat('aquiles', 'justiniano');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual(b.unidades[0].recargas, [HEROES.aquiles.especiales[0].recarga + 1]);
  b = bat('justiniano belisario', 'hercules', SIN_SUERTE, 30);
  const bel = b.unidades[1];
  bel.vida = 100; bel.proteccion = 0;
  usa(b, b.unidades[0], 1, b.unidades[2]);
  assert.deepEqual([bel.vida, bel.proteccion, bel.efectos.presagio], [100 + Math.round((bel.vidaMax + bel.proteccionMax) * 0.1), Math.round(bel.proteccionMax * 0.1), 2]);

  // Teodora: maldice y retrasa dos turnos; al bajar de media vida, Furia para todos una sola vez.
  b = bat('teodora belisario', 'hercules');
  const [teo, be2, her] = b.unidades;
  usa(b, teo, 1, her);
  assert.deepEqual([her.efectos.maldicion, her.recargas], [2, [2]]);
  teo.vida = Math.round(teo.vidaMax / 2) + 5;
  usa(b, her, 0, teo);
  assert.deepEqual([teo.efectos.furia, be2.efectos.furia], [2, 2]);
  delete be2.efectos.furia;
  usa(b, her, 0, teo);
  assert.equal(be2.efectos.furia, undefined);

  // La guardia varega: aguanta más mientras su líder siga en pie; su hacha provoca y retrasa.
  cerca(golpe('hercules', 'aquiles varego'), golpe('hercules', 'varego') * 0.8, 'Juramento varego');
  cerca(golpe('hercules', 'aquiles varego', 0, (us) => { us[1].vida = 0; }), golpe('hercules', 'varego'), 'sin líder');
  b = bat('varego', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[1].recargas], [2, [1]]);

  // Ana Comnena: cura y adelanta la recarga del herido; en su turno cura al Bizantino más herido.
  b = bat('ana belisario aquiles', 'hercules');
  const [ana, be3, aq3] = b.unidades;
  be3.vida = 100; be3.recargas = [3]; aq3.vida = 50;
  aq3.vida = 500;
  usa(b, ana, 1, b.unidades[3]);
  assert.deepEqual([be3.vida, be3.recargas], [100 + Math.round(be3.vidaMax * 0.3), [2]]);
  const antes = [be3.vida, aq3.vida];
  turnoDe(b, ana);
  assert.deepEqual([be3.vida, aq3.vida], [antes[0] + Math.round(be3.vidaMax * 0.05), antes[1]]);
});

test('Rusia: el invierno quita velocidad al enemigo y ellos castigan al lento', () => {
  // Iván: vida, un 10 % más de daño a los más lentos, y quien los golpea pierde velocidad sin bajar de 80.
  let b = bat('ivan pedro', 'hercules gengis');
  const [iva, ped, her, lok] = b.unidades;
  assert.equal(ped.vidaMax, Math.round(estadisticas(HEROES.pedro, { nivel: 1 }).vida * 1.1));
  cerca(golpes(usa(b, ped, 0, her), ped)[0], golpe('pedro', 'hercules') * 1.1, 'a los más lentos');
  cerca(golpes(usa(b, ped, 0, lok), ped)[0], golpe('pedro', 'gengis'), 'a los más rápidos, no');
  const v = her.velocidad;
  usa(b, her, 0, ped);
  assert.equal(her.velocidad, v - 2);
  her.velocidad = 81;
  usa(b, her, 0, ped);
  assert.equal(her.velocidad, 80);
  // Opríchnina: golpea a todos y aturde al más lento.
  const ev = usa(b, iva, 1, her);
  assert.equal(golpes(ev, iva).length, 2);
  assert.deepEqual([her.efectos.aturdimiento, lok.efectos.aturdimiento], [1, undefined]);

  // Nevski: frena a todos sin bajar de 80, y los más lentos que él le pegan menos.
  b = bat('nevski', 'hercules aquiles medusa');
  b.unidades[1].velocidad = 82; b.unidades[2].velocidad = 70;
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual(b.unidades.slice(1).map((u) => u.velocidad), [80, 70, HEROES.medusa.velocidad - 5]);
  assert.equal(b.unidades[0].efectos.provocacion, 2);
  cerca(golpe('hercules', 'nevski'), golpe('aquiles', 'nevski') * 0.8 * HEROES.hercules.ataque / HEROES.aquiles.ataque, 'Príncipe de Nóvgorod');

  // Pedro: Brecha solo al más lento que él, y cada especial le da velocidad.
  b = bat('pedro', 'hercules gengis');
  usa(b, b.unidades[0], 1, b.unidades[2]);
  assert.equal(b.unidades[2].efectos.brecha, undefined);
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.equal(b.unidades[1].efectos.brecha, 2);
  assert.equal(b.unidades[0].velocidad, HEROES.pedro.velocidad + 8);

  // Catalina: barra para los de Rusia al empezar; su especial enfurece.
  b = crearBatalla(eq('catalina pedro aquiles'), eq('hercules'), CON_SUERTE);
  assert.deepEqual(b.unidades.map((u) => u.barra), [15, 15, 0, 0]);
  usa(b, b.unidades[0], 1, b.unidades[3]);
  assert.deepEqual([b.unidades[1].efectos.furia, b.unidades[2].efectos.furia], [2, 2]);

  // Rasputín: ningún golpe le quita más del 30 % de su vida máxima.
  b = bat('aquiles', 'rasputin', CON_SUERTE);
  b.unidades[0].ataque *= 5;
  assert.deepEqual(golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]), [Math.round(b.unidades[1].vidaMax * 0.3)]);

  // Iliá: gana 6 de velocidad en cada turno suyo, hasta 120.
  b = bat('ilia', 'hercules');
  turnoDe(b, b.unidades[0]);
  assert.equal(b.unidades[0].velocidad, HEROES.ilia.velocidad + 6);
  for (let i = 0; i < 6; i++) turnoDe(b, b.unidades[0]);
  assert.equal(b.unidades[0].velocidad, 120);
});

// Estados Unidos, Francia, Inglaterra, Otomanos y Al-Ándalus.
const cura = (u: Unidad, parte: number, antes = 100) => antes + Math.round((u.vidaMax + u.proteccionMax) * parte);

test('las seis batallas de las naciones van al final de la campaña y sacan a los treinta personajes', () => {
  const nuevas = CAMPANA.slice(31);
  assert.equal(nuevas.length, 6);
  const ids = Object.keys(HEROES);
  assert.deepEqual(nuevas.flatMap((x) => x.enemigos).sort(), ids.slice(ids.indexOf('lincoln')).sort());
  const cuantos = (etiqueta: string) => ids.filter((id) => (HEROES[id].etiquetas as string[]).includes(etiqueta)).length;
  assert.deepEqual(['Estados Unidos', 'Guerra de Secesión', 'Guerras Mundiales', 'Francia', 'Inglaterra', 'Otomanos', 'Al-Ándalus'].map(cuantos), [10, 5, 7, 7, 8, 5, 5]);
  assert.deepEqual(HEROES.patton.etiquetas, ['Edad Contemporánea', 'Estados Unidos', 'Guerras Mundiales']);
  assert.deepEqual(HEROES.carlomagno.etiquetas, ['Edad Media', 'Alemania', 'Francia']);
  assert.deepEqual(HEROES.barbarroja.etiquetas, ['Edad Moderna', 'Piratas', 'Otomanos']);
  assert.deepEqual(HEROES.ricardo.etiquetas, ['Edad Media', 'Cruzados', 'Inglaterra']);
});

test('Guerra de Secesión: los efectos negativos duran menos y nadie se queda atrás', () => {
  // Lincoln: un turno menos de cada efecto negativo, y el de un turno no llega a ponerse.
  let b = bat('lincoln grant aquiles', 'medusa');
  const [lin, gra, aqu, med] = b.unidades;
  usa(b, med, 0, gra);
  usa(b, med, 0, aqu);
  assert.deepEqual([gra.efectos.veneno, aqu.efectos.veneno], [1, 2]);
  assert.ok(usa(b, med, 1, gra).some((e) => e.tipo === 'resiste' && e.a === gra.n));
  assert.equal(gra.efectos.aturdimiento, undefined);
  usa(b, lin, 1, med);
  assert.deepEqual([lin, gra, aqu].map((u) => u.efectos.regeneracion), [2, 2, 2]);
  assert.deepEqual([lin.barra, gra.barra, aqu.barra], [15, 10, -5], 'Medusa les había quitado un 5 %');

  // Grant: remata al que está a media vida y castiga al que lleva un efecto negativo.
  const base = golpe('grant', 'hercules');
  cerca(golpe('grant', 'hercules', 1), base * 1.5, 'Rendición incondicional');
  cerca(golpe('grant', 'hercules', 1, (us) => { us[1].vida = 700; }), base * 2, 'a media vida');
  cerca(golpe('grant', 'hercules', 0, (us) => { us[1].efectos.veneno = 2; }), base * 1.25, 'Guerra de desgaste');

  // Sherman: quema a todos, y al que arde las curaciones le valen la mitad.
  b = bat('sherman', 'isis hercules');
  const [she, isi, her] = b.unidades;
  assert.equal(golpes(usa(b, she, 1, her), she).length, 2);
  assert.deepEqual([isi.efectos.quemadura, her.efectos.quemadura], [2, 2]);
  her.vida = 100;
  usa(b, isi, 1, she);
  assert.equal(her.vida, cura(her, 0.15 / 2));

  // Tubman: cura, limpia y esconde; y una vez salva a otro de un golpe mortal.
  b = bat('tubman grant', 'hercules');
  const [tub, g2, h2] = b.unidades;
  g2.vida = 100; g2.efectos.veneno = 2;
  usa(b, tub, 1, h2);
  assert.deepEqual([g2.vida, g2.efectos.veneno, g2.efectos.sigilo], [cura(g2, 0.3), undefined, 2]);
  delete g2.efectos.sigilo;
  g2.vida = 1;
  assert.ok(usa(b, h2, 0, g2).some((e) => e.tipo === 'resiste'));
  // Y le devuelve el 12 % de su vida.
  assert.equal(g2.vida, 1 + Math.round(g2.vidaMax * 0.12));
  g2.vida = 1;
  usa(b, h2, 0, g2);
  assert.equal(g2.vida, 0);

  // Brigada de Hierro: aguanta más cuantos más de Estados Unidos quedan.
  b = bat('brigada', 'hercules');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[0].efectos.represalia], [2, 2]);
  cerca(golpe('hercules', 'grant patton brigada'), golpe('hercules', 'brigada') * 0.88, 'Firmes como el hierro');
  cerca(golpe('hercules', 'aquiles brigada'), golpe('hercules', 'brigada'), 'solo cuentan los de Estados Unidos');
});

test('Guerras Mundiales: la metralla de las especiales salpica a los demás enemigos', () => {
  // Eisenhower: ataque, y metralla cuando la especial golpea a un solo enemigo.
  let b = bat('eisenhower patton aquiles', 'hercules medusa');
  const [eis, pat, aqu, her, med] = b.unidades;
  const basico = golpes(usa(b, pat, 0, her), pat);
  assert.equal(basico.length, 1);
  cerca(basico[0], golpe('patton', 'hercules') * 1.15, 'Comandante supremo');
  const ev = usa(b, pat, 1, her);
  const [directo, metralla] = golpes(ev, pat);
  assert.equal(metralla, Math.round(directo * 0.3));
  assert.ok(ev.some((e) => e.tipo === 'golpe' && e.a === med.n && e.reflejo));
  assert.equal(pat.barra, 30);
  assert.equal(golpes(usa(b, aqu, 1, her), aqu).length, 1);
  assert.equal(golpes(usa(b, eis, 1, her), eis).length, 2);
  assert.deepEqual([eis.barra, pat.barra, aqu.barra], [0, 45, 0]);

  // Patton: sus críticos hacen el doble.
  b = bat('patton', 'hercules', CON_SUERTE);
  cerca(golpes(usa(b, b.unidades[0], 0, b.unidades[1]), b.unidades[0])[0], golpe('patton', 'hercules') * 0.9 * 2, 'Sangre y agallas');

  // MacArthur: salta al de más ataque aunque otro provoque, quema a todos los enemigos y una vez vuelve de la media vida.
  b = bat('macarthur', 'hercules aquiles');
  const [mac, h2, a2] = b.unidades;
  h2.efectos.provocacion = 2;
  usa(b, mac, 1, h2);
  assert.deepEqual([h2.vida === h2.vidaMax, a2.vida < a2.vidaMax, a2.efectos.aturdimiento, h2.efectos.aturdimiento, h2.efectos.quemadura, a2.efectos.quemadura], [true, true, 1, undefined, 1, 1]);
  mac.vida = Math.round(mac.vidaMax / 2) + 10;
  delete h2.efectos.provocacion;
  const curas = usa(b, a2, 0, mac).filter((e) => e.tipo === 'cura');
  assert.deepEqual([curas.length, mac.efectos.sigilo, mac.unaVez], [1, 2, false]);

  // Marine: provoca, cubre a los de Estados Unidos y se rehace cuando cae un aliado.
  b = bat('marine patton aquiles', 'hercules');
  const [mar, p3, a3, h3] = b.unidades;
  usa(b, mar, 1, h3);
  assert.deepEqual([mar.efectos.provocacion, mar.efectos.egida, p3.efectos.egida, a3.efectos.egida], [2, 1, 1, undefined]);
  mar.vida = 100; p3.vida = 1;
  delete mar.efectos.provocacion;
  usa(b, h3, 0, p3);
  assert.equal(mar.vida, cura(mar, 0.2));

  // Rosie: cura y repara la protección, y en su turno cuida a los de Estados Unidos.
  b = bat('rosie patton aquiles', 'hercules', SIN_SUERTE, 30);
  const [ros, p4, a4] = b.unidades;
  p4.vida = 100; p4.proteccion = 0;
  usa(b, ros, 1, b.unidades[3]);
  assert.deepEqual([p4.vida, p4.proteccion], [cura(p4, 0.35), Math.round(p4.proteccionMax * 0.15)]);
  p4.vida = a4.vida = 100; p4.proteccion = 0;
  turnoDe(b, ros);
  assert.deepEqual([p4.vida, p4.proteccion, a4.vida], [cura(p4, 0.03), Math.round(p4.proteccionMax * 0.02), 100]);
});

test('Francia: se cargan de efectos positivos y pegan más por cada uno', () => {
  // Napoleón: un 4 % más por efecto positivo, y Furia para los suyos si Austerlitz derrota a alguien.
  let b = bat('napoleon dartagnan aquiles', 'hercules medusa');
  const [nap, dar, aqu, her, med] = b.unidades;
  dar.efectos.sigilo = dar.efectos.provocacion = 2;
  cerca(golpes(usa(b, dar, 0, her), dar)[0], golpe('dartagnan', 'hercules') * 1.08, 'Emperador de los franceses');
  usa(b, aqu, 1, her);
  assert.equal(dar.barra, 0);
  med.vida = 1;
  usa(b, nap, 1, med);
  assert.deepEqual([nap.efectos.furia, dar.efectos.furia, aqu.efectos.furia, dar.barra], [2, 2, undefined, 10]);

  // Luis XIV: los de Francia empiezan con Égida, y Versalles les da además Acierto.
  b = bat('luis napoleon aquiles', 'hercules');
  const [lui, n2, a2] = b.unidades;
  assert.deepEqual([lui, n2, a2].map((u) => u.efectos.egida), [2, 2, undefined]);
  for (const u of b.unidades) u.efectos = {};
  usa(b, lui, 1, b.unidades[3]);
  assert.deepEqual([lui, n2, a2].map((u) => [u.efectos.egida, u.efectos.acierto]), [[2, 2], [2, 2], [2, undefined]]);

  // Carlomagno: golpea, provoca y se enfurece, y cada efecto positivo le quita daño.
  b = bat('carlomagno', 'hercules');
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]).length, 1);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[0].efectos.furia], [2, 2]);
  cerca(golpe('hercules', 'carlomagno', 0, (us) => { us[1].efectos.furia = us[1].efectos.sigilo = 2; }), golpe('hercules', 'carlomagno') * 0.88, 'Padre de Europa');

  // Richelieu: marca, roba los efectos positivos y con ellos recibe menos daño.
  b = bat('richelieu', 'hercules');
  b.unidades[1].efectos.egida = 2;
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[1].efectos.marca, b.unidades[1].efectos.egida, b.unidades[0].efectos.egida], [2, undefined, 2]);
  cerca(golpe('hercules', 'richelieu', 0, (us) => { us[1].efectos.furia = 2; }), golpe('hercules', 'richelieu') * 0.8, 'Eminencia Roja');

  // D'Artagnan: tres estocadas.
  b = bat('dartagnan', 'hercules');
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]).length, 3);
});

test('Inglaterra: ponen Marca y sacan partido de cada golpe al marcado', () => {
  // Isabel I: marca a todos, y los suyos ganan ataque y barra al golpear al marcado.
  let b = bat('tudor enrique aquiles', 'hercules medusa');
  const [tud, enr, aqu, her, med] = b.unidades;
  usa(b, tud, 1, her);
  assert.deepEqual([her.efectos.marca, med.efectos.marca], [2, 2]);
  assert.deepEqual([tud.barra, enr.barra, aqu.barra], [15, 15, 0]);
  cerca(golpes(usa(b, enr, 0, her), enr)[0], golpe('enrique', 'hercules') * 1.1 * 1.25 * 1.06, 'Gloriana y Banda de hermanos');
  usa(b, aqu, 0, her);
  assert.deepEqual([enr.barra, aqu.barra], [25, 0]);

  // Enrique V: sus flechas pegan más al marcado.
  b = bat('enrique', 'hercules medusa');
  b.unidades[2].efectos.marca = 2;
  const g = golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]);
  cerca(g[0], golpe('enrique', 'hercules') * 0.75, 'Azincourt');
  cerca(g[1], golpe('enrique', 'medusa') * 1.1 * 1.25, 'Azincourt al marcado');

  // Nelson: marca, aturde al que ya lo estaba y al caer enardece a los suyos.
  b = bat('nelson enrique aquiles', 'hercules');
  const [nel, e2, a2, h2] = b.unidades;
  usa(b, nel, 1, h2);
  assert.deepEqual([h2.efectos.marca, h2.efectos.aturdimiento], [2, undefined]);
  usa(b, nel, 1, h2);
  assert.equal(h2.efectos.aturdimiento, 1);
  nel.vida = 1;
  usa(b, h2, 0, nel);
  assert.deepEqual([e2.efectos.furia, e2.barra, a2.efectos.furia, a2.barra], [2, 20, undefined, 0]);

  // Wellington: provoca, se cubre, marca al de más ataque y aguanta al marcado.
  b = bat('wellington', 'hercules aquiles');
  usa(b, b.unidades[0], 1, b.unidades[1]);
  assert.deepEqual([b.unidades[0].efectos.provocacion, b.unidades[0].efectos.egida, b.unidades[1].efectos.marca, b.unidades[2].efectos.marca], [2, 2, undefined, 2]);
  cerca(golpe('hercules', 'wellington', 0, (us) => { us[0].efectos.marca = 2; }), golpe('hercules', 'wellington') * 0.75, 'Duque de Hierro');

  // Nightingale: cura más a los graves, y los de Inglaterra se curan al golpear al marcado.
  b = bat('nightingale enrique aquiles', 'hercules');
  const [nig, e3, a3, h3] = b.unidades;
  e3.vida = 100; a3.vida = 600;
  usa(b, nig, 1, h3);
  assert.deepEqual([e3.vida, a3.vida], [cura(e3, 0.3), cura(a3, 0.12, 600)]);
  e3.vida = a3.vida = 100;
  h3.efectos.marca = 2;
  usa(b, e3, 0, h3);
  usa(b, a3, 0, h3);
  assert.deepEqual([e3.vida, a3.vida], [cura(e3, 0.04), 100]);
});

test('Otomanos: pasan por alto la defensa y derriban las protecciones', () => {
  // Solimán: vida, y los golpes ignoran el 35 % de la defensa.
  let b = bat('soliman mehmed aquiles', 'hercules');
  const [sol, meh, aqu, her] = b.unidades;
  assert.equal(meh.vidaMax, Math.round(estadisticas(HEROES.mehmed, { nivel: 1 }).vida * 1.1));
  cerca(golpes(usa(b, meh, 0, her), meh)[0], golpe('mehmed', 'hercules') * (100 + her.defensa) / (100 + her.defensa * 0.65), 'El Magnífico');
  cerca(golpes(usa(b, aqu, 0, her), aqu)[0], golpe('aquiles', 'hercules'), 'solo a los Otomanos');
  meh.efectos.veneno = aqu.efectos.veneno = 2;
  usa(b, sol, 1, her);
  assert.deepEqual([meh.efectos.veneno, meh.efectos.acierto, aqu.efectos.veneno, aqu.efectos.acierto], [undefined, 2, undefined, undefined]);

  // Mehmed: la bombarda atraviesa la defensa y luego quita los efectos positivos, y cada enemigo caído le da ataque.
  b = bat('mehmed', 'hercules medusa');
  const [m2, h2, med] = b.unidades;
  h2.efectos.egida = h2.efectos.provocacion = 2;
  cerca(golpes(usa(b, m2, 1, h2), m2)[0], golpe('mehmed', 'hercules') * 1.15 * (100 + h2.defensa) / 100, 'Gran bombarda');
  assert.deepEqual(h2.efectos, { quemadura: 2 });
  const ataque = m2.ataque;
  med.vida = 1;
  usa(b, m2, 0, med);
  cerca(m2.ataque, ataque * 1.08, 'El Conquistador');

  // Jenízaro: dispara, debilita y provoca; mientras provoca, los demás Otomanos pegan más.
  b = bat('jenizaro mehmed', 'hercules');
  const [jen, m3, h3] = b.unidades;
  const sin = golpes(usa(b, m3, 0, h3), m3)[0];
  assert.equal(golpes(usa(b, jen, 1, h3), jen).length, 1);
  assert.deepEqual([h3.efectos.debilidad, jen.efectos.provocacion], [2, 2]);
  cerca(golpes(usa(b, m3, 0, h3), m3)[0], sin * 1.1, 'Mehterán');

  // Barbarroja: roba barra a todos y pega más al que provoca o se cubre.
  b = bat('barbarroja', 'hercules medusa');
  for (const u of b.unidades) u.barra = 50;
  assert.equal(golpes(usa(b, b.unidades[0], 1, b.unidades[1]), b.unidades[0]).length, 2);
  assert.deepEqual(b.unidades.map((u) => u.barra), [70, 40, 40]);
  cerca(golpe('barbarroja', 'hercules', 0, (us) => { us[1].efectos.provocacion = 2; }), golpe('barbarroja', 'hercules') * 1.2, 'Almirante del sultán');

  // Derviche: cura y adelanta a todos, y en su turno cuida al Otomano más herido.
  b = bat('derviche mehmed aquiles', 'hercules');
  const [der, m4, a4] = b.unidades;
  m4.vida = 100;
  usa(b, der, 1, b.unidades[3]);
  assert.equal(m4.vida, cura(m4, 0.12));
  assert.deepEqual([der.barra, m4.barra, a4.barra], [10, 10, 10]);
  m4.vida = 100; a4.vida = 50;
  turnoDe(b, der);
  assert.deepEqual([m4.vida, a4.vida], [cura(m4, 0.05), 50]);
});

test('Al-Ándalus: se curan mucho y pegan más mientras conservan la vida', () => {
  // Abderramán: un 12 % más de daño con el 70 % de la vida o más.
  let b = bat('abderraman almanzor aquiles', 'hercules');
  const [abd, alm, aqu, her] = b.unidades;
  const base = golpe('almanzor', 'hercules');
  cerca(golpes(usa(b, alm, 0, her), alm)[0], base * 1.12, 'Califa de Córdoba');
  alm.vida = Math.round(alm.vidaMax * 0.6);
  cerca(golpes(usa(b, alm, 0, her), alm)[0], base, 'sin el esplendor');
  alm.vida = aqu.vida = 100;
  usa(b, abd, 1, her);
  assert.deepEqual([alm.vida, aqu.vida], [cura(alm, 0.1), cura(aqu, 0.06)]);
  assert.deepEqual([abd, alm, aqu].map((u) => u.efectos.egida), [2, 2, 2]);

  // Almanzor: su aceifa cura a los de Al-Ándalus, y sano recibe menos daño.
  b = bat('almanzor tariq aquiles', 'hercules');
  const [al2, tar, a2, h2] = b.unidades;
  tar.vida = a2.vida = 100;
  usa(b, al2, 1, h2);
  assert.deepEqual([tar.vida, a2.vida], [cura(tar, 0.05), 100]);
  cerca(golpe('hercules', 'almanzor'), golpe('hercules', 'almanzor', 0, (us) => { us[1].vida = 500; }) * 0.8, 'El Victorioso');

  // Táriq: provoca y enfurece a los suyos, y se rehace el doble mientras provoca.
  tar.vida = 100;
  turnoDe(b, tar);
  assert.equal(tar.vida, cura(tar, 0.02));
  usa(b, tar, 1, h2);
  assert.deepEqual([tar.efectos.provocacion, al2.efectos.furia, a2.efectos.furia], [2, 1, undefined]);
  tar.vida = 100;
  turnoDe(b, tar);
  assert.equal(tar.vida, cura(tar, 0.04));

  // Wallada: maldice, aturde si está sana, y su básico quita un efecto positivo.
  b = bat('wallada', 'hercules');
  const [wal, h3] = b.unidades;
  usa(b, wal, 1, h3);
  assert.deepEqual([h3.efectos.maldicion, h3.efectos.aturdimiento], [2, 1]);
  h3.efectos = { egida: 2, furia: 2 };
  wal.vida = 500;
  usa(b, wal, 1, h3);
  assert.equal(h3.efectos.aturdimiento, undefined);
  usa(b, wal, 0, h3);
  assert.deepEqual([h3.efectos.egida, h3.efectos.furia], [undefined, 2]);

  // Averroes: cura al más herido y a los demás de Al-Ándalus, que reciben un 15 % más.
  b = bat('averroes almanzor aquiles', 'hercules');
  const [ave, al4, a4] = b.unidades;
  al4.vida = 100; a4.vida = 50;
  usa(b, ave, 1, b.unidades[3]);
  assert.deepEqual([a4.vida, al4.vida], [cura(a4, 0.22, 50), cura(al4, 0.06 * 1.15)]);
});

test('las parejas y los equipos se refuerzan', () => {
  // Quien nombra a otro personaje para su sinergia nombra a uno que existe y que puede ir en su equipo.
  for (const h of Object.values(HEROES)) for (const t of h.talentos) for (const [, id] of t.plantilla.matchAll(/conheroe=(\w+)/g)) assert.ok(HEROES[id] && id !== h.id, `${h.nombre}: ${id}`);

  // Drake pega un 12 % más con su reina al lado, y nada si ha caído.
  const conTudor = golpe('drake tudor', 'hercules'), sinTudor = golpe('drake tudor', 'hercules', 0, (us) => { us[1].vida = 0; });
  assert.ok(Math.abs(conTudor / sinTudor - 1.12) < 0.02, `${conTudor / sinTudor}`);

  // Atenea: Égida al de Grecia que baja de la mitad de su vida, una vez por cada caída y nunca a los demás.
  let b = bat('atenea aquiles isis', 'gengis');
  const [, aq, isis, gengis] = b.unidades;
  for (const u of [aq, isis]) { u.proteccion = 0; u.vida = Math.ceil(u.vidaMax / 2); usa(b, gengis, 0, u); }
  assert.deepEqual([aq.efectos.egida, isis.efectos.egida], [1, undefined]);
  delete aq.efectos.egida;
  usa(b, gengis, 0, aq);
  assert.equal(aq.efectos.egida, undefined);

  // La ley de Hammurabi devuelve cualquier efecto negativo menos el Aturdimiento.
  b = bat('hammurabi enkidu', 'medusa cid', CON_SUERTE);
  usa(b, b.unidades[3], 1, b.unidades[1]);
  assert.ok(b.unidades[1].efectos.miedo && b.unidades[3].efectos.miedo);
});

test('una represalia por ataque, no por golpe', () => {
  const represalias = (a: string, habilidad: number, plantilla?: string, prepara?: (b: Batalla) => void) => {
    const b = bat(a, 'hercules cesar'), [u, x] = [b.unidades[0], b.unidades.find((y) => y.heroe.id === 'hercules')!];
    if (plantilla) u.reglas = [reglasDe({ id: '', nombre: '', plantilla }, 6), ...u.reglas.slice(1)];
    x.efectos.represalia = 2;
    prepara?.(b);
    const ev = usa(b, u, habilidad, x);
    return { golpes: golpes(ev, u).length, veces: golpes(ev, x).length, ultima: ev.findLastIndex((e) => e.tipo === 'golpe' && e.de === x.n) > ev.findLastIndex((e) => e.tipo === 'golpe' && e.de === u.n) };
  };
  // Un ataque de varios golpes: una, y cuando acaba.
  assert.deepEqual(represalias('dartagnan', 1), { golpes: 3, veces: 1, ultima: true });
  assert.deepEqual(represalias('dartagnan', 0, '{obj.dano:50} % y {obj.puro:30} %.'), { golpes: 2, veces: 1, ultima: true });
  // Ataca dos veces: dos.
  assert.deepEqual(represalias('dartagnan', 0, '{obj.dano:50} % y otra vez {obj.otra:30} %.'), { golpes: 2, veces: 2, ultima: true });
  assert.deepEqual(represalias('musashi', 0), { golpes: 2, veces: 2, ultima: true });
  // Si esquiva el primer golpe pero no el segundo, también lo devuelve.
  assert.equal(represalias('dartagnan', 1, undefined, (b) => { b.unidades[1].efectos.presagio = 1; }).veces, 1);
  // Aturdido no la devuelve, tampoco si lo aturde ese mismo ataque.
  assert.equal(represalias('dartagnan', 0, undefined, (b) => { b.unidades[1].efectos.aturdimiento = 1; }).veces, 0);
  assert.equal(represalias('medusa', 1).veces, 0);
});

test('quien ataca dos veces repite su animación, y después le contraatacan dos veces', () => {
  const vista = (a: string, habilidad = 0, vida?: number) => {
    const b = bat(a, 'leonidas cesar'), u = b.unidades[0], leonidas = b.unidades.find((x) => x.heroe.id === 'leonidas')!;
    leonidas.efectos.represalia = 2;
    if (vida) Object.assign(leonidas, { vida, proteccion: 0 });
    const [suyos, contras] = separar(usa(b, u, habilidad, leonidas), u.n);
    return [porAtaque(suyos).map((x) => golpes(x, u).length), contras.map((x) => x.length)];
  };
  assert.deepEqual(vista('hercules'), [[1], [1]]);
  assert.deepEqual(vista('dartagnan', 1), [[3], [1]]); // un ataque de tres golpes
  // Dos ataques, y luego dos contragolpes sin volver a su sitio entre uno y otro.
  assert.deepEqual(vista('musashi'), [[1, 1], [2]]);
  // Si cae con el segundo ataque, ya no contraataca.
  assert.deepEqual(vista('musashi', 0, golpe('musashi', 'leonidas') + 1), [[1, 1], []]);
});
