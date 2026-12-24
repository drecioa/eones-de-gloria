// Prototipo desechable: ¿aguanta el estilo 3D una batalla de verdad, con sus habilidades, animaciones y partículas? Ver BRIEF.md.
import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { actuar, crearBatalla, decidir, empezarTurno, objetivoInicial, objetivos, ordenDeTurnos, type Batalla, type Unidad } from '../../src/reglas/combate.ts';
import { controlesSonido, fanfarria, musica } from '../../src/sonido.ts';
import { actualizarEfectos, calentar, marcaFija } from './efectos.ts';
import { camera, lienzo, renderer, scene } from './escenario.ts';
import { colorVida, Luchador, type Ficha } from './luchador.ts';
import { aplicar, campo, empezarCampo, jugar, sincronizar } from './poderes.ts';
import { avanzarTiempo, espera, mundo } from './tiempo.ts';

/** Un modelo por personaje: `modelos/<id del héroe>.glb`. */
const MODELOS = import.meta.glob<string>('./modelos/*.glb', { query: '?url', import: 'default', eager: true });
const HABILIDADES = import.meta.glob<string>('../../public/ilustraciones/{aquiles,juana,juana1,cleopatra,thor,thor1,merlin,samurai,jaguar,medusa,gengis,anubis}{,-basico}.webp', { query: '?url', import: 'default', eager: true });
const RETRATOS = import.meta.glob<string>('../../public/retratos/{aquiles,juana,cleopatra,thor,merlin,samurai,jaguar,medusa,gengis,anubis}-medallon.webp', { query: '?url', import: 'default', eager: true });
const ilustracion = (n: string) => HABILIDADES[`../../public/ilustraciones/${n}.webp`];
const retrato = (u: Unidad) => RETRATOS[`../../public/retratos/${u.heroe.id}-medallon.webp`];

// El primero de cada equipo es el líder.
const EQUIPOS: [Record<string, Ficha>, Record<string, Ficha>] = [
  {
    aquiles: { puesto: [-2.4, 0.1], alcance: 1.75 },
    juana: { puesto: [-1.5, 2.1], alcance: 1.4 },
    cleopatra: { puesto: [-3.8, 1.9], alcance: 1.25 },
    thor: { puesto: [-3.2, -1.6], alcance: 1.3 },
    merlin: { puesto: [-4.7, 0.5], alto: 2.5 },
  },
  {
    samurai: { puesto: [2.2, -0.4], alcance: 1.5, alto: 2.35 },
    jaguar: { puesto: [1.9, -3.1], alcance: 1.45, alto: 2.45 },
    medusa: { puesto: [3.7, -2.1] },
    gengis: { puesto: [3.9, 1.1] },
    anubis: { puesto: [5.8, -1.5], alcance: 1.8, alto: 2.5 },
  },
];
const FUERZA = { nivel: 35, estrellas: 4, grado: 4 }; // con estos números cada bando gana la mitad de las veces y salen unas 65 acciones

const buscar = <T extends HTMLElement>(s: string) => document.querySelector<T>(s)!;
const estado = buscar('#estado'), medidas = buscar('#medidas'), botones = buscar('#botones'), ayuda = buscar('#ayuda'), cartel = buscar('#cartel'), dialogo = buscar<HTMLDialogElement>('dialog');
const turnos = (n: number) => `${n} ${n === 1 ? 'turno' : 'turnos'}`;

const modelos = new Map<string, GLTF>();
const aroActivo = marcaFija('ONDA', '#ffd24a', 1.5), aroObjetivo = marcaFija('MIRA', '#ff4a3a', 1.7);
let batalla: Batalla, auto = true;
let objetivo: Unidad | null = null, fijado: Unidad | null = null;
/** Resuelve la decisión del jugador cuando le toca a uno de los suyos. */
let decision: ((d: { habilidad: number; objetivo: Unidad }) => void) | null = null;

campo.decir = (texto) => { estado.textContent = texto; };
campo.anunciar = (texto, bando) => {
  cartel.textContent = texto;
  cartel.className = bando ? 'rival' : '';
  cartel.getAnimations().forEach((a) => { a.cancel(); a.play(); });
};

// ---- Batalla ----

async function pelear() {
  for (const l of campo.luchadores) l.quitar();
  empezarCampo();
  const miembros = EQUIPOS.map((e) => Object.keys(e).map((id) => ({ id, ...FUERZA })));
  batalla = crearBatalla(miembros[0], miembros[1]);
  campo.luchadores = batalla.unidades.map((u) => {
    const { scene: raiz, animations } = modelos.get(u.heroe.id)!;
    return new Luchador(u, raiz, animations, EQUIPOS[u.bando][u.heroe.id]);
  });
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
    await jugar(actuar(batalla, d.habilidad, d.objetivo), u, d.habilidad, d.objetivo);
    comprobar();
    await espera(0.12);
  }
  terminar(batalla.ganador === 0);
}
/** Las barras deben acabar cada acción igual que las reglas. Si no, falta representar algún suceso. */
function comprobar() {
  void espera(0.3).then(() => {
    for (const l of campo.luchadores) if (Math.abs(l.vida - l.u.vida) > 1 && !batalla.activa) console.error(`Vida mal pintada: ${l.u.heroe.nombre} ${l.vida} en vez de ${l.u.vida}`);
  });
}
function decidirJugador(u: Unidad) {
  objetivo = objetivoInicial(batalla, u, fijado);
  pintarBotones(u);
  if (auto) return espera(0.35).then(() => decidir(batalla, u));
  estado.textContent = `Turno de ${u.heroe.nombre}: elige una habilidad.`;
  return new Promise<{ habilidad: number; objetivo: Unidad }>((r) => { decision = (d) => { decision = null; r(d); }; });
}
function terminar(victoria: boolean) {
  fanfarria(victoria);
  estado.textContent = victoria ? 'Victoria.' : 'Derrota.';
  pintarBotones(null);
  for (const l of campo.luchadores) if (!l.caido) l.animar('victoria');
  // El último en caer tarda 3,1 s en deshacerse y su modelo se reutiliza en la batalla siguiente.
  void espera(3.3).then(() => abrir(victoria ? 'Victoria' : 'Derrota', victoria ? 'Tu equipo sigue en pie.' : 'Esta vez ha ganado el rival.'));
}

// ---- Mandos ----

function pintarTurno(u: Unidad) {
  buscar('#orden').replaceChildren(...[u, ...ordenDeTurnos(batalla)].slice(0, 7).map((x) => {
    const i = new Image();
    i.src = retrato(x);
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
  const h = u.heroe, lista = [{ img: `${h.id}-basico`, r: 0, texto: `${h.nombreBasico}: ${Math.round(h.basico * 100)} % de daño.` },
    ...h.especiales.map((e, i) => ({ img: e.id, r: u.recargas[i], texto: `${e.nombre}: ${e.texto} ${u.recargas[i] ? `En recarga: ${turnos(u.recargas[i])}.` : `Recarga: ${turnos(e.recarga)}.`}` }))];
  botones.replaceChildren(...lista.map(({ img, r, texto }, i) => {
    const b = document.createElement('button'), foto = new Image();
    foto.src = ilustracion(img);
    foto.alt = '';
    b.append(foto, r ? String(r) : '');
    b.dataset.n = String(i);
    b.dataset.ayuda = texto;
    b.setAttribute('aria-label', texto);
    // aria-disabled y no disabled: un botón desactivado no recibe la pulsación larga que lo explica.
    b.setAttribute('aria-disabled', String(auto || r > 0));
    return b;
  }));
  buscar<HTMLImageElement>('#quien img').src = retrato(u);
  buscar('#quien b').textContent = h.nombre;
  pintarObjetivo();
}
function pintarObjetivo() {
  const o = objetivo, panel = buscar('#rival');
  panel.hidden = !o || o.bando === 0;
  if (!o || o.bando === 0) return;
  panel.querySelector('b')!.textContent = o.heroe.nombre;
  panel.querySelector('img')!.src = retrato(o);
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
const alternar = (b: HTMLElement, si: boolean) => b.setAttribute('aria-pressed', String(si));
function ponerAuto(si: boolean) {
  auto = si;
  alternar(buscar('[data-a=auto]'), si);
  if (si && decision) decision(decidir(batalla, batalla.activa!));
}
function abrir(titulo: string, texto: string) {
  dialogo.querySelector('h2')!.textContent = titulo;
  dialogo.querySelector('p')!.textContent = texto;
  dialogo.showModal();
}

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
  if (b && !mantenido) usar(Number(b.dataset.n));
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
    case 'jugar': case 'mirar':
      dialogo.close();
      ponerAuto(b.dataset.a === 'mirar');
      void pelear();
  }
});
dialogo.addEventListener('cancel', (e) => e.preventDefault()); // hay que elegir cómo empezar
buscar('#volumen').innerHTML = controlesSonido();

// Tocar a un enemigo lo elige como objetivo.
const rayo = new THREE.Raycaster(), caja = new THREE.Box3();
lienzo.addEventListener('pointerdown', (e) => {
  rayo.setFromCamera(new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2), camera);
  const tocados = campo.luchadores.filter((l) => l.u.bando === 1 && !l.caido && rayo.ray.intersectsBox(caja.setFromCenterAndSize(l.pecho(1.1), new THREE.Vector3(1, 2.4, 1))));
  tocados.sort((a, b) => a.casa.distanceTo(camera.position) - b.casa.distanceTo(camera.position));
  if (tocados.length) apuntar(tocados[0].u);
});

// ---- Carga y bucle ----

async function cargar() {
  const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), ids = EQUIPOS.flatMap((e) => Object.keys(e));
  // La página de muestra no puede servir archivos .glb: allí los modelos van incrustados en el código (vite --assetsInlineLimit 9000000).
  await Promise.all(ids.map(async (id) => {
    const url = MODELOS[`./modelos/${id}.glb`];
    modelos.set(id, url.startsWith('data:')
      ? await cargador.parseAsync(Uint8Array.from(atob(url.split(',')[1]), (c) => c.charCodeAt(0)).buffer, '')
      : await cargador.loadAsync(url));
    estado.textContent = `Cargando personajes: ${modelos.size} de ${ids.length}.`;
  }));
  const { unidades } = crearBatalla(...(EQUIPOS.map((e) => Object.keys(e).map((id) => ({ id, ...FUERZA }))) as [never[], never[]]));
  campo.luchadores = unidades.map((u) => new Luchador(u, modelos.get(u.heroe.id)!.scene, modelos.get(u.heroe.id)!.animations, EQUIPOS[u.bando][u.heroe.id]));
  await calentar();
  for (const l of campo.luchadores) await l.calentar();
  estado.textContent = '';
  abrir('Batalla 5 contra 5', 'Cada héroe tiene sus habilidades, con las mismas reglas del juego.');
}

let cuadros = 0, lapso = 0;
function cuadro(real: number) {
  const dt = avanzarTiempo(real), activa = batalla?.activa ?? null;
  for (const l of campo.luchadores) l.actualizar(dt, l.u === activa);
  for (const [aro, u] of [[aroActivo, activa], [aroObjetivo, decision ? objetivo : null]] as const) {
    aro.visible = !!u;
    if (u) aro.position.copy(campo.luchadores[u.n].raiz.position).setY(0.03);
  }
  aroActivo.scale.setScalar(1.5 + 0.1 * Math.sin(mundo.t * 5));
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
cargar().catch((e: unknown) => {
  console.error(e);
  estado.textContent = 'No se han podido cargar los personajes. Recarga la página.';
});

// Para las pruebas automáticas y la consola: permiten parar el bucle, dibujar cuadros sueltos y ver cada habilidad.
Object.assign(window, { renderer, cuadro, campo, mundo, jugar, actuar, batalla: () => batalla });
