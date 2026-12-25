// Un personaje en el campo: modelo, animaciones, carrera, barras y estados que se ven en el cuerpo.
import * as THREE from 'three';
import { iconoEfecto } from '../../src/arte/iconos.ts';
import type { Efecto, Unidad } from '../../src/reglas/combate.ts';
import { Capa } from './capa.ts';
import { alAire, burbuja, estela, polvo, soltar, subir, v3 } from './efectos.ts';
import { camera, lejos, renderer, scene } from './escenario.ts';
import { cadaCuadro, calma, durante, espera, mundo } from './tiempo.ts';

const FUNDIDO = 0.15; // segundos de mezcla entre animaciones
const VELOCIDAD = 5.2; // metros por segundo al correr: la misma RAPIDEZ de animar.py, para que los pies no patinen

export interface Ficha {
  /** Sitio en el suelo [x, z]; están escalonados para que nadie tape a nadie desde la cámara. */
  puesto: [number, number];
  /** Distancia al rival desde la que ataca cuerpo a cuerpo; depende de lo que mida el arma. Sin ella, ataca desde su sitio. */
  alcance?: number;
  /** Altura de las barras, para los que llevan sombrero u orejas. */
  alto?: number;
}

export const EFECTOS: Record<Efecto, string> = {
  provocacion: 'Provoca', aturdimiento: 'Aturdido', veneno: 'Veneno', brecha: 'Brecha', egida: 'Égida', furia: 'Furia', marca: 'Marca', sigilo: 'Sigilo', frenesi: 'Frenesí',
};
const iconos = Object.fromEntries(Object.keys(EFECTOS).map((e) => {
  const i = new Image();
  i.src = iconoEfecto(e as Efecto);
  return [e, i];
})) as Record<Efecto, HTMLImageElement>;
export const colorVida = (parte: number) => (parte > 0.5 ? '#6fcf6f' : parte > 0.25 ? '#e8c547' : '#e0604f');

const capa = document.querySelector<HTMLElement>('#numeros')!;
const en = v3();

export class Luchador {
  readonly u: Unidad;
  readonly raiz: THREE.Object3D;
  readonly ficha: Ficha;
  readonly casa: THREE.Vector3;
  readonly giro: number;
  /** Lo que enseñan las barras. Va por detrás de las reglas, que resuelven la acción entera de golpe. */
  vida: number;
  proteccion: number;
  efectos: Partial<Record<Efecto, number>> = {};
  petrificado = false;
  /** Lo que marcarán las barras cuando terminen de moverse. */
  meta: { vida: number; proteccion: number };
  caido = false;
  /** La barra de turno la última vez que se miró, para avisar de lo que gana o pierde. */
  barra = 0;
  /** Número de la habilidad que está usando, como en las reglas. */
  habilidad = 0;
  private mezclador: THREE.AnimationMixer;
  private acciones: Record<string, THREE.AnimationAction>;
  private actual: THREE.AnimationAction;
  private mallas: { o: THREE.Mesh; propio: THREE.MeshStandardMaterial; piedra?: THREE.MeshStandardMaterial }[] = [];
  private huesos: Record<string, THREE.Object3D> = {};
  private lienzo = document.createElement('canvas');
  private capa: Capa | null;
  private textura = new THREE.CanvasTexture(this.lienzo);
  private barras = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.textura, depthTest: false, fog: false, toneMapped: false }));
  private pintado = '';
  private rastro = 0;

  constructor(u: Unidad, raiz: THREE.Object3D, clips: THREE.AnimationClip[], ficha: Ficha) {
    this.u = u;
    this.raiz = raiz;
    this.ficha = ficha;
    this.casa = v3(ficha.puesto[0], 0, ficha.puesto[1]);
    this.giro = u.bando ? -Math.PI / 2 : Math.PI / 2;
    this.vida = u.vida;
    this.proteccion = u.proteccion;
    this.meta = { vida: u.vida, proteccion: u.proteccion };
    raiz.position.copy(this.casa);
    raiz.rotation.y = this.giro;
    raiz.traverse((o) => {
      this.huesos[o.name] ??= o;
      if (!(o instanceof THREE.Mesh)) return;
      o.castShadow = o.receiveShadow = true;
      o.frustumCulled = false; // la caja de reposo no cubre la estocada
      this.mallas.push({ o, propio: o.material });
    });
    this.capa = Capa.de(raiz);
    this.mezclador = new THREE.AnimationMixer(raiz);
    this.acciones = Object.fromEntries(clips.map((c) => [c.name, this.mezclador.clipAction(c)]));
    for (const [n, a] of Object.entries(this.acciones)) if (!['reposo', 'carrera', 'aturdido', 'victoria'].includes(n)) a.setLoop(THREE.LoopOnce, 1).clampWhenFinished = true;
    this.actual = this.acciones.reposo.play();
    this.actual.time = Math.random() * 4; // que no respiren todos a la vez
    this.mezclador.addEventListener('finished', () => this.descansar());
    this.lienzo.width = 256;
    this.lienzo.height = 116;
    this.textura.colorSpace = THREE.SRGBColorSpace;
    this.barras.renderOrder = 8;
    scene.add(raiz, this.barras);
  }

  // ---- Movimiento ----

  /** `desde` son los segundos de la animación que se salta. */
  animar(nombre: string, desde = 0) {
    const nueva = this.acciones[nombre], anterior = this.actual;
    if (nueva === anterior && nueva.loop === THREE.LoopRepeat) return;
    nueva.reset().play().time = desde;
    if (nueva !== anterior) anterior.crossFadeTo(nueva, FUNDIDO, false);
    this.actual = nueva;
  }
  /** Vuelve a la postura que le toca según su estado. */
  descansar() {
    if (!this.caido) this.animar(this.efectos.aturdimiento && !this.petrificado ? 'aturdido' : 'reposo');
  }
  duracion(nombre: string) { return this.acciones[nombre].getClip().duration; }
  /** Sitio de un hueso en el mundo. `punta_r` y `punta_l` son las puntas de lo que lleva en cada mano. */
  hueso(nombre: string) { return this.huesos[nombre].getWorldPosition(v3()); }
  pecho(alto = 1.2) { return v3(this.raiz.position.x, alto, this.raiz.position.z); }
  /** Tamaño del arma: casi 0 cuando vuela lejos de la mano (Thor y Zeus) y más de 1 cuando crece (Wukong). */
  arma(escala: number) { this.huesos.arma?.scale.setScalar(escala); }
  private girar(angulo: number, dt: number) {
    const d = angulo - this.raiz.rotation.y;
    this.raiz.rotation.y += Math.atan2(Math.sin(d), Math.cos(d)) * (1 - Math.exp(-14 * dt));
  }
  mirar(p: THREE.Vector3) {
    let t = 0;
    return cadaCuadro((dt) => { this.girar(Math.atan2(p.x - this.raiz.position.x, p.z - this.raiz.position.z), dt); return (t += dt) > 0.3; });
  }
  /** Corre hacia un punto hasta quedarse a `distancia` metros. */
  async correr(meta: THREE.Vector3, distancia: number) {
    if (this.raiz.position.distanceTo(meta) <= distancia + 0.05) return;
    this.animar('carrera');
    let pisada = 0;
    await cadaCuadro((dt) => {
      const hacia = meta.clone().sub(this.raiz.position), falta = hacia.length() - distancia, paso = VELOCIDAD * dt;
      this.girar(Math.atan2(hacia.x, hacia.z), dt);
      this.raiz.position.addScaledVector(hacia.normalize(), Math.min(falta, paso));
      if ((pisada += dt) > 0.28) { pisada = 0; polvo(this.raiz.position, 2, 0.6); }
      return falta <= paso;
    });
  }
  async volver() {
    if (this.caido) return;
    if (this.raiz.position.distanceTo(this.casa) > 0.05) await this.correr(this.casa, 0);
    this.descansar();
    await cadaCuadro((dt) => { this.girar(this.giro, dt); return Math.abs(Math.sin((this.raiz.rotation.y - this.giro) / 2)) < 0.02; });
  }
  /** Estela del arma durante unos segundos. `parte` es lo que ocupa la hoja desde la punta hacia la mano. */
  blandir(mano: 'r' | 'l', color: string, dura: number, parte = 0.6) {
    return estela(() => { const p = this.hueso(`punta_${mano}`); return [p, p.clone().lerp(this.hueso(`hand_${mano}`), parte)]; }, color, dura);
  }

  // ---- Lo que le pasa ----

  private brillar(color: string, fuerza: number, dura: number) {
    if (calma) return;
    void durante(dura, (k) => { for (const { propio } of this.mallas) propio.emissive.set(color).multiplyScalar(fuerza * (1 - k)); });
  }
  encajar(critico: boolean) {
    this.brillar('#fff', critico ? 0.9 : 0.5, 0.14);
    if (!this.caido && !this.petrificado) this.animar('golpe');
  }
  bañar(color: string) { this.brillar(color, 0.14, 0.8); }
  petrificar(si: boolean) {
    if (si === this.petrificado) return;
    this.petrificado = si;
    this.mezclador.timeScale = si ? 0 : 1;
    for (const m of this.mallas) {
      if (!m.piedra) {
        m.piedra = m.propio.clone();
        Object.assign(m.piedra, { map: null, metalnessMap: null, roughnessMap: null, metalness: 0, roughness: 0.95 });
        m.piedra.color.set('#6b6c66');
        m.piedra.emissive.set(0); // la copia puede hacerse en pleno destello del golpe
      }
      m.o.material = si ? m.piedra : m.propio;
    }
    if (!si) soltar(this.pecho(), { color: '#8d8f86', n: 26, fuerza: 2.4, vida: 0.8, tam: 0.12, hasta: 0.05, peso: 7, humo: true, radio: 0.5, alfa: 0.9 });
    this.descansar();
  }
  /** Cae y se deshace en luz. */
  async caer() {
    void espera(1.1).then(() => polvo(this.raiz.position, 12, 2));
    await this.desplomarse();
    await espera(0.4);
    for (const { o, propio } of this.mallas) { propio.alphaHash = propio.needsUpdate = true; o.castShadow = false; }
    let motas = 0;
    await durante(1.3, (k) => {
      for (const { propio } of this.mallas) propio.opacity = 1 - k;
      if (k > motas) { motas += 0.08; subir(this.raiz.position, '#ffd98a', 5, 0.7); }
    });
    this.raiz.visible = this.barras.visible = false;
  }
  /** Cae, pero va a volver a la vida. */
  desplomarse() {
    this.petrificar(false);
    this.caido = true;
    this.efectos = {};
    this.animar('derrota');
    return espera(1.4);
  }
  levantarse() {
    this.caido = false;
    this.descansar();
  }
  /** Un número o un aviso que sube y se apaga. */
  flotar(texto: string, color: string, clase = '') {
    en.copy(this.barras.position).project(camera);
    const s = document.createElement('span');
    s.textContent = texto;
    s.className = clase;
    // Los avisos seguidos se separan para que no se tapen.
    const fila = [...capa.children].filter((x) => (x as HTMLElement).dataset.u === String(this.u.n)).length;
    s.dataset.u = String(this.u.n);
    s.style.cssText = `left:${(en.x + 1) * 50}%;top:calc(${(1 - en.y) * 50}% - 1.6rem + ${fila % 4} * 1.35rem);color:${color}`;
    s.addEventListener('animationend', () => s.remove());
    capa.append(s);
  }
  ponerVida(vida = this.meta.vida, proteccion = this.meta.proteccion) {
    const v = this.vida, p = this.proteccion, meta = (this.meta = { vida, proteccion });
    void durante(0.25, (k) => { if (meta === this.meta) { this.vida = v + (vida - v) * k; this.proteccion = p + (proteccion - p) * k; } });
  }

  // ---- Cada cuadro ----

  actualizar(dt: number, activo: boolean) {
    this.mezclador.update(dt);
    if (!this.petrificado) this.capa?.actualizar(dt);
    this.barras.position.set(this.raiz.position.x, this.ficha.alto ?? 2.2, this.raiz.position.z);
    const ancho = 1.25 * lejos ** 0.35; // en vertical la cámara se aleja y las barras deben seguir leyéndose
    this.barras.scale.set(ancho, (ancho * 116) / 256, 1);
    this.pintarBarras(activo ? 1 : Math.max(0, Math.min(1, this.u.barra / 100)));
    if (this.caido || (this.rastro -= dt) > 0) return;
    this.rastro = 0.13;
    const p = this.raiz.position, e = this.efectos;
    if (e.veneno) soltar(this.pecho(1), { color: '#7dff4a', n: 1, fuerza: 0.2, sube: 0.7, vida: 0.9, tam: 0.1, radio: 0.45 });
    if (e.furia) subir(p, '#ff6a2a', 2, 0.4, 0.7, 0.1);
    if (e.frenesi) subir(p, '#7fb4ff', 1 + Math.floor(e.frenesi / 2), 0.4, 0.8, 0.09);
    if (e.egida) soltar(this.pecho(1.1), { color: '#9fd0ff', n: 1, fuerza: 0.05, vida: 0.7, tam: 0.07, radio: 0.7 });
    if (e.brecha) soltar(this.pecho(1.1), { color: '#c9b9a0', n: 1, fuerza: 0.3, vida: 0.6, tam: 0.05, peso: 3, radio: 0.4 });
    if (e.aturdimiento && !this.petrificado) {
      const cabeza = this.hueso('head');
      for (const i of [0, 1, 2]) { const a = mundo.t * 4 + (i * 6.283) / 3; soltar(cabeza.clone().add(v3(Math.cos(a) * 0.3, 0.32, Math.sin(a) * 0.3)), { color: '#ffe27a', n: 1, fuerza: 0, vida: 0.3, tam: 0.14, radio: 0 }); }
    }
  }
  private pintarBarras(turno: number) {
    const { u } = this, activos = (Object.keys(EFECTOS) as Efecto[]).filter((e) => this.efectos[e]);
    const parte = this.vida / u.vidaMax, prot = u.proteccionMax ? this.proteccion / u.proteccionMax : 0;
    const clave = [Math.round(parte * 300), Math.round(prot * 300), Math.round(turno * 100), activos.map((e) => e + this.efectos[e])].join();
    if (clave === this.pintado) return; // subir la textura cuesta: solo cuando cambia algo
    this.pintado = clave;
    const g = this.lienzo.getContext('2d')!;
    g.clearRect(0, 0, 256, 116);
    activos.forEach((e, i) => {
      const x = 128 + (i - activos.length / 2) * 58;
      g.drawImage(iconos[e], x, 1, 54, 54);
      g.font = 'bold 30px system-ui, sans-serif';
      g.lineWidth = 6;
      g.strokeStyle = '#15131f';
      g.fillStyle = '#fff';
      const n = String(this.efectos[e]);
      g.strokeText(n, x + 34, 56);
      g.fillText(n, x + 34, 56);
    });
    g.fillStyle = '#0c0c12e6';
    g.fillRect(4, 64, 248, 50);
    const barra = (y: number, alto: number, k: number, color: string) => { g.fillStyle = color; g.fillRect(8, y, 240 * Math.max(0, Math.min(1, k)), alto); };
    barra(68, 11, prot, '#d5e2f2');
    barra(82, 18, parte, colorVida(parte));
    barra(104, 6, turno, u.bando ? '#ff9a5c' : '#58b4ff');
    this.textura.needsUpdate = true;
  }
  /** Copia el estado de las reglas al acabar cada acción: efectos que caducan y barras. */
  sincronizar(petrificador: boolean) {
    if (this.caido) return;
    this.efectos = { ...this.u.efectos };
    if (!this.efectos.aturdimiento) this.petrificar(false);
    else if (petrificador) this.petrificar(true);
    if (this.actual === this.acciones.reposo || this.actual === this.acciones.aturdido) this.descansar();
  }
  escudo(color = '#8fc4ff') { return burbuja(this.raiz.position, color, 0.9, (this.ficha.alto ?? 2.1) / 1.8); }
  diana() { return alAire('MIRA', this.pecho(1.3), '#ff4a3a', 2.2, 0.8, 0.8); }

  /** Compila las dos versiones de sus materiales, la normal y la que se deshace, para que la primera baja no dé un tirón. */
  async calentar() {
    for (const { propio } of this.mallas) propio.alphaHash = propio.needsUpdate = true;
    await renderer.compileAsync(this.raiz, camera, scene);
    for (const { propio } of this.mallas) { propio.alphaHash = false; propio.needsUpdate = true; }
  }
  /** Sale del campo y deja su modelo como nuevo para la batalla siguiente. */
  quitar() {
    this.petrificar(false);
    this.mezclador.stopAllAction();
    this.textura.dispose();
    this.arma(1);
    this.raiz.visible = true;
    for (const { o, propio } of this.mallas) { Object.assign(propio, { alphaHash: false, opacity: 1, needsUpdate: true }); propio.emissive.set(0); o.castShadow = true; }
    scene.remove(this.raiz, this.barras);
  }
}
