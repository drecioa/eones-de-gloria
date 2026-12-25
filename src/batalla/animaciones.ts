// Qué animación lleva cada ataque. Solo datos, sin Phaser: EscenaBatalla.ts los dibuja.
// El reparto es el del documento «Animaciones de batalla: listado».

/** Cuerpo a cuerpo: el personaje se acerca y el arma deja su trazo. */
const CUERPO = ['tajo', 'estocada', 'contundente', 'zarpazo', 'carga', 'sableYPistola'] as const;
/** A distancia: el personaje no se mueve y algo viaja hasta el objetivo. */
const DISTANCIA = ['flecha', 'lanza', 'dardo', 'kunai', 'shuriken', 'martillo', 'polvora', 'canon', 'conjuro', 'rayo', 'cuervo', 'aguila', 'toro', 'roca', 'haz'] as const;
/** Área: una sola animación para todo el bando enemigo al usar la habilidad; sus golpes son solo el impacto. */
const AREA = ['lluvia', 'andanada', 'barrido', 'estampida'] as const;
export type Forma = (typeof CUERPO)[number] | (typeof DISTANCIA)[number] | (typeof AREA)[number];
export const esCuerpo = (f: Forma) => (CUERPO as readonly string[]).includes(f);
export const esArea = (f: Forma) => (AREA as readonly string[]).includes(f);

export interface Ataque {
  forma: Forma;
  color: number;
  /** El primer golpe lleva la animación y los demás son solo el impacto (el carro de Ramsés salpica al resto). */
  resto?: true;
}

// Ataque básico de cada personaje, agrupado por forma para ver de un vistazo quién comparte animación.
const BASICOS: Partial<Record<Forma, string>> = {
  tajo: 'juana adriano arturo cid templario ragnar escudera tomoe musashi samurai viriato trajano pelayo agustina batu cuauhtemoc tezcatlipoca artemisia suntzu guanyu mulan terracota gilgamesh vercingetorix druida chingshih barbanegra matasanos balduino godofredo molay ricardo guillermo bismarck constantino belisario varego nevski pedro grant napoleon carlomagno enrique nelson wellington mehmed jenizaro barbarroja almanzor drakkar',
  estocada: 'atenea aquiles cesar leonidas cleopatra mirmidon legionario loki capitan tercio ciro inmortal boudica cuchulainn grace teutonico teodora brigada dartagnan tariq naglfar',
  contundente: 'hercules hefesto anubis momia thor khutulun moctezuma jerjes rostam wukong enkidu hammurabi marduk hospitalario federico justiniano ivan ilia lincoln rosie luis tudor soliman abderraman',
  zarpazo: 'medusa jaguar morrigan',
  carga: 'quijote clewbay argo',
  sableYPistola: 'bonny',
  flecha: 'gengis ramses arquero jinete subotai ishtar dromon',
  lanza: 'odin valquiria trirreme juncorojo',
  dardo: 'almogavar huitzilopochtli',
  kunai: 'ninja',
  polvora: 'lezo drake baronrojo sherman eisenhower patton macarthur marine',
  // Los barcos de cañones; los demás van con los personajes de su misma forma.
  canon: 'galicia venganza goldenhind shtandart',
  haz: 'barcasolar',
  conjuro: 'isis amaterasu dama isabel chamana quetzalcoatl zeus anahita nuwa enheduanna merlin hildegarda ana catalina rasputin tubman richelieu nightingale derviche wallada averroes',
};
export const BASICO: Record<string, Forma> = {};
for (const [forma, ids] of Object.entries(BASICOS)) for (const id of ids.split(' ')) BASICO[id] = forma as Forma;

const BLANCO = 0xffffff;
// Color de los conjuros de cada personaje. El color tiñe la imagen: las blancas lo toman entero y las pintadas se quedan como son con el blanco.
const COLOR: Record<string, number> = {
  isis: 0x7fc8ff, amaterasu: 0xffd75e, dama: 0xf1ead8, isabel: 0xffd75e, chamana: 0xb9a0ff, quetzalcoatl: 0x5fd08a, zeus: 0xbfe4ff,
  anahita: 0x4fb4e6, nuwa: 0xb08050, enheduanna: 0xffb8e0, merlin: 0x6f8cff,
  hildegarda: 0x8fd08a, ana: 0xc79bf0, catalina: 0xffd75e, rasputin: 0x9a8cff,
  juncorojo: 0xff7a2a, naglfar: 0x7fe08a, barcasolar: 0xffd75e,
  tubman: 0xffd75e, richelieu: 0xc8402f, nightingale: 0xffe9a8, derviche: 0xf1ead8, wallada: 0xc79bf0, averroes: 0x7fc8ff,
};

type Datos = [Forma, number?, true?];
/** La piedra de Covadonga, que no hace daño: cae sobre el aturdido. */
export const ROCA: Ataque = { forma: 'roca', color: BLANCO };

/** Habilidades que hacen daño, por su nombre. La que no esté aquí se anima como el ataque básico de quien la usa. */
export const HABILIDAD: Record<string, Datos> = {
  'Lanza de Palas': ['lanza'], Cólera: ['tajo', 0xff5a4a], 'Mirada pétrea': ['haz', 0x9be27a], 'Divide et impera': ['estocada'],
  Horda: ['estampida'], Áspid: ['estocada', 0x9be27a], 'Martillo y yunque': ['contundente', 0xffb24a], 'Carga de lanzas': ['carga'],
  'Peso del corazón': ['conjuro', 0x8a6cd0], 'Carga de Qadesh': ['carga', BLANCO, true], Excalibur: ['tajo', 0xfff3b0], Tizona: ['tajo'],
  'Lluvia de flechas': ['lluvia'], 'Deus vult': ['tajo', 0xfff3b0], 'Flecha silbante': ['flecha'],
  'Hugin y Munin': ['cuervo'], Mjölnir: ['martillo'], Tormenta: ['barrido', 0x9fd0ff], Engaño: ['estocada', 0x7fe08a],
  Incursión: ['tajo'], 'Luz cegadora': ['barrido', 0xfff3b0], Naginata: ['tajo'], 'Flecha a caballo': ['flecha'],
  'Corte del vacío': ['tajo', 0xbfe4ff], Shuriken: ['shuriken'], Emboscada: ['tajo'], 'Desperta ferro': ['estocada', 0xffb24a],
  Ceriñola: ['polvora'], 'Contra los gigantes': ['carga'], Andanada: ['andanada'], Cañonazo: ['canon'], Tenaza: ['lluvia'],
  'Águila que desciende': ['aguila'], 'Serpiente de fuego': ['conjuro', 0xff7a2a], 'Espejo humeante': ['haz', 0x8a7fa8],
  Rayo: ['rayo', 0xfff07a], 'Cólera del Olimpo': ['barrido', 0xfff07a], 'Tierra y agua': ['conjuro', 0x6fb7c9], Espolón: ['carga'],
  'Maza de cabeza de toro': ['contundente'], 'Dragón Verde': ['tajo', 0x6fe08a], 'Por su padre': ['tajo'],
  'Ruyi Jingu Bang': ['haz', 0xffd75e], 'Toro del Cielo': ['toro'], 'Hechizo de Ishtar': ['haz', 0xff8ac8],
  'Los siete vientos': ['barrido', 0xd8f0ff], 'Carro de guerra': ['carga'], 'Gáe Bulg': ['lanza', 0xff8a7a],
  'Cuervo de la batalla': ['cuervo'], 'Mechas encendidas': ['tajo', 0xff7a2a], 'A degüello': ['tajo'], Brulotes: ['barrido', 0xff7a2a],
  'Asalto a Jerusalén': ['tajo'], 'La hoguera': ['conjuro', 0xff7a2a], 'Carga de Arsuf': ['carga'], 'Los cañones de agosto': ['andanada'],
  'Hierro y sangre': ['tajo', 0xff5a4a], 'Orden oblicuo': ['polvora', BLANCO, true], Picado: ['aguila'],
  'In hoc signo vinces': ['tajo', 0xfff3b0], Reconquista: ['carga'], 'Intriga palaciega': ['estocada', 0xc79bf0], 'Hacha danesa': ['tajo'],
  // Barcos.
  'Andanada de Cartagena': ['andanada'], 'Abordaje general': ['barrido', 0xff5a4a], 'Falsa bandera': ['lanza'], 'Espolón de bronce': ['carga', 0xffb24a],
  'Fuego a discreción': ['canon'], 'Golpe de mano': ['polvora'], 'Al abordaje': ['tajo'], 'Niebla de Hel': ['haz', 0x7fe08a], 'Fuego griego': ['barrido', 0xff7a2a],
  Opríchnina: ['estampida'], Poltava: ['canon'], 'Maza de cuarenta puds': ['contundente'],
  'Rendición incondicional': ['tajo'], 'Marcha hacia el mar': ['barrido', 0xff7a2a], 'Día D': ['andanada'], 'Tercer Ejército': ['canon'],
  'Salto de isla en isla': ['aguila'], Austerlitz: ['canon'], Joyeuse: ['tajo', 0xfff3b0], 'Razón de Estado': ['conjuro', 0xc8402f],
  'Uno para todos': ['estocada'], Azincourt: ['lluvia'], 'El toque de Nelson': ['canon'], 'Gran bombarda': ['canon'],
  'Descarga cerrada': ['polvora'], Preveza: ['andanada'], Aceifa: ['carga'], 'Versos bordados': ['conjuro', 0xc79bf0],
};

/** Animación del golpe de un héroe: la de la habilidad que está usando o, si no tiene una propia, la de su ataque básico. */
export function ataqueDe(id: string, habilidad?: string): Ataque {
  const [forma, color, resto] = (habilidad && HABILIDAD[habilidad]) || [BASICO[id] ?? 'tajo', COLOR[id]];
  return { forma, color: color ?? BLANCO, ...(resto && { resto }) };
}
