// Ilustraciones de las habilidades activas (public/ilustraciones/CREDITOS.md). Los héroes que aún no tienen usan los glifos de iconos.ts.
const CON_ILUSTRACION = new Set(('aquiles medusa ramses momia atenea hercules isis cesar gengis leonidas cleopatra juana ' +
  'hefesto mirmidon adriano legionario anubis arturo cid arquero templario jinete').split(' ').flatMap((id) => [id, `${id}-basico`]));

/** La ilustración de una habilidad: `id` del héroe para la especial e `id-basico` para el ataque básico. */
export const ilustracion = (clave: string): string | undefined => (CON_ILUSTRACION.has(clave) ? `ilustraciones/${clave}.webp` : undefined);
