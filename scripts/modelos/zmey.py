# Zmey Gorýnich, el dragón de las bilinas: escamas de bronce viejo, vientre ocre, alas de murciélago carmesí y tres cuellos, cada uno a una altura de vuelo.
# Lo mueve aeronave.ts con el aleteo de aleteo.py. Avanza hacia -y, en metros; +x es el costado que ve la cámara. Encoger «cuelloN_1» corta ese cuello: el muñón queda dentro del pecho.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(12)
from caballo import *
def piel(n, osc, cla, **k): material(n, 'cuero', osc, cla, **{**dict(rug=(.42, .62)), **k})
piel('escama', (.030, .062, .030), (.125, .200, .080)); piel('escama_o', (.020, .040, .026), (.075, .125, .060)); piel('escama_c', (.14, .15, .040), (.40, .36, .12)); piel('vientre', (.28, .17, .060), (.66, .47, .20)); piel('ala_m', (.16, .022, .016), (.44, .085, .045), rug=(.55, .75)); piel('boca_r', (.18, .018, .014), (.44, .060, .040), rug=(.30, .45))
material('cuerno', 'laca', (.20, .13, .060), (.62, .47, .26), rugosidad=.40); material('diente', 'laca', (.44, .38, .26), (.80, .74, .58), rugosidad=.35); material('ojo_z', 'laca', (.70, .34, .020), (.98, .72, .10), rugosidad=.12); material('pupila_z', 'laca', (.006, .004, .003), (.022, .012, .008)); material('oro_c', 'metal', (.45, .25, .05), (.84, .56, .17)); material('gema', 'laca', (.24, .008, .012), (.56, .030, .040), rugosidad=.12)

# --- un cuerpo que sigue un camino: f(a, v, m), con a la vuelta desde el lomo, v del arranque a la punta y m los metros por fuera
def senda(P, R, lomo=1):
    P = [V(p) for p in P]; n = len(P) - 1
    def eje(v): x = max(0, min(n - 1e-6, v * n)); i = int(x); a, b, c, d = [P[max(0, min(n, i + k))] for k in (-1, 0, 1, 2)]; q = x - i; return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
    def radio(v): x = max(0, min(n - 1e-6, v * n)); i = int(x); q = x - i; q = q * q * (3 - 2 * q); return mezcla(R[i], R[i + 1], q)
    def marco(v): t = (eje(min(1, v + .01)) - eje(max(0, v - .01))).normalized(); e = V((1, 0, 0)); e = (e - t * e.dot(t)).normalized(); return t, e, t.cross(e) * lomo
    def f(a, v, m=0, alto=1.0): _, e, d = marco(v); r = radio(v) + m; return eje(v) + e * (r * sen(a)) + d * (r * alto * cos(a))
    f.eje, f.radio, f.marco = eje, radio, marco; f.largo = sum((eje((i + 1) / 60) - eje(i / 60)).length for i in range(60)); return f
def vestir(f, w, L, v0, v1, hacia, tono, alto=1.0, hasta=2.15):
    """Escamas montadas unas sobre otras, con la punta hacia donde crece v (hacia=1) o al revés; por debajo, placas anchas de vientre; por el lomo, púas."""
    filas = int((v1 - v0) * f.largo / (L * .62))
    for i in range(filas):
        v = mezcla(v0, v1, (i + .5) / filas); r = f.radio(v); k = min(1, r / .55) ** .6; l = L * k; n = max(3, round(2 * hasta * r / (l * .80))); W = w(v); d = hacia * l / f.largo; da = 2 * hasta / n
        for j in range(n):
            a = -hasta + (j + .5 + .5 * (i % 2)) * da
            if a > hasta: continue
            g = random.uniform(.92, 1.10); c = lambda x, y, a=a, v=v, g=g, l=l, da=da, d=d: f(a + (x - .5) * da * 1.18 * (1 if y < .45 else max(.06, 1 - ((y - .45) / .55) ** 2) ** .5), max(0, min(1, v + (y - .3) * d * g * 1.25)), .012 + .085 * l * (1 - abs(2 * x - 1)) + .16 * l * y, alto)
            o = rejilla('escama', c, 2, 3, tono(a, v)); al_derecho(o, c(.5, .5) - f.eje(v)); pesar(o, lambda p, W=W: W)
    m = int(filas * .8)
    for i in range(m):
        v = mezcla(v0, v1, (i + .5) / m); d = hacia * (v1 - v0) / m; b = math.pi - hasta + .16; c = lambda x, y, v=v, d=d: f(math.pi + (2 * x - 1) * b, max(0, min(1, v + (y - .3) * d * 1.45)), .010 + .055 * f.radio(v) * y + .02 * (1 - (2 * x - 1) ** 2), alto)
        o = rejilla('placa', c, 6, 2, 'vientre'); al_derecho(o, c(.5, .5) - f.eje(v)); W = w(v); pesar(o, lambda p, W=W: W)
def al_derecho(o, n):
    if sum(c.normal.dot(n) * c.area for c in o.data.polygons) < 0: o.data.flip_normals()
def puas(f, w, v0, v1, n, h, hacia, alto=1.0):
    for i in range(n):
        v = mezcla(v0, v1, i / (n - 1)); t, e, d = f.marco(v); r = f.radio(v); q = h(v); b = f(0, v, -.05, alto); W = w(v); s = t * hacia
        pesar(tubo('pua', [b - s * q * .10, b + d * q * .45 + s * q * .10, b + d * q * .80 + s * q * .38, b + d * q + s * q * .78], .1, 'cuerno', False, 6, [q * .24, q * .19, q * .10, .006]), lambda p, W=W: W)
def huella(k, n):
    """Pesos a lo largo de v entre n huesos seguidos, k1 a kn."""
    def w(v): x = max(0, min(n - 1, v * n - .5)); i = min(n - 2, int(x)); q = x - i; return {f'{k}{i + 1}': 1 - q, f'{k}{i + 2}': q}
    return w
def peso_de(f, w):
    """El peso de un punto cualquiera, por el tramo del camino que le queda más cerca."""
    E = [f.eje(i / 80) for i in range(81)]; return lambda p: w(min(range(81), key=lambda i: (E[i] - p).length) / 80)
H = {'zmey': ((0, 0, 0), None)}
tono = lambda a, v: 'escama_o' if abs(a) < .75 else 'escama_c' if abs(a) > 1.75 or random.random() < .06 else 'escama'

# --- tronco y cola
T = senda([(0, -2.35, .10), (0, -1.75, .14), (0, -.6, .18), (0, .8, .12), (0, 2.3, .16), (0, 3.9, -.10), (0, 5.5, -.05), (0, 7.0, .70), (0, 8.2, 1.95)], [.35, 1.12, 1.42, 1.30, .92, .60, .38, .22, .08], -1)
def wt(v): y = T.eje(v).y; k = [paso(a, a + 1.0, y) for a in (1.6, 3.2, 4.8, 6.4)]; W = {'zmey': 1 - k[0]}; [W.__setitem__(f'cola{i + 1}', k[i] * (1 - (k[i + 1] if i < 3 else 0))) for i in range(4)]; return W
for i, y in enumerate((2.1, 3.7, 5.3, 6.9)): v = min(range(200), key=lambda k: abs(T.eje(k / 200).y - y)) / 200; H[f'cola{i + 1}'] = (tuple(T.eje(v)), f'cola{i}' if i else 'zmey')
pesar(rejilla('tronco', lambda u, v: T(2 * pi * u, v), 36, 90, 'escama_o', True), peso_de(T, wt)); pesar(rejilla('pecho', lambda u, v: T.eje(0) + (T(2 * pi * u, 0) - T.eje(0)) * v, 30, 3, 'escama_o', True), lambda p: {'zmey': 1})
vestir(T, wt, .52, .05, .97, 1, tono); puas(T, wt, .12, .93, 24, lambda v: mezcla(.80, .24, v), 1)
c, d = T.eje(1), T.marco(1)[0]; S_ = lambda s: [c - d * .5, c + V((s * .55, 0, 0)) + d * .15, c + V((s * .30, 0, 0)) + d * .50, c + d * 1.35]
for s in (1, -1):  # la punta de la cola, en forma de pica
    o = rejilla('pica', lambda u, v, s=s: (lambda A: A[0].lerp(A[1], min(1, v * 2.4)) if v < .42 else A[1].lerp(A[2], (v - .42) / .2) if v < .62 else A[2].lerp(A[3], (v - .62) / .38))(S_(s)).lerp(c + d * mezcla(-.5, 1.35, v), u) + T.marco(1)[2] * .09 * u, 5, 14, 'ala_m'); al_derecho(o, T.marco(1)[2]); pesar(o, lambda p: {'cola4': 1})
    o = rejilla('pica', lambda u, v, s=s: (lambda A: A[0].lerp(A[1], min(1, v * 2.4)) if v < .42 else A[1].lerp(A[2], (v - .42) / .2) if v < .62 else A[2].lerp(A[3], (v - .62) / .38))(S_(s)).lerp(c + d * mezcla(-.5, 1.35, v), u) - T.marco(1)[2] * .09 * u, 5, 14, 'ala_m'); al_derecho(o, -T.marco(1)[2]); pesar(o, lambda p: {'cola4': 1})

# --- la cabeza, que mira hacia -y con la nuca en el origen. Se hace tres veces, cada una en la punta de su cuello
GIRO = Matrix.Translation((0, -.30, -.16)) @ Matrix.Rotation(.30, 4, 'X') @ Matrix.Translation((0, .30, .16))  # la boca, entreabierta
def craneo(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda c, r: bola(Q, c, r); Z = lambda a, b, ra, rb: huso(Q, a, b, ra, rb)
    d = une(B((0, -.38, .10), (.50, .62, .42)), Z((0, -.75, .06), (0, -1.85, .02), .37, .25), .16); d = une(d, B((.36, -.35, -.02), (.22, .38, .24)), .10); d = une(d, B((.13, -1.92, .15), (.13, .17, .13)), .07)
    d = une(d, Z((.24, -.45, .40), (.37, -1.02, .26), .13, .075), .05); d = une(d, Z((0, -.9, .30), (0, -1.75, .22), .09, .06), .08); d = resta(d, B((.375, -.86, .17), (.11, .135, .085)), .04); d = resta(d, B((.17, -2.07, .19), (.045, .07, .045)), .02)
    return np.maximum(d, -.17 - P[..., 2])
def quijada(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); d = une(huso(Q, (0, -.40, -.24), (0, -1.72, -.24), .33, .20), bola(Q, (.30, -.30, -.18), (.20, .32, .24)), .10); d = une(d, bola(Q, (0, -1.80, -.36), (.13, .14, .13)), .08); return np.maximum(d, P[..., 2] + .185)
def cabeza(k, M):
    desde, C, J = len(piezas), (lambda p: {f'cabeza{k}': 1}), (lambda p: {f'mandibula{k}': 1})
    o = esculpir('craneo', craneo, (-.75, -2.30, -.40), (.75, .40, .75), .045, 'escama'); pesar(o, C); o.data.materials.append(MATS['boca_r']); o.data.materials.append(MATS['escama_o'])
    for c in o.data.polygons: c.material_index = 1 if c.normal.z < -.8 and c.center.z < -.12 else 2 if c.center.z > .22 else 0
    me, arr = o.data, [c for c in o.data.polygons if c.center.y > -1.75 and c.normal.z > -.35]; pts = []
    for c in random.choices(arr, [x.area for x in arr], k=1500):  # escamas de la nuca al morro, cada vez menores
        p = c.center.copy(); r = mezcla(.17, .085, paso(-.2, -1.6, p.y))
        if (V((abs(p.x), p.y, p.z)) - V((.40, -.86, .17))).length > .17 and all((p - q).length > r for q, _ in pts): pts.append((p, c.normal.copy()))
    for p, n in pts:
        r = mezcla(.17, .085, paso(-.2, -1.6, p.y)); t = V((0, 1, .10)); t = (t - n * t.dot(n)).normalized(); la = t.cross(n); q = lambda x, y, p=p, n=n, t=t, la=la, r=r: p + t * r * 1.5 * (y - .3) + la * r * .62 * (2 * x - 1) * (1 if y < .45 else max(.06, 1 - ((y - .45) / .55) ** 2) ** .5) + n * (.004 + .16 * r * (1 - abs(2 * x - 1)) + .16 * r * y)
        o = rejilla('escama', q, 2, 2, random.choice(('escama', 'escama', 'escama_o', 'escama_c')) if p.z < .3 else 'escama_o'); al_derecho(o, n); pesar(o, C)
    j0 = len(piezas); o = esculpir('quijada', quijada, (-.62, -2.10, -.62), (.62, .15, 0), .045, 'vientre'); o.data.materials.append(MATS['boca_r']); pesar(o, J)
    for c in o.data.polygons: c.material_index = int(c.normal.z > .8 and c.center.z > -.24)
    def colmillo(p, d, h, r, w): p, d = V(p), V(d).normalized(); pesar(tubo('diente', [p - d * h * .25, p + d * h * .35, p + d * h * .75 + V((0, .06 * h, 0)), p + d * h + V((0, .20 * h, 0))], r, 'diente', False, 6, [r, r * .85, r * .45, .004]), w)
    an = lambda y: mezcla(.30, .17, paso(-.7, -1.95, y))
    for s in (1, -1):
        for i in range(8): y = mezcla(-.62, -1.92, i / 7); colmillo((s * an(y), y, -.17), (s * .10, 0, -1), (.17, .15, .20, .15, .17, .19, .36, .20)[i], (.04, .04, .045, .04, .04, .045, .065, .045)[i], C)
        for i in range(6): y = mezcla(-.72, -1.76, i / 5); colmillo((s * (an(y) - .055), y, -.20), (s * .10, 0, 1), (.14, .16, .13, .16, .30, .17)[i], (.038, .04, .038, .04, .058, .04)[i], J)
        for i in range(3): pesar(tubo('barba', [V((s * .10 * i, -1.70 + .34 * i, -.38)), V((s * .12 * i, -1.60 + .34 * i, -.58)), V((s * .13 * i, -1.36 + .36 * i, -.74 + .05 * i))], .05, 'cuerno', False, 6, [.065, .045, .004]), J)
    L = lambda s: [V((0, -.55, -.15)), V((0, -1.2, -.10)), V((0, -1.75, -.04)), V((s * .03, -2.10, -.10)), V((s * .13, -2.42, -.06)), V((s * .20, -2.66, .06))]
    for s in (1, -1): pesar(tubo('lengua', L(s), .05, 'boca_r', False, 8, [.11, .10, .075, .05, .03, .006]), J)
    for o in piezas[j0:]:
        if J(0).keys() & {g.name for g in o.vertex_groups}: o.data.transform(GIRO)
    for s in (1, -1):
        e = V((s * .355, -.86, .165)); pesar(torno('ojo', [(.105 * sen(pi * i / 8), -.105 * cos(pi * i / 8)) for i in range(9)], 14, 'ojo_z', Matrix.Translation(e)), C); pesar(torno('pupila', [(0, .016), (.018, .010), (.022, -.01)], 10, 'pupila_z', mira(e + V((s * .086, -.055, .015)), V((s * 1, -.62, .15))) @ Matrix.Diagonal((.8, 2.6, 1, 1))), C)
        # cuernos con anillos, dos por lado, y un abanico de piel tras la quijada
        for (P, R) in (([(.27, -.22, .40), (.42, .12, .74), (.56, .62, .98), (.60, 1.22, .98), (.54, 1.62, .84)], [.17, .145, .11, .065, .006]), ([(.42, -.10, .16), (.62, .20, .24), (.78, .58, .26), (.84, .92, .20)], [.105, .085, .05, .005])):
            f = senda([(s * x, y, z) for x, y, z in P], R); pesar(rejilla('cuerno', lambda u, v: f(2 * pi * u, v, .018 * f.radio(v) / .17 * (1 if int(v * 40) % 4 < 2 else -.6)), 12, 40, 'cuerno', True), C)
        A = [V((s * x, y, z)) for x, y, z in ((.46, .02, .02), (.98, .62, .22), (1.06, .60, -.16), (.92, .46, -.50), (.66, .26, -.62))]; b = V((s * .40, -.22, -.12))
        for a in A[1:]: pesar(tubo('varilla', [b, b.lerp(a, .5), a], .03, 'cuerno', False, 5, [.05, .035, .008]), C)
        for i in range(1, 4): o = rejilla('abanico', lambda u, v, i=i: b.lerp(A[i].lerp(A[i + 1], u), v * (1 - .22 * sen(pi * u))), 5, 5, 'ala_m'); al_derecho(o, V((s, -.4, 0))); grosor(o, .02); pesar(o, C)
    if k == 2:  # la del medio lleva la corona
        pesar(torno('corona', [(.30, 0), (.335, .01), (.335, .05), (.31, .06), (.31, .15), (.335, .16), (.335, .20), (.29, .205), (.29, 0)], 28, 'oro_c', Matrix.Translation((0, -.34, .46)) @ Matrix.Rotation(-.12, 4, 'X')), C)
        for i in range(8): a = 2 * pi * i / 8; b = V((.312 * cos(a), -.34 + .312 * sen(a), .585)); pesar(tubo('punta', [b, b + V((.04 * cos(a), .04 * sen(a), .14)), b + V((.09 * cos(a), .09 * sen(a), .27))], .04, 'oro_c', False, 6, [.075, .055, .015]), C); pesar(torno('bola', [(.045 * sen(pi * i_ / 6), -.045 * cos(pi * i_ / 6)) for i_ in range(7)], 10, 'oro_c', Matrix.Translation(b + V((.09 * cos(a), .09 * sen(a), .29)))), C); pesar(torno('gema', [(0, .03), (.03, .02), (.045, 0)], 8, 'gema' if i % 2 else 'oro_c', mira(V((.312 * cos(a), -.34 + .312 * sen(a), .565)), V((cos(a), sen(a), 0)))), C)
    for o in piezas[desde:]: o.data.transform(M)
    H[f'mandibula{k}'] = (tuple(M @ V((0, -.30, -.16))), f'cabeza{k}'); H[f'boca{k}'] = (tuple(M @ V((0, -2.0, -.25))), f'cabeza{k}')

# --- los tres cuellos: el rasante, el del medio y el de las nubes
CUELLOS = [([(.30, -1.1, -.35), (.55, -2.35, -.80), (.85, -3.05, -2.05), (1.05, -3.85, -3.30), (1.10, -5.10, -3.75)], .06), ([(.05, -1.1, .15), (.15, -2.70, .55), (.25, -4.00, .95), (.35, -5.20, .70), (.40, -6.30, .35)], .10), ([(-.25, -.9, .55), (-.45, -2.15, 1.60), (-.55, -2.55, 3.00), (-.60, -3.35, 4.25), (-.60, -4.60, 4.35)], .20)]
for k, (P, cae) in enumerate(CUELLOS, 1):
    f = senda(P, [.98, .82, .66, .54, .47]); w = huella(f'cuello{k}_', 4)
    for i in range(4): H[f'cuello{k}_{i + 1}'] = (tuple(f.eje(i / 4)), f'cuello{k}_{i}' if i else 'zmey')
    H[f'cabeza{k}'] = (tuple(f.eje(1)), f'cuello{k}_4')
    pesar(rejilla('cuello', lambda u, v: f(2 * pi * u, v), 26, 56, 'escama_o', True), peso_de(f, w)); vestir(f, w, .46, .16, 1, -1, tono); puas(f, w, .22, .97, 13, lambda v: mezcla(.58, .40, v), -1)
    cabeza(k, Matrix.Translation(f.eje(1) + V((0, .10, 0))) @ Matrix.Rotation(cae, 4, 'X') @ Matrix.Scale(1.18, 4))

# --- alas de murciélago
for l, s in (('l', 1), ('r', -1)):
    E = lambda x, y, z, s=s: V((s * x, y, z)); HO, CO, MU = E(.75, -.55, .95), E(2.5, .15, 2.75), E(4.0, -.95, 4.35); D = [E(6.9, -.55, 6.1), E(7.7, 1.5, 4.7), E(6.9, 3.5, 3.1), E(4.7, 4.3, 1.9)]; CU = E(.70, 2.5, .50)
    H[f'ala1_{l}'] = (tuple(HO), 'zmey'); H[f'ala2_{l}'] = (tuple(CO), f'ala1_{l}'); H[f'ala3_{l}'] = (tuple(MU), f'ala2_{l}')
    def wa(p, l=l, s=s): x = p.x * s + .25 * (p.z - 2.5); c, a, b = paso(1.5, .7, p.x * s), paso(2.1, 3.0, x), paso(3.8, 4.8, x); return {'zmey': c, f'ala1_{l}': (1 - c) * (1 - a), f'ala2_{l}': (1 - c) * a * (1 - b), f'ala3_{l}': (1 - c) * a * b}
    BR = senda([E(.5, -.4, .6), HO, HO.lerp(CO, .5) + V((0, -.12, .18)), CO, CO.lerp(MU, .5) + V((0, -.10, .05)), MU], [.55, .44, .34, .25, .20, .16]); pesar(rejilla('brazo', lambda u, v: BR(2 * pi * u, v), 14, 40, 'escama_o', True), wa); vestir(BR, lambda v: wa(BR.eje(v)), .34, .12, .98, 1, lambda a, v: 'escama' if random.random() < .8 else 'escama_c', hasta=3.05)
    dedo = lambda b, t, q: b.lerp(t, q) + V((0, -.25, .55)) * sen(pi * q) * .8
    for t in D: pesar(tubo('dedo', [dedo(MU, t, q / 12) for q in range(13)], .1, 'escama_o', False, 8, [mezcla(.15, .025, q / 12) for q in range(13)]), wa); pesar(tubo('una', [t - (t - MU).normalized() * .05, t + (t - MU).normalized() * .18 + V((0, 0, -.03)), t + (t - MU).normalized() * .34 + V((0, .05, -.12))], .03, 'cuerno', False, 6, [.05, .035, .004]), wa)
    pesar(tubo('garfio', [MU, MU + E(.10, -.35, .25), MU + E(.12, -.62, .12), MU + E(.10, -.72, -.12)], .1, 'cuerno', False, 8, [.16, .12, .07, .006]), wa)
    def pano(B0, T0, B1, T1, hondo):  # la piel entre dos varillas: cuelga un poco y el borde hace onda
        def g(u, v): p = dedo(B0, T0, v).lerp(dedo(B1, T1, v), u); q = sen(pi * u); c = B0.lerp(B1, u); return p + (c - p) * (hondo * q * v ** 2) + V((0, .10, -.42)) * q * v
        return g
    for (a, b) in zip(D, D[1:]): o = rejilla('piel', pano(MU, a, MU, b, .16), 12, 14, 'ala_m'); al_derecho(o, V((0, 0, 1))); grosor(o, .03); pesar(o, wa)
    def ultimo(u, v):  # del último dedo al costado, colgada del brazo
        b = BR.eje(mezcla(1, .20, u)); t = dedo(MU, D[3], 1).lerp(CU, u); q = sen(pi * u); p = (dedo(MU, D[3], v) if u < .001 else b.lerp(t, v) + V((0, -.25, .55)) * sen(pi * v) * .8 * (1 - u)); return p + (b - p) * .20 * q * v ** 2 + V((0, .1, -.30)) * q * v
    o = rejilla('piel', ultimo, 18, 14, 'ala_m'); al_derecho(o, V((0, 0, 1))); grosor(o, .03); pesar(o, wa)
    for u in (.2, .4, .6, .8): pesar(tubo('vena', [ultimo(u, q / 10) + V((0, 0, .02)) for q in range(11)], .02, 'escama_o', False, 5, [mezcla(.045, .012, q / 10) for q in range(11)]), wa)

# --- patas recogidas con sus garras
    for P, R in (([(.75, 1.05, -.35), (1.30, .45, -1.45), (1.25, 1.45, -2.25), (1.25, 1.10, -2.80)], [.72, .46, .27, .22]), ([(.80, -.95, -.45), (1.22, -.25, -1.35), (1.20, -1.05, -1.95), (1.20, -1.35, -2.25)], [.52, .34, .21, .18])):
        f = senda([E(*p) for p in P], R, -1); pesar(rejilla('pata', lambda u, v: f(2 * pi * u, v), 16, 30, 'escama_o', True), lambda p: {'zmey': 1}); vestir(f, lambda v: {'zmey': 1}, .36, .18, .98, 1, lambda a, v: 'escama' if random.random() < .75 else 'escama_o', hasta=3.05); b = f.eje(1); g = R[0] / .72
        for dx, dy in ((-.34, -.55), (0, -.72), (.34, -.55), (.02, .42)):
            t = b + V((dx * g, dy * g, -.22 * g)); pesar(tubo('dedo', [b, b.lerp(t, .55) + V((0, 0, .07 * g)), t], .1, 'escama_c', False, 8, [.17 * g, .14 * g, .10 * g]), lambda p: {'zmey': 1}); u_ = V((dx, dy, 0)).normalized()
            pesar(tubo('una', [t - u_ * .05, t + u_ * .16 * g + V((0, 0, -.06 * g)), t + u_ * .26 * g + V((0, 0, -.24 * g)), t + u_ * .22 * g + V((0, 0, -.44 * g))], .1, 'cuerno', False, 7, [.10 * g, .085 * g, .05 * g, .005]), lambda p: {'zmey': 1})

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for k in H: b = rig.data.edit_bones.new(k); b.head = H[k][0]; b.tail = V(H[k][0]) + V((0, 0, .3))
for k, (_, pa) in H.items(): rig.data.edit_bones[k].parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
