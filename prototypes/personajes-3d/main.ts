// Prototipo desechable: ¿convence una batalla de cinco contra cinco con personajes 3D realistas? Ver BRIEF.md.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import aquiles from './modelos/aquiles.glb?url';
import juana from './modelos/juana.glb?url';

// Ajustes que se juzgan en el prototipo.
const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
const FUNDIDO = 0.15; // segundos de mezcla entre animaciones
const FONDO = '#191a22';
const VELOCIDAD = 5.2; // metros por segundo al correr hacia el rival
const IMPACTO = 0.7; // segundo de la animación de ataque en el que la lanza llega
// Modelo de cada personaje y distancia al rival desde la que ataca: la espada llega menos que la lanza.
const PERSONAJES = [{ modelo: aquiles, alcance: 1.75 }, { modelo: juana, alcance: 1.4 }];
// Puestos en el suelo [x, z] de cada equipo, escalonados para que nadie tape a nadie desde la cámara.
const PUESTOS: [number, number][][] = [
  [[-2.4, 0.1], [-1.5, 1.8], [-3.6, 2.2], [-3.2, -1.6], [-4.7, 0.5]],
  [[2.2, -0.4], [1.9, -3.1], [3.7, -2.1], [3.9, 1.1], [5.7, -1.1]],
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
  raiz: THREE.Object3D;
  casa: THREE.Vector3;
  giro: number;
  mezclador: THREE.AnimationMixer;
  acciones: Record<string, THREE.AnimationAction>;
  actual: THREE.AnimationAction;
  barra: THREE.Sprite;
  vida: number;
  alcance: number;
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

/** Copia del material con el rojo de la tela cambiado a azul, para distinguir a los rivales. */
function deAzul(m: THREE.MeshStandardMaterial) {
  const img = m.map!.image as ImageBitmap, c = document.createElement('canvas');
  c.width = img.width;
  c.height = img.height;
  const g = c.getContext('2d')!;
  g.drawImage(img, 0, 0);
  const px = g.getImageData(0, 0, c.width, c.height), d = px.data;
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 1] > d[i] * 0.6) continue; // el bronce y el cuero tienen más verde que la tela
    const r = d[i];
    d[i] = d[i + 2];
    d[i + 1] = r * 0.42;
    d[i + 2] = r;
  }
  g.putImageData(px, 0, 0);
  const azul = m.clone(), t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.flipY = m.map!.flipY;
  t.anisotropy = 4;
  azul.map = t;
  return azul;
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

function crear(modelo3d: THREE.Object3D, clips: THREE.AnimationClip[], bando: 0 | 1, [x, z]: [number, number], alcance: number) {
  const raiz = clone(modelo3d), casa = new THREE.Vector3(x, 0, z);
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
  porta.position.y = 2.2;
  porta.add(fondo, barra);
  raiz.add(porta);
  scene.add(raiz);
  const l: Luchador = { raiz, casa, giro, mezclador, acciones, actual: acciones.reposo, barra, vida: 1, alcance };
  mezclador.addEventListener('finished', () => {
    if (l !== turno?.quien) animar(l, 'reposo');
  });
  equipos[bando].push(l);
  luchadores.push(l);
}

/** Turno en marcha: ir hasta el rival, atacar y volver al puesto. */
interface Turno { quien: Luchador; rival: Luchador; fase: 'ida' | 'ataque' | 'vuelta'; t: number; golpeado: boolean }
let turno: Turno | null = null, numero = 0, pausa = 1, automatico = true;
const boton = buscar<HTMLButtonElement>('[data-a=ataque]');

function atacar() {
  const bando = numero % 2, i = Math.floor(numero / 2);
  const quien = equipos[bando][i % 5], rival = equipos[1 - bando][(i * 2 + 1) % 5];
  numero++;
  turno = { quien, rival, fase: 'ida', t: 0, golpeado: false };
  animar(quien, 'carrera');
  estado.textContent = bando ? 'Ataca el equipo azul.' : 'Ataca el equipo rojo.';
  boton.disabled = true;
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
  const { quien, rival } = turno;
  if (turno.fase === 'ida') {
    if (correr(quien, rival.casa, quien.alcance, dt)) {
      turno.fase = 'ataque';
      animar(quien, 'ataque');
    }
  } else if (turno.fase === 'ataque') {
    turno.t += dt;
    if (turno.t >= IMPACTO && !turno.golpeado) {
      turno.golpeado = true;
      animar(rival, 'golpe');
      ponerVida(rival, rival.vida > 0.3 ? rival.vida - 0.22 : 1); // sin reglas: la barra se rellena al agotarse
    }
    if (turno.t >= quien.acciones.ataque.getClip().duration * 0.82) {
      turno.fase = 'vuelta';
      animar(quien, 'carrera');
    }
  } else if (correr(quien, quien.casa, 0, dt)) {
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
  const modelos = await Promise.all(PERSONAJES.map(({ modelo }) => modelo.startsWith('data:')
    ? cargador.parseAsync(Uint8Array.from(atob(modelo.split(',')[1]), (c) => c.charCodeAt(0)).buffer, '')
    : cargador.loadAsync(modelo)));
  const raices: THREE.Object3D[][] = [[], []];
  for (const [n, gltf] of modelos.entries()) {
    for (const [bando, raiz] of [gltf.scene, clone(gltf.scene)].entries()) {
      raiz.traverse((o) => {
        if (!(o instanceof THREE.Mesh)) return;
        o.castShadow = o.receiveShadow = true;
        o.frustumCulled = false; // la caja de reposo no cubre la estocada
        if (!bando || PERSONAJES[n].modelo !== aquiles) return; // solo Aquiles cambia de color: el blanco de Juana se confunde con el acero
        if (o.material.name === 'armadura') o.material = deAzul(o.material);
        else if (o.material.name === 'penacho') {
          o.material = o.material.clone();
          o.material.color.set(0, 0, 0);
          o.material.emissive.set('#0b1f66');
        }
      });
      raices[bando][n] = raiz;
    }
  }
  // los dos personajes se alternan en los puestos
  for (const bando of [0, 1] as const) PUESTOS[bando].forEach((p, i) => crear(raices[bando][i % 2], modelos[i % 2].animations, bando, p, PERSONAJES[i % 2].alcance));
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
  estado.textContent = 'No se ha podido cargar el modelo. Recarga la página.';
});

// Para las pruebas automáticas y la consola: permiten parar el bucle y dibujar cuadros sueltos.
Object.assign(window, { renderer, scene, cuadro });
