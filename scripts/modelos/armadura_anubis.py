# Viste a Anubis: dios de carne negra con cabeza de chacal, nemes, collar ancho, faldellín cruzado, manto y cetro de la luna. Todo es geometría propia.
from ropero import *
import numpy as np
O_ = 'oro_c'; material('oro_c', 'metal', (.55, .25, .045), (.90, .54, .14)); material('esmalte', 'laca', (.028, .010, .115), (.080, .030, .28)); material('gema', 'laca', (.030, .012, .20), (.090, .040, .50)); material('vara', 'laca', (.020, .011, .13), (.050, .028, .32))
material('lino', 'tela', (.40, .30, .22), (.66, .51, .40)); material('pano', 'tela', (.026, .007, .090), (.072, .019, .21)); material('morado', 'tela', (.042, .006, .078), (.105, .016, .185)); material('galon', 'tela', (.46, .22, .045), (.80, .47, .13))
material('pelaje', 'pelo', (.034, .021, .020), (.105, .070, .066), rugosidad=.62); material('trufa', 'laca', (.004, .003, .004), (.012, .010, .011)); material('ojo', 'laca', (.9, .50, .04), (1, .72, .10)); material('kohl', 'laca', (.003, .003, .004), (.008, .007, .009))
ACABADO['piel'] = dict(valor=.29, sat=.62, tinte=(1.28, .86, .80), rug=(.58, .74), surcos=.6)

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
OA, OB = np.array((.070, .012, .046)), np.array((.071, .018, .305)); GIRO = .65; CAE = .015  # base y punta de la oreja, cuánto mira hacia fuera y cuánto cae el hocico
ancho_oreja = lambda t: .050 * np.sin(math.pi * (.16 + .84 * t ** .8)) ** .9 + .003
def chacal(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; z = z + CAE * np.clip((-.09 - y) / .14, 0, 1.2); Q = np.stack((x, y, z), -1)  # simétrica
    d = une(bola(Q, (0, .000, .028), (.070, .096, .066)), bola(Q, (0, -.072, .018), (.052, .060, .040)), .030)
    d = une(d, bola(Q, (.050, -.036, -.002), (.031, .058, .042)), .028)  # pómulos
    d = une(d, huso(Q, (0, -.095, -.004), (0, -.220, -.022), .0405, .0200), .022)  # caña del hocico
    d = une(d, huso(Q, (.015, -.130, -.022), (.009, -.212, -.033), .0225, .0135), .012)  # belfos
    d = une(d, huso(Q, (0, -.030, -.054), (0, -.196, -.053), .035, .0125), .012)  # quijada
    d = une(d, bola(Q, (.028, -.020, -.052), (.020, .045, .026)), .020)  # maseteros
    d = une(d, huso(Q, (.012, -.122, .034), (.058, -.072, .055), .0120, .0095), .012)  # ceja, caída hacia el hocico
    d = resta(d, bola(Q, (.045, -.108, .024), (.017, .016, .011)), .012)  # cuenca del ojo
    r = Q - OJO; te = np.array((.70, .62, .50)); te = te / np.linalg.norm(te); fu = np.array((.62, -.78, .10)); fu = fu - te * (fu @ te); fu = fu / np.linalg.norm(fu); al = np.cross(te, fu)
    parpado = resta(np.linalg.norm(r, axis=-1) - .0162, bola(np.stack((r @ te, r @ fu, r @ al), -1), (0, .014, -.0010), (.0165, .016, .0050)), .002)  # párpados con la rendija rasgada
    d = une(d, parpado, .005)
    d = une(d, bola(Q, (0, -.234, -.0135), (.0155, .0125, .0120)), .005)  # trufa
    d = resta(d, bola(Q, (.0078, -.246, -.0145), (.0036, .0060, .0034)), .003)  # ollares
    boca = -.040 - .008 * np.clip((y + .219) / .135, 0, 1) + .003 * np.exp(-((y + .070) / .020) ** 2)  # raya de la boca, que sube en la comisura
    d = d + .0050 * np.exp(-((z - boca) / .0026) ** 2) * np.clip((-.066 - y) / .012, 0, 1)
    d = d + .0024 * np.exp(-(x / .0030) ** 2) * np.clip((z + .012) / .010, 0, 1) * np.clip((.03 - y) / .05, 0, 1) * np.clip((y + .15) / .03, 0, 1)  # surco de la frente
    d = une(d, huso(Q, (0, .022, -.030), (0, .030, ZB - .10), .076, .094), .035)  # cuello
    d = une(d, huso(Q, (.050, -.022, -.070), (.022, -.052, ZB), .020, .014), .026)  # y sus tendones
    # orejas: hojas altas y en punta, ahuecadas por delante
    a, b = OA, OB; e = b - a; L = np.linalg.norm(e); e = e / L; t = np.clip(((Q - a) @ e) / L, 0, 1); f = Q - a - ((Q - a) @ e)[..., None] * e
    giro = GIRO; u, v = f[..., 0] * math.cos(giro) + f[..., 1] * math.sin(giro), -f[..., 0] * math.sin(giro) + f[..., 1] * math.cos(giro)
    w = ancho_oreja(t) * (.35 + .65 * np.clip(t / .15, 0, 1)); g = .50 * w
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
bm = bmesh.new(); bm.from_mesh(cab.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ZN + .02 and (abs(v.co.x) > .125 or v.co.z < ZN - .06)], context='VERTS'); bm.to_mesh(cab.data); bm.free()  # lo que asomaría bajo el collar
pesar(cab, en_cuello)
cab.data.materials.append(sastre.MATS['trufa']); cab.data.materials.append(sastre.MATS['kohl'])
for p in cab.data.polygons:
    c = (p.center - V((0, AY, ZO))) / ES; r = (V((abs(c.x), c.y, c.z)) - V(OJO)).length
    p.material_index = 1 if (c - V((0, -.235, -.0135 - CAE))).length < .0165 else 2 if r < .0185 else 0
for s in (1, -1): esfera('ojo', V((s * OJO[0] * ES, OJO[1] * ES + AY, OJO[2] * ES + ZO)), .0142 * ES, 'ojo', cabeza)

# --- superficies: S(u, v, mas) da el punto de una pieza levantado mas metros, para poner encima chapas y cantos de oro con relieve
def lisa(P, fuera, cierra=True):
    """Superficie que pasa por una malla de puntos P[u][v]. fuera(p) dice hacia dónde mira."""
    nu, nv = len(P), len(P[0]) - 1; pu = (lambda i: i % nu) if cierra else (lambda i: max(0, min(nu - 1, i))); N = []
    for i in range(nu):
        N.append([])
        for j in range(nv + 1): n = (P[pu(i + 1)][j] - P[pu(i - 1)][j]).cross(P[i][min(nv, j + 1)] - P[i][max(0, j - 1)]).normalized(); N[-1].append(n if n.dot(fuera(P[i][j])) > 0 else -n)
    def S(u, v, mas=0):
        x, y = u * (nu if cierra else nu - 1), max(0, min(.99999, v)) * nv; i, j = math.floor(x), int(y); a, b = x - i, y - j; q = lambda M: M[pu(i)][j].lerp(M[pu(i + 1)][j], a).lerp(M[pu(i)][j + 1].lerp(M[pu(i + 1)][j + 1], a), b); return q(P) + q(N).normalized() * mas
    return S
def chapa(nombre, S, mat, peso, nu, nv, mas=0, v0=0, v1=1, cierra=True, g=.004):
    o = rejilla(nombre, lambda u, v: S(u, mezcla(v0, v1, v), mas - g), nu, nv, mat, cierra); grosor(o, g); return pesar(o, peso)
def relieve(nombre, S, camino, ancho, mat, peso, alto=.005, cierra=False):
    """Listón biselado que recorre la superficie por los puntos (u, v) del camino. ancho puede ser función del recorrido, de 0 a 1."""
    n = len(camino); C = [S(*c) for c in camino]; an = ancho if callable(ancho) else lambda t: ancho; F = ((-.5, -.003), (-.5, alto * .55), (-.34, alto), (.34, alto), (.5, alto * .55), (.5, -.003), (-.5, -.003))
    def f(u, v):
        i = round(u * (n if cierra else n - 1)) % n; t = (C[(i + 1) % n] - C[i - 1]) if cierra else C[min(n - 1, i + 1)] - C[max(0, i - 1)]; m = (S(*camino[i], .01) - C[i]).normalized(); l = t.cross(m).normalized(); w, h = F[round(v * 6)]; return C[i] + l * w * an(i / max(1, n - 1)) + m * h
    return pesar(rejilla(nombre, f, n if cierra else n - 1, 6, mat, cierra), peso)
vuelta = lambda v, n=64: [(i / n, v) for i in range(n)]
def recta(a, b, n=8): return [(mezcla(a[0], b[0], i / n), mezcla(a[1], b[1], i / n)) for i in range(n + 1)]

# --- nemes: casco rígido de franjas que deja salir las orejas, con el canto de oro alrededor de la cara
ZF, ZP_ = ZO + .054 * ES, ZH + .082  # línea de la frente y bajo del tocado
def nemes(u, v, mas=0):
    L = .40; zt = ZO + .118 * ES
    if v < L: t = v / L * math.pi / 2; z = mezcla(ZF, zt, math.cos(t)); k = math.sin(t); rx, ry, g0 = .100 * ES * k, .116 * ES * k, 0
    else: t = (v - L) / (1 - L); z = mezcla(ZF, ZP_, t); rx = mezcla(.100 * ES, .218, t ** 1.1); ry = mezcla(.116 * ES, .138, t); g0 = math.degrees(math.asin(mezcla(.099, .114, t) / rx)) * paso(0, .05, t)
    a = math.radians(mezcla(g0, 360 - g0, u)); m = mas * (math.sin(t) if v < L else 1); return V(((rx + m) * math.sin(a), AY + .004 - (ry + m) * math.cos(a) + .020 * paso(L, 1, v), z + (mas * math.cos(t) if v < L else 0)))
cae = lambda p: {'head': (k := paso(ZH + .06, ZO - .04, p.z)), 'spine_03': 1 - k}
chapa('nemes', nemes, 'esmalte', cae, 96, 40, 0, 0, .985, False, .005)
FR = [(.415, .485), (.565, .645), (.725, .805), (.895, .998)]  # franjas de oro, de la frente a los hombros
for a, b in FR: relieve('franja', nemes, [(mezcla(.01, .99, i / 72), (a + b) / 2) for i in range(73)], (nemes(.5, a) - nemes(.5, b)).length, O_, cae, .0045)
for u in (.012, .988): relieve('nemes_b', nemes, [(u, mezcla(.415, .995, i / 24)) for i in range(25)], .021, O_, cae, .010)
def frontal(u, v, mas=0):  # diadema con pico entre los ojos
    a = (u - .5) * math.radians(116); z = ZF + .002 + (v - .5) * .034 - .036 * math.exp(-(a / .20) ** 2) * (1 - v) + .008 * math.cos(a * 2); return V(((.100 * ES + .007 + mas) * math.sin(a), AY + .004 - (.116 * ES + .007 + mas + .010 * math.exp(-(a / .20) ** 2)) * math.cos(a), z))
chapa('frontal', frontal, O_, cabeza, 60, 4, 0, 0, 1, False, .005)
for v in (0, 1): relieve('frontal_c', frontal, [(i / 60, v) for i in range(61)], .008, O_, cabeza, .007)
fr = frontal(.5, .5) + V((0, -.012, .012)); inc = Matrix.Rotation(-.35, 4, 'X'); disco = Matrix.Translation(fr + V((0, .010, .052))) @ inc @ Matrix.Rotation(math.pi / 2, 4, 'X')
pesar(torno('disco', [(0, .004), (.022, .004), (.031, .0045), (.033, .006), (.036, .014), (.044, .015), (.048, .006), (.046, -.012), (0, -.012)], 28, O_, disco), cabeza)
esfera('disco_g', fr + V((0, -.004, 0)), .021, 'gema', cabeza, (.86, .60, 1.12)); pesar(tubo('disco_r', [fr + V((.021 * math.sin(a), -.001, .026 * math.cos(a))) for a in [2 * math.pi * i / 20 for i in range(20)]], .0055, O_), cabeza)
eo = V(OB - OA).normalized()
for s in (1, -1):  # aro por donde sale cada oreja y filo de oro de su borde
    lado = lambda p, s=s: V((s * p[0] * ES, p[1] * ES + AY, p[2] * ES + ZO)); pesar(tubo('aro_oreja', [lado(V(OA) + eo * .046 + V((math.cos(GIRO), math.sin(GIRO), 0)) * (ancho_oreja(.17) + .003) * math.cos(a) + V((-math.sin(GIRO), math.cos(GIRO), 0)) * .032 * math.sin(a)) for a in [2 * math.pi * i / 28 for i in range(28)]], .0075, O_), cabeza)
    borde = []
    for k in range(-20, 21):
        t = 1 - abs(k) / 20 * .84; w = ancho_oreja(min(t, .999)); borde.append(lado(V(OA) + V(OB - OA) * t + V((math.cos(GIRO), math.sin(GIRO), 0)) * w * (1 if k > 0 else -1 if k < 0 else 0)))
    pesar(tubo('filo_oreja', borde, .0038, O_, False, 6), cabeza)

# --- collar ancho: dos filas de esmaltes entre tres cercos de oro
NA, NF = 72, 10; zd, zt_ = ZH - .062, ZH - .052; hombro = caer(.235, -.02, .022)
yd, yt = arbol.ray_cast(V((.05, -.8, zd)), V((0, 1, 0)))[0].y - .020, arbol.ray_cast(V((.05, .8, zt_)), V((0, -1, 0)))[0].y + .056
def rigido_(i, j):  # un cono del cuello a un borde ovalado que descansa en el pecho, los hombros y la espalda
    a, v = 2 * math.pi * i / NA, j / NF; c, n = math.cos(a), math.sin(a); dentro = V((.116 * n, H['neck_01'].y + .006 - .112 * c, ZN + .004 - .020 * max(0, c))); fuera = V((.262 * n, (yd if c > 0 else yt) * abs(c), mezcla(hombro, zd if c > 0 else zt_, c * c))); return dentro.lerp(fuera, v)
P = [[rigido_(i, j) for j in range(NF + 1)] for i in range(NA)]
def fuera_piel(p, sep): q, n = arbol.find_nearest(p)[:2]; return p + n * max(0, sep - (p - q).dot(n))
suaviza = lambda P: [[(P[i - 1][j] + P[(i + 1) % NA][j] + P[i][j - 1] + P[i][j + 1]) / 4 if 0 < j < NF else (P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % NA][j]) / 4 for j in range(NF + 1)] for i in range(NA)]
for _ in range(14): P = [[fuera_piel(p, .013) for p in f_] for f_ in suaviza(P)]
for _ in range(5): P = suaviza(P)  # sin la arruga que deja la clavícula
usej_ = lisa(P, lambda p: V((p.x, p.y, .25))); hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
chapa('usej', usej_, 'esmalte', hombros, NA, NF)
for v, an in ((.045, .020), (.42, .013), (.93, .032)): relieve('usej_r', usej_, vuelta(v, 72), an, O_, hombros, .0085, True)
for i in range(44):
    if min(i, 44 - i) > 1: relieve('usej_t', usej_, recta((i / 44, .08), (i / 44, .40), 2), .0048, O_, hombros, .0062)
    if min(i, 44 - i) > 1: relieve('usej_t', usej_, recta(((i + .5) / 44, .44), ((i + .5) / 44, .88), 3), .0055, O_, hombros, .0062)
br = usej_(0, .54, .014); dn = ((usej_(0, .54, .02) - usej_(0, .54)).normalized() + V((0, -.7, 0))).normalized(); eje = Matrix.Translation(br) @ dn.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((.82, 1, 1, 1))
pesar(torno('broche', [(0, -.004), (.046, -.004), (.047, .006), (.042, .013), (.034, .012), (.031, .004), (0, .004)], 30, O_, eje), rigido); esfera('broche_g', br + dn * .006, .030, 'gema', rigido, (.84, .62, 1.0))

# --- cinturón de placas con la gran hebilla en gota
cinto = lambda u, v, mas=0: cen(2 * math.pi * u, talle(2 * math.pi * u, mezcla(ZT + .046, ZT - .046, v)) + .020 + mas, mezcla(ZT + .046, ZT - .046, v)); chapa('cinto', cinto, 'esmalte', tronco, 72, 5)
for v in (.09, .91): relieve('cinto_r', cinto, vuelta(v), .021, O_, tronco, .0085, True)
for i in range(2, 21): relieve('cinto_t', cinto, recta((i / 22, .1), (i / 22, .9), 4), .015, O_, tronco, .0065)
hz = ante(superficie('cinto')[0], 0, ZT + .010, .016); gota = lambda a, k, y=0: hz + V((.074 * k * math.sin(a) * (1 - .34 * max(0, -math.cos(a))), y, .066 * k * math.cos(a) * (1 if math.cos(a) > 0 else 2.1)))
o = rejilla('hebilla', lambda u, v: gota(2 * math.pi * u, *((1.02, .010), (1.03, -.008), (.96, -.016), (.80, -.016), (.75, -.006), (.02, -.006))[round(v * 5)]), 44, 5, O_, True); teñir(o, 'esmalte', lambda p: abs(p.x - hz.x) < .049 and p.y > hz.y - .0075 and (p - hz).length < .10 and abs(p.y - hz.y + .006) < .001); pesar(o, tronco)
for a, b in (((0, .020), (0, -.095)), ((-.040, .024), (.040, .024))): pesar(tubo('hebilla_t', [hz + V((mezcla(a[0], b[0], t), -.014, mezcla(a[1], b[1], t))) for t in (0, .5, 1)], .0115, O_, False, 8), tronco)

# --- faldellín plisado con cenefa y, encima, el lienzo claro cruzado que se recoge en la hebilla
ZB_ = ZR + .115; F_ = faldon('faldellin', 'pano', ZT - .02, ZB_, .072, 34, .010, .012); radial = lambda u: V((math.sin(2 * math.pi * u), -math.cos(2 * math.pi * u), 0)); falda = lambda u, v, mas=0: F_(u, v) + radial(u) * mas
relieve('bajo', falda, vuelta(.965, 170), .030, O_, tronco, .005, True)
def corte(a): g = abs(math.degrees(math.atan2(math.sin(a), math.cos(a)))); return .10 + .70 * paso(4, 112, g) ** .8 - .42 * paso(118, 180, g)  # hasta dónde baja el lienzo en cada dirección
def lienzo(u, v, mas=0):
    a = 2 * math.pi * u; t = corte(a) * v; z = mezcla(ZT - .015, ZB_, t); f = v * 8.5 + .12 * math.sin(5 * a); return cen(a, max(talle(a, max(z, ZC)), talle(a, ZC) * paso(ZT + .001, ZC, z)) + .026 + .072 * t + .012 * math.sin(math.pi * min(1, t * 2.2)) + .008 * abs(math.sin(math.pi * f)) * paso(0, .12, v) + mas, z)
chapa('lienzo', lienzo, 'lino', tronco, 120, 52, g=.005)
relieve('solapa', lienzo, [(mezcla(.545, .43, i / 20), mezcla(.98, .04, (i / 20) ** .8)) for i in range(21)], .020, 'lino', tronco, .010)

# --- brazos y piernas: chapas esmaltadas con nervios de oro
def cana(l, hueso, sig, t0, t1, sep, abre=lambda t: 0, nu=40, nv=14):
    """Superficie que ciñe un miembro. u=0 mira hacia delante."""
    h, c = H[f'{hueso}_{l}'], H[f'{sig}_{l}']; d = (c - h).normalized(); x = V((0, -1, 0)); x = (x - d * x.dot(d)).normalized(); y = d.cross(x); L = (c - h).length; R = []
    for i in range(nu):
        r = x * math.cos(2 * math.pi * i / nu) + y * math.sin(2 * math.pi * i / nu); R.append([(k[3] if (k := arbol.ray_cast(h + d * L * mezcla(t0, t1, j / nv), r))[0] else .05) for j in range(nv + 1)])
    for _ in range(3): R = [[max(R[i][j], (R[i - 1][j] + R[(i + 1) % nu][j] + R[i][max(0, j - 1)] + R[i][min(nv, j + 1)]) / 4) for j in range(nv + 1)] for i in range(nu)]
    eje = lambda p: h + d * (p - h).dot(d)
    return lisa([[h + d * L * mezcla(t0, t1, j / nv) + (x * math.cos(2 * math.pi * i / nu) + y * math.sin(2 * math.pi * i / nu)) * (min(.12, R[i][j]) + sep + abre(j / nv)) for j in range(nv + 1)] for i in range(nu)], lambda p: p - eje(p))
for l in 'lr':
    w = lambda p, l=l: {'upperarm_' + l: 1}; S = cana(l, 'upperarm', 'lowerarm', .44, .74, .006); chapa('brazalete', S, 'esmalte', w, 40, 6)
    for v in (.12, .88): relieve('brazalete_r', S, vuelta(v, 40), .021, O_, w, .008, True)
    for i in range(12): relieve('brazalete_t', S, recta((i / 12, .15), (i / 12, .85), 3), .011, O_, w, .006)
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .24, .93, .007, lambda t: .012 * (1 - t) ** 2); chapa('muneca', S, 'esmalte', w, 40, 10)
    for v, an in ((.07, .034), (.93, .030)): relieve('muneca_r', S, vuelta(v, 40), an, O_, w, .009, True)
    for i in range(8): relieve('muneca_t', S, recta((i / 8, .1), (i / 8, .9), 8), lambda t: .016 - .006 * t, O_, w, .006)
    w = lambda p, l=l: {'calf_' + l: 1}; S = cana(l, 'calf', 'foot', .10, .82, .008, lambda t: .008 * (1 - t) ** 3, 48, 24); pico = lambda u: .095 - .080 * (math.exp(-(min(u, 1 - u) / .055) ** 2) + math.exp(-((u - .5) / .055) ** 2)); G = lambda u, v, mas=0: S(u, mezcla(pico(u % 1), 1, v), mas)
    chapa('greba', G, 'esmalte', w, 48, 18); relieve('greba_r', G, vuelta(.03, 72), .034, O_, w, .009, True)
    for v in (.92, .985): relieve('greba_p', S, vuelta(v, 40), .030, O_, w, .011, True)
    for c in (0, .5):  # por delante y por detrás: un nervio central y dos curvas que bajan de los lados
        relieve('greba_n', S, recta((c, .12), (c, .92), 14), .013, O_, w, .006)
        for s in (1, -1): relieve('greba_c', S, [(c + s * (.055 + .175 * (1 - paso(0, .55, t))), mezcla(.10, .92, t)) for t in [i / 22 for i in range(23)]], lambda t: .036 - .019 * t, O_, w, .0075)
    sandalia(l, O_, False); w = lambda p, l=l: {'foot_' + l: 1}
    pl = [v.co for v in base.vertices if v.co.x * (1 if l == 'l' else -1) > 0 and v.co.z < .10]; y0, y1 = min(p.y for p in pl), H['foot_' + l].y - .028; PI = []
    for i in range(25):  # empeine: una malla de lado a lado del pie y de los dedos al tobillo, para tender las tiras
        PI.append([])
        for j in range(17):
            y = mezcla(y0 + .035, y1, j / 16); xs = [p.x for p in pl if abs(p.y - y) < .012 and p.z < .05]; c = V(((min(xs) + max(xs)) / 2, y, .012)); r = V((math.cos(math.pi * i / 24), 0, math.sin(math.pi * i / 24))); k = arbol.ray_cast(c + r * .16, -r); PI[-1].append((k[0] if k[0] and (k[0] - c).dot(r) > 0 else c + r * .04) + r * .004)
    for _ in range(4): PI = [[(PI[max(0, i - 1)][j] + PI[min(24, i + 1)][j] + PI[i][max(0, j - 1)] + PI[i][min(16, j + 1)]) / 4 if 0 < i < 24 else PI[i][j] for j in range(17)] for i in range(25)]; PI = [[(q_ := arbol.find_nearest(p))[0] + q_[1] * max(.004, (p - q_[0]).dot(q_[1])) for p in f_] for f_ in PI]
    pie = lisa(PI, lambda p: V((0, 0, 1)) + V((p.x - H['foot_' + l].x, 0, 0)) * 8, False); wp = lambda p: pesos_cuerpo(p)
    for a, b, c in ((.02, .24, .02), (.42, .56, .42), (.70, .98, .70)): relieve('correa', pie, [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)], .021, O_, wp, .007)
    relieve('correa', pie, recta((.5, .22), (.5, 1), 14), .017, O_, wp, .008)

# --- manto hasta los tobillos, con orla de oro en los lados y en el bajo
superficie_usej = superficie('usej')[0]; capa([arbol], lambda a: talle(a, ZC) + .03, ZH - 1.53, 1.32, .015, 'morado', 3, .06)
man = bpy.data.objects['capa']; man.data.materials.append(sastre.MATS['galon'])
for i, p in enumerate(man.data.polygons): p.material_index = int(min(i // 34, 89 - i // 34) < 3 or i % 34 == 33)
bm = bmesh.new(); bm.from_mesh(man.data); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f.material_index for f in e.link_faces}) > 1]); bm.to_mesh(man.data); bm.free()  # la orla, isla aparte: así no se emborrona al hornear
for v in man.data.vertices:  # sale de debajo del collar, y arriba se mueve con los hombros
    k = paso(ZH - .12, ZH - .01, v.co.z); v.co.z += .05 * k; v.co.x *= 1 + .06 * k
    h = [(c[0].y, dz) for dz in (0, .02, .04, .06, .08) if (c := superficie_usej.ray_cast(V((v.co.x, .7, v.co.z + dz)), V((0, -1, 0))))[0] and c[0].y > 0]
    if h: v.co.y = min(v.co.y, *[y - .016 + dz * .35 for y, dz in h])
    if v.co.z > ZH - .25: v.co = fuera_piel(v.co, .015)
    if k:
        for b, w in {**{'spine_03': 0}, **pesos_cuerpo(v.co)}.items(): (man.vertex_groups.get(b) or man.vertex_groups.new(name=b)).add([v.index], w * k + (1 - k) * (b == 'spine_03'), 'REPLACE')

# --- cetro: vara esmaltada con anillas y una luna en forma de hacha que acuna el sol
q = agarre('r'); mano = lambda p: {'hand_r': 1}; AB, AR = 1.30, .62
tallo(q, 'vara', [(0, -AB - .03), (.016, -AB), (.016, AR), (0, AR)], 'vara', 'r', 14)
for z, h in ((-AB + .02, .045), (-.93, .026), (-.36, .026), (.14, .026), (.44, .026), (AR - .01, .045)): tallo(q, 'anilla', [(.015, z - h), (.024, z - h), (.026, z - h * .75), (.0215, z - h * .55), (.0215, z + h * .55), (.026, z + h * .75), (.024, z + h), (.015, z + h)], O_, 'r', 16)
LUNA = [(1775, 72), (1738, 88), (1692, 118), (1660, 162), (1646, 218), (1658, 270), (1690, 308), (1732, 322), (1772, 308), (1798, 270), (1802, 218), (1838, 240), (1870, 280), (1888, 325), (1885, 362), (1862, 326), (1826, 314), (1796, 336), (1776, 390), (1768, 478), (1672, 478), (1660, 400), (1632, 338), (1590, 312), (1536, 320), (1482, 366), (1474, 318), (1488, 245), (1520, 178), (1570, 118), (1636, 78), (1706, 62)]  # contorno, calcado de la vista de detalle
K_ = .00062; LX = np.array([(1720 - x) * K_ for x, _ in LUNA]); LZ = np.array([AR + (478 - z) * K_ for _, z in LUNA])
def contorno_(x, z):  # distancia con signo al contorno
    d = np.full(x.shape, 9.); dentro = np.zeros(x.shape, bool)
    for i in range(len(LX)):
        ax, az, bx, bz = LX[i - 1], LZ[i - 1], LX[i], LZ[i]; ex, ez = bx - ax, bz - az; t = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * ex, z - az - t * ez)); dentro ^= ((az > z) != (bz > z)) & (x < ax + (z - az) * ex / (ez if abs(ez) > 1e-9 else 1e-9))
    return np.where(dentro, -d, d)
def filo_luna(P): d = contorno_(P[..., 0], P[..., 2]); return np.maximum(np.abs(d + .0085) - .0085, np.abs(P[..., 1]) - .015)
def fondo_luna(P): return np.maximum(contorno_(P[..., 0], P[..., 2]) + .012, np.abs(P[..., 1]) - .008)
lo, hi = (LX.min() - .01, -.022, LZ.min() - .01), (LX.max() + .01, .022, LZ.max() + .01)
for n, f, m in (('luna', filo_luna, O_), ('luna_a', fondo_luna, 'esmalte')): o = esculpir(n, f, lo, hi, .0034, m); o.data.transform(q); pesar(o, mano)
pto = lambda x, z: q @ V(((1720 - x) * K_, 0, AR + (478 - z) * K_))
for a, b in (((1530, 175), (1655, 235)), ((1720, 325), (1720, 475))): pesar(tubo('luna_n', [pto(*a).lerp(pto(*b), i / 4) for i in range(5)], .0105, O_, False, 8), mano)
pesar(torno('sol', [(.036 * math.sin(math.pi * i / 12), -.036 * math.cos(math.pi * i / 12)) for i in range(13)], 22, 'ojo', Matrix.Translation(pto(1727, 246) - q.translation) @ q), mano)

# --- abdominales y serratos: la malla del cuerpo es demasiado abierta para ellos, así que se afina el vientre antes de marcarlos
bm = bmesh.new(); bm.from_mesh(cuerpo.data); vientre = lambda p: ZT < p.z < ZH - .06 and abs(p.x) < .20 and p.y < .02
bmesh.ops.subdivide_edges(bm, edges=list({e for f in bm.faces if vientre(f.calc_center_median()) for e in f.edges}), cuts=2, use_grid_fill=True, smooth=.6); bm.normal_update(); A0, A1 = ZT + .035, PEZON[0].z - .048; AL = (A1 - A0) / 3; mueve = []
for v in bm.verts:
    if not vientre(v.co): continue
    x, z, d = abs(v.co.x), v.co.z, 0; t = (z - A0) / AL; fr_ = paso(.2, .6, -v.normal.y)
    if -.2 < t < 3.1:
        borde_ = paso(-.2, .1, t) * (1 - paso(2.85, 3.1, t)); f = t - math.floor(t); d += borde_ * fr_ * (.016 * max(0, 1 - abs((x - .043) / .038) ** 3) * max(0, 1 - abs((f - .5) / .47) ** 3) - .004 * math.exp(-(x / .008) ** 2) - .005 * math.exp(-((x - .092) / .012) ** 2))
    for i in range(4): d += .0075 * math.exp(-((z - .45 * (x - .13) - (A1 + .012 - .036 * i)) / .011) ** 2 - ((x - .135) / .026) ** 2)
    d -= .006 * math.exp(-((z - A1 - .012 - .10 * max(0, x - .09)) / .010) ** 2) * paso(.0, .03, x) * (1 - paso(.13, .17, x)) * fr_
    mueve.append((v, v.normal * d))
for v, d in mueve: v.co += d
bm.to_mesh(cuerpo.data); bm.free()

quitar(cuerpo, lambda p: p.z > (ZN - .035 if p.y < H['neck_01'].y and abs(p.x) < .10 else ZN + .005) or ZR + .20 < p.z < ZC - .03 and abs(p.x) < .3)
terminar(()); ver_prueba()
