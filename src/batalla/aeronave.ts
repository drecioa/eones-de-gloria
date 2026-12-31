// Las aeronaves. Vuelan sin moverse del sitio, a una de tres alturas. Las partes de un coloso son unidades que juntas lo forman: las del zepelín llevan cada una su modelo; las cabezas del dragón mueven los cuellos del que lleva su tronco.
import * as THREE from 'three';
import type { Altura } from '../reglas/aeronaves.ts';
import type { Efecto, Evento, Unidad } from '../reglas/combate.ts';
import { OBLICUA } from './cielo.ts';
import { Combatiente } from './combatiente.ts';
import { alAire, burbuja, fogonazo, soltar, v3 } from './efectos.ts';
import { durante, mundo } from './tiempo.ts';

type V = THREE.Vector3;
type Trio = [number, number, number];
/** Sus modelos en public/modelos/: el suyo y, si la pilota alguien, el de quien la pilota, que va en su hueso «puesto»; el tamaño, porque están en metros; a qué altura quedan su origen y sus barras; y si cuelga de un globo, que gira sobre sí en vez de dar volteretas. */
export const MODELOS: Record<string, { glb: string[]; escala: number; y: number; barras: number; cuelga?: boolean }> = {
  triplano: { glb: ['triplano', 'baronrojo'], escala: 0.5, y: 0, barras: 1.9 },
  globo: { glb: ['globo', 'lincoln'], escala: 0.49, y: -1.6, barras: 2.1, cuelga: true },
  sleipnir: { glb: ['sleipnir', 'odin'], escala: 0.78, y: -1.25, barras: 2.05 },
  nube: { glb: ['nube', 'wukong'], escala: 0.78, y: -0.4, barras: 1.85 },
  simurgh: { glb: ['simurgh', 'rostam'], escala: 0.64, y: -0.15, barras: 1.8 },
  planeador: { glb: ['planeador', 'abderraman'], escala: 0.7, y: -0.5, barras: 1.75 },
  carro: { glb: ['cabras', 'thor'], escala: 0.66, y: -1, barras: 1.8 },
  b17: { glb: ['b17', 'eisenhower'], escala: 0.46, y: 0, barras: 1.6 },
  zepelin: { glb: ['zepelin'], escala: 0.5, y: 0, barras: 2.5 },
  gondola: { glb: ['gondola', 'guillermo'], escala: 0.5, y: 0, barras: -1 },
  bombas: { glb: ['bombas'], escala: 0.5, y: 0, barras: -1.1 },
  motor1: { glb: ['motor'], escala: 0.5, y: 0, barras: 1.3 },
  motor2: { glb: ['motor'], escala: 0.5, y: 0, barras: 1.3 },
  zmey: { glb: ['zmey'], escala: 0.64, y: 0, barras: -3.7 },
  ...Object.fromEntries([1, 2, 3].map((n) => [`cabeza${n}`, { glb: ['zmey'], escala: 0.64, y: 0, barras: 1.4 }])),
};
interface Modelo { raiz: THREE.Object3D; clips: THREE.AnimationClip[] }
/** Sitios [x, z] de cada escuadrilla, buscados para que ni las barras ni las aeronaves se tapen a ninguna altura. */
const SITIOS: [number, number][][] = [[[-6.1, 0.4], [-3.3, 5.4], [-9, -2.7], [-11.2, 4.2]], [[6.1, -1.5], [5.3, -8.1], [10, 2], [11.1, -5.6]]];
/** Las partes de cada coloso desde su centro: hacia el morro, arriba y hacia la cámara. */
const PARTES: Record<string, Trio> = { zepelin: [0, 0, 0], gondola: [2.1, -1.85, 0.5], bombas: [-1.7, -1.8, 0.5], motor1: [2.6, -0.5, 1.9], motor2: [-2.4, -0.5, 1.9],
  zmey: [0, 0, 0], cabeza1: [4, -2.4, 0.75], cabeza2: [4.75, 0.3, 0.25], cabeza3: [3.6, 2.85, -0.4] };
const ZEPELIN = { centro: v3(8, 1, -3.2), rumbo: Math.PI + 0.22 }, DRAGON = { centro: v3(9.8, 0, -3.8), rumbo: Math.PI + 0.3 }; // casi de costado, para que se distingan sus partes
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
  private helices: THREE.Object3D[] = [];
  /** Por donde dispara: sus ametralladoras o la punta de la lanza. */
  private canon?: THREE.Object3D;
  /** Lo que mueve a quien la pilota y, si es una montura, su galope o su aleteo. */
  private vivos: THREE.AnimationMixer[] = [];
  /** De dónde salen nubes: los cascos de una montura o los jirones de la nube voladora. */
  private estelas: THREE.Object3D[] = [];
  /** Lo que lleva en la mano en tierra quien pilota sentado: en vuelo no se ve. */
  private arma?: THREE.Object3D;

  /** Solo en las cabezas del dragón: el arranque de su cuello, que al cortarlo encoge hasta el muñón, y la mandíbula. */
  private cuello?: THREE.Object3D;
  private mandibula?: THREE.Object3D;
  private corte = 1;
  private boqueada = 0;
  private coloso = /cabeza|tronco/.test(this.u.parte ?? '') ? DRAGON : ZEPELIN;

  constructor(u: Unidad, puesto: number, nave: Modelo, piloto?: Modelo) {
    const raiz = new THREE.Group(), cuerpo = new THREE.Group();
    nave.raiz.position.set(0, MODELOS[u.heroe.id].y, 0);
    nave.raiz.rotation.set(0, Math.PI / 2, 0); // los modelos avanzan hacia +z
    nave.raiz.scale.setScalar(MODELOS[u.heroe.id].escala);
    if (u.parte !== 'cabeza') cuerpo.add(nave.raiz);
    if (piloto) {
      piloto.raiz.position.set(0, 0, 0);
      piloto.raiz.rotation.set(0, 0, 0);
      piloto.raiz.scale.setScalar(1);
      piloto.raiz.visible = true;
      nave.raiz.getObjectByName('puesto')!.add(piloto.raiz);
    }
    super(u, raiz.add(cuerpo), [0, 0]);
    this.cuerpo = cuerpo;
    nave.raiz.traverse((o) => { if (/_casco|^estela/.test(o.name)) this.estelas.push(o); if (o.name.startsWith('helice')) this.helices.push(o); });
    if (u.parte === 'cabeza') {
      const n = u.heroe.id.at(-1);
      this.cuello = nave.raiz.getObjectByName(`cuello${n}_1`);
      this.mandibula = nave.raiz.getObjectByName(`mandibula${n}`);
      this.canon = nave.raiz.getObjectByName(`boca${n}`);
    } else this.canon = nave.raiz.getObjectByName('boca') ?? nave.raiz.getObjectByName('punta_r');
    for (const { raiz: r, clips } of this.cuello ? [] : piloto ? [nave, piloto] : [nave]) {
      const clip = (n: string) => clips.find((c) => c.name === n), gesto = clip('galope') ?? clip('aleteo') ?? clip('monta') ?? clip('pilota') ?? clip('reposo'); // quien no tiene postura a bordo va de pie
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
    this.casillas = !u.parte || u.parte === 'globo' || u.parte === 'cabeza';
    this.rumbo = raiz.rotation.y = u.parte ? this.coloso.rumbo : OBLICUA + (u.bando ? Math.PI : 0);
    if (u.parte) this.fase = 0; else raiz.scale.setScalar(0.92);
    this.talla = u.parte === 'globo' ? v3(9, 2.6, 2) : u.parte === 'tronco' ? v3(4, 3, 3) : u.parte ? v3(2, 1.2, 1.2) : v3(2.6, 1.9, 2.6);
    this.anchoBarras = 3;
    raiz.position.copy(this.casa.copy(this.puesto(this.altura)));
  }
  /** Su sitio a una altura. */
  private puesto(a: Altura) {
    if (!this.u.parte) return v3(this.sitio[0], (a - 1) * 2.7 - 0.2, this.sitio[1]);
    const [x, y, z] = PARTES[this.u.heroe.id];
    // El zepelín baja menos que los demás en cada altura: es enorme y tiene que caber entero. El dragón no se mueve: cada cabeza está ya a la suya.
    return v3(x, y, -z).applyAxisAngle(v3(0, 1, 0), this.coloso.rumbo).add(this.coloso.centro).add(v3(0, this.coloso === DRAGON ? 0 : (a - 1) * 2, 0));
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
  /** Rebrota una cabeza del dragón. */
  levantarse() {
    this.caido = false;
    this.barras.visible = true;
    void durante(0.9, (k) => { this.corte = suave(k); });
  }
  /** El dragón abre la boca y echa el cuello adelante. */
  rugir() { void durante(0.9, (k) => { this.boqueada = Math.sin(Math.PI * Math.min(1, k * 1.6) ** 0.6); }).then(() => { this.boqueada = 0; }); }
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
      if (!this.u.parte) this.cuerpo.rotation.z = (baja ? -0.45 : 0.55) * (this.modelo.cuelga ? 0.3 : 1) * Math.sin(k * Math.PI);
      if (causa === 'barrena') this.cuerpo.rotation[this.modelo.cuelga ? 'y' : 'x'] = k * Math.PI * 4;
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
  /** Revienta y cae dando vueltas. El globo y el dragón, que son enormes, arden antes de punta a punta. Una cabeza cortada se deshace en fuego hasta el muñón. */
  async caer() {
    this.caido = this.maniobra = true;
    this.efectos = {};
    this.barras.visible = false;
    const enorme = this.u.parte === 'globo' || this.u.parte === 'tronco', p = this.pecho();
    const fuego = (q: V, k: number) => {
      soltar(q, { color: '#ff8a2a', n: 24 * k, fuerza: 3.4 * k, vida: 0.8, tam: 0.35, hasta: 0.05, radio: 0.5, freno: 3 });
      soltar(q, { color: '#2a2624', n: 10 * k, fuerza: 1.6, sube: 1.2, vida: 2, tam: 0.5, hasta: 2, alfa: 0.5, humo: true, radio: 0.6 });
    };
    if (this.cuello) {
      fuego(p, 0.8);
      await durante(0.7, (k) => {
        this.corte = Math.max(0.001, 1 - k);
        soltar(this.boca(), { color: '#ff7a1f', n: 5, fuerza: 1, vida: 0.7, tam: 0.35, hasta: 0.05, radio: 0.4 });
        soltar(this.boca(), { color: '#2a2624', n: 2, fuerza: 0.6, sube: 1, vida: 1.4, tam: 0.35, hasta: 1.2, alfa: 0.5, humo: true, radio: 0.4 });
      });
      return;
    }
    if (enorme) await durante(1.4, () => { if (Math.random() < 0.3) fuego(p.clone().add(v3(azar(-4, 4), azar(-1, 1), 1.2)), 1); });
    void alAire('DESTELLO', p, '#ffb060', 0.8, enorme ? 9 : 4, 0.35);
    void fogonazo(p, '#ff9a40', 90, 0.6);
    fuego(p, enorme ? 3 : 1);
    const de = this.raiz.position.clone();
    await durante(enorme ? 1.8 : 1, (k) => {
      this.raiz.position.y = de.y - 14 * k * k;
      if (this.modelo.cuelga) this.cuerpo.rotation.set(0, k * 5, k * 0.6);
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
    for (const h of this.helices) h.rotateY(dt * 38);
    for (const v of this.vivos) v.update(dt);
    this.arma?.scale.setScalar(0.001);
    // Detrás de los vivos del tronco, que va antes en la lista: el cuello suma su gesto al vaivén.
    if (this.cuello) {
      this.cuello.scale.setScalar(this.corte);
      this.cuello.rotateX(-0.22 * this.boqueada);
      this.mandibula!.rotation.x = 0.45 * this.boqueada;
    }
    this.llevarBarras(this.raiz.position.y + this.modelo.barras, activo);
    if (this.caido || (this.rastro -= dt) > 0) return;
    this.rastro = 0.13;
    if (this.estelas.length) soltar(this.estelas[Math.floor(Math.random() * this.estelas.length)].getWorldPosition(v3()), { color: '#e6f1ff', n: 2, fuerza: 0.2, vida: 0.9, tam: 0.16, hasta: 0.6, alfa: 0.4, humo: true, radio: 0.05 });
    const parte = this.vida / this.u.vidaMax, globo = this.u.parte === 'globo', k = globo ? 2.2 : 1, en = () => this.pecho().add(globo ? v3(azar(-3.5, 3.5), azar(-0.8, 0.8), 1.9) : v3(azar(-0.3, 0.3), 0, 0.2)); // las llamas del globo, por fuera de la lona
    if (parte < 0.55) soltar(en(), { color: '#2f2a28', n: 1, fuerza: 0.15, sube: 1.1, vida: 2, tam: 0.3 * k, hasta: 1.2 * k, alfa: 0.45 * (1.2 - parte), humo: true, freno: 0.3, radio: 0.25 });
    if (parte < 0.3 || this.ardiendo) soltar(en(), { color: '#ff7a1f', n: 4 * k, fuerza: 0.2 * k, sube: 1.1, vida: 0.55 * k, tam: 0.35 * k, hasta: 0.04, radio: 0.4 });
    for (const [e, color] of Object.entries(ESTELAS)) if (this.efectos[e as Efecto]) soltar(this.pecho(), { color, n: 1, fuerza: 0.2, sube: 0.5, vida: 0.8, tam: 0.16, radio: 1 });
  }
  quitar() {
    super.quitar();
    for (const { propio } of this.mallas) propio.dispose();
  }
}
