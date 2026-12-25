// Escenario fijo: luces, cámara y los dos campos, el templo y el mar. La cámara no se mueve nunca durante la batalla.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { colocarCielo, HORIZONTE, mar } from './mar.ts';

const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
const FONDO = '#191a22';
/** Luces de cada campo: color e intensidad de la principal y de la de contra, y cuánto alumbra el entorno. */
const LUZ = { templo: ['#ffe2b8', 3.4, '#8fb4ff', 2.6, 0.4], mar: ['#ffd3a0', 3.3, '#ff8a4a', 3.4, 0.55] } as const;
let enMar = false;

export const lienzo = document.querySelector<HTMLCanvasElement>('#lienzo')!;
export const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

export const scene = new THREE.Scene();
const niebla = (scene.fog = new THREE.Fog(FONDO));
// El entorno da los reflejos del bronce; la luz principal modela y la de contra recorta la silueta.
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
const sol = new THREE.DirectionalLight();
sol.position.set(-5, 9, 6);
sol.castShadow = true;
sol.shadow.mapSize.set(SOMBRA, SOMBRA);
sol.shadow.bias = -0.0004;
sol.shadow.normalBias = 0.03;
const contra = new THREE.DirectionalLight();
// Una sola luz de efectos, siempre presente: añadir luces en marcha obliga a rehacer los materiales y da tirones.
export const luzEfectos = new THREE.PointLight('#fff', 0, 9, 1.6);
scene.add(sol, contra, luzEfectos);
/** Oscurece el campo para que luzcan los poderes: 0 es la luz normal y 1, la más baja. */
export function oscurecer(k: number) {
  const [, a, , b, c] = LUZ[enMar ? 'mar' : 'templo'];
  sol.intensity = a * (1 - 0.72 * k);
  contra.intensity = b * (1 - 0.4 * k);
  scene.environmentIntensity = c * (1 - 0.6 * k);
  mar.material.uniforms.luz.value = 1 - 0.5 * k;
}
const templo = new THREE.Group();
scene.add(templo, mar);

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
templo.add(suelo);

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
  templo.add(col, basa);
}

export const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 400);
/** Cuánto se ha alejado la cámara para que quepan los dos equipos: 1 en pantallas anchas. */
export let lejos = 1;
export function ajustar() {
  const { clientWidth: ancho, clientHeight: alto } = lienzo;
  renderer.setSize(ancho, alto, false);
  camera.aspect = ancho / alto;
  // Alta y algo detrás de los nuestros. En pantallas estrechas se aleja hasta que caben los dos equipos.
  lejos = Math.max(1, (enMar ? 2 : 1.85) / camera.aspect);
  camera.far = enMar ? 320 * lejos : 80;
  camera.updateProjectionMatrix();
  const centro = enMar ? new THREE.Vector3(0, 3.1, -0.4) : new THREE.Vector3(0.3, 0.75, -0.2); // punto al que mira
  camera.position.copy(enMar ? new THREE.Vector3(-1.2, 4.1, 23) : new THREE.Vector3(-2.8, 4.7, 12.6)).multiplyScalar(lejos).add(centro);
  camera.lookAt(centro);
  niebla.near = (enMar ? 30 : 13.7) * lejos + 3;
  niebla.far = (enMar ? 95 : 13.7) * lejos + 24;
  if (enMar) colocarCielo(camera, lejos);
}
/** Cambia entre el templo de las batallas de tierra y el mar de las navales. */
export function ponerCampo(naval: boolean) {
  enMar = naval;
  templo.visible = !naval;
  mar.visible = naval;
  sol.position.set(...((naval ? [-7, 13, 12] : [-5, 9, 6]) as [number, number, number]));
  contra.position.set(...((naval ? [5, 4, -12] : [3, 3, -4]) as [number, number, number]));
  const [a, , b] = LUZ[naval ? 'mar' : 'templo'];
  sol.color.set(a);
  contra.color.set(b);
  Object.assign(sol.shadow.camera, naval ? { left: -13, right: 13, top: 9, bottom: -9, near: 1, far: 40 } : { left: -7.5, right: 7.5, top: 6, bottom: -5, near: 1, far: 24 });
  sol.shadow.camera.updateProjectionMatrix();
  niebla.color.set(naval ? HORIZONTE : FONDO);
  scene.background = new THREE.Color(naval ? HORIZONTE : FONDO);
  oscurecer(0);
  ajustar();
}
ponerCampo(false);
