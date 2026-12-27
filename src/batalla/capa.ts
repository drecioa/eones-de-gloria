// Capas con física: una red de puntos que cuelga de los hombros, cae por su peso, se retrasa al moverse el cuerpo y no lo atraviesa.
import * as THREE from 'three';

const COLUMNAS = 3, FILAS = 6; // la primera fila va cosida a los hombros
const PASO = 1 / 60;
const GRAVEDAD = 9.8, AIRE = 0.96; // lo que conserva de su velocidad en cada paso
const ARRASTRE = 0.8; // parte del movimiento del cuerpo que la tela sigue sin retrasarse: con menos, al correr, girarse o saltar vuela hasta la cabeza
/** Tramos del cuerpo que la tela no atraviesa: de un hueso a otro, con su radio en metros. */
const CUERPO: [string, string, number][] = [
  ['thigh_l', 'calf_l', 0.1], ['thigh_r', 'calf_r', 0.1], ['calf_l', 'foot_l', 0.075], ['calf_r', 'foot_r', 0.075], ['upperarm_l', 'lowerarm_l', 0.06], ['upperarm_r', 'lowerarm_r', 0.06],
];

const a = new THREE.Vector3(), b = new THREE.Vector3(), d = new THREE.Vector3();
const base = new THREE.Matrix4(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), qPadre = new THREE.Quaternion();
/** Base ortogonal con un eje a lo largo de la tela y otro a lo ancho. */
function marco(largo: THREE.Vector3, ancho: THREE.Vector3, salida: THREE.Matrix4) {
  const y = largo.clone().normalize(), x = ancho.clone().addScaledVector(y, -ancho.dot(y)).normalize();
  return salida.makeBasis(x, y, new THREE.Vector3().crossVectors(x, y));
}

interface Punto { p: THREE.Vector3; antes: THREE.Vector3; /** Sitio en reposo respecto al pecho y a la cadera. */ enPecho: THREE.Vector3; enCadera: THREE.Vector3 }

export class Capa {
  private pecho: THREE.Object3D;
  private cadera: THREE.Object3D;
  private tramos: [THREE.Object3D, THREE.Object3D, number][];
  private red: Punto[][] = [];
  private huesos: { hueso: THREE.Object3D; giro: THREE.Quaternion }[][] = [];
  private largos: number[][] = [];
  private anchos: number[] = [];
  private resto = 0;
  private antes = new THREE.Matrix4(); // cómo estaba el pecho en el cuadro anterior
  private t = Math.random() * 10;
  private quieta = true;
  /** Hacia dónde queda la espalda, en los ejes del hueso y en el mundo. En reposo el personaje mira hacia +z. */
  private espaldas: { hueso: THREE.Object3D; eje: THREE.Vector3; dir: THREE.Vector3 }[];

  /** Devuelve null si el modelo no lleva capa. */
  static de(raiz: THREE.Object3D) {
    let malla: THREE.SkinnedMesh | undefined;
    raiz.traverse((o) => { if (o instanceof THREE.SkinnedMesh) malla ??= o; });
    return malla?.skeleton.getBoneByName('capa1_1') ? new Capa(malla.skeleton) : null;
  }
  private constructor(esqueleto: THREE.Skeleton) {
    const hueso = (nombre: string) => esqueleto.getBoneByName(nombre)!;
    const reposo = (nombre: string) => esqueleto.boneInverses[esqueleto.bones.indexOf(hueso(nombre) as THREE.Bone)].clone().invert();
    this.pecho = hueso('spine_03');
    this.cadera = hueso('pelvis');
    this.tramos = CUERPO.map(([x, y, r]) => [hueso(x), hueso(y), r]);
    const alPecho = reposo('spine_03').invert(), aCadera = reposo('pelvis').invert();
    this.espaldas = ['spine_03', 'pelvis'].map((x) => ({ hueso: hueso(x), eje: new THREE.Vector3(0, 0, -1).transformDirection(reposo(x).invert()), dir: new THREE.Vector3() }));
    const sitio = (c: number, f: number): THREE.Vector3 => {
      if (f < FILAS - 1) return new THREE.Vector3().setFromMatrixPosition(reposo(`capa${c + 1}_${f + 1}`));
      // El último punto no tiene hueso: es la punta del anterior, y sigue la línea de los dos de arriba.
      return sitio(c, f - 1).multiplyScalar(2).sub(sitio(c, f - 2));
    };
    const mundo = Array.from({ length: COLUMNAS }, (_, c) => Array.from({ length: FILAS }, (_, f) => sitio(c, f)));
    this.red = mundo.map((col) => col.map((p) => ({ p: new THREE.Vector3(), antes: new THREE.Vector3(), enPecho: p.clone().applyMatrix4(alPecho), enCadera: p.clone().applyMatrix4(aCadera) })));
    this.largos = mundo.map((col) => col.slice(1).map((p, f) => p.distanceTo(col[f])));
    this.anchos = mundo[0].map((p, f) => p.distanceTo(mundo[1][f]));
    this.huesos = mundo.map((col, c) => col.slice(1).map((p, f) => {
      marco(p.clone().sub(col[f]), mundo[2][f].clone().sub(mundo[0][f]), base);
      const giro = new THREE.Quaternion().setFromRotationMatrix(base).invert().multiply(new THREE.Quaternion().setFromRotationMatrix(reposo(`capa${c + 1}_${f + 1}`)));
      return { hueso: hueso(`capa${c + 1}_${f + 1}`), giro };
    }));
  }

  /** Llamar después de mover el esqueleto. */
  actualizar(dt: number) {
    this.pecho.updateWorldMatrix(true, false);
    for (const [x, y] of this.tramos) { x.updateWorldMatrix(true, false); y.updateWorldMatrix(true, false); }
    for (const { hueso, eje, dir } of this.espaldas) dir.copy(eje).applyQuaternion(hueso.getWorldQuaternion(q));
    if (this.quieta) {
      for (const { p, antes, enPecho } of this.red.flat()) antes.copy(p.copy(enPecho).applyMatrix4(this.pecho.matrixWorld));
      this.quieta = false;
    } else {
      m.copy(this.antes).invert().premultiply(this.pecho.matrixWorld);
      for (const { p, antes } of this.red.flat()) { p.lerp(d.copy(p).applyMatrix4(m), ARRASTRE); antes.lerp(d.copy(antes).applyMatrix4(m), ARRASTRE); }
    }
    this.antes.copy(this.pecho.matrixWorld);
    // Pasos fijos, para que caiga igual a 30 que a 60 cuadros por segundo. Tras un parón largo no intenta recuperar el tiempo.
    this.resto = Math.min(this.resto + dt, 0.1);
    for (; this.resto >= PASO; this.resto -= PASO) this.paso();
    this.colocar();
  }

  private paso() {
    this.t += PASO;
    for (const [c, col] of this.red.entries()) {
      for (const [f, { p, antes, enPecho }] of col.entries()) {
        if (f === 0) { antes.copy(p); p.copy(enPecho).applyMatrix4(this.pecho.matrixWorld); continue; }
        d.copy(p).sub(antes).multiplyScalar(AIRE);
        antes.copy(p);
        p.add(d);
        p.y -= GRAVEDAD * PASO * PASO;
        // Una brisa suave y desigual, para que nunca esté muerta del todo.
        const brisa = 0.35 * f * PASO * PASO;
        p.x += brisa * Math.sin(this.t * 1.7 + c * 0.9 + f * 0.6);
        p.z += brisa * Math.sin(this.t * 1.3 + c * 1.3 - f * 0.5);
      }
    }
    for (let i = 0; i < 5; i++) {
      for (let c = 0; c < COLUMNAS; c++) for (let f = 1; f < FILAS; f++) this.atar(this.red[c][f - 1], this.red[c][f], this.largos[c][f - 1], this.largos[c][f - 1], f === 1 ? 0 : 0.5);
      // A lo ancho cede: se frunce al colgar y se abre un poco al volar.
      for (let f = 1; f < FILAS; f++) for (let c = 1; c < COLUMNAS; c++) this.atar(this.red[c - 1][f], this.red[c][f], this.anchos[f] * 0.8, this.anchos[f] * 1.08, 0.5);
      // Se dobla, pero no se pliega sobre sí misma: dos filas más abajo siempre queda lejos.
      for (let c = 0; c < COLUMNAS; c++) for (let f = 2; f < FILAS; f++) { const l = this.largos[c][f - 2] + this.largos[c][f - 1]; this.atar(this.red[c][f - 2], this.red[c][f], l * 0.82, l, f === 2 ? 0 : 0.5); }
      this.apartar();
    }
  }
  /** Mantiene dos puntos entre dos distancias. `parte` es cuánto cede el primero. */
  private atar({ p }: Punto, { p: r }: Punto, min: number, max: number, parte: number) {
    d.copy(r).sub(p);
    const l = d.length(), meta = Math.min(max, Math.max(min, l));
    d.multiplyScalar((l - meta) / (l || 1));
    p.addScaledVector(d, parte);
    r.addScaledVector(d, parte - 1);
  }
  private apartar() {
    // Los lados no se cruzan: si no, al girar deprisa la tela se retorcería como una cuerda.
    const ancho = a.copy(this.red[2][0].p).sub(this.red[0][0].p).normalize();
    for (let f = 1; f < FILAS; f++) {
      const falta = this.anchos[f] * 1.4 - d.copy(this.red[2][f].p).sub(this.red[0][f].p).dot(ancho);
      if (falta > 0) { this.red[2][f].p.addScaledVector(ancho, falta / 2); this.red[0][f].p.addScaledVector(ancho, -falta / 2); }
    }
    // La espalda y la cadera son paredes: cada punto se queda por detrás de donde cuelga en reposo.
    for (const col of this.red) {
      for (const [f, { p, enPecho, enCadera }] of col.entries()) {
        if (!f) continue;
        const alto = f / (FILAS - 1);
        for (const { hueso, dir } of this.espaldas) {
          const pecho = hueso === this.pecho;
          if (pecho ? alto > 0.5 : alto < 0.3) continue;
          const dentro = a.copy(pecho ? enPecho : enCadera).applyMatrix4(hueso.matrixWorld).sub(p).dot(dir) + 0.012; // el margen salva el cinturón, que se mueve entre los dos huesos
          if (dentro > 0) p.addScaledVector(dir, dentro);
        }
        for (const [x, y, r] of this.tramos) {
          a.setFromMatrixPosition(x.matrixWorld);
          b.setFromMatrixPosition(y.matrixWorld).sub(a);
          a.addScaledVector(b, Math.min(1, Math.max(0, d.copy(p).sub(a).dot(b) / b.lengthSq())));
          d.copy(p).sub(a);
          const l = d.length() || 1e-6;
          if (l < r) p.addScaledVector(d, (r - l) / l);
        }
        p.y = Math.max(p.y, 0.03);
      }
    }
  }
  private colocar() {
    for (const [c, col] of this.huesos.entries()) {
      col[0].hueso.parent!.getWorldQuaternion(qPadre);
      for (const [f, { hueso, giro }] of col.entries()) {
        marco(d.copy(this.red[c][f + 1].p).sub(this.red[c][f].p), a.copy(this.red[2][f].p).add(this.red[2][f + 1].p).sub(this.red[0][f].p).sub(this.red[0][f + 1].p), m);
        q.setFromRotationMatrix(m).multiply(giro);
        hueso.quaternion.copy(qPadre.invert().multiply(q));
        qPadre.copy(q);
      }
    }
  }
}
