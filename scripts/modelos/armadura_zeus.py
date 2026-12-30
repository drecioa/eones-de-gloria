# Viste a Zeus según las vistas de Diego: himatión de lino que cruza del hombro izquierdo al costado derecho con greca de oro, broche de sol, laurel, brazales, sandalias, melena y barba canas, y el rayo en la mano.
from ropero import *
material('lana_z', 'tela', (.50, .47, .43), (.80, .77, .72)); material('lana_g', 'tela', (.60, .57, .52), (.80, .77, .71), limpio=True); material('oro_z', 'metal', (.40, .18, .026), (.80, .45, .085)); material('oro_v', 'metal', (.30, .145, .026), (.66, .38, .090)); material('hilo_z', 'tela', (.42, .21, .035), (.74, .43, .10), limpio=True)
material('rayo_z', 'laca', (.70, .36, .040), (1, .66, .15)); material('cuero_z', 'cuero', (.055, .024, .013), (.175, .080, .042)); material('canas', 'pelo', (.36, .34, .32), (.62, .60, .57))
ACABADO['piel'] = dict(valor=.76, sat=1.12, tinte=(1., .80, .62)); ACABADO['ojos'] = (.75, .95, 1.1); ACABADO['detalle'] = 2.3, ('lana_g', 'hilo_z'); random.seed(7)
O_, V_, L_, C_ = 'oro_z', 'oro_v', 'lana_z', 'cuero_z'; PX = ZO / 1371  # metros por píxel de las vistas: los ojos en y=119 y el suelo en 1490
def zv(y): return (1490 - y) * PX
def pv(p): return p.x / PX, 1490 - p.z / PX  # de metros a píxeles, con x desde el centro
rad = math.radians; onda = lambda x, k=.8: abs(math.sin(math.pi * x)) ** k  # pliegue de lomo redondo y fondo marcado

# --- faldas: una superficie que cae de la cintura por fuera de las piernas
YB = -.045; Y0, Y1 = 520, 1192; ANCHO = [(Y0, .200, .142), (583, .212, .150), (700, .238, .172), (900, .258, .184), (Y1, .282, .196)]
PIERNA = [[radio(2 * math.pi * i / 72, zv(mezcla(Y0, Y1, j / 14)), 0) for i in range(72)] for j in range(15)]
def lisa_f(a, y):
    _, *e = 0, *interpola(ANCHO, y); return 1 / math.hypot(math.sin(a) / e[0], math.cos(a) / e[1])
FALDA = []  # el radio en cada ángulo y altura, con lo que sobresalen los muslos
for j in range(15):
    y = mezcla(Y0, Y1, j / 14); f = []
    for i in range(72):
        a = 2 * math.pi * i / 72; d = cen(a, 1, 0); k = arbol.ray_cast(V((0, YB, zv(y))) + d * .6, -d); f.append(max(lisa_f(a, y), min(.31, (.6 - k[3] if k[0] else 0) + .014) if y > 640 else 0))
    for _ in range(3): f = [max(f[i], (f[i - 1] + f[i] + f[(i + 1) % 72]) / 3) for i in range(72)]
    FALDA.append(f)
def en_falda(a, y, mas=0):
    x, t = a / (2 * math.pi) * 72 % 72, max(0, min(13.9999, (y - Y0) / (Y1 - Y0) * 14)); i, j = int(x), int(t); f = lambda j: mezcla(FALDA[j][i], FALDA[j][(i + 1) % 72], x - i); return cen(a, mezcla(f(j), f(j + 1), t - j) + mas + .026 * paso(.2, -.6, math.cos(a)) * paso(6, 14, t), zv(y), YB)
def peso_f(p):  # sigue a los muslos más que una túnica larga: llega a media pierna y en el lanzamiento da la zancada
    if p.z > ZC + .04: return rigido(p)
    s = .92 * paso(0, 1, (ZC + .03 - p.z) / (ZC * .22)) + .08 * paso(ZR + .20, ZR + .10, p.z)  # la cadera se suelta antes de que entre la pantorrilla: el .glb solo admite cuatro huesos por punto
    d = .5 + .5 * math.tanh(p.x / .07); c = .96 * paso(ZR + .10, ZR - .14, p.z); return {'pelvis': 1 - s, 'thigh_l': s * d * (1 - c), 'thigh_r': s * (1 - d) * (1 - c), 'calf_l': s * d * c, 'calf_r': s * (1 - d) * c}
def tunica(u, v):  # la de debajo: tablas que nacen del pliegue de la cintura y se abren hacia el bajo
    a = 2 * math.pi * u; f = 19 * u + .22 * math.sin(2 * math.pi * 3 * u); return en_falda(a, mezcla(Y0 + 40, Y1, v), (.004 + .015 * v ** .8) * (onda(f) - .5) + .004 * math.sin(2 * math.pi * f * .37) * v)
o = rejilla('tunica', lambda u, v: tunica(u, .948 * v), 304, 17, L_, True); pesar(o, peso_f)
# el paño de encima: su canto baja de la cintura al costado derecho, por delante y por detrás. Ángulo en grados (0 al frente, 90 a su izquierda) y altura en píxeles
CANTO = [(-226, 560), (-213, 716), (-190, 880), (-159, 1023), (-126, 1110), (-98, 1150), (-78, 1140), (-57, 1086), (-25, 982), (0, 870), (17, 737), (26, 560)]
def suaviza(P, n):
    s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + math.hypot((b[0] - a[0]) * 2.6, b[1] - a[1]))
    P = [interpola([(q, *p) for q, p in zip(s, P)], s[-1] * i / n) for i in range(n + 1)]
    for _ in range(n // 7): P = [P[0]] + [[(x + 2 * y + z) / 4 for x, y, z in zip(a, b, c)] for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
    return P
CS = suaviza(CANTO, 200); YS = 536; EA = .245 / PX * math.pi / 180  # píxeles por grado, para medir sobre la tela
def sobre(u, v):  # las vueltas del paño siguen al canto: nacen juntas en la cintura y cuelgan abiertas por el costado
    a, y = tramo([p[0] for p in CS], u), tramo([p[1] for p in CS], u); y = mezcla(YS, y, v); abre = paso(20, 330, tramo([p[1] for p in CS], u) - YS); w = v ** .85 + .025 * math.sin(3 * rad(a)) * math.sin(math.pi * v)
    h = .021 * (.6 + .4 * math.sin(7 * w + 2 * rad(a))) * onda(10.5 * w + .3 * math.sin(2 * rad(a)) + .25 * math.sin(9 * w)) + .011 * onda(3.7 * w + .8 + .4 * math.sin(rad(a) * 1.5)); return en_falda(rad(a), y, .0185 + abre * h * paso(0, .06, v) * paso(32, 80, min(math.hypot((p[0] - a) * EA, p[1] - y) for p in CS)))
o = rejilla('sobrefalda', sobre, 170, 72, L_); pesar(o, peso_f)
def tira_greca(nombre, S, n, peso):  # S(u, v) da la banda entera; n, vueltas de la llave
    o = rejilla(nombre, S, n * 8, 9, 'lana_g'); o.data.materials.append(sastre.MATS['hilo_z']); assert len(o.data.polygons) == n * 72
    for c in o.data.polygons: c.material_index = int(llave(c.index // 9, c.index % 9))
    pesar(o, peso)
    for v in (0, 1): pesar(tubo('greca_r', [S(i / (n * 6), v) for i in range(n * 6 + 1)], .0030, 'hilo_z', False, 5), peso)
tira_greca('greca_b', lambda u, v: tunica(u, mezcla(1, .944, v)) + cen(2 * math.pi * u, .0015 * math.sin(math.pi * v), 0), 26, peso_f)
CB = suaviza(CANTO, 400)
def banda_s(u, v):  # corre por dentro del canto, siempre igual de ancha
    k = u * 400; p, q, r = (tramo([c[j] for c in CB], u) for j in (0, 1)), CB[max(0, int(k) - 6)], CB[min(400, int(k) + 6)]; a, y = p; tx, ty = (r[0] - q[0]) * EA, r[1] - q[1]; n = math.hypot(tx, ty); nx, ny = ty / n, -tx / n; w = 37 * (1 - v) - 1; return en_falda(rad(a + nx * w / EA), y + ny * w, .0255 + .003 * onda(u * 9))
tira_greca('greca_s', banda_s, 40, peso_f)

# --- el paño del torso, cortado del cuerpo: los pliegues irradian del broche y se vencen sobre la cintura
BX, BY = 123, 311  # el broche, en píxeles
DIAG = {-1: [(-190, 520), (-147, 494), (-60, 432), (20, 372), (86, 318), (150, 268), (260, 200)], 1: [(-190, 556), (-122, 508), (-30, 430), (60, 352), (139, 276), (180, 240), (260, 190)]}  # canto de arriba, por delante y por detrás
def diag(x, cara): return interpola(DIAG[cara], x)[0]
def corte_d(c): x, y = pv(c); f = paso(-.10, .02, c.y + .02 * (c.x < 0)); return (mezcla(diag(x, -1), diag(x, 1), f) - y) * PX
def pliegue(c):
    x, y = pv(c); f = c.y > -.03; dx, dy = (139 if f else BX) - x, y - (276 if f else BY); r = math.hypot(dx, dy); th = math.degrees(math.atan2(dy, dx + 20)); s = th + 16 * (r / 300) ** 2
    return paso(25, 210, r) * (.020 * onda(s / 8.0) + .009 * onda(s / 21 + .3)) * (.35 + .65 * paso(4, 34, (y - diag(x, 1 if f else -1))))
bm = trozo(lambda c: zv(640) < c.z < ZN + .05 and por_brazo(c) < .5, [corte_d, lambda c: por_brazo(c) - .10, lambda c: abs(c.x) - .222 if c.z < zv(352) else -.01, lambda c: 1 - math.hypot(c.x / .10, (c.y - H['neck_01'].y) / .105) if c.z > ZH else -1, lambda c: zv(596) - c.z], .013, 30)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True, smooth=.6); bm.normal_update()
for v, n in [(v, v.normal.copy()) for v in bm.verts]:  # y se ensancha hasta la anchura del talle, donde el paño se embolsa
    x, y = pv(v.co); k = paso(360, 500, y); v.co += n.lerp(cen(math.atan2(v.co.x, -(v.co.y - YB)), 1, 0), paso(330, 420, y)).normalized() * pliegue(v.co)
    if k and abs(v.co.x) < .30:
        a = math.atan2(v.co.x, -(v.co.y - YB)); r = math.hypot(v.co.x, v.co.y - YB); m = lisa_f(a, max(Y0, y)) + .022 + pliegue(v.co) * .9 + .016 * math.sin(math.pi * paso(500, 600, y)) - .034 * paso(562, 594, y); v.co += cen(a, max(0, m - r) * k, 0)
for _ in range(2): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
o = objeto('himation', bm, L_); pesar(o, pesos_cuerpo); HIM = superficie('himation')
def sobre_h(x, y, cara, mas): p = V((x * PX, cara * .7, zv(y))); k = [h[0].y * cara for t in (HIM[0], arbol) if (h := t.ray_cast(p, V((0, -cara, 0))))[0]]; return (max(k) if k else 0) + mas
def franja(nombre, camino, mas=.004):  # banda de greca tendida sobre el paño, siguiendo un camino de ángulos y píxeles
    n = round(sum(math.hypot((b[0] - a[0]) * EA * .85, b[1] - a[1]) for a, b in zip(camino, camino[1:])) / 37 * 1.12); N = n * 8; P = suaviza(camino, N); G = []
    for i in range(N + 1):
        a, b = P[max(0, i - 2)], P[min(N, i + 2)]; e = EA * .85; tx, ty = (b[0] - a[0]) * e, b[1] - a[1]; m = math.hypot(tx, ty); G.append([(P[i][0] - ty / m * 37 * v / e, P[i][1] + tx / m * 37 * v) for v in [j / 9 for j in range(10)]])
    def r(a, y): d = cen(rad(a), 1, 0); k = HIM[0].ray_cast(V((0, YB, zv(y))) + d * .5, -d); return .5 - k[3] if k[0] else 0
    Y = [[r(*q) for q in f] for f in G]
    for _ in range(30): Y = [[max(Y[i][j], sum(Y[max(0, min(N, i + a))][max(0, min(9, j + b))] for a, b in ((0, 0), (2, 0), (-2, 0), (0, 1), (0, -1))) / 5) for j in range(10)] for i in range(N + 1)]
    tira_greca(nombre, lambda u, v: (lambda i, j: cen(rad(G[i][j][0]), Y[i][j] + mas, zv(G[i][j][1]), YB))(round(u * N), round(v * 9)), n, pesos_cuerpo)
def angular(x, y, cara): return math.degrees(math.atan2(x * PX, -(cara * sobre_h(x, y, cara, 0) - YB))) - (360 if cara > 0 and x > 0 else 0), y
franja('greca_d', [angular(x, y, 1) for x, y in ((112, 303), (100, 314), (60, 352), (15, 391), (-30, 430), (-76, 470))] + [(-112, 503), (-90, 507), (-68, 494)] + [angular(x, y, -1) for x, y in ((-100, 461), (-60, 432), (-20, 402), (20, 372), (55, 344), (86, 318), (104, 303))]); franja('greca_v', [angular(x, y, -1) for x, y in ((140, 335), (134, 400), (116, 470), (92, 530), (74, 588))], .005)

# --- el hombro izquierdo: el paño recogido en el broche cubre el deltoides y se junta otra vez en la espalda
EB = (H['lowerarm_l'] - H['upperarm_l']).normalized(); AR = V((-EB.z, 0, EB.x)); AR = (AR - EB * AR.dot(EB)).normalized(); BD, BT = (V((x * PX, c * sobre_h(x, y, c, .004), zv(y))) for x, y, c in ((BX - 6, BY - 4, -1), (139, 286, 1)))
def haz_(c, B): p = c - B; k = p.dot(EB); return math.degrees(math.atan2(k, (p - EB * k).length)), k, p.dot(AR)  # abanico de pliegues que nace en B
def atras(c): return paso(BD.y + .06, BT.y - .06, c.y)
def orilla(c): (g, k, z), (g1, k1, z1) = haz_(c, BD), haz_(c, BT); t = atras(c); return max(mezcla(g - 72, g1 - 72, t) * .002, mezcla(k, k1, t) - .20, -.012 - (z1 if t > .5 else z))
bm = trozo(lambda c: c.x > .10 and c.z > zv(520) and por_brazo(c) < .8, [orilla, lambda c: .118 + .02 * abs(c.y) - c.x], .018, 12); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True, smooth=.6); bm.normal_update()
for v, n in [(v, v.normal.copy()) for v in bm.verts]:
    t = atras(v.co); g, r = (mezcla(a, b, t) for a, b in zip(haz_(v.co, BD)[:1] + ((v.co - BD).length,), haz_(v.co, BT)[:1] + ((v.co - BT).length,))); v.co += n * (.014 * onda(g / 15 + .2 * math.sin(6 * t)) + .006 * onda(g / 37 + .4)) * paso(.02, .09, r)
bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True); o = objeto('embozo', bm, L_); pesar(o, pesos_cuerpo)
TODO = superficie('himation', 'sobrefalda', 'tunica')
def cola(u, v):  # la punta del paño, que cae suelta por la espalda
    a = paso(0, .16, v); x = mezcla(mezcla(130, 108 - 26 * v, a), mezcla(146, 160 + 18 * v, a), u); y = mezcla(250, 810 - 36 * u, v); k = [h[0].y for t in TODO for d in (-.02, 0, .02) if (h := t.ray_cast(V((x * PX + d, .7, zv(y))), V((0, -1, 0))))[0]]; return V((x * PX, max(k, default=.10) + .014, zv(y)))
CL = [[cola(i / 28, j / 34) for j in range(35)] for i in range(29)]
for i in range(29):
    for j in range(1, 35): CL[i][j].y = max(CL[i][j].y, CL[i][j - 1].y - .004)
for _ in range(40): CL = [[V((p.x, max(p.y, (CL[max(0, i - 1)][j].y + CL[min(28, i + 1)][j].y + CL[i][max(0, j - 1)].y + CL[i][min(34, j + 1)].y) / 4), p.z)) for j, p in enumerate(f)] for i, f in enumerate(CL)]
o = rejilla('cola', lambda u, v: CL[round(u * 28)][round(v * 34)] + V((0, .004 + .016 * paso(0, .2, v) * onda(3.4 * u + .15 * math.sin(4 * v)), 0)), 28, 34, L_); pesar(o, peso_f)

# --- broche de sol
q = mira(V((BX * PX, min(h[0].y for t in superficie('himation', 'embozo', 'greca_d', 'greca_v') if (h := t.ray_cast(V((BX * PX, -.7, zv(BY))), V((0, 1, 0))))[0]) - .011, zv(BY))), V((.22, -1, .28))); WB = pesos_cuerpo(BD); wb = lambda p: WB; R = .052  # se mueve con la tela que recoge
pesar(torno('broche', [(0, .006), (R * .76, .006), (R * .80, .013), (R * .90, .016), (R * .98, .010), (R, -.004), (0, -.004)], 40, O_, q), wb); teñir(piezas[-1], V_, lambda p: (q.inverted() @ p).to_2d().length < R * .74); esfera('boton', q @ V((0, 0, .009)), .0105, O_, wb)
for i in range(12):
    d = V((math.cos(math.pi * i / 6), math.sin(math.pi * i / 6), 0)); lat = V((-d.y, d.x, 0)); pesar(rejilla('petalo', lambda u, v: q @ (d * R * mezcla(.20, .74, v) + lat * (2 * u - 1) * R * .115 * math.sin(math.pi * min(1, .18 + .82 * v)) + V((0, 0, .007 + .006 * (1 - abs(2 * u - 1)) * (1 - .5 * v)))), 4, 5, O_), wb)

# --- brazales que se abren hacia el codo, con una rama de laurel, y sandalias de tiras ribeteadas
for l, s in (('l', 1), ('r', -1)):
    w = lambda p, l=l: {'lowerarm_' + l: 1}; h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); L = (m - h).length; S = cana(l, 'lowerarm', 'hand', .30, .97, .008, lambda t: .015 * (1 - t) ** 1.4); chapa('brazal', S, V_, w, 40, 12); BR = [BVHTree.FromPolygons([v.co.copy() for v in piezas[-1].data.vertices], [tuple(p.vertices) for p in piezas[-1].data.polygons])]
    for v, g in ((.015, .010), (.10, .007), (.89, .007), (.985, .010)): relieve('brazal_r', S, vuelta(v, 40), g, O_, w, .007, True)
    fu = V((s * .62, -.45, .62)); fu = (fu - d * fu.dot(d)).normalized(); rama([h + d * L * t + fu * .06 for t in (.88, .76, .62, .48)], 3, .045, .0115, BR, w, lambda p, h=h, d=d: h + d * (p - h).dot(d), 36, .0024, alto=.0045, mat=O_)
    sandalia(l, C_, False); pie = empeine(l); F = H['foot_' + l]; w = pesos_cuerpo
    planta = [v.co for v in piezas[-1].data.vertices if v.co.z > .002]; m = sum(planta, V()) / len(planta); pesar(tubo('suela_r', [p + (p - m).normalized() * .001 for p in sorted((p for p in planta if (p - m).length > .02), key=lambda p: math.atan2(p.y - m.y, p.x - m.x))], .0042, O_, True, 6), w)
    for a, b in ((.10, .26), (.28, .48), (.48, .72), (.70, .92)):
        T_ = [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)]; relieve('tira_o', pie, T_, .0225, O_, w, .0035); relieve('tira', pie, T_, .0165, C_, w, .0065)
    relieve('tira_o', pie, recta((.5, .20), (.5, 1), 16), .0245, O_, w, .0060); relieve('tira_c', pie, recta((.5, .20), (.5, 1), 16), .018, C_, w, .0085)
    T_ = cana(l, 'calf', 'foot', .74, .87, .006); wc = lambda p, l=l: {'calf_' + l: .75, 'foot_' + l: .25}; relieve('tobillo_o', T_, vuelta(.5, 40), .037, O_, wc, .006, True); relieve('tobillo', T_, vuelta(.5, 40), .028, C_, wc, .009, True)
    c0, c1 = T_(0, .6), pie(.5, .95)
    for r, mt, dy in ((.0125, O_, 0), (.0100, C_, -.0045)): pesar(tubo('tira_u', [c0.lerp(c1, i / 5) + V((0, dy - .004 - .008 * math.sin(math.pi * i / 5), 0)) for i in range(6)], r, mt, False, 8), wc)
    bm = trozo(lambda c: c.x * s > 0 and c.z < .19, [lambda c: c.z - .115, lambda c: .004 - c.z, lambda c: F.y + .020 + .45 * (.09 - c.z) - c.y], .004, 1); o = objeto('talon', bm, C_); grosor(o, .003); pesar(o, w)

# --- melena: ondas que salen de la raya del medio, se apartan de la cara y caen hacia atrás hasta media espalda
CANA = (.66, .64, .61); concha('casquete', 'canas', lambda g: ZO + mezcla(mezcla(.090, .050, paso(8, 50, abs(g))), -.075, paso(72, 112, abs(g))), .008)
def guedeja(s, p, capa_, largo_=1., r=.0145, x=None):  # p va de la frente (0) a la nuca (1); las del flequillo nacen a lo ancho de la frente, en x
    A = rad(mezcla(66, 179, p ** .85)); f0 = rad(mezcla(-62, 62, p) + random.uniform(-3, 3)); h = .007 + .009 * capa_; raiz = V((-s * .03, math.sin(f0), math.cos(f0)) if x is None else (s * x, -.86, .56 - .30 * x * x)).normalized(); sale = V((s * math.sin(A), -math.cos(A), -.10 + .20 * capa_ / 2)).normalized(); K = 25; l = []; vu = random.uniform(.6, 1.3)
    fin_ = zv((mezcla(284, 382, paso(.05, .8, p)) - 26 * capa_ + random.uniform(-14, 14)) * largo_); fase = 5.2 * p + 1.7 * capa_ + random.uniform(-.5, .5) + (s > 0) * .8; ot = V((math.cos(A), s * math.sin(A), 0)) * s
    for k in range(K + 1):
        t = k / K; q = min(1, t / .36); e = math.sin(math.pi * q) * .020 * (1 - .7 * p) * vu; c = paso(0, 1, q) * .5 + q * .5; d = raiz.slerp(sale, c, sale); d = d if x is None else (d + V((s * .10, .10, .62)) * math.sin(math.pi * q) ** .8).normalized(); P = CR + V((d.x * (CX + h + e), d.y * (CY + h + e), d.z * (CZ + h + e))); o_ = .0065 * math.sin(fase + 13 * q) * q
        if t > .36: c = (t - .36) / .64; z0 = P.z; P = P + V((s * math.sin(A) * .125, -math.cos(A) * .105 + .055 * math.sin(A), 0)) * (c ** .8) * (1 - .30 * c * c); P.z = mezcla(z0, fin_, c); o_ = (.0045 + .0135 * paso(0, .35, c)) * math.sin(fase + 13 + 14 * c)
        P += ot * o_ + V((d.x, d.y, 0)) * o_ * .55 * math.cos(fase + 9 * t); l.append(fuera_de(P, .010 + .006 * capa_))
    mechon('melena', l, r, cuello_, CANA, .42, .80)
for s in (1, -1):
    for capa_, n in ((0, 17), (1, 18), (2, 14)):
        for i in range(n): guedeja(s, (i + .5 + random.uniform(-.25, .25)) / n, capa_, random.uniform(.93, 1.04), .0170 - .0015 * capa_)
for s in (1, -1):  # el flequillo, peinado hacia atrás desde la frente
    for i in range(9): x = (i + .3) / 9; guedeja(s, mezcla(.42, .02, x), 1.9, random.uniform(.90, 1.02), .0135, x)
BLANCA = (.80, .78, .75); barba_ondas(BLANCA, .046, .034, .042, .058, .0105, .42, .62)
for i in range(26):  # los mechones de delante, más largos y ondulados
    x = mezcla(-.058, .058, (i + .5) / 26) + random.uniform(-.002, .002); e = 1 - (abs(x) / .066) ** 2; L = .060 + .070 * e + random.uniform(-.010, .010); z0 = ZO - .100 + .30 * abs(x); fase = random.uniform(0, 6.28); h_ = arbol.ray_cast(V((x, -.6, z0)), V((0, 1, 0)))[0]; l = []
    for k in range(17): t = k / 16; l.append(V((x * (1.12 - .45 * t * t) + .0085 * math.sin(fase + 9 * t) * paso(0, .3, t), h_.y - .010 - .016 * math.sin(math.pi * min(1, t * 1.1)) + .004 * math.cos(fase + 9 * t), z0 - L * t)))
    mechon('barba', l, .0098, cabeza, BLANCA, .42, .70)
for s in (1, -1):  # cejas pobladas
    for i in range(9):
        t = i / 8; x = s * mezcla(.013, .054, t); z = ZO + mezcla(.0065, .0205, paso(0, .75, t)) - .006 * paso(.7, 1, t); d = V((s * 1, 0, mezcla(.75, -.10, t))).normalized(); l = []
        for k in range(5): p = V((x, 0, z)) + d * .018 * (k / 4 - .3); h_ = arbol.ray_cast(V((p.x, -.6, p.z)), V((0, 1, 0)))[0]; l.append(V((p.x, h_.y - .003 - .003 * math.sin(math.pi * k / 4), p.z)))
        mechon('ceja', l, .0036, cabeza, CANA, .3)

# --- laurel de oro: dos ramas que suben de la nuca a la frente y dejan libre la raya
for s in (1, -1):
    def tallo_l(t): g = rad(mezcla(168, 14, t)); return V((s * (CX + .042 - .016 * paso(.7, 1, t)) * math.sin(g), CR.y - (CY + .042 - .016 * paso(.7, 1, t)) * math.cos(g), zv(mezcla(108, 24, t ** 1.15))))
    pesar(tubo('rama', [tallo_l(i / 24) for i in range(25)], .0042, O_, False, 6), cabeza)
    for i in range(10):
        t = .06 + .098 * i; b = tallo_l(t); tg = (tallo_l(t + .03) - b).normalized(); ra = V((b.x, b.y - CR.y, .25 * (b.z - CR.z))).normalized(); no = ra.cross(tg).normalized()
        for k in (1, -1) if i < 9 else (0,):
            d = (tg + no * .62 * k + ra * .28).normalized(); lat = d.cross(ra).normalized(); LH = .062 - .010 * abs(t - .5); pesar(rejilla('hoja', lambda u, v: b + d * LH * v + lat * (2 * u - 1) * .0130 * math.sin(math.pi * min(1, v ** .85 * .94 + .05)) + ra * (.0045 * (1 - abs(2 * u - 1)) * math.sin(math.pi * v) + .010 * v * v), 4, 6, O_), cabeza); grosor(piezas[-1], .0016)

# --- el rayo: empuñadura de ocho caras con dos anillos y una hoja facetada en zeta a cada lado
q = agarre('r'); mano = lambda p: {'hand_r': 1}; E = .584 / 210; facetas = lambda _: [setattr(p, 'use_smooth', False) for p in piezas[-1].data.polygons]
facetas(tallo(q, 'puno', [(0, -.080), (.0165, -.080), (.0165, .080), (0, .080)], 'rayo_z', 'r', 8))
for z in (-.076, .076): facetas(tallo(q, 'anillo', [(.0165, z - .014), (.0265, z - .009), (.0290, z), (.0265, z + .009), (.0165, z + .014)], 'rayo_z', 'r', 8))
IZ, LO, DE = [(-9, 28), (-37, 115), (0, 98), (1, 210)], [(-1, 28, 5), (-15, 93, 10), (15, 82, 10), (1, 210, 0)], [(7, 28), (8, 73), (38, 57), (1, 210)]
for s in (1, -1):
    for c in (1, -1):
        filas = [[(*a, 0), b, (*d, 0)] for a, b, d in zip(IZ, LO, DE)]
        o = rejilla('rayo', lambda u, v: (lambda p: q @ V((s * p[0] * E, c * p[2] * E, s * p[1] * E)))(filas[round(v * 3)][round(u * 2)]), 2, 3, 'rayo_z'); facetas(o); pesar(o, mano)

quitar(cuerpo, lambda p: zv(1150) < p.z < zv(560) and abs(p.x) < .34 and por_brazo(p) < .5 or zv(600) < p.z < zv(430) and abs(p.x) < .19 and corte_d(p) < -.075)
terminar(('Eyes', 'Eyelashes')); ver_prueba()
