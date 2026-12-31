// Ilustraciones de las habilidades (public/ilustraciones/CREDITOS.md). Lo que aún no tenga usa un glifo genérico de iconos.ts.
const CON_ILUSTRACION = new Set(('aquiles medusa ramses momia atenea hercules isis cesar gengis leonidas cleopatra juana ' +
  'hefesto mirmidon adriano legionario anubis arturo cid arquero templario jinete ' +
  'odin thor loki valquiria ragnar escudera amaterasu tomoe musashi samurai ninja ' +
  'viriato trajano dama pelayo isabel almogavar capitan quijote lezo tercio agustina ' +
  'batu subotai khutulun chamana moctezuma cuauhtemoc jaguar huitzilopochtli quetzalcoatl tezcatlipoca zeus ' +
  'ciro jerjes artemisia inmortal rostam anahita suntzu guanyu mulan wukong nuwa terracota gilgamesh enkidu hammurabi ' +
  'enheduanna ishtar marduk boudica vercingetorix cuchulainn morrigan druida merlin chingshih barbanegra bonny drake grace matasanos ' +
  'balduino godofredo molay ricardo hospitalario guillermo bismarck federico baronrojo hildegarda teutonico constantino belisario justiniano teodora varego ana ivan nevski pedro catalina rasputin ilia ' +
  'lincoln grant sherman tubman brigada eisenhower patton macarthur marine rosie napoleon luis carlomagno richelieu dartagnan tudor enrique nelson wellington nightingale soliman mehmed jenizaro barbarroja derviche abderraman almanzor tariq wallada averroes').split(' ').flatMap((id) => [id, `${id}-basico`, `${id}-pasiva`])
  .concat('triplano sleipnir globo nube carro simurgh b17 planeador gondola cabeza'.split(' ').flatMap((id) => [id, `${id}-basico`]), 'bombas-basico zepelin-basico motor-basico zmey-basico'.split(' '))
  .concat('odin1 thor1 ragnar1 amaterasu1 tomoe1 isabel1 capitan1 atenea1 isis1 cesar1 juana1 hefesto1 quetzalcoatl1 zeus1 anahita1'.split(' '))
  .concat('aquiles1 adriano1 anubis1 odin1 loki1 musashi1 quijote1 huitzilopochtli1 gilgamesh1'.split(' ').map((id) => `${id}-pasiva`)));

/** La ilustración de una habilidad: `id` del héroe o de la aeronave para la especial, `id-basico` para el ataque básico e `id-pasiva` para la pasiva. */
export const ilustracion = (id: string): string | undefined => {
  const clave = id.replace(/^(motor|cabeza)\d/, '$1'); // los motores del zepelín comparten la suya, y las cabezas del dragón también
  return CON_ILUSTRACION.has(clave) ? `ilustraciones/${clave}.webp` : undefined;
};
