import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { test } from 'node:test';
import { ARMA_DE, HABILIDADES, MUJERES, MUSICA } from './partitura.ts';
import { NAVES, ZEPELIN } from './reglas/aeronaves.ts';
import { HEROES } from './reglas/heroes.ts';
import tomas from './tomas.json' with { type: 'json' };

const todos = { ...HEROES, ...NAVES, ...ZEPELIN }, hay = (n: string) => existsSync(new URL(`../public/sonidos/${n}.mp3`, import.meta.url));

test('la partitura nombra personajes y habilidades que existen', () => {
  const especiales = new Set(Object.values(todos).flatMap((h) => h.especiales.map((e) => e.nombre)));
  assert.deepEqual(Object.keys(HABILIDADES).filter((n) => !especiales.has(n)), []);
  assert.deepEqual([...Object.keys(ARMA_DE), ...MUJERES].filter((id) => !todos[id]), []);
});

test('están todas las grabaciones, la música y el ambiente de cada campo', () => {
  const efectos = Object.entries(tomas).flatMap(([n, cuantas]) => Array.from({ length: cuantas }, (_, i) => `${n}-${i + 1}`));
  const pistas = Object.entries(MUSICA).flatMap(([campo, m]) => [...m.map((x) => `mus-${x}`), ...(campo === 'menu' ? [] : [`amb-${campo}`])]);
  assert.deepEqual([...efectos, ...pistas].filter((n) => !hay(n)), []);
});
