// Escenario fijo: luces, cámara, y el mar, el cielo o el campo de tierra, que decora campos.ts. La cámara no se mueve nunca durante la batalla.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import type { Campo } from '../reglas/campana.ts';
import { cieloAbierto } from './cielo.ts';
import { colocarCielo, HORIZONTE, mar } from './mar.ts';

const PIXELES_MAX = 1.5; // tope de densidad de píxeles: más nitidez cuesta rendimiento en móvil
const SOMBRA = 2048; // lado del mapa de sombras
/** Luces de cada campo: color e intensidad de la principal y de la de contra, cuánto alumbra el entorno y el color de la bruma, que es el del pie del telón. */
const LUZ: Record<Campo, readonly [string, number, string, number, number, string]> = {
  templo: ['#ffe2b8', 3.4, '#8fb4ff', 2.4, 0.45, '#e2c3a0'],
  desierto: ['#fff0d0', 3.7, '#ffc890', 2, 0.5, '#e6d3ae'],
  estepa: ['#fff4dc', 3.5, '#a8c8ff', 2.2, 0.5, '#c4d4de'],
  nieve: ['#cfe0ff', 2.7, '#7fe0c0', 2.4, 0.5, '#5d7290'],
  castillo: ['#ffe8c8', 3.1, '#9ab0d0', 2.2, 0.45, '#a9b3bc'],
  selva: ['#fff0c0', 3.2, '#7fd0a0', 2, 0.45, '#9db697'],
  jardin: ['#ffe4d6', 3.2, '#ffb0c8', 2.2, 0.5, '#e6c6ca'],
  frente: ['#ffc890', 2.9, '#ff7a40', 2.6, 0.4, '#8c7a6a'],
  mar: ['#ffd3a0', 3.3, '#ff8a4a', 3.4, 0.55, HORIZONTE],
  cielo: ['#fff2d8', 3, '#c8dcff', 1.6, 0.8, '#7fb2dc'],
};
let campo: Campo = 'templo';

export const lienzo = document.querySelector<HTMLCanvasElement>('#lienzo')!;
export const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, PIXELES_MAX));
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

export const scene = new THREE.Scene();
const niebla = (scene.fog = new THREE.Fog(0)), alFondo = (scene.background = new THREE.Color());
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
  const [, a, , b, c] = LUZ[campo];
  sol.intensity = a * (1 - 0.72 * k);
  contra.intensity = b * (1 - 0.4 * k);
  scene.environmentIntensity = c * (1 - 0.6 * k);
  mar.material.uniforms.luz.value = 1 - 0.5 * k;
  telon.material.color.setScalar(1 - 0.6 * k);
}
/** El campo de tierra. `fondo` mira a la cámara y crece con `lejos`, para que el decorado encuadre igual en cualquier pantalla; lo llena campos.ts. */
export const tierra = new THREE.Group(), fondo = new THREE.Group();
fondo.position.set(0.3, 0, -0.2);
fondo.rotation.y = Math.atan2(-2.8, 12.6);
/** Telón pintado que cierra el campo por detrás. */
export const telon = new THREE.Mesh(new THREE.PlaneGeometry(36, 3.6).translate(0, 1.8, -15), new THREE.MeshBasicMaterial({ fog: false }));
fondo.add(telon);
tierra.add(fondo);
scene.add(tierra, mar, cieloAbierto);

export const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 400);
const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
/** Dónde está la cámara y a qué punto mira, la proporción de pantalla desde la que se aleja, hasta dónde ve y la niebla: dónde empieza y acaba, lo que crece al alejarse y lo que no. */
const ENCUADRE = {
  tierra: { desde: v3(-2.8, 4.7, 12.6), centro: v3(0.3, 0.75, -0.2), ancho: 1.85, alcance: 80, niebla: [17, 44, 0, 0] },
  mar: { desde: v3(-1.2, 4.1, 23), centro: v3(0, 3.1, -0.4), ancho: 2, alcance: 320, niebla: [30, 95, 3, 24] },
  cielo: { desde: v3(-2.8, 4.4, 12.6).setLength(32.1), centro: v3(0, 0, 0), ancho: 1.69, alcance: 260, niebla: [55, 200, 0, 0] },
};
/** Cuánto se ha alejado la cámara para que quepan los dos equipos: 1 en pantallas anchas. */
export let lejos = 1;
export function ajustar() {
  const { clientWidth: ancho, clientHeight: alto } = lienzo;
  renderer.setSize(ancho, alto, false);
  camera.aspect = ancho / alto;
  // Alta y algo detrás de los nuestros. En pantallas estrechas se aleja hasta que caben los dos equipos.
  const e = ENCUADRE[campo === 'mar' || campo === 'cielo' ? campo : 'tierra'];
  lejos = Math.max(1, e.ancho / camera.aspect);
  camera.far = e.alcance * lejos;
  camera.updateProjectionMatrix();
  camera.position.copy(e.desde).multiplyScalar(lejos).add(e.centro);
  camera.lookAt(e.centro);
  niebla.near = e.niebla[0] * lejos + e.niebla[2];
  niebla.far = e.niebla[1] * lejos + e.niebla[3];
  fondo.scale.setScalar(lejos);
  if (campo === 'mar') colocarCielo(camera, lejos);
}
const TIEMPO: Record<string, string> = { tormenta: '#4a5668', sol: '#e8b878' }, tinte = new THREE.Color();
let nubarron = 0;
/** Lleva poco a poco el cielo de una batalla aérea hacia el tiempo que hace: `id` es el de aeronaves.ts, o nada si está en calma. */
export function cambiarTiempo(id: string | undefined, dt: number) {
  const k = 1 - Math.exp(-2 * dt);
  alFondo.lerp(tinte.set(TIEMPO[id ?? ''] ?? LUZ.cielo[5]), k);
  niebla.color.copy(alFondo);
  oscurecer(nubarron += ((id === 'tormenta' ? 0.7 : 0) - nubarron) * k);
}
/** Pone las luces y la cámara del campo. Su decorado lo monta campos.ts. */
export function ponerCampo(c: Campo) {
  campo = c;
  const naval = c === 'mar', aereo = c === 'cielo', abierto = naval || aereo;
  tierra.visible = !abierto;
  mar.visible = naval;
  cieloAbierto.visible = aereo;
  sol.position.set(...((abierto ? [-7, 13, 12] : [-5, 9, 6]) as [number, number, number]));
  contra.position.set(...((abierto ? [5, 4, -12] : [3, 3, -4]) as [number, number, number]));
  const [a, , b, , , bruma] = LUZ[c];
  sol.color.set(a);
  contra.color.set(b);
  Object.assign(sol.shadow.camera, aereo ? { left: -15, right: 15, top: 9, bottom: -9, near: 1, far: 40 } : naval ? { left: -13, right: 13, top: 9, bottom: -9, near: 1, far: 40 } : { left: -7.5, right: 7.5, top: 6, bottom: -5, near: 1, far: 24 });
  sol.shadow.camera.updateProjectionMatrix();
  niebla.color.set(bruma);
  alFondo.set(bruma);
  nubarron = 0;
  oscurecer(0);
  ajustar();
}
ponerCampo('templo');
