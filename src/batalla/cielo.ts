// El cielo de las batallas aéreas: muy abajo, un río separa el territorio de cada bando. Está quieto, y las aeronaves, suspendidas en su sitio.
import * as THREE from 'three';

/** Cuánto gira la línea de batalla: los bandos se miran en diagonal, como en tierra. */
export const OBLICUA = 0.5;
const SUELO = -14, TIERRAS = [
  { lado: -1, suelo: '#6f9a58', monte: ['#4f7d4a', '#5f8c55'], casa: ['#b8b2a2', '#9aa3ad'] },
  { lado: 1, suelo: '#c2a468', monte: ['#a87c4a', '#b98d58'], casa: ['#d8c090', '#a8583c'] },
];
export const cieloAbierto = new THREE.Group();

type Bulto = [color: string, talla: number[], sitio: number[]];
/** Todos los bultos de una misma forma, en una sola llamada de dibujo. */
function juntar(geo: THREE.BufferGeometry, bultos: Bulto[]) {
  const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: 0.9 }), bultos.length), m4 = new THREE.Matrix4(), c = new THREE.Color();
  bultos.forEach(([color, t, s], i) => {
    m.setMatrixAt(i, m4.makeScale(t[0], t[1], t[2]).setPosition(s[0], s[1], s[2]));
    m.setColorAt(i, c.set(color));
  });
  m.frustumCulled = false;
  return m;
}
// Azar con semilla: el paisaje sale siempre igual.
let semilla = 11;
const azar = (a: number, b: number) => a + ((semilla = (semilla * 16807) % 2147483647) / 2147483647) * (b - a);

const cajas: Bulto[] = [['#3f7fb0', [16, 1, 400], [0, SUELO - 0.8, -90]]], nubes: Bulto[] = [];
for (const { lado, suelo, monte, casa } of TIERRAS) {
  cajas.push([suelo, [200, 1, 400], [lado * 106, SUELO - 0.5, -90]]);
  // Montañas escalonadas a los lados y al fondo, y pueblos junto al río.
  for (let i = 0; i < 13; i++) {
    const x = lado * azar(26, 80), z = azar(-120, -25), alto = azar(4, 13), ancho = azar(9, 16);
    for (let k = 0; k < 3; k++) cajas.push([k === 2 && alto > 9 ? '#f2f4f8' : monte[i % 2], [ancho * (1 - k * 0.3), alto / 3, ancho * (1 - k * 0.3)], [x, SUELO + (alto * (k + 0.5)) / 3, z]]);
  }
  for (let i = 0; i < 26; i++) { const alto = azar(0.7, 2.6), ancho = azar(1, 2.2); cajas.push([casa[i % 2], [ancho, alto, ancho], [lado * azar(10, 30), SUELO + alto / 2, azar(-70, 4)]]); }
}
for (let i = 0; i < 12; i++) {
  const x = (i % 2 ? 1 : -1) * azar(6, 50), y = azar(1, 9), z = azar(-100, -35);
  for (let k = 0; k < 5; k++) { const r = azar(1.2, 2.6); nubes.push(['#ffffff', [r, r * 0.6, r], [x + k * 1.9 - 4, y + azar(-0.3, 0.3), z + azar(-1, 1)]]); }
}
const paisaje = juntar(new THREE.BoxGeometry(1, 1, 1), cajas);
paisaje.rotation.y = OBLICUA;
// El suelo está muy por debajo: se adelanta para que el río se vea justo entre los dos bandos.
paisaje.position.set(Math.cos(OBLICUA) * 20, 0, -Math.sin(OBLICUA) * 20);
cieloAbierto.add(paisaje, juntar(new THREE.SphereGeometry(1, 20, 14), nubes));
