// Prototipo desechable: ¿se ven y se mueven bien en el navegador unos personajes 3D hechos por código? Ver BRIEF.md.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { actuar, animar, crearFigura, type Figura } from './figuras.ts';

// Ajustes que se juzgan en el prototipo.
const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 1024; // lado del mapa de sombras
const FONDO = '#101426';

const lienzo = document.querySelector<HTMLCanvasElement>('#c')!;
const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

const scene = new THREE.Scene();
scene.background = new THREE.Color(FONDO);
scene.fog = new THREE.Fog(FONDO, 12, 34);
// Reflejos suaves para que el bronce y el oro no se vean negros.
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.45;
scene.add(new THREE.HemisphereLight('#bcd0ff', '#3a2f2a', 0.9));
const sol = new THREE.DirectionalLight('#fff1d6', 2.6);
sol.position.set(-4, 8, 5);
sol.castShadow = true;
sol.shadow.mapSize.set(SOMBRA, SOMBRA);
Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20 });
sol.shadow.bias = -0.0005;
sol.shadow.normalBias = 0.02;
scene.add(sol);

// Escenario: una plaza de piedra con columnas al fondo.
const plano = (geo: THREE.BufferGeometry, color: string, y: number) => {
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.9 }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = y;
  m.receiveShadow = true;
  scene.add(m);
  return m;
};
plano(new THREE.CircleGeometry(40, 48), '#1c2444', 0);
plano(new THREE.CircleGeometry(4.6, 48), '#39426b', 0.005);
plano(new THREE.RingGeometry(4.6, 4.75, 48), '#e2b23c', 0.01);
const marmol = new THREE.MeshStandardMaterial({ color: '#d8d2c4', roughness: 0.8 });
for (let i = -3; i <= 3; i++) {
  const a = i * 0.32, columna = new THREE.Group();
  columna.position.set(Math.sin(a) * 7.5, 0, -Math.cos(a) * 7.5);
  columna.add(new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.36, 4, 14), marmol));
  for (const y of [-2, 2]) {
    const losa = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.25, 0.95), marmol);
    losa.position.y = y;
    columna.add(losa);
  }
  columna.position.y = 2.12;
  scene.add(columna);
}

// Dos contra dos: Mito a la izquierda e Historia a la derecha, cada uno frente a su rival.
// Los de atrás van más al centro para que la cámara no los vea tapados por los de delante.
const figuras: Figura[] = [
  crearFigura('aquiles', -2.4, 0.9, 1), crearFigura('medusa', -1.5, -0.9, 1),
  crearFigura('cesar', 2.4, 0.9, -1), crearFigura('cleopatra', 1.5, -0.9, -1),
];
const rivalDe = (f: Figura) => figuras[(figuras.indexOf(f) + 2) % 4];
const dianas = figuras.map((f, i) => {
  scene.add(f.raiz);
  // Zona de toque invisible y generosa, para acertar con el dedo.
  const diana = new THREE.Mesh(new THREE.CapsuleGeometry(0.35, 1.1));
  diana.position.y = 0.95;
  diana.visible = false;
  diana.userData.i = i;
  f.raiz.add(diana);
  return diana;
});
const anillo = (color: string) => {
  const m = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.52, 32), new THREE.MeshBasicMaterial({ color }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.02;
  scene.add(m);
  return m;
};
const anilloElegido = anillo('#e2b23c'), anilloRival = anillo('#c8402f');

const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 80);
const controles = new OrbitControls(camera, lienzo);
Object.assign(controles, { enableDamping: true, enablePan: false, minDistance: 2, maxDistance: 26, maxPolarAngle: Math.PI * 0.49 });

let elegido = figuras[0], cerca = false, ocupado = false;
/** Encuadre al que viaja la cámara; se anula en cuanto el jugador la mueve con el dedo. */
let destino: { pos: THREE.Vector3; mira: THREE.Vector3 } | null = null;
/** El jugador ha movido la cámara: no se le quita al cambiar el tamaño (en el móvil pasa al ocultarse la barra del navegador). */
let camaraLibre = false;
controles.addEventListener('start', () => {
  destino = null;
  camaraLibre = true;
});

function encuadrar() {
  camaraLibre = false;
  // En pantallas estrechas la cámara se aleja hasta que cabe lo que se mira.
  if (cerca) {
    // De frente y un poco de lado, con el personaje en la mitad alta para que los botones no lo tapen.
    const mira = elegido.casa.clone().setY(0.8);
    const lejos = new THREE.Vector3(elegido.mira * 2.9, 0.4, 1.1).multiplyScalar(Math.max(1, 0.75 / camera.aspect));
    destino = { mira, pos: mira.clone().add(lejos) };
  } else {
    destino = { mira: new THREE.Vector3(0, 0.6, 0), pos: new THREE.Vector3(0, 2.3, Math.max(6.6, 8.6 / camera.aspect)) };
  }
}

const estado = document.querySelector<HTMLElement>('#estado')!;
const medidas = document.querySelector<HTMLElement>('#medidas')!;
const quien = document.querySelector<HTMLElement>('#quien')!;
const botonCamara = document.querySelector<HTMLButtonElement>('[data-a=camara]')!;
quien.innerHTML = figuras.map((f, i) => `<button data-i="${i}">${f.nombre}</button>`).join('');

function elegir(f: Figura) {
  elegido = f;
  quien.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', String(figuras[i] === f)));
  anilloElegido.position.setX(f.casa.x).setZ(f.casa.z);
  anilloRival.position.setX(rivalDe(f).casa.x).setZ(rivalDe(f).casa.z);
  if (cerca) encuadrar();
  if (!ocupado) estado.textContent = `${f.nombre} espera órdenes.`;
}

document.querySelector('footer')!.addEventListener('click', (e) => {
  const boton = (e.target as HTMLElement).closest('button');
  if (!boton) return;
  if (boton.dataset.i) return elegir(figuras[Number(boton.dataset.i)]);
  if (boton.dataset.a === 'camara') {
    cerca = !cerca;
    boton.setAttribute('aria-pressed', String(cerca));
    return encuadrar();
  }
  if (boton.dataset.a === 'ataque') {
    actuar(elegido, 'ataque', rivalDe(elegido));
    estado.textContent = `${elegido.nombre} ataca a ${rivalDe(elegido).nombre}.`;
  } else {
    actuar(elegido, 'victoria');
    estado.textContent = `${elegido.nombre} celebra.`;
  }
});

// Un toque sin arrastrar elige al personaje que haya debajo.
const rayo = new THREE.Raycaster();
let pulsado: [number, number] | null = null;
lienzo.addEventListener('pointerdown', (e) => (pulsado = [e.clientX, e.clientY]));
lienzo.addEventListener('pointerup', (e) => {
  if (!pulsado || Math.hypot(e.clientX - pulsado[0], e.clientY - pulsado[1]) > 8) return;
  rayo.setFromCamera(new THREE.Vector2((e.clientX / innerWidth) * 2 - 1, 1 - (e.clientY / innerHeight) * 2), camera);
  const toque = rayo.intersectObjects(dianas)[0];
  if (toque) elegir(figuras[toque.object.userData.i]);
});

function ajustar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  if (!camaraLibre) encuadrar();
}
addEventListener('resize', ajustar);

let ahora = 0, cuadros = 0, lapso = 0;
function cuadro(dt: number) {
  ahora += dt;
  for (const f of figuras) animar(f, ahora, dt);
  const actuando = figuras.some((f) => f.accion);
  if (actuando !== ocupado) {
    ocupado = actuando;
    for (const b of document.querySelectorAll<HTMLButtonElement>('[data-a=ataque], [data-a=victoria]')) b.disabled = ocupado;
    if (!ocupado) elegir(elegido);
  }
  if (destino) {
    const k = 1 - Math.exp(-6 * dt);
    camera.position.lerp(destino.pos, k);
    controles.target.lerp(destino.mira, k);
    if (camera.position.distanceTo(destino.pos) < 0.01) destino = null;
  }
  controles.update();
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
camera.position.copy(destino!.pos);
controles.target.copy(destino!.mira);
elegir(elegido);
const reloj = new THREE.Timer();
reloj.connect(document);
renderer.setAnimationLoop(() => {
  reloj.update();
  cuadro(Math.min(Math.max(reloj.getDelta(), 0), 0.1));
});

// Para las pruebas automáticas y la consola: permiten parar el bucle y dibujar cuadros sueltos.
Object.assign(window, { renderer, scene, cuadro });
