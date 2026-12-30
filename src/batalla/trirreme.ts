// El trirreme de Artemisia en tierra: entra remando sobre su propia ola, embiste y se deshace en espuma. Solo se carga si ella pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { alViento, aparejar, PALO, REMO, type Datos } from './nave.ts';
import { ola } from './ola.ts';
import { durante, mundo } from './tiempo.ts';

const ESCALA = 1.6; // unos siete metros: más alto que los personajes sin salirse de la pantalla
const CALLE = -5.6; // pasa por detrás de los dos equipos
let raiz: THREE.Group, remos: THREE.InstancedMesh, datos: Datos, telas: THREE.Material[];

export async function prepararTrirreme({ scene: s }: GLTF) {
  aparejar(s);
  raiz = new THREE.Group();
  raiz.scale.setScalar(ESCALA);
  raiz.rotation.order = 'YXZ';
  raiz.add(s.clone());
  let ficha = '';
  s.traverse((o) => { ficha ||= o.userData.datos ?? ''; });
  datos = JSON.parse(ficha) as Datos;
  raiz.add(remos = new THREE.InstancedMesh(REMO, PALO, datos.remos.length));
  telas = [];
  raiz.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    o.material = o.material.clone();
    if (o.name === 'Velas') alViento(o.material, -0.42);
    o.material.alphaHash = true;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false;
    telas.push(o.material);
  });
  await renderer.compileAsync(new THREE.Group().add(raiz, ola.lamina), camera, scene);
}

const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
/** Una boga entera cada `fase` de 2π, como la de nave.ts. */
function remar(fase: number) {
  datos.remos.forEach(([x, y, z, banda, largo], i) => {
    const f = fase + x * 0.35, abre = 0.52 * Math.sin(f) + 0.12;
    remos.setMatrixAt(i, m.compose(v3(x, y, z), q.setFromEuler(e.set(0.36 + y * 0.32 - 0.15 * Math.cos(f), banda > 0 ? Math.PI - abre : abre, 0, 'YXZ')), v3(1, 1, largo)));
  });
  remos.instanceMatrix.needsUpdate = true;
}

/** Prepara la carrera del trirreme hasta que su espolón toque `p`. `s` es 1 si entra por la izquierda. */
export function travesia(p: THREE.Vector3, s: number) {
  const rumbo = v3(0.86 * s, 0, 0.5).normalize(), fin = p.clone().addScaledVector(rumbo, -(datos.proa[0] * ESCALA + 0.25)).setY(0);
  const via = new THREE.CubicBezierCurve3(v3(-14 * s, 0, CALLE), v3(-5 * s, 0, CALLE), fin.clone().addScaledVector(rumbo, -4), fin);
  let recorrido = 0, antes = mundo.t, gotas = 0;
  const huella: [number, THREE.Vector3][] = [];
  const poner = (en: THREE.Vector3, hacia: THREE.Vector3, hundido = 0) => {
    recorrido += v3(raiz.position.x, 0, raiz.position.z).distanceTo(en);
    huella.push([recorrido, en.clone()]);
    raiz.position.copy(en).setY(0.08 * Math.sin(mundo.t * 5) - hundido);
    raiz.rotation.set(0.03 * Math.sin(mundo.t * 4), Math.atan2(-hacia.z, hacia.x), 0.05);
    raiz.updateMatrixWorld(true);
    remar(recorrido * 1.5);
    ola.lamina.position.copy(en).setY(0.02);
    ola.lamina.rotation.y = raiz.rotation.y;
    ola.lamina.updateMatrixWorld(true);
    ola.t.value = mundo.t;
    ola.avance.value = recorrido / ESCALA;
    // La estela se dobla por donde ha venido el barco: se mira por dónde pasaba siete metros atrás.
    const atras = ola.lamina.worldToLocal((huella.find(([m]) => m > recorrido - 7) ?? huella[0])[1].clone()), lejos = 1.85 - atras.x;
    ola.curva.value = lejos > 2 ? atras.z / lejos ** 2 : 0;
  };
  /** Lo que salpica, a un ritmo que no depende de los cuadros por segundo: la rompiente de la proa, la cresta que se abre y las palas de los remos. */
  const salpicar = (brio: number) => {
    gotas += (mundo.t - antes) * 30;
    antes = mundo.t;
    for (; gotas >= 1; gotas--) for (const l of [-1, 1]) {
      const punto = (x: number, y: number, z: number) => ola.lamina.localToWorld(v3(x, y, z * l)), fuera = punto(0, 0, 1).sub(punto(0, 0, 0)).normalize();
      const adelante = fuera.clone().addScaledVector(rumbo, 0.5).normalize();
      soltar(punto(1.75, 0.22 * brio, 0.1), { color: '#ffffff', n: 12, fuerza: 2.6 * brio, sube: 4 * brio, hacia: adelante, vida: 0.8, tam: 0.12, hasta: 0.05, peso: 10, freno: 0.3, humo: true, radio: 0.16 });
      soltar(punto(1.65, 0.25 * brio, 0.14), { color: '#eef8fa', n: 4, fuerza: 1.8 * brio, sube: 2.8 * brio, hacia: adelante, vida: 0.6, tam: 0.25, hasta: 0.7, alfa: 0.55, peso: 6, humo: true, radio: 0.15 });
      const d = 2.4 * Math.random();
      soltar(punto(1.85 - d, 0.3 * brio * Math.exp(-0.4 * d), 0.07 + 0.46 * d ** 0.74), { color: '#f4fbfc', n: 7, fuerza: 1.5 * brio, sube: 2.3 * brio, hacia: fuera, vida: 0.6, tam: 0.12, hasta: 0.05, alfa: 0.9, peso: 8, freno: 0.5, humo: true, radio: 0.12 });
      soltar(punto(2.3 * Math.random() - 1.15, 0.1, 0.95), { color: '#dff0f3', n: 3, fuerza: 0.6, sube: 1.7, vida: 0.45, tam: 0.08, hasta: 0.05, alfa: 0.8, peso: 8, humo: true, radio: 0.12 });
    }
  };
  return {
    rumbo,
    /** Llega en `dura` segundos, empuja con lo que le queda y se deshace. */
    async embestir(dura: number) {
      for (const t of telas) t.opacity = 1;
      ola.lamina.scale.setScalar(ESCALA);
      ola.manga.value = 0;
      ola.brio.value = ola.visible.value = 1;
      raiz.position.copy(via.v0);
      antes = mundo.t;
      scene.add(raiz, ola.lamina);
      await durante(dura, (k) => { const u = k ** 1.2; poner(via.getPoint(u), via.getTangent(u)); salpicar(1); });
      // Al chocar, el agua que traía sube de golpe por la proa y luego se aplana.
      await durante(0.45, (k) => { poner(fin.clone().addScaledVector(rumbo, 0.45 * Math.sin(k * Math.PI / 2)), rumbo); ola.brio.value = 1 + 0.9 * Math.sin(k * Math.PI) - 0.4 * k; salpicar(1.2 - 0.6 * k); });
      const alto = raiz.position.clone().setY(0);
      await durante(0.6, (k) => {
        poner(alto, rumbo, 0.9 * k * k);
        for (const t of telas) t.opacity = 1 - k;
        ola.brio.value = 0.6 * (1 - k);
        ola.visible.value = 1 - k ** 3;
        for (let i = 0; i < 3; i++) soltar(raiz.localToWorld(v3(4.4 * Math.random() - 2.2, 0.6 * (1 - k) + 0.1, 0.5 * Math.random() - 0.25)), { color: '#dcecf0', n: 3, fuerza: 0.7, sube: 1.2, vida: 0.8, tam: 0.24, hasta: 0.6, alfa: 0.5, peso: 4, humo: true, radio: 0.3 });
      });
      scene.remove(raiz, ola.lamina);
    },
  };
}
