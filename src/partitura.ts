// Qué suena con cada arma, habilidad, efecto y campo. Cómo suena está en sonido.ts, y de dónde sale cada grabación, en scripts/sonidos.py.
import tomas from './tomas.json' with { type: 'json' };
import type { Efecto } from './reglas/combate.ts';
import type { Campo } from './reglas/campana.ts';

export type Grabacion = keyof typeof tomas;
/** Las voces se guardan de hombre y de mujer: `voz` elige la de cada personaje. */
export type Voz = 'esfuerzo' | 'dolor' | 'muerte' | 'grito';
export type Sonido = Grabacion | Voz;

/** Cada arma suena dos veces: al salir el golpe y al dar en el rival. */
export const ARMAS = {
  espada: ['vuelo', 'corte'], daga: ['vuelo', 'estocada'], lanza: ['vuelo', 'estocada'], maza: ['vuelo-pesado', 'contundente'], palo: ['vuelo', 'contundente'], martillo: ['vuelo-pesado', 'martillo'], hacha: ['vuelo-pesado', 'hachazo'],
  sierra: ['vuelo', 'sierra'], mordisco: ['momia', 'mordisco'], zarpa: ['rugido', 'corte'], cuervo: ['cuervo', 'corte'], aguila: ['alas', 'corte'], serpiente: ['serpiente', 'mordisco'],
  arco: ['arco', 'flecha'], kunai: ['kunai', 'estocada'], remache: ['remache', 'martillo'],
  mosquete: ['mosquete', 'flecha'], pistola: ['pistola', 'flecha'], rafaga: ['rafaga', 'flecha'], canon: ['canon', 'explosion'],
  rayo: ['rayo', 'rayo'], fuego: ['viento', 'fuego'], agua: ['agua', 'agua'], viento: ['viento', 'viento'], luz: ['luz', 'magia'], oscuro: ['oscuro', 'oscuro'], magia: ['viento', 'magia'], piedra: ['viento', 'piedra'],
  papel: ['pergamino', 'magia'], verso: ['laud', 'magia'], himno: ['arpa', 'luz'], canto: ['coro', 'luz'], tambor: ['marco', 'oscuro'],
  // Barcos.
  espolon: ['remos', 'madera'], jabalinas: ['flechas', 'flecha'], garfios: ['cadenas', 'madera'], cohetes: ['fuego', 'explosion'],
} satisfies Record<string, [Grabacion, Grabacion]>;
export type Arma = keyof typeof ARMAS;
/** Armas con filo o punta: contra una armadura suenan a acero. Los golpes romos suenan a escudo. */
export const FILOS = new Set<Arma>(['espada', 'daga', 'lanza', 'hacha', 'zarpa', 'kunai', 'arco']);

const QUIEN_LLEVA: Partial<Record<Arma, string>> = {
  espada: 'aquiles cesar juana adriano legionario arturo cid templario musashi samurai viriato trajano pelayo capitan agustina batu artemisia suntzu mulan vercingetorix chingshih barbanegra bonny grace balduino godofredo molay guillermo ' +
    'bismarck constantino belisario nevski pedro grant napoleon carlomagno dartagnan enrique nelson wellington mehmed jenizaro barbarroja almanzor clewbay',
  daga: 'cleopatra loki teodora ana',
  lanza: 'atenea leonidas mirmidon odin valquiria tomoe almogavar quijote tercio ciro inmortal guanyu terracota boudica cuchulainn teutonico brigada tariq',
  maza: 'sleipnir hercules anubis thor khutulun enkidu rostam marduk hospitalario ilia',
  palo: 'nube jerjes hammurabi wukong federico justiniano ivan luis soliman abderraman tudor',
  martillo: 'hefesto', hacha: 'cuauhtemoc ragnar escudera druida gilgamesh ricardo varego lincoln drakkar', sierra: 'matasanos', mordisco: 'momia', zarpa: 'jaguar', cuervo: 'morrigan', serpiente: 'medusa',
  arco: 'gengis ramses arquero jinete subotai ishtar dromon simurgh', kunai: 'ninja planeador', remache: 'rosie',
  mosquete: 'marine globo', pistola: 'lezo drake sherman eisenhower patton macarthur', rafaga: 'baronrojo triplano b17 gondola', canon: 'galicia venganza goldenhind shtandart bombas',
  rayo: 'zeus carro', fuego: 'huitzilopochtli zepelin zmey cabeza1 cabeza2 cabeza3', agua: 'anahita', viento: 'quetzalcoatl', luz: 'amaterasu nightingale barcasolar dama isabel', oscuro: 'tezcatlipoca rasputin', piedra: 'nuwa', magia: 'isis merlin moctezuma',
  papel: 'catalina richelieu averroes', verso: 'wallada derviche', himno: 'enheduanna', canto: 'hildegarda tubman', tambor: 'chamana',
  espolon: 'argo', jabalinas: 'trirreme', garfios: 'naglfar', cohetes: 'juncorojo',
};
/** Arma del ataque básico, por el id del personaje o del barco. Quien no esté suena por su papel. */
export const ARMA_DE: Record<string, Arma> = {};
for (const [arma, ids] of Object.entries(QUIEN_LLEVA)) for (const id of ids.split(' ')) ARMA_DE[id] = arma as Arma;

/** Personajes con voz de mujer. */
export const MUJERES = new Set(('atenea medusa isis cleopatra juana valquiria escudera amaterasu tomoe dama isabel agustina khutulun chamana artemisia mulan nuwa enheduanna ishtar boudica morrigan druida chingshih bonny grace ' +
  'hildegarda teodora ana catalina anahita tubman rosie tudor nightingale wallada').split(' '));
/** Quien no tiene voz de persona usa siempre la suya. */
export const VOZ_DE: Record<string, Grabacion> = { momia: 'momia', jaguar: 'rugido' };

/** Lo que se oye al usar cada habilidad, por su nombre, y el arma con la que da, si no es la del ataque básico. La que no esté aquí suena con el grito del personaje. */
export const HABILIDADES: Record<string, { suena: Sonido[]; arma?: Arma }> = {
  // Grecia y Roma.
  'Lanza de Palas': { suena: ['shofar'] }, Égida: { suena: ['escudo', 'arpa'] }, Cólera: { suena: ['grito'] }, 'Duodécimo trabajo': { suena: ['lobo', 'cadenas'] }, 'Mirada pétrea': { suena: ['serpiente'], arma: 'piedra' },
  'Muro de escudos': { suena: ['escudo', 'tropa'] }, 'Carga de lanzas': { suena: ['tropa'] }, 'Forja divina': { suena: ['martillo', 'fuego'] }, 'Martillo y yunque': { suena: ['esfuerzo'], arma: 'martillo' },
  'Águila de Zeus': { suena: ['aguila'], arma: 'aguila' }, 'Cólera del Olimpo': { suena: ['trueno'], arma: 'rayo' }, Espolón: { suena: ['desenvainar', 'remos'], arma: 'espolon' },
  'Alea iacta est': { suena: ['dados'] }, 'Divide et impera': { suena: ['trompetas'] }, 'Muro de Adriano': { suena: ['piedra'] }, Testudo: { suena: ['escudo', 'marcha'] }, 'Optimus Princeps': { suena: ['trompetas', 'tropa'] },
  // Egipto, Mesopotamia y Persia.
  'Alas protectoras': { suena: ['alas', 'sistro'] }, 'Nudo de Isis': { suena: ['sistro', 'duduk'] }, Áspid: { suena: ['serpiente'], arma: 'serpiente' }, 'Peso del corazón': { suena: ['corazon', 'sistro'], arma: 'oscuro' },
  'Carga de Qadesh': { suena: ['galope', 'relincho'], arma: 'maza' }, 'Vendas eternas': { suena: ['momia'] }, 'Lluvia de flechas': { suena: ['flechas'], arma: 'arco' },
  'Toro del Cielo': { suena: ['toro'] }, 'Hombre salvaje': { suena: ['rugido'] }, 'Código de Hammurabi': { suena: ['piedra', 'marco'] }, 'Himno a Inanna': { suena: ['arpa', 'coro'] }, 'Hechizo de Ishtar': { suena: ['arpa', 'susurro'] }, 'Los siete vientos': { suena: ['viento'] },
  'Cilindro de Ciro': { suena: ['davul', 'tropa'] }, 'Tierra y agua': { suena: ['agua', 'piedra'] }, 'Los Diez Mil': { suena: ['davul', 'marcha'] }, 'Maza de cabeza de toro': { suena: ['toro'] }, 'Aguas puras': { suena: ['agua'] }, 'Fuente de la vida': { suena: ['agua', 'duduk'] },
  // Nórdicos y celtas.
  'Hugin y Munin': { suena: ['cuervo', 'alas'], arma: 'cuervo' }, 'Llamada del Valhalla': { suena: ['cuerno'] }, Mjölnir: { suena: ['trueno'], arma: 'martillo' }, Tormenta: { suena: ['trueno'], arma: 'rayo' }, Engaño: { suena: ['risa'] },
  'Elegida de Odín': { suena: ['alas', 'coro'] }, Incursión: { suena: ['cuerno', 'grito'] }, 'Foso de serpientes': { suena: ['serpiente'] }, Skjaldborg: { suena: ['escudo', 'cuerno'] }, 'Hacha danesa': { suena: ['grito'] },
  'Carro de guerra': { suena: ['galope', 'relincho'] }, Alesia: { suena: ['cuerno', 'tropa'] }, 'Gáe Bulg': { suena: ['oscuro', 'grito'] }, 'Cuervo de la batalla': { suena: ['cuervo'], arma: 'cuervo' }, Muérdago: { suena: ['arpa'] }, Encantamiento: { suena: ['magia', 'arpa'] },
  // Asia.
  Amanecer: { suena: ['gong', 'luz'] }, 'Luz cegadora': { suena: ['luz'], arma: 'luz' }, Naginata: { suena: ['tambor', 'esfuerzo'] }, 'Flecha a caballo': { suena: ['galope'], arma: 'arco' }, 'Corte del vacío': { suena: ['desenvainar'] },
  Bushido: { suena: ['tambor', 'desenvainar'] }, Shuriken: { suena: ['humo'], arma: 'kunai' },
  'Conoce a tu enemigo': { suena: ['pergamino', 'citara'] }, 'Dragón Verde': { suena: ['rugido', 'gong'] }, 'Por su padre': { suena: ['desenvainar', 'citara'] }, 'Ruyi Jingu Bang': { suena: ['gong'] }, 'Piedras de cinco colores': { suena: ['piedra', 'citara'] },
  'Guardia del emperador': { suena: ['gong', 'marcha'] }, 'Ley de la flota': { suena: ['gong'] },
  Horda: { suena: ['galope', 'tropa'] }, 'Flecha silbante': { suena: ['silbido'] }, 'Marcha de invierno': { suena: ['viento', 'galope'] }, Tenaza: { suena: ['galope'], arma: 'arco' }, Desafío: { suena: ['marco', 'grito'] }, 'Cielo Eterno': { suena: ['garganta', 'marco'] },
  // Aztecas.
  'Tributo de sangre': { suena: ['silbato-muerte', 'sangre'] }, 'Águila que desciende': { suena: ['aguila', 'marco'] }, Rugido: { suena: ['rugido'] }, 'Serpiente de fuego': { suena: ['serpiente', 'marco'], arma: 'fuego' }, 'Sangre que da vida': { suena: ['sangre', 'marco'] },
  'Viento del este': { suena: ['viento'] }, 'Espejo humeante': { suena: ['silbato-muerte', 'humo'], arma: 'oscuro' },
  // Edad Media: cruzados, bizantinos y rusos.
  'Voces del cielo': { suena: ['coro'] }, Estandarte: { suena: ['campana', 'grito'] }, Excalibur: { suena: ['desenvainar', 'coro'] }, 'Deus vult': { suena: ['campana', 'grito'] }, Montgisard: { suena: ['campana', 'coro'] },
  'Asalto a Jerusalén': { suena: ['piedra', 'tropa'] }, 'La hoguera': { suena: ['fuego'] }, 'Carga de Arsuf': { suena: ['galope', 'trompetas'] }, 'Hospital de San Juan': { suena: ['campana'] }, 'Cuña de hierro': { suena: ['galope', 'relincho'] },
  Physica: { suena: ['coro'] }, Azincourt: { suena: ['flechas'], arma: 'arco' }, Joyeuse: { suena: ['desenvainar', 'campana'] },
  'In hoc signo vinces': { suena: ['coro', 'trompetas'] }, Reconquista: { suena: ['galope', 'relincho'] }, 'Santa Sofía': { suena: ['campana', 'coro'] }, 'Intriga palaciega': { suena: ['susurro'] }, 'La Alexiada': { suena: ['pergamino', 'arpa'] },
  Opríchnina: { suena: ['lobo', 'galope'] }, 'Batalla sobre el hielo': { suena: ['hielo'] }, Poltava: { suena: ['redoble'], arma: 'canon' }, 'Déspota ilustrada': { suena: ['pergamino', 'trompetas'] }, 'Imposición de manos': { suena: ['susurro', 'coro'] },
  'Maza de cuarenta puds': { suena: ['grito'] },
  // España y Al-Ándalus.
  Tizona: { suena: ['desenvainar', 'esfuerzo'] }, Emboscada: { suena: ['silbido', 'grito'] }, Ofrenda: { suena: ['arpa', 'luz'] }, Covadonga: { suena: ['campana', 'tropa'] }, 'Tanto monta': { suena: ['trompetas', 'luz'] }, 'Santa Hermandad': { suena: ['campana', 'marcha'] },
  'Desperta ferro': { suena: ['acero', 'grito'] }, Ceriñola: { suena: ['redoble'], arma: 'mosquete' }, 'Las cuentas del Gran Capitán': { suena: ['monedas', 'pergamino'] }, 'Contra los gigantes': { suena: ['galope', 'relincho'] }, Andanada: { suena: ['desenvainar', 'redoble'], arma: 'canon' },
  'Cuadro de picas': { suena: ['redoble', 'marcha'] }, Cañonazo: { suena: ['fuego'], arma: 'canon' },
  'Medina Azahara': { suena: ['laud', 'agua'] }, Aceifa: { suena: ['galope', 'tropa'] }, 'Quemar las naves': { suena: ['fuego', 'madera'] }, 'Versos bordados': { suena: ['laud', 'susurro'] }, 'El Comentador': { suena: ['pergamino', 'laud'] },
  // Edad Moderna.
  'Mechas encendidas': { suena: ['fuego', 'risa'] }, 'A degüello': { suena: ['pistola', 'grito'] }, Brulotes: { suena: ['fuego', 'crujido'], arma: 'canon' }, 'Reina pirata': { suena: ['gaita'] }, 'Ron y sierra': { suena: ['sierra', 'dolor'] },
  'Orden oblicuo': { suena: ['redoble', 'marcha'], arma: 'mosquete' }, Versalles: { suena: ['trompetas', 'arpa'] }, 'Razón de Estado': { suena: ['pergamino', 'susurro'] }, 'Uno para todos': { suena: ['desenvainar'] }, 'Arenga de Tilbury': { suena: ['trompetas', 'tropa'] },
  Kanun: { suena: ['davul', 'laud'] }, 'Gran bombarda': { suena: ['davul'], arma: 'canon' }, 'Descarga cerrada': { suena: ['davul'], arma: 'mosquete' }, Preveza: { suena: ['contramaestre'], arma: 'canon' }, Sema: { suena: ['duduk', 'marco'] },
  // Edad Contemporánea.
  Austerlitz: { suena: ['redoble'], arma: 'canon' }, 'El toque de Nelson': { suena: ['contramaestre'], arma: 'canon' }, Waterloo: { suena: ['gaita', 'redoble'] }, 'La dama de la lámpara': { suena: ['luz'] },
  'Los cañones de agosto': { suena: ['silbato'], arma: 'canon' }, 'Hierro y sangre': { suena: ['pergamino', 'redoble'] }, Picado: { suena: [], arma: 'rafaga' }, // el triplano ya se oye: sonarAvion
  'Discurso de Gettysburg': { suena: ['corneta', 'tropa'] }, 'Rendición incondicional': { suena: ['corneta', 'redoble'] }, 'Marcha hacia el mar': { suena: ['fuego', 'marcha'], arma: 'canon' }, 'Ferrocarril Subterráneo': { suena: ['cadenas', 'coro'] }, 'Sombreros negros': { suena: ['redoble', 'tropa'] },
  'Día D': { suena: ['pergamino'], arma: 'rafaga' }, 'Tercer Ejército': { suena: ['tanque'], arma: 'canon' }, 'Salto de isla en isla': { suena: ['corneta'], arma: 'canon' }, 'Iwo Jima': { suena: ['corneta', 'grito'] }, '¡Podemos hacerlo!': { suena: ['esfuerzo'] },
  // Barcos.
  'Cerrar la bocana': { suena: ['cadenas', 'redoble'] }, 'Andanada de Cartagena': { suena: ['corneta'], arma: 'canon' }, 'Código de la flota': { suena: ['gong'] }, 'Abordaje general': { suena: ['gong', 'tropa'] }, 'Falsa bandera': { suena: ['humo', 'crujido'] },
  'Espolón de bronce': { suena: ['shofar', 'remos'], arma: 'espolon' }, 'Fuego a discreción': { suena: ['contramaestre'], arma: 'canon' }, 'Golpe de mano': { suena: ['contramaestre'], arma: 'mosquete' }, 'Muro de remos': { suena: ['remos', 'gaita'] }, 'Al abordaje': { suena: ['cuerno', 'tropa'] },
  'Niebla de Hel': { suena: ['lobo', 'crujido'], arma: 'oscuro' }, 'Remeros de leyenda': { suena: ['remos', 'arpa'] }, 'Fuego griego': { suena: ['fuego'], arma: 'fuego' }, Zafarrancho: { suena: ['contramaestre', 'redoble'] },
  // Aeronaves.
  'Giro Immelmann': { suena: ['avion'] }, 'Galope de Sleipnir': { suena: ['galope', 'relincho'] }, 'Soltar lastre': { suena: ['corneta', 'viento'] }, 'Bastón de los mares': { suena: ['gong'] }, 'Truenos del carro': { suena: ['trueno'] },
  'Pluma del Simurgh': { suena: ['alas', 'aguila'] }, Bombardeo: { suena: ['silbato'], arma: 'canon' }, 'Viento de la sierra': { suena: ['viento', 'laud'] }, 'Cortina de fuego': { suena: ['silbato'] }, 'Aliento de fuego': { suena: ['rugido'], arma: 'fuego' },
};

/** Lo que se oye al ganar cada efecto, y a qué ritmo: por debajo de 1, más grave. */
export const EFECTOS_DE: Record<Efecto, [Sonido, number?]> = {
  provocacion: ['grito'], egida: ['burbuja'], furia: ['tambor'], sigilo: ['humo'], celeridad: ['vuelo-pesado', 1.3], regeneracion: ['luz'], acierto: ['desenvainar', 1.2], represalia: ['acero', 0.9], presagio: ['susurro', 1.1], bendicion: ['luz', 0.8], frenesi: ['tambor', 1.2],
  aturdimiento: ['mareo'], veneno: ['veneno'], brecha: ['acero', 0.7], marca: ['silbido'], lentitud: ['lentitud'], debilidad: ['perjuicio'], silencio: ['perjuicio', 0.8], herida: ['sangre'], maldicion: ['oscuro'], miedo: ['susurro', 0.8], quemadura: ['fuego'], condena: ['campana', 0.65], sangrado: ['sangre'],
};
/** Daño que no viene de un golpe. */
export const MALES = { veneno: 'veneno', quemadura: 'fuego', sangrado: 'sangre', condena: 'oscuro', rayo: 'rayo' } satisfies Record<string, Grabacion>;

/** Música de los menús y de cada campo: suena la primera y siguen las demás, en bucle. */
export const MUSICA: Record<'menu' | Campo, string[]> = {
  menu: ['menu-1', 'menu-2'], templo: ['epica-2', 'epica-1', 'epica-3'], castillo: ['norte', 'epica-1'], nieve: ['norte', 'epica-3'], desierto: ['desierto', 'epica-2'], estepa: ['estepa', 'epica-3'],
  selva: ['selva', 'estepa'], jardin: ['oriente-2', 'oriente-1'], frente: ['frente-1', 'frente-2'], mar: ['mar', 'epica-1'], cielo: ['epica-3', 'epica-2'],
};
