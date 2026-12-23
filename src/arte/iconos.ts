// Iconos de los efectos de estado y de las habilidades, dibujados como SVG. Arte original del proyecto.
import type { Efecto } from '../reglas/combate.ts';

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

// Una imagen por habilidad: 'basico' y la especial de cada héroe, por su id.
const GLIFO_HABILIDAD: Record<string, string> = {
  basico: trazo('M76 20L40 60', BLANCO, 10) + trazo('M28 50L50 72', ORO, 8) + trazo('M36 64L22 78', ORO, 9),
  atenea: `<path d="${ESCUDO}" fill="${BLANCO}"/><circle cx="50" cy="48" r="11" fill="${ORO}"/>`,
  aquiles: `<path d="M50 12Q70 36 66 54Q76 50 74 40Q88 62 70 78Q60 88 50 88Q30 88 26 66Q22 50 38 38Q38 50 46 52Q40 34 50 12Z" fill="#ff8a4a"/>` +
    `<path d="M50 50Q62 64 56 76Q52 82 46 80Q38 74 44 64Q48 60 50 50Z" fill="#ffd75e"/>`,
  hercules: `<path d="M30 78L20 68L56 24Q68 12 80 22Q90 34 78 44Z" fill="#c9973f" stroke="${BLANCO}" stroke-width="4" stroke-linejoin="round"/>` +
    `<circle cx="66" cy="30" r="4" fill="${TINTA}"/><circle cx="56" cy="46" r="3.5" fill="${TINTA}"/>`,
  medusa: `<path d="M10 50Q50 14 90 50Q50 86 10 50Z" fill="${BLANCO}"/><circle cx="50" cy="50" r="17" fill="#4f9a5d"/><ellipse cx="50" cy="50" rx="4.5" ry="14" fill="${TINTA}"/>`,
  isis: `<ellipse cx="50" cy="31" rx="13" ry="17" fill="none" stroke="${ORO}" stroke-width="10"/>` + trazo('M50 50V88M27 60H73', ORO, 10),
  cesar: `<rect x="22" y="22" width="56" height="56" rx="11" fill="${BLANCO}"/>` +
    [[36, 36], [64, 36], [50, 50], [36, 64], [64, 64]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6" fill="${TINTA}"/>`).join(''),
  gengis: [28, 50, 72].map((y) => trazo(`M16 ${y}H64`, BLANCO, 6) + `<path d="M62 ${y - 10}L86 ${y}L62 ${y + 10}Z" fill="${BLANCO}"/>`).join(''),
  leonidas: `<circle cx="50" cy="50" r="35" fill="#c98a3a" stroke="${BLANCO}" stroke-width="6"/>` + trazo('M35 68L50 30L65 68', TINTA, 9),
  cleopatra: trazo('M26 80Q62 84 62 66Q62 52 44 50Q28 48 30 34Q32 18 56 20L68 24', '#7fd08a', 10) +
    `<circle cx="70" cy="25" r="8" fill="#7fd08a"/>` + trazo('M77 25L88 21M77 25L88 30', '#ff8a7a', 3),
  juana: trazo('M28 14V88', ORO, 7) + `<path d="M32 18H82L70 35L82 52H32Z" fill="${BLANCO}"/><circle cx="50" cy="35" r="7" fill="${ORO}"/>`,
};

export const iconoHabilidad = (id: string) =>
  svg(`<rect x="3" y="3" width="94" height="94" rx="16" fill="#1f2750" stroke="${ORO}" stroke-width="4"/>${GLIFO_HABILIDAD[id]}`);
