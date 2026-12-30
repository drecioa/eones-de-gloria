// El molino que Don Quijote toma por un gigante: un decorado que aparece tumbado, se pone en pie y vuelve a caer de espaldas. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { polvo, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { cadaCuadro, durante, espera } from './tiempo.ts';

const PIE = v3(0, 0, -0.08), CUMBRE = v3(0, 3.1, -0.08); // el canto trasero de la fachada, sobre el que bascula, y la punta del tejado. Tumbado, los tornapuntas quedan bajo el suelo: apoyado en ellos parecía una mesa
const X = v3(1, 0, 0), Y = v3(0, 1, 0);
let raiz: THREE.Object3D, aspas: THREE.Object3D, telas: THREE.Material[] = [];

export async function prepararMolino({ scene: s }: GLTF) {
  raiz = s;
  telas = [];
  aspas = s.getObjectByName('aspas')!;
  s.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.receiveShadow = true;
    o.frustumCulled = false;
    o.material.alphaHash = true;
    telas.push(o.material);
  });
  await renderer.compileAsync(s, camera, scene);
}

/** Aparece tumbado detrás de `sitio` y se pone en pie allí, con la fachada girada `giro` radianes. Lo devuelto lo derriba de espaldas. */
export function levantarMolino(sitio: THREE.Vector3, giro: number) {
  const frente = new THREE.Quaternion().setFromAxisAngle(Y, giro), vuelco = new THREE.Quaternion();
  let caido = 1;
  const inclinar = (k: number) => { // 1 es tumbado y 0, en pie
    caido = k;
    vuelco.setFromAxisAngle(X, (-Math.PI / 2) * k);
    raiz.quaternion.copy(frente).multiply(vuelco);
    raiz.position.copy(PIE).applyQuaternion(vuelco).negate().add(PIE).applyQuaternion(frente).add(sitio);
  };
  const velar = (de: number, a: number, dura: number) => durante(dura, (k) => { for (const t of telas) t.opacity = de + (a - de) * k; });
  const sombra = (si: boolean) => raiz.traverse((o) => { o.castShadow = si; });
  const tierra = (z: number, y: number, n: number) => { raiz.updateMatrixWorld(true); for (const x of [-0.9, 0, 0.9]) polvo(raiz.localToWorld(v3(x, y, z)).setY(0), n, 1.8); };
  inclinar(1);
  scene.add(raiz);
  sombra(true);
  void cadaCuadro((dt) => { aspas.rotateZ(-1.6 * (1 - caido) * dt); return !raiz.parent; }); // cogen vuelo al ponerse en pie
  void (async () => {
    await velar(0, 1, 0.3);
    await durante(0.8, (k) => inclinar(1 - k * k * (3 - 2 * k)));
    tierra(0.37, 0, 5); // asienta las zapatas
  })();
  return async () => {
    await durante(0.75, (k) => inclinar(k ** 2.6)); // vence despacio y cae a plomo
    tierra(CUMBRE.z, CUMBRE.y, 9);
    await durante(0.22, (k) => inclinar(1 - 0.035 * Math.sin(Math.PI * k))); // el rebote
    await espera(0.15);
    sombra(false);
    await velar(1, 0, 0.35);
    scene.remove(raiz);
  };
}
