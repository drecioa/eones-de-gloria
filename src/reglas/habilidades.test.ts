// Los niveles de las habilidades: cada uno la hace más fuerte, y lo que dice el texto es lo que pasa.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { actuar, batallaAutomatica, crearBatalla, decidir, type Batalla, type Miembro } from './combate.ts';
import { BARCOS } from './barcos.ts';
import { HABILIDAD_MAX, mejoraDe, numerosDe, recargaReal, textoDe, tipoMejora } from './habilidades.ts';
import { HEROES } from './heroes.ts';
import { costeHabilidad, habilidadesDe } from './progresion.ts';

const TODOS = [...Object.values(HEROES), ...Object.values(BARCOS)];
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
      assert.doesNotMatch(textoDe(h, n), /[{}[\]]|undefined|NaN| {2}| [.,;]|\.\./, donde);
      if (!n) continue;
      assert.ok(textoDe(h, n) !== textoDe(h, n - 1) || recargaReal(h, n) < recargaReal(h, n - 1), donde);
      assert.match(mejoraDe(h, n), /^[^{}[\]]{4,}\.$/, donde);
      assert.doesNotMatch(mejoraDe(h, n), /undefined|NaN/, donde);
    }
    // Lo que perjudica a su dueño, o limita el daño que recibe, mejora al bajar.
    for (const c of numerosDe(h)) for (const n of NIVELES.slice(1)) assert.ok((c.valores[n] - c.valores[n - 1]) * (/^(talon|tope|sacrificio)$/.test(c.que) ? -1 : 1) >= 0, `${x.id}, ${h.nombre}: ${c.que} baja en el nivel ${n}`);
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
  assert.equal(textoDe(egida, 0), 'Todos los aliados ganan Égida 1 turno.');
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
