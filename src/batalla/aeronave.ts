// Las aeronaves: las de MODELOS, con el suyo, y las demás, con esferas y cajas. Vuelan sin moverse del sitio, a una de tres alturas. Las cinco partes del zepelín son cinco unidades que juntas forman la nave.
import * as THREE from 'three';
import type { Altura } from '../reglas/aeronaves.ts';
import type { Efecto, Evento, Unidad } from '../reglas/combate.ts';
import { OBLICUA } from './cielo.ts';
import { Combatiente } from './combatiente.ts';
import { alAire, burbuja, fogonazo, soltar, v3 } from './efectos.ts';
import { durante, mundo } from './tiempo.ts';

type V = THREE.Vector3;
type Trio = [number, number, number];
const CUBO = new THREE.BoxGeometry(1, 1, 1), ESFERA = new THREE.SphereGeometry(1, 20, 14);
function pieza(geo: THREE.BufferGeometry, color: string, talla: Trio, sitio: Trio, giro = 0) {
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.75 }));
  m.scale.set(...talla);
  m.position.set(...sitio);
  m.rotation.z = giro;
  return m;
}
const caja = (color: string, talla: Trio, sitio: Trio, giro?: number) => pieza(CUBO, color, talla, sitio, giro);
const bola = (color: string, r: number, sitio: Trio) => pieza(ESFERA, color, [r, r, r], sitio);
const jinete = (ropa: string, piel: string, x: number, y: number) => [caja(ropa, [0.34, 0.5, 0.34], [x, y + 0.25, 0]), bola(piel, 0.19, [x, y + 0.68, 0])];
/** Pieza que se mueve sola: una hélice o un ala. */
const movil = (m: THREE.Mesh, que: 'helice' | 'ala') => { m.name = que; return m; };

const motor = () => [caja('#5b5f68', [0.95, 0.45, 0.45], [0, 0, 0]), caja('#3a3d44', [0.1, 0.1, 0.9], [0, 0.1, -0.5]), movil(caja('#5b3a20', [0.06, 1.4, 0.13], [0.52, 0, 0]), 'helice')];
/** Las que ya tienen modelo en public/modelos/: el suyo y el de quien la pilota, que va en su hueso «puesto»; el tamaño, porque están en metros; a qué altura quedan su origen y sus barras, y si cuelga de un globo, que gira sobre sí en vez de dar volteretas. */
export const MODELOS: Record<string, { glb: [nave: string, piloto: string]; escala: number; y: number; barras: number; cuelga?: boolean }> = {
  triplano: { glb: ['triplano', 'baronrojo'], escala: 0.5, y: 0, barras: 1.9 },
  globo: { glb: ['globo', 'lincoln'], escala: 0.49, y: -1.6, barras: 2.1, cuelga: true },
  sleipnir: { glb: ['sleipnir', 'odin'], escala: 0.78, y: -1.25, barras: 2.05 },
};
interface Modelo { raiz: THREE.Object3D; clips: THREE.AnimationClip[] }
// shortcut: figuras provisionales, hasta que cada aeronave tenga su modelo en MODELOS. Todas miran hacia +x.
const FORMAS: Record<string, () => THREE.Mesh[]> = {
  nube: () => [bola('#fff6e0', 0.5, [0, -0.2, 0]), bola('#fff0d0', 0.4, [0.55, -0.25, 0.1]), bola('#fff0d0', 0.42, [-0.55, -0.25, -0.1]), bola('#ffe9c0', 0.3, [-0.95, -0.2, 0]), ...jinete('#d8492a', '#c98a4a', 0, 0.2), caja('#f0c040', [1.8, 0.09, 0.09], [0.2, 0.6, 0.28], 0.4)],
  carro: () => [caja('#6a4a2a', [0.8, 0.45, 0.8], [-0.45, 0, 0]), bola('#d9b24a', 0.3, [-0.45, -0.2, 0.48]), bola('#d9b24a', 0.3, [-0.45, -0.2, -0.48]), ...[0.25, -0.25].flatMap((z) => [caja('#e8e0d0', [0.7, 0.34, 0.26], [0.7, 0, z]), bola('#e8e0d0', 0.18, [1.15, 0.2, z]), caja('#7a6a50', [0.06, 0.35, 0.06], [1.1, 0.45, z], 0.5)]), ...jinete('#8a2a2a', '#e7c3a0', -0.45, 0.2), caja('#aab4c0', [0.4, 0.25, 0.25], [-0.1, 0.95, 0.3])],
  simurgh: () => [caja('#c86a2a', [1.2, 0.42, 0.42], [0, 0, 0]), bola('#e89a3a', 0.27, [0.8, 0.28, 0]), caja('#f0d060', [0.3, 0.1, 0.1], [1.1, 0.25, 0]), ...[1, -1].map((z) => movil(caja('#e0a030', [0.7, 0.07, 1.3], [0, 0.12, z * 0.8]), 'ala')), ...['#2a8a7a', '#c03a5a', '#e0a030'].map((c, i) => caja(c, [1, 0.06, 0.16], [-1, 0, (i - 1) * 0.2])), ...jinete('#3a5a8a', '#d8a880', -0.1, 0.2)],
  b17: () => [caja('#6a7248', [2.4, 0.42, 0.42], [0, 0, 0]), caja('#6a7248', [0.5, 0.09, 3.2], [0.25, 0.08, 0]), caja('#59613c', [0.35, 0.75, 0.07], [-1.05, 0.4, 0]), caja('#59613c', [0.35, 0.06, 1.2], [-1.05, 0.12, 0]), bola('#bcd8e8', 0.22, [1.2, 0, 0]), ...[-1.1, -0.55, 0.55, 1.1].flatMap((z) => [caja('#4a5030', [0.45, 0.2, 0.2], [0.5, 0.05, z]), movil(caja('#22241c', [0.04, 0.6, 0.07], [0.76, 0.05, z]), 'helice')])],
  planeador: () => [...[1, -1].map((z) => caja('#f2ead2', [0.7, 0.06, 1.4], [0, 0.35, z * 0.72])), caja('#8a6238', [0.08, 0.1, 2.9], [0.36, 0.35, 0]), caja('#8a6238', [1.3, 0.07, 0.07], [-0.3, 0.3, 0]), caja('#2f7a52', [0.85, 0.28, 0.32], [-0.1, 0, 0]), bola('#d8a880', 0.18, [0.5, 0.08, 0]), caja('#f8f4e8', [0.26, 0.14, 0.3], [0.48, 0.25, 0])],
  zepelin: () => [pieza(ESFERA, '#b9b2a0', [5.1, 1.65, 1.65], [0, 0, 0]), ...[-3, -1.5, 0, 1.5, 3].map((x) => { const r = 2.36 * Math.sqrt(1 - (x / 5.1) ** 2); return caja('#8f8876', [0.12, r, r], [x, 0, 0]); }),
    ...[1.1, -1.1].flatMap((d) => [caja('#3a3d44', [1.3, 1.4, 0.1], [-4.3, d, 0]), caja('#3a3d44', [1.3, 0.1, 1.4], [-4.3, 0, d])]), caja('#f4f1e8', [1.5, 0.9, 0.06], [1.5, 0.35, 1.62]), caja('#17181c', [1.1, 0.16, 0.07], [1.5, 0.35, 1.65]), caja('#17181c', [0.16, 0.7, 0.07], [1.5, 0.35, 1.65])],
  gondola: () => [caja('#4a4d55', [1.8, 0.65, 0.8], [0, 0, 0]), caja('#9ec4d8', [0.5, 0.3, 0.84], [0.62, 0.08, 0]), caja('#22242a', [0.7, 0.09, 0.09], [1.1, -0.2, 0.2]), caja('#22242a', [0.7, 0.09, 0.09], [1.1, -0.2, -0.2]), bola('#e7c3a0', 0.2, [0.1, 0.1, 0.55]), caja('#17181c', [0.34, 0.14, 0.34], [0.1, 0.3, 0.55]), caja('#d9b24a', [0.06, 0.24, 0.06], [0.1, 0.45, 0.55])],
  bombas: () => [caja('#4a4d55', [1.7, 0.55, 0.8], [0, 0, 0]), ...[-0.5, 0, 0.5].map((x) => bola('#22242a', 0.2, [x, -0.36, 0.1]))],
  motor1: motor, motor2: motor,
};
/** Sitios [x, z] de cada escuadrilla, buscados para que ni las barras ni las aeronaves se tapen a ninguna altura. */
const SITIOS: [number, number][][] = [[[-6.1, 0.4], [-3.3, 5.4], [-9, -2.7], [-11.2, 4.2]], [[6.1, -1.5], [5.3, -8.1], [10, 2], [11.1, -5.6]]];
/** Las partes del zepelín desde su centro: hacia el morro, arriba y hacia la cámara; y a qué altura de cada una van sus barras. */
const PARTES: Record<string, { p: Trio; barras: number }> = {
  zepelin: { p: [0, 0, 0], barras: 2.5 }, gondola: { p: [2.1, -1.85, 0.5], barras: -1 }, bombas: { p: [-1.7, -1.8, 0.5], barras: -1.1 }, motor1: { p: [2.6, -0.5, 1.9], barras: 1.3 }, motor2: { p: [-2.4, -0.5, 1.9], barras: 1.3 },
};
const CENTRO = v3(8, 1, -3.2), RUMBO_ZEPELIN = Math.PI + 0.22; // casi de costado, para que se distingan sus partes
/** Color de las motas que suelta quien tiene cada efecto. */
const ESTELAS: Partial<Record<Efecto, string>> = { veneno: '#7dff4a', quemadura: '#ff7a1f', furia: '#ff5a2a', egida: '#9fd0ff', marca: '#ff4a3a', provocacion: '#ff6a4a', brecha: '#c9a070', aturdimiento: '#ffe27a' };
const suave = (k: number) => k * k * (3 - 2 * k), azar = (a: number, b: number) => a + Math.random() * (b - a);
type Causa = Extract<Evento, { tipo: 'altura' }>['causa'];

export class Aeronave extends Combatiente {
  declare altura: Altura;
  readonly rumbo: number;
  /** Tamaño de la caja que responde al puntero. */
  readonly talla: V;
  private cuerpo: THREE.Group;
  private sitio: [number, number];
  private fase = azar(0, 6);
  /** Está haciendo una maniobra: no se mece. */
  private maniobra = false;
  /** El globo del zepelín arde desde que se queda sin góndolas. */
  ardiendo = false;

  private modelo = MODELOS[this.u.heroe.id];
  private helice?: THREE.Object3D;
  /** Por donde dispara: sus ametralladoras o la punta de la lanza. */
  private canon?: THREE.Object3D;
  /** Lo que mueve a quien la pilota y, si es una montura, su galope. */
  private vivos: THREE.AnimationMixer[] = [];
  /** Los de una montura, que dejan nubes donde pisan. */
  private cascos: THREE.Object3D[] = [];
  /** Lo que lleva en la mano en tierra quien pilota sentado: en vuelo no se ve. */
  private arma?: THREE.Object3D;

  constructor(u: Unidad, puesto: number, [nave, piloto]: Modelo[]) {
    const raiz = new THREE.Group(), cuerpo = new THREE.Group();
    if (nave) {
      nave.raiz.position.set(0, MODELOS[u.heroe.id].y, 0);
      nave.raiz.rotation.set(0, Math.PI / 2, 0); // los modelos avanzan hacia +z
      nave.raiz.scale.setScalar(MODELOS[u.heroe.id].escala);
      cuerpo.add(nave.raiz);
      piloto.raiz.position.set(0, 0, 0);
      piloto.raiz.rotation.set(0, 0, 0);
      piloto.raiz.scale.setScalar(1);
      piloto.raiz.visible = true;
      nave.raiz.getObjectByName('puesto')!.add(piloto.raiz);
    } else cuerpo.add(...FORMAS[u.heroe.id]());
    super(u, raiz.add(cuerpo), [0, 0]);
    this.cuerpo = cuerpo;
    this.helice = nave?.raiz.getObjectByName('helice');
    nave?.raiz.traverse((o) => { if (/_casco/.test(o.name)) this.cascos.push(o); });
    this.canon = nave?.raiz.getObjectByName('boca') ?? nave?.raiz.getObjectByName('punta_r');
    for (const { raiz: r, clips } of nave ? [nave, piloto] : []) {
      const clip = (n: string) => clips.find((c) => c.name === n), gesto = clip('galope') ?? clip('monta') ?? clip('pilota') ?? clip('reposo'); // quien no tiene postura a bordo va de pie
      if (!gesto) continue;
      const vivo = new THREE.AnimationMixer(r), accion = vivo.clipAction(gesto).play();
      this.vivos.push(vivo);
      if (gesto.name === 'pilota') {
        this.arma = r.getObjectByName('arma');
        accion.setLoop(THREE.LoopPingPong, Infinity).setEffectiveTimeScale(0.5);
      }
    }
    this.sitio = SITIOS[u.bando][puesto] ?? [0, 0];
    this.altura = u.altura!;
    this.casillas = !u.parte || u.parte === 'globo';
    this.rumbo = raiz.rotation.y = u.parte ? RUMBO_ZEPELIN : OBLICUA + (u.bando ? Math.PI : 0);
    if (u.parte) this.fase = 0; else raiz.scale.setScalar(0.92);
    this.talla = u.parte === 'globo' ? v3(9, 2.6, 2) : u.parte ? v3(2, 1.2, 1.2) : v3(2.6, 1.9, 2.6);
    this.anchoBarras = 3;
    raiz.position.copy(this.casa.copy(this.puesto(this.altura)));
  }
  /** Su sitio a una altura. */
  private puesto(a: Altura) {
    if (!this.u.parte) return v3(this.sitio[0], (a - 1) * 2.7 - 0.2, this.sitio[1]);
    const [x, y, z] = PARTES[this.u.heroe.id].p;
    // Baja menos que los demás en cada altura: es enorme y tiene que caber entero.
    return v3(x, y, -z).applyAxisAngle(v3(0, 1, 0), RUMBO_ZEPELIN).add(CENTRO).add(v3(0, (a - 1) * 2, 0));
  }

  pecho(alto = 1) { return this.raiz.position.clone().add(v3(0, (alto - 1) * 0.6, 0)); }
  /** De dónde salen sus disparos. */
  boca() { return this.canon?.getWorldPosition(v3()) ?? this.pecho().add(v3(Math.cos(this.raiz.rotation.y), -0.1, -Math.sin(this.raiz.rotation.y))); }
  /** Un punto de su casco, cada vez distinto, para que no den todos los disparos en el mismo. */
  blanco() { const k = this.u.parte === 'globo' ? 3 : 0.4; return this.pecho().add(v3(azar(-k, k), azar(-0.2, 0.3), 0.3)); }
  encajar(critico: boolean) {
    this.brillar('#fff', critico ? 0.5 : 0.25, 0.14);
    if (this.caido) return;
    soltar(this.pecho(), { color: '#4a4340', n: critico ? 9 : 5, fuerza: 1.1, sube: 0.6, vida: 1, tam: 0.3, hasta: 1, alfa: 0.4, humo: true, radio: 0.4 });
  }
  descansar() {}
  petrificar() {}
  levantarse() {}
  async volver() {}
  escudo(color = '#8fc4ff') { return burbuja(this.raiz.position, color, 1.1, 1.5, 1.8); }
  diana() { return alAire('MIRA', this.pecho(), '#ff4a3a', 3, 1.3, 0.9); }
  sincronizar() {
    if (this.caido) return;
    this.efectos = { ...this.u.efectos };
    this.ardiendo = this.u.parte === 'globo' && !this.u.puesto;
  }

  // ---- Maniobras ----

  /** Sube o baja a otra altura. En barrena cae dando vueltas. */
  async cambiar(a: Altura, causa: Causa) {
    const de = this.raiz.position.clone(), hasta = this.casa.copy(this.puesto(a)), baja = a < this.altura;
    this.altura = a;
    this.maniobra = true;
    await durante(causa === 'barrena' ? 0.8 : 0.6, (k) => {
      this.raiz.position.lerpVectors(de, hasta, suave(k));
      if (!this.u.parte) this.cuerpo.rotation.z = (baja ? -0.45 : 0.55) * (this.modelo?.cuelga ? 0.3 : 1) * Math.sin(k * Math.PI);
      if (causa === 'barrena') this.cuerpo.rotation[this.modelo?.cuelga ? 'y' : 'x'] = k * Math.PI * 4;
      if (causa === 'barrena') soltar(this.raiz.position, { color: '#4a4a52', n: 1, fuerza: 0.4, vida: 1, tam: 0.3, hasta: 1, alfa: 0.5, humo: true });
    });
    this.enderezar();
  }
  /** Cae sobre el rival, golpea al llegar y sale por debajo hasta su altura nueva. */
  async picar(rival: V, a: Altura, golpear: () => void) {
    const r = this.raiz, ida = r.position.clone(), hacia = rival.clone().sub(ida).setY(0).normalize(), vuelta = this.casa.copy(this.puesto(a));
    const alto = ida.clone().addScaledVector(hacia, -0.8).add(v3(0, 1.1, 0)), choque = rival.clone().addScaledVector(hacia, -1.4).add(v3(0, 0.55, 0.5));
    this.maniobra = true;
    r.rotation.y = Math.atan2(-hacia.z, hacia.x);
    await durante(0.32, (k) => { r.position.lerpVectors(ida, alto, suave(k)); this.cuerpo.rotation.z = 0.5 * k; });
    const cae = Math.atan2(alto.y - choque.y, Math.hypot(choque.x - alto.x, choque.z - alto.z));
    await durante(0.34, (k) => { r.position.lerpVectors(alto, choque, k * k); this.cuerpo.rotation.z = 0.5 + (-cae - 0.5) * Math.min(1, k * 2.5); });
    golpear();
    this.altura = a;
    const curva = new THREE.QuadraticBezierCurve3(choque, v3((choque.x + vuelta.x) / 2, Math.min(choque.y, vuelta.y) - 0.6, (choque.z + vuelta.z) / 2 + 3), vuelta);
    await durante(0.85, (k) => { curva.getPoint(suave(k), r.position); this.cuerpo.rotation.z = -cae * (1 - Math.min(1, k * 2)); this.cuerpo.rotation.x = Math.PI * 2 * suave(k); });
    r.rotation.y = this.rumbo;
    this.enderezar();
  }
  private enderezar() {
    this.cuerpo.rotation.set(0, 0, 0);
    this.maniobra = false;
  }
  /** Revienta y cae dando vueltas. El globo, que es enorme, arde antes de punta a punta. */
  async caer() {
    this.caido = this.maniobra = true;
    this.efectos = {};
    this.barras.visible = false;
    const enorme = this.u.parte === 'globo', p = this.pecho();
    const fuego = (q: V, k: number) => {
      soltar(q, { color: '#ff8a2a', n: 24 * k, fuerza: 3.4 * k, vida: 0.8, tam: 0.35, hasta: 0.05, radio: 0.5, freno: 3 });
      soltar(q, { color: '#2a2624', n: 10 * k, fuerza: 1.6, sube: 1.2, vida: 2, tam: 0.5, hasta: 2, alfa: 0.5, humo: true, radio: 0.6 });
    };
    if (enorme) await durante(1.4, () => { if (Math.random() < 0.3) fuego(p.clone().add(v3(azar(-4, 4), azar(-1, 1), 1.2)), 1); });
    void alAire('DESTELLO', p, '#ffb060', 0.8, enorme ? 9 : 4, 0.35);
    void fogonazo(p, '#ff9a40', 90, 0.6);
    fuego(p, enorme ? 3 : 1);
    const de = this.raiz.position.clone();
    await durante(enorme ? 1.8 : 1, (k) => {
      this.raiz.position.y = de.y - 14 * k * k;
      if (this.modelo?.cuelga) this.cuerpo.rotation.set(0, k * 5, k * 0.6);
      else this.cuerpo.rotation.set(enorme ? 0 : k * 9, 0, enorme ? k * 0.5 : -k);
      soltar(this.raiz.position, { color: '#33333a', n: 1, fuerza: 0.4, vida: 1.4, tam: 0.35, hasta: 1.2, alfa: 0.5, humo: true });
    });
    this.raiz.visible = false;
  }
  desplomarse() { return this.caer(); }

  // ---- Cada cuadro ----

  actualizar(dt: number, activo: boolean) {
    const t = mundo.t;
    if (!this.maniobra) {
      this.cuerpo.position.y = Math.sin(t * 1.7 + this.fase) * 0.09;
      if (!this.u.parte) this.cuerpo.rotation.z = Math.sin(t * 1.1 + this.fase) * 0.04;
    }
    this.helice?.rotateY(dt * 38);
    for (const v of this.vivos) v.update(dt);
    this.arma?.scale.setScalar(0.001);
    for (const p of this.cuerpo.children) {
      if (p.name === 'helice') p.rotation.x += dt * 25;
      else if (p.name === 'ala') p.rotation.x = Math.sin(t * 6 + this.fase) * -0.35 * Math.sign(p.position.z);
    }
    this.llevarBarras(this.raiz.position.y + (PARTES[this.u.heroe.id]?.barras ?? (this.modelo?.barras ?? 1.45)), activo);
    if (this.caido || (this.rastro -= dt) > 0) return;
    this.rastro = 0.13;
    if (this.cascos.length) soltar(this.cascos[Math.floor(Math.random() * this.cascos.length)].getWorldPosition(v3()), { color: '#e6f1ff', n: 2, fuerza: 0.2, vida: 0.9, tam: 0.16, hasta: 0.6, alfa: 0.4, humo: true, radio: 0.05 });
    const parte = this.vida / this.u.vidaMax, ancho = this.u.parte === 'globo' ? 3.5 : 0.3, en = () => this.pecho().add(v3(azar(-ancho, ancho), 0, 0.2));
    if (parte < 0.55) soltar(en(), { color: '#2f2a28', n: 1, fuerza: 0.15, sube: 1.1, vida: 2, tam: 0.3, hasta: 1.2, alfa: 0.45 * (1.2 - parte), humo: true, freno: 0.3, radio: 0.25 });
    if (parte < 0.3 || this.ardiendo) soltar(en(), { color: '#ff7a1f', n: 4, fuerza: 0.2, sube: 1.1, vida: 0.55, tam: 0.35, hasta: 0.04, radio: 0.4 });
    for (const [e, color] of Object.entries(ESTELAS)) if (this.efectos[e as Efecto]) soltar(this.pecho(), { color, n: 1, fuerza: 0.2, sube: 0.5, vida: 0.8, tam: 0.16, radio: 1 });
  }
  quitar() {
    super.quitar();
    for (const { propio } of this.mallas) propio.dispose();
  }
}
