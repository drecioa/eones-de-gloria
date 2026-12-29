// Las serpientes de Medusa: las de su cabellera se mecen un poco y sin parar, y la víbora que lanza repta por el camino que se le dé.
import * as THREE from 'three';

const LARGO = 1.7; // de la víbora, en metros: el LV de armadura_medusa.py

const m = new THREE.Matrix4(), q = new THREE.Quaternion(), nada = new THREE.Vector3().setScalar(0.001);
const giro = new THREE.Euler();

export class Serpientes {
  private cabellera: { hueso: THREE.Object3D; reposo: THREE.Quaternion }[];
  /** De la cola a la cabeza, con el giro que llevaba cada hueso en el molde. */
  private vibora: { hueso: THREE.Object3D; reposo: THREE.Quaternion }[];
  private t = Math.random() * 20;

  /** Devuelve null si el modelo no lleva serpientes. */
  static de(raiz: THREE.Object3D) {
    let malla: THREE.SkinnedMesh | undefined;
    raiz.traverse((o) => { if (o instanceof THREE.SkinnedMesh && o.skeleton.getBoneByName('vibora_1')) malla ??= o; });
    return malla ? new Serpientes(malla.skeleton) : null;
  }
  private constructor({ bones, boneInverses }: THREE.Skeleton) {
    const molde = (hueso: THREE.Object3D) => boneInverses[bones.indexOf(hueso as THREE.Bone)]; // y no el giro que lleve ahora: el modelo puede venir ya mecido de otra batalla
    this.cabellera = bones.filter((b) => /^sierpe/.test(b.name)).map((hueso) => ({ hueso, reposo: new THREE.Quaternion().setFromRotationMatrix(m.copy(molde(hueso)).invert().premultiply(molde(hueso.parent!))) }));
    this.vibora = bones.map((hueso, i) => ({ hueso, reposo: new THREE.Quaternion().setFromRotationMatrix(m.copy(boneInverses[i]).invert()) }))
      .filter(({ hueso }) => /^vibora/.test(hueso.name)).sort((a, b) => +a.hueso.name.slice(7) - +b.hueso.name.slice(7));
    this.guardar();
  }

  /** Vaivén de unos pocos grados, cada una a su aire. */
  actualizar(dt: number) {
    this.t += dt;
    for (const [i, { hueso, reposo }] of this.cabellera.entries()) {
      const f = i * 2.4, k = /_2$/.test(hueso.name) ? 0.075 : 0.04;
      hueso.quaternion.copy(reposo).multiply(q.setFromEuler(giro.set(k * Math.sin(this.t * 0.9 + f), k * 0.6 * Math.sin(this.t * 0.6 + f * 1.7), k * Math.sin(this.t * 1.15 + f * 0.7))));
    }
  }

  /** Lleva la cabeza de la víbora a `cabeza` metros del comienzo de `camino`; el cuerpo la sigue y lo que aún no ha salido no se ve. */
  reptar(camino: THREE.Curve<THREE.Vector3>, cabeza: number, grosor = 1) {
    const total = camino.getLength(), n = this.vibora.length - 1, ancho = new THREE.Vector3(), alto = new THREE.Vector3();
    for (const [i, { hueso, reposo }] of this.vibora.entries()) {
      const s = cabeza - LARGO * (1 - i / n), u = Math.min(1, Math.max(0, s / total)), largo = camino.getTangentAt(u);
      ancho.crossVectors(THREE.Object3D.DEFAULT_UP, largo).normalize();
      alto.crossVectors(largo, ancho);
      // En el molde la cabeza mira a -x y el lomo a +y.
      q.setFromRotationMatrix(m.makeBasis(largo.negate(), alto, ancho)).multiply(reposo);
      const g = s < 0 ? 0.001 : grosor;
      m.compose(camino.getPointAt(u), q, ancho.set(g, i < n && s >= 0 ? 1 : g, g)); // el cuerpo engorda sin alargarse; la cabeza crece entera
      hueso.parent!.updateWorldMatrix(true, false);
      m.premultiply(hueso.parent!.matrixWorld.clone().invert()).decompose(hueso.position, hueso.quaternion, hueso.scale);
    }
  }
  /** La esconde hasta la próxima. */
  guardar() { for (const { hueso } of this.vibora) hueso.scale.copy(nada); }
}
