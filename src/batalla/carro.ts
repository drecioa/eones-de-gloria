// Lo que va al galope: el carro de guerra de Ramsés y Rocinante. Por dónde van durante su carga, el galope y el polvo que levantan. Solo se cargan si pelea su dueño.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { piso, soltar, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';

const CICLO = 9; // metros que avanza en cada vuelta de la animación «galope», dos zancadas: los de galope.py, para que ni ruedas ni cascos patinen
const PISADA = 0.3; // altura del menudillo por debajo de la cual el casco ya ha tocado el suelo

const tierra = new THREE.Color(), SOL = new THREE.Color(1.75, 1.4, 0.95); // el polvo en el aire se ve más claro y cálido que el suelo

/** Un tramo del recorrido: pasa por cada punto [segundo, x, z] con curvas suaves. */
export function recorrido(puntos: [number, number, number][]) {
  const curva = new THREE.CubicInterpolant(new Float32Array(puntos.map((p) => p[0])), new Float32Array(puntos.flatMap((p) => [p[1], p[2]])), 2);
  const en = (t: number) => { const [x, z] = curva.evaluate(t); return new THREE.Vector3(x, 0, z); };
  return { en, rumbo: (t: number) => en(t + 0.02).sub(en(t - 0.02)).setY(0).normalize() };
}

/** `asiento` es el hueso con el que va quien lo lleva; `ejes`, a qué distancia del centro van las ruedas, si tiene. */
function montura(asiento: string, ejes: number[] = []) {
  let raiz: THREE.Object3D, mezclador: THREE.AnimationMixer, galope: THREE.AnimationClip, caja: THREE.Object3D, rodadas = 0;
  let cascos: { hueso: THREE.Object3D; alto: number }[] = [];
  /** Cada casco que pisa y cada rueda dejan una nube y lanzan chinas hacia atrás. */
  function levantarPolvo(rumbo: THREE.Vector3, avance: number) {
    const nube = `#${tierra.set(piso.polvo).multiply(SOL).getHexString()}`, china = `#${tierra.multiplyScalar(0.3).getHexString()}`, atras = rumbo.clone().negate().setY(0.55);
    const golpe = (p: THREE.Vector3, k: number) => {
      soltar(p, { color: nube, n: 4 * k, fuerza: 1.5, vida: 1.2, tam: 0.35, hasta: 1.5, sube: 0.5, alfa: 0.5, freno: 2.6, humo: true, radio: 0.18, hacia: atras });
      soltar(p, { color: china, n: 4 * k, fuerza: 3.6, vida: 0.7, tam: 0.09, hasta: 0.05, sube: 1.8, peso: 11, freno: 0.4, humo: true, hacia: atras });
    };
    for (const c of cascos) {
      const p = c.hueso.getWorldPosition(v3());
      if (p.y < PISADA && c.alto >= PISADA) golpe(p.setY(0.08), 2);
      c.alto = p.y;
    }
    for (rodadas += avance; rodadas > 0.35; rodadas -= 0.35) for (const x of ejes) golpe(raiz.localToWorld(v3(x, 0.06, -0.45)), 1);
  }
  return {
    async preparar({ scene: s, animations }: GLTF) {
      raiz = s;
      mezclador = new THREE.AnimationMixer(s);
      mezclador.clipAction(galope = animations[0]).play();
      caja = s.getObjectByName(asiento)!;
      cascos = [];
      s.traverse((o) => {
        if (/_casco/.test(o.name)) cascos.push({ hueso: o, alto: 0 });
        if (o instanceof THREE.Mesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; }
      });
      await renderer.compileAsync(s, camera, scene);
    },
    /** Lo pone en un punto mirando hacia `rumbo` y devuelve el hueso con el que va quien lo lleva. */
    llevar(p: THREE.Vector3, rumbo: THREE.Vector3) {
      const avance = raiz.parent ? raiz.position.distanceTo(p) : 0;
      scene.add(raiz);
      raiz.position.copy(p);
      raiz.rotation.y = Math.atan2(rumbo.x, rumbo.z);
      mezclador.update((avance / CICLO) * galope.duration);
      raiz.updateMatrixWorld(true);
      levantarPolvo(rumbo, avance);
      return caja;
    },
    retirar: () => scene.remove(raiz),
  };
}
export const carro = montura('carro', [-0.8, 0.8]), rocinante = montura('r_jinete');
