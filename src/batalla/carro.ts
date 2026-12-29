// El carro de guerra de Ramsés: cuándo está en cada sitio durante su carga y a quién aparta. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { camera, renderer, scene } from './escenario.ts';

const ZANCADA = 4.5; // metros que avanza en cada vuelta de la animación «galope»: los de galope.py, para que las ruedas no patinen
export const PISO = 0.52; // altura del suelo de la caja
const MEDIO = 1.55; // lo que deja libre a cada lado al pasar

let raiz: THREE.Object3D, mezclador: THREE.AnimationMixer, galope: THREE.AnimationClip, material: THREE.MeshStandardMaterial;

export async function prepararCarro({ scene: s, animations }: GLTF) {
  raiz = s;
  mezclador = new THREE.AnimationMixer(s);
  mezclador.clipAction(galope = animations[0]).play();
  s.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; material = o.material; } });
  material.alphaHash = true;
  await renderer.compileAsync(s, camera, scene);
}

/** Un tramo del recorrido: pasa por cada punto [segundo, x, z] con curvas suaves. */
export function recorrido(puntos: [number, number, number][]) {
  const curva = new THREE.CubicInterpolant(new Float32Array(puntos.map((p) => p[0])), new Float32Array(puntos.flatMap((p) => [p[1], p[2]])), 2);
  const en = (t: number) => { const [x, z] = curva.evaluate(t); return new THREE.Vector3(x, 0, z); };
  return { en, rumbo: (t: number) => en(t + 0.02).sub(en(t - 0.02)).setY(0).normalize() };
}

/** Pone el carro en un punto mirando hacia `rumbo`. Con opacidad 0 lo retira. */
export function llevarCarro(p: THREE.Vector3, rumbo: THREE.Vector3, opacidad = 1) {
  if (opacidad <= 0) { scene.remove(raiz); return; }
  const avance = raiz.parent ? raiz.position.distanceTo(p) : 0;
  scene.add(raiz);
  raiz.position.copy(p);
  raiz.rotation.y = Math.atan2(rumbo.x, rumbo.z);
  material.opacity = opacidad;
  mezclador.update((avance / ZANCADA) * galope.duration);
}

/** Cuánto se aparta alguien para que no lo atraviese el tiro, que va cinco metros por delante de quien conduce. */
export function apartarse(casa: THREE.Vector3, p: THREE.Vector3, rumbo: THREE.Vector3) {
  const d = casa.clone().sub(p), lado = new THREE.Vector3(-rumbo.z, 0, rumbo.x), delante = d.dot(rumbo), ancho = d.dot(lado);
  const k = THREE.MathUtils.smoothstep(-delante, -6.5, -4.2) * THREE.MathUtils.smoothstep(delante, -3.5, -1);
  return lado.multiplyScalar(k * Math.max(0, MEDIO - Math.abs(ancho)) * (ancho < 0 ? -1 : 1));
}
