// Las serpientes: las de la cabellera de Medusa, que se mecen un poco y sin parar, y las dos sueltas, el áspid de Cleopatra y la víbora de Medusa, que se doblan por el camino que se les dé.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { camera, renderer, scene } from './escenario.ts';

const m = new THREE.Matrix4(), q = new THREE.Quaternion();
const giro = new THREE.Euler();

export class Serpientes {
  private cabellera: { hueso: THREE.Object3D; reposo: THREE.Quaternion }[];
  private t = Math.random() * 20;

  /** Devuelve null si el modelo no lleva serpientes. */
  static de(raiz: THREE.Object3D) {
    let malla: THREE.SkinnedMesh | undefined;
    raiz.traverse((o) => { if (o instanceof THREE.SkinnedMesh && o.skeleton.getBoneByName('sierpe1_1')) malla ??= o; });
    return malla ? new Serpientes(malla.skeleton) : null;
  }
  private constructor({ bones, boneInverses }: THREE.Skeleton) {
    const molde = (hueso: THREE.Object3D) => boneInverses[bones.indexOf(hueso as THREE.Bone)]; // y no el giro que lleve ahora: el modelo puede venir ya mecido de otra batalla
    this.cabellera = bones.filter((b) => /^sierpe/.test(b.name)).map((hueso) => ({ hueso, reposo: new THREE.Quaternion().setFromRotationMatrix(m.copy(molde(hueso)).invert().premultiply(molde(hueso.parent!))) }));
  }

  /** Vaivén de unos pocos grados, cada una a su aire. */
  actualizar(dt: number) {
    this.t += dt;
    for (const [i, { hueso, reposo }] of this.cabellera.entries()) {
      const f = i * 2.4, k = /_2$/.test(hueso.name) ? 0.075 : 0.04;
      hueso.quaternion.copy(reposo).multiply(q.setFromEuler(giro.set(k * Math.sin(this.t * 0.9 + f), k * 0.6 * Math.sin(this.t * 0.6 + f * 1.7), k * Math.sin(this.t * 1.15 + f * 0.7))));
    }
  }
}

/** Una serpiente suelta de scripts/modelos/serpientes.py. En reposo está recta, con la punta de la cola en el origen y la cabeza hacia +z. */
class Suelta {
  private cuerpo: { hueso: THREE.Object3D; reposo: THREE.Matrix4; z: number }[];
  private quijada: THREE.Object3D;
  private quijadaReposo: THREE.Quaternion;
  private eje: THREE.Vector3; // el que abre la boca, visto desde la quijada
  private colmillos: THREE.Object3D;
  private malla!: THREE.SkinnedMesh;
  private largo: number;
  private raiz: THREE.Object3D;

  constructor(raiz: THREE.Object3D) {
    this.raiz = raiz;
    raiz.updateMatrixWorld(true);
    raiz.traverse((o) => { if (o instanceof THREE.SkinnedMesh) this.malla = o; });
    this.malla.frustumCulled = false;
    this.malla.castShadow = this.malla.receiveShadow = true;
    (this.malla.material as THREE.Material).alphaHash = true; // para que se desvanezca
    this.largo = new THREE.Box3().setFromObject(raiz, true).max.z;
    this.cuerpo = this.malla.skeleton.bones.filter((b) => /^(cuerpo_|cabeza)/.test(b.name)).map((hueso) => {
      hueso.matrixAutoUpdate = false;
      const z = hueso.matrixWorld.elements[14];
      return { hueso, z, reposo: hueso.matrixWorld.clone().premultiply(new THREE.Matrix4().makeTranslation(0, 0, -z)) };
    }).sort((a, b) => b.z - a.z);
    this.quijada = raiz.getObjectByName('mandibula')!;
    this.colmillos = raiz.getObjectByName('colmillos')!;
    this.quijadaReposo = this.quijada.quaternion.clone();
    this.eje = new THREE.Vector3(1, 0, 0).applyQuaternion(this.quijada.getWorldQuaternion(q).invert());
  }

  /** Lleva el morro a `morro` metros del comienzo de `camino`; el cuerpo lo sigue y lo que aún no ha salido no se ve. `boca`, `capucha` y `opacidad` van de 0 a 1. */
  reptar(camino: THREE.Curve<THREE.Vector3>, morro: number, { talla = 1, boca = 0, capucha = 0, opacidad = 1 } = {}) {
    const total = camino.getLength(), en = (s: number) => camino.getPointAt(THREE.MathUtils.clamp(s / total, 0, 1));
    const delante = en(morro), alto = new THREE.Vector3(0, 1, 0), largo = new THREE.Vector3(), ancho = new THREE.Vector3();
    for (const [i, { hueso, reposo, z }] of this.cuerpo.entries()) { // de la cabeza a la cola: el lomo de la cabeza mira arriba y el resto la sigue sin retorcerse
      const s = morro - talla * (this.largo - z), p = en(s);
      largo.subVectors(delante, p);
      if (largo.lengthSq() > 1e-8) alto.addScaledVector(largo.normalize(), -alto.dot(largo)).normalize(); else largo.crossVectors(ancho, alto);
      delante.copy(p);
      ancho.crossVectors(alto, largo);
      hueso.matrix.makeBasis(ancho, alto, largo);
      if (!i) hueso.matrix.multiply(m.makeRotationX(-0.4 * boca)); // al abrir la boca echa atrás la cabeza
      hueso.matrix.scale(largo.clone().setScalar(s < 0 ? 0.001 : talla)).setPosition(p).multiply(reposo);
      hueso.matrixWorldNeedsUpdate = true;
    }
    this.quijada.quaternion.copy(this.quijadaReposo).multiply(q.setFromAxisAngle(this.eje, 1.25 * boca));
    this.colmillos.scale.setScalar(Math.max(0.01, boca)); // con la boca cerrada los lleva plegados
    if (this.malla.morphTargetInfluences) this.malla.morphTargetInfluences[0] = capucha;
    (this.malla.material as THREE.Material).opacity = opacidad;
    scene.add(this.raiz);
  }
  guardar() { scene.remove(this.raiz); }
}
/** Solo se cargan si pelea su dueña. */
export const sueltas = {} as Record<'aspid' | 'vibora', Suelta>;
export async function prepararSuelta(id: 'aspid' | 'vibora', { scene: s }: GLTF) {
  sueltas[id] = new Suelta(s);
  await renderer.compileAsync(s, camera, scene);
}

/** Las posturas del vuelo de la víbora, de la cola al morro: metros por detrás del morro y por encima de él. */
export const VUELO = {
  contraida: [[0.67, -0.26], [0.56, -0.2], [0.45, -0.28], [0.34, -0.36], [0.21, -0.33], [0.11, -0.23], [0.17, -0.11], [0.3, -0.06], [0.38, 0.01], [0.27, 0.08], [0.13, 0.04], [0, 0]],
  desplegada: [[1.2, -0.28], [1.06, -0.26], [0.94, -0.2], [0.83, -0.27], [0.75, -0.38], [0.64, -0.31], [0.6, -0.17], [0.52, -0.05], [0.41, 0.01], [0.28, -0.01], [0.14, -0], [0, 0]],
  ataque: [[1.38, -0.19], [1.25, -0.17], [1.12, -0.12], [0.99, -0.18], [0.88, -0.23], [0.76, -0.16], [0.67, -0.05], [0.54, -0], [0.4, -0.03], [0.27, -0.06], [0.14, -0.01], [0, 0]],
  cierre: [[1.5, -0.14], [1.37, -0.12], [1.24, -0.09], [1.1, -0.13], [0.97, -0.16], [0.83, -0.13], [0.69, -0.09], [0.56, -0.05], [0.42, -0.02], [0.28, -0.02], [0.14, -0.01], [0, 0]],
} satisfies Record<string, [number, number][]>;
