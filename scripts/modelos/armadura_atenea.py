# Viste a Atenea según las vistas de Diego: coraza y cinto de bronce con laureles y búho, manto blanco de un hombro con greca de oro, falda plisada, casco con cresta carmesí, lanza y escudo del búho.
from ropero import *
material('lana', 'tela', (.60, .49, .40), (.96, .83, .71)); material('hilo', 'tela', (.42, .17, .014), (.72, .36, .045), limpio=True); material('lana_g', 'tela', (.68, .56, .46), (.97, .85, .73), limpio=True)
material('oro_a', 'metal', (.60, .28, .045), (.98, .57, .135)); material('bronce_a', 'metal', (.32, .145, .024), (.68, .37, .080))
material('bronce_b', 'metal', (.13, .062, .014), (.27, .15, .040)); material('oro_b', 'metal', (.60, .28, .045), (.98, .57, .135)); material('campo', 'cuero', (.035, .016, .010), (.12, .052, .028)); material('correaje', 'cuero', (.09, .028, .014), (.24, .082, .040)); material('fresno', 'madera', (.075, .024, .012), (.22, .080, .038)); material('castaño', 'pelo', (.040, .018, .009), (.17, .080, .040))
ACABADO['piel'] = dict(valor=.80, sat=1.08, tinte=(1., .80, .62), labios=(.36, .095, .060)); ACABADO['cejas'] = (.20, .11, .07); ACABADO['ojos'] = (1.05, .95, .85)
ACABADO['detalle'] = 2.3, ('lana_g', 'hilo', 'bronce_b', 'oro_b')  # la greca y los búhos llevan más textura por centímetro que el resto
O_, B_ = 'oro_a', 'bronce_a'; PX = ZO / 1373; YC = -.045  # metros por píxel de las vistas (los ojos mandan) y eje del torso
def zv(y): return (1505 - y) * PX - .030 * paso(560, 440, y)  # altura de un píxel; el pecho de este cuerpo queda algo más bajo
def tramo(l, t): t = max(0, min(.99999, t)) * (len(l) - 1); i = int(t); return mezcla(l[i], l[i + 1], t - i)
def interpola(pts, x):  # pts = [(x, y...)], ordenados
    for a, b in zip(pts, pts[1:]):
        if x <= b[0]: t = max(0, (x - a[0]) / (b[0] - a[0])); return [mezcla(p, q, t) for p, q in zip(a[1:], b[1:])]
    return list(pts[-1][1:])
def suave(l, n, cierra=False):
    for _ in range(n): l = [(l[i - 1 if i or cierra else 0] + l[i] * 2 + l[(i + 1) % len(l) if cierra else min(len(l) - 1, i + 1)]) / 4 for i in range(len(l))]
    return l

# --- radio del torso alrededor de su eje, alisado: sobre él se ajusta todo el metal
NA, NZ, Z0, Z1 = 180, 64, ZC - .08, ZH + .02
def tabla(arboles, tope=.30, n=8):
    T_ = [[max([k[3] and .6 - k[3] for t in arboles if (k := t.ray_cast(V((0, YC, z)) + d * .6, -d))[0]], default=.06) for z in [mezcla(Z0, Z1, j / NZ) for j in range(NZ + 1)]] for d in [cen(2 * math.pi * i / NA, 1, 0) for i in range(NA)]]
    T_ = [[min(tope, r) for r in l] for l in T_]
    for _ in range(n): T_ = [[(T_[i - 1][j] + T_[(i + 1) % NA][j] + T_[i][max(0, j - 1)] + T_[i][min(NZ, j + 1)] + T_[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]
    return T_
def radio_en(T_, a, z): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (z - Z0) / (Z1 - Z0); return mezcla(tramo(T_[i % NA], t), tramo(T_[(i + 1) % NA], t), x - i)
TT = tabla([arbT], .165); en_torso = lambda a, z, s=0: cen(a, radio_en(TT, a, z) + s, z, YC)
frontal = lambda a: math.exp(-(math.sin(a / 2) / .26) ** 2) + math.exp(-(math.cos(a / 2) / .26) ** 2)  # 1 en el centro del pecho y de la espalda

# --- hojas y ramas de laurel en relieve
def cerca(sups, p, eje): q, n = min((t.find_nearest(p)[:2] for t in sups), key=lambda k: (p - k[0]).length); return q, n if n.dot(q - eje(q)) > 0 else -n
en_eje = lambda p: V((0, YC, p.z))
def hoja(c, d, L, W, sups, peso, eje=en_eje, alto=.0045, nombre='hoja', mat=O_):
    _, n = cerca(sups, c, eje); d = (d - n * d.dot(n)).normalized(); lat = n.cross(d)
    def f(u, v): w = 2 * u - 1; q, m = cerca(sups, c + d * L * v + lat * w * W * max(.02, math.sin(math.pi * min(1, v * .92 + .06))) ** .8, eje); return q + m * (.001 + alto * (1 - .75 * abs(w)) * (1 - .5 * v))
    pesar(rejilla(nombre, f, 4, 5, mat), peso)
def rama(pts, n, L, W, sups, peso, eje=en_eje, abre=38, r=.0028, t0=.12, alto=.0045):
    """Tallo que pasa por pts, con n pares de hojas y una en la punta."""
    P = [V([tramo([p[k] for p in pts], i / 16) for k in range(3)]) for i in range(17)]; P = suave(P, 3); Q = [cerca(sups, p, eje) for p in P]
    pesar(tubo('tallo', [q + m * .002 for q, m in Q], r, O_, False, 5), peso)
    for i in range(n):
        t = mezcla(t0, .88, i / max(1, n - 1)); k = min(15, int(t * 16)); d = (P[k + 1] - P[k]).normalized(); m = Q[k][1]; e = 1 - .25 * t
        for s in (1, -1): hoja(P[k].lerp(P[k + 1], t * 16 - k), Matrix.Rotation(math.radians(abre * s), 3, m) @ d, L * e, W * e, sups, peso, eje, alto)
    hoja(P[-1], P[-1] - P[-2], L * .85, W * .85, sups, peso, eje, alto)

# --- búho de frente, como dibujo de alturas: (x, y) entre -1 y 1
def buho(x, y):
    """Devuelve altura de 0 a 1 y si es relieve pulido."""
    X = abs(x); h = 0; pecho = 1 - ((X - .27) / .34) ** 2 - ((y + .38 + .35 * X) / .56) ** 2
    if pecho > 0: h = .36 + .30 * pecho ** .5  # dos alas plegadas que se juntan en punta
    cara = 1 - (x / .86) ** 2 - ((y - .30) / .46) ** 2
    if cara > 0: h = max(h, .40 + .12 * cara)
    r = math.hypot(X - .37, y - .27)
    if r < .30: h = .82 if r > .20 else .15 if r > .13 else .72  # cercos de los ojos
    if abs(y - (.32 + .62 * X)) < .105 * (1.15 - X) and X < .92: h = 1.  # cejas en uve que acaban en penacho
    if X < .11 * (1 - (.34 - y) / .52) and -.18 < y < .34: h = 1  # pico
    return h, h > .33
def medallon(q, r, peso):
    """Disco con cerco de oro y el búho dentro."""
    pesar(torno('medallon', [(0, .004), (r * .84, .004), (r * .86, .010), (r * .92, .0125), (r * .98, .010), (r, .003), (r * .98, -.006), (0, -.006)], 28, B_, q), peso); teñir(piezas[-1], O_, lambda p: ((q.inverted() @ p).to_2d()).length > r * .84)
    n = 26; k = r * .80; o = rejilla('buho', lambda u, v: q @ V(((2 * u - 1) * k * .86, (2 * v - 1) * k, .004 + .0065 * buho(2 * u - 1, 2 * v - 1)[0])), n, n, 'bronce_b'); o.data.materials.append(sastre.MATS['oro_b']); inv = q.inverted()
    for c in o.data.polygons: p = inv @ c.center; c.material_index = int(buho(p.x / k / .86, p.y / k)[1])
    quitar(o, lambda p: (inv @ p).to_2d().length > r * .85); pesar(o, peso)
def placa_mira(p, d): z = V(d).normalized(); x = V((0, 0, 1)).cross(z).normalized(); return Matrix.Translation(p) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()

# --- coraza: el torso de metal, con el pecho marcado y molduras
ZB = lambda a: zv(578)
def coraza_(u, v): a = 2 * math.pi * u; z = mezcla(zv(600), Z1 - .02, v); return en_torso(a, z, .012)
coraza = rejilla('coraza', coraza_, 120, 34, B_, True); bm = bmesh.new(); bm.from_mesh(coraza.data)
cortar(bm, lambda c: abs(c.x) - mezcla(.150, .112, paso(zv(420), zv(330), c.z)) if c.z > zv(425) else -.01); cortar(bm, lambda c: c.z - (zv(318) if c.y > YC else zv(334) - .02 * math.exp(-(c.x / .05) ** 2)))
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002); lz = bordes(bm); bm.to_mesh(coraza.data); bm.free(); pesar(coraza, rigido); CO = superficie('coraza')
for l in lz:
    if max(p.z for p in l) > zv(500): pesar(tubo('ribete', suave(l, 3, True), .0045, O_), rigido)
fr = lambda x, y, s=.002, cara=-1: ante(CO[0], (x - 512) * PX, zv(y), s, cara)
moldura = lambda pts, r=.0036, cara=-1: pesar(tubo('moldura', suave([fr(tramo([p[0] for p in pts], i / 20), tramo([p[1] for p in pts], i / 20), .002, cara) for i in range(21)], 2), r, O_, False, 6), rigido)
for s in (1, -1):
    m = lambda *pts: [(512 + s * (x - 512), y) for x, y in pts]
    moldura(m((406, 405), (418, 432), (444, 450), (474, 450), (500, 434), (511, 414))); moldura(m((430, 452), (420, 480), (424, 515), (432, 545)), .0030); moldura(m((424, 400), (430, 470), (424, 540)), .0030, 1)
    for cara in (-1, 1): rama([fr(512 + s * x, y, .002, cara) for x, y in ((3, 574), (11, 540), (26, 506), (52, 480))], 3, .060, .0125, CO, rigido, abre=36, alto=.006)
moldura(((512, 345), (512, 420), (512, 560)), .0030, 1)
arco = lambda y, baja, s: [en_torso(a, zv(y + baja * frontal(a)), s) for a in [2 * math.pi * i / 72 for i in range(72)]]
pesar(tubo('moldura', arco(545, 28, .015), .0050, O_, True, 6), rigido)

# --- cinto ancho, que baja en punta por delante y por detrás
def cinto_(u, v): a = 2 * math.pi * u; z = mezcla(zv(577), zv(622 + 36 * frontal(a)), v); return cen(a, max(radio_en(TT, a, z), radio_en(TT, a, zv(600))) + mezcla(.020, .026, v), z, YC)
o = rejilla('cinto', cinto_, 96, 6, B_, True); CI = superficie('cinto'); pesar(o, tronco)
for v in (0, 1): pesar(tubo('cinto_r', [cinto_(i / 96, v) for i in range(96)], .0058, O_, True, 6), tronco)
for k in (0, .5):
    c = cinto_(k, .5); d = V((0, 1 if k else -1, .06)); medallon(placa_mira(c + d * .008, d), .043, tronco)
    for s in (1, -1): rama([cinto_(k + s * g, .5) for g in (.19, .155, .12, .09)], 3, .044, .0105, CI, tronco, r=.0024, abre=26)

# --- falda plisada hasta los tobillos; la greca del bajo va en su misma malla
NP, NU, ZF = 52, 208, zv(1386)
def caida(i):  # desde el cinto, cada dirección cae a plomo sin volver a meterse hasta la elipse del bajo
    a = 2 * math.pi * i / NU; r0 = radio_en(TT, a, zv(600)) + .006; r1 = 1 / math.hypot(math.sin(a) / .246, math.cos(a) / .182); l = []
    for j in range(41): z = mezcla(zv(606), ZF, j / 40); l.append(max(mezcla(r0, r1, (j / 40) ** .85), radio_en(TT, a, z) + .012 if z > Z0 else 0, l[-1] if l else 0))
    return l
CAE = [caida(i) for i in range(NU)]
for _ in range(5): CAE = [[(CAE[i - 1][j] + CAE[i][j] * 2 + CAE[(i + 1) % NU][j]) / 4 for j in range(41)] for i in range(NU)]
def en_falda(a, z, s=0): x = a / (2 * math.pi) * NU % NU; i = int(x); t = (zv(606) - z) / (zv(606) - ZF); return cen(a, mezcla(tramo(CAE[i % NU], t), tramo(CAE[(i + 1) % NU], t), x - i) + s, z, YC)
VS = [i / 14 * .945 for i in range(15)] + [mezcla(.945, .992, i / 9) for i in range(1, 10)] + [1.]
def falda_(u, v): i, j = round(u * NU), round(v * (len(VS) - 1)); a = 2 * math.pi * i / NU; t = VS[j]; return en_falda(a, mezcla(zv(606), ZF, t), mezcla(.005, .0125, t) * math.cos(2 * math.pi * NP * i / NU + .5 * math.sin(3 * a)) + .005 * t * math.sin(5 * a))
o = rejilla('falda', falda_, NU, len(VS) - 1, 'lana', True); [o.data.materials.append(sastre.MATS[m]) for m in ('lana_g', 'hilo')]; assert len(o.data.polygons) == NU * (len(VS) - 1)
for c in o.data.polygons: f = c.index % (len(VS) - 1) - 14; c.material_index = 1 + llave(c.index // (len(VS) - 1), f) if 0 <= f < 9 else 0
pesar(o, tronco)
# vuelta de tela que cruza por delante, del cinto a la cadera derecha
CR_ = [(640, 500), (655, 495), (700, 480), (770, 440), (820, 400), (870, 370), (915, 354)]
def cruce(u, v):
    y = mezcla(612, 915, v); z = zv(y); x = (interpola(CR_, y)[0] - 512) * PX; a1 = -1.75; a0 = math.asin(max(-.99, x / (en_falda(-.6, z) - V((0, YC, z))).length))
    for _ in range(4): a0 = math.asin(max(-.98, min(.98, x / (en_falda(a0, z) - V((0, YC, z))).length)))
    a = mezcla(a0, min(a1, a0 - .05), u); d = a0 - a; return en_falda(a, z, .016 + .0065 * math.sin(d * 26 + .6) * paso(0, .06, d) + .006 * paso(0, .05, d))
o = rejilla('cruce', cruce, 40, 16, 'lana'); pesar(o, tronco); pesar(tubo('cruce_r', [cruce(0, i / 24) for i in range(25)], .0042, 'lana', False, 5), tronco)

# --- manto: del broche del hombro derecho cruza el pecho, pasa bajo el brazo izquierdo y vuelve por la espalda
MA = [(-46, 306, 330), (-34, 296, 352), (-18, 300, 392), (0, 310, 420), (25, 330, 455), (50, 358, 478), (90, 396, 482), (130, 386, 480), (160, 366, 468), (180, 348, 448), (200, 330, 424), (215, 316, 390), (228, 306, 345)]
TM = tabla([arbT, *CO], .162, 0); TM = [[max(TM[(i + a) % NA][max(0, min(NZ, j + b))] for a in (-2, 0, 2) for b in (-1, 0, 1)) for j in range(NZ + 1)] for i in range(NA)]
for _ in range(4): TM = [[(TM[i - 1][j] + TM[(i + 1) % NA][j] + TM[i][max(0, j - 1)] + TM[i][min(NZ, j + 1)] + TM[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]; NM, FM = 90, 12
def manto(u, v, s=0):
    g = mezcla(MA[0][0], MA[-1][0], u); y0, y1 = interpola(MA, g); a = math.radians(g); z = zv(mezcla(y0, y1, v)); junta = paso(0, .10, u) * paso(1, .92, u)
    return cen(a, radio_en(TM, a, z) + .015 + s + junta * paso(.22, .35, v) * (.004 + .0065 * math.sin(2 * math.pi * 4.5 * v + 1.2 * math.sin(3 * u * math.pi))), z, YC)
GM = [[manto(i / NM, j / FM) for j in range(FM + 1)] for i in range(NM + 1)]
o = rejilla('manto', lambda u, v: GM[round(u * NM)][round(v * FM)], NM, FM, 'lana'); pesar(o, rigido)
borde_ = lambda u: (manto(.035 + .50 * u, .012, .009), (manto(.035 + .50 * u, .30, .009) - manto(.035 + .50 * u, .012, .009)).normalized())
greca('greca_m', borde_, .031, 12, rigido, False, 'lana_g', 'hilo')

# hombrera de tela: los pliegues van del broche a la espalda por encima del hombro
def arco_hombro(x, g, s, arb=(arbol,), baja=.0):
    c = V((x, H['upperarm_l'].y + .005, ZH - baja - max(0, abs(x) - .165) * 1.1)); d = V((0, -math.cos(math.radians(g)), math.sin(math.radians(g)))); k = [c + d * (.4 - h[3]) for t in arb if (h := t.ray_cast(c + d * .4, -d))[0]]; return max(k, key=lambda p: (p - c).length, default=c + d * .05) + d * s
def hombro(u, v):
    g = mezcla(-8, 178, v); x = mezcla(mezcla(-.092, -.128, u), mezcla(-.098, -.226, u), paso(0, .32, v) * paso(1.08, .74, v)); f = paso(0, .16, u) * paso(1, .86, u); return arco_hombro(x, g, .005 + f * (.009 + .0050 * math.sin(2 * math.pi * 4.5 * u + 2 * v) * paso(0, .2, v) * paso(1, .85, v)))
G = [[hombro(i / 24, j / 26) for j in range(27)] for i in range(25)]
for _ in range(2): G = [[(G[max(0, i - 1)][j] + G[min(24, i + 1)][j] + G[i][max(0, j - 1)] + G[i][min(26, j + 1)] + G[i][j] * 4) / 8 for j in range(27)] for i in range(25)]
o = rejilla('hombro', lambda u, v: G[round(u * 24)][round(v * 26)], 24, 26, 'lana'); pesar(o, pesos_cuerpo)
# tirante de la coraza en el otro hombro
def tirante(u, v, s=0): return arco_hombro(mezcla(.098, .142, u), mezcla(-28, 208, v), .009 + s, (arbol, *CO), .085)
G2 = [[tirante(i / 4, j / 30) for j in range(31)] for i in range(5)]; G2 = [suave(l, 4) for l in G2]
o = rejilla('tirante', lambda u, v: G2[round(u * 4)][round(v * 30)], 4, 30, B_); pesar(o, pesos_cuerpo)
for i in (0, 4): pesar(tubo('tirante_r', G2[i], .0045, O_, False, 6), pesos_cuerpo)

# --- paño que cuelga del hombro derecho por delante y por detrás y acaba en punta junto a la rodilla
SOB = [arbT, *CO, *CI, *superficie('falda', 'cruce', 'manto')]
F_ = [(312, 443), (335, 438), (420, 424), (500, 411), (560, 402), (640, 386), (740, 367), (850, 357), (950, 352), (1040, 344), (1120, 318)]; E_ = [(312, 420), (335, 419), (420, 428), (500, 434), (600, 412), (700, 394), (850, 377), (950, 367), (1050, 350), (1120, 318)]
KA, KZ, ZP0, ZP1 = 40, 60, zv(312), zv(1124)
RP = []
for i in range(KA + 1):  # de -20 a -160 grados: lo que más sobresalga, y de ahí a plomo
    d = cen(-math.radians(mezcla(15, 165, i / KA)), 1, 0); l = []
    for j in range(KZ + 1): z = mezcla(ZP0, ZP1, j / KZ); r = max([.6 - k[3] for t in SOB if (k := t.ray_cast(V((0, YC, z)) + d * .6, -d))[0]], default=.10); l.append(max(min(r, .17 if z > zv(520) else .30), l[-1] - .0012 if l else 0))
    RP.append(l)
for _ in range(5): RP = [[max(RP[i][j] - .002, (RP[max(0, i - 1)][j] + RP[min(KA, i + 1)][j] + RP[i][max(0, j - 1)] + RP[i][min(KZ, j + 1)] + RP[i][j] * 2) / 6) for j in range(KZ + 1)] for i in range(KA + 1)]
def en_pano(g, z, s=0): x = max(0, min(KA - .001, (g - 15) / 150 * KA)); i = int(x); t = (ZP0 - z) / (ZP0 - ZP1); return cen(-math.radians(g), mezcla(tramo(RP[i], t), tramo(RP[i + 1], t), x - i) + .015 + s, z, YC)
def angulo(tab, y, detras):  # grados a los que cae el canto, para que se vea en la x de la vista
    x = (512 - interpola(tab, y)[0]) * PX; z = zv(y); g = 40.
    for _ in range(12): r = (en_pano(180 - g if detras else g, z) - V((0, YC, z))).length; g = .5 * g + .5 * math.degrees(math.asin(max(0, min(.985, x / r))))
    return 180 - g if detras else g
YS = [312 + 812 * j / 40 for j in range(41)]; GF = suave([angulo(F_, y, False) for y in YS], 2); GE = suave([angulo(E_, y, True) for y in YS], 2)
def pano(u, v):  # una sola tela; bajo el brazo se escota para dejarlo pasar
    y = mezcla(318 + 215 * paso(.08, .44, u) * paso(.92, .56, u), 1120, v); a, b = tramo(GF, (y - 312) / 812), tramo(GE, (y - 312) / 812); g = mezcla(a, b, u); return en_pano(g, zv(y), .0055 * math.sin(2 * math.pi * 6 * u + 1.5 * v) * paso(0, .15, u) * paso(1, .85, u))
o = rejilla('pano', pano, 44, 30, 'lana'); pesar(o, tronco)
for nombre, GX, s in (('d', GF, 1), ('t', GE, -1)):
    def canto(u, GX=GX, s=s): y = mezcla(318, 1112, u); g = tramo(GX, (y - 312) / 812); p = en_pano(g, zv(y), .005); return p, (en_pano(g + s * 9, zv(y), .005) - p).normalized()
    greca('greca_p' + nombre, canto, .034, 17, tronco, False, 'lana_g', 'hilo')
c = V(((423 - 512) * PX, 0, zv(306))); HB = superficie('hombro', 'manto', 'pano'); c.y = min(h[0].y for t in HB for dx in (-.02, 0, .02) if (h := t.ray_cast(V((c.x + dx, -.6, c.z)), V((0, 1, 0))))[0]) - .006
medallon(placa_mira(c, (-.22, -1, .34)), .041, lambda p: {'spine_03': .6, 'clavicle_r': .4})

# --- brazales abiertos hacia el codo, con su rama, y sandalias de tiras cruzadas
for l in 'lr':
    h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); L = (m - h).length; s = 1 if l == 'l' else -1; w = lambda p, l=l: {'lowerarm_' + l: 1}
    aro('brazal', l, 'lowerarm', 'hand', .20, .93, .019, B_, O_, -.010); BR = superficie('brazal_' + l); eje = lambda p, h=h, d=d: h + d * (p - h).dot(d)
    fu = V((s * .62, -.45, .62)); fu = (fu - d * fu.dot(d)).normalized(); rama([h + d * L * t + fu * .06 for t in (.86, .70, .52, .34)], 3, .046, .0100, BR, w, eje, 34)
    sandalia(l, O_); t_ = H['foot_' + l]; pw = lambda p, l=l: pesos_cuerpo(p)
    def tobillo(g, z, l=l, s=s, t_=t_): d_ = cen(math.radians(g), 1, 0); c_ = V((t_.x + s * .004, t_.y + .004, z)); k = arbol.ray_cast(c_, d_); return c_ + d_ * (min(.075, k[3] or .045) + .0035)
    def tira(f):  # cinta plana alrededor del tobillo
        o = rejilla('tira', lambda u, v: tobillo(f(u)[0], f(u)[1] + (v - .5) * .011), 28, 1, O_); grosor(o, .003); pesar(o, pw)
    tira(lambda u: (360 * u, .150)); tira(lambda u: (180 + 180 * u, mezcla(.060, .150, u))); tira(lambda u: (180 - 180 * u, mezcla(.060, .150, u)))

# --- casco: bóveda con frontal en uve, cubrenuca acampanado y paso para la oreja
CC = V((0, CR.y + .004, ZO + .030)); RX, RY, RZ = .110, .142, .150; en_c = lambda p: V((0, CC.y, min(p.z, CC.z + .02)))
def canto_c(g):  # altura del borde respecto a los ojos
    g = abs(g); z = mezcla(.043, .064, paso(0, 16, g)); z = mezcla(z, .046, paso(28, 56, g)); z = mezcla(z, .010, paso(70, 84, g)); return ZO + mezcla(z, -.071, paso(100, 122, g))
def boveda(g, z, s=0):
    a = math.radians(g); e = min(1, max(0, (z - CC.z) / RZ)); k = math.sqrt(max(0, 1 - e ** 2.3)) if z > CC.z else 1 - .07 * paso(CC.z, ZO - .040, z) + .13 * paso(ZO - .040, ZO - .074, z)
    return V(((RX * k + s) * math.sin(a), CC.y - (RY * k + s) * math.cos(a), z + s * e))
def casco_(u, v):
    g = u * 360 - 180; zb = canto_c(g)
    if v < .62: return boveda(g, max(zb, CC.z + RZ * math.cos(v / .62 * math.pi / 2)))
    return boveda(g, mezcla(max(zb, CC.z), zb, (v - .62) / .38))
o = rejilla('casco', casco_, 96, 26, B_, True); CS = superficie('casco'); grosor(o, .004); pesar(o, cabeza)
pesar(tubo('casco_r', [casco_(i / 120, 1) for i in range(120)], .0045, O_, True, 6), cabeza)
sube = lambda g: ZO + .144 - .100 * (abs(g) / 82) ** 2
o = rejilla('frontal', lambda u, v: boveda(164 * u - 82, mezcla(canto_c(164 * u - 82) + .003, sube(164 * u - 82), v), .0035), 60, 8, B_); pesar(o, cabeza); FT = superficie('frontal')
pesar(tubo('frontal_r', [boveda(g, sube(g), .006) for g in range(-82, 83, 4)], .0042, O_, False, 6), cabeza)
pesar(tubo('frontal_b', [boveda(g, canto_c(g) + .008, .006) for g in range(-70, 71, 4)], .0036, O_, False, 6), cabeza)
for s in (1, -1): rama([boveda(s * g, z + ZO, .004) for g, z in ((80, .050), (62, .070), (42, .094), (22, .112))], 5, .042, .0105, FT, cabeza, en_c, 32, .0024)
n = 24; kx, kz, zc = .033, .036, ZO + .098; o = rejilla('buho_c', lambda u, v: boveda(math.degrees(math.asin((2 * u - 1) * kx / RX)), zc + (2 * v - 1) * kz, .0045 + .008 * buho(2 * u - 1, (2 * v - 1))[0]), n, n, 'bronce_b'); o.data.materials.append(sastre.MATS['oro_b'])
for c in o.data.polygons: c.material_index = int(buho(c.center.x / kx, (c.center.z - zc) / kz)[1])
quitar(o, lambda p: buho(p.x / kx, (p.z - zc) / kz)[0] < .05); pesar(o, cabeza)
# carrilleras angulosas que dejan la cara abierta
DEL = [(0, -.066, .066), (.22, -.050, .034), (.38, -.064, .006), (.48, -.094, -.010), (1, -.104, -.112)]; ATR = [(0, .012, .046), (.22, .016, .014), (.38, -.002, .008), (.48, -.020, -.006), (1, -.030, -.082)]
def carrillera(s, u, v, k=0):
    y0, z0 = interpola(DEL, v); y1, z1 = interpola(ATR, v); y = mezcla(y0, y1, u); return V((s * ((RX + .001) * math.sqrt(1 - (y / .128) ** 2) + k), CC.y + y, ZO + mezcla(z0, z1, u)))
for s in (1, -1):
    o = rejilla('carrillera', lambda u, v: carrillera(s, u, v), 8, 20, B_); grosor(o, .004); pesar(o, cabeza)
    pesar(tubo('carrillera_r', [carrillera(s, 0, i / 24, .001) for i in range(25)] + [carrillera(s, i / 6, 1, .001) for i in range(1, 7)] + [carrillera(s, 1, 1 - i / 24, .001) for i in range(1, 22)], .0046, O_, False, 6), cabeza)
# soporte de la cresta, de proa a nuca, y la crin
def lomo(f, h): r = V((0, math.sin(math.radians(f)), math.cos(math.radians(f)))); p = boveda(0 if r.y < 0 else 180, CC.z + RZ * max(0, r.z), 0) if r.z > 0 else boveda(180, CC.z + RZ * r.z * .8); return p + r * h, r
F0, F1 = -34, 112; alto_l = lambda f: mezcla(.052, .024, paso(F0, 90, f)); ancho_l = lambda f: mezcla(.021, .012, paso(F0, 80, f))
SEC = [(1, 0), (.62, .35), (.62, .7), (1, 1), (-1, 1), (-.62, .7), (-.62, .35), (-1, 0)]
def soporte(u, v): f = mezcla(F0, F1, v); x, h = SEC[round(u * 7)]; p, _ = lomo(f - 6 * h * (1 - v), alto_l(f) * h - .004 * (h == 0)); return p + V((x * ancho_l(f), 0, 0))
o = rejilla('soporte', soporte, 7, 30, B_); pesar(o, cabeza)
for u in (3 / 7, 4 / 7): pesar(tubo('soporte_r', [soporte(u, i / 30) for i in range(31)], .0036, O_, False, 5), cabeza)
o = rejilla('proa', lambda u, v: (lambda p: V((p.x * (2 * u - 1), p.y, p.z)))(soporte(round(v * 3) / 7, 0)), 1, 3, O_); grosor(o, .003); pesar(o, cabeza)
CARM = (.36, .012, .020); largo_c = lambda f: mezcla(.112, .128, paso(F0, 60, f)) + .05 * paso(88, F1, f)
def crin_(f, t, x):  # cada cerda sale hacia fuera y se vence hacia la nuca
    p, r = lomo(f, alto_l(f) - .004); tg = V((0, r.z, -r.y)); L = largo_c(f); return p + r * L * t * (1 - .22 * t) + tg * L * (.16 * t + .42 * t * t) - V((0, 0, .035)) * t * t * paso(70, F1, f) + V((x * ancho_l(f) * (1 + .45 * math.sin(math.pi * min(1, t * .62))), 0, 0))
o = rejilla('crin_alma', lambda u, v: crin_(mezcla(F0, F1, v), .90 * (1 - abs(2 * u - 1)) ** .8, math.copysign(.80, u - .5) * (1 - (1 - abs(2 * u - 1)) ** 6) * paso(-.02, .07, v)), 10, 40, 'crin'); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
for i, k in enumerate(ca.data): k.color = (*(c * (.40 + .30 * (i // 11 % 2)) for c in CARM), 1)
pesar(o, cabeza); puntas = []
for i in range(2300): f = random.uniform(F0, F1 if i > 160 else F0 + 3); x = random.uniform(-1, 1); t = random.uniform(.15, .74); a, b = crin_(f, t, x), crin_(f, min(1, t + .2), x); puntas.append((a, b - a + V((x * .012, 0, 0)), largo_c(f) * mezcla(.55, .36, t)))
pesar(mechones('cresta', puntas, tuple(c * 1.25 for c in CARM), .0030, .006, .38), cabeza)

# --- melena castaña y ondulada que sale del casco y cae por la espalda
concha('casquete', 'castaño', lambda g: ZO + (.058 if abs(g) < 30 else mezcla(.058, -.030, paso(30, 66, abs(g)))), .008)
ESP = [arbol, *superficie('coraza', 'manto', 'tirante', 'hombro', 'pano')]; PELO = (.120, .055, .027)
def detras(x, z): return max([h[0].y for t in ESP if (h := t.ray_cast(V((x, .5, z)), V((0, -1, 0))))[0] and h[0].y > -.10], default=-.03)
for capa_, n, r in ((0, 17, .0170), (1, 16, .0155), (2, 11, .0135)):
    for i in range(n):
        q = 2 * (i + .5) / n - 1; ax = abs(q); lado = q * (.128 - .012 * capa_); zf = zv(mezcla(476, 392, ax ** 1.6)) + random.uniform(-.018, .018) + .012 * capa_; g = math.radians(180 - q * 98); fase = 1.1 * math.sin(q * 5) + .6 * capa_ + random.uniform(-.35, .35); l = []
        for k in range(23):
            t = k / 22; z = mezcla(ZO + .010, zf, t); e = paso(ZO - .02, ZH + .035, z); on = math.sin((ZO - z) * 2 * math.pi / .072 + fase) * paso(.10, .28, t); base_ = V(((CX + .012) * math.sin(g), CR.y - (CY + .010) * math.cos(g), z)); x = lado * mezcla(1, .84, paso(.55, 1, t))
            y = max(detras(x, z) + .012 + .009 * capa_, l[-1].y - .010 if l and e > .6 else -1); p = base_.lerp(V((x, y, z)), e); l.append(p + V((.0125 * on, .009 * on * (1 if capa_ else .5) + (.005 if on > 0 else 0), 0)))
        mechon('melena', suave(l, 1), r, cuello_, PELO, .45)
for s in (1, -1):  # guedejas de la sien, por dentro de la carrillera
    for i in range(3): mechon('sien', [V((s * (.066 + .004 * i + .004 * math.sin(9 * t + i)), CR.y - .058 + .020 * i + .030 * t, ZO + .050 - .16 * t)) for t in [k / 12 for k in range(13)]], .0095, cabeza, PELO, .45)

# --- lanza de asta oscura con la punta facetada
ARR, ABA = .90, 1.17; q = agarre('r'); mano = lambda p: {'hand_r': 1}; tallo(q, 'asta', [(0, -ABA + .02), (.0145, -ABA + .02), (.0145, ARR - .33), (0, ARR - .33)], 'fresno', 'r')
tallo(q, 'cubo', [(.0150, ARR - .345), (.0215, ARR - .342), (.0215, ARR - .328), (.0165, ARR - .325), (.0165, ARR - .302), (.0215, ARR - .299), (.0215, ARR - .285), (.0150, ARR - .280)], O_, 'r', 16)
tallo(q, 'regaton', [(0, -ABA), (.012, -ABA), (.0165, -ABA + .006), (.0165, -ABA + .028), (.0195, -ABA + .030), (.0195, -ABA + .040), (.0150, -ABA + .042)], O_, 'r', 16)
HO = [(-.285, .0150, .0150), (-.255, .0155, .0130), (-.225, .021, .0125), (-.200, .031, .0125), (-.187, .041, .0140), (-.10, .0235, .0095), (0, .0006, .0006)]
def punta(u, v): z, w, e = HO[round(v * 6)]; k = round(u * 8) % 8; a = math.pi * k / 4; c_, s_ = (1, .13, 0, -.13, -1, -.13, 0, .13)[k], (0, .92, 1, .92, 0, -.92, -1, -.92)[k]; return q @ V((w * c_, e * s_, ARR + z))
o = rejilla('punta', punta, 8, 6, O_, True); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; pesar(o, mano)

# --- escudo redondo: aro de oro, campo de cuero oscuro y el búho de Atenea en su corona de laurel
E = eje_escudo(); R = .290; w = lambda p: {'lowerarm_l': 1}; PF = [(0, .046), (.35, .043), (.62, .033), (.84, .019), (.855, .026), (.90, .027), (.96, .018), (1, .006), (.995, -.002), (.84, .006), (.6, .020), (0, .032)]
o = torno('escudo', [(R * a, b) for a, b in PF], 56, 'campo', E); inv = E.inverted(); teñir(o, O_, lambda p: (inv @ p).to_2d().length > R * .845); pesar(o, w); CE = superficie('escudo')
fondo = lambda x, y: interpola([(a * R, b) for a, b in PF[:5]], math.hypot(x, y))[0]
e2 = lambda X, Y: ((X - 249) / 212 * R, (235 - Y) / 212 * R)  # de píxel de la vista a metros del escudo, con x a la derecha e y arriba
lugar_e = lambda x, y, h=0: E @ V((y, -x, fondo(x, y) + h)); atras = E.to_3x3() @ V((0, 0, 1)); eje_e = lambda p: p - atras
def relieve(contorno, alto, base_=.001, mat=O_, n=5):
    """Figura abombada con el contorno dado en píxeles de la vista."""
    P = [e2(*p) for p in contorno]; cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); N = len(P)
    pesar(rejilla('figura', lambda u, v: (lambda p, t: lugar_e(mezcla(cx, p[0], t), mezcla(cy, p[1], t), base_ + alto * (1 - t ** 3) ** .6))(P[round(u * N) % N], max(.001, v)), N, n, mat, True), w)
def pluma_e(p0, p1, an, base_, alto=.004):
    a, b = V(e2(*p0)), V(e2(*p1)); d = (b - a); lat = V((-d.y, d.x)).normalized() * an / 212 * R
    def f(u, v): k = 2 * u - 1; p = a + d * v + lat * k * (.55 + .45 * paso(0, .3, v)) * (1 if v < .72 else math.sqrt(max(0, 1 - ((v - .72) / .29) ** 2))); return lugar_e(p.x, p.y, base_ + alto * (1 - .7 * abs(k)) + .0015 * v)
    pesar(rejilla('pluma', f, 4, 6, O_), w)
relieve([(262, 129), (284, 130), (298, 146), (296, 164), (296, 182), (302, 206), (300, 232), (290, 258), (272, 284), (254, 294), (238, 300), (222, 294), (212, 280), (206, 256), (208, 230), (216, 206), (228, 190), (236, 172), (234, 152), (246, 136)], .011)
for i in range(5): pluma_e((222 + 5 * i, 262 - 2 * i), (184 + 9 * i, 318 - 3 * i), 7, .006)  # cola y primarias
for i in range(5): pluma_e((224 + 7 * i, 228 + 1 * i), (192 + 11 * i, 288 - 2 * i), 7, .009)
for i in range(5): pluma_e((228 + 8 * i, 200 + 1 * i), (206 + 12 * i, 250 - 3 * i), 7.5, .011)
relieve([(286, 148), (283, 158), (274, 162), (265, 158), (262, 148), (265, 139), (274, 135), (283, 139)], .004, .010); relieve([(279, 148), (274, 153), (269, 148), (274, 143)], .004, .014, 'campo', 3)  # el ojo
relieve([(296, 146), (308, 156), (308, 166), (298, 161), (290, 158)], .006, .008)  # pico
pesar(tubo('ceja', [lugar_e(*e2(x, y), .014) for x, y in ((228, 158), (236, 142), (250, 133), (268, 130), (286, 136), (296, 145))], .005, O_, False, 6, [.0015, .004, .005, .005, .004, .002]), w)
for x in (244, 264):
    pesar(tubo('pata', [lugar_e(*e2(*p), .005) for p in ((x, 290), (x + 1, 306), (x - 1, 320))], .0045, O_, False, 5), w)
    for dx, dy in ((-16, 5), (3, 8), (20, 3)): pesar(tubo('garra', [lugar_e(*e2(*p), .004) for p in ((x - 1, 318), (x - 1 + dx * .6, 318 + dy * .4), (x - 1 + dx, 320 + dy))], .004, O_, False, 5, [.004, .0036, .001]), w)
for s in (1, -1): rama([lugar_e(s * e2(x, 0)[0], e2(0, y)[1]) for x, y in ((284, 396), (240, 386), (196, 366), (155, 330), (130, 285), (122, 235), (130, 185), (150, 140))], 7, .054, .0115, CE, w, eje_e, 34, .0034, t0=.16)
# por dentro: abrazadera de cuero con remaches y asa
pesar(rejilla('abrazadera', lambda u, v: E @ V((-.062 * math.cos(math.pi * u), mezcla(-.055, .035, v), .018 - .135 * math.sin(math.pi * u) ** .7)), 16, 2, 'correaje'), w); grosor(piezas[-1], .004)
for s in (1, -1):
    for y in (-.045, -.010, .025): esfera('remache', E @ V((s * .064, y, .016)), .007, O_, w)
qa = agarre('l'); asa = [qa @ V((0, 0, z)) for z in (-.075, 0, .075)]; pesar(tubo('asa', asa, .0125, 'correaje', False, 8), lambda p: {'hand_l': 1})
for p in (asa[0], asa[2]): c = inv @ p; pesar(tubo('asa_p', [p, E @ V((c.x, c.y, .012))], .007, 'correaje', False, 6), lambda p: {'hand_l': 1})

quitar(cuerpo, lambda p: ZR - .14 < p.z < zv(470) and por_brazo(p) < -.05 or p.z > ZO + .100)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
