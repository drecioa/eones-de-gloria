# Viste al Barón Rojo según las vistas de Diego: abrigo de cuero con esclavina y solapas de piel, guerrera gris, Pour le Mérite, bufanda roja, breeches, botas altas y gorro de vuelo. En la izquierda lleva el mapa enrollado; las gafas van en su hueso, para calárselas.
from ropero import *
from mathutils import noise
CU, CO, GR, ORO, FORRO, ROJO = 'abrigo_b', 'canto_b', 'gris_b', 'oro_b', 'piel_b', 'bufanda_b'
material(CU, 'cuero', (.030, .010, .005), (.112, .040, .020), rug=(.34, .54)); material(CO, 'cuero', (.085, .030, .012), (.215, .088, .040)); material('bota_b', 'cuero', (.026, .009, .005), (.100, .036, .019), rug=(.26, .42)); material('suela_b', 'cuero', (.016, .008, .005), (.055, .026, .017)); material('guante_b', 'cuero', (.022, .009, .006), (.082, .031, .019)); material('gorro_b', 'cuero', (.024, .008, .004), (.092, .031, .016), rug=(.36, .56))
material(GR, 'tela', (.040, .040, .037), (.088, .087, .080)); material('calzon_b', 'tela', (.052, .053, .047), (.122, .122, .109)); material('calzon_i', 'tela', (.052, .053, .047), (.122, .122, .109), limpio=True)  # entrepierna: los muslos se tocan en reposo y el horneado la dejaría negra
material(ORO, 'metal', (.40, .22, .050), (.86, .55, .17)); material(FORRO, 'pelo', (.170, .106, .056), (.320, .210, .118)); material(ROJO, 'tela', (.225, .010, .009), (.47, .024, .020)); material('vivo_b', 'tela', (.26, .016, .014), (.46, .034, .028)); material('blanco_b', 'tela', (.48, .46, .42), (.74, .71, .65)); material('cinta_b', 'tela', (.010, .020, .090), (.024, .050, .205))
material('esmalte_b', 'laca', (.010, .075, .27), (.022, .17, .52), rugosidad=.22); material('cristal_b', 'laca', (.012, .014, .016), (.060, .068, .074), rugosidad=.12); material('papel_b', 'tela', (.36, .22, .085), (.62, .43, .205)); material('tinta_b', 'tela', (.17, .085, .032), (.27, .145, .060))
ACABADO['piel'] = dict(valor=.93, sat=1.06, tinte=(1., .89, .79)); ACABADO['cejas'] = (1.5, 1.15, .85); ACABADO['ojos'] = (.62, .74, .86); random.seed(11)
PX = ZO / 644; alt = lambda y: (718 - y) * PX; ex = lambda x: (x - 258) * PX  # metros por píxel de la vista de frente: ojos en la fila 74, suelas en la 718 y centro en la columna 258
def linea(nombre, P, mat=CO, r=.0016, peso=lana, cierra=False): return pesar(tubo(nombre, P, r, mat, cierra, 5), peso)
arrugas = lambda c, k=1: noise.noise(V((c.x * 13, c.y * 9, c.z * 24))) * k
def malla_lisa(nombre, P, mat, peso, veces=3, g=0, cierra=False, tras=lambda p: p):
    """Paño por una malla de puntos P[i][j], alisado sin mover el borde."""
    n, m = len(P), len(P[0])
    for _ in range(veces): P = [[P[i][j] if not cierra and i in (0, n - 1) else (P[i - 1][j] + P[(i + 1) % n][j] + 2 * P[i][j]) / 4 for j in range(m)] for i in range(n)]
    P = [[tras(p) for p in f_] for f_ in P]; o = saca(rejilla(nombre, lambda u, v: P[round(u * (n if cierra else n - 1)) % n][round(v * (m - 1))], n if cierra else n - 1, m - 1, mat, cierra))
    if g: grosor(o, g)
    pesar(o, peso); return P

# --- abrigo: cuerpo y mangas, holgado y con arrugas en los codos
def holgura(c, n):
    y = 718 - c.z / PX; b = por_brazo(c)
    if b < .15: return .014 * paso(165, 215, y) * (1 - paso(262, 280, y)) + .004 * arrugas(c)
    return (.012 * paso(.05, .5, b) + .008 * arrugas(c) * (1 + 1.5 * math.exp(-((b - 1) / .3) ** 2)) + .006 * math.exp(-((b - 1) / .4) ** 2)) * (1 - paso(1.22, 1.40, b)) - .006 * paso(1.30, 1.44, b)
prenda('abrigo', CU, alt(298), ZN + .006, .020, 1.62, (.062, .050), 9, holgura); JA = superficie('abrigo')[0]
AB = [(120, 30), (160, 26), (200, 15), (243, 1)]; abre = lambda z: interpola(AB, 718 - z / PX)[0] * PX if z > alt(243) else -1  # lo que deja ver de la guerrera: fila y media anchura
divisa('abrigo', GR, lambda x, z: z > alt(244) and abs(x) < abre(z) + .012)
en_f = lambda x, y, sep=.004, sup=None: ante(sup or JA, ex(x), alt(y), sep)  # de un píxel de la vista de frente a un punto sobre la ropa
def frente(p, sup=None): q, n = (sup or JA).find_nearest(p)[:2]; return n if n.dot(V((p.x, p.y, 0))) > 0 else -n
def boton(p, n, w, r=.0135): pesar(torno('boton', [(0, .0085), (r * .45, .0080), (r * .72, .0056), (r * .80, .0062), (r, .0040), (r, -.002)], 16, ORO, mira(p, n)), w)
for x, y in ((221, 227), (296, 227), (228, 259), (289, 259)): p = en_f(x, y, .002); boton(p, frente(p), fijo(p))
linea('cierre', [en_f(mezcla(258, 238, i / 10), mezcla(246, 280, i / 10), .003) for i in range(11)], CO, .0030)
for s in (1, -1): linea('costado', [en_f(258 + s * mezcla(47, 42, i / 10), mezcla(200, 278, i / 10), .001) for i in range(11)]); linea('canesu', [en_f(258 + s * x, 191 + .05 * (x - 50), .001) for x in range(50, 84, 4)])

# --- breeches de lana, abullonados sobre la bota
def vuelo(c, n):
    y = 718 - c.z / PX; fu = max(0, n.x * (1 if c.x > 0 else -1)); k = paso(470, 490, y) * (1 - paso(528, 538, y)); return .024 * math.exp(-((y - 456) / 44) ** 2) * fu ** 1.4 + .022 * math.exp(-((y - 478) / 34) ** 2) + k * (.006 * math.sin((c.z + .3 * abs(c.x) * (1 if c.y < 0 else -1)) * 105 + 30 * c.y) + .012 * noise.noise(V((c.x * 9, c.y * 9, c.z * 24)))) + .006 * noise.noise(c * 13)
prenda('breeches', 'calzon_b', alt(552), alt(292), .013, -9, (.085, .10), 7, vuelo); o = bpy.data.objects['breeches']; BR = superficie('breeches')[0]; teñir(o, 'calzon_i', lambda p: abs(p.x) < .085)

# Una sola capa, como la esclavina: con grosor, al aligerar el modelo asomaba el revés, oscuro, a trozos.
# --- faldones: del cinto a medio muslo, cruzados por delante y abiertos por detrás
fuera_j = lambda a, z, arb: (lambda k: k[3] if k[0] else .14)(arb.ray_cast(V((0, 0, z)), V((math.sin(a), -math.cos(a), 0))))
RB = [max(fuera_j(2 * math.pi * i / 72, alt(y), JA) for y in (268, 276, 284, 292)) for i in range(72)]
for _ in range(6): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1)
def muslos(a, z):  # hasta dónde llegan los breeches en esa dirección
    d = V((math.sin(a), -math.cos(a), 0)); k = BR.ray_cast(V((0, 0, z)) + d * .6, -d); return .6 - k[3] if k[0] else 0
MU = [[muslos(2 * math.pi * i / 72, alt(mezcla(300, 446, j / 8))) for j in range(9)] for i in range(72)]
for _ in range(4): MU = [[max(MU[i][j], (MU[i - 1][j] + MU[i][j] + MU[(i + 1) % 72][j]) / 3) for j in range(9)] for i in range(72)]
CRUCE = -.10  # dónde monta el delantero izquierdo sobre el derecho, en radianes
def falda(u, v, m=0):
    a = CRUCE + 2 * math.pi * u; c, s = math.cos(a), math.sin(a); abajo = 1 / math.sqrt((s / .238) ** 2 + (c / .180) ** 2)
    r = max(mezcla(rb(a) + .003, abajo, v ** .92), max(tramo([f[j] for f in MU] + [MU[0][j]], (a / (2 * math.pi)) % 1) for j in range(min(8, int(v * 8)) + 1)) + .012) + .006 * v * noise.noise(V((c * 2.4, s * 2.4, v * 1.3))) + .0045 * v * math.sin(7 * a + .8) - .008 * v * math.exp(-((abs((a % (2 * math.pi)) - math.pi)) / .10) ** 2)
    return cen(a, r + m + (.008 * (1 - paso(0, .10, u)) + .001) * paso(0, .2, v), mezcla(alt(291), alt(442 + 4 * c), v))
o = rejilla('faldones', lambda u, v: falda(u, v), 120, 18, CU); pesar(o, tronco); FA = superficie('faldones')[0]
linea('bajo', [falda(i / 120, .995, .006) for i in range(121)], CO, .0036, tronco); linea('bajo_h', [falda(i / 120, .955, .0092) for i in range(121)], CO, .0011, tronco)
linea('canto', [falda(.001, i / 18, .008) for i in range(19)], CO, .0034, tronco); linea('canto_h', [falda(.014, i / 18, .0100) for i in range(19)], CO, .0011, tronco); linea('raja', [falda(.516, i / 14, .008) for i in range(15)], CO, .0036, tronco)
for x in (244, 285):
    for y in (305, 335): p = en_f(x, y, .001, FA); boton(p, frente(p, FA), fijo(p, tronco))
def en_fa(g, y, m): return falda(((math.radians(g) - CRUCE) / (2 * math.pi)) % 1, (y - 291) / 151, m + .009)  # grados desde el frente y fila de la vista
for s in (1, -1):  # bolsillos de parche con su tapa
    def cosido(nombre, f, alto, nu, nv): pesar(saca(rejilla(nombre, lambda u, v: en_fa(*f(u, v), alto * min(1, min(u, 1 - u, v, 1 - v) / .10) ** .5 - .002), nu, nv, CU)), tronco)
    B = lambda u, v: (s * mezcla(30, 69, u), mezcla(326, 393 - 7 * max(0, abs(2 * u - 1) - .72) / .28, v)); cosido('bolsillo', B, .010, 16, 12)
    linea('bolsillo_h', [en_fa(*B(a, b), .0085) for a, b in [(.05, i / 10) for i in range(1, 10)] + [(.05 + .90 * i / 10, .95) for i in range(11)] + [(.95, 1 - i / 10) for i in range(1, 10)]], CO, .0022, tronco)
    T_ = lambda u, v: (s * mezcla(27, 72, u), mezcla(313, 332 + 8 * (1 - abs(2 * u - 1)) ** .8, v)); cosido('tapa', T_, .018, 16, 6)
    linea('tapa_h', [en_fa(*T_(a, b), .0165) for a, b in [(.04, i / 6) for i in range(1, 6)] + [(.04 + .92 * i / 12, .93) for i in range(13)] + [(.96, 1 - i / 6) for i in range(1, 6)]], CO, .0024, tronco)
    p = en_fa(s * 49.5, 332, .017); boton(p, V((p.x, p.y, 0)).normalized(), fijo(p, tronco), .0110)

# --- cinto con su hebilla grande
def cinto(u, v, m=0): a = 2 * math.pi * u; w = 2 * v - 1; return cen(a, rb(a) + .014 + .003 * (1 - w * w) + m, alt(289) + w * 11.5 * PX)
o = rejilla('cinto', cinto, 96, 6, CU, True); grosor(o, .008); pesar(o, tronco)
for v in (.06, .94): linea('cinto_h', [cinto(i / 96, v, .008) for i in range(96)], CO, .0022, tronco, True)
marco_h(cinto(.008, .5, .013), V((0, -1, 0)), V((1, 0, 0)), .025, .035, ORO, fijo(cinto(0, .5), tronco), .0060)
for a in (33, -33, 100, -100, 180): pesar(rejilla('trabilla', lambda u, v: cinto(a / 360 + (u - .5) * .018, mezcla(-.10, 1.10, v), .0125 - .008 * (v in (0, 1))), 3, 8, CU), tronco)
for x in range(30, 80, 9): pesar(torno('ojal', [(0, .0006), (.0022, .0008), (.0036, .0004), (.0036, -.001)], 10, ORO, mira(cinto(x / 720, .5, .0082), cen(math.radians(x / 2), 1, 0))), tronco)

# --- esclavina: cae de la nuca a media espalda, cubre los hombros hasta medio brazo y se pierde bajo las solapas
CE = V((0, H['upperarm_l'].y, alt(168))); MU_, NE = 112, 16
def dir_e(i, j):  # desde el centro del pecho: la baja más por la espalda que por los brazos
    a = math.radians(mezcla(46, 314, i / MU_)); e = math.radians(mezcla(64, mezcla(-33, -15, abs(math.sin(a)) ** 3), j / NE)); return V((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
RE = [[(lambda k: min(.36, .8 - k[3]) if k[0] else .15)(JA.ray_cast(CE + dir_e(i, j) * .8, -dir_e(i, j))) + mezcla(.002, .022, paso(0, .10, min(i, MU_ - i) / MU_)) for j in range(NE + 1)] for i in range(MU_ + 1)]; BE = [f_[:] for f_ in RE]
for _ in range(14): RE = [[max(BE[i][j], (RE[max(0, i - 1)][j] + RE[min(MU_, i + 1)][j] + RE[i][max(0, j - 1)] + RE[i][min(NE, j + 1)]) / 4) for j in range(NE + 1)] for i in range(MU_ + 1)]
escl = lambda i, j, m=0: CE + dir_e(i, j) * (RE[i][j] + m + .004 * (j / NE) ** 2 * math.sin(i * .55))
def wes(p):  # pesos de alrededor: el paño no se rompe en la axila
    r = {}
    for q in [p] + [p + V(d) * .05 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]:
        for h, x in pesos_cuerpo(q).items(): r[h] = r.get(h, 0) + x / 7
    return dict(sorted(r.items(), key=lambda x: -x[1])[:4])
o = saca(rejilla('esclavina', lambda u, v: escl(round(u * MU_), round(v * NE)), MU_, NE, CU)); pesar(o, wes); ES = superficie('esclavina')[0]
bajo_e = lambda p: (p - CE).length > .05 and ES.ray_cast(p, (p - CE).normalized(), .07)[0]
quitar(bpy.data.objects['abrigo'], lambda p: bajo_e(p) and bajo_e(p - V((0, 0, .035))))  # el abrigo no asoma por la esclavina al bajar los brazos
linea('esclavina_r', [escl(i, NE, .001) for i in range(MU_ + 1)], CO, .0040, wes); linea('esclavina_h', [escl(i, NE - 1, .0032) for i in range(MU_ + 1)], CO, .0012, wes)
PRENDAS = [JA, ES]
sobre = lambda x, y, sep: V((x, y, caer(x, y, sep, PRENDAS)))
for s in (1, -1): linea('hombro_h', [sobre(s * x * .001, -.012, .002) for x in range(105, 200, 8)], CO, .0024, wes)

# --- cuello de la guerrera, con su vivo, y la Pour le Mérite
def collarin(u, v, m=0):
    a = 2 * math.pi * u; c = H['neck_01'].lerp(H['head'], .5); q = .5 - .5 * math.cos(a); z = mezcla(alt(142), interpola([(0, alt(124)), (.5, alt(114)), (1, alt(106))], q)[0], v); d = V((math.sin(a), -math.cos(a), 0)); c = V((0, mezcla(H['neck_01'].y, H['head'].y, .35), z)); k = arbol.ray_cast(c, d)
    return c + d * (min(.085, k[3] if k[0] else .06) + .009 + .003 * (1 - v) + m)
wcu = en('neck_01', 'spine_03'); o = rejilla('collarin', collarin, 64, 6, GR, True); grosor(o, .004); pesar(o, wcu)
linea('collarin_b', [collarin(i / 64, 1.05, .001) for i in range(64)], 'blanco_b', .0034, wcu, True)
for s in (1, -1): linea('collarin_r', [collarin(s * mezcla(.012, .45, i / 30), .84, .0045) for i in range(31)], 'vivo_b', .0030, wcu); linea('collarin_r', [collarin(s * .012, mezcla(.84, 0, i / 8), .0045) for i in range(9)], 'vivo_b', .0030, wcu)
for s in (1, -1): pesar(saca(rejilla('cinta', lambda u, v: en_f(mezcla(258 + s * 25, 258 + s * 1.5, v) + s * (u - .5) * 5, mezcla(151, 171, v) + (u - .5) * 5, .009 if 0 < u < 1 else .005), 3, 10, 'cinta_b')), lana)
for s in (1, -1):
    for u in (0, 1): linea('cinta_o', [en_f(mezcla(258 + s * 25, 258 + s * 1.5, i / 10) + s * (u - .5) * 5, mezcla(151, 171, i / 10) + (u - .5) * 5, .0075) for i in range(11)], ORO, .0011)
pm = en_f(258, 188, .016); nm = V((0, -1, .12)).normalized(); wm = fijo(pm); EM = Matrix((V((1, 0, 0)), nm.cross(V((1, 0, 0))), nm)).transposed().to_4x4(); EM.translation = pm
def maltesa(r, k0=.13, k1=.40, muesca=.20): return [(math.cos(t) * a - math.sin(t) * b, math.sin(t) * a + math.cos(t) * b) for t in [i * math.pi / 2 for i in range(4)] for a, b in ((r * k0, -r * k0), (r, -r * k1), (r * (1 - muesca), 0), (r, r * k1))]
extruye('cruz', maltesa(.0365), EM, .0040, ORO, wm, .0009); extruye('cruz_e', maltesa(.0305, .10, .33, .16), EM @ Matrix.Translation((0, 0, .0036)), .0026, 'esmalte_b', wm, .0006); pesar(torno('cruz_c', [(0, .0105), (.004, .0098), (.0065, .0072), (.0065, .003)], 14, ORO, EM), wm)
for i in range(4): t = math.pi / 4 + i * math.pi / 2; pesar(tubo('aguila', [EM @ V((r * math.cos(t), r * math.sin(t), .003)) for r in (.006, .014, .021)], .0030, ORO, False, 6, [.0024, .0036, .0008]), wm)
pc = en_f(258, 172.5, .018); pesar(tubo('corona', [pc + V((.0125 * math.cos(t), -.004 * math.sin(t), -.006)) for t in [i * math.pi / 8 for i in range(16)]], .0030, ORO, True, 6), wm)
for x in (-1, -.5, 0, .5, 1): pesar(tubo('corona_p', [pc + V((x * .0115, 0, -.006)), pc + V((x * .0160, -.003, .004)), pc + V((x * .0060, -.002, .013))], .0026, ORO, False, 6), wm)
esfera('corona_b', pc + V((0, -.002, .0165)), .0046, ORO, wm)

# --- piel: solapas anchas y cuello vuelto, con el pelo en mechones cortos
PELO = []; COL = (.262, .165, .089)
def mechar(f, n, abajo, largo_=.017):
    for _ in range(n):
        u, v = random.random(), random.random(); p, q, r = f(u, v), f(min(1, u + .02), v), f(u, min(1, v + .02)); m = (q - p).cross(r - p)
        if m.length < 1e-9: continue
        m.normalize(); m = m if m.dot(V((p.x, p.y, .06))) > 0 else -m; PELO.append((p - m * .002, m * .30 + abajo(p) + V([random.uniform(-.28, .28) for _ in range(3)]), largo_ * random.uniform(.7, 1.25)))
for s in (1, -1):
    den, fue = [(27, 146), (25, 165), (15, 203), (1, 246)], [(74, 164), (71, 178), (46, 208), (4, 249)]; f = lambda u, v: (lambda a, b: (258 + s * mezcla(a[0], b[0], u), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v))
    S = lambda u, v: en_f(*f(u, v), .004 + .026 * (min(1, min(u, 1 - u) / .28, min(v, 1 - v) / .16)) ** .5 * mezcla(1, .7, v)); pesar(saca(rejilla('solapa', S, 12, 26, FORRO)), lana); mechar(S, 640, lambda p: V((s * .45, 0, -.8)))
NK = V((0, H['neck_01'].y, 0))
def cuello(u, v):
    a = math.radians(mezcla(33, 327, u)); q = 1 - abs(math.pi - a) / math.radians(147); d = V((math.sin(a), -math.cos(a), 0))  # q: 0 en las puntas, 1 en la nuca
    alza = mezcla(alt(146), alt(97), paso(0, .62, q)); c = NK + V((0, 0, min(alza, alt(118)))); k = arbol.ray_cast(c, d); den = c + d * (min(.090, k[3] if k[0] else .06) + .024 + .006 * q); den.z = alza
    ancho = mezcla(.092, .078, q); fue = den + d * ancho; fue.z = max(caer(fue.x, fue.y, .010, PRENDAS), alza - .112) if q > .16 else mezcla(en_f(258 + (1 if fue.x > 0 else -1) * 60, 163).z, caer(fue.x, fue.y, .010, PRENDAS), q / .16)
    if q < .16: fue.y = mezcla(ante(JA, fue.x, fue.z, .010).y, fue.y, q / .16)
    t = max(0, (v - .12) / .88); p = den.lerp(fue, t); b = math.sin(math.pi * min(1, v * 1.02)) ** .62; return p + V((d.x * .45, d.y * .45, .85)) * .034 * b * (.55 + .45 * min(1, q / .15)) - V((0, 0, .022)) * (1 - min(1, v / .12))
CUE = [[cuello(i / 72, j / 12) for j in range(13)] for i in range(73)]; CUE = malla_lisa('cuello', CUE, FORRO, lambda p: {'spine_03': .85, 'neck_01': .15}, 3); S = lambda u, v: CUE[min(72, int(u * 72))][min(12, int(v * 12))].lerp(CUE[min(72, int(u * 72) + 1)][min(12, int(v * 12) + 1)], .5)
mechar(S, 1900, lambda p: V((p.x, p.y - NK.y, 0)).normalized() * .55 + V((0, 0, -.65)), .019); pelaje('forro', [(p, d) for p, d, _ in PELO], COL, .017, lambda p: lana(p) if p.y < -.06 and p.z < alt(150) else {'spine_03': .85, 'neck_01': .15}, .0060, .003, .16); CL = superficie('cuello')[0]

# --- bufanda: rodea el cuello, cruza el pecho hacia el hombro izquierdo y cae por la espalda en dos cabos con huesos de capa
TODO = [JA, ES, CL, superficie('solapa')[0], *superficie(*[o.name for o in piezas if o.name.startswith('solapa.')])]
def fuera_f(x, y, sep): return V((ex(x), min(q[0].y for t in TODO if (q := t.ray_cast(V((ex(x), -.8, alt(y))), V((0, 1, 0))))[0]) - sep, alt(y)))
def fuera_t(x, y, sep): return V((ex(x), max(q[0].y for t in TODO if (q := t.ray_cast(V((ex(x), .8, alt(y))), V((0, -1, 0))))[0]) + sep, alt(y)))
def banda_b(nombre, PARES, n, folds, peso, alto=.012):
    P = []
    for i in range(n + 1):
        a, b = [V([curva_(PARES, i / n, k, j) for j in range(3)]) for k in (0, 1)]; f_ = []
        for j in range(13):
            v = j / 12; p = a.lerp(b, v); eje = V((0, NK.y, p.z)); d = (p - eje).normalized(); m = max((k[3] for t in TODO if (k := t.ray_cast(eje, d))[0]), default=0); r = max((p - eje).length, m + .003) if p.z < alt(128) else (p - eje).length
            f_.append(eje + d * (r + alto * min(1, min(v, 1 - v) / .10) ** .5 + (.0055 + .006 * paso(.05, .14, p.x)) * math.sin(2 * math.pi * folds * v + 2.2 * i / n + .6)))
        P.append(f_)
    return malla_lisa(nombre, P, ROJO, peso, 2, .004, tras=encima)
def encima(p, sep=.007):  # por fuera de todo lo que haya debajo; a su derecha se mete bajo el cuello de piel
    if p.x < -.05: return p
    n = arbol.find_nearest(p); n = n[1] if n[1].dot(p - n[0]) > 0 else -n[1]; d = min((k[3] for t in TODO if (k := t.ray_cast(p + n * .10, -n))[0]), default=1); return p + n * max(0, .10 - d + sep)
def curva_(PARES, t, k, j):
    x = t * (len(PARES) - 1); i = min(len(PARES) - 2, int(x)); f = x - i; q = lambda n: PARES[max(0, min(len(PARES) - 1, n))][k][j]; a, b, c, d = q(i - 1), q(i), q(i + 1), q(i + 2)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
cu_ = lambda g, y, r: V((r * math.sin(math.radians(g)), NK.y - r * math.cos(math.radians(g)), alt(y)))  # punto alrededor del cuello
wbu = lambda p: wes(p) if abs(p.x) > .10 else {'neck_01': (k := .35 * paso(alt(150), alt(118), p.z)), **{h: x * (1 - k) for h, x in lana(p).items()}} if p.z < alt(118) else en('neck_01', 'spine_03')(p)
banda_b('bufanda_2', [(cu_(95, 112, .082), cu_(95, 128, .096)), (cu_(60, 117, .084), cu_(60, 140, .098)), (cu_(28, 130, .084), cu_(25, 150, .100)), (cu_(-10, 141, .088), cu_(-10, 154, .100))], 20, 1.5, wbu, .010)
banda_b('bufanda', [(cu_(-100, 112, .082), cu_(-100, 130, .096)), (cu_(-62, 116, .088), cu_(-60, 143, .104)), (cu_(-24, 131, .092), cu_(-20, 155, .110)), (fuera_f(272, 139, .004), fuera_f(276, 161, .004)), (fuera_f(300, 137, .004), fuera_f(306, 170, .004)), (fuera_f(318, 137, .004), fuera_f(332, 186, .004)), (V((ex(326), -.030, caer(ex(326), -.030, .006, TODO))), V((ex(354), -.060, alt(200)))), (V((ex(322), .040, caer(ex(322), .040, .006, TODO))), V((ex(346), .040, alt(178)))), (fuera_t(316, 138, .006), fuera_t(328, 160, .006)), (fuera_t(280, 134, .008), fuera_t(284, 152, .008)), (fuera_t(258, 133, .010), fuera_t(258, 150, .010))], 60, 2.5, wbu)
banda_b('bufanda_t', [(fuera_t(262, 134, .008), fuera_t(262, 148, .008)), (fuera_t(236, 134, .008), fuera_t(232, 150, .008)), (fuera_t(205, 134, .006), fuera_t(200, 147, .006)), (cu_(-112, 118, .13), cu_(-116, 132, .14))], 20, 1.5, wbu)
FALDAS = [JA, ES, CL, FA, superficie('cinto')[0]]
def atras(x, z): return max([k[0].y for t in FALDAS for dx in (-.03, 0, .03) if (k := t.ray_cast(V((x + dx, .8, z)), V((0, -1, 0))))[0]], default=.1)
def cabo(nombre, col, XA, XB):
    """Cabo de la bufanda: XA y XB son sus dos orillas, [(columna, fila)] de arriba abajo."""
    n = 26; xm = (XA[0][0] + XB[0][0]) / 2; perfil = []; tope = -1
    for i in range(n + 1): tope = max(tope, atras(-xm * PX, alt(mezcla(134, 392, i / n)))); perfil.append(tope)
    for _ in range(3): perfil = [max(p, (perfil[max(0, i - 1)] + p + perfil[min(n, i + 1)]) / 3) for i, p in enumerate(perfil)]
    y_ = lambda z: tramo(perfil, (718 - z / PX - 134) / 258)
    def f(u, v): a, b = tramo2(XA, v), tramo2(XB, v); x = -mezcla(a[0], b[0], u) * PX; z = alt(mezcla(a[1], b[1], u)); k = paso(0, .25, v); return V((x + .003 * k * math.cos(5 * math.pi * u), y_(z) + .016 + .0075 * (.5 + .5 * k) * math.sin(4.4 * math.pi * u + col + 1.2 * v), z))
    zs = [alt(mezcla(150, XB[-1][1], i / 5)) for i in range(6)]; cx = lambda z: (lambda t: -(tramo2(XA, t)[0] + tramo2(XB, t)[0]) / 2 * PX)(max(0, min(1, (alt(134) - z) / (alt(134) - zs[-1])))); cadena(f'capa{col}', [V((cx(z), y_(z) + .016, z)) for z in zs], 'spine_03')
    def w(p): k = (zs[0] - p.z) / (zs[0] - zs[1]); i = max(0, min(4, int(k))); t = paso(0, 1, min(1, k - i)) if k > 0 else 0; return {('spine_03' if i == 0 else f'capa{col}_{i}'): 1 - t, f'capa{col}_{i + 1}': t}
    o = rejilla(nombre, f, 16, 30, ROJO); grosor(o, .004); pesar(o, w)
# columnas de la vista de espaldas, contadas desde el centro: hacia la izquierda de esa vista es su izquierda
cabo('cabo_c', 1, [(4, 134), (6, 200), (4, 318)], [(26, 134), (33, 200), (40, 290)]); cabo('cabo_l', 2, [(-32, 134), (-40, 230), (-49, 354)], [(-5, 134), (-2, 230), (-1, 392)])

# --- vueltas de las mangas con vivo rojo y correa, y guantes
for l in 'lr':
    s = 1 if l == 'l' else -1; w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .42, 1.0, .030, lambda t: .004 + .006 * math.sin(math.pi * t) - .003 * t)
    chapa('vuelta', S, CU, w, 40, 14, g=.008); linea('vuelta_v', [S(i / 40, .02, .001) for i in range(40)], 'vivo_b', .0046, w, True); linea('vuelta_c', [S(i / 40, .97, .001) for i in range(40)], CO, .0040, w, True); linea('vuelta_h', [S(i / 40, .88, .0005) for i in range(40)], CO, .0011, w, True)
    C = lambda u, v, m=0: S(u, mezcla(.44, .62, v), .005 + m); o = rejilla('correa', C, 40, 4, CU, True); grosor(o, .003); pesar(o, w); [linea('correa_h', [C(i / 40, v, .003) for i in range(40)], CO, .0013, w, True) for v in (.05, .95)]
    u = max(range(40), key=lambda i: S(i / 40, .5).x * s - S(i / 40, .5).y * .5) / 40; p = C(u, .5, .005); marco_h(p, C(u, .5, .03) - p, C(u + .03, .5) - C(u - .03, .5), .013, .016, ORO, w, .0032)
    m = H['hand_' + l]; d = (m - H['lowerarm_' + l]).normalized(); corte = lambda c: (m - d * .055 - c).dot(d)
    bm = trozo(lambda c: c.x * s > .2 and corte(c) < .03, [corte], .0040, 1, None, 0); pesar(objeto('guante_' + l, bm, 'guante_b'), pesos_cuerpo)
    GU = superficie('guante_' + l)[0]; pal = (H['middle_01_' + l] - m).cross(H['index_01_' + l] - H['pinky_01_' + l]).normalized(); pal = pal if pal.z > 0 else -pal
    for f in ('index', 'middle', 'ring'): a, b = H[f'{f}_01_{l}'], m.lerp(H[f'{f}_01_{l}'], .35); linea('guante_h', [q[0] + pal * .0004 for i in range(8) if (q := GU.ray_cast(a.lerp(b, i / 7) + pal * .08, -pal))[0]], CO, .0014, fijo(a.lerp(b, .5), pesos_cuerpo))

# --- botas altas con su correa, arrugadas en el tobillo
for l, s in (('l', 1), ('r', -1)):
    eje = lambda z, l=l: H['calf_' + l].lerp(H['foot_' + l], max(0, min(1., (H['calf_' + l].z - z) / (H['calf_' + l].z - H['foot_' + l].z)))); w = lambda p, l=l: {'calf_' + l: (k := paso(H['foot_' + l].z - .01, H['foot_' + l].z + .07, p.z)), 'foot_' + l: 1 - k}; G = []
    for i in range(40):
        a = 2 * math.pi * i / 40; d = V((math.sin(a), -math.cos(a), 0)); f_ = []
        for j in range(31):
            y = mezcla(528 + 6 * (1 - math.cos(a)) / 2, 690, j / 30); z = alt(y); c = eje(z); r = arbol.ray_cast(c, d); r = min(.095, r[3] if r[0] else .06); q = paso(625, 645, y) * (1 - paso(678, 688, y))
            f_.append(c + d * (max(r + .012, interpola([(528, .068), (570, .066), (620, .052), (660, .053), (690, .058)], y)[0]) + q * (.0060 * math.sin(y * .27 + 1.6 * math.sin(a + 1) + s) + .004 * noise.noise(V((d.x * 2, d.y * 2, y * .13))))))
        G.append(f_)
    for _ in range(2): G = [[(G[i - 1][j] + G[(i + 1) % 40][j] + G[i][j] * 2) / 4 for j in range(31)] for i in range(40)]
    S = lisa(G, lambda p, l=l: p - eje(p.z, l)); chapa('bota', S, 'bota_b', w, 40, 30, g=.008); linea('bota_c', [S(i / 40, .008, .001) for i in range(40)], CO, .0034, w, True); linea('bota_h', [S(.0, i / 24, .0012) for i in range(25)], CO, .0018, w); linea('bota_h', [S(.5, i / 24, .0012) for i in range(25)], CO, .0024, w)
    C = lambda u, v, m=0: S(u, mezcla(.09, .165, v), .005 + m); o = rejilla('correa_b', C, 40, 4, 'bota_b', True); grosor(o, .003); pesar(o, w); [linea('correa_h', [C(i / 40, v, .003) for i in range(40)], CO, .0014, w, True) for v in (.05, .95)]
    u = max(range(40), key=lambda i: S(i / 40, .12).x * s - S(i / 40, .12).y * .25) / 40; p = C(u, .5, .005); marco_h(p, C(u, .5, .03) - p, C(u + .03, .5) - C(u - .03, .5), .013, .017, ORO, w, .0032)
    escarpe(l, 'bota_b', 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
    for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.36, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.20, 1.34, paso(-.05, .02, v.co.y)) + .010))
    B_ = superficie('escarpe_' + l)[0]; pie_ = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}; xc_ = sum(p.co.x for p in PI if p.co.y < -.12) / sum(p.co.y < -.12 for p in PI)
    sandalia(l, 'suela_b', False)
    for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.26, paso(-.13, -.21, v.co.y)), v.co.y * 1.06 - .002, v.co.z + .010))
    yt = max(v.co.y for v in PI); yp = min(v.co.y for v in PI); bloque('tacon', 'suela_b', Matrix.Translation((H['foot_' + l].x, yt - .036, .004)), (.070, .072, .036), lambda p, l=l: {'foot_' + l: 1}, .006)
    cae = lambda x, y: (lambda k: k[0] + V((0, 0, .001)) if k[0] else None)(B_.ray_cast(V((xc_ + x, y, .25)), V((0, 0, -1))))
    for y0, k in ((.080, .000010), (.150, -.000016)): linea('puntera', [q for x in range(-38, 39, 4) if (q := cae(x * .001, yp + y0 + k * x * x))], CO, .0018, pie_)

# --- gorro de vuelo: carrilleras hasta la mandíbula, forro de borrego en el canto, orejeras y costuras
RX, RY, RZ = CX + .017, CY + .016, CZ + .014
borde = lambda g: ZO + interpola([(0, 27), (28, 25), (46, 14), (60, -8), (72, -38), (82, -47), (92, -47), (106, -36), (124, -23), (150, -20), (180, -20)], abs(g))[0] * PX
def gorro(g, v, m=0):  # g: grados desde el frente; v: 0 en la coronilla y 1 en el canto
    a = math.radians(g); zb = borde(g); t = min(1, v / .62) * math.pi / 2
    if v < .62: k, z = math.sin(t), max(zb, CR.z + (RZ + m) * math.cos(t))
    else: f = (v - .62) / .38; z = mezcla(CR.z, zb, f) if zb < CR.z else zb; k = 1 - .10 * paso(ZO - .01, ZO - .12, z) * (1 if abs(g) > 60 else 0)
    p = V((k * (RX + m) * math.sin(a), CR.y - k * (RY + m) * math.cos(a), z)); q, n, _, d = arbol.find_nearest(p)  # que ni la oreja ni la sien asomen
    return q + n * (.007 + m) if (p - q).dot(n) < .007 + m and d < .03 else p
N_G = 96; G = [[gorro(360 * i / N_G - 180, j / 30) for j in range(31)] for i in range(N_G)]
for _ in range(4): G = [[G[i][j] if j == 30 else (G[i - 1][j] + G[(i + 1) % N_G][j] + G[i][j] * 4 + G[i][max(0, j - 1)] + G[i][j + 1]) / 8 for j in range(31)] for i in range(N_G)]
o = rejilla('gorro', lambda u, v: G[round(u * N_G) % N_G][round(v * 30)], N_G, 30, 'gorro_b', True); grosor(o, .005); pesar(o, cabeza); GO = superficie('gorro')[0]
fuera_g = lambda p, sep=0: (lambda q, n: q + (n if n.dot(q - V((0, CR.y, CR.z - .03))) > 0 else -n) * sep)(*GO.find_nearest(p)[:2])
def gm(g, v, m=0): return fuera_g(gorro(g, v), m)
linea('gorro_c', [G[i][30] for i in range(N_G)], CO, .0042, cabeza, True); linea('gorro_h', [gm(360 * i / N_G - 180, .95, .0008) for i in range(N_G)], CO, .0010, cabeza, True)
RIZO = [(G[i][30], (G[i][30] - G[i][28]).normalized() + V((random.uniform(-.5, .5), random.uniform(-.5, .5), 0)), 0) for i in list(range(N_G // 2 - 24, N_G // 2 + 25)) for _ in range(5)]; pesar(tubo('borrego', [G[i][30] - V((G[i][30].x, G[i][30].y - CR.y, 0)).normalized() * .005 for i in range(N_G // 2 - 25, N_G // 2 + 26)], .0052, FORRO, False, 7), cabeza); pelaje('borrego', [(p - V((p.x, p.y - CR.y, 0)).normalized() * .005, d) for p, d, _ in RIZO], COL, .010, cabeza, .0050, 0, .3)
D_ = lambda x, m: [fuera_g(V((x * math.sin(math.radians(t)) ** .5, CR.y - RY * math.cos(math.radians(t)), CR.z + RZ * math.sin(math.radians(t)))), m) for t in range(24, 181, 6)] + [fuera_g(V((x * .6, CR.y + RY, z)), m) for z in (CR.z - .02, CR.z - .05, CR.z - .075)]
for x, r in ((-.0085, .0014), (.0085, .0014)): linea('costura', D_(x, .003), CO, r, cabeza)
pesar(rejilla('tira', lambda u, v: D_(mezcla(-.0085, .0085, u), .0028)[round(v * 29)], 2, 29, 'gorro_b'), cabeza)
for s in (1, -1):
    linea('costura', [fuera_g(V((s * RX * (.30 + .42 * math.sin(math.radians(t))), CR.y - RY * .95 * math.cos(math.radians(t)), CR.z + RZ * .95 * math.sin(math.radians(t)))), .001) for t in range(30, 166, 6)], CO, .0013, cabeza)
    p = fuera_g(V((s * .2, CR.y + (256 - 251) * PX, alt(82))), 0); k = GO.ray_cast(V((s * .3, CR.y + .012, alt(82))), V((-s, 0, 0))); p = k[0] or p; q = mira(p - V((s * .004, 0, 0)), V((s, 0, .05)))  # orejeras
    pesar(torno('orejera', [(0, .0230), (.012, .0220), (.022, .0180), (.0275, .0120), (.0285, .0100), (.0335, .0095), (.0350, .0070), (.0350, -.004)], 28, 'gorro_b', q), cabeza); pesar(tubo('orejera_h', [q @ V((.0312 * math.cos(t), .0312 * math.sin(t), .0098)) for t in [2 * math.pi * i / 28 for i in range(28)]], .0013, CO, True, 5), cabeza)
    for t in (90, 150, 30, 262, 278): pesar(torno('remache', [(0, .0030), (.0022, .0024), (.0032, 0), (.0032, -.002)], 10, ORO, q @ Matrix.Translation((.0285 * math.cos(math.radians(t)), .0285 * math.sin(math.radians(t)), .0105))), cabeza)
    pesar(torno('broche', [(0, .0044), (.0040, .0036), (.0058, .0010), (.0058, -.003)], 14, ORO, mira(gm(s * 84, .945, .001), V((s, -.1, 0)))), cabeza)
# gafas: en la frente sobre el gorro; `gafas` y `gafas_b` son su sitio subidas y caladas (centro, frente y alto), y la correa va de una a otra postura estirándose
CARA = arbol.ray_cast(V((0, -1, ZO)), V((0, 1, 0)))[0].y; OJO = arbol.ray_cast(V((.034, -1, ZO)), V((0, 1, 0)))[0].y
GA = Matrix.Translation(V((0, 0, 0))); f0 = V((0, -1, .62)).normalized(); p0 = GO.ray_cast(V((0, CR.y - 1, alt(37))), V((0, 1, 0)))[0]; marco_ = lambda p, n: Matrix((V((1, 0, 0)), n.cross(V((1, 0, 0))), n)).transposed().to_4x4(); GA = marco_(None, f0); GA.translation = p0 + f0 * .010; GB = marco_(None, V((0, -1, 0))); GB.translation = V((0, CARA - .012, ZO + .003))
gaf = lambda p: {'gafas': 1}
for s in (1, -1):
    A = GA @ Matrix.Translation((s * .0365, 0, -.004)) @ Matrix.Rotation(s * .40, 4, 'Y') @ Matrix.Rotation(-s * .16, 4, 'Z'); L_ = lambda t, k, h: A @ V((.0300 * k * math.cos(t) * (1 + .10 * s * math.cos(t)), .0225 * k * math.sin(t), h)); TT = [2 * math.pi * i / 32 for i in range(32)]
    pesar(tubo('aro_g', [L_(t, 1.0, .010) for t in TT], .0046, ORO, True, 8), gaf); pesar(tubo('aro_f', [L_(t, 1.12, .003) for t in TT], .0030, ORO, True, 6), gaf)
    pesar(rejilla('cristal', lambda u, v: L_(2 * math.pi * u, max(v, .001), .0085 + .0060 * (1 - v * v)), 32, 6, 'cristal_b', True), gaf); pesar(rejilla('goma', lambda u, v: L_(2 * math.pi * u, [1.08, 1.30, 1.34, 1.20][round(v * 3)], [.006, .000, -.008, -.014][round(v * 3)]), 32, 3, 'gorro_b', True), gaf)
    e = GA @ V((s * .0735, .002, -.016)); pesar(tubo('enganche', [e + (GA.to_3x3() @ V((s * a, b, 0))) for a, b in ((-.004, -.007), (.006, -.007), (.006, .007), (-.004, .007))], .0024, ORO, True, 6), gaf)
pesar(tubo('puente', [GA @ V((x, .004, .009 + .003 * (x == 0))) for x in (-.012, 0, .012)], .0050, ORO, False, 8), gaf); esfera('tornillo', GA @ V((0, .004, .0145)), .0040, ORO, gaf)
def correa_g(s, i, n=22):  # del enganche a la nuca
    t = i / n; g = mezcla(47, 180, t); y = mezcla(43, 72, t); a = math.radians(g); return fuera_g(V((s * RX * math.sin(a), CR.y - RY * math.cos(a), alt(y))), .0032)
for s in (1, -1):
    P = [GA @ V((s * .0740, .002, -.016))] + [correa_g(s, i) for i in range(23)]; P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[min(23, i + 1)]) / 4 for i in range(1, 24)]; w = lambda p, P=P: {'gafas': (k := 1 - paso(P[0].y, CR.y + .005, p.y)), 'head': 1 - k}
    LAT = [((P[min(23, i + 1)] - P[max(0, i - 1)]).cross(V((P[i].x, P[i].y - CR.y, P[i].z - CR.z)))).normalized() for i in range(24)]; N_ = [V((p.x, p.y - CR.y, (p.z - CR.z) * .6)).normalized() for p in P]
    pesar(rejilla('correa_g', lambda u, v: P[round(u * 23)] + LAT[round(u * 23)] * (v - .5) * .016 + N_[round(u * 23)] * (.0030 if 0 < v < 1 else -.001), 23, 4, 'gorro_b'), w)
    for v in (-.4, .4): linea('correa_h', [P[i] + LAT[i] * v * .016 + N_[i] * .0030 for i in range(24)], CO, .0010, w)
    marco_h(P[8] + N_[8] * .005, N_[8], P[9] - P[7], .008, .0115, ORO, fijo(P[8], w), .0024)
marco_h(P[23] + V((0, .006, 0)), V((0, 1, 0)), V((1, 0, 0)), .012, .0125, ORO, cabeza, .0028)
sc['gafas'] = [x for f in GA for x in f]; sc['gafas_b'] = [x for f in GB for x in f]

# flequillo rubio que asoma bajo el gorro
RUBIO = (.50, .285, .085); sien = lambda x, z: (lambda k: k[0] if k[0] else V((x, CR.y - CY * .6, z)))(arbol.ray_cast(V((x, -1, z)), V((0, 1, 0))))
for i in range(26):
    t = (i + .5) / 26 * 2 - 1; s = 1 if t > .12 else -1; x0 = t * .056; z0 = borde(math.degrees(math.asin(max(-1, min(1, x0 / RX))))) + .006; largo_ = random.uniform(.022, .034) * (1 + .9 * abs(t) ** 3); l = []
    for k in range(8): q = k / 7; x = x0 + s * (.018 * math.sin(q * 1.9) + .004 * math.sin(q * 5 + i)) * (1 - .55 * abs(t)); p = sien(x, z0 - largo_ * q); l.append(p + V((0, -.003 - .010 * math.sin(math.pi * min(1, q * .95)) * (1 - .4 * abs(t)), 0)))
    mechon('flequillo', l, .0062, cabeza, RUBIO, .10, .45)
for s in (1, -1):
    for i in range(5): z0 = ZO + (13 - 6 * i) * PX; x = s * (CX - .004); y = CR.y - CY * (.52 - .05 * i); mechon('sien', [fuera_de(V((x + s * .002 * k, y - .003 * math.sin(k), z0 - .0052 * k)), .004) for k in range(7)], .0050, cabeza, RUBIO, .10, .45)

# --- mapa enrollado en la mano izquierda: pergamino en espiral, costas y caminos a tinta y su cinta de cuero
Q = agarre('l'); warm = lambda p: {'arma': 1}; LM = .215; r_ = lambda t: .0160 + .0095 * t; rizo = lambda z: 1 + .10 * abs(z / LM) ** 6
def rollo_(u, v, m=0): t = 2.6 * 2 * math.pi * u; z = mezcla(-LM, LM, v); k = (r_(u) + m) * rizo(z); return Q @ V((k * math.cos(t), k * math.sin(t), z + .006 * math.sin(3 * t) * (abs(z) > LM * .99)))
o = rejilla('mapa', rollo_, 72, 18, 'papel_b'); grosor(o, .0014); pesar(o, warm)
fuera_m = lambda a, z, m=.0016: (lambda u: rollo_(u, (z + LM) / (2 * LM), m))((a % (2 * math.pi) + 2 * math.pi * 1.6) / (2.6 * 2 * math.pi) if a % (2 * math.pi) <= 2 * math.pi else 1)
for k in range(15):
    a, z = random.uniform(.3, 5.6), random.uniform(-LM * .85, LM * .75); d = random.uniform(-1, 1); L = []
    for _ in range(random.randint(8, 16)): L.append(fuera_m(max(.15, min(6.1, a)), max(-LM * .93, min(LM * .93, z)))); d += random.uniform(-1.1, 1.1); a += .17 * math.cos(d); z += .0075 * math.sin(d) + .004
    pesar(tubo('tinta', L, .0010, 'tinta_b', False, 4), warm)
for z in (.030, .042): pesar(tubo('atadura', [Q @ V((.0300 * math.cos(t), .0300 * math.sin(t), z)) for t in [2 * math.pi * i / 24 for i in range(24)]], .0050, CU, True, 7), warm)
esfera('nudo', Q @ V((.034, 0, .036)), .0080, CU, warm, (1, 1.1, 1))
for s in (1, -1): pesar(tubo('lazo', [Q @ V((.036, s * .004, .034)), Q @ V((.040, s * .012, .010)), Q @ V((.036, s * .017, -.016))], .0046, CU, False, 6, [.0036, .0050, .0042]), warm)

quitar(cuerpo, lambda p: .02 < p.z < alt(160) and (por_brazo(p) < 1.75 or p.z < alt(440)) or p.z < .16 or por_brazo(p) > 1.86 or .3 < por_brazo(p) < 1.75 or abs(p.x) > .12 and p.z < ZN - .03 or p.z > ZO + .070 or p.y > CR.y + .045 and p.z > ZO - .05)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
