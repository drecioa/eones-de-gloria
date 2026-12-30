# Viste a Ishtar según las vistas de Diego: vestido carmesí de un solo hombro con cenefa de estrellas, cinturón, brazaletes y brazales de oro, sandalias de tiras, corona de cuatro cuernos, melena ondulada, alas pardas que se abren en abanico y arco. El león es de leon.py.
from ropero import *
from PIL import Image, ImageDraw
PX = ZO / 643; YC = -.030  # metros por píxel de las vistas: los ojos en y=89, el suelo en 732 y el centro en x=258
zv = lambda y: (732 - y) * PX; xv = lambda x: (x - 258) * PX; grados = math.radians

# --- dibujos en blanco y negro que hornear.py tiñe: la cenefa de estrellas, la greca de la corona, los roleos, el león de los brazaletes y las barbas de la pluma
def lamina(nombre, w, h, pinta):
    im = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(im); pinta(d, lambda *p: [(x * w * 4, y * h * 4) for x, y in p], w * 4); im.resize((w, h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{nombre}.png')
def flor(d, x, y, r, n=8, hueco=.16, an=.17):
    for i in range(n):
        a = 2 * math.pi * i / n; u, m = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a)); P = [(t, an * math.sin(math.pi * min(1, (t - .1) * 1.05)) ** .8) for t in [hueco + .1 + (.9 - hueco) * k / 8 for k in range(9)]]
        d.polygon([(x + r * (u[0] * t + m[0] * k), y + r * (u[1] * t + m[1] * k)) for t, k in P + [(t, -k) for t, k in reversed(P)]], fill=255)
    d.ellipse((x - r * .15, y - r * .15, x + r * .15, y + r * .15), fill=255)
def cenefa_(d, q, w): flor(d, w * .5, w * .5, w * .34); [d.rectangle([*q((0, a))[0], *q((1, b))[0]], fill=255) for a, b in ((.0, .055), (.095, .125), (.875, .905), (.945, 1))]
def corona_(d, q, w):  # greca, flor, greca
    h = w / 4; [d.rectangle([*q((0, a))[0], *q((1, b))[0]], fill=255) for a, b in ((0, .10), (.90, 1))]; flor(d, w * .5, h * .5, h * .34); flor(d, 0, h * .5, h * .34); flor(d, w, h * .5, h * .34)
    for x in (.25, .75):
        for s in (1, -1): d.line(q(*[(x + s * a, .5 + s * b) for a, b in ((.0, -.0), (.0, .13), (.055, .13), (.055, -.13), (.0, -.13))]), fill=255, width=round(w * .013), joint='curve')
        d.line(q((x - .105, .24), (x + .105, .24), (x + .105, .76), (x - .105, .76), (x - .105, .24)), fill=255, width=round(w * .009))
def roleos_(d, q, w):
    for s in (1, -1):
        for x, y, r, g in ((.24, .62, .16, 1), (.38, .74, .10, -1), (.12, .80, .09, -1)):
            d.line(q(*[(.5 + s * (x + r * (1 - .8 * t) * math.cos(g * 7.5 * t + 1)), y + r * (1 - .8 * t) * math.sin(g * 7.5 * t + 1)) for t in [i / 40 for i in range(41)]]), fill=255, width=round(w * .024), joint='curve')
    for a, L in ((0, .36), (.55, .28), (-.55, .28), (1.05, .18), (-1.05, .18)): d.polygon([(w * (.5 + math.sin(a + k) * L * t), w * (.82 - math.cos(a + k) * L * t)) for t, k in ((.15, 0), (.6, .16), (1, 0), (.6, -.16))], fill=255)
def leon_(d, q, w):  # león que anda, de perfil
    e = lambda x, y, a, b: d.ellipse([*q((x - a, y - b))[0], *q((x + a, y + b))[0]], fill=255)
    e(.46, .50, .20, .13); e(.68, .42, .13, .18); e(.78, .37, .085, .09); d.polygon(q((.80, .34), (.89, .38), (.88, .44), (.78, .45)), fill=255)
    for x, dx in ((.30, -.05), (.38, .03), (.62, -.03), (.71, .05)): d.line(q((x, .52), (x + dx * .5, .68), (x + dx, .84), (x + dx + .04, .84)), fill=255, width=round(w * .045), joint='curve')
    d.line(q((.27, .46), (.18, .40), (.14, .28), (.20, .20)), fill=255, width=round(w * .022), joint='curve'); e(.21, .19, .03, .035)
def pluma_(d, q, w):  # u de lado a lado, v de la raíz a la punta; las barbas salen de la caña hacia la punta
    for s in (1, -1):
        for i in range(-6, 46): v = i / 40; d.line(q((.5, v), (.5 + s * .25, v + .075), (.5 + s * .5, v + .19)), fill=round(20 + 175 * max(0, min(1, v)) ** .7) if i % 5 else 0, width=round(w * .022), joint='curve')
    d.polygon(q((.46, 0), (.54, 0), (.51, 1), (.49, 1)), fill=255)
lamina('cenefa', 256, 256, cenefa_); lamina('greca', 512, 128, corona_); lamina('roleos', 256, 256, roleos_); lamina('leon', 256, 256, leon_); lamina('barbas', 128, 512, pluma_)
def estrella_(d, q, w): flor(d, w * .5, w * .5, w * .47, 8, .12, .15)
lamina('estrella', 256, 256, estrella_)

# --- materiales, con los colores de las vistas
ROJO = (.070, .0030, .0060), (.215, .0090, .0165)
material('pano_i', 'tela', *ROJO); material('cenefa_t', 'tela', (.105, .026, .010), (.21, .060, .020), dibujo='cenefa', tinta=(.70, .38, .080), realce=1.5, brillo=1)
OROS = (.42, .205, .040), (.86, .50, .125); HONDO = (.115, .056, .016), (.27, .140, .040); TINTA = (.90, .54, .15)
material('oro_i', 'metal', *OROS); material('oro_h', 'metal', *HONDO)
for n in ('cenefa', 'greca', 'roleos', 'leon', 'estrella'): material('oro_' + n, 'metal', *HONDO, dibujo=n, tinta=TINTA, realce=1.8)
material('gema', 'laca', (.12, .0015, .006), (.42, .006, .020), rugosidad=.16); material('pluma_i', 'tela', (.034, .013, .005), (.110, .046, .017), dibujo='barbas', tinta=(.44, .215, .085), realce=1.1, limpio=True); material('pluma_o', 'tela', (.020, .008, .003), (.070, .029, .011), dibujo='barbas', tinta=(.27, .125, .048), realce=1.1, limpio=True); material('puno_i', 'cuero', (.060, .006, .007), (.19, .022, .020)); material('suela_i', 'cuero', (.050, .022, .010), (.16, .078, .036))
ACABADO['piel'] = dict(valor=.76, sat=1.06, tinte=(1., .80, .60), labios=(.36, .050, .040), cubre=.85, sombra=(.36, .175, .110)); ACABADO['cejas'] = (.085, .052, .034); ACABADO['ojos'] = (.95, .62, .38); ACABADO['detalle'] = 1.5, ('cenefa_t', 'oro_greca', 'oro_cenefa', 'oro_leon', 'oro_roleos')
O_, P_ = 'oro_i', 'pano_i'

def pano(nombre, P, celda, peso, k=0, cierra=False):
    """Pieza por una malla de puntos P[u][v]. celda(i, j) da el material y, si lleva dibujo, la función que dice su sitio en él: (columna, fila) -> (x, y)."""
    nu, nv = len(P) - (not cierra), len(P[0]) - 1; bm = bmesh.new(); vs = [[bm.verts.new(p) for p in f] for f in P]; dat = []; nombres = []
    for i in range(nu):
        for j in range(nv):
            esq = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); f = bm.faces.new([vs[a % len(P)][b] for a, b in esq]); mat, s = celda(i, j)
            if mat not in nombres: nombres.append(mat)
            f.material_index = nombres.index(mat); dat += [s(*e) if s else (0, 0) for e in esq]
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o); piezas.append(o); [me.materials.append(sastre.MATS[m]) for m in nombres]; ca = me.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER')
    for c, (x, y) in zip(ca.data, dat): c.color = (x, 1 - y, 0, 1)
    for f in me.polygons: f.use_smooth = True
    if k: grosor(o, k)
    pesar(o, peso); return o
def largos(l): r = [0]; [r.append(r[-1] + (b - a).length) for a, b in zip(l, l[1:])]; return r

# --- el torso alisado, alrededor de su eje: sobre él se ajusta la tela
NA, NZ, Z0, Z1 = 180, 72, ZC - .10, ZH + .05
def tabla(arboles, tope=.30, n=4):
    T_ = [[min(tope, max([k[3] and .6 - k[3] for t in arboles if (k := t.ray_cast(V((0, YC, z)) + d * .6, -d))[0]], default=.06)) for z in [mezcla(Z0, Z1, j / NZ) for j in range(NZ + 1)]] for d in [cen(2 * math.pi * i / NA, 1, 0) for i in range(NA)]]; crudo = [[r - .004 for r in l] for l in T_]
    for _ in range(n): T_ = [[max(crudo[i][j], (T_[i - 1][j] + T_[(i + 1) % NA][j] + T_[i][max(0, j - 1)] + T_[i][min(NZ, j + 1)] + T_[i][j] * 2) / 6) for j in range(NZ + 1)] for i in range(NA)]
    return T_
def radio_en(T_, a, z): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (z - Z0) / (Z1 - Z0); return mezcla(tramo(T_[i % NA], t), tramo(T_[(i + 1) % NA], t), x - i)
TT = tabla([arbT], .20, 10)

# --- corpiño de un hombro: los pliegues salen de su axila izquierda y barren el talle
SUBE = [(190, 148), (222, 150), (245, 161), (285, 176), (312, 190), (340, 196)]; SISA = [(140, 214), (165, 214), (190, 209), (215, 205), (240, 200), (252, 150)]
pico = lambda f: (1 - abs(math.sin(f))) ** .8  # lomo redondo y valle hondo, como cae la tela gruesa
def doblez(x, y, de=(312, 176), n=24):  # abanico de pliegues desde un punto de la vista
    dx, dy = de[0] - x, y - de[1]; g = math.atan2(dy, dx); return pico(n * g + .25 * math.sin(3 * g + .02 * dx)) * paso(8, 60, math.hypot(dx, dy))
def realce_(c, m):
    x, y = c.x / PX + 258, 732 - c.z / PX; f = .015 * doblez(x, y) if c.y < 0 else .012 * doblez(x, y, (305, 170)); return .001 + f
prenda('corpino', P_, zv(292), ZN + .05, .007, 1.2, (.050, .06), 8, realce_); o = bpy.data.objects['corpino']; bm = bmesh.new(); bm.from_mesh(o.data)
for v in bm.verts:
    if v.co.z < zv(172) and abs(v.co.x) < .16:
        a = math.atan2(v.co.x, -(v.co.y - YC)); r = math.hypot(v.co.x, v.co.y - YC); m = radio_en(TT, a, v.co.z) + .006 + realce_(v.co, 0)
        if m > r: v.co += (cen(a, m, v.co.z, YC) - v.co) * paso(zv(172), zv(190), v.co.z)
fuera_c = lambda c: max((por_brazo(c) + .10) * .3 if c.x > 0 else -1, c.z - zv(interpola(SUBE, c.x / PX + 258)[0]), interpola(SISA, 732 - c.z / PX)[0] * PX - c.x - 258 * PX if c.z > zv(252) else -1)
cortar(bm, fuera_c); vivos = set(); pila = [max((v for v in bm.verts), key=lambda v: -abs(v.co.z - zv(270)) - abs(v.co.x))]
while pila:
    v = pila.pop()
    if v not in vivos: vivos.add(v); pila += [e.other_vert(v) for e in v.link_edges]
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in vivos], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002); LZ = bordes(bm); bm.to_mesh(o.data); bm.free(); pesar(o, pesos_cuerpo); CO = superficie('corpino')
for l in LZ:
    if max(p.z for p in l) > zv(230): pesar(tubo('ribete', suave(l, 4, True), .0038, P_, True, 6), pesos_cuerpo)
LADO = 22 * PX  # ancho de la cenefa
def franja(nombre, pts, ancho, sups, peso, alza=.008, cierra=False, mat='cenefa_t', canto=.0026, n=None):
    """Cenefa que se posa en una superficie, con un cordón de oro en cada canto."""
    L_ = largos(pts + pts[:1] if cierra else pts); n = n or max(6, round(L_[-1] / .012)); N_ = max(1, round(L_[-1] / ancho)); P = []; pp = pts + pts[:1] if cierra else pts
    for i in range(n + (not cierra)):
        d = L_[-1] * i / n; k = max(0, min(len(L_) - 2, next((k for k in range(len(L_) - 1) if L_[k + 1] >= d), len(L_) - 2))); P.append(pp[k].lerp(pp[k + 1], (d - L_[k]) / max(1e-6, L_[k + 1] - L_[k])))
    M = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % len(P)] - P[i - 1]) if cierra else P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]; q, m = cerca(sups, p, lambda q: V((0, YC, q.z))); l = t.cross(m).normalized(); f = []
        for k in range(5): c = q + l * ancho * (k / 4 - .5); q2, m2 = cerca(sups, c, lambda q: V((0, YC, q.z))); f.append(q2 + m2 * alza if (q2 - c).length < .03 else c + m * alza)
        M.append(f)
    for _ in range(3): M = [[(M[i - 1 if i or cierra else 0][k] + M[i][k] * 2 + M[(i + 1) % len(M) if cierra else min(len(M) - 1, i + 1)][k]) / 4 for k in range(5)] for i in range(len(M))]
    pano(nombre, M, lambda i, j: (mat, lambda a, b: (a / n * N_, b / 4)), peso, .0025, cierra)
    for k in (0, 4): pesar(tubo(nombre + '_r', [f[k] for f in M], canto, O_, cierra, 5), peso)
fr = lambda x, y, cara=-1: ante(CO[0], xv(x), zv(y), .001, cara)
hombro_ = lambda x: [(k[0] if k[0] else V((xv(x), -.03, ZH))) for y in (-.050, -.025, 0., .025, .050) for k in [CO[0].ray_cast(V((xv(x), y, ZN + .15)), V((0, 0, -1)))]]
vuelta_ = [fr(x, y) for x, y in ((222, 163), (235, 169), (250, 176), (266, 183), (282, 188), (296, 193))]; lado_ = [V((0, YC, zv(y))) + cen(grados(g), (CO[0].ray_cast(V((0, YC, zv(y))) + cen(grados(g), .5, 0), -cen(grados(g), 1, 0))[3] and .5 - CO[0].ray_cast(V((0, YC, zv(y))) + cen(grados(g), .5, 0), -cen(grados(g), 1, 0))[3]) or .15, 0) for g, y in ((70, 199), (90, 202), (112, 202))]
atras_ = [fr(x, y, 1) for x, y in ((300, 198), (285, 191), (268, 184), (250, 176), (236, 168), (224, 160))]
franja('tirante', suave(vuelta_ + lado_ + atras_ + hombro_(219)[::-1], 2, True), LADO * .82, CO, pesos_cuerpo, cierra=True)
franja('banda', suave([fr(x, y) for x, y in ((210, 236), (214, 222), (222, 210), (233, 201), (247, 194), (262, 189), (278, 187), (294, 189), (303, 192))], 1), LADO, CO, pesos_cuerpo, .014)
EC = superficie('corpino', 'tirante'); pb = min((ante(t, xv(221), zv(158), .004) for t in EC), key=lambda p: p.y); medalla_d = V((-.18, -1, .55))
def cabujon(p, d, rx, ry, peso, alto=.45, oro=1.35, sube=V((0, 0, 1))):
    """Gema facetada en su engaste de oro."""
    d = V(d).normalized(); x = sube.cross(d).normalized(); M = Matrix((x, d.cross(x), d)).transposed().to_4x4(); M.translation = p; r_ = min(rx, ry)
    o = rejilla('gema', lambda u, v: M @ V((rx * (k := (1, .92, .62, 0)[round(v * 3)]) * math.cos(2 * math.pi * u + v * 1.2), ry * k * math.sin(2 * math.pi * u + v * 1.2), r_ * alto * (0, .55, .95, 1.)[round(v * 3)] + .002)), 12, 3, 'gema', True); pesar(o, peso)
    for c in o.data.polygons: c.use_smooth = False
    for e, r in ((1.10, .13), (oro, .10)): pesar(tubo('engaste', [M @ V((rx * e * math.cos(a), ry * e * math.sin(a), r_ * .12)) for a in [2 * math.pi * i / 28 for i in range(28)]], r_ * r * 1.3, O_, True, 6), peso)
    pesar(rejilla('engaste', lambda u, v: M @ V((rx * mezcla(1.05, oro, v) * math.cos(2 * math.pi * u), ry * mezcla(1.05, oro, v) * math.sin(2 * math.pi * u), r_ * .10)), 28, 1, 'oro_h', True), peso); return M
cabujon(pb, medalla_d, .024, .017, lambda p: {'spine_03': .7, 'clavicle_r': .3})

# --- falda cruzada: una sola tela que nace en el centro, rodea su cadera derecha y la espalda y acaba bajo sí misma por delante
NU, NB, NC, NJ = 280, 4, 4, 62; ZF0 = zv(283)
BAJO = [(-368, 620), (-360, 630), (-350, 645), (-338, 660), (-318, 676), (-295, 684), (-265, 684), (-225, 676), (-180, 672), (-130, 668), (-105, 664), (-92, 652), (-80, 632), (-68, 610), (-56, 592), (-45, 570), (-34, 548), (-24, 524), (-15, 498), (-8, 474), (0, 452), (8, 438), (15, 430)]
G_ = [mezcla(15, 3, i / NB) for i in range(NB)] + [mezcla(3, -368, i / (NU - NB)) for i in range(NU - NB + 1)]
PI = BVHTree.FromPolygons([v.co.copy() for v in base.vertices], [tuple(p.vertices) for p in base.polygons if p.center.z < ZC + .05 and abs(p.center.x) < .27])
bajo_y = lambda g: interpola(BAJO, g)[0]
def caida(i):
    a = 2 * math.pi * i / NA; r0 = radio_en(TT, a, ZF0) + .006; r1 = 1 / math.hypot(math.sin(a) / .258, math.cos(a) / .170); l = []
    for j in range(41): z = mezcla(ZF0, zv(690), j / 40); l.append(max(mezcla(r0, r1, (j / 40) ** 1.05), radio_en(TT, a, z) + .009 if z > Z0 else 0, (.75 - k[3] + .032 if (k := PI.ray_cast(V((0, YC, z)) + cen(a, .75, 0), -cen(a, 1, 0)))[0] and z > zv(655) else 0), l[-1] if l else 0))
    return l
CAE = [caida(i) for i in range(NA)]
for _ in range(6): CAE = [[(CAE[i - 1][j] + CAE[i][j] * 2 + CAE[(i + 1) % NA][j]) / 4 for j in range(41)] for i in range(NA)]
def en_falda(a, z, s=0): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (ZF0 - z) / (ZF0 - zv(690)); return cen(a, mezcla(tramo(CAE[i % NA], t), tramo(CAE[(i + 1) % NA], t), x - i) + s, z, YC)
ARCO = [0]; [ARCO.append(ARCO[-1] + math.hypot((g1 - g0) * 1.45, bajo_y(g1) - bajo_y(g0))) for g0, g1 in zip(G_, G_[1:])]  # recorrido del bajo, en píxeles
def falda_(i, j):
    g = G_[i]; yb = bajo_y(g); gi, gd = G_[max(0, i - 1)], G_[min(NU, i + 1)]; an = min(46, 22 * math.hypot(1, (bajo_y(gd) - bajo_y(gi)) / max(.5, (gi - gd) * 1.45))); y = mezcla(283, yb - an, (j / (NJ - NC)) ** .95) if j <= NJ - NC else mezcla(yb - an, yb, (j - NJ + NC) / NC)
    cruza = paso(-100, -78, g); X = 82 * math.sin(grados(max(-90, min(90, g)))); t = (y - 283) / 400
    dx, dy = 20 - X, y - 262; f = math.atan2(dx, dy); fan = pico(21 * f + .7 * math.sin(4 * f) + .006 * dy) - .4; n = grados(g); plom = pico(17 * n / 2 + .5 * math.sin(3 * n) + 1.1 * t) - .4
    h = (mezcla(mezcla(.012, .028, t ** .7) * plom, mezcla(.018, .036, min(1, t * 2)) * fan, cruza)) * paso(283, 330, y) + .008 * t * math.sin(5 * n + 1)
    b = paso(yb - 120, yb, y); fa = ARCO[i] / 62 * 2 * math.pi; vuela = paso(-108, -70, g) * paso(9, -8, g)  # el canto suelto cae en ondas
    h = h * (1 - .75 * b * vuela) + b * vuela * .024 * math.sin(fa); lat = b * vuela * 6.5 * math.cos(fa); liso = paso(1, 6, g); h *= 1 - .9 * liso
    h += .020 * paso(-40, 0, g) + .004 * liso - .008 * paso(-335, -352, g); return en_falda(grados(g + lat), zv(y), h)
F_ = [[falda_(i, j) for j in range(NJ + 1)] for i in range(NU + 1)]; Q_ = max(1, round(ARCO[-1] / 22))
def celda(i, j):
    if j >= NJ - NC: return 'cenefa_t', lambda a, b: (ARCO[a] / ARCO[-1] * Q_, (b - NJ + NC) / NC)
    if i < NB: return 'cenefa_t', lambda a, b: ((732 - F_[a][b].z / PX) / 20, a / NB)
    return P_, None
pano('falda', F_, celda, tronco); FA = superficie('falda')
for L_ in ([F_[i][NJ] for i in range(NU + 1)], [F_[i][NJ - NC] for i in range(NB, NU + 1)]): pesar(tubo('falda_r', L_, .0030, O_, False, 5), tronco)

# --- cinturón de estrellas con el disco y las cinco lenguas
YB0, YB1 = 262, 287; TB = tabla([*CO, *FA], .30, 3); bp = lambda g, y, s=0: cen(grados(g), max(radio_en(TB, grados(g), zv(q)) for q in (YB0 + 2, 274, YB1 - 2)) + .004 + s, zv(y), YC)
CI = [[bp(4 * i, mezcla(YB0, YB1, j / 4), .003 * math.sin(math.pi * j / 4)) for j in range(5)] for i in range(90)]
for _ in range(3): CI = [[(CI[i - 1][j] + CI[i][j] * 2 + CI[(i + 1) % 90][j]) / 4 for j in range(5)] for i in range(90)]
pano('cinto', CI, lambda i, j: ('oro_cenefa', lambda a, b: (a / 90 * 14, b / 4)), tronco, .003, True); [pesar(tubo('cinto_r', [f[k] for f in CI], .0050, O_, True, 7), tronco) for k in (0, 4)]
pd = CI[0][2] + V((0, -.010, 0)); R_ = 22.5 * PX; en_disco = lambda p: {'pelvis': .5, 'spine_01': .5}
def ochavada(M, r, peso):
    """Estrella de ocho puntas facetadas, la de Ishtar."""
    for i in range(8):
        a = math.pi * i / 4; d_ = V((math.cos(a), math.sin(a), 0)); l = V((-d_.y, d_.x, 0)); malla('punta', [M @ q for q in (d_ * r * .16 + V((0, 0, .012)), d_ * r * .36 + l * r * .13 + V((0, 0, .006)), d_ * r * .72 + V((0, 0, .007)), d_ * r * .36 - l * r * .13 + V((0, 0, .006)), d_ * r * .36 + V((0, 0, .014)))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], O_, peso)
def plato(p, d, r, peso, gema=.17):
    """Disco de oro con la estrella de ocho puntas en relieve y una gema en el centro."""
    M = mira(p, d); pesar(torno('disco', [(r * .74, .006), (r * .80, .010), (r * .90, .010), (r, .003), (r, -.006), (0, -.006)], 36, O_, M), peso)
    pano('disco_e', [[M @ V((r * .76 * v / 3 * math.cos(a), r * .76 * v / 3 * math.sin(a), .004 + .004 * (1 - v / 3))) for v in range(4)] for a in [2 * math.pi * i / 32 for i in range(32)]], lambda i, j: ('oro_h', None), peso, 0, True)
    ochavada(M, r, peso)
    cabujon(M @ V((0, 0, .011)), M.to_3x3() @ V((0, 0, 1)), r * gema, r * gema, peso, .8, 1.3, V((0, .01, 1)))
plato(pd, (0, -1, .03), R_, en_disco)
for i, (x, y1, an) in enumerate(((-17, 320, 6), (-8.5, 330, 6), (0, 356, 8), (8.5, 330, 6), (17, 320, 6))):  # lenguas que cuelgan del disco
    z0_, z1_ = zv(292), zv(y1); y_ = min((h[0].y for z in (z0_, z1_, (z0_ + z1_) / 2) for dx in (-an / 2, 0, an / 2) if (h := FA[0].ray_cast(V(((x * 1.15 + dx) * PX, -.6, z)), V((0, 1, 0))))[0]), default=-.2) - .010 - .004 * (i == 2)
    M = Matrix.Translation(((x * 1.0) * PX, y_, z0_)) @ Matrix.Rotation(-math.atan2(x * .38 * PX, z0_ - z1_ + .01), 4, 'Y'); L = z0_ - z1_; w = lambda p: {'pelvis': 1}
    pano('lengua', [[M @ V(((u - .5) * an * PX * mezcla(.74, 1.25, v / 4), 0, -L * v / 4)) for v in range(5)] for u in (0, 1)], lambda i, j: ('oro_h', None), w, .004)
    for u in (-1, 1): pesar(tubo('lengua_r', [M @ V((u * .5 * an * PX * mezcla(.74, 1.25, v / 4), -.003, -L * v / 4)) for v in range(5)], .0022, O_, False, 5), w)
    for v in (.12, .30, .48, .66): caja('lengua_b', M @ Matrix.Translation((0, -.004, -L * v)), (an * PX * mezcla(.45, .85, v), .004, L * .07), O_, w, .0012)
    pesar(torno('lengua_p', [(0, .005), (an * PX * .34, .003), (an * PX * .40, -.002)], 8, O_, mira(M @ V((0, -.003, -L * .86)), (0, -1, 0))), w)

# --- brazaletes con el león y brazales de estrellas
for l, s in (('l', 1), ('r', -1)):
    for n_, h, c, t0, t1, d_, rep in (('brazalete', 'upperarm', 'lowerarm', .38, .72, 'oro_leon', 4), ('brazal', 'lowerarm', 'hand', .30, .94, 'oro_cenefa', 0)):
        w = lambda p, h=h, l=l: {f'{h}_{l}': 1}; S = cana(l, h, c, t0, t1, .007, lambda v, h=h: .003 * (1 - v) if h == 'lowerarm' else 0, 32, 10)
        if rep: pano(n_, [[S(i / 32, mezcla(.14, .86, j / 5)) for j in range(6)] for i in range(32)], lambda i, j: (d_, lambda a, b: (a / 32 * rep, b / 5)), w, .003, True)
        else:  # tallo de estrellas a lo largo del antebrazo
            pano(n_, [[S(i / 32, mezcla(.08, .92, j / 8)) for j in range(9)] for i in range(32)], lambda i, j: ('oro_h', None), w, .003, True)
            for k in range(4):
                for v, r in ((.30, .024), (.60, .019)) if k % 2 == 0 else ((.45, .022), (.76, .017)):
                    p = S(k / 4 + .02, v, .001); m = (S(k / 4 + .02, v, .02) - p).normalized(); ochavada(mira(p - m * .004, m), r * 1.35, w)
        for v, r in ((.02, .0062), (.12, .0036), (.88, .0036), (.98, .0062)): pesar(tubo(n_ + '_r', [S(i / 32, v, .0015) for i in range(32)], r, O_, True, 7), w)

# --- sandalias: suela, tiras del pie y cintas de oro cruzadas hasta la rodilla, con su disco
    sandalia(l, O_); so = bpy.data.objects[f'suela_{l}']; so.data.materials.clear(); so.data.materials.append(sastre.MATS['suela_i']); k_, t_ = H['calf_' + l], H['foot_' + l]
    def pierna(g, z, mas=.0035, s=s, k_=k_, t_=t_): f = max(0, min(1.1, (z - t_.z) / (k_.z - t_.z))); c_ = t_.lerp(k_, f); d_ = cen(grados(g), 1, 0); c_ = V((c_.x, c_.y, z)); h = arbol.ray_cast(c_, d_); return c_ + d_ * (min(.085, h[3] or .045) + mas)
    wp = lambda p, l=l: pesos_cuerpo(p)
    def cinta_p(f, n=28, an=.0115, nombre='cinta_p', mas=.0035): o = pano(nombre, [[pierna(f(i / n)[0], f(i / n)[1] + (j - .5) * an, mas) for j in range(2)] for i in range(n + 1)], lambda i, j: (O_, None), wp, .003)
    for z in (.105, .165)[:1 if s > 0 else 2]: cinta_p(lambda u: (360 * u, z), 24)
    if s > 0: continue  # la pierna izquierda va siempre bajo la falda y sus cintas la atravesarían
    for s_ in (1, -1): cinta_p(lambda u: (s_ * (180 + 1260 * u), mezcla(.165, k_.z - .085, u)), 110, .0105, mas=.0035 + .0012 * (s_ > 0))
    for z in (k_.z - .082, k_.z - .030): cinta_p(lambda u: (360 * u, z), 28, .015)
    plato(pierna(-s * 0, k_.z - .056, .004), (0, -1, .06), .037, lambda p, l=l: {'calf_' + l: 1}, .20)

# --- alas: un brazo de dos huesos y un abanico de plumas. Plegadas caen hasta media pantorrilla; animar.py las abre con «abre»
VARILLAS = (.22, .42, .58, .72, .86, 1.)  # dónde nace cada hueso del abanico, de la raíz (0) a la punta del ala (1)
for l, s in (('l', 1), ('r', -1)):
    AL = [V((s * .055, .118, zv(182))), V((s * .215, .190, zv(141))), V((s * .325, .180, zv(208)))]; cadena('ala' + l, AL, 'spine_03'); fondo = V((s * .22, 1, 0)).normalized()
    def borde(t, AL=AL): return suave([AL[0].lerp(AL[1], i / 8) for i in range(9)] + [AL[1].lerp(AL[2], i / 8) for i in range(1, 9)], 3)[round(max(0, min(1, t)) * 16)] if t in (0, 1) else (lambda B_, x: B_[int(x)].lerp(B_[int(x) + 1], x - int(x)))(CURVA, t * 16)
    CURVA = suave([AL[0].lerp(AL[1], i / 8) for i in range(9)] + [AL[1].lerp(AL[2], i / 8) for i in range(1, 9)], 3)
    for k, t in enumerate(VARILLAS): cadena(f'plumas{l}{k}', [borde(t), borde(t) - V((0, 0, .10))], f'ala{l}_{1 if t < .5 else 2}')
    def peso_a(t, l=l):  # cada pluma gira entera
        N = [(0, f'ala{l}_1')] + [(v, f'plumas{l}{k}_1') for k, v in enumerate(VARILLAS)]
        for (a, x), (b, y) in zip(N, N[1:]):
            if t <= b: q = max(0, (t - a) / (b - a)); return {x: 1 - q, y: q}
        return {N[-1][1]: 1}
    hacia = lambda t, s=s: V((s * interpola([(0, -.05), (.5, -.05), (.8, -.12), (1, -.12)], t)[0], -.05, -1)).normalized()
    def pena(t, baja, L, ancho, cara, alza, comba=.05, l=l, s=s):
        """Pluma con la caña marcada: nace en el borde del ala, «baja» metros más abajo, por la cara de atrás (1) o la de delante (-1)."""
        d = hacia(t); n = fondo * cara; b = borde(t) + d * baja + n * alza; lat = d.cross(n).normalized(); k = random.uniform(.94, 1.05); mat = random.choice(('pluma_i', 'pluma_i', 'pluma_o')); lad = random.uniform(-.07, .07); w = peso_a(t); d = (d + lat * lad).normalized()
        def f(i, j): v = j / 6; u = i - 1; an = ancho * (.50 + .50 * paso(0, .30, v)) * (max(0, 1 - max(0, (v - .45) / .55) ** 1.9) ** .9 + .02); return b + d * L * k * (v if u == 0 else v * .985 + .004) + lat * u * an + n * (comba * L * math.sin(math.pi * min(1, v * .9 + .1)) * .5 + (.007 * ancho / .04 if u == 0 else 0) - .02 * L * v * v)
        pano('pluma', [[f(i, j) for j in range(7)] for i in range(3)], lambda i, j: (mat, lambda a, b_: (a / 2, b_ / 6)), lambda p: w)
    LARGO = [(0, .50), (.25, .78), (.45, 1.04), (.60, 1.08), (.78, .92), (1, .62)]
    for i in range(17): t = i / 16; pena(t, .03, interpola(LARGO, t)[0], .056, 1, -.012 + .0016 * (i % 3) - .0006 * i)
    for cara, FL in ((1, ((.19, .48, .054, 11), (.11, .33, .049, 12), (.060, .21, .042, 13), (.022, .14, .034, 14), (-.016, .10, .028, 15))), (-1, ((.12, .42, .054, 11), (.055, .24, .046, 12), (.0, .14, .036, 13)))):
        for f_, (baja, L, an, n) in enumerate(FL):
            for i in range(n): t = (i + .5 * (f_ % 2)) / (n - .5); pena(min(1, t), baja, L * mezcla(.72, 1, math.sin(math.pi * min(1, .15 + t * .75))), an, cara, .008 + .009 * f_ + .0015 * (i % 2), .07)
    pesar(tubo('ala_h', [borde(i / 16) for i in range(17)], .03, 'pluma_i', False, 8, [.030 - .013 * (i / 16) for i in range(17)]), lambda p, AL=AL, l=l: (lambda q: {f'ala{l}_1': 1 - q, f'ala{l}_2': q})(paso(-.05, .05, (abs(p.x) - abs(AL[1].x)))))

# --- melena: guedejas que nacen de la raya, cubren las sienes y caen ondeando por la espalda, por encima de las alas
MECHA = (.034, .0125, .0060); yo = CR.y + .012
ANCHO_P = [(50, .088), (75, .094), (100, .126), (135, .166), (170, .186), (205, .174), (240, .128), (275, .085), (300, .05)]; FONDO_P = [(50, .108), (75, .125), (100, .162), (135, .218), (170, .268), (205, .288), (240, .295), (300, .290)]
def en_mata(a, y, capa_, lat=0, rad=0):  # punto del contorno de la melena a una altura de las vistas
    w, b = interpola(ANCHO_P, y)[0] * (1 - .20 * capa_) + rad, interpola(FONDO_P, y)[0] * (1 - .17 * capa_) + rad; c = -math.cos(a); return V((w * math.sin(a), yo + (b * c if c > 0 else mezcla(.045, -.030, paso(72, 118, y)) * c), zv(y))) + V((math.cos(a), math.sin(a), 0)) * lat
def guedeja(a, capa_, r, fin_y, tono, fase, onda, LA=7):
    s = 1 if math.sin(a) >= 0 else -1; q = (abs((a if s > 0 else 2 * math.pi - a)) - 1.0) / (math.pi - 1.0); e = grados(mezcla(48, 128, q ** .8)); d0 = V((s * .10, -math.cos(e), math.sin(e))).normalized(); a1 = grados(mezcla(66, 180, q)); d1 = V((s * math.sin(a1), -math.cos(a1), .10)).normalized(); P = []
    for i in range(9):
        t = i / 8; d = d0.lerp(d1, t).normalized(); P.append(CR + V((d.x * CX, d.y * CY, d.z * CZ)) + d * (mezcla(.008, .020, paso(0, .8, t)) - .008 * capa_))
    y0 = 96; pr = en_mata(a, y0, capa_); P = [p.lerp(pr, paso(.70, 1.5, i / 8)) for i, p in enumerate(P)]; n = max(6, round((fin_y - y0) / 7)); c = 0
    for i in range(n + 1):
        y = mezcla(y0, fin_y, i / n); c = (y - y0) * PX * 2 * math.pi / onda + fase; k = paso(y0 - 4, y0 + 45, y); P.append(en_mata(a, y, capa_, .029 * k * math.sin(c), .018 * k * math.cos(c)))
    P = suave(P, 1) if LA > 5 else P; m = len(P); bm = bmesh.new(); aros = []; col = []
    for i, p in enumerate(P):
        t = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); f = (p - V((0, yo, p.z))) if i > 6 else (p - CR); f = (f - t * f.dot(t)).normalized(); la = t.cross(f); x = i / (m - 1); g = r * (.60 + .40 * paso(0, .25, x)) * (1 - (.93 if LA > 4 else .75) * paso(.72, 1, x)); aros.append([])
        for j in range(LA): b = 2 * math.pi * j / LA; h = 1 + .16 * (j % 2); aros[-1].append(bm.verts.new(p + la * math.cos(b) * g * 1.25 * h + f * math.sin(b) * g * .80 * h)); luz = (.52 + .40 * max(0, math.sin(b))) * (1.28 if j % 2 else .84) * (.80 + .20 * math.cos(c * 0 + i * .9 + fase)); col.append(tuple(min(1, v * tono * luz * 1.7) for v in MECHA) + (1,))
    for A, B in zip(aros, aros[1:]): [bm.faces.new((A[j], A[(j + 1) % LA], B[(j + 1) % LA], B[j])) for j in range(LA)]
    bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); o = objeto('crin_melena', bm, 'crin'); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for c_, v in zip(ca.data, col): c_.color = v
    pesar(o, w_pelo)
ZP0, ZP1 = zv(125), zv(292); COLS = [[en_mata(math.pi + (c - 1) * .55, mezcla(125, 292, f / 5), .5) for f in range(6)] for c in range(3)]
for c, ps in enumerate(COLS): cadena(f'capa{c + 1}', [V((p.x if c != 1 else 0, p.y, p.z)) for p in ps], 'spine_03')
def w_pelo(p):  # la física de capa.ts mece las tres filas de huesos
    k = paso(zv(150), zv(112), p.z); x = max(0, min(1.9999, 1 - p.x / .115 if True else 0)); c = int(x); v = max(0, min(4.9999, (ZP0 - p.z) / (ZP0 - ZP1) * 5)); i = int(v); g = v - i; w = {'head': k}
    for cc, q in ((c, 1 - x + c), (c + 1, x - c)):
        cc = 2 - cc if COLS[0][0].x < 0 else cc
        for n, z in (('spine_03' if i == 0 else f'capa{cc + 1}_{i}', 1 - g), (f'capa{cc + 1}_{i + 1}', g)): w[n] = w.get(n, 0) + q * z * (1 - k)
    return w
random.seed(11); u_ = random.uniform
for capa_, n, r in ((0, 31, .0170), (.55, 26, .019), (1.25, 18, .022)):
    for i in range(n):
        a = mezcla(1.12, 2 * math.pi - 1.12, (i + .5 * (capa_ > 0) * (i < n - 1)) / (n - 1)); q = 1 - abs(a - math.pi) / (math.pi - 1.12); guedeja(a, capa_, r * u_(.80, 1.10) * mezcla(.72, 1, paso(0, .5, q)), mezcla(200, 288, paso(0, .75, q)) - 26 * (capa_ > 1) + u_(-9, 9), u_(.75, 1.2) * (1 - .25 * min(1, capa_)), 1.5 * math.sin(3 * a) + u_(-.9, .9), u_(.085, .125), 5 if capa_ else 7)
for i in range(96): a = u_(1.6, 2 * math.pi - 1.6); guedeja(a, u_(-.10, .02), u_(.0070, .0095), mezcla(196, 292, paso(0, .75, 1 - abs(a - math.pi) / (math.pi - 1.12))) + u_(-22, 8), u_(1.1, 1.7), 1.5 * math.sin(3 * a) + u_(-1.2, 1.2), u_(.080, .125), 4)  # hebras sueltas
concha('casquete', 'puno_i', lambda g: ZO + (.072 if abs(g) < 40 else mezcla(.072, -.085, paso(62, 100, abs(g)))), .005); bpy.data.objects['casquete'].data.materials.clear(); material('raiz_i', 'pelo', (.010, .005, .003), (.030, .015, .009)); bpy.data.objects['casquete'].data.materials.append(sastre.MATS['raiz_i'])

# --- corona: aro de greca y flores, dos picos de roleos, la gema y los cuatro cuernos
ZK, AK = ZO + .058, .040; yk = CR.y + .010; RKX, RKY = .100, (yk - ante(arbol, 0, ZK + .010, .012).y)
def aro_k(a, t, s=0): return V(((RKX + s) * math.sin(a), yk - (RKY + s) * math.cos(a), ZK + t + .010 * (1 - math.cos(a)) / 2))
pano('corona', [[aro_k(2 * math.pi * i / 72, AK * j / 3, .001) for j in range(4)] for i in range(72)], lambda i, j: ('oro_greca', lambda a, b: (a / 72 * 5 + .5, b / 3)), cabeza, .004, True)
for t in (0, AK): pesar(tubo('corona_r', [aro_k(2 * math.pi * i / 72, t, .003) for i in range(72)], .0042, O_, True, 6), cabeza)
for a0, alto, ab in ((0, .048, 50), (math.pi, .034, 46)):
    pk = lambda u, a0=a0, alto=alto, ab=ab: (a0 + grados(ab) * u, alto * (1 - abs(u)) ** 1.35 + .002)
    pano('pico', [[aro_k(pk(i / 12 - 1)[0], AK + pk(i / 12 - 1)[1] * j / 4, .002 + .004 * j / 4) for j in range(5)] for i in range(25)], lambda i, j: ('oro_roleos', lambda a, b: (a / 24, 1 - b / 4 * max(.05, 1 - abs(a / 12 - 1)))), cabeza, .004); pesar(tubo('pico_r', [aro_k(pk(i / 12 - 1)[0], AK + pk(i / 12 - 1)[1], .005) for i in range(25)], .0036, O_, False, 6), cabeza)
cabujon(aro_k(0, AK * .62, .006), (0, -1, .08), .0165, .027, cabeza, .75, 1.36)
for i, g in ((0, 0), (1, 16), (-1, -16)): caja('palma', Matrix.Translation(aro_k(0, -.014, .006)) @ Matrix.Rotation(grados(g), 4, 'Y') @ Matrix.Translation((0, -.002 * (i == 0), -.002)), (.0065, .004, .026), O_, cabeza, .0014)
def cuerno(pts, r0):
    P = suave([V([curva_(pts, i / 30, k) for k in range(3)]) for i in range(31)], 2); pesar(tubo('cuerno', P, r0, O_, False, 12, [r0 * (1 - (i / 30) ** 1.5) ** .85 * (1 + .035 * (i % 4 == 0) - .03 * (i % 4 == 2)) + .0008 for i in range(31)]), cabeza)
def curva_(pts, t, k):  # pasa por todos los puntos sin quebrarse
    x = min(.99999, t) * (len(pts) - 1); i = int(x); f = x - i; a, b, c, d = (pts[max(0, min(len(pts) - 1, i + j))][k] for j in (-1, 0, 1, 2)); return (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) / 2
for s in (1, -1):
    cuerno([(s * x, yk + y, ZK + AK + z) for x, y, z in ((.040, -.078, -.012), (.066, -.064, .008), (.088, -.050, .036), (.092, -.042, .064), (.080, -.042, .088), (.058, -.050, .108))], .0215)
    cuerno([(s * x, yk + y, ZK + AK + z) for x, y, z in ((.082, .030, -.024), (.108, .044, -.010), (.132, .054, .018), (.138, .050, .048), (.128, .034, .080))], .0165)
    # pendientes: el disco y sus tres tiras
    ps = V((s * (CX + .012), CR.y - .012, ZO - .062)); k = arbol.ray_cast(V((s * .2, CR.y - .006, ZO - .050)), V((-s, 0, 0)))[0]; ps.x = (k.x if k else ps.x) + s * .010; w = cabeza
    pesar(torno('pendiente', [(0, .004), (.0145, .003), (.0160, 0), (.0145, -.003), (0, -.004)], 18, 'oro_h', mira(ps - V((0, 0, .018)), (s * .5, -1, 0))), w); pesar(tubo('pendiente_r', [ps - V((0, 0, .018)) + (V((1, s * .5, 0)).normalized() * math.cos(a) + V((0, 0, 1)) * math.sin(a)) * .0155 for a in [2 * math.pi * i / 18 for i in range(18)]], .0026, O_, True, 5), w); esfera('pendiente_c', ps - V((0, 0, .018)), .0068, O_, w); esfera('pendiente_g', ps + V((0, 0, .003)), .0048, O_, w)
    for i in (-1, 0, 1): caja('tira_p', Matrix.Translation(ps + V((i * .0085, s * i * .004, -.047 - .005 * (i == 0)))), (.0062, .004, .030 + .008 * (i == 0)), O_, w, .0012)

# --- arco de palas anchas con flores, cuerda de oro. Las palas y la cuerda llevan huesos para tensarlo; la flecha es de luz y la pone el juego
q = agarre('l'); ej = (q.to_3x3() @ V((0, 0, 1))).normalized(); fr = (H['middle_01_l'] - H['hand_l']).normalized(); fr = (fr - ej * fr.dot(ej)).normalized(); lat = ej.cross(fr); C0 = q.translation; K_ = .00150
DENTRO = [(287, 262), (296, 240), (302, 205), (298, 165), (286, 124), (264, 88), (236, 63), (208, 48)]; FUERA = [(321, 262), (333, 238), (361, 213), (353, 170), (334, 124), (299, 80), (254, 52), (212, 37)]; en_arma = lambda p: {'arma': 1}
vis = lambda x, y, g=0: C0 + fr * (x - 304) * K_ + ej * (330 - y) * K_ + lat * g
perfil = [(0, -.095), (.021, -.095), (.024, -.088), (.017, -.080)] + [(.0165 + .0022 * abs(math.sin(math.pi * i / 4)), -.078 + .156 * i / 32) for i in range(33)] + [(.017, .080), (.024, .088), (.021, .095), (0, .095)]
o = torno('puno', perfil, 14, 'puno_i', q); teñir(o, O_, lambda p: abs((q.inverted() @ p).z) > .079); pesar(o, en_arma)
for s, h in ((1, 'arco_a'), (-1, 'arco_b')):
    w = lambda p, h=h, s=s: {h: (k := paso(.13, .20, (p - C0).dot(ej) * s)), 'arma': 1 - k}; A_, B_ = [[V([curva_([(*p, 0) for p in L_], i / 28, k) for k in range(2)]) for i in range(29)] for L_ in (DENTRO, FUERA)]; pt = lambda p, g=0, s=s: vis(p.x, 330 - (330 - p.y) * s, g)
    pano('pala', [[pt(A_[i], g) if u == 0 else pt(B_[i], g) if u == 1 else pt(A_[i].lerp(B_[i], u), g * .8) for u, g in ((0, .007), (.3, .010), (.7, .010), (1, .007), (1, -.007), (.7, -.010), (.3, -.010), (0, -.007))] for i in range(29)], lambda i, j: ('puno_i', None), w)
    for L_, r in ((A_, .0095), (B_, .0095)): pesar(tubo('pala_r', [pt(p) for p in L_], r, O_, False, 8, [r * (1 - .35 * paso(.6, 1, i / 28)) for i in range(29)]), w)
    pesar(tubo('voluta', [pt(V((210 - 9 * math.cos(a) * (1 - .1 * a), 40 - 9 * math.sin(a) * (1 - .1 * a)))) for a in [-1.8 + 4.6 * i / 12 for i in range(13)]], .0070, O_, False, 7), w)
    for t, r in ((.36, .030), (.53, .026), (.68, .019)):
        for c in (1, -1): p = A_[round(t * 28)].lerp(B_[round(t * 28)], .5); ochavada(mira(pt(p, c * .0075), lat * c), r, w)
    ALTO, HONDO_ = 288 * K_, 101 * K_; m_, e_ = C0 - fr * HONDO_, C0 - fr * HONDO_ + ej * s * ALTO; g = (m_ - e_).normalized(); x = g.orthogonal().normalized(); y = g.cross(x)  # media cuerda: solo tiene vértices en las puntas, así siempre queda recta
    pesar(rejilla('cuerda', lambda u, v: (e_ if v < .5 else m_) + (x * math.cos(2 * math.pi * u) + y * math.sin(2 * math.pi * u)) * .0026, 6, 1, O_, True), lambda p, h=h: {'cuerda' if (p - m_).length < .02 else h: 1})
sc['arco'] = [*C0, *ej, *fr, ALTO, HONDO_]; sc['flecha'] = [*(H['hand_r'] + V((0, 0, -.05))), 0, 0, 1]

fin(.1, False, tapa=lambda p: (zv(470) if p.x < .03 else .135) < p.z < ZC + .02 and abs(p.x) < .34, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
