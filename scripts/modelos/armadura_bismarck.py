# Viste a Bismarck según las vistas de Diego: guerrera marfil de coracero con cuello y bocamangas azules, coraza de acero con filos y laurel de oro, charreteras de cordón, calzón, botas de montar, casco negro de pincho con la cruz de hierro, bigote blanco de guías y sable. El tratado es de tratado.py.
from prusia import *
O_ = 'oro_b'; random.seed(8)
material(O_, 'metal', (.40, .235, .050), (.86, .57, .17)); material('cordon_b', 'tela', (.36, .200, .035), (.80, .53, .140)); material('acero_b', 'metal', (.170, .172, .182), (.46, .465, .485)); material('acero_h', 'metal', (.115, .115, .122), (.31, .31, .33))
material('marfil_b', 'tela', (.40, .335, .245), (.70, .615, .500)); material('azul_b', 'tela', (.0085, .0150, .060), (.024, .040, .150)); material('charol', 'cuero', (.010, .010, .011), (.050, .048, .050), rug=(.22, .42)); material('bota_p', 'cuero', (.010, .010, .011), (.052, .049, .050), rug=(.24, .42)); material('puno_b', 'cuero', (.013, .011, .011), (.055, .048, .046)); material('hoja_b', 'metal', (.27, .27, .28), (.66, .66, .67)); material('plata_b', 'metal', (.42, .42, .43), (.84, .84, .85))
ACABADO['piel'] = dict(valor=.90, sat=1.10, tinte=(1.02, .86, .76)); ACABADO['cejas'] = (6, 5.8, 5.4); ACABADO['ojos'] = (.50, .46, .42); ACABADO['costuras'] = (1.5, .004); CANA = (.70, .68, .64)
g_ = lambda u: abs(((u * 360 + 180) % 360) - 180)

# --- calzón de montar, ancho en el muslo y recogido en la rodilla
def calzo(c, n):
    y = 716 - c.z / PX; s = 1 if c.x > 0 else -1; ex_ = H['thigh_l'].lerp(H['calf_l'], max(0, min(1, (347 - y) / (347 - 519)))).x; f = paso(-.03, .07, abs(c.x) - ex_)
    return (.044 * f + .010) * paso(365, 425, y) * (1 - paso(470, 520, y)) - .010 * paso(508, 524, y) + .0055 * noise.noise(V((c.x * 8, c.y * 8, c.z * 20))) + (.005 * math.sin(c.z * 105 + 9 * c.y * s + 2 * math.sin(9 * c.x)) + .010 * noise.noise(V((c.x * 7, c.y * 7, c.z * 26 + 4)))) * paso(440, 500, y) * (1 - paso(505, 522, y))
prenda('calzones', 'marfil_b', alt(540), alt(318), .013, -9, (.085, .10), 7, calzo)
botas_altas(526)
# de puntera redonda, no de pico: cada rebanada de los últimos centímetros se ensancha hasta el contorno de una horma
for o in [o for o in piezas if o.name.startswith(('escarpe', 'sandalia', 'suela'))]:
    for sg in (1, -1):
        q_ = [v for v in o.data.vertices if v.co.x * sg > 0]
        if not q_: continue
        y0 = min(v.co.y for v in q_); y1 = y0 + .085; W = []
        for i in range(18):
            c = [v.co.x for v in q_ if abs(v.co.y - y0 - i * .005) < .006] or [W[-1][0], W[-1][0]]; W.append(((min(c) + max(c)) / 2, max(.004, (max(c) - min(c)) / 2)))
        for v in q_:  # la boca del tubo, a ras de suelo
            if o.name.startswith('escarpe') and v.co.y < y0 + .002: v.co.z = .003
        for v in q_:
            if v.co.y >= y1: continue
            c, w = interpola([(i * .005, *W[i]) for i in range(18)], v.co.y - y0); t = 1 - min(1, (v.co.y - y0 + .002) / .052); D = max(w, W[-1][1] * 1.04 * math.sqrt(max(0, 1 - t * t))); v.co.x = c + (v.co.x - c) * mezcla(D / w, 1, paso(y1 - .03, y1, v.co.y))

# --- guerrera: torso y mangas
def arruga(c, n):
    b = por_brazo(c); y = 716 - c.z / PX
    if b < .15: return .003 * noise.noise(V((c.x * 12, c.y * 12, c.z * 20)))
    return .007 * paso(.10, .6, b) + .007 * noise.noise(V((c.x * 14, c.y * 9, c.z * 26))) * (1 + 1.4 * math.exp(-((b - 1) / .28) ** 2)) + .003 * math.sin(c.z * 120 + 30 * c.y) * math.exp(-((b - 1) / .3) ** 2)
prenda('guerrera', 'marfil_b', alt(345), ZN + .01, .015, 1.88, (.092, .085), 8, arruga); GU = superficie('guerrera')[0]

# --- coraza: una campana de secciones (fila, semiancho, delante, detrás), más ancha que el cuerpo; las sisas y el escote se recortan
SEC = [(134, 24, 8, 16), (142, 34, 16, 24), (150, 44, 24, 30), (157, 53, 32, 36), (165, 64, 41, 42), (175, 73, 48, 46), (190, 78, 55, 50), (212, 80, 64, 53), (238, 79, 71, 53), (264, 77, 73, 50), (288, 76, 70, 46), (306, 76, 67, 45), (334, 78, 68, 47)]
def bruto(a, y, sep=0):
    w, f, b = interpola(SEC, y); c, s = math.cos(a), math.sin(a); d = f if c > 0 else b; e = 2.35; r = (abs(s / w) ** e + abs(c / d) ** e) ** (-1 / e) * PX
    if c > 0: r += .006 * math.exp(-(a if a < math.pi else a - 2 * math.pi) ** 2 / .006) * paso(165, 200, y) * (1 - paso(285, 306, y))  # la arista del centro
    return r + sep
YS = [134 + 200 * i / 60 for i in range(61)]; NA = 144; RC = [[bruto(2 * math.pi * i / NA, y) for y in YS] for i in range(NA)]
for i in range(NA):  # nunca por dentro del cuerpo ni de la guerrera
    a = 2 * math.pi * i / NA; d = V((math.sin(a), -math.cos(a), 0))
    for j, y in enumerate(YS):
        t, m_ = (GU, .011) if y < 188 else (arbT, .024)
        if (y < 188 or abs(math.sin(a)) < .93) and (k := t.ray_cast(d * .6 + V((0, 0, alt(y))), -d))[0]: RC[i][j] = max(RC[i][j], min(.6 - k[3] + m_, .232 / max(.01, abs(math.sin(a)))))
for _ in range(4): RC = [[(RC[i - 1][j] + RC[(i + 1) % NA][j] + RC[i][max(0, j - 1)] + RC[i][min(60, j + 1)] + 2 * RC[i][j]) / 6 for j in range(61)] for i in range(NA)]
CZ_ = lisa([[cen(2 * math.pi * i / NA, RC[i][j], alt(YS[j])) for j in range(61)] for i in range(NA)], lambda p: V((p.x, p.y, .1)))
vy = lambda y: (y - 134) / 200
SI = (V((0, .004, alt(207))), 37 * PX, 47 * PX); ATR = .72  # la sisa, vista de perfil: centro y semiejes
def sisa(p, m=0): return 1 - math.hypot((p.y - SI[0].y) / ((SI[1] + m) * (ATR if p.y > SI[0].y else 1)), (p.z - SI[0].z) / (SI[2] + m)) if abs(p.x) > .10 else -1
hombro_ = lambda p: abs(p.x) - .176 if p.z > alt(196) else -1  # y por encima de ella, el tirante acaba antes del hombro
ESC = lambda p: 1 - math.hypot(p.x / (38 * PX), (p.z - alt(134)) / (33 * PX if p.y < 0 else 17 * PX))
o = rejilla('coraza', lambda u, v: CZ_(u, v), NA, 60, 'acero_b', True); bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, sisa); cortar(bm, hombro_); cortar(bm, ESC); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); LZ = bordes(bm); bm.to_mesh(o.data); bm.free(); saca(o); CO = superficie('coraza'); grosor(o, -.006); pesar(o, rigido)
SIS = [l for l in LZ if min(abs(p.x) for p in l) > .06]; CUE_ = [l for l in LZ if min(abs(p.x) for p in l) <= .06 and sum(p.z for p in l) / len(l) > alt(250)]; print('lazos', len(LZ), len(SIS), len(CUE_))
for l in SIS: pesar(tubo('sisa_r', suave(l, 4, True), .0062, O_, True, 8), rigido)
for l in CUE_: pesar(tubo('escote_r', suave(l, 4, True), .0056, O_, True, 8), rigido)
def en_sisa(s, t, m, sep=0):
    """Punto de la coraza en el contorno de la sisa agrandado m metros. t: ángulo, 0 abajo y creciendo hacia delante."""
    y_, z_ = SI[0].y - (SI[1] + m) * math.sin(t) * (ATR if t < 0 else 1), SI[0].z - (SI[2] + m) * math.cos(t); v = vy(716 - z_ / PX); a, b = 0, .5
    for _ in range(22):
        c = (a + b) / 2
        if CZ_(c, v).y < y_: a = c
        else: b = c
    return CZ_(a if s > 0 else 1 - a, v, sep)
MB = .046; T0, T1 = math.radians(-128), math.radians(134)
for s in (1, -1):
    F = [[en_sisa(s, mezcla(T0, T1, i / 60), mezcla(.004, MB, j / 5), .0035) for j in range(6)] for i in range(61)]; o = rejilla('banda_s', lambda u, v: F[round(u * 60)][round(v * 5)], 60, 5, 'acero_h'); saca(o); grosor(o, .003); pesar(o, rigido)
    pesar(tubo('banda_sr', suave([en_sisa(s, mezcla(T0, T1, i / 60), MB, .004) for i in range(61)], 2), .0050, O_, False, 8), rigido)
    for t in (-105, -75, -44, 8, 44, 76, 106): p = en_sisa(s, math.radians(t), .025, .005); boton(p, en_sisa(s, math.radians(t), .025, .03) - p, O_, fijo(p, rigido), .95)
    P = [CZ_(s * .262 % 1, vy(y), .003) for y in range(268, 306, 4)]; pesar(tubo('costado', P, .0042, O_, False, 6), rigido)
    for y in (272, 292):
        for u in (.215, .312): p = CZ_(s * u % 1, vy(y), .001); boton(p, CZ_(s * u % 1, vy(y), .03) - p, O_, fijo(p, rigido), .85)
    c, n = CO[0].ray_cast(V((s * .146, -.7, alt(166))), V((0, 1, 0)))[:2]; n = n if n.y < 0 else -n; c = c + n * .006; q = mira(c, n); wp = fijo(c, rigido)  # la roseta con laurel que cierra la hombrera
    pesar(torno('roseta', [(0, .010), (.014, .0095), (.0175, .0070), (.0235, .0075), (.0265, .0110), (.0300, .0110), (.0325, .0070), (.0330, -.006)], 28, O_, q), wp)
    for i in range(8): a = 2 * math.pi * i / 8; pesar(tubo('roseta_h', [q @ V((r * math.cos(a + k), r * math.sin(a + k), .0092)) for r, k in ((.007, 0), (.0135, .22), (.0195, .30))], .003, O_, False, 4, [.0014, .0034, .0010]), wp)
# cinturón de la coraza: acero oscuro entre dos cordones de oro, con sus botones
ci = lambda u, v, m=0: CZ_(u, vy(mezcla(304, 331, v)), .009 + .003 * math.sin(math.pi * v) + m)
o = rejilla('cinto', ci, 96, 6, 'acero_h', True); grosor(o, .006); pesar(o, rigido)
for v, r in ((0, .0068), (1, .0076)): pesar(tubo('cinto_r', [ci(i / 96, v, .002) for i in range(96)], r, O_, True, 8), rigido)
for i in range(14): p = ci(i / 14, .5, .003); boton(p, ci(i / 14, .5, .03) - p, O_, fijo(p, rigido), 1.05)
# las dos ramas de laurel cruzadas en el pecho
ejp = lambda p: V((0, 0, p.z))
for s in (1, -1): P = [CZ_(math.atan2(s * x * PX, .16) / (2 * math.pi) % 1, vy(y), .002) for x, y in ((-5, 219), (0, 215), (8, 209), (16, 202), (23, 195), (29, 187))]; rama(P, 5, .0350, .0140, CO, rigido, ejp, 42, .0032, .18, .0065, O_)

# --- faldones: cuatro paños que se montan en pliegue, con su galón
FA = [(322, 77, 66, 46), (345, 84, 72, 53), (375, 92, 77, 60), (404, 98, 80, 65)]
def falda(u, y, m=0):
    a = 2 * math.pi * u; w, f, b = interpola(FA, y); c, s = math.cos(a), math.sin(a); d = f if c > 0 else b; e = 2.3; r = (abs(s / w) ** e + abs(c / d) ** e) ** (-1 / e) * PX
    r = max(r, talle(a, max(alt(y), ZC)) + .030 + (.018 * paso(330, 404, y))); return cen(a, r + m + .004 * paso(330, 400, y) * noise.noise(V((c * 3, s * 3, y * .02))), alt(y))
def pano_f(nombre, u0, u1, m, bajo=404):
    f = lambda u, v, k=0: falda(mezcla(u0, u1, u) , mezcla(322, bajo, v), m + k); n = max(6, round(abs(u1 - u0) * 110)); o = rejilla(nombre, lambda u, v: f(u, v), n, 12, 'marfil_b'); saca(o); grosor(o, .006); pesar(o, tronco); return f, n
pano_f('fondo_f', -.10, .10, -.010, 401); pano_f('fondo_t', .43, .57, -.010, 401)
for s in (1, -1):
    f, n = pano_f('faldon', s * .052, s * .468, .003); L = [f(.004, i / 14, .0075) for i in range(3, 14)] + [f(.004 + .992 * i / n, .945, .0075) for i in range(n + 1)] + [f(.996, 1 - i / 14, .0075) for i in range(1, 12)]
    pesar(tubo('galon', L, .0036, O_, False, 5), tronco); linea('faldon_c', [f(i / n, 1, .003) for i in range(n + 1)], 'marfil_b', .0036, tronco)
    linea('costura', [f(.40, i / 12, .0062) for i in range(12)], 'marfil_b', .0018, tronco)

# --- cuello alto azul, cerrado con dos galones, y la tirilla
CUE = [min(.092, k[3]) if (k := arbol.ray_cast(V((0, H['neck_01'].y + .004, ZN + .022)), V((math.sin(a), -math.cos(a), 0))))[0] else .07 for a in [2 * math.pi * i / 72 for i in range(72)]]; CUE = suave(CUE, 6, True); wc = lambda p: {'spine_03': .75, 'neck_01': .25}
def cuello_0(u, v, m=0): a = 2 * math.pi * u; c = math.cos(a); return cen(a, tramo(CUE + CUE[:1], u % 1) + .014 + .010 * (1 - v) ** 2 + m, mezcla(alt(150), alt(123), v) - .036 * max(0, c) ** 1.5 * (1 - .55 * v), H['neck_01'].y + .004)
def aparta(p): c = V((0, H['neck_01'].y + .004, p.z)); d = (p - c).normalized(); k = GU.ray_cast(c + d * .4, -d); r = (p - c).length; return c + d * (max(r, .4 - k[3] + .008) if k[0] and k[3] < .39 and .4 - k[3] < r + .05 else r)
CF = [[aparta(cuello_0(i / 72, j / 8)) for j in range(9)] for i in range(72)]
for _ in range(2): CF = [[(CF[i - 1][j] + CF[(i + 1) % 72][j] + CF[i][j] * 2) / 4 for j in range(9)] for i in range(72)]
cuello_f = lisa(CF, lambda p: V((p.x, p.y - H['neck_01'].y, 0)))
o = rejilla('cuello', cuello_f, 72, 8, 'azul_b', True); grosor(o, .006); pesar(o, wc); relie = lambda P, r=.0040: pesar(tubo('cuello_r', P, r, O_, False, 6), wc)
pesar(tubo('cuello_r', [cuello_f(i / 72, .985, .004) for i in range(72)], .0044, O_, True, 6), wc)
for s in (1, -1): relie([cuello_f(s * .014, i / 10, .007) for i in range(1, 11)], .0038)

# --- bocamangas azules con su vivo y dos botones, y el puño de la camisa
for l in 'lr':
    S = cana(l, 'lowerarm', 'hand', .56, .95, .030, lambda t: .006 - .004 * t); wv = en('lowerarm_' + l); chapa('bocamanga', S, 'azul_b', wv, 40, 12, g=.007); sg = 1 if l == 'l' else -1
    for v, r in ((.02, .0046), (.98, .0030)): pesar(tubo('bocamanga_r', [S(i / 40, v, .001) for i in range(40)], r, O_, True, 6), wv)
    for g in (.10, .27):
        p = S((sg * g) % 1, .50, .001); boton(p, S((sg * g) % 1, .50, .02) - p, O_, fijo(p, wv), 1.35)
    S2 = cana(l, 'lowerarm', 'hand', .88, 1.04, .011, lambda t: -.007 * t); chapa('puno_c', S2, 'lienzo_p', wv, 32, 4, g=.004)
    o = rejilla('forro_b', lambda u, v: S2(u, .30).lerp(S(u, .96), v), 40, 3, 'azul_b', True); pesar(o, wv)  # cierra el hueco entre las dos mangas
    if sum(f.normal.dot(H['hand_' + l] - H['lowerarm_' + l]) for f in o.data.polygons) < 0: o.data.flip_normals()

# --- charreteras: tabla galonada, media luna de latón y flecos de cordón torcido
for l, s in (('l', 1), ('r', -1)):
    hx = H['upperarm_' + l].x; wh = lambda p, l=l: {'spine_03': .38, 'clavicle_' + l: .40, 'upperarm_' + l: .22}; X0, XC = 60 * PX, 92 * PX; APO = [GU, *CO]
    zc = max(caer(s * (XC - .02), -.004, .014, APO), alt(161)); C = V((s * XC, -.006, zc)); up = V((s * .34, 0, 1)).normalized(); fu = V((s, 0, -.34)).normalized(); la = V((0, 1, 0))  # eje hacia arriba, hacia fuera y a lo largo
    pt = lambda a, r, h, C=C, up=up, fu=fu, la=la: C + fu * (r * .90 * math.cos(a)) + la * (r * 1.12 * math.sin(a)) + up * h
    N = 44; PM = [(.0, .012), (.35, .0125), (.68, .0105), (.70, .0140), (.74, .0150), (.78, .0125), (.84, .0165), (.95, .0125), (1.03, .003), (1.02, -.008), (.90, -.013), (0, -.013)]
    for k, (a_, b_, mt) in enumerate(((0, 5, 'cordon_b'), (5, 11, O_))): pesar(rejilla('charretera', lambda u, v: pt(2 * math.pi * u, .066 * PM[a_ + round(v * (b_ - a_))][0], PM[a_ + round(v * (b_ - a_))][1]), N, b_ - a_, mt, True), wh)
    pesar(tubo('charretera_c', [pt(2 * math.pi * i / 60, .0475, .0135 + .0012 * (i % 2)) for i in range(60)], .0032, 'cordon_b', True, 5), wh)
    tb = lambda u, v, m=0: (lambda x, y: V((s * x, y, max(caer(s * x, y, .008, APO), zc - .02 + .30 * (XC - x)) + m)))(mezcla(X0, XC - .035, u), -.006 + (2 * v - 1) * .020)
    TB = lisa([[tb(i / 8, j / 4) for j in range(5)] for i in range(9)], lambda p: V((0, 0, 1)), False); chapa('tabla', TB, 'cordon_b', wh, 8, 4, .004, cierra=False, g=.008)
    for v in (.06, .94): pesar(tubo('tabla_c', [TB(i / 14, v, .0055) for i in range(15)], .0034, O_, False, 5), wh)
    pesar(tubo('tabla_c', [TB(.03, i / 6, .0055) for i in range(7)], .0034, O_, False, 5), wh); p = TB(.20, .5, .004); boton(p, TB(.2, .5, .03) - p, O_, fijo(p, wh), 1.2)
    for i in range(30):  # los flecos, por todo el borde menos por el lado del cuello
        a = math.radians(mezcla(-128, 128, i / 29)); b = pt(a, .066, -.008); out = (pt(a, .09, 0) - pt(a, .066, 0)).normalized(); L = .070 * (1 - .22 * abs(a / 2.3) ** 2); P = [b + out * (.004 + .016 * t ** 1.3) - V((0, 0, L * t)) for t in [j / 8 for j in range(9)]]
        pesar(tubo('fleco', P, .0066, 'cordon_b', False, 6, [.0058, *[.0066 + .0007 * (j % 2) for j in range(1, 8)], .0050]), wh)

# --- casco: cuero negro charolado, con visera, cubrenucas, filo y carrillera de oro
ZB = interp((0, .046), (30, .045), (55, .044), (75, .048), (92, .038), (112, -.004), (135, -.042), (160, -.062), (180, -.066)); SAL = interp((0, .058), (30, .050), (55, .028), (75, .012), (95, .009), (115, .016), (140, .032), (180, .042)); ZK = interp((0, .078), (90, .066), (180, .040)); HS = .024; TOP = ZO + .166
def cas(u, v, m=0):
    a = 2 * math.pi * u; g = g_(u); zk = ZO + ZK(g) + .010
    if v < .62: t = v / .62 * math.pi / 2; k, z = math.sin(t) ** .92, zk + (TOP - zk) * math.cos(t) ** .92; e = 0
    else: t = (v - .62) / .38; k = 1; e = SAL(g) * t ** 1.5; z = mezcla(zk, ZO + ZB(g), t)
    return V(((k * (CX + HS) + e + m) * math.sin(a), CR.y + .002 - (k * (CY + HS) + e + m) * math.cos(a), z))
o = rejilla('casco', cas, 96, 34, 'charol', True); grosor(o, .005); pesar(o, cabeza); KA = superficie('casco'); ejc = lambda p: V((0, CR.y, min(p.z, ZO + .06)))
pesar(tubo('casco_r', [cas(i / 120, 1, .001) for i in range(120)], .0050, O_, True, 8), cabeza)
bc = lambda u, v, m=0: (lambda a, z: V(((CX + HS + .005 + m) * math.sin(a), CR.y + .002 - (CY + HS + .005 + m) * math.cos(a), z)))(2 * math.pi * u, ZO + ZK(g_(u)) + (.5 - v) * .026)
o = rejilla('carrillera', bc, 96, 4, O_, True); grosor(o, .004); pesar(o, cabeza)
for v in (0, 1): pesar(tubo('carrillera_r', [bc(i / 96, v, .003) for i in range(96)], .0030, O_, True, 6), cabeza)
for i in range(56):  # las hojas en espiga
    u = (i + .5) / 56; d = -.0085 if 0 < u < .5 else .0085
    for w in (-1, 1): pesar(tubo('espiga', [bc(u + d * .9, .5 + w * .40, .005), bc(u, .5 + w * .22, .0078), bc(u - d, .5 + w * .02, .005)], .004, O_, False, 4, [.0016, .0040, .0016]), cabeza)
for u, k in ((0, .78), (.25, 1.15), (.75, 1.15)): p = bc(u, .5, .003); pesar(torno('roseton', [(r * k, h * k) for r, h in ((0, .0150), (.0065, .0135), (.0085, .0085), (.0110, .0085), (.0130, .0115), (.0160, .0090), (.0178, .0095), (.0200, .0050), (.0200, -.004))], 26, O_, mira(p, bc(u, .5, .03) - p)), cabeza)
Cq = Matrix.Translation((0, CR.y + .002, TOP - .010)); PI_ = [(.047, -.012), (.046, .002), (.040, .006), (.033, .008), (.031, .012), (.032, .018), (.027, .021), (.023, .023), (.021, .029), (.021, .038), (.025, .041), (.0330, .046), (.0335, .050), (.027, .058), (.0205, .066), (.0150, .090), (.0090, .122), (.0035, .150), (0, .158)]; pesar(torno('pincho', PI_, 32, O_, Cq), cabeza)
# la cruz de hierro: patada, negra con filo de plata, entre dos laureles
def sobre(x, z, m=0): k = KA[0].ray_cast(V((x, -.7, z)), V((0, 1, 0))); return k[0] + k[1] * (m if k[1].y < 0 else -m) if k[0] else V((x, CR.y - CY, z))
zx = ZO + .124; R_ = .0270
def patada_(R): L = []; [L.extend([(math.cos(g) * x - math.sin(g) * y, math.sin(g) * x + math.cos(g) * y) for x, y in ((R, -.62 * R), (R, .62 * R), (.52 * R, .24 * R), (.22 * R, .22 * R))]) for g in [math.pi / 2 * k for k in range(4)]]; return L
c0 = sobre(0, zx, .001); n0 = (sobre(0, zx, .03) - c0).normalized(); la_ = V((1, 0, 0)); ar = n0.cross(la_); ar = ar if ar.z > 0 else -ar; EC = Matrix.Translation(c0 - n0 * .003) @ Matrix((la_, ar, la_.cross(ar))).transposed().to_4x4(); EC = EC if (EC.to_3x3() @ V((0, 0, 1))).dot(n0) > 0 else EC @ Matrix.Diagonal((-1, 1, -1, 1))
extruye('cruz_p', patada_(R_), EC, .0085, 'plata_b', cabeza, .0012); extruye('cruz_n', patada_(R_ * .82), EC, .0098, 'charol', cabeza, .0008)
for s in (1, -1): P = [sobre(s * x, ZO + z, .002) for x, z in ((.012, .0935), (.026, .097), (.038, .107), (.045, .121), (.046, .135))]; rama(P, 6, .0200, .0074, KA, cabeza, ejc, 34, .0024, .10, .0055, O_)

# --- canas: cejas pobladas, bigote de guías y el pelo de las sienes y la nuca
toca_ = lambda x, z: (lambda k: k if k else V((x, CR.y - CY, z)))(arbol.ray_cast(V((x, -.6, z)), V((0, 1, 0)))[0]); E_ = [v.co for v in bpy.data.objects['Eyebrows'].data.vertices]; zc = sum(p.z for p in E_) / len(E_); xc = max(abs(p.x) for p in E_)
for s in (1, -1):
    for i in range(13):
        l = []; f = i / 12; x0 = mezcla(.009, .040, f); e = random.uniform(-.003, .003)
        for k in range(6): t = k / 5; x = x0 + .021 * t; z = zc - .007 + .019 * min(1, (x / xc) * 1.2) + e + .004 * t; q = toca_(s * x, z); l.append(V((s * x, q.y - .003 - .0060 * math.sin(math.pi * min(1, t + .22)), z)))
        mechon('ceja', l, .0046, cabeza, CANA, .3)
LB = [base.vertices[i].co for p in base.polygons if 'lips' in base.materials[p.material_index].name for i in p.vertices]; zs = max(p.z for p in LB); zi = min(p.z for p in LB); print('labios', zs - ZO, zi - ZO)
for s in (1, -1):
    for i in range(26):  # nace bajo la nariz, tapa el labio, cae por la comisura y la guía se vuelve hacia fuera
        e = 2 * (i / 25) - 1; f = random.uniform(-1, 1); l = []
        for k in range(15):
            t = k / 14; x = .002 + interpola([(0, 0), (.25, .020), (.5, .042), (.75, .062), (.9, .076), (1, .084)], t)[0]; z = zs + interpola([(0, .013), (.25, .006), (.5, -.012), (.72, -.032), (.88, -.038), (1, -.030)], t)[0] + .0135 * e * math.cos(t * 1.35) ** .8; q = toca_(s * min(x, .050), max(z, zi - .02))
            l.append(V((s * x, q.y - .006 - .0115 * (1 - e * e) * (1 - t * .55) - .003 * f * (1 - t) + max(0, x - .050) * .30 - .008 * paso(.35, .8, t), z)))
        mechon('bigote', l, .0058, cabeza, tuple(c * random.uniform(.86, 1.05) for c in CANA), .22, .50)
m = tinte_pelo(tuple(c * .8 for c in CANA)); concha('casquete', m, lambda g: ZO + interpola([(0, .078), (62, .066), (72, .020), (84, .012), (100, -.010), (118, -.046), (150, -.070), (180, -.074)], abs(g))[0], .006, .01)
for i in range(170):
    s = 1 if i % 2 else -1; g = mezcla(66, 180, random.random() ** .85); z0 = random.uniform(-.005, .035) if g > 108 else .038; z1 = interpola([(66, -.022), (78, -.008), (88, .010), (102, .004), (112, -.050), (140, -.092), (180, -.100)], g)[0] + random.uniform(-.008, .006); l = []; fa = random.uniform(0, 6.28); de = random.uniform(2, 9)
    for k in range(8):
        t = k / 7; a = math.radians(g + de * t + 2.5 * math.sin(5 * t + fa)) * s; z = ZO + mezcla(z0, z1, t); r = .009 + .007 * math.sin(math.pi * min(1, t * .9 + .1)) + .003 * math.sin(6 * t + fa); q = 1 - .30 * paso(-.045, -.11, z - ZO); l.append(V(((CX * q + r) * math.sin(a), CR.y - (CY * q + r) * math.cos(a), z)))
    mechon('pelo', l, .0078, cabeza, tuple(c * random.uniform(.78, 1.04) for c in CANA), .15, .6, 5)

# --- sable en su propio hueso: x mira al filo, que es donde quedan los nudillos
q0 = agarre('r'); ez = (q0.to_3x3() @ V((0, 0, 1))).normalized(); ex = H['middle_01_r'] - H['hand_r']; ex = (ex - ez * ex.dot(ez)).normalized(); Q = Matrix.Translation(q0.translation) @ Matrix((ex, ez.cross(ex), ez)).transposed().to_4x4(); ma_ = en('hand_r')
tallo(Q, 'puno', [(0, -.062), *[(.0128 + .0036 * abs(math.sin(math.pi * i / 4)) ** .6 + .002 * math.sin(math.pi * i / 36), -.060 + .122 * i / 36) for i in range(37)], (0, .062)], 'puno_b', 'r', 14)
tallo(Q, 'pomo', [(0, -.058), (.0165, -.058), (.0215, -.063), (.0225, -.070), (.0190, -.075), (.0215, -.080), (.0175, -.088), (.0100, -.091), (.0110, -.095), (.0085, -.102), (0, -.105)], O_, 'r', 22)
def plato(u, v): a = 2 * math.pi * u; k, h = ((0, .060), (.80, .060), (1, .064), (1.02, .070), (.96, .076), (0, .076))[round(v * 5)]; return Q @ V((.012 + .050 * k * math.cos(a), .026 * k * math.sin(a), h))
pesar(rejilla('plato', plato, 36, 5, O_, True), ma_)
G_ = suave([V(interpola([(0, .046, .066), (.14, .064, .054), (.34, .074, .024), (.55, .070, -.014), (.76, .052, -.048), (.90, .030, -.066), (1, .012, -.072)], i / 30)) for i in range(31)], 3); AN_ = lambda t: mezcla(.0225, .0070, paso(.25, .95, t))
def guar(u, v, m=0): i = min(29, int(v * 30)); f = v * 30 - i; p = G_[i].lerp(G_[i + 1], f); d = (G_[i + 1] - G_[i]).normalized(); n = V((-d.y, d.x)) if -d.y > 0 else V((d.y, -d.x)); w = 2 * u - 1; e = m - .004 * w * w; return Q @ V((p.x + n.x * e, w * AN_(v), p.y + n.y * e))
o = rejilla('guarda', guar, 8, 30, O_); grosor(o, .005); pesar(o, ma_)
for u in (0, 1): pesar(tubo('guarda_r', [guar(u, i / 30, .0015) for i in range(31)], .0036, O_, False, 6), ma_)
pesar(tubo('guarda_t', [guar(.5, mezcla(.04, .66, i / 12), .004) for i in range(13)], .0022, O_, False, 5), ma_)
for i in range(6):
    v = .08 + .10 * i
    for w in (-1, 1): pesar(tubo('guarda_h', [guar(.5, v, .004), guar(.5 + w * .20, v + .035, .0065), guar(.5 + w * .30, v + .085, .004)], .003, O_, False, 4, [.0016, .0046, .0010]), ma_)
Z0, LH = .074, .885; LS = suave([interpola([(0, 0), (.2, .006), (.4, .007), (.6, -.008), (.8, -.048), (1, -.125)], i / 40)[0] for i in range(41)], 12)
def hoja_f(u, v, m=0):
    a = 2 * math.pi * u; w = .0235 * (1 - .12 * v) * (1 if v < .74 else max(.02, 1 - ((v - .74) / .26) ** 1.8)); c, s = math.cos(a), math.sin(a); c0 = tramo(LS, v) - (.0235 - w) * .5; ca = .55 if abs(c) < .45 and v < .72 else 1; return Q @ V((c0 + w * math.copysign(abs(c) ** 1.1, c), (.0046 * (1 - .5 * v) * ca + m) * math.copysign(abs(s) ** 1.2, s) * (1 if c < .2 else 1 - .6 * c), Z0 + LH * v))
pesar(rejilla('hoja', hoja_f, 18, 44, 'hoja_b', True), ma_)
for y in (1, -1):  # el laurel grabado junto a la guarda
    f = lambda x, v: Q @ V((tramo(LS, v) + x, y * .0036, Z0 + LH * v)); pesar(tubo('grabado', [f(0, mezcla(.03, .27, i / 8)) for i in range(9)], .0014, 'plata_b', False, 4), ma_)
    for i in range(7):
        for w in (-1, 1): v = .045 + .032 * i; pesar(tubo('grabado', [f(0, v), f(w * .0052, v + .014), f(w * .0062, v + .030)], .002, 'plata_b', False, 4, [.0008, .0026, .0006]), ma_)
b = V((.062, 0, .070)); BO = lambda *P: [Q @ (b + V(p)) for p in P]  # la borla, que cae de la guarda hacia la hoja
pesar(tubo('borla_c', BO((-.004, 0, -.008), (.006, .003, .006), (.004, -.002, .022), (.005, 0, .038)), .0040, 'cordon_b', False, 7, [.0045, .0060, .0040, .0045]), ma_); Bq = Q @ Matrix.Translation(b + V((.005, 0, .036)))
pesar(torno('borla', [(0, -.002), (.0070, 0), (.0080, .005), (.0060, .008), (.0110, .014), (.0125, .020), (.0095, .027), (.0105, .031), (.0100, .036)], 16, 'cordon_b', Bq), ma_)
for i in range(11): a = 2 * math.pi * i / 11; d = V((math.cos(a), math.sin(a), 0)); pesar(tubo('borla_f', [Bq @ (d * r + V((0, 0, h))) for r, h in ((.0070, .032), (.0105, .052), (.0135, .078))], .0042, 'cordon_b', False, 5), ma_)

quitar(bpy.data.objects['guerrera'], lambda p: por_brazo(p) < .1 and abs(p.x) < .150 and p.z < alt(158)); quitar(bpy.data.objects['calzones'], lambda p: p.z > alt(352))
sin_piel(1.92); quitar(cuerpo, lambda p: p.z > ZO + .058)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
