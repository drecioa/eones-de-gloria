// Reglas de la batalla aérea, sin nada de pantalla. El estado es un objeto plano: así `decidir` puede copiarlo para probar cada jugada.

export const K = {
  altura: { '-2': 0.7, '-1': 0.85, 0: 1, 1: 1.15, 2: 1.3 }, // daño según las alturas de ventaja
  picado: 1.7, recargaPicado: 2,
  remontar: 50,        // medidor de turno que conserva quien remonta
  barrena: 50,         // medidor que pierde quien entra en barrena sin altura que perder
  rayo: 0.12,          // parte de la vida máxima que quita la tormenta en las nubes
  sol: 0.5,            // daño que le queda a quien ataca hacia arriba con el sol de cara
  calma: 6, dura: 5,   // turnos de calma y de cada cambio del cielo
  maxTurnos: 200,
};
/** Altura de salida de cada puesto: el primero en el centro, uno por arriba, otro por abajo y el último detrás. */
const SALIDA = [1, 2, 0, 1];
export const ALTURAS = ['Rasante', 'Cielo', 'Nubes'];
export const CIELOS = [
  { id: 'tormenta', nombre: 'Tormenta', texto: `Quien empiece su turno en las nubes pierde un ${K.rayo * 100}% de su vida` },
  { id: 'termica', nombre: 'Corriente ascendente', texto: 'Remontar no gasta el turno' },
  { id: 'sol', nombre: 'Sol de cara', texto: 'Atacar hacia arriba hace la mitad de daño' },
];

const u = (id, nombre, montura, vida, prot, ataque, vel, basica, especial, sinPicado) => ({ id, nombre, montura, vida, prot, ataque, vel, basica, especial, sinPicado });
const FICHAS = [
  [
    u('baron', 'Barón Rojo', 'Triplano', 900, 450, 270, 124, 'Ráfaga', { tipo: 'immelmann', nombre: 'Giro Immelmann', recarga: 3, texto: 'Ataca con un 120% de daño y sube una altura' }),
    u('odin', 'Odín', 'Sleipnir', 1050, 500, 220, 116, 'Gungnir', { tipo: 'galope', nombre: 'Galope de Sleipnir', recarga: 3, texto: 'Odín y el aliado que vuele más bajo suben una altura' }),
    u('lincoln', 'Lincoln', 'Globo', 1400, 700, 180, 102, 'Fusilería', { tipo: 'lastre', nombre: 'Soltar lastre', recarga: 3, texto: 'Sube una altura, recupera un 30% de protección y provoca hasta su próximo turno' }, true),
    u('wukong', 'Sun Wukong', 'Nube voladora', 950, 450, 230, 121, 'Bastón', { tipo: 'baston', nombre: 'Bastón de los mares', recarga: 3, texto: 'Ataca y hace caer una altura al enemigo' }),
  ],
  [
    u('thor', 'Thor', 'Carro de machos cabríos', 950, 450, 265, 118, 'Mjölnir', { tipo: 'trueno', nombre: 'Trueno', recarga: 3, texto: 'Ataca con un 120% de daño y quita un 40% de medidor de turno' }),
    u('rostam', 'Rostam', 'Simurgh', 1000, 450, 215, 119, 'Flecha', { tipo: 'cura', nombre: 'Pluma del Simurgh', recarga: 3, texto: 'Cura un 35% de vida al aliado más herido' }),
    u('eisenhower', 'Eisenhower', 'Bombardero B-17', 1400, 700, 185, 100, 'Torretas', { tipo: 'bombardeo', nombre: 'Bombardeo', recarga: 3, texto: 'Ataca a todos los enemigos que vuelen más bajo que él' }, true),
    u('abderraman', 'Abderramán III', 'Planeador de Ibn Firnás', 950, 450, 225, 122, 'Dardos', { tipo: 'viento', nombre: 'Viento de la sierra', recarga: 4, texto: 'Todos los enemigos que estén en las nubes caen una altura' }),
  ],
];

export const nueva = (semilla) => ({
  semilla, turno: 0, activa: null, extra: 0,
  unidades: FICHAS.flatMap((lado, bando) => lado.map((f, puesto) => ({ ...f, bando, puesto, n: bando * 4 + puesto, vidaMax: f.vida, protMax: f.prot, alt: SALIDA[puesto], barra: 0, recEspecial: 0, recPicado: 0, provoca: 0 }))),
});
const azar = (b) => (b.semilla = (b.semilla * 48271) % 2147483647) / 2147483647;
export const vivos = (b, bando) => b.unidades.filter((x) => x.vida > 0 && x.bando === bando);
/** 0 si gana el jugador, 1 si pierde, null si sigue. Al agotar los turnos se pierde. */
export const ganador = (b) => (!vivos(b, 1).length ? 0 : !vivos(b, 0).length || b.turno >= K.maxTurnos ? 1 : null);
/** Qué cielo hay en el turno `t`, cuál viene (o está) y cuántos turnos faltan para que cambie. */
export function cielo(t) {
  const ciclo = K.calma + K.dura, fase = t % ciclo, c = CIELOS[Math.floor(t / ciclo) % CIELOS.length], activo = fase >= K.calma;
  return { ...c, activo, faltan: (activo ? ciclo : K.calma) - fase };
}
const hay = (b, id) => { const c = cielo(b.turno); return c.activo && c.id === id; };

/** Provocar obliga a atacar a quien provoca. */
export function objetivos(b, x) {
  const r = vivos(b, 1 - x.bando), p = r.filter((y) => y.provoca);
  return p.length ? p : r;
}
export const factor = (b, x, y) => K.altura[x.alt - y.alt] * (x.alt < y.alt && hay(b, 'sol') ? K.sol : 1);
const masBajo = (b, x) => vivos(b, x.bando).filter((y) => y !== x && y.alt < 2).sort((p, q) => p.alt - q.alt || p.puesto - q.puesto)[0];
const masHerido = (b, x) => vivos(b, x.bando).sort((p, q) => p.vida / p.vidaMax - q.vida / q.vidaMax)[0];

/** Por qué no se puede usar una acción ahora, o '' si se puede. */
export function impide(b, x, accion) {
  if (accion === 'remontar') return x.alt === 2 ? 'Ya estás en las nubes' : '';
  if (accion === 'picado') return x.sinPicado ? 'No puede picar' : x.recPicado ? `Recarga: ${x.recPicado}` : x.alt === 0 ? 'Necesitas altura' : '';
  if (accion !== 'especial') return '';
  if (x.recEspecial) return `Recarga: ${x.recEspecial}`;
  const t = x.especial.tipo;
  if (t === 'galope' && x.alt === 2 && !masBajo(b, x)) return 'Ya estáis arriba';
  if (t === 'cura' && masHerido(b, x).vida === masHerido(b, x).vidaMax) return 'Nadie está herido';
  if (t === 'bombardeo' && !vivos(b, 1 - x.bando).some((y) => y.alt < x.alt)) return 'Nadie vuela más bajo';
  if (t === 'viento' && !vivos(b, 1 - x.bando).some((y) => y.alt === 2)) return 'Nadie en las nubes';
  return '';
}
const APUNTA = ['immelmann', 'baston', 'trueno'];
/** Si la acción va contra el enemigo elegido. */
export const apunta = (x, accion) => accion === 'basica' || accion === 'picado' || (accion === 'especial' && APUNTA.includes(x.especial.tipo));
const MULT = { basica: 1, picado: K.picado, immelmann: 1.2, baston: 1, trueno: 1.2 };
/** Daño esperado, sin el azar, contra un objetivo. */
export const estima = (b, x, accion, y) => Math.round(x.ataque * MULT[accion === 'especial' ? x.especial.tipo : accion] * factor(b, x, y));

function mover(ev, x, d, causa) {
  const alt = Math.min(2, Math.max(0, x.alt + d));
  if (alt === x.alt || x.vida <= 0) return;
  x.alt = alt; ev.push({ t: 'altura', a: x.n, alt, causa });
}
function herir(ev, x, puntos, resto) {
  const habia = x.prot, aProt = Math.min(x.prot, puntos);
  x.prot -= aProt; x.vida = Math.max(0, x.vida - (puntos - aProt));
  ev.push({ ...resto, a: x.n, puntos, vida: x.vida, prot: x.prot });
  if (!x.vida) { x.provoca = 0; ev.push({ t: 'cae', a: x.n }); }
  else if (habia && !x.prot) {
    if (x.alt) mover(ev, x, -1, 'barrena');
    else { x.barra = Math.max(0, x.barra - K.barrena); ev.push({ t: 'aturde', a: x.n }); }
  }
}
function golpe(b, ev, x, y, mult) {
  const f = factor(b, x, y);
  herir(ev, y, Math.round(x.ataque * mult * f * (0.95 + 0.1 * azar(b))), { t: 'golpe', de: x.n, f });
}

/** Pasa al siguiente turno: deja a quien le toca en `activa`. Devuelve los sucesos (rayos) de empezar. */
export function siguiente(b) {
  const ev = [];
  do {
    const v = b.unidades.filter((x) => x.vida > 0), falta = (x) => (100 - x.barra) / x.vel;
    const x = v.reduce((p, q) => (falta(q) < falta(p) ? q : p)), dt = Math.max(0, falta(x));
    for (const y of v) y.barra += y.vel * dt;
    b.activa = x.n; b.turno++;
    x.provoca = Math.max(0, x.provoca - 1);
    if (x.alt === 2 && hay(b, 'tormenta')) herir(ev, x, Math.round(x.vidaMax * K.rayo), { t: 'rayo' });
  } while (b.unidades[b.activa].vida <= 0 && ganador(b) === null);
  return ev;
}
/** Hace la acción de la unidad activa y devuelve los sucesos, en orden. */
export function actuar(b, accion, objetivo) {
  const x = b.unidades[b.activa], y = b.unidades[objetivo], ev = [];
  if (impide(b, x, accion) || (apunta(x, accion) && !objetivos(b, x).includes(y))) throw new Error(`Jugada no válida: ${x.id} ${accion} ${objetivo}`);
  x.recPicado = Math.max(0, x.recPicado - 1); x.recEspecial = Math.max(0, x.recEspecial - 1);
  x.barra = 0;
  if (accion === 'basica') golpe(b, ev, x, y, 1);
  else if (accion === 'remontar') { mover(ev, x, 1, 'remonta'); x.barra = hay(b, 'termica') ? 100.01 : K.remontar; }
  else if (accion === 'picado') { golpe(b, ev, x, y, K.picado); mover(ev, x, -1, 'pica'); x.recPicado = K.recargaPicado; }
  else {
    const e = x.especial, rivales = vivos(b, 1 - x.bando);
    x.recEspecial = e.recarga;
    if (APUNTA.includes(e.tipo)) golpe(b, ev, x, y, MULT[e.tipo]);
    if (e.tipo === 'immelmann') mover(ev, x, 1, 'remonta');
    if (e.tipo === 'baston') mover(ev, y, -1, 'empuja');
    if (e.tipo === 'trueno' && y.vida) { y.barra = Math.max(0, y.barra - 40); ev.push({ t: 'aturde', a: y.n }); }
    if (e.tipo === 'galope') { const z = masBajo(b, x); mover(ev, x, 1, 'remonta'); if (z) mover(ev, z, 1, 'remonta'); }
    if (e.tipo === 'lastre') { mover(ev, x, 1, 'remonta'); x.prot = Math.min(x.protMax, x.prot + Math.round(x.protMax * 0.3)); x.provoca = 1; ev.push({ t: 'provoca', a: x.n, vida: x.vida, prot: x.prot }); }
    if (e.tipo === 'cura') { const z = masHerido(b, x), antes = z.vida; z.vida = Math.min(z.vidaMax, z.vida + Math.round(z.vidaMax * 0.35)); ev.push({ t: 'cura', a: z.n, puntos: z.vida - antes, vida: z.vida, prot: z.prot }); }
    if (e.tipo === 'bombardeo') for (const z of rivales) if (z.alt < x.alt) golpe(b, ev, x, z, 0.85);
    if (e.tipo === 'viento') for (const z of rivales) if (z.alt === 2) mover(ev, z, -1, 'empuja');
  }
  return ev;
}

export const ACCIONES = ['basica', 'picado', 'especial', 'remontar'];
export const jugadas = (b, x) => ACCIONES.filter((a) => !impide(b, x, a)).flatMap((a) => (apunta(x, a) ? objetivos(b, x).map((y) => [a, y.n]) : [[a, null]]));
/** Lo buena que es la situación para un bando. `valorAltura` es lo que estima cada altura, en vidas enteras. */
function valora(b, bando, valorAltura) {
  const c = cielo(b.turno + 1), tormenta = c.id === 'tormenta' && (c.activo || c.faltan <= 2);
  let s = 0;
  for (const x of b.unidades) if (x.vida > 0) {
    const v = 0.7 + (x.vida + x.prot) / (x.vidaMax + x.protMax) + valorAltura * (tormenta && x.alt === 2 ? 0 : x.alt) + x.barra * 0.0012 - (x.recEspecial + x.recPicado) * 0.004;
    s += x.bando === bando ? v : -v;
  }
  return s;
}
/** Prueba cada jugada en una copia y se queda con la mejor. La usan el rival y el botón Auto. */
export function decidir(b, valorAltura = 0.12) {
  const x = b.unidades[b.activa];
  let mejor = null, nota = -Infinity;
  for (const j of jugadas(b, x)) {
    const c = structuredClone(b); actuar(c, ...j);
    const v = valora(c, x.bando, valorAltura);
    if (v > nota) { nota = v; mejor = j; }
  }
  return mejor;
}
