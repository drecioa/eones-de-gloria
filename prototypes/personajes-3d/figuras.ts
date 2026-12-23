// Personajes 3D hechos con formas simples de three.js y animados por código. Arte original del proyecto.
import * as THREE from 'three';

const ORO = '#e2b23c', BRONCE = '#c98a3a', ROJO = '#c8402f', LINO = '#f1ead8', NEGRO = '#1c1a26', ACERO = '#c9d2dc';

// Ajustes de las animaciones (segundos, metros y radianes).
const DURACION = { ataque: 1.3, golpe: 0.45, victoria: 1.6 };
const ALCANCE = 0.95; // distancia al objetivo en el momento del golpe
const IMPACTO = 0.5; // parte del ataque en la que el arma alcanza al objetivo

type Accion = keyof typeof DURACION;

export interface Figura {
  nombre: string;
  raiz: THREE.Group;
  /** Posición de reposo y dirección a la que mira (1 = hacia +x). */
  casa: THREE.Vector3;
  mira: number;
  accion: Accion | null;
  t: number;
  objetivo: Figura | null;
  golpeado: boolean;
  partes: Partes;
  materiales: THREE.MeshStandardMaterial[];
  /** Piezas que se mueven solas: serpientes y capa. */
  vivos: THREE.Object3D[];
}

interface Partes {
  cadera: THREE.Group; torso: THREE.Group; cabeza: THREE.Group;
  brazoD: THREE.Group; codoD: THREE.Group; manoD: THREE.Group;
  brazoI: THREE.Group; codoI: THREE.Group;
  piernaD: THREE.Group; rodillaD: THREE.Group;
  piernaI: THREE.Group; rodillaI: THREE.Group;
}

/** Herramientas para construir una figura: cada material se apunta para poder teñirla al recibir un golpe. */
class Taller {
  materiales: THREE.MeshStandardMaterial[] = [];
  mat(color: string, metal = 0, extra: THREE.MeshStandardMaterialParameters = {}) {
    const m = new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: metal ? 0.35 : 0.75, ...extra });
    this.materiales.push(m);
    return m;
  }
  pieza(padre: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.castShadow = true;
    padre.add(m);
    return m;
  }
  grupo(padre: THREE.Object3D, x = 0, y = 0, z = 0) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    padre.add(g);
    return g;
  }
}

const capsula = (r: number, largo: number) => new THREE.CapsuleGeometry(r, largo, 4, 10);
const esfera = (r: number) => new THREE.SphereGeometry(r, 16, 12);
const tubo = (arriba: number, abajo: number, alto: number, lados = 16) => new THREE.CylinderGeometry(arriba, abajo, alto, lados);

interface Traje { piel: string; pecho: THREE.Material; pelvis: THREE.Material; piernas?: THREE.Material; ojos?: string }

/** Cuerpo común. La figura mira hacia +z y sus pies están en y = 0. */
function cuerpo(t: Taller, raiz: THREE.Group, traje: Traje): Partes {
  const piel = t.mat(traje.piel);
  const cadera = t.grupo(raiz, 0, 0.88);
  t.pieza(cadera, esfera(0.17), traje.pelvis).scale.set(1.05, 0.7, 0.8);

  const pierna = (x: number) => {
    const p = t.grupo(cadera, x, -0.03);
    t.pieza(p, capsula(0.075, 0.26), piel, 0, -0.2);
    const rodilla = t.grupo(p, 0, -0.4);
    t.pieza(rodilla, capsula(0.062, 0.26), traje.piernas ?? piel, 0, -0.2);
    t.pieza(rodilla, new THREE.BoxGeometry(0.11, 0.07, 0.23), traje.piernas ?? piel, 0, -0.42, 0.05);
    return [p, rodilla] as const;
  };
  const [piernaD, rodillaD] = pierna(-0.1), [piernaI, rodillaI] = pierna(0.1);

  const torso = t.grupo(cadera, 0, 0.05);
  t.pieza(torso, tubo(0.21, 0.15, 0.42), traje.pecho, 0, 0.24).scale.z = 0.62;
  t.pieza(torso, tubo(0.05, 0.055, 0.1, 8), piel, 0, 0.49);

  const cabeza = t.grupo(torso, 0, 0.66);
  cabeza.scale.setScalar(1.12); // cabeza algo grande: se reconoce mejor de lejos
  t.pieza(cabeza, esfera(0.15), piel).scale.y = 1.08;
  // Los ojos no reciben luz: se leen bien de lejos, que es como se ven en una batalla.
  const ojo = new THREE.MeshBasicMaterial({ color: traje.ojos ?? NEGRO });
  for (const x of [-0.055, 0.055]) t.pieza(cabeza, esfera(0.024), ojo, x, 0.01, 0.132).castShadow = false;

  const brazo = (x: number) => {
    const b = t.grupo(torso, x, 0.4);
    t.pieza(b, esfera(0.08), traje.pecho);
    t.pieza(b, capsula(0.056, 0.18), piel, 0, -0.15);
    const codo = t.grupo(b, 0, -0.3);
    t.pieza(codo, capsula(0.05, 0.18), piel, 0, -0.14);
    const mano = t.grupo(codo, 0, -0.3);
    t.pieza(mano, esfera(0.06), piel);
    mano.rotation.x = 0.7; // la muñeca echa el arma hacia delante
    return [b, codo, mano] as const;
  };
  const [brazoD, codoD, manoD] = brazo(-0.27), [brazoI, codoI] = brazo(0.27);
  return { cadera, torso, cabeza, brazoD, codoD, manoD, brazoI, codoI, piernaD, rodillaD, piernaI, rodillaI };
}

// Las armas apuntan hacia +z de la mano: en reposo quedan en guardia y al bajar el brazo golpean de frente.
const alFrente = (m: THREE.Mesh) => (m.rotation.x = Math.PI / 2, m);

type Vestir = (t: Taller, p: Partes, vivos: THREE.Object3D[]) => void;
const PERSONAJES: Record<string, { nombre: string; traje: (t: Taller) => Traje; vestir: Vestir }> = {
  aquiles: {
    nombre: 'Aquiles',
    traje: (t) => {
      const bronce = t.mat(BRONCE, 0.7);
      return { piel: '#e2ab80', pecho: bronce, pelvis: t.mat('#6b4426'), piernas: bronce };
    },
    vestir: (t, p) => {
      const bronce = t.mat(BRONCE, 0.7), rojo = t.mat(ROJO);
      t.pieza(p.cadera, tubo(0.17, 0.26, 0.24), t.mat('#6b4426'), 0, -0.1);
      t.pieza(p.cabeza, new THREE.SphereGeometry(0.168, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), bronce, 0, 0.035, -0.012);
      const penacho = t.pieza(p.cabeza, new THREE.TorusGeometry(0.2, 0.035, 6, 16, Math.PI), rojo, 0, 0.0, -0.02);
      penacho.rotation.y = Math.PI / 2;
      penacho.scale.z = 0.6;
      alFrente(t.pieza(p.manoD, tubo(0.014, 0.014, 1.9, 8), t.mat('#7a5a36'), 0, 0, 0.3));
      alFrente(t.pieza(p.manoD, new THREE.ConeGeometry(0.04, 0.18, 8), t.mat(ACERO, 0.8), 0, 0, 1.34));
      const escudo = t.grupo(p.codoI, 0.09, -0.14);
      escudo.rotation.z = Math.PI / 2;
      t.pieza(escudo, tubo(0.34, 0.34, 0.035, 28), bronce);
      t.pieza(escudo, tubo(0.26, 0.26, 0.045, 28), rojo);
      t.pieza(escudo, esfera(0.08), bronce).scale.y = 0.5;
    },
  },
  medusa: {
    nombre: 'Medusa',
    traje: (t) => {
      const vestido = t.mat('#3d6b5a');
      return { piel: '#9cc79a', pecho: vestido, pelvis: vestido, ojos: '#ffb300' };
    },
    vestir: (t, p, vivos) => {
      t.pieza(p.cadera, tubo(0.16, 0.3, 0.8), t.mat('#3d6b5a'), 0, -0.44);
      t.pieza(p.cadera, new THREE.TorusGeometry(0.165, 0.025, 6, 20), t.mat(ORO, 0.7), 0, -0.04).rotation.x = Math.PI / 2;
      const verde = t.mat('#4f9a5d'), oscuro = t.mat('#2f6b3f');
      for (let i = 0; i < 9; i++) {
        // Nueve serpientes repartidas por la coronilla; cada una cuelga de un pivote que se balancea.
        const a = (i / 9) * Math.PI * 2, alto = i % 2 ? 0.34 : 0.26;
        const pivote = t.grupo(p.cabeza, Math.sin(a) * 0.09, 0.11, Math.cos(a) * 0.09 - 0.02);
        pivote.rotation.y = a;
        const curva = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, alto * 0.45, 0.07),
          new THREE.Vector3(0, alto * 0.8, 0.02), new THREE.Vector3(0, alto, 0.1),
        ]);
        t.pieza(pivote, new THREE.TubeGeometry(curva, 10, 0.022, 6), i % 2 ? verde : oscuro);
        t.pieza(pivote, esfera(0.034), i % 2 ? verde : oscuro, 0, alto, 0.11).scale.set(0.9, 0.75, 1.3);
        pivote.userData.fase = i * 1.7;
        vivos.push(pivote);
      }
    },
  },
  cesar: {
    nombre: 'Julio César',
    traje: (t) => ({ piel: '#e3b089', pecho: t.mat(ORO, 0.7), pelvis: t.mat(LINO), piernas: t.mat('#8a5a36') }),
    vestir: (t, p, vivos) => {
      const rojo = t.mat('#b3312b');
      t.pieza(p.cadera, tubo(0.17, 0.27, 0.3), t.mat(LINO), 0, -0.13);
      t.pieza(p.cabeza, new THREE.SphereGeometry(0.158, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.42), t.mat('#6b5a48'), 0, 0.012, -0.015);
      const laurel = t.pieza(p.cabeza, new THREE.TorusGeometry(0.152, 0.024, 6, 20), t.mat('#5aa04a'), 0, 0.07, -0.01);
      laurel.rotation.x = Math.PI / 2 - 0.25;
      const capa = t.grupo(p.torso, 0, 0.44, -0.14);
      t.pieza(capa, new THREE.BoxGeometry(0.46, 0.85, 0.03), rojo, 0, -0.42);
      capa.userData.capa = true;
      vivos.push(capa);
      t.pieza(p.manoD, new THREE.BoxGeometry(0.055, 0.014, 0.5), t.mat(ACERO, 0.8), 0, 0, 0.33);
      t.pieza(p.manoD, new THREE.BoxGeometry(0.16, 0.035, 0.035), t.mat(ORO, 0.7), 0, 0, 0.08);
    },
  },
  cleopatra: {
    nombre: 'Cleopatra',
    traje: (t) => {
      const lino = t.mat(LINO);
      return { piel: '#c98d5e', pecho: lino, pelvis: lino };
    },
    vestir: (t, p) => {
      const oro = t.mat(ORO, 0.7), azul = t.mat('#2f7fb8');
      const pelo = t.mat(NEGRO, 0, { side: THREE.DoubleSide });
      t.pieza(p.cadera, tubo(0.16, 0.25, 0.8), t.mat(LINO), 0, -0.44);
      t.pieza(p.cadera, new THREE.TorusGeometry(0.165, 0.025, 6, 20), oro, 0, -0.04).rotation.x = Math.PI / 2;
      t.pieza(p.torso, tubo(0.1, 0.25, 0.07, 20), oro, 0, 0.44).scale.z = 0.7;
      t.pieza(p.torso, tubo(0.085, 0.17, 0.05, 20), azul, 0, 0.465).scale.z = 0.7;
      // Peluca: casquete y una cortina abierta por delante para dejar ver la cara.
      t.pieza(p.cabeza, new THREE.SphereGeometry(0.17, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.45), pelo, 0, 0.01, -0.01);
      t.pieza(p.cabeza, new THREE.CylinderGeometry(0.168, 0.185, 0.3, 16, 1, true, Math.PI * 0.3, Math.PI * 1.4), pelo, 0, -0.1, -0.01);
      t.pieza(p.cabeza, new THREE.TorusGeometry(0.165, 0.016, 6, 20), oro, 0, 0.075, -0.01).rotation.x = Math.PI / 2;
      t.pieza(p.cabeza, new THREE.ConeGeometry(0.025, 0.1, 6), oro, 0, 0.12, 0.155);
      alFrente(t.pieza(p.manoD, tubo(0.016, 0.016, 0.8, 8), oro, 0, 0, 0.25));
      t.pieza(p.manoD, esfera(0.055), azul, 0, 0, 0.68);
    },
  },
};

export function crearFigura(id: string, x: number, z: number, mira: number): Figura {
  const { nombre, traje, vestir } = PERSONAJES[id];
  const t = new Taller(), raiz = new THREE.Group(), vivos: THREE.Object3D[] = [];
  const partes = cuerpo(t, raiz, traje(t));
  vestir(t, partes, vivos);
  raiz.position.set(x, 0, z);
  raiz.rotation.y = (mira * Math.PI) / 2;
  return { nombre, raiz, casa: raiz.position.clone(), mira, accion: null, t: 0, objetivo: null, golpeado: false, partes, materiales: t.materiales, vivos };
}

export function actuar(f: Figura, accion: Accion, objetivo: Figura | null = null) {
  Object.assign(f, { accion, t: 0, objetivo, golpeado: false });
}

const suave = (x: number) => x * x * (3 - 2 * x);
/** 0 fuera de [a, b]; dentro sube hasta 1 en el centro y vuelve a bajar. */
const pico = (x: number, a: number, b: number) => (x <= a || x >= b ? 0 : Math.sin(((x - a) / (b - a)) * Math.PI));
const tramo = (x: number, a: number, b: number) => suave(Math.min(1, Math.max(0, (x - a) / (b - a))));

/** Coloca todas las articulaciones de la figura para el instante `ahora`. Se llama una vez por cuadro. */
export function animar(f: Figura, ahora: number, dt: number) {
  const p = f.partes, fase = ahora * 2 + f.casa.x + f.casa.z;
  // Reposo: respiración, brazos sueltos y el arma un poco levantada.
  const respira = Math.sin(fase);
  let avance = 0, retroceso = 0, salto = 0, inclina = 0.04 * respira, zancada = 0;
  let hombroD = -0.15 + 0.05 * respira, codoD = -0.55, hombroI = 0.05 - 0.05 * respira, codoI = -0.9;
  let rojo = 0;

  if (f.accion) {
    f.t += dt;
    const u = Math.min(1, f.t / DURACION[f.accion]);
    if (f.accion === 'ataque' && f.objetivo) {
      // Carrera hasta el objetivo, golpe de arriba abajo y vuelta a su sitio.
      avance = tramo(u, 0, 0.38) - tramo(u, 0.62, 1);
      zancada = pico(u, 0, 0.38) + pico(u, 0.62, 1);
      inclina = 0.25 * zancada + 0.35 * pico(u, 0.4, 0.62);
      hombroD = -0.15 - 2.6 * tramo(u, 0.2, 0.42) + 1.9 * tramo(u, 0.44, IMPACTO + 0.02) + 0.7 * tramo(u, 0.62, 0.8);
      codoD = -0.55 - 0.6 * pico(u, 0.2, 0.46) + 0.5 * pico(u, 0.44, 0.7);
      if (u >= IMPACTO && !f.golpeado) {
        f.golpeado = true;
        actuar(f.objetivo, 'golpe');
      }
    } else if (f.accion === 'golpe') {
      inclina = -0.45 * pico(u, 0, 1);
      retroceso = 0.25 * pico(u, 0, 1);
      rojo = 1 - u;
    } else if (f.accion === 'victoria') {
      const k = pico(u, 0, 1) ** 0.5;
      hombroD = -0.15 - 2.7 * k;
      codoD = -0.55 + 0.35 * k;
      salto = 0.25 * Math.abs(Math.sin(u * Math.PI * 3)) * k;
    }
    if (u >= 1) f.accion = null;
  }

  const meta = f.objetivo && f.accion === 'ataque' ? f.objetivo.casa : f.casa;
  const paso = meta.clone().sub(f.casa);
  const largo = Math.max(0, paso.length() - ALCANCE);
  f.raiz.position.copy(f.casa).addScaledVector(paso.normalize(), largo * avance);
  f.raiz.position.x -= f.mira * retroceso;
  f.raiz.position.y = salto;

  const corre = Math.sin(f.t * 16) * zancada;
  p.cadera.position.y = 0.88 + 0.012 * respira - 0.05 * zancada;
  p.torso.rotation.x = inclina;
  p.torso.scale.setScalar(1 + 0.012 * respira);
  p.cabeza.rotation.y = 0.12 * Math.sin(fase * 0.4);
  p.brazoD.rotation.x = hombroD;
  p.codoD.rotation.x = codoD;
  p.brazoI.rotation.x = hombroI + 0.5 * corre;
  p.codoI.rotation.x = codoI;
  p.piernaD.rotation.x = -0.9 * corre;
  p.piernaI.rotation.x = 0.9 * corre;
  p.rodillaD.rotation.x = Math.max(0, corre) * 1.1;
  p.rodillaI.rotation.x = Math.max(0, -corre) * 1.1;

  for (const v of f.vivos) {
    if (v.userData.capa) v.rotation.x = 0.12 + 0.05 * respira + 0.9 * zancada;
    else v.rotation.x = 0.25 * Math.sin(ahora * 3 + v.userData.fase);
  }
  for (const m of f.materiales) m.emissive.setRGB(0.9 * rojo, 0.05 * rojo, 0.05 * rojo);
}
