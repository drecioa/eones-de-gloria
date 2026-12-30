# El carro de Thor: caja nórdica de roble tallado con herrajes de hierro, cabezas de dragón y dos escudos, y sus dos machos cabríos, Tanngrisnir, el oscuro, y Tanngnjóstr, el claro.
# Lo mueve aeronave.ts con el galope de galope.py. Avanza hacia -y. Thor va de pie en «puesto». Los machos se esculpen con la talla de un caballo, del que toman los remos y los huesos, y luego se encogen.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(21)
from caballo import *
X0, Y0, TALLA, SUELO, CENTRO = .47, -1.72, .80, .60, 1.05  # cuánto se separan del centro, dónde van, lo que se encogen, altura del piso y lo que se atrasa todo al final para que gire por su mitad
EJ, ARR = V((1, 0, 0)), V((0, 0, 1)); OJ = (.092, -1.130, 2.050)
material('hierro_s', 'metal', (.13, .15, .19), (.42, .46, .53)); material('oro_c', 'metal', (.40, .22, .05), (.80, .52, .16)); material('roble', 'madera', (.070, .032, .014), (.24, .125, .055)); material('roble_c', 'madera', (.16, .080, .030), (.42, .25, .110))
material('cuero_s', 'cuero', (.045, .020, .010), (.150, .066, .032)); material('laca_r', 'laca', (.16, .012, .010), (.36, .034, .024)); material('lobo', 'pelo', (.085, .080, .076), (.31, .29, .27), rugosidad=.8)
material('cuerno', 'cuero', (.075, .048, .028), (.34, .245, .150), rug=(.35, .55)); material('casco_c', 'laca', (.020, .017, .016), (.075, .064, .056)); material('ojo_c', 'laca', (.24, .13, .015), (.62, .40, .06)); material('pupila', 'laca', (.003, .003, .003), (.010, .009, .008))
def capa(n, osc, cla, baja, cara):
    s = -1 if n == 'a' else 1; sitio = lambda p: (p[0] * TALLA + s * X0, p[1] * TALLA + Y0 + CENTRO, p[2] * TALLA)
    material('capa_' + n, 'pelo', osc, cla, rugosidad=.7, baja=(.34, .62, baja), manchas=[(sitio(p), r0, r1, c) for p, r0, r1, c in (((0, -1.375, 1.80), .05, .15, cara), *[((q * .034, -1.425, 1.835), .008, .015, (.010, .006, .005)) for q in (1, -1)])]); material('pelo_' + n, 'pelo', [x * .8 for x in osc], [min(1, x * 1.2) for x in cla], rugosidad=.7, hueco=osc)
capa('a', (.36, .29, .21), (.68, .60, .47), (.17, .115, .075), (.13, .085, .060)); capa('b', (.060, .045, .036), (.185, .138, .106), (.014, .011, .010), (.32, .26, .20))

def cabra(P):
    """Un macho cabrío: remos de caballo algo más gruesos, pecho hondo, vientre redondo, cuello corto y testuz combada."""
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda c, r: bola(Q, c, r); T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb); fino = np.stack((Q[..., 0] / .72, Q[..., 1], Q[..., 2]), -1)
    d = une(B((0, .04, 1.20), (.345, .62, .350)), B((0, -.44, 1.24), (.290, .38, .400)), .10); d = une(d, B((0, .50, 1.30), (.275, .40, .300)), .12); d = une(d, T((0, -.34, 1.52), (0, .16, 1.47), .100, .085), .10); d = une(d, B((.075, -.68, 1.16), (.150, .140, .230)), .12)
    d = une(d, huso(fino, (0, -.52, 1.40), (0, -.98, 1.92), .270, .165) * .80, .12)
    d = une(d, T((.165, -.40, 1.42), (.180, -.68, 1.17), .115, .115), .05); d = une(d, T((.185, -.68, 1.14), (.172, -.56, .97), .115, .100), .05); d = une(d, mano(Q) - .012, .055)
    d = une(d, B((.140, .60, 1.26), (.160, .270, .290)), .07); d = une(d, T((.165, .58, 1.20), (.180, .455, 1.02), .160, .102), .06); d = une(d, pata(Q) - .012, .06)
    c = une(B((0, -1.055, 2.035), (.115, .130, .120)), T((0, -1.13, 2.010), (0, -1.350, 1.830), .096, .068), .06); c = une(c, T((0, -1.08, 1.90), (0, -1.33, 1.775), .076, .046), .05)
    c = une(c, B((0, -1.375, 1.815), (.066, .062, .062)), .04); c = une(c, B((.030, -1.418, 1.835), (.026, .024, .026)), .015); c = une(c, B((0, -1.345, 1.760), (.044, .050, .032)), .03); c = une(c, T((.070, -1.070, 2.095), (.104, -1.150, 2.075), .026, .018), .02)
    c = resta(c, B(OJ, (.022, .027, .021)), .010); c = resta(c, B((.034, -1.437, 1.832), (.010, .012, .013)), .006); boca = np.abs((Q[..., 2] - 1.783) - .30 * (Q[..., 1] + 1.40)); c = c + .006 * np.exp(-(boca / .007) ** 2) * np.clip((-1.27 - Q[..., 1]) / .03, 0, 1)
    d = une(d, c, .06)
    a, b = np.array((.095, -1.010, 2.060)), np.array((.300, -1.000, 2.000)); L = np.linalg.norm(b - a); e = (b - a) / L; t = np.clip((Q - a) @ e / L, 0, 1); f = Q - a - t[..., None] * (b - a); w = .046 * np.sin(pi * (.20 + .80 * t)) ** .8 + .003  # orejas, caídas a los lados
    o = (np.sqrt((f[..., 0] / w) ** 2 + (f[..., 1] / (w * .45)) ** 2 + (f[..., 2] / w) ** 2) - 1) * w * .45; d = une(d, o, .015)
    for a, b, r in (((.30, -.36, 1.38), (.27, -.52, 1.02), .016), ((.29, .30, 1.38), (.29, .36, 1.05), .018)): d = resta(d, T(a, b, r * .8, r * .4), .07)
    for q in CASCO: k = np.maximum(huso(Q, *CASCO[q], .060, .080), -Q[..., 2]); (x, y, _), _ = CASCO[q]; k = resta(k, np.maximum(np.abs(Q[..., 0] - x) - .009, Q[..., 1] - y + .02), .008); d = une(d, k, .006)  # pezuña hendida
    return d

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig)
RUEDA, RY, RX = .50, .22, .72; HU = {'carro': ((0, 0, SUELO), None), 'rueda_l': ((RX, RY, RUEDA), 'carro'), 'rueda_r': ((-RX, RY, RUEDA), 'carro'), 'yugo': ((0, Y0 - .28, 1.40), 'carro'), 'puesto': ((0, .06, SUELO + .012), 'carro')}
for n, s in (('a', -1), ('b', 1)): HU |= {f'{n}_{k}': ((p[0] * TALLA + s * X0, p[1] * TALLA + Y0, p[2] * TALLA), pa and f'{n}_{pa}') for k, (p, pa) in huesos().items()}
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for k, (p, pa) in HU.items(): b = rig.data.edit_bones.new(k); b.head = p; b.tail = V(p) + (V((0, 0, .3)) if k == 'puesto' else V((0, -.12, 0))); b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')

molde = esculpir('cabra', cabra, (-.42, -1.50, -.02), (.42, 1.02, 2.30), .0125, 'capa_a'); piezas.remove(molde)
arbol, fuera, anillo = ceñir(molde); sigue = musculos(tramos())
def aro(c, d, r, w, g=.008, mat='hierro_s'): q = mira(c, d); pesar(tubo('aro', [q @ V((r * cos(a), r * sen(a), 0)) for a in [2 * pi * i / 18 for i in range(18)]], g, mat, True, 6), w)
def linea(ps, n=12):
    ps = [V(p) for p in ps]; r = []
    for i in range(len(ps) - 1):
        a, b, c, d = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]; r += [(b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2 for t in [k / n for k in range(n)]]
    return r + [ps[-1]]
def trenzado(S, u0, u1, v, alto, n, mat, k, ancho=.013, m=.006):
    """Lazo nórdico: dos cordones que se cruzan una y otra vez."""
    for f in (0, 1): relieve('lazo', lambda u, x, mas=0: S(u, x, mas + .006 + .003 * f), [(mezcla(u0, u1, i / (n * 8)), v + alto * cos(pi * (i / 8 + f))) for i in range(n * 8 + 1)], ancho, mat, k, m)
def arnes(n):
    w = lambda p: sigue(p, n); cab = lambda p: {n + '_cabeza': 1}
    y = V((0, .62, .53)).normalized(); e = V((0, -.53, .62)).normalized(); COL = anillo(V((0, -.52, 1.36)), EJ, y, e, .17, .040)  # collera de cuero con tachas
    chapa('collera', COL, 'cuero_s', w, 80, 8, .010, 0, 1, True, .024); [relieve('collera_h', COL, vuelta(v, 80), .026, 'hierro_s', w, .014, True) for v in (.06, .94)]; trenzado(COL, .22, .78, .5, .20, 9, 'oro_c', w, .016)
    p = COL(.5, .5, .014); disco(p, COL(.5, .5, .05) - p, .075, w)
    CI = anillo(V((0, .04, 1.26)), EJ, ARR, V((0, 1, 0)), .08, .030); relieve('cincha', CI, vuelta(.5, 72), .075, 'cuero_s', w, .014, True)
    for u in (.18, .27, .73, .82): p = CI(u, .5, .012); disco(p, CI(u, .5, .04) - p, .036, w, 'hierro_s')
    o, f = V((0, -1.070, 2.060)), V((0, -1.370, 1.815)); L = f - o; e = L.normalized(); fr = V((0, L.z, -L.y)).normalized(); fr = fr if fr.y < 0 else -fr
    CA = lisa([[fuera(o + L * j / 14, fr * cos(2 * pi * i / 40) + EJ * sen(2 * pi * i / 40), .006, .30) for j in range(15)] for i in range(40)], lambda p: p - o - e * (p - o).dot(e))
    relieve('muserola', CA, vuelta(.72, 40), .036, 'cuero_s', cab, .010, True); relieve('frontalera', CA, [(mezcla(-.26, .26, i / 20) % 1, .22) for i in range(21)], .040, 'cuero_s', cab, .010); p = CA(0, .22, .010); disco(p, CA(0, .22, .04) - p, .036, cab)
    for s in (1, -1): relieve('carrillera', CA, [(.5 - s * mezcla(.24, .25, i / 10), mezcla(.22, .72, i / 10)) for i in range(11)], .026, 'cuero_s', cab, .009); aro(CA(.5 - s * .25, .74, .016), EJ, .034, cab)
def lanas(n):
    """Cuernos, ojos, barba y el pelo largo que cuelga."""
    cab = lambda p: {n + '_cabeza': 1}; mat = 'pelo_' + n; az = random.Random(3 if n == 'a' else 7)
    for s in (1, -1):
        pesar(torno('ojo', [(.026 * sen(pi * i / 8), -.026 * cos(pi * i / 8)) for i in range(9)], 14, 'ojo_c', Matrix.Translation((s * (OJ[0] - .002), OJ[1], OJ[2]))), cab); caja('pupila', mira(V((s * (OJ[0] + .0225), OJ[1], OJ[2])), EJ), (.007, .026, .006), 'pupila', cab, .002)
        C = linea([(s * x, y, z) for x, y, z in ((.048, -1.07, 2.10), (.075, -1.05, 2.30), (.125, -.93, 2.47), (.200, -.74, 2.53), (.285, -.57, 2.45), (.345, -.47, 2.28), (.385, -.45, 2.12), (.440, -.49, 2.02))], 9); N = len(C) - 1
        pesar(tubo('cuerno', C, .06, 'cuerno', False, 12, [mezcla(.066, .010, (i / N) ** 1.15) * (1 + .13 * (i % 3 == 0) * (i < N * .85)) for i in range(N + 1)]), cab)  # con sus anillos
        for i in (2, 5): pesar(tubo('cerco', [C[i] + (mira(C[i], C[i + 1] - C[i - 1]).to_3x3() @ V((cos(a), sen(a), 0))) * .071 for a in [2 * pi * j / 16 for j in range(16)]], .010, 'oro_c', True, 6), cab)
    def mecha(o, v0, v1, largo, r, peso, k=4):
        p = [o]
        for i in range(k): p.append(p[-1] + v0.lerp(v1, min(1, i / 3)).normalized() * largo / k + V((az.uniform(-1, 1), az.uniform(-1, 1), 0)) * .005)
        pesar(tubo('mecha', p, r, mat, False, 3, [r * max(.12, sen(pi * (.30 + .70 * i / k)) ** .8) for i in range(k + 1)]), peso)
    for i in range(26): a = az.uniform(0, 2 * pi); mecha(V((.030 * cos(a), -1.285 + .055 * sen(a), 1.765)), V((0, -.1, -1)), V((-.15 * cos(a), .30, -1)), az.uniform(.24, .36), .018, cab, 6)
    for i in range(16): mecha(V((az.uniform(-.05, .05), -1.06, 2.14)), V((az.uniform(-.4, .4), -.7, .7)), V((az.uniform(-.3, .3), -.7, -.8)), az.uniform(.10, .15), .018, cab)
    def suelto(q, d, L, r):  # la punta sigue a la raíz
        k = sigue(q, n); mecha(q - d * .015, d, V((d.x * .35, .35, -1)), L, r, lambda p: k)
    for _ in range(900):  # crines del cuello, el lomo, el vientre, el pecho y las ancas
        z = az.random(); y = az.uniform(-.92, -.52) if z < .45 else az.uniform(-.50, .85); a = az.uniform(-pi, pi); c = V((0, y, mezcla(1.40, 1.84, (-.52 - y) / .40) if z < .45 else 1.24)); h = fuera(c, V((sen(a), 0, cos(a))), 0)
        if h.z < .80 or (h - c).length < .05: continue
        d = (h - c).normalized(); suelto(h, (d * .7 + V((0, .6, -.45))).normalized(), az.uniform(.13, .20) if z < .45 else az.uniform(.11, .17) + .06 * (h.z < 1.05), az.uniform(.021, .030))
    for x, y in ((PD, -.57), (PT, .80)):  # calzones de pelo sobre las cañas
        for s in (1, -1):
            for i in range(22): a = 2 * pi * i / 22; z = az.uniform(.62, .84); h = fuera(V((s * x, y - .04 * (y > 0) * (z - .6) * 5, z)), V((cos(a), sen(a), 0)), 0, .16); suelto(h, V((cos(a) * .5, sen(a) * .5, -.8)), az.uniform(.15, .24), .018)
    for i in range(34): a = az.uniform(0, 2 * pi); mecha(V((.04 * cos(a), .80, 1.46 + .03 * sen(a))), V((.35 * cos(a), 1, .1)), V((.35 * cos(a), .45, -1)), az.uniform(.22, .34), .024, lambda p: {n + '_cola1': 1})
def montar(n, s):
    ya = len(piezas); o = molde.copy(); o.data = molde.data.copy(); sc.collection.objects.link(o); piezas.append(o); o.data.materials.clear(); [o.data.materials.append(MATS[m]) for m in ('capa_' + n, 'casco_c')]
    for c in o.data.polygons: c.material_index = int(c.center.z < .095)
    pesar(o, lambda p: sigue(p, n)); arnes(n); lanas(n)
    for o in piezas[ya:]: o.data.transform(Matrix.Translation((s * X0, Y0, 0)) @ Matrix.Scale(TALLA, 4))
montar('a', -1); montar('b', 1)

# --- la caja: tablas de roble curvadas al frente, con la borda en ola y dos cabezas de dragón atrás
hu = lambda k: lambda p: {k: 1}; cj = hu('carro')
def planta(t, w, f): a = t * pi / 2; return V((w * math.copysign(abs(sen(a)) ** .75, a), -.12 - f * max(0, cos(a)) ** .85, 0)) if abs(t) < 1 else V((math.copysign(w, t), -.12 + (abs(t) - 1) * .62, 0))  # t: de -2, atrás, a 0 al frente y a 2
alto = lambda t: .60 + .20 * cos(t * pi / 2) ** 2 + .10 * paso(1.35, 2, abs(t))
def pared(u, v, mas=0):
    t = (2 * u - 1) * 2; w, f = mezcla(.44, .55, v), mezcla(.44, .56, v); p = planta(t, w, f); d = planta(t + .01, w, f) - planta(t - .01, w, f); m = V((d.y, -d.x, 0)).normalized(); m = m if m.dot(V((p.x, p.y + .12, 0))) > 0 else -m; return p + m * mas + V((0, 0, SUELO - .04 + alto(t) * v))
dentro = lambda u, v, mas=0: pared(u, v, -.028 - mas)
for i in range(4): o = rejilla('tabla', lambda u, v, i=i: pared(u, (i + 1.10 * v) / 4 if i < 3 else (3 + v) / 4, .012 * (1 - v)), 84, 4, 'roble'); grosor(o, .026); pesar(o, cj)
for S, m in ((pared, .036), (dentro, .004)):
    for v, a in ((.03, .055), (.955, .050)): relieve('fleje', lambda u, x, mas=0, S=S: S(u, x, mas + m), recta((0, v), (1, v), 84), a, 'hierro_s', cj, .012)
pesar(tubo('borda', [pared(i / 84, 1, -.012) + V((0, 0, .010)) for i in range(85)], .026, 'roble_c', False, 9), cj); PQ = lambda u, v, mas=0: pared(u, v, .040 + mas)
trenzado(PQ, .02, .98, .82, .070, 26, 'oro_c', cj, .016); [relieve('greca', PQ, recta((.01, v), (.99, v), 84), .012, 'oro_c', cj, .010) for v in (.715, .915)]
for u in (.03, .185, .35, .65, .815, .97):
    relieve('cuadernal', PQ, recta((u, .02), (u, .70), 12), .050, 'hierro_s', cj, .014)
    for v in (.12, .38, .62): p = PQ(u, v, .012); perno(p, PQ(u, v, .05) - p, cj, .017, 'oro_c')
c = PQ(.5, .40, .004); M = mira(c, PQ(.5, .40, .05) - c); M = Matrix.Translation(c) @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # el martillo de Thor, al frente
extruye('mjolnir', [(-.17, -.13), (-.13, -.17), (.13, -.17), (.17, -.13), (.15, -.03), (.04, -.01), (.03, .17), (-.03, .17), (-.04, -.01), (-.15, -.03)], M @ Matrix.Translation((0, 0, -.02)), .055, 'oro_c', cj, .010)
for s in (1, -1):  # escudos redondos a los costados
    u = .5 + s * .335; c = PQ(u, .42, .030); d = (PQ(u, .50) - PQ(u, .34)).cross(PQ(u + .01, .42) - PQ(u - .01, .42)); d = d if d.x * s > 0 else -d; q = mira(c, d); R = .235
    pesar(torno('escudo', [(0, .035), (R * .5, .028), (R, .008), (R, -.012), (0, -.012)], 40, 'laca_r', q), cj); aro(c + d.normalized() * .006, d, R, cj, .016)
    for i in range(4): a = i * pi / 2 + pi / 4; pesar(rejilla('cuartel', lambda x, y, a=a: q @ V((mezcla(.075, R - .012, y) * cos(a + (x - .5) * .55 + y * .9), mezcla(.075, R - .012, y) * sen(a + (x - .5) * .55 + y * .9), mezcla(.036, .012, y))), 6, 10, 'roble_c'), cj); grosor(piezas[-1], .006)
    pesar(torno('umbo', [(0, .100), (.030, .092), (.055, .066), (.064, .036), (.088, .032), (.090, .020), (0, .020)], 24, 'hierro_s', q), cj)
    for i in range(12): a = i * pi / 6; perno(q @ V((R * .90 * cos(a), R * .90 * sen(a), .012)), d, cj, .011, 'oro_c')
    # poste trasero, que sube y se enrosca en una cabeza de dragón
    b = pared(.5 + s * .5, 0); E = lambda y, z: V((b.x + s * .085 * min(1, (z - SUELO) / .7), b.y + y, z)); D = linea([E(.01, SUELO - .06), E(.02, SUELO + .35), E(.05, SUELO + .72), E(.13, SUELO + .95), E(.10, SUELO + 1.14), E(-.03, SUELO + 1.19)], 8); N = len(D) - 1
    pesar(tubo('poste', D, .04, 'roble_c', False, 10, [mezcla(.046, .040, i / N) for i in range(N + 1)]), cj)
    for i in (3, 9, 15, 21, 27): pesar(tubo('anilla', [D[i] + (mira(D[i], D[i + 1] - D[i - 1]).to_3x3() @ V((cos(a), sen(a), 0))) * .046 for a in [2 * pi * j / 16 for j in range(16)]], .011, 'oro_c', True, 6), cj)
    h = D[-1]; pesar(tubo('testa', linea([h + V((0, .05, 0)), h + V((0, -.02, .012)), h + V((0, -.10, 0)), h + V((0, -.21, -.035))], 6), .05, 'roble_c', False, 12, [mezcla(.052, .066, paso(0, 5, i)) if i < 7 else mezcla(.066, .026, (i - 7) / 11) for i in range(19)]), cj); pesar(tubo('quijada', [h + V((0, -.06, -.045)), h + V((0, -.12, -.075)), h + V((0, -.19, -.098))], .02, 'roble_c', False, 8, [.032, .024, .012]), cj)
    for l in (1, -1):
        perno(h + V((l * .050, -.055, .035)), V((l, -.3, .3)), cj, .016, 'oro_c'); pesar(tubo('oreja', linea([h + V((l * .035, .0, .045)), h + V((l * .060, .07, .085)), h + V((l * .055, .13, .075))], 4), .02, 'oro_c', False, 7, [.020, .021, .019, .017, .014, .011, .008, .005, .002]), cj)
        for i in range(3): pesar(torno('diente', [(0, -.026), (.007, 0), (0, .004)], 6, 'hierro_s', Matrix.Translation(h + V((l * .020, -.115 - .035 * i, -.036 - .008 * i)))), cj)
for i in range(9): x = (i - 4) * .098; y0 = min([planta(k * .02, .43, .43).y for k in range(-50, 51) if abs(planta(k * .02, .43, .43).x) >= abs(x) - .01]); caja('piso', Matrix.Translation((x, (y0 + .52) / 2, SUELO - .012 - .003 * (i % 2))), (.094, .52 - y0, .034), 'roble_c' if i % 2 else 'roble', cj, .005)
caja('umbral', Matrix.Translation((0, .52, SUELO - .02)), (1.0, .06, .085), 'roble', cj, .012); [caja('cantonera', Matrix.Translation((s * .46, .52, SUELO - .02)), (.10, .068, .094), 'hierro_s', cj, .008) for s in (1, -1)]
# piel de lobo echada sobre el frente
def piel(u, v, m=0): t = 2 * u - 1; q = mezcla(-.42 - .10 * abs(sen(7 * t)), .26, v); x = .5 + t * .115; return pared(x, 1 - max(0, -q) / .78, .068 + m) if q < -.02 else dentro(x, 1 - max(0, q - .06) / .78, .022 + m) if q > .06 else pared(x, 1, mezcla(.068, -.050, (q + .02) / .08)) + V((0, 0, .035 * sen(pi * (q + .02) / .08) + .012 + m * .8))
o = rejilla('piel', piel, 22, 30, 'lobo'); grosor(o, .010); pesar(o, cj); az = random.Random(5)
for _ in range(300): u, v = az.random(), az.uniform(0, .86); p = piel(u, v, .002); d = (piel(u, v, .03) - p).normalized() * .6 + V((az.uniform(-.2, .2), 0, -.8)); L = az.uniform(.06, .10); pesar(tubo('mecha', [p, p + d * L * .5, p + d * L + V((0, 0, -.3 * L))], .009, 'lobo', False, 4, [.009, .007, .0015]), cj)

# --- ruedas de ocho radios, con llanta de hierro claveteada, y los lazos del trueno en el cubo
pesar(tubo('eje', [V((-RX, RY, RUEDA)), V((RX, RY, RUEDA))], .040, 'hierro_s', False, 12), cj); [caja('soporte', Matrix.Translation((s * .33, RY, (SUELO + RUEDA) / 2 - .06)), (.09, .16, .10), 'roble', cj, .012) for s in (1, -1)]
for s in (1, -1):
    w = hu('rueda_l' if s > 0 else 'rueda_r'); M = Matrix.Translation((s * RX, RY, RUEDA)) @ Matrix.Rotation(s * pi / 2, 4, 'Y')
    pesar(torno('pina', [(.385, -.036), (.392, -.042), (.462, -.042), (.462, .042), (.392, .042), (.385, .036), (.385, -.036)], 56, 'roble', M), w); pesar(torno('llanta', [(.458, -.046), (.492, -.044), (.500, -.034), (.500, .034), (.492, .044), (.458, .046), (.458, -.046)], 56, 'hierro_s', M), w)
    pesar(torno('filete', [(.398, .040), (.402, .050), (.412, .050), (.416, .040)], 56, 'oro_c', M), w)
    for i in range(24): a = 2 * pi * i / 24; perno(M @ V((.440 * cos(a), .440 * sen(a), .042)), M.to_3x3() @ ARR, w, .013, 'oro_c' if i % 3 == 0 else 'hierro_s')
    for i in range(8): a = 2 * pi * i / 8; d = V((cos(a), sen(a), 0)); pesar(tubo('radio', [M @ (d * r) for r in (.07, .14, .20, .28, .39)], .028, 'roble_c', False, 9, [.034, .024, .032, .022, .030]), w); pesar(tubo('casquillo', [M @ (d * r) for r in (.345, .365, .388)], .034, 'hierro_s', False, 9), w)
    pesar(torno('cubo', [(0, -.10), (.075, -.10), (.082, -.08), (.082, -.05), (.105, -.04), (.110, 0), (.105, .045), (.085, .055), (.082, .10), (.066, .115), (.062, .150), (.040, .172), (0, .178)], 28, 'hierro_s', M), w); [pesar(torno('aro_c', [(r, z - .010), (r + .010, z - .006), (r + .010, z + .006), (r, z + .010)], 28, 'oro_c', M), w) for r, z in ((.108, 0), (.082, .080), (.064, .130))]

# --- lanza, yugo y riendas
YY, ZY = Y0 - .30, 1.375; LZ = linea([(0, -.45, .46), (0, -.90, .50), (0, -1.35, .82), (0, -1.75, 1.18), (0, YY - .06, 1.36)], 10); wl = lambda p: (lambda k: {'carro': 1 - k, 'yugo': k})(paso(-.9, Y0 - .1, p.y)); wy = hu('yugo')
pesar(tubo('lanza', LZ, .044, 'roble', False, 12), wl)
for i in (4, 12, 20, 28, 36): pesar(torno('cincho', [(.040, -.022), (.056, -.018), (.056, .018), (.040, .022)], 16, 'hierro_s', mira(LZ[i], LZ[i + 1] - LZ[i - 1])), wl)
alza = lambda x: ZY + .045 - .085 * math.exp(-((abs(x) - X0) / .17) ** 2); YU = [V((x, YY, alza(x))) for x in [-.82 + 1.64 * i / 48 for i in range(49)]]; pesar(tubo('yugo', YU, .044, 'roble_c', False, 12), wy)
for s in (1, -1):
    pesar(tubo('almohadilla', [V((s * x, YY, alza(x) - .004)) for x in [mezcla(X0 - .17, X0 + .17, i / 14) for i in range(15)]], .056, 'cuero_s', False, 12), wy); pesar(torno('contera', [(0, 0), (.050, 0), (.058, .02), (.050, .05), (.060, .08), (.030, .13), (0, .14)], 18, 'oro_c', Matrix.Translation((s * .78, YY, alza(.8))) @ Matrix.Rotation(s * pi / 2, 4, 'Y')), wy)
    for x in (.22, .72): aro(V((s * x, YY, alza(x) + .070)), V((0, 1, 0)), .034, wy, .009, 'oro_c')
pesar(torno('nudo', [(0, -.12), (.062, -.115), (.070, -.09), (.058, -.07), (.058, .07), (.070, .09), (.062, .115), (0, .12)], 20, 'hierro_s', Matrix.Translation((0, YY, alza(0))) @ Matrix.Rotation(pi / 2, 4, 'Y')), wy)
MANO = V((.17, -.50, SUELO + 1.10))  # donde la pose de animar.py deja el puño izquierdo
for n, s in (('a', -1), ('b', 1)):
    for l in (1, -1):
        b = V((s * X0 + l * .078 * TALLA, Y0 - 1.30 * TALLA, 1.86 * TALLA)); q = V((s * (X0 + l * s * .25), YY, alza(.72) + .07)); m = V((s * .014, .014 * l, 0)); f = lambda p, n=n: (lambda k, j: {n + '_cabeza': k, 'yugo': (1 - k) * j, 'carro': (1 - k) * (1 - j)})(paso(YY - .1, Y0 - 1.2 * TALLA, p.y), paso(-.9, YY + .1, p.y))
        pesar(tubo('rienda', linea([b, b.lerp(q, .5) - V((0, 0, .03)), q, q.lerp(MANO, .5) + V((0, 0, .02)), MANO + m], 9), .011, 'cuero_s', False, 6), f)
    pesar(tubo('cabo', linea([MANO + m, MANO + m + V((.02, .05, -.10)), MANO + m + V((.03 * s, .06, -.28))], 6), .011, 'cuero_s', False, 6), cj)

bpy.data.objects.remove(molde); rig.data.transform(Matrix.Translation((0, CENTRO, 0)))
for o in piezas: o.data.transform(Matrix.Translation((0, CENTRO, 0))); o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
