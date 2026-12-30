// El mapa de Normandía que Eisenhower estudia antes del desembarco: una hoja plegada en cuatro que se abre y se cierra con sus manos.
import * as THREE from 'three';
import { v3 } from './efectos.ts';
import { scene } from './escenario.ts';
import { cadaCuadro, mundo } from './tiempo.ts';

const ABRE = 0.24, CIERRA = 1.86; // segundos de su gesto, en animar.py
const ANCHO = 0.66, ALTO = 0.48, PLIEGUES = 4;

function dibujar() {
  const c = document.createElement('canvas'), g = c.getContext('2d')!;
  c.width = 512; c.height = 340;
  g.fillStyle = '#d9c79c'; g.fillRect(0, 0, 512, 340);
  // el Canal al norte, con la península de Cotentin a la izquierda
  g.beginPath(); g.moveTo(0, 0);
  for (const [x, y] of [[0, 120], [40, 96], [92, 84], [120, 60], [150, 78], [158, 120], [168, 168], [200, 182], [252, 176], [310, 186], [372, 178], [418, 190], [446, 164], [512, 128], [512, 0]]) g.lineTo(x, y);
  g.closePath(); g.fillStyle = '#8fb0b3'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#4d5a52'; g.stroke();
  g.strokeStyle = 'rgba(70,60,40,.28)'; g.lineWidth = 1;
  for (let i = 32; i < 512; i += 40) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 340); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); }
  g.strokeStyle = '#8a5a3a'; g.lineWidth = 3; // carreteras
  for (const r of [[[150, 200], [220, 230], [330, 240], [470, 220]], [[220, 230], [240, 340]], [[330, 240], [350, 340]], [[90, 130], [150, 200], [120, 340]]]) { g.beginPath(); r.forEach(([x, y]) => g.lineTo(x, y)); g.stroke(); }
  g.fillStyle = g.strokeStyle = '#a8281e'; g.lineWidth = 7; // las cinco playas
  for (const x of [176, 226, 282, 336, 392]) { g.beginPath(); g.moveTo(x + (290 - x) * 0.35, 40); g.lineTo(x, 146); g.stroke(); g.beginPath(); g.moveTo(x, 172); g.lineTo(x - 13, 142); g.lineTo(x + 13, 142); g.fill(); }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
const hoja = new THREE.Mesh(new THREE.PlaneGeometry(1, ALTO, PLIEGUES, 1).toNonIndexed(), new THREE.MeshStandardMaterial({ map: dibujar(), roughness: 0.92, side: THREE.DoubleSide }));
hoja.castShadow = true;
hoja.frustumCulled = false;
const plano = Float32Array.from(hoja.geometry.getAttribute('position').array), sitio = hoja.geometry.getAttribute('position');

/** Sale entre sus manos, las sigue mientras lo estudia y se guarda plegado. `hueso` da el sitio de cada uno. */
export async function abrirMapa(hueso: (n: string) => THREE.Vector3) {
  const t0 = mundo.t, x = v3(), y = v3(), z = v3();
  scene.add(hoja);
  await cadaCuadro(() => {
    const t = mundo.t - t0, d = hueso('middle_01_r'), i = hueso('middle_01_l'), ancho = THREE.MathUtils.clamp(d.distanceTo(i) + 0.06, 0.1, ANCHO);
    // cada pliegue conserva su largo: cuanto más se acercan las manos, más hondo es el zigzag
    const paso = ancho / PLIEGUES, hondo = Math.sqrt(Math.max(0.0004, (ANCHO / PLIEGUES) ** 2 - paso ** 2)) / 2;
    for (let k = 0; k < sitio.count; k++) {
      const u = plano[k * 3], n = Math.round((u + 0.5) * PLIEGUES);
      sitio.setXYZ(k, u * ancho, plano[k * 3 + 1], n % 2 ? hondo : -hondo);
    }
    sitio.needsUpdate = true;
    hoja.geometry.computeVertexNormals();
    x.subVectors(d, i).normalize();
    z.subVectors(hueso('head'), d.clone().add(i).multiplyScalar(0.5));
    z.setY(z.y * 0.45).normalize(); // la cara del mapa mira a la suya, casi de pie para que se vea lo que es
    y.crossVectors(z, x).normalize();
    hoja.matrix.makeBasis(x, y, z.crossVectors(x, y));
    hoja.quaternion.setFromRotationMatrix(hoja.matrix);
    hoja.position.addVectors(d, i).multiplyScalar(0.5).addScaledVector(y, ALTO * 0.28).addScaledVector(z, 0.03);
    hoja.visible = t > ABRE;
    hoja.scale.setScalar(THREE.MathUtils.clamp((t - ABRE) / 0.14, 0.01, 1) * THREE.MathUtils.clamp((CIERRA - t) / 0.12, 0.01, 1));
    return t > CIERRA;
  });
  scene.remove(hoja);
}
