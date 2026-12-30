// Lo que comparten personajes y barcos: vida, barras, efectos y números que suben.
import * as THREE from 'three';
import { iconoEfecto } from '../arte/iconos.ts';
import type { Altura } from '../reglas/aeronaves.ts';
import type { Efecto, Unidad } from '../reglas/combate.ts';
import { v3 } from './efectos.ts';
import { camera, lejos, renderer, scene } from './escenario.ts';
import { calma, durante } from './tiempo.ts';

export const EFECTOS: Record<Efecto, string> = {
  provocacion: 'Provoca', aturdimiento: 'Aturdido', veneno: 'Veneno', brecha: 'Brecha', egida: 'Égida', furia: 'Furia', marca: 'Marca', sigilo: 'Sigilo', frenesi: 'Frenesí',
  celeridad: 'Celeridad', regeneracion: 'Regeneración', acierto: 'Acierto', represalia: 'Represalia', presagio: 'Presagio', bendicion: 'Bendición',
  lentitud: 'Lentitud', debilidad: 'Debilidad', silencio: 'Silencio', herida: 'Herida', maldicion: 'Maldición', miedo: 'Miedo', quemadura: 'Quemadura', condena: 'Condena', sangrado: 'Sangrado',
};
const iconos = Object.fromEntries(Object.keys(EFECTOS).map((e) => {
  const i = new Image();
  i.src = iconoEfecto(e as Efecto);
  return [e, i];
})) as Record<Efecto, HTMLImageElement>;
/** Puntos de vida o de protección que vale cada segmento de las barras: más segmentos, más aguante. */
const SEGMENTO = 250;
export const colorVida = (parte: number) => (parte > 0.5 ? '#6fcf6f' : parte > 0.25 ? '#e8c547' : '#e0604f');

const capa = document.querySelector<HTMLElement>('#numeros')!;
const en = v3();

export abstract class Combatiente {
  readonly u: Unidad;
  readonly raiz: THREE.Object3D;
  readonly casa: THREE.Vector3;
  /** Lo que enseñan las barras. Va por detrás de las reglas, que resuelven la acción entera de golpe. */
  vida: number;
  proteccion: number;
  efectos: Partial<Record<Efecto, number>> = {};
  petrificado = false;
  /** Lo que marcarán las barras cuando terminen de moverse. */
  meta: { vida: number; proteccion: number };
  caido = false;
  /** El medidor de turno la última vez que se miró, para avisar de lo que gana o pierde. */
  barra = 0;
  protected mallas: { o: THREE.Mesh; propio: THREE.MeshStandardMaterial; /** Color de `propio` y si se mezcla con lo de detrás (el pelo, por ejemplo), como vienen en el modelo. */ tono: THREE.Color; mezcla: boolean; piedra?: THREE.MeshStandardMaterial }[] = [];
  /** Altura a la que se ve volar a una aeronave: la enseñan tres casillas junto a sus barras. Las góndolas y los motores del zepelín van con la del globo. */
  altura?: Altura;
  casillas = false;
  /** La altura que va a bombardear el zepelín: su casilla sale en rojo. */
  bombas: Altura | null = null;
  /** Texto corto sobre las barras y su color: por cuánto multiplica el daño la altura. */
  aviso: [texto: string, color: string] | null = null;
  private lienzo = document.createElement('canvas');
  private textura = new THREE.CanvasTexture(this.lienzo);
  readonly barras = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.textura, depthTest: false, fog: false, toneMapped: false }));
  private pintado = '';
  protected rastro = 0;

  constructor(u: Unidad, raiz: THREE.Object3D, puesto: [number, number]) {
    this.u = u;
    this.raiz = raiz;
    this.casa = v3(puesto[0], 0, puesto[1]);
    this.vida = u.vida;
    this.proteccion = u.proteccion;
    this.meta = { vida: u.vida, proteccion: u.proteccion };
    raiz.position.copy(this.casa);
    raiz.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      o.castShadow = o.receiveShadow = true;
      o.frustumCulled = false; // la caja de reposo no cubre la estocada
      this.mallas.push({ o, propio: o.material, tono: o.material.color.clone(), mezcla: o.material.transparent });
    });
    this.lienzo.width = 256;
    this.lienzo.height = 116;
    this.textura.colorSpace = THREE.SRGBColorSpace;
    this.barras.renderOrder = 8;
    scene.add(raiz, this.barras);
  }

  abstract pecho(alto?: number): THREE.Vector3;
  /** `hacia` es la dirección del golpe, para quien retrocede al recibirlo. */
  abstract encajar(critico: boolean, hacia?: THREE.Vector3): void;
  abstract descansar(): void;
  abstract petrificar(si: boolean): void;
  abstract caer(): Promise<void>;
  abstract desplomarse(): Promise<void>;
  abstract levantarse(): void;
  abstract volver(): Promise<void>;
  abstract escudo(color?: string): Promise<void>;
  abstract diana(): Promise<void>;
  abstract actualizar(dt: number, activo: boolean): void;
  abstract sincronizar(petrificador: boolean): void;

  protected brillar(color: string, fuerza: number, dura: number) {
    if (calma) return;
    void durante(dura, (k) => { for (const { propio } of this.mallas) propio.emissive.set(color).multiplyScalar(fuerza * (1 - k)); });
  }
  bañar(color: string) { this.brillar(color, 0.14, 0.8); }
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
  /** Lleva las barras encima de la unidad y las repinta si ha cambiado algo. */
  protected llevarBarras(alto: number, activo: boolean) {
    this.barras.position.set(this.raiz.position.x, alto, this.raiz.position.z);
    const ancho = this.anchoBarras * lejos ** 0.35; // en vertical la cámara se aleja y las barras deben seguir leyéndose
    this.barras.scale.set(ancho, (ancho * 116) / 256, 1);
    this.pintarBarras(activo ? 1 : Math.max(0, Math.min(1, this.u.barra / 100)));
  }
  protected anchoBarras = 1.25;
  private pintarBarras(turno: number) {
    const { u } = this, activos = (Object.keys(EFECTOS) as Efecto[]).filter((e) => this.efectos[e]);
    const parte = this.vida / u.vidaMax, prot = u.proteccionMax ? this.proteccion / u.proteccionMax : 0;
    const clave = [Math.round(parte * 300), Math.round(prot * 300), u.proteccionMax, Math.round(turno * 100), this.casillas && this.altura, this.bombas, this.aviso, activos.map((e) => e + this.efectos[e])].join();
    if (clave === this.pintado) return; // subir la textura cuesta: solo cuando cambia algo
    this.pintado = clave;
    const g = this.lienzo.getContext('2d')!;
    g.clearRect(0, 0, 256, 116);
    // A partir de cinco encogen, para que quepan todos.
    const hueco = this.aviso ? 150 : 252, lado = Math.min(54, hueco / activos.length - 2);
    activos.forEach((e, i) => {
      const x = 254 - hueco / 2 + (i - activos.length / 2) * (lado + 4 * (lado / 54)), y = 55 - lado;
      g.drawImage(iconos[e], x, y, lado, lado);
      g.font = `bold ${Math.max(22, lado * 0.55)}px system-ui, sans-serif`;
      g.lineWidth = 6;
      g.strokeStyle = '#15131f';
      g.fillStyle = '#fff';
      const n = String(this.efectos[e]);
      g.strokeText(n, x + lado * 0.63, 56);
      g.fillText(n, x + lado * 0.63, 56);
    });
    if (this.aviso) {
      g.font = 'bold 33px system-ui, sans-serif';
      g.lineWidth = 7;
      g.strokeStyle = '#0c0c12';
      g.fillStyle = this.aviso[1];
      g.strokeText(this.aviso[0], 4, 50);
      g.fillText(this.aviso[0], 4, 50);
    }
    g.fillStyle = '#0c0c12e6';
    const insignia = u.puesto === 'insignia'; // no se le puede atacar: solo enseña su turno
    const techo = insignia ? 98 : u.proteccionMax ? 64 : 78; // sin protección, su barra sobra
    const izq = this.casillas ? 36 : 4, largo = 244 - izq;
    if (this.casillas) for (const a of [0, 1, 2]) {
      const y = 99 - a * 18;
      g.fillStyle = '#0c0c12e6';
      g.fillRect(4, y - 2, 30, 17);
      g.fillStyle = a === this.altura ? '#ffd24a' : a === this.bombas ? '#ff3a2a' : '#5a6480';
      g.fillRect(7, y, 24, 13);
      if (a === this.altura && a === this.bombas) { g.fillStyle = '#ff3a2a'; g.fillRect(12, y + 3, 14, 7); }
    }
    g.fillStyle = '#0c0c12e6';
    g.fillRect(izq, techo, 252 - izq, 114 - techo);
    const barra = (y: number, alto: number, k: number, color: string) => { g.fillStyle = color; g.fillRect(izq + 4, y, largo * Math.max(0, Math.min(1, k)), alto); };
    if (!insignia) {
      // La protección extra, la que pasa de la del nivel, asoma en morado por la derecha.
      barra(68, 11, prot, '#b07cff');
      barra(68, 11, Math.min(prot, u.proteccionBase / (u.proteccionMax || 1)), '#d5e2f2');
      barra(82, 18, parte, colorVida(parte));
      g.fillStyle = '#0c0c12';
      for (let p = SEGMENTO; p < u.proteccionMax; p += SEGMENTO) g.fillRect(izq + 3 + (largo * p) / u.proteccionMax, 68, 2, 11);
      for (let p = SEGMENTO; p < u.vidaMax; p += SEGMENTO) g.fillRect(izq + 3 + (largo * p) / u.vidaMax, 82, 2, 18);
    }
    barra(104, 6, turno, u.bando ? '#ff9a5c' : '#58b4ff');
    this.textura.needsUpdate = true;
  }
  /** Compila las otras versiones de sus materiales, la que se deshace y la del Sigilo, para que la primera vez que salen no dé un tirón. */
  async calentar() {
    for (const [alphaHash, oculto] of [[true, false], [false, true], [false, false]]) {
      for (const { propio, mezcla } of this.mallas) Object.assign(propio, { alphaHash, transparent: oculto || mezcla, needsUpdate: true });
      if (alphaHash || oculto) await renderer.compileAsync(this.raiz, camera, scene);
    }
  }
  /** Sale del campo y deja su modelo como nuevo para la batalla siguiente. */
  quitar() {
    this.textura.dispose();
    this.raiz.visible = true;
    for (const { o, propio, tono, mezcla } of this.mallas) { Object.assign(propio, { alphaHash: false, transparent: mezcla, opacity: 1, needsUpdate: true }); propio.color.copy(tono); propio.emissive.set(0); o.castShadow = true; }
    scene.remove(this.raiz, this.barras);
  }
}
