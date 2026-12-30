// Las dos piezas de asedio del Káiser, cada una tras su parapeto de sacos: aparecen a la espalda de los suyos, disparan y reculan. Solo se cargan si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { piso, polvo, soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { durante } from './tiempo.ts';

const SITIOS = [[-5.1, -4.1], [-1.9, -5]] as const; // en el bando de la izquierda; el otro, al revés
const RECULA = 0.24; // metros que se hunde el tubo en la cureña

let piezas: { raiz: THREE.Object3D; tubo: THREE.Object3D; boca: THREE.Object3D; sitio: THREE.Vector3 }[] = [], telas: THREE.Material[] = [];

export async function prepararBateria({ scene: s }: GLTF) {
  telas = [];
  s.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.receiveShadow = true;
    o.frustumCulled = false;
    o.material.transparent = true;
    telas.push(o.material);
  });
  piezas = SITIOS.map(() => {
    const raiz = clone(s), tubo = raiz.getObjectByName('tubo')!;
    return { raiz, tubo, boca: raiz.getObjectByName('boca')!, sitio: tubo.position.clone() };
  });
  await renderer.compileAsync(s, camera, scene);
}

const velar = (de: number, a: number, dura: number) => durante(dura, (k) => { for (const t of telas) t.opacity = de + (a - de) * k; });

/** Coloca las piezas detrás del bando, apuntando a `blanco`. */
export function emplazarBateria(bando: number, blanco: THREE.Vector3) {
  const lado = bando ? -1 : 1;
  piezas.forEach(({ raiz, tubo, sitio }, i) => {
    raiz.position.set(SITIOS[i][0] * lado, 0, SITIOS[i][1]);
    raiz.rotation.y = Math.atan2(blanco.x - raiz.position.x, blanco.z - raiz.position.z);
    tubo.position.copy(sitio);
    raiz.traverse((o) => { o.castShadow = true; });
    scene.add(raiz);
    raiz.updateMatrixWorld(true);
    for (const x of [-1, 0, 1]) soltar(raiz.localToWorld(v3(x, 0.35, 0.9)), { color: piso.polvo, n: 12, fuerza: 1.1, sube: 0.7, vida: 1.1, tam: 0.6, hasta: 1.5, alfa: 0.45, freno: 2, humo: true, radio: 0.6 }); // la polvareda tapa cómo aparecen
  });
  void velar(0, 1, 0.45);
  return {
    boca: (i: number) => piezas[i % piezas.length].boca.getWorldPosition(v3()),
    /** El culatazo: el tubo se hunde de golpe en la cureña, vuelve despacio y la explanada suelta polvo. */
    recular(i: number) {
      const { raiz, tubo, sitio } = piezas[i % piezas.length];
      for (const x of [-1.1, 1.1]) polvo(raiz.localToWorld(v3(x, 0, 1.2)), 6, 2);
      return durante(0.58, (k) => { tubo.position.copy(sitio); tubo.translateY(-RECULA * (k < 0.12 ? k / 0.12 : (1 - (k - 0.12) / 0.88) ** 2)); });
    },
    /** Lo que sigue saliendo de la boca después del tiro. */
    humear(i: number) { soltar(this.boca(i), { color: '#b8b0a8', n: 10, fuerza: 0.4, sube: 0.7, vida: 1.6, tam: 0.18, hasta: 0.8, alfa: 0.3, humo: true }); },
    async retirar() { for (const { raiz } of piezas) raiz.traverse((o) => { o.castShadow = false; }); await velar(1, 0, 0.5); for (const { raiz } of piezas) scene.remove(raiz); },
  };
}
