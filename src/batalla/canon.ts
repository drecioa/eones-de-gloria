// El cañón de Agustina en tierra, con la mecha y la bala: aparece ante ella, dispara y recula. Solo se carga si ella pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { piso, polvo, soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import type { Luchador } from './luchador.ts';
import { cadaCuadro, durante, mundo } from './tiempo.ts';

const SITIO = [0.13, 1.23] as const; // el eje, delante y algo a su izquierda, en metros de ella: el oído le queda donde su gesto baja la mecha
const PUNO = 0.655; // del puño a punta_r, como en animar.py
const RADIO = 0.35, RECULA = 0.24; // de la rueda, y metros que recula

let raiz: THREE.Object3D, telas: THREE.Material[] = [];
const hueso: Record<string, THREE.Object3D> = {}, reposo: Record<string, { sitio: THREE.Vector3; giro: THREE.Quaternion }> = {};

export async function prepararCanon({ scene: s }: GLTF) {
  raiz = s;
  telas = [];
  s.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.receiveShadow = true;
    o.frustumCulled = false; // la bala y la mecha se van lejos del cañón
    o.material.alphaHash = true;
    telas.push(o.material);
  });
  for (const n of ['tubo', 'boca', 'oido', 'rueda_l', 'rueda_r', 'bola', 'mecha']) {
    hueso[n] = s.getObjectByName(n)!;
    reposo[n] = { sitio: hueso[n].position.clone(), giro: hueso[n].quaternion.clone() };
  }
  await renderer.compileAsync(s, camera, scene);
}

const m = new THREE.Matrix4();
/** Lleva un hueso a una postura del mundo. */
function llevar(o: THREE.Object3D, mundial: THREE.Matrix4) {
  m.copy(o.parent!.matrixWorld).invert().multiply(mundial).decompose(o.position, o.quaternion, o.scale);
}

/** Pone el cañón delante de `l`, que ya mira al rival, y la mecha encendida en su mano. */
export function emplazar(l: Luchador) {
  const sitio = l.raiz.localToWorld(v3(SITIO[0], 0, SITIO[1])).setY(0), atras = v3(0, 0, -1).applyQuaternion(l.raiz.quaternion);
  const punta = l.raiz.getObjectByName('punta_r')!, asa = new THREE.Matrix4().makeTranslation(0, -PUNO, 0);
  const en = (n: string) => hueso[n].getWorldPosition(v3());
  const saca = mundo.t + 0.42; // cuando la mano deja el sable y coge la mecha
  let mecha = true, brasa = 0;
  for (const [n, r] of Object.entries(reposo)) { hueso[n].position.copy(r.sitio); hueso[n].quaternion.copy(r.giro); hueso[n].scale.setScalar(1); }
  hueso.bola.scale.setScalar(0.001);
  raiz.position.copy(sitio);
  raiz.quaternion.copy(l.raiz.quaternion);
  raiz.scale.copy(l.raiz.scale);
  raiz.traverse((o) => { o.castShadow = true; });
  scene.add(raiz);
  raiz.updateMatrixWorld(true);
  const velar = (de: number, a: number, dura: number) => durante(dura, (k) => { for (const t of telas) t.opacity = de + (a - de) * k; });
  void velar(0, 1, 0.35);
  for (const n of ['rueda_l', 'rueda_r']) polvo(en(n).setY(0), 8, 1.4);
  hueso.mecha.scale.setScalar(0.001);
  void cadaCuadro((dt) => { // va en la mano, y la punta arde
    if (!mecha) return true;
    if (mundo.t < saca) return false;
    punta.updateWorldMatrix(true, false);
    llevar(hueso.mecha, punta.matrixWorld.clone().multiply(asa));
    hueso.mecha.updateMatrixWorld(true);
    for (brasa += dt * 28; brasa >= 1; brasa--) soltar(hueso.mecha.localToWorld(v3(0, 0.235, 0)), { color: brasa % 2 > 1 ? '#ffb04a' : '#ff7a2a', n: 1, fuerza: 0.35, sube: 0.5, vida: 0.35, tam: 0.05, radio: 0.01 });
    return false;
  });
  return {
    oido: () => en('oido'),
    boca: () => en('boca'),
    /** El culatazo: el tubo cabecea y todo recula sobre sus ruedas, levantando polvo. */
    recular() {
      const giro = RECULA / (RADIO * raiz.scale.x);
      return durante(0.75, (k) => {
        const e = 1 - (1 - k) ** 3, salto = Math.sin(Math.PI * Math.min(1, k * 2.2)) * 0.03;
        raiz.position.copy(sitio).addScaledVector(atras, RECULA * e).setY(salto);
        for (const n of ['rueda_l', 'rueda_r']) hueso[n].quaternion.copy(reposo[n].giro).multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), -giro * e));
        hueso.tubo.quaternion.copy(reposo.tubo.giro).multiply(new THREE.Quaternion().setFromAxisAngle(v3(1, 0, 0), -0.07 * Math.exp(-k * 6) * Math.sin(k * 26)));
        raiz.updateMatrixWorld(true);
        if (Math.random() < 0.5 * (1 - k)) for (const n of ['rueda_l', 'rueda_r']) soltar(en(n).setY(0.06), { color: piso.polvo, n: 2, fuerza: 0.8, vida: 1, tam: 0.2, hasta: 0.9, sube: 0.3, alfa: 0.3, humo: true, radio: 0.12 });
      });
    },
    /** La bala, de la boca a `b`, con un arco apenas visible y un rastro de humo. */
    async bala(b: THREE.Vector3) {
      const a = en('boca'), dura = a.distanceTo(b) / 26, giro = new THREE.Quaternion(), talla = raiz.scale.clone(), p = v3();
      await durante(dura, (k) => {
        p.lerpVectors(a, b, k).y += 0.35 * Math.sin(Math.PI * k);
        raiz.updateMatrixWorld(true);
        llevar(hueso.bola, new THREE.Matrix4().compose(p, giro.setFromAxisAngle(v3(1, 0, 0), mundo.t * 14), talla));
        soltar(p, { color: '#b9b2ac', n: 2, fuerza: 0.2, vida: 0.6, tam: 0.12, hasta: 0.4, alfa: 0.35, humo: true, radio: 0.03 });
      });
      hueso.bola.scale.setScalar(0.001);
    },
    apagarMecha() { mecha = false; hueso.mecha.scale.setScalar(0.001); },
    async retirar() { raiz.traverse((o) => { o.castShadow = false; }); await velar(1, 0, 0.45); scene.remove(raiz); },
  };
}
