# Viste a Leónidas según las vistas de Diego: coraza musculada y grebas de bronce, faldellín carmesí con pteruges, casco de cresta roja, capa prendida al hombro derecho, lanza y escudo con la lambda.
from ropero import *
REY = PERSONAJE == 'leonidas'  # los espartanos de su muro (armadura_espartano.py) visten lo mismo, sin cresta ni embozo y con el escudo del umbo
material('bronce_l', 'metal', (.120, .056, .018), (.38, .172, .050)); material('oro_l', 'metal', (.50, .25, .045), (.90, .56, .16)); material('bronce_e', 'metal', (.085, .036, .012), (.29, .130, .040))
material('carmesi', 'tela', (.075, .001, .002), (.245, .001, .004)); material('cuero_l', 'cuero', (.030, .014, .010), (.105, .050, .034)); material('cuero_s', 'cuero', (.045, .018, .010), (.150, .064, .036)); material('asta_l', 'madera', (.070, .022, .012), (.215, .078, .040)); material('tabla', 'madera', (.050, .018, .010), (.165, .066, .034), vetas=1)
ACABADO['piel'] = dict(valor=.80, sat=1.14, tinte=(1., .80, .62)); ACABADO['cejas'] = (.20, .13, .09); ACABADO['ojos'] = (.55, .42, .32); random.seed(11)
B_, O_, C_ = 'bronce_l', 'oro_l', 'carmesi'; PX, PE = ZO / 1387, ZO / 1258  # metros por píxel de las vistas sin equipo y con él: los ojos mandan
def zv(y): return (1500 - y) * PX  # altura de un píxel de la vista sin equipo
def ze(y): return (1492 - y) * PE  # y de la equipada
piel = pesos_cuerpo; sig = lambda x: 1 if x > 0 else -1

# --- coraza cortada del torso, con el peto montado sobre el vientre
PEC = [(0, 408), (9, 397), (28, 386), (50, 383), (75, 388), (98, 398), (116, 410), (132, 413), (150, 404)]  # canto bajo del peto: x desde el centro e y
canto_p = lambda x: zv(interpola(PEC, abs(x) / PX)[0])
def musculo(c, n):  # abdominales en tres filas, oblicuos y el escalón del peto
    if c.y > -.02: return -.005 * math.exp(-(c.x / .014) ** 2) * paso(zv(300), zv(340), c.z)
    g = lambda v, m, a: math.exp(-((v - m) / a) ** 2); x, y = abs(c.x) / PX, 1500 - c.z / PX; h = .009 * paso(-.006, .006, c.z - canto_p(c.x)) + .005 * g(x, 62, 40) * g(y, 345, 38)
    for m in (430, 481, 536): h += .0085 * g(x, 37, 25) * g(y, m, 19)
    for m in (450, 500, 545): h += .005 * g(x, 100, 18) * g(y + .5 * (x - 100), m, 14)
    return h - .005 * g(x, 0, 8) * paso(600, 540, y)
prenda('coraza', B_, zv(612), ZN + .005, .014, -.055, (.112, .105), 4, musculo, None); o = bpy.data.objects['coraza']; pesar(o, piel); CO = superficie('coraza')
bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, lambda p: min(-.02 - p.y, ZN - zv(278) - math.hypot(p.x, p.z - ZN))); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0012); bm.to_mesh(o.data)
for l in bordes(bm):
    if max(p.z for p in l) > zv(480): pesar(tubo('ribete', suave(l, 5, True), .0068, O_, True, 8), piel)
bm.free()
def moldura(pts, r, w=rigido): pesar(tubo('moldura', pts, r, O_, False, 8), w)
moldura([ante(CO[0], x * PX, canto_p(x * PX) + .001, .003) for x in range(-134, 135, 4)], .0058)
def faja(u, v, s=0):  # cinturón ancho de la coraza, que baja en curva por delante
    a = 2 * math.pi * u; d = (1 + math.cos(a)) / 2; y = mezcla(mezcla(580, 603, d), mezcla(632, 659, d), v); return cen(a, talle(a, zv(600)) + .026 + .006 * v + s, zv(y))
o = rejilla('cinto', faja, 96, 6, B_, True); grosor(o, .004); pesar(o, tronco)
for v in (0, 1): pesar(tubo('cinto_r', [faja(i / 96, v, .003) for i in range(96)], .0066, O_, True, 8), tronco)

# --- faldellín plisado y pteruges de cuero con remate de oro
falda = falda_corta(zv(884), 26); o = rejilla('falda', lambda u, v: falda(u, v, .012 * v), 208, 16, C_, True); grosor(o, .003); pesar(o, tronco)
pesar(tubo('falda_d', [falda(i / 208, .955, .0125) for i in range(208)], .0016, C_, True, 4), tronco)
NP = 14
for i in range(NP):
    a0 = 2 * math.pi * i / NP; d = (1 + math.cos(a0)) / 2; y1 = mezcla(712, 752, d); an = .0215
    def lengua(u, v, s=0, y0=636, y1=y1, a0=a0):
        w = 2 * u - 1; z = zv(mezcla(y0, y1, v) - 9 * abs(w) * paso(.86, 1, v)); a = a0 + w * an * mezcla(.92, 1.08, v) / .185; v_ = max(0, (1.100 - z) / (1.100 - zv(884))); p = falda(a / (2 * math.pi) % 1, v_, .018, 0); q = cen(a, talle(a, ZC) + .024, z); return max(p, q, key=lambda k: math.hypot(k.x, k.y)) + V((math.sin(a), -math.cos(a), 0)) * (s + .003 * (1 - w * w))
    o = rejilla('lengua', lengua, 4, 14, 'cuero_l'); grosor(o, .005); pesar(o, tronco)
    o = rejilla('remate', lambda u, v: lengua(mezcla(-.05, 1.05, u), mezcla(.80, 1.02, v), .0055), 4, 6, O_); grosor(o, .004); pesar(o, tronco)
    for u in (.10, .90): pesar(tubo('lengua_c', [lengua(u, .78 * j / 8, .0052) for j in range(9)], .0013, 'cuero_s', False, 4), tronco)

# --- brazales, grebas con correas y sandalias
def hebilla(p, n, t, w, k=1.):  # marco de oro con su pasador
    q = mira(p, n); x = q.to_3x3().inverted() @ t; g = math.atan2(x.y, x.x); q = q @ Matrix.Rotation(g, 4, 'Z'); pesar(tubo('hebilla', [q @ V((sx * .013 * k, sy * .012 * k, .003)) for sx, sy in ((-1, -1), (0, -1.05), (1, -1), (1.05, 0), (1, 1), (0, 1.05), (-1, 1), (-1.05, 0))], .0026, O_, True, 5), w); pesar(tubo('hebilla_p', [q @ V((-.013 * k, 0, .004)), q @ V((.013 * k, 0, .005))], .0020, O_, False, 5), w)
for l, s in (('l', 1), ('r', -1)):
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .14, .90, .010, lambda t: .010 * (1 - t) ** 2); chapa('brazal', S, B_, w, 40, 14)
    for v in (.02, .97): relieve('brazal_r', S, vuelta(v, 40), .015, O_, w, .009, True)
    k, t = H['calf_' + l], H['foot_' + l]; w = lambda p, l=l: {'calf_' + l: 1}
    def espinilla(u, v, m=0):  # sube en pico por delante, hasta la rodilla
        a = 2 * math.pi * u; d = (1 + math.cos(a)) / 2; z = mezcla(zv(mezcla(1118, 1062, d ** 1.6)), zv(1340), v); f = max(0, min(1, (k.z - z) / (k.z - t.z))); c = k.lerp(t, f); e = V((math.sin(a), -math.cos(a), 0)); r = 0
        for dz in (-.012, 0, .012): h_ = arbol.ray_cast(V((c.x, c.y, z + dz)), e); r += min(.085, h_[3] if h_[0] else .05) / 3
        return V((c.x, c.y, z)) + e * (r + .010 + .006 * d ** 6 * (1 - v) + .005 * paso(.80, 1, v) + m)
    G = [[espinilla(i / 40, j / 22) for j in range(23)] for i in range(40)]
    for _ in range(3): G = [[(G[i - 1][j] + G[(i + 1) % 40][j] + G[i][j] * 2) / 4 for j in range(23)] for i in range(40)]
    S = lisa(G, lambda p, k=k, t=t: p - k.lerp(t, max(0, min(1, (k.z - p.z) / (k.z - t.z))))); chapa('greba', S, B_, w, 40, 22)
    for v in (.012, .985): relieve('greba_r', S, vuelta(v, 40), .016, O_, w, .010, True)
    for v in (.30, .66):  # dos correas por detrás
        relieve('correa', S, recta((.34, v), (.66, v), 14), .024, 'cuero_s', w, .006); p = S(.5, v, .006); hebilla(p, (p - S(.5, v)).normalized(), V((1, 0, 0)), w)
    relieve('greba_c', S, recta((.5, .04), (.5, .96), 16), .004, 'bronce_e', w, .003)
    sandalia(l, 'cuero_s', False); pie = empeine(l); F = H['foot_' + l]; w = piel
    for a, b in ((.12, .30), (.34, .56), (.58, .84)): relieve('tira', pie, [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)], .017, 'cuero_s', w, .006)
    relieve('tira_c', pie, recta((.5, .24), (.5, 1), 16), .018, 'cuero_s', w, .0075)
    T_ = cana(l, 'calf', 'foot', .80, .90, .006); wc = lambda p, l=l: {'calf_' + l: .7, 'foot_' + l: .3}; relieve('tira_t', T_, vuelta(.5, 40), .024, 'cuero_s', wc, .007, True)
    c0, c1 = T_(0, .5), pie(.5, .97); pesar(tubo('tira_u', [c0.lerp(c1, i / 4) + V((0, -.005 - .006 * math.sin(math.pi * i / 4), 0)) for i in range(5)], .0080, 'cuero_s', False, 6), wc)
    p = T_(.25 if s > 0 else .75, .5, .008); hebilla(p, V((s, 0, 0)), V((0, 1, 0)), wc, .85)
    for v in (.36, .62, .88): esfera('remache', pie(.5, v, .009), .0048, O_, w)
    bm = trozo(lambda c: c.x * s > 0 and c.z < .19, [lambda c: c.z - .135, lambda c: .004 - c.z, lambda c: F.y + .014 + .35 * (.09 - c.z) - c.y], .004, 1); o = objeto('talon', bm, 'cuero_s'); grosor(o, .003); pesar(o, piel)

# --- casco: bóveda recortada para la cara, las orejas y la nuca, con nariz corta
CC = V((0, CR.y + .004, ze(205))); RX, RY, RZ = CX + .026, CY + .026, ze(147) - ze(205); RZ = max(RZ, CR.z + CZ + .016 - CC.z)
def boveda(g, z, s=0):
    a = math.radians(g); e = min(1, max(0, (z - CC.z) / RZ)); k = math.sqrt(max(0, 1 - e ** 2.2)) if z > CC.z else 1 - .05 * paso(CC.z, ze(270), z); at = paso(105, 140, abs(g)) * paso(ze(246), ze(286), z); at *= at
    q = V(((RX * k + s) * math.sin(a), CC.y - (RY * k + s) * math.cos(a), z + s * e)); q.y -= .006 * max(0, math.cos(a)) ** 12 * paso(ze(300), ze(240), z); return q + V((math.sin(a), -math.cos(a), 0)) * .030 * at
def angulo(p): return math.degrees(math.atan2(p.x / RX, -(p.y - CC.y) / RY))
CEJA = [(0, 233), (7, 226), (18, 218), (36, 212), (48, 215), (57, 224), (62, 236), (90, 236)]
def cara(p):  # > 0 en lo que queda al aire por delante
    if p.y > CC.y - .02: return -.05
    x, y = abs(p.x) / PE, 1492 - p.z / PE; ojo = min((y - interpola(CEJA, x)[0]), 60 - x, 249 - y); boca = min(y - 243, 40 - x); return max(ojo, boca) * PE
def bajo(p):  # borde de abajo: carrillera en punta, arco de la oreja y cubrenuca
    g = abs(angulo(p)); y = interpola([(0, 314), (24, 314), (72, 291), (80, 287), (84, 256), (91, 243), (98, 242), (105, 252), (114, 272), (128, 283), (180, 288)], g)[0]; return (1492 - y) * PE - p.z
def casco_(u, v): g = u * 360 - 180; return boveda(g, CC.z + RZ * math.cos(v / .42 * math.pi / 2)) if v < .42 else boveda(g, mezcla(CC.z, ze(322), (v - .42) / .58))
o = rejilla('casco', casco_, 180, 64, B_, True); bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, cara); cortar(bm, bajo); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0012); LZ = max(bordes(bm), key=len); bm.to_mesh(o.data); bm.free(); grosor(o, .004); pesar(o, cabeza)
pesar(tubo('casco_r', suave(LZ, 1, True), .0052, O_, True, 8), cabeza)
ceja = lambda g: ze(mezcla(152, 246, (abs(g) / 140) ** 1.15)); moldura([boveda(g, ceja(g), .003) for g in range(-140, 141, 4)], .0062, cabeza)
moldura([boveda(0, mezcla(ze(229), ceja(0), i / 12), .001) for i in range(13)], .0034, cabeza)
def lomo(f, h):  # punto del casco a f grados de la coronilla, de proa a nuca
    r = V((0, math.sin(math.radians(f)), math.cos(math.radians(f)))); z = CC.z + RZ * r.z * (1 if r.z > 0 else .85); return boveda(0 if r.y < 0 else 180, z) + r * h, r
F0, F1 = -26, 108
if REY: cresta(lomo, F0, F1, lambda f: mezcla(.046, .020, paso(F0 + 20, 95, f)), lambda f: mezcla(.022, .013, paso(F0, 80, f)), lambda f: mezcla(.150, .165, paso(F0, 50, f)) + .06 * paso(80, F1, f), (.27, .004, .007), B_, O_)

# --- barba cerrada y rizos que asoman bajo la nuca
PELO = (.044, .017, .007); barba_ondas(PELO, .019, .009, .005, .032, .0046, .45, .45)
for capa_, n, r in ((0, 22, .0100), (1, 20, .0088), (2, 17, .0078)):
    for i in range(n):
        A = mezcla(86, 274, (i + .5 * (capa_ % 2)) / (n - .5)) + random.uniform(-4, 4); g = math.radians(A); de = V((math.sin(g), -math.cos(g), 0)); ot = V((math.cos(g), math.sin(g), 0)); fase = random.uniform(0, 6.28); z0, z1 = ze(258), ze(mezcla(326, 338, abs(math.cos(g))) - 16 * capa_ + random.uniform(-6, 5)); l = []
        for k in range(11):
            t = k / 10; sale = .004 + .007 * capa_ + .016 * math.sin(math.pi * min(1, t * .8)) + .016 * paso(.7, 1, t) + .007 * math.sin(fase + 11 * t) * paso(.1, .4, t); l.append(fuera_de(V((de.x * (CX + sale), CR.y + de.y * (CY + sale), mezcla(z0, z1, t))) + ot * .014 * math.sin(fase + 10 * t) * paso(.05, .5, t), .008 + .004 * capa_))
        mechon('melena', l, r, cuello_, PELO, .5)

# --- capa: larga por la espalda y, encima, el embozo que sale del broche y rodea los hombros
capa([arbol, *CO], lambda a: talle(a, ZC) + .045, ZH - 1.53, *((1.60, .015, C_, 5) if REY else (1.36, .015, C_, 3)), .30)
if REY:
    CP = superficie('coraza', 'capa'); hx, hy = H['upperarm_l'].x, H['upperarm_l'].y; X = lambda x: (x - 512) * PE
    BR = ante(CO[0], X(414), ze(394), .020)
    FILAS = [  # canto del cuello y canto de fuera, del broche hacia su izquierda y de vuelta por la espalda
        ((X(424), BR.y, ze(380)), (X(420), BR.y, ze(410))), ((X(462), -.125, ze(378)), (X(480), -.16, ze(448))), ((X(520), -.125, ze(376)), (X(575), -.165, ze(500))), ((X(580), -.085, ze(352)), (hx + .030, -.13, ze(498))), ((.098, -.020, ZH + .040), (hx + .112, -.015, ze(498))),
        ((.080, .045, ZH + .045), (hx + .035, .13, ze(540))), ((0, .070, ZH + .050), (0, .175, ze(640))), ((-.080, .045, ZH + .045), (-hx - .035, .13, ze(520))), ((-.098, -.020, ZH + .040), (-hx - .095, -.010, ze(452))), ((X(425), -.060, ze(362)), (-hx - .020, -.105, ze(448))), ((X(408), BR.y, ze(384)), (X(398), BR.y, ze(408)))]
    NU, NV = 40, 120; CE = V((0, .010, ZH - .16))
    def curva(k, t): x = t * (len(FILAS) - 1); i = min(len(FILAS) - 2, int(x)); f = x - i; p = [V(FILAS[max(0, min(len(FILAS) - 1, i + j))][k]) for j in (-1, 0, 1, 2)]; return (p[1] * 2 + (p[2] - p[0]) * f + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * f * f + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * f ** 3) / 2
    DIR = [[curva(0, j / NV).lerp(curva(1, j / NV), i / NU) - CE for j in range(NV + 1)] for i in range(NU + 1)]
    def choca(d):  # lo que sobresale el cuerpo vestido en esa dirección, sin seguir el brazo más allá del hombro
        n = d.normalized(); L = min(d.length + .10, (hx + .105) / max(.01, abs(n.x))); return max([min(L, d.length) * .85, *[(k[0] - CE).length for t in (arbol, *CP) if (k := t.ray_cast(CE + n * L, -n, L * .5))[0]]]) + .010
    SU = [[choca(d) for d in f] for f in DIR]; blando = lambda R: [[sum(R[max(0, min(NU, i + a))][max(0, min(NV, j + b))] for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (0, 2), (0, -2))) / 7 for j in range(NV + 1)] for i in range(NU + 1)]; RR = SU
    for _ in range(14): RR = [[max(a, b) for a, b in zip(*f)] for f in zip(SU, blando(RR))]
    for _ in range(3): RR = blando(RR)
    S = lisa([[CE + DIR[i][j].normalized() * RR[i][j] for j in range(NV + 1)] for i in range(NU + 1)], lambda p: p - CE, False)
    def embozo(u, v):  # pliegues redondos de distinto grueso que corren de un hombro a otro y se juntan en el broche
        b = min(1, 8 * v, 8 * (1 - v)); x = 5.2 * u + .35 * math.sin(2 * math.pi * v + 1) + .12 * math.sin(9 * v); f = .5 + .5 * math.sin(2 * math.pi * x); g = .5 + .5 * math.sin(2 * math.pi * x * .37 + 5 * v); return S(u, v, .003 + b * (.014 * f ** 1.3 + .008 * g))
    def pw(p):  # la tela sigue al hombro solo a medias, para que no se estire al levantar el brazo
        w = {}
        for k, x in piel(p).items(): k = 'clavicle_' + k[-1] if k.startswith(('lowerarm', 'hand')) else k; w[k] = w.get(k, 0) + x
        r = {'spine_03': .30 + w.pop('neck_01', 0) * .7}
        for k, x in w.items(): r[k] = r.get(k, 0) + .7 * x * (.55 if k.startswith('upperarm') else 1); 
        for l in 'lr': r['clavicle_' + l] = r.get('clavicle_' + l, 0) + .7 * .45 * w.get('upperarm_' + l, 0)
        return r
    o = rejilla('embozo', embozo, 48, 120, C_); grosor(o, .004); pesar(o, pw)
    BR = max((ante(t, X(410), ze(390), .014) for t in superficie('embozo', 'coraza')), key=lambda p: -p.y); q = mira(BR + V((0, -.012, 0)), (-.20, -1, .22)); w = lambda p: {'spine_03': .7, 'clavicle_r': .3}
    pesar(torno('broche', [(0, .010), (.026, .010), (.029, .014), (.034, .016), (.0395, .012), (.041, .004), (.039, -.006), (0, -.006)], 32, O_, q), w)
    for s in (1, -1):  # corona de laurel
        for i in range(6): g = math.radians(-70 + 26 * i); c = V((s * .0185 * math.cos(g), .0185 * math.sin(g), .011)); d = V((-s * math.sin(g) + s * .5 * math.cos(g), math.cos(g) + .5 * math.sin(g), 0)).normalized(); lat = V((-d.y, d.x, 0)); pesar(rejilla('hoja', lambda u, v: q @ (c + d * .0125 * v + lat * (2 * u - 1) * .0032 * math.sin(math.pi * min(1, v * .9 + .08)) + V((0, 0, .0022 * (1 - abs(2 * u - 1))))), 2, 4, O_), w)

# --- lanza de asta de madera, punta facetada y contera
ARR, ABA = 1.02, .98; q = agarre('r'); mano = lambda p: {'hand_r': 1}; tallo(q, 'asta', [(0, -ABA + .02), (.0165, -ABA + .02), (.0165, ARR - .30), (0, ARR - .30)], 'asta_l', 'r', 14)
tallo(q, 'cubo', [(.0170, ARR - .335), (.0245, ARR - .332), (.0245, ARR - .318), (.0195, ARR - .314), (.0195, ARR - .286), (.0245, ARR - .282), (.0245, ARR - .268), (.0170, ARR - .262)], O_, 'r', 18)
tallo(q, 'contera', [(0, -ABA - .055), (.0170, -ABA + .012), (.0220, -ABA + .016), (.0220, -ABA + .030), (.0170, -ABA + .034)], O_, 'r', 16)
HO = [(-.270, .0165, .0165), (-.240, .0170, .0150), (-.205, .0260, .0150), (-.172, .0440, .0165), (-.085, .0230, .0110), (0, .0006, .0006)]
def punta(u, v): z, w_, e = HO[round(v * 5)]; k = round(u * 8) % 8; a = math.pi * k / 4; c_, s_ = (1, .13, 0, -.13, -1, -.13, 0, .13)[k], (0, .92, 1, .92, 0, -.92, -1, -.92)[k]; return q @ V((w_ * c_, e * s_, ARR + z))
o = rejilla('punta', punta, 8, 5, O_, True); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; pesar(o, mano)

# --- escudo de bronce con la lambda, remaches en el aro y tablas por dentro
E = eje_escudo(); R = .335; w = lambda p: {'lowerarm_l': 1}; PF = [(0, .072), (.25, .069), (.50, .058), (.72, .040), (.835, .024), (.85, .032), (.865, .034), (.955, .030), (.985, .024), (1, .014), (1, .002), (.98, -.004)]
o = torno('escudo', [(R * a, b) for a, b in PF], 64, 'bronce_e', E); inv = E.inverted(); teñir(o, B_, lambda p: (inv @ p).to_2d().length > R * .842); pesar(o, w)
pesar(torno('tablas', [(R * .98, -.004), (R * .90, -.002), (R * .86, .004), (0, .010)], 64, 'tabla', E), w)
for r, h in ((.858, .033), (.985, .022)) if REY else ((.985, .022),): pesar(tubo('escudo_r', [E @ V((R * r * math.cos(k), R * r * math.sin(k), h)) for k in [2 * math.pi * i / 72 for i in range(72)]], .0052, O_, True, 6), w)
for i in range(14 if REY else 0): k = 2 * math.pi * i / 14; esfera('clavo', E @ V((R * .915 * math.cos(k), R * .915 * math.sin(k), .031)), .0125, O_, w, (1, 1, 1))
if REY:
    fondo = lambda x, y: interpola([(a * R, b) for a, b in PF[:5]], math.hypot(x, y))[0]
    def pata(s, u, v, m=0):  # en píxeles de la vista equipada, con el centro del escudo en (700, 668): del vértice al pie, que acaba en serifa
        t = v; x0, x1 = mezcla(0, 137, t), mezcla(0, 80, max(0, (t - .27) / .73)); x1 = 0 if t < .27 else x1; x0 = max(x0, 9 * t); k = paso(.90, 1, t); x1 -= 13 * k ** 2 - 0; x0 += 2 * k; x = mezcla(x1, x0, u) * s; y = 180 - 268 * t; e = R / 212; return E @ V((y * e, -x * e, fondo(x * e, y * e) + m))
    for s in (1, -1):
        o = rejilla('lambda', lambda u, v: pata(s, u, v, .0085 * min(1, 6 * u, 6 * (1 - u), 14 * (1 - v)) + .001), 12, 26, O_); pesar(o, w)
else: pesar(torno('umbo', [(.112, .060), (.112, .074), (.094, .080), (.084, .076), (.076, .100), (.052, .120), (.026, .129), (0, .131)], 40, O_, E), w)
pesar(rejilla('abrazadera', lambda u, v: E @ V((-.062 * math.cos(math.pi * u), mezcla(-.055, .035, v), .004 - .125 * math.sin(math.pi * u) ** .7)), 16, 2, 'cuero_s'), w); grosor(piezas[-1], .004)
for s in (1, -1):
    bloque('placa', O_, E @ Matrix.Translation((s * .070, -.010, .002)), (.030, .105, .010), w, .003, 1)
    for y in (-.045, .025): esfera('remache', E @ V((s * .070, y, -.005)), .007, O_, w)
qa = agarre('l'); asa = [qa @ V((0, 0, z)) for z in (-.080, 0, .080)]; pesar(tubo('asa', asa, .0135, 'cuero_s', False, 10), lambda p: {'hand_l': 1})
for p in (asa[0], asa[2]): c = inv @ p; pesar(tubo('asa_s', [p, p.lerp(E @ V((c.x, c.y, .004)), .5), E @ V((c.x, c.y, .004))], .0095, O_, False, 8), w)

for o in piezas if REY else ():  # las hombreras quedan siempre bajo el embozo y asomarían al mover los brazos
    if o.name.startswith(('coraza', 'ribete')): quitar(o, lambda p: abs(p.x) > .13 and p.z > ZH - .01)
quitar(cuerpo, lambda p: zv(874) < p.z < zv(620) and abs(p.x) < .25 and p.y > -.2 and por_brazo(p) < .04 or zv(850) < p.z < zv(330) and por_brazo(p) < -.12 and abs(p.x) < .13 or p.z > ZO + .085)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
