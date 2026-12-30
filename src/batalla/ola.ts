// El mar que el trirreme de Artemisia y la lancha de Eisenhower traen consigo a tierra: una lámina de agua que se abre en dos olas al romper contra la proa.
import * as THREE from 'three';

const uniformes = { t: { value: 0 }, avance: { value: 0 }, brio: { value: 1 }, curva: { value: 0 }, visible: { value: 1 }, manga: { value: 0 } };
/** El relieve en metros del modelo, con la proa a +X. `d` es la distancia por detrás de la roda y `a`, lo que se aparta de la crujía o, si la proa es chata, de su media `manga`. */
const RELIEVE = `
  uniform float t, avance, brio, curva, visible, manga;
  float azar(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.35); return fract(p.x * p.y); }
  float ruido(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(azar(i), azar(i + vec2(1, 0)), f.x), mix(azar(i + vec2(0, 1)), azar(i + 1.), f.x), f.y); }
  float cresta(float d) { return .07 + .46 * pow(max(d, 0.), .74); }
  /** Altura, cuánto rompe y dónde acaba el agua. */
  vec3 ola(vec2 p) {
    float d = 1.85 - p.x, a = max(0., abs(p.y) - manga), w = .10 + .075 * max(d, 0.), q = (a - cresta(d)) / w;
    vec2 s = vec2(p.x + avance, p.y); // el agua se queda en su sitio y el barco la cruza
    float n = ruido(s * 2.6 + t * .6), fino = ruido(s * 7. - t * 1.7);
    float perfil = q > 0. ? exp(-3. * q * q) : exp(-.8 * q * q); // la cara de fuera cae a plomo: por ahí rompe
    float fuerza = brio * exp(-.40 * max(d, 0.)) * smoothstep(-.5, .55, d) * (.75 + .7 * n);
    float borde = 1. - smoothstep(1., 1. + .5 / w, q + .9 * (fino - .5)), cola = 1. - smoothstep(5., 8.3, d + 1.2 * (n - .5)), frente = smoothstep(-.55, -.15, d);
    float m = borde * cola * frente * (1. - smoothstep(1.7, 2.2, abs(p.y) + .5 * (n - .5))); // se acaba antes que la lámina, para que no se vea su canto
    float h = m * (.08 + .07 * (n - .5) + .035 * (fino - .5) + .05 * sin(d * 3.4 - a * 2.) * smoothstep(1., 4., d) + (.33 + .13 * (fino - .5)) * fuerza * perfil);
    return vec3(h, perfil * fuerza, m);
  }`;

const material = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.16, transparent: true, depthWrite: false });
material.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, uniformes);
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec2 sitio;${RELIEVE}`)
    .replace('#include <begin_vertex>', `#include <begin_vertex>
      sitio = position.xz; transformed.y += ola(sitio).x;
      { float atras = max(0., 1.85 - position.x); transformed.z += curva * atras * atras; }`);
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 sitio; uniform mat3 normalMatrix;${RELIEVE}`)
    .replace('#include <color_fragment>', `
      vec3 o = ola(sitio);
      float d = 1.85 - sitio.x, a = max(0., abs(sitio.y) - manga); vec2 s = vec2(sitio.x + avance, sitio.y);
      s.y += 1.6 * o.x; // en la cara de la ola el dibujo no se estira
      float grano = .5 * ruido(s * 8. + vec2(0., t * 2.5)) + .3 * ruido(s * 19. - t * 2.) + .2 * ruido(s * 43. + t * 3.);
      float casco = exp(-pow((a - .30) / .10, 2.)) * step(0., d) * (1. - smoothstep(3.9, 4.5, d));
      float remolino = exp(-pow(a / (.30 + .05 * d), 2.)) * smoothstep(3.7, 4.3, d) * exp(-.28 * max(0., d - 4.3));
      float orilla = 1. - smoothstep(.1, .8, o.z), corte = .88 - .72 * clamp(smoothstep(.12, .85, o.y) + .55 * casco + .55 * remolino + .5 * orilla, 0., 1.);
      float espuma = smoothstep(corte, corte + .16, grano); // encaje que se cierra donde más rompe
      diffuseColor.rgb = mix(mix(vec3(.012, .085, .125), vec3(.045, .34, .41), clamp(o.x * 3., 0., 1.)), mix(vec3(.42, .68, .76), vec3(.93, .97, .98), smoothstep(.25, .6, grano)), espuma);
      diffuseColor.a = visible * smoothstep(.02, .3, o.z) * mix(.84, .97, espuma);`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .9, espuma);')
    .replace('#include <normal_fragment_maps>', `
      { const float e = .02; float hx = ola(sitio + vec2(e, 0.)).x - o.x, hz = ola(sitio + vec2(0., e)).x - o.x; normal = normalize(normalMatrix * vec3(-hx, e, -hz)); }`);
};

const lamina = new THREE.Mesh(new THREE.PlaneGeometry(9.4, 5, 188, 100).rotateX(-Math.PI / 2).translate(-2.2, 0, 0), material);
lamina.frustumCulled = false;
lamina.receiveShadow = true;
lamina.renderOrder = 1;

export const ola = { lamina, ...uniformes };
