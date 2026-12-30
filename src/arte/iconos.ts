// Iconos de los efectos de estado y de las habilidades, dibujados como SVG. Arte original del proyecto.
import { NEGATIVOS, type Efecto } from '../reglas/combate.ts';
import type { Papel } from '../reglas/heroes.ts';
import { ilustracion } from './ilustraciones.ts';
import { COLOR_PAPEL } from './medallon.ts';

const TINTA = '#15131f', BLANCO = '#ffffff', ORO = '#e2b23c';
const svg = (dentro: string) =>
  `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 100 100">${dentro}</svg>`)}`;
const trazo = (d: string, color: string, ancho: number) =>
  `<path d="${d}" fill="none" stroke="${color}" stroke-width="${ancho}" stroke-linecap="round" stroke-linejoin="round"/>`;
const ESCUDO = 'M50 20L76 29V50Q76 70 50 82Q24 70 24 50V29Z';
const estrella = Array.from({ length: 10 }, (_, i) => {
  const r = i % 2 ? 14 : 32, a = (i * Math.PI) / 5 - Math.PI / 2;
  return `${(50 + r * Math.cos(a)).toFixed(1)} ${(52 + r * Math.sin(a)).toFixed(1)}`;
}).join('L');

/** Los efectos que ayudan a quien los lleva van en verde; los que le perjudican, en rojo. */
const VERDE = '#2e9e5b', ROJO = '#d0453a';
const GLIFO_EFECTO: Record<Efecto, (fondo: string) => string> = {
  egida: () => `<path d="${ESCUDO}" fill="${BLANCO}"/>`,
  provocacion: () => `<circle cx="50" cy="50" r="25" fill="none" stroke="${BLANCO}" stroke-width="8"/><circle cx="50" cy="50" r="9" fill="${BLANCO}"/>`,
  aturdimiento: () => `<path d="M${estrella}Z" fill="${BLANCO}"/>`,
  veneno: () => `<path d="M50 18Q76 50 76 60A26 26 0 0 1 24 60Q24 50 50 18Z" fill="${BLANCO}"/>`,
  furia: () => `<path d="M50 14Q70 38 66 54Q76 50 74 40Q88 62 70 78Q60 88 50 88Q30 88 26 66Q22 50 38 38Q38 50 46 52Q40 34 50 14Z" fill="${BLANCO}"/>`,
  marca: () => `<circle cx="50" cy="50" r="20" fill="none" stroke="${BLANCO}" stroke-width="7"/>` + trazo('M50 16V38M50 62V84M16 50H38M62 50H84', BLANCO, 7),
  sigilo: (fondo) => `<path d="M14 50Q50 20 86 50Q50 80 14 50Z" fill="${BLANCO}"/>` + trazo('M26 78L74 22', fondo, 9),
  frenesi: () => `<path d="M50 12C30 30 22 44 30 58C20 56 18 46 20 40C8 58 14 88 50 90C86 88 92 58 80 40C82 46 80 56 70 58C78 44 70 30 50 12Z" fill="${BLANCO}"/><circle cx="50" cy="66" r="11" fill="${ORO}"/>`,
  celeridad: () => trazo('M22 26L46 50L22 74M50 26L74 50L50 74', BLANCO, 11),
  lentitud: () => `<path d="M28 18H72V26Q72 38 56 50Q72 62 72 74V82H28V74Q28 62 44 50Q28 38 28 26Z" fill="${BLANCO}"/>`,
  regeneracion: () => `<path d="M40 20H60V40H80V60H60V80H40V60H20V40H40Z" fill="${BLANCO}"/>`,
  herida: (fondo) => `<path d="M40 20H60V40H80V60H60V80H40V60H20V40H40Z" fill="${BLANCO}"/>` + trazo('M22 78L78 22', fondo, 11),
  acierto: () => trazo('M22 78L66 34', BLANCO, 9) + `<path d="M56 24L82 18L76 44Z" fill="${BLANCO}"/>` + trazo('M20 62L38 80', BLANCO, 7),
  represalia: () => trazo('M30 74H58Q78 74 78 54Q78 36 58 36H30', BLANCO, 10) + `<path d="M38 16V56L16 36Z" fill="${BLANCO}"/>`,
  presagio: (fondo) => `<path d="M12 50Q50 14 88 50Q50 86 12 50Z" fill="${BLANCO}"/><circle cx="50" cy="50" r="15" fill="${fondo}"/><circle cx="50" cy="50" r="6" fill="${BLANCO}"/>`,
  bendicion: () => `<ellipse cx="50" cy="24" rx="22" ry="8" fill="none" stroke="${BLANCO}" stroke-width="6"/><path d="M50 40Q56 54 72 60Q56 66 50 84Q44 66 28 60Q44 54 50 40Z" fill="${BLANCO}"/>`,
  maldicion: (fondo) => `<path d="M50 16Q78 16 78 46Q78 58 68 64V80H32V64Q22 58 22 46Q22 16 50 16Z" fill="${BLANCO}"/><circle cx="39" cy="46" r="8" fill="${fondo}"/><circle cx="61" cy="46" r="8" fill="${fondo}"/>` + trazo('M44 72V80M56 72V80', fondo, 4),
  debilidad: () => `<path d="M38 16H62V50H80L50 84L20 50H38Z" fill="${BLANCO}"/>`,
  silencio: (fondo) => `<path d="M18 24H82V66H52L34 82V66H18Z" fill="${BLANCO}"/>` + trazo('M38 36L62 56M62 36L38 56', fondo, 7),
  miedo: (fondo) => `<path d="M24 84V44Q24 16 50 16Q76 16 76 44V84L63 74L50 84L37 74Z" fill="${BLANCO}"/><circle cx="40" cy="42" r="6" fill="${fondo}"/><circle cx="60" cy="42" r="6" fill="${fondo}"/><ellipse cx="50" cy="60" rx="6" ry="8" fill="${fondo}"/>`,
  quemadura: (fondo) => `<path d="M52 12Q80 40 76 62Q72 86 50 86Q26 86 24 62Q24 48 36 36Q38 48 44 48Q42 28 52 12Z" fill="${BLANCO}"/><path d="M50 54Q62 66 58 74Q54 80 48 78Q40 74 50 54Z" fill="${fondo}"/>`,
  condena: () => `<circle cx="50" cy="50" r="30" fill="none" stroke="${BLANCO}" stroke-width="8"/>` + trazo('M50 32V50L62 60', BLANCO, 8),
  sangrado: () => `<path d="M36 16Q54 40 54 50A18 18 0 0 1 18 50Q18 40 36 16ZM66 42Q82 62 82 70A16 16 0 0 1 50 70Q50 62 66 42Z" fill="${BLANCO}"/>`,
  brecha: (fondo) => `<path d="${ESCUDO}" fill="${BLANCO}"/>${trazo('M54 20L43 44L57 54L47 82', fondo, 7)}`,
};

export function iconoEfecto(e: Efecto): string {
  const fondo = NEGATIVOS.includes(e) ? ROJO : VERDE;
  return svg(`<circle cx="50" cy="50" r="45" fill="${fondo}" stroke="${TINTA}" stroke-width="7"/>${GLIFO_EFECTO[e](fondo)}`);
}

/** Ocho rayos alrededor del punto (50, `cy`), para soles y destellos. */
const rayos = (cy: number, color: string) => [0, 45, 90, 135, 180, 225, 270, 315].map((g) => {
  const r = (g * Math.PI) / 180, c = Math.cos(r), d = Math.sin(r);
  return trazo(`M${(50 + 24 * c).toFixed(1)} ${(cy + 24 * d).toFixed(1)}L${(50 + 36 * c).toFixed(1)} ${(cy + 36 * d).toFixed(1)}`, color, 7);
}).join('');

// El ataque básico lleva el arma de cada héroe, la misma que suena al golpear.
const asta = trazo('M22 82L66 30', ORO, 6);
const GLIFO_ARMA = {
  espada: trazo('M76 20L40 60', BLANCO, 10) + trazo('M28 50L50 72', ORO, 8) + trazo('M36 64L22 78', ORO, 9),
  lanza: asta + `<path d="M58 28L84 14L72 40Z" fill="${BLANCO}"/>`,
  maza: trazo('M22 82L54 44', ORO, 8) + `<circle cx="64" cy="34" r="19" fill="${BLANCO}"/>` +
    [[52, 30], [66, 22], [74, 36], [60, 44]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.5" fill="${TINTA}"/>`).join(''),
  martillo: asta + `<path d="M44 26L62 8L90 36L72 54Z" fill="${BLANCO}"/>`,
  arco: trazo('M30 12Q84 50 30 88', ORO, 7) + trazo('M30 12V88', BLANCO, 3) + trazo('M14 50H68', BLANCO, 5) + `<path d="M66 40L90 50L66 60Z" fill="${BLANCO}"/>`,
  colmillos: `<path d="M22 22H46L34 70ZM54 22H78L66 70Z" fill="${BLANCO}"/><path d="M66 76Q74 86 66 90Q58 86 66 76Z" fill="#7fd08a"/>`,
  magia: `<path d="M50 10L58 42L90 50L58 58L50 90L42 58L10 50L42 42Z" fill="${BLANCO}"/><circle cx="50" cy="50" r="8" fill="${ORO}"/>`,
  cetro: trazo('M50 88V30', ORO, 7) + trazo('M40 92L50 80L60 92', ORO, 6) + `<path d="M40 30L44 12L74 8L62 30Z" fill="${BLANCO}"/>`,
};
const ARMA_DE: Record<string, keyof typeof GLIFO_ARMA> = {
  atenea: 'lanza', leonidas: 'lanza', mirmidon: 'lanza', hercules: 'maza', hefesto: 'martillo',
  gengis: 'arco', arquero: 'arco', jinete: 'arco', cleopatra: 'colmillos', isis: 'magia', anubis: 'cetro',
  almogavar: 'lanza', quijote: 'lanza', tercio: 'lanza', dama: 'magia', isabel: 'cetro',
  ramses: 'arco', odin: 'lanza', valquiria: 'lanza', tomoe: 'lanza', thor: 'martillo', amaterasu: 'magia',
  subotai: 'arco', chamana: 'magia', moctezuma: 'cetro', cuauhtemoc: 'maza', jaguar: 'maza', huitzilopochtli: 'lanza', quetzalcoatl: 'magia', zeus: 'magia',
  ciro: 'lanza', jerjes: 'cetro', inmortal: 'lanza', rostam: 'maza', anahita: 'magia', guanyu: 'lanza', wukong: 'maza', nuwa: 'magia', terracota: 'lanza',
  enkidu: 'maza', hammurabi: 'cetro', enheduanna: 'magia', ishtar: 'arco', marduk: 'maza', boudica: 'lanza', cuchulainn: 'lanza', morrigan: 'magia', merlin: 'magia',
  hospitalario: 'maza', teutonico: 'lanza', federico: 'maza', hildegarda: 'magia', justiniano: 'cetro', ana: 'magia',
  ivan: 'cetro', catalina: 'cetro', rasputin: 'magia', ilia: 'maza',
  lincoln: 'martillo', tubman: 'magia', brigada: 'lanza', rosie: 'martillo', luis: 'cetro', richelieu: 'magia', tudor: 'cetro', nightingale: 'magia',
  soliman: 'cetro', derviche: 'magia', abderraman: 'cetro', tariq: 'lanza', wallada: 'magia', averroes: 'magia',
};
const marco = (glifo: string) => svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="#1f2750" stroke="${ORO}" stroke-width="4"/>${glifo}`);

/** Imagen del ataque básico de un héroe. */
export const iconoBasico = (id: string) => ilustracion(`${id}-basico`) ?? marco(GLIFO_ARMA[ARMA_DE[id] ?? 'espada']);

/** Imagen de las dos maniobras de una aeronave: lanzarse en picado y remontar. */
export const iconoManiobra = (pica: boolean) => marco(pica ? trazo('M22 20Q58 22 66 66', BLANCO, 10) + `<path d="M44 62L88 58L70 90Z" fill="${ORO}"/>` : trazo('M22 80Q58 78 66 34', BLANCO, 10) + `<path d="M44 38L88 42L70 10Z" fill="${ORO}"/>`);

/** Imagen de la habilidad especial de un héroe. */
export const iconoHabilidad = (id: string) => ilustracion(id) ?? marco(GLIFO_ARMA.espada);

// Sin ilustración, los talentos pasivos van en blanco sobre azul, para distinguirlos de las habilidades que se pulsan.
const AZUL = '#2f6fd0';
const blanco = (d: string) => `<path d="${d}" fill="${BLANCO}"/>`;

export const iconoPasiva = (id: string) => ilustracion(`${id}-pasiva`) ??
  svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="${AZUL}" stroke="${BLANCO}" stroke-width="4"/><path d="${ESCUDO}" fill="${BLANCO}"/>`);

// Piezas de equipamiento, en el orden de `PIEZAS` (reglas/progresion.ts). Cada una tiene su ilustración por grado (public/piezas/CREDITOS.md).
const TIPO_PIEZA = ['arma', 'casco', 'coraza', 'escudo', 'calzado', 'amuleto'];
export const iconoPieza = (tipo: number, grado: number) => `piezas/${TIPO_PIEZA[tipo]}-${grado}.webp`;

// Chapita del papel, con el color que antes llevaba el aro del medallón: espada, escudo, estandarte, ojo y cruz.
// La espada, el estandarte y la cruz son trazados de SVG Repo, en su tamaño original y colocados con `transform`.
const GLIFO_PAPEL: Record<Papel, string> = {
  Atacante: `<path transform="translate(21 21) scale(3.6)" d="M16 0H13L3.7 9.3L2.2 7.8L.8 9.2L3.1 11.5L1.6 13A1.5 1.5 0 1 0 3 14.4L4.5 12.9L6.8 15.2L8.2 13.8L6.7 12.3L16 3Z" fill="${BLANCO}"/>`,
  Tanque: `<path d="${ESCUDO}" fill="${BLANCO}"/>`,
  Apoyo: `<path transform="translate(15 15) scale(2.9)" d="M20 5l-4 5 4 5H6v6a1 1 0 0 1-2 0V3a1 1 0 0 1 2 0v2Z" fill="${BLANCO}"/>`,
  Control: `<circle cx="50" cy="50" r="27" fill="none" stroke="${BLANCO}" stroke-width="9"/><circle cx="50" cy="50" r="10" fill="${BLANCO}"/>`,
  Sanadora: `<path transform="translate(20 20) scale(1.875)" d="M29.1 10.4h-7.5v-7.5c0-1-.8-1.9-1.9-1.9h-7.5c-1 0-1.9.8-1.9 1.9v7.5h-7.5c-1 0-1.9.8-1.9 1.9v7.5c0 1 .8 1.9 1.9 1.9h7.5v7.5c0 1 .8 1.9 1.9 1.9h7.5c1 0 1.9-.8 1.9-1.9v-7.5h7.5c1 0 1.9-.8 1.9-1.9v-7.5c0-1-.8-1.9-1.9-1.9z" fill="${BLANCO}"/>`,
};
export const iconoPapel = (papel: Papel) =>
  svg(`<circle cx="50" cy="50" r="46" fill="${COLOR_PAPEL[papel]}" stroke="${TINTA}" stroke-width="6"/>${GLIFO_PAPEL[papel]}`);

/** Marca de líder de la selección de equipo. Encendida es verde claro; el aro dice cuánto de la habilidad del líder recibe el personaje. */
export type MarcaLider = 'lider' | 'sin' | 'toda' | 'parte' | 'ninguna';
export const TEXTO_MARCA: Record<MarcaLider, string> = {
  lider: 'Tiene habilidad de líder', sin: 'No tiene habilidad de líder',
  toda: 'Recibe la habilidad del líder', parte: 'Recibe parte de la habilidad del líder', ninguna: 'No recibe la habilidad del líder',
};
export function iconoLider(marca: MarcaLider) {
  const color = marca === 'sin' || marca === 'ninguna' ? '#5d7a66' : '#8dff9c', conAro = marca !== 'lider' && marca !== 'sin';
  const corona = `<g ${conAro ? 'transform="translate(50 50) scale(0.68) translate(-50 -50)"' : ''}><path d="M20 70L14 30L36 46L50 22L64 46L86 30L80 70Z" fill="${color}"/><path d="M20 76H80V86H20Z" fill="${color}"/></g>`;
  // Media circunferencia de radio 40 mide 125,7: dos tramos con dos huecos.
  const aro = conAro ? `<circle cx="50" cy="50" r="40" fill="none" stroke="${color}" stroke-width="8" ${marca === 'parte' ? 'stroke-dasharray="95.7 30" stroke-dashoffset="-15"' : ''}/>` : '';
  return svg(`<circle cx="50" cy="50" r="48" fill="#0b2415" stroke="${TINTA}" stroke-width="4"/>${aro}${corona}`);
}

/** Moneda de oro, para las recompensas. */
export const iconoOro = svg(`<circle cx="50" cy="50" r="44" fill="${ORO}" stroke="#8a6412" stroke-width="5"/><circle cx="50" cy="50" r="30" fill="none" stroke="#8a6412" stroke-width="4"/>` + trazo('M50 34V66M40 42H60M40 58H60', '#8a6412', 6));
export const iconoGema = svg(`<path d="M30 16H70L92 42L50 90L8 42Z" fill="#4fc3e8" stroke="#12465e" stroke-width="5" stroke-linejoin="round"/>` + trazo('M8 42H92M30 16L38 42L50 90L62 42L70 16', '#12465e', 4));
export const iconoExperiencia = svg(`<circle cx="50" cy="50" r="44" fill="#58b98a" stroke="#1d5c40" stroke-width="5"/><path d="M${estrella}Z" fill="${BLANCO}"/>`);
