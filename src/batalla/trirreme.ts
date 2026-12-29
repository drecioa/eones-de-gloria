// El trirreme de Artemisia en tierra: entra remando sobre su propia ola, embiste y se deshace en espuma. Solo se carga si ella pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { enSuelo, soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { alViento, aparejar, PALO, REMO, type Datos } from './nave.ts';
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
  await renderer.compileAsync(raiz, camera, scene);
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
  let recorrido = 0;
  const poner = (en: THREE.Vector3, hacia: THREE.Vector3, hundido = 0) => {
    recorrido += raiz.position.distanceTo(en);
    raiz.position.copy(en).setY(0.08 * Math.sin(mundo.t * 5) - hundido);
    raiz.rotation.set(0.03 * Math.sin(mundo.t * 4), Math.atan2(-hacia.z, hacia.x), 0.05);
    remar(recorrido * 1.5);
  };
  let mojado = -1;
  /** La ola que lo lleva: dos bigotes de espuma en la proa, agua a los costados y charcos detrás. */
  const ola = (fuerza: number) => {
    for (const l of [-1, 1]) {
      const fuera = raiz.localToWorld(v3(0, 0, l)).sub(raiz.position).setY(0).normalize();
      soltar(raiz.localToWorld(v3(1.7, 0.06, 0.12 * l)), { color: '#f4fcff', n: 9, fuerza: 2.6 * fuerza, sube: 3.2 * fuerza, hacia: fuera, vida: 0.7, tam: 0.2, hasta: 0.6, alfa: 0.8, peso: 7, humo: true, radio: 0.15 });
      soltar(raiz.localToWorld(v3(3 * Math.random() - 1.6, 0.04, 0.3 * l)), { color: '#5fb4c6', n: 8, fuerza: 0.9, sube: 0.9, hacia: fuera, vida: 0.8, tam: 0.4, hasta: 0.95, alfa: 0.6, peso: 3, humo: true, radio: 0.4 });
    }
    if (mundo.t < mojado) return;
    mojado = mundo.t + 0.06;
    void enSuelo('HALO', raiz.position, '#1f6f86', 2.4, 4.2, 0.9, 0, 0.5);
  };
  return {
    rumbo,
    /** Llega en `dura` segundos, empuja con lo que le queda y se deshace. */
    async embestir(dura: number) {
      for (const t of telas) t.opacity = 1;
      raiz.position.copy(via.v0);
      scene.add(raiz);
      await durante(dura, (k) => { const u = k ** 1.2; poner(via.getPoint(u), via.getTangent(u)); ola(1); });
      await durante(0.45, (k) => { poner(fin.clone().addScaledVector(rumbo, 0.45 * Math.sin(k * Math.PI / 2)), rumbo); ola(1 - k); });
      const alto = raiz.position.clone();
      await durante(0.6, (k) => {
        poner(alto, rumbo, 0.9 * k * k);
        for (const t of telas) t.opacity = 1 - k;
        for (let i = 0; i < 3; i++) soltar(raiz.localToWorld(v3(4.4 * Math.random() - 2.2, 0.6 * (1 - k) + 0.1, 0.5 * Math.random() - 0.25)), { color: '#dcecf0', n: 3, fuerza: 0.7, sube: 1.2, vida: 0.8, tam: 0.24, hasta: 0.6, alfa: 0.5, peso: 4, humo: true, radio: 0.3 });
      });
      scene.remove(raiz);
    },
  };
}
