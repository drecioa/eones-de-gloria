// Los soldados que acompañan a su jefe en una especial: llegan, hacen su gesto a la vez que él y se desvanecen. Solo se cargan si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { Capa } from './capa.ts';
import { subir, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { cadaCuadro, durante } from './tiempo.ts';

/** Dónde se planta cada uno respecto al jefe, en metros hacia su izquierda y hacia delante. */
type Sitio = [number, number];
const A_LOS_LADOS: Sitio[] = [[1, -0.6], [-1, -0.6]];

/**
 * `gestos`: la animación con la que se planta cada uno en su sitio, y `desde`, los segundos de ella que se saltan al llegar.
 * Vienen con la animación `anda` durante `dura` segundos, a `paso` metros por segundo: la RAPIDEZ de animar.py, para que los pies no patinen.
 * Sin `anda`, aparecen ya en su sitio y con el gesto empezado. `escalon`: los segundos que cada uno se adelanta en el gesto al anterior.
 */
function escolta(gestos: string[], sitios: Sitio[], anda: string | null, paso: number, dura: number, desde: number, escalon = 0) {
  let soldados: { raiz: THREE.Object3D; mezclador: THREE.AnimationMixer; corre: THREE.AnimationAction | null; planta: THREE.AnimationAction; capa: Capa | null }[] = [];
  let telas: THREE.Material[] = []; // todos comparten materiales, así que se desvanecen a la vez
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
      soldados = gestos.map((gesto, i) => {
        const raiz = i ? clone(s) : s;
        const mezclador = new THREE.AnimationMixer(raiz), accion = (n: string) => mezclador.clipAction(animations.find((c) => c.name === n)!);
        const planta = accion(gesto).setLoop(THREE.LoopOnce, 1);
        planta.clampWhenFinished = true;
        return { raiz, mezclador, corre: anda ? accion(anda) : null, planta, capa: Capa.de(raiz) };
      });
      await renderer.compileAsync(s, camera, scene);
    },
    /** Llegan por detrás de `jefe` y enganchan con su gesto, para hacerlo todos a la vez. Se quedan hasta `retirar`. */
    async llegar(jefe: THREE.Object3D) {
      const frente = v3(0, 0, 1).applyQuaternion(jefe.quaternion), lado = v3(1, 0, 0).applyQuaternion(jefe.quaternion);
      const meta = sitios.map(([x, z]) => jefe.position.clone().addScaledVector(lado, x).addScaledVector(frente, z));
      for (const { raiz, mezclador, corre, planta } of soldados) {
        raiz.rotation.y = jefe.rotation.y;
        mezclador.stopAllAction();
        (corre ?? planta).reset().play();
        scene.add(raiz);
      }
      void cadaCuadro((dt) => {
        for (const { mezclador, capa } of soldados) { mezclador.update(dt); capa?.actualizar(dt); }
        return !soldados[0].raiz.parent;
      });
      await durante(dura, (k) => {
        opacidad(Math.min(1, (k * dura) / 0.36));
        soldados.forEach(({ raiz }, i) => raiz.position.copy(meta[i]).addScaledVector(frente, (k - 1) * dura * paso));
      });
      for (const [i, { corre, planta }] of soldados.entries()) {
        if (!corre) continue;
        planta.reset().play().time = desde + i * escalon;
        corre.crossFadeTo(planta, desde ? 0.12 : 0.3, false);
      }
    },
    /** Cada uno se gira hacia su blanco. */
    async encarar(blancos: THREE.Vector3[], dura: number) {
      const giros = soldados.map(({ raiz }, i) => { const d = blancos[i].clone().sub(raiz.position), de = raiz.rotation.y, x = Math.atan2(d.x, d.z) - de; return [de, Math.atan2(Math.sin(x), Math.cos(x))]; });
      await durante(dura, (k) => soldados.forEach(({ raiz }, i) => { raiz.rotation.y = giros[i][0] + giros[i][1] * k * k * (3 - 2 * k); }));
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
export const espartanos = escolta(['leonidas', 'leonidas'], A_LOS_LADOS, 'carrera', 5.2, 0.36, 0.36);
/** Los dos que cierran el cuadro con el Piquero de Tercio: llegan al paso, con la pica al hombro, y él los espera. */
export const piqueros = escolta(['tercio', 'tercio'], A_LOS_LADOS, 'marcha', 2, 0.6, 0);
/** Los otros cinco del monumento de Iwo Jima: entran a coger el asta cuando él ya no puede más. Cada uno tiene su gesto, y su sitio es el de MONUMENTO en animar.py más los metros que avanza el jefe (LEJOS). */
export const marines = escolta(['iwo1', 'iwo2', 'iwo3', 'iwo4', 'iwo5'], [[0.54, 1.31], [0.56, 0.73], [-0.1, 0.45], [0.58, 0.11], [-0.02, -0.21]], null, 0, 0.4, 0);
/** Los dos de Ceriñola: llegan al paso con el arcabuz cruzado, lo encaran y disparan cuando el Gran Capitán baja la bengala. */
export const arcabuceros = escolta(['arcabucero', 'arcabucero'], A_LOS_LADOS, 'marcha', 2, 0.6, 0);
/** Los cuatro del orden oblicuo de Federico: forman una línea al sesgo, para que la cámara los vea a los cuatro, y el fuego la recorre de un ala a la otra. */
export const granaderos = escolta(Array(4).fill('granadero'), [[-1.65, 0.9], [-0.55, 0.3], [0.55, -0.3], [1.65, -0.9]], 'marcha', 2, 0.9, 0, 0.08);
