# Viste al Piquero de Tercio según las vistas de Diego: morrión de cresta alta, lechuguilla, coselete de acero con escarcelas, banda carmesí anudada, mangas y gregüescos a tiras, botas de vuelta y pica de tres metros y medio.
from ropero import *
PICA = PERSONAJE == 'tercio'  # el arcabucero de Ceriñola (armadura_arcabucero.py) comparte mangas, gregüescos, botas, lechuguilla y morrión
material('acero_t', 'metal', (.120, .115, .112), (.390, .380, .380)); material('morrion', 'metal', (.050, .046, .045), (.165, .156, .154)); material('canto_t', 'metal', (.24, .225, .21), (.52, .50, .48)); material('laton_t', 'metal', (.34, .18, .045), (.74, .46, .15))
material('carmin', 'tela', (.090, .003, .008), (.215, .009, .018)); material('ocre_t', 'tela', (.270, .115, .018), (.500, .245, .050)); material('banda_t', 'tela', (.170, .004, .006), (.360, .012, .014)); material('lienzo', 'tela', (.55, .49, .39), (.86, .80, .69), limpio=1); material('lana', 'tela', (.034, .018, .012), (.088, .050, .034))
material('cuero_t', 'cuero', (.050, .026, .015), (.160, .086, .052)); material('cinto_t', 'cuero', (.070, .028, .012), (.230, .098, .046)); material('suela_t', 'cuero', (.022, .013, .009), (.070, .040, .026)); material('fresno', 'madera', (.150, .052, .016), (.390, .165, .062))
ACABADO['piel'] = dict(valor=.80, sat=1.14, tinte=(1., .82, .66), barba=ZO); ACABADO['cejas'] = (.14, .09, .06); ACABADO['ojos'] = (.50, .36, .26); random.seed(5)
if not PICA: material('lana', 'tela', (.026, .019, .016), (.070, .054, .046)); ACABADO['piel'].update(valor=.78, sat=1.12)
A_, R_, L_, K_ = 'acero_t', 'canto_t', 'laton_t', 'cuero_t'; TIRAS = ('carmin', 'ocre_t'); PX = ZO / 688  # metros por píxel de las vistas sin equipo: los ojos mandan
def zv(y): return (735 - y) * PX  # altura de un píxel de esas vistas
piel = pesos_cuerpo; sig = lambda x: 1 if x > 0 else -1
def roblon(p, d, w, r=.0062): pesar(torno('roblon', [(r * 1.15, -.002), (r, .3 * r), (.72 * r, .62 * r), (0, .8 * r)], 9, L_, mira(p, d)), w)
def a_tiras(nombre, f, gajos, nv, w, giro=0):
    """Tela abullonada: cada gajo es de un color y se hincha entre dos costuras hundidas."""
    k = 6; o = rejilla(nombre, lambda u, v: f(u, v, abs(math.sin(math.pi * u * gajos)) ** .7), gajos * k, nv, TIRAS[0], True); o.data.materials.append(formas.MATS[TIRAS[1]])
    for i, p in enumerate(o.data.polygons): p.material_index = (i // nv // k + giro) % 2
    pesar(o, w); return o

def ochos(u, v, n, r0, r1, alto, abre):  # lienzo de lechuguilla: corre en ochos del cuello (r0) al borde (r1)
    g = 2 * math.pi * n * u; k = paso(0, .55, v); t = 2 * math.pi * u + abre * math.sin(2 * g) * k; r = mezcla(r0, r1, v) + .10 * (r1 - r0) * math.cos(2 * g) * k; return V((r * math.sin(t), -r * math.cos(t), alto * k * math.tanh(1.8 * math.sin(g)) / .947))

# --- debajo de todo: jubón, calzas de lana y el fondo de los gregüescos
prenda('medias', 'lana', .10, ZC + .02, .006); prenda('jubon', 'carmin', ZC - .02, ZN + .012, .010, .30, (.070, .055), 8)

# --- mangas en dos globos, con el puño de lechuguilla
for l, s in (('l', 1), ('r', -1)):
    h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]
    for hueso, a, b, t0, t1, R, gajos in (('upperarm', h, c, -.16, 1.02 if PICA else 1.12, [(0, .040), (.05, .082), (.12, .100), (.30, .116), (.55, .117), (.78, .100), (.92, .072), (1, .056)] if PICA else [(0, .040), (.05, .078), (.12, .092), (.30, .100), (.55, .104), (.78, .104), (1, .106)], 12), ('lowerarm', c, m, -.02 if PICA else -.12, .90, [(0, .055), (.10, .076), (.32, .090), (.58, .086), (.82, .060), (1, .040)] if PICA else [(0, .106), (.12, .110), (.36, .108), (.62, .094), (.84, .062), (1, .040)], 12)):
        d = (b - a).normalized(); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); Lh = (b - a).length
        def f(u, v, g, a=a, d=d, x=x, y=y, t0=t0, t1=t1, R=R, Lh=Lh):
            e = x * math.cos(2 * math.pi * u) + y * math.sin(2 * math.pi * u); q = a + d * Lh * mezcla(t0, t1, v); r = interpola(R, v)[0]; k = arbol.ray_cast(q, e); k = k[3] if k[0] and v > .15 else 0; hin = math.sin(math.pi * v) ** .6 if PICA else 1 if (v > .5) == (hueso == 'upperarm') else math.sin(math.pi * v) ** .6
            return q + e * (max(r, min(.09, k) + .008) + .010 * (g - .6) * hin) - V((0, 0, .008 * hin))  # la tela pesa un poco hacia abajo
        if hueso == 'upperarm': w = lambda p, l=l, a=a, d=d, Lh=Lh: (lambda t: {'clavicle_' + l: .5 * (1 - paso(-.15, .25, t)), 'upperarm_' + l: 1 - .5 * (1 - paso(-.15, .25, t)) - .5 * paso(.80, 1.02, t), 'lowerarm_' + l: .5 * paso(.80, 1.02, t)})((p - a).dot(d) / Lh)
        else: w = lambda p, l=l, a=a, d=d, Lh=Lh: (lambda t: {'upperarm_' + l: .5 * (1 - paso(-.02, .20, t)), 'lowerarm_' + l: 1 - .5 * (1 - paso(-.02, .20, t))})((p - a).dot(d) / Lh)
        a_tiras(f'manga_{hueso}_{l}', f, gajos, 16, w, l == 'r')
    if PICA: pesar(tubo('codo', [c + (x * math.cos(k) + y * math.sin(k)) * .057 for k in [2 * math.pi * i / 24 for i in range(24)]], .009, TIRAS[0], True, 6), lambda p, l=l: {'upperarm_' + l: .5, 'lowerarm_' + l: .5})
    else: esfera('codo', c, .100, TIRAS[0], lambda p, l=l: {'upperarm_' + l: .5, 'lowerarm_' + l: .5})
    d = (m - c).normalized(); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); q = m - d * .022
    for dz in (0, -.020): o = rejilla('puño', lambda u, v: (lambda p: q + x * p.x + y * p.y + d * (p.z + dz))(ochos(u, v, 13, .034, .064, .013, .095)), 182, 4, 'lienzo', True); grosor(o, .0025); pesar(o, lambda p, l=l: {'lowerarm_' + l: 1})  # nada a la mano: animar.py convierte «hand_r» en «arma» y la pica, al correr, se lo llevaría

# --- gregüescos: un globo a tiras por pierna, que se junta con el otro en el centro y se cierra con una cinta sobre la rodilla
for l, s in (('l', 1), ('r', -1)):
    k0, k1 = H['calf_' + l], zv(503)
    PER = [(0, .100, .108, .118), (.10, .108, .115, .132), (.28, .128, .135, .164), (.50, .146, .150, .178), (.70, .155, .146, .170), (.85, .158, .118, .136), (.94, .158, .090, .102), (1, .158, .074, .086)]  # centro, medio ancho y medio fondo, de la cintura a la rodilla
    def greg(u, v, g, s=s):
        c_, rx, ry = interpola(PER, v); z = mezcla(zv(322), k1, v); a = 2 * math.pi * u; hin = paso(0, .25, v) * paso(1, .9, v); b = .013 * (g - .6) * (.4 + .6 * hin); x = c_ + (rx + b) * math.sin(a); y = mezcla(-.040, -.030, v) - (ry + b) * math.cos(a)
        return V((s * max(.002 + .012 * paso(.3, .9, v), x), y, z + .006 * math.sin(3 * a + 1) * hin))
    def w(p, l=l):
        t = paso(ZC + .02, ZC - .20, p.z) * (.55 + .45 * paso(0, .10, abs(p.x))); r = .5 * paso(zv(480), k1, p.z); return {'pelvis': 1 - t, 'thigh_' + l: t * (1 - r), 'calf_' + l: t * r}
    a_tiras('greguesco_' + l, greg, 14, 26, w)
    def cinta(u, v, s=s): a = 2 * math.pi * u; r = .006 * math.sin(math.pi * v); return V((s * (.158 + (.074 + r) * math.sin(a)), -.030 - (.086 + r) * math.cos(a), mezcla(k1 + .006, zv(518), v)))
    o = rejilla('cinta_' + l, cinta, 40, 4, TIRAS[0], True); o.data.materials.append(formas.MATS[TIRAS[1]])
    for i, p in enumerate(o.data.polygons): p.material_index = i // 4 // 2 % 2
    grosor(o, .003); pesar(o, lambda p, l=l: {'thigh_' + l: .5, 'calf_' + l: .5})

# --- botas de media caña, arrugadas, con la vuelta ancha
for l, s in (('l', 1), ('r', -1)):
    escarpe(l, K_, 0); k, t = H['calf_' + l], H['foot_' + l]; f_ = lambda z: (k.z - z) / (k.z - t.z); t0, t1 = f_(zv(612)), f_(.055); S = cana(l, 'calf', 'foot', t0, t1, .013); ww = lambda p, l=l, t=t: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(t.z + .10, t.z - .01, p.z)); fa = 0 if s > 0 else 2
    def caña(u, v): a = 2 * math.pi * u; b = paso(0, .12, v) * paso(1, .93, v); return S(u, v, .004 + b * (.0065 * math.sin(26 * v + 1.3 * math.sin(a + fa)) + .0045 * math.sin(43 * v + 1.7 * math.cos(2 * a + fa))))
    pesar(rejilla('cana_bota', caña, 40, 44, K_, True), ww)
    if PICA:
        c0, c1 = f_(zv(588)), f_(zv(630)); G = cana(l, 'calf', 'foot', c0, c1, .021, lambda q: .006 * (1 - q)); o = chapa('vuelta', G, K_, lambda p, l=l: {'calf_' + l: 1}, 40, 6, g=.006)
        for v in (.03, .97): relieve('vuelta_r', G, vuelta(v, 40), .009, K_, lambda p, l=l: {'calf_' + l: 1}, .009, True)
    else: relieve('vuelta_r', S, vuelta(.012, 40), .020, K_, ww, .009, True); relieve('vuelta_r', S, vuelta(.075, 40), .004, K_, ww, .006, True)
    pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .06]; yb = max(p.y for p in pie) + .012; tal = [p.x for p in pie if p.y > yb - .07]; cx = (min(tal) + max(tal)) / 2; an = (max(tal) - min(tal)) / 2 + .010; w = lambda p, l=l: {'foot_' + l: 1}
    pesar(torno('tacon', [(0, .030), (.90, .030), (1, .026), (1.04, .001), (0, .001)], 24, 'suela_t', Matrix.Translation((cx, yb - .046, 0)) @ Matrix.Diagonal((an, .050, 1, 1))), w)
    sandalia(l, 'suela_t', False); o = bpy.data.objects[f'suela_{l}']; o.data.transform(Matrix.Translation((0, 0, .012)))

# --- tela y cuero que cruzan el pecho o cuelgan de la cintura
NB = 120
def cruzada(sups, P0, P1, ancho, pliegue, estrecha=1.):
    """Banda del hombro P0 a la cadera P1, tensa sobre lo que haya debajo. Devuelve su superficie: u da la vuelta (0 en el hombro y .5 en la cadera, por delante de 0 a -.5) y v la cruza."""
    CB = (P0 + P1) / 2; dB = (P0 - P1).normalized(); lB = V((dB.z, 0, -dB.x)); RB = []
    def toca(o, e): return max([(k[0] - o).dot(e) for t in sups if (k := t.ray_cast(o + e * .6, -e))[0]], default=.0)
    for j in range(9):
        o_ = CB + lB * mezcla(-ancho, ancho, j / 8); F = [toca(o_, dB * math.cos(a) + V((0, 1, 0)) * math.sin(a)) for a in [2 * math.pi * i / NB for i in range(NB)]]; TT = [V((r * math.cos(2 * math.pi * i / NB), r * math.sin(2 * math.pi * i / NB))) for i, r in enumerate(F)]
        Q = []
        for i in range(NB):  # la tela tensa salta los huecos: se queda con la envolvente
            e = V((math.cos(2 * math.pi * i / NB), math.sin(2 * math.pi * i / NB))); Q.append(max([F[i]] + [(lambda den_: 0 if abs(den_) < 1e-6 else (A.x * B.y - A.y * B.x) / den_)(e.x * (B.y - A.y) - e.y * (B.x - A.x)) for g in range(2, 13) for A, B in ((TT[(i - g) % NB], TT[(i + g) % NB]),)]))
        for _ in range(4): Q = [max(F[i], (Q[i - 1] + 2 * Q[i] + Q[(i + 1) % NB]) / 4) for i in range(NB)]
        RB.append(Q)
    def f(u, v, mas=0):
        x = max(0, min(1, v)) * 8; j = min(7, int(x)); i = round(u * NB) % NB; r = mezcla(RB[j][i], RB[j + 1][i], x - j); a = 2 * math.pi * u; junta = .5 * (1 + math.cos(a - math.pi)); an = mezcla(1.05, estrecha, paso(.90, 1, junta)) if estrecha < 1 else 1; pl = abs(math.sin(math.pi * (4 * v + .35 * math.sin(a * 2 + 1)))) ** .8
        return CB + lB * mezcla(-ancho, ancho, v) * an + (dB * math.cos(a) + V((0, 1, 0)) * math.sin(a)) * (r + .007 + pliegue * pl * min(1, 9 * v, 9 * (1 - v)) + mas)
    return f
wn = lambda p: {'pelvis': .7, 'spine_01': .3}
def nudo(N0, sups, colas):
    """Nudo de la banda y sus caídas de flecos: colas = [(hacia dónde se va, dónde acaba, medio ancho, fase, separación)]."""
    pesar(tubo('nudo', [N0 + V((.012, 0, 0)) + (V((.2, -1, .1)).normalized() * math.cos(a) + V((.1, .2, 1)).normalized() * math.sin(a)) * .030 for a in [2 * math.pi * i / 18 for i in range(18)]], .019, 'banda_t', True, 9), wn); esfera('nudo', N0 + V((.006, -.004, 0)), .034, 'banda_t', wn, (.9, 1, 1))
    for dx, y1, an, fa, sep in colas:
        def caida(u, v):
            z = mezcla(N0.z - .012, zv(y1), v); a = math.atan2(N0.x + dx * v, -N0.y) - .10 * v; w_ = (2 * u - 1) * an * mezcla(.45, 1.25, v ** .6); e = V((math.sin(a), -math.cos(a), 0)); la = V((math.cos(a), math.sin(a), 0)); o_ = V((0, 0, z)) + la * w_ + e * .05
            r = max([(k[0] - o_).dot(e) for t in sups if (k := t.ray_cast(o_ + e * .5, -e))[0]], default=.12); return o_, e, max(r + sep, V((N0.x, N0.y, 0)).length - .050)
        T_ = [[caida(i / 10, j / 26) for j in range(27)] for i in range(11)]; RC = [max(f[j][2] for f in T_) for j in range(27)]
        RC = [max(q - .0045 * abs(j - k) for k, q in enumerate(RC)) for j in range(27)]  # cuelga del canto de la escarcela, sin remeterse debajo
        P = [[T_[i][j][0] + T_[i][j][1] * (RC[j] + .009 * math.sin(.9 * i + fa + .06 * j) * paso(0, 5, j)) for j in range(27)] for i in range(11)]
        wc = lambda p: (lambda t: {'pelvis': 1 - t, 'thigh_l': t})(.75 * paso(ZC + .06, ZC - .22, p.z)); o = rejilla('caida', lambda u, v: P[round(u * 10)][round(v * 26)], 10, 26, 'banda_t'); grosor(o, .004); pesar(o, wc)
        for i in range(16): p = P[min(10, i * 11 // 16)][26].lerp(P[min(10, i * 11 // 16 + 1)][26], (i * 11 / 16) % 1); pesar(tubo('fleco', [p + V((0, 0, .004)), p + V((.002 * math.sin(i * 2), .002 * math.cos(i), -.020)), p + V((.004 * math.sin(i * 2), .003 * math.cos(i), -.040 - .004 * (i % 3)))], .0028, 'banda_t', False, 4), wc)

# --- coselete: peto con arista y espaldar, launa de la cintura, cinto y escarcelas
if PICA:
    prenda('peto', A_, zv(268), ZN - .004, .026, .25, (.080, .06), 22, lambda c, n: .012 * math.exp(-(c.x / .035) ** 2) * paso(1.52, 1.35, c.z) if c.y < 0 else 0); o = bpy.data.objects['peto']; bm = bmesh.new(); bm.from_mesh(o.data)
    cortar(bm, lambda p: abs(p.x) - .160 - .07 * (1 - paso(1.33, 1.44, p.z))); cortar(bm, lambda p: 1 - math.hypot(p.x / .105, (p.z - ZN) / (.120 if p.y < -.03 else .070)))  # sisas y escote
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); bm.to_mesh(o.data); LZ = bordes(bm); bm.free(); PT = superficie('peto')
    pesar(bpy.data.objects['peto'], rigido); SISA = [z_ for z_ in LZ if max(abs(p.x) for p in z_) > .12 and min(abs(p.x) for p in z_) > .06]; CUELLO = max((z_ for z_ in LZ if z_ not in SISA), key=lambda z_: min(p.z for p in z_))
    for z_ in LZ: pesar(tubo('peto_r', suave(z_, 4, True), .0062, R_, True, 8), rigido)
    for z_ in SISA:  # el cuero que asoma por la sisa
        z_ = suave(z_, 6, True); c_ = sum(z_, V()) / len(z_); s = sig(c_.x)
        for d_, r_ in ((.012, .013), (.026, .010)): pesar(tubo('sisa', [p + V((s * d_, 0, 0)) for p in z_], r_, K_, True, 8), lambda p, l='l' if s > 0 else 'r': {'spine_03': .6, 'clavicle_' + l: .4})
        for i in range(3, len(z_), max(4, len(z_) // 9)):
            p = z_[i]; q, n, _, _ = PT[0].find_nearest(p + (c_ - p).normalized() * -.018)
            if n and abs(n.x) < .8: roblon(q + n * .001, n, rigido)
    for i in range(7): p = CUELLO[i * len(CUELLO) // 7]; q, n, _, _ = PT[0].find_nearest(p + V((p.x, p.y + .02, -.06)).normalized() * .020); roblon(q + n * .001, n, rigido)
    SZ = silueta(zv(360), zv(255)); JB = superficie('peto')
    def cintura(a, y): return cen(a, SZ(a, zv(y)), zv(y))
    LAM = [max(talle(2 * math.pi * i / 96, z) for z in (zv(265), zv(288), zv(300), zv(313))) for i in range(96)]
    for _ in range(6): LAM = [(LAM[i - 1] + LAM[i] * 2 + LAM[(i + 1) % 96]) / 4 for i in range(96)]
    lam = lambda a: (lambda x: mezcla(LAM[int(x) % 96], LAM[(int(x) + 1) % 96], x % 1))(a / (2 * math.pi) % 1 * 96)
    def aro_(nombre, y0, y1, sep, mat, ribete=None, g=.004, panza=.0, w=tronco, ciñe=0):  # ciñe pega el canto de arriba al peto
        f = lambda u, v, m=0: cen(2 * math.pi * u, mezcla(lam(2 * math.pi * u), SZ(2 * math.pi * u, zv(262)) + .004, ciñe * max(0, 1 - v) ** 1.5) + sep + panza * math.sin(math.pi * v) + m, zv(mezcla(y0, y1, v))); o = rejilla(nombre, f, 96, 5, mat, True); grosor(o, g); pesar(o, w)
        for v in ((0, 1) if ribete else ()): pesar(tubo(nombre + '_r', [f(i / 96, v, .004) for i in range(96)], .0046, ribete, True, 6), w)
        return f
    aro_('launa', 262, 292, .030, A_, R_, panza=.004, ciñe=1); CI = aro_('cinto', 290, 311, .036, 'cinto_t', None, .006, .003)
    for v in (.12, .88): pesar(tubo('cinto_c', [CI(i / 96, v, .0062) for i in range(96)], .0012, 'lienzo', True, 4), tronco)
    hx = CI(.0, .5, .012); pesar(tubo('hebilla', [hx + V((sx * .036, -.002, sz * .034)) for sx, sz in ((-1, -1), (0, -1.02), (1, -1), (1.02, 0), (1, 1), (0, 1.02), (-1, 1), (-1.02, 0)) for _ in (0, 1)], .0066, L_, True, 8), tronco); pesar(tubo('hebilla_p', [hx + V((-.034, -.004, 0)), hx + V((.036, -.007, 0))], .0042, L_, False, 6), tronco); pesar(tubo('trabilla', [CI(.055, v, .004) for v in (0, .5, 1)], .008, 'cinto_t', False, 6), tronco)
    for a0, a1, n in ((9, 100, 26), (-100, -9, 26), (104, 177, 22), (183, 256, 22)):  # dos escarcelas por delante y dos por detrás, abiertas en el centro
        a0, a1 = math.radians(a0), math.radians(a1); cen_ = min((a0, a1), key=lambda a: abs(math.sin(a)))  # el canto que da a la abertura
        def esc(u, v, m=0): a = mezcla(a0, a1, u); f = math.exp(-abs(a - cen_) / .20); e = paso(0, 1, v); a += (.10 * v) * (1 if a0 == cen_ else -1) * f; return cen(a, lam(a) + .032 + .050 * v + .010 * v * v + m, zv(mezcla(306, 350, v)))
        o = rejilla('escarcela', esc, n, 7, A_); grosor(o, .005); pesar(o, tronco); can = [esc(0, j / 7, .003) for j in range(8)] + [esc(i / n, 1, .003) for i in range(1, n)] + [esc(1, 1 - j / 7, .003) for j in range(8)]; pesar(tubo('escarcela_r', can, .0050, R_, False, 6), tronco)
        for u in (.08, .36, .64, .92): p = esc(u, .80, .005); roblon(p, V((p.x, p.y, .02)), tronco)
        for u in (.10, .90): p = esc(u, .28, .005); roblon(p, V((p.x, p.y, .02)), tronco)
    # --- banda carmesí del hombro derecho a la cadera izquierda, con el nudo y dos caídas de flecos
    banda_ = cruzada(superficie('peto', 'launa', 'cinto', 'jubon'), V((-.128, -.02, ZH + .05)), V((.176, -.02, zv(278))), .046, .011, .34); o = rejilla('banda', banda_, NB, 24, 'banda_t', True); grosor(o, .004); pesar(o, rigido)
    nudo(banda_(.5, .5) + V((.004, -.034, -.004)), superficie('greguesco_l', 'escarcela', 'escarcela.002', 'cinto', 'launa'), ((-.020, 398, .030, .4, .010), (.028, 432, .034, 2.1, .020)))

# --- lechuguilla: el lienzo va y viene en ochos
GO = Matrix.Translation((0, -.030, zv(115)) if PICA else (0, -.020, zv(105))) @ Matrix.Rotation(math.radians(9), 4, 'X')
wl = lambda p: {'neck_01': .45, 'spine_03': .55}
o = rejilla('lechuguilla', lambda u, v: GO @ ochos(u, v, 24, .066, .142 if PICA else .118, .024 if PICA else .019, .052), 432, 6, 'lienzo', True); grosor(o, .003); pesar(o, wl)
o = rejilla('cabezon', lambda u, v: GO @ V((.076 * math.sin(2 * math.pi * u), -.076 * math.cos(2 * math.pi * u), mezcla(-.06, .024, v))), 40, 4, K_, True); pesar(o, wl); teñir(o, 'lienzo', lambda p: p.z > zv(125))

# --- bigote de guías vueltas hacia arriba, perilla y melena rizada bajo el morrión
PELO = (.034, .018, .011)
for p in base.polygons if PICA else ():
    c, n = p.center, p.normal; x = abs(c.x); z = c.z - ZO
    if n.y > .1 or x > .034 or not -.135 < z < -.094: continue
    if random.random() < .85:
        L = .016 + .030 * math.exp(-(x / .020) ** 2) * paso(-.092, -.112, z); o_ = c + V((random.uniform(-.003, .003), 0, random.uniform(-.003, .003))); mechon('perilla', [fuera_de(o_ + n * .010 * math.sin(math.pi * .7 * t) + V((-c.x * .75 * t * t, -.010 * t, -L * t)), .002) for t in (0, .33, .67, 1)], .0066, cabeza, PELO, .5)
for s in (1, -1):
    for i in range(9):
        l = []; e = (i - 4) / 4
        for k in range(12):
            t = k / 11; x = .003 + (.068 if PICA else .040) * t; z = ZO + interpola([(0, -.0600), (.35, -.0700), (.62, -.0740), (.82, -.0660), (1, -.0500)] if PICA else [(0, -.0600), (.4, -.0670), (1, -.0790)], t)[0] - .0068 * e * (1 - paso(.35, .95, t)); q = arbol.ray_cast(V((s * min(x, .046), -.6, z)), V((0, 1, 0)))[0]; l.append(V((s * x, q.y - .005 - .009 * (1 - e * e) * math.sin(math.pi * min(1, t + .15)) + .15 * max(0, x - .046), z)))
        mechon('bigote', l, .0040, cabeza, PELO, .5)
TM = math.radians(19); MO = Matrix.Translation((0, CR.y + .006, ZO + .040)) @ Matrix.Rotation(-TM, 4, 'X'); RX, RY, RZ = CX + .024, CY + .020, .138
for cp, n, r in ((0, 30, .0085), (1, 30, .0078), (2, 26, .0070), (3, 22, .0064)):  # rizos sueltos por capas
    for i in range(n):
        A = mezcla(70, 290, (i + .5 * (cp % 2)) / (n - .5)) + random.uniform(-4, 4); g = math.radians(A); de = V((math.sin(g), -math.cos(g), 0)); ot = V((math.cos(g), math.sin(g), 0)); fase = random.uniform(0, 6.28); at = abs(math.cos(g)); z0, z1 = ZO + mezcla(.022, .0, at) - .012 * cp, ZO - (mezcla(.088, .096, at) if PICA else mezcla(.046, .072, at)) + .021 * cp + random.uniform(-.010, .006); l = []
        for k in range(11):
            t = k / 10; sale = .004 + .008 * cp + .015 * math.sin(math.pi * min(1, t * .8)) + .012 * paso(.6, 1, t); b = paso(.05, .4, t); l.append(fuera_de(V((de.x * (CX + sale), CR.y + de.y * (CY * .97 + sale), mezcla(z0, z1, t))) + ot * .012 * math.sin(fase + 15 * t) * b + de * .009 * math.cos(fase + 15 * t) * b, .006 + .005 * cp))
        mechon('melena', l, r, cabeza, tuple(c * random.uniform(.8, 1.35) for c in PELO), .55)

# --- morrión: bóveda, cresta en media luna y ala que sube en pico por delante y en dos cuernos por detrás
def bov(g, e, s=0): a = math.radians(g); return MO @ V(((RX * math.cos(e) + s) * math.sin(a), -(RY * math.cos(e) + s) * math.cos(a), RZ * math.sin(e) + s * math.sin(e)))
o = rejilla('morrion', lambda u, v: bov(u * 360, mezcla(-.22, math.pi / 2, v)), 72, 22, 'morrion', True); grosor(o, .004); pesar(o, cabeza)
def cresta_(f, h): a = math.radians(f); return MO @ V((0, -(RY + .002 + h) * math.cos(a), (RZ + .002 + h) * math.sin(a)))
alto_c = (lambda f: .010 + .080 * math.sin(math.pi * max(0, min(1, (f - 4) / 172))) ** .62) if PICA else lambda f: .008 + .078 * (lambda t: (t / .66) ** .85 if t < .66 else ((1 - t) / .34) ** .55)(max(0, min(1, (f - 4) / 172)))  # la suya sube hasta un pico echado atrás
for s in (1, -1):  # dos caras que se juntan en el filo
    o = rejilla('cresta_m', lambda u, v: cresta_(mezcla(4, 176, u), alto_c(mezcla(4, 176, u)) * v - .010 * (1 - v)) + V((s * mezcla(.0280, .0030, v ** .6) * math.sin(math.pi * mezcla(.06, .94, u)) ** .5, 0, 0)), 44, 7, 'morrion'); pesar(o, cabeza); pesar(tubo('cresta_p', [cresta_(f, -.001) + V((s * .0290 * math.sin(math.pi * mezcla(.06, .94, (f - 4) / 172)) ** .5, 0, 0)) for f in range(4, 177, 4)], .0036, 'morrion', False, 6), cabeza)
pesar(tubo('cresta_r', [cresta_(f, alto_c(f)) for f in range(2, 179, 3)], .0052, R_, False, 8), cabeza)
ALA = [(0, .052, .036), (5, .050, .014), (14, .047, -.018), (32, .046, -.052), (58, .055, -.074), (88, .064, -.082), (104, .068, -.062), (114, .068, -.018), (121, .064, .034), (126, .060, .056), (131, .058, .018), (140, .056, -.022), (155, .052, -.044), (180, .049, -.050)]
def ala(u, v, mas=0): g = u * 360 - 180; sa, al = interpola(ALA, abs(g)); a = math.radians(g); r = v * (1 + .10 * math.sin(math.pi * v)); return MO @ V(((RX + sa * r) * math.sin(a), -(RY + sa * r) * math.cos(a), -.006 + al * v ** 1.5 - .010 * math.sin(math.pi * v) + mas))
o = rejilla('ala_m', ala, 180, 8, 'morrion', True); grosor(o, .0035); pesar(o, cabeza); pesar(tubo('ala_r', suave([ala(i / 180, 1, .001) for i in range(180)], 1, True), .0050, R_, True, 8), cabeza)
pesar(tubo('faja_m', [bov(i * 5, .17, .003) for i in range(72)], .0024, 'morrion', True, 5), cabeza)
for i in range(14): g = 360 * (i + .5) / 14; p = bov(g, .07, .001); roblon(p, MO.to_3x3() @ V((math.sin(math.radians(g)), -math.cos(math.radians(g)), .1)), cabeza, .0078)

# --- pica: 1,33 m bajo la mano y 2,17 por encima. En la guardia de las vistas sale recortada: su largo es el del arma suelta y la estocada
if PICA:
    ABA, ARR = 1.33, 2.17; q = agarre('r'); mano = lambda p: {'hand_r': 1}; tallo(q, 'asta', [(0, -ABA + .02), (.0210, -ABA + .02), (.0220, 0), (.0195, ARR - .44), (0, ARR - .44)], 'fresno', 'r', 14)
    cubo = [(.0195, ARR - .480)]
    for i in range(3): z = ARR - .478 + .037 * i; cubo += [(.0275, z), (.0295, z + .004), (.0295, z + .024), (.0275, z + .028), (.0225, z + .030), (.0225, z + .036)]
    tallo(q, 'cubo', cubo, R_, 'r', 18)
    tallo(q, 'regaton', [(0, -ABA), (.0255, -ABA), (.0275, -ABA + .006), (.0275, -ABA + .028), (.0250, -ABA + .032), (.0250, -ABA + .090), (.0285, -ABA + .094), (.0285, -ABA + .108), (.0250, -ABA + .112), (.0210, -ABA + .114)], R_, 'r', 18)
    HO = [(-.372, .0225), (-.340, .0230), (-.258, .0450), (0, .0006)]  # cuatro caras con las aristas biseladas
    def moharra(u, v): z, r = HO[round(v * 3)]; k = round(u * 8) % 8; a = math.pi / 2 * (k // 2) + (.07 if k % 2 else -.07); return q @ V((r * math.cos(a), r * math.sin(a), ARR + z))
    o = rejilla('moharra', moharra, 8, 3, R_, True); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; pesar(o, mano)
def cierra():
    quitar(cuerpo, lambda p: .10 < p.z < ZC + .05 and abs(p.x) < .36 and por_brazo(p) < .1 or p.z < .10 or ZC < p.z < ZH - .06 and por_brazo(p) < .1 and abs(p.x) < .24 or ZC - .1 < p.z < ZN and .05 < por_brazo(p) < 1.75 or p.z > ZO + .10)
    terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
if PICA: cierra()
