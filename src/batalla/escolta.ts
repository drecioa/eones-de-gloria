// Los soldados que acompañan a su jefe en una especial, uno a cada lado: llegan por detrás, hacen su mismo gesto y se desvanecen. Solo se cargan si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Capa } from './capa.ts';
import { subir, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { cadaCuadro, durante } from './tiempo.ts';

const HOMBRO = 1, DETRAS = 0.6; // a qué distancia del jefe se planta cada uno, hacia el lado y hacia atrás

/**
 * `gesto`: la animación con la que se plantan, casi siempre la misma que hace el jefe, y `desde`, los segundos de ella que se saltan al llegar.
 * Vienen con la animación `anda` durante `dura` segundos, a `paso` metros por segundo: la RAPIDEZ de animar.py, para que los pies no patinen.
 */
function escolta(gesto: string, anda: string, paso: number, dura: number, desde: number) {
  let soldados: { raiz: THREE.Object3D; mezclador: THREE.AnimationMixer; corre: THREE.AnimationAction; planta: THREE.AnimationAction; capa: Capa | null }[] = [];
  let telas: THREE.Material[] = []; // los dos comparten materiales, así que se desvanecen a la vez
  const opacidad = (k: number) => { for (const m of telas) m.opacity = k; };
  return {
    async preparar({ scene: modelo, animations }: GLTF) {
      telas = [];
      const s = clone(modelo); // el modelo puede ser también el del jefe, que ni se desvanece ni se mueve con ellos
      s.traverse((o) => {
        if (!(o instanceof THREE.Mesh)) return;
        o.castShadow = o.receiveShadow = true;
        o.frustumCulled = false;
        o.material = o.material.clone();
        o.material.alphaHash = true;
        telas.push(o.material);
      });
      soldados = [s, clone(s)].map((raiz) => {
        const mezclador = new THREE.AnimationMixer(raiz), accion = (n: string) => mezclador.clipAction(animations.find((c) => c.name === n)!);
        const planta = accion(gesto).setLoop(THREE.LoopOnce, 1);
        planta.clampWhenFinished = true;
        return { raiz, mezclador, corre: accion(anda), planta, capa: Capa.de(raiz) };
      });
      await renderer.compileAsync(s, camera, scene);
    },
    /** Llegan por detrás de `jefe` y enganchan con su gesto, para hacerlo los tres a la vez. Se quedan hasta `retirar`. */
    async llegar(jefe: THREE.Object3D) {
      const frente = v3(0, 0, 1).applyQuaternion(jefe.quaternion), lado = v3(1, 0, 0).applyQuaternion(jefe.quaternion);
      const sitios = [1, -1].map((s) => jefe.position.clone().addScaledVector(lado, s * HOMBRO).addScaledVector(frente, -DETRAS));
      for (const { raiz, mezclador, corre } of soldados) {
        raiz.rotation.y = jefe.rotation.y;
        mezclador.stopAllAction();
        corre.reset().play();
        scene.add(raiz);
      }
      void cadaCuadro((dt) => {
        for (const { mezclador, capa } of soldados) { mezclador.update(dt); capa?.actualizar(dt); }
        return !soldados[0].raiz.parent;
      });
      await durante(dura, (k) => {
        opacidad(Math.min(1, (k * dura) / 0.36));
        soldados.forEach(({ raiz }, i) => raiz.position.copy(sitios[i]).addScaledVector(frente, (k - 1) * dura * paso));
      });
      for (const { corre, planta } of soldados) {
        planta.reset().play().time = desde;
        corre.crossFadeTo(planta, desde ? 0.12 : 0.3, false);
      }
    },
    /** Dónde tiene cada uno ese hueso. */
    huesos: (nombre: string) => soldados.map(({ raiz }) => raiz.getObjectByName(nombre)!.getWorldPosition(v3())),
    async retirar(motas: string) {
      for (const { raiz } of soldados) subir(raiz.position, motas, 18, 0.45);
      await durante(0.35, (k) => opacidad(1 - k));
      for (const { raiz } of soldados) scene.remove(raiz);
    },
  };
}

/** Los dos del muro de escudos de Leónidas: llegan a la carrera, con su gesto ya empezado. */
export const espartanos = escolta('leonidas', 'carrera', 5.2, 0.36, 0.36);
/** Los dos que cierran el cuadro con el Piquero de Tercio: llegan al paso, con la pica al hombro, y él los espera. */
export const piqueros = escolta('tercio', 'marcha', 2, 0.6, 0);
/** Los dos de Ceriñola: llegan al paso con el arcabuz cruzado, lo encaran y disparan cuando el Gran Capitán baja la bengala. */
export const arcabuceros = escolta('arcabucero', 'marcha', 2, 0.6, 0);
