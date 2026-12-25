import assert from 'node:assert/strict';
import { test } from 'node:test';
import { HEROES as PERSONAJES } from '../reglas/heroes.ts';
import { BARCOS } from '../reglas/barcos.ts';
import { BASICO, HABILIDAD, ataqueDe, esArea } from './animaciones.ts';

// Los barcos se animan como los personajes.
const HEROES = { ...PERSONAJES, ...BARCOS };
const especiales = Object.values(HEROES).flatMap((h) => h.especiales);

test('cada héroe tiene la animación de su ataque básico', () => {
  assert.deepEqual(Object.keys(HEROES).filter((id) => !BASICO[id]), []);
  assert.deepEqual(Object.keys(BASICO).filter((id) => !HEROES[id]), []);
});

test('cada habilidad que hace daño tiene su animación, y ninguna sobra', () => {
  assert.deepEqual(especiales.filter((e) => /% de daño|golpes del/.test(e.texto) && !HABILIDAD[e.nombre]).map((e) => e.nombre), []);
  assert.deepEqual(Object.keys(HABILIDAD).filter((n) => !especiales.some((e) => e.nombre === n)), []);
});

test('las habilidades a todos los enemigos se animan como área', () => {
  for (const e of especiales) if (/daño a todos los enemigos/.test(e.texto)) assert.ok(esArea(ataqueDe('', e.nombre).forma), e.nombre);
});

test('sin habilidad propia vale el ataque básico', () => {
  assert.equal(ataqueDe('gengis').forma, 'flecha');
  assert.equal(ataqueDe('gengis', 'Asistencia').forma, 'flecha');
  assert.equal(ataqueDe('gengis', 'Horda').forma, 'estampida');
});
