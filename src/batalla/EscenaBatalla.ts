// Pantalla de batalla: Phaser dibuja el campo y este mismo archivo gestiona los botones HTML de encima.
// Las reglas viven en ../reglas/combate.ts; aquí solo se muestran sus eventos y se recogen decisiones.
import Phaser from 'phaser';
import {
  NEGATIVOS, actuar, crearBatalla, decidir, empezarTurno, objetivoInicial, objetivos, ordenDeTurnos, reforzar, refuerzos, vivos,
  type Batalla, type Efecto, type Evento, type Miembro, type Unidad,
} from '../reglas/combate.ts';
import { HEROES } from '../reglas/heroes.ts';
import { BARCOS } from '../reglas/barcos.ts';
import { GRADOS, aroUrl, medallonUrl } from '../arte/medallon.ts';
import { iconoBasico, iconoEfecto, iconoHabilidad, iconoPasiva } from '../arte/iconos.ts';
import { controlesSonido, sonar } from '../sonido.ts';
import { ROCA, ataqueDe, esArea, esCuerpo, type Ataque } from './animaciones.ts';

export interface DatosBatalla {
  nombre: string;
  aliados: Miembro[];
  enemigos: Miembro[];
  escenario: 'Mitología' | 'Historia' | 'Mar';
  hud: HTMLElement;
  /** `bajas`: aliados caídos al acabar. El que resucitó y sigue en pie no cuenta. */
  alTerminar: (victoria: boolean, bajas: number) => void;
}

const NOMBRE_EFECTO: Record<Efecto, string> = {
  provocacion: 'Provoca', aturdimiento: 'Aturdido', veneno: 'Veneno', brecha: 'Brecha', egida: 'Égida',
  furia: 'Furia', marca: 'Marca', sigilo: 'Sigilo', frenesi: 'Frenesí',
};
// Disposición de Galaxy of Heroes: la cámara mira desde detrás del equipo propio, que queda abajo a la
// izquierda y más grande; el enemigo, arriba a la derecha y más pequeño. Cada bando forma dos filas en
// diagonal. Orden de los puestos: líder (delante, centro), delante derecha, detrás derecha, delante
// izquierda y detrás izquierda, según mira cada bando al otro.
const PUESTOS = [
  [[420, 355], [590, 435], [315, 535], [250, 275], [135, 455]],
  [[880, 330], [730, 250], [1015, 285], [1045, 450], [1175, 370]],
];
const TAMS = [116, 96];
// En el mar, la línea ocupa los tres puestos de delante y el buque insignia queda detrás, más grande. La reserva no se ve hasta que entra.
const EN_LINEA = [0, 1, 3], DE_INSIGNIA = 4, MAS_INSIGNIA = 1.25;
const ANCHO = 1280, BARRA = 100;
const icono = (d: string) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" fill="currentColor"/></svg>`;
const ORO = '#ffd75e', CLARO = '#f1ead8', VERDE = '#7fe08a', ROJO = '#ff8a7a', AZUL = '#cfeaff';

const DESCRIPCION_EFECTO: Record<Efecto, string> = {
  provocacion: 'los enemigos solo pueden atacarle',
  aturdimiento: 'pierde su próximo turno',
  veneno: 'pierde el 5 % de su vida y protección máximas al empezar su turno',
  brecha: 'su defensa baja a la mitad',
  egida: 'su defensa sube un 50 %',
  furia: 'hace un 30 % más de daño',
  marca: 'recibe un 25 % más de daño',
  sigilo: 'no se le puede elegir como objetivo mientras quede un compañero a la vista',
  frenesi: 'hace un 6 % más de daño por cada uno; no caduca ni se puede quitar',
};
const EFECTOS = Object.keys(NOMBRE_EFECTO) as Efecto[];
/** Todas las barras de vida usan el mismo código: verde, amarillo por debajo de la mitad y rojo por debajo de un cuarto. */
/** Protección extra, la que pasa de la del nivel: se pinta detrás de la base y asoma por su derecha. */
const MORADO = 0xb07cff;
const colorVida = (parte: number) => (parte > 0.5 ? 0x6fcf6f : parte > 0.25 ? 0xe8c547 : 0xe0604f);
/** Puntos de vida o de protección que vale cada segmento de las barras: más segmentos, más aguante. */
const SEGMENTO = 250;
const turnos = (n: number) => `${n} ${n === 1 ? 'turno' : 'turnos'}`;
// Milisegundos que hay que mantener pulsado para que aparezca la explicación.
const PULSACION_LARGA = 350;
// Imágenes de las animaciones (public/animaciones/CREDITOS.md).
const FIGURAS = ['aguila', 'aura', 'bala', 'burbuja', 'columna', 'cuervo', 'dardo', 'diana', 'escudo', 'estocada', 'flecha', 'fogonazo', 'gota', 'grieta',
  'haz', 'humo', 'impacto', 'jinete', 'kunai', 'lanza', 'martillo', 'mota', 'onda', 'orbe', 'polvo', 'prisa', 'rayo', 'roca', 'shuriken', 'tajo', 'toro', 'zarpazo'] as const;
type Figura = (typeof FIGURAS)[number];
const imagenes = Promise.all([
  ...FIGURAS.map((f) => [`anim-${f}`, `animaciones/${f}.webp`]),
  ...[...Object.values(HEROES), ...Object.values(BARCOS)].map((h) => [h.id, medallonUrl(h)]),
  ...GRADOS.map((_, i) => [`aro${i + 1}`, aroUrl(i + 1)]),
  ...EFECTOS.map((e) => [`efecto-${e}`, iconoEfecto(e)]),
  ['fondo-mar', 'retratos/mar.webp'],
].map(async ([clave, url]) => {
  const img = new Image();
  img.src = url;
  await img.decode();
  return [clave, img] as const;
}));

interface Vista {
  u: Unidad;
  caja: Phaser.GameObjects.Container;
  img: Phaser.GameObjects.Image;
  barra: Phaser.GameObjects.Rectangle;
  proteccion: Phaser.GameObjects.Rectangle;
  extra: Phaser.GameObjects.Rectangle;
  /** Cortes de la barra de protección: se redibujan cuando una habilidad sube la protección máxima. */
  cortesProt: Phaser.GameObjects.Graphics;
  turno: Phaser.GameObjects.Rectangle;
  efectos: Phaser.GameObjects.Container;
  /** Anillo rojo mientras provoca y estrellas mientras está aturdido. */
  provoca: Phaser.GameObjects.Arc;
  mareo: Phaser.GameObjects.Container;
  x: number;
  y: number;
  tam: number;
}

export class EscenaBatalla extends Phaser.Scene {
  private datos!: DatosBatalla;
  private batalla!: Batalla;
  private vistas: Vista[] = [];
  private objetivo: Unidad | null = null;
  /** Enemigo que eligió el jugador: se le vuelve a ofrecer en cada turno mientras se le pueda atacar. */
  private fijado: Unidad | null = null;
  /** Resuelve la decisión del jugador cuando le toca a uno de sus héroes. */
  private decision: ((d: ReturnType<typeof decidir>) => void) | null = null;
  private auto = false;
  /** Último héroe del jugador al que le ha tocado: el que muestran sus paneles. */
  private mio: Unidad | null = null;
  private temporizador = 0;
  private escuchas = new AbortController();
  /** La última pulsación fue larga y mostró una explicación: no cuenta como clic. */
  private mantenido = false;
  private anilloActivo!: Phaser.GameObjects.Arc;
  private anilloObjetivo!: Phaser.GameObjects.Arc;
  private orden!: Phaser.GameObjects.Container;
  private chispas!: Phaser.GameObjects.Particles.ParticleEmitter;
  private calma = matchMedia('(prefers-reduced-motion: reduce)').matches;
  /** Habilidad especial en curso y cuántos golpes lleva: sus golpes se animan como ella y no como el básico. */
  private enUso: { u: number; nombre: string; golpes: number } | null = null;

  constructor() {
    super('batalla');
  }

  init(datos: DatosBatalla) {
    this.datos = datos;
    this.batalla = crearBatalla(datos.aliados, datos.enemigos);
    this.vistas = [];
    this.objetivo = this.fijado = null;
    this.decision = null;
    this.auto = false;
    this.mio = null;
    this.enUso = null;
  }

  async create() {
    for (const [id, img] of await imagenes) if (!this.textures.exists(id)) this.textures.addImage(id, img);
    this.tweens.timeScale = this.time.timeScale = 1;
    this.fondo();
    if (!this.textures.exists('chispa')) {
      this.make.graphics().fillStyle(0xffffff).fillCircle(6, 6, 6).generateTexture('chispa', 12, 12).destroy();
    }
    this.chispas = this.add.particles(0, 0, 'chispa', {
      speed: { min: 120, max: 380 }, scale: { start: 0.9, end: 0 }, lifespan: 420, tint: [0xffd75e, 0xffffff, 0xff8a4a], emitting: false,
    }).setDepth(20);

    const porBando = [0, 0];
    for (const u of this.batalla.unidades) {
      // El de la reserva nace en el primer puesto, escondido: `entrar` lo lleva al hueco que cubre.
      const puesto = u.puesto === 'insignia' ? DE_INSIGNIA : u.puesto ? EN_LINEA[0] : BARCOS[u.heroe.id] ? EN_LINEA[porBando[u.bando]++] : porBando[u.bando]++;
      const [x, y] = PUESTOS[u.bando][puesto];
      const tam = TAMS[u.bando] * (u.puesto === 'insignia' ? MAS_INSIGNIA : 1);
      const img = this.add.image(0, 0, u.heroe.id).setDisplaySize(tam, tam);
      // El aro del grado es un 6 % más ancho que el medallón, para tapar su borde.
      const aro = this.add.image(0, 0, `aro${u.grado}`).setDisplaySize(tam * 1.06, tam * 1.06);
      // Sobre la cabeza, de arriba abajo: efectos, protección, vida y turno.
      const yTurno = -tam / 2 - 10, yVida = yTurno - 11, yProt = yVida - 10;
      const fondoBarra = this.add.rectangle(0, yVida, BARRA + 4, 12, 0x15131f).setStrokeStyle(1, 0x000000);
      const barra = this.add.rectangle(-BARRA / 2, yVida, BARRA, 8, colorVida(1)).setOrigin(0, 0.5);
      // La protección solo se dibuja si el héroe la tiene por su nivel.
      const hayProt = u.proteccionMax > 0;
      const fondoProt = this.add.rectangle(0, yProt, BARRA + 4, 9, 0x15131f).setStrokeStyle(1, 0x000000).setVisible(hayProt);
      const extra = this.add.rectangle(-BARRA / 2, yProt, BARRA, 5, MORADO).setOrigin(0, 0.5).setVisible(hayProt);
      const proteccion = this.add.rectangle(-BARRA / 2, yProt, BARRA, 5, 0xcfeaff).setOrigin(0, 0.5).setVisible(hayProt);
      const cortes = this.add.graphics().fillStyle(0x15131f);
      for (let p = SEGMENTO; p < u.vidaMax; p += SEGMENTO) cortes.fillRect(-BARRA / 2 + BARRA * p / u.vidaMax - 1, yVida - 4, 2, 8);
      const cortesProt = this.add.graphics();
      const fondoTurno = this.add.rectangle(0, yTurno, BARRA + 4, 8, 0x15131f).setStrokeStyle(1, 0x000000);
      const turno = this.add.rectangle(-BARRA / 2, yTurno, BARRA, 4, 0x4f9be6).setOrigin(0, 0.5);
      turno.displayWidth = 0;
      const efectos = this.add.container(0, yProt - 23);
      // Los de más abajo están más cerca de la cámara y tapan a los de detrás.
      const provoca = this.add.circle(0, 0, tam / 2 + 9).setStrokeStyle(4, 0xff5a4a).setVisible(false);
      // Achatado, el giro del contenedor dibuja una órbita sobre la cabeza.
      const mareo = this.add.container(0, -tam / 2, [0, 1, 2].map((i) => this.add.star(Math.cos(i * 2.1) * 30, Math.sin(i * 2.1) * 30, 5, 5, 11, 0xffd75e))).setScale(1, 0.4).setVisible(false);
      if (!this.calma) this.tweens.add({ targets: mareo, angle: 360, duration: 1200, repeat: -1 });
      const caja = this.add.container(x, y, [provoca, img, aro, mareo, fondoProt, extra, proteccion, fondoBarra, barra, cortes, cortesProt, fondoTurno, turno, efectos]).setDepth(y / 720).setVisible(u.puesto !== 'reserva');
      // Al buque insignia nadie le ataca: solo enseña su barra de turno.
      if (u.puesto === 'insignia') for (const o of [fondoProt, extra, proteccion, fondoBarra, barra, cortes, cortesProt]) o.setVisible(false);
      const v: Vista = { u, caja, img, barra, proteccion, extra, cortesProt, turno, efectos, provoca, mareo, x, y, tam };
      this.cortarProteccion(v);
      this.ponerProteccion(v, u.proteccion, u.proteccionMax, 0);
      this.vistas.push(v);
      img.setInteractive({ useHandCursor: u.bando === 1 && u.puesto !== 'insignia' });
      img.on('pointerdown', () => {
        if (u.bando === 1 && !u.puesto) this.apuntar(v);
        this.mantener(() => this.ayudaDe(v), false);
      });
      img.on('pointerover', (p: Phaser.Input.Pointer) => { if (!p.wasTouch) this.ayuda(this.ayudaDe(v)); });
      img.on('pointerout', () => this.ayuda(null));
    }
    this.anilloActivo = this.add.circle(0, 0, 1).setStrokeStyle(5, 0xffd75e).setVisible(false);
    this.anilloObjetivo = this.add.circle(0, 0, 1).setStrokeStyle(5, 0xff5a4a).setVisible(false);
    if (!this.calma) this.tweens.add({ targets: this.anilloActivo, scale: 1.08, duration: 500, yoyo: true, repeat: -1 });
    this.orden = this.add.container(ANCHO / 2, 32);
    this.input.on('pointerup', (p: Phaser.Input.Pointer) => { if (p.wasTouch) this.ayuda(null); });

    this.montarHud();
    const alTeclear = (e: KeyboardEvent) => this.tecla(e);
    addEventListener('keydown', alTeclear);
    this.events.once('shutdown', () => {
      removeEventListener('keydown', alTeclear);
      clearTimeout(this.temporizador);
    });
    void this.bucle();
  }

  // ---- Bucle de la batalla ----

  private async bucle() {
    const b = this.batalla;
    for (;;) {
      await this.reproducir(empezarTurno(b));
      const u = b.activa;
      if (!u) break;
      let d: ReturnType<typeof decidir>;
      if (u.bando === 1 || this.auto) {
        await this.espera(350);
        d = decidir(b, u);
      } else {
        d = await this.pedirDecision(u);
      }
      this.anilloObjetivo.setVisible(false);
      const antes = b.unidades.map((x) => ({ barra: x.barra, efectos: { ...x.efectos } }));
      await this.reproducir(d.refuerzo ? reforzar(b, d.refuerzo) : actuar(b, d.habilidad, d.objetivo));
      await this.cambios(u, antes);
    }
    await this.espera(700);
    this.terminar(b.ganador === 0);
  }

  private terminar(victoria: boolean) {
    // La parada de la escena se aplica en el siguiente fotograma: la pantalla de resultado ya es dueña del HTML.
    this.scene.stop();
    const hud = this.datos.hud;
    hud.onpointerdown = hud.onpointerup = hud.onpointercancel = hud.onpointerover = hud.oncontextmenu = null;
    this.escuchas.abort();
    this.datos.alTerminar(victoria, this.batalla.unidades.filter((u) => u.bando === 0 && u.vida <= 0).length);
  }

  private pedirDecision(u: Unidad) {
    this.objetivo = objetivoInicial(this.batalla, u, this.fijado);
    this.marcarObjetivo();
    return new Promise<ReturnType<typeof decidir>>((resolver) => {
      this.decision = (d) => {
        this.decision = null;
        this.pintarHud();
        resolver(d);
      };
      this.pintarHud();
    });
  }

  /** 0 es el básico y 1 la primera especial, como en `actuar`. */
  private elegir(habilidad: number) {
    const u = this.batalla.activa;
    if (!this.decision || !u || !this.objetivo || (habilidad && u.recargas[habilidad - 1] !== 0)) return;
    this.decision({ habilidad, objetivo: this.objetivo });
  }

  private apuntar(v: Vista) {
    const u = this.batalla.activa;
    if (!this.decision || !u || v.u.vida <= 0) return;
    const validos = objetivos(this.batalla, u);
    if (!validos.includes(v.u)) {
      this.flotar(this.vistas[validos[0].n], '¡Provoca!', ORO, 22);
      return;
    }
    this.objetivo = this.fijado = v.u;
    this.marcarObjetivo();
    this.pintarHud();
  }

  private marcarObjetivo() {
    const v = this.objetivo && this.vistas[this.objetivo.n];
    if (v) this.anilloObjetivo.setPosition(v.x, v.y).setRadius(v.tam / 2 + 7);
    this.anilloObjetivo.setVisible(!!v);
  }

  private tecla(e: KeyboardEvent) {
    const u = this.batalla.activa;
    if (!this.decision || !u || this.scene.isPaused()) return;
    // 1 es el básico y del 2 en adelante, las especiales.
    if (e.key >= '1' && e.key <= '9') this.elegir(Number(e.key) - 1);
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      const validos = objetivos(this.batalla, u);
      const i = validos.indexOf(this.objetivo!) + (e.key === 'ArrowRight' ? 1 : validos.length - 1);
      this.apuntar(this.vistas[validos[i % validos.length].n]);
    } else return;
    e.preventDefault();
  }

  // ---- Reproducción de los eventos de las reglas ----

  private async reproducir(eventos: Evento[]) {
    for (const e of eventos) {
      sonar(e, this.batalla.unidades);
      switch (e.tipo) {
        case 'turno': {
          this.enUso = null;
          const v = this.vistas[e.u];
          this.anilloActivo.setPosition(v.x, v.y).setRadius(v.tam / 2 + 7).setVisible(true);
          this.pintarOrden(v.u);
          this.pintarTurnos(v.u, 150);
          this.decir(`Turno de ${v.u.heroe.nombre}.`);
          await this.espera(200);
          break;
        }
        case 'habilidad': {
          const v = this.vistas[e.u];
          const definitiva = v.u.heroe.especiales.some((s) => s.nombre === e.nombre && s.definitiva);
          this.flotar(v, e.nombre, ORO, definitiva ? 34 : 26);
          this.decir(`${v.u.heroe.nombre} usa ${e.nombre}.`);
          if (definitiva) {
            // La definitiva se anuncia: onda dorada y, sin «reducir movimiento», un temblor.
            this.onda(v, 0xffd75e);
            if (!this.calma) this.cameras.main.shake(260, 0.007);
          }
          await this.espera(definitiva ? 700 : 450);
          // Los contragolpes y las asistencias también llegan como habilidad: no interrumpen la que está en curso.
          if (v.u.heroe.especiales.some((s) => s.nombre === e.nombre)) {
            this.enUso = { u: e.u, nombre: e.nombre, golpes: 0 };
            const at = ataqueDe(v.u.heroe.id, e.nombre);
            if (esArea(at.forma)) await this.area(v, at);
          }
          break;
        }
        case 'golpe':
          await this.golpe(e);
          break;
        case 'veneno':
          this.flotar(this.vistas[e.a], `−${e.cantidad}`, VERDE, 24);
          this.motas(this.vistas[e.a], 'burbuja');
          this.ponerVida(this.vistas[e.a], e.vida, e.proteccion);
          await this.espera(350);
          break;
        case 'sacrificio':
          this.flotar(this.vistas[e.a], `−${e.cantidad}`, ROJO, 24);
          this.motas(this.vistas[e.a], 'gota', 0xffffff, 1);
          this.ponerVida(this.vistas[e.a], e.vida);
          await this.espera(300);
          break;
        case 'cura':
          this.flotar(this.vistas[e.a], `+${e.cantidad}`, VERDE, 24);
          this.motas(this.vistas[e.a], 'mota', 0x7fe08a);
          this.onda(this.vistas[e.a], 0x7fe08a);
          this.ponerVida(this.vistas[e.a], e.vida);
          await this.espera(300);
          break;
        case 'proteccion': {
          const v = this.vistas[e.a];
          this.flotar(v, `+${e.cantidad}`, AZUL, 24);
          this.destello(v, 0xcfeaff);
          this.decir(`${v.u.heroe.nombre} gana ${e.cantidad} de protección.`);
          this.cortarProteccion(v, e.proteccionMax);
          this.ponerProteccion(v, e.proteccion, e.proteccionMax);
          if (v.u === this.objetivo) this.pintarObjetivo(undefined, e.proteccion, e.proteccionMax);
          await this.espera(300);
          break;
        }
        case 'efecto':
          this.flotar(this.vistas[e.a], NOMBRE_EFECTO[e.efecto], CLARO, 20);
          // La piedra de Covadonga cae sobre el enemigo al que aturde.
          if (e.efecto === 'aturdimiento' && this.enUso?.nombre === 'Covadonga') await this.disparo(this.vistas[this.enUso.u], this.vistas[e.a], ROCA);
          this.estado(this.vistas[e.a], e.efecto);
          await this.espera(250);
          break;
        case 'aturdido':
          this.flotar(this.vistas[e.u], 'Pierde el turno', CLARO, 22);
          this.estado(this.vistas[e.u], 'aturdimiento');
          await this.espera(500);
          break;
        case 'resiste':
          this.flotar(this.vistas[e.a], '¡Resiste!', ORO, 26);
          await this.espera(400);
          break;
        case 'derrota': {
          const v = this.vistas[e.a];
          this.decir(`${v.u.heroe.nombre} cae.`);
          if (!this.calma) this.cameras.main.shake(160, 0.006);
          v.img.setTint(0x666666);
          v.provoca.setVisible(false);
          v.mareo.setVisible(false);
          await this.tween({ targets: v.caja, alpha: 0.3, scale: 0.8, duration: 300 });
          break;
        }
        case 'refuerzo':
          await this.entrar(this.vistas[e.a]);
          break;
        case 'revive': {
          const v = this.vistas[e.a];
          v.img.clearTint();
          this.ponerVida(v, e.vida);
          this.flotar(v, '¡Vuelve!', ORO, 26);
          void this.efimero(this.figura('columna', v.x, v.y + v.tam / 2, 520).setOrigin(0.5, 1), { alpha: 0 }, 650);
          await this.tween({ targets: v.caja, alpha: 1, scale: 1, duration: 300 });
          break;
        }
      }
    }
    this.sincronizar();
  }

  /** Un barco de la reserva ocupa el puesto de uno hundido de su línea. */
  private async entrar(v: Vista) {
    const linea = EN_LINEA.map((p) => PUESTOS[v.u.bando][p]);
    const hundido = this.vistas.find((x) => x !== v && x.u.bando === v.u.bando && x.u.vida <= 0 && x.caja.visible && linea.some(([px, py]) => px === x.x && py === x.y));
    if (hundido) {
      hundido.caja.setVisible(false);
      v.x = hundido.x;
      v.y = hundido.y;
    }
    // Llega navegando desde fuera de su lado y frena en el puesto.
    v.caja.setPosition(v.x + (v.u.bando === 0 ? -260 : 260), v.y).setDepth(v.y / 720).setAlpha(0).setVisible(true);
    this.decir(`${v.u.heroe.nombre} entra de refuerzo.`);
    await this.tween({ targets: v.caja, x: v.x, alpha: 1, duration: 520, ease: 'Cubic.easeOut' });
    this.flotar(v, '¡Refuerzo!', ORO, 26);
    this.onda(v, 0xffd75e);
  }

  private async golpe(e: Extract<Evento, { tipo: 'golpe' }>) {
    const de = this.vistas[e.de], a = this.vistas[e.a];
    if (e.reflejo) {
      this.onda(a, 0xffd75e);
      this.impacto(e);
      await this.espera(220);
      return;
    }
    const propia = this.enUso?.u === e.de ? this.enUso : null;
    const at = ataqueDe(de.u.heroe.id, propia?.nombre);
    const soloImpacto = !!propia && (esArea(at.forma) || (!!at.resto && propia.golpes > 0));
    if (propia) propia.golpes++;
    // Hechizo de Ishtar: el hechizado golpea a su compañero, y antes el haz va de ella a él.
    if (this.enUso?.nombre === 'Hechizo de Ishtar' && e.de !== this.enUso.u && !this.enUso.golpes++) await this.disparo(this.vistas[this.enUso.u], de, ataqueDe('', this.enUso.nombre));
    if (soloImpacto) {
      this.impacto(e);
      await this.espera(110);
    } else if (esCuerpo(at.forma)) {
      const carga = at.forma === 'carga', llega = carga ? 0.85 : 0.7;
      de.caja.setDepth(10);
      await this.tween({ targets: de.caja, x: de.x + (a.x - de.x) * llega, y: de.y + (a.y - de.y) * llega, duration: carga ? 130 : 170, ease: 'Quad.easeIn' });
      this.trazo(de, a, at);
      this.impacto(e);
      await this.tween({ targets: de.caja, x: de.x, y: de.y, duration: 220, ease: 'Quad.easeOut' });
      de.caja.setDepth(de.y / 720);
      if (at.forma === 'sableYPistola') await this.disparo(de, a, { forma: 'polvora', color: 0xffffff });
      await this.espera(120);
    } else {
      await this.disparo(de, a, at);
      this.impacto(e);
      await this.espera(260);
    }
  }

  /** Lo que se ve en quien recibe el golpe: número, chispas, parpadeo y temblor. */
  private impacto(e: Extract<Evento, { tipo: 'golpe' }>) {
    const de = this.vistas[e.de], a = this.vistas[e.a];
    this.ponerVida(a, e.vida, e.proteccion);
    this.flotar(a, e.critico ? `¡Crítico! −${e.cantidad}` : `−${e.cantidad}`, e.critico ? ORO : ROJO, e.critico ? 34 : 26);
    this.decir(`${de.u.heroe.nombre} golpea a ${a.u.heroe.nombre}: ${e.cantidad}${e.critico ? ', crítico' : ''}.`);
    this.chispas.explode(e.critico ? 24 : 8, a.x, a.y);
    if (!this.calma) {
      a.img.setTint(0xffffff).setTintMode(Phaser.TintModes.FILL);
      this.time.delayedCall(80, () => a.img.clearTint().setTintMode(Phaser.TintModes.MULTIPLY));
      if (e.critico) this.cameras.main.shake(180, 0.008);
    }
    this.tweens.add({
      targets: a.caja, x: a.x + (a.u.bando === 1 ? 12 : -12), duration: 50, yoyo: true, repeat: 2,
      onComplete: () => a.caja.setX(a.x),
    });
  }

  // ---- Animaciones: dibujos que duran un instante sobre el campo ----

  /** Anima el objeto y lo quita al acabar. */
  private efimero<T extends Phaser.GameObjects.GameObject>(o: T, cambio: object, ms: number, mas: object = {}) {
    return new Promise<void>((r) => this.tweens.add({ targets: o, ...cambio, duration: ms, ...mas, onComplete: () => { o.destroy(); r(); } }));
  }

  /** Imagen de public/animaciones con el lado mayor de `tam` px. El color tiñe las blancas. */
  private figura(nombre: Figura, x: number, y: number, tam: number, color = 0xffffff) {
    const o = this.add.image(x, y, `anim-${nombre}`).setDepth(25).setTint(color);
    return o.setScale(tam / Math.max(o.width, o.height));
  }

  /** Anillo que se abre desde el medallón. */
  private onda(v: Vista, color: number) {
    void this.efimero(this.add.circle(v.x, v.y, v.tam / 2).setStrokeStyle(5, color).setDepth(25), { scale: 1.6, alpha: 0 }, 400);
  }

  /** Imagen que envuelve el medallón, crece y se apaga. */
  private destello(v: Vista, color: number, nombre: Figura = 'escudo') {
    const o = this.figura(nombre, v.x, v.y, v.tam * 1.3, color).setAlpha(0.85);
    void this.efimero(o, { scale: o.scale * 1.2, alpha: 0 }, 450);
  }

  /** Motas que suben desde el medallón, o caen con `sentido` 1. */
  private motas(v: Vista, nombre: Figura, color = 0xffffff, sentido = -1) {
    for (let i = 0; i < 6; i++) {
      const o = this.figura(nombre, v.x + (Math.random() - 0.5) * v.tam, v.y - sentido * v.tam / 3 + (Math.random() - 0.5) * 30, 22, color);
      void this.efimero(o, { y: o.y + sentido * 70, alpha: 0 }, 600, { delay: i * 50 });
    }
  }

  /** Trazo del arma sobre el objetivo en un ataque cuerpo a cuerpo. */
  private trazo(de: Vista, a: Vista, at: Ataque) {
    const ang = Math.atan2(a.y - de.y, a.x - de.x), izq = a.x < de.x, t = a.tam;
    const golpazo = at.forma === 'contundente' || at.forma === 'carga';
    const o = golpazo ? this.figura('impacto', a.x, a.y, t * 1.1, at.color)
      : at.forma === 'estocada' ? this.figura('estocada', a.x, a.y, t * 1.7, at.color).setRotation(ang)
      : at.forma === 'zarpazo' ? this.figura('zarpazo', a.x, a.y, t * 1.1, at.color).setFlipX(izq)
      : this.figura('tajo', a.x, a.y, t * 1.2, at.color).setRotation(ang);
    if (at.forma === 'carga') {
      const p = this.figura('polvo', a.x, a.y + t / 2, t * 1.5).setFlipX(!izq);
      void this.efimero(p, { x: p.x + (izq ? -30 : 30), alpha: 0 }, 450);
    }
    if (golpazo && !this.calma) this.cameras.main.shake(120, 0.004);
    const s = o.scale;
    void this.efimero(o.setScale(s * 0.6), { scale: s * (golpazo ? 1.5 : 1.15), alpha: 0 }, 280);
  }

  /** Fogonazo y humo de un arma de pólvora que dispara desde (x, y) hacia `ang`. */
  private polvora(x: number, y: number, ang: number, tam: number) {
    void this.efimero(this.figura('fogonazo', x, y, tam).setRotation(ang).setOrigin(0.1, 0.5), { alpha: 0 }, 200);
    const h = this.figura('humo', x, y, tam * 0.6).setDepth(24).setAlpha(0.8);
    void this.efimero(h, { y: y - 40, scale: h.scale * 1.8, alpha: 0 }, 650);
  }

  /** Ataque a distancia: `de` no se mueve y algo viaja hasta `a`. Termina cuando llega. */
  private disparo(de: Vista, a: Vista, at: Ataque): Promise<void> {
    const ang = Math.atan2(a.y - de.y, a.x - de.x), c = at.color, izq = a.x < de.x;
    const volar = (o: Phaser.GameObjects.GameObject, ms = 170, mas: object = {}) => this.efimero(o, { x: a.x, y: a.y }, ms, mas);
    const arma = (nombre: Figura, tam: number) => this.figura(nombre, de.x, de.y, tam, c).setRotation(ang);
    this.tweens.add({
      targets: de.caja, x: de.x - Math.cos(ang) * 10, y: de.y - Math.sin(ang) * 10, duration: 70, yoyo: true,
      onComplete: () => de.caja.setPosition(de.x, de.y),
    });
    switch (at.forma) {
      case 'flecha': return volar(arma('flecha', 80));
      case 'lanza': return volar(arma('lanza', 120));
      case 'dardo': return volar(arma('dardo', 70));
      case 'kunai': return volar(arma('kunai', 60));
      case 'shuriken': return volar(arma('shuriken', 48), 170, { angle: 720 });
      case 'martillo': return volar(arma('martillo', 80), 200, { angle: 720 });
      case 'polvora': case 'canon':
        this.polvora(de.x + Math.cos(ang) * de.tam / 2, de.y + Math.sin(ang) * de.tam / 2, ang, 80);
        if (at.forma === 'canon') return volar(arma('bala', 56));
        void this.efimero(this.add.graphics().setDepth(25).lineStyle(3, 0xfff3b0).lineBetween(de.x, de.y, a.x, a.y), { alpha: 0 }, 120);
        return this.espera(90);
      case 'conjuro': return volar(arma('orbe', 80), 200);
      case 'rayo':
        void this.efimero(this.figura('rayo', a.x, a.y, 480, c).setOrigin(0.5, 1), { alpha: 0 }, 320);
        return this.espera(90);
      case 'cuervo': case 'aguila': case 'toro':
        return volar(this.figura(at.forma, a.x + (izq ? 180 : -180), a.y - 380, at.forma === 'toro' ? 130 : 90).setFlipX(izq), 240, { ease: 'Quad.easeIn' });
      case 'roca': return volar(this.figura('roca', a.x, a.y - 420, 80), 240, { ease: 'Quad.easeIn' });
      default: // haz
        void this.efimero(this.figura('haz', (de.x + a.x) / 2, (de.y + a.y) / 2, 1, c).setRotation(ang).setDisplaySize(Math.hypot(a.x - de.x, a.y - de.y), 44), { alpha: 0 }, 340);
        return this.espera(170);
    }
  }

  /** Habilidad de área: una sola animación sobre todo el bando contrario. Los golpes llegan después, sin más viaje. */
  private async area(de: Vista, at: Ataque) {
    const blancos = this.vistas.filter((v) => v.u.bando !== de.u.bando && v.u.vida > 0);
    if (!blancos.length) return;
    const xs = blancos.map((v) => v.x), ys = blancos.map((v) => v.y);
    const izq = de.x > Math.max(...xs);
    const cerca = izq ? Math.max(...xs) + 120 : Math.min(...xs) - 120, lejos = izq ? Math.min(...xs) - 120 : Math.max(...xs) + 120;
    const alto = Math.max(...ys) - Math.min(...ys), cy = (Math.max(...ys) + Math.min(...ys)) / 2;
    const fin: Promise<void>[] = [];
    const salir = (o: Phaser.GameObjects.Image, a: object, ms: number, espera: number) =>
      fin.push(this.efimero(o.setVisible(false), a, ms, { delay: espera, onStart: () => o.setVisible(true) }));
    switch (at.forma) {
      case 'lluvia':
        blancos.forEach((b, i) => [-30, 0, 30].forEach((dx, k) =>
          salir(this.figura('flecha', b.x + dx - 70, b.y - 400, 70).setRotation(Math.atan2(400, 70)), { x: b.x + dx, y: b.y }, 230, i * 50 + k * 40)));
        break;
      case 'andanada':
        this.polvora(de.x, de.y, Math.atan2(cy - de.y, (cerca + lejos) / 2 - de.x), 120);
        blancos.forEach((b, i) => salir(this.figura('bala', de.x, de.y, 50).setRotation(Math.atan2(b.y - de.y, b.x - de.x)), { x: b.x, y: b.y }, 240, i * 60));
        break;
      case 'estampida':
        for (let i = 0; i < 6; i++) salir(this.figura('jinete', cerca, cy + (i - 2.5) * (alto + 80) / 6, 130).setFlipX(izq), { x: lejos }, 460, (i % 3) * 70);
        break;
      default: // barrido
        fin.push(this.efimero(this.figura('onda', cerca, cy, alto + 260, at.color).setFlipX(izq).setAlpha(0.85), { x: lejos }, 420));
    }
    await Promise.all(fin);
  }

  /** Lo que la acción cambió sin evento propio: barra de turno ganada, perdida o robada, y efectos quitados o robados. */
  // shortcut: sale de comparar el antes y el después, así que se ve al acabar la acción y no en su momento; con eventos propios en las reglas iría a su tiempo.
  private async cambios(actor: Unidad, antes: { barra: number; efectos: Unidad['efectos'] }[]) {
    const va = this.vistas[actor.n], roba = actor.barra > antes[actor.n].barra;
    let algo = false;
    for (const v of this.vistas) {
      const u = v.u, a = antes[u.n];
      if (u.vida <= 0) continue;
      const ajeno = u.bando !== actor.bando;
      if (Math.abs(u.barra - a.barra) > 0.5) {
        algo = true;
        this.prisa(v, u.barra > a.barra);
        if (u.barra < a.barra && ajeno && roba) void this.efimero(this.add.circle(v.x, v.y - v.tam / 2 - 10, 7, 0x4f9be6).setDepth(25), { x: va.x, y: va.y - va.tam / 2 - 10 }, 320);
      }
      // Al actor le caducan efectos al acabar su turno: solo cuentan como quitados los que tenían más de un turno por delante.
      const idos = EFECTOS.filter((e) => a.efectos[e] && !u.efectos[e] && (u !== actor || a.efectos[e]! > 1));
      if (!idos.length) continue;
      algo = true;
      if (idos.some((e) => NEGATIVOS.includes(e))) this.destello(v, 0xffffff);
      idos.forEach((e, i) => {
        const robado = ajeno && !!actor.efectos[e] && !antes[actor.n].efectos[e];
        const o = this.add.image(v.x + (i - (idos.length - 1) / 2) * 36, v.y - v.tam / 2 - 44, `efecto-${e}`).setDisplaySize(34, 34).setDepth(25);
        void this.efimero(o, robado ? { x: va.x, y: va.y - va.tam / 2 - 44 } : { y: o.y + (NEGATIVOS.includes(e) ? -50 : 50), alpha: 0 }, 420);
      });
    }
    if (algo) await this.espera(420);
  }

  /** Flechas sobre la barra de turno: azules hacia delante al ganarla, rojas hacia atrás al perderla. */
  private prisa(v: Vista, gana: boolean) {
    const s = (v.u.bando === 0 ? 1 : -1) * (gana ? 1 : -1);
    const o = this.figura('prisa', v.x - s * 20, v.y - v.tam / 2 - 10, 44, gana ? 0x7fc8ff : 0xff5a4a).setFlipX(s < 0);
    void this.efimero(o, { x: o.x + s * 40, alpha: 0 }, 450);
  }

  /** Animación de un estado al caer sobre alguien. */
  private estado(v: Vista, efecto: Efecto) {
    switch (efecto) {
      case 'provocacion':
        this.onda(v, 0xff5a4a);
        this.time.delayedCall(140, () => this.onda(v, 0xff5a4a));
        v.provoca.setVisible(true);
        break;
      case 'egida': this.destello(v, 0x8fc8ff); break;
      case 'furia': case 'frenesi':
        this.destello(v, 0xff8a3a, 'aura');
        this.motas(v, 'mota', 0xffb24a);
        break;
      case 'veneno': this.motas(v, 'burbuja'); break;
      case 'sigilo': this.tweens.add({ targets: v.img, alpha: 0.45, duration: 250 }); break;
      case 'aturdimiento': v.mareo.setVisible(true); break;
      case 'brecha': void this.efimero(this.figura('grieta', v.x, v.y, v.tam), { alpha: 0 }, 500); break;
      case 'marca': {
        const o = this.figura('diana', v.x, v.y, v.tam * 1.1);
        void this.efimero(o.setScale(o.scale * 1.8), { scale: o.scale / 1.8, alpha: 0.2 }, 400);
        break;
      }
    }
  }

  private espera(ms: number) {
    return new Promise<void>((r) => this.time.delayedCall(ms, r));
  }

  private tween(config: Phaser.Types.Tweens.TweenBuilderConfig) {
    return new Promise<void>((r) => this.tweens.add({ ...config, onComplete: () => r() }));
  }

  private flotar(v: Vista, texto: string, color: string, tam: number) {
    const t = this.add.text(v.x, v.y - v.tam / 2 - 70, texto, {
      fontFamily: 'Georgia, serif', fontSize: `${tam}px`, fontStyle: 'bold', color, stroke: '#15131f', strokeThickness: 5,
    }).setOrigin(0.5).setDepth(30);
    this.tweens.add({ targets: t, y: t.y - 56, alpha: { from: 1, to: 0 }, duration: 900, ease: 'Quad.easeIn', onComplete: () => t.destroy() });
  }

  private cortarProteccion(v: Vista, max = v.u.proteccionMax) {
    v.cortesProt.clear().fillStyle(0x15131f);
    for (let p = SEGMENTO; p < max; p += SEGMENTO) v.cortesProt.fillRect(-BARRA / 2 + BARRA * p / max - 1, v.proteccion.y - 2.5, 2, 5);
  }

  private ponerProteccion(v: Vista, proteccion: number, max: number, ms = 200) {
    if (!max) return;
    this.tweens.add({ targets: v.extra, displayWidth: BARRA * proteccion / max, duration: ms });
    this.tweens.add({ targets: v.proteccion, displayWidth: BARRA * Math.min(proteccion, v.u.proteccionBase) / max, duration: ms });
  }

  /** Curar y revivir no cambian la protección, y por eso no la pasan. */
  private ponerVida(v: Vista, vida: number, proteccion?: number) {
    v.barra.setFillStyle(colorVida(vida / v.u.vidaMax));
    this.tweens.add({ targets: v.barra, displayWidth: BARRA * vida / v.u.vidaMax, duration: 200 });
    if (proteccion !== undefined) this.ponerProteccion(v, proteccion, v.u.proteccionMax);
    if (v.u === this.objetivo) this.pintarObjetivo(vida, proteccion);
  }

  /** Deja la pantalla igual que el estado real: efectos que caducan, vidas y caídos. */
  private sincronizar() {
    for (const v of this.vistas) {
      // Iconos sobre el borde superior del medallón, con los turnos que le quedan a cada efecto.
      v.efectos.removeAll(true);
      v.img.setAlpha(v.u.efectos.sigilo ? 0.45 : 1);
      v.provoca.setVisible(!!v.u.efectos.provocacion);
      v.mareo.setVisible(!!v.u.efectos.aturdimiento);
      const activos = EFECTOS.filter((e) => v.u.efectos[e]);
      activos.forEach((e, i) => {
        const x = (i - (activos.length - 1) / 2) * 36;
        v.efectos.add(this.add.image(x, 0, `efecto-${e}`).setDisplaySize(34, 34));
        v.efectos.add(this.add.text(x + 9, 4, String(v.u.efectos[e]), {
          fontFamily: 'system-ui, sans-serif', fontSize: '16px', fontStyle: 'bold', color: CLARO, stroke: '#15131f', strokeThickness: 4,
        }));
      });
      v.barra.setFillStyle(colorVida(v.u.vida / v.u.vidaMax)).displayWidth = BARRA * v.u.vida / v.u.vidaMax;
      this.ponerProteccion(v, v.u.proteccion, v.u.proteccionMax, 0);
      this.cortarProteccion(v);
    }
    this.pintarTurnos(this.batalla.activa, 0);
    if (this.batalla.ganador !== null) this.anilloActivo.setVisible(false);
    this.pintarHud();
  }

  /** Barras azules de turno. Quien actúa la tiene llena hasta que termina su acción. */
  private pintarTurnos(activa: Unidad | null, ms: number) {
    for (const v of this.vistas) {
      const parte = v.u.vida <= 0 ? 0 : v.u === activa ? 1 : Phaser.Math.Clamp(v.u.barra / 100, 0, 1);
      this.tweens.add({ targets: v.turno, displayWidth: BARRA * parte, duration: ms });
    }
  }

  // ---- Explicaciones al mantener pulsado o pasar el ratón ----

  private ayuda(texto: string | null) {
    clearTimeout(this.temporizador);
    const caja = this.datos.hud.querySelector<HTMLElement>('.hud-ayuda');
    if (!caja) return;
    caja.hidden = !texto;
    if (texto) caja.textContent = texto;
  }

  private mantener(texto: () => string, deBoton: boolean) {
    clearTimeout(this.temporizador);
    this.temporizador = window.setTimeout(() => {
      this.mantenido = deBoton;
      this.ayuda(texto());
    }, PULSACION_LARGA);
  }

  private ayudaDe(v: Vista) {
    const efectos = EFECTOS.filter((e) => v.u.efectos[e])
      .map((e) => `${NOMBRE_EFECTO[e]} (${e === 'frenesi' ? `× ${v.u.efectos[e]}` : turnos(v.u.efectos[e]!)}): ${DESCRIPCION_EFECTO[e]}.`);
    return `${v.u.heroe.nombre}, nivel ${v.u.nivel}\n${efectos.join('\n') || 'Sin efectos de estado.'}`;
  }

  private pintarOrden(activa: Unidad) {
    this.orden.removeAll(true);
    const cola = [activa, ...ordenDeTurnos(this.batalla).filter((u) => u !== activa)].slice(0, 7);
    let x = -((cola.length - 1) * 34 + 10) / 2;
    cola.forEach((u, i) => {
      const tam = i === 0 ? 40 : 28;
      if (i === 1) x += 10;
      this.orden.add(this.add.circle(x, 0, tam / 2 + 2, u.bando === 0 ? 0x4f8fe6 : 0xe0604f));
      this.orden.add(this.add.image(x, 0, u.heroe.id).setDisplaySize(tam, tam));
      this.orden.add(this.add.image(x, 0, `aro${u.grado}`).setDisplaySize(tam * 1.06, tam * 1.06));
      x += 34;
    });
  }

  private fondo() {
    const g = this.add.graphics();
    const mito = this.datos.escenario === 'Mitología';
    if (this.datos.escenario === 'Mar') {
      // Pintura del mar (public/retratos/CREDITOS.md), algo oscurecida para que resalten los barcos.
      this.add.image(ANCHO / 2, 280, 'fondo-mar').setDisplaySize(ANCHO, 720).setTint(0xb8b8c8).setDepth(-1);
      g.fillStyle(0x0a0d1c).fillRect(0, 560, ANCHO, 160);
      g.fillStyle(0xe2b23c, 0.5).fillRect(0, 560, ANCHO, 3);
      return;
    }
    g.fillGradientStyle(0x0b1030, 0x0b1030, mito ? 0x2a3a7a : 0x5a2a3a, mito ? 0x2a3a7a : 0x5a2a3a).fillRect(0, 0, ANCHO, 720);
    g.fillStyle(0xf1ead8, 0.9).fillCircle(mito ? 1010 : 250, 120, 44);
    for (let i = 0; i < 40; i++) g.fillStyle(0xffffff, 0.5).fillCircle((i * 397) % ANCHO, (i * 151) % 300, i % 3 === 0 ? 2 : 1.2);
    g.fillStyle(0x10142a, 0.85);
    if (mito) {
      // Templo: columnas y frontón.
      for (let i = 0; i < 6; i++) g.fillRect(340 + i * 110, 250, 44, 330);
      g.fillTriangle(300, 250, 980, 250, 640, 150).fillRect(300, 250, 680, 26);
    } else {
      // Campamento: colinas y tiendas.
      g.fillEllipse(300, 600, 900, 300).fillEllipse(1000, 610, 800, 260);
      for (const x of [420, 640, 860]) g.fillTriangle(x - 80, 520, x + 80, 520, x, 400);
    }
    g.fillStyle(0x0a0d1c).fillRect(0, 560, ANCHO, 160);
    g.fillStyle(0xe2b23c, 0.5).fillRect(0, 560, ANCHO, 3);
  }

  // ---- Botones HTML ----

  private montarHud() {
    const hud = this.datos.hud;
    hud.innerHTML = `
      <div class="hud-izq">
        <button data-a="pausa" aria-label="Pausa" title="Pausa">${icono('M7 5h4v14H7zM13 5h4v14h-4z')}</button>
        <button data-a="auto" aria-pressed="false" aria-label="Combate automático" title="Combate automático">
          ${icono('M12 4a8 8 0 0 1 7.5 5.2l-2 .6A6 6 0 0 0 6.6 9H9v2H3V5h2v2.6A8 8 0 0 1 12 4zM4.5 14.8l2-.6A6 6 0 0 0 17.4 15H15v-2h6v6h-2v-2.6A8 8 0 0 1 4.5 14.8zM10 9.5l5 2.5-5 2.5z')}
        </button>
        <button data-a="rapido" aria-pressed="false" aria-label="Doble velocidad" title="Doble velocidad">${icono('M3 5l9 7-9 7zM12 5l9 7-9 7z')}</button>
      </div>
      <section class="hud-objetivo" aria-label="Enemigo elegido" hidden>
        <div><b></b><div class="prot"><i class="extra"></i><i></i></div><div class="vida"><i></i></div><div class="minis"></div></div>
        <figure><span class="medallon"><img alt=""><img class="aro" alt=""></span><figcaption class="nivel"></figcaption></figure>
      </section>
      <section class="hud-mio" aria-label="Tu héroe activo" hidden>
        <figure><span class="medallon"><img alt=""><img class="aro" alt=""></span><figcaption class="nivel"></figcaption></figure><b></b>
      </section>
      <section class="hud-panel" aria-label="Habilidades">
        <div class="hud-pasivas"></div>
        <div class="hud-reserva" role="group" aria-label="Reserva"></div>
        <div class="hud-botones"></div>
      </section>
      <p class="hud-ayuda" role="tooltip" hidden></p>
      <p class="solo-lectores" aria-live="polite"></p>
      <div class="hud-pausa" role="dialog" aria-label="Pausa" hidden>
        <h2>Pausa</h2>
        ${controlesSonido()}
        <button data-a="seguir">Continuar</button>
        <button data-a="rendirse">Rendirse</button>
      </div>`;
    hud.setAttribute('aria-label', this.datos.nombre);
    const pausa = hud.querySelector<HTMLElement>('.hud-pausa')!;
    const conAyuda = (e: Event) => (e.target as HTMLElement).closest<HTMLElement>('[data-ayuda]');
    hud.onpointerdown = (e) => {
      this.mantenido = false;
      const el = conAyuda(e);
      if (el && e.pointerType !== 'mouse') this.mantener(() => el.dataset.ayuda!, true);
    };
    hud.onpointerup = hud.onpointercancel = (e) => { if (e.pointerType !== 'mouse') this.ayuda(null); };
    hud.onpointerover = (e) => { if (e.pointerType === 'mouse') this.ayuda(conAyuda(e)?.dataset.ayuda ?? null); };
    // focusin y focusout no tienen propiedad on…: se retiran con la señal al terminar la batalla.
    this.escuchas = new AbortController();
    hud.addEventListener('focusin', (e) => {
      const el = conAyuda(e);
      if (el?.matches(':focus-visible')) this.ayuda(el.dataset.ayuda!);
    }, { signal: this.escuchas.signal });
    hud.addEventListener('focusout', () => this.ayuda(null), { signal: this.escuchas.signal });
    hud.oncontextmenu = (e) => e.preventDefault(); // la pulsación larga no debe abrir el menú del navegador
    hud.onclick = (e) => {
      const boton = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-a]');
      if (!boton) return;
      if (this.mantenido) {
        this.mantenido = false;
        return;
      }
      // En pausa solo responde el diálogo: el teclado aún puede llegar a los botones de debajo.
      if (this.scene.isPaused() && !pausa.contains(boton)) return;
      switch (boton.dataset.a) {
        case 'basico': this.elegir(0); break;
        case 'especial': this.elegir(Number(boton.dataset.n)); break;
        case 'refuerzo': {
          const u = this.batalla.unidades[Number(boton.dataset.n)];
          if (this.decision && this.objetivo && refuerzos(this.batalla).includes(u)) this.decision({ habilidad: 0, objetivo: this.objetivo, refuerzo: u });
          break;
        }
        case 'auto':
          this.auto = !this.auto;
          boton.setAttribute('aria-pressed', String(this.auto));
          if (this.auto && this.decision && this.batalla.activa) this.decision(decidir(this.batalla, this.batalla.activa));
          break;
        case 'rapido': {
          const rapido = this.time.timeScale === 1;
          this.tweens.timeScale = this.time.timeScale = rapido ? 2 : 1;
          boton.setAttribute('aria-pressed', String(rapido));
          break;
        }
        case 'pausa':
          this.scene.pause();
          pausa.hidden = false;
          pausa.querySelector('button')!.focus();
          break;
        case 'seguir':
          pausa.hidden = true;
          this.scene.resume();
          break;
        case 'rendirse':
          this.terminar(false);
          break;
      }
    };
    this.pintarHud();
  }

  private pintarHud() {
    const hud = this.datos.hud;
    const botones = hud.querySelector<HTMLElement>('.hud-botones'), pasivas = hud.querySelector<HTMLElement>('.hud-pasivas'), panelMio = hud.querySelector<HTMLElement>('.hud-mio');
    if (!botones || !pasivas || !panelMio) return;
    const toca = !!this.decision && !!this.batalla.activa;
    if (toca) this.mio = this.batalla.activa;
    const m = this.mio;
    hud.querySelector<HTMLElement>('.hud-panel')!.hidden = panelMio.hidden = !m;
    if (!m) return;
    panelMio.querySelector('img')!.src = medallonUrl(m.heroe);
    panelMio.querySelector<HTMLImageElement>('.aro')!.src = aroUrl(m.grado);
    panelMio.querySelector('.nivel')!.textContent = String(m.nivel);
    panelMio.querySelector('b')!.textContent = m.heroe.nombre;
    this.ponerHabilidades(m, pasivas, botones);
    // aria-disabled y no disabled: un botón desactivado no recibe la pulsación larga que explica la habilidad.
    [...botones.children].forEach((boton, i) => boton.setAttribute('aria-disabled', String(!toca || (i > 0 && m.recargas[i - 1] > 0))));
    this.pintarReserva(toca);
    this.pintarObjetivo();
  }

  /** Los barcos del jugador que esperan en la reserva. Se pueden llamar en el turno del buque insignia, con un hueco en la línea. */
  private pintarReserva(toca: boolean) {
    const caja = this.datos.hud.querySelector<HTMLElement>('.hud-reserva')!;
    const espera = this.batalla.unidades.filter((u) => u.bando === 0 && u.puesto === 'reserva'), puede = toca ? refuerzos(this.batalla) : [];
    const clave = espera.map((u) => u.n).join();
    // Solo se rehace cuando cambia la reserva, para no quitarle el foco ni la explicación al botón que se está usando.
    if (caja.dataset.reserva !== clave) {
      caja.dataset.reserva = clave;
      caja.innerHTML = espera.map((u) => {
        const texto = `Llamar a ${u.heroe.nombre} de refuerzo. Entra con la barra de turno llena. Al entrar: ${u.heroe.talentos[0].texto} Gasta el turno del buque insignia y pide un hueco en la línea.`;
        return `<button data-a="refuerzo" data-n="${u.n}" data-ayuda="${texto}" aria-label="${texto}"><img src="${medallonUrl(u.heroe)}" alt=""></button>`;
      }).join('');
    }
    caja.hidden = !espera.length;
    for (const boton of caja.children) boton.setAttribute('aria-disabled', String(!puede.some((u) => String(u.n) === (boton as HTMLElement).dataset.n)));
  }

  /** Rellena los botones de un héroe: sus pasivas en `pasivas` y, en `botones`, el básico y sus especiales con imagen, cuenta atrás y explicación. */
  private ponerHabilidades(u: Unidad, pasivas: HTMLElement, botones: HTMLElement, mini = false) {
    const h = u.heroe;
    // Los botones solo se rehacen al cambiar de héroe, para no quitarle el foco ni la explicación al que se está usando.
    if (botones.dataset.heroe !== h.id) {
      botones.dataset.heroe = h.id;
      const boton = (a: string) => `<button ${mini ? 'class="mini"' : `data-a="${a}"`}><img alt=""><span class="cuenta"></span></button>`;
      botones.innerHTML = boton('basico') + h.especiales.map((_, i) => boton(`especial" data-n="${i + 1}`)).join('');
      pasivas.innerHTML = '<button class="mini" data-a="pasiva"><img alt=""></button>'.repeat(h.talentos.length);
    }
    const poner = (boton: Element, src: string, texto: string) => {
      boton.querySelector('img')!.src = src;
      (boton as HTMLElement).dataset.ayuda = texto;
      boton.setAttribute('aria-label', texto);
    };
    poner(botones.children[0], iconoBasico(h.id), `${h.nombreBasico} (básico): ${Math.round(h.basico * 100)} % de daño al objetivo.`);
    h.especiales.forEach((e, i) => {
      const boton = botones.children[i + 1], r = u.recargas[i];
      poner(boton, iconoHabilidad(e.id), `${e.nombre}${e.definitiva ? ' (definitiva)' : ''}: ${e.texto}` + (e.definitiva ? (r > 0 ? ` Se carga con los turnos de sus barcos: faltan ${r}.` : ' Cargada.') : r > 0 ? ` En recarga: ${turnos(r)}.` : ` Recarga: ${turnos(e.recarga)}.`));
      boton.querySelector('.cuenta')!.textContent = r > 0 ? String(r) : '';
      boton.classList.toggle('apagada', mini && r > 0);
    });
    h.talentos.forEach((t, i) => poner(pasivas.children[i], iconoPasiva(t.id), `${t.nombre} (pasiva): ${t.texto}`));
  }

  /** Panel del enemigo elegido: nombre, barra de vida, habilidades, imagen y nivel. */
  private pintarObjetivo(vida = this.objetivo?.vida ?? 0, proteccion = this.objetivo?.proteccion ?? 0, max = this.objetivo?.proteccionMax ?? 0) {
    const panel = this.datos.hud.querySelector<HTMLElement>('.hud-objetivo'), o = this.objetivo;
    if (!panel || !o) return;
    panel.hidden = false;
    panel.querySelector('b')!.textContent = o.heroe.nombre;
    panel.querySelector('figure img')!.setAttribute('src', medallonUrl(o.heroe));
    panel.querySelector('.aro')!.setAttribute('src', aroUrl(o.grado));
    panel.querySelector('.nivel')!.textContent = String(o.nivel);
    const barra = panel.querySelector<HTMLElement>('.vida i')!;
    barra.style.width = `${100 * vida / o.vidaMax}%`;
    barra.style.background = `#${colorVida(vida / o.vidaMax).toString(16)}`;
    panel.querySelector('.vida')!.setAttribute('aria-label', `Vida: ${vida} de ${o.vidaMax}`);
    const prot = panel.querySelector<HTMLElement>('.prot')!;
    const extra = Math.max(0, proteccion - o.proteccionBase);
    prot.hidden = !max;
    prot.setAttribute('aria-label', `Protección: ${proteccion} de ${max}` + (extra ? `, ${extra} extra` : ''));
    const [iExtra, iBase] = prot.children as unknown as HTMLElement[];
    iExtra.style.width = `${100 * extra / (max || 1)}%`;
    iBase.style.width = `${100 * (proteccion - extra) / (max || 1)}%`;
    const minis = panel.querySelector<HTMLElement>('.minis')!;
    // Pasivas a la izquierda y, a su derecha, el básico y las especiales.
    if (!minis.childElementCount) minis.innerHTML = '<div></div><div></div>';
    this.ponerHabilidades(o, minis.children[0] as HTMLElement, minis.children[1] as HTMLElement, true);
  }

  private decir(texto: string) {
    const p = this.datos.hud.querySelector('.solo-lectores');
    if (p) p.textContent = texto;
  }
}
