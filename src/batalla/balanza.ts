// La balanza de Anubis, con el corazón a la izquierda de la pantalla y la pluma de Maat a la derecha. Solo sale en «Peso del corazón».
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

type V = THREE.Vector3;
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { PI, sin, cos, exp, abs, max } = Math;
const campana = (x: number, ancho: number) => exp(-((x / ancho) ** 2));
const curva = (puntos: number[][]) => new THREE.CatmullRomCurve3(puntos.map(([x, y, z = 0]) => v3(x, y, z)));
const perfil = (puntos: number[][]) => puntos.map(([r, y]) => new THREE.Vector2(r, y));

/** Pinta cada vértice y junta las piezas en una sola malla. */
function pintar(g: THREE.BufferGeometry, color: (p: V, i: number) => THREE.Color) {
  const p = g.attributes.position as THREE.BufferAttribute, c = new Float32Array(p.count * 3), q = v3();
  for (let i = 0; i < p.count; i++) color(q.fromBufferAttribute(p, i), i).toArray(c, i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  return g;
}
const unir = (gs: THREE.BufferGeometry[]) => mergeGeometries(gs.map((g) => { const s = g.index ? g.toNonIndexed() : g; s.deleteAttribute('uv'); return s; }));
/** Tubo que se afina: `r` da el radio de 0 a 1. */
function tubo(c: THREE.Curve<V>, r: (k: number) => number, tramos = 24, lados = 8) {
  const g = new THREE.TubeGeometry(c, tramos, 1, lados), p = g.attributes.position as THREE.BufferAttribute, q = v3();
  for (let i = 0; i < p.count; i++) { const k = Math.floor(i / (lados + 1)) / tramos, centro = c.getPointAt(k); q.fromBufferAttribute(p, i).sub(centro).multiplyScalar(r(k)).add(centro); p.setXYZ(i, q.x, q.y, q.z); }
  g.computeVertexNormals();
  return g;
}

// ---- Corazón: un músculo con sus surcos, la aorta y las venas que lo recorren ----

const ROJO = new THREE.Color('#8e1420'), HONDO = new THREE.Color('#3d060d'), GRASA = new THREE.Color('#c98a5a'), ARTERIA = new THREE.Color('#b8323a'), VENA = new THREE.Color('#4a2a5c');
/** Superficie del corazón en la dirección `d`: ancho arriba, con la punta abajo y a un lado, y un surco entre los dos ventrículos. */
function pared(d: V) {
  const abajo = max(0, -d.y), surco = campana(d.x - 0.28 - 0.35 * d.y, 0.13) * max(0, d.z + 0.35);
  const r = 1 - 0.09 * surco - 0.07 * campana(d.y - 0.42, 0.11) + 0.10 * campana(d.y - 0.70, 0.22) * abs(d.x) + 0.012 * sin(d.x * 17 + d.y * 9) * sin(d.y * 14 + d.z * 6);
  const p = v3(d.x * 0.118 * (1 - 0.42 * abajo ** 1.4), d.y * (d.y < 0 ? 0.150 : 0.105), d.z * 0.095 * (1 - 0.34 * abajo ** 1.4)).multiplyScalar(r);
  p.x += 0.045 * abajo ** 2;
  return p;
}
function hacerCorazon() {
  const g = new THREE.IcosahedronGeometry(1, 17), p = g.attributes.position as THREE.BufferAttribute, d = v3(), c = new THREE.Color(), normales = g.attributes.normal as THREE.BufferAttribute;
  pintar(g, (q) => {
    d.copy(q).normalize();
    const fibra = 0.5 + 0.5 * sin(d.x * 26 + d.y * 34 + 5 * sin(d.y * 4));
    return c.copy(ROJO).lerp(HONDO, 0.30 * fibra + 0.45 * campana(d.x - 0.28 - 0.35 * d.y, 0.09) * max(0, d.z + 0.35)).lerp(GRASA, 0.65 * campana(d.y - 0.42 - 0.05 * sin(d.x * 11), 0.10));
  });
  const a = v3(), b = v3(), e = v3(), tan = v3();
  for (let i = 0; i < p.count; i++) { // la normal sale de la propia forma: así las caras sueltas no se notan
    d.fromBufferAttribute(p, i).normalize();
    tan.set(abs(d.y) > 0.9 ? 1 : 0, abs(d.y) > 0.9 ? 0 : 1, 0).cross(d).normalize();
    pared(e.copy(d).addScaledVector(tan, 0.02).normalize()).sub(a.copy(pared(d))).cross(pared(b.crossVectors(d, tan).multiplyScalar(0.02).add(d).normalize()).sub(a)).normalize().toArray(normales.array, i * 3);
    a.toArray(p.array, i * 3);
  }
  const vaso = (puntos: number[][], r: number, color: THREE.Color, fin = r) => pintar(tubo(curva(puntos), (k) => r + (fin - r) * k, 18, 9), (q) => c.copy(color).lerp(HONDO, 0.25 + 0.25 * sin(q.y * 160)));
  /** Vaso pegado a la pared, por las direcciones que se le den. */
  const rama = (dirs: number[][], r: number, color: THREE.Color) => pintar(tubo(new THREE.CatmullRomCurve3(new THREE.CatmullRomCurve3(dirs.map(([x, y, z]) => v3(x, y, z))).getPoints(14).map((q) => pared(q.normalize()).multiplyScalar(1.015))), (k) => r * (1 - 0.75 * k), 22, 6), () => color);
  const boca = (x: number, y: number, z: number, r: number, inclina: number) => pintar(new THREE.TorusGeometry(r, r * 0.32, 7, 14).rotateX(PI / 2).rotateZ(inclina).translate(x, y, z), () => ARTERIA);
  return unir([g,
    vaso([[0.005, 0.06, 0], [0.0, 0.135, 0.01], [-0.025, 0.178, 0], [-0.068, 0.165, -0.015], [-0.080, 0.10, -0.04]], 0.030, ARTERIA, 0.022), // cayado de la aorta
    vaso([[-0.012, 0.165, 0], [-0.004, 0.215, 0.004]], 0.012, ARTERIA), vaso([[-0.036, 0.172, 0], [-0.038, 0.222, 0]], 0.011, ARTERIA), vaso([[-0.058, 0.165, -0.008], [-0.076, 0.208, -0.008]], 0.010, ARTERIA),
    boca(-0.004, 0.215, 0.004, 0.012, -0.15), boca(-0.038, 0.222, 0, 0.011, 0), boca(-0.076, 0.208, -0.008, 0.010, 0.35),
    vaso([[0.045, 0.05, 0.05], [0.035, 0.115, 0.045], [0.068, 0.148, 0.015], [0.108, 0.150, -0.01]], 0.026, VENA, 0.019), boca(0.108, 0.150, -0.01, 0.019, -PI / 2),
    vaso([[-0.072, 0.03, 0.01], [-0.088, 0.115, 0.012], [-0.092, 0.170, 0.012]], 0.020, VENA), boca(-0.092, 0.170, 0.012, 0.020, 0.05),
    rama([[0.42, 0.45, 0.8], [0.30, 0.1, 0.95], [0.14, -0.35, 0.93], [0.06, -0.8, 0.55]], 0.0062, ARTERIA), rama([[0.30, 0.1, 0.95], [0.62, -0.1, 0.78], [0.72, -0.5, 0.5]], 0.0045, ARTERIA),
    rama([[0.18, -0.25, 0.95], [-0.2, -0.45, 0.87], [-0.35, -0.75, 0.55]], 0.0042, VENA), rama([[-0.35, 0.42, 0.84], [-0.62, 0.1, 0.78], [-0.60, -0.35, 0.72]], 0.0055, VENA), rama([[-0.62, 0.1, 0.78], [-0.25, 0.02, 0.97], [-0.05, -0.12, 0.99]], 0.0036, ARTERIA),
  ]);
}
export const corazon = new THREE.Mesh(hacerCorazon(), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.42, clearcoat: 0.8, clearcoatRoughness: 0.22, emissive: '#5a0410', emissiveIntensity: 0.55 }));

// ---- Pluma de Maat: de avestruz, de pie y con la punta vencida; cada barba es una tira suelta ----

function hacerPluma() {
  const raquis = curva([[-0.035, 0], [-0.020, 0.12], [0.0, 0.26], [0.035, 0.375], [0.090, 0.418], [0.135, 0.392]]), pos: number[] = [], col: number[] = [], BARBAS = 74;
  const claro = new THREE.Color('#fffaf0'), sombra = new THREE.Color('#8f7a58'), c = new THREE.Color();
  for (let capa = 0; capa < 2; capa++) for (const s of [-1, 1]) for (let i = 0; i < BARBAS; i++) {
    const k = 0.13 + 0.87 * ((i + capa * 0.5) / BARBAS), o = raquis.getPointAt(Math.min(1, k)), t = raquis.getTangentAt(Math.min(1, k)), lado = v3(-t.y * -s, t.x * -s, 0);
    const largo = 0.118 * (0.42 + 0.58 * sin(PI * Math.min(1, k * 0.72))) * (1 - 0.45 * max(0, k - 0.8) / 0.2) * (0.86 + 0.14 * sin(i * 2.4 + capa)) * (capa ? 0.80 : 1), ancho = 0.0034, riza = 0.045 * (0.6 + 0.4 * sin(i * 1.7 + s)), tono = 0.10 * sin(i * 2.4) + 0.12 * sin(i * 0.9 + s);
    let antes: V[] | null = null;
    for (let j = 0; j <= 5; j++) { // sale hacia arriba, se abre y la punta cae
      const u = j / 5, q = o.clone().addScaledVector(lado, largo * 0.86 * sin(u * 1.4)).addScaledVector(t, largo * (1.05 * u - 0.38 * u * u)).add(v3(0, -riza * u ** 3, (capa ? -1 : 1) * (0.006 + 0.026 * sin(u * 2.2)) + 0.004 * sin(i * 3.1)));
      const w = t.clone().multiplyScalar(ancho * (1 - 0.72 * u)), ahora = [q.clone().sub(w), q.clone().add(w)];
      if (antes) for (const p of [antes[0], antes[1], ahora[0], ahora[0], antes[1], ahora[1]]) { pos.push(p.x, p.y, p.z); c.copy(sombra).lerp(claro, Math.min(1, max(0, 0.08 + u * 0.95 + tono - (capa ? 0.25 : 0)))).toArray(col, col.length); }
      antes = ahora;
    }
  }
  const barbas = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  barbas.computeVertexNormals();
  return unir([barbas, pintar(tubo(raquis, (k) => 0.0088 * (1 - 0.75 * k), 30, 6), () => c.set('#c08a2e')).translate(0, 0, 0.006)]);
}

// ---- Balanza ----

export const balanza = new THREE.Group();
const cruz = new THREE.Group(), platos: THREE.Group[] = [], BRAZO = 0.46, EJE = -0.30;
{
  // oro batido: unas abolladuras suaves le quiebran el brillo
  const lado = 128, datos = new Uint8Array(lado * lado * 4).fill(255), golpes = Array.from({ length: 150 }, (_, i) => [(i * 0.618034) % 1, (i * 0.754878) % 1, 0.035 + 0.03 * ((i * 0.41) % 1)]);
  for (let i = 0; i < lado * lado; i++) {
    let h = 1;
    for (const [x, y, r] of golpes) { const dx = abs((i % lado) / lado - x), dy = abs(Math.floor(i / lado) / lado - y); h = Math.min(h, Math.hypot(Math.min(dx, 1 - dx), Math.min(dy, 1 - dy)) / r); }
    datos.fill(90 + 165 * h ** 2, i * 4, i * 4 + 3);
  }
  const batido = new THREE.DataTexture(datos, lado, lado);
  batido.wrapS = batido.wrapT = THREE.RepeatWrapping;
  batido.repeat.set(8, 1.5);
  batido.magFilter = THREE.LinearFilter;
  batido.minFilter = THREE.LinearMipmapLinearFilter;
  batido.generateMipmaps = batido.needsUpdate = true;
  const metal = (color: string, roughness: number, extra = {}) => new THREE.MeshStandardMaterial({ color, metalness: 0.95, roughness, side: THREE.DoubleSide, ...extra });
  const oro = metal('#e2a63a', 0.30), viejo = metal('#a8701f', 0.42), chapa = metal('#e2a63a', 0.34, { bumpMap: batido, bumpScale: 1.4 }), esmalte = new THREE.MeshPhysicalMaterial({ color: '#2b1f9a', roughness: 0.28, clearcoat: 0.7, side: THREE.DoubleSide }), turquesa = new THREE.MeshPhysicalMaterial({ color: '#128a92', roughness: 0.3, clearcoat: 0.7 });
  const pieza = (a: THREE.Object3D, m: THREE.Material, ...gs: THREE.BufferGeometry[]) => { const o = new THREE.Mesh(gs.length > 1 ? unir(gs) : gs[0], m); o.castShadow = true; a.add(o); };
  const torno = (puntos: number[][], seg = 28) => new THREE.LatheGeometry(perfil(puntos), seg);

  // remate: el disco del sol entre dos alas de plumas esmaltadas
  pieza(balanza, oro, new THREE.CylinderGeometry(0.050, 0.050, 0.022, 28).rotateX(PI / 2), new THREE.TorusGeometry(0.052, 0.011, 9, 30));
  pieza(balanza, turquesa, new THREE.SphereGeometry(0.036, 18, 10).scale(1, 1, 0.55).translate(0, 0, 0.008));
  const plumas: THREE.BufferGeometry[][] = [[], [], []];
  for (const s of [-1, 1]) for (let f = 0; f < 3; f++) for (let i = 0; i < 9 - f; i++) { // tres filas solapadas, de la larga de detrás a la corta de delante
    const k = i / (8 - f), largo = (0.115 - 0.030 * f) * (0.62 + 0.38 * sin(PI * (0.25 + 0.6 * k)));
    plumas[f].push(new THREE.CapsuleGeometry(0.0125, largo, 3, 7).scale(1, 1, 0.42).translate(0, -largo / 2, 0).rotateZ(s * (0.25 + 0.95 * k)).translate(s * (0.055 + 0.150 * k), 0.022 - 0.016 * k * k, 0.009 * f - 0.006));
  }
  [oro, esmalte, turquesa].forEach((m, f) => pieza(balanza, m, ...plumas[f]));
  pieza(balanza, oro, ...[-1, 1].map((s) => tubo(curva([[s * 0.045, 0.026, 0.010], [s * 0.13, 0.036, 0.012], [s * 0.225, 0.010, 0.006]]), (k) => 0.013 - 0.006 * k, 14, 8)));
  // fiel: columna en forma de loto
  pieza(balanza, oro, torno([[0.0, -0.045], [0.020, -0.050], [0.026, -0.062], [0.014, -0.074], [0.012, -0.150], [0.022, -0.162], [0.014, -0.176], [0.020, -0.215], [0.046, -0.262], [0.050, EJE], [0.040, -0.345], [0.012, -0.372], [0.018, -0.386], [0.0, -0.412]]));
  pieza(balanza, esmalte, torno([[0.0135, -0.082], [0.0165, -0.086], [0.0165, -0.142], [0.0135, -0.146]]), new THREE.SphereGeometry(0.034, 18, 12).scale(1, 1, 0.5).translate(0, EJE, 0.042));
  pieza(balanza, oro, new THREE.TorusGeometry(0.036, 0.007, 8, 26).translate(0, EJE, 0.044));

  // cruz: brazo torneado que se arquea, con capullos de loto en las puntas
  cruz.position.y = EJE;
  const arco = (g: THREE.BufferGeometry) => { const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = abs(p.getX(i)) / BRAZO; p.setY(i, p.getY(i) + 0.075 * sin(PI * x ** 0.8) * (1 - 0.25 * x)); } g.computeVertexNormals(); return g; };
  const medio = [[0.030, 0.0], [0.030, 0.045], [0.022, 0.060], [0.026, 0.075], [0.018, 0.090], [0.0175, 0.15], [0.017, 0.21], [0.0165, 0.27], [0.024, 0.285], [0.024, 0.300], [0.015, 0.312], [0.014, 0.36], [0.013, 0.405], [0.021, 0.418], [0.013, 0.430], [0.013, BRAZO]].flatMap(([r, x], i, m) => (i ? [1, 2, 3] : [3]).map((j) => { const [r0, x0] = m[max(0, i - 1)]; return [r0 + (r - r0) * j / 3, x0 + (x - x0) * j / 3]; })); // con tramos cortos, para que se doble sin esquinas
  pieza(cruz, oro, arco(torno([...medio.slice(1).reverse().map(([r, x]) => [r, -x]), ...medio], 16).rotateZ(-PI / 2)));
  for (const s of [-1, 1]) {
    const capullo = (r: number, l: number) => torno([[0.010, 0], [r * 0.8, l * 0.25], [r, l * 0.48], [r * 0.62, l * 0.8], [0, l]], 14).rotateZ(-s * PI / 2).translate(s * BRAZO, 0, 0);
    pieza(cruz, esmalte, capullo(0.030, 0.082));
    pieza(cruz, oro, ...Array.from({ length: 6 }, (_, i) => tubo(curva([[0.012, 0.0], [0.031, 0.026], [0.033, 0.046], [0.021, 0.070]]), (k) => 0.0085 * (1 - 0.8 * k), 8, 5).rotateY(i * PI / 3).rotateZ(-s * PI / 2).translate(s * BRAZO, 0, 0)), new THREE.TorusGeometry(0.017, 0.006, 7, 16).rotateY(PI / 2).translate(s * BRAZO, 0, 0));
    pieza(cruz, esmalte, arco(new THREE.CylinderGeometry(0.0205, 0.0205, 0.075, 14, 6, true).rotateZ(PI / 2).translate(s * 0.15, 0, 0)));

    // plato hondo de oro batido que cuelga de tres cadenas
    const plato = new THREE.Group(), HONDO_ = -0.43, R = 0.185, eslabones: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 3; i++) {
      const a = i * 2.0944 + 0.5236, de = v3(0, -0.055, 0), hasta = v3(cos(a) * R, HONDO_ + 0.012, sin(a) * R), n = 15, giro = new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), hasta.clone().sub(de).normalize());
      for (let j = 0; j < n; j++) { const o = de.clone().lerp(hasta, (j + 0.5) / n); eslabones.push(new THREE.TorusGeometry(0.0105, 0.0033, 4, 8).scale(0.72, 1.55, 1).rotateY(j % 2 ? PI / 2 : 0).applyQuaternion(giro).translate(o.x, o.y, o.z)); }
      eslabones.push(new THREE.SphereGeometry(0.0125, 9, 7).translate(hasta.x, hasta.y - 0.006, hasta.z));
    }
    pieza(plato, viejo, ...eslabones);
    pieza(plato, oro, new THREE.TorusGeometry(0.020, 0.0058, 7, 18).translate(0, -0.022, 0), torno([[0, -0.036], [0.022, -0.044], [0.026, -0.052], [0.018, -0.060], [0, -0.064]], 18));
    pieza(plato, chapa, torno([[0.0, HONDO_ - 0.078], [0.06, HONDO_ - 0.074], [0.115, HONDO_ - 0.056], [0.155, HONDO_ - 0.029], [0.180, HONDO_ + 0.002]], 44));
    pieza(plato, oro, new THREE.TorusGeometry(R, 0.0095, 8, 48).rotateX(PI / 2).translate(0, HONDO_ + 0.004, 0), new THREE.TorusGeometry(0.156, 0.0045, 6, 44).rotateX(PI / 2).translate(0, HONDO_ - 0.031, 0), torno([[0, HONDO_ - 0.074], [0.030, HONDO_ - 0.080], [0.016, HONDO_ - 0.092], [0.020, HONDO_ - 0.104], [0, HONDO_ - 0.122]], 18));
    pieza(plato, esmalte, ...Array.from({ length: 18 }, (_, i) => new THREE.SphereGeometry(0.0105, 8, 6).scale(1, 0.8, 0.6).translate(0, 0, 0.172).rotateY(i * PI / 9).translate(0, HONDO_ - 0.013, 0)));
    platos.push(plato);
    balanza.add(plato);
  }
  corazon.position.y = -0.345;
  platos[0].add(corazon);
  const pluma = new THREE.Mesh(hacerPluma(), new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.85, emissive: '#fff2d8', emissiveIntensity: 0.10 }));
  pluma.position.set(-0.02, -0.505, 0.02);
  platos[1].add(pluma);
  corazon.castShadow = pluma.castShadow = true;
  balanza.add(cruz);
  balanza.visible = false;
}
/** `giro` en radianes: con él positivo baja el plato del corazón. */
export function inclinar(giro: number) {
  cruz.rotation.z = giro;
  platos.forEach((p, i) => { const s = i ? 1 : -1; p.position.set(s * BRAZO * cos(giro), EJE + s * BRAZO * sin(giro), 0); });
}
