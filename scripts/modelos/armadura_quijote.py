# Viste a don Quijote según sus vistas: peto, hombreras y escarcelas de hierro viejo y oxidado, camisa remangada, calzas, botas vueltas, la bacía de barbero, lanza y rodela de cuero. Rocinante y el molino son de rocinante.py y molino.py.
from ropero import *
alt = lambda y: interpola([(-60, ZO + .36), (70, ZO), (300, ZC + .135), (395, ZC - .155), (492, ZR + .035), (540, ZR - .075), (714, 0)], y)[0]  # altura de una fila de la vista de frente
OX = (.16, .066, .026)
material('hierro_q', 'metal', (.085, .080, .082), (.250, .240, .245), oxido=OX); material('canto_q', 'metal', (.22, .21, .21), (.48, .47, .47)); material('bacia_q', 'metal', (.26, .26, .27), (.52, .52, .54), oxido=(.20, .13, .085)); material('moharra', 'metal', (.24, .24, .24), (.52, .52, .52), oxido=(.20, .12, .07))
material('camisa_q', 'tela', (.36, .29, .195), (.68, .58, .43)); material('calza_q', 'tela', (.048, .027, .015), (.130, .078, .046)); material('bota_q', 'cuero', (.042, .019, .011), (.150, .070, .040)); material('suela_q', 'cuero', (.022, .012, .008), (.070, .040, .026)); material('correa_q', 'cuero', (.060, .024, .012), (.200, .086, .042))
material('laton_q', 'metal', (.26, .155, .050), (.58, .38, .14)); material('adarga_q', 'cuero', (.040, .016, .009), (.135, .055, .030), cuarteado=(.30, .125, .050)); material('asta_q', 'madera', (.165, .075, .024), (.43, .225, .085)); material('diente', 'laca', (.46, .38, .24), (.72, .63, .46)); material('encia', 'laca', (.10, .016, .014), (.20, .040, .034))
ACABADO['piel'] = dict(valor=.80, sat=.98, tinte=(1., .85, .71), labios=(.36, .13, .09), cubre=.45); ACABADO['ojos'] = (.62, .47, .34); random.seed(4)
A_, F_, K_ = 'hierro_q', 'canto_q', 'correa_q'; g_ = lambda x, m, a: math.exp(-((x - m) / a) ** 2); NIVEL = math.pi * 2
def roblon(p, d, w, r=.0058, mat=F_): pesar(torno('roblon', [(r * 1.15, -.002), (r, .3 * r), (.72 * r, .62 * r), (0, .8 * r)], 8, mat, mira(p, d)), w)

# --- calzas de paño con arrugas en la rodilla, y camisa remangada bajo el codo
arruga = lambda c, n: .0045 * math.sin(c.z * 95 + 9 * abs(c.x) + 14 * c.y) * g_(c.z, ZR + .16, .09) + .0045 * math.sin(c.z * 120 - 16 * c.y) * g_(c.z, ZR - .06, .06) + .003 * math.sin(c.z * 40 + 30 * abs(c.x) + 8 * c.y)
prenda('calzas', 'calza_q', ZR - .16, alt(292), .013, -.3, (.085, .10), 7, arruga)
prenda('camisa', 'camisa_q', ZC + .08, ZN - .02, .006, .30, (.080, .060), 6)
MAN = [(0, .004), (.10, .012), (.30, .020), (.55, .023), (.80, .026), (.855, .014), (.875, .028), (.91, .034), (.945, .021), (.955, .034), (.985, .033), (1, .010)]
for l, s in (('l', 1), ('r', -1)):
    h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]; L1, L2 = (c - h).length, (m - c).length; d1, d2 = (c - h).normalized(), (m - c).normalized(); fa = 1.9 * (s > 0)
    def linea_(t): return (h + d1 * L1 * t if t < 1 else c + d2 * L2 * (t - 1)), d1.lerp(d2, paso(.8, 1.2, t)).normalized()
    def cruda(a, t): q, d = linea_(t); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); k = arbol.ray_cast(q, x * math.cos(a) + y * math.sin(a)); return min(.075, k[3] if k[0] else .045)
    R = [[cruda(NIVEL * i / 32, mezcla(.02, 1.42, j / 40)) for j in range(41)] for i in range(32)]
    for _ in range(3): R = [[(R[i - 1][j] + R[(i + 1) % 32][j] + R[i][max(0, j - 1)] + R[i][min(40, j + 1)] + R[i][j]) / 5 for j in range(41)] for i in range(32)]
    def manga(u, v):
        t = mezcla(.02, 1.42, v); q, d = linea_(t); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); a = NIVEL * u; b = paso(.08, .3, v) * paso(.85, .78, v); e = paso(.86, .9, v) * paso(1, .96, v); r = mezcla(R[round(u * 32) % 32][int(v * 40)], R[round(u * 32) % 32][min(40, int(v * 40) + 1)], v * 40 % 1)
        k = interpola(MAN, v)[0] + b * (.0050 * math.sin(19 * v + 2 * math.sin(a + fa)) + .0045 * math.sin(5 * a + 9 * v + fa) + .0045 * math.sin(33 * v - 3 * math.cos(a))) + e * (.003 * math.sin(3 * a + 20 * v + fa) + .0025 * math.sin(7 * a - 11 * v))
        return q + (x * math.cos(a) + y * math.sin(a)) * (r + k) - V((0, 0, .008 * b))
    w = lambda p, l=l, h=h, c=c, d1=d1, d2=d2, L1=L1: (lambda t: {'clavicle_' + l: .4 * (1 - paso(-.05, .3, t)), 'upperarm_' + l: (1 - .4 * (1 - paso(-.05, .3, t))) * (1 - paso(.84, 1.16, t)), 'lowerarm_' + l: paso(.84, 1.16, t)})(((p - h).dot(d1) if (p - c).dot(d2) < 0 else L1 + (p - c).dot(d2)) / L1)
    o = rejilla('manga_' + l, manga, 32, 60, 'camisa_q', True)
    if l == 'l':  # el roto del codo izquierdo, con el borde deshilachado
        e = (V((.75, .62, .15)) - d1 * V((.75, .62, .15)).dot(d1)).normalized(); RO = h + d1 * L1 * .80; bm = bmesh.new(); bm.from_mesh(o.data); lado = d1.cross(e); f = lambda p: (1 - math.hypot((p - RO).dot(d1) / .024, (p - RO).dot(lado) / .036)) if (p - RO).dot(e) > .01 else -1
        cortar(bm, f); B = max((z for z in bordes(bm) if sum(((p - RO).length for p in z)) / len(z) < .075), key=len, default=None); bm.to_mesh(o.data); bm.free()
        if B: pesar(tubo('roto', B, .0028, 'camisa_q', True, 5), w)
    pesar(o, w)
# cuello de la camisa: dos picos vueltos, abiertos por delante
NK = H['neck_01']; ZK = alt(134)
def cuello(u, v):
    a = mezcla(.42, NIVEL - .42, u); pt = max(0, 1 - min(u, 1 - u) / .10); dz, dr = ((-.040, .004), (0, .002), (.020, .003), (.024, .010), (.012, .017), (-.014 - .022 * pt, .024 + .006 * pt))[round(v * 5)]; z = ZK + dz + .012 * (1 - math.cos(a)) / 2; k = arbol.ray_cast(V((0, -.012, z)), V((math.sin(a), -math.cos(a), 0))); r = min(.080, k[3] if k[0] else .06)
    return V(((r + .006 + dr) * math.sin(a), -.012 - (r + .006 + dr) * math.cos(a), z))
o = rejilla('cuello_q', cuello, 48, 5, 'camisa_q'); grosor(o, .0025); pesar(o, lambda p: {'neck_01': .45, 'spine_03': .55})

# --- peto y espaldar, con la quilla marcada y las sisas ribeteadas
SX = H['upperarm_l'].x; YE = alt(163)
prenda('peto', A_, alt(296), ZN - .012, .021, .25, (.075, .055), 20, lambda c, n: (.013 * math.exp(-(c.x / .020) ** 2) + .012 * g_(c.z, alt(205), .11) * (1 - paso(.02, .13, abs(c.x))) if c.y < 0 else .004 * math.exp(-(c.x / .02) ** 2)) * paso(alt(300), alt(265), c.z)); o = bpy.data.objects['peto']; bm = bmesh.new(); bm.from_mesh(o.data)
cortar(bm, lambda p: abs(p.x) - SX * .80 - .06 * (1 - paso(alt(235), alt(200), p.z))); cortar(bm, lambda p: 1 - math.hypot(p.x / .088, (p.z - ZN) / (.090 if p.y < -.03 else .055)))
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); bm.to_mesh(o.data); LZ = bordes(bm); bm.free(); pesar(o, rigido); PT = superficie('peto')
for z_ in LZ:
    if len(z_) > 12: pesar(tubo('peto_r', suave(z_, 4, True), .0058, F_, True, 8), rigido)
def en_c(a, z, s=.002): d = cen(math.radians(a), 1, 0); k = PT[0].ray_cast(V((0, -.03, z)) + d * .5, -d); return V((0, -.03, z)) + d * ((.5 - k[3] if k[0] else .13) + s)
for s in (1, -1):
    for ce, y in ((40, 172), (46, 200), (140, 172), (134, 200)): p = en_c(s * ce, alt(y), .001); roblon(p, p - en_c(s * ce, alt(y), -.02), rigido)
gola = lambda u, v, m=0: (lambda a, e: V((mezcla(.070, .096, e) * math.sin(a), -.018 - mezcla(.074, .100, e) * math.cos(a), mezcla(alt(141), alt(158), v) + .016 * (1 - math.cos(a)) / 2)) + V((math.sin(a), -math.cos(a), 0)) * m)(NIVEL * u, v ** 1.4)
wg = lambda p: {'spine_03': .8, 'neck_01': .2}; o = rejilla('gola', gola, 64, 6, A_, True); grosor(o, .004); pesar(o, wg); pesar(tubo('gola_r', [gola(i / 64, 0) for i in range(64)], .0056, F_, True, 8), wg)

# --- cinto con su hebilla y escarcelas de tres launas, abiertas en uve por delante y por detrás
LAM = [max(talle(NIVEL * i / 96, alt(y)) for y in (285, 300, 320, 340)) for i in range(96)]
for _ in range(6): LAM = [(LAM[i - 1] + LAM[i] * 2 + LAM[(i + 1) % 96]) / 4 for i in range(96)]
lam = lambda a: (lambda x: mezcla(LAM[int(x) % 96], LAM[(int(x) + 1) % 96], x % 1))(a / NIVEL % 1 * 96)
def ci(u, v, m=0): a = NIVEL * u; return cen(a, lam(a) + .030 + m, mezcla(alt(284), alt(303), v))
o = rejilla('cinto', ci, 96, 3, K_, True); grosor(o, .006); pesar(o, tronco)
for v in (.10, .90): pesar(tubo('cinto_r', [ci(i / 96, v, .0055) for i in range(96)], .0028, K_, True, 5), tronco)
hx = ci(0, .5, .010); pesar(tubo('hebilla', [hx + V((x * .032, -.002, z * .028)) for x, z in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)) for _ in (0, 1, 2)], .0058, 'laton_q', True, 8), tronco); pesar(tubo('hebilla_p', [hx + V((-.030, -.004, 0)), hx + V((.030, -.006, 0))], .0036, 'laton_q', False, 6), tronco)
for i in range(4): p = ci(.045 + .018 * i, .5, .006); roblon(p, V((p.x, p.y, 0)), tronco, .003, 'suela_q')
p = ci(.115, .5, .009); pesar(tubo('trabilla', [ci(.115, v, .009) for v in (-.08, .2, .5, .8, 1.08)], .008, K_, False, 6), tronco)
R_t = lambda a, z: lam(a) + .020 + .062 * paso(alt(300), alt(395), z) * (.75 + .25 * abs(math.sin(a)))
wt = lambda p: (lambda s, d: {'pelvis': 1 - s, 'thigh_l': s * d, 'thigh_r': s * (1 - d)})(.55 * paso(ZC + .07, ZC - .16, p.z), .5 + .5 * math.tanh(p.x / .05))
for s in (1, -1):
    for i, (y0, y1, a0, a1) in enumerate(((361, 396, 17, 31), (333, 369, 9, 22), (298, 341, 3, 14))):
        def esc(u, v, m=0, i=i): a_ = math.radians(mezcla(a0, a1, v)); a = mezcla(a_, math.pi - a_, u); z = alt(mezcla(y0, y1, v) - 7 * v * paso(.12, 0, min(u, 1 - u)) + 3 * v * math.sin(math.pi * u)); return cen(s * a, R_t(a, z) + .008 + .006 * v + .0045 * i + m, z)
        o = rejilla('escarcela', esc, 34, 6, A_); grosor(o, .004); pesar(o, wt); can = [esc(0, j / 6, .002) for j in range(7)] + [esc(k / 34, 1, .002) for k in range(1, 34)] + [esc(1, 1 - j / 6, .002) for j in range(7)]; pesar(tubo('escarcela_r', can, .0048, F_, False, 7), wt)
        for u in (.10, .36, .64, .90): p = esc(u, .24, .005); roblon(p, V((p.x, p.y, .02)), wt)

# --- hombreras: la copa y dos launas que bajan por el brazo
for l, s in (('l', 1), ('r', -1)):
    h, c = H['upperarm_' + l], H['lowerarm_' + l]; d = (c - h).normalized(); Q = (h + V((-s * .085, .004, .004)), h + V((s * .022, .002, .010)), h + d * .185); cur = lambda t: Q[0] * (1 - t) ** 2 + Q[1] * 2 * t * (1 - t) + Q[2] * t * t
    def hom(u, t, m=0, amp=112):
        a = math.radians((2 * u - 1) * amp); e = (cur(min(1, t + .01)) - cur(t - .01)).normalized(); f = V((s * .5, 0, .8)); f = (f - e * f.dot(e)).normalized(); k = e.cross(f); r = interpola([(-.05, .066), (.08, .084), (.25, .097), (.42, .097), (.6, .093), (1, .088)], t)[0]; return cur(t) + (f * math.cos(a) + k * math.sin(a) * mezcla(1.02, .92, t)) * (r + m)
    wh = lambda p, l=l, h=h, d=d: (lambda t: {'clavicle_' + l: .65 * (1 - t), 'spine_03': .10 * (1 - t), 'upperarm_' + l: .25 + .75 * t})(paso(-.05, .10, (p - h).dot(d)))
    for i, (t0, t1, amp, m) in enumerate(((.74, 1.0, 86, 0), (.53, .80, 92, .005), (-.02, .60, 102, .011))):
        pic = lambda u: (.08 if i == 2 else .03) * (2 * abs(u - .5)) ** 3
        def pz(u, v, mm=0): return hom(u, mezcla(t0, t1 + pic(u), v), m + .005 * v + mm, amp if i < 2 else mezcla(100, 92, v))
        nv = 12 if i == 2 else 5; o = rejilla('hombrera', pz, 26, nv, A_); grosor(o, .004); pesar(o, wh); can = [pz(0, j / nv, .003) for j in range(nv + 1)] + [pz(k / 26, 1, .003) for k in range(1, 26)] + [pz(1, 1 - j / nv, .003) for j in range(nv + 1)]
        if i == 2: can += [pz(1 - k / 26, 0, .003) for k in range(1, 26)]
        pesar(tubo('hombrera_r', can, .0056, F_, i == 2, 8), wh)
        for u in (.10, .90): p = pz(u, .72, .005); roblon(p, p - cur(mezcla(t0, t1, .8)), wh, .0056)

# --- rodilleras con su correa, y botas altas de vuelta con el cuero arrugado en el tobillo
for l, s in (('l', 1), ('r', -1)):
    h, k, t = H['thigh_' + l], H['calf_' + l], H['foot_' + l]; Z0, Z1 = ZR + .14, .055; NG = 44
    eje_p = lambda z: h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t, min(1, (k.z - z) / (k.z - t.z)))
    def cruda(u, v): a = NIVEL * u; z = mezcla(Z0, Z1, v); q = eje_p(z); e = V((math.sin(a), -math.cos(a), 0)); k_ = arbol.ray_cast(V((q.x, q.y, z)), e); return min(.090 if z > .10 else .062, k_[3] if k_[0] else .05)
    R = [[cruda(i / 40, j / NG) for j in range(NG + 1)] for i in range(40)]
    for _ in range(4): R = [[(R[i - 1][j] + R[(i + 1) % 40][j] + R[i][max(0, j - 1)] + R[i][min(NG, j + 1)] + 2 * R[i][j]) / 6 for j in range(NG + 1)] for i in range(40)]
    def pt(i, j): a = NIVEL * i / 40; z = mezcla(Z0, Z1, j / NG); q = eje_p(z); return V((q.x, q.y, z)) + V((math.sin(a), -math.cos(a), 0)) * R[i][j]
    LEG = lisa([[pt(i, j) for j in range(NG + 1)] for i in range(40)], lambda p: V((*(p - eje_p(p.z)).to_2d(), 0))); vz = lambda z: (z - Z0) / (Z1 - Z0); wc = lambda p, l=l: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(t.z + .09, t.z - .01, p.z))
    ZB, ZV = alt(534), alt(566)
    def bota(u, v, m=0): z = mezcla(ZB, Z1, v); a = NIVEL * u; b = paso(.30, .55, v) * paso(1, .90, v); return LEG(u, vz(z), .017 + .007 * paso(.45, .0, v) + b * (.0065 * math.sin(46 * v + 1.6 * math.sin(a + s) + .8 * math.sin(2 * a)) + .0035 * math.sin(71 * v - 2 * math.cos(a))) + .004 * math.sin(3 * a + 7 * v) * paso(.2, .5, v) + m)
    pesar(rejilla('bota', bota, 40, 48, 'bota_q', True), wc)
    vuelta_ = lambda u, v: (lambda z, m: LEG(u, vz(z), m))(*(lambda q: (mezcla(ZB + .006, ZV, q[0]), q[1] + .0015 * math.sin(NIVEL * u * 5)))(((.10, .010), (0, .018), (0, .031), (.10, .037), (.5, .036), (.93, .038), (1, .034), (1, .024))[round(v * 7)])); pesar(rejilla('vuelta', vuelta_, 40, 7, 'bota_q', True), wc)
    ro = ZR + .032; wr = rodilla(l)
    def copa(u, v, m=0): a, e = (u - .5) * 2, (v - .5) * 2; q = min(1, math.hypot(a, e)); f = max(0, 1 - q ** 2.2) ** .55; ang = a * 1.05 * math.sqrt(max(0, 1 - .30 * e * e)); return LEG(ang / NIVEL, vz(ro - e * .078 * math.sqrt(max(0, 1 - .42 * a * a))), .016 + .036 * f + m)
    o = rejilla('rodillera', copa, 24, 24, A_ if 0 else 'canto_q'); grosor(o, .003); pesar(o, wr); can = [copa(.5 + .5 * x, .5 + .5 * y, .002) for x, y in [(max(-1, min(1, 1.42 * math.cos(b))), max(-1, min(1, 1.42 * math.sin(b)))) for b in [NIVEL * i / 48 for i in range(48)]]]; pesar(tubo('rodillera_r', can, .0052, F_, True, 8), wr)
    relieve('rod_correa', lambda u, v, m=0: LEG(u, v, .014 + m), [(mezcla(.17, .83, i / 24), vz(ro - .012)) for i in range(25)], .030, K_, wr, .006)
    p = LEG(.30 if s > 0 else .70, vz(ro - .012), .023); n = (p - eje_p(p.z)); n.z = 0; q = mira(p, n); pesar(tubo('rod_hebilla', [q @ V((x * .015, y * .019, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for _ in (0, 1)], .0032, 'laton_q', True, 6), wr)
    # el pie: empeine liso, costura, trabilla y suela con tacón
    escarpe(l, 'bota_q', 0); o = bpy.data.objects['escarpe_' + l]; vs = o.data.vertices; ya, yb = min(v.co.y for v in vs), max(v.co.y for v in vs); wp = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}
    XM = lambda y: (lambda q: (min(q) + max(q)) / 2)([v.co.x for v in vs if abs(v.co.y - y) < .02] or [t.x]); ES = superficie('escarpe_' + l)
    def arco_(y, r, mat, onda=.0):
        P = []
        for i in range(21): a = math.pi * mezcla(.05, .95, i / 20); e = V((math.cos(a), 0, math.sin(a))); y_ = y + onda * abs(math.cos(a)) ** 1.5; o_ = V((XM(y_), y_, .012)); k_ = ES[0].ray_cast(o_ + e * .2, -e); P.append(k_[0] + e * .001 if k_[0] else o_ + e * .04)
        pesar(tubo('costura', suave(P, 1), r, mat, False, 6), wp)
    arco_(ya + .075, .0030, 'bota_q', .020); arco_(ya + .135, .0070, 'bota_q', .030); arco_(ya + .150, .0050, 'bota_q', .030)
    pie = [v.co for v in vs if v.co.z < .05]; lados = []
    for i in range(29): y = mezcla(min(p.y for p in pie) + .002, max(p.y for p in pie) - .004, i / 28); xs = [p.x for p in pie if abs(p.y - y) < .012]; lados.append((y, min(xs) - .004, max(xs) + .004))
    C = suave([V((a, y, 0)) for y, a, _ in lados] + [V((b, y, 0)) for y, _, b in lados[::-1]], 2, True); mm = sum(C, V()) / len(C); n = len(C)
    PS = ((0, .016), (1., .016), (1.03, .011), (1.03, -.005), (0, -.005)); pesar(rejilla('suela', lambda u, v: (lambda p, q: V((*mm.lerp(p, q[0]).to_2d(), q[1])))(C[round(u * n) % n], PS[round(v * 4)]), n, 4, 'suela_q', True), wp)
    TC = [p for p in C if p.y > yb - .085]; mt = sum(TC, V()) / len(TC); pesar(rejilla('tacon', lambda u, v: (lambda p, q: V((*mt.lerp(p, q[0]).to_2d(), q[1])))(TC[round(u * len(TC)) % len(TC)], ((1.04, .004), (1.0, -.024), (0, -.024))[round(v * 2)]), len(TC), 2, 'suela_q', True), wp)

# --- bacía de barbero: cúpula, ala ancha y la escotadura por delante; va echada hacia atrás
IN = Matrix.Translation((0, CR.y + .012, ZO + .046)) @ Matrix.Rotation(math.radians(-17), 4, 'X'); RB = max(CX, CY) + .024
def bacia(u, v):
    a = NIVEL * u; da = math.degrees(abs(math.atan2(math.sin(a), math.cos(a)))); es = 1 - paso(24, 40, da)  # la escotadura
    P = [(0, .122), (.030, .120), (.062, .108), (.090, .082), (.108, .046), (.114, .014), (.122, .004), (.150, -.004), (.176, -.009), (.188, -.010), (.190, -.006), (.186, -.003), (.150, .002), (.124, .010), (.109, .020), (.103, .048), (.086, .078), (.060, .103), (.030, .115), (0, .117)]
    r, z = P[round(v * 19)]; r *= RB / .114
    if r > RB * .93: r = mezcla(r, RB * .985 + (r - RB) * .16, es); z = mezcla(z, .040 + (z - .004) * .6, es)
    return IN @ V((r * math.sin(a), -r * math.cos(a) * 1.04, z))
pesar(rejilla('bacia', bacia, 96, 19, 'bacia_q', True), cabeza); pesar(tubo('bacia_r', [bacia(i / 120, 10 / 19) for i in range(120)], .0042, F_, True, 7), cabeza); roblon(IN @ V((0, .012, .121)), (0, .3, 1), cabeza, .008)

# --- canas: cejas pobladas en uve, bigotes de guías vueltas, perilla en punta y la melena revuelta bajo la bacía
CANA, BLANCA = (.33, .32, .305), (.66, .63, .58); quij = lambda p: {'mandibula': 1}; tono = lambda c, a, b: (lambda f: tuple(x * f for x in c))(random.uniform(a, b))
toca_ = lambda x, z: (lambda k: k if k else V((x, CR.y - CY, z)))(arbol.ray_cast(V((x, -.6, z)), V((0, 1, 0)))[0])
E_ = [v.co for v in bpy.data.objects['Eyebrows'].data.vertices]; zc = sum(p.z for p in E_) / len(E_); xc = max(abs(p.x) for p in E_)
for s in (1, -1):
    for i in range(11):
        l = []; f = i / 10; x0 = mezcla(.010, .040, f); e = random.uniform(-.004, .004)
        for k in range(6): t = k / 5; x = x0 + .026 * t; z = zc - .006 + .024 * min(1, (x / xc) * 1.25) + e + .007 * t * (.4 + f); q = toca_(s * x, z); l.append(V((s * x, q.y - .003 - .0065 * math.sin(math.pi * min(1, t + .22)), z)))
        mechon('ceja', l, .0046, cabeza, BLANCA, .3)
LB = [base.vertices[i].co for p in base.polygons if 'lips' in base.materials[p.material_index].name for i in p.vertices]; zs = max(p.z for p in LB); zi = min(p.z for p in LB); print('labios', zs - ZO, zi - ZO)
for s in (1, -1):
    for i in range(9):
        e = (i - 4) / 4; l = []
        for k in range(15):
            t = k / 14; x = .003 + interpola([(0, 0), (.3, .030), (.6, .064), (.85, .094), (1, .100)], t)[0]; z = zs + interpola([(0, .014), (.25, .009), (.5, -.010), (.72, -.016), (.88, .002), (1, .024)], t)[0] + .0070 * e * (1 - t) ** .7; q = toca_(s * min(x, .052), z); y = q.y - .005 - .008 * (1 - e * e) * (1 - t * .6) + max(0, x - .052) * .18 - .012 * paso(.35, .8, t); l.append(V((s * x, y, z)))
        mechon('bigote', l, .0056, cabeza, BLANCA, .25, .45)
for i in range(46):
    a = random.uniform(-1, 1); f = random.random(); x = .024 * a; z0 = zi - .010 - .024 * f; q = toca_(x, z0); L = mezcla(.135, .060, abs(a) ** 1.3) * random.uniform(.8, 1.05) + .012 * (1 - f); fase = random.uniform(0, 6.28); l = []
    for k in range(9): t = k / 8; l.append(V((x * (1 - .85 * t) + .003 * math.sin(fase + 6 * t) * t, q.y + .002 - .026 * math.sin(math.pi * min(1, t * .6 + .06)) + .010 * t, z0 - L * t)))
    mechon('perilla', l, .0062, quij, BLANCA, .25, .4)
for p in base.polygons:  # barba de unos días por la quijada
    c, n = p.center, p.normal; x, z = abs(c.x), c.z - zi
    if n.y > .30 or c.y > CR.y - .01 or x > .078 or x < .022 or not -.070 < z < (.012 + .55 * (x - .03)): continue
    o_ = c.copy(); mechon('sotabarba', [fuera_de(o_ + n * .004 * t + V((-c.x * .10 * t, .002 * t, -.024 * t)), .001) for t in (0, .5, 1)], .0044, pesos_cuerpo, tono(BLANCA, .8, 1.05), .3)
for cp, n, r in ((0, 34, .0088), (1, 34, .0082), (2, 30, .0074), (3, 22, .0066)):
    for i in range(n):
        A = mezcla(62, 298, (i + .5 * (cp % 2)) / (n - .5)) + random.uniform(-4, 4); g = math.radians(A); de = V((math.sin(g), -math.cos(g), 0)); ot = V((math.cos(g), math.sin(g), 0)); fase = random.uniform(0, 6.28); at = max(0, -math.cos(g)); L = random.uniform(.085, .135) + .025 * at - .014 * cp; z0 = ZO + mezcla(.050, .028, at) - .012 * cp; ab = random.uniform(.028, .060); l = []
        for k in range(11): t = k / 10; sale = .004 + .006 * cp + ab * t ** 1.5; b = paso(.1, .5, t); l.append(fuera_de(V((de.x * (CX + sale), CR.y + de.y * (CY * .97 + sale), z0 - L * (t - .16 * t ** 4))) + ot * .013 * math.sin(fase + 6.5 * t) * b + V((0, 0, .008 * math.sin(fase * 2 + 8 * t) * b)), .005 + .004 * cp))
        mechon('melena', l, r, cabeza, tono(CANA, .7, 1.35), .4)
# dientes: una fila arriba, que va con la cabeza, y otra abajo, que baja con la quijada
for z, w, sg in ((zs - .008, cabeza, -1), (zi + .008, quij, 1)):
    yb_ = toca_(0, z + sg * -.012).y + .010
    for i in range(9): a = (i - 4) / 4 * .85; p = V((.026 * math.sin(a), yb_ + .026 * (1 - math.cos(a)), z)); bloque('diente', 'diente', Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z'), (.0056, .0035, .0085), w, .0014, 1)

# --- lanza: moharra de hoja, asta que engrosa hacia la mano, empuñadura de cuero trenzado y regatón
q = agarre('r'); lz = lambda n, P, mat, k=14: tallo(q, n, P, mat, 'r', k); LA, LB_ = 1.50, .37
lz('asta', [(0, -LB_), (.0170, -LB_), (.0175, -.10), (.0165, .20), (.0130, LA - .30), (.0120, LA - .20), (0, LA - .20)], 'asta_q'); lz('regaton', [(0, -LB_ - .006), (.0190, -LB_ - .004), (.0195, -LB_ + .060), (.0180, -LB_ + .064), (.016, -LB_ + .064)], 'moharra')
lz('puno', [(.016, -.135), (.0205, -.134), (.0205, .134), (.016, .135)], K_)
for s in (1, -1): pesar(tubo('trenza', [q @ V((.0210 * math.cos(s * a), .0210 * math.sin(s * a), mezcla(-.125, .125, a / (8 * math.pi)))) for a in [8 * math.pi * i / 90 for i in range(91)]], .0030, 'bota_q', False, 5), lambda p: {'hand_r': 1})
for z in (-.130, .130): lz('vira', [(.018, z - .008), (.0235, z - .007), (.0235, z + .007), (.018, z + .008)], K_)
lz('cubo', [(.0120, LA - .235), (.0175, LA - .232), (.0180, LA - .205), (.0150, LA - .200), (.0115, LA - .170), (.0085, LA - .135)], 'moharra')
def moh(u, v): a = NIVEL * u; w = interpola([(0, .008), (.12, .013), (.36, .0255), (.55, .0215), (.8, .0115), (1, .0006)], v)[0]; c, n = math.cos(a), math.sin(a); return q @ V((w * c, (.0075 * (1 - .75 * v) + .0008) * (max(0, 1 - abs(c)) ** .8) * (1 if n > 0 else -1), mezcla(LA - .175, LA, v)))
pesar(rejilla('hoja_l', moh, 16, 16, 'moharra', True), lambda p: {'hand_r': 1})

# --- rodela de cuero cuarteado con aro de hierro remachado, umbo y las dos manijas
RR = .285; rodela(RR, 'adarga_q', A_, 'canto_q', .055); qe = eje_escudo()
for i in range(20): a = NIVEL * i / 20; p = qe @ V((( RR - .010) * math.cos(a), (RR - .010) * math.sin(a), .016)); roblon(p, qe.to_3x3() @ V((0, 0, 1)), BRAZO, .0075)
for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)): roblon(qe @ V((x * .050, y * .050, .060)), qe.to_3x3() @ V((0, 0, 1)), BRAZO, .006)
for y, w_, al in ((-.115, .19, .062), (.125, .13, .050)): pesar(rejilla('manija', lambda u, v: qe @ V((mezcla(-w_ / 2, w_ / 2, u), y + (v - .5) * .040, .034 - al * math.sin(math.pi * u) ** .6)), 16, 2, K_), BRAZO); grosor(piezas[-1], .005)

quitar(cuerpo, lambda p: p.z < .10 or .10 < p.z < ZC + .10 and abs(p.x) < .34 and por_brazo(p) < .1 or ZC < p.z < ZH - .05 and por_brazo(p) < .1 and abs(p.x) < SX + .02 or ZC - .1 < p.z < ZN - .06 and .05 < por_brazo(p) < 1.22 and (p - (H['upperarm_l'].lerp(H['lowerarm_l'], .8) + V((.03, .03, 0)))).length > .075 or (IN.inverted() @ p).z > .030 and math.hypot(p.x, p.y - CR.y) < RB * .9)
bpy.data.objects.remove(bpy.data.objects['Eyebrows']); terminar(('Eyes', 'Eyelashes')); ver_prueba()
