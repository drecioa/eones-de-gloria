// Reglas del combate. Sin dependencia del motor: se prueban con `npm test`.
import { AERONAVES, AL_REMONTAR, COLOSOS, DESLUMBRA, EN_BARRENA, PARTES, PICADO_DANO, PICADO_RECARGA, RAYO, REBROTA_CON, REBROTE, SALIDA, VENTAJA, cielo, type Aeronave, type Altura } from './aeronaves.ts';
import { BARCOS, EN_LINEA } from './barcos.ts';
import { recargaReal, reglasDe, type Numero, type Reglas } from './habilidades.ts';
import { HEROES, afinidad, parteProteccion, type Etiqueta, type Heroe } from './heroes.ts';
import { estadisticas } from './progresion.ts';

// Lo que hace cada uno lo cuenta DESCRIPCION_EFECTO, en batalla.ts. Furia: hace un 30 % más de daño. Marca: recibe un 25 % más. Sigilo: no se le puede elegir mientras quede un compañero a la vista.
// Frenesí: su número no son turnos sino veces acumuladas, cada una un 6 % más de daño. No caduca ni se puede quitar o robar. El Sangrado también se acumula y no caduca, pero sí se quita.
export type Efecto = 'provocacion' | 'egida' | 'furia' | 'sigilo' | 'celeridad' | 'regeneracion' | 'acierto' | 'represalia' | 'presagio' | 'bendicion' | 'frenesi'
  | 'aturdimiento' | 'veneno' | 'brecha' | 'marca' | 'lentitud' | 'debilidad' | 'silencio' | 'herida' | 'maldicion' | 'miedo' | 'quemadura' | 'condena' | 'sangrado';
export const FRENESI_MAX = 5, SANGRADO_MAX = 5;
export const NEGATIVOS: Efecto[] = ['aturdimiento', 'veneno', 'brecha', 'marca', 'lentitud', 'debilidad', 'silencio', 'herida', 'maldicion', 'miedo', 'quemadura', 'condena', 'sangrado'],
  POSITIVOS: Efecto[] = ['provocacion', 'egida', 'furia', 'sigilo', 'celeridad', 'regeneracion', 'acierto', 'represalia', 'presagio', 'bendicion'];
const quitar = (ev: Evento[], u: Unidad, efectos: Efecto[]) => { for (const k of efectos) if (u.efectos[k]) { delete u.efectos[k]; ev.push({ tipo: 'pierde', a: u.n, efecto: k }); } };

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
  /** Medidor de turno, de 0 a 100. */
  barra: number;
  /** Turnos propios que faltan para volver a usar la especial. */
  recargas: number[];
  /** Probabilidad de crítico. */
  critico: number;
  /** Niveles de sus habilidades, como en `Miembro`. */
  habilidades: number[];
  /** Lo que hace cada una a ese nivel, en el mismo orden. */
  reglas: Reglas[];
  /** Los números sueltos de sus pasivas, por el id de la pasiva. */
  pasivas: Record<string, Record<string, number>>;
  efectos: Partial<Record<Efecto, number>>;
  /** Talento de un solo uso (Isis, Juana) todavía disponible. */
  unaVez: boolean;
  /** Solo en las batallas navales. El buque insignia tiene turnos, pero no es blanco de nada; el de la reserva no juega hasta que entra de refuerzo. En el aire, el globo del zepelín está cubierto mientras le quede una góndola, y el tronco del dragón, mientras le quede una cabeza: ni actúan ni se les ataca. */
  puesto?: 'insignia' | 'reserva' | 'cubierto';
  /** Solo en las batallas aéreas. */
  altura?: Altura;
  /** Turnos propios que faltan para volver a lanzarse en picado. No lo tiene quien no puede. */
  picado?: number;
  parte?: Aeronave['parte'];
  /** Acción en la que rebrota una cabeza cortada del dragón. */
  rebrota?: number;
}

/** Las maniobras de una aeronave, donde `actuar` espera el número de una habilidad. */
export const PICADO = -1, REMONTAR = -2;

export type Evento =
  | { tipo: 'turno'; u: number }
  | { tipo: 'habilidad'; u: number; nombre: string }
  // `vida` y `proteccion` son las del afectado después del evento, para que la pantalla no tenga que recalcularlas.
  /** `esquiva`: un Presagio lo ha evitado. `reflejo`: daño sin ataque, el devuelto por los de Gilgamesh o la metralla de los de Eisenhower. `de` lo hace y nadie se mueve. */
  | { tipo: 'golpe'; de: number; a: number; cantidad: number; critico: boolean; vida: number; proteccion: number; reflejo?: true; esquiva?: true; /** Empieza otro ataque de la misma acción: se repite la animación. */ otra?: true }
  | { tipo: 'veneno'; causa: 'veneno' | 'quemadura' | 'sangrado' | 'condena' | 'rayo'; a: number; cantidad: number; vida: number; proteccion: number }
  | { tipo: 'cura'; a: number; cantidad: number; vida: number }
  | { tipo: 'sacrificio'; a: number; cantidad: number; vida: number }
  | { tipo: 'proteccion'; a: number; cantidad: number; proteccion: number; proteccionMax: number }
  | { tipo: 'efecto'; a: number; efecto: Efecto }
  | { tipo: 'pierde'; a: number; efecto: Efecto }
  | { tipo: 'aturdido'; u: number }
  | { tipo: 'resiste'; a: number }
  | { tipo: 'derrota'; a: number }
  | { tipo: 'revive'; a: number; por: number; vida: number }
  | { tipo: 'refuerzo'; a: number }
  /** `barrena`: al romperse su protección. Si ya volaba a ras de suelo, la altura no cambia. */
  | { tipo: 'altura'; a: number; altura: Altura; causa: 'sube' | 'baja' | 'pica' | 'barrena' }
  /** La altura que va a bombardear el zepelín, o null cuando ya no hay ninguna. */
  | { tipo: 'marca'; altura: Altura | null }
  | { tipo: 'fin'; ganador: 0 | 1 };

export interface Batalla {
  unidades: Unidad[];
  /** Unidad que espera una decisión, o null entre turnos. */
  activa: Unidad | null;
  ganador: 0 | 1 | null;
  /** Acciones jugadas: marca la fatiga de las curaciones. */
  acciones: number;
  rnd: () => number;
  /** Solo en las batallas aéreas: la altura que va a bombardear el zepelín, si ha elegido una. */
  marcada?: Altura | null;
  /** Lo que hacen las pasivas de todos, por el momento en que ocurre. */
  avisos: Record<string, Aviso[]>;
}

/** Una pasiva que espera su momento. Con `paraTodos` lo aprovecha cualquier aliado y no solo su dueño. */
interface Aviso { u: Unidad; numeros: Numero[]; nivel: number; lider: boolean; paraTodos: boolean }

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
    equipo.flatMap((m) => COLOSOS[m.id]?.map(({ id }) => ({ ...m, id })) ?? [m]).forEach((m, i) => {
      // Una flota: el buque insignia, los barcos en línea y la reserva (barcos.ts).
      const nave = BARCOS[m.id], aeronave = AERONAVES[m.id] ?? PARTES[m.id], heroe = HEROES[m.id] ?? nave ?? aeronave;
      if (!heroe) throw new Error(`Héroe desconocido: ${m.id}`);
      if (nave && !!nave.insignia !== (i === 0)) throw new Error('El buque insignia va el primero de la flota, y solo él');
      const e = estadisticas(heroe, m), habilidades = m.habilidades ?? [];
      const reglas = [heroe.basica, ...heroe.especiales, ...heroe.talentos].map((h, k) => reglasDe(h, habilidades[k] ?? 0));
      unidades.push({
        n: unidades.length, heroe, bando: bando as 0 | 1, nivel: m.nivel, grado: m.grado ?? 1, lider: i === 0,
        vida: e.vida, vidaMax: e.vida, proteccion: e.proteccion, proteccionMax: e.proteccion, proteccionBase: e.proteccion,
        ataque: e.ataque, defensa: e.defensa, velocidad: e.velocidad,
        barra: rnd() * 10, recargas: heroe.especiales.map((e) => (e.definitiva ? e.recarga : 0)), critico: 0.1, efectos: {}, unaVez: true, habilidades, reglas,
        pasivas: Object.fromEntries(heroe.talentos.map((t, k) => [t.id, reglas[1 + heroe.especiales.length + k].sueltos])),
        ...(nave && (i === 0 ? { puesto: 'insignia' as const } : i > EN_LINEA && { puesto: 'reserva' as const })),
        // El zepelín sale en las nubes; el dragón, con una cabeza a cada altura. Tardan en empezar: así da tiempo a ver qué es cada parte.
        ...(aeronave && { altura: aeronave.parte === 'cabeza' ? ((i - 1) as Altura) : aeronave.parte === 'tronco' ? 1 : aeronave.parte ? 2 : SALIDA[i], ...(!aeronave.sinPicado && { picado: 0 }) }),
        ...(aeronave?.parte && { parte: aeronave.parte, barra: -50, proteccion: 0, proteccionMax: 0, proteccionBase: 0, ...((aeronave.parte === 'globo' || aeronave.parte === 'tronco') && { puesto: 'cubierto' as const }) }),
      });
    });
  }
  const bat: Batalla = { unidades, activa: null, ganador: null, acciones: 0, rnd, avisos: {}, ...(unidades[0].altura !== undefined && { marcada: null }) };
  for (const u of unidades) {
    u.heroe.talentos.forEach((t, k) => {
      const i = 1 + u.heroe.especiales.length + k, nivel = u.habilidades[i] ?? 0;
      // Las de líder solo cuentan en quien manda.
      if (t.lider && !u.lider) return;
      for (const [cuando, numeros] of Object.entries(u.reglas[i].cuando)) {
        const paraTodos = cuando.endsWith('*'), refuerzos = numeros.filter((n) => n.que === 'mas' || n.que === 'menos'), resto = numeros.filter((n) => !refuerzos.includes(n));
        for (const [clave, lista] of [['refuerzo', refuerzos], [cuando.replace('*', '') || 'inicio', resto]] as const) if (lista.length) (bat.avisos[clave] ??= []).push({ u, numeros: lista, nivel, lider: !!t.lider, paraTodos });
      }
    });
  }
  // Primero los líderes, para que lo que se mide sobre la vida o la velocidad ya las tenga puestas.
  bat.avisos.inicio?.sort((x, y) => Number(y.lider) - Number(x.lider));
  for (const bando of [0, 1] as const) avisar(bat, [], 'inicio', bando);
  return bat;
}

const rival = (u: Unidad) => (1 - u.bando) as 0 | 1;
/** Las unidades en pie a las que se puede atacar, curar o mejorar. En el mar, los barcos en línea: ni el buque insignia ni la reserva. */
export const vivos = (b: Batalla, bando: 0 | 1) => b.unidades.filter((u) => u.bando === bando && u.vida > 0 && !u.puesto);
/** Las que tienen turno: las de `vivos` y los buques insignia. Los motores del zepelín y el tronco del dragón no actúan. */
const conTurno = (b: Batalla) => b.unidades.filter((u) => u.vida > 0 && u.puesto !== 'reserva' && u.puesto !== 'cubierto' && u.parte !== 'motor' && u.parte !== 'tronco');
const reserva = (b: Batalla, bando: 0 | 1) => b.unidades.filter((u) => u.bando === bando && u.puesto === 'reserva');
/** La velocidad que cuenta para los turnos. */
export const rapidez = (u: Unidad) => u.velocidad * (u.efectos.celeridad ? 1.25 : 1) * (u.efectos.lentitud ? 0.75 : 1);
const masRapido = (us: Unidad[]) => us.reduce((m, u) => (rapidez(u) > rapidez(m) ? u : m));
const es = (u: Unidad, etiqueta: Etiqueta) => u.heroe.etiquetas.includes(etiqueta);
/** Los números de la habilidad de líder que recibe, si la de su bando es la de ese héroe. Vale aunque el líder haya caído. */
const conLider = (b: Batalla, u: Unidad, id: string) => {
  const lider = b.unidades.find((x) => x.bando === u.bando && x.lider)!;
  return lider.heroe.id === id && afinidad(lider.heroe, u.heroe) === 'toda' ? lider.pasivas[id] : undefined;
};
/** Los números de una pasiva, si alguien en pie de ese bando la tiene. */
const pasivaDe = (b: Batalla, bando: 0 | 1, id: string) => vivos(b, bando).find((x) => x.pasivas[id] && x.heroe.id === id)?.pasivas[id];
const masHerido = (us: Unidad[]) => us.reduce((m, x) => (x.vida / x.vidaMax < m.vida / m.vidaMax ? x : m));
const menosVida = (us: Unidad[]) => us.reduce((m, u) => (u.vida < m.vida ? u : m));

/** Curaciones y veneno se miden sobre vida más protección, para que pesen lo mismo en cualquier nivel. */
const aguante = (u: Unidad) => u.vidaMax + u.proteccionMax;
const defensaReal = (u: Unidad) => (u.defensa + (u.pasivas.vercingetorix?.defensa ?? 0) * (u.efectos.frenesi ?? 0)) * (u.efectos.egida ? 1.5 : 1) * (u.efectos.brecha ? 0.5 : 1) * (u.efectos.quemadura ? 0.75 : 1);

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
    .sort((x, y) => (100 - x.barra) / rapidez(x) - (100 - y.barra) / rapidez(y));
}

/** El cielo que hay ahora, si es el que se pregunta. */
const hayCielo = (b: Batalla, id: string) => { const c = cielo(b.acciones); return b.marcada !== undefined && c.activo && c.id === id; };
/** Por cuánto multiplica el daño la diferencia de alturas. Las bombas del zepelín no la tienen en cuenta. */
export const factorAltura = (b: Batalla, de: Unidad, a: Unidad) =>
  de.altura === undefined || a.altura === undefined || de.parte === 'popa' ? 1 : VENTAJA[de.altura - a.altura + 2] * (de.altura < a.altura && hayCielo(b, 'sol') ? DESLUMBRA : 1);
/** Por qué no puede hacer ahora esa maniobra, o '' si puede. */
export const impide = (u: Unidad, maniobra: number) =>
  maniobra === REMONTAR ? (u.altura === 2 ? 'Ya está en las nubes' : '')
  : u.picado === undefined ? 'Es demasiado pesado para lanzarse en picado' : u.picado ? `En recarga: ${u.picado}` : u.altura ? '' : 'Necesita altura';

function mover(ev: Evento[], a: Unidad, d: number, causa: Extract<Evento, { tipo: 'altura' }>['causa']) {
  const altura = Math.max(0, Math.min(2, a.altura! + d)) as Altura;
  if (a.vida <= 0 || (altura === a.altura && causa !== 'barrena')) return;
  a.altura = altura;
  ev.push({ tipo: 'altura', a: a.n, altura, causa });
}
/** Al romperse su protección, una aeronave pierde una altura; si vuela a ras de suelo, medidor de turno. */
function barrena(ev: Evento[], a: Unidad) {
  if (!a.altura) a.barra -= EN_BARRENA;
  mover(ev, a, -1, 'barrena');
}
function marcar(b: Batalla, ev: Evento[], altura: Altura | null) {
  b.marcada = altura;
  ev.push({ tipo: 'marca', altura });
}
/** Lo que le pasa a un coloso al perder una parte. */
function romper(b: Batalla, ev: Evento[], a: Unidad) {
  if (a.parte === 'cabeza') {
    a.rebrota = b.acciones + REBROTE;
    if (!b.unidades.some((x) => x.parte === 'cabeza' && x.vida > 0)) delete b.unidades.find((x) => x.parte === 'tronco')!.puesto;
    return;
  }
  const partes = b.unidades.filter((x) => x.parte && x.vida > 0), globo = partes.find((x) => x.parte === 'globo');
  if (a.parte === 'motor') for (const x of partes) mover(ev, x, -1, 'baja');
  if (a.parte === 'popa' && b.marcada !== null) marcar(b, ev, null);
  if (a.parte === 'globo') for (const x of partes) { x.vida = 0; ev.push({ tipo: 'derrota', a: x.n }); }
  else if (globo && !partes.some((x) => x.parte === 'proa' || x.parte === 'popa')) delete globo.puesto;
}

/** Copia de la batalla para probar una jugada, sin azar. */
function copiar(b: Batalla): Batalla {
  const unidades = b.unidades.map((u) => ({ ...u, efectos: { ...u.efectos }, recargas: [...u.recargas] }));
  return { ...b, unidades, activa: unidades[b.activa!.n], rnd: () => 0.5, avisos: Object.fromEntries(Object.entries(b.avisos).map(([k, xs]) => [k, xs.map((x) => ({ ...x, u: unidades[x.u.n] }))])) };
}
/** Lo buena que es la situación para un bando. Cada unidad en pie suma por estarlo, por su vida, por su altura y por lo cerca que está de actuar. */
function valorar(b: Batalla, bando: 0 | 1): number {
  const c = cielo(b.acciones + 1), tormenta = c.id === 'tormenta' && (c.activo || c.faltan <= 2);
  let total = 0;
  for (const x of b.unidades) {
    if (x.vida <= 0) continue;
    const recarga = (x.picado ?? 0) + x.recargas.reduce((s, r) => s + r, 0), altura = tormenta && x.altura === 2 ? 0 : x.altura!;
    const v = 0.7 + (x.vida + x.proteccion) / (x.vidaMax + x.proteccionMax) + 0.12 * altura + 0.0012 * x.barra - 0.004 * recarga - (!x.parte && x.altura === b.marcada ? 0.35 : 0);
    total += x.bando === bando ? v : -v;
  }
  return total;
}
/** En el aire no basta con pegar: prueba cada jugada en una copia y se queda con la que mejor lo deja. */
function maniobrar(b: Batalla, u: Unidad) {
  const blancos = objetivos(b, u), jugadas: { habilidad: number; objetivo: Unidad }[] = [];
  const probar = (habilidad: number, apunta: boolean) => { for (const objetivo of apunta ? blancos : blancos.slice(0, 1)) jugadas.push({ habilidad, objetivo }); };
  probar(0, true);
  if (!u.efectos.silencio) u.recargas.forEach((r, i) => { if (!r) probar(i + 1, u.heroe.especiales[i].aEnemigo); });
  if (!u.parte) for (const m of [PICADO, REMONTAR]) if (!impide(u, m)) probar(m, m === PICADO);
  let mejor = jugadas[0], nota = -Infinity;
  for (const j of jugadas) {
    const c = copiar(b);
    c.activa = c.unidades[u.n];
    actuar(c, j.habilidad, c.unidades[j.objetivo.n]);
    const v = valorar(c, u.bando);
    if (v > nota) { nota = v; mejor = j; }
  }
  return mejor;
}

/** Regla del enemigo y del botón Auto: en el aire, la de `maniobrar`; si no, la última especial disponible, o el básico, al rival con menos vida. Con `refuerzo`, lo que toca es `reforzar` con él: un buque insignia cubre antes que nada el hueco de su línea. */
export function decidir(b: Batalla, u: Unidad): { habilidad: number; objetivo: Unidad; refuerzo?: Unidad } {
  if (u.altura !== undefined) return maniobrar(b, u);
  return { habilidad: u.efectos.silencio ? 0 : u.recargas.lastIndexOf(0) + 1, objetivo: menosVida(objetivos(b, u)), refuerzo: refuerzos(b)[0] };
}

/** Barcos de la reserva que el buque insignia activo puede llamar ahora: hace falta un hueco en su línea. */
export const refuerzos = (b: Batalla): Unidad[] =>
  b.activa?.puesto === 'insignia' && vivos(b, b.activa.bando).length < EN_LINEA ? reserva(b, b.activa.bando) : [];

/** Objetivo que se ofrece al jugador: el enemigo que tenía fijado mientras pueda atacarle; si no, el de `decidir`. */
export const objetivoInicial = (b: Batalla, u: Unidad, fijado: Unidad | null) =>
  fijado && objetivos(b, u).includes(fijado) ? fijado : decidir(b, u).objetivo;

/** Pone un efecto. En quien está en su turno dura uno más, porque se descuenta al acabarlo. */
function poner(b: Batalla, ev: Evento[], a: Unidad, efecto: Efecto, turnos: number) {
  if (a.vida <= 0) return;
  const resiste = efecto === 'aturdimiento' ? a.pasivas.quijote?.resiste : efecto === 'veneno' || efecto === 'brecha' ? a.pasivas.rostam?.resiste : undefined;
  if (resiste && b.rnd() * 100 < resiste) { ev.push({ tipo: 'resiste', a: a.n }); return; }
  const firme = NEGATIVOS.includes(efecto) && conLider(b, a, 'lincoln')?.firme;
  if (firme && b.rnd() * 100 < firme && --turnos <= 0) { ev.push({ tipo: 'resiste', a: a.n }); return; }
  if (a.efectos.bendicion && NEGATIVOS.includes(efecto)) { ev.push({ tipo: 'resiste', a: a.n }); return; }
  if (a.efectos.maldicion && POSITIVOS.includes(efecto)) return;
  if (efecto === 'sangrado') a.efectos.sangrado = Math.min(SANGRADO_MAX, (a.efectos.sangrado ?? 0) + turnos);
  // Un efecto repetido no acorta el que ya había.
  else a.efectos[efecto] = Math.max(a.efectos[efecto] ?? 0, turnos + (a === b.activa ? 1 : 0));
  ev.push({ tipo: 'efecto', a: a.n, efecto });
}

const fatiga = (b: Batalla) => (b.acciones >= FATIGA_TOTAL ? 0 : b.acciones >= FATIGA_MEDIA ? 0.5 : 1);

/** Devuelve puntos de vida a un aliado en pie. */
function sanar(b: Batalla, ev: Evento[], a: Unidad, puntos: number) {
  if (a.efectos.veneno || a.efectos.quemadura) puntos *= 1 - (pasivaDe(b, rival(a), 'sherman')?.quemada ?? 0) / 100;
  if (es(a, 'Al-Ándalus')) puntos *= 1 + (pasivaDe(b, a.bando, 'averroes')?.colliget ?? 0) / 100;
  const cantidad = Math.min(a.vidaMax - a.vida, Math.round(puntos * fatiga(b)));
  if (cantidad <= 0 || a.vida <= 0 || a.efectos.herida) return;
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
  avisar(b, ev, 'resucita', a.bando, a);
}

/** El daño de su ataque básico, en partes de su ataque: quien asiste o contraataca da de un golpe lo que suele dar en varios. 0 en quien no hace daño: los que curan e Isabel. */
const GOLPES: Record<string, number> = { dano: 1, puro: 1, doble: 2, triple: 3 };
const basico = (u: Unidad) => { const n = u.reglas[0].cuando['']?.find((x) => GOLPES[x.que]); return n ? (GOLPES[n.que] * n.valores[u.habilidades[0] ?? 0]) / 100 : 0; };
const alAzar = (b: Batalla, us: Unidad[]) => us[Math.floor(b.rnd() * us.length)];
/** Compañeros que pueden asistir a la unidad: los que siguen en pie, no están aturdidos y atacan con su básica. */
const asistentes = (b: Batalla, u: Unidad) => vivos(b, u.bando).filter((x) => x !== u && !x.efectos.aturdimiento && basico(x));
/** Asistencia: `quien` acompaña con su básico el ataque de `para`. El golpeado no puede devolverlo. */
function asistir(b: Batalla, ev: Evento[], quien: Unidad, objetivo: Unidad, para: Unidad) {
  if (quien.vida <= 0 || objetivo.vida <= 0) return;
  ev.push({ tipo: 'habilidad', u: quien.n, nombre: 'Asistencia' });
  golpear(b, ev, quien, objetivo, basico(quien) * (1 + (quien.pasivas.guanyu?.asiste ?? 0) / 100));
  for (const x of [quien, para]) avisar(b, ev, 'companera', x);
  avisar(b, ev, 'asiste', quien);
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
  if (a.vida <= 0 || a.efectos.herida) return;
  const n = Math.round(a.proteccionMax * parte * fatiga(b));
  if (aumenta) a.proteccionMax = Math.min(a.proteccionMax + n, Math.round(a.vidaMax * parteProteccion(a.nivel) * 2));
  const cantidad = Math.min(a.proteccionMax - a.proteccion, n);
  if (cantidad <= 0) return;
  a.proteccion += cantidad;
  ev.push({ tipo: 'proteccion', a: a.n, cantidad, proteccion: a.proteccion, proteccionMax: a.proteccionMax });
}

function herir(b: Batalla, ev: Evento[], a: Unidad, e: Extract<Evento, { tipo: 'golpe' | 'veneno' }>) {
  ev.push(e);
  const absorbe = Math.min(a.proteccion, e.cantidad), sano = a.vida >= a.vidaMax / 2;
  a.proteccion = e.proteccion = a.proteccion - absorbe;
  a.vida = e.vida = Math.max(0, a.vida - (e.cantidad - absorbe));
  if (a.vida > 0) {
    if (absorbe && !a.proteccion && a.altura !== undefined && !a.parte) barrena(ev, a);
    if (a.unaVez && a.vida < a.vidaMax / 2 && b.avisos.mitad?.some((x) => x.u === a)) { a.unaVez = false; avisar(b, ev, 'mitad', a); }
    if (sano && a.vida < a.vidaMax / 2) avisar(b, ev, 'cruzaMitad', a);
    return;
  }
  // Juana se salva a sí misma, y Tubman, a otro aliado.
  const salva = a.heroe.id === 'juana' && a.unaVez ? a : vivos(b, a.bando).find((x) => x.heroe.id === 'tubman' && x.unaVez);
  if (salva?.unaVez) {
    salva.unaVez = false;
    a.vida = e.vida = 1;
    ev.push({ tipo: 'resiste', a: a.n });
    avisar(b, ev, 'salva', salva, a);
    return;
  }
  a.efectos = {};
  ev.push({ tipo: 'derrota', a: a.n });
  if (a.parte) romper(b, ev, a);
  // Ha caído aunque vuelva: las pasivas lo cuentan mientras sigue en el suelo, y sus sucesos van detrás del de revivir para que en pantalla se levante enseguida.
  const alCaer: Evento[] = [];
  avisar(b, alCaer, 'alCaer', a);
  avisar(b, alCaer, 'caeAliado', a.bando, a);
  avisar(b, alCaer, 'caeEnemigo', rival(a), a);
  for (const bando of [0, 1] as const) avisar(b, alCaer, 'caeAlguien', bando, a);
  const salvador = a.heroe.id === 'inmortal' && a.unaVez ? a : vivos(b, a.bando).find((u) => u.heroe.id === 'isis' && u.unaVez);
  if (salvador) {
    salvador.unaVez = false;
    revivir(b, ev, a, salvador, salvador.pasivas[salvador.heroe.id].vuelve / 100);
    avisar(b, ev, 'vuelve', salvador, a);
  }
  ev.push(...alCaer);
}
/** ¿Ha caído en esta acción? Cuenta aunque haya vuelto a la vida. */
const haCaido = (ev: Evento[], x: Unidad) => ev.some((e) => e.tipo === 'derrota' && e.a === x.n);

const positivos = (u: Unidad) => POSITIVOS.filter((k) => u.efectos[k]).length;
/** El esplendor de Al-Ándalus: conserva al menos el 70 % de la vida. */
const sano = (u: Unidad) => u.vida >= u.vidaMax * 0.7;
const conMasAtaque = (us: Unidad[]) => us.reduce((m, x) => (x.ataque > m.ataque ? x : m));

/** Lo que comparten los números de una misma acción: quién la hace, contra quién y a quién se ha elegido ya. */
/** Los que recibe cada ataque de una acción. Un ataque de varios golpes se devuelve una sola vez; dos ataques, dos, y cuando han acabado los dos. */
type Atacados = Set<Unidad>[];
interface Jugada {
  atacados: Atacados;
  b: Batalla;
  ev: Evento[];
  /** Dueño de la habilidad. */
  u: Unidad;
  objetivo?: Unidad;
  /** Aliado al que le toca aprovechar una pasiva de otro. */
  el?: Unidad;
  aliados: Unidad[];
  enemigos: Unidad[];
  elegidos: Record<string, Unidad[]>;
  /** Efectos que tenía cada uno antes de empezar: las condiciones miran estos, no los que pone la propia habilidad. */
  antes: Record<number, Unidad['efectos']>;
  sueltos: Record<string, number>;
  revive?: true;
  /** Si alguno de sus golpes ha sido crítico, y el daño que suman. */
  critico: boolean;
  hecho: number;
}

/** ¿Tiene la etiqueta? Con &, alguna de ellas; con !, ninguna. */
const encaja = (x: Unidad, de?: string): boolean => !de || (de[0] === '!' ? !encaja(x, de.slice(1)) : de.split('&').some((t) => es(x, t as Etiqueta)));

/** A quién señala un número. Se elige una vez por acción: el aliado más herido sigue siendo el mismo después de curarlo. */
function apuntar(j: Jugada, quien: string, de?: string): Unidad[] {
  const { b, u, objetivo } = j, uno = (us: Unidad[], elige: (us: Unidad[]) => Unidad) => (us.length ? [elige(us)] : []);
  const aliados = j.aliados.filter((x) => x.vida > 0), enemigos = j.enemigos.filter((x) => x.vida > 0), suyos = aliados.filter((x) => encaja(x, de));
  switch (quien) {
    case 'yo': return [u];
    case 'el': return j.el && encaja(j.el, de) ? [j.el] : [];
    case 'obj': return objetivo ? [objetivo] : [];
    case 'al': return suyos;
    case 'otros': return suyos.filter((x) => x !== u);
    case 'suyos': return j.b.unidades.filter((x) => x.bando === u.bando && x.vida > 0 && afinidad(u.heroe, x.heroe) === 'toda' && encaja(x, de));
    case 'lider': return b.unidades.filter((x) => x.bando === u.bando && x.lider && x.vida > 0);
    case 'azar': return uno(suyos.filter((x) => x !== u), (us) => alAzar(b, us));
    case 'enazar': return uno(enemigos, (us) => alAzar(b, us));
    case 'her': return uno(suyos, masHerido);
    case 'noher': return suyos.filter((x) => x !== j.elegidos.her?.[0]);
    case 'heridos': return [...suyos].sort((x, y) => x.vida / x.vidaMax - y.vida / y.vidaMax).slice(0, 2);
    case 'mejor': return uno(suyos.filter((x) => x !== u), conMasAtaque);
    case 'en': return enemigos;
    case 'enotros': return enemigos.filter((x) => x !== objetivo);
    case 'otrodebil': return uno(enemigos.filter((x) => x !== objetivo), menosVida);
    case 'debil': return uno(enemigos, menosVida);
    case 'debilvisible': return uno(objetivos(b, u), menosVida);
    case 'rapido': return uno(enemigos, masRapido);
    case 'lento': return uno(enemigos, (us) => us.reduce((m, x) => (rapidez(x) < rapidez(m) ? x : m)));
    case 'fuerte': return uno(enemigos, conMasAtaque);
    case 'bajo': return uno(suyos.filter((x) => x !== u), (us) => us.reduce((m, x) => (x.altura! < m.altura! ? x : m)));
    case 'abajo': return enemigos.filter((x) => x.altura! < u.altura!);
    case 'nubes': return enemigos.filter((x) => x.altura === 2);
    case 'misma': return enemigos.filter((x) => x.altura === u.altura);
    case 'marcados': return enemigos.filter((x) => x.altura === b.marcada);
    case 'fuertes': return [...enemigos].sort((x, y) => y.ataque - x.ataque).slice(0, 2);
  }
  throw new Error(`Objetivo desconocido: ${quien}`);
}

/** ¿Se cumple la condición? `yo` es quien golpea, recibe o actúa, y `otro`, el que tiene enfrente. */
function cumple(b: Batalla, condicion: string, yo: Unidad, otro: Unidad, dueno: Unidad, j?: Jugada): boolean {
  if (condicion[0] === '!') return !cumple(b, condicion.slice(1), yo, otro, dueno, j);
  const [que, dato = ''] = condicion.split('='), suyos = j?.antes[otro.n] ?? otro.efectos;
  switch (que) {
    case 'conpositivo': return POSITIVOS.some((k) => suyos[k]);
    case 'barraalta': return otro.barra > 50;
    case 'critico': return j!.critico;
    case 'entero': return otro.vida === otro.vidaMax;
    case 'baja': return b.unidades.some((x) => x.bando !== yo.bando && x.vida <= 0);
    case 'caido': return b.unidades.some((x) => x.bando === yo.bando && x.vida <= 0);
    case 'sinegida': return !suyos.egida;
    case 'provoca': return !!suyos.provocacion;
    case 'asedio': return !!(suyos.provocacion || suyos.egida);
    case 'abierto': return !!(suyos.brecha || suyos.marca);
    case 'negativo': return NEGATIVOS.some((k) => suyos[k]);
    case 'mitad': return otro.vida < otro.vidaMax / 2;
    case 'es': return encaja(otro, dato);
    case 'lento': return rapidez(otro) < rapidez(yo);
    case 'rapido': return rapidez(otro) > rapidez(yo);
    case 'masvida': return otro.vida / otro.vidaMax > yo.vida / yo.vidaMax;
    case 'menosvida': return otro.vida / otro.vidaMax < yo.vida / yo.vidaMax;
    case 'yoprot': return yo.proteccion > 0;
    case 'yoprovoca': return !!yo.efectos.provocacion;
    case 'yopositivo': return positivos(yo) > 0;
    case 'yofrenesi': return (yo.efectos.frenesi ?? 0) >= 3;
    case 'yomitad': return yo.vida < yo.vidaMax / 2;
    case 'yosano': return sano(yo);
    case 'con': return vivos(b, yo.bando).some((x) => x !== yo && encaja(x, dato));
    case 'conheroe': return vivos(b, yo.bando).some((x) => x.heroe.id === dato);
    case 'conlider': return b.unidades.some((x) => x.bando === yo.bando && x.lider && x !== yo && x.vida > 0);
    case 'provocajefe': return !!dueno.efectos.provocacion;
    case 'derrota': return haCaido(j!.ev, j!.objetivo!);
    case 'sinrevivir': return !j!.revive;
    case 'prob': return b.rnd() * 100 < j!.sueltos.prob;
    case 'objes': return encaja(j!.objetivo!, dato);
    case 'objotro': return j!.objetivo !== dueno;
    case 'objaliado': return j!.objetivo!.bando === dueno.bando;
    case 'eles': return encaja(j!.el!, dato);
    case 'nubes': return otro.altura === 2;
    case 'debajo': return otro.altura! < dueno.altura!;
    case 'elegida': return !!j!.el!.efectos.egida;
  }
  if (POSITIVOS.includes(que as Efecto) || NEGATIVOS.includes(que as Efecto)) return !!suyos[que as Efecto];
  if (que.startsWith('yo')) return cumple(b, condicion.slice(2), yo, yo, dueno, j);
  // Lo que un aliado recibe puede depender del enemigo elegido.
  if (que.startsWith('obj')) return cumple(b, condicion.slice(3), yo, j!.objetivo!, dueno, j);
  throw new Error(`Condición desconocida: ${condicion}`);
}

/** Cuántos hay de lo que se cuenta «por cada uno». */
function contar(b: Batalla, que: string, yo: Unidad, otro: Unidad): number {
  const [cuenta, de] = que.split('/');
  switch (cuenta) {
    case 'otros': return vivos(b, yo.bando).filter((x) => x !== yo && encaja(x, de)).length;
    case 'bajas': return b.unidades.filter((x) => x.bando !== yo.bando && x.vida <= 0).length;
    case 'sangrado': return otro.efectos.sangrado ?? 0;
    case 'caidos': return b.unidades.filter((x) => x.bando === yo.bando && x.vida <= 0).length;
    case 'enemigos': return vivos(b, rival(yo)).length;
    case 'negativos': return NEGATIVOS.filter((k) => otro.efectos[k]).length;
    case 'positivos': return positivos(yo);
    case 'frenesi': return yo.efectos.frenesi ?? 0;
    case 'sufrenesi': return otro.efectos.frenesi ?? 0;
    case 'perdida': return 1 - yo.vida / yo.vidaMax;
  }
  throw new Error(`Cuenta desconocida: ${que}`);
}

/** Lo que las pasivas en pie, y la del líder aunque haya caído, suben el daño de quien golpea y bajan el que recibe el golpeado. */
function refuerzo(b: Batalla, de: Unidad, a: Unidad): number {
  let total = 1;
  for (const { u, numeros, nivel, lider } of b.avisos.refuerzo ?? []) {
    if (u.vida <= 0 && !lider) continue;
    for (const n of numeros) {
      const [yo, otro, signo] = n.que === 'mas' ? [de, a, 1] : [a, de, -1];
      if (u.bando !== yo.bando || !encaja(yo, n.de) || (n.quien === 'yo' && u !== yo) || (n.quien === 'otros' && u === yo) || (n.quien === 'suyos' && afinidad(u.heroe, yo.heroe) !== 'toda')) continue;
      if (n.si.every((c) => cumple(b, c, yo, otro, u))) total *= 1 + (signo * n.valores[nivel] * (n.cada ? contar(b, n.cada, yo, otro) : 1)) / 100;
    }
  }
  return total;
}

/** Hace lo que dice un número de una habilidad sobre uno de los que señala. */
function hacer(j: Jugada, x: Unidad, n: Numero, v: number) {
  const { b, ev, u } = j;
  const pegar = (parte: number, puro = false) => {
    const desde = ev.length;
    j.hecho += golpear(b, ev, u, x, parte / 100, j.atacados, puro || !!j.sueltos.certero);
    j.critico ||= ev.slice(desde).some((e) => e.tipo === 'golpe' && e.de === u.n && e.critico && !e.reflejo);
  };
  switch (n.que) {
    case 'dano': pegar(v); return;
    case 'otra': otroAtaque(ev, j.atacados, () => pegar(v)); return;
    case 'puro': pegar(v, true); return;
    case 'danovida': pegar(v * u.vidaMax / u.ataque); return;
    case 'doble': case 'triple': for (let i = n.que === 'doble' ? 2 : 3; i; i--) pegar(v); return;
    case 'detona': {
      const veces = (x.efectos.sangrado ?? 0) + (x.efectos.veneno ? 1 : 0) + (x.efectos.quemadura ? 1 : 0);
      quitar(ev, x, ['sangrado', 'veneno', 'quemadura']);
      if (veces) pegar(v * veces);
      return;
    }
    case 'drena': sanar(b, ev, x, j.hecho * v / 100); return;
    case 'hechiza': {
      const otros = j.enemigos.filter((e) => e !== x && e.vida > 0);
      if (otros.length) golpear(b, ev, x, menosVida(otros), basico(x) * (1 + (j.sueltos.hechizo ?? 0) / 100));
      else golpear(b, ev, u, x, j.sueltos.solo / 100, j.atacados);
      return;
    }
    case 'cura': curar(b, ev, x, v / 100); return;
    case 'prot': proteger(b, ev, x, v / 100); return;
    case 'protmax': proteger(b, ev, x, v / 100, true); return;
    case 'sacrificio': sacrificar(ev, x, v / 100); return;
    case 'revive': {
      // Con la fatiga, como las curaciones: si no, podría alargar la batalla sin fin.
      const caidos = b.unidades.filter((c) => c.bando === u.bando && c.vida <= 0 && !c.puesto);
      if (!caidos.length || !fatiga(b)) return;
      j.revive = true;
      revivir(b, ev, conMasAtaque(caidos), u, (v / 100) * fatiga(b));
      return;
    }
    case 'asistemejor': case 'asisteazar': {
      const otros = asistentes(b, u).filter((c) => encaja(c, n.de));
      if (otros.length) asistir(b, ev, n.que === 'asistemejor' ? conMasAtaque(otros) : alAzar(b, otros), j.objetivo!, u);
      return;
    }
  }
  // Lo demás solo tiene sentido en quien sigue en pie.
  if (x.vida <= 0) return;
  switch (n.que) {
    case 'barra': x.barra += v; return;
    case 'quita': x.barra -= v; return;
    case 'roba': robarBarra(u, x, v); return;
    case 'sube': mover(ev, x, 1, 'sube'); return;
    case 'baja': if (!x.parte) mover(ev, x, -1, 'baja'); return; // a un coloso no lo mueven los golpes
    case 'actua': x.barra = Math.max(x.barra, 100); return;
    case 'frenesi': frenesi(ev, x, v); return;
    case 'limpia': quitar(ev, x, NEGATIVOS); return;
    case 'disipa': quitar(ev, x, POSITIVOS); return;
    case 'disipauno': quitar(ev, x, POSITIVOS.filter((e) => x.efectos[e]).slice(0, 1)); return;
    case 'robaefectos': case 'robaefecto':
      if (u.vida > 0) for (const k of POSITIVOS.filter((e) => x.efectos[e]).slice(0, n.que === 'robaefecto' ? 1 : undefined)) { poner(b, ev, u, k, x.efectos[k]!); quitar(ev, x, [k]); }
      return;
    case 'copia': for (const k of POSITIVOS) if (j.antes[j.objetivo!.n]?.[k]) poner(b, ev, x, k, j.antes[j.objetivo!.n][k]!); return;
    case 'contagia': case 'traspasa': {
      // Contagia lo que lleva el enemigo elegido; traspasa se libra de lo suyo.
      const de = n.que === 'contagia' ? j.objetivo! : u, lleva = { ...de.efectos };
      if (n.que === 'traspasa') quitar(ev, u, NEGATIVOS);
      for (const k of NEGATIVOS) if (lleva[k] && k !== 'aturdimiento') poner(b, ev, x, k, lleva[k]!);
      return;
    }
    case 'alarga': for (const k of NEGATIVOS) if (x.efectos[k] && k !== 'sangrado' && k !== 'aturdimiento') x.efectos[k]! += v; return;
    case 'prolonga': for (const k of POSITIVOS) if (x.efectos[k]) x.efectos[k]! += v; return;
    case 'acorta': for (let i = 0; i < v; i++) adelantar(x); return;
    case 'retrasa': retrasar(x, v); return;
    case 'frena': frenar(x, v); return;
    case 'velocidad': x.velocidad += v; return;
    case 'velocidadtope': x.velocidad = Math.max(x.velocidad, Math.min(120, x.velocidad + v)); return;
    case 'defensa': x.defensa += v; return;
    case 'ataque': x.ataque *= 1 + v / 100; return;
    case 'criticoes': x.critico += v / 100 - 0.1; return;
    case 'critico': x.critico += v / 100; return;
    case 'vidamax': x.vida = x.vidaMax = Math.round(x.vidaMax * (1 + v / 100)); return;
    case 'escudo': x.proteccion = x.proteccionMax = Math.round(x.proteccionMax * (1 + v / 100)); return;
  }
  if (POSITIVOS.includes(n.que as Efecto) || NEGATIVOS.includes(n.que as Efecto)) return poner(b, ev, x, n.que as Efecto, v);
  throw new Error(`Acción desconocida: ${n.que}`);
}

/** Ejecuta los números de una habilidad en el orden de su texto. Los seguidos que van a los mismos se hacen de uno en uno: primero todo lo de un aliado, luego lo del siguiente. Devuelve los atacados, para que respondan. */
function ejecutar(b: Batalla, ev: Evento[], u: Unidad, numeros: Numero[], nivel: number, objetivo?: Unidad, sueltos: Record<string, number> = {}, el?: Unidad, antes?: Jugada['antes']): Atacados {
  const j: Jugada = { atacados: [new Set()], b, ev, u, objetivo, el, sueltos, aliados: vivos(b, u.bando), enemigos: vivos(b, rival(u)), elegidos: {}, critico: false, hecho: 0, antes: antes ?? (numeros.some((n) => n.si.length || n.otros.length || n.que === 'copia') ? Object.fromEntries(b.unidades.map((x) => [x.n, { ...x.efectos }])) : {}) };
  for (let i = 0; i < numeros.length;) {
    const { quien } = numeros[i];
    let fin = i;
    while (numeros[fin]?.quien === quien) fin++;
    const grupo = numeros.slice(i, fin), listas = grupo.map((n) => (j.elegidos[quien + (n.de ? '/' + n.de : '')] ??= apuntar(j, quien, n.de)));
    for (const x of new Set(listas.flat())) {
      for (const [k, n] of grupo.entries()) {
        if (!listas[k].includes(x)) continue;
        // Lo que un aliado saca de su golpe depende de a quién golpea, no de él mismo.
        const yo = el ?? u, otro = quien === 'el' && objetivo ? objetivo : x;
        if (!n.si.every((c) => cumple(b, c, yo, otro, u, j))) continue;
        let v = n.valores[nivel];
        for (const o of n.otros) if (o.desde <= nivel) { if (o.modo === '+') v += o.valores[nivel] * contar(b, o.cada!, yo, otro); else if (o.si.every((c) => cumple(b, c, yo, otro, u, j))) v = o.valores[nivel]; }
        hacer(j, x, n, n.cada ? v * contar(b, n.cada, yo, otro) : v);
      }
    }
    i = fin;
  }
  return j.atacados;
}

/** Llega el momento de las pasivas que esperan `cuando`. `quien` es a quien le pasa, o el bando entero. */
function avisar(b: Batalla, ev: Evento[], cuando: string, quien: Unidad | 0 | 1, objetivo?: Unidad, antes?: Jugada['antes']) {
  for (const { u, numeros, nivel, lider, paraTodos } of b.avisos[cuando] ?? []) {
    // La habilidad de líder vale aunque el líder haya caído. Quien cae aún hace lo que hace al caer.
    if (u.vida <= 0 && !lider && cuando !== 'alCaer') continue;
    if (typeof quien === 'number' ? u.bando !== quien : paraTodos ? u.bando !== quien.bando || (lider && afinidad(u.heroe, quien.heroe) !== 'toda') : u !== quien) continue;
    const sueltos = Object.assign({}, ...Object.values(u.pasivas));
    responder(b, ev, u, ejecutar(b, ev, u, numeros, nivel, objetivo, sueltos, paraTodos && typeof quien !== 'number' ? quien : undefined, antes));
  }
}

/** Devuelve el daño hecho. Un golpe `puro` no se esquiva y no cuenta con la defensa. Sin `atacados`, como en las asistencias y los contragolpes, nadie lo devuelve. */
function golpear(b: Batalla, ev: Evento[], de: Unidad, a: Unidad, mult: number, atacados?: Atacados, puro = false): number {
  if (de.vida <= 0 || a.vida <= 0 || !mult) return 0;
  if (a.efectos.presagio && !puro && de.bando !== a.bando) {
    delete a.efectos.presagio;
    ev.push({ tipo: 'golpe', de: de.n, a: a.n, cantidad: 0, critico: false, vida: a.vida, proteccion: a.proteccion, esquiva: true });
    return 0;
  }
  const critico = b.rnd() < de.critico + (de.efectos.acierto ? 0.25 : 0) + (de.pasivas.aquiles?.griegos ?? 0) / 100 * vivos(b, de.bando).filter((x) => x !== de && es(x, 'Grecia')).length;
  const bruto = Math.max(1, Math.round(
    de.ataque * mult * (critico ? (de.pasivas.patton?.critico ?? 150) / 100 : 1) * (0.9 + b.rnd() * 0.2) * 100 / (100 + (puro ? 0 : defensaReal(a)) * (1 - (conLider(b, de, 'soliman')?.ignora ?? 0) / 100))
      * (critico ? 1 + (a.pasivas.aquiles1?.talon ?? 0) / 100 : 1)
      * (de.efectos.furia ? 1.3 : 1) * (de.efectos.debilidad ? 0.75 : 1) * (a.efectos.marca ? 1.25 : 1) * (1 + 0.06 * (de.efectos.frenesi ?? 0)) * refuerzo(b, de, a) * factorAltura(b, de, a),
  ));
  const cantidad = Math.min(bruto, Math.round(a.vidaMax * (a.pasivas.rasputin?.tope ?? Infinity) / 100));
  // Lo que llevaba antes del golpe: si cae, lo pierde.
  const antes = { [a.n]: { ...a.efectos } };
  herir(b, ev, a, { tipo: 'golpe', de: de.n, a: a.n, cantidad, critico, vida: 0, proteccion: 0 });
  if (a.efectos.miedo) a.barra -= 10;
  avisar(b, ev, 'golpeado', a, de);
  if (critico) avisar(b, ev, 'critico', de, a);
  const botin = (conLider(b, de, 'chingshih')?.botin ?? 0) + (de.pasivas.barbanegra?.botin ?? 0);
  if (botin) saquear(b, ev, de, cantidad * botin / 100);
  // Entre compañeros (el hechizo de Ishtar) no se devuelve ni se premia nada.
  if (de.bando !== a.bando) {
    avisar(b, ev, 'golpea', de, a, antes);
    const devuelve = conLider(b, a, 'gilgamesh')?.devuelve;
    if (devuelve) herir(b, ev, de, { tipo: 'golpe', de: a.n, a: de.n, cantidad: Math.max(1, Math.round(cantidad * devuelve / 100)), critico: false, vida: 0, proteccion: 0, reflejo: true });
  }
  if (de.bando !== a.bando) atacados?.at(-1)!.add(a);
  return cantidad;
}

/** Acaba la acción de `de`: por cada ataque, cada atacado que siga en pie y sin aturdir lo devuelve, si le toca con los efectos que el ataque le haya dejado. */
function responder(b: Batalla, ev: Evento[], de: Unidad, atacados: Atacados) {
  for (const a of atacados.flatMap((x) => [...x])) {
    const prob = a.pasivas.leonidas?.prob ?? (a.efectos.provocacion ? a.pasivas.samurai?.prob : undefined), represalia = !!a.efectos.represalia;
    // Vuelve contra quien atacó, salvo que un compañero suyo provoque.
    const contra = (x: Unidad) => { const validos = objetivos(b, x); return validos.includes(de) ? de : validos[0]; };
    if (a.heroe.id === 'terracota' && a.vida > 0 && de.vida > 0 && b.rnd() * 100 < a.pasivas.terracota.prob) {
      const suyos = asistentes(b, a).filter((x) => es(x, 'China'));
      if (suyos.length) { const quien = alAzar(b, suyos); asistir(b, ev, quien, contra(quien), a); }
    }
    if (a.vida > 0 && de.vida > 0 && !a.efectos.aturdimiento && basico(a) && (represalia || (prob && b.rnd() * 100 < prob))) {
      ev.push({ tipo: 'habilidad', u: a.n, nombre: represalia ? 'Represalia' : a.heroe.talentos[0].nombre });
      golpear(b, ev, a, contra(a), basico(a) * (represalia ? 0.5 : 1));
    }
  }
}

/** Ataca otra vez en la misma acción, como el segundo de Musashi. */
function otroAtaque(ev: Evento[], atacados: Atacados, golpe: () => void) {
  const desde = ev.length;
  atacados.push(new Set());
  golpe();
  const e = ev[desde];
  if (e?.tipo === 'golpe') e.otra = true;
}

function comprobarFin(b: Batalla, ev: Evento[]) {
  if (b.ganador !== null) return;
  for (const bando of [0, 1] as const) {
    // Quien no ataca abandona la batalla cuando no le queda ningún aliado que luche: así siempre acaba.
    const quedan = vivos(b, bando);
    if (quedan.every((u) => !basico(u) && u.parte !== 'tronco')) for (const u of quedan) { u.vida = 0; ev.push({ tipo: 'derrota', a: u.n }); }
    if (!vivos(b, bando).length) {
      b.ganador = (1 - bando) as 0 | 1;
      b.activa = null;
      ev.push({ tipo: 'fin', ganador: b.ganador });
      return;
    }
  }
}

function terminarTurno(b: Batalla, ev: Evento[], u: Unidad) {
  const baja = (x: Unidad, definitiva: boolean) => { x.recargas = x.recargas.map((r, i) => (!!x.heroe.especiales[i].definitiva === definitiva ? Math.max(0, r - 1) : r)); };
  baja(u, false);
  if (u.picado) u.picado--;
  // La definitiva no se carga con los turnos del buque insignia, sino con los de sus barcos.
  const insignia = b.unidades.find((x) => x.puesto === 'insignia' && x.bando === u.bando);
  if (insignia && insignia !== u) baja(insignia, true);
  for (const k of Object.keys(u.efectos) as Efecto[]) {
    if (k === 'frenesi' || k === 'sangrado' || --u.efectos[k]! > 0) continue;
    delete u.efectos[k];
    if (k === 'condena') herir(b, ev, u, { tipo: 'veneno', causa: k, a: u.n, cantidad: Math.round(aguante(u) * 0.2), vida: 0, proteccion: 0 });
  }
  b.activa = null;
}

/** Avanza las barras hasta que una unidad puede decidir (queda en `activa`) o la batalla termina. */
export function empezarTurno(b: Batalla): Evento[] {
  const ev: Evento[] = [];
  while (b.ganador === null && !b.activa) {
    const en = conTurno(b);
    // César puede dejar barras por encima de 100: esas actúan ya, sin retrasar a las demás.
    const dt = Math.max(0, Math.min(...en.map((u) => (100 - u.barra) / rapidez(u))));
    for (const u of en) u.barra += rapidez(u) * dt;
    const u = en.reduce((m, x) => (x.barra > m.barra ? x : m));
    u.barra = 0;
    b.acciones++;
    const tronco = b.unidades.find((x) => x.parte === 'tronco');
    for (const x of b.unidades) {
      if (!tronco || x.vida > 0 || x.rebrota !== b.acciones) continue;
      revivir(b, ev, x, tronco, REBROTA_CON);
      tronco.puesto = 'cubierto';
    }
    ev.push({ tipo: 'turno', u: u.n });
    avisar(b, ev, 'turno', u);
    if (u.altura === 2 && !u.parte && hayCielo(b, 'tormenta')) { herir(b, ev, u, { tipo: 'veneno', causa: 'rayo', a: u.n, cantidad: Math.round(u.vidaMax * RAYO), vida: 0, proteccion: 0 }); comprobarFin(b, ev); }
    if (u.efectos.regeneracion) curar(b, ev, u, 0.06);
    for (const [causa, parte] of [['veneno', 0.05], ['quemadura', 0.03], ['sangrado', 0.015 * (u.efectos.sangrado ?? 0)]] as const) {
      if (!u.efectos[causa]) continue;
      herir(b, ev, u, { tipo: 'veneno', causa, a: u.n, cantidad: Math.round(aguante(u) * parte), vida: 0, proteccion: 0 });
      comprobarFin(b, ev);
    }
    if (u.vida > 0 && u.efectos.aturdimiento) ev.push({ tipo: 'aturdido', u: u.n });
    if (u.vida > 0 && !u.efectos.aturdimiento && b.ganador === null) b.activa = u;
    else { terminarTurno(b, ev, u); comprobarFin(b, ev); }
  }
  return ev;
}

/** La unidad activa usa su básico (`habilidad` 0) o una de sus especiales (1 es la primera). `objetivo` solo cuenta en ataques a un enemigo. */
export function actuar(b: Batalla, habilidad: number, objetivo: Unidad): Evento[] {
  const u = b.activa;
  if (!u) throw new Error('No hay unidad activa');
  if (habilidad === PICADO || habilidad === REMONTAR) return maniobra(b, u, habilidad, objetivo);
  const especial = u.heroe.especiales[habilidad - 1];
  if (habilidad && !especial) throw new Error('Habilidad desconocida');
  if (especial && u.efectos.silencio) throw new Error('En Silencio solo puede usar el ataque básico');
  if (especial && u.recargas[habilidad - 1] > 0) throw new Error('La habilidad especial está en recarga');
  const ev: Evento[] = [];
  const nivel = u.habilidades[habilidad] ?? 0;
  const aliados = vivos(b, u.bando), enemigos = vivos(b, rival(u));
  const sana = !especial && !!u.heroe.cura;
  const aUnEnemigo = especial ? especial.aEnemigo : !sana;
  if (aUnEnemigo && !objetivos(b, u).includes(objetivo)) throw new Error('Objetivo no válido');
  // Para el «ojo por ojo» de Hammurabi: qué efectos tenía cada enemigo antes de esta acción.
  const antes = enemigos.map((e) => ({ ...e.efectos }));
  if (especial || sana) ev.push({ tipo: 'habilidad', u: u.n, nombre: (especial ?? u.heroe.basica).nombre }); // una básica que cura se anuncia como una habilidad
  if (especial) {
    // +1: la recarga se descuenta al acabar este mismo turno.
    u.recargas[habilidad - 1] = especial.definitiva ? especial.recarga! : recargaReal(especial, nivel) + 1 + (enemigos.some((e) => e.heroe.id === 'justiniano') ? 1 : 0);
    avisar(b, ev, 'especial', u, objetivo);
    for (const bando of [0, 1] as const) avisar(b, ev, 'algunaEspecial', bando, u);
    avisar(b, ev, 'especialEnemigo', rival(u), u);
  }
  const desde = ev.length;
  // La góndola de bombas alterna: un turno elige la altura con más enemigos, la más alta si empatan, y al siguiente la bombardea.
  if (u.parte === 'popa' && b.marcada === null) {
    const cuantos = (alt: Altura) => enemigos.filter((x) => x.altura === alt).length;
    marcar(b, ev, ([2, 1, 0] as const).reduce<Altura>((m, x) => (cuantos(x) > cuantos(m) ? x : m), 2));
    terminarTurno(b, ev, u);
    return ev;
  }
  const atacados = ejecutar(b, ev, u, u.reglas[habilidad].cuando[''] ?? [], nivel, objetivo, u.reglas[habilidad].sueltos);
  if (!especial && !sana) {
    const dado = ev.slice(desde).find((e) => e.tipo === 'golpe' && e.de === u.n && !e.reflejo);
    if (u.pasivas.grace && dado?.tipo === 'golpe') saquear(b, ev, u, dado.cantidad * u.pasivas.grace.botinbasico / 100);
    if (u.pasivas.wukong && b.rnd() * 100 < u.pasivas.wukong.prob) otroAtaque(ev, atacados, () => golpear(b, ev, u, objetivo, basico(u), atacados));
    const sun = conLider(b, u, 'suntzu');
    if (sun && b.rnd() * 100 < sun.prob) {
      const suyos = asistentes(b, u).filter((x) => es(x, 'China'));
      if (suyos.length) asistir(b, ev, alAzar(b, suyos), objetivo, u);
    }
    if (u.pasivas.musashi) otroAtaque(ev, atacados, () => golpear(b, ev, u, objetivo, basico(u) * u.pasivas.musashi.segunda / 100, atacados));
  }
  responder(b, ev, u, atacados);
  if (!especial && !sana) avisar(b, ev, 'basico', u, objetivo);
  if (u.parte === 'popa') marcar(b, ev, null);
  if (especial) {
    // La metralla de Eisenhower: si la especial golpeó a un solo enemigo, los demás reciben una parte.
    const metralla = conLider(b, u, 'eisenhower')?.metralla;
    if (metralla) {
      const dados = ev.filter((e) => e.tipo === 'golpe' && e.de === u.n && !e.reflejo && !e.esquiva && b.unidades[e.a].bando !== u.bando) as Extract<Evento, { tipo: 'golpe' }>[];
      const cantidad = Math.round(metralla / 100 * dados.reduce((t, e) => t + e.cantidad, 0));
      if (new Set(dados.map((e) => e.a)).size === 1) {
        for (const e of enemigos) if (e.vida > 0 && e.n !== dados[0].a) herir(b, ev, e, { tipo: 'golpe', de: u.n, a: e.n, cantidad, critico: false, vida: 0, proteccion: 0, reflejo: true });
      }
    }
  }
  if (enemigos.some((e) => haCaido(ev, e))) avisar(b, ev, 'derriba', u);
  const ley = pasivaDe(b, rival(u), 'hammurabi');
  if (ley) {
    enemigos.forEach((e, i) => {
      if (!es(e, 'Mesopotamia')) return;
      for (const k of NEGATIVOS) if (k !== 'aturdimiento' && (e.efectos[k] ?? 0) > (antes[i][k] ?? 0) && b.rnd() * 100 < ley.prob) poner(b, ev, u, k, e.efectos[k]! - (k === 'sangrado' ? antes[i][k] ?? 0 : 0));
    });
  }
  terminarTurno(b, ev, u);
  comprobarFin(b, ev);
  return ev;
}

/** Un picado golpea y baja una altura; remontar la gana sin atacar, y deja medio medidor de turno, o entero con una corriente ascendente. */
function maniobra(b: Batalla, u: Unidad, cual: number, objetivo: Unidad): Evento[] {
  if (u.altura === undefined || u.parte || impide(u, cual)) throw new Error('Maniobra no válida');
  const ev: Evento[] = [];
  if (cual === PICADO) {
    if (!objetivos(b, u).includes(objetivo)) throw new Error('Objetivo no válido');
    golpear(b, ev, u, objetivo, PICADO_DANO);
    mover(ev, u, -1, 'pica');
    u.picado = PICADO_RECARGA + 1; // +1: se descuenta al acabar este mismo turno
  } else mover(ev, u, 1, 'sube');
  terminarTurno(b, ev, u);
  if (cual === REMONTAR) u.barra = hayCielo(b, 'termica') ? 100.01 : AL_REMONTAR; // un pelo por encima de 100, para actuar antes que quien ya esté lleno
  comprobarFin(b, ev);
  return ev;
}

/** El buque insignia activo gasta su turno en llamar a un barco de `refuerzos`. Entra con el medidor de turno lleno y hace su efecto de entrada. */
export function reforzar(b: Batalla, a: Unidad): Evento[] {
  const u = b.activa;
  if (!u || !refuerzos(b).includes(a)) throw new Error('Refuerzo no válido');
  delete a.puesto;
  a.barra = 100;
  const ev: Evento[] = [{ tipo: 'refuerzo', a: a.n }];
  avisar(b, ev, 'entrar', a);
  terminarTurno(b, ev, u);
  comprobarFin(b, ev);
  return ev;
}

/** Aparta los contragolpes: van desde que otro anuncia su habilidad hasta el siguiente golpe de quien actúa. Los que uno da seguidos al mismo rival van juntos, para que no vuelva a su sitio entre uno y otro. */
export function separar(evs: Evento[], quien: number): [Evento[], Evento[][][]] {
  const suyos: Evento[] = [], contras: Evento[][] = [];
  let contra: Evento[] | null = null;
  for (const e of evs) {
    if (e.tipo === 'habilidad' && e.u !== quien) contras.push((contra = []));
    else if (e.tipo === 'golpe' && e.de === quien) contra = null;
    if (e.tipo !== 'fin') (contra ?? suyos).push(e);
  }
  const clave = ([anuncio, golpe]: Evento[]) => `${(anuncio as { u: number }).u} ${(golpe as { a: number }).a}`;
  const grupos: Evento[][][] = [];
  for (const c of contras) if (grupos.length && clave(grupos.at(-1)![0]) === clave(c)) grupos.at(-1)!.push(c); else grupos.push([c]);
  return [suyos, grupos];
}
/** Parte lo que hace quien actúa en sus ataques, uno por cada vez que se ve su animación. */
export function porAtaque(evs: Evento[]): Evento[][] {
  const ataques: Evento[][] = [[]];
  for (const e of evs) {
    if (e.tipo === 'golpe' && e.otra) ataques.push([]);
    ataques.at(-1)!.push(e);
  }
  return ataques;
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
