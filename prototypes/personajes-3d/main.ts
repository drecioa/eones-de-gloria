// Prototipo desechable: ¿convence un personaje 3D realista en el navegador? Ver BRIEF.md.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import modelo from './modelos/aquiles.glb?url';

// Ajustes que se juzgan en el prototipo.
const PIXELES_MAX = 2; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
const FUNDIDO = 0.15; // segundos de mezcla entre animaciones
const FONDO = '#191a22';

const buscar = <T extends HTMLElement>(s: string) => document.querySelector<T>(s)!;
const lienzo = buscar<HTMLCanvasElement>('#c'), estado = buscar('#estado'), medidas = buscar('#medidas');

const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

const scene = new THREE.Scene();
scene.background = new THREE.Color(FONDO);
scene.fog = new THREE.Fog(FONDO, 6, 17);
// El entorno da los reflejos del bronce; la luz principal modela y la de contra recorta la silueta.
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = 0.4;
const sol = new THREE.DirectionalLight('#ffe2b8', 3.4);
sol.position.set(-3, 4.5, 3.5);
sol.castShadow = true;
sol.shadow.mapSize.set(SOMBRA, SOMBRA);
Object.assign(sol.shadow.camera, { left: -2, right: 2, top: 2.8, bottom: -1.6, near: 1, far: 12 });
sol.shadow.bias = -0.0004;
sol.shadow.normalBias = 0.012;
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
losas.repeat.set(9, 9);
const suelo = new THREE.Mesh(new THREE.CircleGeometry(18, 64), new THREE.MeshStandardMaterial({ map: losas, color: '#9a8f84', bumpMap: losas, bumpScale: 3, roughness: 0.92 }));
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
for (const a of [-1.02, -0.62, -0.22, 0.22, 0.62, 1.02]) {
  const col = new THREE.Mesh(fuste, marmol), basa = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.6, 0.3, 40), marmol);
  col.position.set(Math.sin(a) * 7, 2.7, -Math.cos(a) * 7);
  basa.position.set(col.position.x, 0.15, col.position.z);
  scene.add(col, basa);
}

const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 60);
const controles = new OrbitControls(camera, lienzo);
Object.assign(controles, { enableDamping: true, enablePan: false, minDistance: 0.7, maxDistance: 9, maxPolarAngle: Math.PI * 0.52 });

let cerca = false;
/** Encuadre al que viaja la cámara; se anula en cuanto el jugador la mueve. */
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
  const lejos = Math.max(1, (cerca ? 0.8 : 0.95) / camera.aspect);
  const mira = cerca ? new THREE.Vector3(0, 1.6, 0.05) : new THREE.Vector3(0, 1.12, 0);
  const desde = cerca ? new THREE.Vector3(-0.42, 0.08, 1.45) : new THREE.Vector3(-1.6, 0.35, 5.6);
  destino = { mira, pos: mira.clone().addScaledVector(desde, lejos) };
}
function ajustar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  if (!camaraLibre) encuadrar();
}
addEventListener('resize', ajustar);

const TEXTO: Record<string, string> = { reposo: 'Aquiles espera órdenes.', ataque: 'Aquiles ataca con la lanza.', golpe: 'Aquiles recibe un golpe.', victoria: 'Aquiles celebra la victoria.' };
const botones = [...document.querySelectorAll<HTMLButtonElement>('button')];
let mezclador: THREE.AnimationMixer | null = null;

async function cargar() {
  const cargador = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  // La página de muestra no puede servir archivos .glb: allí el modelo va incrustado en el código (vite --assetsInlineLimit 9000000).
  const gltf = modelo.startsWith('data:')
    ? await cargador.parseAsync(Uint8Array.from(atob(modelo.split(',')[1]), (c) => c.charCodeAt(0)).buffer, '')
    : await cargador.loadAsync(modelo, (e) => {
        if (e.total) estado.textContent = `Cargando a Aquiles: ${Math.round((e.loaded / e.total) * 100)} %`;
      });
  gltf.scene.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false; // la caja de reposo no cubre la estocada
    const m = o.material as THREE.MeshStandardMaterial;
    for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
  });
  scene.add(gltf.scene);
  const mix = new THREE.AnimationMixer(gltf.scene);
  const acciones = Object.fromEntries(gltf.animations.map((c) => [c.name, mix.clipAction(c)]));
  for (const [n, a] of Object.entries(acciones)) if (n !== 'reposo') a.setLoop(THREE.LoopOnce, 1).clampWhenFinished = true;
  let actual = acciones.reposo.play();
  const poner = (nombre: string) => {
    const nueva = acciones[nombre];
    if (nueva !== actual) {
      nueva.reset().play();
      actual.crossFadeTo(nueva, FUNDIDO, false);
      actual = nueva;
    }
    estado.textContent = TEXTO[nombre];
    for (const b of botones) b.disabled = nombre !== 'reposo' && b.dataset.a !== 'camara';
  };
  mix.addEventListener('finished', () => poner('reposo'));
  buscar('footer').addEventListener('click', (e) => {
    const a = (e.target as HTMLElement).closest('button')?.dataset.a;
    if (a && a !== 'camara') poner(a);
  });
  poner('reposo');
  mezclador = mix;
}
buscar('[data-a=camara]').addEventListener('click', (e) => {
  cerca = !cerca;
  (e.currentTarget as HTMLElement).setAttribute('aria-pressed', String(cerca));
  encuadrar();
});

let cuadros = 0, lapso = 0;
function cuadro(dt: number) {
  mezclador?.update(dt);
  if (destino) {
    const k = 1 - Math.exp(-5 * dt);
    camera.position.lerp(destino.pos, k);
    controles.target.lerp(destino.mira, k);
    if (camera.position.distanceTo(destino.pos) < 0.005) destino = null;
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
