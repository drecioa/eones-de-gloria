// La batalla en 3D: carga los modelos, lleva los turnos y gestiona los botones HTML de encima.
// Las reglas viven en ../reglas/combate.ts; aquí solo se muestran sus eventos y se recogen decisiones.
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import {
  PICADO, REMONTAR, actuar, crearBatalla, decidir, empezarTurno, factorAltura, impide, objetivoInicial, objetivos, ordenDeTurnos, reforzar, refuerzos,
  type Batalla, type Efecto, type Miembro, type Unidad,
} from '../reglas/combate.ts';
import { recargaReal, textoDe } from '../reglas/habilidades.ts';
import { ALTURAS, AL_REMONTAR, PICADO_DANO, PICADO_RECARGA, cielo } from '../reglas/aeronaves.ts';
import { EN_LINEA } from '../reglas/barcos.ts';
import { aroUrl, medallonUrl } from '../arte/medallon.ts';
import { iconoBasico, iconoHabilidad, iconoManiobra, iconoPasiva } from '../arte/iconos.ts';
import { controlesSonido } from '../sonido.ts';
import type { Campo, Frente } from '../reglas/campana.ts';
import { jugarAereo, mostrar } from './aereo.ts';
import { Aeronave, MODELOS } from './aeronave.ts';
import { ambientar, montarCampo } from './campos.ts';
import { prepararBateria } from './bateria.ts';
import { prepararCanon } from './canon.ts';
import { carro, rocinante } from './carro.ts';
import { prepararBandera } from './bandera.ts';
import { arcabuceros, espartanos, granaderos, marines, piqueros } from './escolta.ts';
import { prepararSuelta } from './serpientes.ts';
import { prepararTanque } from './tanque.ts';
import { prepararTriplano } from './triplano.ts';
import { prepararTrirreme } from './trirreme.ts';
import { EFECTOS, colorVida } from './combatiente.ts';
import { actualizarEfectos, calentar, marcaFija, piso, v3 } from './efectos.ts';
import { ajustar, cambiarTiempo, camera, lienzo, ponerCampo, renderer, scene } from './escenario.ts';
import { FICHAS, FONDEOS, PUESTOS } from './fichas.ts';
import { prepararLancha } from './lancha.ts';
import { Luchador } from './luchador.ts';
import { actualizarMar } from './mar.ts';
import { prepararMolino } from './molino.ts';
import { prepararMuerdago } from './muerdago.ts';
import { prepararTratado } from './tratado.ts';
import { entrarDeRefuerzo, jugarNaval, oleaje } from './naval.ts';
import { aparejar, Nave, soplar } from './nave.ts';
import { ambiente, aplicar, campo, empezarCampo, jugar, sincronizar } from './poderes.ts';
import { avanzarTiempo, espera, mundo, reiniciarTiempo } from './tiempo.ts';

export interface DatosBatalla {
  nombre: string;
  aliados: Miembro[];
  enemigos: Miembro[];
  /** En tierra pelean dos equipos; en el mar, dos flotas, y en el aire, dos escuadrillas o una escuadrilla y el zepelín. */
  frente: Frente;
  /** Dónde se pelea: decide el decorado. */
  campo: Campo;
  hud: HTMLElement;
  /** `bajas`: aliados caídos al acabar. El que resucitó y sigue en pie no cuenta. */
  alTerminar: (victoria: boolean, bajas: number) => void;
}

const icono = (d: string) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" fill="currentColor"/></svg>`;
const DESCRIPCION_EFECTO: Record<Efecto, string> = {
  provocacion: 'los enemigos solo pueden atacarle',
  aturdimiento: 'pierde su próximo turno y no puede contraatacar',
  veneno: 'pierde el 5% de su vida y protección máximas al empezar su turno',
  brecha: 'su defensa baja a la mitad',
  egida: 'su defensa sube un 50%',
  furia: 'hace un 30% más de daño',
  marca: 'recibe un 25% más de daño',
  sigilo: 'no se le puede elegir como objetivo mientras quede un compañero a la vista',
  frenesi: 'hace un 6% más de daño por cada uno; no caduca ni se puede quitar',
  celeridad: 'su velocidad sube un 25%',
  regeneracion: 'recupera el 6% de su vida al empezar su turno',
  acierto: 'su probabilidad de crítico sube un 25%',
  represalia: 'devuelve cada ataque, tenga los golpes que tenga, con la mitad de la fuerza de su básico',
  presagio: 'esquiva el próximo golpe',
  bendicion: 'no recibe efectos negativos',
  lentitud: 'su velocidad baja un 25%',
  debilidad: 'hace un 25% menos de daño',
  silencio: 'solo puede usar su ataque básico',
  herida: 'no recupera vida ni protección',
  maldicion: 'no recibe efectos positivos',
  miedo: 'cada golpe que recibe le quita un 10% de medidor de turno',
  quemadura: 'pierde el 3% de su vida y protección máximas al empezar su turno, y su defensa baja un 25%',
  condena: 'cuando se acaba, pierde el 20% de su vida y protección máximas',
  sangrado: 'pierde el 1,5% de su vida y protección máximas por cada uno al empezar su turno; no caduca, pero se puede quitar',
};
const turnos = (n: number) => `${n} ${n === 1 ? 'turno' : 'turnos'}`;
// Milisegundos que hay que mantener pulsado para que aparezca la explicación.
const PULSACION_LARGA = 350;

type Decision = ReturnType<typeof decidir>;
let datos: DatosBatalla, batalla: Batalla;
let objetivo: Unidad | null = null;
/** Enemigo que eligió el jugador: se le vuelve a ofrecer en cada turno mientras se le pueda atacar. */
let fijado: Unidad | null = null;
/** Resuelve la decisión del jugador cuando le toca a uno de sus héroes. */
let decision: ((d: Decision) => void) | null = null;
let auto = false, enPausa = false;
/** Último héroe del jugador al que le ha tocado: el que muestran sus paneles. */
let mio: Unidad | null = null;
let temporizador = 0;
/** Retira todas las escuchas al terminar la batalla. */
let escuchas = new AbortController();
/** La última pulsación fue larga y mostró una explicación: no cuenta como clic. */
let mantenido = false;

const aroActivo = marcaFija('ONDA', '#ffd24a', 1.5), aroObjetivo = marcaFija('MIRA', '#ff4a3a', 1.7);
/** Lo que hay siempre en la escena y si se ve en reposo. Lo demás es de una batalla. */
const fijos = new Map(scene.children.map((o) => [o, o.visible]));
let compilados: Promise<unknown> | undefined;

campo.decir = decir;
campo.anunciar = (texto, bando) => {
  const cartel = datos.hud.querySelector<HTMLElement>('.hud-cartel')!;
  cartel.textContent = texto;
  cartel.classList.toggle('rival', bando === 1);
  cartel.getAnimations().forEach((a) => { a.cancel(); a.play(); });
};

// ---- Carga ----

const modelos = new Map<string, GLTF>(), cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

/** Carga los modelos que falten y coloca a todos en el campo. */
async function formar(avance: HTMLElement) {
  const enElAire = datos.frente === 'aire', ids = new Set(batalla.unidades.flatMap(({ heroe: { id } }) => (enElAire ? MODELOS[id].glb : [id])));
  if (ids.has('ramses')) ids.add('carro');
  if (ids.has('leonidas')) ids.add('espartano');
  if (ids.has('capitan')) ids.add('arcabucero');
  if (ids.has('federico')) ids.add('granadero');
  if (ids.has('agustina')) ids.add('canon');
  if (ids.has('guillermo') && !enElAire) ids.add('bateria');
  if (ids.has('druida')) ids.add('muerdago');
  if (ids.has('bismarck')) ids.add('tratado');
  if (ids.has('quijote')) ids.add('rocinante').add('molino');
  if (ids.has('patton')) ids.add('tanque');
  if (ids.has('baronrojo')) ids.add('triplano');
  if (ids.has('eisenhower')) ids.add('lancha').add('marine');
  if (ids.has('cleopatra')) ids.add('aspid');
  if (ids.has('medusa')) ids.add('vibora');
  if (ids.has('artemisia')) ids.add('trirreme');
  // Cada modelo ocupa hasta 24 MB de memoria gráfica: los que no van a pelear se sueltan, o un móvil no aguantaría toda la colección.
  for (const [id, m] of modelos) {
    if (ids.has(id)) continue;
    m.scene.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      o.geometry.dispose();
      for (const v of Object.values(o.material)) if (v instanceof THREE.Texture) v.dispose();
      o.material.dispose();
    });
    modelos.delete(id);
  }
  const faltan = [...ids].filter((id) => !modelos.has(id));
  let listos = 0;
  const contar = () => { avance.textContent = `Preparando la batalla: ${listos} de ${faltan.length}`; };
  if (faltan.length) contar();
  await Promise.all(faltan.map(async (id) => {
    const m = await cargador.loadAsync(`modelos/${id}.glb`);
    if (datos.frente === 'mar') aparejar(m.scene);
    modelos.set(id, m);
    listos++;
    contar();
  }));
  if (faltan.includes('espartano')) await espartanos.preparar(modelos.get('espartano')!);
  if (faltan.includes('arcabucero')) await arcabuceros.preparar(modelos.get('arcabucero')!);
  if (faltan.includes('granadero')) await granaderos.preparar(modelos.get('granadero')!);
  if (faltan.includes('tercio')) await piqueros.preparar(modelos.get('tercio')!); // antes de que el suyo salga a pelear
  if (faltan.includes('marine')) await Promise.all([marines.preparar(modelos.get('marine')!), prepararBandera()]);
  if (faltan.includes('triplano')) await prepararTriplano(modelos.get('triplano')!); // antes de que las aeronaves lo copien
  // En tierra se colocan delante el líder, siempre en el centro, y los que pelean cuerpo a cuerpo.
  const lejano = (u: Unidad) => (u.lider ? -1 : Number(!FICHAS[u.heroe.id]?.alcance));
  const sitios = [0, 1].map((bando) => batalla.unidades.filter((u) => u.bando === bando).sort((a, b) => lejano(a) - lejano(b)));
  const usados = new Set<string>(), copia = (id: string) => ({ raiz: gemelo(modelos.get(id)!.scene), clips: modelos.get(id)!.animations });
  const dragon = modelos.has('zmey') ? copia('zmey') : undefined; // uno para su tronco y sus tres cabezas
  campo.luchadores = batalla.unidades.map((u) => {
    if (enElAire) {
      const [nave, piloto] = MODELOS[u.heroe.id].glb;
      return new Aeronave(u, u.n - (u.bando ? datos.aliados.length : 0), nave === 'zmey' ? dragon! : copia(nave), piloto ? copia(piloto) : undefined);
    }
    const { id } = u.heroe, { scene: raiz, animations } = modelos.get(id)!, repetido = usados.has(id);
    usados.add(id);
    if (datos.frente === 'mar') return new Nave(u, raiz, FONDEOS[u.bando][u.n - (u.bando ? datos.aliados.length : 0)]);
    return new Luchador(u, repetido ? gemelo(raiz) : raiz, animations, { ...FICHAS[id], puesto: PUESTOS[u.bando][sitios[u.bando].indexOf(u)] });
  });
  if (faltan.length) for (const l of campo.luchadores) await l.calentar();
  if (faltan.includes('carro')) await carro.preparar(modelos.get('carro')!);
  if (faltan.includes('quijote')) { await rocinante.preparar(modelos.get('rocinante')!); await prepararMolino(modelos.get('molino')!); }
  if (faltan.includes('bateria')) await prepararBateria(modelos.get('bateria')!);
  if (faltan.includes('muerdago')) await prepararMuerdago(modelos.get('muerdago')!);
  if (faltan.includes('tratado')) await prepararTratado(modelos.get('tratado')!);
  if (faltan.includes('canon')) await prepararCanon(modelos.get('canon')!);
  if (faltan.includes('tanque')) await prepararTanque(modelos.get('tanque')!);
  if (faltan.includes('eisenhower')) await prepararLancha(modelos.get('lancha')!, modelos.get('marine')!);
  if (faltan.includes('artemisia')) await prepararTrirreme(modelos.get('trirreme')!);
  for (const id of ['aspid', 'vibora'] as const) if (faltan.includes(id)) await prepararSuelta(id, modelos.get(id)!);
  await (compilados ??= calentar());
}
/** Copia de un personaje que ya está en el campo: el mismo héroe puede pelear en los dos bandos. */
function gemelo(raiz: THREE.Object3D) {
  const copia = clone(raiz);
  copia.traverse((o) => { if (o instanceof THREE.Mesh) o.material = o.material.clone(); });
  return copia;
}

// ---- Bucle de la batalla ----

/** Carga y empieza una batalla. Falla si no se pueden cargar los modelos. */
export async function combatir(d: DatosBatalla) {
  datos = d;
  batalla = crearBatalla(d.aliados, d.enemigos);
  objetivo = fijado = decision = mio = null;
  auto = enPausa = mantenido = false;
  // Rendirse corta la batalla anterior a medias: se retira lo que hubiera en el aire.
  reiniciarTiempo();
  for (const l of campo.luchadores) l.quitar();
  campo.luchadores = [];
  for (const o of [...scene.children]) if (fijos.has(o)) o.visible = fijos.get(o)!; else scene.remove(o);
  document.querySelector('#numeros')!.replaceChildren();
  Object.assign(piso, { y: 0.02, k: 1, aire: false }, d.frente === 'mar' ? { y: 0.2, polvo: '#dfe9ec', k: 1.7 } : d.frente === 'aire' ? { k: 1.7, aire: true } : {});
  empezarCampo();
  ponerCampo(d.campo);
  lienzo.setAttribute('aria-label', { tierra: 'Campo de batalla', mar: 'Batalla naval entre dos escuadras', aire: 'Batalla aérea' }[d.frente]);
  d.hud.innerHTML = '<p class="hud-carga" role="status"></p>';
  renderer.setAnimationLoop(latido);
  try {
    await Promise.all([formar(d.hud.querySelector('.hud-carga')!), montarCampo(d.campo)]);
  } catch (e) {
    renderer.setAnimationLoop(null);
    throw e;
  }
  montarHud();
  void bucle();
}

async function bucle() {
  const representar = { tierra: jugar, mar: jugarNaval, aire: jugarAereo }[datos.frente], contar = datos.frente === 'aire' ? mostrar : aplicar;
  await espera(0.6);
  while (batalla.ganador === null) {
    await contar(empezarTurno(batalla));
    const u = batalla.activa as Unidad | null;
    sincronizar();
    if (!u) break; // alguien ha caído por el veneno y se ha acabado
    pintarOrden(u);
    decir(`Turno de ${u.heroe.nombre}.`);
    const d = u.bando === 1 || auto ? (await espera(0.35), decidir(batalla, u)) : await pedirDecision(u);
    if (d.refuerzo) await entrarDeRefuerzo(reforzar(batalla, d.refuerzo), u, huecoEnLinea(u.bando, d.refuerzo));
    else await representar(actuar(batalla, d.habilidad, d.objetivo), u, d.habilidad, d.objetivo);
    comprobar();
    pintarHud();
    await espera(0.12);
  }
  for (const l of campo.luchadores) if (l instanceof Luchador && !l.caido) l.animar('victoria');
  await espera(2);
  terminar(batalla.ganador === 0);
}
/** Sitio de la línea que ha quedado libre, para el barco que entra. */
function huecoEnLinea(bando: number, entra: Unidad) {
  const ocupados = campo.luchadores.filter((l) => l.u.bando === bando && l.u !== entra && !l.caido).map((l) => l.casa);
  return FONDEOS[bando].slice(1, 1 + EN_LINEA).map(([x, z]) => v3(x, 0, z)).find((s) => !ocupados.some((o) => o.equals(s)))!;
}
/** Cada acción debe dejar las barras donde dicen las reglas. Si no, falta representar algún suceso en poderes.ts o naval.ts. */
function comprobar() {
  for (const l of campo.luchadores) {
    if (l.meta.vida === l.u.vida) continue;
    console.error(`Vida mal pintada: ${l.u.heroe.nombre} ${l.meta.vida} en vez de ${l.u.vida}`);
    l.ponerVida(l.u.vida, l.u.proteccion);
  }
}

/** Deja de dibujar y entrega el HTML a la pantalla de resultado. */
function terminar(victoria: boolean) {
  renderer.setAnimationLoop(null);
  reiniciarTiempo();
  clearTimeout(temporizador);
  escuchas.abort();
  datos.alTerminar(victoria, batalla.unidades.filter((u) => u.bando === 0 && u.vida <= 0).length);
}

function pedirDecision(u: Unidad) {
  objetivo = objetivoInicial(batalla, u, fijado);
  return new Promise<Decision>((resolver) => {
    decision = (d) => {
      decision = null;
      pintarHud();
      resolver(d);
    };
    pintarHud();
  });
}

/** 0 es el básico y 1 la primera especial; las maniobras de las aeronaves, `PICADO` y `REMONTAR`: como en `actuar`. */
function elegir(habilidad: number) {
  const u = batalla.activa;
  if (!decision || !u || !objetivo || (habilidad < 0 ? u.altura === undefined || impide(u, habilidad) : habilidad && (u.efectos.silencio || u.recargas[habilidad - 1] !== 0))) return;
  decision({ habilidad, objetivo });
}

function apuntar(o: Unidad) {
  const u = batalla.activa;
  if (!decision || !u || o.vida <= 0) return;
  const validos = objetivos(batalla, u);
  if (!validos.includes(o)) return campo.luchadores[validos[0].n].flotar('¡Provoca!', '#ffd75e', 'nota');
  objetivo = fijado = o;
  pintarHud();
}

function tecla(e: KeyboardEvent) {
  const u = batalla.activa;
  if (!decision || !u || enPausa) return;
  // 1 es el básico; del 2 en adelante, las especiales, y después, las maniobras.
  const n = Number(e.key) - 1, sobra = n - u.heroe.especiales.length;
  if (e.key >= '1' && e.key <= '9') { if (sobra <= 2) elegir(sobra > 0 ? -sobra : n); }
  else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    const validos = objetivos(batalla, u);
    const i = validos.indexOf(objetivo!) + (e.key === 'ArrowRight' ? 1 : validos.length - 1);
    apuntar(validos[i % validos.length]);
  } else return;
  e.preventDefault();
}

// ---- Dibujo ----

let metaPintada: object | null = null;
function cuadro(real: number) {
  const dt = avanzarTiempo(real), activa = batalla.activa;
  for (const l of campo.luchadores) l.actualizar(dt, l.u === activa);
  for (const [aro, u] of [[aroActivo, activa], [aroObjetivo, decision ? objetivo : null]] as const) {
    const l = u && campo.luchadores[u.n];
    aro.visible = !!l && (piso.aire || l.raiz.position.y < 2); // no sigue por el suelo a quien va volando
    if (l) aro.position.copy(l.raiz.position).setY((piso.aire ? l.raiz.position.y - 1 : piso.y) + 0.01);
  }
  aroActivo.scale.setScalar((datos.frente === 'tierra' ? 1.5 : piso.aire ? 3 : 5) + 0.1 * Math.sin(mundo.t * 5));
  aroObjetivo.scale.setScalar(datos.frente === 'tierra' ? 1.7 : piso.aire ? 3 : 5);
  if (piso.aire) {
    const c = cielo(batalla.acciones);
    cambiarTiempo(c.activo ? c.id : undefined, dt);
  } else if (datos.frente === 'mar') {
    soplar();
    oleaje();
    actualizarMar(renderer, dt);
  } else { ambiente(); ambientar(); }
  actualizarEfectos();
  // El panel del enemigo sigue a la barra que lleva encima, que va por detrás de las reglas.
  const l = objetivo && campo.luchadores[objetivo.n];
  if (l && l.meta !== metaPintada) { metaPintada = l.meta; pintarObjetivo(); }
  renderer.render(scene, camera);
}
const tiempo = new THREE.Timer();
tiempo.connect(document);
function latido() {
  tiempo.update();
  if (!enPausa) cuadro(Math.min(Math.max(tiempo.getDelta(), 0), 0.1));
}
new ResizeObserver(() => {
  ajustar();
  if (enPausa) cuadro(0); // al cambiar de tamaño, el lienzo se borra
}).observe(lienzo);

// ---- Explicaciones al mantener pulsado o pasar el ratón ----

function ayuda(texto: string | null) {
  clearTimeout(temporizador);
  const caja = datos.hud.querySelector<HTMLElement>('.hud-ayuda');
  if (!caja) return;
  caja.hidden = !texto;
  if (texto) caja.textContent = texto;
}

function mantener(texto: () => string, deBoton: boolean) {
  clearTimeout(temporizador);
  temporizador = window.setTimeout(() => {
    mantenido = deBoton;
    ayuda(texto());
  }, PULSACION_LARGA);
}

function ayudaDe(u: Unidad) {
  const efectos = (Object.keys(EFECTOS) as Efecto[]).filter((e) => u.efectos[e])
    .map((e) => `${EFECTOS[e]} (${e === 'frenesi' || e === 'sangrado' ? `× ${u.efectos[e]}` : turnos(u.efectos[e]!)}): ${DESCRIPCION_EFECTO[e]}.`);
  return `${u.heroe.nombre}, nivel ${u.nivel}${u.altura === undefined ? '' : `\nAltura: ${ALTURAS[u.altura]}`}\n${efectos.join('\n') || 'Sin efectos de estado.'}`;
}

const rayo = new THREE.Raycaster(), caja = new THREE.Box3(), punto = new THREE.Vector2();
/** Quién hay bajo el puntero, el más cercano a la cámara. */
function bajoElPuntero(e: PointerEvent) {
  const r = lienzo.getBoundingClientRect(), enMar = datos.frente === 'mar', talla = enMar ? v3(3, 2.6, 1.6) : v3(1, 2.4, 1);
  rayo.setFromCamera(punto.set(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2), camera);
  return campo.luchadores.filter((l) => !l.caido && rayo.ray.intersectsBox(caja.setFromCenterAndSize(l.pecho(enMar ? 1.2 : 1.1), l instanceof Aeronave ? l.talla : talla)))
    .sort((a, b) => a.raiz.position.distanceTo(camera.position) - b.raiz.position.distanceTo(camera.position))[0]?.u;
}
function escucharCampo(signal: AbortSignal) {
  let encima: Unidad | undefined;
  const atacable = (u?: Unidad) => u?.bando === 1 && !u.puesto;
  lienzo.addEventListener('pointerdown', (e) => {
    const u = bajoElPuntero(e);
    if (!u) return;
    if (atacable(u)) apuntar(u);
    if (e.pointerType !== 'mouse') mantener(() => ayudaDe(u), false);
  }, { signal });
  lienzo.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    const u = bajoElPuntero(e);
    if (u === encima) return;
    encima = u;
    lienzo.style.cursor = atacable(u) ? 'pointer' : '';
    ayuda(u ? ayudaDe(u) : null);
  }, { signal });
  lienzo.addEventListener('pointerleave', () => { encima = undefined; ayuda(null); }, { signal });
  for (const s of ['pointerup', 'pointercancel'] as const) lienzo.addEventListener(s, (e) => { if (e.pointerType !== 'mouse') ayuda(null); }, { signal });
  lienzo.addEventListener('contextmenu', (e) => e.preventDefault(), { signal });
  addEventListener('keydown', tecla, { signal });
}

// ---- Botones HTML ----

function montarHud() {
  const hud = datos.hud;
  hud.innerHTML = `
    <div class="hud-izq">
      <button data-a="pausa" aria-label="Pausa" title="Pausa">${icono('M7 5h4v14H7zM13 5h4v14h-4z')}</button>
      <button data-a="auto" aria-pressed="false" aria-label="Combate automático" title="Combate automático">
        ${icono('M12 4a8 8 0 0 1 7.5 5.2l-2 .6A6 6 0 0 0 6.6 9H9v2H3V5h2v2.6A8 8 0 0 1 12 4zM4.5 14.8l2-.6A6 6 0 0 0 17.4 15H15v-2h6v6h-2v-2.6A8 8 0 0 1 4.5 14.8zM10 9.5l5 2.5-5 2.5z')}
      </button>
      <button data-a="rapido" aria-pressed="false" aria-label="Doble velocidad" title="Doble velocidad">${icono('M3 5l9 7-9 7zM12 5l9 7-9 7z')}</button>
    </div>
    ${datos.frente === 'aire' ? '<div class="hud-cielo" role="status"></div>' : ''}
    <section class="hud-objetivo" aria-label="Enemigo elegido" hidden>
      <div><b></b><div class="prot"><i class="extra"></i><i></i></div><div class="vida"><i></i></div><div class="minis"></div></div>
      <figure><span class="medallon"><img alt=""><img class="aro" alt=""></span><figcaption class="nivel"></figcaption></figure>
    </section>
    <section class="hud-mio" aria-label="Tu héroe activo" hidden>
      <figure><span class="medallon"><img alt=""><img class="aro" alt=""></span><figcaption class="nivel"></figcaption></figure><b></b>
    </section>
    <section class="hud-panel" aria-label="Habilidades">
      <div class="hud-pasivas"></div>
      <div class="hud-reserva" role="group" aria-label="Reserva"></div>
      <div class="hud-botones"></div>
    </section>
    <div class="hud-orden" role="group" aria-label="Orden de los turnos"></div>
    <p class="hud-cartel" aria-hidden="true"></p>
    <p class="hud-ayuda" role="tooltip" hidden></p>
    <p class="solo-lectores" aria-live="polite"></p>
    <div class="hud-pausa" role="dialog" aria-label="Pausa" hidden>
      <h2>Pausa</h2>
      ${controlesSonido()}
      <button data-a="seguir">Continuar</button>
      <button data-a="rendirse">Rendirse</button>
    </div>`;
  hud.setAttribute('aria-label', datos.nombre);
  const pausa = hud.querySelector<HTMLElement>('.hud-pausa')!;
  const conAyuda = (e: Event) => (e.target as HTMLElement).closest<HTMLElement>('[data-ayuda]');
  escuchas = new AbortController();
  const { signal } = escuchas;
  escucharCampo(signal);
  hud.addEventListener('pointerdown', (e) => {
    mantenido = false;
    const el = conAyuda(e);
    if (el && e.pointerType !== 'mouse') mantener(() => el.dataset.ayuda!, true);
  }, { signal });
  for (const s of ['pointerup', 'pointercancel'] as const) hud.addEventListener(s, (e) => { if (e.pointerType !== 'mouse') ayuda(null); }, { signal });
  hud.addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse') ayuda(conAyuda(e)?.dataset.ayuda ?? null); }, { signal });
  hud.addEventListener('focusin', (e) => {
    const el = conAyuda(e);
    if (el?.matches(':focus-visible')) ayuda(el.dataset.ayuda!);
  }, { signal });
  hud.addEventListener('focusout', () => ayuda(null), { signal });
  hud.addEventListener('contextmenu', (e) => e.preventDefault(), { signal }); // la pulsación larga no debe abrir el menú del navegador
  hud.onclick = (e) => {
    const boton = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-a]');
    if (!boton) return;
    if (mantenido) {
      mantenido = false;
      return;
    }
    // En pausa solo responde el diálogo: el teclado aún puede llegar a los botones de debajo.
    if (enPausa && !pausa.contains(boton)) return;
    switch (boton.dataset.a) {
      case 'basico': elegir(0); break;
      case 'especial': elegir(Number(boton.dataset.n)); break;
      case 'maniobra': elegir(Number(boton.dataset.n)); break;
      case 'refuerzo': {
        const u = batalla.unidades[Number(boton.dataset.n)];
        if (decision && objetivo && refuerzos(batalla).includes(u)) decision({ habilidad: 0, objetivo, refuerzo: u });
        break;
      }
      case 'auto':
        auto = !auto;
        boton.setAttribute('aria-pressed', String(auto));
        if (auto && decision && batalla.activa) decision(decidir(batalla, batalla.activa));
        break;
      case 'rapido':
        mundo.velocidad = 3 - mundo.velocidad;
        boton.setAttribute('aria-pressed', String(mundo.velocidad === 2));
        break;
      case 'pausa':
        enPausa = true;
        pausa.hidden = false;
        pausa.querySelector('button')!.focus();
        break;
      case 'seguir':
        pausa.hidden = true;
        enPausa = false;
        break;
      case 'rendirse':
        terminar(false);
        break;
    }
  };
  pintarHud();
}

function pintarHud() {
  const hud = datos.hud;
  pintarCielo();
  const botones = hud.querySelector<HTMLElement>('.hud-botones'), pasivas = hud.querySelector<HTMLElement>('.hud-pasivas'), panelMio = hud.querySelector<HTMLElement>('.hud-mio');
  if (!botones || !pasivas || !panelMio) return;
  const toca = !!decision && !!batalla.activa;
  if (toca) mio = batalla.activa;
  const m = mio;
  hud.querySelector<HTMLElement>('.hud-panel')!.hidden = panelMio.hidden = !m;
  if (!m) return;
  panelMio.querySelector('img')!.src = medallonUrl(m.heroe);
  panelMio.querySelector<HTMLImageElement>('.aro')!.src = aroUrl(m.grado);
  panelMio.querySelector('.nivel')!.textContent = String(m.nivel);
  panelMio.querySelector('b')!.textContent = m.heroe.nombre;
  ponerHabilidades(m, pasivas, botones);
  // aria-disabled y no disabled: un botón desactivado no recibe la pulsación larga que explica la habilidad.
  [...botones.children].forEach((boton, i) => boton.setAttribute('aria-disabled', String(!toca || ((boton as HTMLElement).dataset.a === 'maniobra' ? !!impide(m, Number((boton as HTMLElement).dataset.n)) : i > 0 && (!!m.efectos.silencio || m.recargas[i - 1] > 0)))));
  pintarReserva(toca);
  pintarObjetivo();
}

/** En una batalla aérea: el tiempo que hace o el que viene, la altura que va a bombardear el zepelín, la cabeza del dragón que va a rebrotar y, sobre cada rival, por cuánto multiplica el daño la diferencia de alturas. */
function pintarCielo() {
  const caja = datos.hud.querySelector<HTMLElement>('.hud-cielo'), activa = decision && batalla.activa;
  if (!caja) return;
  const c = cielo(batalla.acciones), m = batalla.marcada ?? null, rebrota = batalla.unidades.filter((u) => u.parte === 'cabeza' && u.vida <= 0).sort((x, y) => x.rebrota! - y.rebrota!)[0], cuando = c.faltan === 1 ? 'en el próximo turno' : `en ${turnos(c.faltan)}`;
  const html = `<p class="${c.activo ? 'activo' : ''}"><b>${c.activo ? c.nombre : `${c.nombre} ${cuando}`}</b><small>${c.texto[0].toUpperCase()}${c.texto.slice(1)}.${c.activo ? ` Acaba ${cuando}.` : ''}</small></p>` +
    (m === null ? '' : `<p class="bombas"><b>Bombas a: ${ALTURAS[m]}</b><small>Sal de esa altura o rompe la góndola de bombas.</small></p>`) +
    (rebrota ? `<p class="bombas"><b>${rebrota.heroe.nombre}: rebrota en ${turnos(rebrota.rebrota! - batalla.acciones)}</b><small>Corta las tres y hiere al dragón antes de que vuelvan.</small></p>` : '');
  if (caja.dataset.html !== html) caja.innerHTML = caja.dataset.html = html; // solo si cambia, para que un lector de pantalla no lo repita
  const validos = activa ? objetivos(batalla, activa) : [];
  for (const l of campo.luchadores) {
    const f = activa ? factorAltura(batalla, activa, l.u) : 1;
    l.aviso = l.u.bando === 0 ? (m !== null && l.u.altura === m ? ['¡Bombas!', '#ff6a5a'] : null)
      : !activa ? null : l.u.puesto === 'cubierto' ? ['Protegido', '#cfd3dd'] : validos.includes(l.u) && f !== 1 ? [`×${f.toLocaleString('es', { maximumFractionDigits: 2 })}`, f > 1 ? '#7be08a' : '#ff9a8a'] : null;
  }
}
/** Qué hace una maniobra, para su botón. */
function textoManiobra(u: Unidad, cual: number) {
  const no = impide(u, cual);
  return (cual === PICADO ? `Picado: un ataque con un ${Math.round(PICADO_DANO * 100)}% del daño básico y una altura menos. Recarga: ${turnos(PICADO_RECARGA)}.` : `Remontar: sube una altura sin atacar y conserva un ${AL_REMONTAR}% de medidor de turno.`)
    + (no ? ` ${no}.` : ` Pasaría a volar en: ${ALTURAS[u.altura! + (cual === PICADO ? -1 : 1)]}.`);
}

/** Los barcos del jugador que esperan en la reserva. Se pueden llamar en el turno del buque insignia, con un hueco en la línea. */
function pintarReserva(toca: boolean) {
  const caja = datos.hud.querySelector<HTMLElement>('.hud-reserva')!;
  const espera = batalla.unidades.filter((u) => u.bando === 0 && u.puesto === 'reserva'), puede = toca ? refuerzos(batalla) : [];
  const clave = espera.map((u) => u.n).join();
  // Solo se rehace cuando cambia la reserva, para no quitarle el foco ni la explicación al botón que se está usando.
  if (caja.dataset.reserva !== clave) {
    caja.dataset.reserva = clave;
    caja.innerHTML = espera.map((u) => {
      const texto = `Llamar a ${u.heroe.nombre} de refuerzo. Entra con el medidor de turno lleno. Al entrar: ${textoDe(u.heroe.talentos[0], u.habilidades[1 + u.heroe.especiales.length])} Gasta el turno del buque insignia y pide un hueco en la línea.`;
      return `<button data-a="refuerzo" data-n="${u.n}" data-ayuda="${texto}" aria-label="${texto}"><img src="${medallonUrl(u.heroe)}" alt=""></button>`;
    }).join('');
  }
  caja.hidden = !espera.length;
  for (const boton of caja.children) boton.setAttribute('aria-disabled', String(!puede.some((u) => String(u.n) === (boton as HTMLElement).dataset.n)));
}

/** Rellena los botones de un héroe: sus pasivas en `pasivas` y, en `botones`, el básico y sus especiales con imagen, cuenta atrás y explicación. */
function ponerHabilidades(u: Unidad, pasivas: HTMLElement, botones: HTMLElement, mini = false) {
  const h = u.heroe;
  // Los botones solo se rehacen al cambiar de héroe, para no quitarle el foco ni la explicación al que se está usando.
  if (botones.dataset.heroe !== h.id) {
    botones.dataset.heroe = h.id;
    const boton = (a: string) => `<button ${mini ? 'class="mini"' : `data-a="${a}"`}><img alt=""><span class="cuenta"></span>${datos.frente !== 'tierra' && !mini ? '<small></small>' : ''}</button>`; // los barcos y las aeronaves aún comparten icono: sus botones llevan el nombre
    botones.innerHTML = boton('basico') + h.especiales.map((_, i) => boton(`especial" data-n="${i + 1}`)).join('') + (u.altura === undefined || mini ? '' : [PICADO, REMONTAR].map((m) => boton(`maniobra" data-n="${m}`)).join(''));
    pasivas.innerHTML = '<button class="mini" data-a="pasiva"><img alt=""></button>'.repeat(h.talentos.length);
  }
  const poner = (boton: Element, src: string, texto: string) => {
    boton.querySelector('img')!.src = src;
    (boton as HTMLElement).dataset.ayuda = texto;
    boton.setAttribute('aria-label', texto);
  };
  poner(botones.children[0], iconoBasico(h.id), `${h.basica.nombre} (básico): ${textoDe(h.basica, u.habilidades[0])}`);
  botones.querySelectorAll('small').forEach((x, i) => { x.textContent = i ? h.especiales[i - 1]?.nombre ?? (i === botones.children.length - 1 ? 'Remontar' : 'Picado') : h.basica.nombre; });
  for (const x of botones.querySelectorAll<HTMLElement>('[data-a=maniobra]')) {
    const cual = Number(x.dataset.n);
    poner(x, iconoManiobra(cual === PICADO), textoManiobra(u, cual));
    x.querySelector('.cuenta')!.textContent = cual === PICADO && u.picado ? String(u.picado) : '';
  }
  h.especiales.forEach((e, i) => {
    const boton = botones.children[i + 1], r = u.recargas[i];
    poner(boton, iconoHabilidad(e.id), `${e.nombre}${e.definitiva ? ' (definitiva)' : ''}: ${textoDe(e, u.habilidades[i + 1])}` + (e.definitiva ? (r > 0 ? ` Se carga con los turnos de sus barcos: faltan ${r}.` : ' Cargada.') : r > 0 ? ` En recarga: ${turnos(r)}.` : ` Recarga: ${turnos(recargaReal(e, u.habilidades[i + 1] ?? 0))}.`) + (u.efectos.silencio ? ' Bloqueada por el Silencio.' : ''));
    boton.querySelector('.cuenta')!.textContent = r > 0 ? String(r) : '';
    boton.classList.toggle('apagada', mini && r > 0);
    boton.classList.toggle('bloqueada', !!u.efectos.silencio);
  });
  h.talentos.forEach((t, i) => poner(pasivas.children[i], iconoPasiva(t.id), `${t.nombre} (pasiva): ${textoDe(t, u.habilidades[1 + h.especiales.length + i])}`));
}

/** Panel del enemigo elegido: nombre, barra de vida, habilidades, imagen y nivel. */
function pintarObjetivo() {
  const panel = datos.hud.querySelector<HTMLElement>('.hud-objetivo'), o = objetivo;
  if (!panel || !o) return;
  const { vida, proteccion } = campo.luchadores[o.n].meta, max = o.proteccionMax;
  panel.hidden = false;
  panel.querySelector('b')!.textContent = o.heroe.nombre;
  panel.querySelector('figure img')!.setAttribute('src', medallonUrl(o.heroe));
  panel.querySelector('.aro')!.setAttribute('src', aroUrl(o.grado));
  panel.querySelector('.nivel')!.textContent = String(o.nivel);
  const barra = panel.querySelector<HTMLElement>('.vida i')!;
  barra.style.width = `${100 * vida / o.vidaMax}%`;
  barra.style.background = colorVida(vida / o.vidaMax);
  panel.querySelector('.vida')!.setAttribute('aria-label', `Vida: ${vida} de ${o.vidaMax}`);
  const prot = panel.querySelector<HTMLElement>('.prot')!;
  const extra = Math.max(0, proteccion - o.proteccionBase);
  prot.hidden = !max;
  prot.setAttribute('aria-label', `Protección: ${proteccion} de ${max}` + (extra ? `, ${extra} extra` : ''));
  const [iExtra, iBase] = prot.children as unknown as HTMLElement[];
  iExtra.style.width = `${100 * extra / (max || 1)}%`;
  iBase.style.width = `${100 * (proteccion - extra) / (max || 1)}%`;
  const minis = panel.querySelector<HTMLElement>('.minis')!;
  // Pasivas a la izquierda y, a su derecha, el básico y las especiales.
  if (!minis.childElementCount) minis.innerHTML = '<div></div><div></div>';
  ponerHabilidades(o, minis.children[0] as HTMLElement, minis.children[1] as HTMLElement, true);
}

function pintarOrden(activa: Unidad) {
  datos.hud.querySelector('.hud-orden')!.innerHTML = [activa, ...ordenDeTurnos(batalla).filter((u) => u !== activa)].slice(0, 7)
    .map((u) => `<img src="${medallonUrl(u.heroe)}" alt="${u.heroe.nombre}" ${u.bando ? 'class="rival"' : ''}>`).join('');
}

function decir(texto: string) {
  const p = datos.hud.querySelector('.solo-lectores');
  if (p) p.textContent = texto;
}

// Para las pruebas en desarrollo: permiten parar el bucle, dibujar cuadros sueltos y ver cada habilidad.
if (import.meta.env.DEV) Object.assign(window, { verCampo: (c: Campo) => { ponerCampo(c); void montarCampo(c); }, renderer, scene, camera, cuadro, campo, mundo, jugar, jugarNaval, entrarDeRefuerzo, actuar, reforzar, batalla: () => batalla });
