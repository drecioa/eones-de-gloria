// Medallones de los héroes, dibujados como SVG. Arte original del proyecto.
import type { Heroe, Papel } from '../reglas/heroes.ts';

export const COLOR_PAPEL: Record<Papel, string> = {
  Apoyo: '#4f8fe6', Atacante: '#e05a4f', Tanque: '#9aa7b8', Control: '#a070d8', Sanadora: '#58b98a',
};
const FONDO = { Mitología: '#22315e', Historia: '#5a2733' };
const TINTA = '#15131f', ORO = '#e2b23c', ROJO = '#c8402f', BRONCE = '#c98a3a', NEGRO = '#1c1a26', LINO = '#f1ead8';

interface Busto { piel: string; ropa: string; atras?: string; delante?: string; ojos?: string; sinBoca?: true }

const p = (d: string, fill: string, extra = '') => `<path d="${d}" fill="${fill}" ${extra}/>`;
const peluca = (largo: number) =>
  p(`M32 44Q30 24 50 24Q70 24 68 44L69 ${largo}L59 ${largo}L59 56L41 56L41 ${largo}L31 ${largo}Z`, NEGRO);
const flequillo = (color: string) => p('M35 40Q50 30 65 40L65 34Q50 24 35 34Z', color);
const collar = (color: string) => p('M30 78Q50 92 70 78Q50 70 30 78Z', color);
const barba = (color: string) => p('M36 52Q38 69 50 70Q62 69 64 52Q57 59 50 59Q43 59 36 52Z', color);
const casco = (color: string) => p('M33 54L33 40Q33 22 50 22Q67 22 67 40L67 54L61 56L60 43Q50 39 40 43L39 56Z', color);
const penacho = (color: string) => p('M43 26Q42 3 50 3Q58 3 57 26Z', color);
const peloCorto = (color: string) => p('M35 44Q34 27 50 27Q66 27 65 44Q58 35 50 35Q42 35 35 44Z', color);
const serpiente = (d: string) =>
  `<path d="${d}" fill="none" stroke="${TINTA}" stroke-width="7.5" stroke-linecap="round"/>` +
  `<path d="${d}" fill="none" stroke="#4f9a5d" stroke-width="4" stroke-linecap="round"/>`;
const laurel = [150, 175, 200, 225, 250, 290, 315, 340, 5, 30].map((g) => {
  const r = (g * Math.PI) / 180, x = 50 + 18.5 * Math.cos(r), y = 43 + 18.5 * Math.sin(r);
  return `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5" ry="2.4" fill="#4f9a4a" transform="rotate(${g + 90} ${x.toFixed(1)} ${y.toFixed(1)})"/>`;
}).join('');

// Plumas en abanico sobre la cabeza, para los tocados mexicas.
const plumas = (color: string, n = 7) => Array.from({ length: n }, (_, i) => {
  const g = -60 + (120 * i) / (n - 1);
  return `<ellipse cx="50" cy="12" rx="4" ry="14" fill="${color}" transform="rotate(${g} 50 34)"/>`;
}).join('');
const TURQUESA = '#2fa8a0', JADE = '#3f9a62', PIEL_ESTEPA = '#d9a273', PIEL_MEXICA = '#b97a4e';

const corona = (color: string) => p('M34 34L34 20L42 28L50 16L58 28L66 20L66 34Z', color);
const melena = (color: string, largo = 78) => p(`M32 46Q30 22 50 22Q70 22 68 46L71 ${largo}L29 ${largo}Z`, color);
const mono = (color: string) => `<circle cx="50" cy="20" r="7" fill="${color}"/>`;
const barbaLarga = (color: string, punta = 88) => barba(color) + p(`M40 64L50 ${punta}L60 64Z`, color);
const barbaRizada = barba(NEGRO) + p('M40 64L40 82L60 82L60 64Z', NEGRO);
const cinta = (color: string) => p('M34 36Q50 26 66 36L66 30Q50 20 34 30Z', color);
const tricornio = p('M24 36Q50 10 76 36Q50 27 24 36Z', NEGRO);
const torques = p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`);
const halo = (color: string) => `<circle cx="50" cy="38" r="34" fill="${color}"/>`;
const PIEL_PERSA = '#c9966a', PIEL_CHINA = '#e8c09a', PIEL_SUMERIA = '#c98d5e', PIEL_CELTA = '#f0c8a8', PELIRROJO = '#c8552a', RUBIO = '#b8862a', CASTANO = '#3a2418';

const cruz = (color: string) => p('M47 77H53V83H59V88H53V100H47V88H41V83H47Z', color);
const yelmoCerrado = (color: string) => casco(color) + p('M36 54Q50 50 64 54L62 67Q50 71 38 67Z', color);
const cascoDePunta = (color: string) => casco(color) + p('M45 24L50 7L55 24Z', color);
const pickelhaube = p('M33 39Q33 20 50 20Q67 20 67 39Q50 33 33 39Z', NEGRO) + p('M47 21L50 5L53 21Z', ORO) + `<circle cx="50" cy="30" r="3.5" fill="${ORO}"/>`;
const bigote = (color: string) => p('M38 55Q44 52 50 56Q56 52 62 55L63 61Q56 57 50 60Q44 57 37 61Z', color);
const perlas = [36, 64].map((x) => [52, 58, 64].map((y) => `<circle cx="${x}" cy="${y}" r="2" fill="${LINO}"/>`).join('')).join('');
const PURPURA = '#6a3a8a', ACERO = '#9aa7b8', CANO = '#e8e8ee';

const ala = (color: string) => p('M26 36Q50 27 74 36L74 31Q50 22 26 31Z', color);
const copa = (alto: number) => p(`M38 32L38 ${alto}L62 ${alto}L62 32Z`, NEGRO) + ala(NEGRO);
const gorra = (color: string) => p('M31 33Q50 8 69 33Z', color) + ala(NEGRO);
const bicornio = p('M18 35Q50 2 82 35Q50 25 18 35Z', NEGRO);
const cascoM1 = (color: string) => p('M29 39Q29 17 50 17Q71 17 71 39Q50 33 29 39Z', color);
const turbante = (color: string, joya = ROJO) => p('M29 39Q26 13 50 11Q74 13 71 39Q50 30 29 39Z', color) + `<circle cx="50" cy="22" r="4" fill="${joya}"/>`;
const gorroAlto = (color: string) => p('M37 34L39 5L61 5L63 34Z', color);
const perilla = (color: string) => bigote(color) + p('M46 62L50 74L54 62Z', color);
const AZUL_UNION = '#2f4a7a', CAQUI = '#7a7448', PIEL_MORENA = '#e0b088';

const BUSTOS: Record<string, Busto> = {
  // Bustos de Estados Unidos, Francia, Inglaterra, los Otomanos y Al-Ándalus, de antes de tener retrato pintado.
  lincoln: { piel: '#e3b089', ropa: NEGRO, delante: copa(3) + barba(NEGRO) + collar(LINO), sinBoca: true },
  grant: { piel: PIEL_CELTA, ropa: AZUL_UNION, delante: gorra(AZUL_UNION) + barba(CASTANO) + collar(ORO), sinBoca: true },
  sherman: { piel: PIEL_CELTA, ropa: AZUL_UNION, delante: peloCorto(PELIRROJO) + barba(PELIRROJO) + collar(ORO), sinBoca: true },
  tubman: { piel: '#7a4a2e', ropa: '#5a4a3a', delante: p('M33 40Q33 20 50 20Q67 20 67 40Q50 31 33 40Z', '#a23a2a') + collar(LINO) },
  brigada: { piel: PIEL_CELTA, ropa: AZUL_UNION, delante: copa(13) + bigote(CASTANO) + collar('#8fb0d8'), sinBoca: true },
  eisenhower: { piel: PIEL_CELTA, ropa: CAQUI, delante: gorra(CAQUI) + `<circle cx="50" cy="24" r="3" fill="${ORO}"/>` + collar('#5a5636') },
  patton: { piel: PIEL_CELTA, ropa: CAQUI, delante: cascoM1('#4a5a3a') + [42, 50, 58].map((x) => `<circle cx="${x}" cy="26" r="2.4" fill="${LINO}"/>`).join('') + collar('#5a5636') },
  macarthur: { piel: PIEL_CELTA, ropa: CAQUI, delante: gorra(CAQUI) + `<circle cx="50" cy="24" r="3" fill="${ORO}"/>` + p('M56 61L73 65L73 58L78 58L78 69L56 65Z', '#c9a36a') },
  marine: { piel: '#d9a882', ropa: '#5a6a4a', delante: cascoM1('#5a6a4a') + collar('#3a4a32') },
  rosie: {
    piel: PIEL_CELTA, ropa: '#2f5f9f',
    delante: flequillo(CASTANO) + p('M33 37Q33 17 50 17Q67 17 67 37Q50 27 33 37Z', ROJO) + [[41, 25], [50, 21], [59, 25]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2" fill="${LINO}"/>`).join('') + collar('#2a4a7a'),
  },
  napoleon: { piel: PIEL_CELTA, ropa: '#2f4a6a', delante: bicornio + `<circle cx="50" cy="20" r="3.5" fill="${ROJO}"/>` + collar(ROJO) },
  luis: { piel: PIEL_CELTA, ropa: '#2f4a9f', atras: melena(CASTANO, 92) + `<circle cx="34" cy="26" r="9" fill="${CASTANO}"/><circle cx="66" cy="26" r="9" fill="${CASTANO}"/>`, delante: flequillo(CASTANO) + collar(ORO) },
  carlomagno: { piel: PIEL_CELTA, ropa: ROJO, delante: peloCorto(CANO) + corona(ORO) + barbaLarga(CANO, 84), sinBoca: true },
  richelieu: { piel: PIEL_CELTA, ropa: ROJO, delante: peloCorto(CANO) + p('M36 31Q50 14 64 31Z', ROJO) + perilla(CANO) + collar(LINO), sinBoca: true },
  dartagnan: {
    piel: PIEL_CELTA, ropa: '#2f5f9f', atras: melena(CASTANO, 70),
    delante: p('M36 32Q50 12 64 32Z', '#3a3a4a') + ala('#3a3a4a') + `<ellipse cx="66" cy="18" rx="5" ry="13" fill="${LINO}" transform="rotate(35 66 18)"/>` + perilla(CASTANO) + cruz(LINO),
    sinBoca: true,
  },
  tudor: {
    piel: '#f4e4d8', ropa: '#b8862a',
    atras: `<ellipse cx="50" cy="72" rx="31" ry="10" fill="${LINO}"/>` + melena(PELIRROJO, 58),
    delante: flequillo(PELIRROJO) + corona(ORO) + perlas,
  },
  enrique: { piel: PIEL_CELTA, ropa: ROJO, delante: peloCorto(CASTANO) + corona(ORO) + collar('#2f4a9f') },
  nelson: { piel: PIEL_CELTA, ropa: '#1f2f5a', atras: melena(CANO, 60), delante: bicornio + collar(ORO) },
  wellington: { piel: PIEL_CELTA, ropa: ROJO, delante: bicornio + p('M44 12L50 3L56 12Z', LINO) + collar(ORO) },
  nightingale: { piel: PIEL_CELTA, ropa: NEGRO, atras: melena(CASTANO, 60), delante: flequillo(CASTANO) + cinta(LINO) + collar(LINO) },
  soliman: { piel: '#d9a882', ropa: '#a23a2a', delante: turbante(LINO) + p('M44 12L50 0L56 12Z', ORO) + barba(CASTANO) + collar(ORO), sinBoca: true },
  mehmed: { piel: '#d9a882', ropa: '#2f6a4a', delante: turbante(LINO, ORO) + `<circle cx="50" cy="10" r="6" fill="${ROJO}"/>` + barba('#7a4a2a'), sinBoca: true },
  jenizaro: { piel: '#d9a882', ropa: ROJO, delante: gorroAlto(LINO) + p('M36 35L64 35L64 28L36 28Z', ORO) + bigote(NEGRO), sinBoca: true },
  barbarroja: { piel: '#d9a273', ropa: '#2f5f8f', delante: turbante(LINO, TURQUESA) + barbaLarga(PELIRROJO, 90), sinBoca: true },
  derviche: { piel: '#d9a882', ropa: LINO, delante: gorroAlto('#b08a5a') + barba(NEGRO), sinBoca: true },
  abderraman: { piel: PIEL_MORENA, ropa: LINO, delante: turbante('#e8e0c8', ORO) + barba(PELIRROJO) + collar(ORO), sinBoca: true },
  almanzor: { piel: PIEL_MORENA, ropa: '#2f6a4a', delante: cascoDePunta(ACERO) + barba(NEGRO), sinBoca: true },
  tariq: { piel: '#b97a4e', ropa: '#8a5a2a', delante: turbante('#3a4a8a', '#3a4a8a') + barba(NEGRO), sinBoca: true },
  wallada: { piel: PIEL_MORENA, ropa: '#8a2a6a', atras: melena(NEGRO, 86), delante: flequillo(NEGRO) + cinta(ORO) + collar(ORO) },
  averroes: { piel: PIEL_MORENA, ropa: '#3a5a8a', delante: turbante(LINO, '#3a5a8a') + barbaLarga(CANO, 84), sinBoca: true },
  balduino: { piel: '#c9ccd6', ropa: LINO, atras: p('M30 50Q28 22 50 20Q72 22 70 50L70 76L30 76Z', LINO), delante: corona(ORO) + cruz(ORO), sinBoca: true },
  godofredo: { piel: PIEL_CELTA, ropa: '#3a5fa8', delante: casco(ACERO) + barba(RUBIO) + cruz(ORO), sinBoca: true },
  molay: { piel: '#e3b089', ropa: LINO, delante: peloCorto(CANO) + barbaLarga(CANO, 76) + cruz(ROJO), sinBoca: true },
  ricardo: { piel: PIEL_CELTA, ropa: ROJO, delante: peloCorto(PELIRROJO) + barba(PELIRROJO) + corona(ORO), sinBoca: true },
  hospitalario: { piel: '#e3b089', ropa: NEGRO, delante: casco(ACERO) + cruz(LINO) },
  guillermo: { piel: PIEL_CELTA, ropa: '#2f4a6a', delante: pickelhaube + p('M40 58Q45 55 50 57Q55 55 60 58L65 49L57 54Q50 52 43 54L35 49Z', CASTANO) + collar(ROJO), sinBoca: true },
  bismarck: { piel: PIEL_CELTA, ropa: '#e8e0c8', delante: pickelhaube + bigote(CANO) + collar('#2f4a6a'), sinBoca: true },
  federico: {
    piel: PIEL_CELTA, ropa: '#2f4a8f',
    atras: `<circle cx="32" cy="48" r="7" fill="${CANO}"/><circle cx="68" cy="48" r="7" fill="${CANO}"/>`,
    delante: tricornio + collar(ROJO),
  },
  baronrojo: {
    piel: PIEL_CELTA, ropa: '#5a4a3a',
    delante: p('M33 48Q31 22 50 22Q69 22 67 48L64 40Q50 34 36 40Z', '#6b4a32') + `<circle cx="43" cy="31" r="5" fill="#bfe4ff"/><circle cx="57" cy="31" r="5" fill="#bfe4ff"/>` + collar(ROJO),
  },
  hildegarda: { piel: PIEL_CELTA, ropa: NEGRO, atras: p('M28 50Q26 16 50 14Q74 16 72 50L72 78L28 78Z', NEGRO), delante: flequillo(LINO) + collar(LINO) },
  teutonico: { piel: PIEL_CELTA, ropa: LINO, delante: yelmoCerrado(ACERO) + cruz(NEGRO), sinBoca: true },
  constantino: { piel: '#e0b088', ropa: PURPURA, delante: peloCorto(CASTANO) + cinta(ORO) + `<circle cx="50" cy="27" r="3" fill="${ROJO}"/>` + collar(ORO) },
  belisario: { piel: '#e0b088', ropa: ROJO, delante: casco(BRONCE) + penacho(ROJO) + barba(NEGRO), sinBoca: true },
  justiniano: { piel: '#e0b088', ropa: PURPURA, delante: peloCorto(CASTANO) + corona(ORO) + perlas + collar(ORO) },
  teodora: { piel: '#e8c9a8', ropa: PURPURA, atras: melena(NEGRO, 70), delante: corona(ORO) + perlas + collar(ORO) },
  varego: { piel: PIEL_CELTA, ropa: '#a23a2a', delante: casco(ACERO) + barbaLarga(RUBIO, 86), sinBoca: true },
  ana: { piel: '#e8c9a8', ropa: '#8a2a4a', atras: melena(CASTANO), delante: flequillo(CASTANO) + cinta(PURPURA) + collar(ORO) },
  ivan: {
    piel: '#e3b089', ropa: '#8a2a2a',
    delante: p('M35 36Q37 14 50 12Q63 14 65 36Z', ORO) + p('M31 33Q50 27 69 33L69 41Q50 35 31 41Z', '#5a3a22') + barbaLarga(CASTANO, 86),
    sinBoca: true,
  },
  nevski: { piel: PIEL_CELTA, ropa: ROJO, delante: cascoDePunta(ACERO) + barba(RUBIO), sinBoca: true },
  pedro: { piel: PIEL_CELTA, ropa: '#2f6a4a', atras: melena(CASTANO, 66), delante: tricornio + p('M42 56Q46 53 50 56Q54 53 58 56', 'none') + collar(ROJO), sinBoca: true },
  catalina: {
    piel: '#f0d0b8', ropa: '#2f5f8f',
    atras: p('M31 50Q27 12 50 12Q73 12 69 50L71 62L29 62Z', CANO),
    delante: p('M42 16L42 7L46 11L50 4L54 11L58 7L58 16Z', ORO) + collar(LINO),
  },
  rasputin: { piel: '#e8d8c8', ropa: NEGRO, ojos: '#8fd0ff', atras: melena(NEGRO, 80), delante: flequillo(NEGRO) + barbaLarga(NEGRO, 94), sinBoca: true },
  ilia: { piel: '#e3b089', ropa: ACERO, delante: cascoDePunta(BRONCE) + barbaLarga(CASTANO, 84), sinBoca: true },
  ciro: { piel: PIEL_PERSA, ropa: '#6a3a8a', delante: peloCorto(NEGRO) + barba(NEGRO) + corona(ORO), sinBoca: true },
  jerjes: { piel: PIEL_PERSA, ropa: ORO, delante: p('M36 36L38 10L62 10L64 36Z', ORO) + p('M38 18L62 18', 'none', `stroke="${ROJO}" stroke-width="3"`) + barbaLarga('#2a1a12', 84), sinBoca: true },
  artemisia: { piel: '#e0b088', ropa: '#2f5f8f', atras: melena(CASTANO), delante: flequillo(CASTANO) + cinta(ORO) },
  inmortal: { piel: PIEL_PERSA, ropa: '#d9a23c', delante: casco('#e8c53a') + p('M36 54Q50 50 64 54L62 67Q50 71 38 67Z', '#e8c53a'), sinBoca: true },
  rostam: {
    piel: '#d9a273', ropa: '#b8782f',
    atras: `<circle cx="34" cy="22" r="6" fill="#e8e0c8"/><circle cx="66" cy="22" r="6" fill="#e8e0c8"/>`,
    delante: casco('#e8e0c8') + barba('#5a3a22') + `<circle cx="44" cy="30" r="2" fill="${NEGRO}" stroke="none"/><circle cx="56" cy="30" r="2" fill="${NEGRO}" stroke="none"/>`,
    sinBoca: true,
  },
  anahita: { piel: '#e0b088', ropa: '#2f8fb0', ojos: '#2f8fb0', atras: halo('#bfe6f2') + melena(CASTANO, 88), delante: flequillo(CASTANO) + corona(ORO) + collar('#e8e8ee') },
  suntzu: { piel: '#e3b98f', ropa: '#3a4a6a', delante: peloCorto(NEGRO) + mono(NEGRO) + p('M47 61L50 76L53 61Z', NEGRO) },
  guanyu: { piel: '#c8553a', ropa: '#2f7a4a', delante: p('M34 38Q34 19 50 19Q66 19 66 38Q50 31 34 38Z', '#2f7a4a') + `<circle cx="50" cy="26" r="3" fill="${ORO}"/>` + barbaLarga(NEGRO, 94), sinBoca: true },
  mulan: { piel: PIEL_CHINA, ropa: '#a23a2a', delante: casco('#8794a8') + penacho(ROJO) },
  wukong: {
    piel: PIEL_CHINA, ropa: ROJO, ojos: ORO,
    atras: `<circle cx="31" cy="44" r="7" fill="#a8682a"/><circle cx="69" cy="44" r="7" fill="#a8682a"/>` + p('M31 50Q29 24 50 22Q71 24 69 50Q69 64 62 70L38 70Q31 64 31 50Z', '#a8682a'),
    delante: p('M35 37Q50 31 65 37L65 33Q50 27 35 33Z', ORO),
  },
  nuwa: { piel: '#e8c9a8', ropa: JADE, ojos: JADE, atras: melena(NEGRO, 84) + serpiente('M72 70Q90 78 82 96'), delante: flequillo(NEGRO) + mono(NEGRO) + collar(ORO) },
  terracota: { piel: '#b08a6a', ropa: '#8a6a50', delante: peloCorto('#8a6a50') + `<circle cx="58" cy="23" r="6" fill="#8a6a50"/>` + p('M43 55Q50 52 57 55', 'none') + collar('#6a5040') },
  gilgamesh: { piel: PIEL_SUMERIA, ropa: '#2f4a8f', delante: peloCorto(NEGRO) + p('M34 35L66 35L66 28L34 28Z', ORO) + barbaRizada, sinBoca: true },
  enkidu: { piel: '#b97a4e', ropa: '#6b4a32', atras: melena(CASTANO, 86) + p('M34 26L26 10L40 22ZM66 26L74 10L60 22Z', LINO), delante: flequillo(CASTANO) + barba(CASTANO), sinBoca: true },
  hammurabi: { piel: PIEL_SUMERIA, ropa: LINO, delante: p('M33 38Q33 19 50 19Q67 19 67 38Q50 32 33 38Z', '#e8e0c8') + p('M33 39Q50 32 67 39L67 34Q50 27 33 34Z', BRONCE) + barbaRizada, sinBoca: true },
  enheduanna: { piel: PIEL_SUMERIA, ropa: LINO, atras: melena(NEGRO), delante: flequillo(NEGRO) + cinta(ORO) + collar('#2f5f8f') },
  ishtar: { piel: '#d9a273', ropa: '#8a2a4a', ojos: ORO, atras: halo('#3a4a8a') + melena(NEGRO), delante: flequillo(NEGRO) + p('M36 32L40 14L46 28L50 10L54 28L60 14L64 32Z', ORO) + collar(ORO) },
  marduk: { piel: PIEL_SUMERIA, ropa: '#2f4a8f', ojos: ORO, atras: halo('#f4a23c'), delante: p('M36 36L36 10L64 10L64 36Z', ORO) + p('M36 20L64 20', 'none', 'stroke="#2f4a8f" stroke-width="3"') + barbaRizada, sinBoca: true },
  boudica: { piel: PIEL_CELTA, ropa: '#3f7a4a', atras: melena(PELIRROJO, 94), delante: flequillo(PELIRROJO) + torques },
  vercingetorix: {
    piel: PIEL_CELTA, ropa: '#5a6a3a', atras: melena(RUBIO),
    delante: casco(BRONCE) + p('M33 30L18 12L37 24ZM67 30L82 12L63 24Z', LINO) + p('M40 56Q45 52 50 56Q55 52 60 56L61 63Q55 57 50 60Q45 57 39 63Z', RUBIO),
    sinBoca: true,
  },
  cuchulainn: { piel: PIEL_CELTA, ropa: '#8a2a2a', ojos: ROJO, atras: plumas(NEGRO, 7), delante: peloCorto(NEGRO) + p('M37 52L44 54M63 52L56 54', 'none', 'stroke="#2f6fd0" stroke-width="2.6"') + torques },
  morrigan: { piel: '#e8dce8', ropa: NEGRO, ojos: ROJO, atras: plumas(NEGRO, 9) + melena(NEGRO, 90), delante: flequillo(NEGRO) + collar('#5a2a6a') },
  druida: { piel: PIEL_CELTA, ropa: LINO, atras: p('M28 50Q26 16 50 14Q74 16 72 50L72 78L28 78Z', LINO), delante: flequillo(RUBIO) + laurel },
  merlin: {
    piel: '#e3b089', ropa: '#2f3a7a',
    delante: p('M33 36L50 0L67 36Q50 29 33 36Z', '#2f3a7a') + p('M24 39Q50 27 76 39L76 35Q50 23 24 35Z', '#2f3a7a') + `<circle cx="50" cy="22" r="3" fill="${ORO}"/>` + barbaLarga('#e8e8ee', 96),
    sinBoca: true,
  },
  chingshih: { piel: PIEL_CHINA, ropa: '#a23a2a', delante: flequillo(NEGRO) + mono(NEGRO) + p('M38 12L62 28M62 12L38 28', 'none', `stroke="${ORO}" stroke-width="2.6"`) + collar(ORO) },
  barbanegra: {
    piel: '#d9a882', ropa: '#2a2630',
    delante: tricornio + barba(NEGRO) + p('M37 62L43 92L50 70L57 92L63 62Z', NEGRO) + `<circle cx="29" cy="42" r="3.5" fill="#f4a23c"/><circle cx="71" cy="42" r="3.5" fill="#f4a23c"/>`,
    sinBoca: true,
  },
  bonny: { piel: PIEL_CELTA, ropa: LINO, atras: melena(PELIRROJO, 88), delante: cinta(ROJO) + p('M66 33L76 44L70 30Z', ROJO) },
  drake: { piel: PIEL_CHINA, ropa: '#2a2630', delante: peloCorto('#7a4a2a') + p('M42 58Q50 62 58 58L50 75Z', '#7a4a2a') + collar(LINO), sinBoca: true },
  grace: { piel: PIEL_CELTA, ropa: '#2f5f4a', atras: melena('#8a3a1a', 88), delante: flequillo('#8a3a1a') + tricornio },
  matasanos: { piel: '#d9a882', ropa: '#e8e0c8', delante: cinta('#4a5568') + p('M40 56Q45 53 50 56Q55 53 60 56', 'none') + p('M30 78L50 90L70 78', 'none', `stroke="${ROJO}" stroke-width="3"`), sinBoca: true },
  batu: {
    piel: PIEL_ESTEPA, ropa: '#b8902f',
    delante: p('M34 40Q34 15 50 13Q66 15 66 40Z', ORO) + p('M29 36Q50 29 71 36L71 44Q50 37 29 44Z', '#5a3a22') +
      p('M43 55Q50 52 57 55L59 64M43 55L41 64', 'none') + collar('#a23a2a'),
  },
  subotai: {
    piel: '#c9966a', ropa: '#4a5568',
    atras: p('M31 42L28 68L39 62ZM69 42L72 68L61 62Z', '#6b7280'),
    delante: `<circle cx="50" cy="12" r="3" fill="${ROJO}"/>` + casco('#8794a8') + barba('#9a9aa2'),
    sinBoca: true,
  },
  khutulun: {
    piel: PIEL_ESTEPA, ropa: '#a23a2a',
    atras: p('M35 46L29 84L38 84L41 56ZM65 46L71 84L62 84L59 56Z', NEGRO),
    delante: flequillo(NEGRO) + p('M33 36Q50 24 67 36L67 30Q50 16 33 30Z', '#2f5f8f') + `<circle cx="50" cy="27" r="3" fill="${ORO}"/>` +
      p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
  },
  chamana: {
    piel: PIEL_ESTEPA, ropa: '#5a3a6a',
    atras: p('M33 46Q32 24 50 24Q68 24 67 46L70 78L30 78Z', '#8a8a92') + plumas('#d9cfb0', 5),
    delante: p('M34 40Q50 30 66 40L66 33Q50 23 34 33Z', '#6b4a32') + p('M36 40L36 50M42 39L42 48M58 39L58 48M64 40L64 50', 'none', `stroke="${ORO}" stroke-width="1.8"`) +
      collar('#d9cfb0'),
  },
  moctezuma: {
    piel: PIEL_MEXICA, ropa: TURQUESA,
    atras: plumas(JADE, 9),
    delante: peloCorto(NEGRO) + p('M34 36Q50 28 66 36L66 30Q50 22 34 30Z', ORO) + p('M46 30L50 20L54 30Z', TURQUESA) + collar(ORO),
  },
  cuauhtemoc: {
    piel: PIEL_MEXICA, ropa: '#8a5a2a',
    atras: p('M33 46Q32 24 50 22Q68 24 67 46L66 60L34 60Z', '#7a5a3a') + plumas('#e8e0c8', 5),
    delante: p('M35 40Q35 22 50 22Q65 22 65 40Q50 33 35 40Z', '#7a5a3a') + p('M46 33L50 44L54 33Z', ORO) +
      p('M38 50L44 51M62 50L56 51', 'none', `stroke="${ROJO}" stroke-width="2.4"`),
  },
  jaguar: {
    piel: PIEL_MEXICA, ropa: '#d9a23c',
    atras: `<circle cx="34" cy="24" r="6" fill="#d9a23c"/><circle cx="66" cy="24" r="6" fill="#d9a23c"/>` +
      p('M29 50Q27 22 50 20Q73 22 71 50Q71 64 64 72L36 72Q29 64 29 50Z', '#d9a23c'),
    delante: p('M40 31L43.5 38L47 31Z', LINO) + p('M53 31L56.5 38L60 31Z', LINO) +
      [[34, 44], [66, 44], [38, 62], [62, 62], [50, 25]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2" fill="${NEGRO}" stroke="none"/>`).join(''),
  },
  huitzilopochtli: {
    piel: '#4f8fd0', ropa: '#d9482f', ojos: ORO,
    atras: `<circle cx="50" cy="38" r="34" fill="#f4a23c"/>` + plumas(TURQUESA, 7),
    delante: p('M35 40Q35 22 50 22Q65 22 65 40Q50 33 35 40Z', JADE) + p('M48 33L50 45L52 33Z', ORO) +
      p('M35 50L65 50', 'none', `stroke="${ORO}" stroke-width="3"`) + collar(ORO),
  },
  quetzalcoatl: {
    piel: '#e8dcc0', ropa: JADE, ojos: '#3f9a62',
    atras: plumas(JADE, 9) + p('M30 44Q26 60 34 74L40 70Q35 58 37 46ZM70 44Q74 60 66 74L60 70Q65 58 63 46Z', TURQUESA),
    delante: p('M35 40Q35 22 50 22Q65 22 65 40Q50 33 35 40Z', TURQUESA) + barba('#f1ead8') + collar(ROJO),
    sinBoca: true,
  },
  tezcatlipoca: {
    piel: '#2a2630', ropa: '#3a2a4a', ojos: '#f4d23c',
    atras: plumas('#5a4a6a', 7),
    delante: p('M35 42L65 42L65 48L35 48Z', '#e8c53a') + p('M36 56L64 56', 'none', 'stroke="#e8c53a" stroke-width="3"') +
      `<circle cx="50" cy="84" r="8" fill="#8a8a9a"/><circle cx="50" cy="84" r="4" fill="${TINTA}"/>`,
    sinBoca: true,
  },
  zeus: {
    piel: '#e3b089', ropa: LINO,
    atras: p('M32 46Q30 22 50 22Q70 22 68 46L70 70L30 70Z', '#e8e8ee'),
    delante: p('M34 52Q35 80 50 84Q65 80 66 52Q57 59 50 59Q43 59 34 52Z', '#e8e8ee') + p('M34 42Q34 24 50 24Q66 24 66 42Q58 33 50 36Q42 33 34 42Z', '#e8e8ee') + laurel +
      p('M74 62L82 62L77 76L86 76L70 98L74 82L67 82Z', '#f4d23c'),
    sinBoca: true,
  },
  atenea: {
    piel: '#e8b98f', ropa: LINO,
    atras: p('M30 30Q50 0 70 30Q50 14 30 30Z', ROJO) + p('M33 46Q32 74 40 76L60 76Q68 74 67 46Z', '#5a3a22'),
    delante: p('M34 44Q34 22 50 22Q66 22 66 44Q58 37 50 37Q42 37 34 44Z', ORO) + p('M48 37L50 46L52 37Z', ORO),
  },
  aquiles: {
    piel: '#e2ab80', ropa: '#b9772e',
    atras: penacho(ROJO),
    delante: casco(BRONCE),
  },
  hercules: {
    piel: '#d99a6c', ropa: '#c9973f',
    atras: `<circle cx="33" cy="25" r="6" fill="#c9973f"/><circle cx="67" cy="25" r="6" fill="#c9973f"/>` +
      p('M28 50Q26 22 50 20Q74 22 72 50Q72 64 64 72L36 72Q28 64 28 50Z', '#c9973f'),
    delante: barba('#5a3a22') +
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
    delante: peloCorto('#6b5a48') + laurel +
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
    delante: barba('#3a2a22') +
      p('M34 41Q35 18 50 16Q65 18 66 41Q50 33 34 41Z', '#8a5a3a'),
    sinBoca: true,
  },
  mirmidon: {
    piel: '#e2ab80', ropa: '#3a3d4a',
    atras: penacho(LINO),
    delante: casco('#4a4e5e'),
  },
  adriano: {
    piel: '#e3b089', ropa: '#6a3a8a',
    delante: peloCorto('#5a4636') +
      p('M36 52Q38 68 50 69Q62 68 64 52Q57 58 50 58Q43 58 36 52Z', '#5a4636') + laurel,
    sinBoca: true,
  },
  legionario: {
    piel: '#e3b089', ropa: '#b3312b',
    atras: p('M30 26Q50 4 70 26Q50 16 30 26Z', ROJO),
    delante: p('M33 42Q33 22 50 22Q67 22 67 42Z', '#aab4c4') + p('M30 39L70 39L70 44L30 44Z', BRONCE) +
      p('M33 44L39 44L40 62L34 56Z', '#aab4c4') + p('M67 44L61 44L60 62L66 56Z', '#aab4c4'),
  },
  anubis: {
    piel: '#3d3850', ropa: ORO, ojos: ORO,
    atras: p('M38 34L33 4L48 27Z', '#3d3850') + p('M62 34L67 4L52 27Z', '#3d3850'),
    delante: p('M43 53Q50 50 57 53L54 69Q50 73 46 69Z', '#3d3850') + p('M47.5 66Q50 64 52.5 66L50 70Z', TINTA) + collar('#2f7fb8'),
    sinBoca: true,
  },
  ramses: {
    piel: '#c98d5e', ropa: LINO,
    atras: p('M31 44Q28 21 50 21Q72 21 69 44L74 77L60 77L60 56L40 56L40 77L26 77Z', ORO) +
      p('M29 56L40 59M28 64L40 67M27 72L40 75M71 56L60 59M72 64L60 67M73 72L60 75', 'none', 'stroke="#2f7fb8" stroke-width="3"'),
    delante: p('M34 41Q50 31 66 41L66 33Q50 21 34 33Z', '#2f7fb8') + p('M50 34Q45 27 50 21Q55 27 50 34Z', ORO) +
      p('M47.5 63L52.5 63L51.5 75L48.5 75Z', '#2f7fb8') + collar(ORO),
  },
  arturo: {
    piel: '#ecc4a0', ropa: '#2f5f8f',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L67 61L33 61Z', '#8a5a2a'),
    delante: barba('#8a5a2a') + peloCorto('#8a5a2a') + p('M35 35L33 17L42 26L50 13L58 26L67 17L65 35Q50 30 35 35Z', ORO) +
      `<circle cx="50" cy="26" r="2.6" fill="${ROJO}"/>` + p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
    sinBoca: true,
  },
  cid: {
    piel: '#d9a273', ropa: '#8794a8',
    delante: p('M35 52Q36 76 50 80Q64 76 65 52Q57 59 50 59Q43 59 35 52Z', '#2e2620') +
      p('M33 42Q33 20 50 20Q67 20 67 42Z', '#aab4c4') + p('M31 39L69 39L69 44L31 44Z', '#8794a8') + p('M47.5 44L52.5 44L52 56L48 56Z', '#aab4c4'),
    sinBoca: true,
  },
  momia: {
    piel: '#d9cfb0', ropa: '#c9bf9e', ojos: '#7fe0a0',
    delante: p('M36 37L64 33M35 42L41 41M59 40L65 39M35 53L65 56M37 60L63 63M41 31L59 28M22 84L78 80M19 93L81 89', 'none', 'stroke-width="1.6"') +
      p('M62 62L68 60L70 74L65 72Z', '#d9cfb0'),
    sinBoca: true,
  },
  arquero: {
    piel: '#b87a4c', ropa: LINO,
    atras: [72, 78, 84].map((x) => p(`M${x} 80L${x + 3} 46`, 'none') + p(`M${x} 46L${x + 3.5} 36L${x + 6.5} 47Z`, '#aab4c4')).join('') + peluca(60),
    delante: flequillo(NEGRO) + p('M34 37Q50 28 66 37L66 41Q50 32 34 41Z', LINO) + p('M12 100L62 74L70 79L24 100Z', '#7a4a2a'),
  },
  templario: {
    piel: '#e3b089', ropa: LINO,
    delante: p('M33 27Q50 19 67 27L66 68Q50 74 34 68Z', '#aab4c4') + p('M37 44L63 44L63 49L37 49Z', TINTA) +
      p('M48 30L52 30L52 68L48 68Z', ORO) + p('M41 56L43 62M57 56L59 62M45 58L45 63M55 58L55 63', 'none', 'stroke-width="1.6"') +
      p('M46 78L54 78L54 101L46 101Z', ROJO) + p('M36 85L64 85L64 92L36 92Z', ROJO),
    sinBoca: true,
  },
  jinete: {
    piel: '#d9a273', ropa: '#7a4a2a',
    atras: p('M30 40L26 66L36 62ZM70 40L74 66L64 62Z', '#6b4a32'),
    delante: p('M34 38Q33 16 50 14Q67 16 66 38Z', '#6b4a32') + p('M29 34Q50 27 71 34L71 43Q50 36 29 43Z', '#d9cfb0') +
      p('M43 56Q50 53 57 56', 'none', 'stroke-width="2.6"') + p('M41 73L50 85L59 73', 'none', `stroke="${LINO}" stroke-width="3.2"`),
  },
  odin: {
    piel: '#e3b089', ropa: '#3d4a6a',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L69 68L31 68Z', '#c8c8d0'),
    delante: p('M35 52Q36 78 50 82Q64 78 65 52Q57 59 50 59Q43 59 35 52Z', '#c8c8d0') + p('M51 42L61 42L60 52L52 52Z', TINTA) + p('M35 36L66 46', 'none') +
      p('M37 36Q37 13 50 13Q63 13 63 36Z', '#3d4a6a') + p('M22 38Q50 26 78 38L72 42Q50 33 28 42Z', '#3d4a6a'),
    sinBoca: true,
  },
  thor: {
    piel: '#e2ab80', ropa: '#b3312b',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L70 72L30 72Z', '#d98a3a'),
    delante: barba('#d98a3a') + p('M34 34L20 14L40 26Z', LINO) + p('M66 34L80 14L60 26Z', LINO) +
      p('M34 40Q34 20 50 20Q66 20 66 40Q50 34 34 40Z', '#aab4c4') + p('M47.5 34L52.5 34L52 46L48 46Z', '#aab4c4'),
    sinBoca: true,
  },
  loki: {
    piel: '#ecd0b8', ropa: '#2f6b4a', ojos: '#7fe0a0',
    atras: p('M39 30Q26 24 29 5Q38 16 46 25Z', ORO) + p('M61 30Q74 24 71 5Q62 16 54 25Z', ORO) + p('M33 46Q32 26 50 26Q68 26 67 46L68 66L32 66Z', NEGRO),
    delante: p('M35 44Q34 26 50 26Q66 26 65 44Q60 32 50 37Q42 32 35 44Z', NEGRO) + p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
  },
  valquiria: {
    piel: '#ecc4a0', ropa: '#8794a8',
    atras: p('M34 46L27 80L38 78L41 56ZM66 46L73 80L62 78L59 56Z', '#e6c25a'),
    delante: flequillo('#e6c25a') + p('M35 32L18 10L41 24Z', LINO) + p('M65 32L82 10L59 24Z', LINO) +
      p('M35 37Q35 19 50 19Q65 19 65 37Q50 30 35 37Z', '#aab4c4') + p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
  },
  ragnar: {
    piel: '#e2ab80', ropa: '#5a4636',
    delante: p('M35 52Q36 76 50 82Q64 76 65 52Q57 59 50 59Q43 59 35 52Z', '#b8843a') + p('M45 31Q50 20 55 31L55 40Q50 35 45 40Z', '#b8843a') +
      p('M37 38L42 44M63 38L58 44', 'none', 'stroke="#2f5f8f" stroke-width="2.4"') + p('M26 80Q50 68 74 80L74 89Q50 78 26 89Z', '#8a7a66'),
    sinBoca: true,
  },
  escudera: {
    piel: '#ecc4a0', ropa: '#6b4a32',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L70 74L60 70L59 56L41 56L40 70L30 74Z', '#b8502a'),
    delante: flequillo('#b8502a') + p('M34 39Q50 31 66 39L66 42Q50 34 34 42Z', BRONCE) +
      `<circle cx="78" cy="86" r="19" fill="#2f5f8f"/>` + p('M78 67L78 105M59 86L97 86', 'none', `stroke="${LINO}" stroke-width="3"`) + `<circle cx="78" cy="86" r="5.5" fill="${ORO}"/>`,
  },
  amaterasu: {
    piel: '#f0d0b0', ropa: '#d9482f',
    atras: `<circle cx="50" cy="40" r="36" fill="#f4d23c"/>` + peluca(80),
    delante: flequillo(NEGRO) + p('M40 31L44 21L50 29L56 21L60 31Q50 27 40 31Z', ORO) + `<circle cx="50" cy="40" r="2" fill="${ROJO}" stroke="none"/>` +
      p('M38 72L50 88L62 72', 'none', `stroke="${LINO}" stroke-width="4"`),
  },
  tomoe: {
    piel: '#f0d0b0', ropa: ROJO,
    atras: p('M60 28Q84 28 79 64L71 60Q74 42 60 39Z', NEGRO) + p('M33 46Q32 25 50 25Q68 25 67 46L67 56L33 56Z', NEGRO),
    delante: flequillo(NEGRO) + p('M34 37Q50 29 66 37L66 41.5Q50 33.5 34 41.5Z', LINO) + p('M66 38L76 34L74 42L66 41Z', LINO) +
      p('M41 73L50 85L59 73', 'none', `stroke="${ORO}" stroke-width="3.2"`),
  },
  musashi: {
    piel: '#e2ab80', ropa: '#2a3350',
    atras: p('M16 24L40 72', 'none', 'stroke="#aab4c4" stroke-width="4"') + p('M84 24L60 72', 'none', 'stroke="#aab4c4" stroke-width="4"') +
      `<circle cx="50" cy="21" r="6.5" fill="${NEGRO}"/>`,
    delante: peloCorto(NEGRO) + p('M45 60Q50 68 55 60Z', NEGRO) + p('M38 72L50 88L62 72', 'none', `stroke="${LINO}" stroke-width="4"`),
  },
  samurai: {
    piel: '#e2ab80', ropa: '#8a2a22',
    delante: p('M39 53Q50 49 61 53L59 67Q50 72 41 67Z', '#8a2a22') + p('M43 60L57 60', 'none', 'stroke-width="1.6"') +
      p('M32 42Q32 20 50 20Q68 20 68 42L76 49L62 44Q50 40 38 44L24 49Z', '#3d3850') + p('M33 21Q50 44 67 21Q50 31 33 21Z', ORO),
    sinBoca: true,
  },
  ninja: {
    piel: '#e2ab80', ropa: '#2a2838',
    delante: p('M32 46Q30 22 50 22Q70 22 68 46Q68 66 50 70Q32 66 32 46ZM37 43Q50 39 63 43L63 51Q50 54 37 51Z', '#2a2838', 'fill-rule="evenodd"') +
      p('M32 36Q50 30 68 36L68 40Q50 34 32 40Z', ROJO),
    sinBoca: true,
  },
  viriato: {
    piel: '#d99a6c', ropa: '#7a5a3a',
    atras: p('M33 46Q32 25 50 25Q68 25 67 46L70 72L30 72Z', '#3a2a20'),
    delante: p('M35 52Q36 76 50 80Q64 76 65 52Q57 59 50 59Q43 59 35 52Z', '#3a2a20') + flequillo('#3a2a20') + p('M34 38Q50 30 66 38L66 42Q50 34 34 42Z', BRONCE) +
      p('M26 80Q50 68 74 80L74 89Q50 78 26 89Z', '#8a7a66'),
    sinBoca: true,
  },
  trajano: {
    piel: '#e3b089', ropa: BRONCE,
    delante: p('M35 43Q34 27 50 27Q66 27 65 43Q58 38 50 38Q42 38 35 43Z', '#5a4636') + laurel + p('M50 72Q72 76 86 100L64 100Q60 84 42 75Z', '#6a3a8a'),
  },
  dama: {
    piel: '#d9b08a', ropa: '#8a5a3a',
    atras: p('M34 44Q30 14 50 14Q70 14 66 44Z', '#c9a25a') +
      [27, 73].map((x) => `<circle cx="${x}" cy="48" r="14" fill="#c9a25a"/><circle cx="${x}" cy="48" r="8" fill="none"/><circle cx="${x}" cy="48" r="2.5" fill="${TINTA}"/>`).join(''),
    delante: p('M35 40Q50 31 65 40L65 33Q50 23 35 33Z', LINO) + p('M36 36L64 36', 'none', 'stroke-width="1.6"') + collar(ORO) +
      [40, 50, 60].map((x) => `<circle cx="${x}" cy="${x === 50 ? 90 : 87}" r="3.4" fill="${ORO}"/>`).join(''),
  },
  pelayo: {
    piel: '#e2ab80', ropa: '#8794a8',
    atras: p('M33 46Q32 25 50 25Q68 25 67 46L69 68L31 68Z', '#8a5a2a'),
    delante: barba('#8a5a2a') + flequillo('#8a5a2a') + p('M34 37Q50 29 66 37L66 40Q50 32 34 40Z', ORO) +
      p('M25 79Q50 68 75 79L75 87Q50 77 25 87Z', '#6b4a32') + p('M48 82L52 82L52 87L56 87L56 91L52 91L52 99L48 99L48 91L44 91L44 87L48 87Z', ORO),
    sinBoca: true,
  },
  isabel: {
    piel: '#f0d0b0', ropa: '#a8283a',
    atras: p('M32 46Q30 23 50 23Q70 23 68 46L72 80L28 80Z', LINO),
    delante: p('M36 41Q50 33 64 41L64 36Q50 27 36 36Z', '#b8843a') + p('M37 33L36 20L43 27L50 17L57 27L64 20L63 33Q50 28 37 33Z', ORO) +
      `<circle cx="50" cy="26" r="2.2" fill="${ROJO}"/>` + collar(ORO),
  },
  almogavar: {
    piel: '#d99a6c', ropa: '#8a7a66',
    atras: p('M32 46Q31 26 50 26Q69 26 68 46L72 70L28 70Z', '#5a3a22'),
    delante: p('M35 52Q36 72 50 76Q64 72 65 52Q57 59 50 59Q43 59 35 52Z', '#5a3a22') + p('M34 42Q34 23 50 23Q66 23 66 42Q50 33 34 42Z', '#6b4a32') +
      p('M40 26L44 38M50 24L50 35M60 26L56 38M36 34L64 34', 'none', 'stroke-width="1.4"') + p('M30 78L70 98', 'none', 'stroke="#5a3a22" stroke-width="5"'),
    sinBoca: true,
  },
  capitan: {
    piel: '#e3b089', ropa: '#aab4c4',
    delante: p('M37 53Q38 67 50 69Q62 67 63 53Q57 58 50 58Q43 58 37 53Z', '#4a3a2e') + p('M33 38Q32 22 52 20Q70 20 68 36Q50 30 33 38Z', NEGRO) +
      p('M30 38Q50 30 70 36L70 40Q50 34 30 42Z', NEGRO) + p('M62 22Q72 12 76 24Q70 22 66 28Z', ROJO) + p('M36 74Q50 84 64 74L64 80Q50 90 36 80Z', '#8794a8'),
    sinBoca: true,
  },
  quijote: {
    piel: '#e6bc98', ropa: '#8794a8',
    delante: p('M44 55Q50 52 56 55L58 59Q50 56 42 59Z', '#d8d8de') + p('M46 62L54 62L51 76L49 76Z', '#d8d8de') +
      p('M36 36Q36 16 50 16Q64 16 64 36Z', '#d9b24a') + p('M22 38Q50 28 78 38Q50 44 22 38Z', '#d9b24a') + p('M36 74Q50 84 64 74L64 80Q50 90 36 80Z', '#6f7a8c'),
    sinBoca: true,
  },
  lezo: {
    piel: '#e3b089', ropa: '#2a3f7a',
    atras: p('M33 46Q32 28 50 28Q68 28 67 46L67 60L33 60Z', '#d8d8de'),
    delante: p('M51 42L61 42L60 52L52 52Z', TINTA) + p('M35 37L66 46', 'none') +
      p('M20 38Q50 6 80 38Q50 28 20 38Z', NEGRO) + p('M20 38Q50 28 80 38', 'none', `stroke="${ORO}" stroke-width="3"`) +
      p('M38 72L50 88L62 72', 'none', `stroke="${ORO}" stroke-width="4"`),
  },
  tercio: {
    piel: '#e2ab80', ropa: '#8794a8',
    delante: p('M44 55Q50 52 56 55L58 59Q50 56 42 59Z', '#3a2a20') + p('M47 62L53 62L50 70Z', '#3a2a20') +
      p('M35 38Q35 18 50 16Q65 18 65 38Z', '#aab4c4') + p('M50 16L50 38', 'none') + p('M22 34Q36 44 50 38Q64 44 78 34Q64 36 50 32Q36 36 22 34Z', '#aab4c4') +
      p('M22 76L34 72L78 98L66 102Z', ROJO),
    sinBoca: true,
  },
  agustina: {
    piel: '#ecc4a0', ropa: LINO,
    atras: `<circle cx="50" cy="22" r="8" fill="#3a2a20"/>` + p('M33 46Q32 26 50 26Q68 26 67 46L67 56L33 56Z', '#3a2a20'),
    delante: p('M35 42Q36 28 50 28Q50 36 35 42ZM65 42Q64 28 50 28Q50 36 65 42Z', '#3a2a20') + p('M30 76Q50 90 70 76L66 72Q50 82 34 72Z', ROJO) + p('M46 84L50 96L54 84Z', ROJO),
  },
  juana: {
    piel: '#ecc4a0', ropa: '#aab4c4',
    atras: p('M33 46Q32 26 50 26Q68 26 67 46L67 61L33 61Z', '#7a4a2a'),
    delante: flequillo('#7a4a2a') + p('M38 70Q50 80 62 70L62 77Q50 87 38 77Z', '#8794a8') + p('M50 82L53 87L50 92L47 87Z', ORO),
  },
};

/** Busto del héroe, sin marco, en un lienzo de 100 × 100. */
// Lo que no tiene busto es un barco: este dibujo queda para un barco nuevo que aún no tenga su pintura.
const BARCO = `<g stroke="${TINTA}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round">` +
  p('M50 16V70', 'none') + p('M53 20Q76 40 53 62Z', LINO) + p('M47 28Q30 46 47 62Z', LINO) +
  p('M18 70H82L72 86H28Z', BRONCE) + p('M10 92Q20 86 30 92T50 92T70 92T90 92', 'none', 'stroke="#8fc8ff"') + '</g>';

function busto(h: Heroe): string {
  const b = BUSTOS[h.id];
  if (!b) return BARCO;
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

// Retratos pintados (public/retratos/CREDITOS.md). Ya lo tienen todos: el busto dibujado queda para un héroe nuevo que aún no lo tenga.
const CON_RETRATO = new Set(('aquiles medusa cleopatra anubis odin tomoe ' +
  'viriato trajano dama pelayo isabel almogavar capitan quijote lezo tercio agustina ' +
  'adriano amaterasu arquero arturo atenea cesar cid escudera gengis hefesto hercules isis jinete juana legionario leonidas loki ' +
  'mirmidon momia musashi ninja ragnar ramses samurai templario thor valquiria ' +
  'batu subotai khutulun chamana moctezuma cuauhtemoc jaguar huitzilopochtli quetzalcoatl tezcatlipoca zeus ' +
  'ciro jerjes artemisia inmortal rostam anahita suntzu guanyu mulan wukong nuwa terracota gilgamesh enkidu hammurabi ' +
  'enheduanna ishtar marduk boudica vercingetorix cuchulainn morrigan druida merlin chingshih barbanegra bonny drake grace matasanos ' +
  'balduino godofredo molay ricardo hospitalario guillermo bismarck federico baronrojo hildegarda teutonico constantino belisario justiniano teodora varego ana ivan nevski pedro catalina rasputin ilia ' +
  'lincoln grant sherman tubman brigada eisenhower patton macarthur marine rosie napoleon luis carlomagno richelieu dartagnan tudor enrique nelson wellington nightingale soliman mehmed jenizaro barbarroja derviche abderraman almanzor tariq wallada averroes ' +
  'galicia juncorojo trirreme venganza goldenhind clewbay drakkar naglfar argo dromon barcasolar shtandart zmey').split(' '));

/** De quién es el retrato: una aeronave que aún no tiene el suyo enseña el de su capitán. */
const retratado = (h: Heroe) => (CON_RETRATO.has(h.id) ? h.id : 'capitan' in h ? String(h.capitan) : '');

export const medallonUrl = (h: Heroe) => (retratado(h) ? `retratos/${retratado(h)}-medallon.webp` : url(medallonSvg(h)));
/** El retrato pintado, o el busto dibujado con fondo transparente, para las tarjetas grandes. */
export const retratoUrl = (h: Heroe) => (retratado(h) ? `retratos/${retratado(h)}.webp` : url(svg(busto(h))));

/** Grados de equipamiento, del I al X: nombre y color del aro. El adorno cambia cada tres grados, para no depender solo del color. */
export const GRADOS = [
  ['I', 'Hierro', '#6f7a8c'], ['II', 'Cobre', '#c8703a'], ['III', 'Plata', '#e9eef5'],
  ['IV', 'Turquesa', '#25c2c9'], ['V', 'Lapislázuli', '#2c47c4'], ['VI', 'Amatista', '#cfa3ff'],
  ['VII', 'Púrpura', '#d8358c'], ['VIII', 'Oro', '#f6c42b'], ['IX', 'Oricalco', '#ff7a1a'], ['X', 'Olímpico', '#fff3cf'],
];
/** Aro del grado, para ponerlo encima del medallón: tapa justo su borde. Liso hasta el III, 4 remaches hasta el VI, 8 y filo hasta el IX, y rayos en el X. */
export function aroUrl(grado: number) {
  const aro = (color: string, ancho: number) => `<circle cx="50" cy="50" r="45.5" fill="none" stroke="${color}" stroke-width="${ancho}"/>`;
  const remaches = grado > 9 ? 0 : grado > 6 ? 8 : grado > 3 ? 4 : 0;
  return url(`<svg xmlns="http://www.w3.org/2000/svg" width="272" height="272" viewBox="-3 -3 106 106">${aro(TINTA, 9)}${aro(GRADOS[grado - 1][2], 6)}` +
    (grado > 6 && grado < 10 ? aro(TINTA, 1.4) : '') +
    Array.from({ length: remaches }, (_, i) => `<g transform="rotate(${(i + 0.5) * 360 / remaches} 50 50)"><circle cx="95.5" cy="50" r="4.6" fill="${TINTA}"/><circle cx="95.5" cy="50" r="3" fill="#fff"/></g>`).join('') +
    (grado === 10 ? Array.from({ length: 12 }, (_, i) => `<path d="M50 -1L54.5 7.5H45.5Z" fill="#f6c42b" stroke="${TINTA}" stroke-width="1.2" stroke-linejoin="round" transform="rotate(${i * 30} 50 50)"/>`).join('') : '') +
    '</svg>');
}
