// Lo que se ve en cada acción de una batalla aérea. Como en poderes.ts: las reglas la resuelven y aquí se reparten sus sucesos.
import { ALTURAS } from '../reglas/aeronaves.ts';
import { PICADO, REMONTAR, type Evento, type Unidad } from '../reglas/combate.ts';
import { sonar } from '../sonido.ts';
import type { Aeronave } from './aeronave.ts';
import { alAire, bala, bolaDePlomo, detonar, enSuelo, flecha, fogonazo, haz, orbe, relampago, soltar, trazadora, v3 } from './efectos.ts';
import { adelantar, anunciar, aplicar, avisarTurnos, campo, COLOR, sincronizar } from './poderes.ts';
import { durante, espera, mundo } from './tiempo.ts';

type V = ReturnType<typeof v3>;
Object.assign(COLOR, {
  triplano: '#ffe08a', sleipnir: '#9ad0ff', globo: '#ffd08a', nube: '#ffd040', carro: '#a0d8ff', simurgh: '#ffb050', b17: '#ffe08a', planeador: '#c0ffd0',
  gondola: '#ffe08a', bombas: '#ff9a4a', zepelin: '#ff8a2a', zmey: '#ff7a1f', cabeza1: '#ff7a1f', cabeza2: '#ff7a1f', cabeza3: '#ff7a1f',
});
const de = (n: number) => campo.luchadores[n] as Aeronave, unidades = () => campo.luchadores.map((l) => l.u);
const AVISOS = { barrena: ['¡Barrena!', '#ffb08a'], baja: ['Pierde altura', '#ffb08a'], sube: ['Gana altura', '#a8e0ff'] } as const;

/** Enseña una tanda de sucesos en su orden. Los cambios de altura no esperan unos a otros. */
export async function mostrar(evs: Evento[], l?: Aeronave) {
  const vuelos: Promise<void>[] = [];
  for (const [i, e] of evs.entries()) {
    if (e.tipo === 'altura') {
      const x = de(e.a);
      sonar(e, unidades());
      if (e.causa !== 'pica' && x.casillas) x.flotar(...(AVISOS[e.causa] as unknown as [string, string]), 'nota');
      vuelos.push(x.cambiar(e.altura, e.causa));
    } else if (e.tipo === 'marca') {
      sonar(e, unidades());
      for (const x of campo.luchadores) x.bombas = e.altura;
      if (e.altura !== null) { campo.anunciar(`Apunta a: ${ALTURAS[e.altura]}`, 1); campo.decir(`El zepelín va a bombardear a esta altura: ${ALTURAS[e.altura]}.`); await espera(0.8); }
      else if (evs.some((x) => x.tipo === 'derrota' && de(x.a).u.parte === 'popa')) campo.anunciar('Bombardeo cancelado', 0);
    } else {
      if (e.tipo === 'veneno' && e.causa === 'rayo') { relampago(de(e.a).pecho(), '#fff6a0'); await espera(0.15); }
      await aplicar(evs.slice(i, i + 1), l);
    }
  }
  await Promise.all(vuelos);
}

/** Con qué dispara cada una: cuántas veces y qué sale. Quien no está aquí lanza una bola de su color. */
const DISPAROS: Record<string, [n: number, sale: (a: V, b: V) => Promise<void>]> = {
  triplano: [6, (a, b) => trazadora(a, b, 55)], b17: [5, (a, b) => trazadora(a, b, 55)], gondola: [8, (a, b) => trazadora(a, b, 55)], globo: [3, (a, b) => bolaDePlomo(a, b, 34)],
  simurgh: [1, (a, b) => flecha(a, b, 24)], planeador: [3, (a, b) => flecha(a, b, 22)], bombas: [2, (a, b) => bala(a, b, 14, 0, '#4a4644', 4)],
  carro: [1, (a, b) => { void alAire('DESTELLO', b, '#a0d8ff', 0.6, 2.2, 0.25); return haz(() => a, () => b, '#a0d8ff', 0.4, 0.4, 0.3); }],
};
/** El aliento del dragón: un chorro que va de la boca al rival y sigue ardiendo un momento. Vuelve al alcanzarlo. */
async function aliento(boca: () => V, x: Aeronave) {
  const chorro = (k: number) => {
    const a = boca(), b = x.pecho(), hacia = b.clone().sub(a), largo = hacia.length();
    hacia.normalize();
    for (let d = Math.random(); d < largo * k; d += 1.1) soltar(a.clone().addScaledVector(hacia, d), { color: '#3a2a22', n: 1, fuerza: 1.5, hacia, vida: 0.55, tam: 0.16 + 0.05 * d, hasta: 0.3 + 0.09 * d, alfa: 0.3, denso: 0.15, freno: 2, radio: 0.05 + 0.03 * d, fuego: true });
  };
  void fogonazo(boca(), '#ff8a30', 50, 0.6);
  await durante(0.35, chorro);
  void durante(0.45, () => chorro(1));
}
/** Dispara a todos los que va a dar a la vez y espera a que lleguen los primeros. */
async function atacar(l: Aeronave, evs: Evento[], especial: boolean) {
  const rivales = [...new Set(evs.flatMap((e) => (e.tipo === 'golpe' && e.de === l.u.n && !e.reflejo ? [de(e.a)] : [])))], c = COLOR[l.u.heroe.id];
  if (!rivales.length) { // no ataca a nadie: una onda de su color
    void enSuelo('ONDA', l.raiz.position, c, 1, 8, 0.9, 0, 0.8);
    soltar(l.pecho(), { color: c, n: 30, fuerza: 2.4, vida: 0.8, tam: 0.14, radio: 0.5 });
    await espera(0.4);
    return mostrar(evs, l);
  }
  const [n, sale] = (l.u.heroe.id === 'b17' && especial ? DISPAROS.bombas : DISPAROS[l.u.heroe.id]) ?? [1, (a: V, b: V) => orbe(a, b, c, especial ? 1.4 : 0.8, 17)];
  const boca = () => l.boca();
  if (l.u.parte === 'cabeza') { l.rugir(); await espera(0.25); }
  if (l.u.parte === 'cabeza' && especial) {
    adelantar(evs);
    await Promise.all(rivales.map((x) => aliento(boca, x)));
    return mostrar(evs, l);
  }
  const negra = l.u.heroe.id === 'globo';
  if (n > 4 || negra) detonar(boca(), rivales[0].pecho(), { k: 1.3, negra }); // las ametralladoras y los fusiles
  else if (n > 1) void fogonazo(boca(), '#ffa04a', 30, 0.2);
  adelantar(evs);
  await Promise.all(rivales.map((x) => {
    const primera = sale(boca(), x.blanco());
    for (let i = 1; i < n * (especial ? 2 : 1); i++) void espera(i * 0.07).then(() => sale(boca(), x.blanco()));
    return primera;
  }));
  await mostrar(evs, l);
}
/** Representa una acción completa: un ataque, una habilidad o una maniobra. */
export async function jugarAereo(evs: Evento[], u: Unidad, habilidad: number, objetivo: Unidad) {
  const l = de(u.n), suyos = evs.filter((e) => e.tipo !== 'fin'), t = mundo.t;
  if (habilidad === PICADO) {
    const mia = suyos.find((e) => e.tipo === 'altura' && e.a === u.n && e.causa === 'pica') as Extract<Evento, { tipo: 'altura' }>;
    let resto: Promise<void> | undefined;
    l.flotar('Picado', '#fff', 'nota');
    adelantar(suyos);
    sonar(mia, unidades());
    await l.picar(de(objetivo.n).pecho(), mia.altura, () => { resto = mostrar(suyos.filter((e) => e !== mia), l); });
    await resto;
  } else if (habilidad === REMONTAR || suyos[0]?.tipo === 'marca') await mostrar(suyos, l);
  else await atacar(l, suyos, !!anunciar(suyos, u, habilidad));
  avisarTurnos();
  await espera(t + 0.9 - mundo.t); // lo más corto también se tiene que ver
  sincronizar();
}
