// El mar de las batallas navales: olas, cielo del atardecer y la espuma que dejan los barcos.
import * as THREE from 'three';
import cielo from '../../public/retratos/mar.webp?url';
import { mundo } from './tiempo.ts';

/** Color de la bruma en el horizonte. */
export const HORIZONTE = '#b8685a';
/** Olas largas: dirección, longitud en metros, altura y rapidez. Las usan igual la tarjeta gráfica y los barcos al cabecear. */
const OLAS = [[0.94, 0.34, 9.5, 0.085, 1.15], [0.62, -0.78, 6.1, 0.05, 1.4], [-0.35, 0.94, 3.7, 0.026, 1.7], [0.99, -0.12, 2.3, 0.014, 2.1]];
const fase = ([x, z, l, , v]: number[]) => ({ k: 6.2832 / l, x, z, v });
/** Altura del agua en un punto. */
export function altura(x: number, z: number) {
  return OLAS.reduce((y, o) => { const f = fase(o); return y + o[3] * Math.sin((x * f.x + z * f.z) * f.k + mundo.t * f.v); }, 0);
}

/** Rizos pequeños: relieve que se repite, calculado al cargar. */
function rizos(lado: number) {
  const h = new Float32Array(lado * lado), datos = new Uint8Array(lado * lado * 4);
  for (let n = 0; n < 46; n++) {
    const kx = Math.round((Math.random() - 0.5) * 22), kz = Math.round((Math.random() - 0.5) * 22), a = 1 / (2 + Math.hypot(kx, kz)), f = Math.random() * 6.28;
    for (let i = 0; i < h.length; i++) h[i] += a * Math.sin(((kx * (i % lado) + kz * Math.floor(i / lado)) / lado) * 6.2832 + f);
  }
  for (let y = 0; y < lado; y++) for (let x = 0; x < lado; x++) {
    const en = (i: number, j: number) => h[((j + lado) % lado) * lado + ((i + lado) % lado)];
    datos.set([(en(x + 1, y) - en(x - 1, y)) * 190 + 128, (en(x, y + 1) - en(x, y - 1)) * 190 + 128, en(x, y) * 60 + 128, 255], (y * lado + x) * 4);
  }
  const t = new THREE.DataTexture(datos, lado, lado);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = t.needsUpdate = true;
  t.anisotropy = 4;
  return t;
}

// ---- Espuma: una textura vista desde arriba en la que los barcos pintan su estela y que se va borrando sola ----

const LADO = 512, CAMPO = { x: 44, z: 34, cz: -5 }; // metros que cubre
const estelas = [0, 1].map(() => new THREE.WebGLRenderTarget(LADO, LADO, { type: THREE.HalfFloatType, depthBuffer: false }));
const lienzoEspuma = new THREE.Scene(), vista = new THREE.OrthographicCamera(-CAMPO.x / 2, CAMPO.x / 2, CAMPO.z / 2, -CAMPO.z / 2, -1, 1);
const cuadrado = new THREE.PlaneGeometry(1, 1);
const borrado = new THREE.Mesh(cuadrado, new THREE.ShaderMaterial({
  uniforms: { antes: { value: null }, queda: { value: 1 } },
  vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy * 2., 0., 1.); }',
  fragmentShader: `uniform sampler2D antes; uniform float queda; varying vec2 u;
    void main() { float p = 1.4 / ${LADO}.; vec4 c = texture2D(antes, u) * .6 + (texture2D(antes, u + vec2(p, 0.)) + texture2D(antes, u - vec2(p, 0.)) + texture2D(antes, u + vec2(0., p)) + texture2D(antes, u - vec2(0., p))) * .1; gl_FragColor = vec4(max(0., c.r * queda - .0006), 0., 0., 1.); }`,
  depthTest: false, depthWrite: false,
}));
borrado.frustumCulled = false;
/** Manchas de este cuadro: rojo, espuma que se queda; verde, sombra y reflejo del casco, que se mueven con él. */
const MANCHAS = 64;
const manchas = new THREE.InstancedMesh(cuadrado, new THREE.ShaderMaterial({
  vertexShader: 'varying vec2 u; varying vec3 c; void main() { u = uv * 2. - 1.; c = instanceColor; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.); }',
  fragmentShader: `varying vec2 u; varying vec3 c;
    void main() { float d = dot(u, u), borde = smoothstep(1., .55, d); gl_FragColor = vec4(c.r * borde * mix(1., smoothstep(.25, .7, d), c.b), c.g * borde, 0., 1.); }`,
  transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
}), MANCHAS);
manchas.setColorAt(0, new THREE.Color());
manchas.frustumCulled = false;
manchas.renderOrder = 1;
lienzoEspuma.add(borrado, manchas);
let n = 0;
const m4 = new THREE.Matrix4(), giro = new THREE.Quaternion(), eje = new THREE.Vector3(0, 0, 1), tinta = new THREE.Color();
/** Pinta en el agua: `largo` y `ancho` en metros, `rumbo` como el giro de los barcos. `hueca` deja la espuma solo en el borde. */
export function manchar(x: number, z: number, largo: number, ancho: number, rumbo: number, espuma: number, sombra = 0, hueca = 0) {
  if (n >= MANCHAS) return;
  m4.compose(new THREE.Vector3(x, CAMPO.cz - z, 0), giro.setFromAxisAngle(eje, rumbo), new THREE.Vector3(largo, ancho, 1));
  manchas.setMatrixAt(n, m4);
  manchas.setColorAt(n++, tinta.setRGB(espuma, sombra, hueca, THREE.LinearSRGBColorSpace));
}

const SOL = new THREE.Vector3(0.21, 0.075, -1).normalize();
const material = new THREE.ShaderMaterial({
  uniforms: { t: { value: 0 }, luz: { value: 1 }, rizos: { value: rizos(256) }, estela: { value: null }, sol: { value: SOL }, lejos: { value: 1 } },
  vertexShader: `uniform float t; varying vec3 p; varying vec2 pend;
    void main() {
      p = (modelMatrix * vec4(position, 1.)).xyz; pend = vec2(0.); vec2 q = p.xz; float a, cerca = 1. - smoothstep(40., 90., -q.y);
      ${OLAS.map((o) => { const f = fase(o); return `a = dot(q, vec2(${f.x.toFixed(3)}, ${f.z.toFixed(3)})) * ${f.k.toFixed(4)} + t * ${f.v.toFixed(3)}; p.y += ${o[3].toFixed(4)} * sin(a) * cerca; pend += vec2(${f.x.toFixed(3)}, ${f.z.toFixed(3)}) * ${(o[3] * f.k).toFixed(4)} * cos(a) * cerca;`; }).join('\n')}
      gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
    }`,
  fragmentShader: `uniform float t, luz, lejos; uniform sampler2D rizos, estela; uniform vec3 sol; varying vec3 p; varying vec2 pend;
    vec3 cielo(vec3 d) {
      float s = max(0., dot(normalize(vec3(d.x, 0., d.z)), normalize(vec3(sol.x, 0., sol.z)))), h = clamp(d.y, 0., 1.);
      vec3 bajo = mix(vec3(.42, .13, .14), vec3(1.25, .42, .11), pow(s, 6.)), alto = vec3(.10, .055, .17);
      return mix(bajo, alto, pow(h, .42));
    }
    void main() {
      vec3 v = cameraPosition - p; float lejania = length(v); v /= lejania;
      vec3 a = texture2D(rizos, p.xz * vec2(.13, .19) + t * vec2(.012, .017)).xyz - .5, b = texture2D(rizos, mat2(.80, .60, -.60, .80) * p.xz * vec2(.37, .47) + t * vec2(-.024, .019)).xyz - .5, c = texture2D(rizos, p.xz * .031 + t * vec2(.006, -.004)).xyz - .5;
      float calmo = 1. / (1. + lejania * .018 / lejos);
      vec2 g = pend * 1.15 + (a.xy * .50 + b.xy * mat2(.80, -.60, .60, .80) * .30 * smoothstep(70. * lejos, 18. * lejos, lejania)) * calmo + c.xy * .26;
      vec3 nor = normalize(vec3(-g.x, 1., -g.y));
      float f = .03 + .97 * pow(1. - max(0., dot(nor, v)), 5.); vec3 r = reflect(-v, nor); r.y = abs(r.y);
      vec3 hondo = vec3(.006, .040, .075), claro = vec3(.012, .13, .17); float cresta = smoothstep(-.05, .16, p.y + a.z * .06);
      vec3 col = mix(hondo, claro, cresta * .75) * (1. + .5 * a.z) + cielo(r) * f * .62;
      float brillo = max(0., dot(r, sol)); col += vec3(1.7, .72, .22) * (pow(brillo, 320.) * 2.2 + pow(brillo, 60.) * .16);
      vec2 u = vec2(p.x / ${CAMPO.x}. + .5, (${CAMPO.cz.toFixed(1)} - p.z) / ${CAMPO.z}. + .5); vec2 e = texture2D(estela, u).rg * step(0., u.x) * step(u.x, 1.) * step(0., u.y) * step(u.y, 1.);
      col *= 1. - .62 * e.g;
      float rota = texture2D(rizos, p.xz * .42 + c.xy * .3).z * .6 + texture2D(rizos, p.zx * .93 - t * .01).z * .5, blanca = smoothstep(.62, .95, rota + e.r * .42) * smoothstep(.04, .5, e.r) * .85 + smoothstep(.60, .86, rota) * smoothstep(.095, .17, p.y) * .30;
      col = mix(col, vec3(.70, .60, .60), clamp(blanca, 0., .92));
      col = mix(col * luz, mix(vec3(.13, .055, .10), vec3(.62, .20, .07), pow(max(0., dot(normalize(-v.xz), normalize(sol.xz))), 24.)) * (.45 + .55 * luz), smoothstep(30. * lejos, 190. * lejos, lejania) * .85);
      gl_FragColor = vec4(col, 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
/** La malla es más fina cerca de la cámara, donde se ven las olas. */
const agua = new THREE.PlaneGeometry(1, 1, 110, 110).rotateX(-Math.PI / 2), vertices = agua.getAttribute('position');
for (let i = 0; i < vertices.count; i++) { const k = 0.5 - vertices.getZ(i); vertices.setXYZ(i, vertices.getX(i) * (90 + 420 * k * k), 0, 30 - 290 * k ** 2.2); }
export const mar = new THREE.Mesh(agua, material);
mar.frustumCulled = false;

// Solo se usa la franja del cuadro que queda por encima del horizonte.
const FRANJA = 231 / 900, foto = new THREE.TextureLoader().load(cielo);
foto.colorSpace = THREE.SRGBColorSpace;
foto.repeat.set(1, FRANJA);
foto.offset.set(0, 1 - FRANJA);
const telon = new THREE.Mesh(cuadrado, new THREE.MeshBasicMaterial({ map: foto, fog: false, toneMapped: false }));
mar.add(telon);
/** Pone el cielo detrás de todo, del tamaño justo para la pantalla. */
export function colocarCielo(camara: THREE.PerspectiveCamera, lejos: number) {
  const d = 250, ancho = 2 * d * Math.tan((camara.fov * Math.PI) / 360) * Math.max(1.55, camara.aspect) * 1.12, alto = (ancho * 231) / 1600;
  mar.scale.setScalar(lejos); // el telón y la malla crecen a la vez
  telon.position.set(0, alto / 2 - 0.2, 23 - d);
  telon.scale.set(ancho, alto, 1);
  material.uniforms.lejos.value = lejos;
}

/** Mueve el agua y la espuma. Se llama en cada cuadro, después de que los barcos hayan pintado sus manchas. */
export function actualizarMar(renderer: THREE.WebGLRenderer, dt: number) {
  const [antes, ahora] = estelas;
  borrado.material.uniforms.antes.value = antes.texture;
  borrado.material.uniforms.queda.value = Math.exp(-dt * 0.42);
  manchas.count = n;
  manchas.instanceMatrix.needsUpdate = manchas.instanceColor!.needsUpdate = true;
  n = 0;
  renderer.setRenderTarget(ahora);
  renderer.render(lienzoEspuma, vista);
  renderer.setRenderTarget(null);
  estelas.reverse();
  material.uniforms.estela.value = ahora.texture;
  material.uniforms.t.value = mundo.t;
}
