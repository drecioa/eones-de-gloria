// Reglas del combate. Sin dependencia del motor: se prueban con `npm test`.
import { HEROES, afinidad, parteProteccion, type Etiqueta, type Heroe } from './heroes.ts';
import { estadisticas } from './progresion.ts';

// Furia: hace un 30 % más de daño. Marca: recibe un 25 % más. Sigilo: no se le puede elegir mientras quede un compañero a la vista.
export type Efecto = 'provocacion' | 'aturdimiento' | 'veneno' | 'brecha' | 'egida' | 'furia' | 'marca' | 'sigilo';
const NEGATIVOS: Efecto[] = ['aturdimiento', 'veneno', 'brecha', 'marca'], POSITIVOS: Efecto[] = ['provocacion', 'egida', 'furia', 'sigilo'];
const quitar = (u: Unidad, efectos: Efecto[]) => { for (const k of efectos) delete u.efectos[k]; };

export interface Unidad {
  /** Posición en `batalla.unidades`. */
  n: number;
  heroe: Heroe;
  bando: 0 | 1;
  nivel: number;
  /** Grado de equipamiento: la pantalla pinta con él el aro. */
  grado: number;
  lider: boolean;
  vida: number;
  vidaMax: number;
  /** Recibe el daño antes que la vida. Las curaciones no la reponen. */
  proteccion: number;
  proteccionMax: number;
  /** La que da el nivel. Lo que `proteccion` pase de aquí es protección extra, que la pantalla pinta de morado. */
  proteccionBase: number;
  ataque: number;
  defensa: number;
  velocidad: number;
  /** Barra de turno, de 0 a 100. */
  barra: number;
  /** Turnos propios que faltan para volver a usar la especial. */
  recargas: number[];
  /** Probabilidad de crítico. */
  critico: number;
  efectos: Partial<Record<Efecto, number>>;
  /** Talento de un solo uso (Isis, Juana) todavía disponible. */
  unaVez: boolean;
}

export type Evento =
  | { tipo: 'turno'; u: number }
  | { tipo: 'habilidad'; u: number; nombre: string }
  // `vida` y `proteccion` son las del afectado después del evento, para que la pantalla no tenga que recalcularlas.
  | { tipo: 'golpe'; de: number; a: number; cantidad: number; critico: boolean; vida: number; proteccion: number }
  | { tipo: 'veneno'; a: number; cantidad: number; vida: number; proteccion: number }
  | { tipo: 'cura'; a: number; cantidad: number; vida: number }
  | { tipo: 'sacrificio'; a: number; cantidad: number; vida: number }
  | { tipo: 'proteccion'; a: number; cantidad: number; proteccion: number; proteccionMax: number }
  | { tipo: 'efecto'; a: number; efecto: Efecto }
  | { tipo: 'aturdido'; u: number }
  | { tipo: 'resiste'; a: number }
  | { tipo: 'derrota'; a: number }
  | { tipo: 'revive'; a: number; por: number; vida: number }
  | { tipo: 'fin'; ganador: 0 | 1 };

export interface Batalla {
  unidades: Unidad[];
  /** Unidad que espera una decisión, o null entre turnos. */
  activa: Unidad | null;
  ganador: 0 | 1 | null;
  /** Acciones jugadas: marca la fatiga de las curaciones. */
  acciones: number;
  rnd: () => number;
}

export interface Miembro {
  id: string;
  nivel: number;
  /** De 1 a 7. Sin dato, 1. */
  estrellas?: number;
  /** Grado de equipamiento, desde 1. Sin dato, 1. */
  grado?: number;
  /** Huecos del grado actual ya llenos, por tipo de pieza. */
  puestas?: number[];
}

// Las curaciones valen la mitad desde la acción 50 y nada desde la 80, para que dos sanadores no eternicen la batalla.
const FATIGA_MEDIA = 50, FATIGA_TOTAL = 80;

export function crearBatalla(a: Miembro[], b: Miembro[], rnd: () => number = Math.random): Batalla {
  const unidades: Unidad[] = [];
  for (const [bando, equipo] of [a, b].entries()) {
    equipo.forEach((m, i) => {
      const heroe = HEROES[m.id];
      if (!heroe) throw new Error(`Héroe desconocido: ${m.id}`);
      const e = estadisticas(heroe, m);
      unidades.push({
        n: unidades.length, heroe, bando: bando as 0 | 1, nivel: m.nivel, grado: m.grado ?? 1, lider: i === 0,
        vida: e.vida, vidaMax: e.vida, proteccion: e.proteccion, proteccionMax: e.proteccion, proteccionBase: e.proteccion,
        ataque: e.ataque, defensa: e.defensa, velocidad: e.velocidad,
        barra: rnd() * 10, recargas: heroe.especiales.map(() => 0), critico: heroe.id === 'thor' ? 0.25 : 0.1, efectos: {}, unaVez: true,
      });
    });
  }
  const bat: Batalla = { unidades, activa: null, ganador: null, acciones: 0, rnd };
  for (const u of unidades) {
    const lider = unidades.find((x) => x.bando === u.bando && x.lider)!;
    // La habilidad de líder solo llega a quien cumple todo lo que pide (heroes.ts).
    if (afinidad(lider.heroe, u.heroe) === 'toda') {
      if (lider.heroe.id === 'atenea') u.velocidad += 10;
      if (lider.heroe.id === 'cesar') u.ataque *= 1.16;
      if (lider.heroe.id === 'ramses') u.velocidad += 10;
      if (lider.heroe.id === 'arturo') u.defensa += 10;
      if (lider.heroe.id === 'odin') u.ataque *= 1.12;
      if (lider.heroe.id === 'amaterasu') u.critico += 0.08;
      if (lider.heroe.id === 'isabel') { u.ataque *= 1.1; u.velocidad += 5; }
      if (lider.heroe.id === 'trajano') u.vida = u.vidaMax = Math.round(u.vidaMax * 1.15);
      if (lider.heroe.id === 'batu') u.velocidad += 8;
      if (lider.heroe.id === 'moctezuma') u.ataque *= 1.1;
      if (lider.heroe.id === 'zeus') { u.ataque *= 1.1; u.vida = u.vidaMax = Math.round(u.vidaMax * 1.1); }
    }
    if (u.heroe.id === 'odin') u.barra += 50;
    if (u.heroe.id === 'loki') u.efectos.sigilo = 2;
  }
  for (const u of unidades) {
    if (u.heroe.id === 'adriano') for (const x of vivos(bat, u.bando)) x.efectos.egida = 2;
    if (u.heroe.id === 'hefesto') for (const x of vivos(bat, u.bando)) x.proteccion = x.proteccionMax = Math.round(x.proteccionMax * (es(x, 'Deidad') ? 1.3 : 1.2));
    if (u.heroe.id === 'quetzalcoatl') for (const x of vivos(bat, u.bando)) if (es(x, 'Deidad')) x.barra += 15;
  }
  for (const u of unidades) {
    if (u.heroe.id === 'cleopatra') masRapido(vivos(bat, rival(u))).barra -= 50;
  }
  return bat;
}

const rival = (u: Unidad) => (1 - u.bando) as 0 | 1;
export const vivos = (b: Batalla, bando: 0 | 1) => b.unidades.filter((u) => u.bando === bando && u.vida > 0);
const masRapido = (us: Unidad[]) => us.reduce((m, u) => (u.velocidad > m.velocidad ? u : m));
const es = (u: Unidad, etiqueta: Etiqueta) => u.heroe.etiquetas.includes(etiqueta);
/** El aliado recibe la habilidad del líder de su bando, que es ese héroe. Vale aunque el líder haya caído. */
const conLider = (b: Batalla, u: Unidad, id: string) => {
  const lider = b.unidades.find((x) => x.bando === u.bando && x.lider)!.heroe;
  return lider.id === id && afinidad(lider, u.heroe) === 'toda';
};
const masHerido = (us: Unidad[]) => us.reduce((m, x) => (x.vida / x.vidaMax < m.vida / m.vidaMax ? x : m));
const menosVida = (us: Unidad[]) => us.reduce((m, u) => (u.vida < m.vida ? u : m));

/** Curaciones y veneno se miden sobre vida más protección, para que pesen lo mismo en cualquier nivel. */
const aguante = (u: Unidad) => u.vidaMax + u.proteccionMax;
const defensaReal = (u: Unidad) => u.defensa * (u.efectos.egida ? 1.5 : 1) * (u.efectos.brecha ? 0.5 : 1);

/** Enemigos a los que la unidad puede atacar: si alguno provoca, solo esos; si no, los que no están en Sigilo. */
export function objetivos(b: Batalla, u: Unidad): Unidad[] {
  const en = vivos(b, rival(u));
  const provocan = en.filter((e) => e.efectos.provocacion);
  if (provocan.length) return provocan;
  const aLaVista = en.filter((e) => !e.efectos.sigilo);
  return aLaVista.length ? aLaVista : en;
}

/** Orden previsto de los próximos turnos, para mostrarlo en pantalla. */
export function ordenDeTurnos(b: Batalla): Unidad[] {
  return b.unidades.filter((u) => u.vida > 0 && u !== b.activa)
    .sort((x, y) => (100 - x.barra) / x.velocidad - (100 - y.barra) / y.velocidad);
}

/** Regla del enemigo y del botón Auto: la última especial disponible, o el básico, al rival con menos vida. */
export function decidir(b: Batalla, u: Unidad): { habilidad: number; objetivo: Unidad } {
  return { habilidad: u.recargas.lastIndexOf(0) + 1, objetivo: menosVida(objetivos(b, u)) };
}

/** Objetivo que se ofrece al jugador: el enemigo que tenía fijado mientras pueda atacarle; si no, el de `decidir`. */
export const objetivoInicial = (b: Batalla, u: Unidad, fijado: Unidad | null) =>
  fijado && objetivos(b, u).includes(fijado) ? fijado : decidir(b, u).objetivo;

function poner(ev: Evento[], a: Unidad, efecto: Efecto, turnos: number) {
  if (a.vida <= 0 || (efecto === 'aturdimiento' && a.heroe.id === 'quijote')) return;
  // Un efecto repetido no acorta el que ya había.
  a.efectos[efecto] = Math.max(a.efectos[efecto] ?? 0, turnos);
  ev.push({ tipo: 'efecto', a: a.n, efecto });
}

const fatiga = (b: Batalla) => (b.acciones >= FATIGA_TOTAL ? 0 : b.acciones >= FATIGA_MEDIA ? 0.5 : 1);

function curar(b: Batalla, ev: Evento[], a: Unidad, parte: number) {
  const cantidad = Math.min(a.vidaMax - a.vida, Math.round(aguante(a) * parte * fatiga(b)));
  if (cantidad <= 0) return;
  a.vida += cantidad;
  ev.push({ tipo: 'cura', a: a.n, cantidad, vida: a.vida });
}

/** Paga con vida propia, sin pasar por la protección. Nunca mata. */
function sacrificar(ev: Evento[], u: Unidad, parte: number) {
  const cantidad = Math.min(u.vida - 1, Math.round(u.vidaMax * parte));
  if (cantidad <= 0) return;
  u.vida -= cantidad;
  ev.push({ tipo: 'sacrificio', a: u.n, cantidad, vida: u.vida });
}

/** Devuelve una parte de la protección máxima. Con `aumenta`, antes sube la máxima en esa cantidad, hasta el doble de la del nivel. */
function proteger(b: Batalla, ev: Evento[], a: Unidad, parte: number, aumenta = false) {
  if (a.vida <= 0) return;
  const n = Math.round(a.proteccionMax * parte * fatiga(b));
  if (aumenta) a.proteccionMax = Math.min(a.proteccionMax + n, Math.round(a.vidaMax * parteProteccion(a.nivel) * 2));
  const cantidad = Math.min(a.proteccionMax - a.proteccion, n);
  if (cantidad <= 0) return;
  a.proteccion += cantidad;
  ev.push({ tipo: 'proteccion', a: a.n, cantidad, proteccion: a.proteccion, proteccionMax: a.proteccionMax });
}

function herir(b: Batalla, ev: Evento[], a: Unidad, e: Extract<Evento, { tipo: 'golpe' | 'veneno' }>) {
  ev.push(e);
  const absorbe = Math.min(a.proteccion, e.cantidad);
  a.proteccion = e.proteccion = a.proteccion - absorbe;
  a.vida = e.vida = Math.max(0, a.vida - (e.cantidad - absorbe));
  if (a.vida > 0) {
    if (a.heroe.id === 'quijote' && a.unaVez && a.vida < a.vidaMax / 2) { a.unaVez = false; curar(b, ev, a, 0.25); }
    return;
  }
  if (a.heroe.id === 'juana' && a.unaVez) {
    a.unaVez = false;
    a.vida = e.vida = 1;
    ev.push({ tipo: 'resiste', a: a.n });
    return;
  }
  a.efectos = {};
  ev.push({ tipo: 'derrota', a: a.n });
  const isis = vivos(b, a.bando).find((u) => u.heroe.id === 'isis' && u.unaVez);
  if (isis) {
    isis.unaVez = false;
    a.vida = Math.min(a.vidaMax, Math.round(aguante(a) * 0.25));
    a.barra = 0;
    ev.push({ tipo: 'revive', a: a.n, por: isis.n, vida: a.vida });
    return;
  }
  const contrarios = vivos(b, rival(a));
  for (const g of contrarios) {
    if (g.heroe.id === 'gengis') for (const x of contrarios) if (x === g) x.velocidad += 10; else if (es(x, 'Horda de Oro')) x.velocidad += 5;
    if (g.heroe.id === 'anubis') for (const x of contrarios) if (es(x, 'Egipto')) curar(b, ev, x, 0.15);
  }
  if (es(a, 'Nórdicos') && vivos(b, a.bando).some((x) => x.heroe.id === 'valquiria')) for (const x of vivos(b, a.bando)) poner(ev, x, 'furia', 2);
  for (const g of contrarios) if (g.heroe.id === 'pelayo') for (const x of contrarios) if (es(x, 'España')) x.barra += 10;
  for (const x of vivos(b, a.bando)) if (x.heroe.id === 'agustina') poner(ev, x, 'furia', 2);
  for (const g of contrarios) {
    if (conLider(b, g, 'moctezuma')) curar(b, ev, g, 0.08);
    // +1 al que está en su turno: sus efectos se descuentan al acabarlo.
    if (g.heroe.id === 'jaguar') for (const x of contrarios) if (es(x, 'Aztecas')) poner(ev, x, 'egida', x === b.activa ? 3 : 2);
    if (g.heroe.id === 'huitzilopochtli') poner(ev, g, 'furia', g === b.activa ? 3 : 2);
  }
  if (a.heroe.id === 'cid') for (const x of vivos(b, a.bando)) { x.barra += 20; if (es(x, 'Edad Media')) poner(ev, x, 'egida', 2); }
}

function golpear(b: Batalla, ev: Evento[], de: Unidad, a: Unidad, mult: number, esContragolpe = false) {
  const critico = b.rnd() < (de.heroe.id === 'aquiles' ? 0.3 + 0.03 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Grecia')).length : de.critico);
  const cantidad = Math.max(1, Math.round(
    de.ataque * mult * (critico ? 1.5 : 1) * (0.9 + b.rnd() * 0.2) * 100 / (100 + defensaReal(a))
      * (de.heroe.id === 'mirmidon' && de.proteccion > 0 ? 1.2 : 1) * (a.heroe.id === 'adriano' && a.proteccion > 0 ? 0.8 : 1)
      * (de.heroe.id === 'arquero' && a.efectos.brecha ? 1.25 : 1)
      * (critico && a.heroe.id === 'aquiles' ? 1.25 : 1) * (de.heroe.id === 'anubis' && a.vida < a.vidaMax / 2 ? 1.3 : 1)
      * (de.efectos.furia ? 1.3 : 1) * (a.efectos.marca ? 1.25 : 1)
      * (de.heroe.id === 'loki' && de.efectos.sigilo ? 1.3 : 1) * (de.heroe.id === 'ninja' && a.efectos.marca ? 1.35 : 1)
      * (de.heroe.id === 'ragnar' ? 1.4 - 0.4 * de.vida / de.vidaMax : 1)
      * (de.heroe.id === 'viriato' && a.vida / a.vidaMax > de.vida / de.vidaMax ? 1.25 : 1)
      * (de.heroe.id === 'capitan' ? 1 + 0.08 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'España')).length : 1)
      * (a.heroe.id === 'lezo' && a.vida < a.vidaMax / 2 ? 0.7 : 1) * (a.heroe.id === 'tercio' && a.efectos.provocacion ? 0.8 : 1)
      * (es(de, 'Horda de Oro') && a.velocidad < de.velocidad && vivos(b, de.bando).some((x) => x.heroe.id === 'subotai') ? 1.15 : 1)
      * (de.heroe.id === 'cuauhtemoc' ? 1 + 0.1 * b.unidades.filter((x) => x.bando === de.bando && x.vida <= 0).length : 1)
      * (de.heroe.id === 'huitzilopochtli' && es(a, 'Deidad') ? 1.25 : 1)
      * (de.heroe.id === 'templario' ? 1 + 0.08 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Edad Media')).length : 1),
  ));
  herir(b, ev, a, { tipo: 'golpe', de: de.n, a: a.n, cantidad, critico, vida: 0, proteccion: 0 });
  // +1 si golpeó en su propio turno: los efectos se descuentan al acabarlo.
  const propio = de === b.activa ? 1 : 0;
  if (a.heroe.id === 'momia') poner(ev, de, 'veneno', 2 + propio);
  if (a.heroe.id === 'escudera') poner(ev, de, 'marca', 1 + propio);
  if (critico && de.heroe.id === 'thor') poner(ev, de, 'furia', 2 + propio);
  if (critico && de.heroe.id === 'tomoe') de.barra += 20;
  if (a.heroe.id === 'khutulun' && de.vida > 0) de.barra -= 10;
  if (a.vida > 0 && !esContragolpe && de.vida > 0 && (a.heroe.id === 'leonidas' ? b.rnd() < 0.5 : a.heroe.id === 'samurai' && !!a.efectos.provocacion && b.rnd() < 0.5)) {
    ev.push({ tipo: 'habilidad', u: a.n, nombre: a.heroe.talentos[0].nombre });
    // Vuelve contra quien golpeó, salvo que un compañero suyo provoque.
    const validos = objetivos(b, a);
    golpear(b, ev, a, validos.includes(de) ? de : validos[0], a.heroe.basico, true);
  }
}

function comprobarFin(b: Batalla, ev: Evento[]) {
  if (b.ganador !== null) return;
  for (const bando of [0, 1] as const) {
    if (!vivos(b, bando).length) {
      b.ganador = (1 - bando) as 0 | 1;
      b.activa = null;
      ev.push({ tipo: 'fin', ganador: b.ganador });
    }
  }
}

function terminarTurno(b: Batalla, u: Unidad) {
  u.recargas = u.recargas.map((r) => Math.max(0, r - 1));
  for (const k of Object.keys(u.efectos) as Efecto[]) {
    if (--u.efectos[k]! <= 0) delete u.efectos[k];
  }
  b.activa = null;
}

/** Avanza las barras hasta que una unidad puede decidir (queda en `activa`) o la batalla termina. */
export function empezarTurno(b: Batalla): Evento[] {
  const ev: Evento[] = [];
  while (b.ganador === null && !b.activa) {
    const en = b.unidades.filter((u) => u.vida > 0);
    // César puede dejar barras por encima de 100: esas actúan ya, sin retrasar a las demás.
    const dt = Math.max(0, Math.min(...en.map((u) => (100 - u.barra) / u.velocidad)));
    for (const u of en) u.barra += u.velocidad * dt;
    const u = en.reduce((m, x) => (x.barra > m.barra ? x : m));
    u.barra = 0;
    b.acciones++;
    ev.push({ tipo: 'turno', u: u.n });
    if (u.heroe.id === 'hercules') curar(b, ev, u, 0.03);
    if (u.heroe.id === 'legionario') proteger(b, ev, u, 0.1);
    if (u.heroe.id === 'chamana') for (const x of vivos(b, u.bando)) if (x !== u && es(x, 'Horda de Oro')) x.barra += 8;
    if (u.heroe.id === 'dama') { const suyos = vivos(b, u.bando).filter((x) => es(x, 'España')); if (suyos.length) curar(b, ev, masHerido(suyos), 0.05); }
    if (u.efectos.veneno) {
      herir(b, ev, u, { tipo: 'veneno', a: u.n, cantidad: Math.round(aguante(u) * 0.05), vida: 0, proteccion: 0 });
      comprobarFin(b, ev);
    }
    if (u.vida > 0 && u.efectos.aturdimiento) ev.push({ tipo: 'aturdido', u: u.n });
    if (u.vida > 0 && !u.efectos.aturdimiento && b.ganador === null) b.activa = u;
    else terminarTurno(b, u);
  }
  return ev;
}

/** La unidad activa usa su básico (`habilidad` 0) o una de sus especiales (1 es la primera). `objetivo` solo cuenta en ataques a un enemigo. */
export function actuar(b: Batalla, habilidad: number, objetivo: Unidad): Evento[] {
  const u = b.activa;
  if (!u) throw new Error('No hay unidad activa');
  const especial = u.heroe.especiales[habilidad - 1];
  if (habilidad && !especial) throw new Error('Habilidad desconocida');
  if (especial && u.recargas[habilidad - 1] > 0) throw new Error('La habilidad especial está en recarga');
  const ev: Evento[] = [];
  const aliados = vivos(b, u.bando), enemigos = vivos(b, rival(u));
  const aUnEnemigo = !especial || especial.aEnemigo;
  if (aUnEnemigo && !objetivos(b, u).includes(objetivo)) throw new Error('Objetivo no válido');
  if (!especial) {
    golpear(b, ev, u, objetivo, u.heroe.basico);
    if (u.heroe.id === 'medusa') poner(ev, objetivo, 'veneno', 2);
    if (u.heroe.id === 'jinete') u.barra += 15;
    if (conLider(b, u, 'batu')) u.barra += 10;
    if (u.heroe.id === 'almogavar') poner(ev, objetivo, 'brecha', 1);
    if (u.heroe.id === 'musashi') {
      if (objetivo.vida > 0) golpear(b, ev, u, objetivo, u.heroe.basico);
      if (u.recargas[0] > 0) u.recargas[0]--;
    }
  } else {
    ev.push({ tipo: 'habilidad', u: u.n, nombre: especial.nombre });
    // +1: la recarga y los efectos propios se descuentan al acabar este mismo turno.
    u.recargas[habilidad - 1] = especial.recarga + 1;
    if (es(u, 'Deidad')) for (const x of b.unidades) if (x !== u && x.vida > 0 && x.heroe.id === 'tezcatlipoca') x.barra += 10;
    switch (especial.id) {
      case 'atenea':
        for (const x of aliados) { poner(ev, x, 'egida', 2); if (es(x, 'Grecia')) proteger(b, ev, x, 0.15); }
        break;
      case 'atenea1': golpear(b, ev, u, objetivo, 1); poner(ev, objetivo, 'marca', 1); break;
      case 'aquiles': golpear(b, ev, u, objetivo, 2.1); break;
      case 'hercules': poner(ev, u, 'provocacion', 3); curar(b, ev, u, 0.15); break;
      case 'medusa': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'aturdimiento', 1); break;
      case 'isis': for (const x of aliados) curar(b, ev, x, es(x, 'Egipto') ? 0.25 : 0.15); break;
      case 'isis1': for (const x of aliados) { quitar(x, NEGATIVOS); proteger(b, ev, x, 0.15); } break;
      case 'cesar1': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'brecha', 2); for (const e of enemigos) quitar(e, POSITIVOS); break;
      case 'juana1': for (const x of aliados) { curar(b, ev, x, 0.1); proteger(b, ev, x, 0.1); poner(ev, x, 'egida', x === u ? 2 : 1); } break;
      case 'hefesto1': golpear(b, ev, u, objetivo, 1.4); poner(ev, objetivo, 'brecha', 2); break;
      case 'cesar': for (const x of aliados) if (x !== u) x.barra += 30; break;
      case 'gengis': for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, 1.1); break;
      case 'leonidas':
        poner(ev, u, 'provocacion', 3);
        poner(ev, u, 'egida', 3);
        for (const x of aliados) if (x !== u && es(x, 'Grecia')) poner(ev, x, 'egida', 1);
        break;
      case 'cleopatra':
        golpear(b, ev, u, objetivo, aliados.some((x) => x !== u && es(x, 'Egipto')) ? 1.3 : 1);
        poner(ev, objetivo, 'veneno', 3);
        poner(ev, objetivo, 'brecha', 2);
        break;
      case 'hefesto': for (const x of aliados) proteger(b, ev, x, 0.25); break;
      case 'mirmidon': golpear(b, ev, u, objetivo, 1.6); proteger(b, ev, u, 0.3); break;
      case 'adriano': for (const x of aliados) proteger(b, ev, x, es(x, 'Imperio Romano') ? 0.25 : 0.15, true); break;
      case 'legionario':
        poner(ev, u, 'provocacion', 3);
        for (const x of aliados) if (x === u) proteger(b, ev, x, 0.5); else if (es(x, 'Imperio Romano')) proteger(b, ev, x, 0.2);
        break;
      case 'anubis': {
        const envenenado = !!objetivo.efectos.veneno;
        golpear(b, ev, u, objetivo, 1.3);
        poner(ev, objetivo, 'brecha', 2);
        if (envenenado) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      }
      case 'ramses':
        golpear(b, ev, u, objetivo, 1.4);
        for (const e of enemigos) if (e !== objetivo && u.vida > 0) golpear(b, ev, u, e, 0.4);
        break;
      case 'arturo':
        golpear(b, ev, u, objetivo, 1.5);
        for (const x of aliados) if (es(x, 'Edad Media')) poner(ev, x, 'egida', x === u ? 2 : 1);
        break;
      case 'cid': golpear(b, ev, u, objetivo, 1); poner(ev, u, 'provocacion', 3); break;
      case 'momia': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); break;
      case 'arquero': for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, 0.75); break;
      case 'templario':
        golpear(b, ev, u, objetivo, 1.6);
        if (aliados.some((x) => x !== u && es(x, 'Edad Media'))) poner(ev, u, 'egida', 3);
        break;
      case 'jinete': golpear(b, ev, u, objetivo, 1.3); if (objetivo.vida > 0) objetivo.barra -= 30; break;
      case 'odin': golpear(b, ev, u, objetivo, 0.8); poner(ev, objetivo, 'marca', 2); if (objetivo.vida > 0) objetivo.barra -= 20; break;
      case 'odin1': for (const x of aliados) { poner(ev, x, 'furia', x === u ? 3 : 2); if (es(x, 'Nórdicos')) x.barra += 15; } break;
      case 'thor': {
        const marcado = !!objetivo.efectos.marca;
        golpear(b, ev, u, objetivo, 1.6);
        if (marcado) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      }
      case 'thor1': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.75); poner(ev, e, 'brecha', 1); } break;
      case 'loki': golpear(b, ev, u, objetivo, 1.1); quitar(objetivo, POSITIVOS); poner(ev, u, 'sigilo', 3); break;
      case 'valquiria': {
        const herido = masHerido(aliados);
        curar(b, ev, herido, 0.35);
        poner(ev, herido, 'furia', herido === u ? 3 : 2);
        break;
      }
      case 'ragnar': golpear(b, ev, u, objetivo, 1.5); if (objetivo.vida <= 0 && u.vida > 0) u.barra = 100; break;
      case 'ragnar1': for (const e of enemigos) poner(ev, e, 'veneno', 2); break;
      case 'escudera': poner(ev, u, 'provocacion', 3); for (const x of aliados) if (x !== u && es(x, 'Nórdicos')) poner(ev, x, 'egida', 1); break;
      case 'amaterasu': for (const x of aliados) { curar(b, ev, x, 0.12); quitar(x, NEGATIVOS); } break;
      case 'amaterasu1': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.5); quitar(e, POSITIVOS); } break;
      case 'tomoe': golpear(b, ev, u, objetivo, 0.8); if (objetivo.vida > 0 && u.vida > 0) golpear(b, ev, u, objetivo, 0.8); break;
      case 'tomoe1': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'marca', 2); break;
      case 'musashi': golpear(b, ev, u, objetivo, objetivo.vida < objetivo.vidaMax / 2 ? 2.5 : 1.7); break;
      case 'samurai': poner(ev, u, 'provocacion', 3); poner(ev, u, 'furia', 3); break;
      case 'ninja': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'veneno', 2); poner(ev, u, 'sigilo', 3); break;
      case 'viriato': golpear(b, ev, u, objetivo, 1.5); poner(ev, u, 'sigilo', 3); break;
      case 'trajano': for (const x of aliados) { poner(ev, x, 'furia', x === u ? 3 : 2); if (es(x, 'Imperio Romano')) proteger(b, ev, x, 0.2); } break;
      case 'dama': {
        const herido = masHerido(aliados);
        curar(b, ev, herido, 0.3);
        if (es(herido, 'España')) quitar(herido, NEGATIVOS);
        break;
      }
      case 'pelayo': poner(ev, u, 'provocacion', 3); poner(ev, masRapido(enemigos), 'aturdimiento', 1); break;
      case 'isabel': {
        const otros = aliados.filter((x) => x !== u);
        if (!otros.length) break;
        const mejor = otros.reduce((m, x) => (x.ataque > m.ataque ? x : m));
        poner(ev, mejor, 'furia', 2);
        mejor.barra = 100;
        break;
      }
      case 'isabel1': for (const e of enemigos) poner(ev, e, 'marca', 2); break;
      case 'almogavar': golpear(b, ev, u, objetivo, 1.5); poner(ev, u, 'furia', 3); break;
      case 'capitan': {
        const abierto = !!(objetivo.efectos.brecha || objetivo.efectos.marca);
        golpear(b, ev, u, objetivo, 1.7);
        if (abierto) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      }
      case 'capitan1': for (const x of aliados) if (x !== u) x.recargas = x.recargas.map((r) => Math.max(0, r - (es(x, 'España') ? 2 : 1))); break;
      case 'quijote': golpear(b, ev, u, objetivo, objetivo.efectos.provocacion ? 2.6 : 2); break;
      case 'lezo': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.7); if (e.vida > 0) e.barra -= 15; } break;
      case 'tercio': poner(ev, u, 'provocacion', 3); for (const x of aliados) if (x !== u && es(x, 'Edad Moderna')) poner(ev, x, 'egida', 1); break;
      case 'agustina': golpear(b, ev, u, objetivo, 1.5); if (objetivo.vida < objetivo.vidaMax / 2) poner(ev, objetivo, 'aturdimiento', 1); break;
      case 'batu': for (const x of aliados) { x.barra += 15; if (es(x, 'Horda de Oro')) poner(ev, x, 'furia', x === u ? 3 : 2); } break;
      case 'subotai': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.6); if (e.velocidad < u.velocidad) poner(ev, e, 'brecha', 1); } break;
      case 'khutulun': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); for (const x of aliados) if (x === u) x.barra += 30; else if (es(x, 'Horda de Oro')) x.barra += 10; break;
      case 'chamana': { const herido = masHerido(aliados); curar(b, ev, herido, 0.35); herido.barra += 20; break; }
      case 'moctezuma':
        sacrificar(ev, u, 0.1);
        for (const x of aliados) { if (x !== u) x.barra += 20; if (es(x, 'Aztecas')) poner(ev, x, 'furia', x === u ? 3 : 2); }
        break;
      case 'cuauhtemoc': golpear(b, ev, u, objetivo, 1.6); if (objetivo.vida <= 0) curar(b, ev, u, 0.2); break;
      case 'jaguar': poner(ev, u, 'provocacion', 3); poner(ev, enemigos.reduce((m, x) => (x.ataque > m.ataque ? x : m)), 'marca', 2); break;
      case 'huitzilopochtli': sacrificar(ev, u, 0.1); golpear(b, ev, u, objetivo, 1.9); break;
      case 'quetzalcoatl': sacrificar(ev, u, 0.1); for (const x of aliados) if (x !== u) curar(b, ev, x, 0.15); break;
      case 'quetzalcoatl1': for (const x of aliados) { x.barra += 10; if (es(x, 'Deidad')) poner(ev, x, 'egida', x === u ? 3 : 2); } break;
      case 'tezcatlipoca':
        golpear(b, ev, u, objetivo, 1.2);
        // +1 a lo robado: sus efectos se descuentan al acabar este mismo turno.
        if (u.vida > 0) for (const k of POSITIVOS) if (objetivo.efectos[k]) { poner(ev, u, k, objetivo.efectos[k]! + 1); delete objetivo.efectos[k]; }
        break;
      case 'zeus': golpear(b, ev, u, objetivo, 1.6); poner(ev, objetivo, 'marca', 2); break;
      case 'zeus1': {
        const mult = 0.6 + 0.1 * aliados.filter((x) => x !== u && es(x, 'Deidad')).length;
        for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, mult);
        break;
      }
      case 'juana': {
        const herido = masHerido(aliados);
        curar(b, ev, herido, 0.35);
        quitar(herido, NEGATIVOS);
        for (const x of aliados) if (x !== herido && es(x, 'Edad Media')) curar(b, ev, x, 0.15);
        break;
      }
    }
  }
  terminarTurno(b, u);
  comprobarFin(b, ev);
  return ev;
}

/** Juega la batalla entera en automático. Para pruebas y para la simulación de equilibrio. */
export function batallaAutomatica(b: Batalla): Batalla {
  for (empezarTurno(b); b.activa; empezarTurno(b)) {
    const d = decidir(b, b.activa);
    actuar(b, d.habilidad, d.objetivo);
  }
  return b;
}
