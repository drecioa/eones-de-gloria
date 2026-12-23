// Ilustraciones de las habilidades activas (public/ilustraciones/CREDITOS.md). Los héroes que aún no tienen usan los glifos de iconos.ts.
const CON_ILUSTRACION = new Set(('aquiles medusa ramses momia atenea hercules isis cesar gengis leonidas cleopatra juana ' +
  'hefesto mirmidon adriano legionario anubis arturo cid arquero templario jinete ' +
  'odin thor loki valquiria ragnar escudera amaterasu tomoe musashi samurai ninja ' +
  'viriato trajano dama pelayo isabel almogavar capitan quijote lezo tercio agustina').split(' ').flatMap((id) => [id, `${id}-basico`])
  .concat('odin1 thor1 ragnar1 amaterasu1 tomoe1 isabel1 capitan1'.split(' ')));

/** La ilustración de una habilidad: `id` del héroe para la especial e `id-basico` para el ataque básico. */
export const ilustracion = (clave: string): string | undefined => (CON_ILUSTRACION.has(clave) ? `ilustraciones/${clave}.webp` : undefined);
