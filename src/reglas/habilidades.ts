// Las habilidades y sus ocho niveles. El texto de cada una es también su regla: los números entre llaves son lo que combate.ts ejecuta, así que lo que se lee es lo que pasa.
//
//   {obj.dano:75>100>130}  a quién, qué hace, y cuánto: al nivel 0, al 6 y, si aumenta con él, al 7. Los niveles sueltos reparten la subida.
//   {al.egida:1>2@4}       sube de golpe, en el nivel 4.       {obj.disipa}  sin número: no se escribe nada.      {yo.frenesi:1!}  con número, sin escribirlo.
//   {al/Grecia.prot:…}     solo los de esa etiqueta; con &, los de cualquiera de ellas; con !, los demás.
//   ?condición  solo si se cumple; con ?!, si no.    |condición  sustituye al número normal si se cumple.    *cuenta  por cada uno.    +cuenta  se suma al normal por cada uno.
//   [3 y Marca…]           lo que se añade en ese nivel.       [7 …]  mejora heroica.       {recarga}  al nivel 7 se recarga un turno antes.
//   @turno al principio, o [7@turno …]: cuándo ocurre. Con * vale para cada aliado, que entonces es `el`.
// Quién (`apuntar`), qué (`hacer`), condiciones (`cumple`) y cuentas (`contar`) están en combate.ts. Un número sin punto, como {prob:…}, lo lee una regla escrita a mano.
export const HABILIDAD_MAX = 7;
export interface Habilidad { id: string; nombre: string; plantilla: string; recarga?: number; definitiva?: true }

export interface Numero {
  quien: string;
  de?: string;
  que: string;
  si: string[];
  cada?: string;
  /** Sustituye (|) o suma (+) a otro número de la misma habilidad. */
  modo?: '|' | '+';
  cuando: string;
  /** Desde qué nivel existe. */
  desde: number;
  /** Uno por nivel. */
  valores: number[];
  oculto: boolean;
  /** Daño que se cuenta frente al de un golpe normal (100): «un 30% más». */
  frente: boolean;
  otros: Numero[];
}
type Trozo = { texto: string; desde: number } | { numero: Numero };
interface Partes { trozos: Trozo[]; numeros: Numero[]; adelanta: boolean }

const NUMERO = /\{(?:([a-zñ]+)(?:\/([^@.}]+))?(?:@([a-zA-Z]+))?\.)?([a-zñ]+)((?:[?|*+][^?|*+:}]+)*)(?::([^}]+))?\}/;
const cache = new Map<string, Partes>();

function leer(plantilla: string): Partes {
  let p = cache.get(plantilla);
  if (p) return p;
  p = { trozos: [], numeros: [], adelanta: plantilla.includes('{recarga}') };
  cache.set(plantilla, p);
  const [, principal = '', cuerpo] = /^(?:@(\S+) )?(.*)$/.exec(plantilla.replace('{recarga}', ''))!;
  const crecen: { n: Numero; a: number; b: number }[] = [], ocupados = new Set<number>();
  for (const parte of cuerpo.split(/(\[[^\]]*\])/)) {
    const clausula = /^\[(\d)(?:@(\S+))? ([^\]]*)\]$/.exec(parte), desde = clausula ? Number(clausula[1]) : 0;
    if (clausula) ocupados.add(desde);
    const texto = clausula ? (/^[,.;]/.test(clausula[3]) ? '' : ' ') + clausula[3] : parte;
    const piezas = texto.split(/(\{[^}]*\})/);
    for (const [i, trozo] of piezas.entries()) {
      const m = NUMERO.exec(trozo);
      if (!m) { if (trozo) p.trozos.push({ texto: trozo, desde }); continue; }
      const [, quien = '', de, cuando, que, extras, cifras = ''] = m;
      const n: Numero = { quien, de, que, si: [], cuando: cuando ?? clausula?.[2] ?? principal, desde, valores: [], oculto: !cifras || cifras.endsWith('!'), otros: [],
        frente: /^(dano|doble|triple|otra|puro|solo|segunda|critico)$/.test(que) && !piezas[i + 1].startsWith('%') };
      for (const x of extras.match(/[?|*+][^?|*+]+/g) ?? []) {
        if (x[0] === '*' || x[0] === '+') n.cada = x.slice(1); else n.si.push(x.slice(1));
        if (x[0] === '|' || x[0] === '+') n.modo = x[0];
      }
      const [rango, salto] = (cifras.replace('!', '') || '1').split('@'), [a, b = a, c = b] = rango.split('>').map(Number);
      n.valores = Array.from({ length: HABILIDAD_MAX + 1 }, (_, k) => (k === HABILIDAD_MAX ? c : k >= Number(salto ?? 1) ? b : a));
      if (salto) ocupados.add(Number(salto));
      else if (a !== b) crecen.push({ n, a, b });
      p.numeros.push(n);
      p.trozos.push({ numero: n });
    }
  }
  for (const n of p.numeros) if (n.modo) p.numeros.find((x) => !x.modo && x.quien === n.quien && x.de === n.de && x.que === n.que)!.otros.push(n);
  // Los niveles que no traen nada nuevo se reparten por turnos entre los números que crecen. Uno que sustituye a otro sube a la vez que él.
  const niveles = new Map<Numero, number[]>(), solos = crecen.filter(({ n }) => n.modo !== '|' || !crecen.some((x) => x.n.otros.includes(n)));
  for (const { n } of solos) niveles.set(n, []);
  for (let k = 1; k < HABILIDAD_MAX; k++) {
    const libres = solos.filter(({ n }) => n.desde < k).map(({ n }) => niveles.get(n)!);
    if (!ocupados.has(k) && libres.length) libres.reduce((x, y) => (y.length < x.length ? y : x)).push(k);
  }
  for (const { n, a, b } of crecen) {
    const suben = niveles.get(n) ?? niveles.get(crecen.find((x) => x.n.otros.includes(n))!.n)!;
    const redondo = Number.isInteger(a) && Number.isInteger(b) && Math.abs(b - a) >= suben.length ? 1 : 10;
    for (let k = 0; k < HABILIDAD_MAX; k++) n.valores[k] = Math.round((a + ((b - a) * suben.filter((x) => x <= k).length) / suben.length) * redondo) / redondo;
  }
  return p;
}

const cifra = (x: number) => String(x).replace('.', ',');
const limpiar = (t: string) => t.replace(/(daño( normal)?) de daño/g, '$1').replace(/\b1 turnos\b/g, '1 turno').replace(/\b1 acumulaciones\b/g, '1 acumulación').replace(/^\s+|\s+$/g, '');

const frente = (x: number) => (x === 200 ? 'el doble' : `un ${Math.abs(x - 100)}% ${x > 100 ? 'más' : 'menos'}`);
/** Un número dentro del texto. El daño se dice frente al de un golpe normal: «daño» a secas, o «un 30% más de daño». */
function escribir(n: Numero, x: number): string {
  if (!n.frente) return cifra(x);
  if (x === 100) return n.modo || n.que === 'segunda' ? 'el daño normal' : 'daño';
  return `${n.modo && x < 100 ? 'solo ' : ''}${frente(x)}`;
}

/** El texto con los números de `nivel` y las cláusulas que se ganan hasta el nivel `hasta`. */
const montar = (h: Habilidad, nivel: number, hasta: number) =>
  limpiar(leer(h.plantilla).trozos.map((t) => ('texto' in t ? (t.desde <= hasta ? t.texto : '') : t.numero.desde <= hasta && !t.numero.oculto ? escribir(t.numero, t.numero.valores[nivel]) : '')).join(''));

/** Lo que hace la habilidad a ese nivel, para las pantallas. */
export const textoDe = (h: Habilidad, nivel = 0) => montar(h, nivel, nivel);

/** Turnos que tarda en recargarse a ese nivel. */
export const recargaReal = (h: Habilidad, nivel: number) => h.recarga! - (nivel >= HABILIDAD_MAX && leer(h.plantilla).adelanta ? 1 : 0);

/** Qué números tiene a ese nivel, por el momento en que se usan, y los sueltos por su nombre. */
export interface Reglas { cuando: Record<string, Numero[]>; sueltos: Record<string, number>; todos: Numero[] }
const reglas = new Map<string, Reglas>();
export function reglasDe(h: Habilidad, nivel: number): Reglas {
  const clave = nivel + h.plantilla;
  let r = reglas.get(clave);
  if (!r) {
    r = { cuando: {}, sueltos: {}, todos: leer(h.plantilla).numeros.filter((n) => n.desde <= nivel) };
    for (const n of r.todos) if (!n.quien) r.sueltos[n.que] = n.valores[nivel]; else if (!n.modo) (r.cuando[n.cuando] ??= []).push(n);
    reglas.set(clave, r);
  }
  return r;
}

export type Mejora = 'normal' | 'especial' | 'heroica';
/** El último nivel vale por varios: o refuerza mucho lo que ya hace (especial, como las omega de Galaxy of Heroes) o le añade algo nuevo (heroica, como las zeta). */
export const tipoMejora = (h: Habilidad, nivel: number): Mejora =>
  nivel < HABILIDAD_MAX ? 'normal' : leer(h.plantilla).trozos.some((t) => 'texto' in t && t.desde === HABILIDAD_MAX) ? 'heroica' : 'especial';

// Cómo se llama cada número en la lista de mejoras, y en qué se mide.
const NOMBRES: Record<string, [string, string?]> = {
  dano: ['Daño', '%'], doble: ['Daño de cada golpe', '%'], triple: ['Daño de cada estocada', '%'], solo: ['Daño si está solo', '%'], hechizo: ['Fuerza del golpe', '%'], segunda: ['Daño del segundo golpe', '%'],
  cura: ['Curación', '%'], prot: ['Protección', '%'], protmax: ['Protección', '%'], escudo: ['Protección inicial', '%'], revive: ['Vida al volver', '%'], vuelve: ['Vida al volver', '%'], colliget: ['Curación extra', '%'],
  barra: ['Medidor de turno', '%'], quita: ['Medidor de turno que quita', '%'], roba: ['Medidor de turno que roba', '%'], sacrificio: ['Vida que sacrifica', '%'],
  velocidad: ['Velocidad'], velocidadtope: ['Velocidad'], frena: ['Velocidad que quita'], defensa: ['Defensa'], ataque: ['Ataque', '%'], vidamax: ['Vida', '%'],
  criticoes: ['Probabilidad de crítico', '%'], critico: ['Crítico', '%'], griegos: ['Crítico por cada aliado', '%'], mas: ['Daño extra', '%'], menos: ['Reducción de daño', '%'], talon: ['Daño extra que recibe', '%'], asiste: ['Daño al asistir', '%'],
  prob: ['Probabilidad', '%'], resiste: ['Probabilidad', '%'], firme: ['Probabilidad', '%'], botin: ['Daño que recupera', '%'], botinbasico: ['Daño que recupera', '%'], devuelve: ['Daño que devuelve', '%'],
  metralla: ['Metralla', '%'], ignora: ['Defensa que ignora', '%'], quemada: ['Reducción de las curaciones', '%'], tope: ['Daño máximo por golpe', '%'], frenesi: ['Frenesí'],
  retrasa: ['Retraso', 'turnos'], acorta: ['Recarga', 'turnos'], egida: ['Égida', 'turnos'], furia: ['Furia', 'turnos'], sigilo: ['Sigilo', 'turnos'], marca: ['Marca', 'turnos'], veneno: ['Veneno', 'turnos'], brecha: ['Brecha', 'turnos'],
  provocacion: ['Provocación', 'turnos'], aturdimiento: ['Aturdimiento', 'turnos'], celeridad: ['Celeridad', 'turnos'], regeneracion: ['Regeneración', 'turnos'], acierto: ['Acierto', 'turnos'],
  represalia: ['Represalia', 'turnos'], presagio: ['Presagio', 'turnos'], bendicion: ['Bendición', 'turnos'], lentitud: ['Lentitud', 'turnos'], debilidad: ['Debilidad', 'turnos'], silencio: ['Silencio', 'turnos'],
  herida: ['Herida', 'turnos'], maldicion: ['Maldición', 'turnos'], miedo: ['Miedo', 'turnos'], quemadura: ['Quemadura', 'turnos'], condena: ['Condena', 'turnos'], sangrado: ['Sangrado'],
  otra: ['Daño del ataque añadido', '%'], puro: ['Daño que ignora la defensa', '%'], danovida: ['Daño por su vida', '%'], detona: ['Daño por cada efecto', '%'], drena: ['Daño que recupera', '%'], alarga: ['Efectos negativos', 'turnos'], prolonga: ['Efectos positivos', 'turnos'],
};
/** Lo que cambia al llegar a ese nivel: lo nuevo, con su texto, y lo que sube, con el número de antes y el de ahora. */
export function mejoraDe(h: Habilidad, nivel: number): string {
  const { numeros } = leer(h.plantilla), frases = (hasta: number) => montar(h, nivel, hasta).split(/(?<=\.) /);
  // Las frases enteras, para que lo nuevo no pierda su condición.
  const antes = frases(nivel - 1), nuevas = frases(nivel).filter((f) => !antes.includes(f)).map((f) => f.replace(/^Además, (.)/, (_, c) => c.toUpperCase()).replace(/\.$/, ''));
  const suben = numeros.filter((n) => n.desde < nivel && !n.oculto && n.valores[nivel] !== n.valores[nivel - 1]).map((n) => {
    const [nombre, unidad = ''] = NOMBRES[n.que], v = (x: number) => (n.frente ? (x === 100 ? 'normal' : frente(x).replace('un ', '')) : unidad === '%' ? `${cifra(x)}%` : cifra(x));
    const cual = n.modo === '|' ? ' con ventaja' : n.modo === '+' ? ' por cada uno' : /^(otros|enotros|otrodebil|noher)$/.test(n.quien) && !n.de ? ' a los demás' : n.de && !n.de.startsWith('!') ? ` (${n.de.replace('&', ', ')})` : '';
    return `${nombre}${cual}: ${v(n.valores[nivel - 1])} → ${v(n.valores[nivel])}${unidad === 'turnos' ? ' turnos' : ''}`;
  });
  const adelanta = nivel === HABILIDAD_MAX && leer(h.plantilla).adelanta ? ['Se recarga un turno antes'] : [];
  return [...nuevas, ...suben, ...adelanta].join('. ') + '.';
}
/** Las condiciones, cuentas, objetivos y acciones que usa, para comprobar que combate.ts los conoce todos. */
export const numerosDe = (h: Habilidad) => leer(h.plantilla).numeros;
