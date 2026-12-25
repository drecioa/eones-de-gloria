// Datos de los barcos. Tienen la forma de un héroe para que el combate los trate igual; sus reglas están en combate.ts, por id.
import { HEROES, type Heroe, type Papel } from './heroes.ts';

export interface Barco extends Heroe {
  /** Héroe que lo manda. El barco se tiene si se tiene al capitán: lleva sus etiquetas, pelea con su equipamiento y no pasa de su nivel. */
  capitan: string;
  /** Buque insignia: manda la flota, no se le puede atacar y su última especial es la definitiva. */
  insignia?: true;
}

/** Una flota va en este orden: el buque insignia, los barcos en línea y la reserva. */
export const EN_LINEA = 3, EN_RESERVA = 2;
/** Turnos de barcos aliados que tarda en cargarse la definitiva. */
const CARGA = 10;

type Hab = [nombre: string, recarga: number, texto: string, aEnemigo: boolean];

const barco = (
  id: string, nombre: string, capitan: string, papel: Papel, vida: number, ataque: number, defensa: number, velocidad: number,
  nombreBasico: string, especial: Hab, entrada: string, descripcion: string, basico = 1,
): Barco => ({
  id, nombre, capitan, papel, bando: HEROES[capitan].bando, etiquetas: HEROES[capitan].etiquetas, vida, ataque, defensa, velocidad, basico, nombreBasico, descripcion,
  especiales: [{ id, nombre: especial[0], recarga: especial[1], texto: especial[2], aEnemigo: especial[3] }],
  talentos: [{ id, nombre: 'Al entrar de refuerzo', texto: entrada }],
});

// La vida y la defensa de un buque insignia no cuentan: nadie puede atacarle.
const insignia = (
  id: string, nombre: string, capitan: string, papel: Papel, ataque: number, velocidad: number,
  nombreBasico: string, especial: Hab, definitiva: [nombre: string, texto: string, aEnemigo: boolean], lider: [nombre: string, texto: string], descripcion: string,
): Barco => ({
  ...barco(id, nombre, capitan, papel, 1000, ataque, 40, velocidad, nombreBasico, especial, '', descripcion),
  insignia: true,
  especiales: [
    { id, nombre: especial[0], recarga: especial[1], texto: especial[2], aEnemigo: especial[3] },
    { id: id + '1', nombre: definitiva[0], recarga: CARGA, texto: definitiva[1], aEnemigo: definitiva[2], definitiva: true },
  ],
  talentos: [{ id, nombre: lider[0], texto: lider[1], lider: true }],
});

export const BARCOS: Record<string, Barco> = Object.fromEntries([
  insignia('galicia', 'Galicia', 'lezo', 'Apoyo', 220, 116, 'Cañonazo',
    ['Cerrar la bocana', 3, 'Los barcos aliados ganan Égida 2 turnos y recuperan el 15 % de su protección.', false],
    ['Andanada de Cartagena', '150 % de daño a todos los enemigos y Brecha 2 turnos.', false],
    ['Ni un palmo', 'Líder: los barcos de la Edad Moderna ganan un 15 % de vida.'],
    'Navío de setenta cañones, insignia de Blas de Lezo en la defensa de Cartagena de Indias en 1741.'),
  insignia('juncorojo', 'Junco de la Bandera Roja', 'chingshih', 'Apoyo', 215, 118, 'Lanzas de fuego',
    ['Código de la flota', 3, 'Los barcos aliados ganan Furia 2 turnos. Roba un 15 % de barra de turno al enemigo más rápido.', false],
    ['Abordaje general', '100 % de daño a todos los enemigos. Los barcos aliados recuperan el 15 % de su vida.', false],
    ['Mil velas', 'Líder: los barcos Piratas ganan un 10 % de ataque.'],
    'El junco desde el que Ching Shih mandó la flota de la Bandera Roja, la mayor escuadra pirata que ha surcado el mar de la China.'),
  insignia('trirreme', 'Trirreme de Halicarnaso', 'artemisia', 'Control', 230, 116, 'Jabalinas',
    ['Falsa bandera', 3, '100 % de daño a un enemigo y Marca 2 turnos.', true],
    ['Espolón de bronce', '250 % de daño a un enemigo y Aturdimiento 1 turno.', true],
    ['Reina de Caria', 'Líder: los barcos de la Antigüedad ganan 12 de velocidad.'],
    'La nave de Artemisia en Salamina. Acorralada, embistió a un aliado para que los griegos la tomaran por suya, y escapó.'),
  barco('venganza', 'Venganza de la Reina Ana', 'barbanegra', 'Atacante', 900, 300, 30, 118, 'Andanada',
    ['Fuego a discreción', 3, '170 % de daño a un enemigo y Veneno 2 turnos.', true],
    'Gana Furia 2 turnos.',
    'Fragata de cuarenta cañones que Barbanegra capturó a los franceses. Con ella bloqueó el puerto de Charleston.'),
  barco('goldenhind', 'Golden Hind', 'drake', 'Atacante', 850, 280, 28, 126, 'Culebrina',
    ['Golpe de mano', 3, '150 % de daño a un enemigo y le roba un 25 % de barra de turno.', true],
    'Quita un 40 % de barra de turno al enemigo más rápido.',
    'El galeón con el que Francis Drake dio la vuelta al mundo saqueando los puertos del Pacífico.'),
  barco('clewbay', 'Galera de Clew Bay', 'grace', 'Tanque', 1250, 200, 60, 104, 'Abordaje',
    ['Muro de remos', 4, 'Provoca 2 turnos y gana Égida 2 turnos.', false],
    'Provoca 2 turnos.',
    'Una de las galeras con las que Grace O’Malley cobraba peaje a todo el que cruzaba sus aguas del oeste de Irlanda.'),
  barco('drakkar', 'Drakkar', 'ragnar', 'Atacante', 950, 290, 32, 120, 'Hachas',
    ['Al abordaje', 3, '150 % de daño a un enemigo, o 220 % si le queda menos de la mitad de la vida.', true],
    '100 % de daño al enemigo con menos vida.',
    'El barco largo de los vikingos: ligero, rápido y de tan poco calado que remontaba los ríos hasta París.'),
  barco('naglfar', 'Naglfar', 'loki', 'Control', 950, 235, 36, 116, 'Garfios',
    ['Niebla de Hel', 4, '110 % de daño a un enemigo, le quita los efectos positivos y Marca 2 turnos.', true],
    'Aturde 1 turno al enemigo más rápido.',
    'El barco hecho con las uñas de los muertos. Loki lo llevará al timón el día del Ragnarök.', 0.9),
  barco('argo', 'Argo', 'hercules', 'Tanque', 1300, 195, 62, 102, 'Embestida',
    ['Remeros de leyenda', 4, 'Provoca 2 turnos y recupera el 15 % de su vida.', false],
    'Los barcos aliados ganan Égida 2 turnos.',
    'La nave de Jasón y los argonautas, entre ellos Hércules. Su proa, tallada en un roble de Dodona, hablaba.'),
  barco('dromon', 'Dromón', 'belisario', 'Control', 950, 230, 36, 114, 'Ballesta de torno',
    ['Fuego griego', 4, '60 % de daño a todos los enemigos y Veneno 2 turnos.', false],
    'Veneno 2 turnos a todos los enemigos.',
    'La galera de guerra de Bizancio. Una flota de dromones llevó a Belisario a reconquistar África para el Imperio.', 0.9),
  barco('barcasolar', 'Barca solar', 'isis', 'Sanadora', 1150, 200, 45, 114, 'Rayo de sol',
    ['Amanecer', 3, 'Los barcos aliados recuperan el 35 % de su vida y el 20 % de su protección.', false],
    'Los barcos aliados recuperan el 35 % de su vida y el 20 % de su protección.',
    'La barca en la que Ra cruza el cielo cada día. Isis viaja en ella y la defiende de la serpiente Apofis.', 0.8),
  barco('shtandart', 'Shtandart', 'pedro', 'Apoyo', 1050, 250, 40, 126, 'Batería de babor',
    ['Zafarrancho', 4, 'Los demás barcos aliados ganan un 35 % de barra de turno.', false],
    'Los demás barcos aliados ganan un 40 % de barra de turno.',
    'La primera fragata de la flota del Báltico, botada en 1703. Pedro el Grande fue su primer capitán.'),
].map((b) => [b.id, b]));
