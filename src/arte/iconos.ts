// Iconos de los efectos de estado y de las habilidades, dibujados como SVG. Arte original del proyecto.
import type { Efecto } from '../reglas/combate.ts';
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
const EFECTO_POSITIVO: Record<Efecto, boolean> = {
  egida: true, provocacion: true, aturdimiento: false, veneno: false, brecha: false, furia: true, marca: false, sigilo: true,
};
const VERDE = '#2e9e5b', ROJO = '#d0453a';
const GLIFO_EFECTO: Record<Efecto, (fondo: string) => string> = {
  egida: () => `<path d="${ESCUDO}" fill="${BLANCO}"/>`,
  provocacion: () => `<circle cx="50" cy="50" r="25" fill="none" stroke="${BLANCO}" stroke-width="8"/><circle cx="50" cy="50" r="9" fill="${BLANCO}"/>`,
  aturdimiento: () => `<path d="M${estrella}Z" fill="${BLANCO}"/>`,
  veneno: () => `<path d="M50 18Q76 50 76 60A26 26 0 0 1 24 60Q24 50 50 18Z" fill="${BLANCO}"/>`,
  furia: () => `<path d="M50 14Q70 38 66 54Q76 50 74 40Q88 62 70 78Q60 88 50 88Q30 88 26 66Q22 50 38 38Q38 50 46 52Q40 34 50 14Z" fill="${BLANCO}"/>`,
  marca: () => `<circle cx="50" cy="50" r="20" fill="none" stroke="${BLANCO}" stroke-width="7"/>` + trazo('M50 16V38M50 62V84M16 50H38M62 50H84', BLANCO, 7),
  sigilo: (fondo) => `<path d="M14 50Q50 20 86 50Q50 80 14 50Z" fill="${BLANCO}"/>` + trazo('M26 78L74 22', fondo, 9),
  brecha: (fondo) => `<path d="${ESCUDO}" fill="${BLANCO}"/>${trazo('M54 20L43 44L57 54L47 82', fondo, 7)}`,
};

export function iconoEfecto(e: Efecto): string {
  const fondo = EFECTO_POSITIVO[e] ? VERDE : ROJO;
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
};
const marco = (glifo: string) => svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="#1f2750" stroke="${ORO}" stroke-width="4"/>${glifo}`);

/** Imagen del ataque básico de un héroe. */
export const iconoBasico = (id: string) => ilustracion(`${id}-basico`) ?? marco(GLIFO_ARMA[ARMA_DE[id] ?? 'espada']);

// Cada especial por su id (la primera lleva el del héroe), para las que aún no tienen ilustración.
const GLIFO_HABILIDAD: Record<string, string> = {
  atenea: `<path d="${ESCUDO}" fill="${BLANCO}"/><circle cx="50" cy="48" r="11" fill="${ORO}"/>`,
  atenea1: trazo('M18 84L66 36', ORO, 7) + `<path d="M58 28L88 12L72 42Z" fill="${BLANCO}"/><circle cx="34" cy="34" r="12" fill="none" stroke="#e0584a" stroke-width="5"/>`,
  isis1: `<ellipse cx="50" cy="26" rx="11" ry="14" fill="none" stroke="${ORO}" stroke-width="8"/>` + trazo('M50 40V88', ORO, 9) + trazo('M34 46Q28 66 36 80M66 46Q72 66 64 80', BLANCO, 8),
  cesar1: `<path d="M14 22H44L36 50L44 78H14Z" fill="${BLANCO}"/><path d="M86 22H56L64 50L56 78H86Z" fill="${BLANCO}"/>` + trazo('M50 12V88', ORO, 6),
  juana1: `<circle cx="50" cy="50" r="13" fill="${BLANCO}"/>` + rayos(50, ORO),
  hefesto1: `<path d="M20 62H80Q76 74 62 74V84H38V74Q24 74 20 62Z" fill="#9aa7b8"/>` + trazo('M40 50L66 22', ORO, 7) + `<path d="M58 8L84 28L74 40L48 20Z" fill="${BLANCO}"/>`,
  hercules: `<path d="M30 78L20 68L56 24Q68 12 80 22Q90 34 78 44Z" fill="#c9973f" stroke="${BLANCO}" stroke-width="4" stroke-linejoin="round"/>` +
    `<circle cx="66" cy="30" r="4" fill="${TINTA}"/><circle cx="56" cy="46" r="3.5" fill="${TINTA}"/>`,
  isis: `<ellipse cx="50" cy="31" rx="13" ry="17" fill="none" stroke="${ORO}" stroke-width="10"/>` + trazo('M50 50V88M27 60H73', ORO, 10),
  cesar: `<rect x="22" y="22" width="56" height="56" rx="11" fill="${BLANCO}"/>` +
    [[36, 36], [64, 36], [50, 50], [36, 64], [64, 64]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6" fill="${TINTA}"/>`).join(''),
  gengis: [28, 50, 72].map((y) => trazo(`M16 ${y}H64`, BLANCO, 6) + `<path d="M62 ${y - 10}L86 ${y}L62 ${y + 10}Z" fill="${BLANCO}"/>`).join(''),
  leonidas: `<circle cx="50" cy="50" r="35" fill="#c98a3a" stroke="${BLANCO}" stroke-width="6"/>` + trazo('M35 68L50 30L65 68', TINTA, 9),
  cleopatra: trazo('M26 80Q62 84 62 66Q62 52 44 50Q28 48 30 34Q32 18 56 20L68 24', '#7fd08a', 10) +
    `<circle cx="70" cy="25" r="8" fill="#7fd08a"/>` + trazo('M77 25L88 21M77 25L88 30', '#ff8a7a', 3),
  hefesto: `<path d="M22 52H78Q74 64 60 64V74H70V82H30V74H40V64Q26 64 22 52Z" fill="${BLANCO}"/>` +
    trazo('M44 42L62 20', ORO, 7) + `<path d="M56 10L78 26L70 36L48 20Z" fill="${ORO}"/>`,
  mirmidon: [30, 50, 70].map((x) => trazo(`M${x} 88V34`, ORO, 6) + `<path d="M${x - 9} 36L${x} 10L${x + 9} 36Z" fill="${BLANCO}"/>`).join(''),
  adriano: `<path d="M14 84V40H28V52H40V40H60V52H72V40H86V84Z" fill="${BLANCO}"/>` + trazo('M14 68H86M36 68V84M64 68V84M50 52V68', TINTA, 3),
  legionario: `<rect x="28" y="14" width="44" height="72" rx="8" fill="#b3312b" stroke="${BLANCO}" stroke-width="5"/>` +
    `<circle cx="50" cy="50" r="9" fill="${ORO}"/>` + trazo('M50 22V38M50 62V78', ORO, 4),
  anubis: trazo('M50 16V82M24 28H76M34 84H66', ORO, 7) + `<path d="M12 56H36L24 30ZM64 56H88L76 30Z" fill="${BLANCO}"/>`,
  arturo: `<path d="M45 10H55V58H45Z" fill="${BLANCO}"/>` + trazo('M32 60H68M50 62V76', ORO, 8) + `<path d="M24 76H76L84 92H16Z" fill="#9aa7b8"/>`,
  cid: trazo('M22 18L68 64M78 18L32 64', BLANCO, 8) + trazo('M58 74L78 54M42 74L22 54M70 66L80 76M30 66L20 76', ORO, 7),
  arquero: `<g transform="rotate(62 50 50)">${[26, 50, 74].map((y) => trazo(`M14 ${y}H64`, BLANCO, 5) + `<path d="M62 ${y - 9}L86 ${y}L62 ${y + 9}Z" fill="${ORO}"/>`).join('')}</g>`,
  templario: `<path d="${ESCUDO}" fill="${BLANCO}"/>` + trazo('M50 32V70M35 47H65', '#c8402f', 10),
  jinete: trazo('M30 12Q84 50 30 88', ORO, 7) + trazo('M30 12V88', BLANCO, 3) + trazo('M14 50H68', BLANCO, 5) + `<path d="M66 40L90 50L66 60Z" fill="${BLANCO}"/>`,
  odin: trazo('M12 40Q26 22 40 38Q54 22 68 40', BLANCO, 7) + trazo('M38 72Q50 56 62 70Q74 56 88 72', ORO, 7),
  odin1: `<path d="M12 28Q18 72 70 80L88 64Q42 60 32 20Z" fill="${ORO}"/>` + trazo('M70 80L88 64', BLANCO, 8),
  thor: `<rect x="22" y="14" width="56" height="32" rx="6" fill="${BLANCO}"/>` + trazo('M50 46V88', ORO, 10),
  thor1: `<path d="M20 44Q16 24 36 24Q44 10 60 18Q82 16 80 36Q90 44 80 52H26Q18 52 20 44Z" fill="${BLANCO}"/><path d="M52 50L38 72H50L44 92L66 64H54L60 50Z" fill="${ORO}"/>`,
  loki: `<path d="M50 8L61 56H39Z" fill="${BLANCO}"/>` + trazo('M32 58H68M50 62V86', '#7fd08a', 8),
  valquiria: `<path d="M14 74Q18 30 86 16Q72 32 78 40Q60 44 66 54Q48 56 52 66Q34 68 14 74Z" fill="${BLANCO}"/>`,
  ragnar: trazo('M32 88L60 18', ORO, 8) + `<path d="M56 18Q90 20 86 58Q72 44 48 46Z" fill="${BLANCO}"/>`,
  ragnar1: trazo('M18 78Q18 58 48 58Q80 58 80 42Q80 24 54 24', '#7fd08a', 10) + `<circle cx="50" cy="24" r="8" fill="#7fd08a"/>` + trazo('M42 24L30 19M42 24L30 29', '#ff8a7a', 3),
  escudera: `<circle cx="50" cy="50" r="35" fill="#2f5f8f" stroke="${BLANCO}" stroke-width="6"/>` + trazo('M50 18V82M18 50H82', BLANCO, 5) + `<circle cx="50" cy="50" r="10" fill="${ORO}"/>`,
  amaterasu: `<circle cx="50" cy="50" r="17" fill="${ORO}"/>` + rayos(50, ORO),
  amaterasu1: `<circle cx="50" cy="42" r="27" fill="${BLANCO}" stroke="${ORO}" stroke-width="8"/>` + trazo('M50 74V92', ORO, 9) + trazo('M38 46L50 30', '#9aa7b8', 5),
  tomoe: trazo('M18 88L64 32', ORO, 6) + `<path d="M58 36Q68 8 90 8Q86 32 70 46Z" fill="${BLANCO}"/>`,
  tomoe1: trazo('M16 84L68 32', BLANCO, 6) + `<path d="M58 22L86 14L78 42Z" fill="${ORO}"/>` + trazo('M16 84L13 68M16 84L32 87', ORO, 5),
  musashi: `<path d="M12 82Q52 60 90 12Q66 66 12 82Z" fill="${BLANCO}"/>`,
  samurai: trazo('M14 28Q50 14 86 28', '#e0584a', 9) + trazo('M24 44H76', '#e0584a', 7) + trazo('M32 30V88M68 30V88', '#e0584a', 9),
  ninja: `<path d="M50 8L60 40L92 50L60 60L50 92L40 60L8 50L40 40Z" fill="${BLANCO}"/><circle cx="50" cy="50" r="7" fill="${TINTA}"/>`,
  viriato: `<path d="M20 78Q16 40 50 22Q84 40 80 78Q64 60 50 60Q36 60 20 78Z" fill="#4f9a5d"/>` + `<path d="M50 30L58 62H42Z" fill="${BLANCO}"/>` + trazo('M38 64H62M50 66V82', ORO, 6),
  trajano: trazo('M50 90V34', ORO, 7) + `<path d="M14 40Q32 30 46 34L50 22L54 34Q68 30 86 40Q68 40 56 46H44Q32 40 14 40Z" fill="${BLANCO}"/>` + trazo('M36 56H64', ORO, 6),
  dama: `<path d="M24 46H76Q76 74 56 78V86H66V92H34V86H44V78Q24 74 24 46Z" fill="${BLANCO}"/>` + trazo('M40 36Q34 26 42 18M56 36Q50 26 58 18', ORO, 5),
  pelayo: `<path d="M6 86L34 30L48 56L62 18L94 86Z" fill="#9aa7b8"/>` + `<path d="M56 30H68V40H78V52H68V74H56V52H46V40H56Z" fill="${ORO}" stroke="${TINTA}" stroke-width="3"/>`,
  isabel: trazo('M20 78L44 30', ORO, 6) + trazo('M36 22L52 38', ORO, 5) + trazo('M80 78L56 30', BLANCO, 6) + trazo('M64 22L48 38', BLANCO, 5) + trazo('M30 62Q50 76 70 62', '#e0584a', 6),
  isabel1: `<path d="${ESCUDO}" fill="${BLANCO}"/>` + [36, 50, 64].map((x) => trazo(`M${x} 60V34`, '#2e9e5b', 4) + `<path d="M${x - 5} 38L${x} 26L${x + 5} 38Z" fill="#2e9e5b"/>`).join(''),
  almogavar: `<path d="M14 76Q30 56 44 70Q50 50 62 66Q70 44 86 62L80 84H20Z" fill="#ff8a4a"/>` + trazo('M24 26L76 60', BLANCO, 7) + `<path d="M14 18L34 22L24 36Z" fill="${BLANCO}"/>`,
  capitan: `<rect x="16" y="52" width="68" height="16" rx="6" fill="#9aa7b8"/><circle cx="30" cy="74" r="12" fill="${ORO}" stroke="${TINTA}" stroke-width="3"/>` + trazo('M84 52L92 40', BLANCO, 6) + `<path d="M88 30L96 22L92 36Z" fill="#ff8a4a"/>`,
  capitan1: `<path d="M26 12H74Q84 12 84 22V88H26Q16 88 16 78V22Q16 12 26 12Z" fill="${BLANCO}"/>` + trazo('M30 32H70M30 50H70M30 68H54', TINTA, 5) + `<circle cx="68" cy="70" r="9" fill="${ORO}"/>`,
  quijote: trazo('M50 90V46', '#9aa7b8', 9) + [0, 90, 180, 270].map((g) => `<path d="M50 46L58 12H74L56 46Z" fill="${BLANCO}" transform="rotate(${g} 50 46)"/>`).join('') + `<circle cx="50" cy="46" r="6" fill="${ORO}"/>`,
  lezo: [28, 50, 72].map((x) => `<circle cx="${x}" cy="${x === 50 ? 30 : 46}" r="11" fill="${BLANCO}"/>`).join('') + `<path d="M10 66H90L78 88H22Z" fill="#c98a3a"/>` + trazo('M10 66H90', ORO, 5),
  tercio: [22, 36, 50, 64, 78].map((x) => trazo(`M${x} 90V${x === 50 ? 22 : 30}`, ORO, 4) + `<path d="M${x - 5} ${x === 50 ? 24 : 32}L${x} ${x === 50 ? 8 : 16}L${x + 5} ${x === 50 ? 24 : 32}Z" fill="${BLANCO}"/>`).join(''),
  agustina: `<rect x="12" y="38" width="60" height="20" rx="8" fill="#9aa7b8" transform="rotate(-18 42 48)"/><circle cx="40" cy="74" r="15" fill="#c98a3a" stroke="${BLANCO}" stroke-width="4"/>` +
    `<path d="M74 22L92 12L86 30L96 36L80 38Z" fill="#ff8a4a"/>`,
  juana: trazo('M28 14V88', ORO, 7) + `<path d="M32 18H82L70 35L82 52H32Z" fill="${BLANCO}"/><circle cx="50" cy="35" r="7" fill="${ORO}"/>`,
};

/** Imagen de la habilidad especial de un héroe. */
export const iconoHabilidad = (id: string) => ilustracion(id) ?? marco(GLIFO_HABILIDAD[id]);

// Los talentos pasivos van en blanco sobre azul, para distinguirlos de las habilidades que se pulsan.
const AZUL = '#2f6fd0';
const blanco = (d: string) => `<path d="${d}" fill="${BLANCO}"/>`;
const GLIFO_PASIVA: Record<string, string> = {
  atenea: blanco('M24 32L29 12L44 27ZM76 32L71 12L56 27Z') + `<circle cx="50" cy="54" r="30" fill="${BLANCO}"/>` +
    `<circle cx="39" cy="48" r="9" fill="${AZUL}"/><circle cx="61" cy="48" r="9" fill="${AZUL}"/><path d="M45 62L50 73L55 62Z" fill="${AZUL}"/>`,
  aquiles: blanco('M58 10L26 56H47L40 90L76 42H55Z'),
  aquiles1: blanco('M40 10H58V58Q58 68 70 70L88 74V88H34V62Q40 40 40 10Z') + trazo('M14 40L40 62', AZUL, 6) + trazo('M8 34L30 52', BLANCO, 6),
  hercules: blanco('M50 84L20 52Q8 32 26 22Q42 16 50 34Q58 16 74 22Q92 32 80 52Z'),
  medusa: blanco('M24 20H48L36 72ZM52 20H76L64 72Z') + `<circle cx="64" cy="84" r="5" fill="${BLANCO}"/>`,
  isis: `<circle cx="50" cy="50" r="32" fill="none" stroke="${BLANCO}" stroke-width="8"/>` + trazo('M50 34V66M34 50H66', BLANCO, 10),
  cesar: blanco('M18 76L12 30L34 50L50 20L66 50L88 30L82 76Z'),
  gengis: trazo('M34 12Q78 50 34 88', BLANCO, 8) + trazo('M34 12V88', BLANCO, 4) + trazo('M20 50H72', BLANCO, 6) + blanco('M68 39L90 50L68 61Z'),
  leonidas: trazo('M72 84V46Q72 24 52 24Q32 24 32 46V56', BLANCO, 11) + blanco('M14 52L32 78L50 52Z'),
  cleopatra: blanco('M26 12H74V24L57 50L74 76V88H26V76L43 50L26 24Z'),
  hefesto: blanco('M28 14H72V36H57V88H43V36H28Z'),
  mirmidon: [24, 50, 76].map((x) => `<circle cx="${x}" cy="50" r="12" fill="${BLANCO}"/>`).join(''),
  adriano: blanco('M30 88V42H24V18H36V28H44V18H56V28H64V18H76V42H70V88Z'),
  adriano1: blanco('M10 84V44H22V54H34V44H46V54H58V44H70V54H82V44H90V84Z') + trazo('M10 68H90M30 68V84M50 54V68M70 68V84', AZUL, 3),
  legionario: `<path d="${ESCUDO}" fill="${BLANCO}"/>` + trazo('M50 36V64M36 50H64', AZUL, 8),
  anubis: blanco('M30 8L42 36H58L70 8L76 46L58 88H42L24 46Z') + `<circle cx="41" cy="50" r="5" fill="${AZUL}"/><circle cx="59" cy="50" r="5" fill="${AZUL}"/>`,
  anubis1: blanco('M22 14L38 70L50 40L62 70L78 14L70 84H30Z'),
  ramses: blanco('M50 14L90 84H10Z') + trazo('M34 46H66M24 64H76', AZUL, 4),
  arturo: blanco('M26 14H74Q74 46 56 52V72H70V86H30V72H44V52Q26 46 26 14Z'),
  cid: `<circle cx="50" cy="42" r="28" fill="${BLANCO}"/>` + blanco('M36 58H64V84H36Z') +
    `<circle cx="39" cy="42" r="8" fill="${AZUL}"/><circle cx="61" cy="42" r="8" fill="${AZUL}"/>` + trazo('M44 72V84M50 72V84M56 72V84', AZUL, 3),
  momia: blanco('M50 12Q78 50 78 62A28 28 0 0 1 22 62Q22 50 50 12Z') + trazo('M40 56L60 72M60 56L40 72', AZUL, 6),
  arquero: `<circle cx="50" cy="50" r="24" fill="none" stroke="${BLANCO}" stroke-width="8"/>` + trazo('M50 8V36M50 64V92M8 50H36M64 50H92', BLANCO, 8),
  templario: blanco('M38 12H62L55 45L88 38V62L55 55L62 88H38L45 55L12 62V38L45 45Z'),
  jinete: trazo('M30 84V44Q30 18 50 18Q70 18 70 44V84', BLANCO, 13),
  odin: trazo('M50 14L86 78H14Z', BLANCO, 8) + trazo('M50 42L64 66H36Z', BLANCO, 6),
  odin1: blanco('M8 50Q50 12 92 50Q50 88 8 50Z') + `<circle cx="50" cy="50" r="15" fill="${AZUL}"/>`,
  thor: `<circle cx="50" cy="50" r="36" fill="none" stroke="${BLANCO}" stroke-width="6"/>` + blanco('M56 20L32 54H48L42 80L68 44H52Z'),
  loki: blanco('M16 28Q50 44 84 28Q86 70 50 86Q14 70 16 28Z') + `<ellipse cx="36" cy="50" rx="9" ry="5" fill="${AZUL}"/><ellipse cx="64" cy="50" rx="9" ry="5" fill="${AZUL}"/>`,
  loki1: blanco('M50 8L61 56H39Z') + trazo('M32 58H68M50 62V86', BLANCO, 8),
  valquiria: blanco('M50 10L82 46H63V90H37V46H18Z'),
  ragnar: blanco('M8 58H92Q82 82 50 82Q18 82 8 58Z') + trazo('M50 58V14', BLANCO, 6) + blanco('M55 16H84L78 48H55Z'),
  escudera: trazo('M18 36H72M28 66H82', BLANCO, 8) + blanco('M66 20L92 36L66 52Z') + blanco('M34 50L8 66L34 82Z'),
  amaterasu: blanco('M16 68A34 34 0 0 1 84 68Z') + trazo('M8 80H92M50 10V22M20 24L28 34M80 24L72 34', BLANCO, 7),
  tomoe: blanco('M12 18L50 50L12 82V60L24 50L12 40Z') + blanco('M50 18L88 50L50 82V60L62 50L50 40Z'),
  musashi: trazo('M36 12V68M64 12V68', BLANCO, 8) + trazo('M25 68H47M53 68H75', BLANCO, 6) + trazo('M36 72V90M64 72V90', BLANCO, 7),
  musashi1: [[50, 24], [26, 44], [74, 44], [35, 74], [65, 74]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="13" fill="none" stroke="${BLANCO}" stroke-width="6"/>`).join(''),
  samurai: trazo('M74 32A30 30 0 1 0 80 58', BLANCO, 9) + blanco('M60 18L90 28L70 52Z'),
  ninja: blanco('M50 6L65 50L50 66L35 50Z') + trazo('M50 66V76', BLANCO, 6) + `<circle cx="50" cy="85" r="8" fill="none" stroke="${BLANCO}" stroke-width="5"/>`,
  viriato: blanco('M14 84L36 30L50 56L64 22L86 84Z') + trazo('M30 20L22 12M70 14L78 6', BLANCO, 6),
  trajano: blanco('M22 26H78V34H72V72H78V84H22V72H28V34H22Z') + trazo('M40 34V72M50 34V72M60 34V72', AZUL, 4),
  dama: `<circle cx="22" cy="50" r="16" fill="${BLANCO}"/><circle cx="78" cy="50" r="16" fill="${BLANCO}"/><circle cx="22" cy="50" r="6" fill="${AZUL}"/><circle cx="78" cy="50" r="6" fill="${AZUL}"/>` + blanco('M38 26Q50 14 62 26V74Q50 86 38 74Z'),
  pelayo: blanco('M42 10H58V34H82V50H58V90H42V50H18V34H42Z'),
  isabel: blanco('M18 76L12 30L34 50L50 20L66 50L88 30L82 76Z') + trazo('M22 88H78', BLANCO, 7),
  almogavar: trazo('M20 84L70 28', BLANCO, 7) + blanco('M62 16L88 12L84 38Z') + trazo('M22 40L42 60', BLANCO, 5),
  capitan: [[30, 34], [50, 34], [70, 34], [40, 62], [60, 62]].map(([x, y]) => `<rect x="${x - 8}" y="${y - 10}" width="16" height="20" rx="3" fill="${BLANCO}"/>`).join(''),
  quijote: blanco('M26 44Q26 18 50 18Q74 18 74 44Z') + blanco('M8 46Q50 34 92 46Q50 60 8 46Z') + trazo('M40 76Q50 68 60 76', BLANCO, 6),
  quijote1: `<ellipse cx="50" cy="58" rx="26" ry="28" fill="${BLANCO}"/><circle cx="50" cy="22" r="12" fill="${BLANCO}"/>`,
  lezo: blanco('M40 12H60V58H40Z') + trazo('M50 58V90M34 90H66', BLANCO, 8) + trazo('M28 30H72', BLANCO, 6),
  tercio: `<path d="${ESCUDO}" fill="${BLANCO}"/>` + trazo('M34 34L66 66M66 34L34 66', AZUL, 7),
  agustina: blanco('M50 10Q70 36 66 54Q76 50 74 40Q88 62 70 78Q60 88 50 88Q30 88 26 66Q22 50 38 38Q38 50 46 52Q40 34 50 10Z'),
  juana: `<circle cx="50" cy="50" r="15" fill="${BLANCO}"/>` + rayos(50, BLANCO),
};

export const iconoPasiva = (id: string) => ilustracion(`${id}-pasiva`) ??
  svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="${AZUL}" stroke="${BLANCO}" stroke-width="4"/>${GLIFO_PASIVA[id]}`);

// Piezas de equipamiento, en el orden de `PIEZAS` (reglas/progresion.ts): arma, casco, coraza, escudo, sandalias y amuleto.
const GLIFO_PIEZA = [
  GLIFO_ARMA.espada,
  blanco('M22 76V56Q22 26 50 26Q78 26 78 56V76H62V56H38V76Z') + trazo('M28 24Q50 4 72 24', ORO, 8),
  blanco('M30 18L42 25H58L70 18L82 34L70 44V84H30V44L18 34Z') + trazo('M40 54H60M40 68H60', ORO, 5),
  `<path d="${ESCUDO}" fill="${BLANCO}"/><circle cx="50" cy="48" r="9" fill="${ORO}"/>`,
  blanco('M16 68Q16 60 30 62L72 66Q86 68 86 78V82H16Z') + trazo('M30 62L46 36L58 64M46 36V22', ORO, 6),
  trazo('M24 12Q50 62 76 12', BLANCO, 5) + `<circle cx="50" cy="64" r="18" fill="${ORO}"/><circle cx="50" cy="64" r="7" fill="${TINTA}"/>`,
];

export const iconoPieza = (tipo: number) =>
  svg(`<circle cx="50" cy="50" r="46" fill="#1f2750" stroke="${ORO}" stroke-width="4"/>${GLIFO_PIEZA[tipo]}`);

// Chapita del papel, con el color que antes llevaba el aro del medallón: espada, escudo, estandarte, ojo y cruz.
const GLIFO_PAPEL: Record<Papel, string> = {
  Atacante: `<path d="M26 74L62 38M54 18H82V46L46 82L38 74L30 82L18 70L26 62L18 54Z" fill="${BLANCO}"/>`,
  Tanque: `<path d="${ESCUDO}" fill="${BLANCO}"/>`,
  Apoyo: `<path d="M28 20H78L64 37L78 54H28Z" fill="${BLANCO}"/>` + trazo('M28 18V84', BLANCO, 8),
  Control: `<circle cx="50" cy="50" r="27" fill="none" stroke="${BLANCO}" stroke-width="9"/><circle cx="50" cy="50" r="10" fill="${BLANCO}"/>`,
  Sanadora: `<path d="M40 20H60V40H80V60H60V80H40V60H20V40H40Z" fill="${BLANCO}"/>`,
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
