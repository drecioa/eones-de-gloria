// Datos de los héroes. Los efectos de cada habilidad están en combate.ts, por id de héroe.
export type Bando = 'Mitología' | 'Historia';
export type Papel = 'Apoyo' | 'Atacante' | 'Tanque' | 'Control' | 'Sanadora';
/** Época o pueblo del héroe. Se suman al bando y un héroe puede tener varias. */
export type Etiqueta = 'Antigüedad' | 'Grecia' | 'Imperio Romano' | 'Egipto' | 'Edad Media';

export interface Heroe {
  id: string;
  nombre: string;
  bando: Bando;
  papel: Papel;
  etiquetas: Etiqueta[];
  vida: number;
  ataque: number;
  defensa: number;
  velocidad: number;
  /** Multiplicador del ataque básico. */
  basico: number;
  especial: { nombre: string; recarga: number; texto: string; aEnemigo: boolean };
  talento: { nombre: string; texto: string; lider?: true };
}

const h = (
  id: string, nombre: string, bando: Bando, papel: Papel,
  vida: number, ataque: number, defensa: number, velocidad: number, basico: number,
  especial: [string, number, string, boolean], talento: [string, string, true?],
): Heroe => ({
  id, nombre, bando, papel, etiquetas: [], vida, ataque, defensa, velocidad, basico,
  especial: { nombre: especial[0], recarga: especial[1], texto: especial[2], aEnemigo: especial[3] },
  talento: { nombre: talento[0], texto: talento[1], ...(talento[2] && { lider: true as const }) },
});

export const HEROES: Record<string, Heroe> = Object.fromEntries([
  h('atenea', 'Atenea', 'Mitología', 'Apoyo', 1000, 220, 40, 125, 1,
    ['Égida', 4, 'Todos los aliados ganan Égida 2 turnos. Los de Grecia recuperan además el 15 % de su protección.', false],
    ['Estratega', 'Líder: los aliados de Mitología ganan 10 de velocidad.', true]),
  h('aquiles', 'Aquiles', 'Mitología', 'Atacante', 900, 330, 30, 120, 1,
    ['Cólera', 3, '220 % de daño a un enemigo.', true],
    ['Hijo de Tetis', '30 % de probabilidad de crítico, y un 3 % más por cada otro aliado de Grecia.']),
  h('hercules', 'Hércules', 'Mitología', 'Tanque', 1500, 200, 70, 100, 1,
    ['Duodécimo trabajo', 4, 'Provoca 2 turnos y recupera el 15 % de su vida.', false],
    ['Vigor', 'Recupera el 3 % de su vida al empezar su turno.']),
  h('medusa', 'Medusa', 'Mitología', 'Control', 950, 230, 35, 115, 0.9,
    ['Mirada pétrea', 4, '120 % de daño y aturde 1 turno.', true],
    ['Serpientes', 'Su ataque básico envenena 2 turnos.']),
  h('isis', 'Isis', 'Mitología', 'Sanadora', 1050, 185, 45, 110, 0.8,
    ['Alas protectoras', 3, 'Cura el 15 % de la vida a todos los aliados, y el 25 % a los de Egipto.', false],
    ['Aliento de vida', 'Una vez por batalla, el primer aliado caído vuelve con el 25 % de su vida.']),
  h('cesar', 'Julio César', 'Historia', 'Apoyo', 1000, 220, 40, 125, 1,
    ['Alea iacta est', 4, 'Los demás aliados ganan un 30 % de barra de turno.', false],
    ['Veni, vidi, vici', 'Líder: los aliados de Historia ganan un 16 % de ataque.', true]),
  h('gengis', 'Gengis Kan', 'Historia', 'Atacante', 850, 310, 25, 130, 0.9,
    ['Horda', 3, '110 % de daño a todos los enemigos.', false],
    ['Conquista', 'Gana 10 de velocidad por cada enemigo derrotado, y los demás aliados de la Edad Media ganan 5.']),
  h('leonidas', 'Leónidas', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Muro de escudos', 4, 'Provoca y gana Égida 2 turnos. Los demás aliados de Grecia ganan Égida 1 turno.', false],
    ['Contragolpe', '50 % de probabilidad de devolver cada golpe con su básico. Si un enemigo provoca, lo recibe él.']),
  h('cleopatra', 'Cleopatra', 'Historia', 'Control', 950, 230, 35, 115, 0.9,
    ['Áspid', 3, '100 % de daño, Veneno 3 turnos y Brecha 2 turnos. Con otro aliado de Egipto, 130 % de daño.', true],
    ['Audiencia real', 'El enemigo más rápido empieza la batalla con medio turno de retraso.']),
  h('juana', 'Juana de Arco', 'Historia', 'Sanadora', 1050, 185, 45, 110, 0.8,
    ['Estandarte', 3, 'Cura el 35 % de la vida al aliado más herido y le quita los efectos negativos. Los aliados de la Edad Media que no reciban esa cura recuperan el 15 %.', false],
    ['Fe inquebrantable', 'Una vez por batalla sobrevive a un golpe mortal con 1 de vida.']),
  // Héroes y tropas centrados en la protección. No hacen nada con ella en los niveles 1 y 2, donde nadie la tiene.
  h('hefesto', 'Hefesto', 'Mitología', 'Apoyo', 1100, 200, 45, 105, 1,
    ['Forja divina', 3, 'Todos los aliados recuperan el 25 % de su protección.', false],
    ['Armero de los dioses', 'Los aliados empiezan la batalla con un 20 % más de protección.']),
  h('mirmidon', 'Mirmidón', 'Mitología', 'Atacante', 950, 235, 35, 118, 1,
    ['Carga de lanzas', 3, '160 % de daño a un enemigo y recupera el 30 % de su protección.', true],
    ['Filas cerradas', 'Hace un 20 % más de daño mientras le quede protección.']),
  h('adriano', 'Adriano', 'Historia', 'Apoyo', 1050, 200, 45, 108, 1,
    ['Muro de Adriano', 4, 'Todos los aliados aumentan su protección máxima un 15 % y ganan esa cantidad. Los del Imperio Romano, un 25 %.', false],
    ['Fortificación', 'Recibe un 20 % menos de daño mientras le quede protección.']),
  h('legionario', 'Legionario', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Testudo', 4, 'Provoca 2 turnos y recupera el 50 % de su protección. Los demás aliados del Imperio Romano recuperan el 20 %.', false],
    ['Scutum', 'Recupera el 10 % de su protección al empezar su turno.']),
  // Egipto y la Edad Media: cuatro famosos y cuatro tropas.
  h('anubis', 'Anubis', 'Mitología', 'Control', 950, 230, 35, 115, 0.9,
    ['Peso del corazón', 4, '130 % de daño y Brecha 2 turnos. Si el enemigo está envenenado, además lo aturde 1 turno.', true],
    ['Guía de almas', 'Cada vez que cae un enemigo, los aliados de Egipto recuperan el 10 % de su vida.']),
  h('ramses', 'Ramsés II', 'Historia', 'Atacante', 880, 300, 28, 122, 1,
    ['Carga de Qadesh', 3, '140 % de daño a un enemigo y 40 % a los demás.', true],
    ['Faraón guerrero', 'Líder: los aliados de Egipto ganan 10 de velocidad.', true]),
  h('arturo', 'Rey Arturo', 'Mitología', 'Atacante', 950, 290, 35, 115, 1,
    ['Excalibur', 3, '150 % de daño a un enemigo. Los aliados de la Edad Media ganan Égida 1 turno.', true],
    ['Mesa Redonda', 'Líder: los aliados de la Edad Media ganan 15 de defensa.', true]),
  h('cid', 'El Cid', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Tizona', 4, '100 % de daño a un enemigo y provoca 2 turnos.', true],
    ['Victoria póstuma', 'Al caer, los demás aliados ganan un 20 % de barra de turno, y los de la Edad Media, Égida 2 turnos.']),
  h('momia', 'Momia', 'Mitología', 'Tanque', 1400, 190, 60, 95, 1,
    ['Vendas eternas', 4, 'Provoca y gana Égida 2 turnos.', false],
    ['Maldición de la tumba', 'Quien la golpea queda envenenado 2 turnos.']),
  h('arquero', 'Arquero egipcio', 'Historia', 'Atacante', 850, 245, 28, 122, 1,
    ['Lluvia de flechas', 3, '65 % de daño a todos los enemigos.', false],
    ['Punto débil', 'Hace un 25 % más de daño a los enemigos con Brecha.']),
  h('templario', 'Templario', 'Historia', 'Atacante', 1000, 240, 45, 110, 1,
    ['Deus vult', 3, '160 % de daño a un enemigo. Con otro aliado de la Edad Media, gana Égida 2 turnos.', true],
    ['Orden militar', 'Hace un 8 % más de daño por cada otro aliado de la Edad Media.']),
  h('jinete', 'Jinete mongol', 'Historia', 'Control', 850, 230, 25, 128, 0.9,
    ['Flecha silbante', 3, '130 % de daño y quita al enemigo un 30 % de barra de turno.', true],
    ['Hostigador', 'Tras su ataque básico gana un 15 % de barra de turno.']),
].map((x) => [x.id, x]));

// Aparte de la lista de héroes, para ver de un vistazo quién comparte etiqueta.
const ETIQUETAS: Record<Etiqueta, string> = {
  'Antigüedad': 'atenea aquiles hercules medusa isis cesar leonidas cleopatra hefesto mirmidon adriano legionario anubis ramses momia arquero',
  'Grecia': 'atenea aquiles hercules medusa leonidas hefesto mirmidon',
  'Imperio Romano': 'cesar adriano legionario',
  'Egipto': 'isis cleopatra anubis ramses momia arquero',
  'Edad Media': 'gengis juana arturo cid templario jinete',
};
for (const [etiqueta, ids] of Object.entries(ETIQUETAS)) for (const id of ids.split(' ')) HEROES[id].etiquetas.push(etiqueta as Etiqueta);

export const NIVEL_MAX = 10;
/** Cada nivel añade un 8 % de vida y de ataque. */
export const factorNivel = (nivel: number) => 1 + 0.08 * (nivel - 1);
/** Protección como parte de la vida máxima: nada en los niveles 1 y 2, y un 15 % más por nivel desde el 3. */
export const parteProteccion = (nivel: number) => 0.15 * Math.max(0, nivel - 2);
// El ataque crece lo mismo que el aguante (vida más protección). Así las batallas entre niveles iguales
// duran lo mismo y los golpes que deciden un duelo lo siguen decidiendo en cualquier nivel.
export const factorAtaque = (nivel: number) => factorNivel(nivel) * (1 + parteProteccion(nivel));
