// Datos de la campaña aérea: las aeronaves, los colosos, las alturas y el cielo. Una aeronave es un barco más: tiene capitán, y su nivel, sus estrellas y sus planos se guardan con los de los barcos.
import { BARCOS, type Barco } from './barcos.ts';
import { HEROES, basica, type Papel } from './heroes.ts';

export type Altura = 0 | 1 | 2;
export interface Aeronave extends Barco {
  /** Es demasiado pesada para lanzarse en picado. */
  sinPicado?: true;
  /** Parte de un coloso. Las del zepelín comparten altura, y caer el globo acaba con las demás. Las cabezas del dragón vuelan cada una a la suya y rebrotan mientras viva el tronco. */
  parte?: 'motor' | 'proa' | 'popa' | 'globo' | 'cabeza' | 'tronco';
}

/** Aeronaves de una escuadrilla, y la altura a la que sale cada puesto. */
export const EN_VUELO = 4, SALIDA: Altura[] = [1, 2, 0, 1];
export const ALTURAS = ['Rasante', 'Cielo', 'Nubes'];
/** Daño según las alturas de ventaja de quien ataca, de dos por debajo a dos por encima. */
export const VENTAJA = [0.7, 0.85, 1, 1.15, 1.3];
/** Un picado hace más daño, baja una altura y tarda en repetirse. */
export const PICADO_DANO = 1.7, PICADO_RECARGA = 2;
/** Medidor de turno que conserva quien remonta, y el que pierde quien entra en barrena sin altura que perder. */
export const AL_REMONTAR = 50, EN_BARRENA = 50;
/** Parte de la vida máxima que quita el rayo, y daño que le queda a quien ataca hacia arriba con el sol de cara. */
export const RAYO = 0.12, DESLUMBRA = 0.5;
/** Protección de fábrica, en partes de la vida: sin ella no habría barrena en los primeros niveles, que no dan ninguna. */
export const FUSELAJE = 0.5;
/** Turnos que tarda en rebrotar una cabeza del dragón, y la parte de su vida con la que vuelve. */
export const REBROTE = 12, REBROTA_CON = 0.5;

const CIELOS = [
  { id: 'tormenta', nombre: 'Tormenta', texto: `quien empieza su turno en las nubes pierde un ${RAYO * 100}% de su vida` },
  { id: 'termica', nombre: 'Corriente ascendente', texto: 'remontar no gasta el turno' },
  { id: 'sol', nombre: 'Sol de cara', texto: 'atacar hacia arriba hace la mitad de daño' },
] as const;
/** Turnos de calma antes de cada cambio del cielo, y lo que dura. */
const CALMA = 6, DURA = 5;
/** Qué cielo hay en el turno `t`, o cuál viene si `activo` es falso, y cuántos turnos faltan para que cambie. */
export function cielo(t: number) {
  const fase = t % (CALMA + DURA), activo = fase >= CALMA;
  return { ...CIELOS[Math.floor(t / (CALMA + DURA)) % CIELOS.length], activo, faltan: (activo ? CALMA + DURA : CALMA) - fase };
}

const aeronave = (
  id: string, nombre: string, capitan: string, papel: Papel, vida: number, ataque: number, defensa: number, velocidad: number,
  nombreBasico: string, especial: [nombre: string, recarga: number, plantilla: string, aEnemigo: boolean], descripcion: string, sinPicado?: true,
): Aeronave => ({
  id, nombre, capitan, papel, bando: HEROES[capitan].bando, etiquetas: HEROES[capitan].etiquetas, vida, ataque, defensa, velocidad, basica: basica(id, nombreBasico, 1), descripcion,
  especiales: [{ id, nombre: especial[0], recarga: especial[1], plantilla: especial[2], aEnemigo: especial[3] }],
  talentos: [], sinPicado,
});

export const AERONAVES: Record<string, Aeronave> = Object.fromEntries([
  aeronave('triplano', 'Triplano', 'baronrojo', 'Atacante', 900, 270, 20, 123, 'Ráfaga',
    ['Giro Immelmann', 3, 'Hace {obj.dano:100>125} de daño a un enemigo y sube una altura{yo.sube}.{recarga}', true],
    'El Fokker rojo de Manfred von Richthofen, con tres alas y dos ametralladoras. Subía más deprisa que ningún otro.'),
  aeronave('sleipnir', 'Sleipnir', 'odin', 'Apoyo', 1050, 225, 26, 117, 'Gungnir',
    ['Galope de Sleipnir', 3, 'Sleipnir sube una altura{yo.sube}. El aliado que vuele más bajo también la sube{bajo.sube} y gana un {bajo.barra:10>25}% de medidor de turno.[7 Además, ese aliado gana Égida durante {bajo.egida:2} turnos.]', false],
    'El caballo de ocho patas de Odín, hijo de Loki. Galopa por el aire igual que por la tierra.'),
  aeronave('globo', 'Globo de la Unión', 'lincoln', 'Tanque', 1500, 255, 40, 106, 'Fusilería',
    ['Soltar lastre', 3, 'Sube una altura{yo.sube}, recupera un {yo.prot:20>35}% de su protección y provoca durante {yo.provocacion:1} turno.[7 Además, gana Égida durante {yo.egida:2} turnos.]', false],
    'Lincoln fundó en 1861 un cuerpo de globos para espiar desde el cielo a las tropas confederadas.', true),
  aeronave('nube', 'Nube voladora', 'wukong', 'Control', 950, 230, 22, 121, 'Bastón dorado',
    ['Bastón de los mares', 3, 'Hace {obj.dano:85>105} de daño a un enemigo y lo hace caer una altura{obj.baja}.[7 Además, le inflige Brecha durante {obj.brecha:2} turnos.]', true],
    'La nube del Rey Mono: de una voltereta recorre ciento ocho mil li.'),
  aeronave('carro', 'Carro de machos cabríos', 'thor', 'Atacante', 950, 255, 22, 116, 'Martillazo',
    ['Truenos del carro', 3, 'Hace {obj.dano:100>125} de daño a un enemigo y le quita un {obj.quita:25>40}% de medidor de turno.{recarga}', true],
    'Tiran de él Tanngrisnir y Tanngnjóstr. Cuando Thor cruza el cielo, el ruido de sus ruedas es el trueno.'),
  aeronave('simurgh', 'Simurgh', 'rostam', 'Sanadora', 1000, 210, 24, 118, 'Flecha de tamarisco',
    ['Pluma del Simurgh', 3, 'El aliado más herido recupera un {her.cura:18>26}% de su vida[3 y pierde{her.limpia} todos los efectos negativos].[7 Además, ese aliado sube una altura{her.sube}.]', false],
    'El ave que crió a Zal, el padre de Rostam. Una de sus plumas, quemada, basta para llamarla, y cura cualquier herida.'),
  aeronave('b17', 'Fortaleza volante', 'eisenhower', 'Atacante', 1400, 240, 36, 104, 'Torretas',
    ['Bombardeo', 3, 'Hace {abajo.dano:70>90} de daño a todos los enemigos que vuelen más bajo.[7 Además, les inflige Quemadura durante {abajo.quemadura:2} turnos.]', false],
    'El bombardero B-17, con trece ametralladoras. Volvía a casa con agujeros en los que cabía un hombre.', true),
  aeronave('planeador', 'Planeador de Ibn Firnás', 'abderraman', 'Control', 950, 220, 20, 121, 'Dardos',
    ['Viento de la sierra', 4, 'Los enemigos que estén en las nubes caen una altura{nubes.baja} y pierden un {nubes.quita:15>30}% de medidor de turno.[7 Además, los demás aliados ganan un {otros.barra:10}% de medidor de turno.]', false],
    'Con alas de seda y plumas, Abbás Ibn Firnás se lanzó hacia el año 875 desde la Arruzafa de Córdoba y voló. Olvidó ponerle cola para aterrizar.'),
].map((x) => [x.id, x]));

const parte = (capitan: string, descripcion: string) => (id: string, nombre: string, que: Aeronave['parte'], vida: number, ataque: number, velocidad: number, basica: [string, string], cortina?: [string, number, string]): Aeronave => ({
  id, nombre, capitan, papel: 'Tanque', bando: HEROES[capitan].bando, etiquetas: HEROES[capitan].etiquetas, vida, ataque, defensa: 30, velocidad, parte: que, sinPicado: true, talentos: [],
  basica: { id, nombre: basica[0], plantilla: basica[1] }, especiales: cortina ? [{ id, nombre: cortina[0], recarga: cortina[1], plantilla: cortina[2], aEnemigo: false }] : [],
  descripcion,
});
const zepelin = parte('guillermo', 'El dirigible del káiser Guillermo II.'), zmey = parte('ilia', 'El dragón de tres cabezas de las bilinas rusas. Dobrynia Nikítich lo venció junto al río Puchái.');
const cabeza = (n: number, nombre: string): Aeronave => ({ ...zmey(`cabeza${n}`, nombre, 'cabeza', 1750, 380, 118 + 7 * n, ['Bola de fuego', 'Hace {obj.dano:100} de daño a un enemigo.'],
  ['Aliento de fuego', 2, 'Hace {misma.dano:120} de daño a todos los enemigos que vuelen a su altura y les inflige Quemadura durante {misma.quemadura:2} turnos.']), capitan: 'zmey' }); // el retrato, el del dragón
/** Los colosos. En la campaña cada uno es un solo enemigo, y en la batalla son sus partes. Su propio id es el de la que hay que derribar. */
export const COLOSOS: Record<string, Aeronave[]> = { zepelin: [
  zepelin('motor1', 'Motor de proa', 'motor', 800, 0, 0, ['Hélice', 'Lo mantiene en el aire. Si este motor cae, todo el zepelín baja una altura.']),
  zepelin('motor2', 'Motor de popa', 'motor', 800, 0, 0, ['Hélice', 'Lo mantiene en el aire. Si este motor cae, todo el zepelín baja una altura.']),
  zepelin('gondola', 'Góndola del Káiser', 'proa', 1900, 345, 150, ['Ametralladoras', 'Hace {obj.dano:100} de daño a un enemigo.'], ['Cortina de fuego', 3, 'Hace {en.dano:55} de daño a todos los enemigos.']),
  zepelin('bombas', 'Góndola de bombas', 'popa', 1700, 345, 125, ['Bombardeo a ciegas', 'Marca la altura en la que vuelan más enemigos. En su turno siguiente hace {marcados.dano:260} de daño a todos los que sigan en ella. Si cae antes, no bombardea.']),
  zepelin('zepelin', 'Zepelín del Káiser', 'globo', 3100, 205, 105, ['Lenguas de fuego', 'Hace {en.dano:100} de daño a todos los enemigos. No se le puede atacar hasta que caigan sus dos góndolas, y mientras tanto no actúa.']),
], zmey: [
  zmey('zmey', 'Zmey Gorýnich', 'tronco', 4300, 0, 0, ['Rebrotar', `Una cabeza cortada vuelve a salir a los ${REBROTE} turnos con la mitad de su vida. No se le puede atacar mientras le quede alguna.`]),
  cabeza(1, 'Cabeza rasante'), cabeza(2, 'Cabeza del cielo'), cabeza(3, 'Cabeza de las nubes'),
] };
export const PARTES: Record<string, Aeronave> = Object.fromEntries(Object.values(COLOSOS).flat().map((x) => [x.id, x]));

/** Todo lo que lleva capitán: los barcos y las aeronaves. */
export const NAVES: Record<string, Barco> = { ...BARCOS, ...AERONAVES };
