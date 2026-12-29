// Un barco en el mar: flota, rema, dispara, embiste, arde y se hunde.
import * as THREE from 'three';
import type { Unidad } from '../reglas/combate.ts';
import { suena } from '../sonido.ts';
import { Combatiente } from './combatiente.ts';
import { alAire, burbuja, fogonazo, soltar, subir, v3 } from './efectos.ts';
import { altura, manchar } from './mar.ts';
import { calma, durante, espera, mundo } from './tiempo.ts';

type V = THREE.Vector3;
/** Lo que anota el astillero en cada modelo, en metros y con la proa a +X: remos y cañones [x, y, z, banda, largo], y puntos sueltos. */
export interface Datos { remos: number[][]; canones: number[][]; faroles: number[][]; palos: number[][]; proa: [number, number, number] }

/** Grados que se abren hacia la cámara en reposo: así se ven la proa y el dibujo de las velas. */
const ABIERTO = 0.5;
/** Lo que giran las vergas sobre su palo para enseñar las velas. */
const BRACEO = 0.42;
/** Los modelos miden unos 3,4 m; así se ven a buen tamaño desde la cámara. */
const ESCALA = 1.16;
const uniformes = { t: { value: 0 } };

// ---- Piezas que se repiten ----

const guion = new THREE.CylinderGeometry(0.009, 0.012, 1, 5).rotateX(Math.PI / 2).translate(0, 0, 0.36), pala = new THREE.BoxGeometry(0.05, 0.012, 0.2).translate(0, 0, 0.9);
export const REMO = unir([guion.toNonIndexed(), pala.toNonIndexed()]);
export const PALO = new THREE.MeshStandardMaterial({ color: '#8a6239', roughness: 0.75 });
const CAÑON = unir([
  new THREE.CylinderGeometry(0.02, 0.028, 0.17, 9).rotateX(Math.PI / 2).translate(0, 0, 0.045), new THREE.CylinderGeometry(0.027, 0.027, 0.022, 9).rotateX(Math.PI / 2).translate(0, 0, 0.125),
].map((g) => g.toNonIndexed())), HIERRO = new THREE.MeshStandardMaterial({ color: '#3a3a40', metalness: 0.8, roughness: 0.42 });
function unir(gs: THREE.BufferGeometry[]) {
  const g = new THREE.BufferGeometry();
  for (const n of ['position', 'normal']) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(gs.flatMap((x) => [...x.getAttribute(n).array])), 3));
  return g;
}

/** Las velas se hinchan, giran con sus vergas y las banderas ondean en la tarjeta gráfica. `viento` trae el palo y cuánto se mueve cada punto. */
export function alViento(m: THREE.Material, braza: number) {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, uniformes, { braza: { value: braza } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 viento; uniform float t, braza;\nmat3 gira(float a) { return mat3(cos(a), 0., -sin(a), 0., 1., 0., sin(a), 0., cos(a)); }')
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\nif (viento.x > -5.) objectNormal = gira(braza) * objectNormal;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        { float w = 1. - viento.y, f = modelMatrix[3].x + modelMatrix[3].z;
          if (w > 0.) transformed.x += w * (.035 * sin(t * 1.3 + f + position.y * 2.) + .012 * sin(t * 5.1 + f + position.z * 7. + position.y * 5.));
          else { transformed.z += -w * .11 * sin(t * 6.5 + w * 7. + f); transformed.y += -w * .03 * sin(t * 4.3 + w * 5. + f); }
          if (viento.x > -5.) { transformed.x -= viento.x; transformed = gira(braza) * transformed; transformed.x += viento.x; } }`);
  };
  m.customProgramCacheKey = () => 'velas';
  return m;
}
/** Prepara una sola vez el modelo recién cargado: deja las velas en metros y les pone el viento. */
export function aparejar(raiz: THREE.Object3D) {
  raiz.updateWorldMatrix(false, true);
  raiz.traverse((o) => {
    if (!(o instanceof THREE.Mesh) || o.geometry.hasAttribute('viento') || !o.geometry.hasAttribute('uv1')) return;
    const g = o.geometry as THREE.BufferGeometry;
    for (const n of ['position', 'normal', 'uv1']) {
      const a = g.getAttribute(n), f = new THREE.BufferAttribute(new Float32Array(a.count * a.itemSize), a.itemSize);
      for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) f.setComponent(i, k, a.getComponent(i, k));
      g.deleteAttribute(n);
      g.setAttribute(n === 'uv1' ? 'viento' : n, f);
    }
    g.applyMatrix4(o.matrix);
    o.position.set(0, 0, 0);
    o.quaternion.identity();
    o.scale.set(1, 1, 1);
    o.name = 'Velas';
    Object.assign(o.material, { side: THREE.DoubleSide, alphaTest: 0.5, transparent: false });
  });
}

const m4 = new THREE.Matrix4(), q1 = new THREE.Quaternion(), eul = new THREE.Euler(), uno = v3(1, 1, 1), p1 = v3();

export class Nave extends Combatiente {
  readonly giro: number;
  readonly datos: Datos;
  /** Metros que mide de alto y de media eslora. */
  readonly alto: number;
  readonly eslora: number;
  private cuerpo = new THREE.Group();
  private remos?: THREE.InstancedMesh;
  private canones?: THREE.InstancedMesh;
  private retroceso: number[];
  private depositos: { dispose(): void }[] = [];
  /** Balanceo y cabeceo que dejan los golpes y los disparos: muelles que vuelven solos a cero. */
  private vaiven = { alabeo: 0, va: 0, cabeceo: 0, vc: 0 };
  /** Metros por segundo a los que navega, para los remos y la estela. */
  private marcha = 0;
  private bogada = Math.random() * 6;
  /** Fuerza que ponen los remeros: 1 es la boga normal; los poderes la suben. */
  boga = 1;
  private hundido = 0;
  private escora = 0;
  private antes = v3();
  private azote = 0;

  constructor(u: Unidad, modelo: THREE.Object3D, puesto: [number, number]) {
    const raiz = new THREE.Group(), copia = modelo.clone();
    copia.traverse((o) => { if (o instanceof THREE.Mesh) { o.material = o.material.clone(); if (o.name === 'Velas') { alViento(o.material, u.bando ? BRACEO : -BRACEO); o.customDepthMaterial = alViento(new THREE.MeshDepthMaterial({ map: o.material.map, alphaTest: 0.5, side: THREE.DoubleSide }), u.bando ? BRACEO : -BRACEO); } } });
    raiz.add(copia);
    super(u, raiz, puesto);
    this.cuerpo.add(copia);
    raiz.add(this.cuerpo);
    let datos = '';
    modelo.traverse((o) => { datos ||= o.userData.datos ?? ''; });
    const d = (this.datos = JSON.parse(datos) as Datos);
    raiz.scale.setScalar(ESCALA);
    this.alto = Math.max(...d.palos.map((p) => p[1])) * ESCALA;
    this.eslora = d.proa[0] * ESCALA;
    this.giro = raiz.rotation.y = u.bando ? Math.PI + ABIERTO : -ABIERTO;
    const pieza = (g: THREE.BufferGeometry, m: THREE.Material, n: number) => {
      if (!n) return undefined;
      const x = new THREE.InstancedMesh(g, m, n);
      x.castShadow = x.receiveShadow = true;
      x.frustumCulled = false;
      this.cuerpo.add(x);
      this.depositos.push(x);
      return x;
    };
    this.remos = pieza(REMO, PALO, d.remos.length);
    this.canones = pieza(CAÑON, HIERRO, d.canones.length);
    this.retroceso = d.canones.map(() => 0);
    for (const { propio, o } of this.mallas) this.depositos.push(propio, ...(o.customDepthMaterial ? [o.customDepthMaterial] : []));
    this.antes.copy(this.casa);
    this.anchoBarras = 2;
    if (u.puesto === 'reserva') this.barras.visible = false;
  }

  // ---- Puntos del barco en el mundo ----

  punto(x: number, y: number, z: number) { return this.cuerpo.localToWorld(v3(x, y, z)); }
  pecho(alto = 0.75) { return v3(this.raiz.position.x, alto, this.raiz.position.z); }
  proa() { return this.punto(...this.datos.proa); }
  tope() { return this.punto(this.datos.palos[0][0], this.alto, 0); }
  /** Un punto cualquiera de la cubierta. */
  cubierta() { return this.punto((Math.random() - 0.5) * 2.2, 0.5 + Math.random() * 0.4, (Math.random() - 0.5) * 0.4); }
  /** Rumbo que hay que llevar para enseñar la proa a un punto. */
  rumboA(p: V) { return Math.atan2(-(p.z - this.raiz.position.z), p.x - this.raiz.position.x); }

  // ---- Movimiento ----

  private girarA(meta: number, k: number) { const d = meta - this.raiz.rotation.y; return this.raiz.rotation.y + Math.atan2(Math.sin(d), Math.cos(d)) * k; }
  /** Vira sin moverse del sitio, escorando hacia fuera. */
  async virar(meta: number, dura = 0.7) {
    const de = this.raiz.rotation.y, d = Math.atan2(Math.sin(meta - de), Math.cos(meta - de));
    if (Math.abs(d) < 0.03) return;
    this.vaiven.va += d * 0.5;
    await durante(dura, (k) => { this.raiz.rotation.y = de + d * k * k * (3 - 2 * k); });
  }
  /** Navega en curva hasta un punto y llega con el rumbo pedido. `golpe` acelera hasta el final, para embestir. */
  async navegar(meta: V, rumbo: number, rapidez = 4.4, golpe = false) {
    const a = this.raiz.position.clone(), b = v3(meta.x, 0, meta.z), largo = a.distanceTo(b);
    if (largo < 0.1) return this.virar(rumbo, 0.4);
    const g0 = this.raiz.rotation.y, dir = (g: number) => v3(Math.cos(g), 0, -Math.sin(g)), c1 = a.clone().addScaledVector(dir(g0), largo * 0.4), c2 = b.clone().addScaledVector(dir(rumbo), -largo * 0.4);
    const curva = new THREE.CubicBezierCurve3(a, c1, c2, b);
    await durante(curva.getLength() / rapidez, (k) => {
      const s = golpe ? k ** 1.7 : k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2, t = curva.getTangent(s);
      this.raiz.position.copy(curva.getPoint(s));
      this.raiz.rotation.y = this.girarA(Math.atan2(-t.z, t.x), Math.min(1, 0.15 + k));
    });
    this.raiz.rotation.y = rumbo;
  }
  /** Ciaboga: vuelve a su sitio de espaldas, sin perder la cara al rival. */
  async volver() {
    if (this.caido) return;
    this.boga = 1;
    const a = this.raiz.position.clone(), g = this.raiz.rotation.y, largo = a.distanceTo(this.casa);
    if (largo < 0.1) return this.virar(this.giro, 0.5);
    await durante(Math.max(0.6, largo / 5.2), (k) => {
      const s = k * k * (3 - 2 * k);
      this.raiz.position.lerpVectors(a, this.casa, s);
      this.raiz.rotation.y = g + Math.atan2(Math.sin(this.giro - g), Math.cos(this.giro - g)) * s;
    });
  }
  /** Empuja el casco: positivo tumba hacia babor y levanta la proa. */
  sacudir(alabeo: number, cabeceo = 0) { const k = calma ? 0.3 : 1; this.vaiven.va += alabeo * k; this.vaiven.vc += cabeceo * k; }

  /** Dispara `n` cañones de la banda que mira al rival, de proa a popa. Llama a `sale` con la boca de cada uno. Tarda `dura` segundos. */
  async andanada(hacia: V, n: number, dura: number, sale: (boca: V, i: number) => void) {
    const local = this.raiz.worldToLocal(hacia.clone()), banda = Math.sign(local.z) || 1;
    // En los datos la banda es la de Blender, donde +Y es babor; aquí babor es -Z.
    const lista = this.datos.canones.map((c, i) => ({ c, i })).filter(({ c }) => -c[3] === banda).sort((a, b) => b.c[0] - a.c[0]), salto = Math.max(1, lista.length / n);
    for (let k = 0; k < Math.min(n, lista.length); k++) {
      const { c, i } = lista[Math.floor(k * salto)], boca = this.punto(c[0], c[1], c[2] + banda * 0.16), afuera = boca.clone().sub(this.punto(c[0], c[1], c[2])).normalize();
      this.retroceso[i] = 1;
      this.sacudir(banda * 0.16);
      cañonazo(boca, afuera);
      sale(boca, k);
      await espera(dura / n);
    }
  }
  /** Rumbo para enseñar el costado a un punto sin dar la espalda a la cámara. */
  costado(p: V) {
    const r = this.rumboA(p), a = r + Math.PI / 2, b = r - Math.PI / 2, lejos = (x: number) => Math.abs(Math.atan2(Math.sin(x - this.giro), Math.cos(x - this.giro)));
    // No hace falta el costado entero: con dos tercios ya se ve la andanada y se vira antes.
    const g = lejos(a) < lejos(b) ? a : b, d = Math.atan2(Math.sin(g - this.giro), Math.cos(g - this.giro));
    return this.giro + d * 0.8;
  }

  // ---- Lo que le pasa ----

  encajar(critico: boolean) {
    this.brillar('#fff', critico ? 0.5 : 0.25, 0.14);
    if (this.caido) return;
    this.sacudir((this.u.bando ? 1 : -1) * (critico ? 1.5 : 0.8), critico ? 0.5 : 0.2);
    const p = this.pecho(0.6);
    astillas(p, critico ? 26 : 12);
    soltar(p, { color: '#4a4340', n: critico ? 9 : 5, fuerza: 1.1, sube: 0.9, vida: 1.3, tam: 0.35, hasta: 1.3, alfa: 0.4, humo: true, radio: 0.4 });
    surtidor(v3(this.raiz.position.x + (Math.random() - 0.5) * 2, 0, this.raiz.position.z + 0.8), critico ? 1.2 : 0.7);
  }
  descansar() {}
  petrificar() {}
  escudo(color = '#8fc4ff') { return burbuja(this.raiz.position, color, 1.1, 1.9, 2.1); }
  diana() { return alAire('MIRA', this.pecho(1.1), '#ff4a3a', 3.6, 1.5, 0.9); }
  /** Estalla la santabárbara, se tumba y se va a pique. */
  async caer() {
    this.caido = true;
    this.efectos = {};
    this.barras.visible = false;
    const p = this.pecho(0.7), lado = this.u.bando ? 1 : -1;
    void alAire('DESTELLO', p, '#ffb060', 0.8, 5, 0.35);
    void alAire('ONDA', p, '#ffd9a0', 0.6, 5.5, 0.5, 0.6);
    void fogonazo(p, '#ff9a40', 90, 0.6);
    astillas(p, 60, 1.7);
    soltar(p, { color: '#ff8a2a', n: 46, fuerza: 4.5, vida: 0.8, tam: 0.35, hasta: 0.05, radio: 0.7, freno: 3 });
    soltar(p, { color: '#2a2624', n: 30, fuerza: 2.2, sube: 1.6, vida: 2.4, tam: 0.6, hasta: 2.4, alfa: 0.55, humo: true, radio: 0.9 });
    this.sacudir(lado * 1.6, 0.8);
    let proxima = 0;
    await durante(3.4, (k) => {
      this.hundido = 4.3 * k ** 2.2;
      this.escora = lado * 0.75 * Math.min(1, k * 1.5) ** 1.5;
      if (k > proxima) {
        proxima += 0.05;
        const q = v3(this.raiz.position.x + (Math.random() - 0.5) * 3, 0.1, this.raiz.position.z + (Math.random() - 0.5) * 1.2);
        manchar(q.x, q.z, 1.6, 1.6, 0, 0.9);
        soltar(q, { color: '#d8e4e8', n: 5, fuerza: 0.7, sube: 1.3, vida: 0.8, tam: 0.18, hasta: 0.5, alfa: 0.5, peso: 3, humo: true, radio: 0.4 });
        if (k < 0.6) soltar(this.cubierta(), { color: '#2a2624', n: 2, fuerza: 0.4, sube: 1.6, vida: 1.8, tam: 0.4, hasta: 1.5, alfa: 0.5, humo: true, radio: 0.4 });
      }
    });
    this.raiz.visible = false;
  }
  desplomarse() { return this.caer(); }
  levantarse() {}
  sincronizar() {
    if (!this.caido) this.efectos = { ...this.u.efectos };
  }
  /** Deja la reserva: desde ahora se ven sus barras. */
  entrar(sitio: V) {
    this.casa.copy(sitio);
    this.barras.visible = true;
  }

  // ---- Cada cuadro ----

  actualizar(dt: number, activo: boolean) {
    const r = this.raiz, { x, z } = r.position, g = r.rotation.y, c = Math.cos(g), s = -Math.sin(g), v = this.vaiven;
    if (dt > 0) this.marcha += (this.antes.distanceTo(r.position) / dt - this.marcha) * (1 - Math.exp(-6 * dt));
    this.antes.copy(r.position);
    // Flota sobre cuatro puntos del agua: proa, popa y los dos costados.
    const L = 1.35, B = 0.5, proa = altura(x + c * L, z + s * L), popa = altura(x - c * L, z - s * L), estribor = altura(x - s * B, z + c * B), babor = altura(x + s * B, z - c * B);
    const paso = Math.min(dt, 0.05);
    v.va += (-22 * v.alabeo - 2.6 * v.va) * paso; v.alabeo += v.va * paso;
    v.vc += (-30 * v.cabeceo - 3.4 * v.vc) * paso; v.cabeceo += v.vc * paso;
    this.cuerpo.position.y = (proa + popa + estribor + babor) / 4 - this.hundido;
    this.cuerpo.rotation.set(Math.atan2(babor - estribor, 2 * B) * 0.55 + v.alabeo + this.escora, 0, Math.atan2(proa - popa, 2 * L) * 1.3 + v.cabeceo * 0.4 + Math.min(0.09, this.marcha * 0.014) + this.escora * 0.25, 'YXZ');
    this.remar(dt);
    if (this.canones) this.pintarCañones(dt);
    this.llevarBarras(this.alto + 0.35, activo);
    if (this.hundido < 1.2) {
      const m = Math.min(1, this.marcha / 5);
      manchar(x, z, 3.9, 1.35, g, 0.16 + 0.5 * m, 1, 1);
      if (m > 0.05) manchar(x - c * 1.6, z - s * 1.6, 1.5, 0.9, g, 0.95 * m);
      if ((this.azote -= dt * m) < 0) {
        this.azote = 0.03;
        for (const l of [-1, 1]) soltar(v3(x + c * 1.55 - s * 0.16 * l, 0.12, z + s * 1.55 + c * 0.16 * l), { color: '#dfe9ec', n: 2, fuerza: 0.5, hacia: v3(-s * l * 1.4, 0.9, c * l * 1.4), vida: 0.55, tam: 0.12, hasta: 0.34, alfa: 0.55, peso: 5, humo: true, radio: 0.1 });
      }
    }
    if (this.caido || (this.rastro -= dt) > 0) return;
    this.rastro = 0.13;
    this.averias();
  }
  private averias() {
    const e = this.efectos, p = this.raiz.position, parte = this.vida / this.u.vidaMax, insignia = this.u.puesto === 'insignia';
    if (!insignia && parte < 0.55) soltar(this.punto(-0.5, 0.6, 0), { color: '#2f2a28', n: 1, fuerza: 0.15, sube: 1.1, vida: 2, tam: 0.3, hasta: 1.2, alfa: 0.38 * (1.2 - parte), humo: true, freno: 0.3, radio: 0.25 });
    if (!insignia && parte < 0.3) for (const x of [-0.7, 0.35]) soltar(this.punto(x, 0.5, 0.1), { color: '#ff7a1f', n: 2, fuerza: 0.2, sube: 1.1, vida: 0.55, tam: 0.3, hasta: 0.04, radio: 0.2 });
    if (e.veneno) soltar(this.cubierta(), { color: '#7dff4a', n: 2, fuerza: 0.2, sube: 0.8, vida: 0.8, tam: 0.24, hasta: 0.03, radio: 0.3 });
    if (e.quemadura) soltar(this.cubierta(), { color: '#ff7a1f', n: 2, fuerza: 0.2, sube: 1.1, vida: 0.6, tam: 0.26, hasta: 0.03, radio: 0.3 });
    if (e.furia) soltar(this.punto((Math.random() - 0.5) * 3, 0.4, (Math.random() - 0.5) * 0.9), { color: '#ff5a2a', n: 1, fuerza: 0.1, sube: 1.4, vida: 1, tam: 0.12 });
    if (e.egida) soltar(this.pecho(1), { color: '#9fd0ff', n: 2, fuerza: 0.05, vida: 0.8, tam: 0.1, radio: 1.7 });
    if (e.brecha) soltar(this.cubierta(), { color: '#c9a070', n: 1, fuerza: 0.5, vida: 0.7, tam: 0.07, peso: 3, radio: 0.4 });
    if (e.marca && Math.random() < 0.4) soltar(this.tope(), { color: '#ff4a3a', n: 1, fuerza: 0.1, vida: 0.6, tam: 0.25, radio: 0.05 });
    if (e.provocacion && Math.random() < 0.5) subir(p, '#ff6a4a', 1, 1.5, 0.9, 0.13);
    if (e.aturdimiento) for (const i of [0, 1, 2]) { const a = mundo.t * 3.4 + i * 2.094; soltar(this.tope().add(v3(Math.cos(a) * 0.5, -0.2, Math.sin(a) * 0.5)), { color: '#ffe27a', n: 1, fuerza: 0, vida: 0.35, tam: 0.24, radio: 0 }); }
  }
  /** Los remos hacen una boga elíptica: con el barco quieto, apenas acarician el agua. */
  private remar(dt: number) {
    if (!this.remos) return;
    const m = Math.min(1, this.marcha / 3), brio = Math.max(0.14, m, this.boga - 1), rota = !!this.efectos.aturdimiento || this.caido;
    this.bogada += dt * (1.4 + 5.2 * m + 3 * Math.max(0, this.boga - 1));
    this.datos.remos.forEach(([x, y, z, banda, largo], i) => {
      const f = this.bogada + x * 0.35 + (rota ? i * 1.7 : 0), l = -banda; // la banda del astillero es la de Blender
      const abre = 0.52 * brio * Math.sin(f) + 0.12;
      eul.set(0.36 + y * 0.32 - 0.15 * brio * Math.cos(f), l < 0 ? Math.PI - abre : abre, 0, 'YXZ');
      this.remos!.setMatrixAt(i, m4.compose(p1.set(x, y, z), q1.setFromEuler(eul), v3(1, 1, largo)));
    });
    this.remos.instanceMatrix.needsUpdate = true;
  }
  private pintarCañones(dt: number) {
    this.datos.canones.forEach(([x, y, z, banda], i) => {
      const l = -banda, k = (this.retroceso[i] = Math.max(0, this.retroceso[i] - dt * 1.6));
      this.canones!.setMatrixAt(i, m4.compose(p1.set(x, y, z - l * 0.1 * k * k), q1.setFromEuler(eul.set(0, l < 0 ? Math.PI : 0, 0)), uno));
    });
    this.canones!.instanceMatrix.needsUpdate = true;
  }

  quitar() {
    super.quitar();
    for (const x of this.depositos) x.dispose();
  }
}
/** El viento sopla con el reloj de la batalla. */
export const soplar = () => { uniformes.t.value = calma ? mundo.t * 0.4 : mundo.t; };

// ---- Efectos del mar ----

/** Boca de fuego y humo de un cañón. */
export function cañonazo(boca: V, afuera: V, k = 1) {
  if (k === 1) suena('canon', { hueco: 0.12, vol: 0.8 });
  void alAire('DESTELLO', boca, '#ff9a3a', 0.25 * k, 1.2 * k, 0.18);
  soltar(boca, { color: '#ff7a1a', n: 12, fuerza: 4.6, hacia: afuera, vida: 0.24, tam: 0.24 * k, hasta: 0.05, freno: 4 });
  soltar(boca, { color: '#c8bcb0', n: 8, fuerza: 2.4, hacia: afuera, sube: 0.2, vida: 2, tam: 0.2 * k, hasta: 0.95 * k, alfa: 0.4, humo: true, freno: 2.2, radio: 0.08 });
}
/** Columna de agua que levanta una bala al caer. */
export function surtidor(p: V, k = 1) {
  const q = v3(p.x, 0.05, p.z);
  suena('chapoteo', { hueco: 0.35, vol: Math.min(1, k * 0.7), ritmo: 1.2 - k * 0.2 });
  soltar(q, { color: '#e2edf0', n: Math.round(14 * k), fuerza: 0.7, sube: 4.4 * k ** 0.5, vida: 0.95, tam: 0.16, hasta: 0.5, alfa: 0.6, peso: 8, freno: 0.4, humo: true, radio: 0.12 });
  manchar(p.x, p.z, 1.3 * k, 1.3 * k, 0, 1);
}
export function astillas(p: V, n: number, k = 1) {
  soltar(p, { color: '#6b4526', n, fuerza: 4 * k, sube: 2 * k, vida: 1, tam: 0.1, hasta: 0.07, peso: 9, freno: 0.6, humo: true, radio: 0.3 });
  soltar(p, { color: '#d9a566', n: n >> 1, fuerza: 3.4 * k, sube: 1.6 * k, vida: 0.8, tam: 0.06, hasta: 0.05, peso: 9, freno: 0.6, humo: true, radio: 0.3 });
}
