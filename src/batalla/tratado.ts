// El tratado de «Hierro y sangre»: Bismarck lo saca de detrás del cinto, se lo enseña al rival y lo tira al suelo. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { piso, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import type { Luchador } from './luchador.ts';
import { durante } from './tiempo.ts';

const TALLA = 1; // más grande no lo abarca la mano
let pliego: THREE.Object3D;
const papeles: THREE.Material[] = [];

export async function prepararTratado({ scene: s }: GLTF) {
  pliego = s;
  papeles.length = 0;
  s.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; papeles.push(o.material as THREE.Material); } });
  await renderer.compileAsync(s, camera, scene);
}
const opacidad = (k: number) => { for (const m of papeles) { m.transparent = k < 1; m.opacity = k; } };

/** Se lo pone en la mano izquierda, que está detrás de la espalda, y crece al salir. */
export function cogerTratado(l: Luchador) {
  opacidad(1);
  pliego.position.set(-0.026, 0.045, -0.032); // contra la palma, con los dedos por delante, bajo el sello, y el pulgar por detrás: es la «toma» de animar.py
  pliego.rotation.set(0, (-40 * Math.PI) / 180, 0);
  l.raiz.getObjectByName('punta_l')!.add(pliego);
  return durante(0.2, (k) => pliego.scale.setScalar(TALLA * (0.3 + 0.7 * k)));
}

/** Sale de la mano, cae a `lejos` metros de `l` hacia `meta`, algo a su izquierda para no pisarlo al correr, da un bote y se queda tendido con el sello hacia arriba. */
export async function tirarTratado(l: Luchador, meta: THREE.Vector3, lejos: number) {
  scene.attach(pliego);
  const de = pliego.position.clone(), giro = pliego.quaternion.clone(), pie = l.raiz.position, hacia = meta.clone().sub(pie).setY(0).normalize(), alto = piso.y + 0.055 * TALLA;
  const lado = v3(-hacia.z, 0, hacia.x).addScaledVector(hacia, 0.5).normalize(), arriba = v3(0, 1, 0), tendido = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(lado.clone().cross(arriba), lado, arriba));
  const cae = pie.clone().addScaledVector(hacia, lejos).add(v3(hacia.z, 0, -hacia.x).multiplyScalar(0.4)).setY(alto), para = cae.clone().addScaledVector(hacia, 0.28), vuelta = new THREE.Quaternion();
  await durante(0.36, (k) => {
    pliego.position.lerpVectors(de, cae, k).setY(de.y + (alto - de.y) * (0.45 * k + 0.55 * k * k));
    pliego.quaternion.slerpQuaternions(giro, tendido, k).premultiply(vuelta.setFromAxisAngle(lado, 2 * Math.PI * k));
  });
  await durante(0.22, (k) => {
    pliego.position.lerpVectors(cae, para, k * (2 - k)).y += 0.28 * k * (1 - k);
    pliego.quaternion.copy(tendido).premultiply(vuelta.setFromAxisAngle(lado, 0.5 * Math.sin(Math.PI * k)));
  });
}
export async function retirarTratado() {
  await durante(0.4, (k) => opacidad(1 - k));
  pliego.removeFromParent();
}
