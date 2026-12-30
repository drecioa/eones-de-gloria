// Los niveles de las habilidades: cada uno la hace más fuerte, y lo que dice el texto es lo que pasa.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { actuar, batallaAutomatica, crearBatalla, decidir, empezarTurno, rapidez, type Batalla, type Evento, type Miembro, type Unidad } from './combate.ts';
import { NAVES } from './aeronaves.ts';
import { BARCOS } from './barcos.ts';
import { HABILIDAD_MAX, mejoraDe, numerosDe, recargaReal, reglasDe, textoDe, tipoMejora, type Habilidad } from './habilidades.ts';
import { HEROES } from './heroes.ts';
import { costeHabilidad, habilidadesDe } from './progresion.ts';

const TODOS = [...Object.values(HEROES), ...Object.values(NAVES)];
const NIVELES = Array.from({ length: HABILIDAD_MAX + 1 }, (_, n) => n);
const azar = (semilla: number) => () => {
  let t = (semilla += 0x6d2b79f5);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const eq = (ids: string[], nivel: number): Miembro[] => ids.map((id) => ({ id, nivel: 10, habilidades: Array<number>(6).fill(nivel) }));

test('cada nivel de cada habilidad añade o sube algo, y ninguno la empeora', () => {
  for (const x of TODOS) for (const h of habilidadesDe(x)) {
    for (const n of NIVELES) {
      const donde = `${x.id}, ${h.nombre}, nivel ${n}: ${textoDe(h, n)}`;
      assert.doesNotMatch(textoDe(h, n), /[{}[\]]|undefined|NaN| {2}| [.,;]|\.\.|[a-zñáéíóú]\d/, donde);
      if (!n) continue;
      assert.ok(textoDe(h, n) !== textoDe(h, n - 1) || recargaReal(h, n) < recargaReal(h, n - 1), donde);
      assert.match(mejoraDe(h, n), /^[^{}[\]]{4,}\.$/, donde);
      assert.doesNotMatch(mejoraDe(h, n), /undefined|NaN/, donde);
    }
    // Lo que perjudica a su dueño, o limita el daño que recibe, mejora al bajar.
    for (const c of numerosDe(h)) for (const n of NIVELES.slice(1)) assert.ok((c.valores[n] - c.valores[n - 1]) * (/^(talon|tope|sacrificio|condena)$/.test(c.que) ? -1 : 1) >= 0, `${x.id}, ${h.nombre}: ${c.que} baja en el nivel ${n}`);
  }
});

test('Égida de Atenea: un turno al nivel 0, el texto completo al 6 y una mejora heroica al 7', () => {
  const k = HEROES.atenea.especiales.findIndex((e) => e.nombre === 'Égida'), egida = HEROES.atenea.especiales[k];
  const usa = (nivel: number): Batalla => {
    const b = crearBatalla(eq(['atenea', 'aquiles', 'cesar'], nivel), eq(['hercules'], 0), azar(1));
    for (const u of b.unidades) u.proteccion = 0;
    b.activa = b.unidades[0];
    actuar(b, k + 1, b.unidades[0]);
    return b;
  };
  const recuperan = (b: Batalla) => b.unidades.slice(1, 3).map((u) => Math.round((100 * u.proteccion) / u.proteccionMax));
  assert.equal(textoDe(egida, 0), 'Todos los aliados ganan Égida durante 1 turno.');
  // El daño se dice frente al de un golpe normal, y si es el normal, sin cifra.
  assert.match(textoDe(HEROES.capitan.basica, 0), /^Hace un 12% menos de daño a un enemigo y /);
  assert.match(textoDe(HEROES.capitan.basica, 7), /^Hace daño a un enemigo y /);
  assert.match(textoDe(HEROES.cleopatra.especiales[0], 0), /en pie, hace el daño normal\.$/);
  assert.match(textoDe(HEROES.capitan.especiales[0], 7), /^Hace el doble de daño a un enemigo\./);
  // Lo que se añade a una frase sale con la frase entera, para no perder su condición.
  assert.equal(mejoraDe(HEROES.anubis.basica, 7), 'Si ese enemigo queda con menos de la mitad de su vida, además le inflige Condena durante 2 turnos y le quita todos los efectos positivos.');
  let b = usa(0);
  assert.deepEqual([b.unidades[2].efectos.egida, recuperan(b)], [1, [0, 0]]);
  b = usa(6);
  assert.deepEqual([b.unidades[2].efectos.egida, recuperan(b)], [2, [15, 0]]);
  assert.equal(tipoMejora(egida, 7), 'heroica');
});

test('el último nivel cuesta más que todos los anteriores, y el heroico, el doble que el especial', () => {
  for (const h of habilidadesDe(HEROES.atenea)) {
    const costes = NIVELES.slice(0, -1).map((n) => costeHabilidad(h, n));
    assert.deepEqual(costes, [50, 100, 150, 200, 250, 300, tipoMejora(h, 7) === 'heroica' ? 2000 : 1000]);
  }
});

test('todas las habilidades se pueden usar a cualquier nivel, y la batalla siempre acaba', () => {
  const heroes = Object.keys(HEROES), barcos = Object.values(BARCOS).filter((x) => !x.insignia).map((x) => x.id), insignias = Object.values(BARCOS).filter((x) => x.insignia).map((x) => x.id);
  const revisa = (b: Batalla) => {
    for (const u of b.unidades) assert.ok([u.vida, u.vidaMax, u.proteccion, u.proteccionMax, u.ataque, u.defensa, u.velocidad, u.barra, ...u.recargas].every(Number.isFinite) && u.vida >= 0 && u.vida <= u.vidaMax && u.velocidad > 0, u.heroe.id);
  };
  for (const nivel of [0, 3, 6, 7]) {
    // Cada personaje lidera una batalla y usa todo lo suyo contra un equipo que cambia.
    for (const [i, id] of heroes.entries()) {
      const de = (k: number) => heroes[(i + k) % heroes.length], b = crearBatalla(eq([id, de(1), de(2), de(3), de(4)], nivel), eq([de(31), de(32), de(33), de(34), de(35)], nivel), azar(i));
      for (let k = 0; k <= HEROES[id].especiales.length && b.ganador === null && b.unidades[0].vida > 0; k++) {
        b.activa = b.unidades[0];
        b.activa.recargas.fill(0);
        actuar(b, k, decidir(b, b.activa).objetivo);
        revisa(b);
      }
      batallaAutomatica(b);
      revisa(b);
      assert.notEqual(b.ganador, null, `${id}, nivel ${nivel}`);
    }
    for (let i = 0; i < 12; i++) {
      const flota = (d: number) => [insignias[(i + d) % insignias.length], ...Array.from({ length: 5 }, (_, k) => barcos[(i + d + k) % barcos.length])];
      const b = batallaAutomatica(crearBatalla(eq(flota(0), nivel), eq(flota(4), nivel), azar(i)));
      revisa(b);
      assert.notEqual(b.ganador, null);
    }
  }
});

/** Lo que hace y cuándo, sin mirar cuánto, a qué nivel ni con qué palabras. */
const firma = (h: Habilidad) => [...new Set(numerosDe(h).map((n) => `${n.quien && n.cuando}${n.quien}.${n.que}${n.modo ?? ''}${n.si.map((c) => c.replace(/=.*/, '=')).join('&')}${n.cada?.replace(/\/.*/, '') ?? ''}`))].sort().join(' ');
test('no hay dos básicas, dos especiales ni dos pasivas que hagan lo mismo', () => {
  for (const cuales of [TODOS.map((x) => [x.basica]), TODOS.map((x) => x.especiales), TODOS.map((x) => x.talentos)]) {
    const vistas = new Map<string, string>();
    for (const h of cuales.flat()) {
      assert.equal(vistas.get(firma(h)), undefined, `${h.nombre} hace lo mismo que ${vistas.get(firma(h))}`);
      vistas.set(firma(h), h.nombre);
    }
  }
});

test('lo que hace cada efecto', () => {
  // Con 0,5 el daño no varía y no hay críticos sin Acierto. Los dos llevan una básica que solo golpea.
  const duelo = (rnd = () => 0.5) => {
    const b = crearBatalla(eq(['aquiles', 'cesar'], 0), eq(['hercules', 'cid'], 0), rnd), [a, , c] = b.unidades;
    for (const u of b.unidades) { u.barra = 0; u.proteccion = u.proteccionMax = 0; u.reglas = [LISA, ...u.reglas.slice(1)]; }
    return { b, a, c };
  };
  const LISA = reglasDe({ id: '', nombre: '', plantilla: '{obj.dano:100} % de daño a un enemigo.' }, 0);
  const pega = (b: Batalla, de: Unidad, a: Unidad, k = 0): Evento[] => { b.activa = de; de.recargas.fill(0); return actuar(b, k, a); };
  const dano = (prepara: (a: Unidad, c: Unidad) => void, rnd?: () => number) => { const { b, a, c } = duelo(rnd); prepara(a, c); return c.vida - (pega(b, a, c), c.vida); };
  const turno = (efectos: Unidad['efectos'], vida = 1000) => { const { b, a } = duelo(); a.vidaMax = 1000; a.vida = vida; a.efectos = efectos; a.barra = 99; empezarTurno(b); assert.equal(b.activa, a); return { b, a }; };
  const base = dano(() => {}), cerca = (x: number, y: number, que: string) => assert.ok(Math.abs(x / y - 1) < 0.02, `${que}: ${x} frente a ${y}`);

  cerca(dano((a) => { a.efectos.debilidad = 1; }), base * 0.75, 'Debilidad');
  const { c: escudo } = duelo();
  cerca(dano((_, c) => { c.efectos.quemadura = 1; }), base * (100 + escudo.defensa) / (100 + escudo.defensa * 0.75), 'Quemadura');
  assert.equal(dano((_, c) => { c.efectos.presagio = 1; }), 0);
  cerca(dano((a) => { a.efectos.acierto = 1; }, () => 0.3), dano(() => {}, () => 0.3) * 1.5, 'Acierto');
  const { a: u } = duelo(), v = rapidez(u);
  u.efectos.celeridad = 1; assert.equal(rapidez(u), v * 1.25);
  u.efectos = { lentitud: 1 }; assert.equal(rapidez(u), v * 0.75);

  assert.deepEqual([{ regeneracion: 1 }, { veneno: 1 }, { quemadura: 1 }, { sangrado: 4 }, { regeneracion: 1, herida: 1 }].map((e) => turno(e, 500).a.vida), [560, 450, 470, 440, 500]);
  // El Sangrado no caduca. La Condena cobra al acabarse, y no antes.
  let { b, a } = turno({ sangrado: 1, condena: 1 });
  const antes = a.vida, rival = b.unidades[2];
  assert.ok(pega(b, a, rival).some((e) => e.tipo === 'veneno' && e.causa === 'condena'));
  assert.deepEqual([a.vida, a.efectos], [antes - 200, { sangrado: 1 }]);

  // Represalia devuelve medio golpe, y a eso ya no se responde.
  let d = duelo();
  d.a.efectos.represalia = d.c.efectos.represalia = 1;
  assert.deepEqual(pega(d.b, d.a, d.c).flatMap((e) => (e.tipo === 'golpe' ? [e.de] : [])), [d.a.n, d.c.n]);
  // Miedo: cada golpe quita barra. Silencio: solo la básica, también para quien juega en automático.
  d = duelo(); d.c.efectos.miedo = 1; pega(d.b, d.a, d.c);
  assert.equal(d.c.barra, -10);
  d = duelo(); d.a.efectos.silencio = 1; d.a.recargas.fill(0); d.b.activa = d.a;
  assert.equal(decidir(d.b, d.a).habilidad, 0);
  assert.throws(() => actuar(d.b, 1, d.c), /Silencio/);
  // Bendición para los efectos negativos, y Maldición, los positivos.
  const pone = (efectos: Unidad['efectos'], plantilla: string) => { const x = duelo(); x.c.efectos = efectos; x.a.reglas[0] = reglasDe({ id: '', nombre: '', plantilla }, 0); pega(x.b, x.a, x.c); return x.c.efectos; };
  assert.deepEqual(pone({ bendicion: 2 }, 'A {obj.marca:2}{obj.furia:2}'), { bendicion: 2, furia: 2 });
  assert.deepEqual(pone({ maldicion: 2 }, 'A {obj.marca:2}{obj.furia:2}'), { maldicion: 2, marca: 2 });
  assert.deepEqual(pone({ sangrado: 4 }, 'A {obj.sangrado:3}'), { sangrado: 5 });
  assert.deepEqual(pone({ marca: 1 }, 'A {obj.furia?marca:1}{obj.egida?!marca:1}{obj.alarga:2}'), { marca: 3, furia: 1 });
});

// Bandas de equilibrio de la propuesta, con los dos equipos en automático.
test('equilibrio: equipos equivalentes cerca del 50 % y batallas de 30 a 100 acciones de media', () => {
  const seis = (ids: string[]): Miembro[] => ids.map((id) => ({ id, nivel: 1, habilidades: Array<number>(6).fill(6) }));
  const medir = (a: string[], c: string[], n = 4000) => { // con menos, el azar mueve el resultado más de un punto
    let gana = 0, acciones = 0;
    const rnd = azar(7);
    for (let i = 0; i < n; i++) {
      const b = batallaAutomatica(crearBatalla(seis(a), seis(c), rnd));
      gana += b.ganador === 0 ? 1 : 0;
      acciones += b.acciones;
    }
    return { gana: gana / n, acciones: acciones / n };
  };
  const MITO = ['atenea', 'aquiles', 'hercules', 'medusa', 'isis'], HISTORIA = ['cesar', 'gengis', 'leonidas', 'cleopatra', 'juana'];
  for (const [a, c] of [[MITO, HISTORIA], [MITO, MITO], [HISTORIA, HISTORIA]]) {
    const r = medir(a, c);
    assert.ok(r.gana > 0.4 && r.gana < 0.6, `${a} contra ${c}: ${r.gana}`);
    assert.ok(r.acciones > 30 && r.acciones < 100, `${a} contra ${c}: ${r.acciones} acciones`);
  }
});

test('quien quita o roba efectos positivos los quita, se ve y el enemigo ya no los usa', () => {
  let probadas = 0;
  for (const h of Object.values(HEROES)) for (const [i, s] of [h.basica, ...h.especiales].entries()) {
    const quita = numerosDe(s).find((n) => /^(disipa|robaefecto)/.test(n.que));
    if (!quita) continue;
    const b = crearBatalla(eq([h.id], HABILIDAD_MAX), eq(['hercules'], 0), () => 0.3), [u, x] = b.unidades;
    x.vida = (x.vidaMax *= 50) * 0.4; // Anubis solo los quita por debajo de la mitad
    x.efectos = { furia: 3, celeridad: 3, represalia: 3 };
    u.recargas.fill(0);
    b.activa = u;
    const ev = actuar(b, i, i && !h.especiales[i - 1].aEnemigo ? u : x), uno = /uno$|robaefecto$/.test(quita.que);
    assert.equal(Object.keys(x.efectos).filter((k) => ['furia', 'celeridad', 'represalia'].includes(k)).length, uno ? 2 : 0, `${h.id}, ${s.nombre}`);
    assert.equal(ev.filter((e) => e.tipo === 'pierde' && e.a === x.n).length, uno ? 1 : 3, `${h.id}, ${s.nombre}: se ve`);
    if (!uno) assert.ok(!ev.some((e) => e.tipo === 'habilidad' && e.nombre === 'Represalia'), `${h.id}, ${s.nombre}: sin Represalia`);
    probadas++;
  }
  assert.ok(probadas > 20);
});

test('Isabel no hace daño con nada, ni devolviendo un golpe, y se retira si se queda sola', () => {
  const golpes = (ev: Evento[]) => ev.filter((e) => e.tipo === 'golpe' && e.de === 0);
  for (const nivel of NIVELES) for (const k of [0, 1, 2]) {
    const b = crearBatalla(eq(['isabel', 'cid'], nivel), eq(['hercules', 'adriano'], nivel), azar(nivel)), [isabel, , hercules] = b.unidades;
    b.activa = isabel;
    assert.deepEqual(golpes(actuar(b, k, hercules)), []);
    if (!k) assert.ok(hercules.efectos.marca);
    isabel.efectos = { represalia: 2 };
    b.activa = hercules;
    assert.deepEqual(golpes(actuar(b, 0, isabel)), []);
  }
  const b = crearBatalla(eq(['isabel', 'cid'], 0), eq(['hercules'], 0), azar(1)), [isabel, cid, hercules] = b.unidades;
  cid.vida = 1; cid.proteccion = 0; b.activa = hercules;
  actuar(b, 0, cid);
  assert.deepEqual([isabel.vida, b.ganador], [0, 1]);
});
