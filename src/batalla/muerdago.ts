// El ramo de muérdago de la Druida: lo saca de bajo el manto, lo sacude y sus hojas y bayas van a caer sobre los suyos. Solo se carga si ella pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import type { Luchador } from './luchador.ts';
import { cadaCuadro, durante, mundo } from './tiempo.ts';

const TALLA = 1.25; // algo mayor que en la vista, para que se lea desde la cámara
const HOJAS = 16, BAYAS = 9, POSAN = 0.7; // por aliado, y segundos que se quedan en el suelo
export const LLUVIA = 1.15; // lo que tardan en llegar a su cabeza
let ramo: THREE.Object3D;
const paleta = new THREE.PlaneGeometry(0.045, 0.12, 2, 6), sitio = paleta.attributes.position;
for (let i = 0; i < sitio.count; i++) { // estrecha en el pie, redonda en la punta y algo vencida
  const v = sitio.getY(i) / 0.12 + 0.5, x = sitio.getX(i);
  sitio.setXYZ(i, x * (0.12 + 0.88 * Math.sin(Math.PI * Math.min(1, 0.06 + 0.84 * v ** 1.3))), sitio.getY(i), 0.02 * Math.sin(Math.PI * v) + 5 * x * x);
}
paleta.computeVertexNormals();
const verde = new THREE.MeshStandardMaterial({ color: '#54801f', roughness: 0.45, side: THREE.DoubleSide }), perla = new THREE.MeshStandardMaterial({ color: '#efe9d6', roughness: 0.25 }), grano = new THREE.SphereGeometry(0.017, 10, 8);

export async function prepararMuerdago({ scene: s }: GLTF) {
  ramo = s;
  s.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
  await renderer.compileAsync(s, camera, scene);
}

/** Pone el ramo en la mano izquierda de `l`, apretado bajo el manto, y se abre al salir. Lo devuelto lo vuelve a recoger y lo quita. */
export async function cogerRamo(l: Luchador) {
  const abrir = (k: number) => { ramo.scale.setScalar(TALLA * (0.3 + 0.7 * k)); };
  abrir(0);
  l.raiz.getObjectByName('punta_l')!.add(ramo);
  await durante(0.3, abrir);
  return () => durante(0.25, (k) => abrir(1 - k)).then(() => { ramo.removeFromParent(); });
}

/** Suelta hojas y bayas del ramo: vuelan hasta la cabeza de `x`, bajan a su alrededor y se posan en el suelo. */
export function deshojar(x: Luchador) {
  const t = mundo.t, piezas = [new THREE.InstancedMesh(paleta, verde, HOJAS), new THREE.InstancedMesh(grano, perla, BAYAS)], hueco = new THREE.Object3D(), pie = x.raiz.position.clone().setY(0), sale = ramo.getWorldPosition(v3()).add(v3(0, 0.2, 0)), alto = x.pecho(1).y + 0.75;
  const suertes = piezas.map((p) => Array.from({ length: p.count }, () => ({ de: sale.clone().add(v3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).multiplyScalar(0.22)), a: Math.random() * 6.28, r: 0.3 + Math.random() * 0.35, tarda: Math.random() * 0.45, da: 2 + Math.random() * 3 })));
  for (const p of piezas) { p.frustumCulled = false; p.castShadow = true; scene.add(p); }
  void cadaCuadro(() => {
    let quedan = false;
    piezas.forEach((p, baya) => {
      suertes[baya].forEach((h, i) => {
        const s = mundo.t - t - h.tarda, cae = baya ? 0.75 : 1.5, va = THREE.MathUtils.clamp(s / LLUVIA, 0, 1), baja = THREE.MathUtils.clamp((s - LLUVIA) / cae, 0, 1), fin = s - LLUVIA - cae, giro = h.a + 1.6 * va + (baya ? 0 : 2.4 * baja);
        const k = va * va * (3 - 2 * va), r = h.r * (1 + 0.3 * baja);
        hueco.position.set(pie.x + r * Math.sin(giro), alto, pie.z + r * Math.cos(giro));
        hueco.position.lerpVectors(h.de, hueco.position.clone(), k).y += 0.5 * Math.sin(Math.PI * k);
        hueco.position.y += (0.03 - alto) * (baya ? baja * baja : baja) + (baya ? 0 : 0.06 * Math.sin(baja * 9 + h.a) * (1 - baja)); // la baya cae a plomo y la hoja, planeando
        const quieta = Math.min(1, baja * 1.02), vaiven = 1 - quieta ** 6; // al posarse se tumba
        hueco.rotation.set(-Math.PI / 2 + vaiven * (0.9 * Math.sin(h.da * s + h.a) + 0.5), 0, h.a + vaiven * h.da * s, 'YXZ');
        hueco.scale.setScalar(s < 0 ? 0 : Math.min(1, s / 0.08) * THREE.MathUtils.clamp((POSAN + 0.3 - fin) / 0.3, 0, 1));
        quedan ||= fin < POSAN + 0.3;
        hueco.updateMatrix();
        p.setMatrixAt(i, hueco.matrix);
      });
      p.instanceMatrix.needsUpdate = true;
    });
    if (!quedan) for (const p of piezas) { p.removeFromParent(); p.dispose(); }
    return !quedan;
  });
}
