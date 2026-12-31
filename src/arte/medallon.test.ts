import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { test } from 'node:test';
import { AERONAVES, NAVES, PARTES } from '../reglas/aeronaves.ts';
import { BARCOS } from '../reglas/barcos.ts';
import { HEROES } from '../reglas/heroes.ts';
import { iconoBasico, iconoHabilidad } from './iconos.ts';
import { medallonUrl, retratoUrl } from './medallon.ts';

// Un id mal escrito en CON_RETRATO deja al personaje con el dibujo provisional sin que nada más falle.
test('todos los héroes y barcos tienen su retrato pintado, y el archivo existe', () => {
  for (const h of [...Object.values(HEROES), ...Object.values(BARCOS)]) assert.ok(medallonUrl(h).includes(`/${h.id}-`), h.id);
  // Las aeronaves enseñan mientras tanto el de su capitán.
  for (const h of [...Object.values(HEROES), ...Object.values(NAVES), ...Object.values(PARTES)]) {
    for (const url of [medallonUrl(h), retratoUrl(h)]) assert.ok(url.startsWith('retratos/') && existsSync('public/' + url), h.id);
  }
});

test('todos los ataques de las aeronaves y de los colosos tienen su ilustración, y el archivo existe', () => {
  for (const x of [...Object.values(AERONAVES), ...Object.values(PARTES)]) {
    for (const url of [iconoBasico(x.id), ...x.especiales.map((e) => iconoHabilidad(e.id))]) assert.ok(url.startsWith('ilustraciones/') && existsSync('public/' + url), x.id);
  }
});
