// Prototipo desechable: ¿aguanta el estilo 3D una batalla de verdad, en tierra y en el mar, con sus habilidades, animaciones y partículas? Ver BRIEF.md.
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { iconoBasico, iconoHabilidad } from '../../src/arte/iconos.ts';
import { BARCOS, EN_LINEA } from '../../src/reglas/barcos.ts';
import { actuar, crearBatalla, decidir, empezarTurno, objetivoInicial, objetivos, ordenDeTurnos, reforzar, refuerzos, type Batalla, type Miembro, type Unidad } from '../../src/reglas/combate.ts';
import { HEROES, type Heroe } from '../../src/reglas/heroes.ts';
import { controlesSonido, fanfarria, musica } from '../../src/sonido.ts';
import { actualizarEfectos, calentar, marcaFija, piso, v3 } from './efectos.ts';
import { camera, lienzo, ponerCampo, renderer, scene } from './escenario.ts';
import { colorVida } from './combatiente.ts';
import { Luchador, type Ficha } from './luchador.ts';
import { actualizarMar } from './mar.ts';
import { entrarDeRefuerzo, jugarNaval, oleaje } from './naval.ts';
import { aparejar, Nave, soplar } from './nave.ts';
import { ambiente, aplicar, campo, empezarCampo, jugar, sincronizar } from './poderes.ts';
import { avanzarTiempo, espera, mundo } from './tiempo.ts';

/** Un modelo por personaje o barco: `modelos/<id>.glb`. */
const MODELOS = import.meta.glob<string>('./modelos/*.glb', { query: '?url', import: 'default', eager: true });
const HABILIDADES = import.meta.glob<string>(['../../public/ilustraciones/*.webp', '!../../public/ilustraciones/*-pasiva.webp'], { query: '?url', import: 'default', eager: true });
const RETRATOS = import.meta.glob<string>('../../public/retratos/*-medallon.webp', { query: '?url', import: 'default', eager: true });
const ilustracion = (n: string) => HABILIDADES[`../../public/ilustraciones/${n}.webp`];
const retrato = (id: string) => RETRATOS[`../../public/retratos/${id}-medallon.webp`];

/** `alcance`: a cuántos metros se planta para golpear; sin él ataca desde su sitio. `alto`: a qué altura va su barra. */
const FICHAS: Record<string, Omit<Ficha, 'puesto'>> = {
  zeus: { alto: 2.45 }, cesar: { alcance: 1.45 }, arturo: { alcance: 1.6, alto: 2.35 }, valquiria: { alcance: 1.75, alto: 2.5 }, aquiles: { alcance: 1.75 }, juana: { alcance: 1.4 }, thor: { alcance: 1.3 }, merlin: { alto: 2.5 },
  wukong: { alcance: 1.6, alto: 2.45 }, barbanegra: { alcance: 1.45, alto: 2.4 }, medusa: {}, gengis: {}, anubis: { alcance: 1.8, alto: 2.5 }, samurai: { alcance: 1.5, alto: 2.35 }, jaguar: { alcance: 1.45, alto: 2.45 }, cleopatra: { alcance: 1.25 },
  atenea: { alcance: 1.75, alto: 2.45 }, hercules: { alcance: 1.5, alto: 2.3 }, leonidas: { alcance: 1.75, alto: 2.45 }, hefesto: { alcance: 1.35 }, isis: { alto: 2.45 }, ramses: { alto: 2.4 }, momia: { alcance: 1.05 },
  adriano: { alcance: 1.45 }, legionario: { alcance: 1.45, alto: 2.35 }, cid: { alcance: 1.55, alto: 2.3 }, templario: { alcance: 1.6 }, jinete: { alto: 2.35 }, odin: { alcance: 1.75, alto: 2.35 }, loki: { alcance: 1.25, alto: 2.55 }, ragnar: { alcance: 1.45 }, escudera: { alcance: 1.35 },
  amaterasu: { alto: 2.45 }, tomoe: { alcance: 1.75 }, musashi: { alcance: 1.45 }, ninja: {}, viriato: { alcance: 1.45, alto: 2.3 }, isabel: { alto: 2.3 }, capitan: { alcance: 1.7 }, quijote: { alcance: 1.95, alto: 2.3 }, lezo: { alto: 2.3 }, tercio: { alcance: 1.95, alto: 2.3 },
  moctezuma: { alto: 2.6 }, cuauhtemoc: { alcance: 1.45, alto: 2.3 }, quetzalcoatl: { alto: 2.6 }, inmortal: { alcance: 1.7 }, guanyu: { alcance: 1.85, alto: 2.35 }, mulan: { alcance: 1.45 }, terracota: { alcance: 1.7 }, gilgamesh: { alcance: 1.45, alto: 2.45 },
  boudica: { alcance: 1.7 }, morrigan: { alto: 2.35 }, druida: { alcance: 1.2, alto: 2.55 }, bonny: { alcance: 1.45 },
  mirmidon: { alcance: 1.75, alto: 2.35 }, arquero: { alto: 2.35 }, trajano: { alcance: 1.4 }, dama: {}, pelayo: { alcance: 1.55 }, almogavar: { alcance: 1.75, alto: 2.3 }, agustina: { alcance: 1.55 }, batu: { alcance: 1.55 },
  subotai: {}, khutulun: { alcance: 1.05 }, chamana: {}, huitzilopochtli: { alto: 2.55 }, tezcatlipoca: { alto: 2.55 }, ciro: { alcance: 1.75 }, jerjes: { alto: 2.5 }, artemisia: { alcance: 1.5 },
  rostam: { alcance: 1.5, alto: 2.45 }, anahita: {}, suntzu: { alcance: 1.55 }, nuwa: {}, enkidu: { alcance: 1.5, alto: 2.55 }, hammurabi: {}, enheduanna: {}, ishtar: { alto: 2.25 },
  marduk: { alcance: 1.5, alto: 2.55 }, vercingetorix: { alcance: 1.65, alto: 2.45 }, cuchulainn: { alcance: 1.8, alto: 2.35 }, chingshih: { alcance: 1.55 }, drake: {}, grace: { alcance: 1.55 }, matasanos: { alcance: 1.4 }, balduino: { alcance: 1.55 },
  godofredo: { alcance: 1.65, alto: 2.4 }, molay: { alcance: 1.65 }, ricardo: { alcance: 1.4, alto: 2.3 }, hospitalario: { alcance: 1.4 }, guillermo: { alcance: 1.55, alto: 2.25 }, bismarck: { alcance: 1.55, alto: 2.4 }, federico: { alcance: 1.5 }, baronrojo: {},
  hildegarda: {}, teutonico: { alcance: 1.75, alto: 2.55 }, constantino: { alcance: 1.75 }, belisario: { alcance: 1.55, alto: 2.3 }, justiniano: {}, teodora: {}, varego: { alcance: 1.5, alto: 2.45 }, ana: {},
  ivan: { alto: 2.4 }, nevski: { alcance: 1.65, alto: 2.35 }, pedro: { alcance: 1.55, alto: 2.6 }, catalina: {}, rasputin: { alto: 2.3 }, ilia: { alcance: 1.5, alto: 2.5 }, lincoln: { alcance: 1.4, alto: 2.7 }, grant: { alcance: 1.55 },
  sherman: {}, tubman: {}, brigada: { alcance: 1.8, alto: 2.35 }, eisenhower: {}, patton: { alto: 2.25 }, macarthur: {}, marine: {}, rosie: {},
  napoleon: { alcance: 1.55 }, luis: { alcance: 1.5 }, carlomagno: { alcance: 1.65, alto: 2.5 }, richelieu: {}, dartagnan: { alcance: 1.65 }, tudor: {}, enrique: { alcance: 1.65, alto: 2.25 }, nelson: { alcance: 1.55 },
  wellington: { alcance: 1.55, alto: 2.35 }, nightingale: {}, soliman: { alto: 2.5 }, mehmed: { alcance: 1.55, alto: 2.4 }, jenizaro: { alcance: 1.5, alto: 2.35 }, barbarroja: { alcance: 1.55, alto: 2.35 }, derviche: { alto: 2.25 }, abderraman: {},
  almanzor: { alcance: 1.55, alto: 2.3 }, tariq: { alcance: 1.75, alto: 2.35 }, wallada: {}, averroes: {},
};
/** Sitios de cada bando, de delante atrás. Los ocupan primero los que pelean cuerpo a cuerpo. */
const PUESTOS: [number, number][][] = [
  [[-2.4, 0.1], [-1.5, 2.1], [-3.2, -1.6], [-3.8, 1.9], [-4.7, 0.5]],
  [[2.2, -0.4], [1.9, -3.1], [3.9, 1.1], [3.7, -2.1], [5.8, -1.5]],
];
/** Sitios de cada flota, en el orden de las reglas: el buque insignia detrás, tres en línea y la reserva, a lo lejos. */
const FONDEOS: [number, number][][] = [
  [[-10.4, -3], [-4.7, 4.2], [-2.3, -1], [-5.6, -8], [-12.4, -19], [-3.8, -21]],
  [[10.2, -3.4], [4.7, 3.9], [2.6, -1.5], [6, -8.4], [12.4, -20], [4.2, -22]],
];
/** Los elegidos: el tuyo y el rival. El primero de cada equipo es el líder; el de cada flota, el buque insignia. */
const FLOTAS = [['galicia', 'venganza', 'argo', 'drakkar', 'shtandart', 'barcasolar'], ['trirreme', 'dromon', 'clewbay', 'naglfar', 'goldenhind', 'argo']];
let equipos = [['odin', 'thor', 'ragnar', 'escudera', 'valquiria'], ['isabel', 'capitan', 'quijote', 'lezo', 'tercio']];
const EJERCITOS = equipos;
/** Se está en el mar, con flotas en vez de equipos. */
let naval = false;
const FUERZA = { nivel: 35, estrellas: 4, grado: 4 }; // con estos números cada bando gana la mitad de las veces y salen unas 65 acciones

const buscar = <T extends HTMLElement>(s: string) => document.querySelector<T>(s)!;
const estado = buscar('#estado'), medidas = buscar('#medidas'), botones = buscar('#botones'), ayuda = buscar('#ayuda'), cartel = buscar('#cartel'), dialogo = buscar<HTMLDialogElement>('dialog');
const turnos = (n: number) => `${n} ${n === 1 ? 'turno' : 'turnos'}`;

const modelos = new Map<string, GLTF>(), cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const aroActivo = marcaFija('ONDA', '#ffd24a', 1.5), aroObjetivo = marcaFija('MIRA', '#ff4a3a', 1.7);
let batalla: Batalla, auto = true;
let objetivo: Unidad | null = null, fijado: Unidad | null = null;
/** Resuelve la decisión del jugador cuando le toca a uno de los suyos. */
let decision: ((d: { habilidad: number; objetivo: Unidad; refuerzo?: Unidad }) => void) | null = null;

campo.decir = (texto) => { estado.textContent = texto; };
campo.anunciar = (texto, bando) => {
  cartel.textContent = texto;
  cartel.className = bando ? 'rival' : '';
  cartel.getAnimations().forEach((a) => { a.cancel(); a.play(); });
};

// ---- Batalla ----

/** Carga los modelos que falten y coloca a todos en el campo. */
async function formar() {
  // Cada modelo ocupa hasta 24 MB de memoria gráfica: los que no van a pelear se sueltan, o un móvil no aguantaría los ciento treinta y ocho.
  for (const [id, m] of modelos) {
    if (equipos.flat().includes(id)) continue;
    m.scene.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      o.geometry.dispose();
      for (const v of Object.values(o.material)) if (v instanceof THREE.Texture) v.dispose();
      o.material.dispose();
    });
    modelos.delete(id);
  }
  const faltan = [...new Set(equipos.flat())].filter((id) => !modelos.has(id)); // las dos flotas pueden llevar el mismo barco
  let listos = 0;
  if (faltan.length) estado.textContent = naval ? 'Cargando barcos…' : 'Cargando personajes…';
  await Promise.all(faltan.map(async (id) => {
    const url = MODELOS[`./modelos/${id}.glb`];
    // La página de muestra no puede servir archivos .glb: allí los modelos van incrustados en el código (vite --assetsInlineLimit 9000000).
    modelos.set(id, url.startsWith('data:')
      ? await cargador.parseAsync(Uint8Array.from(atob(url.split(',')[1]), (c) => c.charCodeAt(0)).buffer, '')
      : await cargador.loadAsync(url));
    if (naval) aparejar(modelos.get(id)!.scene);
    estado.textContent = `Cargando ${naval ? 'barcos' : 'personajes'}: ${++listos} de ${faltan.length}.`;
  }));
  batalla = crearBatalla(...(equipos.map((e) => e.map((id) => ({ id, ...FUERZA }))) as [Miembro[], Miembro[]]));
  campo.luchadores = batalla.unidades.map((u) => {
    const { scene: raiz, animations } = modelos.get(u.heroe.id)!;
    if (naval) return new Nave(u, raiz, FONDEOS[u.bando][u.n % equipos[0].length]);
    const cerca = [...equipos[u.bando]].sort((a, b) => Number(!FICHAS[a].alcance) - Number(!FICHAS[b].alcance));
    return new Luchador(u, raiz, animations, { ...FICHAS[u.heroe.id], puesto: PUESTOS[u.bando][cerca.indexOf(u.heroe.id)] });
  });
  if (faltan.length) for (const l of campo.luchadores) await l.calentar();
  estado.textContent = '';
}
/** Vacía el campo: mientras se cargan modelos no hay nadie. */
function despejar() {
  for (const l of campo.luchadores) l.quitar();
  campo.luchadores = [];
}
async function pelear() {
  despejar();
  empezarCampo();
  await formar();
  objetivo = fijado = decision = null;
  musica('batalla');
  await espera(0.6);
  while (batalla.ganador === null) {
    await aplicar(empezarTurno(batalla));
    const u = batalla.activa as Unidad | null;
    sincronizar();
    if (!u) break; // alguien ha caído por el veneno y se ha acabado
    pintarTurno(u);
    const d = u.bando === 0 ? await decidirJugador(u) : (await espera(0.35), decidir(batalla, u));
    objetivo = d.objetivo;
    pintarBotones(null);
    if (d.refuerzo) await entrarDeRefuerzo(reforzar(batalla, d.refuerzo), u, huecoEnLinea(u.bando, d.refuerzo));
    else await (naval ? jugarNaval : jugar)(actuar(batalla, d.habilidad, d.objetivo), u, d.habilidad, d.objetivo);
    comprobar();
    await espera(0.12);
  }
  terminar(batalla.ganador === 0);
}
/** Sitio de la línea que ha quedado libre, para el barco que entra. */
function huecoEnLinea(bando: number, entra: Unidad) {
  const ocupados = campo.luchadores.filter((l) => l.u.bando === bando && l.u !== entra && !l.caido).map((l) => l.casa), sitios = FONDEOS[bando].slice(1, 1 + EN_LINEA).map(([x, z]) => v3(x, 0, z));
  return sitios.find((s) => !ocupados.some((o) => o.equals(s)))!;
}
/** Cada acción debe dejar las barras donde dicen las reglas. Si no, falta representar algún suceso. */
function comprobar() {
  for (const l of campo.luchadores) if (l.meta.vida !== l.u.vida) console.error(`Vida mal pintada: ${l.u.heroe.nombre} ${l.meta.vida} en vez de ${l.u.vida}`);
}
function decidirJugador(u: Unidad) {
  objetivo = objetivoInicial(batalla, u, fijado);
  pintarBotones(u);
  if (auto) return espera(0.35).then(() => decidir(batalla, u));
  estado.textContent = `Turno de ${u.heroe.nombre}: elige una habilidad${refuerzos(batalla).length ? ' o llama a un barco de la reserva' : ''}.`;
  return new Promise<{ habilidad: number; objetivo: Unidad; refuerzo?: Unidad }>((r) => { decision = (d) => { decision = null; r(d); }; });
}
function terminar(victoria: boolean) {
  fanfarria(victoria);
  estado.textContent = victoria ? 'Victoria.' : 'Derrota.';
  pintarBotones(null);
  for (const l of campo.luchadores) if (l instanceof Luchador && !l.caido) l.animar('victoria');
  // El último en caer tarda unos 3 s en deshacerse y su modelo se reutiliza en la batalla siguiente.
  void espera(3.3).then(() => abrir(victoria ? 'Victoria' : 'Derrota', victoria ? (naval ? 'Tu flota domina el mar.' : 'Tu equipo sigue en pie.') : 'Esta vez ha ganado el rival.'));
}

// ---- Mandos ----

function pintarTurno(u: Unidad) {
  buscar('#orden').replaceChildren(...[u, ...ordenDeTurnos(batalla)].slice(0, 7).map((x) => {
    const i = new Image();
    i.src = retrato(x.heroe.id);
    i.alt = x.heroe.nombre;
    i.className = x.bando ? 'rival' : '';
    return i;
  }));
}
/** Los botones enseñan las habilidades de quien tiene el turno. Con null se quedan como están, apagados. */
function pintarBotones(u: Unidad | null) {
  if (!u) {
    for (const b of botones.children) b.setAttribute('aria-disabled', 'true');
    return pintarObjetivo();
  }
  const h = u.heroe, lista = [{ img: `${h.id}-basico`, titulo: h.nombreBasico, r: 0, texto: `${h.nombreBasico}: ${Math.round(h.basico * 100)} % de daño.` },
    ...h.especiales.map((e, i) => ({ img: e.id, titulo: e.nombre, r: u.recargas[i], texto: `${e.nombre}: ${e.texto} ${u.recargas[i] ? `En recarga: ${turnos(u.recargas[i])}.` : `Recarga: ${turnos(e.recarga)}${e.definitiva ? ' de tus barcos' : ''}.`}` }))];
  botones.replaceChildren(...lista.map(({ img, titulo, r, texto }, i) => {
    const b = document.createElement('button'), foto = new Image();
    foto.src = ilustracion(img) ?? (i ? iconoHabilidad(img) : iconoBasico(h.id)); // los barcos aún no tienen ilustraciones: comparten icono y llevan el nombre
    foto.alt = '';
    b.append(foto, r ? String(r) : '');
    if (naval) { const s = document.createElement('small'); s.textContent = titulo; b.append(s); }
    b.dataset.n = String(i);
    b.dataset.ayuda = texto;
    b.setAttribute('aria-label', texto);
    // aria-disabled y no disabled: un botón desactivado no recibe la pulsación larga que lo explica.
    b.setAttribute('aria-disabled', String(auto || r > 0));
    return b;
  }), ...refuerzos(batalla).map((x) => { // un hueco en la línea: el buque insignia puede cubrirlo
    const b = document.createElement('button'), foto = new Image(), texto = `Llamar a ${x.heroe.nombre} de refuerzo. Al entrar: ${x.heroe.talentos[0].texto}`;
    foto.src = retrato(x.heroe.id);
    foto.alt = '';
    b.append(foto);
    b.className = 'refuerzo';
    b.dataset.refuerzo = String(x.n);
    b.dataset.ayuda = texto;
    b.setAttribute('aria-label', texto);
    b.setAttribute('aria-disabled', String(auto));
    return b;
  }));
  buscar<HTMLImageElement>('#quien img').src = retrato(u.heroe.id);
  buscar('#quien b').textContent = h.nombre;
  buscar('#quien').hidden = false;
  pintarObjetivo();
}
function pintarObjetivo() {
  const o = objetivo, panel = buscar('#rival');
  panel.hidden = !o || o.bando === 0;
  if (!o || o.bando === 0) return;
  panel.querySelector('b')!.textContent = o.heroe.nombre;
  panel.querySelector('img')!.src = retrato(o.heroe.id);
  const barra = panel.querySelector('i')!;
  barra.style.width = `${(100 * o.vida) / o.vidaMax}%`;
  barra.style.background = colorVida(o.vida / o.vidaMax);
}
function apuntar(u: Unidad) {
  if (!decision || !objetivos(batalla, batalla.activa!).includes(u)) return;
  objetivo = fijado = u;
  pintarObjetivo();
}
function usar(n: number) {
  const u = batalla.activa;
  if (decision && u && objetivo && !(n && u.recargas[n - 1])) decision({ habilidad: n, objetivo });
}
function llamar(n: number) {
  const refuerzo = refuerzos(batalla).find((x) => x.n === n);
  if (decision && refuerzo) decision({ habilidad: 0, objetivo: refuerzo, refuerzo });
}
const alternar = (b: HTMLElement, si: boolean) => b.setAttribute('aria-pressed', String(si));
function ponerAuto(si: boolean) {
  auto = si;
  alternar(buscar('[data-a=auto]'), si);
  if (si && decision) decision(decidir(batalla, batalla.activa!));
}
function abrir(titulo?: string, texto?: string) {
  titular(titulo, texto);
  dialogo.showModal();
}

// Elección de equipos: siempre están todos los puestos llenos. Poner a alguien que ya estaba en otro hueco los intercambia; en el mar, solo dentro de la misma flota.
let hueco: [number, number] = [0, 0];
const medallon = (id: string, dentro: string) => {
  const b = document.createElement('button'), i = new Image();
  i.src = retrato(id);
  i.alt = '';
  b.append(i);
  b.setAttribute('aria-label', dentro);
  return b;
};
const plantel = (): Record<string, Heroe> => (naval ? BARCOS : HEROES);
const nombre = (id: string) => plantel()[id].nombre;
const puesto = (n: number) => (naval ? (n === 0 ? 'Insignia' : n <= EN_LINEA ? `En línea ${n}` : `Reserva ${n - EN_LINEA}`) : n ? `Puesto ${n + 1}` : 'Líder');
const cabe = (id: string, n: number) => !naval || !!BARCOS[id].insignia === (n === 0);
function pintarEquipos() {
  equipos.forEach((e, bando) => buscar(`#equipo${bando}`).replaceChildren(...e.map((id, n) => {
    const b = medallon(id, `${puesto(n)}: ${nombre(id)}`);
    alternar(b, hueco[0] === bando && hueco[1] === n);
    b.dataset.a = 'hueco';
    b.dataset.n = `${bando}${n}`;
    if (!n) b.append(naval ? 'Insignia' : 'Líder');
    else if (naval && n > EN_LINEA) b.append('Reserva');
    return b;
  })));
  const [bando, n] = hueco;
  buscar('#cambio').textContent = `${n && !naval ? '' : `${puesto(n)}: `}${nombre(equipos[bando][n])}. Toca a quien quieras poner en su lugar.`;
  alternar(buscar('[data-a=tierra]'), !naval);
  alternar(buscar('[data-a=mar]'), naval);
  buscar('#titulo-0').textContent = naval ? 'Tu flota' : 'Tu equipo';
  buscar('#elegir').replaceChildren(...Object.keys(plantel()).filter((id) => cabe(id, n)).map((id) => { // en el orden del juego: por civilizaciones
    const b = medallon(id, nombre(id)), en = naval ? (equipos[bando].includes(id) ? bando : -1) : equipos.findIndex((e) => e.includes(id));
    alternar(b, equipos[bando][n] === id);
    b.className = ['tuyo', 'rival'][en] ?? '';
    b.dataset.a = 'heroe';
    b.dataset.n = id;
    return b;
  }));
}
function poner(id: string) {
  const [bando, n] = hueco, sale = equipos[bando][n];
  for (const e of naval ? [equipos[bando]] : equipos) if (e.includes(id)) e[e.indexOf(id)] = sale;
  equipos[bando][n] = id;
  pintarEquipos();
  buscar(`#elegir [data-n=${id}]`).focus(); // los botones se han rehecho
}

/** Pasa del templo al mar o al revés, con sus equipos. */
async function cambiarCampo(alMar: boolean) {
  if (alMar === naval) return;
  dialogo.inert = true;
  despejar();
  naval = alMar;
  equipos = alMar ? FLOTAS : EJERCITOS;
  hueco = [0, 0];
  Object.assign(piso, alMar ? { y: 0.2, polvo: '#dfe9ec', k: 1.7 } : { y: 0.02, polvo: '#8f8577', k: 1 });
  lienzo.setAttribute('aria-label', alMar ? 'Batalla naval en 3D entre dos flotas' : 'Batalla en 3D de cinco héroes contra otros cinco');
  ponerCampo(alMar);
  await formar();
  titular();
  pintarEquipos();
  dialogo.inert = false;
}
const titular = (texto = naval ? 'Batalla naval' : 'Batalla 5 contra 5', debajo = '') => { buscar('#titulo').textContent = texto; buscar('#resultado').textContent = debajo; };

let mantenido = false, reloj = 0;
const explicar = (e: Event) => { ayuda.textContent = (e.target as HTMLElement).closest<HTMLElement>('[data-ayuda]')?.dataset.ayuda ?? ''; };
botones.addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse') explicar(e); });
botones.addEventListener('focusin', (e) => { if ((e.target as HTMLElement).matches(':focus-visible')) explicar(e); });
botones.addEventListener('pointerdown', (e) => {
  mantenido = false;
  if (e.pointerType !== 'mouse') reloj = window.setTimeout(() => { mantenido = true; explicar(e); }, 350);
});
for (const s of ['pointerup', 'pointercancel', 'pointerleave', 'focusout']) botones.addEventListener(s, () => { clearTimeout(reloj); ayuda.textContent = ''; });
botones.addEventListener('contextmenu', (e) => e.preventDefault()); // la pulsación larga no debe abrir el menú del navegador
botones.addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest('button');
  if (b && !mantenido) { if (b.dataset.refuerzo) llamar(Number(b.dataset.refuerzo)); else usar(Number(b.dataset.n)); }
});
document.addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest<HTMLElement>('[data-a]');
  switch (b?.dataset.a) {
    case 'auto': ponerAuto(!auto); break;
    case 'rapido': mundo.velocidad = 3 - mundo.velocidad; alternar(b, mundo.velocidad === 2); break;
    case 'sonido': buscar('#volumen').hidden = !buscar('#volumen').hidden; alternar(b, !buscar('#volumen').hidden); break;
    case 'otro': {
      const ops = batalla?.activa ? objetivos(batalla, batalla.activa) : [];
      if (ops.length) apuntar(ops[(ops.indexOf(objetivo!) + 1) % ops.length]);
      break;
    }
    case 'hueco':
      hueco = [Number(b.dataset.n![0]), Number(b.dataset.n![1])];
      pintarEquipos();
      buscar(`#equipo${hueco[0]} [aria-pressed=true]`).focus();
      break;
    case 'tierra': case 'mar': cambiarCampo(b.dataset.a === 'mar').catch(avisar); break;
    case 'heroe': poner(b.dataset.n!); break;
    case 'jugar': case 'mirar':
      dialogo.close();
      ponerAuto(b.dataset.a === 'mirar');
      pelear().catch(avisar);
  }
});
dialogo.addEventListener('cancel', (e) => e.preventDefault()); // hay que elegir cómo empezar
buscar('#volumen').innerHTML = controlesSonido();

// Tocar a un enemigo lo elige como objetivo.
const rayo = new THREE.Raycaster(), caja = new THREE.Box3();
lienzo.addEventListener('pointerdown', (e) => {
  rayo.setFromCamera(new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2), camera);
  const tocados = campo.luchadores.filter((l) => l.u.bando === 1 && !l.caido && rayo.ray.intersectsBox(caja.setFromCenterAndSize(l.pecho(naval ? 1.2 : 1.1), naval ? new THREE.Vector3(3, 2.6, 1.6) : new THREE.Vector3(1, 2.4, 1))));
  tocados.sort((a, b) => a.casa.distanceTo(camera.position) - b.casa.distanceTo(camera.position));
  if (tocados.length) apuntar(tocados[0].u);
});

// ---- Carga y bucle ----

async function cargar() {
  if (location.hash === '#mar') await cambiarCampo(true); else await formar();
  await calentar();
  pintarEquipos();
  abrir();
}

let cuadros = 0, lapso = 0;
function cuadro(real: number) {
  const dt = avanzarTiempo(real), activa = batalla?.activa ?? null;
  for (const l of campo.luchadores) l.actualizar(dt, l.u === activa);
  for (const [aro, u] of [[aroActivo, activa], [aroObjetivo, decision ? objetivo : null]] as const) {
    const l = u && campo.luchadores[u.n];
    aro.visible = !!l;
    if (l) aro.position.copy(l.raiz.position).setY(piso.y + 0.01);
  }
  aroActivo.scale.setScalar((naval ? 5 : 1.5) + 0.1 * Math.sin(mundo.t * 5));
  aroObjetivo.scale.setScalar(naval ? 5 : 1.7);
  if (naval) {
    soplar();
    oleaje();
    actualizarMar(renderer, dt);
  } else ambiente();
  actualizarEfectos();
  renderer.render(scene, camera);
  cuadros++;
  lapso += real;
  if (lapso >= 0.5) {
    const { calls, triangles } = renderer.info.render;
    medidas.textContent = `${Math.round(cuadros / lapso)} cuadros/s\n${calls} dibujos\n${Math.round(triangles / 1000)} mil triángulos`;
    cuadros = lapso = 0;
  }
}
const tiempo = new THREE.Timer();
tiempo.connect(document);
renderer.setAnimationLoop(() => {
  tiempo.update();
  cuadro(Math.min(Math.max(tiempo.getDelta(), 0), 0.1));
});
function avisar(e: unknown) {
  console.error(e);
  estado.textContent = 'No se han podido cargar los modelos. Recarga la página.';
}
cargar().catch(avisar);

// Para las pruebas automáticas y la consola: permiten parar el bucle, dibujar cuadros sueltos y ver cada habilidad.
Object.assign(window, { renderer, scene, camera, cuadro, campo, mundo, jugar, jugarNaval, entrarDeRefuerzo, actuar, reforzar, aplicar, batalla: () => batalla });
