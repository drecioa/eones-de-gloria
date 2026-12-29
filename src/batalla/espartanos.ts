// Los dos espartanos que cierran el muro de escudos con Leónidas: llegan corriendo, se plantan a sus lados y se desvanecen. Solo se cargan si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Capa } from './capa.ts';
import { subir, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { cadaCuadro, durante } from './tiempo.ts';

const PASO = 5.2; // metros por segundo: la RAPIDEZ de animar.py, para que los pies no patinen
const LLEGA = 0.36; // segundos de carrera
const HOMBRO = 1, DETRAS = 0.6; // a qué distancia de Leónidas se planta cada uno, hacia el lado y hacia atrás

let soldados: { raiz: THREE.Object3D; mezclador: THREE.AnimationMixer; corre: THREE.AnimationAction; planta: THREE.AnimationAction; capa: Capa | null }[] = [];
let telas: THREE.Material[] = []; // los dos comparten materiales, así que se desvanecen a la vez

export async function prepararEspartanos({ scene: s, animations }: GLTF) {
  telas = [];
  s.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false;
    o.material.alphaHash = true;
    telas.push(o.material);
  });
  soldados = [s, clone(s)].map((raiz) => {
    const mezclador = new THREE.AnimationMixer(raiz), accion = (n: string) => mezclador.clipAction(animations.find((c) => c.name === n)!);
    const planta = accion('leonidas').setLoop(THREE.LoopOnce, 1);
    planta.clampWhenFinished = true;
    return { raiz, mezclador, corre: accion('carrera'), planta, capa: Capa.de(raiz) };
  });
  await renderer.compileAsync(s, camera, scene);
}

const opacidad = (k: number) => { for (const m of telas) m.opacity = k; };

/** Llegan por detrás de `rey` y enganchan con su gesto, que ha de empezar a la vez, para dar el pisotón juntos. Se quedan hasta `retirarEspartanos`. */
export async function llegarEspartanos(rey: THREE.Object3D) {
  const frente = v3(0, 0, 1).applyQuaternion(rey.quaternion), lado = v3(1, 0, 0).applyQuaternion(rey.quaternion);
  const sitios = [1, -1].map((s) => rey.position.clone().addScaledVector(lado, s * HOMBRO).addScaledVector(frente, -DETRAS));
  for (const { raiz, mezclador, corre } of soldados) {
    raiz.rotation.y = rey.rotation.y;
    mezclador.stopAllAction();
    corre.reset().play();
    scene.add(raiz);
  }
  void cadaCuadro((dt) => {
    for (const { mezclador, capa } of soldados) { mezclador.update(dt); capa?.actualizar(dt); }
    return !soldados[0].raiz.parent;
  });
  await durante(LLEGA, (k) => {
    opacidad(k);
    soldados.forEach(({ raiz }, i) => raiz.position.copy(sitios[i]).addScaledVector(frente, (k - 1) * LLEGA * PASO));
  });
  for (const { corre, planta } of soldados) {
    planta.reset().play().time = LLEGA;
    corre.crossFadeTo(planta, 0.12, false);
  }
}

/** Dónde tiene cada uno el escudo. */
export const escudosEspartanos = () => soldados.map(({ raiz }) => raiz.getObjectByName('hand_l')!.getWorldPosition(v3()));

export async function retirarEspartanos(motas: string) {
  for (const { raiz } of soldados) subir(raiz.position, motas, 18, 0.45);
  await durante(0.35, (k) => opacidad(1 - k));
  for (const { raiz } of soldados) scene.remove(raiz);
}
