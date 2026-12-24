// Escenario fijo: luces, suelo, columnas y cámara. La cámara no se mueve nunca.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
const FONDO = '#191a22';

export const lienzo = document.querySelector<HTMLCanvasElement>('#c')!;
export const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

export const scene = new THREE.Scene();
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
// Una sola luz de efectos, siempre presente: añadir luces en marcha obliga a rehacer los materiales y da tirones.
export const luzEfectos = new THREE.PointLight('#fff', 0, 9, 1.6);
scene.add(sol, contra, luzEfectos);
/** Oscurece el templo para que luzcan los poderes: 0 es la luz normal y 1, la más baja. */
export function oscurecer(k: number) {
  sol.intensity = 3.4 * (1 - 0.72 * k);
  contra.intensity = 2.6 * (1 - 0.4 * k);
  scene.environmentIntensity = 0.4 * (1 - 0.6 * k);
}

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

export const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 80);
const CENTRO = new THREE.Vector3(0.3, 0.75, -0.2); // punto al que mira la cámara, que siempre está fija
/** Cuánto se ha alejado la cámara para que quepan los dos equipos: 1 en pantallas anchas. */
export let lejos = 1;
export function ajustar() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  // Alta y algo detrás de los nuestros. En pantallas estrechas se aleja hasta que caben los dos equipos.
  lejos = Math.max(1, 1.85 / camera.aspect);
  camera.position.set(-2.8, 4.7, 12.6).multiplyScalar(lejos).add(CENTRO);
  camera.lookAt(CENTRO);
  niebla.near = 13.7 * lejos + 3;
  niebla.far = 13.7 * lejos + 24;
}
addEventListener('resize', ajustar);
ajustar();
