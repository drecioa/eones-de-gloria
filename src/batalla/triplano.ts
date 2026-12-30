// El Fokker Dr.I del Barón Rojo. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import type { Luchador } from './luchador.ts';

const TALLA = 0.75; // algo menor que de verdad, para que quepa en el encuadre
let raiz: THREE.Object3D;
const hueso: Record<string, THREE.Object3D> = {};

export async function prepararTriplano({ scene: s }: GLTF) {
  raiz = s;
  s.scale.setScalar(TALLA);
  s.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.frustumCulled = false; } });
  for (const n of ['helice', 'boca', 'puesto', 'piloto']) hueso[n] = s.getObjectByName(n)!;
  const disco = new THREE.Mesh(new THREE.CircleGeometry(1.17, 40), new THREE.MeshBasicMaterial({ color: '#8a6238', transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false })); // el barrido de la hélice
  disco.position.z = 1.66;
  s.add(disco);
  await renderer.compileAsync(s, camera, scene);
}

/** Pone el triplano en `p`, con el morro hacia `meta` y ladeado `alabeo` radianes. Con `l`, lo pilota él; si no, un piloto cualquiera. */
export function volar(p: THREE.Vector3, meta: THREE.Vector3, alabeo: number, dt: number, l?: Luchador) {
  scene.add(raiz);
  raiz.position.copy(p);
  raiz.lookAt(meta);
  raiz.rotateZ(alabeo);
  hueso.helice.rotateY(dt * 38);
  hueso.piloto.scale.setScalar(l ? 0.001 : 1);
  raiz.updateMatrixWorld(true);
  if (!l) return;
  hueso.puesto.getWorldPosition(l.raiz.position);
  l.raiz.quaternion.copy(raiz.quaternion);
  l.raiz.scale.setScalar(TALLA);
}
export const bocaTriplano = (lado = 0) => hueso.boca.getWorldPosition(v3()).add(v3(0.12 * lado, 0, 0).applyQuaternion(raiz.quaternion));
export const retirarTriplano = () => scene.remove(raiz);
