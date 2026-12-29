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
    ['Cerrar la bocana', 3, 'Los barcos aliados ganan Égida {al.egida:1>2@4} turnos y recuperan el {al.prot:7>15} % de su protección.[7 Además los de la Edad Moderna ganan un {al/Edad Moderna.barra:15} % de barra de turno.]', false],
    ['Andanada de Cartagena', '{en.dano:110>150} % de daño a todos los enemigos[2 y Brecha {en.brecha:1>2@5} turnos].[3 Al más débil lo deja ardiendo: Quemadura {debil.quemadura:2} turnos.][7 Además aturde {fuerte.aturdimiento:1} turno al enemigo con más ataque.]', false],
    ['Ni un palmo', 'Líder: los barcos de la Edad Moderna ganan un {suyos.vidamax:6>15} % de vida.[4 Los de España empiezan además la batalla con Égida {suyos/España.egida:2} turnos.][7@turno* Además recuperan el {el.prot:5} % de su protección al empezar cada uno de sus turnos.]'],
    'Navío de setenta cañones, insignia de Blas de Lezo en la defensa de Cartagena de Indias en 1741.'),
  insignia('juncorojo', 'Junco de la Bandera Roja', 'chingshih', 'Apoyo', 215, 118, 'Lanzas de fuego',
    ['Código de la flota', 3, 'Los barcos aliados ganan Furia {al.furia:1>2@2} turnos. Roba un {rapido.roba:10>15} % de barra de turno al enemigo más rápido.{recarga}', false],
    ['Abordaje general', '{en.dano:88>100} % de daño a todos los enemigos y Miedo {en.miedo:1} turno.[1 Los barcos aliados recuperan el {al.cura:8>15} % de su vida.][7 Además roba a cada enemigo un {en.roba:15} % de barra de turno.]', false],
    ['Mil velas', 'Líder: los barcos Piratas ganan un {suyos.ataque:4>10} % de ataque.[4 Además hacen un {suyos.mas?quemadura:5>8} % más de daño a los enemigos con Quemadura.][7@caeEnemigo Cada vez que cae un enemigo, ganan además un {suyos.barra:25} % de barra de turno.]'],
    'El junco desde el que Ching Shih mandó la flota de la Bandera Roja, la mayor escuadra pirata que ha surcado el mar de la China.'),
  insignia('trirreme', 'Trirreme de Halicarnaso', 'artemisia', 'Control', 230, 116, 'Jabalinas',
    ['Falsa bandera', 3, '{obj.dano:75>100} % de daño a un enemigo y Marca {obj.marca:1>2@4} turnos.[2 Lo confunde con las señales: Silencio {obj.silencio:1} turno.]{recarga}', true],
    ['Espolón de bronce', '{obj.puro:140>185} % de daño a un enemigo, sin contar con su defensa[3 , y Aturdimiento {obj.aturdimiento:1} turno].[7 Además pone Brecha {en.brecha:2} turnos a todos los enemigos.]', true],
    ['Reina de Caria', 'Líder: los barcos de la Antigüedad ganan {suyos.velocidad:6>12} de velocidad.[4 Los de Grecia y Persia empiezan además la batalla con Presagio {suyos/Grecia&Persia.presagio:2} turnos.][7@golpea* Además ganan un {el.barra?marca:10} % de barra de turno cada vez que golpean a un enemigo con Marca.]'],
    'La nave de Artemisia en Salamina. Acorralada, embistió a un aliado para que los griegos la tomaran por suya, y escapó.'),
  barco('venganza', 'Venganza de la Reina Ana', 'barbanegra', 'Atacante', 900, 300, 30, 118, 'Andanada',
    ['Fuego a discreción', 3, 'Un ataque de tres andanadas del {obj.triple:43>56>68} % a un enemigo[2 y Quemadura {obj.quemadura:1>2@5} turnos].', true],
    '@entrar Gana Furia {yo.furia:1>2@4} turnos[1 y recupera el {yo.prot:5>15} % de su protección].[7 Además pone Marca {en.marca:1} turno a todos los enemigos.]',
    'Fragata de cuarenta cañones que Barbanegra capturó a los franceses. Con ella bloqueó el puerto de Charleston.'),
  barco('goldenhind', 'Golden Hind', 'drake', 'Atacante', 850, 280, 28, 126, 'Culebrina',
    ['Golpe de mano', 3, '{obj.dano:110>150} % de daño a un enemigo y le roba un {obj.roba:12>25} % de barra de turno.[2 Se va con el botín: le roba{obj.robaefecto} un efecto positivo y gana Celeridad {yo.celeridad:1} turno.]{recarga}', true],
    '@entrar Quita un {rapido.quita:22>40} % de barra de turno al enemigo más rápido.[7 Además lo deja con Brecha {rapido.brecha:2} turnos y Marca {rapido.marca:2} turnos.]',
    'El galeón con el que Francis Drake dio la vuelta al mundo saqueando los puertos del Pacífico.'),
  barco('clewbay', 'Galera de Clew Bay', 'grace', 'Tanque', 1250, 200, 60, 104, 'Abordaje',
    ['Muro de remos', 4, 'Provoca {yo.provocacion:2} turnos y recupera el {yo.prot:3>10>25} % de su protección.[2 Quien aborda sale escaldado: Represalia {yo.represalia:2} turnos.]', false],
    '@entrar Provoca {yo.provocacion:1>2@4} turnos[1 y recupera el {yo.prot:5>15} % de su protección].[7 Además gana Égida {yo.egida:2} turnos.]',
    'Una de las galeras con las que Grace O’Malley cobraba peaje a todo el que cruzaba sus aguas del oeste de Irlanda.'),
  barco('drakkar', 'Drakkar', 'ragnar', 'Atacante', 950, 290, 32, 120, 'Hachas',
    ['Al abordaje', 3, '{obj.dano:110>150} % de daño a un enemigo, o {obj.dano|mitad:165>220} % si le queda menos de la mitad de la vida.{recarga}', true],
    '@entrar {debilvisible.dano:75>100} % de daño al enemigo con menos vida.[7 Además gana Furia {yo.furia:2} turnos.]',
    'El barco largo de los vikingos: ligero, rápido y de tan poco calado que remontaba los ríos hasta París.'),
  barco('naglfar', 'Naglfar', 'loki', 'Control', 950, 235, 36, 116, 'Garfios',
    ['Niebla de Hel', 4, '{obj.dano:92>110} % de daño a un enemigo y Miedo {obj.miedo:1>2@5} turnos.[3 La niebla no deja oír las órdenes: Silencio {obj.silencio:1} turno.][7 Además Veneno {obj.veneno:2} turnos y Condena {obj.condena:2} turnos.]', true],
    '@entrar Aturde {rapido.aturdimiento:1} turno al enemigo más rápido y le quita un {rapido.quita:4>16} % de barra de turno.[7 Además pone Marca {en.marca:2} turnos a todos los enemigos.]',
    'El barco hecho con las uñas de los muertos. Loki lo llevará al timón el día del Ragnarök.', 0.9),
  barco('argo', 'Argo', 'hercules', 'Tanque', 1300, 195, 62, 102, 'Embestida',
    ['Remeros de leyenda', 4, 'Provoca {yo.provocacion:2} turnos y recupera el {yo.cura:6>13} % de su vida.[2 Hércules lleva el ritmo: otro barco aliado al azar gana Celeridad {azar.celeridad:2} turnos.][7 Además gana Égida {yo.egida:2} turnos.]', false],
    '@entrar Los barcos aliados ganan Égida {al.egida:1>2@4} turnos[1 y recuperan el {al.prot:2>7} % de su protección].[7 Además ganan un {al.barra:15} % de barra de turno.]',
    'La nave de Jasón y los argonautas, entre ellos Hércules. Su proa, tallada en un roble de Dodona, hablaba.'),
  barco('dromon', 'Dromón', 'belisario', 'Control', 950, 230, 36, 114, 'Ballesta de torno',
    ['Fuego griego', 4, '{en.dano:50>58} % de daño a todos los enemigos y Quemadura {en.quemadura:1>2@2} turnos.[7 El agua no lo apaga: Brecha {en.brecha:1} turno y Herida {en.herida:2} turnos.]', false],
    '@entrar Quemadura {en.quemadura:1>2@2} turnos a todos los enemigos[1 y les quita un {en.quita:2>7} % de barra de turno].[7 Además les pone Marca {en.marca:1} turno.]',
    'La galera de guerra de Bizancio. Una flota de dromones llevó a Belisario a reconquistar África para el Imperio.', 0.9),
  barco('barcasolar', 'Barca solar', 'isis', 'Sanadora', 1150, 200, 45, 114, 'Rayo de sol',
    ['Amanecer', 3, 'Los barcos aliados recuperan el {al.cura:23>35} % de su vida[1 y el {al.prot:10>20} % de su protección].{recarga}', false],
    '@entrar Los barcos aliados recuperan el {al.cura:23>35} % de su vida[1 y el {al.prot:10>20} % de su protección].[7 Además les quita{al.limpia} los efectos negativos.]',
    'La barca en la que Ra cruza el cielo cada día. Isis viaja en ella y la defiende de la serpiente Apofis.', 0.8),
  barco('shtandart', 'Shtandart', 'pedro', 'Apoyo', 1050, 250, 40, 126, 'Batería de babor',
    ['Zafarrancho', 4, 'Los demás barcos aliados ganan un {otros.barra:21>30} % de barra de turno[2 y Celeridad {otros.celeridad:1} turno].[7 Además ganan Furia {otros.furia:1} turno.]', false],
    '@entrar Los demás barcos aliados ganan un {otros.barra:24>40} % de barra de turno.[7 Además adelantan {otros.acorta:1} turno sus recargas.]',
    'La primera fragata de la flota del Báltico, botada en 1703. Pedro el Grande fue su primer capitán.'),
].map((b) => [b.id, b]));
