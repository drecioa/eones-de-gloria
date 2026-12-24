// Datos de los héroes. Los efectos de cada habilidad están en combate.ts, por id de héroe.
export type Bando = 'Mitología' | 'Historia';
export type Papel = 'Apoyo' | 'Atacante' | 'Tanque' | 'Control' | 'Sanadora';
/** Época, pueblo o naturaleza del héroe. Se suman al bando y un héroe puede tener varias. */
export type Etiqueta = 'Antigüedad' | 'Grecia' | 'Imperio Romano' | 'Egipto' | 'Edad Media' | 'Nórdicos' | 'Japón' | 'Edad Moderna' | 'España'
  | 'Horda de Oro' | 'Aztecas' | 'Deidad';

/** Habilidad que se pulsa. El `id` elige su icono y su regla en combate.ts: la primera lleva el del héroe y las demás añaden su número. */
export interface Especial { id: string; nombre: string; recarga: number; texto: string; aEnemigo: boolean }
export interface Talento { id: string; nombre: string; texto: string; lider?: true }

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
  nombreBasico: string;
  /** Habilidades con recarga, al menos una. Las últimas son las que la decisión automática usa antes. */
  especiales: Especial[];
  /** Pasivas, al menos una. */
  talentos: Talento[];
  /** Quién es, en un par de frases, para la pantalla de detalle. */
  descripcion: string;
}

// El quinto dato fija el `id` cuando el orden de la lista no es el de llegada de las habilidades.
type DatosEspecial = [string, number, string, boolean, string?];
type DatosTalento = [string, string, true?];
// Casi todos tienen una especial y una pasiva: esos las dan sueltas, y los que tienen más, en una lista.
const lista = <T extends unknown[]>(x: T | T[]): T[] => (Array.isArray(x[0]) ? x : [x]) as T[];

/** Quién es cada uno, para la pantalla de detalle. */
const DESCRIPCIONES: Record<string, string> = {
  atenea: 'Diosa griega de la sabiduría y de la guerra justa, nacida ya armada de la cabeza de Zeus. Protege a los héroes que piensan antes de golpear.',
  aquiles: 'El mejor guerrero de los aqueos en la guerra de Troya. Hijo de la nereida Tetis, invulnerable salvo por el talón, y temible cuando se desata su cólera.',
  hercules: 'Hijo de Zeus y el más fuerte de los héroes griegos. Superó los doce trabajos y viste la piel del león de Nemea, que ningún arma atraviesa.',
  medusa: 'La gorgona de cabellos de serpiente, cuya mirada convierte en piedra a quien se cruza con ella. Maldita por los dioses y temida por los héroes.',
  isis: 'Diosa egipcia de la magia y de la vida. Reunió el cuerpo de Osiris y lo devolvió a la vida, y desde entonces protege a los suyos de todo mal.',
  cesar: 'General y dictador de Roma. Conquistó las Galias, cruzó el Rubicón y cambió la República para siempre. Sus legiones lo seguían a cualquier parte.',
  gengis: 'Unió a las tribus de la estepa y fundó el Imperio mongol, el mayor imperio de tierras contiguas de la historia. Sus jinetes llegaron de China a Europa.',
  leonidas: 'Rey de Esparta. Con trescientos de los suyos cerró el paso de las Termópilas al ejército persa y resistió hasta el último hombre.',
  cleopatra: 'Última reina del Egipto de los Ptolomeos. Culta, astuta y políglota, se alió con César y con Marco Antonio para salvar su trono.',
  juana: 'La Doncella de Orleans. Una campesina que, guiada por sus visiones, levantó el sitio de Orleans y devolvió la esperanza a Francia.',
  hefesto: 'Dios griego del fuego y de la fragua. Cojo y despreciado en el Olimpo, forjó las armas de los dioses y la armadura de Aquiles.',
  mirmidon: 'Soldado de la tropa de Aquiles en Troya. Los mirmidones, disciplinados y leales, luchaban hombro con hombro tras sus escudos.',
  adriano: 'Emperador de Roma nacido en Hispania. Prefirió fortificar las fronteras a ensancharlas, y levantó en Britania el muro que lleva su nombre.',
  legionario: 'El soldado de a pie de Roma. Con su escudo, su pilum y su gladius, y con una disciplina de hierro, conquistó el Mediterráneo.',
  anubis: 'Dios egipcio con cabeza de chacal. Guía a los muertos y pesa su corazón contra una pluma para decidir si merecen la otra vida.',
  ramses: 'Ramsés el Grande, faraón guerrero y constructor. Cargó con su carro en Qadesh contra los hititas y reinó Egipto durante sesenta y seis años.',
  arturo: 'El rey legendario de Britania. Sacó la espada de la piedra, empuñó Excalibur y reunió a los mejores caballeros en torno a la Mesa Redonda.',
  cid: 'Rodrigo Díaz de Vivar, el Campeador. Caballero castellano que conquistó Valencia y del que cuenta la leyenda que ganó una batalla después de muerto.',
  momia: 'Un guardián del antiguo Egipto, embalsamado para la eternidad. Quien perturba su tumba carga con su maldición.',
  arquero: 'Tirador de los ejércitos del faraón. Con su arco compuesto, a pie o desde el carro, castigaba al enemigo antes del choque.',
  templario: 'Caballero de la Orden del Temple, monje y soldado a la vez. Juró proteger a los peregrinos y era de los últimos en abandonar el campo.',
  jinete: 'Arquero a caballo de la estepa. Dispara al galope, hostiga sin descanso y se retira antes de que el enemigo pueda responder.',
  odin: 'Padre de todos los dioses nórdicos. Dio un ojo a cambio de sabiduría y sus cuervos, Hugin y Munin, le cuentan cuanto ocurre en el mundo.',
  thor: 'Dios nórdico del trueno y protector de los hombres. Su martillo Mjölnir nunca falla el golpe y vuelve siempre a su mano.',
  loki: 'El embaucador de los dioses nórdicos. Cambia de forma, miente con gracia y sus enredos traen tanta ayuda como desgracias.',
  valquiria: 'Doncella guerrera al servicio de Odín. Recorre el campo de batalla y elige a los caídos dignos de entrar en el Valhalla.',
  ragnar: 'Rey vikingo de las sagas, azote de Francia e Inglaterra. Cuentan que murió riendo en un foso de serpientes.',
  escudera: 'Guerrera de las sagas nórdicas. Lucha en primera línea del muro de escudos y devuelve cada golpe que recibe.',
  amaterasu: 'Diosa japonesa del sol y antepasada de los emperadores. Cuando se escondió en una cueva, el mundo entero quedó a oscuras.',
  tomoe: 'Samurái del siglo XII, célebre por su arco y su naginata. Las crónicas dicen que valía por mil guerreros.',
  musashi: 'El espadachín más famoso de Japón. Invicto en más de sesenta duelos, creó el estilo de las dos espadas y escribió El libro de los cinco anillos.',
  samurai: 'Guerrero de la nobleza japonesa. Vive según el bushido, el camino del guerrero, y antepone el honor a la propia vida.',
  ninja: 'Espía y asesino del Japón feudal. Ataca desde las sombras con veneno y shuriken, y desaparece antes de ser visto.',
  viriato: 'Pastor lusitano convertido en caudillo. Con emboscadas y guerrillas tuvo en jaque a Roma durante años, hasta que lo mataron a traición.',
  trajano: 'El primer emperador nacido en Hispania. Con él Roma alcanzó su mayor extensión, y el Senado lo llamó el mejor de los príncipes.',
  dama: 'El busto íbero más célebre, hallado en Elche. Nadie sabe si representa a una diosa, a una sacerdotisa o a una reina.',
  pelayo: 'Noble astur que venció en Covadonga y fundó el reino de Asturias. La tradición ve en él el comienzo de la Reconquista.',
  isabel: 'Reina de Castilla. Con Fernando de Aragón unió las coronas, terminó la conquista de Granada y pagó el viaje de Colón.',
  almogavar: 'Infante ligero de la Corona de Aragón. Golpeaba su hierro contra las piedras al grito de «¡Desperta ferro!» antes de cargar.',
  capitan: 'Gonzalo Fernández de Córdoba, el Gran Capitán. Venció en Ceriñola combinando picas y arcabuces y cambió la forma de hacer la guerra.',
  quijote: 'El ingenioso hidalgo de La Mancha. Enloquecido por los libros de caballerías, sale con Sancho Panza a deshacer agravios y a pelear con gigantes.',
  lezo: 'Almirante español, cojo, manco y tuerto. Defendió Cartagena de Indias en 1741 frente a una flota inglesa muy superior, y venció.',
  tercio: 'Soldado de los tercios españoles. Picas, espadas y arcabuces en un mismo cuadro que dominó los campos de Europa durante siglo y medio.',
  agustina: 'Heroína de los Sitios de Zaragoza. Disparó un cañón abandonado cuando la batería había caído y detuvo el asalto francés.',
  batu: 'Nieto de Gengis Kan y fundador de la Horda de Oro. Arrasó Rusia, Polonia y Hungría, y gobernó la estepa desde su capital de tiendas a orillas del Volga.',
  subotai: 'El mejor general de Gengis Kan. Hijo de un herrero, ganó más de sesenta batallas coordinando ejércitos separados por cientos de kilómetros.',
  khutulun: 'Princesa mongola, bisnieta de Gengis Kan. Retaba a luchar a sus pretendientes y ninguno la venció: ganó diez mil caballos y cabalgaba a la guerra junto a su padre.',
  chamana: 'Mediadora entre la Horda y los espíritus. Con su tambor invoca a Tengri, el Cielo Eterno, antes de cada campaña.',
  moctezuma: 'Moctezuma Xocoyotzin, huey tlatoani de los mexicas. Reinaba sobre Tenochtitlan en su mayor esplendor cuando llegaron las naves de Cortés.',
  cuauhtemoc: 'El último tlatoani mexica; su nombre significa «águila que desciende». Defendió Tenochtitlan casa por casa durante el asedio de 1521.',
  jaguar: 'Guerrero de élite mexica. Vestía la piel del jaguar y ganaba su rango capturando enemigos vivos para el templo.',
  huitzilopochtli: 'Dios mexica del sol y de la guerra, patrón de Tenochtitlan. Nació armado y venció a sus cuatrocientos hermanos; cada amanecer exige sangre para seguir brillando.',
  quetzalcoatl: 'La Serpiente Emplumada, dios del viento y de la sabiduría. Bajó al inframundo por los huesos de los muertos y les dio vida con su propia sangre.',
  tezcatlipoca: 'El Espejo Humeante, dios de la noche y del destino. Rival eterno de Quetzalcóatl, lo ve todo en su espejo de obsidiana y da y quita la fortuna a su antojo.',
  zeus: 'Rey de los dioses del Olimpo y señor del cielo. Derrocó a los titanes, y su rayo castiga a dioses y mortales por igual.',
};

// Nombre del ataque básico de cada héroe, por el arma con la que suena y se dibuja.
const BASICOS: Record<string, string> = {
  atenea: 'Lanzada certera', aquiles: 'Estocada del Pélida', hercules: 'Golpe de clava', medusa: 'Mordisco de víbora', isis: 'Conjuro del Nilo',
  cesar: 'Estocada del Rubicón', gengis: 'Flecha del Kan', leonidas: 'Lanzada espartana', cleopatra: 'Daga de palacio', juana: 'Espada de Fierbois',
  hefesto: 'Golpe de martillo', mirmidon: 'Punta de bronce', adriano: 'Tajo del emperador', legionario: 'Estocada de gladio',
  anubis: 'Golpe de cetro', ramses: 'Flecha del faraón', arturo: 'Tajo de Camelot', cid: 'Tajo de Colada', momia: 'Manotazo de ultratumba',
  arquero: 'Disparo certero', templario: 'Mandoble', jinete: 'Tiro al galope',
  odin: 'Gungnir', thor: 'Martillazo atronador', loki: 'Puñalada trapera', valquiria: 'Lanza alada', ragnar: 'Hachazo vikingo', escudera: 'Hacha barbada',
  amaterasu: 'Rayo de sol', tomoe: 'Barrido de lanza', musashi: 'Katana y wakizashi', samurai: 'Tajo de katana', ninja: 'Lanzamiento de kunai',
  viriato: 'Tajo de falcata', trajano: 'Espada de Dacia', dama: 'Plegaria íbera', pelayo: 'Tajo astur', isabel: 'Mandato real',
  almogavar: 'Dardo almogávar', capitan: 'Estocada de ropera', quijote: 'Lanza en ristre', lezo: 'Tiro de mosquete', tercio: 'Golpe de pica',
  agustina: 'Sablazo',
  batu: 'Sable de la Horda', subotai: 'Flecha del estratega', khutulun: 'Llave de lucha', chamana: 'Tambor de los espíritus',
  moctezuma: 'Cetro del tlatoani', cuauhtemoc: 'Tajo de macuahuitl', jaguar: 'Zarpazo de obsidiana',
  huitzilopochtli: 'Dardo solar', quetzalcoatl: 'Ráfaga de plumas', tezcatlipoca: 'Filo de obsidiana', zeus: 'Chispa del Olimpo',
};

const h = (
  id: string, nombre: string, bando: Bando, papel: Papel,
  vida: number, ataque: number, defensa: number, velocidad: number, basico: number,
  especial: DatosEspecial | DatosEspecial[], talento: DatosTalento | DatosTalento[],
): Heroe => ({
  id, nombre, bando, papel, etiquetas: [], descripcion: DESCRIPCIONES[id], vida, ataque, defensa, velocidad, basico, nombreBasico: BASICOS[id],
  especiales: lista(especial).map((e, i) => ({ id: e[4] ?? id + (i || ''), nombre: e[0], recarga: e[1], texto: e[2], aEnemigo: e[3] })),
  talentos: lista(talento).map((t, i) => ({ id: id + (i || ''), nombre: t[0], texto: t[1], ...(t[2] && { lider: true as const }) })),
});

export const HEROES: Record<string, Heroe> = Object.fromEntries([
  h('atenea', 'Atenea', 'Mitología', 'Apoyo', 1000, 220, 40, 125, 1,
    [['Lanza de Palas', 3, '100 % de daño a un enemigo y Marca 1 turno.', true, 'atenea1'],
      ['Égida', 4, 'Todos los aliados ganan Égida 2 turnos. Los de Grecia recuperan además el 15 % de su protección.', false, 'atenea']],
    ['Estratega', 'Líder: los aliados de Mitología ganan 10 de velocidad.', true]),
  h('aquiles', 'Aquiles', 'Mitología', 'Atacante', 900, 330, 30, 120, 1,
    ['Cólera', 3, '210 % de daño a un enemigo.', true],
    [['Hijo de Tetis', '30 % de probabilidad de crítico, y un 3 % más por cada otro aliado de Grecia.'],
      ['Talón de Aquiles', 'Los golpes críticos que recibe le hacen un 25 % más de daño.']]),
  h('hercules', 'Hércules', 'Mitología', 'Tanque', 1500, 200, 70, 100, 1,
    ['Duodécimo trabajo', 4, 'Provoca 2 turnos y recupera el 15 % de su vida.', false],
    ['Hijo de Zeus', 'Recupera el 3 % de su vida al empezar su turno.']),
  h('medusa', 'Medusa', 'Mitología', 'Control', 950, 230, 35, 115, 0.9,
    ['Mirada pétrea', 4, '120 % de daño y aturde 1 turno.', true],
    ['Cabellera de serpientes', 'Su ataque básico envenena 2 turnos.']),
  h('isis', 'Isis', 'Mitología', 'Sanadora', 1050, 185, 45, 110, 0.8,
    [['Alas protectoras', 3, 'Cura el 15 % de la vida a todos los aliados, y el 25 % a los de Egipto.', false],
      ['Nudo de Isis', 5, 'Quita los efectos negativos a todos los aliados y les devuelve el 15 % de su protección.', false]],
    ['Aliento de vida', 'Una vez por batalla, el primer aliado caído vuelve con el 25 % de su vida.']),
  h('cesar', 'Julio César', 'Historia', 'Apoyo', 1000, 220, 40, 125, 1,
    [['Alea iacta est', 4, 'Los demás aliados ganan un 30 % de barra de turno.', false],
      ['Divide et impera', 4, '120 % de daño a un enemigo y Brecha 2 turnos. Todos los enemigos pierden sus efectos positivos.', true]],
    ['Veni, vidi, vici', 'Líder: los aliados de Historia ganan un 16 % de ataque.', true]),
  h('gengis', 'Gengis Kan', 'Historia', 'Atacante', 850, 310, 25, 130, 0.9,
    ['Horda', 3, '110 % de daño a todos los enemigos.', false],
    ['Conquista', 'Gana 10 de velocidad por cada enemigo derrotado, y los demás aliados de la Horda de Oro ganan 5.']),
  h('leonidas', 'Leónidas', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Muro de escudos', 4, 'Provoca y gana Égida 2 turnos. Los demás aliados de Grecia ganan Égida 1 turno.', false],
    ['Molon labe', '50 % de probabilidad de devolver cada golpe con su básico.']),
  h('cleopatra', 'Cleopatra', 'Historia', 'Control', 950, 230, 35, 115, 0.9,
    ['Áspid', 3, '100 % de daño, Veneno 3 turnos y Brecha 2 turnos. Con otro aliado de Egipto, 130 % de daño.', true],
    ['Audiencia real', 'El enemigo más rápido empieza la batalla con medio turno de retraso.']),
  h('juana', 'Juana de Arco', 'Historia', 'Sanadora', 1050, 185, 45, 110, 0.8,
    [['Voces del cielo', 5, 'Todos los aliados recuperan el 10 % de su vida y de su protección y ganan Égida 1 turno.', false, 'juana1'],
      ['Estandarte', 3, 'Cura el 35 % de la vida al aliado más herido y le quita los efectos negativos. Los aliados de la Edad Media que no reciban esa cura recuperan el 15 %.', false, 'juana']],
    ['Fe inquebrantable', 'Una vez por batalla sobrevive a un golpe mortal con 1 de vida.']),
  // Héroes y tropas centrados en la protección. No hacen nada con ella hasta el nivel 4, mientras nadie la tiene.
  h('hefesto', 'Hefesto', 'Mitología', 'Apoyo', 1100, 200, 45, 105, 1,
    [['Forja divina', 3, 'Todos los aliados recuperan el 25 % de su protección.', false],
      ['Martillo y yunque', 3, '140 % de daño a un enemigo y Brecha 2 turnos.', true]],
    ['Armero de los dioses', 'Los aliados empiezan la batalla con un 20 % más de protección, y las Deidades, con un 30 %.']),
  h('mirmidon', 'Mirmidón', 'Mitología', 'Atacante', 950, 235, 35, 118, 1,
    ['Carga de lanzas', 3, '160 % de daño a un enemigo y recupera el 30 % de su protección.', true],
    ['Filas cerradas', 'Hace un 20 % más de daño mientras le quede protección.']),
  h('adriano', 'Adriano', 'Historia', 'Apoyo', 1050, 200, 45, 108, 1,
    ['Muro de Adriano', 4, 'Todos los aliados aumentan su protección máxima un 15 % y ganan esa cantidad. Los del Imperio Romano, un 25 %.', false],
    [['Fortificación', 'Recibe un 20 % menos de daño mientras le quede protección.'],
      ['Limes', 'Los aliados empiezan la batalla con Égida 2 turnos.']]),
  h('legionario', 'Legionario', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Testudo', 4, 'Provoca 2 turnos y recupera el 50 % de su protección. Los demás aliados del Imperio Romano recuperan el 20 %.', false],
    ['Scutum', 'Recupera el 10 % de su protección al empezar su turno.']),
  // Egipto y la Edad Media: cuatro famosos y cuatro tropas.
  h('anubis', 'Anubis', 'Mitología', 'Control', 950, 230, 35, 115, 0.9,
    ['Peso del corazón', 4, '130 % de daño y Brecha 2 turnos. Si el enemigo está envenenado, además lo aturde 1 turno.', true],
    [['Guía de almas', 'Cada vez que cae un enemigo, los aliados de Egipto recuperan el 15 % de su vida.'],
      ['Chacal', 'Hace un 30 % más de daño a los enemigos a los que les queda menos de la mitad de la vida.']]),
  h('ramses', 'Ramsés II', 'Historia', 'Atacante', 880, 300, 28, 122, 1,
    ['Carga de Qadesh', 3, '140 % de daño a un enemigo y 40 % a los demás.', true],
    ['Faraón guerrero', 'Líder: los aliados de Egipto ganan 10 de velocidad.', true]),
  h('arturo', 'Rey Arturo', 'Mitología', 'Atacante', 950, 290, 35, 115, 1,
    ['Excalibur', 3, '150 % de daño a un enemigo. Los aliados de la Edad Media ganan Égida 1 turno.', true],
    ['Mesa Redonda', 'Líder: los aliados de la Edad Media ganan 10 de defensa.', true]),
  h('cid', 'El Cid', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Tizona', 4, '100 % de daño a un enemigo y provoca 2 turnos.', true],
    ['Victoria póstuma', 'Al caer, los demás aliados ganan un 20 % de barra de turno, y los de la Edad Media, Égida 2 turnos.']),
  h('momia', 'Momia', 'Mitología', 'Tanque', 1400, 190, 60, 95, 1,
    ['Vendas eternas', 4, 'Provoca y gana Égida 2 turnos.', false],
    ['Maldición de la tumba', 'Quien la golpea queda envenenado 2 turnos.']),
  h('arquero', 'Arquero egipcio', 'Historia', 'Atacante', 850, 245, 28, 122, 1,
    ['Lluvia de flechas', 3, '75 % de daño a todos los enemigos.', false],
    ['Punto débil', 'Hace un 25 % más de daño a los enemigos con Brecha.']),
  h('templario', 'Templario', 'Historia', 'Atacante', 1000, 240, 45, 110, 1,
    ['Deus vult', 3, '160 % de daño a un enemigo. Con otro aliado de la Edad Media, gana Égida 2 turnos.', true],
    ['Orden militar', 'Hace un 8 % más de daño por cada otro aliado de la Edad Media.']),
  h('jinete', 'Jinete mongol', 'Historia', 'Control', 850, 230, 25, 128, 0.9,
    ['Flecha silbante', 3, '130 % de daño y quita al enemigo un 30 % de barra de turno.', true],
    ['Hostigador', 'Tras su ataque básico gana un 15 % de barra de turno.']),
  // Nórdicos y Japón. Varios tienen dos especiales o dos pasivas.
  h('odin', 'Odín', 'Mitología', 'Apoyo', 1050, 215, 40, 118, 1,
    [['Hugin y Munin', 3, '80 % de daño, Marca 2 turnos y quita al enemigo un 20 % de barra de turno.', true],
      ['Llamada del Valhalla', 5, 'Todos los aliados ganan Furia 2 turnos. Los Nórdicos ganan además un 15 % de barra de turno.', false]],
    [['Padre de todos', 'Líder: los aliados Nórdicos ganan un 12 % de ataque.', true],
      ['Ojo de Mímir', 'Empieza la batalla con media barra de turno.']]),
  h('thor', 'Thor', 'Mitología', 'Atacante', 950, 290, 32, 112, 1,
    [['Mjölnir', 3, '160 % de daño a un enemigo. Si tiene Marca, lo aturde 1 turno.', true],
      ['Tormenta', 5, '75 % de daño a todos los enemigos y Brecha 1 turno.', false]],
    ['Dios del trueno', '25 % de probabilidad de crítico. Con cada crítico gana Furia 2 turnos.']),
  h('loki', 'Loki', 'Mitología', 'Control', 900, 240, 30, 122, 0.9,
    ['Engaño', 3, '110 % de daño, quita los efectos positivos del enemigo y gana Sigilo 2 turnos.', true],
    [['Embaucador', 'Empieza la batalla con Sigilo 2 turnos.'],
      ['Dios del Engaño', 'Hace un 30 % más de daño mientras está en Sigilo.']]),
  h('valquiria', 'Valquiria', 'Mitología', 'Sanadora', 1050, 185, 45, 112, 0.8,
    ['Elegida de Odín', 3, 'Cura el 35 % de la vida al aliado más herido y le da Furia 2 turnos.', false],
    ['Camino al Valhalla', 'Cuando cae un aliado Nórdico, los demás aliados ganan Furia 2 turnos.']),
  h('ragnar', 'Ragnar Lodbrok', 'Historia', 'Atacante', 950, 300, 30, 118, 1,
    [['Incursión', 3, '150 % de daño a un enemigo. Si lo derrota, vuelve a actuar enseguida.', true],
      ['Foso de serpientes', 4, 'Veneno 2 turnos a todos los enemigos.', false]],
    ['Sin miedo a la muerte', 'Hace hasta un 40 % más de daño cuanta menos vida le queda.']),
  h('escudera', 'Escudera', 'Historia', 'Tanque', 1450, 195, 65, 102, 1,
    ['Skjaldborg', 4, 'Provoca 2 turnos. Los demás aliados Nórdicos ganan Égida 1 turno.', false],
    ['Ojo por ojo', 'Quien la golpea queda con Marca 1 turno.']),
  h('amaterasu', 'Amaterasu', 'Mitología', 'Apoyo', 1000, 210, 40, 120, 1,
    [['Amanecer', 4, 'Cura el 12 % de la vida a todos los aliados y les quita los efectos negativos.', false],
      ['Luz cegadora', 4, '50 % de daño a todos los enemigos y les quita los efectos positivos.', false]],
    ['Diosa del sol', 'Líder: los aliados de Japón ganan un 8 % de probabilidad de crítico.', true]),
  h('tomoe', 'Tomoe Gozen', 'Historia', 'Atacante', 900, 280, 30, 122, 1,
    [['Naginata', 3, 'Dos golpes del 80 % a un enemigo.', true],
      ['Flecha a caballo', 4, '120 % de daño y Marca 2 turnos.', true]],
    ['Onna-musha', 'Cada crítico le da un 20 % de barra de turno.']),
  h('musashi', 'Miyamoto Musashi', 'Historia', 'Atacante', 950, 280, 35, 116, 0.55,
    ['Corte del vacío', 4, '170 % de daño a un enemigo, o 250 % si le queda menos de la mitad de la vida.', true],
    [['Dos cielos', 'Su ataque básico golpea dos veces.'],
      ['Los cinco anillos', 'Cada ataque básico adelanta un turno la recarga de Corte del vacío.']]),
  h('samurai', 'Samurái', 'Historia', 'Tanque', 1450, 190, 65, 100, 1,
    ['Bushido', 4, 'Provoca y gana Furia 2 turnos.', false],
    ['Honor', 'Mientras provoca, 50 % de probabilidad de devolver cada golpe con su básico.']),
  h('ninja', 'Ninja', 'Historia', 'Control', 850, 235, 25, 126, 0.9,
    ['Shuriken', 3, '120 % de daño, Veneno 2 turnos y gana Sigilo 2 turnos.', true],
    ['Ojo de asesino', 'Hace un 35 % más de daño a los enemigos con Marca.']),
  // España, de la Antigüedad a la Edad Moderna.
  h('viriato', 'Viriato', 'Historia', 'Atacante', 900, 290, 30, 124, 1,
    ['Emboscada', 3, '150 % de daño a un enemigo y gana Sigilo 2 turnos.', true],
    ['Guerrillero', 'Hace un 25 % más de daño a los enemigos a los que les queda más parte de la vida que a él.']),
  h('trajano', 'Trajano', 'Historia', 'Apoyo', 1050, 210, 42, 112, 1,
    ['Optimus Princeps', 4, 'Todos los aliados ganan Furia 2 turnos. Los del Imperio Romano recuperan además el 20 % de su protección.', false],
    ['Nacido en Hispania', 'Líder: los aliados de España y del Imperio Romano ganan un 15 % de vida.', true]),
  h('dama', 'Dama de Elche', 'Mitología', 'Sanadora', 1050, 185, 45, 110, 0.8,
    ['Ofrenda', 3, 'Cura el 30 % de la vida al aliado más herido. Si es de España, le quita además los efectos negativos.', false],
    ['Misterio íbero', 'Al empezar su turno, el aliado de España más herido recupera el 5 % de su vida.']),
  h('pelayo', 'Don Pelayo', 'Historia', 'Tanque', 1500, 200, 70, 100, 1,
    ['Covadonga', 4, 'Provoca 2 turnos y aturde 1 turno al enemigo más rápido.', false],
    ['Reconquista', 'Cada enemigo derrotado da un 10 % de barra de turno a los aliados de España.']),
  h('isabel', 'Isabel la Católica', 'Historia', 'Apoyo', 1000, 215, 40, 122, 1,
    [['Tanto monta', 4, 'El otro aliado con más ataque gana Furia 2 turnos y actúa enseguida.', false],
      ['Santa Hermandad', 5, 'Marca 2 turnos a todos los enemigos.', false]],
    ['Reina de Castilla', 'Líder: los aliados de España ganan un 10 % de ataque y 5 de velocidad.', true]),
  h('almogavar', 'Almogávar', 'Historia', 'Atacante', 900, 250, 30, 120, 1,
    ['Desperta ferro', 3, '150 % de daño a un enemigo y gana Furia 2 turnos.', true],
    ['Azcona', 'Su ataque básico pone Brecha 1 turno.']),
  h('capitan', 'El Gran Capitán', 'Historia', 'Atacante', 950, 285, 35, 116, 1,
    [['Ceriñola', 3, '170 % de daño a un enemigo. Si tiene Brecha o Marca, lo aturde 1 turno.', true],
      ['Las cuentas del Gran Capitán', 5, 'Los demás aliados adelantan un turno sus recargas, y los de España, dos.', false]],
    ['Coronelías', 'Hace un 8 % más de daño por cada otro aliado de España.']),
  h('quijote', 'Don Quijote', 'Mitología', 'Atacante', 1100, 260, 45, 105, 1,
    ['Contra los gigantes', 4, '200 % de daño a un enemigo, o 260 % si está provocando.', true],
    [['Loco o cuerdo', 'No se le puede aturdir.'],
      ['Sancho Panza', 'Una vez por batalla, al bajar de la mitad de la vida recupera el 25 %.']]),
  h('lezo', 'Blas de Lezo', 'Historia', 'Control', 950, 235, 38, 114, 0.9,
    ['Andanada', 4, '70 % de daño a todos los enemigos y les quita un 15 % de barra de turno.', false],
    ['Mediohombre', 'Recibe un 30 % menos de daño cuando le queda menos de la mitad de la vida.']),
  h('tercio', 'Tercio', 'Historia', 'Tanque', 1450, 200, 68, 98, 1,
    ['Cuadro de picas', 4, 'Provoca 2 turnos. Los demás aliados de la Edad Moderna ganan Égida 1 turno.', false],
    ['Pica en Flandes', 'Mientras provoca recibe un 20 % menos de daño.']),
  h('agustina', 'Agustina de Aragón', 'Historia', 'Atacante', 880, 290, 28, 118, 1,
    ['Cañonazo', 3, '150 % de daño a un enemigo. Si lo deja por debajo de la mitad de la vida, lo aturde 1 turno.', true],
    ['Sitio de Zaragoza', 'Cada vez que cae un aliado gana Furia 2 turnos.']),
  // La Horda de Oro: velocidad y barra de turno. Golpean antes y más veces que el rival.
  h('batu', 'Batu Kan', 'Historia', 'Apoyo', 1000, 215, 40, 124, 1,
    ['Marcha de invierno', 4, 'Todos los aliados ganan un 15 % de barra de turno, y los de la Horda de Oro, además Furia 2 turnos.', false],
    ['Kan de la Horda de Oro', 'Líder: los aliados de la Horda de Oro ganan 8 de velocidad y, tras su ataque básico, un 10 % de barra de turno.', true]),
  h('subotai', 'Subotai', 'Historia', 'Control', 950, 235, 35, 120, 0.9,
    ['Tenaza', 4, '60 % de daño a todos los enemigos. Los más lentos que él quedan además con Brecha 1 turno.', false],
    ['Perro de guerra', 'Los aliados de la Horda de Oro hacen un 15 % más de daño a los enemigos más lentos que ellos.']),
  h('khutulun', 'Khutulun', 'Historia', 'Tanque', 1450, 200, 65, 106, 1,
    ['Desafío', 4, 'Provoca y gana Égida 2 turnos, y un 30 % de barra de turno. Los demás aliados de la Horda de Oro ganan un 10 %.', false],
    ['Invicta', 'Quien la golpea pierde un 10 % de barra de turno.']),
  h('chamana', 'Chamana', 'Historia', 'Sanadora', 1050, 185, 45, 112, 0.8,
    ['Cielo Eterno', 3, 'Cura el 35 % de la vida al aliado más herido y le da un 20 % de barra de turno.', false],
    ['Tambor de guerra', 'Al empezar su turno, los demás aliados de la Horda de Oro ganan un 8 % de barra de turno.']),
  // Aztecas: sacrifican vida propia a cambio de poder y se rehacen con cada enemigo que cae.
  h('moctezuma', 'Moctezuma', 'Historia', 'Apoyo', 1000, 215, 40, 120, 1,
    ['Tributo de sangre', 4, 'Sacrifica el 10 % de su vida: los demás aliados ganan un 20 % de barra de turno, y los Aztecas, además Furia 2 turnos.', false],
    ['Huey tlatoani', 'Líder: los aliados Aztecas ganan un 10 % de ataque y recuperan el 8 % de su vida cada vez que cae un enemigo.', true]),
  h('cuauhtemoc', 'Cuauhtémoc', 'Historia', 'Atacante', 900, 300, 30, 120, 1,
    ['Águila que desciende', 3, '160 % de daño a un enemigo. Si lo derrota, recupera el 20 % de su vida.', true],
    ['Último tlatoani', 'Hace un 10 % más de daño por cada aliado caído.']),
  h('jaguar', 'Guerrero jaguar', 'Historia', 'Tanque', 1450, 205, 65, 102, 1,
    ['Rugido', 4, 'Provoca 2 turnos y pone Marca 2 turnos al enemigo con más ataque.', false],
    ['Cautivos para el templo', 'Cada vez que cae un enemigo, los aliados Aztecas ganan Égida 2 turnos.']),
  h('huitzilopochtli', 'Huitzilopochtli', 'Mitología', 'Atacante', 950, 290, 32, 116, 1,
    ['Serpiente de fuego', 3, 'Sacrifica el 10 % de su vida y hace un 190 % de daño a un enemigo.', true],
    [['Sol hambriento', 'Cada vez que cae un enemigo gana Furia 2 turnos.'],
      ['Matador de dioses', 'Hace un 25 % más de daño a las Deidades.']]),
  h('quetzalcoatl', 'Quetzalcóatl', 'Mitología', 'Apoyo', 1050, 205, 42, 118, 1,
    [['Sangre que da vida', 4, 'Sacrifica el 10 % de su vida: los demás aliados recuperan el 15 % de la suya.', false],
      ['Viento del este', 5, 'Todos los aliados ganan un 10 % de barra de turno, y las Deidades, además Égida 2 turnos.', false]],
    ['Estrella de la mañana', 'Las Deidades aliadas empiezan la batalla con un 15 % de barra de turno.']),
  h('tezcatlipoca', 'Tezcatlipoca', 'Mitología', 'Control', 950, 235, 35, 116, 0.9,
    ['Espejo humeante', 4, '120 % de daño a un enemigo y le roba los efectos positivos.', true],
    ['Rival eterno', 'Cada vez que otra Deidad, aliada o enemiga, usa una habilidad especial, gana un 10 % de barra de turno.']),
  // El rey de los dioses: reúne a las Deidades de cualquier panteón.
  h('zeus', 'Zeus', 'Mitología', 'Atacante', 950, 285, 35, 114, 1,
    [['Rayo', 3, '160 % de daño a un enemigo y Marca 2 turnos.', true],
      ['Cólera del Olimpo', 5, '60 % de daño a todos los enemigos, más un 10 % por cada otra Deidad aliada.', false]],
    ['Rey de los dioses', 'Líder: las Deidades aliadas ganan un 10 % de ataque y un 10 % de vida.', true]),
].map((x) => [x.id, x]));

// Aparte de la lista de héroes, para ver de un vistazo quién comparte etiqueta.
const ETIQUETAS: Record<Etiqueta, string> = {
  'Antigüedad': 'atenea aquiles hercules medusa isis cesar leonidas cleopatra hefesto mirmidon adriano legionario anubis ramses momia arquero viriato trajano dama zeus',
  'Grecia': 'atenea aquiles hercules medusa leonidas hefesto mirmidon zeus',
  'Imperio Romano': 'cesar adriano legionario trajano',
  'Egipto': 'isis cleopatra anubis ramses momia arquero',
  'Edad Media': 'gengis juana arturo cid templario jinete ragnar escudera pelayo isabel almogavar batu subotai khutulun chamana',
  'Nórdicos': 'odin thor loki valquiria ragnar escudera',
  'Japón': 'amaterasu tomoe musashi samurai ninja',
  'Edad Moderna': 'musashi capitan quijote lezo tercio agustina moctezuma cuauhtemoc',
  'España': 'cid viriato trajano dama pelayo isabel almogavar capitan quijote lezo tercio agustina',
  'Horda de Oro': 'gengis jinete batu subotai khutulun chamana',
  'Aztecas': 'moctezuma cuauhtemoc jaguar huitzilopochtli quetzalcoatl tezcatlipoca',
  'Deidad': 'atenea hefesto isis anubis odin thor loki amaterasu zeus huitzilopochtli quetzalcoatl tezcatlipoca',
};
for (const [etiqueta, ids] of Object.entries(ETIQUETAS)) for (const id of ids.split(' ')) HEROES[id].etiquetas.push(etiqueta as Etiqueta);

/** A quién mejora cada habilidad de líder. El aliado debe cumplir todas las condiciones, y en cada una vale cualquiera de sus opciones. */
const PIDE_LIDER: Record<string, (Bando | Etiqueta)[][]> = {
  atenea: [['Mitología']], cesar: [['Historia']], ramses: [['Egipto']], arturo: [['Edad Media']], odin: [['Nórdicos']],
  amaterasu: [['Japón']], isabel: [['España']], trajano: [['España', 'Imperio Romano']],
  batu: [['Horda de Oro']], moctezuma: [['Aztecas']], zeus: [['Deidad']],
};
/** Cuánto de la habilidad de líder recibe el héroe: toda, parte (cumple solo algunas condiciones) o ninguna. */
export function afinidad(lider: Heroe, h: Heroe): 'toda' | 'parte' | 'ninguna' {
  const pide = PIDE_LIDER[lider.id] ?? [];
  const cumple = pide.filter((opciones) => opciones.some((x) => x === h.bando || h.etiquetas.includes(x as Etiqueta))).length;
  return cumple === 0 ? 'ninguna' : cumple === pide.length ? 'toda' : 'parte';
}

export const NIVEL_MAX = 30;
/** Nivel de ahora que vale lo mismo que uno de los diez de antes: el 1 sigue siendo el 1 y el 10 es el 28. Los dos últimos pasan de ahí. */
export const nivelDeAntes = (n: number) => 3 * n - 2;
/** El nivel medido en los escalones de antes, que es en lo que están hechas las cuentas del combate. */
const escalon = (nivel: number) => (nivel + 2) / 3;
/** Cada tres niveles añaden un 8 % de vida y de ataque. */
export const factorNivel = (nivel: number) => 1 + 0.08 * (escalon(nivel) - 1);
/** Protección como parte de la vida máxima: nada hasta el nivel 4, y un 5 % más por nivel desde el 5. */
export const parteProteccion = (nivel: number) => 0.15 * Math.max(0, escalon(nivel) - 2);
// El ataque crece lo mismo que el aguante (vida más protección). Así las batallas entre niveles iguales
// duran lo mismo y los golpes que deciden un duelo lo siguen decidiendo en cualquier nivel.
export const factorAtaque = (nivel: number) => factorNivel(nivel) * (1 + parteProteccion(nivel));
