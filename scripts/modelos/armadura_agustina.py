# Viste a Agustina de Aragón según sus vistas: camisa remangada, corpiño de cordones, pañuelo bordado al cuello, faja roja, falda de vuelo, botas de cordones y sable de latón. El cañón y la mecha son de canon.py.
from ropero import *
from PIL import Image, ImageDraw
PX = ZO / 1385  # metros por píxel de las vistas: la altura de los ojos manda
alt = lambda y: ZO - (y - 120) * PX  # altura de una fila de la vista de frente
eje_x = lambda x: (x - 510) * PX

# --- dibujo en blanco y negro que hornear.py tiñe sobre el pañuelo: flores en fila y un filete junto al canto; se repite a lo largo
im = Image.new('L', (512, 512)); d = ImageDraw.Draw(im)
def hoja(x, y, g, L, w):
    r = math.radians(g); u, n = (math.sin(r), -math.cos(r)), (math.cos(r), math.sin(r)); P = [(t, w * math.sin(math.pi * min(1, t * .80 + .06)) ** .8) for t in [i / 10 for i in range(11)]]
    d.polygon([(x + u[0] * L * t + n[0] * k, y + u[1] * L * t + n[1] * k) for t, k in P] + [(x + u[0] * L * t - n[0] * k, y + u[1] * L * t - n[1] * k) for t, k in reversed(P)], fill=255)
for x in (-256, 0, 256, 512):
    x += 128; R = 118
    for i in range(7): hoja(x, 215, 360 * i / 7, R, 30)
    d.ellipse((x - 24, 191, x + 24, 239), fill=0); d.ellipse((x - 17, 198, x + 17, 232), fill=255)
    d.line([(x + 60, 320), (x + 128, 290), (x + 196, 330)], fill=255, width=13, joint='curve')
    for g, k in ((-60, 60), (20, 74), (75, 62), (160, 56)): hoja(x + 128, 296, g, k, 17)
    for g in (-35, 35): hoja(x + 128, 110, g, 62, 16)
d.rectangle((0, 424, 512, 446), fill=255); im.resize((256, 256), Image.LANCZOS).convert('RGB').save(f'{OBRA}/flores.png')

# --- materiales, con los colores de las vistas
ROJO = (.115, .0065, .0065), (.315, .024, .020)
material('panuelo', 'tela', *ROJO); material('flores_t', 'tela', *ROJO, dibujo='flores', tinta=(.66, .33, .095), realce=1.6); material('faja_t', 'tela', (.120, .006, .006), (.33, .022, .019)); material('flecos', 'tela', (.16, .010, .008), (.42, .040, .030))
material('falda_t', 'tela', (.030, .0036, .0075), (.112, .013, .024)); material('ribete_n', 'tela', (.006, .005, .006), (.022, .019, .021)); material('camisa_t', 'tela', (.42, .35, .26), (.76, .68, .55)); material('pano_n', 'tela', (.012, .0065, .0060), (.046, .026, .023))
material('cordon', 'cuero', (.13, .062, .018), (.36, .19, .062)); material('bota_t', 'cuero', (.040, .021, .013), (.145, .080, .050)); material('suela_t', 'cuero', (.018, .010, .007), (.060, .034, .022)); material('laton_s', 'metal', (.33, .185, .050), (.76, .50, .17)); material('hoja_s', 'metal', (.26, .25, .24), (.62, .60, .57)); material('puno_s', 'cuero', (.050, .013, .009), (.165, .050, .034))
ACABADO['detalle'] = (1.7, ['flores_t']); ACABADO['piel'] = dict(valor=.93, sat=1.12, tinte=(1., .86, .74), labios=(.42, .13, .10), cubre=.5); ACABADO['cejas'] = (.030, .018, .013); ACABADO['ojos'] = (.95, .66, .46)
def pano(nombre, P, celda, peso, k=0):
    """Tela por una malla de puntos P[u][v]. celda(i, j) da el material y, si lleva dibujo, la función que dice su sitio en él: (columna, fila) -> (x, y)."""
    nu, nv = len(P) - 1, len(P[0]) - 1; o = rejilla(nombre, lambda u, v: P[round(u * nu)][round(v * nv)], nu, nv, 'panuelo'); assert len(o.data.polygons) == nu * nv
    nombres = []; ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER'); o.data.materials.clear()
    for c in o.data.polygons:
        i, j = divmod(c.index, nv); mat, f = celda(i, j)
        if mat not in nombres: nombres.append(mat); o.data.materials.append(sastre.MATS[mat])
        c.material_index = nombres.index(mat)
        for q in c.loop_indices if f else ():
            p = o.data.vertices[o.data.loops[q].vertex_index].co; a, b = min(((a, b) for a in (i, i + 1) for b in (j, j + 1)), key=lambda t: (P[t[0]][t[1]] - p).length); x, y = f(a, b); ca.data[q].color = (x, 1 - y, 0, 1)
    if k: grosor(o, k)
    pesar(o, peso); return o
def largos(l): r = [0]; [r.append(r[-1] + (b - a).length) for a, b in zip(l, l[1:])]; return r

# --- corpiño oscuro de tirantes, abierto por delante sobre los cordones
ZB = alt(600); BORDE = [(0, alt(428)), (.045, alt(428)), (.070, alt(418)), (.088, alt(395)), (.098, alt(360)), (.106, alt(300)), (.13, alt(230))]; borde = lambda x: interpola(BORDE, abs(x))[0]
prenda('corpino', 'pano_n', ZB, ZH + .03, .013, -.02, (.085, .055), 8); cor = bpy.data.objects['corpino']
bm = bmesh.new(); bm.from_mesh(cor.data); cortar(bm, lambda c: c.z - borde(c.x) if c.y < .0 and c.z > ZB + .1 else -.01); bm.to_mesh(cor.data); bm.free(); pesar(cor, pesos_cuerpo); sc_ = superficie('corpino')[0]
for s in (1, -1): pesar(tubo('corpino_r', [ante(sc_, s * x, borde(x) - .004, .001) for x in [mezcla(0, .1, i / 16) for i in range(17)]], .0036, 'pano_n', False, 6), pesos_cuerpo)
for x0, x1 in ((.0, .0), (.072, .050), (-.072, -.050)): pesar(tubo('costura', [ante(sc_, mezcla(x1, x0, i / 14), mezcla(alt(545), borde(x0) - .006, i / 14), .0002) for i in range(15)], .0016, 'pano_n', False, 4), pesos_cuerpo)
OJ = [(s * mezcla(.031, .024, i / 4), mezcla(alt(440), alt(542), i / 4)) for i in range(5) for s in (-1, 1)]
for x, z in OJ: p = ante(sc_, x, z, .002); pesar(tubo('ojal', [p + V((.0050 * math.cos(a), 0, .0050 * math.sin(a))) for a in [2 * math.pi * k / 10 for k in range(10)]], .0018, 'laton_s', True, 5), pesos_cuerpo)
def cordel(a, b, alza): pesar(tubo('cordon', [ante(sc_, mezcla(a[0], b[0], t), mezcla(a[1], b[1], t), .0035 + alza * math.sin(math.pi * t)) for t in [i / 6 for i in range(7)]], .0025, 'cordon', False, 5), pesos_cuerpo)
cordel(OJ[0], OJ[1], .003)
for i in range(4): cordel(OJ[2 * i], OJ[2 * i + 3], .002); cordel(OJ[2 * i + 1], OJ[2 * i + 2], .006)

# --- camisa: la pechera fruncida con su volante y las mangas anchas, remangadas en el codo
prenda('camisa', 'camisa_t', alt(470), ZH - .02, .0045, -.02, (.085, .055), 8); cam = bpy.data.objects['camisa']; ESC = [(0, alt(384)), (.06, alt(380)), (.09, alt(362)), (.11, alt(325))]; esc = lambda x: interpola(ESC, abs(x))[0]
bm = bmesh.new(); bm.from_mesh(cam.data); cortar(bm, lambda c: c.z - esc(c.x) + .010 if c.y < .02 else -.01); bm.to_mesh(cam.data); bm.free(); pesar(cam, pesos_cuerpo)
def pecho(i, j): x = mezcla(-.106, .106, i / 90); v = j / 6; k = .0040 * paso(.0, .25, v); return ante(arbT, x, mezcla(esc(x), borde(x) - .012, v), .008 + .006 * math.sin(math.pi * min(1, v * 1.3)) + k * math.sin(2 * math.pi * 15 * i / 90 + 1.2 * math.sin(i * .21)))
pano('pechera', [[pecho(i, j) for j in range(7)] for i in range(91)], lambda i, j: ('camisa_t', None), pesos_cuerpo)
def volante(i, j): x = mezcla(-.106, .106, i / 90); b = 2 * math.pi * 13 * i / 90; return ante(arbT, x, esc(x) + (.0095, .003, -.006)[j] + .002 * math.sin(b), .009 + (.004, .007, .004)[j] + .0035 * math.cos(b))
pano('volante', [[volante(i, j) for j in range(3)] for i in range(91)], lambda i, j: ('camisa_t', None), pesos_cuerpo, .002)
MAN = [(0, .006), (.12, .020), (.30, .032), (.52, .038), (.68, .038), (.735, .018), (.765, .034), (.81, .040), (.850, .036), (.868, .024), (.885, .038), (.93, .042), (.975, .034), (1, .010)]
for l, s in (('l', 1), ('r', -1)):
    S = cana(l, 'upperarm', 'lowerarm', -.06, 1.03, .0, lambda t: 0, 32, 20); fa = 1.7 * (s > 0)
    def manga(u, v, S=S, fa=fa):
        a = 2 * math.pi * u; b = paso(.1, .3, v) * paso(.74, .66, v); c = paso(.72, .80, v) * paso(1, .95, v)
        return S(u, v, interpola(MAN, v)[0] + b * (.0055 * math.sin(16 * v + 2 * math.sin(a + fa)) + .0050 * math.sin(5 * a + 9 * v + fa) + .004 * math.sin(27 * v - 3 * math.cos(a))) + c * (.004 * math.sin(3 * a + 20 * v + fa) + .003 * math.sin(7 * a - 11 * v)))
    e = H['lowerarm_' + l]; dd = (e - H['upperarm_' + l]).normalized()
    pesar(rejilla('manga_' + l, manga, 48, 56, 'camisa_t', True), lambda p, l=l, e=e, dd=dd: (lambda t, c: {'lowerarm_' + l: t, 'clavicle_' + l: c, 'upperarm_' + l: 1 - t - c})(.40 * paso(-.06, .02, (p - e).dot(dd)), .5 * paso(.03, -.03, (p - H['upperarm_' + l]).dot(dd))))

# --- falda de vuelo, fruncida en la cintura, con dos cintas negras cerca del bajo
def largo(p):
    """Como el de sastre.py, pero la falda acompaña más a cada pierna, para que la bota no la atraviese al dar la zancada."""
    s = .84 * paso(0, 1, (ZC + .02 - p.z) / (ZC * .42)); d = .5 + .5 * math.tanh(p.x / .13); c = .72 * paso(ZR + .06, ZR - .22, p.z)
    return {'pelvis': 1 - s, 'thigh_l': s * d * (1 - c), 'thigh_r': s * (1 - d) * (1 - c), 'calf_l': s * d * c, 'calf_r': s * (1 - d) * c}
tronco = lambda p: rigido(p) if p.z > ZC + .04 else largo(p)
FILAS_F = [(y, *[k * PX for k in q]) for y, *q in ((585, 118, 100, 96), (640, 138, 112, 108), (700, 158, 124, 122), (800, 186, 141, 142), (1000, 224, 164, 168), (1200, 262, 186, 194), (1345, 284, 200, 212))]; NP = 24; NU_ = NP * 10
def falda(a, y, sep=0, liso=False):
    W_, D_, B_ = interpola(FILAS_F, y); z = alt(y); c = math.cos(a); r = 1 / math.sqrt((math.sin(a) / W_) ** 2 + (c / (D_ if c > 0 else B_)) ** 2); r = max(r, talle(a, max(z, ZC)) + .014) if y < 760 else r
    v = (y - 585) / 760; u = a / 2 / math.pi; f = abs(math.sin(math.pi * u * NP + 1.1 * math.sin(3 * a) + .8 * math.sin(5 * a + 1))) ** .8
    return cen(a, r + sep + (0 if liso else mezcla(.007, .036, v ** .8) * (f - .60) * (1 + .25 * math.sin(4 * a + 2))), z)
YF = [585, 610, 640, 680, 730, 790, 860, 930, 1000, 1070, 1140, 1210, 1236, 1258, 1282, 1312, 1345]
pano('vestido', [[falda(2 * math.pi * i / NU_, y) for y in YF] for i in range(NU_ + 1)], lambda i, j: ('ribete_n' if YF[j] in (1210, 1258) else 'falda_t', None), tronco)

# --- faja: varias vueltas arrugadas, el nudo a su derecha y los dos cabos con flecos
def faja(u, v):
    a = 2 * math.pi * u; y = mezcla(540, 648, v) + 7 * math.sin(a + 2.4); p = falda(a, max(585, y), .014, True); r = max(talle(a, alt(y)) + .018, V((p.x, p.y)).length - .012 * paso(590, 545, y))
    w = 4.6 * v + .55 * math.sin(a + 1) + .35 * math.sin(2 * a + .5); return cen(a, r + .013 * abs(math.sin(math.pi * w)) ** .7 * paso(0, .06, v) * paso(1, .94, v) + .003 * math.sin(9 * a + 14 * v), alt(y))
pesar(rejilla('faja', faja, 96, 34, 'faja_t', True), tronco)
AN = math.radians(-43); c = falda(AN, 612, .040, True); fu = V((math.sin(AN), -math.cos(AN), 0)); la = V((0, 0, 1)).cross(fu)
for g, r, k in ((.5, .017, .030), (-.45, .015, .028), (1.4, .013, .024)): pesar(tubo('nudo_f', [c + la * k * math.cos(g) * t + V((0, 0, k * math.sin(g) * t)) + fu * .012 * (1 - t * t) for t in [i / 4 - 1 for i in range(9)]], r, 'faja_t', False, 9, [r * (.55 + .45 * math.sin(math.pi * i / 8)) for i in range(9)]), tronco)
def cabo(nombre, a0, a1, w0, w1, bajo, sep, fase):
    def p(u, v): x = 2 * u - 1; y = mezcla(622, bajo(u), v); a = mezcla(a0, a1, v) + x * mezcla(w0, w1, v ** .8); return falda(a, y, sep + mezcla(.020, .012, v) + .012 * paso(0, .2, v) * math.sin(3 * math.pi * x + fase) + .008 * (1 - x * x), True)
    pano(nombre, [[p(i / 24, j / 22) for j in range(23)] for i in range(25)], lambda i, j: ('faja_t', None), tronco, .004)
    for i in range(30):
        u = (i + .5) / 30; q = p(u, .995); e = V((random.uniform(-.004, .004), -.001, -random.uniform(.016, .026))); pesar(tubo('fleco', [q, q + e * .5, q + e], .0019, 'flecos', False, 3), tronco)
cabo('cabo_l', AN, AN - .06, .13, .30, lambda u: mezcla(860, 905, u) + 80 * math.exp(-((u - .42) / .16) ** 2), .004, .6); cabo('cabo_c', AN + .10, AN + .13, .10, .20, lambda u: mezcla(900, 825, u), .020, 2.2)

# --- pañuelo de hombros: del escote al canto bordado, apoyado en el cuerpo y en las mangas, con las arrugas alrededor del cuello
APOYO_ = [arbT, *superficie('corpino', 'manga_l', 'manga_r')]; cy = H['neck_01'].y; NQ, NV_ = 40, 18; BA = 11  # filas arrugadas; las demás llevan el bordado
def toca(x, z, cara): h = [k[0].y for t in APOYO_ if (k := t.ray_cast(V((x, cara * .7, z)), V((0, -cara, 0))))[0]]; return (min(h) if cara < 0 else max(h)) if h else H['upperarm_l'].y
IN = [(0, .010, None, 312), (.12, .034, None, 292), (.28, .060, -.030, 262), (.5, .068, .010, 240), (.75, .050, .052, 232), (1, 0, .066, 230)]; OU = [(0, .016, -1, 338), (.10, .060, -1, 362), (.26, .125, -1, 384), (.40, .195, -1, 398), (.50, .236, 0, 392), (.60, .226, 1, 384), (.74, .160, 1, 404), (.88, .070, 1, 452), (1, 0, 1, 498)]
def canto(q):
    x, y = interpola([(a, b, d) for a, b, _, d in IN], q); z = alt(y); h = [(a, b, c if c is not None else toca(b, alt(d), -1) - .014 - cy) for a, b, c, d in IN]; a = V((x, interpola([(k[0], k[2]) for k in h], q)[0] + cy, z))
    x, y = interpola([(a, b, d) for a, b, _, d in OU], q); z = alt(y); yo = H['upperarm_l'].y; f, t = toca(min(x, .19), z, -1) - .018, toca(min(x, .19), z, 1) + .018; k = paso(.38, .62, q); return a, V((x, mezcla(f, t, k), z))
def altura(p): return max((h[0].z for t in APOYO_ if (h := t.ray_cast(V((p.x, p.y, 3)), V((0, 0, -1))))[0] and h[0].z < ZN + .02), default=0)
def fuera_p(p, sep):
    if p.z < (z := altura(p) + sep) < p.z + (.20 if abs(p.x) > .185 else .05): p = V((p.x, p.y, z))
    for t in APOYO_:
        q, n, _, dd = t.find_nearest(p)
        if q and dd < .09 and (p - q).dot(n) < sep: p = p + n * (sep - (p - q).dot(n))
    return p
PP = []
for i in range(2 * NQ + 1):
    s = 1 if i < NQ else -1; a, b = canto(1 - abs(1 - i / NQ)); PP.append([V((s * (k := a.lerp(b, j / NV_)).x, k.y, k.z)) for j in range(NV_ + 1)])
NI = 2 * NQ
for it in range(50):
    PP = [[PP[i][j] if i in (0, NI) or j == 0 else (PP[i - 1][j] + PP[i + 1][j] + PP[i][j - 1] + PP[i][j + 1] + PP[i][j]) / 5 if j < NV_ else (PP[i - 1][j] + PP[i + 1][j] + PP[i][j] * 30) / 32 for j in range(NV_ + 1)] for i in range(NI + 1)]; PP = [[fuera_p(p, .014 + .008 * paso(.35, .1, abs(1 - 2 * i / NI) * -1 + 1)) for p in f] for i, f in enumerate(PP)]
SP = lisa(PP, lambda p: p - V((0, cy, ZH - .10)), False); AN_ = [largos(f)[-1] for f in PP]
def panu(i, j):
    v = j / 40; w = min(1, AN_[i] / .13); t = i / NI; q = min(1, v / (BA / NV_)); f = abs(math.sin(math.pi * (3.6 * q + .30 * math.sin(6 * math.pi * t) + .22 * math.sin(13 * t)))) ** .8 * paso(1.0, .75, q) * paso(-.05, .10, q); return SP(t * 1, min(.9999, v), w * .017 * f + .0015 * math.sin(40 * t + 7 * v))
PA = [[panu(i, j) for j in range(41)] for i in range(NI + 1)]; LO = largos([f[40] for f in PA]); J0 = 23; TB = LO[-1] / round(LO[-1] / .17)
# cada punto del pañuelo sigue al brazo tanto como la manga que tiene debajo: si no, al bajarlo la manga lo atraviesa por la espalda
def sigue(p):
    s = 'l' if p.x > 0 else 'r'; x = H['upperarm_l'].x; S = H['upperarm_' + s]; dd = (H['lowerarm_' + s] - S).normalized(); dist = superficies[s].find_nearest(p)[3]
    return max(.75 * paso(x * .80, x * 1.35, abs(p.x)), (1 - .5 * paso(.03, -.03, (p - S).dot(dd))) * paso(.075, .030, dist) * (.8 + .2 * paso(-.01, .05, p.y - S.y)))
superficies = dict(zip('lr', superficie('manga_l', 'manga_r'))); KB = [[sigue(p) for p in f] for f in PA]
for _ in range(6): KB = [[(KB[max(0, i - 1)][j] + KB[min(NI, i + 1)][j] + KB[i][max(0, j - 1)] + KB[i][min(40, j + 1)] + KB[i][j]) / 5 for j in range(41)] for i in range(NI + 1)]
PB = [(p, KB[i][j]) for i, f in enumerate(PA) for j, p in enumerate(f)]; KDP = KDTree(len(PB)); [KDP.insert(p, i) for i, (p, _) in enumerate(PB)]; KDP.balance()
def peso_e(p): s = 'l' if p.x > 0 else 'r'; x = H['upperarm_l'].x; k = PB[KDP.find(p)[1]][1]; c = .35 * paso(x * .5, x, abs(p.x)) * (1 - k); return {'spine_03': 1 - k - c, 'clavicle_' + s: c, 'upperarm_' + s: k}
pano('panuelo', PA, lambda i, j: ('flores_t', lambda a, b: (LO[a] / TB, (b - J0) / (40 - J0))) if j >= J0 else ('panuelo', None), peso_e, .010)
KN = V((0, min(p.y for f in PA for p in f if abs(p.x) < .03 and abs(p.z - alt(325)) < .02) - .006, alt(322))) + V((-.006, 0, 0)); esfera('nudo', KN, .024, 'panuelo', rigido, (1.05, .75, 1.10))
for g in (-.35, 0, .35): pesar(tubo('nudo_v', [KN + V((g * .040 + .010 * math.sin(t * 2.2) * g, -.019 * math.cos(t), .030 * math.sin(t))) for t in [mezcla(-1.5, 1.5, i / 10) for i in range(11)]], .0085, 'panuelo', False, 7), rigido)
APT = [arbT, *superficie('corpino', 'pechera', 'volante')]
def punta(nombre, C, sep, giro):
    C = [(eje_x(x), alt(y), w * PX) for x, y, w in C]; n = 18; l = [interpola([(i / (len(C) - 1), *c) for i, c in enumerate(C)], k / n) for k in range(n + 1)]; P = []
    for k in range(n + 1):
        a, b = l[max(0, k - 1)], l[min(n, k + 1)]; t = V((b[0] - a[0], b[1] - a[1])).normalized(); x, z, w = l[k]; f = []
        for j in range(9):
            u = j / 4 - 1; xx, zz = x - t.y * w * u, z + t.x * w * u; y = min((h[0].y for q in APT if (h := q.ray_cast(V((max(-.115, xx), -.7, zz)), V((0, 1, 0))))[0]), default=-.12) - sep - .008 * abs(math.sin(math.pi * (u * 1.1 + giro))) * paso(0, .2, k / n) - .012 * (1 - paso(0, .25, k / n)); f.append(V((xx, y, zz)))
        P.append(f)
    for _ in range(3): P = [[(P[max(0, k - 1)][j] + P[k][j] * 2 + P[min(n, k + 1)][j]) / 4 for j in range(9)] for k in range(n + 1)]
    L = largos([f[4] for f in P]); pano(nombre, P, lambda i, j: ('flores_t', lambda a, b: (L[a] / .10, .06 + b / 8 * .86)) if i > 5 else ('panuelo', None), rigido, .004)
punta('punta_1', ((492, 332, 14), (440, 368, 30), (400, 405, 30), (383, 432, 18), (374, 458, 2)), .012, .1); punta('punta_2', ((497, 336, 14), (470, 385, 27), (443, 432, 27), (425, 466, 16), (416, 492, 2)), .022, .4)

# --- pelo castaño, rizado y recogido en un moño bajo, con mechones sueltos
PELO = (.052, .026, .017); melena_lisa(tuple(c * .8 for c in PELO), ZO - .02, .010, .0012, .003, (.95, 1.35), (.074, .003), cabeza, .02); random.seed(11)
MO = V((0, CR.y + .112, ZO - .012)); CV = V((0, CR.y + .012, ZO + .018)); RV = V((.090, .108, .088))  # centro del moño y bulto del pelo
def rizo(l, amp, vueltas, fase):
    """Onda en espiral alrededor de la línea l, que crece desde la raíz."""
    n = len(l) - 1; r = []
    for i, p in enumerate(l):
        t = (l[min(n, i + 1)] - l[max(0, i - 1)]).normalized(); n1 = t.cross(V((.3, .2, 1))).normalized(); n2 = t.cross(n1); a = 2 * math.pi * vueltas * i / n + fase; k = amp * paso(0, .25, i / n); r.append(p + n1 * k * math.cos(a) + n2 * k * .7 * math.sin(a))
    return r
for capa_, (na, k0, ra) in enumerate(((17, .000, .0115), (15, .009, .0105), (12, .016, .0095))):  # tres capas de mechones, de la frente y las sienes al moño
    for s in (1, -1):
        for i in range(na):
            q = (i + random.uniform(.0, .6)) / na; a0 = mezcla(.05, 1.62, q); z0 = interpola([(0, .050), (.45, .050), (.80, .036), (1.05, .012), (1.25, -.004), (1.62, -.030)], a0)[0]  # nacimiento del pelo
            h = arbol.ray_cast(V((s * .3 * math.sin(a0), CR.y - .3 * math.cos(a0), ZO + z0 + .006 * capa_)), V((-s * math.sin(a0), math.cos(a0), 0)))[0]; ini = h or CV + V((s * RV.x * math.sin(a0), -RV.y * math.cos(a0), z0)); ini = ini + (ini - CV).normalized() * (.002 + k0 * .5); d0 = ini - CV; d0 = V((d0.x / RV.x, d0.y / RV.y, d0.z / RV.z)).normalized(); d1 = V((s * mezcla(.0, .62, q), 1, mezcla(.45, -.55, q))).normalized(); l = [ini]
            for j in range(1, 17):
                t = (j / 16) ** 1.3; d_ = (d0.slerp(d1, t) + V((s * .04 * (1 - q), 0, .30 * math.sin(math.pi * t) * (1 - .6 * q)))).normalized(); k = k0 + .012 * math.sin(math.pi * t); l.append((CV + V((d_.x * (RV.x + k), d_.y * (RV.y + k), d_.z * (RV.z + k)))).lerp(ini, max(0, 1 - 4 * t) ** 2))
            mechon('rizo', [fuera_de(p, .004) for p in rizo(l, random.uniform(.004, .0085), random.uniform(1.6, 2.8), random.uniform(0, 6.3))], random.uniform(.85, 1.15) * ra, cabeza, PELO, .22, .80)
for i in range(46):  # el moño: bucles que se enroscan
    e = math.asin(1 - 2 * (i + .5) / 46); a = i * 2.39996; n_ = V((math.sin(a) * math.cos(e), abs(math.cos(a)) * math.cos(e) if i % 4 else math.cos(a) * math.cos(e), math.sin(e))).normalized(); c = MO + V((n_.x * .050, n_.y * .040, n_.z * .046)); t1 = n_.cross(V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))).normalized(); t2 = n_.cross(t1); R = random.uniform(.017, .027); g0 = random.uniform(0, 6.3); l = [c + (t1 * math.cos(g) + t2 * math.sin(g)) * R * mezcla(1.1, .5, k / 13) + n_ * (.013 * math.sin(math.pi * k / 13)) for k in range(14) for g in [g0 + 5.0 * k / 13]]; mechon('bucle', l, random.uniform(.0085, .0115), cabeza, PELO, .22, .85)
esfera('mono_c', MO, .044, 'pelo_x', cabeza, (1.05, .85, 1))
SUELTOS = [((s * .070, -.058, .030), (s * .083, -.052, -.030), (s * .080, -.048, -.095), .0032) for s in (1, -1)] + [((s * .080, -.010, .020), (s * .108, .010, -.050), (s * .116, .020, -.110), .0042) for s in (1, -1)] + [((s * .060, .100, -.040), (s * .085, .115, -.080), (s * .080, .110, -.125), .0045) for s in (1, -1)] + [((.02, .10, -.05), (.035, .135, -.09), (.030, .13, -.13), .0045), ((-.03, .10, -.05), (-.02, .13, -.09), (-.045, .12, -.12), .004), ((-.09, .05, .03), (-.125, .07, -.02), (-.135, .075, -.07), .0045), ((.09, .05, .04), (.125, .06, .0), (.128, .08, -.05), .0045)]
for a, b, c, r in SUELTOS: a, b, c = (V((p[0], CR.y + p[1], ZO + p[2])) for p in (a, b, c)); mechon('suelto', [fuera_de(p, .004) for p in rizo([a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in [i / 22 for i in range(23)]], .0065, 3.2, random.uniform(0, 6))], r, cabeza, PELO, .22, .7)
for s in (1, -1):  # aros de oro
    lob = max((v.co for v in base.vertices if v.co.x * s > 0 and -.050 < v.co.z - ZO < -.030 and v.co.y > CR.y - .035), key=lambda p: abs(p.x)); c = V(lob) + V((s * .003, -.002, -.020)); pesar(tubo('aro', [c + V((s * .004 * math.cos(a), .0135 * math.sin(a), .0165 * math.cos(a))) for a in [2 * math.pi * i / 24 for i in range(24)]], .0031, 'laton_s', True, 7), cabeza)

# --- botas de cordones con suela y tacón
for l, s in (('l', 1), ('r', -1)):
    escarpe(l, 'bota_t', 0); k, t = H['calf_' + l], H['foot_' + l]; f_ = lambda z: (k.z - z) / (k.z - t.z); S = cana(l, 'calf', 'foot', f_(.31), f_(.055), .012); ww = lambda p, l=l, t=t: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(t.z + .10, t.z - .01, p.z))
    pesar(rejilla('cana_' + l, lambda u, v, S=S: S(u, v, .003 * math.sin(30 * v + 1.5 * math.sin(2 * math.pi * u)) * paso(.3, .6, v) * paso(1, .9, v)), 28, 22, 'bota_t', True), ww); relieve('bota_r', S, vuelta(.015, 28), .012, 'bota_t', ww, .004, True)
    pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .06]; ya, yb = min(p.y for p in pie), max(p.y for p in pie) + .012; tal = [p.x for p in pie if p.y > yb - .07]; cx = (min(tal) + max(tal)) / 2; an = (max(tal) - min(tal)) / 2 + .010; w = lambda p, l=l: {'foot_' + l: 1}
    pesar(torno('tacon', [(0, .030), (.90, .030), (1, .026), (1.04, .001), (0, .001)], 24, 'suela_t', Matrix.Translation((cx, yb - .046, 0)) @ Matrix.Diagonal((an, .050, 1, 1))), w); sandalia(l, 'suela_t', False); o = bpy.data.objects[f'suela_{l}']; o.data.transform(Matrix.Translation((0, 0, .012)))
    bot = superficie('escarpe_' + l, 'cana_' + l)
    B_, A_ = H['ball_' + l].to_2d(), t.to_2d(); di = (A_ - B_).normalized(); la_ = V((-di.y, di.x))
    def emp(x, q):  # punto del empeine, de la puntera (q=0) a lo alto de la caña (q=1)
        if q < .5: c = B_.lerp(A_, mezcla(.18, .78, 2 * q)) + la_ * x; o_, d_ = V((*c, .3)), V((0, 0, -1))
        else: c = A_ - di * .3 + la_ * x; o_, d_ = V((*c, mezcla(.105, .26, 2 * q - 1))), V((*di, 0))
        a = min((a for b in bot if (a := b.ray_cast(o_, d_))[0]), key=lambda a: a[3]); return a[0] - d_ * .004
    for i in range(8):
        a, b = i / 8, (i + 1) / 8
        for g in (1, -1): pesar(tubo('cordon', [emp(g * mezcla(.015, -.015, j / 5), mezcla(a, b, j / 5)) + V((0, -.0015 * (g > 0), .0015 * (g > 0))) for j in range(6)], .0024, 'cordon', False, 4), ww)
    b = emp(0, .93)
    for g in (1, -1): pesar(tubo('lazo', [b + V((g * .020 * math.sin(a) * 1.0, -.006 - .006 * math.sin(a / 2), .010 * math.sin(2 * a) - .012 * math.sin(a / 2))) for a in [math.pi * j / 8 for j in range(9)]], .0022, 'cordon', False, 4), ww); pesar(tubo('lazo', [b + V((g * .004 * j, -.005, -.010 * j)) for j in range(5)], .0022, 'cordon', False, 4), ww)

# --- sable en su propio hueso: hoja curva, guarda de latón con su aro y puño forrado. x mira al filo, que es donde quedan los nudillos
q0 = agarre('r'); ez = (q0.to_3x3() @ V((0, 0, 1))).normalized(); ex = H['middle_01_r'] - H['hand_r']; ex = (ex - ez * ex.dot(ez)).normalized(); Q = Matrix.Translation(q0.translation) @ Matrix((ex, ez.cross(ex), ez)).transposed().to_4x4(); m = en('hand_r')
tallo(Q, 'puno', [(0, -.056), *[(.0125 + .0030 * math.sin(math.pi * (i % 4) / 4) + .002 * math.sin(math.pi * i / 24), -.054 + .108 * i / 24) for i in range(25)], (0, .056)], 'puno_s', 'r', 14)
tallo(Q, 'guarda', [(0, .054), (.024, .055), (.027, .059), (.024, .064), (.017, .067), (.020, .071), (.020, .078), (.015, .081), (0, .081)], 'laton_s', 'r', 20); tallo(Q, 'casquillo', [(0, -.053), (.018, -.053), (.020, -.057), (.018, -.062), (.011, -.065), (.013, -.068), (.0195, -.075), (.0215, -.084), (.0195, -.093), (.012, -.100), (.007, -.102), (.007, -.106), (0, -.107)], 'laton_s', 'r', 18)
aro_ = [interpola([(0, .018, .064), (.12, .042, .066), (.28, .064, .050), (.48, .074, .010), (.68, .068, -.028), (.86, .046, -.054), (1, .014, -.060)], i / 24) for i in range(25)]; pesar(tubo('aro_g', [Q @ V((x, 0, z)) for x, z in suave([V(p) for p in aro_], 3)], .0055, 'laton_s', False, 8), m)
pesar(tubo('gavilan', [Q @ V(p) for p in ((-.018, 0, .062), (-.032, 0, .064), (-.044, 0, .060), (-.051, 0, .051), (-.052, 0, .042))], .006, 'laton_s', False, 8, [.0065, .0060, .0058, .0062, .0070]), m)
Z0, LH = .076, .585; LOMO = lambda v: .030 * math.sin(math.pi * min(1, v * 1.15) * .5) * v * 0 + interpola([(0, 0), (.2, .008), (.4, .012), (.6, .006), (.8, -.022), (1, -.074)], v)[0]
def hoja_f(u, v):
    a = 2 * math.pi * u; w = .0225 * (1 - .10 * v) * (1 if v < .70 else max(.02, 1 - ((v - .70) / .30) ** 1.7)); c, s = math.cos(a), math.sin(a); c0 = suave_l(v) - (.0225 - w) * .75; return Q @ V((c0 + w * math.copysign(abs(c) ** 1.1, c), .0042 * (1 - .55 * v) * math.copysign(abs(s) ** 1.3, s) * (1 if c < .2 else 1 - .6 * c), Z0 + LH * v))
LS = suave([LOMO(i / 40) for i in range(41)], 12); suave_l = lambda v: tramo(LS, v)
pesar(rejilla('hoja', hoja_f, 14, 40, 'hoja_s', True), m)
# al ir a por el cañón se lo mete en la faja, a la izquierda: `envaina` es el paso de la mano a ese sitio y `vaina`, por dónde entra la hoja
BOCA = .100; c0, c1 = falda(math.radians(38), 625, .030, True), falda(math.radians(112), 850, .034, True)
ab = (c1 - c0).normalized(); fu = V((ab.y, -ab.x, 0)).normalized(); fu = fu if fu.x > 0 else -fu; hondo = max((falda(math.atan2(p.x, -(p.y - cen(0, 0, 0).y)), 625 + (850 - 625) * t, .012, True) - p).dot(fu) for t in [i / 20 for i in range(24)] for p in [c0.lerp(c1, t)]); c0 = c0 + fu * max(0, hondo)  # recta y por fuera de la falda
xv = V((0, 0, -1)); xv = (xv - ab * xv.dot(ab)).normalized(); F = Matrix.Translation(c0 - ab * BOCA) @ Matrix((xv, ab.cross(xv), ab)).transposed().to_4x4()
sc['envaina'] = [x for f in F @ Q.inverted() for x in f]; sc['vaina'] = [*(F @ V((0, 0, BOCA))), *ab]

# lo que el pañuelo tapa sobra: al bajar los brazos, las mangas y el corpiño lo atravesarían
TP = superficie('panuelo')[0]; BO = [p for f in PA for p in (f[0], f[40])] + PA[0] + PA[-1]
def tapado(p, borde=.028, cerca=.075): q, _, _, dd = TP.find_nearest(p); return dd is not None and dd < cerca and min((q - b).length for b in BO) > borde
for n in ('manga_l', 'manga_r', 'camisa'): quitar(bpy.data.objects[n], tapado)
quitar(bpy.data.objects['corpino'], lambda p: tapado(p, .016, .12))

quitar(cuerpo, lambda p: p.z < ZN and tapado(p, .022, .10) or p.z < .24 or .28 < p.z < alt(470) and por_brazo(p) < .5 or .12 < por_brazo(p) < .86 and p.z < ZH + .02)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
