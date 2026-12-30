# Lo que comparten los generales estadounidenses de Diego (Eisenhower y MacArthur): piezas cosidas sobre la ropa, pantalón recto, zapatos de cordones, gorra de plato con el gran sello, canas y la Colt de bolsillo.
from ropero import *
from mathutils import noise
ORO, PLATA, CUERO = 'oro_e', 'plata_e', 'visera_e'
material(CUERO, 'cuero', (.034, .011, .006), (.110, .036, .020), rug=(.24, .36)); material('zapato_e', 'cuero', (.044, .013, .006), (.150, .046, .020), rug=(.22, .36)); material('suela_e', 'cuero', (.022, .010, .006), (.065, .030, .018))
material(ORO, 'metal', (.44, .23, .045), (.92, .58, .16)); material(PLATA, 'metal', (.46, .47, .50), (.90, .91, .94)); material('boton_e', 'metal', (.22, .14, .05), (.52, .37, .16)); material('cana_e', 'pelo', (.14, .135, .13), (.46, .44, .41)); material('hilo_e', 'tela', (.075, .056, .024), (.165, .125, .055)); material('raya_e', 'tela', (.20, .145, .098), (.37, .285, .205))
material('pavon_e', 'metal', (.075, .082, .100), (.215, .230, .270)); material('acero_e', 'metal', (.26, .27, .29), (.62, .63, .66)); material('cacha_e', 'madera', (.085, .026, .010), (.270, .100, .040))
PX = ZO / 620.5; alt = lambda y: (705 - y) * PX; ex = lambda x: (x - 259) * PX  # metros por píxel de la vista de frente: ojos en la fila 84,5, suelas en la 705 y centro en la columna 259
def linea(nombre, P, mat='hilo_e', r=.0012, peso=lana, cierra=False): return pesar(tubo(nombre, P, r, mat, cierra, 4), peso)
def vestir(prenda_):
    """La prenda sobre la que se cose lo que venga después."""
    global JA; JA = superficie(prenda_)[0]; return JA
en_f = lambda x, y, sep=.004, sup=None: ante(sup or JA, ex(x), alt(y), sep)  # de un píxel de la vista de frente a un punto sobre la ropa
en_t = lambda x, y, sep=.004, sup=None: ante(sup or JA, -ex(x), alt(y), sep, 1)
def parche(nombre, f, mat, nu=14, nv=12, alto=.006, canto=.12, g=None, peso=lana, donde=en_f, sup=None):
    """Trozo de tela cosido encima: f(u, v) da el píxel de la vista; los cantos bajan hasta la prenda."""
    def q(u, v): k = min(1, min(u, 1 - u, v, 1 - v) / canto); return donde(*f(u, v), alto * k ** .5 + (g(u, v) if g else 0) - .001, sup)
    return pesar(saca(rejilla(nombre, q, nu, nv, mat)), peso)
def frente(p): q, n = JA.find_nearest(p)[:2]; return n if n.dot(V((p.x, p.y, 0))) > 0 else -n
def boton(p, n, r=.0095, w=None): pesar(torno('boton', [(0, .0030), (r * .45, .0028), (r * .55, .0044), (r * .85, .0046), (r, .0026), (r, -.002)], 14, 'boton_e', mira(p, n)), w or fijo(p))

fuera_j = lambda a, z, arb: (lambda k: k[3] if k[0] else .14)(arb.ray_cast(V((0, 0, z)), V((math.sin(a), -math.cos(a), 0))))
lado = lambda s, a: 259 + s * a
def hombro_(x, y): return V((x, y, caer(x, y, .010, [JA])))
def cuello_vuelto_(mat):  # se alza por la nuca y cae en pico sobre las solapas
    NK = V((0, H['neck_01'].y, 0))
    def cuello(u, v):
        a = math.radians(mezcla(58, 302, u)); q = abs(math.pi - a) / math.pi  # 0 en la nuca
        d = V((math.sin(a), -math.cos(a), 0)); alza = mezcla(alt(117), alt(124), paso(.35, .68, q)); c = NK + V((0, 0, alza)); k = arbol.ray_cast(c, d); den = c + d * (min(.09, k[3] if k[0] else .06) + .017)
        fuera_ = hombro_(den.x + d.x * .040, den.y + d.y * (.044 + .012 * (1 - q))); fuera_.z = max(fuera_.z, alza - .048 - .014 * (1 - q)); return den.lerp(fuera_, v) + V((d.x * .5, d.y * .5, .8)) * .010 * math.sin(math.pi * v)
    o = rejilla('cuello', cuello, 60, 6, mat); grosor(o, .004); pesar(o, lambda p: {'spine_03': .8, 'neck_01': .2})
def cinturilla(y0, y1, mas=0):
    """Aro que ciñe el talle entre dos filas de la vista: f(u, v, separación)."""
    RB = [max(max(fuera_j(2 * math.pi * i / 72, alt(y), arbT) for y in (284, 290, 296, 302, 306)) + .018, fuera_j(2 * math.pi * i / 72, alt(284), JA) + .002) for i in range(72)]
    for _ in range(6): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
    rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1) + mas; return lambda u, v, m=0: (lambda a: cen(a, rb(a) + .004 * math.sin(math.pi * v) + m, alt(mezcla(y0, y1, v))))(2 * math.pi * u)

# --- pantalón recto, con raya, pinzas y vuelta
EJE = {l: (lambda z, l=l: (lambda h, k, t: h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t, min(1.1, (k.z - z) / (k.z - t.z))))(H['thigh_' + l], H['calf_' + l], H['foot_' + l])) for l in 'lr'}
def pantalon_recto(mat, dentro_, ancho_=1, z1=294):
    ancho = lambda y: interpola([(330, .0), (400, .100), (470, .099), (540, .097), (610, .097), (640, .100), (680, .095)], y)[0] * ancho_
    def caida(c, n):
        y = 705 - c.z / PX; l = 'l' if c.x > 0 else 'r'; q = c - EJE[l](c.z); q.z = 0; r = q.length; a = math.atan2(q.x * (1 if c.x > 0 else -1), -q.y); k = paso(345, 430, y)
        raya = .010 * math.exp(-((abs(a) if abs(a) < 1.6 else math.pi - abs(a)) / .16) ** 2)
        quiebra = .008 * math.exp(-((y - 628) / 9) ** 2) * max(0, math.cos(a)) - .006 * math.exp(-((y - 612) / 9) ** 2) * max(0, math.cos(a))
        dentro = max(0, -math.sin(a)); return max(0, ancho(y) * (1 - .10 * dentro * (1 - paso(470, 560, y))) - r - .012) * k + .010 * (1 - k) + (raya + quiebra) * k + .005 * noise.noise(V((c.x * 8, c.y * 8, c.z * 13))) * k
    prenda('pantalon', mat, alt(676), alt(z1), .012, -9, (.085, .10), 9, caida); o = bpy.data.objects['pantalon']; PA = superficie('pantalon')[0]; wpa = como(o); teñir(o, dentro_, lambda p: abs(p.x) < .075 and p.z > alt(520))
    for l, s in (('l', 1), ('r', -1)):
        P = []
        for y in range(310, 664, 6):  # la raya sigue el canto de la pernera
            c = EJE[l](alt(y)); x = mezcla(s * 32 * PX, c.x, paso(310, 420, y)); k = PA.ray_cast(V((x, -.6, alt(y))), V((0, 1, 0)))
            if k[0]: P.append(k[0] + V((0, -.0003, 0)))
        linea('raya', suave(P, 2), 'raya_e', .0016, wpa)
        H_ = []
        for i in range(40): a = 2 * math.pi * i / 40; c = EJE[l](alt(658)); k = PA.ray_cast(c, V((math.sin(a), -math.cos(a), 0))); H_.append((k[0] or c) + V((math.sin(a), -math.cos(a), 0)) * .0004)
        linea('vuelta', suave(H_, 1, True), 'raya_e', .0014, wpa, True)
        linea('bolsillo_p', suave([k[0] for i in range(9) if (k := PA.ray_cast(V((s * .6, mezcla(-.055, .005, i / 8), alt(mezcla(308, 356, i / 8)))), V((-s, 0, 0))))[0]], 1), 'raya_e', .0020, wpa)
    return PA
def zapatos_cordones():  # con vira y tacón
    for l in 'lr':
        escarpe(l, 'zapato_e', 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
        for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.30, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.18, 1.30, paso(-.05, .02, v.co.y)) + .010))
        ES = superficie('escarpe_' + l)[0]; pie_ = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}; xc_ = sum(p.co.x for p in PI if p.co.y < -.12) / sum(p.co.y < -.12 for p in PI)
        sandalia(l, 'suela_e', False)
        for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.12, 1.24, paso(-.13, -.21, v.co.y)), v.co.y * 1.06 - .002, v.co.z + .010))
        yt = max(v.co.y for v in PI); yp = min(v.co.y for v in PI); bloque('tacon', 'suela_e', Matrix.Translation((H['foot_' + l].x, yt - .036, .004)), (.068, .070, .034), lambda p, l=l: {'foot_' + l: 1}, .006)
        cae = lambda x, y, h=.0010: (lambda k: k[0] + V((0, 0, h)) if k[0] else None)(ES.ray_cast(V((xc_ + x, y, .25)), V((0, 0, -1))))
        pesar(tubo('puntera', [q for x in range(-36, 37, 4) if (q := cae(x * .001, yp + .078 + .000010 * x * x))], .0016, 'suela_e', False, 4), pie_)
        for i in range(4): y_ = yp + .120 + .016 * i; pesar(tubo('cordon', [q for x in range(-18, 19, 4) if (q := cae(x * .001, y_ + .0003 * x * (-1) ** i, .0026))], .0026, 'suela_e', False, 5), pie_)

# --- gorra de plato: cada aro es una elipse inclinada (fila y columna del centro en la vista de perfil, semiejes y caída hacia atrás)
YP = lambda x: CR.y + (x - 243) * PX
def gorra(ARO, tela, banda):
    def aro_(k, u, m=0):
        xc, yc, rx, ry, cae = [tramo([a[i] for a in ARO], k / (len(ARO) - 1)) for i in range(5)]; a = 2 * math.pi * u; dy = -(ry * PX + m) * math.cos(a); return V(((rx * PX + m) * math.sin(a), YP(xc) + dy, alt(yc) - cae * dy))
    cinta_ = lambda u, v, m=0: aro_(v, u, m)  # v: 0 abajo y 1 arriba
    o = rejilla('cinta_g', lambda u, v: cinta_(u, v, .001), 80, 8, banda, True); grosor(o, .004); pesar(o, cabeza)
    o = rejilla('plato', lambda u, v: aro_(mezcla(1, 7, v), u) + V((0, 0, .0035 * noise.noise(V((math.sin(2 * math.pi * u) * 2, math.cos(2 * math.pi * u) * 2, v * 3))) * (v > .4))), 80, 30, tela, True); pesar(o, cabeza); GO = superficie('plato', 'cinta_g')
    pesar(tubo('vivo', [aro_(4, i / 80, .001) for i in range(80)], .0030, tela, True, 6), cabeza); pesar(tubo('vivo', [aro_(1, i / 80, .0015) for i in range(80)], .0022, tela, True, 6), cabeza)
    def visera_(u, v, m=0):
        a = math.radians(mezcla(-66, 66, u)); p = cinta_(a / (2 * math.pi), .03, .003); k = math.cos(a * 90 / 66) ** .75; d = V((math.sin(a) * .55, -1, 0)).normalized(); return p + d * (25 * PX * k * v) + V((0, 0, -9.5 * PX * k * v ** 1.5 + .006 * k * math.sin(math.pi * v) + m))
    o = rejilla('visera', visera_, 48, 10, CUERO); grosor(o, .0035); pesar(o, cabeza); pesar(tubo('visera_r', [visera_(i / 48, 1) for i in range(49)], .0030, CUERO, False, 6), cabeza); linea('visera_h', [visera_(mezcla(.05, .95, i / 48), .90, .0045) for i in range(49)], 'raya_e', .0010, cabeza)
    return cinta_, visera_, GO
def boton_gorra(p, d): pesar(torno('boton_g', [(0, .0062), (.006, .0056), (.0075, .0036), (.0100, .0048), (.0112, .0010), (.0112, -.003)], 18, ORO, mira(p, d)), cabeza)
def gran_sello(GO, baja=0):  # águila con las alas abiertas, escudo, gloria de estrellas, olivo y flechas
    nA = V((0, -1, .10)).normalized(); G = lambda x, y, h=0: (lambda P: min((k[0] for g in GO if (k := g.ray_cast(P, V((0, 1, 0))))[0]), key=lambda q: q.y, default=V((x * PX, YP(213), P.z))) + nA * h)(V((x * PX, -1, alt(y + baja)))); figura = lambda P, r, h, n='sello': pesar(tubo(n, [G(x, y, h) for x, y in P], max(r) if isinstance(r, list) else r, ORO, False, 6, r if isinstance(r, list) else None), cabeza)
    pesar(torno('gloria', [(0, .0070), (.0060, .0066), (.0085, .0050), (.0098, .0064), (.0118, .0040), (.0118, -.002)], 20, ORO, mira(G(0, 22.5, .002), nA)), cabeza)
    for i in range(6): a = i * math.pi / 3; esfera('gloria_e', G(1.9 * math.cos(a), 22.5 + 1.9 * math.sin(a), .0088), .0018, ORO, cabeza)
    esfera('aguila', G(0, 27.6, .009), .0056, ORO, cabeza, (.9, .8, 1.1)); pesar(tubo('pico', [G(-.4, 27.4, .012), G(-2.6, 28.2, .010)], .0024, ORO, False, 5, [.0026, .0008]), cabeza)
    pesar(saca(rejilla('escudo_a', lambda u, v: G((2 * u - 1) * 3.4 * (1 - .75 * paso(.6, 1, v)), mezcla(29.5, 37.5, v), .008 + .0035 * (1 - (2 * u - 1) ** 2)), 6, 8, ORO)), cabeza)
    for x in (-2, -.7, .7, 2): figura([(x, 32), (x * .9, 36)], .0010, .0118)
    for s in (1, -1):
        for i in range(6): t = i / 5; figura([(s * 3, 30.5 + .9 * i), (s * (5.5 + 2.2 * (1 - t)), 28.5 - 1.5 * (1 - t) + 1.2 * i), (s * (9.4 + 3.0 * (1 - t)), 18.5 + 2.3 * i)], [.0034, .0042, .0014], .006 + .0008 * (i % 2), 'ala')
        figura([(s * 2.2, 37), (s * 5.5, 38.5), (s * 9.5, 35)], [.0026, .0022, .0016], .006, 'pata')
        for i in range(4): x, y = (7.2 + .9 * i, 38 - 1.9 * i); figura([(s * x, y), (s * (x + (2.2 if i % 2 else -1.8)), y - 1.8)], [.0024, .0010], .007, 'olivo')
    for x in (-2.4, -1.2, 0, 1.2, 2.4): figura([(x * .5, 37), (x, 42.3 - .15 * x * x)], [.0024, .0030], .006, 'cola')
def canas(linea_):  # hasta dónde baja el pelo según el ángulo, sin tapar las orejas
    baja_ = lambda c: ZO + interpola(linea_, abs(math.degrees(math.atan2(c.x, CR.y - c.y))))[0]
    pesar(objeto('canas', trozo(lambda c: c.z > ZO - .09 and (abs(c.x) < CX + .002 or c.z > ZO + .03), [lambda c: baja_(c) - c.z], .0035, 2, None, 1), 'cana_e'), cabeza)
    for v in piezas[-1].data.vertices: q, n = arbol.find_nearest(v.co)[:2]; v.co = q + n * .0035

# --- Colt 1908 de bolsillo, medida sobre las fotos: en el puño derecho. animar.py la encoge mientras está en el bolsillo
def colt():
    Rm = .200 / 525; m = H['hand_r']; qd = agarre('r'); up = (qd.to_3x3() @ V((0, 0, 1))).normalized(); dr = (H['middle_01_r'] - m).normalized(); dr = (dr - up * dr.dot(up)).normalized(); lt = dr.cross(up); C0 = qd.translation; warm = lambda p: {'arma': 1}
    e = lambda x, y, z=0: C0 + dr * ((x - 138) * Rm + .004) + up * ((222 - y) * Rm) + lt * z  # píxeles de la foto de perfil
    def losa(nombre, P, g, mat, bisel=.0014):  # contorno plano con grueso
        bm = bmesh.new(); A, B = [[bm.verts.new(e(x, y, s * g)) for x, y in P] for s in (1, -1)]; bm.faces.new(A); bm.faces.new(B[::-1]); n = len(P)
        for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > .5], offset=bisel, segments=2, affect='EDGES'); return pesar(objeto(nombre, bm, mat, False), warm)
    losa('corredera', [(36, 84), (46, 58), (60, 40), (84, 28), (330, 26), (540, 36), (551, 44), (551, 84)], .0122, 'pavon_e', .0036); losa('bajo', [(438, 82), (551, 82), (549, 118), (440, 122)], .0100, 'pavon_e', .0030)
    losa('armazon', [(32, 84), (440, 84), (440, 122), (384, 124), (250, 128), (236, 206), (204, 326), (190, 364), (84, 360), (58, 336), (60, 300), (84, 176), (84, 136), (62, 118)], .0105, 'pavon_e', .0022)
    losa('ventana', [(258, 32), (346, 32), (346, 54), (270, 54)], .0126, 'acero_e', .0006); eC = Matrix.Translation(e(0, 58)) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(torno('canon', [(0, 500 * Rm), (15 * Rm, 500 * Rm), (15 * Rm, 560 * Rm), (12 * Rm, 563 * Rm), (8 * Rm, 563 * Rm), (8 * Rm, 545 * Rm), (0, 545 * Rm)], 16, 'acero_e', eC), warm)
    for s in (1, -1):
        for x in range(84, 180, 11): pesar(tubo('estria', [e(x, 40, s * .0122), e(x, 80, s * .0122)], .0010, 'pavon_e', False, 4), warm)
        P = [(120, 122), (190, 122), (212, 142), (210, 196), (178, 338), (164, 356), (84, 348), (68, 322), (98, 170)]; bm = bmesh.new(); A = [bm.verts.new(e(x, y, s * .0100)) for x, y in P]; B = [bm.verts.new(e(mezcla(x, 145, .10), mezcla(y, 238, .06), s * .0148)) for x, y in P]; n = len(P)
        for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); pesar(objeto('cacha', bm, 'cacha_e', False), warm)
        pesar(torno('medallon', [(0, .0020), (.0045, .0018), (.0058, .0024), (.0072, .0008), (.0072, -.001)], 14, 'acero_e', mira(e(158, 172, s * .0146), lt * s)), warm)
    pesar(tubo('guardamonte', [e(240, 118), e(236, 172), e(254, 200), (e(292, 208)), e(328, 194), e(350, 154), e(378, 120)], 7 * Rm, 'pavon_e', False, 8), warm); pesar(tubo('gatillo', [e(276, 124), e(268, 150), e(276, 186)], 6 * Rm, 'acero_e', False, 6), warm)
    losa('punto', [(506, 34), (532, 22), (538, 36)], .0016, 'pavon_e', .0003); losa('alza', [(92, 28), (100, 16), (116, 18), (122, 27)], .0045, 'pavon_e', .0006)
    sc['boca'] = [(563 - 138) * Rm + .004, (222 - 58) * Rm]
