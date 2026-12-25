// Reglas del combate. Sin dependencia del motor: se prueban con `npm test`.
import { BARCOS, EN_LINEA } from './barcos.ts';
import { HEROES, afinidad, parteProteccion, potenciaHabilidad, recargaReal, type Etiqueta, type Heroe } from './heroes.ts';
import { estadisticas } from './progresion.ts';

// Furia: hace un 30 % más de daño. Marca: recibe un 25 % más. Sigilo: no se le puede elegir mientras quede un compañero a la vista.
// Frenesí: su número no son turnos sino veces acumuladas, cada una un 6 % más de daño. No caduca ni se puede quitar o robar.
export type Efecto = 'provocacion' | 'aturdimiento' | 'veneno' | 'brecha' | 'egida' | 'furia' | 'marca' | 'sigilo' | 'frenesi';
export const FRENESI_MAX = 5;
export const NEGATIVOS: Efecto[] = ['aturdimiento', 'veneno', 'brecha', 'marca'], POSITIVOS: Efecto[] = ['provocacion', 'egida', 'furia', 'sigilo'];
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
  /** Niveles de sus habilidades, como en `Miembro`. */
  habilidades: number[];
  efectos: Partial<Record<Efecto, number>>;
  /** Talento de un solo uso (Isis, Juana) todavía disponible. */
  unaVez: boolean;
  /** Con Lincoln de líder: los efectos negativos le duran un turno menos. */
  firme?: true;
  /** Solo en las batallas navales. El buque insignia tiene turnos, pero no es blanco de nada; el de la reserva no juega hasta que entra de refuerzo. */
  puesto?: 'insignia' | 'reserva';
}

export type Evento =
  | { tipo: 'turno'; u: number }
  | { tipo: 'habilidad'; u: number; nombre: string }
  // `vida` y `proteccion` son las del afectado después del evento, para que la pantalla no tenga que recalcularlas.
  /** `reflejo`: daño sin ataque, el devuelto por los de Gilgamesh o la metralla de los de Eisenhower. `de` lo hace y nadie se mueve. */
  | { tipo: 'golpe'; de: number; a: number; cantidad: number; critico: boolean; vida: number; proteccion: number; reflejo?: true }
  | { tipo: 'veneno'; a: number; cantidad: number; vida: number; proteccion: number }
  | { tipo: 'cura'; a: number; cantidad: number; vida: number }
  | { tipo: 'sacrificio'; a: number; cantidad: number; vida: number }
  | { tipo: 'proteccion'; a: number; cantidad: number; proteccion: number; proteccionMax: number }
  | { tipo: 'efecto'; a: number; efecto: Efecto }
  | { tipo: 'aturdido'; u: number }
  | { tipo: 'resiste'; a: number }
  | { tipo: 'derrota'; a: number }
  | { tipo: 'revive'; a: number; por: number; vida: number }
  | { tipo: 'refuerzo'; a: number }
  | { tipo: 'fin'; ganador: 0 | 1 };

export interface Batalla {
  unidades: Unidad[];
  /** Unidad que espera una decisión, o null entre turnos. */
  activa: Unidad | null;
  ganador: 0 | 1 | null;
  /** Acciones jugadas: marca la fatiga de las curaciones. */
  acciones: number;
  rnd: () => number;
  /** Quién usa una habilidad ahora mismo y cuánto la refuerza su nivel: multiplica sus golpes y lo que cura y protege. */
  actor: Unidad | null;
  potencia: number;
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
  /** Nivel de cada habilidad, de 0 a 7: la básica, las especiales y las pasivas, en ese orden. La que falta está a 0. */
  habilidades?: number[];
}

// Las curaciones valen la mitad desde la acción 50 y nada desde la 80, para que dos sanadores no eternicen la batalla.
const FATIGA_MEDIA = 50, FATIGA_TOTAL = 80;

export function crearBatalla(a: Miembro[], b: Miembro[], rnd: () => number = Math.random): Batalla {
  const unidades: Unidad[] = [];
  for (const [bando, equipo] of [a, b].entries()) {
    equipo.forEach((m, i) => {
      // Una flota: el buque insignia, los barcos en línea y la reserva (barcos.ts).
      const nave = BARCOS[m.id], heroe = HEROES[m.id] ?? nave;
      if (!heroe) throw new Error(`Héroe desconocido: ${m.id}`);
      if (nave && !!nave.insignia !== (i === 0)) throw new Error('El buque insignia va el primero de la flota, y solo él');
      const e = estadisticas(heroe, m);
      unidades.push({
        n: unidades.length, heroe, bando: bando as 0 | 1, nivel: m.nivel, grado: m.grado ?? 1, lider: i === 0,
        vida: e.vida, vidaMax: e.vida, proteccion: e.proteccion, proteccionMax: e.proteccion, proteccionBase: e.proteccion,
        ataque: e.ataque, defensa: e.defensa, velocidad: e.velocidad,
        barra: rnd() * 10, recargas: heroe.especiales.map((e) => (e.definitiva ? e.recarga : 0)), critico: heroe.id === 'thor' ? 0.25 : ['bonny', 'ricardo', 'patton'].includes(heroe.id) ? 0.2 : 0.1, efectos: {}, unaVez: true, habilidades: m.habilidades ?? [],
        ...(nave && (i === 0 ? { puesto: 'insignia' as const } : i > EN_LINEA && { puesto: 'reserva' as const })),
      });
    });
  }
  const bat: Batalla = { unidades, activa: null, ganador: null, acciones: 0, rnd, actor: null, potencia: 1 };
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
      if (lider.heroe.id === 'gilgamesh') u.ataque *= 1.1;
      if (lider.heroe.id === 'chingshih') u.ataque *= 1.1;
      if (['ciro', 'balduino', 'ivan', 'soliman'].includes(lider.heroe.id)) u.vida = u.vidaMax = Math.round(u.vidaMax * 1.1);
      if (lider.heroe.id === 'guillermo' || lider.heroe.id === 'tudor') u.ataque *= 1.1;
      if (lider.heroe.id === 'eisenhower') u.ataque *= 1.15;
      if (lider.heroe.id === 'lincoln') u.firme = true;
      if (lider.heroe.id === 'constantino') { u.ataque *= 1.1; if (es(u, 'Bizantinos')) u.vida = u.vidaMax = Math.round(u.vidaMax * 1.1); }
      if (lider.heroe.id === 'galicia') u.vida = u.vidaMax = Math.round(u.vidaMax * 1.15);
      if (lider.heroe.id === 'juncorojo') u.ataque *= 1.1;
      if (lider.heroe.id === 'trirreme') u.velocidad += 12;
    }
    if (u.heroe.id === 'merlin') lider.barra += 50;
    if (u.heroe.id === 'odin') u.barra += 50;
    if (u.heroe.id === 'loki') u.efectos.sigilo = 2;
  }
  for (const u of unidades) {
    if (u.heroe.id === 'adriano') for (const x of vivos(bat, u.bando)) x.efectos.egida = 2;
    if (u.heroe.id === 'hefesto') for (const x of vivos(bat, u.bando)) x.proteccion = x.proteccionMax = Math.round(x.proteccionMax * (es(x, 'Deidad') ? 1.3 : 1.2));
    if (u.heroe.id === 'quetzalcoatl') for (const x of vivos(bat, u.bando)) if (es(x, 'Deidad')) x.barra += 15;
    if (u.heroe.id === 'catalina') for (const x of vivos(bat, u.bando)) if (es(x, 'Rusia')) x.barra += 15;
    if (u.heroe.id === 'luis') for (const x of vivos(bat, u.bando)) if (es(x, 'Francia')) x.efectos.egida = 2;
  }
  for (const u of unidades) {
    if (u.heroe.id === 'cleopatra') masRapido(vivos(bat, rival(u))).barra -= 50;
  }
  return bat;
}

const rival = (u: Unidad) => (1 - u.bando) as 0 | 1;
/** Las unidades en pie a las que se puede atacar, curar o mejorar. En el mar, los barcos en línea: ni el buque insignia ni la reserva. */
export const vivos = (b: Batalla, bando: 0 | 1) => b.unidades.filter((u) => u.bando === bando && u.vida > 0 && !u.puesto);
/** Las que tienen turno: las de `vivos` y los buques insignia. */
const conTurno = (b: Batalla) => b.unidades.filter((u) => u.vida > 0 && u.puesto !== 'reserva');
const reserva = (b: Batalla, bando: 0 | 1) => b.unidades.filter((u) => u.bando === bando && u.puesto === 'reserva');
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
const defensaReal = (u: Unidad) => (u.defensa + (u.heroe.id === 'vercingetorix' ? 4 * (u.efectos.frenesi ?? 0) : 0)) * (u.efectos.egida ? 1.5 : 1) * (u.efectos.brecha ? 0.5 : 1);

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
  return conTurno(b).filter((u) => u !== b.activa)
    .sort((x, y) => (100 - x.barra) / x.velocidad - (100 - y.barra) / y.velocidad);
}

/** Regla del enemigo y del botón Auto: la última especial disponible, o el básico, al rival con menos vida. Con `refuerzo`, lo que toca es `reforzar` con él: un buque insignia cubre antes que nada el hueco de su línea. */
export function decidir(b: Batalla, u: Unidad): { habilidad: number; objetivo: Unidad; refuerzo?: Unidad } {
  return { habilidad: u.recargas.lastIndexOf(0) + 1, objetivo: menosVida(objetivos(b, u)), refuerzo: refuerzos(b)[0] };
}

/** Barcos de la reserva que el buque insignia activo puede llamar ahora: hace falta un hueco en su línea. */
export const refuerzos = (b: Batalla): Unidad[] =>
  b.activa?.puesto === 'insignia' && vivos(b, b.activa.bando).length < EN_LINEA ? reserva(b, b.activa.bando) : [];

/** Objetivo que se ofrece al jugador: el enemigo que tenía fijado mientras pueda atacarle; si no, el de `decidir`. */
export const objetivoInicial = (b: Batalla, u: Unidad, fijado: Unidad | null) =>
  fijado && objetivos(b, u).includes(fijado) ? fijado : decidir(b, u).objetivo;

function poner(ev: Evento[], a: Unidad, efecto: Efecto, turnos: number) {
  if (a.vida <= 0 || (efecto === 'aturdimiento' && a.heroe.id === 'quijote')) return;
  if (a.heroe.id === 'rostam' && (efecto === 'veneno' || efecto === 'brecha')) return;
  if (a.firme && NEGATIVOS.includes(efecto) && --turnos <= 0) { ev.push({ tipo: 'resiste', a: a.n }); return; }
  // Un efecto repetido no acorta el que ya había.
  a.efectos[efecto] = Math.max(a.efectos[efecto] ?? 0, turnos);
  ev.push({ tipo: 'efecto', a: a.n, efecto });
}

const fatiga = (b: Batalla) => (b.acciones >= FATIGA_TOTAL ? 0 : b.acciones >= FATIGA_MEDIA ? 0.5 : 1);

/** Devuelve puntos de vida a un aliado en pie. */
function sanar(b: Batalla, ev: Evento[], a: Unidad, puntos: number) {
  if (a.efectos.veneno && vivos(b, rival(a)).some((x) => x.heroe.id === 'sherman')) puntos /= 2;
  if (es(a, 'Al-Ándalus') && vivos(b, a.bando).some((x) => x.heroe.id === 'averroes')) puntos *= 1.15;
  const cantidad = Math.min(a.vidaMax - a.vida, Math.round(puntos * fatiga(b) * b.potencia));
  if (cantidad <= 0 || a.vida <= 0) return;
  a.vida += cantidad;
  ev.push({ tipo: 'cura', a: a.n, cantidad, vida: a.vida });
}
const curar = (b: Batalla, ev: Evento[], a: Unidad, parte: number) => sanar(b, ev, a, aguante(a) * parte);

function frenesi(ev: Evento[], a: Unidad, veces = 1) {
  if (a.vida <= 0 || a.efectos.frenesi === FRENESI_MAX) return;
  a.efectos.frenesi = Math.min(FRENESI_MAX, (a.efectos.frenesi ?? 0) + veces);
  ev.push({ tipo: 'efecto', a: a.n, efecto: 'frenesi' });
}

/** Botín de los Piratas: vida y, con la vida entera, protección. */
function saquear(b: Batalla, ev: Evento[], a: Unidad, puntos: number) {
  if (a.vida < a.vidaMax) return sanar(b, ev, a, puntos);
  const cantidad = Math.min(a.proteccionMax - a.proteccion, Math.round(puntos * fatiga(b)));
  if (cantidad <= 0 || a.vida <= 0) return;
  a.proteccion += cantidad;
  ev.push({ tipo: 'proteccion', a: a.n, cantidad, proteccion: a.proteccion, proteccionMax: a.proteccionMax });
}

function robarBarra(de: Unidad, a: Unidad, parte: number) {
  if (a.vida <= 0 || de.vida <= 0) return;
  a.barra -= parte;
  de.barra += parte;
}

/** El invierno ruso: quita velocidad, sin bajar de 80 a quien estaba por encima. */
const VELOCIDAD_MIN = 80;
const frenar = (a: Unidad, n: number) => { a.velocidad = Math.max(Math.min(a.velocidad, VELOCIDAD_MIN), a.velocidad - n); };
/** La intriga bizantina: todas las especiales del enemigo, listas o no, tardan `n` turnos más. */
const retrasar = (a: Unidad, n: number) => { if (a.vida > 0) a.recargas = a.recargas.map((r) => r + n); };
const adelantar = (a: Unidad) => { a.recargas = a.recargas.map((r) => Math.max(0, r - 1)); };

function revivir(b: Batalla, ev: Evento[], a: Unidad, por: Unidad, parte: number) {
  a.vida = Math.min(a.vidaMax, Math.round(aguante(a) * parte));
  a.barra = 0;
  ev.push({ tipo: 'revive', a: a.n, por: por.n, vida: a.vida });
  if (vivos(b, a.bando).some((x) => x.heroe.id === 'anahita')) poner(ev, a, 'egida', 2);
}

const alAzar = (b: Batalla, us: Unidad[]) => us[Math.floor(b.rnd() * us.length)];
/** Compañeros que pueden asistir a la unidad: los que siguen en pie y no están aturdidos. */
const asistentes = (b: Batalla, u: Unidad) => vivos(b, u.bando).filter((x) => x !== u && !x.efectos.aturdimiento);
/** Asistencia: `quien` acompaña con su básico el ataque de `para`. El golpeado no puede devolverlo. */
function asistir(b: Batalla, ev: Evento[], quien: Unidad, objetivo: Unidad, para: Unidad) {
  if (quien.vida <= 0 || objetivo.vida <= 0) return;
  ev.push({ tipo: 'habilidad', u: quien.n, nombre: 'Asistencia' });
  golpear(b, ev, quien, objetivo, quien.heroe.basico * (quien.heroe.id === 'guanyu' ? 1.3 : 1), true);
  for (const x of [quien, para]) if (x.heroe.id === 'mulan' && x.vida > 0) x.barra += 15;
  if (vivos(b, quien.bando).some((x) => x.heroe.id === 'nuwa')) curar(b, ev, quien, 0.05);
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
  const n = Math.round(a.proteccionMax * parte * fatiga(b) * b.potencia);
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
    if (a.heroe.id === 'cuchulainn' && a.unaVez && a.vida < a.vidaMax / 2) { a.unaVez = false; frenesi(ev, a, FRENESI_MAX); }
    if (a.heroe.id === 'teodora' && a.unaVez && a.vida < a.vidaMax / 2) { a.unaVez = false; for (const x of vivos(b, a.bando)) poner(ev, x, 'furia', x === b.activa ? 3 : 2); }
    if (a.heroe.id === 'macarthur' && a.unaVez && a.vida < a.vidaMax / 2) { a.unaVez = false; curar(b, ev, a, 0.2); poner(ev, a, 'sigilo', a === b.activa ? 3 : 2); }
    return;
  }
  // Juana se salva a sí misma, y Tubman, a otro aliado.
  const salva = a.heroe.id === 'juana' && a.unaVez ? a : vivos(b, a.bando).find((x) => x.heroe.id === 'tubman' && x.unaVez);
  if (salva?.unaVez) {
    salva.unaVez = false;
    a.vida = e.vida = 1;
    ev.push({ tipo: 'resiste', a: a.n });
    return;
  }
  a.efectos = {};
  ev.push({ tipo: 'derrota', a: a.n });
  if (a.heroe.id === 'inmortal' && a.unaVez) {
    a.unaVez = false;
    revivir(b, ev, a, a, 0.3);
    return;
  }
  const isis = vivos(b, a.bando).find((u) => u.heroe.id === 'isis' && u.unaVez);
  if (isis) {
    isis.unaVez = false;
    revivir(b, ev, a, isis, 0.25);
    return;
  }
  const contrarios = vivos(b, rival(a));
  if (vivos(b, a.bando).some((x) => x.heroe.id === 'jerjes')) for (const x of vivos(b, a.bando)) if (es(x, 'Persia')) x.barra += 15;
  for (const m of b.unidades) if (m.vida > 0 && m.heroe.id === 'morrigan') for (const x of vivos(b, m.bando)) if (es(x, 'Celtas')) frenesi(ev, x);
  if (contrarios.some((x) => x.heroe.id === 'matasanos')) for (const x of contrarios) if (es(x, 'Piratas')) curar(b, ev, x, 0.1);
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
  if (a.heroe.id === 'molay') {
    for (const x of [...contrarios].sort((x, y) => y.ataque - x.ataque).slice(0, 2)) for (const k of ['marca', 'veneno'] as const) poner(ev, x, k, x === b.activa ? 4 : 3);
  }
  for (const x of vivos(b, a.bando)) if (x.heroe.id === 'marine') curar(b, ev, x, 0.2);
  if (a.heroe.id === 'nelson') for (const x of vivos(b, a.bando)) if (es(x, 'Inglaterra')) { poner(ev, x, 'furia', x === b.activa ? 3 : 2); x.barra += 20; }
  for (const g of contrarios) if (g.heroe.id === 'mehmed') g.ataque *= 1.08;
  if (a.heroe.id === 'cid') for (const x of vivos(b, a.bando)) { x.barra += 20; if (es(x, 'Edad Media')) poner(ev, x, 'egida', 2); }
}

const positivos = (u: Unidad) => POSITIVOS.filter((k) => u.efectos[k]).length;
/** El esplendor de Al-Ándalus: conserva al menos el 70 % de la vida. */
const sano = (u: Unidad) => u.vida >= u.vidaMax * 0.7;
const conMasAtaque = (us: Unidad[]) => us.reduce((m, x) => (x.ataque > m.ataque ? x : m));

/** Devuelve el daño hecho. */
function golpear(b: Batalla, ev: Evento[], de: Unidad, a: Unidad, mult: number, esContragolpe = false): number {
  if (de.vida <= 0 || a.vida <= 0) return 0;
  const critico = b.rnd() < (de.heroe.id === 'aquiles' ? 0.3 + 0.03 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Grecia')).length : de.critico);
  const lider = b.unidades.find((x) => x.bando === a.bando && x.lider)!;
  const bruto = Math.max(1, Math.round(
    de.ataque * mult * (de === b.actor ? b.potencia : 1) * (critico ? (de.heroe.id === 'patton' ? 2 : 1.5) : 1) * (0.9 + b.rnd() * 0.2) * 100 / (100 + defensaReal(a) * (conLider(b, de, 'soliman') ? 0.65 : 1))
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
      * (conLider(b, de, 'ciro') ? 1 + 0.04 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Persia')).length : 1)
      * (de.heroe.id === 'artemisia' && es(a, 'Grecia') ? 1.25 : 1) * (de.heroe.id === 'drake' && es(a, 'España') ? 1.2 : 1)
      * (de.heroe.id === 'gilgamesh' && vivos(b, de.bando).some((x) => x.heroe.id === 'enkidu') ? 1.2 : 1)
      * (a.heroe.id === 'enkidu' && vivos(b, a.bando).some((x) => x.heroe.id === 'gilgamesh') ? 0.8 : 1)
      * (de.heroe.id === 'marduk' ? 1 + 0.1 * NEGATIVOS.filter((k) => a.efectos[k]).length : 1)
      * (1 + 0.06 * (de.efectos.frenesi ?? 0))
      * (de.heroe.id === 'templario' ? 1 + 0.08 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Edad Media')).length : 1)
      * (de.efectos.egida && conLider(b, de, 'balduino') ? 1.15 : 1)
      * (a.heroe.id !== 'godofredo' && es(a, 'Cruzados') && vivos(b, a.bando).some((x) => x.heroe.id === 'godofredo') ? 0.9 : 1)
      * (a.efectos.brecha && conLider(b, de, 'guillermo') ? 1.15 : 1) * (a.heroe.id === 'bismarck' && de.efectos.brecha ? 0.7 : 1)
      * (de.heroe.id === 'belisario' ? 1 + 0.05 * vivos(b, rival(de)).length : 1)
      * (a.velocidad < de.velocidad && conLider(b, de, 'ivan') ? 1.1 : 1)
      * (a.heroe.id === 'varego' && lider !== a && lider.vida > 0 ? 0.8 : 1) * (a.heroe.id === 'nevski' && de.velocidad < a.velocidad ? 0.8 : 1)
      * (de.heroe.id === 'grant' && NEGATIVOS.some((k) => a.efectos[k]) ? 1.25 : 1)
      * (a.heroe.id === 'brigada' ? 1 - 0.06 * vivos(b, a.bando).filter((x) => x !== a && es(x, 'Estados Unidos')).length : 1)
      * (conLider(b, de, 'napoleon') ? 1 + 0.04 * positivos(de) : 1)
      * (a.heroe.id === 'carlomagno' ? 1 - 0.06 * positivos(a) : 1) * (a.heroe.id === 'richelieu' && positivos(a) ? 0.8 : 1)
      * (de.heroe.id === 'enrique' ? 1 + 0.06 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Inglaterra')).length : 1)
      * (a.heroe.id === 'wellington' && de.efectos.marca ? 0.75 : 1)
      * (es(de, 'Otomanos') && vivos(b, de.bando).some((x) => x !== de && x.heroe.id === 'jenizaro' && x.efectos.provocacion) ? 1.1 : 1)
      * (de.heroe.id === 'barbarroja' && (a.efectos.provocacion || a.efectos.egida) ? 1.2 : 1)
      * (sano(de) && conLider(b, de, 'abderraman') ? 1.12 : 1) * (a.heroe.id === 'almanzor' && sano(a) ? 0.8 : 1),
  ));
  const marcado = !!a.efectos.marca && de.bando !== a.bando;
  const cantidad = a.heroe.id === 'rasputin' ? Math.min(bruto, Math.round(a.vidaMax * 0.3)) : bruto;
  herir(b, ev, a, { tipo: 'golpe', de: de.n, a: a.n, cantidad, critico, vida: 0, proteccion: 0 });
  // +1 si golpeó en su propio turno: los efectos se descuentan al acabarlo.
  const propio = de === b.activa ? 1 : 0;
  if (a.heroe.id === 'momia') poner(ev, de, 'veneno', 2 + propio);
  if (a.heroe.id === 'escudera') poner(ev, de, 'marca', 1 + propio);
  if (a.heroe.id === 'teutonico') poner(ev, de, 'brecha', 1 + propio);
  if (critico && de.heroe.id === 'ricardo') quitar(a, POSITIVOS);
  if (marcado && conLider(b, de, 'tudor')) de.barra += 10;
  if (marcado && es(de, 'Inglaterra') && vivos(b, de.bando).some((x) => x.heroe.id === 'nightingale')) curar(b, ev, de, 0.04);
  if (de.bando !== a.bando && conLider(b, a, 'ivan')) frenar(de, 2);
  if (critico && de.heroe.id === 'thor') poner(ev, de, 'furia', 2 + propio);
  if (critico && de.heroe.id === 'tomoe') de.barra += 20;
  if (a.heroe.id === 'khutulun' && de.vida > 0) de.barra -= 10;
  const robo = (conLider(b, de, 'chingshih') ? 0.25 : 0) + (de.heroe.id === 'barbanegra' ? 0.2 : 0);
  if (robo) saquear(b, ev, de, cantidad * robo);
  if (critico && de.heroe.id === 'bonny') robarBarra(de, a, 15);
  if (a.heroe.id === 'vercingetorix') frenesi(ev, a);
  // Entre compañeros (el hechizo de Ishtar) no se devuelve nada.
  if (de.bando !== a.bando && conLider(b, a, 'gilgamesh')) {
    herir(b, ev, de, { tipo: 'golpe', de: a.n, a: de.n, cantidad: Math.max(1, Math.round(cantidad * 0.2)), critico: false, vida: 0, proteccion: 0, reflejo: true });
  }
  if (a.heroe.id === 'terracota' && a.vida > 0 && !esContragolpe && de.vida > 0 && de.bando !== a.bando && b.rnd() < 0.3) {
    const suyos = asistentes(b, a).filter((x) => es(x, 'China'));
    if (suyos.length) {
      const quien = alAzar(b, suyos), validos = objetivos(b, quien);
      asistir(b, ev, quien, validos.includes(de) ? de : validos[0], a);
    }
  }
  if (a.vida > 0 && !esContragolpe && de.vida > 0 && (a.heroe.id === 'leonidas' ? b.rnd() < 0.5 : a.heroe.id === 'samurai' && !!a.efectos.provocacion && b.rnd() < 0.5)) {
    ev.push({ tipo: 'habilidad', u: a.n, nombre: a.heroe.talentos[0].nombre });
    // Vuelve contra quien golpeó, salvo que un compañero suyo provoque.
    const validos = objetivos(b, a);
    golpear(b, ev, a, validos.includes(de) ? de : validos[0], a.heroe.basico, true);
  }
  return cantidad;
}

function comprobarFin(b: Batalla, ev: Evento[]) {
  if (b.ganador !== null) return;
  for (const bando of [0, 1] as const) {
    // Quien no ataca abandona la batalla cuando no le queda ningún aliado que luche: así siempre acaba.
    const quedan = vivos(b, bando);
    if (quedan.every((u) => u.heroe.cura)) for (const u of quedan) { u.vida = 0; ev.push({ tipo: 'derrota', a: u.n }); }
    if (!vivos(b, bando).length) {
      b.ganador = (1 - bando) as 0 | 1;
      b.activa = null;
      ev.push({ tipo: 'fin', ganador: b.ganador });
      return;
    }
  }
}

function terminarTurno(b: Batalla, u: Unidad) {
  const baja = (x: Unidad, definitiva: boolean) => { x.recargas = x.recargas.map((r, i) => (!!x.heroe.especiales[i].definitiva === definitiva ? Math.max(0, r - 1) : r)); };
  baja(u, false);
  // La definitiva no se carga con los turnos del buque insignia, sino con los de sus barcos.
  const insignia = b.unidades.find((x) => x.puesto === 'insignia' && x.bando === u.bando);
  if (insignia && insignia !== u) baja(insignia, true);
  b.actor = null;
  b.potencia = 1;
  for (const k of Object.keys(u.efectos) as Efecto[]) {
    if (k !== 'frenesi' && --u.efectos[k]! <= 0) delete u.efectos[k];
  }
  b.activa = null;
}

/** Avanza las barras hasta que una unidad puede decidir (queda en `activa`) o la batalla termina. */
export function empezarTurno(b: Batalla): Evento[] {
  const ev: Evento[] = [];
  while (b.ganador === null && !b.activa) {
    const en = conTurno(b);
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
    if (conLider(b, u, 'boudica')) frenesi(ev, u);
    if (u.heroe.id === 'enheduanna') for (const x of vivos(b, u.bando)) if (es(x, 'Deidad') || es(x, 'Mesopotamia')) curar(b, ev, x, 0.05);
    if (u.heroe.id === 'hospitalario') for (const x of vivos(b, u.bando)) if (es(x, 'Cruzados') && x.efectos.egida) curar(b, ev, x, 0.05);
    if (u.heroe.id === 'hildegarda') for (const x of vivos(b, u.bando)) if (es(x, 'Alemania')) curar(b, ev, x, 0.04);
    if (u.heroe.id === 'ana') { const suyos = vivos(b, u.bando).filter((x) => es(x, 'Bizantinos')); if (suyos.length) curar(b, ev, masHerido(suyos), 0.05); }
    if (u.heroe.id === 'rosie') for (const x of vivos(b, u.bando)) if (es(x, 'Estados Unidos')) { curar(b, ev, x, 0.03); proteger(b, ev, x, 0.02); }
    if (u.heroe.id === 'derviche') { const suyos = vivos(b, u.bando).filter((x) => es(x, 'Otomanos')); if (suyos.length) curar(b, ev, masHerido(suyos), 0.05); }
    if (u.heroe.id === 'tariq') curar(b, ev, u, u.efectos.provocacion ? 0.04 : 0.02);
    if (u.heroe.id === 'ilia') u.velocidad = Math.max(u.velocidad, Math.min(120, u.velocidad + 6));
    if (u.heroe.id === 'druida') for (const x of vivos(b, u.bando)) if (es(x, 'Celtas')) curar(b, ev, x, 0.01 * (x.efectos.frenesi ?? 0));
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
  const nivel = u.habilidades[habilidad] ?? 0;
  b.actor = u;
  b.potencia = potenciaHabilidad(nivel);
  const aliados = vivos(b, u.bando), enemigos = vivos(b, rival(u));
  const sana = !especial && !!u.heroe.cura;
  const aUnEnemigo = especial ? especial.aEnemigo : !sana;
  if (aUnEnemigo && !objetivos(b, u).includes(objetivo)) throw new Error('Objetivo no válido');
  // Para el «ojo por ojo» de Hammurabi: qué efectos tenía cada enemigo antes de esta acción.
  const antes = enemigos.map((e) => ({ ...e.efectos }));
  if (sana) {
    // Se anuncia como una habilidad y cura al aliado más herido.
    ev.push({ tipo: 'habilidad', u: u.n, nombre: u.heroe.nombreBasico });
    curar(b, ev, masHerido(aliados), u.heroe.cura!);
  } else if (!especial) {
    const hecho = golpear(b, ev, u, objetivo, u.heroe.basico);
    if (u.heroe.id === 'grace') saquear(b, ev, u, hecho / 2);
    if (u.heroe.id === 'ishtar' && objetivo.vida > 0) objetivo.barra -= 10;
    if (u.heroe.id === 'wukong' && b.rnd() < 0.5) golpear(b, ev, u, objetivo, u.heroe.basico);
    if (conLider(b, u, 'suntzu') && b.rnd() < 0.25) {
      const suyos = asistentes(b, u).filter((x) => es(x, 'China'));
      if (suyos.length) asistir(b, ev, alAzar(b, suyos), objetivo, u);
    }
    if (u.heroe.id === 'medusa') poner(ev, objetivo, 'veneno', 2);
    if (u.heroe.id === 'wallada') { const k = POSITIVOS.find((x) => objetivo.efectos[x]); if (k) delete objetivo.efectos[k]; }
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
    u.recargas[habilidad - 1] = especial.definitiva ? especial.recarga : recargaReal(especial, nivel) + 1 + (enemigos.some((e) => e.heroe.id === 'justiniano') ? 1 : 0);
    if (u.heroe.id === 'federico') u.barra += 20;
    if (u.heroe.id === 'pedro') u.velocidad += 4;
    if (es(u, 'Francia')) for (const x of aliados) if (x !== u && x.heroe.id === 'dartagnan') x.barra += 10;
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
        const mejor = conMasAtaque(otros);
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
      case 'capitan1': for (const x of aliados) if (x !== u) { adelantar(x); if (es(x, 'España')) adelantar(x); } break;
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
      case 'jaguar': poner(ev, u, 'provocacion', 3); poner(ev, conMasAtaque(enemigos), 'marca', 2); break;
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
      case 'ciro': for (const x of aliados) { quitar(x, NEGATIVOS); if (es(x, 'Persia')) poner(ev, x, 'egida', x === u ? 3 : 2); } break;
      case 'jerjes':
        golpear(b, ev, u, objetivo, 1.1);
        if (objetivo.vida / objetivo.vidaMax < u.vida / u.vidaMax) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      case 'artemisia': golpear(b, ev, u, objetivo, 1.6); poner(ev, objetivo, 'brecha', 2); break;
      case 'inmortal': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); break;
      case 'rostam': golpear(b, ev, u, objetivo, 1.7); curar(b, ev, u, 0.1); break;
      case 'anahita1': curar(b, ev, masHerido(aliados), 0.3); break;
      case 'anahita': {
        const caidos = b.unidades.filter((x) => x.bando === u.bando && x.vida <= 0);
        // Con la fatiga, como las curaciones: si no, Anahita podría alargar la batalla sin fin.
        if (caidos.length && fatiga(b)) revivir(b, ev, conMasAtaque(caidos), u, 0.3 * fatiga(b));
        else for (const x of aliados) curar(b, ev, x, 0.15);
        break;
      }
      case 'suntzu': {
        poner(ev, objetivo, 'marca', 2);
        const otros = asistentes(b, u);
        if (otros.length) asistir(b, ev, conMasAtaque(otros), objetivo, u);
        break;
      }
      case 'guanyu': {
        golpear(b, ev, u, objetivo, 1.5);
        const otros = asistentes(b, u);
        if (otros.length) asistir(b, ev, alAzar(b, otros), objetivo, u);
        break;
      }
      case 'mulan': golpear(b, ev, u, objetivo, 1.5); poner(ev, u, 'egida', 3); break;
      case 'wukong': golpear(b, ev, u, objetivo, 1.3); if (objetivo.vida > 0) objetivo.barra -= 30; break;
      case 'nuwa': for (const x of aliados) { curar(b, ev, x, 0.15); proteger(b, ev, x, 0.1); } break;
      case 'terracota': poner(ev, u, 'provocacion', 3); proteger(b, ev, u, 0.3); break;
      case 'gilgamesh': golpear(b, ev, u, objetivo, es(objetivo, 'Deidad') ? 2 : 1.6); break;
      case 'enkidu': poner(ev, u, 'provocacion', 3); curar(b, ev, u, 0.15); break;
      case 'hammurabi': for (const x of aliados) { poner(ev, x, 'egida', x === u ? 3 : 2); if (es(x, 'Mesopotamia')) quitar(x, NEGATIVOS); } break;
      case 'enheduanna':
        for (const x of [...aliados].sort((x, y) => x.vida / x.vidaMax - y.vida / y.vidaMax).slice(0, 2)) curar(b, ev, x, 0.25);
        break;
      case 'ishtar': {
        const otros = enemigos.filter((e) => e !== objetivo);
        if (otros.length) golpear(b, ev, objetivo, menosVida(otros), objetivo.heroe.basico, true);
        else golpear(b, ev, u, objetivo, 1.3);
        break;
      }
      case 'marduk': for (const e of enemigos) golpear(b, ev, u, e, 0.8); break;
      case 'boudica': golpear(b, ev, u, objetivo, 1.5); for (const x of aliados) if (es(x, 'Celtas')) frenesi(ev, x); break;
      case 'vercingetorix': poner(ev, u, 'provocacion', 3); frenesi(ev, u, 2); break;
      case 'cuchulainn': golpear(b, ev, u, objetivo, 1.5 + 0.2 * (u.efectos.frenesi ?? 0)); break;
      case 'morrigan':
        golpear(b, ev, u, objetivo, 1.2);
        poner(ev, objetivo, 'marca', 2);
        if ((u.efectos.frenesi ?? 0) >= 3) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      case 'druida': { const herido = masHerido(aliados); curar(b, ev, herido, 0.3); frenesi(ev, herido); break; }
      case 'merlin': for (const x of aliados) if (es(x, 'Celtas')) frenesi(ev, x, 2); else poner(ev, x, 'furia', 2); break;
      case 'chingshih':
        for (const x of aliados) if (es(x, 'Piratas')) poner(ev, x, 'furia', x === u ? 3 : 2);
        robarBarra(u, masRapido(enemigos), 20);
        break;
      case 'barbanegra': golpear(b, ev, u, objetivo, 1.5); robarBarra(u, objetivo, 25); break;
      case 'bonny': {
        golpear(b, ev, u, objetivo, 1.6);
        const k = POSITIVOS.find((x) => objetivo.efectos[x]);
        // +1 a lo robado: sus efectos se descuentan al acabar este mismo turno.
        if (k && u.vida > 0) { poner(ev, u, k, objetivo.efectos[k]! + 1); delete objetivo.efectos[k]; }
        break;
      }
      case 'drake': for (const e of enemigos) { golpear(b, ev, u, e, 0.6); poner(ev, e, 'veneno', 2); } break;
      case 'grace': poner(ev, u, 'provocacion', 3); for (const e of enemigos) robarBarra(u, e, 10); break;
      case 'matasanos': {
        const herido = masHerido(aliados);
        curar(b, ev, herido, 0.35);
        for (const x of aliados) if (x !== herido && es(x, 'Piratas')) curar(b, ev, x, 0.15);
        break;
      }
      case 'balduino': for (const x of aliados) { poner(ev, x, 'egida', x === u ? 3 : 2); if (es(x, 'Cruzados')) x.barra += 15; } break;
      case 'godofredo': golpear(b, ev, u, objetivo, 1); poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); break;
      case 'molay': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'veneno', 2); poner(ev, objetivo, 'marca', 2); break;
      case 'ricardo': golpear(b, ev, u, objetivo, 1.6); poner(ev, u, 'egida', 3); break;
      case 'hospitalario': { const herido = masHerido(aliados); curar(b, ev, herido, 0.3); poner(ev, herido, 'egida', herido === u ? 3 : 2); break; }
      case 'guillermo': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.5); poner(ev, e, 'brecha', 2); } break;
      case 'bismarck': {
        const abierto = !!objetivo.efectos.brecha;
        golpear(b, ev, u, objetivo, 1.3);
        poner(ev, objetivo, 'brecha', 2);
        if (abierto) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      }
      case 'federico': {
        golpear(b, ev, u, objetivo, 1.5);
        const otros = enemigos.filter((e) => e !== objetivo && e.vida > 0);
        if (otros.length) golpear(b, ev, u, menosVida(otros), 0.6);
        break;
      }
      case 'baronrojo': golpear(b, ev, u, menosVida(enemigos), 1.6); break;
      case 'hildegarda': { const herido = masHerido(aliados); curar(b, ev, herido, 0.3); quitar(herido, NEGATIVOS); break; }
      case 'teutonico': poner(ev, u, 'provocacion', 3); poner(ev, conMasAtaque(enemigos), 'brecha', 2); break;
      case 'constantino': golpear(b, ev, u, objetivo, 1.5); retrasar(objetivo, 1); break;
      case 'belisario': golpear(b, ev, u, objetivo, 1.6); if (objetivo.vida <= 0) for (const x of aliados) if (es(x, 'Bizantinos')) adelantar(x); break;
      case 'justiniano': for (const x of aliados) { curar(b, ev, x, 0.1); proteger(b, ev, x, 0.1); poner(ev, x, 'egida', x === u ? 3 : 2); } break;
      case 'teodora': golpear(b, ev, u, objetivo, 1.1); quitar(objetivo, POSITIVOS); retrasar(objetivo, 2); break;
      case 'varego': golpear(b, ev, u, objetivo, 1); poner(ev, u, 'provocacion', 3); retrasar(objetivo, 1); break;
      case 'ana': { const herido = masHerido(aliados); curar(b, ev, herido, 0.3); adelantar(herido); break; }
      case 'ivan': {
        for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, 0.7);
        const quedan = enemigos.filter((e) => e.vida > 0);
        if (quedan.length) poner(ev, quedan.reduce((m, x) => (x.velocidad < m.velocidad ? x : m)), 'aturdimiento', 1);
        break;
      }
      case 'nevski': poner(ev, u, 'provocacion', 3); for (const e of enemigos) frenar(e, 5); break;
      case 'pedro': golpear(b, ev, u, objetivo, 1.6); if (objetivo.velocidad < u.velocidad) poner(ev, objetivo, 'brecha', 2); break;
      case 'catalina': for (const x of aliados) { quitar(x, NEGATIVOS); poner(ev, x, 'furia', x === u ? 3 : 2); } break;
      case 'rasputin': curar(b, ev, masHerido(aliados), 0.35); break;
      case 'ilia': golpear(b, ev, u, objetivo, 1.8); break;
      case 'lincoln': for (const x of aliados) { poner(ev, x, 'furia', x === u ? 3 : 2); if (es(x, 'Guerra de Secesión')) x.barra += 15; } break;
      case 'grant': golpear(b, ev, u, objetivo, objetivo.vida < objetivo.vidaMax / 2 ? 2 : 1.5); break;
      case 'sherman': for (const e of enemigos) { golpear(b, ev, u, e, 0.6); poner(ev, e, 'veneno', 2); } break;
      case 'tubman': { const herido = masHerido(aliados); curar(b, ev, herido, 0.3); quitar(herido, NEGATIVOS); poner(ev, herido, 'sigilo', herido === u ? 3 : 2); break; }
      case 'brigada': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); break;
      case 'eisenhower':
        for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, 0.7);
        for (const x of aliados) if (x !== u && es(x, 'Estados Unidos')) x.barra += 15;
        break;
      case 'patton': golpear(b, ev, u, objetivo, 1.6); u.barra += 30; break;
      case 'macarthur': { const e = conMasAtaque(enemigos); golpear(b, ev, u, e, 1.1); poner(ev, e, 'aturdimiento', 1); break; }
      case 'marine': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); for (const x of aliados) if (x !== u && es(x, 'Estados Unidos')) poner(ev, x, 'egida', 1); break;
      case 'rosie': { const herido = masHerido(aliados); curar(b, ev, herido, 0.35); proteger(b, ev, herido, 0.15); break; }
      case 'napoleon': golpear(b, ev, u, objetivo, 1.5); if (objetivo.vida <= 0) for (const x of aliados) if (es(x, 'Francia')) poner(ev, x, 'furia', x === u ? 3 : 2); break;
      case 'luis': for (const x of aliados) { poner(ev, x, 'egida', x === u ? 3 : 2); if (es(x, 'Francia')) poner(ev, x, 'furia', x === u ? 3 : 2); } break;
      case 'carlomagno': golpear(b, ev, u, objetivo, 1); poner(ev, u, 'provocacion', 3); poner(ev, u, 'furia', 3); break;
      case 'richelieu':
        golpear(b, ev, u, objetivo, 1.1);
        poner(ev, objetivo, 'marca', 2);
        // +1 a lo robado: sus efectos se descuentan al acabar este mismo turno.
        if (u.vida > 0) for (const k of POSITIVOS) if (objetivo.efectos[k]) { poner(ev, u, k, objetivo.efectos[k]! + 1); delete objetivo.efectos[k]; }
        break;
      case 'dartagnan': for (let i = 0; i < 3; i++) golpear(b, ev, u, objetivo, 0.5); break;
      case 'tudor':
        for (const e of enemigos) poner(ev, e, 'marca', 2);
        for (const x of aliados) if (es(x, 'Inglaterra')) x.barra += 15;
        break;
      case 'enrique': for (const e of enemigos) if (u.vida > 0) golpear(b, ev, u, e, e.efectos.marca ? 1.1 : 0.75); break;
      case 'nelson': {
        const tenia = !!objetivo.efectos.marca;
        golpear(b, ev, u, objetivo, 1.3);
        poner(ev, objetivo, 'marca', 2);
        if (tenia) poner(ev, objetivo, 'aturdimiento', 1);
        break;
      }
      case 'wellington': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); poner(ev, conMasAtaque(enemigos), 'marca', 2); break;
      case 'nightingale': for (const x of aliados) curar(b, ev, x, x.vida < x.vidaMax / 2 ? 0.3 : 0.12); break;
      case 'soliman': for (const x of aliados) { quitar(x, NEGATIVOS); if (es(x, 'Otomanos')) poner(ev, x, 'furia', x === u ? 3 : 2); } break;
      case 'mehmed': quitar(objetivo, POSITIVOS); golpear(b, ev, u, objetivo, 1.6); break;
      case 'jenizaro': golpear(b, ev, u, objetivo, 0.9); poner(ev, objetivo, 'brecha', 2); poner(ev, u, 'provocacion', 3); break;
      case 'barbarroja': for (const e of enemigos) if (u.vida > 0) { golpear(b, ev, u, e, 0.6); robarBarra(u, e, 10); } break;
      case 'derviche': for (const x of aliados) { curar(b, ev, x, 0.12); x.barra += 10; } break;
      case 'abderraman': for (const x of aliados) { curar(b, ev, x, es(x, 'Al-Ándalus') ? 0.1 : 0.06); poner(ev, x, 'egida', x === u ? 3 : 2); } break;
      case 'almanzor': golpear(b, ev, u, objetivo, 1.5); for (const x of aliados) if (es(x, 'Al-Ándalus')) curar(b, ev, x, 0.05); break;
      case 'tariq': poner(ev, u, 'provocacion', 3); for (const x of aliados) if (x !== u && es(x, 'Al-Ándalus')) poner(ev, x, 'furia', 1); break;
      case 'wallada': golpear(b, ev, u, objetivo, 1.2); poner(ev, objetivo, 'marca', 2); if (sano(u)) poner(ev, objetivo, 'aturdimiento', 1); break;
      case 'averroes': {
        const herido = masHerido(aliados);
        curar(b, ev, herido, 0.22);
        for (const x of aliados) if (x !== herido && es(x, 'Al-Ándalus')) curar(b, ev, x, 0.06);
        break;
      }
      // Barcos. El buque insignia no está entre los `aliados`: sus órdenes son para la línea.
      case 'galicia': for (const x of aliados) { poner(ev, x, 'egida', 2); proteger(b, ev, x, 0.15); } break;
      case 'galicia1': for (const e of enemigos) { golpear(b, ev, u, e, 1.5); poner(ev, e, 'brecha', 2); } break;
      case 'juncorojo': for (const x of aliados) poner(ev, x, 'furia', 2); robarBarra(u, masRapido(enemigos), 15); break;
      case 'juncorojo1': for (const e of enemigos) golpear(b, ev, u, e, 1); for (const x of aliados) curar(b, ev, x, 0.15); break;
      case 'trirreme': golpear(b, ev, u, objetivo, 1); poner(ev, objetivo, 'marca', 2); break;
      case 'trirreme1': golpear(b, ev, u, objetivo, 2.5); poner(ev, objetivo, 'aturdimiento', 1); break;
      case 'venganza': golpear(b, ev, u, objetivo, 1.7); poner(ev, objetivo, 'veneno', 2); break;
      case 'goldenhind': golpear(b, ev, u, objetivo, 1.5); robarBarra(u, objetivo, 25); break;
      case 'clewbay': poner(ev, u, 'provocacion', 3); poner(ev, u, 'egida', 3); break;
      case 'drakkar': golpear(b, ev, u, objetivo, objetivo.vida < objetivo.vidaMax / 2 ? 2.2 : 1.5); break;
      case 'naglfar': golpear(b, ev, u, objetivo, 1.1); quitar(objetivo, POSITIVOS); poner(ev, objetivo, 'marca', 2); break;
      case 'argo': poner(ev, u, 'provocacion', 3); curar(b, ev, u, 0.15); break;
      case 'dromon': for (const e of enemigos) { golpear(b, ev, u, e, 0.6); poner(ev, e, 'veneno', 2); } break;
      case 'barcasolar': for (const x of aliados) { curar(b, ev, x, 0.35); proteger(b, ev, x, 0.2); } break;
      case 'shtandart': for (const x of aliados) if (x !== u) x.barra += 35; break;
    }
    // La metralla de Eisenhower: si la especial golpeó a un solo enemigo, los demás reciben una parte.
    if (conLider(b, u, 'eisenhower')) {
      const dados = ev.filter((e) => e.tipo === 'golpe' && e.de === u.n && !e.reflejo && b.unidades[e.a].bando !== u.bando) as Extract<Evento, { tipo: 'golpe' }>[];
      const cantidad = Math.round(0.3 * dados.reduce((t, e) => t + e.cantidad, 0));
      if (new Set(dados.map((e) => e.a)).size === 1) {
        for (const e of enemigos) if (e.vida > 0 && e.n !== dados[0].a) herir(b, ev, e, { tipo: 'golpe', de: u.n, a: e.n, cantidad, critico: false, vida: 0, proteccion: 0, reflejo: true });
      }
    }
  }
  // +1 a la Furia: se descuenta al acabar este mismo turno. Un Inmortal que vuelve no cuenta como derrotado.
  if (u.heroe.id === 'baronrojo' && u.vida > 0 && enemigos.some((e) => e.vida <= 0)) { poner(ev, u, 'furia', 3); u.barra += 30; }
  if (enemigos.some((e) => e.vida > 0 && e.heroe.id === 'hammurabi')) {
    enemigos.forEach((e, i) => {
      if (!es(e, 'Mesopotamia')) return;
      // +1: los efectos de quien actúa se descuentan al acabar este mismo turno.
      for (const k of ['veneno', 'brecha', 'marca'] as const) if ((e.efectos[k] ?? 0) > (antes[i][k] ?? 0)) poner(ev, u, k, e.efectos[k]! + 1);
    });
  }
  terminarTurno(b, u);
  comprobarFin(b, ev);
  return ev;
}

/** El buque insignia activo gasta su turno en llamar a un barco de `refuerzos`. Entra con la barra de turno llena y hace su efecto de entrada. */
export function reforzar(b: Batalla, a: Unidad): Evento[] {
  const u = b.activa;
  if (!u || !refuerzos(b).includes(a)) throw new Error('Refuerzo no válido');
  delete a.puesto;
  a.barra = 100;
  const ev: Evento[] = [{ tipo: 'refuerzo', a: a.n }];
  // El efecto de entrada es la pasiva del barco, y sube con su nivel.
  b.actor = a;
  b.potencia = potenciaHabilidad(a.habilidades[1 + a.heroe.especiales.length] ?? 0);
  const aliados = vivos(b, a.bando), enemigos = vivos(b, rival(a));
  switch (a.heroe.id) {
    case 'venganza': poner(ev, a, 'furia', 2); break;
    case 'goldenhind': masRapido(enemigos).barra -= 40; break;
    case 'clewbay': poner(ev, a, 'provocacion', 2); break;
    case 'drakkar': golpear(b, ev, a, menosVida(objetivos(b, a)), 1); break;
    case 'naglfar': poner(ev, masRapido(enemigos), 'aturdimiento', 1); break;
    case 'argo': for (const x of aliados) poner(ev, x, 'egida', 2); break;
    case 'dromon': for (const e of enemigos) poner(ev, e, 'veneno', 2); break;
    case 'barcasolar': for (const x of aliados) { curar(b, ev, x, 0.35); proteger(b, ev, x, 0.2); } break;
    case 'shtandart': for (const x of aliados) if (x !== a) x.barra += 40; break;
  }
  terminarTurno(b, u);
  comprobarFin(b, ev);
  return ev;
}

/** Juega la batalla entera en automático. Para pruebas y para la simulación de equilibrio. */
export function batallaAutomatica(b: Batalla): Batalla {
  for (empezarTurno(b); b.activa; empezarTurno(b)) {
    const d = decidir(b, b.activa);
    if (d.refuerzo) reforzar(b, d.refuerzo);
    else actuar(b, d.habilidad, d.objetivo);
  }
  return b;
}
