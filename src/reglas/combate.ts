// Reglas del combate. Sin dependencia del motor: se prueban con `npm test`.
import { HEROES, parteProteccion, type Etiqueta, type Heroe } from './heroes.ts';
import { estadisticas } from './progresion.ts';

export type Efecto = 'provocacion' | 'aturdimiento' | 'veneno' | 'brecha' | 'egida';
const NEGATIVOS: Efecto[] = ['aturdimiento', 'veneno', 'brecha'];

export interface Unidad {
  /** Posición en `batalla.unidades`. */
  n: number;
  heroe: Heroe;
  bando: 0 | 1;
  nivel: number;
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
  recarga: number;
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
        n: unidades.length, heroe, bando: bando as 0 | 1, nivel: m.nivel, lider: i === 0,
        vida: e.vida, vidaMax: e.vida, proteccion: e.proteccion, proteccionMax: e.proteccion, proteccionBase: e.proteccion,
        ataque: e.ataque, defensa: e.defensa, velocidad: e.velocidad,
        barra: rnd() * 10, recarga: 0, efectos: {}, unaVez: true,
      });
    });
  }
  const bat: Batalla = { unidades, activa: null, ganador: null, acciones: 0, rnd };
  for (const u of unidades) {
    const lider = unidades.find((x) => x.bando === u.bando && x.lider)!;
    if (lider.heroe.id === 'atenea' && u.heroe.bando === 'Mitología') u.velocidad += 10;
    if (lider.heroe.id === 'cesar' && u.heroe.bando === 'Historia') u.ataque *= 1.16;
    if (lider.heroe.id === 'ramses' && es(u, 'Egipto')) u.velocidad += 10;
    if (lider.heroe.id === 'arturo' && es(u, 'Edad Media')) u.defensa += 15;
  }
  for (const u of unidades) {
    if (u.heroe.id === 'hefesto') for (const x of vivos(bat, u.bando)) x.proteccion = x.proteccionMax = Math.round(x.proteccionMax * 1.2);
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
const menosVida = (us: Unidad[]) => us.reduce((m, u) => (u.vida < m.vida ? u : m));

/** Curaciones y veneno se miden sobre vida más protección, para que pesen lo mismo en cualquier nivel. */
const aguante = (u: Unidad) => u.vidaMax + u.proteccionMax;
const defensaReal = (u: Unidad) => u.defensa * (u.efectos.egida ? 1.5 : 1) * (u.efectos.brecha ? 0.5 : 1);

/** Enemigos a los que la unidad puede atacar: si alguno provoca, solo esos. */
export function objetivos(b: Batalla, u: Unidad): Unidad[] {
  const en = vivos(b, rival(u));
  const provocan = en.filter((e) => e.efectos.provocacion);
  return provocan.length ? provocan : en;
}

/** Orden previsto de los próximos turnos, para mostrarlo en pantalla. */
export function ordenDeTurnos(b: Batalla): Unidad[] {
  return b.unidades.filter((u) => u.vida > 0 && u !== b.activa)
    .sort((x, y) => (100 - x.barra) / x.velocidad - (100 - y.barra) / y.velocidad);
}

/** Regla del enemigo y del botón Auto: especial en cuanto se puede, al rival con menos vida. */
export function decidir(b: Batalla, u: Unidad): { especial: boolean; objetivo: Unidad } {
  return { especial: u.recarga === 0, objetivo: menosVida(objetivos(b, u)) };
}

/** Objetivo que se ofrece al jugador: el enemigo que tenía fijado mientras pueda atacarle; si no, el de `decidir`. */
export const objetivoInicial = (b: Batalla, u: Unidad, fijado: Unidad | null) =>
  fijado && objetivos(b, u).includes(fijado) ? fijado : decidir(b, u).objetivo;

function poner(ev: Evento[], a: Unidad, efecto: Efecto, turnos: number) {
  if (a.vida <= 0) return;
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
  if (a.vida > 0) return;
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
    if (g.heroe.id === 'gengis') for (const x of contrarios) if (x === g) x.velocidad += 10; else if (es(x, 'Edad Media')) x.velocidad += 5;
    if (g.heroe.id === 'anubis') for (const x of contrarios) if (es(x, 'Egipto')) curar(b, ev, x, 0.1);
  }
  if (a.heroe.id === 'cid') for (const x of vivos(b, a.bando)) { x.barra += 20; if (es(x, 'Edad Media')) poner(ev, x, 'egida', 2); }
}

function golpear(b: Batalla, ev: Evento[], de: Unidad, a: Unidad, mult: number, esContragolpe = false) {
  const critico = b.rnd() < (de.heroe.id === 'aquiles' ? 0.3 + 0.03 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Grecia')).length : 0.1);
  const cantidad = Math.max(1, Math.round(
    de.ataque * mult * (critico ? 1.5 : 1) * (0.9 + b.rnd() * 0.2) * 100 / (100 + defensaReal(a))
      * (de.heroe.id === 'mirmidon' && de.proteccion > 0 ? 1.2 : 1) * (a.heroe.id === 'adriano' && a.proteccion > 0 ? 0.8 : 1)
      * (de.heroe.id === 'arquero' && a.efectos.brecha ? 1.25 : 1)
      * (de.heroe.id === 'templario' ? 1 + 0.08 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Edad Media')).length : 1),
  ));
  herir(b, ev, a, { tipo: 'golpe', de: de.n, a: a.n, cantidad, critico, vida: 0, proteccion: 0 });
  // +1 si golpeó en su propio turno: los efectos se descuentan al acabarlo.
  if (a.heroe.id === 'momia') poner(ev, de, 'veneno', de === b.activa ? 3 : 2);
  if (a.vida > 0 && a.heroe.id === 'leonidas' && !esContragolpe && de.vida > 0 && b.rnd() < 0.5) {
    ev.push({ tipo: 'habilidad', u: a.n, nombre: a.heroe.talento.nombre });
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
  if (u.recarga > 0) u.recarga--;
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

/** La unidad activa usa su básico o su especial. `objetivo` solo cuenta en ataques a un enemigo. */
export function actuar(b: Batalla, especial: boolean, objetivo: Unidad): Evento[] {
  const u = b.activa;
  if (!u) throw new Error('No hay unidad activa');
  if (especial && u.recarga > 0) throw new Error('La habilidad especial está en recarga');
  const ev: Evento[] = [];
  const aliados = vivos(b, u.bando), enemigos = vivos(b, rival(u));
  const aUnEnemigo = !especial || u.heroe.especial.aEnemigo;
  if (aUnEnemigo && !objetivos(b, u).includes(objetivo)) throw new Error('Objetivo no válido');
  if (!especial) {
    golpear(b, ev, u, objetivo, u.heroe.basico);
    if (u.heroe.id === 'medusa') poner(ev, objetivo, 'veneno', 2);
    if (u.heroe.id === 'jinete') u.barra += 15;
  } else {
    ev.push({ tipo: 'habilidad', u: u.n, nombre: u.heroe.especial.nombre });
    // +1: la recarga y los efectos propios se descuentan al acabar este mismo turno.
    u.recarga = u.heroe.especial.recarga + 1;
    switch (u.heroe.id) {
      case 'atenea':
        for (const x of aliados) { poner(ev, x, 'egida', 2); if (es(x, 'Grecia')) proteger(b, ev, x, 0.15); }
        break;
      case 'aquiles': golpear(b, ev, u, objetivo, 2.2); break;
      case 'hercules': poner(ev, u, 'provocacion', 3); curar(b, ev, u, 0.15); break;
      case 'medusa': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'aturdimiento', 1); break;
      case 'isis': for (const x of aliados) curar(b, ev, x, es(x, 'Egipto') ? 0.25 : 0.15); break;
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
      case 'arquero': for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, 0.65); break;
      case 'templario':
        golpear(b, ev, u, objetivo, 1.6);
        if (aliados.some((x) => x !== u && es(x, 'Edad Media'))) poner(ev, u, 'egida', 3);
        break;
      case 'jinete': golpear(b, ev, u, objetivo, 1.3); if (objetivo.vida > 0) objetivo.barra -= 30; break;
      case 'juana': {
        const herido = aliados.reduce((m, x) => (x.vida / x.vidaMax < m.vida / m.vidaMax ? x : m));
        curar(b, ev, herido, 0.35);
        for (const k of NEGATIVOS) delete herido.efectos[k];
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
    actuar(b, d.especial, d.objetivo);
  }
  return b;
}
