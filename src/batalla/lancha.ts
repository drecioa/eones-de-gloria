// La lancha de desembarco de Eisenhower: llega sobre su propia ola, encalla, deja caer la rampa y tres marines salen agachados y disparando. Solo se carga si él pelea.
import * as THREE from 'three';
import type { GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { piso, soltar, subir, v3 } from './efectos.ts';
import { camera, renderer, scene } from './escenario.ts';
import { ola } from './ola.ts';
import { cadaCuadro, durante, espera, mundo } from './tiempo.ts';

/** Segundos desde que se la llama: cuándo encalla, suelta la rampa, da en el suelo, y cuándo suena el primer tiro. */
const ENCALLA = 1.45;
export const RAMPA = 1.4, GOLPE = RAMPA + 0.47, FUEGO = 2.3;
const SALEN = 1.85, SE_VA = 5, FIN = 6.4, LEJOS = 10;
const AVANZA = 2.7, CICLO = 22 / 30, TIRO = 8 / 30; // PASO, ASALTO y TIRO de su avance, en animar.py
const PORTA = 0.3, HINCA = 0.72, RAFAGA = [1.05, 1.4, 1.75], ACABA = 2; // segundos de su «ataque»: con el fusil cruzado, al hincar la rodilla, los tiros y antes de levantarse
const PISO = 0.38, PROA = 3.04, PIE = 4.5; // altura del suelo de la lancha, y dónde empieza y acaba la rampa, por delante del centro
/** Sitio de cada soldado a bordo y dónde hinca la rodilla, desde el pie de la rampa: hacia delante y hacia su mismo costado, para que no se crucen. Cada uno se para donde puede, sin formar. */
const TROPA = [{ x: 0.1, z: 1.9, va: [1.6, 0.1] }, { x: -0.5, z: 1.1, va: [1.1, -0.9] }, { x: 0.5, z: 0.7, va: [0.5, 0.6] }];
const ESCALA_OLA = 1.3;

let raiz: THREE.Object3D, mueve: THREE.AnimationMixer, rampa: THREE.AnimationAction;
interface Soldado { raiz: THREE.Object3D; mezclador: THREE.AnimationMixer; accion: Record<string, THREE.AnimationAction> }
let soldados: Soldado[], timonel: Soldado, telas: THREE.Material[]; // los soldados comparten materiales, así que se desvanecen a la vez

export async function prepararLancha(barca: GLTF, marine: GLTF) {
  raiz = barca.scene;
  raiz.rotation.order = 'YXZ';
  mueve = new THREE.AnimationMixer(raiz);
  rampa = mueve.clipAction(barca.animations[0]).play();
  rampa.paused = true; // la lleva `inclinar`, que también la iza
  telas = [];
  const modelo = clone(marine.scene); // es también el de quien pelee como Marine, que ni se desvanece ni se mueve con ellos
  for (const o of [raiz, modelo]) o.traverse((x) => {
    if (!(x instanceof THREE.Mesh)) return;
    x.castShadow = x.receiveShadow = true;
    x.frustumCulled = false;
    if (o === raiz) return;
    x.material = x.material.clone();
    x.material.alphaHash = true;
    telas.push(x.material);
  });
  const soldado = (): Soldado => {
    const r = clone(modelo), mezclador = new THREE.AnimationMixer(r);
    return { raiz: r, mezclador, accion: Object.fromEntries(marine.animations.map((c) => [c.name, mezclador.clipAction(c)])) };
  };
  soldados = TROPA.map(soldado);
  timonel = soldado();
  timonel.raiz.traverse((o) => { if (o instanceof THREE.Mesh) o.material = o.material.clone(); }); // se va con la lancha, así que no se desvanece con ellos
  timonel.raiz.getObjectByName('arma')!.scale.setScalar(0.001); // al timón no lleva el fusil
  await renderer.compileAsync(new THREE.Group().add(raiz, soldados[0].raiz, ola.lamina), camera, scene);
}

function inclinar(t: number) {
  rampa.time = THREE.MathUtils.clamp(t, 0, rampa.getClip().duration);
  mueve.update(0);
}
/** Desembarca en el lado de `s`: 1, por la izquierda. `tirar` recibe la boca del fusil en cada disparo. Acaba cuando se ha ido. */
export async function desembarcar(s: number, tirar: (boca: THREE.Vector3) => void) {
  const t0 = mundo.t, rumbo = v3(s, 0, 0), alto = v3(-5.1 * s, 0, s > 0 ? -4.5 : -5.4);
  const poner = (atras: number, y: number, cabeceo: number, balanceo = 0) => {
    raiz.position.set(alto.x - s * atras, y, alto.z);
    raiz.rotation.set(cabeceo, (s * Math.PI) / 2, balanceo);
    raiz.updateMatrixWorld(true);
    ola.lamina.position.set(raiz.position.x + s * 0.64, 0.02, alto.z);
    ola.t.value = mundo.t;
    ola.avance.value = -atras / ESCALA_OLA;
  };
  const embarcar = ({ raiz: r }: Soldado, x: number, y: number, z: number) => { r.position.copy(raiz.localToWorld(v3(x, y, z))); r.rotation.y = raiz.rotation.y; };
  let gotas = 0;
  /** Lo que salpica la proa chata y lo que corre por los costados, a un ritmo que no depende de los cuadros por segundo. */
  const salpicar = (brio: number, dt: number) => {
    for (gotas += dt * 30; gotas >= 1; gotas--) for (const l of [-1, 1]) {
      const fuera = v3(0.5 * s, 0, l).normalize();
      soltar(raiz.localToWorld(v3(l * Math.random() * 1.2, 0.1, PROA + 0.1)), { color: '#ffffff', n: 7, fuerza: 2.4 * brio, sube: 3.2 * brio, hacia: rumbo, vida: 0.7, tam: 0.12, hasta: 0.05, peso: 10, freno: 0.3, humo: true, radio: 0.16 });
      soltar(raiz.localToWorld(v3(l * 1.25, 0.15, PROA - 2.5 * Math.random())), { color: '#eef8fa', n: 6, fuerza: 1.8 * brio, sube: 2.4 * brio, hacia: fuera, vida: 0.6, tam: 0.2, hasta: 0.45, alfa: 0.6, peso: 7, humo: true, radio: 0.15 });
    }
  };
  ola.lamina.scale.setScalar(ESCALA_OLA);
  ola.lamina.rotation.y = s > 0 ? 0 : Math.PI;
  ola.manga.value = 0.82;
  ola.curva.value = 0;
  ola.brio.value = ola.visible.value = 1;
  inclinar(0);
  for (const t of telas) t.opacity = 1;
  for (const { raiz: r, mezclador, accion } of [...soldados, timonel]) { mezclador.stopAllAction(); accion.ataque.reset().play().time = PORTA; accion.ataque.paused = true; scene.add(r); }
  scene.add(raiz, ola.lamina);

  const aBordo = new Set(soldados);
  soldados.forEach(async (soldado, i) => {
    const { raiz: r, accion } = soldado, { x, z, va } = TROPA[i], blanco = v3(3.2 * s, 0, -0.5), dispara = () => tirar(r.getObjectByName('punta_r')!.getWorldPosition(v3()));
    await espera(SALEN + i * 0.17);
    aBordo.delete(soldado);
    const pie = alto.x + s * PIE;
    const via = new THREE.CatmullRomCurve3([r.position.clone().setY(0), v3(alto.x + s * PROA, 0, alto.z + s * x * -0.8), v3(pie, 0, alto.z - s * x * 0.7), v3(pie + s * va[0], 0, alto.z - s * va[1])]);
    accion.asalto.reset().play();
    accion.ataque.crossFadeTo(accion.asalto, 0.2, false);
    const dura = via.getLength() / AVANZA;
    for (let t = TIRO; t < dura - 0.1; t += CICLO) void espera(t).then(dispara);
    await durante(dura, (k) => {
      const p = via.getPointAt(k), d = via.getTangentAt(k), delante = (p.x - alto.x) * s;
      r.position.set(p.x, PISO * THREE.MathUtils.clamp((PIE - delante) / (PIE - PROA), 0, 1), p.z);
      r.rotation.y = Math.atan2(d.x, d.z);
    });
    accion.ataque.reset().play().time = HINCA;
    accion.asalto.crossFadeTo(accion.ataque, 0.3, false);
    const de = r.rotation.y, a = Math.atan2(blanco.x - r.position.x, blanco.z - r.position.z);
    void durante(0.3, (k) => { r.rotation.y = de + (a - de) * k; });
    let antes = HINCA;
    for (const t of RAFAGA) { await espera(t - antes); antes = t; dispara(); }
    await espera(ACABA - antes);
    accion.ataque.paused = true; // se queda rodilla en tierra
  });
  void espera(SE_VA).then(async () => {
    for (const { raiz: r } of soldados) subir(r.position, '#ffd98a', 18, 0.45);
    await durante(0.35, (k) => { for (const t of telas) t.opacity = 1 - k; });
    for (const { raiz: r } of soldados) scene.remove(r);
  });
  let encallada = false, caida = false;
  await cadaCuadro((dt) => {
    const t = mundo.t - t0, llega = Math.min(1, t / ENCALLA), va = Math.max(0, (t - SE_VA) / (FIN - SE_VA)), tras = Math.max(0, t - ENCALLA);
    const meneo = 0.05 * Math.sin(mundo.t * 6) * (1 - llega), golpe = Math.exp(-tras * 4) * Math.sin(tras * 13);
    poner(LEJOS * (1 - llega) ** 1.5 + 1.2 * LEJOS * va ** 2, 0.1 * (1 - llega) + meneo, tras ? 0.028 * golpe : -0.05 * (1 - llega) ** 0.5, 0.4 * meneo); // la proa va alta y cae al encallar
    ola.brio.value = tras ? 0.35 + 0.9 * Math.exp(-tras * 5) : 1;
    ola.visible.value = tras ? Math.max(1 - Math.max(0, tras - 0.2) / 1.2, Math.min(1, va * 4) * (1 - va)) : 1; // el agua que traía se retira, y vuelve para llevársela
    if (llega < 1) salpicar(1, dt);
    else if (!encallada) {
      encallada = true;
      const p = raiz.localToWorld(v3(0, 0.1, PROA));
      soltar(p, { color: '#ffffff', n: 90, fuerza: 3.4, sube: 3.6, hacia: rumbo, vida: 0.9, tam: 0.14, hasta: 0.05, peso: 10, freno: 0.3, humo: true, radio: 0.9 });
      soltar(p, { color: piso.polvo, n: 26, fuerza: 2.2, sube: 0.7, hacia: rumbo, vida: 1.3, tam: 0.35, hasta: 1.3, alfa: 0.35, humo: true, radio: 0.9 });
    }
    inclinar(t < SE_VA ? t - RAMPA : GOLPE - RAMPA - (t - SE_VA) * 0.7); // la vuelve a izar mientras recula
    if (t >= GOLPE && !caida) {
      caida = true;
      soltar(raiz.localToWorld(v3(0, 0.05, PIE)), { color: piso.polvo, n: 40, fuerza: 2.6, sube: 0.6, vida: 1.1, tam: 0.3, hasta: 1.1, alfa: 0.4, freno: 2.6, humo: true, radio: 0.8 });
    }
    soldados.forEach((x, i) => { if (aBordo.has(x)) embarcar(x, TROPA[i].x, PISO, TROPA[i].z); });
    embarcar(timonel, -0.86, 0.62, -2.3);
    for (const { mezclador } of [...soldados, timonel]) mezclador.update(dt);
    return t >= FIN;
  });
  scene.remove(raiz, timonel.raiz, ola.lamina);
}
