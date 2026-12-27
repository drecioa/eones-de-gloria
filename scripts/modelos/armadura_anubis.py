# Viste a Anubis: dios de carne negra con cabeza de chacal, nemes, collar ancho, faldellín cruzado, manto y cetro de la luna. Todo es geometría propia.
from ropero import *
import numpy as np
O_ = 'oro_c'; material('oro_c', 'metal', (.55, .29, .07), (.86, .56, .18)); material('azul', 'laca', (.014, .012, .10), (.050, .042, .34)); material('gema', 'laca', (.010, .016, .22), (.040, .060, .62))
material('lino', 'tela', (.40, .34, .27), (.70, .62, .50)); material('pano', 'tela', (.022, .016, .13), (.065, .045, .34)); material('morado', 'tela', (.040, .008, .080), (.110, .024, .20)); material('nemes', 'tela', (.022, .018, .14), (.060, .050, .34), franjas=('z', 22, (.70, .44, .10)))
material('pelaje', 'pelo', (.018, .014, .017), (.056, .044, .050), rugosidad=.50); material('trufa', 'laca', (.004, .003, .004), (.012, .010, .011)); material('ojo', 'laca', (.9, .50, .04), (1, .72, .10)); material('kohl', 'laca', (.003, .003, .004), (.008, .007, .009))
ACABADO['piel'] = dict(valor=.22, sat=.25)

# --- cabeza de chacal: se esculpe sumando volúmenes blandos y se saca la malla de su superficie. Ejes: el origen a la altura de los ojos, y el hocico hacia -y
AY = H['neck_01'].y - .020  # la cabeza va sobre el cuello del cuerpo, no detrás
ES = 1.13; ZB = (ZN - ZO) / ES  # tamaño de la cabeza y altura de la base del cuello en sus ejes
OJO = np.array((.0425, -.0975, .0265))
def bola(P, c, r):
    r = np.array(r); q = P - np.array(c); k = np.linalg.norm(q / r, axis=-1); return k * (k - 1) / np.maximum(1e-6, np.linalg.norm(q / r ** 2, axis=-1))
def huso(P, a, b, ra, rb, sz=1.):
    """Tramo redondo de a a b con un radio en cada punta. sz lo aplana."""
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); q = P - a - t[..., None] * d; q = q * np.array((1, 1, 1 / sz)); return np.linalg.norm(q, axis=-1) - (ra + (rb - ra) * t)
def une(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def resta(a, b, k): return -une(-a, b, k)
def chacal(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; Q = np.stack((x, y, z), -1)  # simétrica
    d = une(bola(Q, (0, .000, .028), (.074, .096, .066)), bola(Q, (0, -.072, .018), (.052, .060, .040)), .030)
    d = une(d, bola(Q, (.047, -.040, -.010), (.027, .060, .034)), .026)  # pómulos
    d = une(d, huso(Q, (0, -.095, -.002), (0, -.236, -.018), .0405, .0200), .022)  # caña del hocico
    d = une(d, huso(Q, (.015, -.130, -.020), (.009, -.228, -.029), .0225, .0135), .012)  # belfos
    d = une(d, huso(Q, (0, -.030, -.054), (0, -.212, -.050), .040, .0135), .012)  # quijada
    d = une(d, bola(Q, (.034, -.020, -.052), (.022, .045, .026)), .020)  # maseteros
    d = une(d, huso(Q, (.013, -.122, .032), (.056, -.068, .046), .0095, .0085), .020)  # ceja, caída hacia el hocico
    d = resta(d, bola(Q, (.045, -.108, .024), (.017, .016, .011)), .012)  # cuenca del ojo
    r = Q - OJO; te = np.array((.70, .62, .36)); te = te / np.linalg.norm(te); fu = np.array((.62, -.78, .10)); fu = fu - te * (fu @ te); fu = fu / np.linalg.norm(fu); al = np.cross(te, fu)
    parpado = resta(np.linalg.norm(r, axis=-1) - .0162, bola(np.stack((r @ te, r @ fu, r @ al), -1), (0, .014, .0005), (.0165, .016, .0066)), .002)  # párpados con la rendija rasgada
    d = une(d, parpado, .005)
    d = une(d, bola(Q, (0, -.250, -.0085), (.0155, .0125, .0120)), .005)  # trufa
    d = resta(d, bola(Q, (.0078, -.262, -.0095), (.0036, .0060, .0034)), .003)  # ollares
    boca = -.036 - .010 * np.clip((y + .235) / .15, 0, 1) + .012 * np.exp(-((y + .070) / .020) ** 2)  # raya de la boca, que sube en la comisura
    d = d + .0050 * np.exp(-((z - boca) / .0026) ** 2) * np.clip((-.066 - y) / .012, 0, 1)
    d = d + .0024 * np.exp(-(x / .0030) ** 2) * np.clip((z + .012) / .010, 0, 1) * np.clip((.03 - y) / .05, 0, 1) * np.clip((y + .15) / .03, 0, 1)  # surco de la frente
    d = une(d, huso(Q, (0, .022, -.030), (0, .036, ZB - .10), .064, .072), .035)  # cuello
    d = une(d, huso(Q, (.038, -.012, -.070), (.020, -.022, ZB), .020, .014), .030)  # y sus tendones
    # orejas: hojas altas y en punta, ahuecadas por delante
    a, b = np.array((.040, .006, .050)), np.array((.078, .030, .335)); e = b - a; L = np.linalg.norm(e); e = e / L; t = np.clip(((Q - a) @ e) / L, 0, 1); f = Q - a - ((Q - a) @ e)[..., None] * e
    giro = .45; u, v = f[..., 0] * math.cos(giro) + f[..., 1] * math.sin(giro), -f[..., 0] * math.sin(giro) + f[..., 1] * math.cos(giro)
    w = .046 * np.clip(1 - t, 0, 1) ** .60 * (.60 + 1.7 * np.sqrt(t) * (1 - t)) + .0035; g = .50 * w
    tapa = np.abs(((Q - a) @ e) / L - .5) * L - L * .5; oreja = np.maximum((np.sqrt((u / w) ** 2 + (v / g) ** 2) - 1) * g, tapa)
    w2 = np.maximum(w - .0065, .003); hondo = np.clip((t - .10) / .22, 0, 1) * np.clip((.92 - t) / .12, 0, 1); hondo = hondo * hondo * (3 - 2 * hondo)
    oreja = resta(oreja, (np.sqrt((u / w2) ** 2 + ((v + g * (.55 + 1.5 * (1 - hondo))) / (g * 1.05)) ** 2) - 1) * g * .9, .004)
    return une(d, oreja, .014)
def esculpir(nombre, f, lo, hi, h, mat):
    """Malla de la superficie donde f vale 0: un vértice por celda que la cruza, y después se posa en ella."""
    lo = np.array(lo); n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * h + lo
    D = np.concatenate([f(g) for g in np.array_split(G, 12)]); S = D < 0
    esq = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; c = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i, j, k in esq); cel = (c > 0) & (c < 8)
    idx = -np.ones(cel.shape, int); idx[cel] = np.arange(cel.sum()); P = lo + (np.argwhere(cel) + .5) * h
    for _ in range(5):
        g = np.stack([(f(P + s) - f(P - s)) / 2e-3 for s in np.eye(3) * 1e-3], -1); P = P - np.clip(f(P)[:, None] * g / np.maximum(.2, (g * g).sum(-1, keepdims=True)), -h / 2, h / 2)
    caras = []
    for e in range(3):
        a, b = [k for k in range(3) if k != e]; s0 = [slice(1, -1)] * 3; s0[e] = slice(0, -1); s1 = list(s0); s1[e] = slice(1, None); A, B = S[tuple(s0)], S[tuple(s1)]
        q = np.argwhere(A != B); dentro = A[tuple(q.T)]; q = q + 1; q[:, e] -= 1; v = []
        for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)): r = q.copy(); r[:, a] -= da; r[:, b] -= db; v.append(idx[tuple(r.T)])
        v = np.stack(v, 1); alrev = dentro ^ (e == 1); v[~alrev] = v[~alrev][:, ::-1]; caras.append(v)
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in P.tolist()]
    for q in np.concatenate(caras).tolist():
        if min(q) >= 0 and len(set(q)) == 4: bm.faces.new([vs[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True); o = objeto(nombre, bm, mat)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .35; activar(o); bpy.ops.object.modifier_apply(modifier='d'); return o
en_cuello = lambda p: {'head': (k := paso(ZN + .01, ZO - .05, p.z)), 'neck_01': (1 - k) * (j := paso(ZH, ZN + .02, p.z)), 'spine_03': (1 - k) * (1 - j)}
cab = esculpir('chacal', chacal, (-.13, -.29, ZB - .06), (.13, .16, .36), .0024, 'pelaje'); cab.data.transform(Matrix.Translation((0, AY, ZO)) @ Matrix.Scale(ES, 4))
for v in cab.data.vertices:  # el cuello se funde con el del cuerpo
    k = 1 - paso(ZN - .05, ZN + .03, v.co.z)
    if k:
        c = V((0, H['neck_01'].y, v.co.z)); d = (v.co - c).normalized(); q = arbol.ray_cast(c, d)[0]
        if q: v.co = v.co.lerp(q + d * mezcla(.004, -.006, paso(.75, 1, k)), k)
pesar(cab, en_cuello)
cab.data.materials.append(sastre.MATS['trufa']); cab.data.materials.append(sastre.MATS['kohl'])
for p in cab.data.polygons:
    c = (p.center - V((0, AY, ZO))) / ES; r = (V((abs(c.x), c.y, c.z)) - V(OJO)).length
    p.material_index = 1 if (c - V((0, -.251, -.0085))).length < .0165 else 2 if r < .0185 else 0
for s in (1, -1): esfera('ojo', V((s * OJO[0] * ES, OJO[1] * ES + AY, OJO[2] * ES + ZO)), .0142 * ES, 'ojo', cabeza)

# --- nemes: ciñe la frente, deja salir las orejas y se abre hacia los hombros
ZF, ZP_ = ZO + .058 * ES, ZH + .040  # línea de la frente y bajo del paño
def nemes(u, v, mas=0):
    zt = ZO + .108 * ES; L = .45
    if v < L: t = v / L * math.pi / 2; z = mezcla(ZF, zt, math.cos(t)); k = math.sin(t); rx, ry = .094 * ES * k, .112 * ES * k; g0 = 0
    else: t = (v - L) / (1 - L); z = mezcla(ZF, ZP_, t); rx = mezcla(.094 * ES, .205, t ** 1.15); ry = mezcla(.112 * ES, .128, t); g0 = 64 * paso(0, .06, t) - 24 * paso(.25, 1, t)
    a = math.radians(mezcla(g0, 360 - g0, u)); pl = .0035 * math.sin(a * 26) * paso(L, .8, v); rx += pl + mas; ry += pl + mas
    return V((rx * math.sin(a), AY + .004 - ry * math.cos(a) + .022 * paso(L, 1, v), z))
cae = lambda p: {'head': (k := paso(ZH + .03, ZO - .04, p.z)), 'spine_03': 1 - k}
o = rejilla('nemes', nemes, 120, 44, 'nemes', False); grosor(o, .005); pesar(o, cae)
for u in (0, 1): pesar(tubo('nemes_b', [nemes(u, mezcla(.45, 1, i / 26), .004) for i in range(27)], .0075, O_, False), cae)
o = rejilla('nemes_bajo', lambda u, v: nemes(u, mezcla(.945, 1.0, v), .008), 100, 3, O_); grosor(o, .004); pesar(o, cae)
def frontal(u, v):  # diadema con pico entre los ojos
    a = math.radians((u - .5) * 360); z = ZF + .006 + (v - .5) * .034 - .030 * math.exp(-(a / .16) ** 2) * (1 - v); return V(((.094 * ES + .009) * math.sin(a), AY + .004 - (.112 * ES + .009) * math.cos(a), z))
o = rejilla('frontal', frontal, 90, 4, O_, True); grosor(o, .004); pesar(o, cabeza)
fr = frontal(.5, .5) + V((0, -.010, .030)); esfera('disco', fr, .036, O_, cabeza, (1, .30, 1)); esfera('disco_g', fr + V((0, -.007, -.006)), .021, 'gema', cabeza, (.85, .50, 1.1)); pesar(tubo('disco_r', [fr + V((.036 * math.sin(a), -.004, .036 * math.cos(a))) for a in [2 * math.pi * i / 24 for i in range(24)]], .0055, O_), cabeza)

# --- collar ancho, manto y cinturón con la gran hebilla
NA, FI = 72, (O_, 'azul', 'azul', O_, 'azul', 'azul', 'azul', O_, 'azul', O_); NF = len(FI); zd, zt_ = ZH - .125, ZH - .085; hombro = caer(.228, -.02, .024)
yd, yt = arbol.ray_cast(V((.05, -.8, zd)), V((0, 1, 0)))[0].y - .022, arbol.ray_cast(V((.05, .8, zt_)), V((0, -1, 0)))[0].y + .022
def rigido_(i, j):  # collar rígido: un cono del cuello a un borde ovalado que descansa en el pecho, los hombros y la espalda
    a, v = 2 * math.pi * i / NA, j / NF; c, n = math.cos(a), math.sin(a); dentro = V((.088 * n, H['neck_01'].y + .004 - .088 * c, ZN - .012 - .022 * max(0, c))); fuera = V((.232 * n, (yd if c > 0 else -yt) * abs(c), mezcla(hombro, zd if c > 0 else zt_, c * c))); return dentro.lerp(fuera, v)
P = [[rigido_(i, j) for j in range(NF + 1)] for i in range(NA)]
def sale(p): q, n = arbol.find_nearest(p)[:2]; return p + n * max(0, .013 - (p - q).dot(n))
for _ in range(14): P = [[(P[i - 1][j] + P[(i + 1) % NA][j] + P[i][j - 1] + P[i][j + 1]) / 4 if 0 < j < NF else (P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % NA][j]) / 4 for j in range(NF + 1)] for i in range(NA)]; P = [[sale(p) for p in f_] for f_ in P]
for _ in range(5): P = [[(P[i - 1][j] + P[(i + 1) % NA][j] + P[i][j - 1] + P[i][j + 1]) / 4 if 0 < j < NF else P[i][j] for j in range(NF + 1)] for i in range(NA)]  # sin la arruga que deja la clavícula
hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
o = rejilla('usej', lambda u, v: P[round(u * NA) % NA][round(v * NF)], NA, NF, O_, True); o.data.materials.append(sastre.MATS['azul']); kf = KDTree(NA * NF)
for i in range(NA):
    for j in range(NF): kf.insert((P[i][j] + P[(i + 1) % NA][j] + P[i][j + 1] + P[(i + 1) % NA][j + 1]) / 4, i * NF + j)
kf.balance()
for c in o.data.polygons: k = kf.find(c.center)[1]; c.material_index = int(FI[k % NF] != O_ and (k // NF) % 3 > 0)  # los esmaltes van en placas separadas por oro
grosor(o, .005); pesar(o, hombros)
for j, r in ((0, .007), (NF, .0095)): pesar(tubo('usej_r', [P[i][j] for i in range(NA)], r, O_), hombros)
col = superficie('usej')[0]; zc = min(z for z in [ZH - .22 + .004 * i for i in range(70)] if col.ray_cast(V((0, -.7, z)), V((0, 1, 0)))[0]) + .062; br = ante(col, 0, zc, .008); esfera('broche', br, .044, O_, rigido, (.86, .36, 1.1)); esfera('broche_g', br + V((0, -.008, 0)), .031, 'gema', rigido, (.84, .48, 1.12))
falda = faldon('faldellin', 'lino', ZT + .005, ZR - .02, .105, 24, .012, .014, paño=('pano', 27)); pesar(tubo('bajo', [falda(i / 150, 1) for i in range(150)], .007, O_), tronco)
colgante('panel', 'pano', 0, 13, ZT - .03, ZR - .03, 1, .036, O_, .105)
banda('cinto', 'azul', ZT + .050, ZT - .042, .024, .006, ribete=O_)
for g in range(-156, 180, 24):
    if abs(g) > 14: a = math.radians(g); pesar(tubo('tramo', [cen(a, talle(a, z) + .034, z) for z in (ZT + .048, ZT + .004, ZT - .040)], .0055, O_, False), tronco)
hz = ante(superficie('cinto')[0], 0, ZT + .004, .012); gota = lambda a, k: V((.074 * k * math.sin(a) * (1 - .30 * max(0, -math.cos(a))), 0, .078 * k * math.cos(a) * (1 if math.cos(a) > 0 else 1.75)))
for n, k, dy, m in (('hebilla', 1, .0, O_), ('hebilla_a', .74, -.007, 'azul')):
    o = rejilla(n, lambda u, v, k=k, dy=dy: hz + gota(2 * math.pi * u, k * v) + V((0, dy - .020 * (1 - v ** 3), 0)), 40, 6, m, True); pesar(o, tronco)
pesar(tubo('hebilla_r', [hz + gota(2 * math.pi * i / 40, 1) for i in range(40)], .008, O_), tronco)
pesar(tubo('hebilla_t', [hz + V((0, -.026, z)) for z in (.022, -.04, -.088)], .0075, O_, False, 8), tronco); pesar(tubo('hebilla_t', [hz + V((x, -.026 + .1 * abs(x), .024)) for x in (-.036, 0, .036)], .0070, O_, False, 8), tronco)
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .48, .74, .008, 'azul', O_); aro('brazalete_a', l, 'upperarm', 'lowerarm', .47, .53, .012, O_); aro('brazalete_b', l, 'upperarm', 'lowerarm', .69, .75, .012, O_)
    aro('muneca', l, 'lowerarm', 'hand', .30, .92, .009, 'azul', O_); aro('muneca_a', l, 'lowerarm', 'hand', .28, .42, .014, O_); aro('muneca_b', l, 'lowerarm', 'hand', .80, .93, .014, O_)
    aro('tobillera', l, 'calf', 'foot', .66, .92, .009, 'azul', O_); aro('tobillera_a', l, 'calf', 'foot', .64, .72, .014, O_); sandalia(l, O_)
capa([arbol, *superficie('usej')], lambda a: talle(a, ZC) + .02, ZH - 1.53, 1.18, .015, 'morado')
for s in (1, -1): p = ante(col, s * .135, ZH - .030, .006); esfera('prendedor', p, .028, O_, rigido, (1, .45, 1)); esfera('prendedor_g', p + V((0, -.007, 0)), .017, 'gema', rigido, (1, .5, 1))

# --- cetro: vara esmaltada con anillas y una media luna que acuna el sol
q = agarre('r'); mano = lambda p: {'hand_r': 1}; AB, AR = 1.30, .62
tallo(q, 'vara', [(0, -AB - .03), (.017, -AB), (.017, AR), (0, AR)], 'azul', 'r', 14)
for z, h in ((-AB + .02, .030), (-.62, .030), (-.16, .022), (.16, .022), (AR - .16, .030), (AR - .02, .040)): tallo(q, 'anilla', [(.016, z - h), (.024, z - h), (.027, z - h * .6), (.024, z), (.027, z + h * .6), (.024, z + h), (.016, z + h)], O_, 'r', 14)
CL, RL, GI = V((0, 0, AR + .165)), .150, math.radians(-28)  # centro, radio y giro de la luna, que mira hacia delante y arriba
def luna(u, v, k=1., gr=.013):
    a = mezcla(-2.45, 2.45, u); an = .070 * k * max(.02, math.cos(a / 2.45 * math.pi / 2)) ** .75; b = 2 * math.pi * v; r = RL - .035 + an * .5 * math.cos(b); y = gr * math.sin(b) * min(1, an / .03)
    return q @ (CL + V((-r * math.sin(a + GI), y, -r * math.cos(a + GI))))
pesar(rejilla('luna', luna, 56, 14, O_), mano)
o = rejilla('luna_a', lambda u, v: luna(mezcla(.22, .78, u), v, .52, .0165), 36, 12, 'azul'); pesar(o, mano)
pesar(torno('sol', [(.056 * math.sin(math.pi * i / 12), -.056 * math.cos(math.pi * i / 12)) for i in range(13)], 20, 'ojo', q @ Matrix.Translation(CL + V((-.022 * math.sin(GI) * -1, 0, .004)))), mano)

quitar(cuerpo, lambda p: p.z > (ZN - .035 if p.y < H['neck_01'].y and abs(p.x) < .10 else ZN + .005) or ZR + .10 < p.z < ZC - .03 and abs(p.x) < .3)
terminar(()); ver_prueba()
