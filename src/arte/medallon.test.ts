import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { test } from 'node:test';
import { BARCOS } from '../reglas/barcos.ts';
import { HEROES } from '../reglas/heroes.ts';
import { medallonUrl, retratoUrl } from './medallon.ts';

// Un id mal escrito en CON_RETRATO deja al personaje con el dibujo provisional sin que nada más falle.
test('todos los héroes y barcos tienen su retrato pintado, y el archivo existe', () => {
  for (const h of [...Object.values(HEROES), ...Object.values(BARCOS)]) {
    for (const url of [medallonUrl(h), retratoUrl(h)]) assert.ok(url.startsWith('retratos/') && existsSync('public/' + url), h.id);
  }
});
