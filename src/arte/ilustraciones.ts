// Ilustraciones de las habilidades activas: el héroe en acción, con contorno luminoso, sobre un fondo de color con energía.
// Arte original del proyecto. Los héroes que aún no tienen ilustración usan los glifos de iconos.ts.
import { HEROES } from '../reglas/heroes.ts';
import { busto } from './medallon.ts';

const TINTA = '#15131f', ORO = '#e2b23c', ACERO = '#dfe6f0', LINO = '#d9cfb0';

/** Busto del héroe colocado en el lienzo: `x` e `y` son el centro de la cara. */
const figura = (id: string, x: number, y: number, escala: number) =>
  `<g transform="translate(${x} ${y}) scale(${escala}) translate(-50 -47)">${busto(HEROES[id])}</g>`;
const forma = (d: string, color: string, borde = 2) =>
  `<path d="${d}" fill="${color}" stroke="${TINTA}" stroke-width="${borde}" stroke-linejoin="round" stroke-linecap="round"/>`;
/** Línea gruesa con borde de tinta: brazos, astas, serpientes y vendas. */
const tira = (d: string, color: string, ancho: number) =>
  `<path d="${d}" fill="none" stroke="${TINTA}" stroke-width="${ancho + 3.5}" stroke-linecap="round" stroke-linejoin="round"/>` +
  `<path d="${d}" fill="none" stroke="${color}" stroke-width="${ancho}" stroke-linecap="round" stroke-linejoin="round"/>`;
const linea = (d: string, color: string, ancho: number, extra = '') =>
  `<path d="${d}" fill="none" stroke="${color}" stroke-width="${ancho}" stroke-linecap="round" ${extra}/>`;
/** Haces de luz que salen de un punto. */
const rayos = (x: number, y: number, n: number, color: string, opacidad = 0.16) =>
  Array.from({ length: n }, (_, i) => {
    const a = (i * 2 * Math.PI) / n + 0.3, b = a + (Math.PI / n) * 0.8;
    const punto = (g: number) => `${(x + 150 * Math.cos(g)).toFixed(0)} ${(y + 150 * Math.sin(g)).toFixed(0)}`;
    return `<path d="M${x} ${y}L${punto(a)}L${punto(b)}Z" fill="${color}" opacity="${opacidad}"/>`;
  }).join('');
/** Estelas de velocidad: `d` son varias líneas en un mismo trazado. */
const estelas = (d: string, color: string) => linea(d, color, 2.2, 'opacity="0.55"');

interface Lamina { claro: string; oscuro: string; brillo: string; foco: [number, number]; fondo: string; escena: string }

const lamina = ({ claro, oscuro, brillo, foco, fondo, escena }: Lamina) =>
  `data:image/svg+xml,${encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100"><defs>` +
    `<radialGradient id="f" cx="${foco[0]}%" cy="${foco[1]}%" r="62%"><stop offset="0" stop-color="${claro}"/><stop offset="1" stop-color="${oscuro}"/></radialGradient>` +
    `<clipPath id="c"><rect x="3" y="3" width="94" height="94" rx="16"/></clipPath>` +
    // El contorno luminoso: la silueta engordada y teñida, más un halo difuso.
    `<filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feMorphology in="SourceAlpha" operator="dilate" radius="1.3"/>` +
    `<feGaussianBlur stdDeviation="0.5" result="g"/><feFlood flood-color="${brillo}"/><feComposite in2="g" operator="in" result="borde"/>` +
    `<feGaussianBlur in="borde" stdDeviation="3.5" result="halo"/>` +
    `<feMerge><feMergeNode in="halo"/><feMergeNode in="borde"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>` +
    `<g clip-path="url(#c)"><rect width="100" height="100" fill="url(#f)"/>${fondo}<g filter="url(#b)">${escena}</g></g>` +
    `<rect x="3" y="3" width="94" height="94" rx="16" fill="none" stroke="${ORO}" stroke-width="4"/></svg>`)}`;

const espada = (giro: string) => `<g transform="${giro}">` +
  forma('M-3.5 0L-3.5 -46L0 -54L3.5 -46L3.5 0Z', ACERO) + linea('M0 -4V-48', '#8794a8', 1) +
  forma('M-10 0H10V4H-10Z', ORO) + forma('M-2.5 4H2.5V13H-2.5Z', '#7a4a2a') + `</g>`;
const mano = (x: number, y: number, color: string) => `<circle cx="${x}" cy="${y}" r="4.6" fill="${color}" stroke="${TINTA}" stroke-width="2"/>`;
const llama = (giro: string, color: string) =>
  `<path transform="${giro}" d="M0 -40Q20 -16 16 2Q26 -2 24 -12Q38 10 20 26Q10 36 0 36Q-20 36 -24 14Q-28 -2 -12 -14Q-12 -2 -4 0Q-10 -18 0 -40Z" fill="${color}"/>`;

const PIEL_AQUILES = '#e2ab80', PIEL_RAMSES = '#c98d5e', VERDE = '#4f9a5d';
// Cejas fruncidas y boca seria sobre la cara del busto, con el centro de la cara en el origen.
const CENO = linea('M-10.5 -6L-3 -3M10.5 -6L3 -3', TINTA, 2.1) + `<ellipse cx="0" cy="10.5" rx="5" ry="3" fill="${PIEL_AQUILES}"/>` + linea('M-3.5 11.5Q0 8.5 3.5 11.5', TINTA, 1.7);

const caballo = (color: string, crin: string) =>
  tira('M47 49Q36 44 32 53', crin, 3) +
  tira('M51 56L41 65L33 63', color, 3.6) + tira('M54 58L48 72L39 76', color, 3.6) +
  tira('M73 56L87 61L94 57', color, 3.6) + tira('M70 58L80 70L89 72', color, 3.6) +
  forma('M46 50Q48 40 62 42Q76 42 78 52Q76 62 62 62Q48 62 46 50Z', color) +
  forma('M68 46L80 24L90 30L80 56Z', color) +
  forma('M79 23L83 14L87 24L97 33L94 39L83 36Z', color) +
  linea('M70 44L80 24', crin, 3.4) + `<circle cx="87" cy="28" r="1.3" fill="${TINTA}"/>`;

const venda = (d: string) => tira(d, LINO, 4.5);

const LAMINAS: Record<string, Lamina> = {
  // Estocada: la espada cruza el cuadro por delante de Aquiles.
  'aquiles-basico': {
    claro: '#e08a30', oscuro: '#2a1008', brillo: '#fff2c0', foco: [70, 30],
    fondo: rayos(78, 22, 9, '#fff2c0') + estelas('M4 30H40M10 44H34M2 62H22M60 88H96M70 78H92', '#fff2c0'),
    escena: figura('aquiles', 36, 56, 0.95) + `<g transform="translate(36 56) scale(0.95)">${CENO}</g>` +
      tira('M64 88Q74 78 72 62', PIEL_AQUILES, 7) + espada('translate(73 58) rotate(32)') + mano(73, 60, PIEL_AQUILES) +
      linea('M60 16Q84 22 94 46', '#ffffff', 2.6, 'opacity="0.85"'),
  },
  // Cólera: Aquiles alza la espada envuelto en llamas.
  aquiles: {
    claro: '#e04a20', oscuro: '#240404', brillo: '#ffd75e', foco: [50, 60],
    fondo: llama('translate(50 52) scale(1.55)', '#ff8a4a') + llama('translate(50 62) scale(1.05)', '#ffd75e') +
      llama('translate(12 78) scale(0.6)', '#ffb04a') + llama('translate(90 80) scale(0.55)', '#ffb04a'),
    escena: espada('translate(80 46) rotate(-8) scale(0.8)') + tira('M72 92Q86 76 80 48', PIEL_AQUILES, 7) + mano(80, 48, PIEL_AQUILES) +
      figura('aquiles', 46, 56, 1.05) +
      `<circle cx="39.7" cy="56" r="2.6" fill="#fff2a0"/><circle cx="52.3" cy="56" r="2.6" fill="#fff2a0"/>` +
      `<g transform="translate(46 56) scale(1.05)">${CENO}</g>`,
  },
  // Mordisco: una de sus serpientes se lanza con la boca abierta.
  'medusa-basico': {
    claro: '#4fb04a', oscuro: '#06200f', brillo: '#d8ffc8', foco: [75, 55],
    fondo: rayos(84, 56, 8, '#d8ffc8', 0.13) + estelas('M6 90H30M40 94H70M4 12H20', '#d8ffc8'),
    escena: figura('medusa', 30, 44, 0.82) +
      tira('M40 22Q62 6 70 26Q76 44 60 56', VERDE, 8) +
      linea('M46 18Q62 10 67 27Q71 42 61 51', '#2f6b3d', 1.6, 'stroke-dasharray="1 5"') +
      forma('M52 50L78 46L94 54L74 60L90 74L70 80L52 70Q46 60 52 50Z', VERDE) +
      `<path d="M74 60L90 57L84 66Z" fill="#b3312b"/>` +
      forma('M84 53L86 61L89 54Z', '#ffffff', 1) + forma('M80 74L81 66L85 73Z', '#ffffff', 1) +
      `<circle cx="62" cy="54" r="3.2" fill="#f4d23c" stroke="${TINTA}" stroke-width="1.4"/><ellipse cx="62" cy="54" rx="0.9" ry="2.6" fill="${TINTA}"/>` +
      `<path d="M92 64Q96 72 92 74Q88 72 92 64ZM96 80Q99 86 96 88Q93 86 96 80Z" fill="#d8ffc8"/>`,
  },
  // Mirada pétrea: el rostro de cerca, con los ojos encendidos.
  medusa: {
    claro: '#b47af0', oscuro: '#1c0c3a', brillo: '#f0d8ff', foco: [50, 45],
    fondo: rayos(50, 50, 12, '#f0d8ff', 0.12),
    escena: figura('medusa', 50, 52, 2.1) +
      [37.4, 62.6].map((x) => `<circle cx="${x}" cy="52" r="10" fill="#fff6a0" opacity="0.45"/>` +
        `<circle cx="${x}" cy="52" r="6.4" fill="#f4d23c" stroke="${TINTA}" stroke-width="1.6"/><ellipse cx="${x}" cy="52" rx="1.7" ry="5.4" fill="${TINTA}"/>` +
        '').join('') +
      linea('M28 40L46 46M72 40L54 46', TINTA, 2.6) + `<ellipse cx="50" cy="73" rx="10" ry="5" fill="#9cc79a"/>` + linea('M43 75Q50 70 57 75', TINTA, 2.6) + linea('M0 52H24M76 52H100M4 40L24 47M96 40L76 47M4 64L24 57M96 64L76 57', '#fff6a0', 2, 'opacity="0.8"'),
  },
  // Disparo: Ramsés tensa el arco.
  'ramses-basico': {
    claro: '#e0a030', oscuro: '#3a1806', brillo: '#fff8d0', foco: [25, 50],
    fondo: `<circle cx="22" cy="62" r="30" fill="#fff8d0" opacity="0.3"/>` + rayos(22, 62, 10, '#fff8d0', 0.14),
    escena: figura('ramses', 64, 42, 0.88) +
      tira('M46 78Q32 76 27 64', PIEL_RAMSES, 6.5) +
      linea('M30 22L60 66L30 98', '#f1ead8', 1.2) +
      tira('M30 22Q10 62 30 98', '#7a4a2a', 3.6) + mano(26, 62, PIEL_RAMSES) +
      tira('M62 66H12', '#f1ead8', 1.6) + forma('M14 60L2 66L14 72Z', ACERO) +
      tira('M86 84Q76 80 64 68', PIEL_RAMSES, 6.5) + mano(62, 67, PIEL_RAMSES),
  },
  // Carga de Qadesh: el carro de guerra a galope tendido.
  ramses: {
    claro: '#e07030', oscuro: '#2a0a04', brillo: '#ffe9b0', foco: [70, 40],
    fondo: rayos(100, 40, 9, '#ffe9b0', 0.14) + estelas('M2 22H30M10 32H44M0 88H26M30 92H62M2 12H18', '#ffe9b0') +
      `<ellipse cx="34" cy="90" rx="30" ry="7" fill="#ffe9b0" opacity="0.35"/><ellipse cx="74" cy="84" rx="24" ry="5" fill="#ffe9b0" opacity="0.3"/>`,
    escena: `<g transform="translate(2 6) scale(0.9)"><g transform="translate(-6 -8)">${caballo('#8a5a3a', '#2e2620')}</g>` + caballo('#f1ead8', '#7a4a2a') +
      linea('M34 46L84 33M34 48L80 40', TINTA, 1.1) + tira('M36 64L52 57', '#7a4a2a', 2.4) +
      figura('ramses', 22, 30, 0.44) + tira('M28 44L35 47', PIEL_RAMSES, 3) +
      forma('M6 66V46Q6 41 12 43L32 54Q38 58 38 66Z', ORO) + linea('M10 50L32 62M10 58L24 66', '#2f7fb8', 2) +
      `<circle cx="22" cy="74" r="13" fill="none" stroke="${TINTA}" stroke-width="6.5"/><circle cx="22" cy="74" r="13" fill="none" stroke="#c98a3a" stroke-width="3.4"/>` +
      linea('M22 61V87M9 74H35M13 65L31 83M31 65L13 83', '#c98a3a', 1.8) + `<circle cx="22" cy="74" r="3.4" fill="${ORO}" stroke="${TINTA}" stroke-width="1.5"/></g>`,
  },
  // Zarpazo: la momia avanza con los brazos por delante.
  'momia-basico': {
    claro: '#5ad0a8', oscuro: '#082830', brillo: '#c8ffe0', foco: [30, 40],
    fondo: rayos(34, 46, 8, '#c8ffe0', 0.1) + estelas('M70 14H96M78 24H98M60 92H90', '#c8ffe0'),
    escena: figura('momia', 34, 44, 0.95) +
      [['M18 86Q40 70 70 40', 72, 36], ['M56 90Q70 78 86 62', 89, 58]].map(([d, x, y]) => {
        const hx = x as number, hy = y as number;
        return venda(d as string) +
          linea(`M${hx - 2} ${hy + 2}L${hx + 6} ${hy - 12}M${hx} ${hy + 2}L${hx + 12} ${hy - 6}M${hx + 1} ${hy + 4}L${hx + 13} ${hy + 3}`, TINTA, 5.4) +
          linea(`M${hx - 2} ${hy + 2}L${hx + 6} ${hy - 12}M${hx} ${hy + 2}L${hx + 12} ${hy - 6}M${hx + 1} ${hy + 4}L${hx + 13} ${hy + 3}`, LINO, 2.6);
      }).join('') +
      linea('M30 74L36 82M40 67L46 75M52 56L58 64M62 80L68 87M72 71L78 78', TINTA, 1.4),
  },
  // Vendas eternas: brazos cruzados dentro de un remolino de vendas.
  momia: {
    claro: '#7ae8a8', oscuro: '#0a2a2a', brillo: '#d8ffe8', foco: [50, 50],
    fondo: rayos(50, 50, 12, '#d8ffe8', 0.1) + `<circle cx="50" cy="52" r="40" fill="none" stroke="#d8ffe8" stroke-width="2" opacity="0.5"/>`,
    escena: venda('M8 30Q30 6 62 10Q90 14 94 40') + venda('M6 62Q2 40 14 24') +
      figura('momia', 50, 46, 0.92) +
      venda('M22 98L60 72') + venda('M78 98L40 72') +
      linea('M30 88L36 96M42 80L48 88M70 88L64 96M58 80L52 88', TINTA, 1.4) +
      venda('M96 54Q98 80 78 92Q50 104 20 90') + venda('M4 74Q8 86 18 92'),
  },
};

/** La ilustración de una habilidad: `id` del héroe para la especial e `id-basico` para el ataque básico. */
export const ilustracion = (clave: string): string | undefined => LAMINAS[clave] && lamina(LAMINAS[clave]);
