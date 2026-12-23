// Medallones de los héroes, dibujados como SVG. Arte original del proyecto.
import type { Heroe, Papel } from '../reglas/heroes.ts';

const COLOR_PAPEL: Record<Papel, string> = {
  Apoyo: '#4f8fe6', Atacante: '#e05a4f', Tanque: '#9aa7b8', Control: '#a070d8', Sanadora: '#58b98a',
};
const FONDO = { Mito: '#22315e', Historia: '#5a2733' };
const TINTA = '#15131f', ORO = '#e2b23c', ROJO = '#c8402f', BRONCE = '#c98a3a', NEGRO = '#1c1a26', LINO = '#f1ead8';

interface Busto { piel: string; ropa: string; atras?: string; delante?: string; ojos?: string; sinBoca?: true }

const p = (d: string, fill: string, extra = '') => `<path d="${d}" fill="${fill}" ${extra}/>`;
const peluca = (largo: number) =>
  p(`M32 44Q30 24 50 24Q70 24 68 44L69 ${largo}L59 ${largo}L59 56L41 56L41 ${largo}L31 ${largo}Z`, NEGRO);
const flequillo = (color: string) => p('M35 40Q50 30 65 40L65 34Q50 24 35 34Z', color);
const collar = (color: string) => p('M30 78Q50 92 70 78Q50 70 30 78Z', color);
const serpiente = (d: string) =>
  `<path d="${d}" fill="none" stroke="${TINTA}" stroke-width="7.5" stroke-linecap="round"/>` +
  `<path d="${d}" fill="none" stroke="#4f9a5d" stroke-width="4" stroke-linecap="round"/>`;
const laurel = [150, 175, 200, 225, 250, 290, 315, 340, 5, 30].map((g) => {
  const r = (g * Math.PI) / 180, x = 50 + 18.5 * Math.cos(r), y = 43 + 18.5 * Math.sin(r);
  return `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5" ry="2.4" fill="#4f9a4a" transform="rotate(${g + 90} ${x.toFixed(1)} ${y.toFixed(1)})"/>`;
}).join('');

const BUSTOS: Record<string, Busto> = {
  atenea: {
    piel: '#e8b98f', ropa: LINO,
    atras: p('M30 30Q50 0 70 30Q50 14 30 30Z', ROJO) + p('M33 46Q32 74 40 76L60 76Q68 74 67 46Z', '#5a3a22'),
    delante: p('M34 44Q34 22 50 22Q66 22 66 44Q58 37 50 37Q42 37 34 44Z', ORO) + p('M48 37L50 46L52 37Z', ORO),
  },
  aquiles: {
    piel: '#e2ab80', ropa: '#b9772e',
    atras: p('M43 26Q42 3 50 3Q58 3 57 26Z', ROJO),
    delante: p('M33 54L33 40Q33 22 50 22Q67 22 67 40L67 54L61 56L60 43Q50 39 40 43L39 56Z', BRONCE),
  },
  hercules: {
    piel: '#d99a6c', ropa: '#c9973f',
    atras: `<circle cx="33" cy="25" r="6" fill="#c9973f"/><circle cx="67" cy="25" r="6" fill="#c9973f"/>` +
      p('M28 50Q26 22 50 20Q74 22 72 50Q72 64 64 72L36 72Q28 64 28 50Z', '#c9973f'),
    delante: p('M36 52Q38 69 50 70Q62 69 64 52Q57 59 50 59Q43 59 36 52Z', '#5a3a22') +
      p('M41 30L44.5 38L48 30Z', LINO) + p('M52 30L55.5 38L59 30Z', LINO),
    sinBoca: true,
  },
  medusa: {
    piel: '#9cc79a', ropa: '#3d6b5a', ojos: '#f4d23c',
    atras: ['M37 38Q24 34 24 22Q24 16 18 16', 'M42 32Q34 22 38 12Q40 8 36 5', 'M50 30Q48 18 54 12Q57 9 54 5',
      'M58 32Q66 22 62 12Q61 8 66 6', 'M63 38Q76 34 76 22Q76 16 82 16', 'M35 48Q22 50 20 41', 'M65 48Q78 50 80 41']
      .map(serpiente).join(''),
  },
  isis: {
    piel: '#c98d5e', ropa: LINO,
    atras: p('M40 26Q35 10 42 5Q42 17 50 21Q58 17 58 5Q65 10 60 26Z', ORO) +
      `<circle cx="50" cy="13" r="6.5" fill="#d9482f"/>` + peluca(78),
    delante: flequillo(NEGRO) + collar('#2f7fb8'),
  },
  cesar: {
    piel: '#e3b089', ropa: LINO,
    delante: p('M35 44Q34 27 50 27Q66 27 65 44Q58 35 50 35Q42 35 35 44Z', '#6b5a48') + laurel +
      p('M50 72Q72 76 86 100L64 100Q60 84 42 75Z', '#b3312b'),
  },
  gengis: {
    piel: '#d9a273', ropa: '#2f5f8f',
    delante: `<circle cx="50" cy="15" r="3.5" fill="${ORO}"/>` + p('M34 40Q34 17 50 17Q66 17 66 40Z', '#a23a2a') +
      p('M29 36Q50 29 71 36L71 44Q50 37 29 44Z', '#5a3a22') +
      p('M43 55Q50 52 57 55L60 66M43 55L40 66', 'none') + p('M47 60L50 69L53 60Z', '#2a2018') +
      p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
    sinBoca: true,
  },
  leonidas: {
    piel: '#d99a6c', ropa: '#b3312b',
    atras: p('M38 26Q50 -4 62 26Q50 16 38 26Z', ROJO),
    delante: p('M43 62Q50 74 57 62Z', '#5a3a22') +
      p('M32 58L32 40Q32 22 50 22Q68 22 68 40L68 58L56 65L54.5 53L60 51L62 42L38 42L40 51L45.5 53L44 65Z', BRONCE),
    sinBoca: true,
  },
  cleopatra: {
    piel: '#c98d5e', ropa: LINO,
    atras: peluca(68),
    delante: flequillo(NEGRO) + p('M34 37Q50 28 66 37L66 41Q50 32 34 41Z', ORO) + p('M50 35Q45 28 50 23Q55 28 50 35Z', ORO) +
      p('M41 47L36 46M59 47L64 46', 'none', 'stroke-width="1.6"') + collar(ORO),
  },
  hefesto: {
    piel: '#d99a6c', ropa: '#6b4a32',
    atras: p('M77 30L82 30L82 74L77 74Z', '#5a3a22') + p('M68 16L91 16L91 32L68 32Z', '#9aa7b8'),
    delante: p('M36 52Q38 69 50 70Q62 69 64 52Q57 59 50 59Q43 59 36 52Z', '#3a2a22') +
      p('M34 41Q35 18 50 16Q65 18 66 41Q50 33 34 41Z', '#8a5a3a'),
    sinBoca: true,
  },
  mirmidon: {
    piel: '#e2ab80', ropa: '#3a3d4a',
    atras: p('M43 26Q42 3 50 3Q58 3 57 26Z', LINO),
    delante: p('M33 54L33 40Q33 22 50 22Q67 22 67 40L67 54L61 56L60 43Q50 39 40 43L39 56Z', '#4a4e5e'),
  },
  adriano: {
    piel: '#e3b089', ropa: '#6a3a8a',
    delante: p('M35 44Q34 27 50 27Q66 27 65 44Q58 35 50 35Q42 35 35 44Z', '#5a4636') +
      p('M36 52Q38 68 50 69Q62 68 64 52Q57 58 50 58Q43 58 36 52Z', '#5a4636') + laurel,
    sinBoca: true,
  },
  legionario: {
    piel: '#e3b089', ropa: '#b3312b',
    atras: p('M30 26Q50 4 70 26Q50 16 30 26Z', ROJO),
    delante: p('M33 42Q33 22 50 22Q67 22 67 42Z', '#aab4c4') + p('M30 39L70 39L70 44L30 44Z', BRONCE) +
      p('M33 44L39 44L40 62L34 56Z', '#aab4c4') + p('M67 44L61 44L60 62L66 56Z', '#aab4c4'),
  },
  juana: {
    piel: '#ecc4a0', ropa: '#aab4c4',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L67 61L33 61Z', '#7a4a2a'),
    delante: flequillo('#7a4a2a') + p('M38 70Q50 80 62 70L62 77Q50 87 38 77Z', '#8794a8') + p('M50 82L53 87L50 92L47 87Z', ORO),
  },
};

/** Busto del héroe, sin marco, en un lienzo de 100 × 100. */
function busto(h: Heroe): string {
  const b = BUSTOS[h.id];
  const ojo = (x: number) => (b.ojos ? `<circle cx="${x}" cy="47" r="3" fill="${b.ojos}"/>` : '') +
    `<circle cx="${x}" cy="47" r="${b.ojos ? 1 : 1.7}" fill="${TINTA}" stroke="none"/>`;
  return `<g stroke="${TINTA}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round">` +
    (b.atras ?? '') +
    p('M14 101Q16 74 50 72Q84 74 86 101Z', b.ropa) +
    `<rect x="44" y="58" width="12" height="16" fill="${b.piel}"/>` +
    `<ellipse cx="50" cy="47" rx="15" ry="18" fill="${b.piel}"/>` +
    ojo(44) + ojo(56) + (b.sinBoca ? '' : p('M46.5 57Q50 59 53.5 57', 'none', 'stroke-width="1.6"')) +
    (b.delante ?? '') + '</g>';
}

const svg = (dentro: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">${dentro}</svg>`;
const url = (s: string) => `data:image/svg+xml,${encodeURIComponent(s)}`;

export const medallonSvg = (h: Heroe) => svg(
  `<defs><clipPath id="c"><circle cx="50" cy="50" r="42"/></clipPath></defs>` +
  `<circle cx="50" cy="50" r="49" fill="${TINTA}"/><circle cx="50" cy="50" r="47" fill="${COLOR_PAPEL[h.papel]}"/>` +
  `<circle cx="50" cy="50" r="42" fill="${FONDO[h.bando]}" stroke="${TINTA}" stroke-width="2"/>` +
  `<g clip-path="url(#c)">${busto(h)}</g><circle cx="50" cy="50" r="42" fill="none" stroke="${TINTA}" stroke-width="2"/>`);

export const medallonUrl = (h: Heroe) => url(medallonSvg(h));
/** El busto con fondo transparente, para las tarjetas grandes. */
export const retratoUrl = (h: Heroe) => url(svg(busto(h)));
