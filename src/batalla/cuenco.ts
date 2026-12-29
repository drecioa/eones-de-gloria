// El cuenco de la Dama de Elche hecho pedazos: saltan del suelo, caen rodando y se quedan ahí hasta que se desvanecen.
import * as THREE from 'three';
import { cascarilla, piso, v3 } from './efectos.ts';
import { scene } from './escenario.ts';
import { cadaCuadro, durante, mundo } from './tiempo.ts';

const material = (claro: string, oscuro: string, metalness: number, roughness: number) => new THREE.MeshStandardMaterial({ map: cascarilla(claro, oscuro), metalness, roughness, side: THREE.DoubleSide, transparent: true });
const oro = material('#b07c2e', '#3a220a', 0.85, 0.42), esmalte = material('#0c5f51', '#063129', 0, 0.35), uva = material('#6b1024', '#2c0610', 0, 0.3), hoja = material('#3f6420', '#22380f', 0, 0.7);
/** Corte del cuenco de armadura_dama.py, del pie al borde: [radio, altura]. */
const PARED = [[0.041, 0.036], [0.083, 0.055], [0.1, 0.09], [0.103, 0.106]], BORDE = [[0.103, 0.106], [0.105, 0.13]];
const torno = (perfil: number[][], de = 0, ancho = 6.283) => new THREE.LatheGeometry(perfil.map(([x, y]) => new THREE.Vector2(x, y)), Math.ceil(ancho * 4), de, ancho);

const trozos: { o: THREE.Object3D; sitio: THREE.Vector3; va: THREE.Vector3; eje: THREE.Vector3; gira: number; radio: number }[] = [], grupo = new THREE.Group();
/** Añade un trozo que gira sobre su propio centro. */
function trozo(radio: number, ...partes: [THREE.BufferGeometry, THREE.Material][]) {
  const o = new THREE.Group(), sitio = new THREE.Box3().setFromBufferAttribute(partes[0][0].getAttribute('position') as THREE.BufferAttribute).getCenter(v3());
  for (const [g, m] of partes) { const x = new THREE.Mesh(g.translate(-sitio.x, -sitio.y, -sitio.z), m); x.castShadow = true; o.add(x); }
  grupo.add(o);
  trozos.push({ o, sitio, va: v3(), eje: v3(), gira: 0, radio });
}
let desde = 0;
for (const ancho of [1.1, 0.7, 1.25, 0.8, 0.95, 0.6, 0.883]) { trozo(0.02, [torno(PARED, desde, ancho), oro], [torno(BORDE, desde, ancho), esmalte]); desde += ancho; }
trozo(0.03, [torno([[0, 0], [0.056, 0], [0.038, 0.02], [0.062, 0.036], [0, 0.04]]), oro]);
for (let i = 0; i < 9; i++) trozo(0.014, [new THREE.SphereGeometry(0.014, 8, 6).translate(0.05 * Math.cos(i * 2.4), 0.13, 0.05 * Math.sin(i * 2.4)), uva]);
for (let i = 0; i < 3; i++) trozo(0.004, [new THREE.PlaneGeometry(0.028, 0.09).rotateX(-1.2).translate(0.04 * Math.cos(i * 2), 0.14, 0.04 * Math.sin(i * 2)), hoja]);
grupo.visible = false;
scene.add(grupo);

/** Lo rompe en ese sitio del suelo. Los pedazos salen con el empuje `hacia` y se paran solos. */
export function romperCuenco(p: THREE.Vector3, hacia: THREE.Vector3, tam: number) {
  grupo.position.set(p.x, piso.y, p.z);
  grupo.scale.setScalar(tam);
  grupo.visible = true;
  for (const m of [oro, esmalte, uva, hoja]) m.opacity = 1;
  for (const x of trozos) {
    x.o.position.copy(x.sitio);
    x.o.quaternion.identity();
    x.va.copy(x.sitio).setY(0).normalize().multiplyScalar(0.5 + 0.9 * Math.random()).addScaledVector(hacia, 0.5 * Math.random()).setY(0.7 + 1.1 * Math.random());
    x.eje.randomDirection();
    x.gira = 6 + 12 * Math.random();
  }
  const fin = mundo.t + 1.2;
  void cadaCuadro((dt) => {
    for (const x of trozos) {
      x.va.y -= 9.8 * dt;
      x.o.position.addScaledVector(x.va, dt);
      x.o.rotateOnAxis(x.eje, x.gira * dt);
      if (x.o.position.y > x.radio || x.va.y > 0) continue;
      x.o.position.y = x.radio;
      x.va.set(x.va.x * 0.45, x.va.y < -0.5 ? -0.3 * x.va.y : 0, x.va.z * 0.45);
      x.gira *= 0.4;
    }
    return mundo.t > fin;
  });
}
export async function desvanecerCuenco(dura: number) {
  await durante(dura, (k) => { for (const m of [oro, esmalte, uva, hoja]) m.opacity = 1 - k; });
  grupo.visible = false;
}
