# Viste a Isis según sus tres vistas (frente, perfil y espalda): túnica de lino plisado con banda cruzada, collar ancho de dos pisos, cinturón de lapislázuli, dos alas de plumas a la espalda, melena ondulada hasta la cintura, diadema alada con cuernos y disco solar, y vara rematada en anj.
from ropero import *
# colores tomados de las vistas
material('lino_c', 'tela', (.56, .45, .33), (.88, .73, .54)); material('oro_c', 'metal', (.40, .20, .045), (.80, .48, .13)); material('oro_g', 'metal', (.30, .14, .030), (.88, .54, .16), grano=62)
material('lapis', 'laca', (.010, .026, .13), (.030, .085, .33), vetas=1); material('gema', 'laca', (.008, .035, .22), (.030, .13, .55), vetas=1); material('sol', 'laca', (.62, .11, .020), (.88, .23, .055))
material('pluma_a', 'tela', (.010, .026, .12), (.034, .085, .31), vetas=1, limpio=True); material('forro', 'tela', (.008, .018, .070), (.018, .042, .15), limpio=True); material('pluma_c', 'tela', (.050, .10, .30), (.10, .17, .42), limpio=True); material('pluma_o', 'tela', (.42, .23, .045), (.78, .50, .14), limpio=True)
ACABADO['piel'] = dict(valor=.92, sat=1.22, tinte=(1., .80, .62), labios=(.34, .070, .036)); ACABADO['cejas'] = (.02, .015, .012); O_ = 'oro_c'; G_ = 'oro_g'
PX = ZO / 1284  # metros por píxel de las vistas: la altura de los ojos manda

# --- corpiño plisado, sin mangas, que sube hasta el collar
ZB0, ZB1 = ZO - 444 * PX, ZO - 381 * PX  # canto bajo y alto del cinturón
ZB = (ZB0 + ZB1) / 2; Z0, Z1, NA, NZ = ZB0 + .01, ZH - .012, 224, 40
RC = [[radio(2 * math.pi * i / NA, mezcla(Z0, Z1, j / NZ), 0, arbT) for j in range(NZ + 1)] for i in range(NA)]
for _ in range(14): RC = [[(RC[i - 1][j] + RC[(i + 1) % NA][j] + RC[i][max(0, j - 1)] + RC[i][min(NZ, j + 1)] + RC[i][j] * 2) / 6 for j in range(NZ + 1)] for i in range(NA)]  # la tela sigue el cuerpo sin marcar el detalle
def tramo_(l, t): t = max(0, min(.9999, t)) * (len(l) - 1); i = int(t); return mezcla(l[i], l[i + 1], t - i)
def pliegue(x): return abs(math.sin(math.pi * x)) ** .7  # lomo redondo y valle afilado
def pano_(u, v): i, j = round(u * NA) % NA, round(v * NZ); a = 2 * math.pi * i / NA; return cen(a, RC[i][j] + .005 + .0085 * pliegue(i / 4), mezcla(Z0, Z1, v))
corpino = rejilla('corpino', pano_, NA, NZ, 'lino_c', True); bm = bmesh.new(); bm.from_mesh(corpino.data)
cortar(bm, lambda c: abs(c.x) - mezcla(.172, .108, paso(ZH - .115, ZH - .02, c.z)) if c.z > ZH - .120 else -.01)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.001); lz = bordes(bm); bm.normal_update()
for _ in range(10): lz = [[(l[i - 1] + l[i] * 2 + l[(i + 1) % len(l)]) / 4 for i in range(len(l))] for l in lz]
if sum(c.normal.dot(V((c.calc_center_median().x, c.calc_center_median().y, 0))) for c in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])  # del revés, el horneado la ensucia
bm.to_mesh(corpino.data); bm.free(); pesar(corpino, pesos_cuerpo)
for l in lz: pesar(tubo('ribete', l, .0035, 'lino_c'), pesos_cuerpo)
sup = superficie('corpino')[0]
def banda_(u, v):  # del hombro izquierdo al talle derecho, con los pliegues a lo largo
    c = V((mezcla(.105, -.098, v) , 0, mezcla(ZH - .030, ZB1 + .012, v ** .92))); lat = V((.72, 0, -.69)) * mezcla(.040, .034, v) * (2 * u - 1); return ante(sup, max(-.125, min(.120, c.x + lat.x)), max(ZB1 - .012, min(ZH - .016, c.z + lat.z)), 0)
BA = [[banda_(i / 24, j / 26) for j in range(27)] for i in range(25)]
for _ in range(4): BA = [[(BA[max(0, i - 1)][j] + BA[min(24, i + 1)][j] + BA[i][max(0, j - 1)] + BA[i][min(26, j + 1)] + BA[i][j] * 2) / 6 for j in range(27)] for i in range(25)]
o = rejilla('cruzada', lambda u, v: BA[round(u * 24)][round(v * 26)] - V((0, .012 + .0085 * pliegue(u * 5) + .004 * math.sin(math.pi * u), 0)), 24, 26, 'lino_c'); grosor(o, .003); pesar(o, pesos_cuerpo)

# --- falda plisada hasta el suelo: de la cintura a la elipse del bajo
ZF, NP = ZO - 1219 * PX, 60
def cae(u):  # radio de la caída a cada altura: desde lo que más sobresale de la cadera, a plomo
    a = 2 * math.pi * u; l = []
    for j in range(41):
        v = j / 40; z = mezcla(ZB0 + .012, ZF, v); b = V((.262 * math.sin(a), .045 + .158 * math.cos(a))); r = mezcla(talle(a, ZB) + .006, b.length, v ** .92); l.append(max(r, talle(a, max(z, ZC)) + .010 if z > ZC - .02 else 0, l[-1] - .0008 if l else 0))
    return l
CAE = [cae(i / 120) for i in range(120)]
for _ in range(4): CAE = [[(CAE[i - 1][j] + CAE[i][j] * 2 + CAE[(i + 1) % 120][j]) / 4 for j in range(41)] for i in range(120)]
def falda(u, v, sep=0):
    a = 2 * math.pi * u; z = mezcla(ZB0 + .012, ZF, v); x = u % 1 * 120; i = int(x); r = lambda q: tramo_(CAE[q % 120], v); p = cen(a, mezcla(r(i), r(i + 1), x - i), z)
    d = V((math.sin(a), -math.cos(a), 0)); liso = paso(.020, .034, abs(p.x) / (1 + .45 * v)) if p.y < 0 else 1  # entre las dos cenefas la tela cae lisa
    return p + d * (sep + mezcla(.007, .017, v) * pliegue(u * NP) * mezcla(.25, 1, liso) + .006 * v * math.sin(7 * a))
o = rejilla('vestido', falda, NP * 5, 14, 'lino_c', True); pesar(o, tronco)
def bajo_(u, v): p = falda(u, 1 - .024 * (1 - v)); q = falda(u, 1); d = V((p.x, p.y + .045, 0)).normalized(); return p + d * .005
o = rejilla('cenefa_b', bajo_, NP * 3, 1, G_, True); grosor(o, .003); pesar(o, tronco)
for k in (0, 1): pesar(tubo('cenefa_br', [bajo_(i / 180, k) + V((math.sin(i * math.pi / 90), -math.cos(i * math.pi / 90), 0)) * .003 for i in range(180)], .0042, O_, True, 5), tronco)
sf = superficie('vestido')[0]
for s in (1, -1):  # las dos cenefas de cuentas que bajan del cinturón
    c_ = lambda v, d: ante(sf, s * mezcla(.024, .038, v) + d, mezcla(ZB0 + .004, ZF + .004, v), .004); L_ = [c_(i / 26, 0).y for i in range(27)]
    for _ in range(3): L_ = [min(L_[i], (L_[max(0, i - 1)] + L_[min(26, i + 1)]) / 2) for i in range(27)]
    o = rejilla('cenefa', lambda u, v: V((c_(v, 0).x + (u - .5) * .013, L_[round(v * 26)] - .002, c_(v, 0).z)), 1, 26, G_); grosor(o, .004); pesar(o, tronco)
    for d in (-.0065, .0065): pesar(tubo('cenefa_r', [V((c_(i / 26, 0).x + d, L_[i] - .005, c_(i / 26, 0).z)) for i in range(27)], .0024, O_, False, 4), tronco)

# --- cinturón de placas con hebilla oval
banda('cinto', 'lapis', ZB1, ZB0, .014, .003)
f_c = lambda a, z, s: cen(a, talle(a, z) + s, z)
for z, d in ((ZB1, -1), (ZB0, 1)):
    o = rejilla('cinto_o', lambda u, v: f_c(2 * math.pi * u, z + d * .010 * v, .0205), 64, 1, G_, True); grosor(o, .003); pesar(o, tronco)
    for k in (0, .010): pesar(tubo('cinto_r', [f_c(2 * math.pi * i / 64, z + d * k, .022) for i in range(64)], .0034, O_, True, 5), tronco)
for g in range(44): a = 2 * math.pi * (g + .5) / 44; pesar(tubo('tramo', [f_c(a, z, .0195) for z in (ZB1 - .012, ZB, ZB0 + .012)], .0026, O_, False, 4), tronco)
def ovalo(nombre, c, rx, rz, peso, d=(0, -1, 0), fondo=.55):
    """Cabujón de lapislázuli en su engaste de oro, mirando hacia d."""
    q = mira(c, d); x = V((0, 0, 1)).cross(V(d)).normalized(); z = V(d).normalized().cross(x)
    M_ = Matrix((x, V(d).normalized(), z)).transposed().to_4x4(); M_.translation = c
    pesar(torno(nombre, [(1 * math.sin(t), math.cos(t)) for t in [math.pi / 2 * i / 6 for i in range(7)]][::-1], 20, 'gema', M_ @ Matrix.Diagonal((rx, rx * fondo, rz, 1)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')), peso)
    pesar(tubo(nombre + '_o', [M_ @ V((rx * 1.12 * math.cos(t), 0, rz * 1.09 * math.sin(t))) for t in [2 * math.pi * i / 24 for i in range(24)]], rx * .24, G_, True, 6), peso)
ovalo('hebilla', cen(0, talle(0, ZB) + .022, ZB), .019, .028, tronco)

# --- collar ancho de dos pisos, con las placas separadas por hilos de oro
NC_ = 12; en_hombros = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
def anillo(i, j):  # del borde del cuello al del hombro, según las vistas
    a = 2 * math.pi * i / 72; t = j / NC_; return V((mezcla(.092, .198, t) * math.sin(a), -.040 - mezcla(.060, .118, t) * math.cos(a), mezcla(ZH + .058, ZO - mezcla(196, 210, .5 + .5 * math.cos(a)) * PX, t ** 1.25)))
def aparta(p):  # que ni la piel ni la túnica asomen
    for b, sep in ((arbol, .009), (sup, .021)):
        q, n, _, d = b.find_nearest(p)
        if b is sup and (n.dot(V((q.x, q.y + .03, 0))) < 0 or d > .032): continue
        if (p - q).dot(n) < sep and d < .10: p = p + n * (sep - (p - q).dot(n))
    return p
CO = [[anillo(i, j) for j in range(NC_ + 1)] for i in range(72)]
for _ in range(14): CO = [[aparta(p) for p in f_] for f_ in CO]; CO = [[(CO[i - 1][j] + CO[(i + 1) % 72][j] + CO[i][j] * 2) / 4 if j in (0, NC_) else (CO[i - 1][j] + CO[(i + 1) % 72][j] + CO[i][j - 1] + CO[i][j + 1] + CO[i][j] * 2) / 6 for j in range(NC_ + 1)] for i in range(72)] if _ < 13 else CO
def alza_(i, j, k): i %= 72; n = (CO[(i + 1) % 72][j] - CO[i - 1][j]).cross(CO[i][min(NC_, j + 1)] - CO[i][max(0, j - 1)]).normalized(); return CO[i][j] + (n if n.z > 0 or n.dot(CO[i][j] - V((0, -.04, ZH))) > 0 else -n) * k
for nombre, j0, j1, sep, mats in (('collar_b', 4, 12, 0, ('lapis',) * 7 + (G_,)), ('collar_a', 0, 5, .008, (G_,) + ('lapis',) * 3 + (G_,))):
    n_ = j1 - j0; o = rejilla(nombre, lambda u, v: alza_(round(u * 72), j0 + round(v * n_), sep), 72, n_, 'lapis', True); o.data.materials.append(sastre.MATS[G_]); kf = KDTree(72 * n_)
    [kf.insert(sum((alza_(i + x, j0 + j + y, sep) for x in (0, 1) for y in (0, 1)), V()) / 4, j) for i in range(72) for j in range(n_)]; kf.balance()
    for c in o.data.polygons: c.material_index = int(mats[kf.find(c.center)[1]] == G_)
    grosor(o, .004); pesar(o, en_hombros); jo = j1 - 1
    for j, r in ((j0, .0042), (jo, .0028), (j1, .0056)): pesar(tubo('collar_r', [alza_(i, j, sep + .004) for i in range(0, 72, 2)], r, O_, True, 5), en_hombros)
    for i in range(0, 72, 2): pesar(tubo('collar_h', [alza_(i, j, sep + .0060) for j in range(j0 + (nombre == 'collar_a'), jo + 1)], .0021, O_, False, 4), en_hombros)
cs = superficie('collar_a', 'collar_b'); zb = min(v.co.z for v in bpy.data.objects['collar_b'].data.vertices if v.co.y < -.05 and abs(v.co.x) < .012)
pb = min((ante(t, 0, zb + .016, .006) for t in cs), key=lambda p: p.y); ovalo('broche', pb, .019, .028, rigido, (0, -1, .25))

# --- joyas de brazos y pies
kohl(.010); ojos_ = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x > 0]; ex = (min(p.x for p in ojos_) + max(p.x for p in ojos_)) / 2
for s in (1, -1):  # cejas pobladas, que nacen junto a la nariz y se afilan hacia la sien
    pesar(tubo('ceja', [ante(arbol, s * (ex + x), ZO + z, -.0004) for x, z in ((-.018, .0165), (-.010, .0195), (-.002, .0222), (.006, .0240), (.013, .0232), (.020, .0190))], .002, 'kohl', False, 6, [.0024, .0030, .0029, .0025, .0018, .0006]), cabeza)
for l in 'lr':
    for n_, h, c, t0, t1, b, s in (('brazalete', 'upperarm', 'lowerarm', .40, .70, .22, .007), ('muneca', 'lowerarm', 'hand', .48, .94, .16, .008)):
        aro(n_, l, h, c, t0, t1, s, 'lapis')
        for k, (x0, x1) in enumerate(((t0, mezcla(t0, t1, b)), (mezcla(t0, t1, 1 - b), t1))): aro(f'{n_}_o{k}', l, h, c, x0, x1, s + .0035, O_, O_)
    sandalia(l, O_); s = 1 if l == 'l' else -1; pie = mezcla(H['foot_' + l], H['ball_' + l], .62); k = arbol.ray_cast(pie + V((0, 0, .2)), V((0, 0, -1))); ovalo('gema_p' + l, (k[0] or pie) + V((0, 0, .006)), .012, .018, lambda p, l=l: {'foot_' + l: 1}, (0, -.55, .83))

def pluma(nombre, eje, lado, L, ancho, mat, peso, borde=O_, cana='pluma_c'):
    """Pluma en punta con el canto de oro y la caña marcada: eje(t) da la línea central, y lado, hacia dónde se ensancha."""
    U = (0, .10, .46, .54, .90, 1)
    def f(u, v):
        u = U[round(u * 5)]; w = min(1, .42 + 1.9 * v) * (1 if v < .50 else math.cos((v - .50) / .50 * math.pi / 2) ** .80)
        p = eje(v); n = lado.cross(eje(min(1, v + .05)) - eje(max(0, v - .05))).normalized(); n = -n if n.dot(V((p.x, p.y + .03, 0))) < 0 else n
        return p + lado * (2 * u - 1) * ancho * max(.02, w) + n * .004 * (1 - abs(2 * u - 1))
    o = rejilla(nombre, f, 5, 6, mat)
    for m in (borde, cana): o.data.materials.append(sastre.MATS[m])
    for i, p in enumerate(o.data.polygons): p.material_index = 1 if i // 6 in (0, 4) or i % 6 == 5 else 2 if i // 6 == 2 else 0
    pesar(o, peso)

# --- dos alas plegadas a la espalda: la capa hace de forro y mueve las plumas
capa([arbol, *superficie('corpino', 'cruzada', 'collar_b')], lambda a: talle(a, ZC) + .02, ZH - 1.53, 1.0, .015, 'forro', 7)  # siete filas de huesos, para que en «Alas protectoras» se abra en dos alas
forro = bpy.data.objects['capa']; malla = [v.co.copy() for v in forro.data.vertices]; NOM = [g.name for g in forro.vertex_groups]; PES = [{NOM[g.group]: g.weight for g in v.groups} for v in forro.data.vertices]
AT = BVHTree.FromPolygons(malla, [tuple(p.vertices) for p in forro.data.polygons]); ZA0, ZA1 = ZH - .030, ZO - 857 * PX  # nacen bajo el collar y acaban a media pierna
fuera_ = lambda t: tramo_((.150, .172, .196, .212, .220, .218, .208, .190), t); dentro_ = lambda t: tramo_((.070, .072, .078, .088, .100, .118, .145, .180), t)  # los dos cantos, medidos en la vista de espalda
def espalda_(x, z):  # la capa sin sus pliegues, para que las filas no se claven unas en otras
    h = [k[0].y for d in (-.04, -.02, 0, .02, .04) if (k := AT.ray_cast(V((max(-.215, min(.215, x + d)), .8, max(malla[45 * 35 + 34].z + .01, z))), V((0, -1, 0))))[0]]; return (max(h) if h else .08) * .5 + (sum(h) / len(h) if h else .08) * .5
envuelve = lambda x: .075 * max(0, (abs(x) - .10) / .11) ** 1.6  # el canto de fuera abraza el costado
NF, LP = 9, .165
for fila in range(NF):
    n = (3, 3, 4, 4, 4, 4, 3, 2, 1)[fila]; t0 = fila / NF * .86
    for s in (1, -1):
        for i in range(n):
            q = (i + .5) / n; za = mezcla(ZA0, ZA1 + LP, t0 / .86) + (.012 if i % 2 else 0) - .05 * q * (fila < 2) ; tc = (ZA0 - za + LP * .6) / (ZA0 - ZA1); x0 = s * mezcla(dentro_(tc - .08), fuera_(tc - .08), q); x1 = s * mezcla(dentro_(tc + .10), fuera_(tc + .10), q) + s * .006
            L = LP * (1.12 if fila == NF - 1 else 1); alto = .012 + .0035 * (NF - 1 - fila) + .003 * (i % 2)
            ys = [espalda_(mezcla(x0, x1, j / 8), za - L * j / 8) for j in range(9)]
            ys = [y - envuelve(mezcla(x0, x1, j / 8)) for j, y in enumerate(ys)]
            for _ in range(3): ys = [(ys[max(0, j - 1)] + ys[j] * 2 + ys[min(8, j + 1)]) / 4 for j in range(9)]
            def eje(t, x0=x0, x1=x1, za=za, L=L, ys=ys, alto=alto): return V((mezcla(x0, x1, t), tramo_(ys, t) + alto + .012 * t, za - L * t))
            columna = max(0, min(5.999, (x0 / mezcla(.150, .215, (ZA0 - za) / 1.0) + 1) * 3)); c = int(columna)
            def con_su_cana(p, x_=columna, c=c, za=za, L=L):  # cada pluma gira entera: si no, al abrirse la capa se estiraría como un paraguas
                v = max(0, min(1, (malla[45 * 35].z - p.z) / (malla[45 * 35].z - malla[45 * 35 + 34].z))); alto_ = {}
                for h, w in PES[45 * 35 + round(v * 34)].items(): f = h.split('_')[1] if h.startswith('capa') else ''; alto_[f] = alto_.get(f, 0) + w
                return {(f'capa{c + 1 + k}_{f}' if f else 'spine_03'): w * q for k, q in ((0, 1 - x_ + c), (1, x_ - c)) for f, w in alto_.items()}
            pluma(f'pluma{fila}_{s}_{i}', eje, V((1, -.85 * s * paso(.09, .21, abs(x0)), 0)).normalized(), L, mezcla(.031, .028, fila / NF), 'pluma_a', con_su_cana)
bm = bmesh.new(); bm.from_mesh(forro.data)  # el forro solo asoma cuando las alas se abren
for v in bm.verts: v.co.y -= envuelve(v.co.x) + .004
tz = lambda c: (ZA0 - c.z) / (ZA0 - ZA1)
cortar(bm, lambda c: max(dentro_(tz(c)) + .028 - abs(c.x), abs(c.x) - fuera_(tz(c)) + .030, -tz(c) * .8, (tz(c) - .86) * .8)); bm.to_mesh(forro.data); bm.free()

# --- melena negra con raya en medio, ondulada y recogida a la espalda hasta la cintura
def w_pelo(p):  # por debajo de los hombros la melena sigue a la columna central de la capa: así se mece con las alas y no se clava en ellas
    k = .90 * paso(ZH - .04, ZO - .05, p.z) + .10 * paso(ZH - .16, ZH - .04, p.z); c = paso(ZH - .04, ZH - .16, p.z); w = {'head': k, 'spine_03': (1 - k) * (1 - c)}
    for h, x in PES[45 * 35 + round(34 * max(0, min(1, (malla[45 * 35].z - p.z) / (malla[45 * 35].z - malla[45 * 35 + 34].z))))].items(): w[h] = w.get(h, 0) + x * (1 - k) * c
    return w
melena_lisa((.016, .012, .012), ZO + .030, .006, .0030, .006, (1.15, 1.45), (.060, .004), w_pelo, .02)
sastre.ACABADO['mats']['pelo_x'].update(oscuro=(.004, .003, .003), claro=(.030, .020, .016), rugosidad=.50)
MEL = superficie('melena')[0]; cae_ = superficie(*[o.name for o in piezas if o.name.startswith(('collar_', 'corpino', 'pluma', 'melena'))]); A0, NG, NU, NV, ZA = 1.30, 34, 34 * 5, 66, ZO + .070
def fin_(a):  # hasta dónde baja: acaba en punta redonda en la espalda y, a los lados, detrás del hombro
    q = abs(a - math.pi) / (math.pi - A0); return mezcla(ZO - 441 * PX + .14 * min(1, q / .88) ** 2, ZH - .05, paso(.86, 1, q))
M_, KZ, ZM = 72, 70, ZO - .60; RH = []
for i in range(M_ + 1):  # apoyo en cada dirección: lo que más sobresalga, sin volver a meterse
    a = mezcla(A0, 2 * math.pi - A0, i / M_); d = V((math.sin(a), -math.cos(a), 0)); l = []
    for k in range(KZ + 1):
        z = mezcla(ZA, ZM, k / KZ); c = V((0, CR.y, z)); x = max((h[3] and .5 - h[3] or 0) for h in (t.ray_cast(c + d * .5, -d) for t in (cae_ if z < ZH + .10 else [MEL, arbol]))); l.append(max(min(x, .20) + .005, l[-1] - .0015 if l else 0))
    RH.append(l)
for _ in range(14): RH = [[max(RH[i][k] - .0010, (RH[max(0, i - 1)][k] + RH[min(M_, i + 1)][k] + RH[i][max(0, k - 1)] + RH[i][min(KZ, k + 1)] + RH[i][k] * 2) / 6) for k in range(KZ + 1)] for i in range(M_ + 1)]
ZN_ = (ZA - ZO + .02) / (ZA - ZM)
def ancho_(z): return mezcla(.168, .116, paso(ZH + .05, ZH - .09, z)) - .012 * paso(ZH - .15, ZH - .30, z)
YE = [[max([k[0].y for t in cae_ if (k := t.ray_cast(V((mezcla(-.17, .17, i / 40), .6, mezcla(ZO - .06, ZM, j / 50))), V((0, -1, 0))))[0] and k[0].y > -.06], default=-.03) + .006 for j in range(51)] for i in range(41)]
for _ in range(12): YE = [[max(YE[i][j] - .0005, (YE[max(0, i - 1)][j] + YE[min(40, i + 1)][j] + YE[i][max(0, j - 1)] + YE[i][min(50, j + 1)] + YE[i][j] * 2) / 6) for j in range(51)] for i in range(41)]
YE = [[max(l[max(0, j - 14):j + 1]) if j else l[0] for j in range(51)] for l in YE]
def melena_(capa_, largo_):
    """Manto de pelo ondulado: guedejas que serpentean a la vez, cada una con sus hebras, y acaban en puntas desiguales."""
    ng = NG - 7 * capa_
    def f(u, v):
        i, k = round(u * NU), round(v * NV); a = mezcla(A0, 2 * math.pi - A0, u); g = u * ng + capa_ * .5; n = int(g); x = g - n; s = k / NV  # guedeja y sitio dentro de ella
        punta = largo_ * (.90 + .10 * math.sin(n * 2.4 + 1) ** 2); z = mezcla(ZA, fin_(a), s * punta * (1 - .09 * abs(2 * x - 1) ** 1.5 * paso(.6, 1, s)))
        m = u * .9999 * M_; i0 = int(m); r = mezcla(tramo_(RH[i0], (ZA - z) / (ZA - ZM)), tramo_(RH[i0 + 1], (ZA - z) / (ZA - ZM)), m - i0)
        fase = (z - ZA) * 2 * math.pi / .066 + .35 * math.sin(n * 1.7) + .9 * math.sin(a * 2.3) + 2.5 * (z - ZA) * math.sin(n * .9); onda = paso(.02, .18, s)
        lat = .0068 * math.sin(fase) * onda + (.5 - x) * (2 * math.pi / ng) * .13 * .45 * paso(.80, 1, s)  # serpentea y se afila al final
        sale = .002 + .008 * capa_ + (.0050 + .0045 * onda) * math.sin(math.pi * x) ** .7 + .0042 * math.cos(fase) * onda - .010 * (1 - paso(0, .14, s))
        b = a + lat / max(.08, r); p = V(((r + sale) * math.sin(b), CR.y - (r + sale) * math.cos(b), z)); q = (a - math.pi) / (math.pi - A0); X = -q * ancho_(z)
        i_ = max(0, min(39.999, (X + .17) / .34 * 40)); fz = (ZO - .06 - z) / (ZO - .06 - ZM); y = mezcla(tramo_(YE[int(i_)], fz), tramo_(YE[int(i_) + 1], fz), i_ - int(i_)); y = max(y, CR.y - mezcla(tramo_(RH[i0], ZN_), tramo_(RH[i0 + 1], ZN_), m - i0) * math.cos(a) - .012)  # y a plomo desde la nuca, sin hundirse en el cuello
        p = p.lerp(V((X + lat, y + sale + .024 * math.cos(q * 1.45) * paso(ZH + .05, ZH - .10, z), z)), paso(ZO - .03, ZH + .03, z))
        if z < ZO - .08: p.y = max(p.y, y + sale)
        return p  # de la nuca abajo ya no rodea la cabeza: cae plana por la espalda
    o = rejilla('guedejas', f, NU, NV, 'pelo_x'); pesar(o, w_pelo)
melena_(0, 1); melena_(1, .90)

# --- diadema con gema en punta, placa trasera y dos alas que caen por los lados
PELO = superficie(*dict.fromkeys(o.name for o in piezas if o.name.startswith(('melena', 'guedejas'))))
def sobre_pelo(a, z, sep, arboles=PELO):
    d = V((math.sin(a), -math.cos(a), 0)); c = V((0, CR.y, z)); h = [(k[0] - c).length for t in arboles if (k := t.ray_cast(c + d * .4, -d))[0]]; return c + d * ((max(h) if h else .09) + sep)
z0 = lambda a: ZO + .056 + .014 * (1 - math.cos(a)) / 2  # sube un poco hacia atrás
def aro_d(a, t, sep):  # ciñe el pelo o la frente, lo que más sobresalga
    z = z0(a) + t; p = sobre_pelo(a, z, sep); e = arbol.ray_cast(V((0, CR.y, z)) + V((math.sin(a), -math.cos(a), 0)) * .4, -V((math.sin(a), -math.cos(a), 0))); r = max((p - V((0, CR.y, z))).length, (e[0] - V((0, CR.y, z))).length + sep if e[0] else 0); return r
RD = [max(aro_d(2 * math.pi * i / 64, t, .001) for t in (-.014, 0, .014)) for i in range(64)]
for _ in range(6): RD = [max(RD[i] - .001, (RD[i - 1] + RD[i] * 2 + RD[(i + 1) % 64]) / 4) for i in range(64)]
def en_d(a, t, sep=0): x = a / (2 * math.pi) * 64 % 64; i = int(x); return V((0, CR.y, z0(a) + t)) + V((math.sin(a), -math.cos(a), 0)) * (mezcla(RD[i], RD[(i + 1) % 64], x - i) + sep)
o = rejilla('diadema', lambda u, v: en_d(2 * math.pi * u, -.014 + .028 * v), 64, 2, G_, True); grosor(o, .004); pesar(o, cabeza)
for t in (-.014, .003, .014): pesar(tubo('diadema_r', [en_d(2 * math.pi * i / 64, t, .004) for i in range(64)], .0032, O_, True, 5), cabeza)
def escudete(nombre, forma, sep, mat, k):  # la gema del frente, ancha arriba y en punta sobre el entrecejo
    f = en_d(0, 0, sep); o = rejilla(nombre, lambda u, v: f + V(((2 * u - 1) * forma(v) * k, -.007 * (1 - (2 * u - 1) ** 2) * (k < 1), mezcla(.028, -.036, v) * (k if k < 1 else 1.0) + (0 if k < 1 else (.004 if v < .5 else -.004)))), 6, 8, mat); grosor(o, .004); pesar(o, cabeza)
fo = lambda v: .0185 * (1 - .22 * v) if v < .45 else .0185 * .90 * max(.03, (1 - v) / .55) ** .85
escudete('gema_o', fo, .002, O_, 1.16); escudete('gema_d', fo, .005, 'gema', .84)
tr = [en_d(math.pi, .014 - .058 * i / 4, .006) for i in range(5)]; yt = max(max(p.y for p in tr), max(sobre_pelo(math.pi, p.z, .004).y for p in tr))
bloque('placa_t', O_, Matrix.Translation((0, yt, tr[2].z)), (.028, .008, .080), cabeza, .003)
for i in range(3): bloque('placa_g', 'gema', Matrix.Translation((0, yt + .004, tr[2].z + .012 - .021 * i)), (.018, .006, .014), cabeza, .002)
def cuelga(s, a0, a1, z0_, L, sep, vuela):  # línea que baja de la diadema barrida hacia atrás, por fuera del pelo
    l = []
    for j in range(13):
        t = j / 12; a = mezcla(a0, a1, t ** 1.3); z = z0_ - L * t; p = sobre_pelo(s * a, z, sep); l.append(((V((p.x, p.y - CR.y, 0))).length, a, z))
    rs = [q[0] for q in l]
    for j in range(1, 13): rs[j] = max(rs[j], rs[j - 1] - .002)
    for _ in range(3): rs = [max(rs[j], (rs[max(0, j - 1)] + rs[min(12, j + 1)]) / 2) for j in range(13)]
    P = [V(((rs[j] + vuela * (j / 12) ** 1.5) * math.sin(s * l[j][1]), CR.y - (rs[j] + vuela * (j / 12) ** 1.5) * math.cos(l[j][1]), l[j][2])) for j in range(13)]
    return lambda t: (lambda x: P[min(11, int(x))].lerp(P[min(11, int(x)) + 1], x - min(11, int(x))))(max(0, min(1, t)) * 12)
for s in (1, -1):
    espina = cuelga(s, 1.02, 1.42, ZO + .046, .175, .008, .018)
    pesar(tubo('ala_e', [espina(i / 14) for i in range(15)], .006, G_, False, 6, [.0062 * (1 - .72 * (i / 14) ** 2) for i in range(15)]), cabeza)
    for nombre, n, a, z1, L, dL, an, mat, bd, sp in (('ala_a', 4, (1.24, 1.66), .046, .070, .014, .0085, 'pluma_a', 'pluma_c', .013), ('ala_o', 6, (1.08, 1.52), .040, .135, -.012, .0080, 'pluma_o', O_, .009), ('ala_b', 4, (1.20, 1.50), -.035, .100, -.012, .0075, 'pluma_a', 'pluma_c', .005)):
        for i in range(n):
            q = i / (n - 1); a0 = mezcla(*a, q); e = cuelga(s, a0, a0 + .34 + .10 * q, ZO + z1 - .004 * q, L + dL * i * (1 if nombre == 'ala_a' else .8), sp + .0015 * (i % 2), .016)
            d = (e(.6) - e(.4)).normalized(); fu = V((math.sin(s * (a0 + .2)), -math.cos(a0 + .2), 0)); pluma(f'{nombre}{s}{i}', e, d.cross(fu).normalized(), L, an, mat, cabeza, bd, bd)
    broche_ = en_d(s * 1.16, -.002, .006); esfera('ala_b', broche_, .012, O_, cabeza, (1, 1, 1.5))
    # pendientes ovales por delante del pelo
    d = V((s * .55, -.83, 0)); p = V((s * .070, CR.y - .052, ZO - .088)); k = max((sobre_pelo(s * 1.0, p.z, .004, [arbol]) - V((0, CR.y, p.z))).length, .080); p = V((0, CR.y, p.z)) + V((math.sin(s * .98), -math.cos(.98), 0)) * k
    ovalo(f'pendiente{s}', p, .0125, .020, cabeza, d, .75); ovalo(f'pendiente_t{s}', p - d * .001, .0125, .020, cabeza, -d, .5); esfera('gancho', p + V((0, 0, .029)), .006, O_, cabeza)

# --- cuernos y disco solar, apoyados en la coronilla
arriba = V((0, CR.y + .010, max((k[0].z for t in PELO if (k := t.ray_cast(V((0, CR.y + .010, 3)), V((0, 0, -1))))[0]), default=ZO + .13))); cd = arriba + V((0, 0, 50 * PX)); R = 56 * PX
for s in (1, -1):  # abrazan el disco y abren las puntas
    P = [arriba + V((s * x * PX, 0, z * PX)) for x, z in ((4, -8), (24, -5), (50, 3), (71, 22), (77, 48), (71, 76), (67, 99), (80, 120), (109, 132))]; RA = (9, 12, 16, 19, 18.5, 15, 10.5, 6.5, .8); Q, RQ = [], []
    for i in range(33): t = i / 4; j = min(7, int(t)); f_ = t - j; a_, b_, c_, d_ = P[max(0, j - 1)], P[j], P[j + 1], P[min(8, j + 2)]; Q.append((b_ * 2 + (c_ - a_) * f_ + (a_ * 2 - b_ * 5 + c_ * 4 - d_) * f_ ** 2 + (b_ * 3 - a_ - c_ * 3 + d_) * f_ ** 3) / 2); RQ.append(mezcla(RA[j], RA[j + 1], f_) * PX)
    pesar(tubo('cuerno', Q, .013, O_, False, 12, RQ), cabeza)
q = mira(cd, (0, -1, 0)); pesar(torno('disco', [(0, .026), (.022, .024), (.044, .017), (R - .008, .005), (R - .006, 0), (R - .008, -.005), (.044, -.017), (.022, -.024), (0, -.026)], 40, 'sol', q), cabeza); pesar(torno('disco_r', [(R - .008, .006), (R, .006), (R, -.006), (R - .008, -.006)], 40, O_, q), cabeza)

# --- vara de oro en la derecha, rematada en un anj
q = agarre('r'); tallo(q, 'vara', [(0, -1.02), (.012, -1.02), (.0125, .50), (0, .50)], O_, 'r'); tallo(q, 'puno', [(.013, -.075), (.017, -.070), (.017, .070), (.013, .075)], 'lapis', 'r'); en_mano = lambda p: {'hand_r': 1}
for z in (-1.0, -.30, -.09, .09, .30, .47): tallo(q, 'anilla', [(.012, z - .014), (.020, z - .008), (.020, z + .008), (.012, z + .014)], O_, 'r')
for a in range(8):  # umbela de papiro bajo el anj
    r = V((math.cos(a * math.pi / 4), math.sin(a * math.pi / 4), 0)); pesar(tubo('umbela', [q @ (r * (.010 + .032 * t ** 1.6) + V((0, 0, .47 + .075 * t))) for t in (0, .25, .5, .75, 1)], .007, 'lapis', False, 6, [.005, .007, .009, .011, .006]), en_mano)
ze = .635; bloque('anj_v', O_, q @ Matrix.Translation((0, 0, .570)), (.026, .020, .150), en_mano, .005)
bloque('anj_h', O_, q @ Matrix.Translation((0, 0, ze)), (.150, .020, .026), en_mano, .005)
lazo = [q @ V((.046 * math.sin(a) * (1 - .30 * math.cos(a)) * (.55 + .45 * paso(0, 1.4, a if a < math.pi else 2 * math.pi - a)), 0, ze + .078 - .072 * math.cos(a))) for a in [2 * math.pi * i / 32 for i in range(32)]]
pesar(tubo('anj_o', lazo, .0125, O_, True, 8), en_mano); esfera('anj_g', q @ V((0, 0, ze)), .017, 'gema', en_mano)

quitar(cuerpo, lambda p: p.z < ZH - .16 and por_brazo(p) < .02 and p.z > ZR - .02 or p.z > ZO + .085 or min((p - q).length for q in PEZON) < .055 or abs(p.x) < .075 and ZH - .17 < p.z < ZH - .05)  # ahí la tela va lisa y la piel asomaría
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
