// El león de Ishtar: duerme a sus pies, se levanta y ruge durante su encantamiento. Solo se carga si ella pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';

let raiz: THREE.Object3D, mezclador: THREE.AnimationMixer, cabeza: THREE.Object3D, pieles: THREE.Material[] = [];

export async function prepararLeon({ scene: s, animations }: GLTF) {
  raiz = s;
  mezclador = new THREE.AnimationMixer(s);
  const despierta = mezclador.clipAction(animations[0]).setLoop(THREE.LoopOnce, 1);
  despierta.clampWhenFinished = true;
  despierta.play();
  cabeza = s.getObjectByName('mandibula')!;
  pieles = [];
  s.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false;
    o.material.alphaHash = true; // para que nazca de la luz y vuelva a ella
    pieles.push(o.material);
  });
  await renderer.compileAsync(s, camera, scene);
}

/** Pone al león en `p` mirando a `rumbo`, en el segundo `t` de su despertar. `cuerpo` va de 0, invisible, a 1. Devuelve dónde tiene la boca. */
export function llevarLeon(p: THREE.Vector3, rumbo: number, t: number, cuerpo: number) {
  scene.add(raiz);
  raiz.position.copy(p);
  raiz.rotation.y = rumbo;
  mezclador.setTime(t);
  for (const m of pieles) m.opacity = cuerpo;
  raiz.updateMatrixWorld(true);
  return cabeza.getWorldPosition(v3());
}

export const retirarLeon = () => scene.remove(raiz);
