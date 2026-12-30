// La bandera de Iwo Jima: un tubo de acero con un paño que se despliega según se alza. La mueve el hueso «mastil» del marine que la coge.
import * as THREE from 'three';
import { piso, v3 } from './efectos.ts';
import { scene } from './escenario.ts';
import { cadaCuadro, durante, mundo } from './tiempo.ts';

const LARGO = 4, ANCHO = 1.75, ALTO = 0.95; // el asta y el paño, en metros
const acero = new THREE.MeshStandardMaterial({ color: '#4d5055', metalness: 0.8, roughness: 0.5, alphaHash: true });
const tela = new THREE.MeshStandardMaterial({ roughness: 0.92, side: THREE.DoubleSide, alphaHash: true });
const asta = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.027, LARGO, 12).translate(0, LARGO / 2, 0), acero);
const pomo = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 8).translate(0, LARGO, 0), acero);
const pano = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 28, 12), tela); // sus uv ya dicen a qué parte del paño toca cada punto
for (const o of [asta, pomo, pano]) o.castShadow = o.receiveShadow = true;
pano.frustumCulled = false;
asta.add(pomo);
const opacidad = (k: number) => { acero.opacity = tela.opacity = k; };

export async function prepararBandera() {
  if (tela.map) return;
  tela.map = await new THREE.TextureLoader().loadAsync('modelos/bandera.webp');
  tela.map.colorSpace = THREE.SRGBColorSpace;
  tela.map.anisotropy = 4;
  tela.needsUpdate = true;
}

const ARRIBA = v3(0, 1, 0), pie = v3(), eje = v3(), viento = v3(), lado = v3(), p = v3();
function ondear(mastil: THREE.Object3D) {
  mastil.getWorldPosition(pie);
  eje.set(0, 1, 0).transformDirection(mastil.matrixWorld);
  asta.position.copy(pie);
  asta.quaternion.setFromUnitVectors(ARRIBA, eje);
  viento.copy(eje).setY(0).normalize(); // sopla hacia donde se inclina el asta
  lado.crossVectors(ARRIBA, viento);
  const abre = THREE.MathUtils.smoothstep(eje.y, 0.45, 0.84), { position, uv } = pano.geometry.attributes, t = mundo.t * 6;
  for (let i = 0; i < position.count; i++) {
    const u = uv.getX(i), v = 1 - uv.getY(i); // u: del asta a la punta; v: de arriba abajo
    p.copy(pie).addScaledVector(eje, LARGO - 0.08 - v * ALTO)
      .addScaledVector(viento, u * ANCHO * (0.12 + 0.84 * abre))
      .addScaledVector(lado, u ** 0.7 * (0.05 + 0.08 * abre) * Math.sin(t - u * (13 - 4 * abre) + v * 1.6));
    p.y += -(1 - abre) * u * 0.75 - 0.2 * u * u + 0.045 * abre * u * Math.sin(t * 0.8 - u * 6 + 1);
    p.y = Math.max(p.y, piso.y + 0.03 + 0.03 * u * v);
    position.setXYZ(i, p.x, p.y, p.z);
  }
  position.needsUpdate = true;
  pano.geometry.computeVertexNormals();
}

/** La deja en el suelo, a los pies del marine, y sigue a su hueso hasta `retirarBandera`. */
export async function sacarBandera(mastil: THREE.Object3D, dura: number) {
  opacidad(0);
  scene.add(asta, pano);
  void cadaCuadro(() => { ondear(mastil); return !asta.parent; });
  await durante(dura, opacidad);
}
export async function retirarBandera(dura: number) {
  await durante(dura, (k) => opacidad(1 - k));
  scene.remove(asta, pano);
}
