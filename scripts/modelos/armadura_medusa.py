# Viste a Medusa según las vistas de Diego: corsé de cuero con molduras de oro, manto y falda drapeada verdes, brazaletes y brazales labrados, sandalias y la cabellera de serpientes.
from ropero import *
from escultura import esculpir, bola, huso, une, resta
import numpy as np
material('paño', 'tela', (.030, .052, .018), (.080, .122, .043)); material('cuero_m', 'cuero', (.042, .021, .008), (.120, .064, .027)); material('garra', 'cuero', (.030, .014, .010), (.10, .045, .030))
material('oro_a', 'metal', (.60, .28, .045), (.98, .57, .135)); material('oro_l', 'metal', (.40, .18, .030), (.72, .39, .085))
material('serpiente', 'laca', (.030, .028, .005), (.135, .120, .028), tubo=((.34, .29, .075), 1.), rugosidad=.46); material('boca', 'laca', (.24, .022, .018), (.48, .075, .055)); material('colmillo', 'laca', (.62, .50, .28), (.90, .80, .56))
material('raiz', 'laca', (.008, .008, .003), (.022, .020, .007)); material('ojo', 'laca', (.85, .56, .015), (1, .78, .05)); material('pupila', 'laca', (.010, .008, .004), (.02, .016, .008)); material('lengua', 'laca', (.30, .010, .012), (.50, .035, .030))
ACABADO['piel'] = dict(valor=.80, sat=.55, tinte=(.68, .75, .22), labios=(.10, .014, .016), cubre=.95, sombra=(.018, .016, .008)); ACABADO['cejas'] = (.10, .08, .05); ACABADO['ojos'] = (1., .82, .30); ACABADO['iris'] = (1., .84, .16)
ACABADO['detalle'] = 1.35, ('serpiente', 'boca', 'colmillo', 'ojo', 'pupila', 'lengua')
O_, P_, S_ = 'oro_a', 'paño', 'serpiente'; PX = ZO / 1293; YC = -.035  # metros por píxel de las vistas (los ojos mandan) y eje del torso
def zv(y): return (1511 - y - 32 * paso(385, 470, y) * paso(900, 640, y)) * PX  # altura de un píxel; el pecho y el talle de este cuerpo quedan algo más bajos
def interpola(pts, x):  # pts = [(x, y...)], ordenados
    for a, b in zip(pts, pts[1:]):
        if x <= b[0]: t = max(0, (x - a[0]) / (b[0] - a[0])); return [mezcla(p, q, t) for p, q in zip(a[1:], b[1:])]
    return list(pts[-1][1:])
grados = math.radians

# --- radio del torso alrededor de su eje, alisado: sobre él se ajusta la ropa
NA, NZ, Z0, Z1 = 180, 72, ZC - .10, ZH + .05
def tabla(arboles, tope=.30, n=4):
    T_ = [[min(tope, max([k[3] and .6 - k[3] for t in arboles if (k := t.ray_cast(V((0, YC, z)) + d * .6, -d))[0]], default=.06)) for z in [mezcla(Z0, Z1, j / NZ) for j in range(NZ + 1)]] for d in [cen(2 * math.pi * i / NA, 1, 0) for i in range(NA)]]
    crudo = [[r - .004 for r in l] for l in T_]
    for _ in range(n): T_ = [[max(crudo[i][j], (T_[i - 1][j] + T_[(i + 1) % NA][j] + T_[i][max(0, j - 1)] + T_[i][min(NZ, j + 1)] + T_[i][j] * 2) / 6) for j in range(NZ + 1)] for i in range(NA)]
    return T_
def radio_en(T_, a, z): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (z - Z0) / (Z1 - Z0); return mezcla(tramo(T_[i % NA], t), tramo(T_[(i + 1) % NA], t), x - i)
TT = tabla([arbT], .20)
def en_torso(a, z, s=0): return cen(a, radio_en(TT, a, z) + s, z, YC)

# --- corsé de cuero con escote de corazón; por su derecha sube hasta el broche
BR = (426, 379)  # broche, en píxeles de la vista de frente
def escote(x, y):
    """Altura del borde. x es la distancia al centro, hacia su izquierda, en píxeles."""
    ax = abs(x)
    if y > YC: return zv(mezcla(442, 410, paso(4, 62, ax)) + 40 * paso(66, 125, ax))
    z = zv(458 - 50 * math.sin(math.pi * min(1, (ax + 2) / 128)) ** .75 + 60 * paso(118, 160, ax))
    return max(z, zv(mezcla(452, 386, paso(0, 80, -x)) + 90 * paso(-84, -112, x))) if x < 0 else z
def corse_(u, v): a = 2 * math.pi * u; return en_torso(a, mezcla(zv(660), Z1 - .005, v), .006)
corse = rejilla('corse', corse_, 150, 48, 'cuero_m', True); bm = bmesh.new(); bm.from_mesh(corse.data)
cortar(bm, lambda c: c.z - escote(c.x / PX, c.y)); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002); lz = bordes(bm); bm.to_mesh(corse.data); bm.free(); pesar(corse, rigido); CO = superficie('corse')
canto = max(lz, key=len)  # el del escote; un pico suyo sale a veces como lazo aparte
def cinta_oro(pts, ancho=.011, alto=.0045, cierra=False, peso=rigido, mat=O_, sup=CO, nombre='moldura', eje=lambda p: V((0, YC, p.z))):
    """Moldura ancha de media caña que se posa en una superficie."""
    n = len(pts); Q = []
    for p in pts:
        q, m = min((t.find_nearest(p)[:2] for t in sup), key=lambda k: (p - k[0]).length); Q.append((q, m if m.dot(q - eje(q)) > 0 else -m))
    def f(u, v):
        i = round(u * (n if cierra else n - 1)) % n; t = (Q[(i + 1) % n][0] - Q[i - 1][0]) if cierra else Q[min(n - 1, i + 1)][0] - Q[max(0, i - 1)][0]; q, m = Q[i]; l = t.cross(m).normalized(); k = v * 2 - 1
        w = ancho(i / (n - 1)) if callable(ancho) else ancho; return q + l * k * w * .5 + m * (alto * math.sqrt(max(0, 1 - k * k)) - .0008)
    pesar(rejilla(nombre, f, n if cierra else n - 1, 6, mat, cierra), peso)
cinta_oro(suave(canto, 3, True), .017, .0060, True)
fr = lambda x, y, cara=-1: ante(CO[0], x * PX, zv(y), .001, cara)
def moldura(pts, ancho=.011, cara=-1, n=40): cinta_oro(suave([fr(tramo([p[0] for p in pts], i / n), tramo([p[1] for p in pts], i / n), cara) for i in range(n + 1)], 5), ancho)
for s in (1, -1):
    m = lambda *pts: [(s * x, y) for x, y in pts]
    moldura(m((4, 462), (8, 485), (24, 507), (52, 518), (82, 510), (104, 488), (116, 460)), .016)  # aro de la copa
    moldura(m((0, 512), (18, 513), (34, 526), (44, 550), (48, 580), (60, 606), (78, 622)), .013); moldura(m((100, 508), (87, 532), (79, 558), (79, 584), (88, 610)), .012)  # curvas del talle
    moldura(m((112, 470), (98, 510), (84, 548), (84, 585), (96, 615)), .010, 1)
esp = [(-34 + (22 - 16 * t) * math.cos(2.6 + 8.2 * t), 468 + (22 - 16 * t) * math.sin(2.6 + 8.2 * t)) for t in [i / 40 for i in range(41)]]
cinta_oro([fr(*p) for p in esp], lambda t: .009 - .003 * t, .0055)  # espiral de la copa derecha

# --- falda hasta los tobillos: a su derecha, ondas que cuelgan de la cadera; en el centro y a su izquierda, pliegues a plomo
NU, NJ, ZF0, ZF = 240, 74, zv(612), zv(1352)
def caida(i):
    a = 2 * math.pi * i / NU; r0 = radio_en(TT, a, ZF0) + .004; r1 = 1 / math.hypot(math.sin(a) / .262, math.cos(a) / .168); l = []
    for j in range(41): z = mezcla(ZF0, ZF, j / 40); l.append(max(mezcla(r0, r1, (j / 40) ** 1.15), radio_en(TT, a, z) + .009 if z > Z0 else 0, l[-1] if l else 0))
    return l
CAE = [caida(i) for i in range(NU)]
for _ in range(6): CAE = [[(CAE[i - 1][j] + CAE[i][j] * 2 + CAE[(i + 1) % NU][j]) / 4 for j in range(41)] for i in range(NU)]
def en_falda(a, z, s=0): x = a / (2 * math.pi) * NU % NU; i = int(x); t = (ZF0 - z) / (ZF0 - ZF); return cen(a, mezcla(tramo(CAE[i % NU], t), tramo(CAE[(i + 1) % NU], t), x - i) + s, z, YC)
gira = lambda g: (g + 180) % 360 - 180
pico = lambda f: (1 - abs(math.sin(f))) ** .8  # lomo redondo y valle hondo, como cae la tela gruesa
def ondas(g, y):
    """Relieve de la tela en metros. g en grados, 0 al frente y positivo hacia su izquierda; y en píxeles."""
    h = 0
    for gc, w, f0, y0, y1 in ((-46, 58, .10, 660, 1170), (-150, 44, .3, 640, 1120), (118, 46, .7, 700, 1180)):  # centro, semiancho y alturas entre las que cuelgan
        q = gira(g - gc) / w
        if abs(q) < 1:
            comba = (1 - q * q); sag = 125 * comba * (.55 + .45 * paso(y0, y1, y)); paso_ = 50 + .055 * (y - y0); k = (y - sag - y0) / paso_
            h += .020 * paso(0, .28, 1 - abs(q)) * paso(y0 - 40, y0 + 70, y - sag * .4) * paso(y1 + 130, y1 - 120, y) * (pico(math.pi * (k + f0)) - .38)
    lib = min([1] + [paso(.55, 1.05, abs(gira(g - gc)) / w) + paso(ym - 90, ym + 160, y) for gc, w, ym in ((-46, 58, 1170), (-150, 44, 1120), (118, 46, 1180))])
    t = (y - 612) / 740; n = grados(g); h += min(1, lib) * mezcla(.011, .027, t ** .7) * (pico(17 * n / 2 + .5 * math.sin(3 * n) + 1.1 * t) - .4) + .010 * t * math.sin(5 * n + 1)
    return h * paso(612, 690, y)
bajo_y = lambda g: 1352 - 26 * math.exp(-(gira(g - 24) / 13) ** 2) + 5 * math.sin(3 * grados(g))  # el borde sube donde abre la caída
VS = [i / (NJ - 4) * .972 for i in range(NJ - 3)] + [.979, .986, .993, 1.]
def falda_(u, v): i, j = round(u * NU), round(v * NJ); a = 2 * math.pi * i / NU; g = math.degrees(a); y = mezcla(612, bajo_y(g), VS[j]); return en_falda(a, zv(y), ondas(g, y) + (.0035 if j >= NJ - 3 else 0))
o = rejilla('falda', falda_, NU, NJ, P_, True); o.data.materials.append(sastre.MATS[O_])
for c in o.data.polygons: c.material_index = int(c.index % NJ >= NJ - 4)
pesar(o, tronco); FA = superficie('falda')
# caída en cascada: el canto suelto de la tela, que baja en zigzag por delante de su pierna izquierda
def cascada(u, v):
    y = mezcla(800, 1318, v); g = mezcla(17, 36, u) + (3.5 + 7 * v) * math.sin(v * 15) * u; return en_falda(grados(g), zv(y), .001 + .012 * paso(0, .25, u) + .020 * math.sin(math.pi * min(1, u * 1.15)) * paso(0, .2, v) + .007 * math.sin(v * 15 + 1.5) * u)
o = rejilla('cascada', cascada, 14, 44, P_); grosor(o, .004); pesar(o, tronco); pesar(tubo('cascada_r', [cascada(1, i / 60) for i in range(61)], .0040, P_, False, 5), tronco)
pesar(tubo('cascada_o', [cascada(i / 14, 1) for i in range(15)], .0050, O_, False, 6), tronco)

# cinto: uno a la altura del talle y otro que baja en diagonal siguiendo el manto por su borde
def cinto(nombre, pts, alto=.026, cierra=False):
    n = len(pts); F = ((0, 0), (.0, .007), (.12, .0095), (.24, .0065), (.5, .0085), (.76, .0065), (.88, .0095), (1, .007), (1, 0))
    def f(u, v): i = round(u * (n if cierra else n - 1)) % n; g, y = pts[i]; k, h = F[round(v * 8)]; z = zv(y) - alto * (k - .5); a = grados(g); return cen(a, max([radio_en(TT, a, z) + .004, (en_falda(a, z) - V((0, YC, z))).length + .003 if z < ZF0 else 0, 0 if cierra else radio_en(TM, a, zv(y)) + .010]) + .002 + h, z, YC)
    o = rejilla(nombre, f, n if cierra else n - 1, 8, O_, cierra); pesar(o, tronco)
cinto('cinto', [(3 * i, 621) for i in range(120)], .024, True)
# --- manto: del broche cruza el pecho hasta la cadera izquierda y vuelve por la espalda al mismo hombro
MA = [(-66, 372, 398), (-50, 382, 440), (-36, 416, 500), (-22, 466, 556), (-10, 506, 592), (4, 536, 630), (20, 566, 666), (40, 596, 706), (62, 640, 750), (85, 672, 784), (105, 676, 800), (125, 650, 786), (145, 596, 728), (163, 530, 646), (180, 474, 566), (195, 430, 506), (208, 398, 462), (222, 378, 428), (238, 372, 398)]
SOB = [arbT, *CO, *FA, *superficie('cinto')]; TM = tabla(SOB, .30, 0); TM = [[max(TM[(i + a) % NA][max(0, min(NZ, j + b))] for a in (-1, 0, 1) for b in (0,)) for j in range(NZ + 1)] for i in range(NA)]
for _ in range(5): TM = [[(TM[i - 1][j] + TM[(i + 1) % NA][j] + TM[i][max(0, j - 1)] + TM[i][min(NZ, j + 1)] + TM[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]
NM, FM = 100, 26
def manto(u, v, s=0):
    g = mezcla(MA[0][0], MA[-1][0], u); y0, y1 = interpola(MA, g); a = grados(g); z = zv(mezcla(y0, y1, v)); f = paso(0, .10, v) * paso(1, .90, v)
    return cen(a, radio_en(TM, a, z) + .004 + s + f * (.006 + .012 * pico(math.pi * (4 * v + .35 * math.sin(3 * u * math.pi)))), z, YC)
o = rejilla('manto', manto, NM, FM, P_); pesar(o, tronco); MN = superficie('manto')
BA = [(-88, 622), (-60, 628), (-40, 640), (-20, 660), (0, 688), (20, 720), (40, 754), (62, 784), (85, 810), (105, 826), (125, 815), (145, 760), (165, 684), (184, 622)]
cinto('cinto_d', [(g, interpola(BA, g)[0]) for g in range(-88, 185, 3)], .027)

# --- tela recogida sobre el hombro derecho, del broche a la espalda, y el broche de discos
def hombro(u, v):
    g = mezcla(-12, 192, v); x = mezcla(mezcla(-.090, -.112, u), mezcla(-.088, -.200, u), paso(-.05, .40, v) * paso(1.05, .60, v)); c = V((x, H['upperarm_l'].y + .005, ZH - max(0, abs(x) - .150) * 1.0)); d = V((0, -math.cos(grados(g)), math.sin(grados(g))))
    k = arbol.ray_cast(c + d * .4, -d)[0] or c + d * .05; f = paso(0, .14, u) * paso(1, .84, u); return k + d * (.005 + f * (.010 + .013 * pico(math.pi * (4 * u + .5 * v)) * paso(-.1, .25, v) * paso(1.1, .75, v)))
G = [[hombro(i / 32, j / 28) for j in range(29)] for i in range(33)]
for _ in range(2): G = [[(G[max(0, i - 1)][j] + G[min(32, i + 1)][j] + G[i][max(0, j - 1)] + G[i][min(28, j + 1)] + G[i][j] * 6) / 10 for j in range(29)] for i in range(33)]
o = rejilla('hombro', lambda u, v: G[round(u * 32)][round(v * 28)], 32, 28, P_); grosor(o, .004); pesar(o, pesos_cuerpo); HB = superficie('hombro', 'manto', 'corse')
def broche(cara, y=BR[1]):
    x = (BR[0] - 512) * PX; ps = [h[0] for t in [arbol, *HB] for dx in (-.02, 0, .02) if (h := t.ray_cast(V((x + dx, cara, zv(y))), V((0, -cara, 0))))[0]]; p = V((x, (min if cara < 0 else max)(q.y for q in ps) + cara * .008, zv(y))); r = .041
    pesar(torno('broche', [(0, .013), (r * .20, .012), (r * .27, .007), (r * .34, .007), (r * .41, .011), (r * .50, .011), (r * .57, .006), (r * .66, .006), (r * .74, .011), (r * .92, .010), (r, .003), (r * .97, -.010), (0, -.010)], 32, O_, mira(p, V((-.20, cara, .30)))), lambda q: {'spine_03': .6, 'clavicle_r': .4})
broche(-1); broche(1, 384)

# --- brazaletes de roleos y brazales de tallo con hojas, de doble reborde; sandalias de tiras cruzadas y garras
def miembro(l, hueso, sig, t, g, sep):
    h, c = H[f'{hueso}_{l}'], H[f'{sig}_{l}']; d = (c - h).normalized(); s = 1 if l == 'l' else -1; fu = V((s * .62, -.45, .62)); fu = (fu - d * fu.dot(d)).normalized(); la = d.cross(fu) * s; q = h + d * (c - h).length * t; r = fu * math.cos(g) + la * math.sin(g); k = arbol.ray_cast(q, r); return q + r * (min(.10, k[3] or .05) + sep), r
def labrado(nombre, l, hueso, sig, t0, t1, borde, dibujo, peso):
    L = (H[f'{sig}_{l}'] - H[f'{hueso}_{l}']).length; R = [[max(((miembro(l, hueso, sig, mezcla(t0, t1, j / 8), 2 * math.pi * (i + k) / 40, 0)[0]) - (H[f'{hueso}_{l}'].lerp(H[f'{sig}_{l}'], mezcla(t0, t1, j / 8)))).length for k in (-1, 0, 1)) for j in range(9)] for i in range(40)]
    for _ in range(3): R = [[(R[i - 1][j] + R[(i + 1) % 40][j] + R[i][max(0, j - 1)] + R[i][min(8, j + 1)] + R[i][j]) / 5 for j in range(9)] for i in range(40)]
    def S(u, v, mas=0): q, r = miembro(l, hueso, sig, mezcla(t0, t1, v), 2 * math.pi * u, 0); x = (u % 1) * 40; i = int(x); c = H[f'{hueso}_{l}'].lerp(H[f'{sig}_{l}'], mezcla(t0, t1, v)); return c + r * (mezcla(tramo(R[i % 40], v), tramo(R[(i + 1) % 40], v), x - i) + .006 + mas)
    o = rejilla(nombre, lambda u, v: S(u, v), 40, 10, 'oro_l', True); grosor(o, .003); pesar(o, peso)
    for v in (.03, .03 + borde, .97 - borde, .97): pesar(tubo(nombre + '_r', [S(i / 40, v, .0015) for i in range(40)], .0062 if v in (.03, .97) else .0036, O_, True, 6), peso)
    for pts, w in dibujo: relieve(nombre + '_d', S, pts, w, O_, peso, .0042)
def hoja(u, v, an, L, W, k=1.):  # punta fina, con la base en (u, v); k corrige la proporción entre ancho y alto del desarrollo
    return [(u + L * t * math.cos(an + .7 * t), v + k * L * t * math.sin(an + .7 * t)) for t in [i / 5 for i in range(6)]], lambda t: W * math.sin(math.pi * min(1, .18 + .82 * t)) ** .8 + .0008
def voluta(u0, v0, r, s, k): return [(u0 + (r * (1 - .8 * t)) * math.cos(s * 7.5 * t), v0 + k * (r * (1 - .8 * t)) * math.sin(s * 7.5 * t)) for t in [i / 20 for i in range(21)]], lambda t: .0055 - .002 * t
for l in 'lr':
    D = []; n = 6
    for i in range(n): s = 1 if i % 2 else -1; D += [voluta(i / n, .5, .060, s, 3.6), hoja(i / n + .07, .5 - .10 * s, -s * 1.1, .055, .011, 3.6), hoja(i / n + .075, .5 + .12 * s, s * .9, .045, .010, 3.6)]
    labrado('brazalete', l, 'upperarm', 'lowerarm', .36, .58, .13, D, pesos_cuerpo)
    D = [([(c + .035 * math.sin(9 * t), .14 + .72 * t) for t in [i / 20 for i in range(21)]], lambda t: .0050) for c in (0, 1 / 3, 2 / 3)]
    for c in (0, 1 / 3, 2 / 3):
        for i in range(7): t = .06 + .13 * i; s = 1 if i % 2 else -1; D.append(hoja(c + .035 * math.sin(9 * t), .14 + .72 * t, math.pi / 2 - s * .95, .115, .013, 1.25))
    labrado('brazal', l, 'lowerarm', 'hand', .22, .90, .055, D, lambda p, l=l: {'lowerarm_' + l: 1})
    s = 1 if l == 'l' else -1; sandalia(l, O_); t_ = H['foot_' + l]
    def tobillo(g, z, s=s, t_=t_): d_ = cen(grados(g), 1, 0); c_ = V((t_.x + s * .004, t_.y + .004, z)); k = arbol.ray_cast(c_, d_); return c_ + d_ * (min(.085, k[3] or .045) + .0035)
    def tira(f): o = rejilla('tira', lambda u, v: tobillo(f(u)[0], f(u)[1] + (v - .5) * .012), 28, 1, O_); grosor(o, .003); pesar(o, pesos_cuerpo)
    tira(lambda u: (360 * u, .178))
    for a, b in ((.070, .120), (.120, .176)): tira(lambda u: (180 + 180 * u, mezcla(a, b, u))); tira(lambda u: (180 - 180 * u, mezcla(a, b, u)))
    for d in ('thumb', 'index', 'middle', 'ring', 'pinky'):  # uña larga y curva sobre la yema
        b = f'{d}_03_{l}'; ej = (T[b] - H[b]).normalized(); lomo = ((T[b] - H[b]).cross((H[f'pinky_01_{l}'] - H[f'index_01_{l}'])) * -s).normalized(); r = .0062 if d != 'pinky' else .0052
        if lomo.z < 0 and d != 'thumb': lomo = -lomo
        p0 = T[b] - ej * .013; k = arbol.ray_cast(p0 + lomo * .03, -lomo); p0 = k[0] if k[0] else p0 + lomo * .006
        pesar(tubo('garra', [p0 - lomo * .0025 + ej * .036 * t - lomo * .013 * t * t for t in [i / 6 for i in range(7)]], r, 'garra', False, 6, [r * x for x in (.75, 1, 1, .85, .62, .36, .06)]), lambda p, b=b: {b: 1})

# --- cabellera de serpientes
def en_vista(X, Y, P): return V(((X - 300) * PX, CR.y + (P - 290) * PX, ZO - (Y - 220) * PX))  # de píxeles de las vistas de la cabellera, frente y perfil, a metros
PASO_E = .028  # largo de cada escama
def escamar(o, datos, tira=0):
    """Guarda en cada vértice su sitio en el dibujo de escamas: dirección alrededor del lomo, sumando 1 porque Blender no guarda colores negativos, y distancia a lo largo. tira=1 pide además desplegarlo entero en la textura."""
    ca = o.data.color_attributes.new('escama', 'FLOAT_COLOR', 'POINT')
    for k, (g, s) in zip(ca.data, datos): k.color = (1 + math.cos(g), 1 + math.sin(g), s, tira)
def sierpe(nombre, pts, radios, peso, n, lados, lomo):
    """Cuerpo de serpiente con el lomo hacia fuera. peso(t) da los huesos a cada altura, de 0 a 1."""
    L = suave([V([tramo([p[k] for p in pts], i / n) for k in range(3)]) for i in range(n + 1)], 9); bm = bmesh.new(); aros, dat, d = [], [], 0
    for i, p in enumerate(L):
        t = (L[min(n, i + 1)] - L[max(0, i - 1)]).normalized(); r = lomo(p); r = (r - t * r.dot(t)).normalized(); s = t.cross(r); rr = tramo(radios, i / n); d += (p - L[i - 1]).length if i else 0
        aros.append([bm.verts.new(p + (r * math.cos(g) + s * math.sin(g)) * rr) for g in [2 * math.pi * k / lados for k in range(lados)]]); dat += [(2 * math.pi * k / lados, d / PASO_E) for k in range(lados)]
    for a, b in zip(aros, aros[1:]): [bm.faces.new((a[k], a[(k + 1) % lados], b[(k + 1) % lados], b[k])) for k in range(lados)]
    bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.verts.index_update(); o = objeto(nombre, bm, S_); escamar(o, dat, 1)
    for h in {h for i in range(n + 1) for h in peso(i / n)}: g = o.vertex_groups.new(name=h); [g.add([v], peso(v // lados / n).get(h, 0), 'REPLACE') for v in range(len(o.data.vertices)) if peso(v // lados / n).get(h, 0) > 0]
    return L
# cabezas de víbora en un molde propio: el morro mira a +y y el lomo a +z
def craneo(P, sube=0.):
    c, s = math.cos(sube), math.sin(sube); P = np.stack([P[..., 0], P[..., 1] * c + P[..., 2] * s, P[..., 2] * c - P[..., 1] * s], -1); X = P.copy(); X[..., 0] = abs(X[..., 0])
    f = une(huso(P, (0, -.030, 0), (0, .012, .001), .0215, .0215, .92), bola(X, (.0145, .026, .000), (.0195, .030, .0165)), .014); f = une(f, bola(P, (0, .058, -.001), (.0205, .036, .0135)), .014)
    return une(f, huso(X, (.0155, .038, .0125), (.0125, .066, .0085), .0060, .0040), .006)
def cerrada(P): q = abs(P[..., 2] + .0050 - .10 * np.maximum(0, .05 - P[..., 1])) - .0011; return resta(craneo(P), np.maximum(q, np.maximum(.024 - P[..., 1], .0165 - np.linalg.norm(P - np.array((0, .044, -.005)), axis=-1) * .62)), .002)
ALZA, BAJA_ = .40, -.74
def arriba(P): return resta(craneo(P, ALZA), une(huso(P, (0, .020, -.022), (0, .110, .018), .017, .021), huso(P, (0, .030, -.050), (0, .110, -.030), .03, .03), .01), .003)
def abajo(P):
    c, s = math.cos(BAJA_), math.sin(BAJA_); Q = np.stack([P[..., 0], P[..., 1] * c + P[..., 2] * s, P[..., 2] * c - P[..., 1] * s], -1); X = Q.copy(); X[..., 0] = abs(X[..., 0])
    return une(resta(une(bola(X, (.010, .030, -.009), (.0165, .034, .010)), bola(Q, (0, .056, -.009), (.0165, .034, .0085)), .01), bola(Q, (0, .050, .004), (.0145, .046, .0105)), .002), huso(P, (0, -.030, 0), (0, .008, -.003), .0205, .0195), .012)
giro = lambda p, a: V((p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a)))
def molde(abierta):
    """Piezas de una cabeza en su sitio de molde: (malla, material)."""
    desde = len(piezas); caja = (-.045, -.034, -.075), (.045, .105, .062)
    if abierta: [esculpir('cabeza', f, *caja, .0030, S_) for f in (arriba, abajo)]
    else: esculpir('cabeza', cerrada, (-.04, -.034, -.028), (.04, .100, .030), .0044, S_)
    a, b = (ALZA, BAJA_) if abierta else (0, 0)
    for s in (1, -1):
        w = {}; esfera('ojo', giro((s * .0205, .0485, .0085), a), .0062, 'ojo', lambda p: w); esfera('pupila', giro((s * .0236, .0510, .0092), a), .0044, 'pupila', lambda p: w, (.62, .42, 1.05))
    raiz = [giro((0, .070 + .012 * k, -.0055 + .0006 * k * k), 0) for k in range(4)] if not abierta else [giro((0, .030 + .017 * k, .000 + .0022 * k * k), BAJA_ * .75) for k in range(4)]
    tubo('lengua', raiz, .0026, 'lengua', False, 5); [tubo('lengua', [raiz[-1], raiz[-1] + V((s * .005, .012, -.002)), raiz[-1] + V((s * .011, .023, -.010))], .002, 'lengua', False, 4, [.0024, .0018, .0005]) for s in (1, -1)]
    if abierta:
        esculpir('boca', lambda P: une(bola(np.stack([P[..., 0], P[..., 1] * math.cos(a) + P[..., 2] * math.sin(a), P[..., 2] * math.cos(a) - P[..., 1] * math.sin(a)], -1), (0, .048, -.0045), (.0165, .040, .0062)), une(bola(P, (0, .026, -.004), (.0185, .026, .024)), bola(np.stack([P[..., 0], P[..., 1] * math.cos(b) + P[..., 2] * math.sin(b), P[..., 2] * math.cos(b) - P[..., 1] * math.sin(b)], -1), (0, .044, -.0085), (.0140, .038, .0052)), .008), .008), *caja, .0032, 'boca')
        for s in (1, -1):
            for y, L_, r, c in ((.080, .026, .0030, a), (.066, .012, .0020, a), (.076, -.013, .0020, b), (.060, -.008, .0016, b)): z0 = -.007 if L_ > 0 else -.004; tubo('colmillo', [giro((s * (.0115 if y > .07 else .0145), y - .008 * t * t, z0 - L_ * t), c) for t in (0, .35, .7, 1)], r, 'colmillo', False, 6, [r, r * .85, r * .5, .0002])
    r = [(o.data, o.data.materials[0].name) for o in piezas[desde:]]
    for o in piezas[desde:]: bpy.data.objects.remove(o)
    del piezas[desde:]; return r
MOLDE = {k: molde(k) for k in (False, True)}
def poner_cabeza(p, d, lomo, escala, hueso, abierta, giro_=0):
    d = V(d).normalized(); z = V(lomo); z = (z - d * z.dot(d)).normalized(); M = Matrix.Translation(p) @ Matrix((d.cross(z), d, z)).transposed().to_4x4() @ Matrix.Diagonal((escala, escala, escala, 1))
    for me, mat in MOLDE[abierta]:
        me = me.copy(); dat = [(math.atan2(v.co.x, v.co.z + .004), 3 + v.co.y / PASO_E * 1.6) for v in me.vertices]; me.transform(M); o = bpy.data.objects.new('cabeza', me); sc.collection.objects.link(o); piezas.append(o); escamar(o, dat); pesar(o, lambda p: {hueso: 1})
# la melena: cada serpiente nace del cuero cabelludo, se arquea hacia fuera, cae como un mechón y levanta la cabeza al final. Todas llevan dos huesos para que se mezan un poco
MELENA = []  # raíz (rumbo, altura) en grados, con 0 al frente y positivo hacia su izquierda; rumbo de la caída; largo; grosor; inclinación al nacer y al acabar
def fila(alto, rumbos, largo, grosor, nace, acaba):
    for i, a in enumerate(rumbos): k = random.uniform; MELENA.append((a, alto + k(-4, 4), a + k(-28, 28), largo * k(.86, 1.14), grosor * k(.88, 1.12), nace + k(-8, 8), acaba + k(-40, 40)))
random.seed(5)
MELENA += [(62, 40, 60, .44, .017, 40, 0), (-52, 60, -50, .44, .018, 52, 8), (40, 66, 48, .44, .018, 56, 14), (-68, 24, -62, .44, .017, 25, -4), (-88, 0, -66, .40, .016, -10, -30), (90, -2, 70, .33, .016, -14, -36),  # las que asoman por delante
    (-14, 50, -96, .46, .016, 55, -14), (16, 50, 96, .46, .016, 55, -10), (-40, 42, -104, .46, .016, 40, -20), (4, 66, 62, .36, .016, 60, 20)]  # nacen en la frente y se abren a los lados, como una raya en medio
fila(80, (-160, -80, 100), .46, .018, 52, 20); fila(60, (-110, -150, 170, 130, 85), .50, .018, 38, -5); fila(48, (-65, -125, 160, 112, 70), .40, .013, 45, 0); fila(36, (-100, -135, 180, 140, 104), .52, .018, 30, -15); fila(14, (-108, -145, 165, 125), .52, .018, 10, -25); fila(4, (-95, -128, 150, 98), .40, .013, 0, -20); fila(-8, (-114, -150, 172, 145, 112), .46, .017, -10, -35); fila(-22, (-130, 180, 128), .38, .016, -25, -45)
def melena():
    """Trazado de cada serpiente: sigue su caída, sin meterse en el cuerpo ni en la cara y apartándose de sus vecinas."""
    N = 26; n = len(MELENA); X = np.zeros((n, N, 3)); D = np.zeros((n, N - 1, 3)); R = np.zeros((n, N)); paso_l = np.array([m[3] / (N - 1) for m in MELENA])[:, None, None]
    for k, (a, e, h, _, r, p0, p1) in enumerate(MELENA):
        d = V((math.cos(grados(e)) * math.sin(grados(a)), -math.cos(grados(e)) * math.cos(grados(a)), math.sin(grados(e)))); X[k, 0] = CR + V((d.x * CX, d.y * CY, d.z * CZ)) * .90; f = 2.4 * k
        for i in range(N - 1):
            s = i / (N - 2); v = paso(0, .22, s) * (1 - paso(.90, 1, s)); f_ = 11.5 * s + f; p = mezcla(mezcla(p0, -72, paso(.05, .60, s)), p1, paso(.86, 1, s)) + 44 * math.cos(f_) * v; g = h + 78 * math.sin(f_) * v * (1 if k % 2 else -1)
            D[k, i] = math.cos(grados(p)) * math.sin(grados(g)), -math.cos(grados(p)) * math.cos(grados(g)), math.sin(grados(p))
        R[k] = [r * tramo((.8, 1, 1, .9, .75, 1.25), i / (N - 1)) for i in range(N)]
    X[:, 1:] = X[:, :1] + np.cumsum(D * paso_l, 1); de = np.repeat(np.arange(n), N); r_ = R.ravel(); libre = np.tile(np.arange(N) > 1, n); mira = r_[:, None] + r_[None]; ajeno = (de[:, None] != de[None]) & libre[:, None] & libre[None]
    raices = X[:, 0].copy()
    for _ in range(140):
        c = (X[:, 1:] - X[:, :-1] - D * paso_l) * .30; X[:, :-1] += c; X[:, 1:] -= c
        P = X.reshape(-1, 3); v = P[:, None] - P[None]; l = np.linalg.norm(v, axis=2) + 1e-6; P += (np.where(ajeno, np.maximum(0, mira * .96 - l) / l, 0)[..., None] * v).sum(1) * .30
        for i in np.flatnonzero(libre):
            p = V(P[i]); q, m, _, d = arbol.find_nearest(p); s = r_[i] + (.055 if p.z < ZH + .08 else .006)  # sobre los hombros hay manto y broche
            if (p - q).dot(m) < s and d < .12: P[i] = q + m * s
            if p.y < CR.y - .02 and abs(P[i, 0]) < (b := .088 + r_[i]) and P[i, 2] < ZO + .055: P[i, 0] = math.copysign(b, P[i, 0])  # la cara, despejada
        X[:, 0] = raices
    return X
arriba_ = lambda p: V((0, -.25, 1)) + (p - CR).normalized() * .8  # el lomo, hacia fuera y hacia arriba, para no enseñar el vientre
for i, (Q, (*_, r, _, _)) in enumerate(zip(melena(), MELENA), 1):
    Q = [V(q) for q in Q]; b = f'sierpe{i}'; cadena(b, [Q[3], Q[14], Q[-1]], 'head'); w = lambda t, b=b: (lambda x, y: {'head': 1 - x, b + '_1': x * (1 - y), b + '_2': x * y})(paso(.12, .45, t), paso(.45, .75, t)); k = r / .0215
    L = sierpe('sierpe', Q, [r * .8, r, r, r * .96, r * .88, .0205 * k, .0205 * k], w, 36, 8, arriba_); poner_cabeza(L[-1] + (L[-1] - L[-3]).normalized() * .012, L[-1] - L[-4], arriba_(L[-1]), k, b + '_2', False)
# las que bordean la frente y las dos finas que enmarcan la cara, sin cabeza a la vista: puntos y grosor en píxeles
for pts, r in (([(306, 172, 212), (290, 158, 214), (268, 158, 222), (244, 174, 238), (226, 204, 262), (218, 244, 292), (226, 280, 320)], 14), ([(300, 166, 214), (318, 156, 214), (338, 158, 222), (360, 176, 240), (376, 206, 264), (382, 246, 294), (374, 280, 320)], 14),
    ([(280, 150, 246), (255, 172, 240), (238, 200, 244), (222, 232, 250), (234, 262, 254), (218, 292, 260), (226, 318, 264), (240, 326, 262)], 11), ([(325, 160, 246), (352, 185, 246), (362, 215, 262), (352, 248, 276), (362, 280, 286), (354, 310, 292), (368, 338, 300)], 10)):
    r *= PX; sierpe('sierpe', [en_vista(*p) for p in pts], [r * .85, r, r, r, r * .95, r * .8, r * .12], cabeza, 28, 8, arriba_)
concha('casquete', 'raiz', lambda g: ZO + (.064 if abs(g) < 42 else mezcla(.064, -.060, paso(42, 74, abs(g)))), .006)

# --- la víbora que lanza en el ataque: estirada bajo el suelo, con un hueso cada poco. El juego la esconde y la mueve (src/batalla/serpientes.ts)
NV, LV = 14, 1.7; sitio_v = lambda t: V((mezcla(LV / 2, -LV / 2, t), 0, -.7))
activar(rig); bpy.ops.object.mode_set(mode='EDIT'); inv = rig.matrix_world.inverted()
for i in range(NV): b = rig.data.edit_bones.new(f'vibora_{i + 1}'); b.head, b.tail = inv @ sitio_v(i / (NV - 1)), inv @ (sitio_v(i / (NV - 1)) - V((.06, 0, 0))); b.parent = rig.data.edit_bones['root'] if 'root' in rig.data.edit_bones else None
bpy.ops.object.mode_set(mode='OBJECT')
def peso_v(t): x = min(NV - 1.001, t * (NV - 1)); i = int(x); return {f'vibora_{i + 1}': 1 - x + i, f'vibora_{i + 2}': x - i}
sierpe('vibora', [tuple(sitio_v(i / 8)) for i in range(9)], [.005, .020, .032, .040, .043, .042, .038, .033, .030, .022], peso_v, 52, 12, lambda p: V((0, 0, 1)))
poner_cabeza(sitio_v(1), (-1, 0, 0), (0, 0, 1), 1.5, f'vibora_{NV}', True)

quitar(cuerpo, lambda p: zv(1335) < p.z < escote(p.x / PX, p.y) - .028 and por_brazo(p) < -.08 or p.z > ZO + .085)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
