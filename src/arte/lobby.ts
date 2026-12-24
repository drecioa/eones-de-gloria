// Salas del lobby. Cada temática es solo un fondo: los accesos son los mismos en todas.
// Mientras no llega la pintura de una sala (public/lobby/<id>.webp) se usa su escena dibujada en SVG.
// Las dos comparten composición: mesa con el mapa de la campaña abajo en el centro y armero de la colección a la izquierda.

type Tema = { id: string; nombre: string; pared: [string, string]; suelo: [string, string]; luz: string; decorado: string };

const MADERA = '#6b4526', MADERA_OSCURA = '#3d2614', DORADO = '#e2b23c';

export const TEMAS: Tema[] = [
  {
    id: 'taberna', nombre: 'Taberna española del siglo XVI', pared: ['#6a5034', '#3a2a1c'], suelo: ['#3a2c20', '#120d09'], luz: '#ffb84d',
    decorado: `
      <path d="M710 440V250a70 70 0 0 1 140 0V440Z" fill="#131c3a" stroke="${MADERA_OSCURA}" stroke-width="12"/>
      <circle cx="812" cy="250" r="22" fill="#f1ead8"/><path d="M780 180V440M710 320H850" stroke="${MADERA_OSCURA}" stroke-width="8"/>
      ${[0, 1, 2, 3, 4].map((i) => `<rect x="${i * 300 + 20}" y="0" width="40" height="440" fill="${MADERA_OSCURA}"/>`).join('')}
      <rect width="1280" height="46" fill="#24160b"/><rect y="46" width="1280" height="12" fill="#00000050"/>
      <rect x="370" y="215" width="240" height="12" fill="${MADERA_OSCURA}"/>
      ${[400, 460, 520, 580].map((x, i) => `<path d="M${x - 14} 215q-8 -30 6 -42v-${14 + (i % 2) * 10}h16v${14 + (i % 2) * 10}q14 12 6 42Z" fill="${['#7a3444', '#2f5a3c', '#a8763a'][i % 3]}"/>`).join('')}
      ${[[1090, 330], [1190, 330], [1140, 215]].map(([x, y]) => `<g transform="translate(${x} ${y})"><rect x="-52" y="0" width="104" height="112" rx="26" fill="${MADERA}"/>
        <path d="M-52 26H52M-52 86H52" stroke="#2a2a30" stroke-width="9"/><ellipse cy="56" rx="9" ry="9" fill="${MADERA_OSCURA}"/></g>`).join('')}`,
  },
  {
    id: 'romano', nombre: 'Acuartelamiento romano', pared: ['#7a2020', '#2c0c0c'], suelo: ['#5a452c', '#1a120a'], luz: '#ff9a3d',
    decorado: `
      ${Array.from({ length: 17 }, (_, i) => `<path d="M${i * 80} 0q16 220 0 440" stroke="#00000045" stroke-width="10" fill="none"/>`).join('')}
      <path d="M0 0H1280V60L640 150L0 60Z" fill="#4a1010"/><path d="M0 60L640 150L1280 60" stroke="${DORADO}" stroke-width="5" fill="none"/>
      <rect x="632" y="120" width="16" height="320" fill="${MADERA_OSCURA}"/>
      <g transform="translate(960 150)"><rect x="-6" y="0" width="12" height="290" fill="${MADERA}"/><rect x="-60" y="44" width="120" height="10" fill="${DORADO}"/>
        <rect x="-52" y="54" width="104" height="110" fill="#a3201e" stroke="${DORADO}" stroke-width="6"/><circle cy="108" r="24" fill="none" stroke="${DORADO}" stroke-width="6"/>
        <path d="M-58 0q30 -40 58 -6q28 -34 58 6q-34 -8 -44 22h-28q-10 -30 -44 -22Z" fill="${DORADO}"/></g>
      <g transform="translate(1110 170)"><rect x="-6" y="0" width="12" height="270" fill="${MADERA}"/>
        ${[30, 84, 138].map((y) => `<circle cy="${y}" r="24" fill="${DORADO}" stroke="#8a6a1c" stroke-width="5"/>`).join('')}<path d="M0 -44L16 0H-16Z" fill="#cfd4dc"/></g>
      <g transform="translate(780 330)"><path d="M-40 0L-24 110M40 0L24 110M0 0V110" stroke="#2a2a30" stroke-width="7"/><path d="M-50 0H50L34 30H-34Z" fill="#2a2a30"/>
        <path d="M-28 0q-6 -46 28 -78q-4 34 28 78Z" fill="#ff9a3d"/><path d="M-12 0q0 -26 14 -44q2 20 12 44Z" fill="#ffe08a"/></g>`,
  },
  {
    id: 'mongol', nombre: 'Campamento mongol', pared: ['#4a2e18', '#2a1a0e'], suelo: ['#5c2a1c', '#170b08'], luz: '#ffc56b',
    decorado: `
      <defs><pattern id="celosia" width="56" height="56" patternUnits="userSpaceOnUse"><path d="M0 0L56 56M56 0L0 56" stroke="#a8763a" stroke-width="6"/></pattern></defs>
      <rect y="200" width="1280" height="240" fill="url(#celosia)" opacity="0.75"/>
      <rect width="1280" height="200" fill="#e8dcc0"/>
      ${Array.from({ length: 21 }, (_, i) => `<path d="M640 -60L${i * 64} 200" stroke="#c0522a" stroke-width="9"/>`).join('')}
      <circle cx="640" cy="0" r="80" fill="#9fc4e8" stroke="#c0522a" stroke-width="12"/>
      <rect y="190" width="1280" height="26" fill="#c0522a"/><path d="M0 203H1280" stroke="${DORADO}" stroke-width="5" stroke-dasharray="22 14"/>
      <g transform="translate(990 150)"><rect x="-6" y="0" width="12" height="290" fill="${MADERA_OSCURA}"/><path d="M0 -50L10 -6H-10ZM-30 -30q0 26 30 28q30 -2 30 -28" stroke="${DORADO}" stroke-width="7" fill="${DORADO}" fill-opacity="0"/>
        <circle cy="6" r="20" fill="${DORADO}"/>${[-18, -9, 0, 9, 18].map((x) => `<path d="M${x} 20q${x} 70 ${x * 1.6} 130" stroke="#15100c" stroke-width="9" fill="none" stroke-linecap="round"/>`).join('')}</g>
      <g transform="translate(1130 330)"><rect x="-80" y="0" width="160" height="110" rx="8" fill="#d0662a" stroke="${MADERA_OSCURA}" stroke-width="6"/>
        <path d="M-80 30H80" stroke="${MADERA_OSCURA}" stroke-width="6"/><path d="M-50 70l20 -20l20 20l-20 20ZM10 70l20 -20l20 20l-20 20Z" fill="#2c47c4" stroke="${DORADO}" stroke-width="4"/></g>
      <path d="M140 470H1140L1280 720H0Z" fill="#8a1f24" stroke="${DORADO}" stroke-width="8"/><path d="M200 500H1080L1190 700H90Z" fill="none" stroke="#2c47c4" stroke-width="8"/>`,
  },
];

/** Peón del mapa: los azules son los tuyos y los rojos, el enemigo. */
const peon = (x: number, y: number, color: string) => `<path d="M${x - 11} ${y}q11 -34 0 -40a12 12 0 1 1 22 0q-11 6 0 40Z" fill="${color}" stroke="#0008" stroke-width="2"/>`;

function escena(t: Tema) {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">
    <defs>
      <linearGradient id="pared" x2="0" y2="1"><stop stop-color="${t.pared[0]}"/><stop offset="1" stop-color="${t.pared[1]}"/></linearGradient>
      <linearGradient id="suelo" x2="0" y2="1"><stop stop-color="${t.suelo[0]}"/><stop offset="1" stop-color="${t.suelo[1]}"/></linearGradient>
      <radialGradient id="luz"><stop stop-color="${t.luz}" stop-opacity="0.55"/><stop offset="1" stop-color="${t.luz}" stop-opacity="0"/></radialGradient>
      <radialGradient id="borde" r="0.75"><stop offset="0.55" stop-opacity="0"/><stop offset="1" stop-opacity="0.8"/></radialGradient>
    </defs>
    <rect width="1280" height="440" fill="url(#pared)"/><rect y="440" width="1280" height="280" fill="url(#suelo)"/>
    ${t.decorado}
    <rect y="440" width="1280" height="14" fill="#00000060"/>
    <g><path d="M120 250V520M310 250V520" stroke="${MADERA_OSCURA}" stroke-width="16"/><path d="M100 268H330M100 470H330" stroke="${MADERA}" stroke-width="14"/>
      <path d="M150 500L190 190M280 500L240 190" stroke="${MADERA}" stroke-width="7"/><path d="M190 190l-10 -44l22 40ZM240 190l10 -44l-22 40Z" fill="#cfd4dc"/>
      <circle cx="170" cy="375" r="46" fill="#2c4a94" stroke="${DORADO}" stroke-width="7"/><circle cx="170" cy="375" r="12" fill="${DORADO}"/>
      <circle cx="262" cy="375" r="46" fill="#7a3444" stroke="${DORADO}" stroke-width="7"/><circle cx="262" cy="375" r="12" fill="${DORADO}"/></g>
    <ellipse cx="640" cy="668" rx="350" ry="50" fill="#000" opacity="0.5"/>
    <path d="M430 600V690M850 600V690" stroke="${MADERA_OSCURA}" stroke-width="30"/>
    <ellipse cx="640" cy="598" rx="350" ry="92" fill="${MADERA_OSCURA}"/><ellipse cx="640" cy="578" rx="350" ry="92" fill="${MADERA}"/>
    <path d="M420 575L560 515L860 528L880 600L520 640Z" fill="#d9c79a" stroke="#8a744a" stroke-width="4"/>
    <path d="M500 590q80 -50 150 -20t150 -20" stroke="#7a3444" stroke-width="5" stroke-dasharray="14 10" fill="none"/>
    ${peon(520, 590, '#4f8fe8')}${peon(560, 612, '#4f8fe8')}${peon(585, 575, '#4f8fe8')}${peon(740, 575, '#d0453a')}${peon(785, 598, '#d0453a')}${peon(810, 566, '#d0453a')}
    <circle cx="640" cy="330" r="420" fill="url(#luz)"/><rect width="1280" height="720" fill="url(#borde)"/>
  </svg>`;
}

/** Salas que ya tienen pintura en public/lobby/. */
const CON_PINTURA = new Set<string>();

export const fondoUrl = (t: Tema) => (CON_PINTURA.has(t.id) ? `lobby/${t.id}.webp` : `data:image/svg+xml,${encodeURIComponent(escena(t))}`);
