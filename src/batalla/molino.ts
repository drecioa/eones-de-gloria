// El molino que Don Quijote toma por un gigante: brota del suelo con las aspas girando y vuelve a hundirse. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { polvo, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { cadaCuadro, durante } from './tiempo.ts';

const HONDO = 3.75; // metros que baja para no verse: hasta la punta del aspa más alta
let raiz: THREE.Object3D, aspas: THREE.Object3D;

export async function prepararMolino({ scene: s }: GLTF) {
  raiz = s;
  aspas = s.getObjectByName('aspas')!;
  s.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
  await renderer.compileAsync(s, camera, scene);
}

/** Lo alza en `sitio`, con la fachada girada `giro` radianes. Lo devuelto lo hunde. */
export function levantarMolino(sitio: THREE.Vector3, giro: number) {
  const tierra = () => { for (const x of [-0.95, 0, 0.95]) polvo(raiz.localToWorld(v3(x, 0, 0)).setY(0), 7, 1.8); };
  const mover = (de: number, a: number, dura: number) => durante(dura, (k) => { raiz.position.y = de + (a - de) * k * k * (3 - 2 * k); });
  raiz.position.copy(sitio).setY(-HONDO);
  raiz.rotation.y = giro;
  scene.add(raiz);
  raiz.updateMatrixWorld(true);
  tierra();
  void mover(-HONDO, 0, 0.8);
  void cadaCuadro((dt) => { aspas.rotateZ(-2.4 * dt); return !raiz.parent; });
  return async () => { tierra(); await mover(0, -HONDO, 0.7); scene.remove(raiz); };
}
