import { test } from 'node:test';
import assert from 'node:assert/strict';

test('lo que llega tarde acaba al momento en vez de bloquear la batalla', async () => {
  Object.assign(globalThis, { matchMedia: () => ({ matches: false }) });
  const { avanzarTiempo, durante } = await import('./tiempo.ts');
  for (const segundos of [-0.1, 0, 0.05]) {
    const pasos: number[] = [];
    let fin = false;
    void durante(segundos, (k) => pasos.push(k)).then(() => { fin = true; });
    avanzarTiempo(0.1);
    await Promise.resolve();
    assert.deepEqual([pasos, fin], [[1], true], `${segundos} s`);
  }
});
