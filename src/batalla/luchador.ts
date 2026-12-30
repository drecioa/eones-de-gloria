// Un personaje en el campo: modelo, animaciones, carrera, barras y estados que se ven en el cuerpo.
import * as THREE from 'three';
import type { Unidad } from '../reglas/combate.ts';
import { suena } from '../sonido.ts';
import { Capa } from './capa.ts';
import { Combatiente } from './combatiente.ts';
import { alAire, burbuja, estela, hacerFlechaLuz, polvo, soltar, subir, v3 } from './efectos.ts';
import { Serpientes } from './serpientes.ts';
import { cadaCuadro, calma, durante, espera, mundo } from './tiempo.ts';

const FUNDIDO = 0.15; // segundos de mezcla entre animaciones
const VELOCIDAD = 5.2; // metros por segundo al correr: la misma RAPIDEZ de animar.py, para que los pies no patinen
const IMPULSO = 0.16, CAIDA = 0.66; // segundos de la animación «salto» en que los pies dejan el suelo y vuelven a pisarlo

const ENDEREZA = 0.35; // segundos que tarda el piquero en coger el paso hacia atrás
export const QUIETO = 0.45, PRIMERO = 0.484; // segundos de «cala»: los que baja la pica con los pies quietos y los del primer paso, los de animar.py

const OCULTO = { opacidad: 0.6, luz: 0.15, tarda: 0.5 }; // en Sigilo: lo que se ve del modelo, la luz que conserva y los segundos que tarda en ocultarse

export interface Ficha {
  /** Sitio en el suelo [x, z]; están escalonados para que nadie tape a nadie desde la cámara. */
  puesto: [number, number];
  /** Distancia al rival desde la que ataca cuerpo a cuerpo; depende de lo que mida el arma. Sin ella, ataca desde su sitio. */
  alcance?: number;
  /** Metros por segundo al ir hacia el rival, si no son los de todos: la RAPIDEZ que tenga en animar.py. */
  paso?: number;
  /** Segundo de «ataque» en que da el golpe o suelta el disparo, si no es el de todos. */
  impacto?: number;
  /** Lleva por capa una piel gruesa, que pesa más que una tela. */
  piel?: boolean;
  /** Metros que se separa de las piernas una falda ancha, para que la capa no la atraviese. */
  falda?: number;
  /** Altura de las barras, para los que llevan sombrero u orejas. */
  alto?: number;
}

export class Luchador extends Combatiente {
  readonly ficha: Ficha;
  readonly giro: number;
  petrificado = false;
  /** Número de la habilidad que está usando, como en las reglas. */
  habilidad = 0;
  /** La baja que lo está deshaciendo o ya lo ha deshecho. Al revivir se olvida, y la que estuviera a medias se corta. */
  private baja: object | null = null;
  /** De 1, entero, a 0, desvanecido. */
  private presencia = 1;
  /** De 0, a la vista, a 1, oculto por el Sigilo. */
  private velo = 0;
  private mezclador: THREE.AnimationMixer;
  private acciones: Record<string, THREE.AnimationAction>;
  private actual: THREE.AnimationAction;
  private huesos: Record<string, THREE.Object3D> = {};
  private capa: Capa | null;
  readonly serpientes: Serpientes | null;
  /** Mientras existe, el arma va suelta por el aire: recibe el sitio y el giro que le da la animación, en el mundo, y los cambia. */
  vuelo: ((sitio: THREE.Vector3, giro: THREE.Quaternion) => void) | null = null;
  /** Mientras existe, el brazo derecho señala ese sitio en vez de al frente: `k` va de 0 a 1. */
  senala: { a: THREE.Vector3; k: number } | null = null;
  /** Huesos que se han movido a mano en el cuadro anterior, como los dejó la animación. */
  private movidos: [THREE.Object3D, THREE.Vector3, THREE.Quaternion][] = [];

  constructor(u: Unidad, raiz: THREE.Object3D, clips: THREE.AnimationClip[], ficha: Ficha) {
    super(u, raiz, ficha.puesto);
    this.ficha = ficha;
    this.giro = raiz.rotation.y = u.bando ? -Math.PI / 2 : Math.PI / 2;
    raiz.traverse((o) => { this.huesos[o.name] ??= o; });
    if (u.heroe.id === 'ishtar') { // su flecha es de luz y nace entre sus dedos: animar.py lleva el hueso y dice cuándo se ve
      this.huesos.flecha.clear().add(hacerFlechaLuz());
      this.huesos.flecha.children[0].rotation.x = Math.PI / 2;
    }
    this.capa = Capa.de(raiz);
    if (this.capa) { this.capa.pesada = !!ficha.piel; this.capa.falda = ficha.falda ?? 0; }
    this.serpientes = Serpientes.de(raiz);
    this.mezclador = new THREE.AnimationMixer(raiz);
    this.acciones = Object.fromEntries(clips.map((c) => [c.name, this.mezclador.clipAction(c)]));
    for (const [n, a] of Object.entries(this.acciones)) if (!['reposo', 'carrera', 'aturdido', 'victoria'].includes(n)) a.setLoop(THREE.LoopOnce, 1).clampWhenFinished = true;
    this.actual = this.acciones.reposo.play();
    this.actual.time = Math.random() * 4; // que no respiren todos a la vez
    this.mezclador.addEventListener('finished', (e) => { if (e.action === this.actual) this.descansar(); }); // si ya está con otra cosa, no se la corta
  }

  // ---- Movimiento ----

  /** `desde` son los segundos de la animación que se salta y `fundido`, los de mezcla con la anterior. */
  animar(nombre: string, desde = 0, fundido = FUNDIDO) {
    const nueva = this.acciones[nombre], anterior = this.actual;
    if (nueva === anterior && nueva.loop === THREE.LoopRepeat) return;
    nueva.reset().play().time = desde;
    if (nueva !== anterior) anterior.crossFadeTo(nueva, fundido, false);
    this.actual = nueva;
  }
  /** Vuelve a la postura que le toca según su estado. Si está encajando un golpe, al acabar: si no, quedar aturdido se lo cortaría nada más empezar. */
  descansar() {
    const { golpe } = this.acciones;
    if (!this.caido && (this.petrificado || this.actual !== golpe || !golpe.isRunning())) this.animar(this.efectos.aturdimiento && !this.petrificado ? 'aturdido' : 'reposo');
  }
  /** Lo que le queda del gesto de ataque o de habilidad que está haciendo, en segundos. */
  private get gesto() {
    const a = this.actual, otros = ['golpe', 'salto', 'derrota'].map((n) => this.acciones[n]);
    return a.loop === THREE.LoopOnce && !otros.includes(a) && a.isRunning() ? a.getClip().duration - a.time : 0;
  }
  /** Si ha salido de su sitio y va a volver andando de espaldas: solo el piquero, que es quien tiene «cala». */
  get recula() { return !!this.acciones.cala && this.raiz.position.distanceTo(this.casa) > 0.05; }
  /** Espera a que acabe su gesto. El que recula no lo acaba, que levantaría la pica. */
  acabar() { return espera(this.recula ? 0 : this.gesto); }
  duracion(nombre: string) { return this.acciones[nombre].getClip().duration; }
  /** Sitio de un hueso en el mundo. `punta_r` y `punta_l` son las puntas de lo que lleva en cada mano. */
  hueso(nombre: string) { return this.huesos[nombre].getWorldPosition(v3()); }
  giroHueso(nombre: string) { return this.huesos[nombre].getWorldQuaternion(new THREE.Quaternion()); }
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
  /** Corre hacia un punto hasta quedarse a `distancia` metros. Si arranca de parado, `acelera` son los segundos que tarda en coger velocidad, con el gesto que ya esté haciendo. */
  async correr(meta: THREE.Vector3, distancia: number, prisa = 1, acelera = 0) {
    if (this.raiz.position.distanceTo(meta) <= distancia + 0.05) return;
    if (!acelera) this.animar('carrera');
    this.acciones.carrera.timeScale = prisa; // las zancadas van al paso, para que los pies no patinen
    const media = this.acciones.carrera.getClip().duration / 2 / prisa; // lo que tarda en volver a pisar
    let pisada = media - acelera, t = 0; // el primer paso, nada más arrancar
    await cadaCuadro((dt) => {
      if (t < acelera && (t += dt) >= acelera) this.animar('carrera');
      const hacia = meta.clone().sub(this.raiz.position), falta = hacia.length() - distancia, paso = (this.ficha.paso ?? VELOCIDAD) * prisa * dt * (acelera ? Math.min(1, t / acelera) : 1);
      this.girar(Math.atan2(hacia.x, hacia.z), dt);
      this.raiz.position.addScaledVector(hacia.normalize(), Math.min(falta, paso));
      if ((pisada += dt) > media) { pisada = 0; polvo(this.raiz.position, 2, 0.6); suena('pasos'); }
      return falta <= paso;
    });
  }
  async volver() {
    if (this.caido) return;
    const de = this.raiz.position.clone(), lejos = de.distanceTo(this.casa), salto: THREE.AnimationAction | undefined = this.acciones.salto;
    if (this.recula) await this.recular(de, lejos);
    else if (lejos > 0.05 && salto) { // de un salto hacia atrás y sin dar la espalda al rival; solo lo tienen los modelos rehechos desde que existe
      this.animar('salto');
      await espera(IMPULSO);
      polvo(de, 4, 1.2);
      const vuelo = 0.4 + Math.min(0.35, lejos / 18);
      salto.timeScale = (CAIDA - IMPULSO) / vuelo;
      await durante(vuelo, (k) => { this.raiz.position.lerpVectors(de, this.casa, k).y = Math.min(0.5, lejos * 0.1) * 4 * k * (1 - k); });
      salto.timeScale = 1;
      polvo(this.casa, 6, 1.6);
      suena('pasos');
    } else {
      if (lejos > 0.05) await this.correr(this.casa, 0, 1.5); // ya ha hecho lo suyo: la vuelta es tiempo muerto
      this.descansar();
    }
    await cadaCuadro((dt) => { this.girar(this.giro, dt); return Math.abs(Math.sin((this.raiz.rotation.y - this.giro) / 2)) < 0.02; });
  }
  /** Deshace el camino andando de espaldas, con la pica calada y al paso al que vino: «carrera» y «cala» al revés. */
  private async recular(de: THREE.Vector3, lejos: number) {
    const { ataque, cala, carrera } = this.acciones, ritmo = this.ficha.paso ?? VELOCIDAD, ciclo = carrera.getClip().duration;
    const anda = Math.max(0, lejos / ritmo - (ENDEREZA + PRIMERO) / 2), entero = ENDEREZA / 2 + anda, total = entero + PRIMERO / 2; // segundos a paso entero
    const rumbo = Math.atan2(de.x - this.casa.x, de.z - this.casa.z);
    const pisadas = (k: number) => Math.floor((k / ciclo - 0.1) * 2); // hacia atrás, cada pie cae donde al avanzar despega
    if (this.actual === ataque) { // recoge la estocada tal como la dio, que fundida con el paso levantaría la pica
      ataque.timeScale = 0;
      // [segundo de «ataque» al que retrocede, lo que tarda]: a su ritmo, el tirón del cuerpo parece un salto
      for (const [hasta, dura] of [[0.7, 0.08], [0.5, 0.26], [0.44, 0.1], [0, 0.3]]) {
        const desde = ataque.time;
        await durante(dura, (k) => { ataque.time = desde + (hasta - desde) * k; });
      }
    }
    let t = 0, resta = entero;
    this.animar('carrera', resta % ciclo, ENDEREZA);
    carrera.timeScale = 0; // la zancada la marca lo que falta, para que los pies no patinen
    const mover = (hecho: number, dt: number) => { this.girar(rumbo, dt); this.raiz.position.lerpVectors(de, this.casa, hecho / total); };
    await cadaCuadro((dt) => {
      t = Math.min(t + dt, ENDEREZA + anda);
      const hecho = t < ENDEREZA ? t * t / 2 / ENDEREZA : t - ENDEREZA / 2, antes = pisadas(resta);
      resta = entero - hecho;
      carrera.time = resta % ciclo;
      if (pisadas(resta) < antes) { polvo(this.raiz.position, 2, 0.6); suena('pasos'); }
      mover(hecho, dt);
      return t === ENDEREZA + anda;
    });
    this.animar('cala', QUIETO + PRIMERO);
    cala.timeScale = -1;
    let q = PRIMERO;
    await cadaCuadro((dt) => { q = Math.max(0, q - dt); mover(total - q * q / 2 / PRIMERO, dt); return !q; });
    polvo(this.casa, 2, 0.6);
    suena('pasos');
    await espera(QUIETO + 0.05); // levanta la pica; el pico es para que «cala» llegue a su fin
    ataque.timeScale = cala.timeScale = 1;
  }
  /** Estela del arma durante unos segundos. `parte` es lo que ocupa la hoja desde la punta hacia la mano. */
  blandir(mano: 'r' | 'l', color: string, dura: number, parte = 0.6) {
    return estela(() => { const p = this.hueso(`punta_${mano}`); return [p, p.clone().lerp(this.hueso(`hand_${mano}`), parte)]; }, color, dura);
  }

  // ---- Lo que le pasa ----

  encajar(critico: boolean, hacia?: THREE.Vector3) {
    this.brillar('#fff', critico ? 0.9 : 0.5, 0.14);
    if (this.caido || this.petrificado || this.gesto) return; // un daño devuelto no le corta el ataque
    this.animar('golpe');
    if (!hacia || calma || this.raiz.position.distanceTo(this.casa) > 0.01) return; // solo en su sitio: fuera de él, la vuelta a casa acabaría antes que el retroceso
    // El golpe lo echa atrás un palmo y vuelve.
    let antes = 0;
    void durante(0.3, (k) => { const d = (critico ? 0.32 : 0.14) * Math.sin(Math.PI * Math.sqrt(k)); this.raiz.position.addScaledVector(hacia, d - antes); antes = d; });
  }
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
    const baja = (this.baja = {});
    void espera(1.1).then(() => { if (baja === this.baja) { polvo(this.raiz.position, 12, 2); suena('caida'); } });
    await this.desplomarse();
    await espera(0.4);
    if (baja !== this.baja) return;
    for (const { o } of this.mallas) o.castShadow = false;
    let motas = 0;
    await durante(1.3, (k) => {
      if (baja !== this.baja) return;
      this.presencia = 1 - k;
      if (k > motas) { motas += 0.08; subir(this.raiz.position, '#ffd98a', 5, 0.7); }
    });
    if (baja === this.baja) this.raiz.visible = this.barras.visible = false;
  }
  /** Se desvanece, o reaparece, con sus barras. */
  async desvanecer(si: boolean, dura = 0.3) {
    for (const { o } of this.mallas) o.castShadow = !si;
    this.raiz.visible = true;
    if (si) this.barras.visible = false;
    await durante(dura, (k) => { this.presencia = si ? 1 - k : k; });
    this.raiz.visible = this.barras.visible = !si;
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
    if (!this.baja) return; // solo se había desplomado
    this.baja = null;
    this.raiz.position.copy(this.casa); // pudo caer lejos de su sitio
    this.raiz.rotation.y = this.giro;
    void this.desvanecer(false, 0.5);
  }

  /** Abre la capa en dos alas: 0 es colgando y 1, extendida. */
  abrirCapa(k: number) { if (this.capa) this.capa.alas = k; }

  // ---- Cada cuadro ----

  /** Pinta lo que se ve del modelo: se desvanece al caer y se oscurece y se transparenta en Sigilo. */
  private velar(dt: number) {
    this.velo = THREE.MathUtils.clamp(this.velo + (this.efectos.sigilo ? dt : -dt) / OCULTO.tarda, 0, 1);
    const opacidad = this.presencia * THREE.MathUtils.lerp(1, OCULTO.opacidad, this.velo), luz = THREE.MathUtils.lerp(1, OCULTO.luz, this.velo);
    const deshecho = this.presencia < 1, oculto = !deshecho && this.velo > 0; // se deshace en motas, pero el Sigilo se ve liso
    for (const { propio, piedra, tono, mezcla } of this.mallas) {
      const transparent = oculto || mezcla;
      propio.color.copy(tono).multiplyScalar(luz);
      for (const m of piedra ? [propio, piedra] : [propio]) {
        if (m.alphaHash !== deshecho || m.transparent !== transparent) Object.assign(m, { alphaHash: deshecho, transparent, needsUpdate: true });
        m.opacity = opacidad;
      }
    }
  }

  actualizar(dt: number, activo: boolean) {
    this.velar(dt);
    const arma = this.huesos.arma;
    for (const [o, sitio, giro] of this.movidos.splice(0)) { o.position.copy(sitio); o.quaternion.copy(giro); } // el mezclador no repite un valor que no cambia
    this.mezclador.update(dt);
    if (this.senala) {
      const brazo = this.huesos.upperarm_r, hombro = this.hueso('upperarm_r'), padre = brazo.parent!.getWorldQuaternion(new THREE.Quaternion());
      const gira = new THREE.Quaternion().setFromUnitVectors(this.hueso('hand_r').sub(hombro).normalize(), this.senala.a.clone().sub(hombro).normalize());
      this.movidos.push([brazo, brazo.position.clone(), brazo.quaternion.clone()]);
      brazo.quaternion.premultiply(padre.clone().invert().multiply(new THREE.Quaternion().slerp(gira, this.senala.k)).multiply(padre));
    }
    if (this.vuelo) {
      this.movidos.push([arma, arma.position.clone(), arma.quaternion.clone()]);
      const sitio = arma.getWorldPosition(v3()), giro = arma.getWorldQuaternion(new THREE.Quaternion());
      this.vuelo(sitio, giro);
      arma.position.copy(arma.parent!.worldToLocal(sitio));
      arma.quaternion.copy(arma.parent!.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(giro));
    }
    if (!this.petrificado) { this.capa?.actualizar(dt); this.serpientes?.actualizar(dt); }
    this.llevarBarras(this.ficha.alto ?? 2.2, activo);
    if (this.caido || (this.rastro -= dt) > 0) return;
    this.rastro = 0.13;
    const p = this.raiz.position, e = this.efectos;
    if (e.veneno) soltar(this.pecho(1), { color: '#7dff4a', n: 1, fuerza: 0.2, sube: 0.7, vida: 0.9, tam: 0.1, radio: 0.45 });
    if (e.quemadura) soltar(this.pecho(0.8), { color: '#ff7a1f', n: 1, fuerza: 0.2, sube: 1, vida: 0.6, tam: 0.14, hasta: 0.03, radio: 0.35 });
    if (e.furia) subir(p, '#ff6a2a', 2, 0.4, 0.7, 0.1);
    if (e.frenesi) subir(p, '#7fb4ff', 1 + Math.floor(e.frenesi / 2), 0.4, 0.8, 0.09);
    if (e.egida) soltar(this.pecho(1.1), { color: '#9fd0ff', n: 1, fuerza: 0.05, vida: 0.7, tam: 0.07, radio: 0.7 });
    if (e.brecha) soltar(this.pecho(1.1), { color: '#c9b9a0', n: 1, fuerza: 0.3, vida: 0.6, tam: 0.05, peso: 3, radio: 0.4 });
    if (e.aturdimiento && !this.petrificado) {
      const cabeza = this.hueso('head');
      for (const i of [0, 1, 2]) { const a = mundo.t * 4 + (i * 6.283) / 3; soltar(cabeza.clone().add(v3(Math.cos(a) * 0.3, 0.32, Math.sin(a) * 0.3)), { color: '#ffe27a', n: 1, fuerza: 0, vida: 0.3, tam: 0.14, radio: 0 }); }
    }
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

  /** Sale del campo y deja su modelo como nuevo para la batalla siguiente. */
  quitar() {
    this.petrificar(false);
    this.mezclador.stopAllAction();
    this.arma(1);
    super.quitar();
  }
}
