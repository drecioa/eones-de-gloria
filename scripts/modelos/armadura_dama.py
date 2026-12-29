# Viste a la Dama de Elche según sus vistas: túnica de lino plisado con grecas rojas, cinturón y collares de oro, manto verde bordado con cabras y palmetas, velo, mitra pintada, rodetes de oro y el cuenco de las ofrendas.
from ropero import *
from PIL import Image, ImageDraw, ImageFilter
PX = ZO / 1340  # metros por píxel de las vistas: la altura de los ojos manda
alt = lambda y: ZO - (y - 161) * PX  # altura de una fila de la vista de frente
perfil_ = lambda t: lambda y: interpola(t, y)

# --- dibujos en blanco y negro que hornear.py tiñe sobre cada tela o metal
def lienzo_(n, w, h): im = Image.new('L', (w * 2, h * 2)); return im, ImageDraw.Draw(im), lambda *p: [(x * 2, y * 2) for x, y in p], lambda: im.resize((w, h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{n}.png')
im, d, e, fin_d = lienzo_('cenefa', 256, 256)  # greca entre dos filetes; se repite a lo largo
for y0, y1 in ((22, 40), (216, 234)): d.rectangle(e((0, y0), (256, y1)), fill=255)
for x0, y0, x1, y1 in ((0, 62, 104, 88), (78, 62, 104, 140), (30, 114, 104, 140), (30, 114, 56, 194), (30, 168, 150, 194), (124, 114, 150, 194), (124, 62, 226, 88), (200, 62, 226, 194), (200, 168, 256, 194), (124, 114, 176, 140)): d.rectangle(e((x0, y0), (x1, y1)), fill=255)
fin_d()
def cabra(d, e, x, y, k, m=1):
    """Cabra montés mirando a la izquierda (m=1); (x, y) es el suelo bajo su centro y k su tamaño."""
    g_ = lambda i: math.sin(math.pi * (.30 + .70 * i / 14)); q = lambda *p: e(*[(x + m * a * k, y - b * k) for a, b in p])
    d.polygon(q((-.26, .60), (-.16, .66), (.10, .60), (.26, .62), (.34, .52), (.32, .36), (.18, .30), (-.10, .28), (-.24, .36)), fill=255)  # cuerpo
    d.polygon(q((-.28, .44), (-.40, .84), (-.26, .88), (-.10, .62)), fill=255); d.polygon(q((-.60, .78), (-.56, .86), (-.38, .95), (-.26, .88), (-.32, .78), (-.46, .77)), fill=255); d.polygon(q((-.44, .78), (-.42, .66), (-.38, .77)), fill=255)  # cuello, cabeza y barba
    c = [(-.36 + .30 * (1 - math.cos(t)) - .02, .92 + .20 * math.sin(t) + .02) for t in [i * 2.7 / 14 for i in range(15)]]
    d.polygon(q(*c, *[(a - .02 - .035 * g_(i), b - .085 * g_(i)) for i, (a, b) in reversed(list(enumerate(c)))]), fill=255)  # el gran cuerno
    for xs, ys in (((-.20, -.24, -.20, -.26), (.40, .22, .10, 0)), ((-.10, -.08, -.12, -.10), (.38, .20, .10, 0)), ((.20, .16, .24, .20), (.42, .24, .12, 0)), ((.30, .30, .36, .33), (.44, .24, .12, 0))): d.line(q(*zip(xs, ys)), fill=255, width=round(.075 * k * 2), joint='curve')
    d.polygon(q((.32, .58), (.43, .62), (.40, .50), (.33, .50)), fill=255)
def palmeta(d, e, x, y, k):
    """Palmeta de siete hojas; (x, y) es el pie del tallo."""
    for a in (-78, -52, -26, 0, 26, 52, 78):
        L = k * (.62 - .16 * abs(a) / 78); r = math.radians(a); l = []
        for i in range(9): t = i / 8; l.append((x + math.sin(r * (.35 + .65 * t)) * L * t, y - .34 * k - math.cos(r * (.35 + .75 * t)) * L * t))
        for (p, q_), (u, v) in zip(l, l[1:]): d.line(e((p, q_), (u, v)), fill=255, width=round(.09 * k * 2))
        w = .062 * k; d.ellipse(e((l[-1][0] - w, l[-1][1] - w), (l[-1][0] + w, l[-1][1] + w)), fill=255)
    d.polygon(e((x - .06 * k, y - .40 * k), (x + .06 * k, y - .40 * k), (x, y)), fill=255)
im, d, e, fin_d = lienzo_('manto', 384, 2304)  # tira bordada junto al canto del manto: .16 m de ancho y .96 de alto
for i in range(3):
    y = 330 + 770 * i; cabra(d, e, 180, y, 270); d.arc(e((40, y + 4), (330, y + 44)), 180, 360, fill=255, width=22); palmeta(d, e, 185, y + 360, 290)
fin_d()
im, d, e, fin_d = lienzo_('cuenco', 1024, 256)  # friso del cuenco: dos cabras enfrentadas entre palmetas, dos veces
for i in range(2):
    x = 512 * i; palmeta(d, e, x + 128, 236, 220); palmeta(d, e, x + 384, 236, 220); cabra(d, e, x + 256, 226, 165, 1 if i else -1)
fin_d()
im, d, e, fin_d = lienzo_('mitra', 256, 512)  # franjas de la mitra, de arriba abajo; se repite alrededor
d.rectangle(e((0, 46), (256, 168)), fill=255); d.rectangle(e((0, 186), (256, 198)), fill=255); d.rectangle(e((0, 312), (256, 408)), fill=255); d.rectangle(e((0, 294), (256, 303)), fill=255)
for i in range(2):
    x = 128 * i; d.polygon(e((x + 14, 70), (x + 114, 70), (x + 64, 146)), fill=0); d.polygon(e((x + 40, 78), (x + 88, 78), (x + 64, 116)), fill=255); d.polygon(e((x + 14, 286), (x + 114, 286), (x + 64, 212)), fill=255); d.polygon(e((x + 46, 278), (x + 82, 278), (x + 64, 250)), fill=0)
    d.line(e((x, 390), (x + 64, 332), (x + 128, 390)), fill=0, width=30); d.polygon(e((x + 18, 492), (x + 110, 492), (x + 64, 424)), fill=255)
fin_d()
im, d, e, fin_d = lienzo_('roseta', 256, 256)  # dieciséis pétalos dentro de dos aros
d.ellipse(e((4, 4), (252, 252)), outline=255, width=20); d.ellipse(e((24, 24), (232, 232)), outline=255, width=8)
for i in range(16): a = 2 * math.pi * i / 16; u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); d.polygon(e(*[(128 + u[0] * r + n[0] * w, 128 + u[1] * r + n[1] * w) for r, w in ((34, 3), (70, 10), (88, 11), (97, 6), (97, -6), (88, -11), (70, -10), (34, -3))]), fill=255)
d.ellipse(e((104, 104), (152, 152)), fill=255); fin_d()
im, d, e, fin_d = lienzo_('espiral', 256, 256)  # volutas encadenadas de los brazaletes
for y0, y1 in ((0, 30), (226, 256)): d.rectangle(e((0, y0), (256, y1)), fill=255)
l = [(128 + r * math.cos(a), 128 + r * math.sin(a)) for r, a in [(10 + 72 * i / 60, -i * .235) for i in range(61)]]; d.line(e(*l), fill=255, width=36, joint='curve')
for s in (1, -1): d.line(e((128 + s * 78, 128 - s * 20), (128 + s * 104, 128 + s * 26), (128 + s * 130, 128 + s * 66)), fill=255, width=34); d.ellipse(e((128 + s * 92 - 13, 128 - s * 62 - 13), (128 + s * 92 + 13, 128 - s * 62 + 13)), fill=255)
fin_d()

# --- materiales, con los colores de las vistas
LINO, ORO, ROJO = ((.42, .30, .18), (.74, .57, .38)), ((.36, .18, .040), (.82, .50, .14)), (.20, .026, .007)
material('lino_c', 'tela', *LINO); material('oro_c', 'metal', *ORO); material('oro_h', 'metal', (.13, .065, .018), (.30, .16, .045)); material('verde_c', 'tela', (.002, .026, .024), (.007, .064, .057))
material('greca_l', 'tela', *LINO, dibujo='cenefa', tinta=ROJO); material('greca_o', 'tela', (.42, .24, .070), (.74, .48, .18), dibujo='cenefa', tinta=ROJO); material('bordado', 'tela', (.002, .026, .024), (.007, .064, .057), dibujo='manto', tinta=(.74, .44, .11), borde='CLIP')
material('mitra_p', 'tela', *LINO, dibujo='mitra', tinta=ROJO); FONDO_O = (.050, .024, .006), (.13, .064, .017); BRILLO = (.92, .60, .20)
for n in ('roseta', 'espiral'): material(n + '_o', 'metal', *FONDO_O, dibujo=n, tinta=BRILLO, realce=2.5)
material('cuenco_o', 'metal', (.15, .075, .020), (.36, .19, .052), dibujo='cuenco', tinta=(1, .70, .26), realce=2.5); material('uva', 'laca', (.10, .004, .012), (.26, .016, .030), rugosidad=.28); material('hoja_v', 'tela', (.030, .075, .012), (.095, .19, .035)); material('petalo', 'tela', (.66, .62, .52), (.92, .89, .80)); material('esmalte_v', 'laca', (.004, .10, .080), (.012, .21, .165)); material('sandalia', 'cuero', (.13, .050, .018), (.34, .15, .060))
ACABADO['detalle'] = (1.45, ['greca_l', 'greca_o', 'bordado', 'mitra_p', 'roseta_o', 'cuenco_o', 'espiral_o'])
ACABADO['piel'] = dict(valor=.94, sat=1.16, tinte=(1., .84, .70), labios=(.42, .115, .080), cubre=.6); ACABADO['cejas'] = (.05, .035, .028); ACABADO['ojos'] = (.75, .55, .42)
def pano(nombre, P, celda, peso, k=0):
    """Tela o chapa por una malla de puntos P[u][v]. celda(i, j) da el material y, si lleva dibujo, la función que dice su sitio en él: (columna, fila) -> (x, y)."""
    nu, nv = len(P) - 1, len(P[0]) - 1; o = rejilla(nombre, lambda u, v: P[round(u * nu)][round(v * nv)], nu, nv, 'lino_c'); assert len(o.data.polygons) == nu * nv
    nombres = []; ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER'); o.data.materials.clear()
    for c in o.data.polygons:
        i, j = divmod(c.index, nv); mat, f = celda(i, j)
        if mat not in nombres: nombres.append(mat); o.data.materials.append(sastre.MATS[mat])
        c.material_index = nombres.index(mat)
        for q in c.loop_indices if f else ():
            p = o.data.vertices[o.data.loops[q].vertex_index].co; a, b = min(((a, b) for a in (i, i + 1) for b in (j, j + 1)), key=lambda t: (P[t[0]][t[1]] - p).length); x, y = f(a, b); ca.data[q].color = (x, 1 - y, 0, 1)
    if k: grosor(o, k)
    pesar(o, peso); return o
def roseta(p, d_, r, peso, canto=.35, alto=.16):
    """Disco de oro con su roseta, el botón del centro y el canto."""
    q = mira(p, d_); R = lambda t: [(0, alto), (.35, alto * .92), (.70, alto * .62), (1, .10)][t]; pano('roseta', [[q @ V((R(j)[0] * r * math.cos(a), R(j)[0] * r * math.sin(a), R(j)[1] * r)) for j in range(4)] for a in [2 * math.pi * i / 28 for i in range(29)]], lambda i, j: ('roseta_o', lambda a, b: (.5 + .5 * R(b)[0] * math.cos(2 * math.pi * a / 28), .5 + .5 * R(b)[0] * math.sin(2 * math.pi * a / 28))), peso)
    pesar(torno('roseta_c', [(r * .95, .10 * r), (r * 1.02, .13 * r), (r * 1.06, .04 * r), (r * 1.04, -canto * r), (0, -canto * r)], 28, 'oro_c', q), peso); pesar(torno('roseta_b', [(.21 * r, alto * .9 * r), (.17 * r, (alto + .10) * r), (.08 * r, (alto + .16) * r), (0, (alto + .17) * r)], 14, 'oro_c', q), peso)

# --- túnica: corpiño con escote en pico y mangas hasta el codo
ZB = alt(628); prenda('tunica', 'lino_c', ZB - .03, ZN + .01, .009, .93, (.088, .055), 7); tun = bpy.data.objects['tunica']; ZV = alt(395)
bm = bmesh.new(); bm.from_mesh(tun.data); cortar(bm, lambda c: (c.z - ZV) * .46 - abs(c.x) if c.y < 0 else -.01); bm.to_mesh(tun.data); bm.free(); pesar(tun, pesos_cuerpo); st = superficie('tunica')[0]
def cinta_(nombre, l, ancho, mat, peso, sep=.005, rep=None):
    """Greca que recorre los puntos (x, z) del delantero de la túnica."""
    n = len(l) - 1; C = []
    for i in range(n + 1):
        t = (V(l[min(n, i + 1)]) - V(l[max(0, i - 1)])).normalized(); C.append([ante(st, l[i][0] - t.y * ancho * u, l[i][1] + t.x * ancho * u, sep) for u in (-.5, -.17, .17, .5)])
    for _ in range(3): C = [[(C[max(0, i - 1)][j] + C[i][j] * 2 + C[min(n, i + 1)][j]) / 4 for j in range(4)] for i in range(n + 1)]
    L = [0]; [L.append(L[-1] + (C[i + 1][1] - C[i][1]).length) for i in range(n)]; pano(nombre, C, lambda i, j: (mat, lambda a, b: (L[a] / ancho, b / 3)), peso)
for s in (1, -1): cinta_('escote', [(s * mezcla(.098, .016, i / 14), mezcla(ZH + .040, ZV - .005, i / 14)) for i in range(15)], .036, 'greca_l', pesos_cuerpo)
cinta_('delantero', [(0, mezcla(ZV + .008, ZB, i / 12)) for i in range(13)], .046, 'greca_l', pesos_cuerpo, .0065)
for l in 'lr':
    S = cana(l, 'upperarm', 'lowerarm', .70, .93, .013, nu=24, nv=4); pano('puno_' + l, [[S(i / 24, j / 3) for j in range(4)] for i in range(25)], lambda i, j: ('greca_l', lambda a, b: (a / 24 * 8, b / 3)), lambda p, l=l: {f'upperarm_{l}': 1})

# --- falda de pliegues redondos, con la greca de delante y la del bajo
ZF, NP, NV_ = alt(1428), 30, 16; NU_ = NP * 6
def cae(a):  # radio de la caída: desde lo que más sobresale de la cadera, a plomo
    l = []
    for j in range(41):
        v = j / 40; z = mezcla(ZB, ZF, v); b = V((.285 * math.sin(a), .245 * math.cos(a))).length; r = mezcla(talle(a, ZB) + .010, b, v ** .80); l.append(max(r, talle(a, max(z, ZC)) + .012 if z > ZC - .02 else 0, l[-1] if l else 0))
    return l
CAE = [cae(2 * math.pi * i / 120) for i in range(120)]
for _ in range(4): CAE = [[(CAE[i - 1][j] + CAE[i][j] * 2 + CAE[(i + 1) % 120][j]) / 4 for j in range(41)] for i in range(120)]
def falda(u, v, sep=0, liso=False):
    a = 2 * math.pi * u; x = u % 1 * 120; i = int(x); r = lambda q: tramo(CAE[q % 120], v); r = mezcla(r(i), r(i + 1), x - i); ancho = min(u % 1, 1 - u % 1) * 2 * math.pi * r; k = 0 if liso else paso(.026, .050, ancho)
    return cen(a, r + sep + mezcla(.006, .021, v ** .6) * abs(math.sin(math.pi * u * NP)) ** .65 * k, mezcla(ZB, ZF, v))
VB = 1 - .060 / (ZB - ZF); FV = [VB * j / (NV_ - 2) for j in range(NV_ - 1)] + [(1 + VB) / 2, 1]
pano('vestido', [[falda(i / NU_, v) for v in FV] for i in range(NU_ + 1)], lambda i, j: ('greca_l', lambda a, b: (a / NU_ * 32, (b - NV_ + 2) / 2)) if j >= NV_ - 2 else ('lino_c', None), tronco)
DL = [[falda((q - .5) * .056 / (2 * math.pi * tramo(CAE[0], j / 30)), j / 30, .006, True) for q in (0, .33, .67, 1)] for j in range(31)]; pano('delantal', DL, lambda i, j: ('greca_l', lambda a, b: (a / 30 * (ZB - ZF) / .056, b / 3)), tronco)

# --- cinturón de tres cordones con su roseta y cuatro colgantes
f_c = lambda a, z, s: cen(a, max(talle(a, z), talle(a, ZB)) + s, z); ZB0, ZB1 = alt(649), alt(607)
o = rejilla('cinto', lambda u, v: f_c(2 * math.pi * u, mezcla(ZB1, ZB0, v), .020), 60, 2, 'oro_h', True); pesar(o, tronco)
for z, r in ((ZB1, .0060), (mezcla(ZB1, ZB0, .30), .0045), (mezcla(ZB1, ZB0, .70), .0045), (ZB0, .0065)): pesar(tubo('cinto_r', [f_c(2 * math.pi * i / 48, z, .021) for i in range(48)], r, 'oro_c', True, 6), tronco)
for i in range(60): a = 2 * math.pi * i / 60; k = (-1) ** i * .006; pesar(tubo('cinto_z', [f_c(a, ZB - k, .021), f_c(a + 2 * math.pi / 60, ZB + k, .021)], .0028, 'oro_c', False, 4), tronco)
roseta(f_c(0, ZB, .030), (0, -1, 0), .034, tronco, .4)
sf = superficie('vestido')[0]
for x in (-.092, -.056, .056, .092): z0 = ZB0 + .004; c = ante(sf, x, z0 - .040, .010); bloque('colgante', 'oro_c', mira(c, (x * 2.2, -1, .12)), (.021, .076, .006), tronco, .002, 1); bloque('colgante_h', 'oro_h', mira(c + V((x * .008, -.004, 0)), (x * 2.2, -1, .12)), (.010, .056, .003), tronco, .001, 1)

# --- gargantilla, dos sartas de cuentas y el colgante
APOYO_ = [arbT, *superficie('tunica', 'escote', 'delantero')]
def sarta(ancho, zf, zt, r, n, peso=rigido):
    P = []
    for i in range(n * 4):
        a = 2 * math.pi * i / (n * 4); k = (1 + math.cos(a)) / 2; c = V((0, -.020, mezcla(zt, zf, k ** 1.4))); d_ = V((math.sin(a) * ancho, -math.cos(a) * mezcla(.062, .150, k), 0)); p = c + d_; P.append(p)
    for _ in range(10):
        for i, p in enumerate(P):
            for t in APOYO_:
                q, m, _i, dd = t.find_nearest(p)
                if dd < .08 and (p - q).dot(m) < r * .8: p = p + m * (r * .8 - (p - q).dot(m))
            P[i] = p
        P = [(P[i - 1] + P[i] * 3 + P[(i + 1) % len(P)]) / 5 for i in range(len(P))]
    pesar(tubo('sarta', P, r, 'oro_c', True, 8, [r * (.66, .98, 1.06, .98)[i % 4] * mezcla(.72, 1, paso(-.05, -.12, P[i].y)) for i in range(len(P))]), peso); return min(P, key=lambda p: p.y + 9 * abs(p.x))
def aro_c(u, v): a = 2 * math.pi * u; k = (1 + math.cos(a)) / 2; return V(((.069 + .010 * v) * math.sin(a), .000 - (.069 + .012 * v) * math.cos(a) - .012 * k, mezcla(ZN + .050, ZN - .006, k) - .026 * v))
cuello_g = lambda p: {'neck_01': .5, 'spine_03': .5}; o = rejilla('gargantilla', aro_c, 48, 2, 'oro_h', True); grosor(o, .004); pesar(o, cuello_g)
for v, r in ((0, .0055), (1, .0062)): pesar(tubo('gargantilla_r', [aro_c(i / 48, v) for i in range(48)], r, 'oro_c', True, 6), cuello_g)
pesar(tubo('gargantilla_z', [aro_c(i / 72, .5 + .30 * (-1) ** i) + V((math.sin(i * math.pi / 36), -math.cos(i * math.pi / 36), 0)) * .005 for i in range(73)], .0024, 'oro_c', False, 4), cuello_g)
sarta(.098, alt(342), ZN + .020, .0135, 26); p = sarta(.122, alt(368), ZN + .005, .0165, 26); roseta(V((0, p.y - .004, p.z - .046)), (0, -1, .22), .034, rigido, .3)

# --- brazaletes anchos de volutas y sandalias
for l in 'lr':
    S = cana(l, 'lowerarm', 'hand', .66, .96, .008, lambda t: .004 * abs(2 * t - 1), 24, 4); w = lambda p, l=l: {f'lowerarm_{l}': 1}
    pano('brazalete_' + l, [[S(i / 24, j / 4) for j in range(5)] for i in range(25)], lambda i, j: ('espiral_o', lambda a, b: (a / 24 * 4, b / 4)), w)
    for v in (0, 1): pesar(tubo('brazalete_r', [S(i / 24, v * .999, .001) for i in range(24)], .0062, 'oro_c', True, 6), w)
    sandalia(l, 'sandalia')

# --- manto: un cono de paño que cubre los hombros, abierto por delante; ex es el canto de delante, W el costado y B la espalda
FILAS_M = [(y, *[k * PX for k in q]) for y, *q in ((296, 78, 92, 60, 18), (335, 88, 172, 96, 44), (400, 112, 226, 138, 80), (500, 160, 262, 150, 88), (600, 204, 276, 164, 70), (800, 218, 300, 190, 26), (1000, 226, 335, 222, 20), (1200, 240, 375, 262, 22), (1420, 256, 408, 306, 24))]
MU, MV = 132, 30
def manto_(u, y):  # u: 0 en el canto derecho, .5 en la espalda y 1 en el izquierdo
    ex, W_, B_, F_ = interpola(FILAS_M, y); a0 = math.asin(min(.98, ex / W_)); D = (B_ + F_) / (1 + math.cos(a0)); a = mezcla(-a0, a0 - 2 * math.pi, u); return V((W_ * math.sin(a), B_ - D - D * math.cos(a) - .010, alt(y)))
YV = [mezcla(296, 1348, (j / (MV - 2)) ** 1.0) for j in range(MV - 1)] + [1384, 1420]
def reparte(y):  # columnas: la greca del canto y la tira bordada miden siempre lo mismo
    l = [manto_(i / 200, y) for i in range(201)]; L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(l, l[1:])]; t = L[-1]; n = MU - 2 * 9; c = [0, .021, .042] + [.042 + .16 * k / 7 * min(1, t / 1.1) for k in range(1, 8)]
    s = c + [mezcla(c[-1], t - c[-1], k / n) for k in range(1, n)] + [t - x for x in reversed(c)]; r = []
    for x in s: k = next((k for k in range(200) if L[k + 1] >= x - 1e-9), 199); r.append((k + (x - L[k]) / (L[k + 1] - L[k])) / 200)
    return r
SU = [reparte(y) for y in YV]; MU = len(SU[0]) - 1; M0 = [[manto_(SU[j][i], y) for j, y in enumerate(YV)] for i in range(MU + 1)]
def fuera_m(p, sep=.016):
    for t in APOYO_[:2]:
        q, m, _, dd = t.find_nearest(p)
        if q and p.z > ZH - .03 and dd < .10 and (p - q).dot(m) < sep: p = p + m * (sep - (p - q).dot(m))
    return p
for _ in range(8):
    M0 = [[fuera_m(p) for p in f_] for f_ in M0]; M0 = [[(M0[max(0, i - 1)][j] + M0[min(MU, i + 1)][j] + M0[i][max(0, j - 1)] + M0[i][min(MV, j + 1)] + M0[i][j] * 4) / 8 if 0 < i < MU and j < MV - 2 and YV[j] < 480 else M0[i][j] for j in range(MV + 1)] for i in range(MU + 1)]
def pliega(i, j):  # los pliegues nacen en el hombro y se abren hacia el bajo; junto al bordado cae liso
    p = M0[i][j]; n = V((p.x, p.y - .10, 0)).normalized(); v = (YV[j] - 296) / 1124; q = min(i, MU - i); k = paso(8, 20, q) * paso(.10, .75, v); t = i / MU; return p + n * (.034 * k * math.sin(2 * math.pi * 13 * t + .8 * math.sin(9 * t)) + .009 * k * math.sin(2 * math.pi * 31 * t))
MA = [[pliega(i, j) for j in range(MV + 1)] for i in range(MU + 1)]
LARGO = [[0] for _ in MA]; [l.append(l[-1] + (f_[j + 1] - f_[j]).length) for l, f_ in zip(LARGO, MA) for j in range(MV)]
HEM = [0]; [HEM.append(HEM[-1] + (MA[i + 1][MV] - MA[i][MV]).length) for i in range(MU)]
def celda_m(i, j):
    q, lado_ = min(i, MU - 1 - i), i >= MU / 2; dentro = lambda a: MU - a if lado_ else a
    if q < 2: return 'greca_o', lambda a, b: (LARGO[a][b] / .042, dentro(a) / 2)
    if j >= MV - 2: return 'greca_o', lambda a, b: (HEM[a] / .078, 1 - (b - MV + 2) / 2)
    if q < 9: return 'bordado', lambda a, b: ((dentro(a) - 2) / 7, (alt(YV[b]) - alt(392)) / -.96)
    return 'verde_c', None
# los dos delanteros cuelgan de un hueso en el hombro, que animar.py abre al alzar el brazo; la espalda, de cinco filas de huesos que mueve capa.ts
for s, l in ((1, 'l'), (-1, 'r')): cadena('manto' + l, [V((s * .15, -.02, ZH + .03)), V((s * .17, -.05, ZH - .30))], 'spine_03')
COLS = (-112, -146, 180, 146, 112); ZS = [mezcla(ZH - .04, alt(1420) + .01, i / 5) for i in range(6)]
def en_m(g, z):
    a = math.radians(g % 360); l = [M0[i][min(range(MV + 1), key=lambda j: abs(alt(YV[j]) - z))] for i in range(MU + 1)]; p = min(l, key=lambda p: abs((math.atan2(p.x, -(p.y - .05)) - a + math.pi) % (2 * math.pi) - math.pi)); return V((p.x, p.y, z))
for c, g in enumerate(COLS): cadena(f'capa{c + 1}', [en_m(g, z) for z in ZS], 'spine_03')
def w_manto(p):
    s, l = (1, 'l') if p.x > 0 else (-1, 'r'); g = math.degrees(abs(math.atan2(p.x, -(p.y - .05)))); arriba_ = paso(ZH - .09, ZH + .02, p.z); atras = paso(72, 112, g); w = {'spine_03': arriba_ * .8, 'clavicle_' + l: arriba_ * .2}
    def mas(h, x): w[h] = w.get(h, 0) + x * (1 - arriba_)
    m = .35 * paso(ZC, ZR, p.z); mas(f'manto{l}_1', (1 - atras) * (1 - m)); mas('thigh_' + l, (1 - atras) * m)
    x = (1 - paso(112, 146, g)) if g < 146 else 0; y_ = paso(146, 180, g); c = {0: x, 1: (1 - x) if g < 146 else 1 - y_, 2: y_}; k = max(0, (ZS[0] - p.z) / (ZS[0] - ZS[5]) * 5); i = min(4, int(k)); f = paso(0, 1, min(1, k - i))
    for q, x in c.items():
        q = q + 1 if s < 0 else 5 - q
        for h, t in (('spine_03' if i == 0 else f'capa{q}_{i}', 1 - f), (f'capa{q}_{i + 1}', f)): mas(h, atras * x * t)
    return w
pano('manto', MA, celda_m, w_manto)

# --- pelo negro con raya en medio, recogido bajo el velo
melena_lisa((.030, .017, .012), ZO - .115, .006, .0012, .003, (.60, .92), (.062, .004), cabeza, .02)

# --- velo: sale de la mitra, pasa por detrás de los rodetes y se abre sobre los hombros
VEL = [(y, *[k * PX for k in q]) for y, *q in ((104, 60, 80, 96), (165, 74, 84, 112), (235, 84, 102, 134), (290, 100, 146, 150), (340, 120, 186, 156), (400, 128, 218, 164), (470, 120, 240, 172))]; VU, VV = 56, 16
stm = [BVHTree.FromPolygons([p for f_ in MA for p in f_], [(i * (MV + 1) + j, (i + 1) * (MV + 1) + j, (i + 1) * (MV + 1) + j + 1, i * (MV + 1) + j + 1) for i in range(MU) for j in range(MV)])]
def velo_(i, j):
    u = [0, .02, .04, *[.04 + .92 * k / (VU - 4) for k in range(1, VU - 4)], .96, .98, 1][i]; v = (j / (VV - 2)) * .87 if j < VV - 1 else (.935, 1)[j - VV + 1]; q = abs(2 * u - 1); y = mezcla(104, mezcla(462, 384, paso(.15, .95, q)), v)
    ex, W_, B_ = interpola(VEL, y); a0 = math.radians(mezcla(94, 62, paso(150, 330, y))); D = B_ / 1.25; yc = mezcla(CR.y + .012, .012, paso(230, 380, y)); a = mezcla(-a0, a0 - 2 * math.pi, u); n = V((math.sin(a), -math.cos(a), 0)); f = .011 * paso(200, 380, y) * paso(1, .80, q) * math.sin(2 * math.pi * 6.5 * u)
    return V((W_ * math.sin(a), yc - D * math.cos(a), alt(y))) + n * f
VE = [[velo_(i, j) for j in range(VV + 1)] for i in range(VU + 1)]
def fuera_v(p):
    for t, sep in ((stm[0], .020),):
        q, m, _, dd = t.find_nearest(p)
        if q is None or p.z > ZN + .02: continue
        m = m if m.dot(q - V((0, .02, ZH - .25))) > 0 else -m
        if (p - q).dot(m) < sep and dd < .12: p = p + m * (sep - (p - q).dot(m))
    return p
for _ in range(6): VE = [[fuera_v(p) for p in f_] for f_ in VE]; VE = [[(VE[max(0, i - 1)][j] + VE[min(VU, i + 1)][j] + VE[i][j - 1] + VE[i][min(VV, j + 1)] + VE[i][j] * 6) / 10 if 3 < i < VU - 3 and 5 < j < VV - 1 else VE[i][j] for j in range(VV + 1)] for i in range(VU + 1)]
VE = [[fuera_v(p) for p in f_] for f_ in VE]
for i in range(9, VU - 8):  # caídas redondas por la espalda, desde la nuca
    for j in range(VV + 1): p = VE[i][j]; VE[i][j] = p + V((p.x * .4, 1, .25)).normalized() * .024 * paso(ZN + .03, ZH - .06, p.z) * paso(8, 14, min(i, VU - i)) * (1 - math.cos(2 * math.pi * 7 * (i - 9) / (VU - 18))) / 2
def celda_v(i, j):
    q = min(i, VU - 1 - i); cerca = lambda a: min(a, VU - a)
    if q in (17, 18) and j >= 3: return 'greca_l', lambda a, b: (b * .9, (cerca(a) - 17) / 2)  # la greca que baja por detrás a cada lado
    if j >= VV - 2 and q < 17: return 'greca_l', lambda a, b: (a * .5, (b - VV + 2) / 2)
    if q < 3 and j >= 5: return 'greca_l', lambda a, b: (b * .9, cerca(a) / 3)
    return 'lino_c', None
pano('velo', VE, celda_v, lambda p: {'head': (k := paso(ZH + .015, ZO - .07, p.z)), 'spine_03': 1 - k})

# --- mitra troncocónica echada hacia atrás, con la placa de la cabra
def mitra_(u, v, mas=0):  # v: 0 arriba y 1 abajo
    a = 2 * math.pi * u; c = math.cos(a); r = mezcla(.101, .094, v) + mas; return V((r * math.sin(a), CR.y + .004 + .012 * (1 - v) - (r + .021) * c, mezcla(ZO + .171, ZO + .064, v) - (.014 + .010 * v) * (1 - c)))
pano('mitra', [[mitra_(i / 48, j / 6) for j in range(7)] for i in range(49)], lambda i, j: ('mitra_p', lambda a, b: (a / 48 * 14, b / 6)), cabeza)
pesar(rejilla('mitra_t', lambda u, v: (lambda p, c: c + (p - c) * v)(mitra_(u, .02), V((0, CR.y + .016, ZO + .150))), 48, 3, 'lino_c', True), cabeza)
for v, r in ((0, .0060), (1, .0048)): pesar(tubo('mitra_r', [mitra_(i / 48, v) for i in range(48)], r, 'lino_c', True, 6), cabeza)
im, d, e, fin_d = lienzo_('placa', 256, 256); d.rectangle(e((0, 0), (256, 256)), outline=255, width=44); cabra(d, e, 122, 212, 172); fin_d(); material('placa_o', 'laca', (.030, .017, .006), (.060, .034, .012), dibujo='placa', tinta=(.80, .48, .13), realce=.6); ACABADO['detalle'][1].append('placa_o')
pano('placa', [[mitra_((u / 6 - .5) * .112, mezcla(.14, .80, v / 5), .006) for v in range(6)] for u in range(7)], lambda i, j: ('placa_o', lambda a, b: (a / 6, b / 5)), cabeza, .005)

# --- rodetes: tambores de oro a los lados de la cara, con su roseta y dos filas de cuentas, y los pendientes
for s in (1, -1):
    c = V((s * .096, CR.y + .012, ZO - .008)); q = mira(c, (s, -.20, .02)); R = .096
    pesar(torno('rodete', [(0, 0), (R * .90, 0), (R, .006), (R * 1.0, .014), (R * .93, .018), (R * .93, .044), (R * 1.0, .048), (R, .058), (R * .92, .062)], 40, 'oro_h', q), cabeza)
    for r, z in ((R, .010), (R, .053), (R * .72, .074)): pesar(tubo('rodete_r', [q @ V((r * math.cos(a), r * math.sin(a), z)) for a in [2 * math.pi * i / 40 for i in range(40)]], .0062, 'oro_c', True, 6), cabeza)
    pesar(torno('rodete_f', [(R * .97, .058), (R * .72, .072)], 40, 'oro_h', q), cabeza)
    for i in range(20): a = 2 * math.pi * i / 20; esfera('cuenta', q @ V((R * .965 * math.cos(a), R * .965 * math.sin(a), .031)), .0125, 'oro_c', cabeza)
    for i in range(22): a = 2 * math.pi * i / 22; esfera('cuenta', q @ V((R * .845 * math.cos(a), R * .845 * math.sin(a), .067)), .0085, 'oro_c', cabeza)
    roseta(q @ V((0, 0, .070)), q.to_3x3() @ V((0, 0, 1)), R * .70, cabeza, .05, .15)
    p = V((s * .078, CR.y - .060, ZO - .062)); pesar(torno('pendiente', [(0, .010), (.007, .0085), (.011, .003), (.0135, .006), (.0165, .003), (.0165, -.006), (0, -.007)], 18, 'oro_c', mira(p, (s * .35, -1, 0))), cabeza)
    for k in (-1, 0, 1): b = p + V((k * .0125, -.002, -.014 - .004 * (k == 0))); pesar(torno('colgajo', [(0, 0), (.0040, -.001), (.0046, -.012), (.0058, -.014), (.0046, -.017), (.0046, -.032), (.0060, -.034), (.0022, -.040), (.0052, -.050), (.0068, -.060), (.0050, -.068), (0, -.071)], 8, 'oro_c', Matrix.Translation(b)), cabeza)
kohl(.006, 1.12)

# --- cuenco de las ofrendas, en su propio hueso: animar.py lo lleva entre las manos y el juego puede soltarlo
C0 = V((0, ante(st, 0, ZB + .10, 0).y - .150, ZB + .040)); eje = Matrix.Translation(C0); en_c = lambda p: {'hand_r': 1}; sc['cuenco'] = [*C0]; R = .104
PERF = [(.40, .030), (.62, .036), (.80, .052), (.92, .074), (.99, .100), (1.0, .126)]
pesar(torno('cuenco_pie', [(0, 0), (.055, 0), (.057, .006), (.050, .011), (.038, .020), (.037, .028), (.044, .033), (.062, .036)], 28, 'oro_c', eje), en_c)
pano('cuenco', [[eje @ V((R * k * math.cos(a), R * k * math.sin(a), z)) for k, z in reversed([(interpola([(z, k) for k, z in PERF], z)[0], z) for z in (.036, .046, .058, .074, .090, .106)])] for a in [2 * math.pi * i / 40 for i in range(41)]], lambda i, j: ('cuenco_o', lambda a, b: (a / 40, (b / 5) * 1.02)), en_c)
pesar(torno('cuenco_v', [(R * .985, .106), (R, .125)], 40, 'esmalte_v', eje), en_c); pesar(torno('cuenco_d', [(R * .99, .128), (R * .93, .126), (R * .88, .100), (0, .096)], 28, 'oro_h', eje), en_c)
for r, z in ((R * .99, .106), (R * 1.01, .128)): pesar(tubo('cuenco_r', [eje @ V((r * math.cos(a), r * math.sin(a), z)) for a in [2 * math.pi * i / 36 for i in range(36)]], .0048, 'oro_c', True, 6), en_c)
for i in range(18):  # triángulos de oro sobre el esmalte
    a = 2 * math.pi * i / 18; pesar(rejilla('cuenco_t', lambda u, v: eje @ V((R * 1.008 * math.cos(a + (u - .5) * .20 * (1 - v * .96)), R * 1.008 * math.sin(a + (u - .5) * .20 * (1 - v * .96)), .108 + .016 * v)), 2, 1, 'oro_c'), en_c)
random.seed(5); u_ = []
while len(u_) < 26:  # el racimo, a un lado
    p = V((random.uniform(-.080, .030), random.uniform(-.070, .070), 0)); h = .152 - 6 * ((p.x + .035) ** 2 + p.y ** 2)
    if p.length < .080: p.z = max(.122, h - random.uniform(0, .02)); u_.append(p) if all((p - q_).length > .017 for q_ in u_) else 0
for p in u_: esfera('uva', C0 + p, .0135, 'uva', en_c)
fl = C0 + V((.024, -.050, .152)); q = mira(fl, (.10, -1, .55))
for i in range(5):
    a = 2 * math.pi * i / 5; pesar(rejilla('petalo', lambda u, v: q @ (Matrix.Rotation(a, 4, 'Z') @ V((.004 + .030 * v, (u - .5) * .030 * math.sin(math.pi * (.12 + .80 * v)) ** .7, .010 * v * v + .004 * abs(2 * u - 1)))), 4, 4, 'petalo'), en_c)
esfera('flor', q @ V((0, 0, .004)), .0075, 'oro_c', en_c)
for x, y, dx, dy, dz, L in ((.045, -.020, .35, -.25, 1, .105), (.055, -.030, .85, -.35, .75, .100), (.055, .0, .75, .20, .95, .110), (.050, -.045, 1, -.45, .30, .085), (.030, .015, .10, .30, 1, .085), (.055, .020, 1, .40, .40, .085)):
    b = C0 + V((x, y, .122)); dd = V((dx, dy, dz)).normalized(); lat = dd.cross(V((0, -1, .3))).normalized(); no = lat.cross(dd); pesar(rejilla('hoja_o', lambda u, v: b + dd * L * v + lat * (2 * u - 1) * .0125 * math.sin(math.pi * min(1, .05 + .95 * v)) ** .8 + no * (.004 * abs(2 * u - 1) - .018 * v * v), 2, 6, 'hoja_v'), en_c)

quitar(cuerpo, lambda p: .11 < p.z < ZB + .02 and por_brazo(p) < .5 or ZB - .05 < p.z < ZV - .035 and por_brazo(p) < .75 or 0 < por_brazo(p) < .75 and p.z < ZH + .03 or p.z > ZO + .095)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
