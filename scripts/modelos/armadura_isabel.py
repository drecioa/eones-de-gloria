# Viste a Isabel la Católica según sus vistas: vestido de terciopelo carmesí con bordados de acanto, manto con esclavina, velo, corona de lises con rubíes, collar de perlas y cetro.
from ropero import *
from PIL import Image, ImageDraw
PX = ZO / 1331  # metros por píxel de las vistas: la altura de los ojos manda
alt = lambda y: ZO - (y - 159) * PX  # altura de una fila de la vista de frente

# --- dibujos en blanco y negro que hornear.py tiñe sobre cada tela o metal
def lienzo_(n, w, h): im = Image.new('L', (w * 2, h * 2)); return im, ImageDraw.Draw(im), lambda *p: [(x * 2, y * 2) for x, y in p], lambda: im.resize((w, h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{n}.png')
def lobulo(d, e, x, y, g, L, w):
    """Hoja en forma de gota: nace en (x, y) hacia g grados (0 = arriba) y acaba redonda."""
    r = math.radians(g); u, n = (math.sin(r), -math.cos(r)), (math.cos(r), math.sin(r)); P = [(t, w * math.sin(math.pi * min(1, t * .62 + .06)) if t < .86 else w * .95 * math.sqrt(max(0, 1 - ((t - .86) / .14) ** 2))) for t in [i / 14 for i in range(15)]]
    d.polygon(e(*[(x + u[0] * L * t + n[0] * k, y + u[1] * L * t + n[1] * k) for t, k in P], *[(x + u[0] * L * t - n[0] * k, y + u[1] * L * t - n[1] * k) for t, k in reversed(P)]), fill=255)
def acanto(d, e, x, y, s, k, g0=4):
    """Hoja de acanto que sale del tallo en (x, y) hacia el lado s, sube y se vence hacia fuera; k es su largo."""
    px, py, g, l = x, y, g0, []
    for i in range(10): l.append((px, py, g)); r = math.radians(g); px += s * math.sin(r) * k / 9; py -= math.cos(r) * k / 9; g += 6.5
    d.line(e(*[q[:2] for q in l]), fill=255, width=round(.12 * k * 2), joint='curve')
    for i, giro, L, w in ((2, 62, .42, .115), (4, 58, .44, .125), (6, 54, .38, .115), (3, -34, .36, .10), (6, -44, .40, .115), (8, 40, .30, .10), (8, -8, .34, .11)): lobulo(d, e, l[i][0], l[i][1], s * (l[i][2] + giro), L * k, w * k * .86)
im, d, e, fin_d = lienzo_('acanto', 256, 512)  # tallo con dos pares de hojas; se repite hacia arriba
for y in (-512, 0, 512):
    d.line(e((128, y - 10), (128, y + 522)), fill=255, width=22)
    for y0, k in ((506, 186), (250, 168)):
        for s in (1, -1): acanto(d, e, 128, y + y0, s, k)
        lobulo(d, e, 128, y + y0 - 70, 0, 150, 19)
fin_d()
im, d, e, fin_d = lienzo_('rama', 256, 512)  # tallo ondulado con una hoja a cada lado, para los cantos del manto; se repite
o_ = lambda y: 128 + 34 * math.sin(2 * math.pi * y / 512); d.line(e(*[(o_(y), y) for y in range(-10, 524, 8)]), fill=255, width=26, joint='curve')
for y in (-512, 0, 512):
    for y0, s in ((470, 1), (342, -1), (214, 1), (86, -1)): acanto(d, e, o_(y0), y + y0, s, 124, 16); lobulo(d, e, o_(y0), y + y0 - 10, -s * 42, 72, 19)
fin_d()
im, d, e, fin_d = lienzo_('galon', 128, 128)  # pasamanería: rombos hundidos entre dos cordones
d.rectangle(e((0, 0), (128, 128)), fill=255)
for y in (17, 111): d.line(e((0, y), (128, y)), fill=60, width=9)
for x in (-64, 0, 64, 128): d.line(e((x, 26), (x + 64, 102)), fill=80, width=11); d.line(e((x + 64, 26), (x, 102)), fill=80, width=11)
fin_d()
im, d, e, fin_d = lienzo_('cenefa', 256, 256)  # bajo de la falda: flor y roleos entre dos galones; se repite a lo largo
for y0, y1 in ((0, 30), (40, 48), (208, 216), (226, 256)): d.rectangle(e((0, y0), (256, y1)), fill=255)
for x in (0, 256):
    for i in range(8): lobulo(d, e, x, 128, 45 * i, 62 if i % 2 else 52, 13)
for s in (1, -1):
    c = 128 + s * 34; d.arc(e((c - 36, 88), (c + 36, 168)), 0, 360, fill=255, width=22); lobulo(d, e, c + s * 34, 118, s * 20, 48, 13); lobulo(d, e, c + s * 34, 138, s * 160, 48, 13); lobulo(d, e, c, 128, s * 90, 26, 12)
for g in (0, 180): lobulo(d, e, 128, 128, g, 66, 14)
fin_d()
im, d, e, fin_d = lienzo_('vena', 128, 256)  # ramita del borde del velo, entre dos filetes; se repite
for x in (8, 120): d.line(e((x, 0), (x, 256)), fill=255, width=12)
v_ = lambda y: 64 + 13 * math.sin(2 * math.pi * y / 256); d.line(e(*[(v_(y), y) for y in range(-8, 266, 6)]), fill=255, width=15, joint='curve')
for y in (-256, 0, 256):
    for i in range(4): s = (-1) ** i; y0 = 236 - 64 * i; lobulo(d, e, v_(y0), y + y0, s * 42, 46, 11); lobulo(d, e, v_(y0 - 30), y + y0 - 30, -s * 52, 32, 9)
fin_d()
im, d, e, fin_d = lienzo_('aro', 256, 128)  # labor de la corona: arcos cruzados con hojas
for x in (-128, 0, 128, 256): d.arc(e((x - 10, 30), (x + 138, 210)), 180, 360, fill=255, width=20); d.arc(e((x - 74, -84), (x + 74, 98)), 0, 180, fill=255, width=20)
for x in (0, 64, 128, 192, 256): [lobulo(d, e, x, 100 if x % 128 else 74, g, 42, 9) for g in (-38, 0, 38)]
fin_d()

# --- materiales, con los colores de las vistas
VINO, ORO, HILO = ((.070, .0012, .0055), (.185, .0035, .0130)), ((.38, .185, .040), (.86, .50, .125)), (.78, .42, .075)
material('terciopelo', 'tela', *VINO); material('forro', 'tela', (.030, .0010, .0035), (.075, .0025, .0080)); material('velo_t', 'tela', (.50, .44, .39), (.76, .70, .64)); material('lienzo', 'tela', (.62, .57, .51), (.86, .82, .76)); material('oro_c', 'metal', *ORO)
for n in ('acanto', 'rama', 'cenefa'): material(n + '_t', 'tela', *VINO, dibujo=n, tinta=HILO, realce=2.2)
material('vena_t', 'tela', (.56, .50, .44), (.80, .74, .67), dibujo='vena', tinta=(.74, .37, .060), realce=1.6); material('galon_o', 'laca', (.30, .13, .018), (.34, .15, .022), dibujo='galon', tinta=(.80, .44, .085), realce=2., rugosidad=.50); material('aro_o', 'metal', (.20, .085, .016), (.44, .21, .045), dibujo='aro', tinta=(.95, .58, .17), realce=2.5)
material('rubi', 'laca', (.16, .001, .006), (.42, .004, .016), rugosidad=.12); material('perla', 'laca', (.62, .52, .44), (.86, .77, .69), rugosidad=.22); material('zapato', 'cuero', (.05, .006, .010), (.13, .014, .022))
ACABADO['detalle'] = (1.7, ['acanto_t', 'rama_t', 'cenefa_t', 'galon_o', 'vena_t', 'aro_o'])
ACABADO['piel'] = dict(valor=.98, sat=1.12, tinte=(1., .87, .75), labios=(.50, .16, .12), cubre=.5); ACABADO['cejas'] = (.16, .09, .055); ACABADO['ojos'] = (.75, .55, .42)
def pano(nombre, P, celda, peso, k=0):
    """Tela o chapa por una malla de puntos P[u][v]. celda(i, j) da el material y, si lleva dibujo, la función que dice su sitio en él: (columna, fila) -> (x, y)."""
    nu, nv = len(P) - 1, len(P[0]) - 1; o = rejilla(nombre, lambda u, v: P[round(u * nu)][round(v * nv)], nu, nv, 'terciopelo'); assert len(o.data.polygons) == nu * nv
    nombres = []; ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER'); o.data.materials.clear()
    for c in o.data.polygons:
        i, j = divmod(c.index, nv); mat, f = celda(i, j)
        if mat not in nombres: nombres.append(mat); o.data.materials.append(sastre.MATS[mat])
        c.material_index = nombres.index(mat)
        for q in c.loop_indices if f else ():
            p = o.data.vertices[o.data.loops[q].vertex_index].co; a, b = min(((a, b) for a in (i, i + 1) for b in (j, j + 1)), key=lambda t: (P[t[0]][t[1]] - p).length); x, y = f(a, b); ca.data[q].color = (x, 1 - y, 0, 1)
    if k: grosor(o, k)
    pesar(o, peso); return o
arbol_de = lambda P: BVHTree.FromPolygons([p for f in P for p in f], [(i * len(P[0]) + j, (i + 1) * len(P[0]) + j, (i + 1) * len(P[0]) + j + 1, i * len(P[0]) + j + 1) for i in range(len(P) - 1) for j in range(len(P[0]) - 1)])
def largos(l): r = [0]; [r.append(r[-1] + (b - a).length) for a, b in zip(l, l[1:])]; return r
def rubi(p, d_, r, peso, alto=1.25):
    """Rubí ovalado en su engaste de oro."""
    q = mira(p, d_) @ Matrix.Diagonal((1, alto, 1, 1)); pesar(torno('engaste', [(r * 1.0, .10 * r), (r * 1.12, .42 * r), (r * 1.34, .34 * r), (r * 1.40, -.3 * r)], 18, 'oro_c', q), peso); pesar(torno('rubi', [(0, .72 * r), (.45 * r, .64 * r), (.82 * r, .40 * r), (1.02 * r, .06 * r)], 14, 'rubi', q), peso)

# --- corpiño de escote cuadrado con mangas ceñidas, y la camisa que asoma por las esquinas
ZB, ZE, XE = alt(592), alt(383), 100 * PX  # talle, bajo del escote y su medio ancho
prenda('corpino', 'terciopelo', ZB - .03, ZN + .01, .011, 1.80, (.085, .055), 8); cor = bpy.data.objects['corpino']
def escota(o, f): bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, f); bm.to_mesh(o.data); bm.free(); pesar(o, pesos_cuerpo)
escota(cor, lambda c: min(c.z - (ZE if c.y < .02 else ZE + .055), XE - abs(c.x)) if c.z > ZE - .05 else -.01); sc_ = superficie('corpino')[0]
prenda('camisa', 'lienzo', ZE - .05, ZN + .01, .005, .10, (.085, .055), 8); escota(bpy.data.objects['camisa'], lambda c: c.z - ZE - .004 - 60 * max(0, abs(c.x) - .078) ** 2 if c.y < .02 else -.01)
def cinta_(nombre, l, ancho, celda, peso, sep=.005, sobre=None, nv=3, vueltas=3):
    """Cinta sobre el delantero que recorre los puntos (x, z). ancho puede variar a lo largo; celda recibe el largo recorrido entre el ancho."""
    n = len(l) - 1; C = []; w = ancho if callable(ancho) else lambda t: ancho
    for i in range(n + 1):
        t = (V(l[min(n, i + 1)]) - V(l[max(0, i - 1)])).normalized(); C.append([ante(sobre or sc_, l[i][0] - t.y * w(i / n) * u, l[i][1] + t.x * w(i / n) * u, sep) for u in [j / nv - .5 for j in range(nv + 1)]])
    for _ in range(vueltas): C = [[(C[max(0, i - 1)][j] + C[i][j] * 2 + C[min(n, i + 1)][j]) / 4 for j in range(nv + 1)] for i in range(n + 1)]
    L = largos([c[nv // 2] for c in C]); mat, k = celda; pano(nombre, C, lambda i, j: (mat, lambda a, b: (L[a] / k, b / nv) if mat == 'galon_o' else (b / nv, 1 - L[a] / k)), peso, .003 if mat == 'galon_o' else 0)
GAL = lambda ancho: ('galon_o', ancho)
ZPB = alt(600); med = lambda z: mezcla(38, 73, paso(ZPB, ZE, z)) * PX  # centro de cada galón del peto, que se estrecha hacia el talle
cinta_('peto', [(0, mezcla(ZPB, ZE - .012, i / 20)) for i in range(21)], lambda t: 2 * med(mezcla(ZPB, ZE, t)) - .012, ('acanto_t', .28), pesos_cuerpo, .0085, nv=8)
for s in (1, -1): cinta_('peto_g', [(s * med(z), z) for z in [mezcla(ZE - .012, ZPB, i / 14) for i in range(15)]], .026, GAL(.026), pesos_cuerpo, .0105)
cinta_('escote', [(mezcla(-XE - .012, XE + .012, i / 24), ZE) for i in range(25)], .028, GAL(.028), pesos_cuerpo, .0110, vueltas=1)
rubi(ante(sc_, 0, ZE, .015), (0, -1, .15), .0135, pesos_cuerpo)

# --- puños: galón de oro y el volante de la camisa
for l in 'lr':
    w = lambda p, l=l: {f'lowerarm_{l}': 1}; S = cana(l, 'lowerarm', 'hand', .72, .84, .014, nu=24, nv=3); pano('puno_' + l, [[S(i / 24, j / 3) for j in range(4)] for i in range(25)], lambda i, j: ('galon_o', lambda a, b: (a / 24 * 9, b / 3)), w)
    S = cana(l, 'lowerarm', 'hand', .82, 1.0, .010, nu=24, nv=4)
    def volante(u, v, S=S, l=l): p = S(u, min(.999, v)); n = (S(u, min(.999, v), .01) - p).normalized(); return p + n * (.014 * math.sin(math.pi * min(1, v * 1.25)) + .010 * v + .0075 * paso(.1, .6, v) * math.sin(2 * math.pi * 11 * u + 2 * v))
    pesar(rejilla('volante_' + l, volante, 88, 8, 'lienzo', True), lambda p, l=l: {f'lowerarm_{l}': 1 - (k := .7 * paso(.9, 1.0, (p - H['lowerarm_' + l]).dot((H['hand_' + l] - H['lowerarm_' + l]).normalized()) / (H['hand_' + l] - H['lowerarm_' + l]).length)), f'hand_{l}': k} if l == 'l' else {f'lowerarm_{l}': 1})

# --- falda de verdugado: campana de pliegues hondos, con el paño bordado de delante y la cenefa del bajo
FILAS_F = [(y, *[k * PX * 1.02 for k in q]) for y, *q in ((585, 96, 74, 74), (620, 124, 100, 96), (660, 146, 124, 116), (720, 174, 152, 138), (800, 202, 180, 162), (1000, 262, 236, 212), (1200, 314, 282, 262), (1400, 360, 316, 306), (1492, 374, 328, 320))]  # medio ancho, delante y detrás
NP, NV_ = 22, 20; NU_ = NP * 10
def falda(u, v, sep=0, liso=False):
    a = 2 * math.pi * u; y = mezcla(585, 1492, v); W_, D_, B_ = interpola(FILAS_F, y); z = alt(y); c = math.cos(a); r = 1 / math.sqrt((math.sin(a) / W_) ** 2 + (c / (D_ if c > 0 else B_)) ** 2); r = max(r, talle(a, z) + .012) if z > ZC else r; ancho = min(u % 1, 1 - u % 1) * 2 * math.pi * r
    k = 0 if liso else paso(.095, .125, ancho); f = abs(math.sin(math.pi * u * NP + .35 * math.sin(6 * math.pi * u))) ** .8
    return cen(a, r + sep + k * mezcla(.004, .034, v ** .8) * (f - .55), z)
def largo_f(p):  # el verdugado es rígido: cuelga de la cadera y las piernas apenas lo empujan
    w = largo(p); return {'pelvis': .35 + .65 * w['pelvis'], **{h: w[h] * .65 for h in ('thigh_l', 'thigh_r', 'calf_l', 'calf_r')}}
peso_f = lambda p: rigido(p) if p.z > ZC + .10 else largo_f(p)
VB = 1 - 58 / 907; FV = [VB * j / (NV_ - 3) for j in range(NV_ - 2)] + [VB + (1 - VB) * k for k in (1 / 3, 2 / 3, 1)]
pano('vestido', [[falda(i / NU_, v) for v in FV] for i in range(NU_ + 1)], lambda i, j: ('cenefa_t', lambda a, b: (a / NU_ * 34, (b - NV_ + 3) / 3)) if j >= NV_ - 3 else ('terciopelo', None), peso_f)
def frente(x, v, sep): r = falda(0, v, 0, True).y; W_, D_, _ = interpola(FILAS_F, mezcla(585, 1492, v)); return V((x, r * math.sqrt(max(.1, 1 - (x / max(W_, -r)) ** 2)) - .012 - sep, alt(mezcla(585, 1492, v))))
semi = lambda v: mezcla(38, 84, v) * PX * 1.02; NF = 34; FVF = [j / NF for j in range(NF + 1)]; L_f = largos([frente(0, v, 0) for v in FVF]); F_f = [0]; [F_f.append(F_f[-1] + (b - a) / (4 * semi(v))) for a, b, v in zip(L_f, L_f[1:], FVF)]  # el dibujo crece con el ancho del paño
pano('delantal', [[frente((q / 8 * 2 - 1) * semi(v), v, .006) for v in FVF] for q in range(9)], lambda i, j: ('cenefa_t', lambda a, b: (a / 8 * 2, (b / NF - VB) / (1 - VB))) if FVF[j] >= VB - .02 else ('acanto_t', lambda a, b: (a / 8, F_f[b] - 9)), peso_f)
for s in (1, -1): pano('delantal_g', [[frente(s * semi(v) + (q / 3 - .5) * .030, v, .009 if q % 3 else .004) for v in FVF] for q in range(4)], lambda i, j: ('galon_o', lambda a, b: (L_f[b] / .030, a / 3)), peso_f)
# cinturón en pico, delante y detrás
def pico(u, v): a = 2 * math.pi * u; q = max(0, 1 - abs(math.atan2(math.sin(a), math.cos(a))) / .85); t = max(0, 1 - abs(abs(math.atan2(math.sin(a), math.cos(a))) - math.pi) / .80); z = alt(572 + 52 * q + 36 * t) - .030 * v; r = max(talle(a, z), talle(a, ZB)) + .016; k = falda(u, max(0, (ZB + .008 - z) / (alt(585) - alt(1492))), .012 + .022 * paso(0, .35, q), True); return cen(a, max(r, V((k.x, k.y)).length if z < alt(585) else 0) + .004 * math.sin(math.pi * v), z)
pano('cinto', [[pico(i / 72, j / 3) for j in range(4)] for i in range(73)], lambda i, j: ('galon_o', lambda a, b: (a / 72 * 26, b / 3)), rigido, .004)

# --- manto: abierto por delante, con el canto bordado que se redondea hacia el bajo; ex es el canto, W el costado, B la espalda y F lo que el canto se adelanta
FILAS_M = [(y, *[k * PX for k in q]) for y, *q in ((300, 90, 104, 66, 16), (335, 100, 172, 98, 36), (400, 112, 222, 136, 44), (500, 150, 258, 158, 24), (600, 186, 288, 176, 4), (700, 220, 314, 194, -10), (800, 238, 340, 214, -22), (1000, 268, 386, 264, -44), (1200, 338, 432, 322, -84), (1330, 392, 464, 352, -118), (1440, 450, 486, 374, -176))]
MU, MV = 128, 30
def manto_(u, y):  # u: 0 en el canto derecho, .5 en la espalda y 1 en el izquierdo
    ex, W_, B_, F_ = interpola(FILAS_M, y); a0 = math.asin(min(.98, ex / W_)); D = (B_ + F_) / (1 + math.cos(a0)); a = mezcla(-a0, a0 - 2 * math.pi, u); return V((W_ * math.sin(a), B_ - D - D * math.cos(a) - .010, alt(y)))
YV = [mezcla(300, 1396, j / (MV - 1)) for j in range(MV)] + [1440]; CANTO, TIRA, ESP = 2, 6, 5  # columnas del galón, del bordado del canto y de medio paño de la espalda
def reparte(y):
    l = [manto_(i / 200, y) for i in range(201)]; L = largos(l); t = L[-1]; e_ = min(1, t / 1.0); g = [0, .017, .034, *[.034 + .118 * k / TIRA * e_ for k in range(1, TIRA + 1)]]; m = min(.080, .055 + .025 * e_) * paso(296, 420, y) + .012; esp = [t / 2 - m * (1 - k / ESP) for k in range(ESP + 1)]; n = MU // 2 - len(g) - ESP - 2 + 1
    s = g + [mezcla(g[-1], esp[0] - .032, k / n) for k in range(1, n + 1)] + [esp[0] - .016] + esp; s = s + [t - x for x in reversed(s[:-1])]; r = []
    for x in s: k = next((k for k in range(200) if L[k + 1] >= x - 1e-9), 199); r.append((k + (x - L[k]) / max(1e-9, L[k + 1] - L[k])) / 200)
    return r
SU = [reparte(y) for y in YV]; MU = len(SU[0]) - 1; M0 = [[manto_(SU[j][i], y) for j, y in enumerate(YV)] for i in range(MU + 1)]; APOYO_ = [arbT, sc_]
def fuera_m(p, sep=.016):
    for t in APOYO_:
        q, m, _, dd = t.find_nearest(p)
        if q and p.z > ZH - .05 and abs(p.x) < H['upperarm_l'].x + .05 and dd < .10 and (p - q).dot(m) < sep: p = p + m * (sep - (p - q).dot(m))
    return p
for _ in range(8):
    M0 = [[fuera_m(p) for p in f_] for f_ in M0]; M0 = [[(M0[max(0, i - 1)][j] + M0[min(MU, i + 1)][j] + M0[i][max(0, j - 1)] + M0[i][min(MV, j + 1)] + M0[i][j] * 4) / 8 if 0 < i < MU and j < MV - 2 and YV[j] < 480 else M0[i][j] for j in range(MV + 1)] for i in range(MU + 1)]
C0_, C1_ = CANTO + TIRA, MU // 2 - ESP - 1  # hasta dónde llega el bordado del canto y dónde empieza el paño de la espalda
def pliega(i, j):  # los pliegues nacen en el hombro y se abren hacia el bajo; los paños bordados caen lisos
    p = M0[i][j]; n = V((p.x, p.y - .10, 0)).normalized(); v = (YV[j] - 300) / 1140; q = min(i, MU - i); k = paso(C0_, C0_ + 7, q) * (1 - paso(C1_ - 6, C1_, q)) * paso(.12, .7, v); t = i / MU; return p + n * .040 * k * math.sin(2 * math.pi * 11 * t + .8 * math.sin(9 * t))
MA = [[pliega(i, j) for j in range(MV + 1)] for i in range(MU + 1)]; LARGO, HEM = [largos(f_) for f_ in MA], largos([f_[MV] for f_ in MA])
def celda_m(i, j):
    q, lado_ = min(i, MU - 1 - i), i >= MU / 2; dentro = lambda a: MU - a if lado_ else a
    if q < CANTO: return 'galon_o', lambda a, b: (LARGO[a][b] / .034, dentro(a) / CANTO)
    if j >= MV - 1: return 'galon_o', lambda a, b: (HEM[a] / .045, b - MV + 1)
    if q < C0_: return 'rama_t', lambda a, b: ((dentro(a) - CANTO) / TIRA, (alt(YV[b]) - alt(1396)) / -.27)
    if q == C1_: return 'galon_o', lambda a, b: (LARGO[a][b] / .032, dentro(a) - C1_)
    if q > C1_: return 'acanto_t', lambda a, b: ((a - MU / 2 + ESP) / (2 * ESP), (alt(YV[b]) - alt(1396)) / -.27)
    return 'terciopelo', None
# los dos delanteros cuelgan de un hueso en el hombro, que animar.py abre al alzar el brazo; la espalda, de cinco filas de huesos que mueve capa.ts
for s, l in ((1, 'l'), (-1, 'r')): cadena('manto' + l, [V((s * .15, -.02, ZH + .03)), V((s * .17, -.05, ZH - .30))], 'spine_03')
COLS = (-112, -146, 180, 146, 112); ZS = [mezcla(ZH - .04, alt(1440) + .01, i / 5) for i in range(6)]
def en_m(g, z):
    a = math.radians(g % 360); l = [M0[i][min(range(MV + 1), key=lambda j: abs(alt(YV[j]) - z))] for i in range(MU + 1)]; p = min(l, key=lambda p: abs((math.atan2(p.x, -(p.y - .05)) - a + math.pi) % (2 * math.pi) - math.pi)); return V((p.x, p.y, z))
for c, g in enumerate(COLS): cadena(f'capa{c + 1}', [en_m(g, z) for z in ZS], 'spine_03')
def w_manto(p):
    s, l = (1, 'l') if p.x > 0 else (-1, 'r'); g = math.degrees(abs(math.atan2(p.x, -(p.y - .05)))); arriba_ = paso(ZH - .09, ZH + .02, p.z); atras = paso(72, 112, g); w = {'spine_03': arriba_ * .8, 'clavicle_' + l: arriba_ * .2}
    def mas(h, x): w[h] = w.get(h, 0) + x * (1 - arriba_)
    m = .5 * paso(ZC, ZR, p.z); mas(f'manto{l}_1', (1 - atras) * (1 - m)); mas('pelvis', (1 - atras) * m)
    x = (1 - paso(112, 146, g)) if g < 146 else 0; y_ = paso(146, 180, g); c = {0: x, 1: (1 - x) if g < 146 else 1 - y_, 2: y_}; k = max(0, (ZS[0] - p.z) / (ZS[0] - ZS[5]) * 5); i = min(4, int(k)); f = paso(0, 1, min(1, k - i))
    for q, x in c.items():
        q = q + 1 if s < 0 else 5 - q
        for h, t in (('spine_03' if i == 0 else f'capa{q}_{i}', 1 - f), (f'capa{q}_{i + 1}', f)): mas(h, atras * x * t)
    return w
pano('manto', MA, celda_m, w_manto)

# --- esclavina: cae desde el cuello por encima de los hombros, con ramas de acanto y galón todo alrededor
EU, EV = 72, 12; APOYO_E = [arbT, sc_, arbol_de(MA)]
def alto_e(x, y): return max((h[0].z for t in APOYO_E if (h := t.ray_cast(V((x, y, 3)), V((0, 0, -1))))[0] and h[0].z < ZN + .06), default=0)
def caida(i):
    """Columna de tela que avanza a pasos iguales desde el cuello: baja cuanto puede sin meterse en el hombro."""
    s = -1 if i < EU / 2 else 1; q = 1 - abs(2 * i / EU - 1); a = math.radians(mezcla(62, 180, q)); g = math.radians(mezcla(4, 180, q ** .9)); d = V((s * math.sin(g), -math.cos(g), 0))
    p = V((s * .108 * math.sin(a), .040 - .082 * math.cos(a), 0)); p.z = max(alto_e(p.x, p.y) + .020, ZN - .010); L = interpola([(0, .060), (.04, .125), (.10, .200), (.22, .285), (.40, .365), (.6, .335), (.8, .285), (1, .280)], q)[0]; paso_, l = L / 48, [p]
    for _ in range(48):
        for e in range(80, -50, -6):
            r = math.radians(e); n = p + (d * math.cos(r) - V((0, 0, 1)) * math.sin(r)) * paso_
            if n.z >= alto_e(n.x, n.y) + .020: break
        p = n; l.append(p)
    return [l[round(48 * v)] for v in [0, .07, *[mezcla(.07, .92, k / (EV - 2)) for k in range(1, EV - 1)], 1]]
EM = [caida(i) for i in range(EU + 1)]; EM[EU // 2] = [(a_ + b_) / 2 for a_, b_ in zip(EM[EU // 2 - 1], EM[EU // 2 + 1])]
for _ in range(8):
    EM = [[(EM[max(0, i - 1)][j] + EM[min(EU, i + 1)][j] + EM[i][max(0, j - 1)] + EM[i][min(EV, j + 1)] + EM[i][j] * 2) / 6 if 0 < i < EU and 0 < j < EV else (EM[max(0, i - 1)][j] + EM[i][j] * 2 + EM[min(EU, i + 1)][j]) / 4 if 0 < i < EU else EM[i][j] for j in range(EV + 1)] for i in range(EU + 1)]
    for f_ in EM:
        for p in f_:
            if 0 < (h := alto_e(p.x, p.y) + .018) - p.z < .10: p.z = h
LE, HE = [largos(f_) for f_ in EM], largos([f_[EV] for f_ in EM])
def celda_e(i, j):
    if j in (0, EV - 1): return 'galon_o', lambda a, b: (HE[a] / .030, b - j)
    if i in (0, EU - 1): return 'galon_o', lambda a, b: (LE[a][b] / .030, a - i)
    k = int((HE[i] + HE[i + 1]) / 2 / HE[-1] * 7); return 'acanto_t', lambda a, b: (HE[a] / HE[-1] * 7 - k, (b - 1) / (EV - 2) * .5 + .5)
def peso_e(p): s = 'l' if p.x > 0 else 'r'; x = H['upperarm_l'].x; k = .75 * paso(x * .80, x * 1.35, abs(p.x)); c = .35 * paso(x * .5, x, abs(p.x)) * (1 - k); return {'spine_03': 1 - k - c, 'clavicle_' + s: c, 'upperarm_' + s: k}
pano('esclavina', EM, celda_e, peso_e, .004)

# --- collar de perlas
P_ = []; NPER = 34
for i in range(NPER):
    a = 2 * math.pi * i / NPER; k = (1 + math.cos(a)) / 2; P_.append(V((68 * PX * math.sin(a) * (1 + .10 * k), .012 - mezcla(.066, .125, k ** 1.2) * math.cos(a), mezcla(ZN + .030, alt(357), k ** 1.3))))
for _ in range(10):
    for i, p in enumerate(P_):
        q, m, _, dd = arbT.find_nearest(p)
        if dd < .08: P_[i] = q + m * .0065
    P_ = [(P_[i - 1] + P_[i] * 3 + P_[(i + 1) % NPER]) / 5 for i in range(NPER)]
for p in P_: esfera('perla', p, .0072, 'perla', lambda q: {'neck_01': .35, 'spine_03': .65})

# --- pelo castaño con raya en medio y las trenzas recogidas tras las orejas
PELO = (.100, .046, .024); melena_lisa(PELO, ZO + .012, .008, .0012, .003, (.62, .95), (.070, .004), cabeza, .02)
for s in (1, -1):  # crenchas que van tirantes de la raya a la oreja
    for i in range(8):
        k = i / 7; l = []
        for j in range(19):
            t = j / 18; a = math.radians(mezcla(6, 104, t)); g, n = arbol.find_nearest(V((s * .09 * math.sin(a), CR.y - .11 * math.cos(a), ZO + mezcla(.072, mezcla(-.018, .058, k), t ** 1.5))))[:2]; l.append(g + n * (.0085 + .0035 * math.sin(math.pi * k)))
        pesar(tubo('crencha', l, .0075, 'pelo_x', False, 6, [.0078 * (.45 + .55 * paso(0, .2, j / 18)) for j in range(19)]), cabeza)
for s in (1, -1):  # trenza de tres cabos, de la sien a la nuca por detrás de la oreja
    G_ = [(i, V((s * x, CR.y + y, ZO + z))) for i, (x, y, z) in enumerate(((.069, -.014, .055), (.083, -.006, .015), (.085, .008, -.025), (.078, .024, -.060), (.064, .038, -.092), (.044, .050, -.110)))]; eje_t = [interpola([(i, *p) for i, p in G_], 5 * k / 60) for k in range(61)]
    for j in range(3):
        fase = [2 * math.pi * (3.2 * k / 60 + j / 3) for k in range(61)]; l = [V(p) + V((s * .0055 * math.sin(2 * f), .0105 * math.sin(f), 0)) for p, f in zip(eje_t, fase)]; pesar(tubo('trenza', l, .0095, 'pelo_x', False, 7, [.0095 * (1 - .45 * paso(.8, 1, k / 60)) for k in range(61)]), cabeza)

# --- toca blanca ceñida y velo de gasa, con la ramita bordada en el canto
concha('toca', 'lienzo', lambda g: ZO + interpola([(0, .070), (25, .067), (45, .056), (65, .046), (90, .035), (130, -.02), (180, -.03)], abs(g))[0], .019, .02)
VEL = [(y, *[k * PX for k in q]) for y, *q in ((50, 30, 48, 50), (74, 56, 70, 70), (110, 70, 78, 80), (130, 74, 84, 92), (165, 77, 94, 114), (235, 82, 112, 142), (290, 90, 126, 156), (335, 100, 146, 172), (400, 106, 158, 192), (500, 108, 154, 206))]; VU, VV = 60, 18; stm = arbol_de(EM)
def velo_(i, j):
    u = [0, .035, .07, *[.07 + .86 * k / (VU - 4) for k in range(1, VU - 4)], .93, .965, 1][i]; v = (j / (VV - 2)) * .92 if j < VV - 1 else (.96, 1)[j - VV + 1]; q = abs(2 * u - 1); y = mezcla(50, mezcla(496, 334, paso(.22, .97, q)), v)
    ex, W_, B_ = interpola(VEL, y); a0 = math.radians(interpola([(62, 100), (110, 96), (165, 84), (250, 66), (335, 52)], y)[0]); D = B_ / 1.25; yc = mezcla(CR.y + .010, .012, paso(230, 380, y)); a = mezcla(-a0, a0 - 2 * math.pi, u); n = V((math.sin(a), -math.cos(a), 0)); f = .010 * paso(120, 330, y) * paso(1, .80, q) * math.sin(2 * math.pi * 8.5 * u)
    return V((W_ * math.sin(a), yc - D * math.cos(a), alt(y))) + n * f
VE = [[velo_(i, j) for j in range(VV + 1)] for i in range(VU + 1)]
def fuera_v(p):
    q, m, _, dd = stm.find_nearest(p)
    if q is None or p.z > ZN + .03 or dd > .12: return p
    m = m if m.dot(q - V((0, .02, ZH - .25))) > 0 else -m; k = (p - q).dot(m); return p + m * (.023 - k) if k < .023 else p
for _ in range(6): VE = [[fuera_v(p) for p in f_] for f_ in VE]; VE = [[(VE[max(0, i - 1)][j] + VE[min(VU, i + 1)][j] + VE[i][j - 1] + VE[i][min(VV, j + 1)] + VE[i][j] * 6) / 10 if 3 < i < VU - 3 and 5 < j < VV - 1 else VE[i][j] for j in range(VV + 1)] for i in range(VU + 1)]
ALTO_E = arbol_de(EM); VE = [[V((p.x, p.y, max(p.z, h[0].z + .023))) if (h := ALTO_E.ray_cast(V((p.x, p.y, 3)), V((0, 0, -1))))[0] and h[0].z - p.z < .06 else p for p in map(fuera_v, f_)] for f_ in VE]
for i in range(8, VU - 7):  # caídas redondas por la espalda
    for j in range(VV + 1): p = VE[i][j]; VE[i][j] = p + V((p.x * .4, 1, .25)).normalized() * .016 * paso(ZO, ZH - .06, p.z) * paso(7, 13, min(i, VU - i)) * (1 - math.cos(2 * math.pi * 8 * (i - 8) / (VU - 16))) / 2
LV, HV = [largos(f_) for f_ in VE], largos([f_[VV] for f_ in VE])
def celda_v(i, j):
    q = min(i, VU - 1 - i)
    if q < 3: return 'vena_t', lambda a, b: (min(a, VU - a) / 3, 1 - LV[a][b] / .085)
    if j >= VV - 2: return 'vena_t', lambda a, b: (1 - (b - VV + 2) / 2, HV[a] / .085)
    return 'velo_t', None
pano('velo', VE, celda_v, lambda p: {'head': (k := paso(ZH + .005, ZO - .07, p.z)), **{h: x * (1 - k) for h, x in peso_e(p).items()}})  # en los hombros se mueve con la esclavina

# --- corona, echada hacia atrás: aro labrado, ocho lises, bolas entre ellas y rubíes
eje_c = Matrix.Translation((0, CR.y + .006, ZO + .086)) @ Matrix.Rotation(math.radians(-15), 4, 'X'); RX, RY, ALTO = .098, .108, .036
def aro_(a, z, mas=0): k = 1 + .10 * z / ALTO; return eje_c @ V(((RX * k + mas) * math.sin(a), -(RY * k + mas) * math.cos(a), z - ALTO / 2))
pano('aro', [[aro_(2 * math.pi * i / 64, ALTO * (1 - j / 3)) for j in range(4)] for i in range(65)], lambda i, j: ('aro_o', lambda a, b: (a / 64 * 8, b / 3)), cabeza, .004)
for z, r in ((0, .0045), (ALTO, .0050)): pesar(tubo('aro_r', [aro_(2 * math.pi * i / 64, z, .002) for i in range(64)], r, 'oro_c', True, 6), cabeza)
for i in range(8):
    a = 2 * math.pi * i / 8; k = 1.35 if i == 0 else 1.0; c = aro_(a, ALTO); up = (aro_(a, ALTO * 1.5) - c).normalized(); fu = (aro_(a, ALTO, .02) - c).normalized(); lat = up.cross(fu).normalized(); en_l = lambda x, y, m=0, c=c, up=up, lat=lat, fu=fu, k=k: c + (lat * x + up * y + fu * m) * k
    def petalo(u, v, en_l=en_l): g = 2 * math.pi * u; w = interpola([(0, .0090), (.14, .0042), (.30, .0040), (.52, .0100), (.66, .0118), (.84, .0060), (1, .0004)], v)[0]; return en_l(w * math.cos(g), .052 * v, .0042 * math.sin(g) * min(1, w / .006))
    pesar(rejilla('lis', petalo, 10, 14, 'oro_c', True), cabeza)
    for s in (1, -1):  # los dos pétalos vencidos hacia fuera
        l = [en_l(s * (.0135 - .0100 * math.cos(g)), .019 + .0125 * math.sin(g)) for g in [mezcla(-.5, 3.9, t / 12) for t in range(13)]]; pesar(tubo('lis_p', l, .004, 'oro_c', False, 6, [k * mezcla(.0030, .0054, paso(0, .6, t / 12)) for t in range(13)]), cabeza)
        l = [en_l(s * x, y) for x, y in ((.003, .011), (.012, .003), (.024, .0005))]; pesar(tubo('lis_b', l, .003, 'oro_c', False, 6, [k * r for r in (.0034, .0040, .0026)]), cabeza)
    pesar(tubo('lis_n', [en_l(x, .0165, .004) for x in (-.007, 0, .007)], .003 * k, 'oro_c', False, 6), cabeza); rubi(aro_(a, ALTO / 2, .003), fu, .0098 if i == 0 else .0078, cabeza)
    b = 2 * math.pi * (i + .5) / 8; p = aro_(b, ALTO); u_ = (aro_(b, ALTO * 1.5) - p).normalized(); pesar(tubo('punta', [p, p + u_ * .010], .004, 'oro_c', False, 6, [.0085, .0030]), cabeza); esfera('bola', p + u_ * .0145, .0058, 'oro_c', cabeza)

# --- cetro, en su propio hueso: vara con anillos, granada de gajos con un rubí y cruz
q = agarre('r'); A0, A1 = 208 * PX, 206 * PX  # del puño al pie y al arranque de la cabeza
tallo(q, 'vara', [(0, -A0), (.007, -A0 + .002), (.009, -A0 + .010), (.006, -A0 + .016), (.016, -A0 + .022), (.021, -A0 + .034), (.016, -A0 + .046), (.012, -A0 + .050), (.013, -A0 + .078), (.018, -A0 + .080), (.018, -A0 + .088), (.0125, -A0 + .092), (.0125, A1 - .020), (.018, A1 - .016), (.018, A1 - .004), (.014, A1), (.016, A1 + .016), (.024, A1 + .030), (.028, A1 + .034), (.028, A1 + .042), (.018, A1 + .046)], 'oro_c', 'r', 20)
CG = A1 + .084; RG = .044; mano = en('hand_r')
def granada(u, v): g = 2 * math.pi * u; f = math.pi * mezcla(.06, .95, v); r = RG * math.sin(f) * (1 - .10 * (1 - abs(math.sin(5 * g))) ** 3); return q @ V((r * math.cos(g), r * math.sin(g), CG - RG * .98 * math.cos(f)))
pesar(rejilla('granada', granada, 80, 16, 'oro_c', True), mano)
nu = q.to_3x3() @ V((0, 1, 0)); fr_ = V((0, -1, 0)); s_ = 1 if nu.dot(fr_) > 0 else -1  # el rubí, por delante y por detrás, se ve desde los dos bandos
for s in (1, -1): rubi(q @ V((0, s * RG * .93, CG)), nu * s, .0145, mano, 1.55)
tallo(q, 'cuello_c', [(.020, CG + RG * .84), (.021, CG + RG * .92), (.011, CG + RG * .98), (.010, CG + RG * 1.12), (.015, CG + RG * 1.16), (.014, CG + RG * 1.26), (0, CG + RG * 1.28)], 'oro_c', 'r', 16)
Zc = CG + RG * 1.28 + .024
for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    u_ = V((dx, 0, dz)); lt = V((dz, 0, -dx)); f = lambda u, v, u_=u_, lt=lt: q @ (V((0, 0, Zc)) + u_ * (.0265 * v) + lt * ((u * 2 - 1) * interpola([(0, .0048), (.45, .0046), (.68, .0105), (.80, .0110), (1, .0030)], v)[0]))
    o = rejilla('cruz', f, 2, 10, 'oro_c'); grosor(o, .009); o.data.transform(Matrix.Translation(-(q.to_3x3() @ V((0, 1, 0))) * 0)); pesar(o, mano)

for l in 'lr': escarpe(l, 'zapato', 0)
quitar(cuerpo, lambda p: p.z < ZB + .02 and por_brazo(p) < .5 or p.z < ZE - .035 and por_brazo(p) < 1.72 or 0 < por_brazo(p) < 1.72 and p.z < ZH + .03 or p.z > ZO + .092)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
