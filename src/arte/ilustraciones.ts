// Ilustraciones de las habilidades (public/ilustraciones/CREDITOS.md). Los héroes que aún no tienen usan los glifos de iconos.ts.
const CON_ILUSTRACION = new Set(('aquiles medusa ramses momia atenea hercules isis cesar gengis leonidas cleopatra juana ' +
  'hefesto mirmidon adriano legionario anubis arturo cid arquero templario jinete ' +
  'odin thor loki valquiria ragnar escudera amaterasu tomoe musashi samurai ninja ' +
  'viriato trajano dama pelayo isabel almogavar capitan quijote lezo tercio agustina').split(' ').flatMap((id) => [id, `${id}-basico`, `${id}-pasiva`])
  .concat('odin1 thor1 ragnar1 amaterasu1 tomoe1 isabel1 capitan1 atenea1 isis1 cesar1 juana1 hefesto1'.split(' '))
  .concat('aquiles1 adriano1 anubis1 odin1 loki1 musashi1 quijote1'.split(' ').map((id) => `${id}-pasiva`)));

/** La ilustración de una habilidad: `id` del héroe para la especial, `id-basico` para el ataque básico e `id-pasiva` para la pasiva. */
export const ilustracion = (clave: string): string | undefined => (CON_ILUSTRACION.has(clave) ? `ilustraciones/${clave}.webp` : undefined);
