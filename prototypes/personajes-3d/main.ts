// Prototipo desechable: ¿convence una batalla de cinco contra cinco con personajes 3D realistas? Ver BRIEF.md.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

// Ajustes que se juzgan en el prototipo.
const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
const FUNDIDO = 0.15; // segundos de mezcla entre animaciones
const FONDO = '#191a22';
const VELOCIDAD = 5.2; // metros por segundo al correr hacia el rival
const IMPACTO = 0.7; // segundo de la animación de ataque en el que el arma llega o sale el disparo
const VUELO = 15; // metros por segundo de los disparos
/** Un modelo por personaje: `modelos/<clave>.glb`. */
const MODELOS = import.meta.glob<string>('./modelos/*.glb', { query: '?url', import: 'default', eager: true });
/** `puesto` es el sitio en el suelo [x, z]; están escalonados para que nadie tape a nadie desde la cámara. */
interface Ficha {
  modelo: string;
  nombre: string;
  puesto: [number, number];
  /** Distancia al rival desde la que ataca cuerpo a cuerpo; depende de lo que mida el arma. */
  alcance?: number;
  /** Los que atacan de lejos no se mueven del sitio: lanzan una flecha o un destello de este color. */
  disparo?: string;
  /** Altura de la barra de vida, para los que llevan sombrero u orejas. */
  alto?: number;
}
const EQUIPOS: [Ficha[], Ficha[]] = [
  [
    { modelo: 'aquiles', nombre: 'Aquiles', puesto: [-2.4, 0.1], alcance: 1.75 },
    { modelo: 'juana', nombre: 'Juana de Arco', puesto: [-1.5, 2.1], alcance: 1.4 },
    { modelo: 'cleopatra', nombre: 'Cleopatra', puesto: [-3.8, 1.9], alcance: 1.25, alto: 2.05 },
    { modelo: 'thor', nombre: 'Thor', puesto: [-3.2, -1.6], alcance: 1.3 },
    { modelo: 'merlin', nombre: 'Merlín', puesto: [-4.7, 0.5], disparo: '#5fb8ff', alto: 2.4 },
  ],
  [
    { modelo: 'samurai', nombre: 'Samurái', puesto: [2.2, -0.4], alcance: 1.5 },
    { modelo: 'jaguar', nombre: 'Guerrero Jaguar', puesto: [1.9, -3.1], alcance: 1.45, alto: 2.4 },
    { modelo: 'medusa', nombre: 'Medusa', puesto: [3.7, -2.1], disparo: '#8dff4a' },
    { modelo: 'gengis', nombre: 'Gengis Kan', puesto: [3.9, 1.1], disparo: 'flecha' },
    { modelo: 'anubis', nombre: 'Anubis', puesto: [5.8, -1.5], alcance: 1.8, alto: 2.45 },
  ],
];

const buscar = <T extends HTMLElement>(s: string) => document.querySelector<T>(s)!;
const lienzo = buscar<HTMLCanvasElement>('#c'), estado = buscar('#estado'), medidas = buscar('#medidas');

const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

const scene = new THREE.Scene();
scene.background = new THREE.Color(FONDO);
const niebla = (scene.fog = new THREE.Fog(FONDO));
// El entorno da los reflejos del bronce; la luz principal modela y la de contra recorta la silueta.
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = 0.4;
const sol = new THREE.DirectionalLight('#ffe2b8', 3.4);
sol.position.set(-5, 9, 6);
sol.castShadow = true;
sol.shadow.mapSize.set(SOMBRA, SOMBRA);
Object.assign(sol.shadow.camera, { left: -7.5, right: 7.5, top: 6, bottom: -5, near: 1, far: 24 });
sol.shadow.bias = -0.0004;
sol.shadow.normalBias = 0.03;
const contra = new THREE.DirectionalLight('#8fb4ff', 2.6);
contra.position.set(3, 3, -4);
scene.add(sol, contra);

/** Piedra con manchas y juntas, dibujada en un lienzo para no descargar texturas. */
function piedra(lado: number, juntas: boolean) {
  const c = document.createElement('canvas');
  c.width = c.height = lado;
  const g = c.getContext('2d')!;
  g.fillStyle = '#8d857a';
  g.fillRect(0, 0, lado, lado);
  for (let i = 0; i < 9000; i++) {
    const r = Math.random() ** 6 * lado * 0.09 + 0.6;
    g.fillStyle = `rgba(${Math.random() < 0.55 ? '38,33,30' : '196,186,168'},${0.10 * Math.random()})`;
    g.beginPath();
    g.arc(Math.random() * lado, Math.random() * lado, r, 0, 7);
    g.fill();
  }
  if (juntas) {
    g.strokeStyle = 'rgba(22,18,16,.85)';
    g.lineWidth = lado / 170;
    for (let f = 0; f < 4; f++) {
      const y = (f * lado) / 4;
      g.strokeRect(-9, y, lado + 18, lado / 4);
      for (let k = 0; k < 2; k++) {
        const x = ((k + (f % 2) / 2) * lado) / 2 + 3;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x, y + lado / 4);
        g.stroke();
      }
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}
const losas = piedra(1024, true);
losas.repeat.set(14, 14);
const suelo = new THREE.Mesh(new THREE.CircleGeometry(34, 64), new THREE.MeshStandardMaterial({ map: losas, color: '#9a8f84', bumpMap: losas, bumpScale: 3, roughness: 0.92 }));
suelo.rotation.x = -Math.PI / 2;
suelo.receiveShadow = true;
scene.add(suelo);

// Columnas acanaladas al fondo.
const marmol = new THREE.MeshStandardMaterial({ map: piedra(512, false), color: '#cfc6b6', roughness: 0.85 });
const fuste = new THREE.CylinderGeometry(0.36, 0.44, 5, 80, 1), pos = fuste.getAttribute('position');
for (let i = 0; i < pos.count; i++) {
  const a = Math.atan2(pos.getZ(i), pos.getX(i)), k = 1 - 0.07 * Math.abs(Math.sin(a * 10));
  pos.setX(i, pos.getX(i) * k).setZ(i, pos.getZ(i) * k);
}
fuste.computeVertexNormals();
for (const a of [-0.85, -0.57, -0.29, 0, 0.29, 0.57, 0.85]) {
  const col = new THREE.Mesh(fuste, marmol), basa = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.6, 0.3, 40), marmol);
  col.position.set(Math.sin(a) * 13, 2.7, 3 - Math.cos(a) * 13);
  basa.position.set(col.position.x, 0.15, col.position.z);
  scene.add(col, basa);
}

const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 80);
const CENTRO = new THREE.Vector3(0.3, 0.75, -0.2); // punto al que mira la cámara, que siempre está fija
function ajustar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  // Alta y algo detrás de los nuestros. En pantallas estrechas se aleja hasta que caben los dos equipos.
  const lejos = Math.max(1, 1.85 / camera.aspect);
  camera.position.set(-2.8, 4.7, 12.6).multiplyScalar(lejos).add(CENTRO);
  camera.lookAt(CENTRO);
  niebla.near = 13.7 * lejos + 3;
  niebla.far = 13.7 * lejos + 24;
}
addEventListener('resize', ajustar);

interface Luchador {
  ficha: Ficha;
  raiz: THREE.Object3D;
  casa: THREE.Vector3;
  giro: number;
  mezclador: THREE.AnimationMixer;
  acciones: Record<string, THREE.AnimationAction>;
  actual: THREE.AnimationAction;
  barra: THREE.Sprite;
  vida: number;
}
const equipos: [Luchador[], Luchador[]] = [[], []];
const luchadores: Luchador[] = [];

function animar(l: Luchador, nombre: string) {
  const nueva = l.acciones[nombre], anterior = l.actual;
  if (nueva === anterior && nueva.loop === THREE.LoopRepeat) return;
  nueva.reset().play();
  if (nueva !== anterior) anterior.crossFadeTo(nueva, FUNDIDO, false);
  l.actual = nueva;
}

const hojaBarra = (color: string) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ color, depthTest: false, fog: false, toneMapped: false }));
  return s;
};
const ANCHO_BARRA = 0.8;
function ponerVida(l: Luchador, vida: number) {
  l.vida = vida;
  l.barra.scale.x = ANCHO_BARRA * vida;
  l.barra.center.x = 0.5 / vida; // la barra se vacía hacia la izquierda
}

function crear(raiz: THREE.Object3D, clips: THREE.AnimationClip[], bando: 0 | 1, ficha: Ficha) {
  const casa = new THREE.Vector3(ficha.puesto[0], 0, ficha.puesto[1]);
  raiz.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false; // la caja de reposo no cubre la estocada
  });
  const giro = bando ? -Math.PI / 2 : Math.PI / 2;
  raiz.position.copy(casa);
  raiz.rotation.y = giro;
  const mezclador = new THREE.AnimationMixer(raiz);
  const acciones = Object.fromEntries(clips.map((c) => [c.name, mezclador.clipAction(c)]));
  for (const n of ['ataque', 'golpe']) acciones[n].setLoop(THREE.LoopOnce, 1).clampWhenFinished = true;
  acciones.reposo.play().time = Math.random() * 4; // que no respiren todos a la vez
  const fondo = hojaBarra('#101014'), barra = hojaBarra(bando ? '#e0584a' : '#6fd07a'), porta = new THREE.Group();
  fondo.scale.set(ANCHO_BARRA + 0.04, 0.1, 1);
  barra.scale.set(ANCHO_BARRA, 0.06, 1);
  fondo.renderOrder = 1;
  barra.renderOrder = 2;
  porta.position.y = ficha.alto ?? 2.2;
  porta.add(fondo, barra);
  raiz.add(porta);
  scene.add(raiz);
  const l: Luchador = { ficha, raiz, casa, giro, mezclador, acciones, actual: acciones.reposo, barra, vida: 1 };
  mezclador.addEventListener('finished', () => {
    if (l !== turno?.quien) animar(l, 'reposo');
  });
  equipos[bando].push(l);
  luchadores.push(l);
}

// Disparos: solo hay uno en vuelo a la vez, así que basta con un destello y una flecha que se reutilizan.
const brillo = document.createElement('canvas');
brillo.width = brillo.height = 64;
const pincel = brillo.getContext('2d')!, halo = pincel.createRadialGradient(32, 32, 0, 32, 32, 32);
for (const [en, tono] of [[0, '#fff'], [0.25, '#fffc'], [0.5, '#fff4'], [1, '#fff0']] as const) halo.addColorStop(en, tono);
pincel.fillStyle = halo;
pincel.fillRect(0, 0, 64, 64);
const destello = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(brillo), blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
destello.scale.setScalar(0.9);
const flecha = new THREE.Group(), punta = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.1, 6), new THREE.MeshStandardMaterial({ color: '#b9bec8', metalness: 1, roughness: 0.3 }));
const asta = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.8, 6), new THREE.MeshStandardMaterial({ color: '#7a5532' }));
asta.rotation.x = punta.rotation.x = Math.PI / 2; // a lo largo de z, hacia donde apunta lookAt
punta.position.z = 0.45;
flecha.add(asta, punta);
destello.visible = flecha.visible = false;
scene.add(destello, flecha);

/** Turno en marcha: ir hasta el rival, atacar y volver al puesto. Los que disparan atacan desde el suyo. */
interface Turno { quien: Luchador; rival: Luchador; fase: 'ida' | 'ataque' | 'vuelta'; t: number; golpeado: boolean; tiro?: THREE.Object3D }
let turno: Turno | null = null, numero = 0, pausa = 1, automatico = true;
const boton = buscar<HTMLButtonElement>('[data-a=ataque]');

function atacar() {
  const bando = numero % 2, i = Math.floor(numero / 2);
  const quien = equipos[bando][i % 5], rival = equipos[1 - bando][(i * 2 + 1) % 5], lejos = !!quien.ficha.disparo;
  numero++;
  turno = { quien, rival, fase: lejos ? 'ataque' : 'ida', t: 0, golpeado: false };
  animar(quien, lejos ? 'ataque' : 'carrera');
  estado.textContent = `Ataque: ${quien.ficha.nombre} contra ${rival.ficha.nombre}.`;
  boton.disabled = true;
}

function golpear(tu: Turno) {
  tu.golpeado = true;
  animar(tu.rival, 'golpe');
  ponerVida(tu.rival, tu.rival.vida > 0.3 ? tu.rival.vida - 0.22 : 1); // sin reglas: la barra se rellena al agotarse
}

const blanco = new THREE.Vector3();
/** Lanza el disparo en el momento justo de la animación y lo lleva hasta el pecho del rival. */
function disparar(tu: Turno, dt: number) {
  const { quien, rival } = tu, color = quien.ficha.disparo!;
  blanco.copy(rival.casa).setY(1.25);
  if (!tu.tiro) {
    tu.tiro = color === 'flecha' ? flecha : destello;
    if (tu.tiro === destello) destello.material.color.set(color);
    tu.tiro.position.copy(quien.casa).setY(1.5);
    tu.tiro.lookAt(blanco);
    tu.tiro.position.add(hacia.copy(blanco).sub(tu.tiro.position).setLength(0.8));
    tu.tiro.visible = true;
  }
  hacia.copy(blanco).sub(tu.tiro.position);
  if (hacia.length() <= VUELO * dt) {
    tu.tiro.visible = false;
    golpear(tu);
  } else tu.tiro.position.add(hacia.setLength(VUELO * dt));
}

const hacia = new THREE.Vector3();
/** Mueve al luchador hacia un punto y devuelve si ha llegado. */
function correr(l: Luchador, meta: THREE.Vector3, distancia: number, dt: number) {
  hacia.copy(meta).sub(l.raiz.position);
  const falta = hacia.length() - distancia;
  girar(l, Math.atan2(hacia.x, hacia.z), dt);
  l.raiz.position.addScaledVector(hacia.normalize(), Math.min(falta, VELOCIDAD * dt));
  return falta <= VELOCIDAD * dt;
}
function girar(l: Luchador, angulo: number, dt: number) {
  const d = Math.atan2(Math.sin(angulo - l.raiz.rotation.y), Math.cos(angulo - l.raiz.rotation.y));
  l.raiz.rotation.y += d * (1 - Math.exp(-14 * dt));
}

function avanzar(dt: number) {
  for (const l of luchadores) if (l !== turno?.quien) girar(l, l.giro, dt);
  if (!turno) {
    if (automatico && (pausa -= dt) <= 0) atacar();
    return;
  }
  const { quien, rival } = turno, { disparo, alcance = 0 } = quien.ficha;
  if (turno.fase === 'ida') {
    if (correr(quien, rival.casa, alcance, dt)) {
      turno.fase = 'ataque';
      animar(quien, 'ataque');
    }
  } else if (turno.fase === 'ataque') {
    turno.t += dt;
    if (disparo) girar(quien, Math.atan2(rival.casa.x - quien.casa.x, rival.casa.z - quien.casa.z), dt);
    if (turno.t >= IMPACTO && !turno.golpeado) disparo ? disparar(turno, dt) : golpear(turno);
    if (turno.golpeado && turno.t >= quien.acciones.ataque.getClip().duration * (disparo ? 1 : 0.82)) {
      turno.fase = 'vuelta';
      if (!disparo) animar(quien, 'carrera');
    }
  } else if (disparo || correr(quien, quien.casa, 0, dt)) {
    animar(quien, 'reposo');
    turno = null;
    pausa = 0.5;
    boton.disabled = automatico;
    estado.textContent = 'Listos para el siguiente ataque.';
  }
}

async function cargar() {
  const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  // La página de muestra no puede servir archivos .glb: allí los modelos van incrustados en el código (vite --assetsInlineLimit 9000000).
  let listos = 0;
  const cargarModelo = async ({ modelo }: Ficha) => {
    const url = MODELOS[`./modelos/${modelo}.glb`];
    const gltf = url.startsWith('data:')
      ? await cargador.parseAsync(Uint8Array.from(atob(url.split(',')[1]), (c) => c.charCodeAt(0)).buffer, '')
      : await cargador.loadAsync(url);
    estado.textContent = `Cargando personajes: ${++listos} de 10.`;
    return gltf;
  };
  for (const [bando, modelos] of (await Promise.all(EQUIPOS.map((e) => Promise.all(e.map(cargarModelo))))).entries()) {
    modelos.forEach((m, i) => crear(m.scene, m.animations, bando as 0 | 1, EQUIPOS[bando][i]));
  }
  estado.textContent = 'Empieza la batalla.';
  buscar('footer').addEventListener('click', (e) => {
    const b = (e.target as HTMLElement).closest('button');
    if (b === boton) atacar();
    else if (b) {
      automatico = !automatico;
      b.setAttribute('aria-pressed', String(automatico));
      boton.disabled = automatico || !!turno;
    }
  });
}

let cuadros = 0, lapso = 0;
function cuadro(dt: number) {
  if (luchadores.length) avanzar(dt);
  for (const l of luchadores) l.mezclador.update(dt);
  renderer.render(scene, camera);
  cuadros++;
  lapso += dt;
  if (lapso >= 0.5) {
    const { calls, triangles } = renderer.info.render;
    medidas.textContent = `${Math.round(cuadros / lapso)} cuadros/s\n${calls} dibujos\n${triangles} triángulos\npíxeles ×${renderer.getPixelRatio()}`;
    cuadros = lapso = 0;
  }
}

ajustar();
const reloj = new THREE.Timer();
reloj.connect(document);
renderer.setAnimationLoop(() => {
  reloj.update();
  cuadro(Math.min(Math.max(reloj.getDelta(), 0), 0.1));
});
cargar().catch((e: unknown) => {
  console.error(e);
  estado.textContent = 'No se han podido cargar los personajes. Recarga la página.';
});

// Para las pruebas automáticas y la consola: permiten parar el bucle y dibujar cuadros sueltos.
Object.assign(window, { renderer, scene, cuadro });
