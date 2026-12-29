# Viste al general Patton según las vistas de Diego: guerrera de lana con solapas, condecoraciones, correaje de cuero, calzón de montar, botas altas, casco de tres estrellas, el revólver de nácar en su funda y la fusta.
from ropero import *
from mathutils import noise
LANA, KAKI, CAL, CUERO, ORO, PLATA = 'lana_p', 'kaki_p', 'calzon_p', 'cuero_p', 'oro_p', 'plata_p'
material(LANA, 'tela', (.040, .029, .009), (.098, .070, .023)); material(KAKI, 'tela', (.20, .135, .060), (.40, .285, .140)); material(CAL, 'tela', (.185, .105, .042), (.40, .240, .108))
material('calzon_i', 'tela', (.185, .105, .042), (.40, .240, .108), limpio=True)  # entrepierna: los muslos se tocan en reposo y el horneado la dejaría negra
material(CUERO, 'cuero', (.030, .010, .006), (.098, .032, .019)); material('bota_p', 'cuero', (.020, .006, .004), (.072, .022, .014), rug=(.26, .40)); material('suela_p', 'cuero', (.018, .009, .006), (.060, .030, .020)); material('guante_p', 'cuero', (.030, .011, .008), (.090, .032, .023)); material('ante_p', 'cuero', (.085, .036, .013), (.19, .085, .032))
material(ORO, 'metal', (.42, .20, .035), (.90, .53, .12)); material(PLATA, 'metal', (.36, .37, .40), (.80, .81, .84)); material('casco_p', 'laca', (.042, .042, .016), (.092, .090, .038), rugosidad=.62); material('canto_p', 'metal', (.055, .045, .022), (.20, .16, .085)); material('hilo_p', 'tela', (.22, .11, .035), (.42, .24, .085))
material('acero_p', 'metal', (.25, .265, .29), (.60, .62, .66)); material('pavon_p', 'metal', (.060, .066, .078), (.17, .18, .205)); material('nacar', 'laca', (.62, .57, .48), (.90, .86, .78)); material('cana_p', 'pelo', (.105, .102, .098), (.40, .385, .36))
for n, c in dict(rojo_p=(.42, .018, .022), blanco_p=(.72, .70, .64), azul_p=(.018, .060, .34), morado_p=(.050, .022, .13), naranja_p=(.55, .13, .030)).items(): material(n, 'tela', tuple(x * .55 for x in c), c)
ACABADO['piel'] = dict(valor=.86, sat=1.02, tinte=(1., .87, .76)); ACABADO['cejas'] = (12, 11, 10); ACABADO['ojos'] = (.52, .60, .68); random.seed(5)
def lana(p):
    """Pesos del cuerpo repartidos alrededor, para que lo cosido encima se doble con la guerrera sin arrugarse."""
    w = {}
    for d in ((0, 0, 0), (.035, 0, 0), (-.035, 0, 0), (0, 0, .035), (0, 0, -.035), (.02, 0, .02), (-.02, 0, .02), (.02, 0, -.02), (-.02, 0, -.02)):
        for k, x in pesos_cuerpo(p + V(d)).items(): w[k] = w.get(k, 0) + x
    return w
def como(o):
    """Los mismos pesos que el punto más cercano de otra pieza."""
    kd_ = KDTree(len(o.data.vertices)); [kd_.insert(v.co, v.index) for v in o.data.vertices]; kd_.balance(); g = [x.name for x in o.vertex_groups]
    return lambda p: {g[x.group]: x.weight for x in o.data.vertices[kd_.find(p)[1]].groups}
PX = ZO / 1403  # metros por píxel de las vistas: ojos en la fila 97 y suelas en la 1500, con el centro en la columna 510
alt = lambda y: (1500 - y) * PX
tramo2 = lambda P, t: (lambda k, i: (mezcla(P[i][0], P[i + 1][0], k - i), mezcla(P[i][1], P[i + 1][1], k - i)))(k := max(0, min(.99999, t)) * (len(P) - 1), int(k))  # punto de una quebrada
fijo = lambda p, w=lana: (lambda k: lambda q: k)(w(p))  # pieza rígida: todos sus puntos siguen al mismo sitio
def saca(o):
    """Una lámina abierta tiene que mirar hacia fuera: del revés, el horneado la tomaría por un hueco y la dejaría negra."""
    if sum(f.normal.dot(V((f.center.x * .6, f.center.y, 0))) for f in o.data.polygons) < 0: o.data.flip_normals()
    return o
def linea(nombre, P, mat='hilo_p', r=.0013, peso=lana, cierra=False): return pesar(tubo(nombre, P, r, mat, cierra, 4), peso)

# --- guerrera: holgada en el talle y con las arrugas de los codos
def holgura(c, n):
    y = 1500 - c.z / PX; b = por_brazo(c); h = 0
    if b < .15: h += .026 * math.exp(-((y - 585) / 95) ** 2) + .003 * noise.noise(V((c.x * 14, c.y * 14, c.z * 26))) * paso(420, 520, y)
    else: h += .010 * paso(.10, .5, b) + .006 * noise.noise(V((c.x * 16, c.y * 9, c.z * 30))) * (1 + 1.6 * math.exp(-((b - 1) / .28) ** 2))
    return h
prenda('chaqueta', LANA, alt(616), ZN + .006, .016, 1.88, (.062, .050), 9, holgura); pesar(bpy.data.objects['chaqueta'], lana); JA = superficie('chaqueta')[0]
AB = [(192, 47), (235, 36), (285, 20), (330, 2)]  # abertura del cuello: fila y media anchura
abre = lambda z: interpola([(y, a) for y, a in AB], 1500 - z / PX)[0] * PX if z > alt(330) else -1
divisa('chaqueta', KAKI, lambda x, z: z > alt(332) and abs(x) < abre(z) + .013)
en_f = lambda x, y, sep=.004, sup=None: ante(sup or JA, (x - 510) * PX, alt(y), sep)  # de un píxel de la vista de frente a un punto sobre la ropa
en_t = lambda x, y, sep=.004, sup=None: ante(sup or JA, (510 - x) * PX, alt(y), sep, 1)
def parche(nombre, f, mat, nu=14, nv=12, alto=.006, sup=None, canto=.12, g=None, peso=lana):
    """Trozo de tela cosido encima: f(u, v) da el píxel de la vista de frente; los cantos bajan hasta la prenda."""
    def q(u, v): k = min(1, min(u, 1 - u, v, 1 - v) / canto); return en_f(*f(u, v), alto * k ** .5 + (g(u, v) if g else 0) - .001, sup)
    return pesar(saca(rejilla(nombre, q, nu, nv, mat)), peso)
def cincha(nombre, P, ancho, mat, sup=None, alto=.006, cierra=False, peso=lana, hilos=True, pega=True):
    """Correa plana que sigue los puntos P apoyada en una prenda, con su pespunte."""
    n = len(P); Q, N = [], []
    for p in P: q, m = (sup or JA).find_nearest(p)[:2]; m = m if m.dot(p - V((0, 0, p.z))) > 0 else -m; Q.append(q if pega else p); N.append(m)
    for _ in range(4): N = [(N[max(0, i - 1)] + N[i] * 2 + N[min(n - 1, i + 1)]).normalized() for i in range(n)]
    for _ in range(3): Q = [(Q[max(0, i - 1)] + Q[i] * 2 + Q[min(n - 1, i + 1)]) / 4 if 0 < i < n - 1 else Q[i] for i in range(n)]
    lat = [(Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]).cross(N[i]).normalized() for i in range(n)]; F = [(-.5, -1.8), (-.5, .55), (-.42, 1), (0, 1.1), (.42, 1), (.5, .55), (.5, -1.8)]
    pesar(saca(rejilla(nombre, lambda u, v: (lambda i, k: Q[i] + lat[i] * ancho * k[0] + N[i] * (alto * k[1] + .002))(round(u * (n - 1)), F[round(v * 6)]), n - 1, 6, mat)), peso)
    for s in (1, -1) if hilos else (): linea(nombre + '_h', [Q[i] + lat[i] * ancho * .38 * s + N[i] * (alto * 1.05 + .002) for i in range(n)], peso=peso)
    return Q, N, lat
def marco_h(p, n, t, w, h, mat, peso, r=.0042, pua=True):
    """Hebilla rectangular: t es hacia dónde corre la correa."""
    n = n.normalized(); t = (t - n * t.dot(n)).normalized(); s = n.cross(t); e = lambda a, b, c=0: p + t * a + s * b + n * c
    L = [(-w, -h * .7), (-w, h * .7), (-w * .8, h), (w * .8, h), (w, h * .7), (w, -h * .7), (w * .8, -h), (-w * .8, -h)]
    pesar(tubo('hebilla', [e(a, b) for (a, b), (c, d) in zip(L, L[1:] + L[:1]) for a, b in ((a, b), ((a + c) / 2, (b + d) / 2))], r, mat, True, 8), peso)
    if pua: pesar(tubo('pua', [e(-w * .1, 0, .001), e(w * .5, 0, .004), e(w * 1.05, 0, .003)], r * .55, mat, False, 6), peso)
def estrella(p, n, r, mat, peso, alto=.35, sube=V((0, 0, 1)), k=.42):
    """Estrella de cinco puntas en relieve, con sus aristas."""
    n = n.normalized(); s = (sube - n * sube.dot(n)).normalized(); d = s.cross(n); bm = bmesh.new(); c = bm.verts.new(p + n * r * alto)
    a = [(r if i % 2 == 0 else r * k) for i in range(10)]; B1 = [bm.verts.new(p + (s * math.cos(i * math.pi / 5) + d * math.sin(i * math.pi / 5)) * a[i] + n * r * .10) for i in range(10)]; B0 = [bm.verts.new(v.co - n * r * .22) for v in B1]
    for i in range(10): j = (i + 1) % 10; bm.faces.new((c, B1[i], B1[j])); bm.faces.new((B1[i], B0[i], B0[j], B1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return pesar(objeto('estrella', bm, mat, False), peso)
def boton(p, n, r=.0135):
    w = fijo(p); pesar(torno('boton', [(0, .0052), (r * .55, .0050), (r * .80, .0036), (r * .90, .0046), (r, .0028), (r, -.001)], 16, ORO, mira(p, n)), w); estrella(p + n.normalized() * .0048, n, r * .52, ORO, w, .45)
def frente(p, sup=None): q, n = (sup or JA).find_nearest(p)[:2]; return n if n.dot(V((p.x, p.y, 0))) > 0 else -n

# camisa, corbata, cuello y solapas
cuello_alto(KAKI, .050, None, .007, -.022)
for s in (1, -1):
    f = lambda u, v: (510 + s * mezcla(mezcla(46, 34, v), mezcla(8, 26, v), u), mezcla(mezcla(196, 268, v), mezcla(226, 270, v), u)); parche('pico', f, KAKI, 6, 10, .016)
f = lambda u, v: (510 + (2 * u - 1) * interpola([(0, 9), (.12, 10), (.55, 18), (1, 9)], v)[0], mezcla(238, 334, v)); parche('corbata', f, KAKI, 8, 14, .011, None, .25, lambda u, v: -.002 * math.exp(-((u - .5) / .10) ** 2) * (1 - v))
pesar(saca(rejilla('nudo', lambda u, v: en_f(512 + (2 * u - 1) * mezcla(17, 10, v), mezcla(224, 251, v), .004 + .015 * math.sin(math.pi * u) ** .6 * (.75 + .25 * math.sin(math.pi * v))), 8, 5, KAKI)), lana)
for s in (1, -1):  # solapa: del cuello al primer botón, con la muesca arriba
    den = [(47, 200), (38, 235), (22, 282), (0, 338)]; fue = [(62, 214), (56, 262), (100, 284), (97, 293), (4, 349)]
    f = lambda u, v: (lambda a, b: (510 + s * mezcla(a[0], b[0], u) + 2, mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v)); parche('solapa', f, LANA, 10, 22, .009, None, .08); linea('solapa_h', [en_f(*f(.93, t / 24), .0085) for t in range(8, 24)], LANA)
NK = V((0, H['neck_01'].y, 0)); hombro_ = lambda x, y: V((x, y, caer(x, y, .010, [JA])))
def cuello(u, v):  # hoja del cuello: se alza por la nuca y cae en pico sobre las solapas
    a = math.radians(mezcla(62, 298, u)); s = 1 if a < math.pi else -1; q = abs(math.pi - a) / math.pi  # 0 en la nuca
    d = V((math.sin(a), -math.cos(a), 0)); alza = mezcla(alt(181), alt(194), paso(.35, .66, q)); c = NK + V((0, 0, alza)); k = arbol.ray_cast(c, d); den = c + d * (min(.09, k[3] if k[0] else .06) + .016)
    fuera_ = hombro_(den.x + d.x * .040, den.y + d.y * .046); fuera_.z = max(fuera_.z, alza - .050); return den.lerp(fuera_, v) + V((d.x * .5, d.y * .5, .8)) * .010 * math.sin(math.pi * v)
for s in (1, -1):
    den, fue = [(52, 192), (54, 225), (55, 262)], [(97, 214), (107, 243), (103, 277)]; f = lambda u, v: (lambda a, b: (510 + s * mezcla(a[0], b[0], u), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v))
    parche('hoja', f, LANA, 10, 12, .017, None, .07); linea('hoja_h', [en_f(*f(.92, t / 12), .0175) for t in range(1, 12)] + [en_f(*f(t / 10, .95), .0175) for t in range(9, 0, -1)], LANA)
o = rejilla('cuello', cuello, 60, 6, LANA); grosor(o, .004); pesar(o, lambda p: {'spine_03': .8, 'neck_01': .2})

# bolsillos, botones, galones y charreteras
for s in (1, -1):
    B = lambda u, v, s=s: (510 + s * mezcla(mezcla(42, 36, v), mezcla(152, 145, v), u), mezcla(352, 470 - 10 * max(0, abs(2 * u - 1) - .72) / .28, v)); parche('bolsillo', B, LANA, 16, 14, .007, None, .07, lambda u, v: .004 * (abs(u - .5) < .16))
    T_ = lambda u, v, s=s: (510 + s * mezcla(34, 155, u), mezcla(349, 380 + 12 * (1 - abs(2 * u - 1)) ** 1.3 + 5 * abs(2 * u - 1) ** 6, v)); parche('tapa', T_, LANA, 18, 6, .013, None, .08); linea('tapa_h', [en_f(*T_(mezcla(.05, .95, i / 20), .88), .0135) for i in range(21)], LANA)
    linea('bolsillo_h', [en_f(*B(a, b), .0075) for a, b in [(.05, .3 + .65 * i / 8) for i in range(9)] + [(.05 + .9 * i / 10, .95) for i in range(1, 10)] + [(.95, .95 - .65 * i / 8) for i in range(9)]], LANA)
p = en_f(417, 379, .013); boton(p, frente(p), .0115)
for y in (372, 488, 541): p = en_f(522, y, .003); boton(p, frente(p))
linea('cierre', [en_f(507, y, .002) for y in range(348, 560, 8)], LANA, .0022)
def pieza(p, n, sube, P, r, mat, w, cierra=False, lados=5):  # figura de alambre en el plano de n: P en milímetros
    n = n.normalized(); s = (sube - n * sube.dot(n)).normalized(); d = s.cross(n); return pesar(tubo('figura', [p + d * x * .001 + s * y * .001 + n * r * .6 for x, y in P], r, mat, cierra, lados), w)
for s in (1, -1):
    for x, y, k in ((80, 252, 1), (64, 285, 1.1)):
        p = en_f(510 + s * x, y, .019 if y < 260 else .012); n = V((s * .25, -1, .45)); w = fijo(p)
        for a in (1, -1): pieza(p, n, V((s * .2, 0, 1)), [(-a * 17 * k, -9 * k), (0, 0), (a * 17 * k, 9 * k)], .0024, ORO, w); [esfera('canoncito', p + V((-s * a * b * .0165 * k, .004 * a * b * s * s, b * .009 * k)), .0036, ORO, w) for b in (1, -1)]
    ej = lambda x, dy, h=0, s=s: hombro_(s * x, -.012 + dy) + V((0, 0, h - .004)); X0, X1 = 92 * PX, 204 * PX
    o = rejilla('charretera', lambda u, v: ej(mezcla(X0, X1, u), (2 * v - 1) * mezcla(.021, .031, u) * (1 if u > .06 else .7), .0055 if 0 < v < 1 else .001), 14, 6, LANA); w = lambda p, s=s: {'spine_03': 1 - (k := .65 * paso(.10, .20, abs(p.x))), f"clavicle_{'l' if s > 0 else 'r'}": k}; grosor(o, .004); pesar(o, w)
    for i in range(3): x = mezcla(X0, X1, .36 + .23 * i); a, b, c = ej(x - .01, 0), ej(x + .01, 0), ej(x, -.012); n = (b - a).cross(c - a); n = n if n.z > 0 else -n; estrella(ej(x, 0, .009), n, .0170, PLATA, w, .42, V((0, 1, 0)))
    p = ej(mezcla(X0, X1, .11), 0, .008); n = V((s * .3, -.1, 1)); pesar(torno('boton', [(0, .006), (.007, .005), (.0105, .001), (.0105, -.003)], 14, ORO, mira(p, n)), w)

# condecoraciones: alas, tres filas de pasadores y tres medallas
p0 = en_f(612, 330, .012); wm = lana; nm = frente(p0); nm = V((nm.x, nm.y, nm.z * .4)).normalized(); me = lambda x, y, h=.012: en_f(x, y, h + .004)
C_ = 'rojo_p blanco_p azul_p naranja_p rojo_p morado_p blanco_p rojo_p azul_p blanco_p naranja_p azul_p rojo_p blanco_p morado_p naranja_p'.split()
for f_ in range(3):
    x0, x1 = (586, 662) if f_ == 0 else (562, 665); y = 319 + 11 * f_; n = 24 if f_ else 18
    for j in range(n): a, b = mezcla(x0, x1, j / n), mezcla(x0, x1, (j + 1) / n); pesar(saca(rejilla('cinta', lambda u, v: me(mezcla(a, b, u), y - 4.6 + 9.2 * v, .0095 + .003 * (0 < v < 1)), 1, 3, C_[(j * 5 + f_ * 7) % 16])), wm)
for s in (1, -1):  # el águila de aviador
    for k in range(3): pesar(tubo('ala', [me(614 + s * x, y, .013 + .001 * k) for x, y in ((3, 299 - k), (14, 294 - 2 * k), (30 - 5 * k, 295 + 3 * k - 5))], .003, ORO, False, 5, [.0034, .0036, .0010]), wm)
esfera('aguila', me(614, 297, .014), .0062, ORO, wm, (.8, .6, 1.3)); esfera('aguila', me(614, 288, .015), .0034, ORO, wm)
BAJO = nm * .003
for x, C, y in ((581, 'morado_p blanco_p morado_p', 386), (615, 'rojo_p blanco_p rojo_p', 391), (644, 'azul_p blanco_p azul_p', 388)):
    for j, c in enumerate(C.split()):
        a, b = ((0, .4), (.4, .6), (.6, 1))[j]; pesar(saca(rejilla('cinta_m', lambda u, v: (lambda t: me(x + (2 * t - 1) * 12.5 * (1 if v < .72 else 1 - 2.3 * (v - .72)), mezcla(346, 367, v), .0135))(mezcla(a, b, u)), 1, 6, c)), wm)
    p = me(x, y, .015)
    if x == 581:
        co = lambda k, t: (k * 16 * math.sin(t) ** 3, k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))); d_ = V((0, 0, 1)); d_ = (d_ - nm * d_.dot(nm)).normalized(); e_ = d_.cross(nm)
        for k, h, m_ in ((1.12, 0, ORO), (.80, .0024, 'morado_p')): pesar(rejilla('corazon', lambda u, v: p + (e_ * co(k, 2 * math.pi * u)[0] + d_ * co(k, 2 * math.pi * u)[1]) * .001 * v + nm * (h + .003 * (v < 1)), 28, 3, m_, True), wm)
        esfera('perfil', p + nm * .005 + d_ * .003, .0052, ORO, wm, (.8, .5, 1)); esfera('perfil', p + nm * .005 - d_ * .005, .0062, ORO, wm, (1, .5, .7))
    elif x == 615: pesar(torno('medalla', [(0, .004), (.009, .0035), (.011, .0022), (.013, .0045), (.0155, .0035), (.0155, -.001)], 22, ORO, mira(p, nm)), wm); estrella(p + nm * .003, nm, .0085, ORO, wm, .5)
    else: estrella(p, nm, .0195, PLATA, wm, .5)
    pesar(tubo('argolla', [me(x, 366, .013), me(x, 374, .014)], .0028, ORO, False, 5), wm)

# --- faldones y correaje
def fuera_j(a, z):
    k = JA.ray_cast(V((0, 0, z)), V((math.sin(a), -math.cos(a), 0))); return k[3] if k[0] else .16
TZ = [alt(y) for y in (548, 560, 572, 584, 596)]; RB = [max(fuera_j(2 * math.pi * i / 72, z) for z in TZ) for i in range(72)]
for _ in range(4): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1)
def falda(u, v, mas=0):  # se abre hacia abajo, con el delantero izquierdo montado sobre el derecho
    a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); r = rb(a) + .004 + (.040 + .012 * s * s) * v ** .85 + .005 * v * noise.noise(V((c * 2.2, s * 2.2, v * 1.2))) + .005 * v * math.sin(5 * a + .8); z = mezcla(alt(590), alt(738 + 6 * c), v)
    return cen(a, r + mas + (.006 if a < .8 else 0) * (1 - paso(0, .8, a)) * paso(0, .3, v), z)
o = rejilla('faldones', lambda u, v: falda(.004 + .996 * u, v), 110, 14, LANA); grosor(o, .015); pesar(o, tronco); FA = superficie('faldones')[0]
linea('dobladillo', [falda(i / 110, .955, .0045) for i in range(111)], LANA, .0016, tronco); linea('delantero', [falda(.004, i / 12, .005) for i in range(1, 13)], LANA, .0024, tronco)
for s in (1, -1):
    for cara in (1, -1):  # tapas de los bolsillos bajos, delante y detrás
        f = lambda u, v: (510 + s * mezcla(mezcla(52, 48, v), mezcla(158, 172, v), u), mezcla(600, 648 + 3 * u, v)); g_ = en_f if cara > 0 else en_t
        if cara < 0: f = lambda u, v: (510 + s * mezcla(66, 142, u) + s * 8 * v, mezcla(592, 636 + 4 * u, v))
        pesar(saca(rejilla('tapa_b', lambda u, v: g_(*f(u, v), .0085 * min(1, min(u, 1 - u, v, 1 - v) / .08) ** .5 - .001, FA), 14, 7, LANA)), tronco)
ZB = alt(574)
def cinto(u, v, m=0): a = 2 * math.pi * u; w = 2 * v - 1; return cen(a, rb(a) + .009 + .003 * (1 - w * w) + m, ZB + w * .0335)
o = rejilla('cinto', cinto, 96, 6, CUERO, True); grosor(o, .008); pesar(o, tronco)
for v in (.10, .90): linea('cinto_h', [cinto(i / 96, v, .006) for i in range(96)], peso=tronco, cierra=True)
wc = fijo(cinto(0, .5), tronco); marco_h(cinto(0, .5, .010), V((0, -1, 0)), V((1, 0, 0)), .029, .037, ORO, wc, .0050)
for a in (-38, -30, -22, 22, 30, 38, 46): pesar(torno('ojal', [(0, .0004), (.0026, .0006), (.0030, 0)], 8, 'pavon_p', mira(cinto(a / 360, .5, .0056), cen(math.radians(a), 1, 0))), tronco)
for a in (58, -70, 180): r_ = math.radians(a); pesar(rejilla('trabilla', lambda u, v: cinto(a / 360 + (u - .5) * .016, mezcla(-.08, 1.08, v), .009 - .006 * (v in (0, 1))), 3, 8, CUERO), tronco)
XF, YF, XT = (595, 545), (385, 252), (415, 545)  # bandolera: del cinto por delante al hombro derecho y por la espalda otra vez al cinto
P = [en_f(mezcla(XF[0], YF[0], i / 22), mezcla(XF[1], YF[1], i / 22)) for i in range(23)]; hx = (YF[0] - 510) * PX; y0 = P[-1].y; Pt = [en_t(mezcla(620, XT[0], i / 22), mezcla(252, XT[1], i / 22)) for i in range(23)]; y1 = Pt[0].y
P += [hombro_(mezcla(P[22].x, Pt[0].x, t), mezcla(y0, y1, t)) for t in (.15, .3, .45, .6, .75, .9)] + Pt
Q_, N_, L_ = cincha('bandolera', P, .034, CUERO, None, .006)
for i in (11, 37): d = (Q_[i + 1] - Q_[i - 1]); marco_h(Q_[i] + N_[i] * .013, N_[i], d, .021, .025, ORO, fijo(Q_[i]), .0042)
for i in (3, 5, 7, 15, 17): pesar(torno('ojal', [(0, .0004), (.0024, .0006), (.0028, 0)], 8, 'pavon_p', mira(Q_[i] + N_[i] * .0088, N_[i])), lana)
for i in (0, len(Q_) - 1): p = Q_[i] + N_[i] * .008; marco_h(p, N_[i], V((0, 0, 1)), .013, .017, ORO, fijo(p), .0034, False)

# --- calzón de montar, ancho en el muslo y ceñido en la rodilla, con su franja de cuero
def vuelo(c, n):
    y = 1500 - c.z / PX; fu = max(0, n.x * (1 if c.x > 0 else -1)); return .066 * math.exp(-((y - 862) / (95 if y < 862 else 80)) ** 2) * fu ** 1.4 + .016 * math.exp(-((y - 860) / 130) ** 2) * abs(n.y) + (.004 * math.sin((c.z + .35 * abs(c.x) * (1 if c.y < 0 else -1)) * 88 + 40 * c.y) + .013 * noise.noise(V((c.x * 9, c.y * 9, c.z * 24)))) * paso(900, 1000, y) * (1 - paso(1095, 1112, y)) - .006 * paso(1098, 1114, y) + .004 * noise.noise(c * 11)
prenda('pantalon', CAL, alt(1135), alt(690), .013, -9, (.085, .10), 7, vuelo); o = bpy.data.objects['pantalon']; PA = superficie('pantalon')[0]; wpa = como(o); teñir(o, 'calzon_i', lambda p: abs(p.x) < .085)
for l, s in (('l', 1), ('r', -1)):
    h, k, t_ = H['thigh_' + l], H['calf_' + l], H['foot_' + l]; P = []
    for i in range(30):
        z = mezcla(alt(738), alt(1116), i / 29); c = h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t_, (k.z - z) / (k.z - t_.z)); r = PA.ray_cast(c, V((s, .04, 0))); P.append(r[0] if r[0] else c + V((s * .09, 0, 0)))
    cincha('franja', P, .021, CUERO, PA, .006, peso=wpa, hilos=False)
    # botas: caña alta y lisa que se arruga en el tobillo
    ZA, ZK = alt(1113), alt(1440); eje = lambda z, l=l: H['calf_' + l].lerp(H['foot_' + l], max(0, min(1., (H['calf_' + l].z - z) / (H['calf_' + l].z - H['foot_' + l].z)))); w = lambda p, l=l: {'calf_' + l: (k := paso(H['foot_' + l].z - .01, H['foot_' + l].z + .07, p.z)), 'foot_' + l: 1 - k}
    G = []
    for i in range(40):
        a = 2 * math.pi * i / 40; d = V((math.sin(a), -math.cos(a), 0)); f_ = []
        for j in range(31):
            z = mezcla(ZA, ZK, j / 30); y = 1500 - z / PX; c = eje(z); r = arbol.ray_cast(c, d); r = min(.095, r[3] if r[0] else .06); q = paso(1235, 1290, y) * (1 - paso(1375, 1392, y))
            f_.append(c + d * (max(r + .012, interpola([(1113, .066), (1200, .064), (1300, .050), (1400, .053), (1440, .056)], y)[0]) + q * (.0055 * math.sin(y * .125 + 1.6 * math.sin(a + 1) + s) + .003 * noise.noise(V((d.x * 2, d.y * 2, y * .06)))) + .003 * (y < 1122)))
        G.append(f_)
    for _ in range(2): G = [[(G[i - 1][j] + G[(i + 1) % 40][j] + G[i][j] * 2) / 4 for j in range(31)] for i in range(40)]
    S = lisa(G, lambda p, l=l: p - eje(p.z, l)); chapa('bota', S, 'bota_p', w, 40, 30, g=.008); linea('bota_h', [S(i / 40, .035, .002) for i in range(40)], CUERO, .0018, w, True); linea('bota_c', [S(.5, i / 24, .001) for i in range(25)], CUERO, .0020, w)
    escarpe(l, 'bota_p', 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
    for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.38, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.22, 1.35, paso(-.05, .02, v.co.y))))
    sandalia(l, 'suela_p', False)
    for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.05, 1.22, paso(-.13, -.21, v.co.y)), v.co.y * 1.05 - .002, v.co.z))
    PI = [v.co for v in piezas[-2].data.vertices]; yt, xc = max(p.y for p in PI), H['foot_' + l].x; piezas_arbol = superficie('escarpe_' + l)[0]; xc_ = sum(p.x for p in PI if p.y < -.12) / sum(p.y < -.12 for p in PI); pie_ = {'foot_' + l: 1}
    yp = min(p.y for p in PI) + .075; pesar(tubo('puntera', [q[0] + V((0, 0, .0008)) for x in range(-34, 35, 4) if (q := piezas_arbol.ray_cast(V((xc_ + x * .001, yp + .000012 * x * x, .2)), V((0, 0, -1))))[0]], .0016, 'bota_p', False, 4), lambda p, l=l: {'ball_' + l: 1})
    bloque('tacon', 'suela_p', Matrix.Translation((xc, yt - .036, .000)), (.066, .070, .032), lambda p: pie_, .006)

# --- puños vueltos y guantes
for l in 'lr':
    aro('vuelta', l, 'lowerarm', 'hand', .70, .97, .030, LANA); S = cana(l, 'lowerarm', 'hand', .70, .98, .034, lambda t: .004 * t); linea('vuelta_h', [S(i / 40, .08, .002) for i in range(40)], LANA, .0018, lambda p, l=l: {'lowerarm_' + l: 1}, True)
    s = 1 if l == 'l' else -1; m = H['hand_' + l]; d = (m - H['lowerarm_' + l]).normalized(); corte = lambda c: (m - d * .055 - c).dot(d)
    bm = trozo(lambda c: c.x * s > .2 and corte(c) < .03, [corte], .0035, 1, None, 0); pesar(objeto('guante_' + l, bm, 'guante_p'), pesos_cuerpo)

# --- casco de acero con sus tres estrellas, y las canas que asoman
TOPE = ZO + 86 * PX; RX, RY = CX + .030, CY + .026; ala_ = lambda g: ZO + interpola([(0, .036), (35, .032), (70, -.002), (105, -.034), (150, -.046), (180, -.048)], abs(g))[0]
def casco_(u, v, m=0):
    g = u * 360 - 180; a = math.radians(g); zb = ala_(g); t = min(1, v / .86) * math.pi / 2; k = math.sin(t) ** .92; z = zb + .010 + (TOPE - zb - .010) * math.cos(t) ** .92; f = max(0, (v - .86) / .14); k += f ** 1.5 * mezcla(.17, .10, abs(g) / 180); z -= .010 * f
    return V((k * (RX + m) * math.sin(a), CR.y + .004 - k * (RY + m) * math.cos(a), z + m * math.cos(t)))
o = rejilla('casco', casco_, 72, 24, 'casco_p', True); grosor(o, .004); pesar(o, cabeza); CA = superficie('casco')[0]; pesar(tubo('casco_r', [casco_(i / 80, 1) + V((0, 0, .002)) for i in range(80)], .0036, 'canto_p', True, 6), cabeza)
pesar(rejilla('forro', lambda u, v: (lambda p: V((p.x * .90, CR.y + (p.y - CR.y) * .90, p.z - .002)))(casco_(u, mezcla(.72, .93, v))), 48, 4, KAKI, True), cabeza)
for x in (-34, 0, 34): p = V((x * PX, -1, ZO + (58 - abs(x) * .10) * PX)); k = CA.ray_cast(p, V((0, 1, 0))); n = k[1] if k[1].y < 0 else -k[1]; estrella(k[0] + n * .002, n, .0185 if x else .0200, PLATA, cabeza, .40)
for g in (-78, 78, 140, -140): p = casco_((g + 180) / 360, .80, .001); esfera('remache', p, .0062, 'canto_p', cabeza, (1, 1, 1))
concha('canas', 'cana_p', lambda g: ZO + interpola([(0, .075), (52, .070), (64, .010), (76, -.004), (90, .018), (102, .010), (118, -.052), (150, -.080), (180, -.086)], abs(g))[0], .0055, -.03, 60, 16); quitar(piezas[-1], lambda p: p.z > ZO + .062)

# --- funda abierta sobre la cadera izquierda, colgada del cinto
an = math.radians(56); pf = cinto(an / (2 * math.pi), .5, .010); nf = V((.62, -.78, .03)).normalized(); ab = V((.05, 0, -1)); ab = (ab - nf * ab.dot(nf)).normalized(); la = ab.cross(nf).normalized(); la = la if la.x > 0 else -la
pf = pf + nf * .010; EF = lambda x, y, h=0: pf + la * x + ab * y + nf * h; K = .00100; wf = lambda p: {'funda': 1}  # x hacia fuera, y hacia abajo; K: metros por píxel de la vista de la funda
cor = [(545, 340, 14), (552, 338, 24), (575, 336, 27), (610, 340, 33), (650, 343, 48), (690, 348, 52), (740, 352, 49), (800, 352, 42), (860, 350, 36), (885, 346, 24), (896, 345, 8)]; an_ = lambda y: interpola(cor, y)
o = rejilla('funda', lambda u, v: (lambda y: (lambda c: EF((c[0] - 345 + (2 * u - 1) * c[1]) * K, (y - 604) * K, .004 + .012 * paso(640, 560, y)))(an_(y)))(mezcla(545, 896, v)), 10, 26, CUERO); grosor(o, .006); pesar(o, wf)
def bolsa(u, v, m=0):  # el vaso, abombado y con la boca en curva
    s = 2 * u - 1; y = mezcla(690 - 38 * paso(.2, -1, s) + 6 * s, 890, v); b, c = an_(y); c = c * .90; prof = (.046 * (1 - v) + .036) * (1 - .55 * paso(.88, 1, v)); return EF((b - 345 + s * c) * K, (y - 604) * K, .010 + prof * (1 - abs(s) ** 5) + m)
o = rejilla('vaso', bolsa, 16, 16, CUERO); grosor(o, .0035); pesar(o, wf); linea('vaso_r', [bolsa(i / 16, 0, .003) for i in range(17)], CUERO, .0028, wf)
linea('vaso_h', [bolsa(.09, .08 + .86 * i / 14, .005) for i in range(15)] + [bolsa(.09 + .82 * i / 8, .945, .005) for i in range(1, 8)] + [bolsa(.91, .94 - .86 * i / 14, .005) for i in range(15)], peso=wf)
borde_f = lambda s, y: (lambda c: EF((c[0] - 345 + s * c[1] * .86) * K, (y - 604) * K, .0115 + .012 * paso(640, 560, y)))(an_(y)); linea('funda_h', [borde_f(-1, y) for y in range(690, 548, -12)] + [borde_f(1, y) for y in range(550, 690, 12)], peso=wf)
pesar(saca(rejilla('faja', lambda u, v: bolsa(mezcla(-.02, 1.02, u), mezcla(.12, .29, v), .0055 if 0 < v < 1 else .001), 16, 4, CUERO)), wf)
for v in (.145, .265): linea('faja_h', [bolsa(i / 16, v, .0066) for i in range(1, 16)], peso=wf)
pesar(torno('broche', [(0, .009), (.006, .0078), (.0095, .003), (.0105, 0)], 14, ORO, mira(bolsa(.5, .205, .005), nf)), wf)
pesar(saca(rejilla('correilla', lambda u, v: EF((mezcla(262, 334, u) - 345) * K, (mezcla(646, 668, v) - 604) * K, .017 + .004 * (0 < v < 1)), 6, 3, CUERO)), wf); marco_h(EF((288 - 345) * K, 53 * K, .023), nf, la, .0165, .0150, ORO, wf, .0030)

# --- revólver de acero con cachas de nácar: aquí, en el puño derecho; animar.py lo lleva a la funda
Rm = .30 / 473; m = H['hand_r']; qd = agarre('r'); up = (qd.to_3x3() @ V((0, 0, 1))).normalized(); dr = (H['middle_01_r'] - m).normalized(); dr = (dr - up * dr.dot(up)).normalized(); lt = dr.cross(up); C0 = qd.translation; warm = lambda p: {'arma': 1}
e = lambda x, y, z=0: C0 + dr * (x - 1312) * Rm + up * ((1722 - y) * Rm - .008) + lt * z  # píxeles de la vista de perfil
ejec = lambda x, y: Matrix.Translation(e(x, y)) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4()
def losa(nombre, P, g, mat, bisel=.0012):  # contorno plano con grueso
    bm = bmesh.new(); A, B = [[bm.verts.new(e(x, y, s * g)) for x, y in P] for s in (1, -1)]; bm.faces.new(A); bm.faces.new(B[::-1]); n = len(P)
    for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > .5], offset=bisel, segments=2, affect='EDGES'); return pesar(objeto(nombre, bm, mat, False), warm)
R_ = Rm; pesar(torno('canon', [(0, -4 * R_), (30 * R_, -4 * R_), (30 * R_, 16 * R_), (24 * R_, 17 * R_), (25 * R_, 232 * R_), (22 * R_, 235 * R_), (12 * R_, 235 * R_), (12 * R_, 205 * R_), (0, 205 * R_)], 18, 'acero_p', ejec(1523, 1580)), warm)
pesar(tubo('expulsor', [e(1520, 1613), e(1732, 1613)], 9 * R_, 'pavon_p', False, 8), warm); losa('mira', [(1718, 1556), (1748, 1538), (1748, 1556)], .0016, 'pavon_p', .0004)
pesar(torno('tambor', [(0, 0), (45 * R_, 0), (54 * R_, 7 * R_), (54 * R_, 128 * R_), (47 * R_, 136 * R_), (0, 136 * R_)], 24, 'acero_p', ejec(1384, 1596)), warm)
for i in range(6): a = i * math.pi / 3 + .52; o_ = up * math.cos(a) + lt * math.sin(a); pesar(tubo('acanalado', [e(1418, 1596) + o_ * 53.5 * R_, e(1512, 1596) + o_ * 53.5 * R_], 4.5 * R_, 'pavon_p', False, 6), warm)
losa('armazon', [(1338, 1556), (1366, 1532), (1524, 1532), (1530, 1546), (1380, 1546), (1380, 1648), (1520, 1648), (1520, 1546), (1534, 1546), (1534, 1660), (1400, 1664), (1384, 1690), (1330, 1650)], .0085, 'acero_p')
losa('puente', [(1370, 1530), (1530, 1530), (1530, 1546), (1370, 1546)], .0065, 'acero_p')
losa('espiga', [(1338, 1640), (1388, 1668), (1366, 1716), (1340, 1762), (1352, 1822), (1244, 1834), (1262, 1770), (1300, 1690)], .0095, 'pavon_p')
for s in (1, -1):
    bm = bmesh.new(); P = [(1332, 1642), (1376, 1664), (1356, 1712), (1330, 1762), (1338, 1812), (1256, 1822), (1272, 1766), (1306, 1692)]; c_ = (1314, 1735); A = [bm.verts.new(e(x, y, s * .0085)) for x, y in P]; B = [bm.verts.new(e(mezcla(x, c_[0], .10), mezcla(y, c_[1], .10), s * .0145)) for x, y in P]; n = len(P)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(B); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); pesar(objeto('cacha', bm, 'nacar', False), warm); esc = Matrix.Translation(e(1336, 1684, s * .0140)) @ (lt * s).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(torno('medallon', [(0, .0022), (.0036, .0020), (.0042, .0008), (.0052, .0022), (.0064, .0008), (.0066, -.001)], 14, ORO, esc), warm)
losa('martillo', [(1346, 1560), (1322, 1536), (1284, 1540), (1286, 1528), (1328, 1522), (1364, 1548), (1368, 1580), (1350, 1580)], .0036, 'pavon_p', .0008); pesar(tubo('gatillo', [e(1412, 1662), e(1410, 1684), e(1428, 1706)], 5 * R_, 'pavon_p', False, 6), warm)
pesar(tubo('guardamonte', [e(1378, 1676), e(1382, 1710), e(1404, 1734), e(1436, 1738), e(1470, 1724), e(1488, 1696), e(1486, 1662)], 6.5 * R_, 'acero_p', False, 8), warm)
sc['boca'] = [(1758 - 1312) * Rm, (1722 - 1580) * Rm - .008]
# dónde va enfundado: centro del puño, hacia dónde apunta el cañón y hacia dónde queda lo alto del arma
sc['funda'] = [*pf, *(EF(.084, -.012, .034)), *ab, *(-la)]
# --- fusta: pomo de oro en el puño y vara hacia los dedos; aquí, en la mano izquierda
qi = agarre('l'); c, d = qi.translation, (H['middle_01_l'] - H['hand_l']).normalized(); up = (qi.to_3x3() @ V((0, 0, 1))).normalized(); d = (d - up * d.dot(up)).normalized(); wu = lambda p: {'fusta': 1}; f = lambda t, h=0: c + d * t + up * h
pesar(torno('pomo', [(0, -.026), (.014, -.022), (.0225, -.011), (.025, 0), (.0225, .011), (.014, .021), (.012, .024), (.0145, .027), (.0145, .031), (.011, .034), (.0145, .037), (.0145, .043), (.011, .046), (0, .046)], 20, ORO, mira(f(.055), d)), wu)
pesar(tubo('mango', [f(t) for t in (.098, .13, .20, .235)], .0112, CUERO, False, 10, [.0112, .0112, .0100, .0098]), wu)
for s in (1, -1): linea('trenza', [f(mezcla(.10, .232, i / 48)) + (up * math.cos(s * i * .52) + d.cross(up) * math.sin(s * i * .52)) * .0108 for i in range(49)], 'bota_p', .0024, wu)
g = [f(t) for t in (.23, .33, .43, .53, .60)] + [f(.60 + .030 * math.sin(k), .028 * (1 - math.cos(k))) for k in [i * .42 for i in range(1, 11)]]; pesar(tubo('vara', g, .007, CUERO, False, 8, [.0080, .0076, .0070, .0064, .0060] + [.0060 - .0002 * i for i in range(10)]), wu); esfera('vara_p', g[-1], .0048, CUERO, wu)

quitar(cuerpo, lambda p: .02 < p.z < alt(330) and (por_brazo(p) < 1.7 or p.z < alt(900)) or p.z < .16 or por_brazo(p) > 1.86 or p.z > ZO + .075 or .3 < por_brazo(p) < 1.7 or abs(p.x) > .12 and p.z < ZN - .03)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
