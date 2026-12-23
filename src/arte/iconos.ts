// Iconos de los efectos de estado y de las habilidades, dibujados como SVG. Arte original del proyecto.
import type { Efecto } from '../reglas/combate.ts';
import { ilustracion } from './ilustraciones.ts';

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
  egida: true, provocacion: true, aturdimiento: false, veneno: false, brecha: false,
};
const VERDE = '#2e9e5b', ROJO = '#d0453a';
const GLIFO_EFECTO: Record<Efecto, (fondo: string) => string> = {
  egida: () => `<path d="${ESCUDO}" fill="${BLANCO}"/>`,
  provocacion: () => `<circle cx="50" cy="50" r="25" fill="none" stroke="${BLANCO}" stroke-width="8"/><circle cx="50" cy="50" r="9" fill="${BLANCO}"/>`,
  aturdimiento: () => `<path d="M${estrella}Z" fill="${BLANCO}"/>`,
  veneno: () => `<path d="M50 18Q76 50 76 60A26 26 0 0 1 24 60Q24 50 50 18Z" fill="${BLANCO}"/>`,
  brecha: (fondo) => `<path d="${ESCUDO}" fill="${BLANCO}"/>${trazo('M54 20L43 44L57 54L47 82', fondo, 7)}`,
};

export function iconoEfecto(e: Efecto): string {
  const fondo = EFECTO_POSITIVO[e] ? VERDE : ROJO;
  return svg(`<circle cx="50" cy="50" r="45" fill="${fondo}" stroke="${TINTA}" stroke-width="7"/>${GLIFO_EFECTO[e](fondo)}`);
}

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
};
const marco = (glifo: string) => svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="#1f2750" stroke="${ORO}" stroke-width="4"/>${glifo}`);

/** Imagen del ataque básico de un héroe. */
export const iconoBasico = (id: string) => ilustracion(`${id}-basico`) ?? marco(GLIFO_ARMA[ARMA_DE[id] ?? 'espada']);

// La habilidad especial de cada héroe, por su id, para los que aún no tienen ilustración.
const GLIFO_HABILIDAD: Record<string, string> = {
  atenea: `<path d="${ESCUDO}" fill="${BLANCO}"/><circle cx="50" cy="48" r="11" fill="${ORO}"/>`,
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
  legionario: `<path d="${ESCUDO}" fill="${BLANCO}"/>` + trazo('M50 36V64M36 50H64', AZUL, 8),
  anubis: blanco('M30 8L42 36H58L70 8L76 46L58 88H42L24 46Z') + `<circle cx="41" cy="50" r="5" fill="${AZUL}"/><circle cx="59" cy="50" r="5" fill="${AZUL}"/>`,
  ramses: blanco('M50 14L90 84H10Z') + trazo('M34 46H66M24 64H76', AZUL, 4),
  arturo: blanco('M26 14H74Q74 46 56 52V72H70V86H30V72H44V52Q26 46 26 14Z'),
  cid: `<circle cx="50" cy="42" r="28" fill="${BLANCO}"/>` + blanco('M36 58H64V84H36Z') +
    `<circle cx="39" cy="42" r="8" fill="${AZUL}"/><circle cx="61" cy="42" r="8" fill="${AZUL}"/>` + trazo('M44 72V84M50 72V84M56 72V84', AZUL, 3),
  momia: blanco('M50 12Q78 50 78 62A28 28 0 0 1 22 62Q22 50 50 12Z') + trazo('M40 56L60 72M60 56L40 72', AZUL, 6),
  arquero: `<circle cx="50" cy="50" r="24" fill="none" stroke="${BLANCO}" stroke-width="8"/>` + trazo('M50 8V36M50 64V92M8 50H36M64 50H92', BLANCO, 8),
  templario: blanco('M38 12H62L55 45L88 38V62L55 55L62 88H38L45 55L12 62V38L45 45Z'),
  jinete: trazo('M30 84V44Q30 18 50 18Q70 18 70 44V84', BLANCO, 13),
  juana: `<circle cx="50" cy="50" r="15" fill="${BLANCO}"/>` + [0, 45, 90, 135, 180, 225, 270, 315].map((g) => {
    const r = (g * Math.PI) / 180, c = Math.cos(r), d = Math.sin(r);
    return trazo(`M${(50 + 24 * c).toFixed(1)} ${(50 + 24 * d).toFixed(1)}L${(50 + 36 * c).toFixed(1)} ${(50 + 36 * d).toFixed(1)}`, BLANCO, 7);
  }).join(''),
};

export const iconoPasiva = (id: string) =>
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
