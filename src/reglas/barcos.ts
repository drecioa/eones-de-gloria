// Datos de los barcos. Tienen la forma de un héroe para que el combate los trate igual.
import { HEROES, basica, type Heroe, type Papel } from './heroes.ts';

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

type Hab = [nombre: string, recarga: number, plantilla: string, aEnemigo: boolean];

const barco = (
  id: string, nombre: string, capitan: string, papel: Papel, vida: number, ataque: number, defensa: number, velocidad: number,
  nombreBasico: string, especial: Hab, entrada: string, descripcion: string, basico = 1,
): Barco => ({
  id, nombre, capitan, papel, bando: HEROES[capitan].bando, etiquetas: HEROES[capitan].etiquetas, vida, ataque, defensa, velocidad, basica: basica(id, nombreBasico, basico), descripcion,
  especiales: [{ id, nombre: especial[0], recarga: especial[1], plantilla: especial[2], aEnemigo: especial[3] }],
  talentos: [{ id, nombre: 'Al entrar de refuerzo', plantilla: entrada }],
});

// La vida y la defensa de un buque insignia no cuentan: nadie puede atacarle.
const insignia = (
  id: string, nombre: string, capitan: string, papel: Papel, ataque: number, velocidad: number,
  nombreBasico: string, especial: Hab, definitiva: [nombre: string, plantilla: string, aEnemigo: boolean], lider: [nombre: string, plantilla: string], descripcion: string,
): Barco => ({
  ...barco(id, nombre, capitan, papel, 1000, ataque, 40, velocidad, nombreBasico, especial, '', descripcion),
  insignia: true,
  especiales: [
    { id, nombre: especial[0], recarga: especial[1], plantilla: especial[2], aEnemigo: especial[3] },
    { id: id + '1', nombre: definitiva[0], recarga: CARGA, plantilla: definitiva[1], aEnemigo: definitiva[2], definitiva: true },
  ],
  talentos: [{ id, nombre: lider[0], plantilla: lider[1], lider: true }],
});

export const BARCOS: Record<string, Barco> = Object.fromEntries([
  insignia('galicia', 'Galicia', 'lezo', 'Apoyo', 220, 116, 'Cañonazo',
    ['Cerrar la bocana', 3, 'Los barcos aliados ganan Égida durante {al.egida:1>2@4} turnos y recuperan un {al.prot:7>15}% de su protección.[7 Además, los de la Edad Moderna ganan un {al/Edad Moderna.barra:15}% de barra de turno.]', false],
    ['Andanada de Cartagena', 'Hace un {en.dano:110>150}% de daño a todos los enemigos[2 y les inflige Brecha durante {en.brecha:1>2@5} turnos].[3 Además, inflige Quemadura al enemigo con menos vida durante {debil.quemadura:2} turnos.][7 Además, aturde al enemigo con más ataque durante {fuerte.aturdimiento:1} turno.]', false],
    ['Ni un palmo', 'Líder: los barcos de la Edad Moderna ganan un {suyos.vidamax:6>15}% de vida.[4 Los de España empiezan la batalla con Égida durante {suyos/España.egida:2} turnos.][7@turno* Además, los barcos de la Edad Moderna recuperan un {el.prot:5}% de su protección al empezar su turno.]'],
    'Navío de setenta cañones, insignia de Blas de Lezo en la defensa de Cartagena de Indias en 1741.'),
  insignia('juncorojo', 'Junco de la Bandera Roja', 'chingshih', 'Apoyo', 215, 118, 'Lanzas de fuego',
    ['Código de la flota', 3, 'Los barcos aliados ganan Furia durante {al.furia:1>2@2} turnos. Además, roba un {rapido.roba:10>15}% de barra de turno al enemigo más rápido.{recarga}', false],
    ['Abordaje general', 'Hace un {en.dano:88>100}% de daño a todos los enemigos y les inflige Miedo durante {en.miedo:1} turno.[1 Además, los barcos aliados recuperan un {al.cura:8>15}% de su vida.][7 Además, roba un {en.roba:15}% de barra de turno a cada enemigo.]', false],
    ['Mil velas', 'Líder: los barcos Piratas ganan un {suyos.ataque:4>10}% de ataque[4 y hacen un {suyos.mas?quemadura:5>8}% más de daño a los enemigos con Quemadura].[7@caeEnemigo Además, cuando cae un enemigo, ganan un {suyos.barra:25}% de barra de turno.]'],
    'El junco desde el que Ching Shih mandó la flota de la Bandera Roja, la mayor escuadra pirata que ha surcado el mar de la China.'),
  insignia('trirreme', 'Trirreme de Halicarnaso', 'artemisia', 'Control', 230, 116, 'Jabalinas',
    ['Falsa bandera', 3, 'Hace un {obj.dano:75>100}% de daño a un enemigo y le inflige Marca durante {obj.marca:1>2@4} turnos[2 y Silencio durante {obj.silencio:1} turno].{recarga}', true],
    ['Espolón de bronce', 'Hace un {obj.puro:140>185}% de daño a un enemigo e ignora su defensa.[3 Además, lo aturde durante {obj.aturdimiento:1} turno.][7 Además, inflige Brecha a todos los enemigos durante {en.brecha:2} turnos.]', true],
    ['Reina de Caria', 'Líder: los barcos de la Antigüedad ganan {suyos.velocidad:6>12} de velocidad.[4 Los de Grecia y Persia empiezan la batalla con Presagio durante {suyos/Grecia&Persia.presagio:2} turnos.][7@golpea* Además, cuando un barco de la Antigüedad golpea a un enemigo con Marca, gana un {el.barra?marca:10}% de barra de turno.]'],
    'La nave de Artemisia en Salamina. Acorralada, embistió a un aliado para que los griegos la tomaran por suya, y escapó.'),
  barco('venganza', 'Venganza de la Reina Ana', 'barbanegra', 'Atacante', 900, 300, 30, 118, 'Andanada',
    ['Fuego a discreción', 3, 'Hace tres veces un {obj.triple:43>56>68}% de daño a un enemigo[2 y le inflige Quemadura durante {obj.quemadura:1>2@5} turnos].', true],
    '@entrar Gana Furia durante {yo.furia:1>2@4} turnos[1 y recupera un {yo.prot:5>15}% de su protección].[7 Además, inflige Marca a todos los enemigos durante {en.marca:1} turno.]',
    'Fragata de cuarenta cañones que Barbanegra capturó a los franceses. Con ella bloqueó el puerto de Charleston.'),
  barco('goldenhind', 'Golden Hind', 'drake', 'Atacante', 850, 280, 28, 126, 'Culebrina',
    ['Golpe de mano', 3, 'Hace un {obj.dano:110>150}% de daño a un enemigo y le roba un {obj.roba:12>25}% de barra de turno.[2 Además, le roba{obj.robaefecto} un efecto positivo y gana Celeridad durante {yo.celeridad:1} turno.]{recarga}', true],
    '@entrar Quita un {rapido.quita:22>40}% de barra de turno al enemigo más rápido.[7 Además, le inflige Brecha durante {rapido.brecha:2} turnos y Marca durante {rapido.marca:2} turnos.]',
    'El galeón con el que Francis Drake dio la vuelta al mundo saqueando los puertos del Pacífico.'),
  barco('clewbay', 'Galera de Clew Bay', 'grace', 'Tanque', 1250, 200, 60, 104, 'Abordaje',
    ['Muro de remos', 4, 'Provoca durante {yo.provocacion:2} turnos y recupera un {yo.prot:3>10>25}% de su protección.[2 Además, gana Represalia durante {yo.represalia:2} turnos.]', false],
    '@entrar Provoca durante {yo.provocacion:1>2@4} turnos[1 y recupera un {yo.prot:5>15}% de su protección].[7 Además, gana Égida durante {yo.egida:2} turnos.]',
    'Una de las galeras con las que Grace O’Malley cobraba peaje a todo el que cruzaba sus aguas del oeste de Irlanda.'),
  barco('drakkar', 'Drakkar', 'ragnar', 'Atacante', 950, 290, 32, 120, 'Hachas',
    ['Al abordaje', 3, 'Hace un {obj.dano:110>150}% de daño a un enemigo, o un {obj.dano|mitad:165>220}% si le queda menos de la mitad de su vida.{recarga}', true],
    '@entrar Hace un {debilvisible.dano:75>100}% de daño al enemigo con menos vida.[7 Además, gana Furia durante {yo.furia:2} turnos.]',
    'El barco largo de los vikingos: ligero, rápido y de tan poco calado que remontaba los ríos hasta París.'),
  barco('naglfar', 'Naglfar', 'loki', 'Control', 950, 235, 36, 116, 'Garfios',
    ['Niebla de Hel', 4, 'Hace un {obj.dano:92>110}% de daño a un enemigo y le inflige Miedo durante {obj.miedo:1>2@5} turnos[3 y Silencio durante {obj.silencio:1} turno].[7 Además, le inflige Veneno durante {obj.veneno:2} turnos y Condena durante {obj.condena:2} turnos.]', true],
    '@entrar Aturde al enemigo más rápido durante {rapido.aturdimiento:1} turno y le quita un {rapido.quita:4>16}% de barra de turno.[7 Además, inflige Marca a todos los enemigos durante {en.marca:2} turnos.]',
    'El barco hecho con las uñas de los muertos. Loki lo llevará al timón el día del Ragnarök.', 0.9),
  barco('argo', 'Argo', 'hercules', 'Tanque', 1300, 195, 62, 102, 'Embestida',
    ['Remeros de leyenda', 4, 'Provoca durante {yo.provocacion:2} turnos y recupera un {yo.cura:6>13}% de su vida.[2 Además, otro barco aliado al azar gana Celeridad durante {azar.celeridad:2} turnos.][7 Además, el Argo gana Égida durante {yo.egida:2} turnos.]', false],
    '@entrar Los barcos aliados ganan Égida durante {al.egida:1>2@4} turnos[1 y recuperan un {al.prot:2>7}% de su protección].[7 Además, ganan un {al.barra:15}% de barra de turno.]',
    'La nave de Jasón y los argonautas, entre ellos Hércules. Su proa, tallada en un roble de Dodona, hablaba.'),
  barco('dromon', 'Dromón', 'belisario', 'Control', 950, 230, 36, 114, 'Ballesta de torno',
    ['Fuego griego', 4, 'Hace un {en.dano:50>58}% de daño a todos los enemigos y les inflige Quemadura durante {en.quemadura:1>2@2} turnos.[7 Además, les inflige Brecha durante {en.brecha:1} turno y Herida durante {en.herida:2} turnos.]', false],
    '@entrar Inflige Quemadura a todos los enemigos durante {en.quemadura:1>2@2} turnos[1 y les quita un {en.quita:2>7}% de barra de turno].[7 Además, les inflige Marca durante {en.marca:1} turno.]',
    'La galera de guerra de Bizancio. Una flota de dromones llevó a Belisario a reconquistar África para el Imperio.', 0.9),
  barco('barcasolar', 'Barca solar', 'isis', 'Sanadora', 1150, 200, 45, 114, 'Rayo de sol',
    ['Amanecer', 3, 'Los barcos aliados recuperan un {al.cura:23>35}% de su vida[1 y un {al.prot:10>20}% de su protección].{recarga}', false],
    '@entrar Los barcos aliados recuperan un {al.cura:23>35}% de su vida[1 y un {al.prot:10>20}% de su protección].[7 Además, pierden{al.limpia} todos los efectos negativos.]',
    'La barca en la que Ra cruza el cielo cada día. Isis viaja en ella y la defiende de la serpiente Apofis.', 0.8),
  barco('shtandart', 'Shtandart', 'pedro', 'Apoyo', 1050, 250, 40, 126, 'Batería de babor',
    ['Zafarrancho', 4, 'Los demás barcos aliados ganan un {otros.barra:21>30}% de barra de turno[2 y Celeridad durante {otros.celeridad:1} turno].[7 Además, ganan Furia durante {otros.furia:1} turno.]', false],
    '@entrar Los demás barcos aliados ganan un {otros.barra:24>40}% de barra de turno.[7 Además, la recarga de sus habilidades especiales se reduce en {otros.acorta:1} turno.]',
    'La primera fragata de la flota del Báltico, botada en 1703. Pedro el Grande fue su primer capitán.'),
].map((b) => [b.id, b]));
