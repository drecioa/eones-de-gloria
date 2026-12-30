// El Sherman de Patton: rueda, gira la torreta, dispara y levanta polvo. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { piso, soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';

const ESLABON = 0.1432; // metros que avanza en cada vuelta de la animación «orugas»: el paso que escribe orugas.py
const RUEDAS = [[/^rueda|^loco/, 0.273], [/^pinon/, 0.31]] as const; // radio de cada una

let raiz: THREE.Object3D, orugas: THREE.AnimationMixer, clip: THREE.AnimationClip, rodada = 0;
let giran: { hueso: THREE.Object3D; radio: number }[] = [];
const hueso: Record<string, THREE.Object3D> = {}, reposo: Record<string, { sitio: THREE.Vector3; giro: THREE.Quaternion }> = {};

export async function prepararTanque({ scene: s, animations }: GLTF) {
  raiz = s;
  orugas = new THREE.AnimationMixer(s);
  orugas.clipAction(clip = animations[0]).play();
  giran = [];
  s.traverse((o) => {
    const r = RUEDAS.find(([nombre]) => nombre.test(o.name));
    if (r) giran.push({ hueso: o, radio: r[1] });
    if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; }
  });
  for (const n of ['casco', 'torreta', 'canon', 'tubo', 'boca', 'puesto']) {
    hueso[n] = s.getObjectByName(n)!;
    reposo[n] = { sitio: hueso[n].position.clone(), giro: hueso[n].quaternion.clone() };
  }
  await renderer.compileAsync(s, camera, scene);
}

/** Pone el tanque en `p` mirando a `rumbo`. `torre` es cuánto gira la torreta, `baja` cuánto se inclina el cañón, `cabeceo` cuánto se hunde de popa y `atras` cuánto recula el tubo. Devuelve dónde pisa quien va en la escotilla. */
export function llevarTanque(p: THREE.Vector3, rumbo: number, torre: number, baja: number, cabeceo: number, atras: number) {
  const adelante = v3(Math.sin(rumbo), 0, Math.cos(rumbo)), avance = raiz.parent ? p.clone().sub(raiz.position).dot(adelante) : 0;
  scene.add(raiz);
  raiz.position.copy(p);
  raiz.rotation.y = rumbo;
  orugas.setTime(THREE.MathUtils.euclideanModulo(orugas.time + (avance / ESLABON) * clip.duration, clip.duration));
  for (const { hueso: o, radio } of giran) o.rotateY(avance / radio); // sus huesos apuntan a lo largo del eje
  hueso.casco.quaternion.copy(reposo.casco.giro);
  hueso.casco.rotateY(-cabeceo);
  hueso.torreta.quaternion.copy(reposo.torreta.giro);
  hueso.torreta.rotateY(torre);
  hueso.canon.quaternion.copy(reposo.canon.giro);
  hueso.canon.rotateX(-baja);
  hueso.tubo.position.copy(reposo.tubo.sitio);
  hueso.tubo.translateY(-atras);
  raiz.updateMatrixWorld(true);
  const atrasado = adelante.clone().multiplyScalar(-Math.sign(avance)).setY(0.4);
  for (rodada += Math.abs(avance); rodada > 0.3; rodada -= 0.3) for (const x of [-1, 1]) {
    const q = raiz.localToWorld(v3(x, 0.08, -Math.sign(avance) * 2.1));
    soltar(q, { color: piso.polvo, n: 5, fuerza: 1.3, vida: 1.2, tam: 0.35, hasta: 1.4, sube: 0.4, alfa: 0.3, freno: 2.6, humo: true, radio: 0.3, hacia: atrasado });
  }
  return hueso.puesto.getWorldPosition(v3());
}
export const bocaTanque = () => hueso.boca.getWorldPosition(v3());
export const retirarTanque = () => scene.remove(raiz);
