# Viste al Gran Capitán según las vistas de Diego: arnés de acero con filos de oro, faldar carmesí bordado, capa de terciopelo con cenefa de acanto, gorra caída, bengala de mando en la mano y la espada en su vaina a la cadera izquierda.
from ropero import *
material('acero_c', 'metal', (.085, .080, .080), (.290, .280, .285)); material('oro_c', 'metal', (.40, .20, .040), (.80, .46, .13)); material('hoja_c', 'metal', (.30, .30, .31), (.62, .62, .63))
material('terciopelo', 'tela', (.060, .002, .008), (.200, .006, .020)); material('hilo_c', 'tela', (.33, .160, .035), (.66, .37, .105), limpio=True); material('lienzo', 'tela', (.55, .49, .39), (.86, .80, .69), limpio=1)
material('guante_c', 'cuero', (.030, .015, .010), (.100, .054, .038)); material('cinto_c', 'cuero', (.040, .017, .010), (.140, .062, .036)); material('esmalte_c', 'laca', (.090, .003, .009), (.250, .010, .024)); material('lana', 'tela', (.034, .018, .012), (.088, .050, .034))
ACABADO['piel'] = dict(valor=.82, sat=1.10, tinte=(1., .83, .68), barba=ZO); ACABADO['cejas'] = (.10, .065, .045); ACABADO['ojos'] = (.50, .36, .26); random.seed(8)
A_, O_, C_, HI, K_ = 'acero_c', 'oro_c', 'terciopelo', 'hilo_c', 'cinto_c'; PX = ZO / 1375  # metros por píxel de las vistas sin equipo: los ojos mandan
def zv(y): return (1500 - y) * PX  # altura de un píxel de esas vistas
piel = pesos_cuerpo; sig = lambda x: 1 if x > 0 else -1; g_ = lambda x, m, a: math.exp(-((x - m) / a) ** 2)
def roblon(p, d, w, r=.0052): pesar(torno('roblon', [(r * 1.15, -.002), (r, .3 * r), (.72 * r, .62 * r), (0, .8 * r)], 9, O_, mira(p, d)), w)

# --- bordado y relieve de acanto: trazos planos que se enroscan sobre una superficie M(x, y, alto) medida en metros
def rizo(x, y, rumbo, giro, L, n=16, cierra=.72):
    """Camino que sale con un rumbo, en grados, y se enrosca giro grados según avanza."""
    P = [(x, y)]
    for i in range(n): t = (i + .5) / n; a = math.radians(rumbo + giro * t ** 1.35); d = L / n * (1 - cierra * t) / (1 - cierra / 2); x += d * math.cos(a); y += d * math.sin(a); P.append((x, y))
    return P
def trazo(M, P, ancho, mat, peso, alto=.0030, nombre='trazo'):
    n = len(P) - 1; an = ancho if callable(ancho) else lambda t: ancho; PF = ((-.5, -.0015), (0, 1.), (.5, -.0015))
    def f(u, v):
        i = round(u * n); a, b = P[max(0, i - 1)], P[min(n, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; w, h = PF[round(v * 2)]; w *= an(i / n); return M(P[i][0] - dy / L * w, P[i][1] + dx / L * w, h * alto if h > 0 else h)
    pesar(rejilla(nombre, f, n, 2, mat), peso)
gota = lambda a: lambda t: a * (.30 + .70 * math.sin(math.pi * min(1, .12 + 1.02 * t)) ** .8) if t < .84 else a * .58  # fina al nacer, llena en medio y con el botón al final
punta = lambda a: lambda t: a * math.sin(math.pi * min(.98, .16 + .82 * t)) ** .8
def acanto(M, L, W, T, mat, peso, alto=.0030, x0=0, sentido=1):
    """Cenefa: un tallo que ondea a lo largo de x, con una voluta en cada seno y sus hojas. W es el alto de la cenefa y T lo que mide cada voluta."""
    n = max(1, round(L / T)); T = L / n; onda = lambda x: -.30 * W * math.cos(math.pi * (x - x0) / T); trazo(M, [(x0 + L * i / (8 * n), onda(x0 + L * i / (8 * n))) for i in range(8 * n + 1)], .17 * W, mat, peso, alto * .8)
    for i in range(n):
        s = 1 if i % 2 else -1; xa = x0 + (i + (.12 if sentido > 0 else .88)) * T; y = onda(xa); k = sentido
        R = lambda rumbo, giro, L_, a, f=gota, dx=0: trazo(M, rizo(xa + dx * k, y, rumbo if k > 0 else 180 - rumbo, giro if k > 0 else -giro, L_, 11 if f is gota else 5), f(a * W), mat, peso, alto)
        R(-s * 4, -s * 395, 1.62 * W, .27); R(s * 38, s * 120, .66 * W, .27, gota); R(-s * 62, s * 60, .46 * W, .25, punta, .10 * T); R(-s * 30, s * 70, .56 * W, .24, punta, .48 * T)
def penca(M, y0, y1, W, nudos, mat, peso, alto=.0032):
    """Columna de hojas de acanto en parejas, como un candelabro: nudos = [(altura de 0 a 1, tamaño)]."""
    H_ = y1 - y0; trazo(M, [(0, y0 + H_ * i / 20) for i in range(21)], lambda t: (.17 * W * (1 - .5 * t) + .002) * min(1, .15 + 6 * t), mat, peso, alto * .8)
    for v, k in nudos:
        y = y0 + H_ * v
        for s in (1, -1):
            trazo(M, rizo(s * .03 * W, y, 90 - s * 22, -s * 300, 1.75 * W * k, 16), gota(.32 * W * k), mat, peso, alto); trazo(M, rizo(s * .02 * W, y, 90 - s * 8, -s * 70, .80 * W * k, 6), punta(.26 * W * k), mat, peso, alto * 1.15); trazo(M, rizo(s * .02 * W, y - .02 * H_, 90 - s * 66, -s * 170, .70 * W * k, 10), gota(.20 * W * k), mat, peso, alto * .9)
    trazo(M, [(0, y1 - .02 * H_ + .09 * H_ * i / 6) for i in range(7)], punta(.34 * W), mat, peso, alto * 1.2)

# --- debajo: calzas de lana, jubón carmesí y las mangas ahuecadas en el codo
prenda('medias', 'lana', .10, ZC + .02, .005); prenda('jubon', C_, ZC - .02, ZN + .012, .006, .30, (.070, .055), 8)
for l, s in (('l', 1), ('r', -1)):
    h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]; L1, L2 = (c - h).length, (m - c).length; d1, d2 = (c - h).normalized(), (m - c).normalized()
    def manga(u, v):
        t = mezcla(.12, 1.34, v); q = h + d1 * L1 * t if t < 1 else c + d2 * L2 * (t - 1); d = d1.lerp(d2, paso(.8, 1.2, t)).normalized(); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); a = 2 * math.pi * u; k = arbol.ray_cast(q, x * math.cos(a) + y * math.sin(a)); r = min(.075, k[3] if k[0] else .05)
        hin = g_(t, .92, .24); arr = math.sin(34 * t + 1.6 * math.sin(a + 1) + .9 * math.sin(3 * a)) * .0050 * g_(t, .95, .22); return q + (x * math.cos(a) + y * math.sin(a)) * (mezcla(r, max(r, .056), hin) + .010 + .016 * hin + arr) - V((0, 0, .006 * hin))
    w = lambda p, l=l, h=h, c=c, d1=d1, d2=d2, L1=L1: (lambda t: {'clavicle_' + l: .4 * (1 - paso(-.05, .3, t)), 'upperarm_' + l: (1 - .4 * (1 - paso(-.05, .3, t))) * (1 - paso(.84, 1.16, t)), 'lowerarm_' + l: paso(.84, 1.16, t)})(((p - h).dot(d1) if (p - c).dot(d2) < 0 else L1 + (p - c).dot(d2)) / L1)
    pesar(rejilla('manga', manga, 36, 34, C_, True), w)

# --- peto y espaldar de una pieza, con el filo en uve y los dos costados marcados
prenda('peto', A_, zv(548), ZN - .004, .024, .25, (.080, .06), 22, lambda c, n: (.010 * math.exp(-(c.x / .030) ** 2) if c.y < 0 else -.004 * math.exp(-(c.x / .02) ** 2)) * paso(zv(300), zv(420), c.z)); o = bpy.data.objects['peto']; bm = bmesh.new(); bm.from_mesh(o.data)
cortar(bm, lambda p: abs(p.x) - .158 - .07 * (1 - paso(zv(430), zv(350), p.z))); cortar(bm, lambda p: 1 - math.hypot(p.x / .100, (p.z - ZN) / (.105 if p.y < -.03 else .065)))  # sisas y escote
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); bm.to_mesh(o.data); LZ = bordes(bm); bm.free(); pesar(o, rigido); PT = superficie('peto')
SISA = [z_ for z_ in LZ if max(abs(p.x) for p in z_) > .12 and min(abs(p.x) for p in z_) > .06]
for z_ in SISA: pesar(tubo('peto_r', suave(z_, 4, True), .0056, O_, True, 8), rigido)
def en_c(a, z, s=.002): d = cen(math.radians(a), 1, 0); k = PT[0].ray_cast(V((0, -.03, z)) + d * .5, -d); return V((0, -.03, z)) + d * ((.5 - k[3] if k[0] else .13) + s)
def moldura(pts, r=.0050, n=40, w=rigido): pesar(tubo('moldura', suave([en_c(tramo([a for a, _ in pts], i / n), zv(tramo([y for _, y in pts], i / n))) for i in range(n + 1)], 1), r, O_, False, 8), w)
for ce in (0, 180):
    m_ = lambda *P: moldura([(ce + a, y) for a, y in P]); m_((-58, 368), (-44, 384), (-22, 414), (0, 442), (22, 414), (44, 384), (58, 368))
    for s in (1, -1): m_(*[(s * a, y) for a, y in ((64, 398), (56, 424), (46, 462), (38, 505), (35, 545))])
    for s in (1, -1): [(lambda p: roblon(p, p - en_c(ce + s * a, zv(y), -.02), rigido))(en_c(ce + s * a, zv(y), .001)) for a, y in ((52, 362), (59, 412), (30, 538))]
NA = 64; hom_ = caer(.112, -.02, .034); zd, zt_ = zv(326), ZH - .015; yd, yt = en_c(0, zd, .006).y, en_c(180, zt_, .008).y
def cono(i, v): a = 2 * math.pi * i / NA; c, n = math.cos(a), math.sin(a); return V((.076 * n, -.028 - .078 * c, zv(262))).lerp(V((.128 * n, (yd if c > 0 else yt) * abs(c) ** 1.2 - .02 * n * n, mezcla(hom_, zd if c > 0 else zt_, c * c))), v)
def aparta(p, m): q, n = PT[0].find_nearest(p)[:2]; n = n if n.dot(q - V((0, -.02, q.z - .05))) > 0 else -n; return p + n * max(0, m - (p - q).dot(n)) if (p - q).length < .05 else p
GP = [[cono(i, j / 10) for j in range(11)] for i in range(NA)]
for _ in range(10): GP = [[aparta(p, .006 if j > 2 else 0) for j, p in enumerate(f_)] for f_ in GP]; GP = [[(GP[i - 1][j] + GP[(i + 1) % NA][j] + GP[i][max(0, j - 1)] + GP[i][min(10, j + 1)] + GP[i][j] * 2) / 6 if 0 < j < 10 else (GP[i - 1][j] + GP[i][j] * 2 + GP[(i + 1) % NA][j]) / 4 for j in range(11)] for i in range(NA)]
GS = lisa(GP, lambda p: V((p.x, p.y, .15))); gola = lambda u, v: GS(u, v, .001); wg = lambda p: {'spine_03': 1 - (k := .4 * paso(.08, .13, abs(p.x))), 'clavicle_' + ('l' if p.x > 0 else 'r'): k}; chapa('gola', GS, A_, wg, NA, 10)
for v, r in ((0, .0050), (.45, .0026), (1, .0056)): pesar(tubo('gola_r', [gola(i / 64, v) + V((0, 0, .003)) for i in range(64)], r, O_ if v != .45 else A_, True, 8), wg)
pesar(rejilla('gorjal', lambda u, v: (lambda a: V((mezcla(.080, .070, v) * math.sin(a), -.030 - mezcla(.080, .072, v) * math.cos(a) + .012 * v, mezcla(gola(u, 0).z - .004, zv(236) + .012 * (1 - math.cos(a)) / 2, v))))(2 * math.pi * u), 64, 6, A_, True), lambda p: {'neck_01': .35, 'spine_03': .65}); GJ = [v.co.copy() for v in piezas[-1].data.vertices if v.index % 7 == 6]
pesar(tubo('gorjal_r', GJ, .0046, O_, True, 8), lambda p: {'neck_01': .35, 'spine_03': .65})
for i in range(9): u = (i - 4) / 26 % 1; p = gola(u, .80); roblon(p + V((0, 0, .004)), V((p.x, p.y, .10)), wg, .0044)

# --- launas de la cintura, cinto y escarcelas de tres launas
SZ = silueta(zv(640), zv(520)); LAM = [max(talle(2 * math.pi * i / 96, z) for z in (zv(555), zv(585), zv(610), zv(640))) for i in range(96)]
for _ in range(6): LAM = [(LAM[i - 1] + LAM[i] * 2 + LAM[(i + 1) % 96]) / 4 for i in range(96)]
lam = lambda a: (lambda x: mezcla(LAM[int(x) % 96], LAM[(int(x) + 1) % 96], x % 1))(a / (2 * math.pi) % 1 * 96); pico = lambda a: 7 * math.exp(-(math.sin(a) / .30) ** 2)
def aro_(nombre, y0, y1, r0, r1, mat, ribete=None, g=.004, w=tronco, baja=1, arr=0):
    f = lambda u, v, m=0: cen(2 * math.pi * u, lam(2 * math.pi * u) + mezcla(r0, r1, v) + m, zv(mezcla(y0, y1, v) + baja * pico(2 * math.pi * u))); o = rejilla(nombre, f, 96, 4, mat, True); grosor(o, g); pesar(o, w)
    if ribete: pesar(tubo(nombre + '_r', [f(i / 96, 1, .004) for i in range(96)], .0054, ribete, True, 8), w)
    return f
pesar(tubo('peto_b', [cen(a, max(lam(a) + .020, (en_c(math.degrees(a), zv(545), .004) - V((0, 0, zv(545)))).to_2d().length), zv(541 + pico(a))) for a in [2 * math.pi * i / 96 for i in range(96)]], .0060, O_, True, 8), tronco)
aro_('launa', 540, 578, .012, .026, A_, O_); aro_('launa2', 574, 612, .016, .034, A_, O_); CI = aro_('cinto', 618, 655, .034, .040, K_, None, .006, baja=0)
for s in (1, -1):
    for ce in (0, 180): a = math.radians(ce + s * 33); [roblon(cen(a, lam(a) + r, zv(y)), cen(a, 1, 0), tronco, .0044) for y, r in ((568, .027), (602, .034))]
hx = CI(.0, .5, .012); an, al = 34 * PX, 40 * PX / 1.1
pesar(tubo('hebilla', [hx + V((sx * an, -.002, sz * al)) for sx, sz in ((-1, -1), (0, -1.02), (1, -1), (1.02, 0), (1, 1), (0, 1.02), (-1, 1), (-1.02, 0)) for _ in (0, 1, 2, 3)], .0066, O_, True, 8), tronco); pesar(tubo('hebilla_p', [hx + V((-an, -.004, 0)), hx + V((.004, -.008, 0))], .0044, O_, False, 6), tronco)
for i in range(6): p = CI(.055 + .014 * i, .5, .005); roblon(p, V((p.x, p.y, 0)), tronco, .0030)
R_t = lambda a, z: lam(a) + .020 + .070 * paso(zv(655), zv(900), z)  # campana del faldar
for s in (1, -1):
    for i, (y0, y1, a0) in enumerate(((800, 880, 40), (728, 797, 34), (652, 728, 24))):
        a0_, a1_ = math.radians(a0), math.radians(180 - a0)
        def esc(u, v, m=0, i=i): a = mezcla(a0_, a1_, u); z = zv(mezcla(y0, y1, v) + 8 * abs(math.cos(a)) * v); return cen(s * a, R_t(a, z) + .012 + .006 * v + .0035 * i + m, z)
        o = rejilla('escarcela', esc, 30, 6, A_); grosor(o, .004); pesar(o, tronco); can = [esc(0, j / 6, .003) for j in range(7)] + [esc(k / 30, 1, .003) for k in range(1, 30)] + [esc(1, 1 - j / 6, .003) for j in range(7)]; pesar(tubo('escarcela_r', can, .0054, O_, False, 8), tronco)
        for u in (.07, .93): p = esc(u, .78, .005); roblon(p, V((p.x, p.y, .02)), tronco)

# --- faldar de terciopelo: el paño de debajo y encima la tira bordada en punta, por delante y por detrás
for ce, sy in ((0, -1), (math.pi, 1)):
    def paño(x, z, m=0): a = x / .195 * (1 if sy < 0 else -1); return cen(ce + a, R_t(a, z) - .010 + m, z)
    bajo = lambda x: mezcla(945, 868, min(1, max(0, (abs(x) / PX - 62) / 72)))
    def P1(u, v, m=0): x = (2 * u - 1) * 138 * PX; return paño(x, zv(mezcla(640, bajo(x), v)), .0045 * math.sin(60 * x) * v + m)
    o = rejilla('faldar', P1, 28, 16, C_); grosor(o, .003); pesar(o, tronco); pesar(tubo('faldar_r', [P1(i / 28, .985, .003) for i in range(29)], .0055, HI, False, 6), tronco)
    fin_ = lambda x: 1086 - 56 * min(1, abs(x) / (62 * PX))
    def P2(u, v, m=0): x = (2 * u - 1) * mezcla(50, 63, v) * PX; return paño(x, zv(mezcla(646, fin_(x), v)), .016 + m)
    o = rejilla('tira', P2, 12, 26, C_); grosor(o, .003); pesar(o, tronco); borde_t = [P2(0, j / 24, .003) for j in range(25)] + [P2(k / 12, 1, .003) for k in range(1, 12)] + [P2(1, 1 - j / 24, .003) for j in range(25)]
    MT = lambda x, y, m=0: paño(x, y, .0195 + m); L2_ = lambda u, v, m=0: P2(u, v, .003 + m)
    for u in (.06, .94): relieve('tira_r', L2_, [(u, j / 24 * (.985 if j == 24 else 1)) for j in range(25)], .0125, HI, tronco, .0045)
    relieve('tira_r', L2_, [(k / 12, .985) for k in range(13)], .0135, HI, tronco, .0045)
    penca(MT, zv(1040), zv(690), 46 * PX, ((.17, 1.05), (.33, .55), (.50, 1.), (.65, .72), (.80, .72), (.90, .5)), HI, tronco)

# --- hombreras: una bóveda y tres launas que bajan por el brazo
for l, s in (('l', 1), ('r', -1)):
    h, c = H['upperarm_' + l], H['lowerarm_' + l]; d = (c - h).normalized(); Q = (h + V((-s * .092, .004, -.018)), h + V((s * .018, .002, -.004)), h + d * .245); cur = lambda t: Q[0] * (1 - t) ** 2 + Q[1] * 2 * t * (1 - t) + Q[2] * t * t
    def hom(u, t, m=0, amp=112):
        a = math.radians((2 * u - 1) * amp); e = (cur(min(1, t + .01)) - cur(t - .01)).normalized(); f = V((s * .5, 0, .8)); f = (f - e * f.dot(e)).normalized(); k = e.cross(f); r = interpola([(-.05, .076), (.08, .094), (.25, .106), (.42, .104), (.6, .094), (1, .080)], t)[0]; return cur(t) + (f * math.cos(a) + k * math.sin(a) * mezcla(1.02, .92, t)) * (r + m)
    wh = lambda p, l=l, h=h, d=d: (lambda t: {'clavicle_' + l: .65 * (1 - t), 'spine_03': .10 * (1 - t), 'upperarm_' + l: .25 + .75 * t})(paso(-.05, .10, (p - h).dot(d)))
    for i, (t0, t1, amp, m) in enumerate(((.80, 1.0, 84, 0), (.63, .83, 88, .003), (.45, .66, 92, .006), (-.02, .50, 104, .010))):
        amp_ = (lambda u, v, amp=amp: amp) if i < 3 else (lambda u, v: mezcla(100, 90, v)); pic = lambda u: (.06 if i == 3 else .02) * (2 * abs(u - .5)) ** 3
        def pz(u, v, mm=0): v_ = mezcla(t0, t1 + pic(u), v); return hom(u, v_, m + .004 * v + mm, amp_(u, v))
        o = rejilla('hombrera', pz, 26, 12 if i == 3 else 5, A_); grosor(o, .004); pesar(o, wh); nv = 12; can = [pz(0, j / nv, .003) for j in range(nv + 1)] + [pz(k / 26, 1, .003) for k in range(1, 26)] + [pz(1, 1 - j / nv, .003) for j in range(nv + 1)]
        if i == 3: can += [pz(1 - k / 26, 0, .003) for k in range(1, 26)]
        pesar(tubo('hombrera_r', can, .0054, O_, i == 3, 8), wh)
        for u in (.08, .92): p = pz(u, .80, .005); roblon(p, p - cur(mezcla(t0, t1, .8)), wh, .0048)
    pesar(tubo('correa_b', [h + d * .245 + q for q in [(V((0, -1, 0)) * math.cos(a) + d.cross(V((0, -1, 0))) * math.sin(a)) * .078 for a in [2 * math.pi * i / 28 for i in range(28)]]], .0065, K_, True, 6), lambda p, l=l: {'upperarm_' + l: 1})

# --- brazales con sus filos y guantes de cuero
for l, s in (('l', 1), ('r', -1)):
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .20, .93, .011, lambda t: .016 * (1 - t) ** 1.6 + .004 * paso(.85, 1, t)); chapa('brazal', S, A_, w, 40, 12); chapa('brazal2', S, A_, w, 40, 5, .005, 0, .42)
    for v, an, m in ((.012, .015, .012), (.20, .008, .009), (.41, .015, .012), (.975, .015, .009)): relieve('brazal_r', S, vuelta(v, 40), an, O_, w, m, True)
    e, m = H['lowerarm_' + l], H['hand_' + l]; da = (m - e).normalized(); corte = lambda p, m=m, da=da: -.030 - (p - m).dot(da)
    bm = trozo(lambda c, s=s, corte=corte: c.x * s > .2 and corte(c) < .03, [corte], .0032, 1, None, 0); pesar(objeto('guante_' + l, bm, 'guante_c'), pesos_cuerpo)
    G_ = cana(l, 'lowerarm', 'hand', .90, 1.06, .009, lambda t: .003 * math.sin(5 * math.pi * t), 32, 10); pesar(rejilla('guante_v', lambda u, v: G_(u, v, .0025 * math.sin(4 * math.pi * u + 9 * v)), 32, 10, 'guante_c', True), lambda p, l=l: {'lowerarm_' + l: .6, 'hand_' + l: .4})

# --- quijotes, rodilleras y grebas, cortados de una misma superficie de la pierna
for l, s in (('l', 1), ('r', -1)):
    h, k, t = H['thigh_' + l], H['calf_' + l], H['foot_' + l]; Z0, Z1 = zv(735), zv(1392); NG = 60
    def eje_p(z): return h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t, min(1, (k.z - z) / (k.z - t.z)))
    def cruda(u, v): a = 2 * math.pi * u; z = mezcla(Z0, Z1, v); c = eje_p(z); e = V((math.sin(a), -math.cos(a), 0)); k_ = arbol.ray_cast(V((c.x, c.y, z)), e); return min(.105, k_[3] if k_[0] else .06)
    R = [[cruda(i / 48, j / NG) for j in range(NG + 1)] for i in range(48)]
    for _ in range(5): R = [[(R[i - 1][j] + R[(i + 1) % 48][j] + R[i][max(0, j - 1)] + R[i][min(NG, j + 1)] + 2 * R[i][j]) / 6 for j in range(NG + 1)] for i in range(48)]
    def pt(i, j): a = 2 * math.pi * i / 48; z = mezcla(Z0, Z1, j / NG); c = eje_p(z); return V((c.x, c.y, z)) + V((math.sin(a), -math.cos(a), 0)) * (R[i][j] + .012 + .003 * math.cos(a) ** 8 * (math.cos(a) > 0))
    LEG = lisa([[pt(i, j) for j in range(NG + 1)] for i in range(48)], lambda p: V((*(p - eje_p(p.z)).to_2d(), 0))); vy = lambda y: (y - 735) / (1392 - 735)
    fr = lambda u: abs((u + .5) % 1 - .5) * 2  # 0 delante, 1 detrás
    def placa(nombre, y0, y1, w, nu, nv, mas=0, abre=1., rib=(0, 1), bulto=lambda q, v: 0, g=.004):  # y0 e y1 son funciones de fr(u); abre, cuánto rodea la pierna
        S = lambda u, v, m=0: (lambda x: LEG(x, vy(mezcla(y0(fr(x)), y1(fr(x)), v)), mas + bulto(fr(x) / abre, v) + m))((u - .5) * abre); chapa(nombre, S, A_, w, nu, nv, 0, 0, 1, abre == 1., g)
        for v in rib: relieve(nombre + '_r', S, [(i / (nu + 0), v) for i in range(nu if abre == 1. else nu + 1)], .0125, O_, w, .0085, abre == 1.)
        if abre < 1: [relieve(nombre + '_c', S, [(u, j / nv) for j in range(nv + 1)], .009, O_ if rib else A_, w, .0075) for u in (.01, .99)]
        return S
    wt, wc, wr = (lambda p, l=l: {'thigh_' + l: 1}), (lambda p, l=l: {'calf_' + l: 1}), rodilla(l)
    placa('quijote', lambda q: 735, lambda q: 985, wt, 40, 14, 0, 1., ())
    placa('greba', lambda q: 1092, lambda q: 1352 + 36 * paso(0, .6, q), wc, 44, 26, 0, 1., (1,), lambda q, v: .006 * paso(.92, 1, v))
    S = placa('greba_u', lambda q: 1088, lambda q: mezcla(1184, 1128, paso(0, .42, q) ** .8), wc, 44, 7, .005, 1., (1,))
    relieve('greba_c', LEG, [(0, vy(y)) for y in range(1186, 1352, 8)], .0085, O_, wc, .006)
    placa('rod_a', lambda q: mezcla(960, 992, min(1, q / .6)), lambda q: 1015, lambda p, l=l: {'thigh_' + l: .75, 'calf_' + l: .25}, 28, 5, .010, .62, (0,))
    placa('rod_b', lambda q: 1062, lambda q: mezcla(1116, 1078, min(1, q / .6)), lambda p, l=l: {'thigh_' + l: .25, 'calf_' + l: .75}, 28, 5, .010, .62, (1,))
    bl = lambda q, v: .024 * math.sin(math.pi * v) ** .8 * max(0, 1 - q ** 2.4) ** .7; ROD = placa('rodillera', lambda q: mezcla(986, 1008, min(1, q / .56)), lambda q: mezcla(1088, 1064, min(1, q / .56)), wr, 30, 14, .014, .56, (0, 1), bl)
    relieve('rod_c', ROD, recta((.5, .03), (.5, .97), 14), .0100, O_, wr, .0065)
    for u in (.10, .90):
        for v, y in ((.0, 990), (0, 1090)): p = LEG((u - .5) * .6, vy(y), .015); roblon(p, p - V((*eje_p(p.z).to_2d(), p.z)), wt if y < 1000 else wc, .0046)
    for y, w in ((985, wt), (1078, wc)): relieve('correa_p', LEG, [(mezcla(.27, .73, i / 14), vy(y)) for i in range(15)], .026, K_, w, .012); p = LEG(.5, vy(y), .013); pesar(tubo('hebilla_c', [p + V((a * .016, 0, b * .015)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for _ in (0, 1)], .0030, O_, True, 5), w)
    TO = cana(l, 'calf', 'foot', .76, 1.08, .010, lambda q: .004 * q, 32, 10); wto = lambda p, l=l, t=t: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(t.z + .08, t.z, p.z)); chapa('tobillo', TO, A_, wto, 32, 10); relieve('tobillo_r', TO, vuelta(.42, 32), .009, O_, wto, .006, True)
    # escarpes de launas, con suela y tacón
    escarpe(l, A_, 0); o = bpy.data.objects['escarpe_' + l]; vs = o.data.vertices; ya, yb = min(v.co.y for v in vs), max(v.co.y for v in vs); wp = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}
    XM = lambda y: (lambda q: (min(q) + max(q)) / 2)([v.co.x for v in vs if abs(v.co.y - y) < .02] or [t.x])
    for v in vs:  # puntera más larga y afilada
        k_ = paso(ya + .075, ya, v.co.y); v.co.x = mezcla(v.co.x, XM(v.co.y), .30 * k_); v.co.y -= .016 * k_
    o.data.update(); ES = superficie('escarpe_' + l)
    for j, y in enumerate((ya + .062, ya + .098, ya + .134, ya + .168, ya + .200)):
        can = []
        for i in range(21): a = math.pi * mezcla(.06, .94, i / 20); e = V((math.cos(a), 0, math.sin(a))); y_ = y + .016 * abs(math.cos(a)) ** 1.5; o_ = V((XM(y_), y_, .012)); k_ = ES[0].ray_cast(o_ + e * .2, -e); can.append(k_[0] + e * .0015 if k_[0] else o_ + e * .04)
        pesar(tubo('launa_e', suave(can, 1), .0050, O_, False, 8), wp)
    pie = [v.co for v in vs if v.co.z < .05]; lados = []
    for i in range(29): y = mezcla(min(p.y for p in pie) + .002, max(p.y for p in pie) - .004, i / 28); xs = [p.x for p in pie if abs(p.y - y) < .012]; lados.append((y, min(xs) - .003, max(xs) + .003))
    C = suave([V((a, y, 0)) for y, a, _ in lados] + [V((b, y, 0)) for y, _, b in lados[::-1]], 2, True); mm = sum(C, V()) / len(C); n = len(C)
    PS = ((0, .014), (1., .014), (1.03, .010), (1.03, -.004), (0, -.004)); pesar(rejilla('suela', lambda u, v: (lambda p, q: V((*mm.lerp(p, q[0]).to_2d(), q[1])))(C[round(u * n) % n], PS[round(v * 4)]), n, 4, K_, True), wp)
    TC = [p for p in C if p.y > yb - .080]; mt = sum(TC, V()) / len(TC); pesar(rejilla('tacon', lambda u, v: (lambda p, q: V((*mt.lerp(p, q[0]).to_2d(), q[1])))(TC[round(u * len(TC)) % len(TC)], ((1.04, .004), (1.0, -.016), (0, -.016))[round(v * 2)]), len(TC), 2, K_, True), wp)

# --- vaina a la cadera izquierda, algo echada atrás; `envaina` lleva la espada de la mano a su sitio dentro de ella
q = agarre('r'); BOCA, FIN_ = .090, .860  # la hoja va de aquí a aquí desde el centro del puño
AH = math.radians(74); G0 = cen(AH, lam(AH) + .098, zv(655)); ab = V((.10, .20, -.97)).normalized(); xv = V((-.75, -.65, 0)); xv = (xv - ab * xv.dot(ab)).normalized(); F = Matrix.Translation(G0 - ab * BOCA) @ Matrix((xv, ab.cross(xv), ab)).transposed().to_4x4()
sc['envaina'] = [x for f in F @ q.inverted() for x in f]; sc['vaina'] = [*(F @ V((0, 0, BOCA))), *ab]; vn = lambda p: {'vaina': 1}
def ovalo_(perfil, mat, nu=32, k=.42): n = len(perfil) - 1; return pesar(rejilla('funda', lambda u, v: (lambda r, z: F @ V((r * math.copysign(abs(math.cos(2 * math.pi * u)) ** .9, math.cos(2 * math.pi * u)), k * r * math.sin(2 * math.pi * u), z)))(*perfil[round(v * n)]), nu, n, mat, True), vn)
ovalo_([(.022, .100), (.0290, .090), (.0325, .092), (.0325, .112), (.0300, .116)], O_); ovalo_([(.0285, .112), (.0280, .300), (.0250, .600), (.0215, .800)], K_); ovalo_([(.0215, .775), (.0255, .778), (.0255, .792), (.0235, .796), (.0190, .850), (.0100, .895), (.0035, .905), (0, .906)], O_)
cara = lambda c: lambda x, y, m=0: F @ V((x, c * (.42 * .0300 * math.sqrt(max(.05, 1 - (x / .0315) ** 2)) + .0012 + m), -y))
for c in (1, -1):
    M = cara(c); PL = [(-.025, -.112), (-.025, -.165), (-.012, -.182), (0, -.206), (.012, -.182), (.025, -.165), (.025, -.112)]; pesar(rejilla('brocal', lambda u, v: (lambda x: M(x, mezcla(-.110, interpola([(0, -.206), (.012, -.182), (.025, -.165)], abs(x))[0], v), .0012))((2 * u - 1) * .025), 10, 8, O_), vn); trazo(M, [tuple(tramo([p[k] for p in PL], i / 24) for k in (0, 1)) for i in range(25)], .0042, O_, vn, .0042)
    penca(lambda x, y, m=0: M(x, y, m + .0014), -.186, -.128, .017, ((.25, .8), (.62, .65)), O_, vn, .0020); penca(lambda x, y, m=0: M(x, y, m - .0030), -.878, -.805, .012, ((.30, .8), (.65, .8)), O_, vn, .0020)
    for s in (1, -1): trazo(M, [(s * .0235, -.215 - .55 * i / 20) for i in range(21)][:21], .0016, 'lienzo', vn, .0004)
for z in (.108, .165): p = F @ V((0, -.42 * .030, z)); q_ = CI(AH / (2 * math.pi) + (.05 if z > .13 else -.06), .6, .004); pesar(tubo('tiro', [q_.lerp(p, i / 6) + V((0, 0, -.018 * math.sin(math.pi * i / 6))) for i in range(7)], .0062, K_, False, 6), lambda p: {'vaina': .5, 'pelvis': .5})

# --- espada: pomo de roseta, puño de cuero con alambre de oro, guardamano y gavilán en voluta, y hoja larga con su acanaladura
mano = lambda p: {'arma': 1}; mango = lambda n, P, m, k: pesar(torno(n, P, k, m, q), mano); mango('puno', [(0, -.068), (.0140, -.066), (.0165, -.035), (.0155, .000), (.0165, .035), (.0140, .062), (0, .064)], 'guante_c', 16)
pesar(tubo('alambre', [q @ V((.0170 * math.cos(a), .0170 * math.sin(a), mezcla(-.060, .058, a / (12 * math.pi)))) for a in [12 * math.pi * i / 110 for i in range(111)]], .0017, O_, False, 5), mano)
mango('cuello_p', [(.012, -.078), (.0190, -.076), (.0190, -.068), (.013, -.064)], O_, 18)
PO = q @ Matrix.Translation((0, 0, -.102)); pesar(torno('pomo', [(0, -.0150), (.018, -.0145), (.0262, -.009), (.0285, 0), (.0262, .009), (.018, .0145), (0, .0150)], 32, O_, PO @ Matrix.Rotation(math.pi / 2, 4, 'X')), mano)
for c in (1, -1):
    for i in range(10): a = 2 * math.pi * i / 10; esfera('petalo', PO @ V((.0135 * math.cos(a), c * .0148, .0135 * math.sin(a))), .0046, O_, mano)
    esfera('boton', PO @ V((0, c * .0155, 0)), .0062, O_, mano)
pesar(rejilla('guarda', lambda u, v: q @ (lambda a, f: V((.040 * f[0] * math.cos(a), .0205 * f[0] * math.sin(a), f[1])))(2 * math.pi * u, ((0, .062), (.90, .062), (1.05, .068), (1.05, .074), (.80, .080), (.55, .092), (0, .096))[round(v * 6)]), 32, 6, O_, True), mano)
gav = lambda P, r, n=24: pesar(tubo('gavilan', suave([q @ V([tramo([p[k] for p in P], i / n) for k in range(3)]) for i in range(n + 1)], 2), r, O_, False, 9, [r * (1.15 - .35 * abs(2 * i / n - 1)) for i in range(n + 1)]), mano)
gav([(.030, 0, .070), (.058, 0, .066), (.078, 0, .036), (.082, 0, -.010), (.074, 0, -.056), (.050, 0, -.086), (.024, 0, -.094)], .0072); gav([(-.030, 0, .070), (-.056, 0, .078), (-.076, 0, .072), (-.082, 0, .056), (-.072, 0, .048), (-.064, 0, .056)], .0060, 18); esfera('gav_b', q @ V((.052, 0, .080)), .0085, O_, mano); esfera('gav_b', q @ V((-.066, 0, .058)), .0075, O_, mano)
SH = ((1, 0), (.66, .62), (.34, .95), (.12, .40), (0, .34), (-.12, .40), (-.34, .95), (-.66, .62))
def acero(u, v): i = round(u * 16) % 16; x, y = SH[i] if i < 8 else (lambda p: (-p[0], -p[1]))(SH[i - 8]); y = mezcla(y, math.copysign(.9 * (1 - abs(x)), 1 if i < 8 else -1), paso(.62, .74, v)); an = mezcla(.0185, .0095, v / .93) if v < .93 else .0095 * ((1 - v) / .07) ** .7; return q @ V((an * x + .0002 * x, .0048 * (1 - .45 * v) * y * (1 if v < .99 else .2), mezcla(.085, FIN_, v)))
pesar(rejilla('hoja_e', acero, 16, 20, 'hoja_c', True), mano)

# --- bengala: bastón de mando con la mitad de arriba vestida de acanto
ARR, ABA = .270, .430; wb = lambda p: {'baston': 1}; tb = lambda n, P, m, k=24: pesar(torno(n, P, k, m, q), wb); MB = .0165
tb('bengala', [(MB, -ABA + .06), (MB, ARR - .06)], 'esmalte_c')
def aros_b(z, k=1): tb('bengala_a', [(MB, z - .013 * k), (.0205, z - .012 * k), (.0215, z - .007 * k), (.0190, z - .003 * k), (.0190, z + .003 * k), (.0215, z + .007 * k), (.0205, z + .012 * k), (MB, z + .013 * k)], O_)
aros_b(-.075); aros_b(ARR - .062, 1.2); aros_b(-ABA + .068, 1.2)
def perilla_b(z, r, alto, s): pesar(rejilla('bengala_p', lambda u, v: (lambda a, f: q @ V(((r * math.sin(f) ** .85 * (1 - .10 * abs(math.cos(7 * a)) ** 5) + .003) * math.cos(a), (r * math.sin(f) ** .85 * (1 - .10 * abs(math.cos(7 * a)) ** 5) + .003) * math.sin(a), z - s * alto * math.cos(f))))(2 * math.pi * u, math.pi * mezcla(.10, .97, v)), 56, 12, O_, True), wb); tb('bengala_c', [(0, z + s * alto * .9), (.009, z + s * alto * .95), (.006, z + s * alto * 1.10), (.0095, z + s * alto * 1.22), (.0095, z + s * alto * 1.38), (.005, z + s * alto * 1.50), (0, z + s * alto * 1.52)], O_, 16)
perilla_b(ARR - .012, .0345, .034, 1); perilla_b(-ABA + .030, .0235, .028, -1)
MV = lambda f: lambda x, y, m=0: (lambda a: q @ V(((MB + .0005 + m) * math.cos(a), (MB + .0005 + m) * math.sin(a), x)))(f + y / MB)
for f in (0, math.pi): acanto(MV(f), ARR - .080 + .062, .034, .052, O_, wb, .0034, -.062)

# --- lechuguilla corta
def ochos(u, v, n, r0, r1, alto, abre): g = 2 * math.pi * n * u; k = paso(0, .55, v); t = 2 * math.pi * u + abre * math.sin(2 * g) * k; r = mezcla(r0, r1, v) + .10 * (r1 - r0) * math.cos(2 * g) * k; return V((r * math.sin(t), -r * math.cos(t), alto * k * math.tanh(1.8 * math.sin(g)) / .947))
GO = Matrix.Translation((0, -.022, zv(222))) @ Matrix.Rotation(math.radians(9), 4, 'X'); wl = lambda p: {'neck_01': .6, 'spine_03': .4}
o = rejilla('lechuguilla', lambda u, v: GO @ (ochos(u, v, 22, .062, .102, .013, .050) + V((0, 0, .010 * v))), 396, 6, 'lienzo', True); grosor(o, .0028); pesar(o, wl); pesar(rejilla('cabezon', lambda u, v: GO @ V((.069 * math.sin(2 * math.pi * u), -.072 * math.cos(2 * math.pi * u), mezcla(-.045, .008, v))), 40, 4, 'lienzo', True), wl)

# --- barba corta, bigote y melena ondulada hasta la nuca
PELO = (.040, .021, .012); 
for p in base.polygons:  # mechones cortos pegados a la cara; el pie de la barba va pintado en la piel
    c, n = p.center, p.normal; x, z = abs(c.x), c.z - ZO
    if n.y > .35 or c.y > CR.y or x > .080 or not -.132 < z < (-.060 if x < .046 else -.052 - .9 * (.080 - x)) or x < .027 and -.096 < z < -.066: continue
    for _ in range(1):
        L = .014 + .016 * math.exp(-(x / .030) ** 2) * paso(-.092, -.115, z); o_ = c + V((random.uniform(-.004, .004), 0, random.uniform(-.004, .004))); mechon('barba', [fuera_de(o_ + n * .0045 * math.sin(math.pi * .75 * t) + V((-c.x * .45 * t * t, .004 * t * (x > .04), -L * t)), .0012) for t in (0, .33, .67, 1)], .0050, cabeza, tuple(k * random.uniform(.8, 1.3) for k in PELO), .4)
for s in (1, -1):
    for i in range(7):
        e = (i - 3) / 3; l = []
        for k in range(9): t = k / 8; x = .003 + .040 * t; z = ZO + interpola([(0, -.0610), (.4, -.0670), (.75, -.0760), (1, -.0900)], t)[0] - .0060 * e * (1 - .5 * t); q_ = arbol.ray_cast(V((s * x, -.6, z)), V((0, 1, 0)))[0]; l.append(V((s * x, q_.y - .0025 - .0055 * (1 - e * e) * math.sin(math.pi * min(1, t + .2)), z)))
        mechon('bigote', l, .0036, cabeza, PELO, .5)
for cp, n, r in ((0, 30, .0098), (1, 30, .0090), (2, 28, .0082), (3, 24, .0074)):
    for i in range(n):
        A = mezcla(64, 296, (i + .5 * (cp % 2)) / (n - .5)) + random.uniform(-4, 4); g = math.radians(A); de = V((math.sin(g), -math.cos(g), 0)); ot = V((math.cos(g), math.sin(g), 0)); fase = random.uniform(0, 6.28); at = abs(math.cos(g)); z0, z1 = ZO + mezcla(.040, .030, at) - .010 * cp, ZO - mezcla(.085, .100, at) + .022 * cp + random.uniform(-.012, .008); l = []
        for k in range(12):
            t = k / 11; sale = .005 + .0085 * cp + .020 * math.sin(math.pi * min(1, t * .85)) + .014 * paso(.6, 1, t); b = paso(.05, .4, t); l.append(fuera_de(V((de.x * (CX + sale), CR.y + de.y * (CY * .97 + sale), mezcla(z0, z1, t))) + ot * .013 * math.sin(fase + 11 * t) * b + de * .009 * math.cos(fase + 11 * t) * b, .006 + .005 * cp))
        mechon('melena', l, r, cabeza, tuple(c * random.uniform(.8, 1.4) for c in PELO), .55)

# --- gorra de terciopelo que cae hacia su derecha, con galón y roseta
GB = Matrix.Translation((0, CR.y + .004, ZO + .052)) @ Matrix.Rotation(math.radians(-7), 4, 'X') @ Matrix.Rotation(math.radians(-7), 4, 'Y'); RX, RY = CX + .021, CY + .019
band = lambda u, v, m=0: (lambda a: GB @ V(((RX + m) * math.sin(a), -(RY + m) * math.cos(a), mezcla(-.014, .016, v))))(2 * math.pi * u)
o = rejilla('gorra_b', lambda u, v: band(u, mezcla(-.35, 1.1, v), -.001), 72, 5, C_, True); grosor(o, .004); pesar(o, cabeza); chapa('galon', lambda u, v, m=0: band(u, v, .004 + m), HI, cabeza, 72, 3, .001, .05, .95)
for v in (.05, .95): pesar(tubo('galon_r', [band(i / 72, v, .006) for i in range(72)], .0026, O_, True, 6), cabeza)
acanto(lambda x, y, m=0: band(x / (2 * math.pi * (RX + RY) / 2), .5 + y / .030, .0052 + m), 2 * math.pi * (RX + RY) / 2, .017, .030, O_, cabeza, .0018)
CAE = math.radians(-112)  # hacia dónde se vence: su derecha y algo atrás
def bolsa(u, v):
    a = 2 * math.pi * u; k = math.cos(a - CAE); r, z = interpola([(0, 1.0, .012), (.10, 1.16, .012), (.22, 1.36, .018), (.34, 1.47, .034), (.46, 1.42, .056), (.60, 1.18, .078), (.75, .82, .094), (.88, .42, .102), (1, 0, .104)], v); b = math.sin(math.pi * min(1, v * 1.35)) ** .8
    pl = (.030 * math.sin(7 * a + 1.5 * math.sin(2 * a) + 2.2 * v) + .022 * math.sin(11 * a + 1.1 - 3 * v)) * b * (1 - .5 * v); r += pl + .13 * b * max(0, k); p = V((RX * r * math.sin(a), -RY * r * math.cos(a), z + .016 * pl / .03 * .35)); caida = b * (.5 + .5 * k) ** 1.6; m = paso(0, .5, v) * .022
    return GB @ (p + V((math.sin(CAE) * m, -math.cos(CAE) * m, -.050 * caida + .010 * b * max(0, -k))))
o = rejilla('gorra', bolsa, 120, 34, C_, True); pesar(o, cabeza)
u_ = -.095; p = band(u_, 1.05, .012); RO = mira(p, V((p.x * 1.1, p.y - CR.y, .012))); r = .0225
pesar(torno('roseta', [(0, .10 * r), (r * .80, .10 * r), (r * .84, .30 * r), (r * .93, .36 * r), (r, .22 * r), (r, -.35 * r), (0, -.35 * r)], 32, O_, RO), cabeza)
for i in range(10): a = 2 * math.pi * i / 10; esfera('petalo', RO @ V((r * .50 * math.cos(a), r * .50 * math.sin(a), .10 * r)), r * .20, O_, cabeza, (1, 1, 1))
esfera('boton', RO @ V((0, 0, .15 * r)), .22 * r, O_, cabeza)

# --- capa larga de terciopelo, que envuelve por los lados, con la cenefa de acanto en los cantos y el bajo
DZ = ZH - 1.53; capa([arbol, *PT], lambda a: talle(a, ZC) + .075, DZ, 1.62, .015, C_, 5, .150 - DZ); o = bpy.data.objects['capa']; NC, NV = 90, 34; VC = [v.co.copy() for v in o.data.vertices]; assert len(VC) == (NC + 1) * (NV + 1)
kc = KDTree(len(VC)); [kc.insert(p, i) for i, p in enumerate(VC)]; kc.balance(); gc = [g.name for g in o.vertex_groups]; WC = [{gc[g.group]: g.weight for g in v.groups} for v in o.data.vertices]
def dobla(i, j):
    a, v = 2 * i / NC - 1, j / NV; p = VC[i * (NV + 1) + j]; e = abs(a) ** 3.2 * paso(.06, .5, v); b = paso(.95, .45, abs(a)) * paso(.06, .22, v) * paso(1, .62, v); q_ = [VC[max(0, min(NC, i + k)) * (NV + 1) + j].y for k in range(-9, 10)]; f = .5 + .5 * math.sin(2 * math.pi * (4.6 * v ** .9 + 2.3 * a * a))
    return p + V((a * .100 * v - a * .035 * e, -.150 * e + (sum(q_) / 19 - p.y) * b + .046 * b * (f ** 1.8 - .3), 0))  # y los pliegues que cuelgan de hombro a hombro
PC = [[dobla(i, j) for j in range(NV + 1)] for i in range(NC + 1)]; SC = lisa(PC, lambda p: V((p.x * .6, 1, 0)), False); kd2 = KDTree(len(VC)); [kd2.insert(PC[i][j], i * (NV + 1) + j) for i in range(NC + 1) for j in range(NV + 1)]; kd2.balance()
def peso_capa(p):
    r = {}
    for _, i, d in kd2.find_n(p, 4):
        for k, x in WC[i].items(): r[k] = r.get(k, 0) + x / (d + .002)
    return r
bpy.data.objects.remove(piezas.pop(piezas.index(o))); o = rejilla('capa', lambda u, v: SC(u, v), NC, NV, C_); grosor(o, .006); pesar(o, peso_capa)
AL = sum((PC[4][j + 1] - PC[4][j]).length for j in range(NV)); AN = sum((PC[i + 1][NV - 3] - PC[i][NV - 3]).length for i in range(NC)); VI = .16
lad = lambda s: lambda x, y, m=0: SC((lambda e: e if s > 0 else 1 - e)((.092 - y) / AN), min(1, x / AL), .0062 + m); hem = lambda x, y, m=0: SC(x / AN, 1 - (.078 + y) / AL, .0062 + m)
for s in (1, -1):
    for y in (.0868, .0755): trazo(lad(s), [(AL * mezcla(VI, .995, i / 50), y) for i in range(51)], .0085 if y > .08 else .0040, HI, peso_capa, .0035)
    acanto(lad(s), AL * (.92 - VI), .098, .100, HI, peso_capa, .0036, AL * VI, -1)
    dentro = lambda x, y, m=0, L_=lad(s): L_(x, y, -.0078 - m); trazo(dentro, [(AL * mezcla(VI, .995, i / 50), .0868) for i in range(51)], .0085, HI, peso_capa, .0035); acanto(dentro, AL * (.92 - VI), .098, .100, HI, peso_capa, .0036, AL * VI, -1)  # lo que se ve del canto por delante
for y in (-.0725, -.0610): trazo(hem, [(AN * i / 90, y) for i in range(91)], .0085 if y < -.07 else .0040, HI, peso_capa, .0035)
acanto(hem, AN / 2 - .070, .098, .104, HI, peso_capa, .0036, .030, 1); acanto(hem, AN / 2 - .070, .098, .104, HI, peso_capa, .0036, AN / 2 + .030, -1); penca(lambda x, y, m=0: hem(AN / 2 + x, y, m), -.050, .095, .080, ((.18, 1.), (.60, .7)), HI, peso_capa, .0036)

# --- embozo: la tela prendida al pecho izquierdo que rodea ese hombro y pasa por la espalda hasta el derecho
CP = superficie('peto', 'capa', 'gola', *[o.name for o in piezas if o.name.startswith('hombrera') and not o.name.startswith('hombrera_r')]); ax = H['upperarm_l'].x; bx, by = .098, zv(316); yb_ = min(k[0].y for t in CP if (k := t.ray_cast(V((bx, -.6, by)), V((0, 1, 0))))[0]) - .010
SE = manto_hombros([((bx - .010, yb_, by + .016), (bx + .012, yb_, by - .020)), ((.094, -.095, zv(278)), (ax + .010, -.150, zv(430))), ((.098, -.030, ZH + .055), (ax + .185, -.060, zv(530))), ((.082, .040, ZH + .060), (ax + .125, .130, zv(560))), ((0, .066, ZH + .058), (0, .185, zv(520))), ((-.080, .046, ZH + .055), (-ax + .010, .150, zv(480))), ((-.094, .000, ZH + .050), (-ax + .045, .070, zv(395)))], CP, .20)
def embozo(u, v): b = min(1, 7 * v, 9 * (1 - v)) * (1 - .93 * paso(.72, .88, u)); x = 4.4 * u + .32 * math.sin(2 * math.pi * v + 1) + .10 * math.sin(9 * v); f = .5 + .5 * math.sin(2 * math.pi * x); g = .5 + .5 * math.sin(2 * math.pi * x * .37 + 5 * v); fu = paso(.42, .56, v); return SE(u, v, .004 - .030 * fu * paso(.86, 1, u) + b * (.017 * f ** 1.3 + .009 * g))
o = rejilla('embozo', embozo, 40, 90, C_); grosor(o, .006); pesar(o, peso_hombros); EP = [[embozo(i / 48, j / 120) for i in range(49)] for j in range(121)]; EA = [0]
for j in range(120): EA.append(EA[-1] + (EP[j + 1][44] - EP[j][44]).length)
LE = EA[-1]
def ME(x, y, m=0): j = next((k for k in range(120) if EA[k + 1] >= x), 119); v = (j + (x - EA[j]) / max(1e-5, EA[j + 1] - EA[j])) / 120; an = (EP[j][48] - EP[j][36]).length / .25; return embozo_l(1 - (.040 - y) / max(.12, an), min(1, max(0, v)), m)
embozo_l = lisa([[embozo(i / 48, j / 120) for j in range(121)] for i in range(49)], lambda p: p - V((0, .010, ZH - .16)), False)
_e = embozo_l; embozo_l = lambda u, v, m=0: _e(max(0, min(1, u)), v, .0092 + m)
for y, a in ((.0345, .0085), (.0240, .0040)): trazo(ME, [(.50 * LE * i / 60, y) for i in range(61)], a, HI, peso_hombros, .0035)
acanto(lambda x, y, m=0: ME(x, y - .020, m), .40 * LE, .064, .085, HI, peso_hombros, .0034, .06 * LE, 1)
CU = lambda x, y, m=0: embozo_l(.075 + y / .25, .50 + x / 1.0, m)
for y in (-.017, .017): trazo(CU, [(-.17 + .55 * i / 40, y) for i in range(41)], .0060, HI, peso_hombros, .0035)
acanto(CU, .52, .028, .045, HI, peso_hombros, .0032, -.155)
for s in (1, -1):
    x = s * bx; y_ = min(k[0].y for t in (*CP, *superficie('embozo')) if (k := t.ray_cast(V((x, -.6, by)), V((0, 1, 0))))[0]) - .004 if s > 0 else 0
    if s > 0: BR = mira(V((x, y_, by)), (.25, -1, .25)); r = .0270; w = lambda p: {'spine_03': .75, 'clavicle_l': .25}; pesar(torno('broche', [(0, .10 * r), (r * .72, .10 * r), (r * .78, .28 * r), (r * .90, .36 * r), (r, .20 * r), (r, -.30 * r), (0, -.30 * r)], 32, O_, BR), w); [esfera('petalo', BR @ V((r * .46 * math.cos(a), r * .46 * math.sin(a), .10 * r)), r * .19, O_, w) for a in [2 * math.pi * i / 10 for i in range(10)]]; esfera('boton', BR @ V((0, 0, .14 * r)), .20 * r, O_, w)

quitar(cuerpo, lambda p: .02 < p.z < ZC + .05 and por_brazo(p) < .1 or p.z < .10 or ZC < p.z < ZH - .06 and por_brazo(p) < .1 and abs(p.x) < .24 or ZC - .1 < p.z < ZN and .05 < por_brazo(p) or p.z > ZO + .10 or abs(p.x) > ax + .10)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
