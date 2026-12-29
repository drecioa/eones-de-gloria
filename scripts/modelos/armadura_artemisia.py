# Viste a Artemisia según las vistas de Diego: coraza de bronce con el grifo, túnica y capa azules con greca de oro, recogido de trenzas con diadema, botas y la espada en su vaina a la cadera.
from ropero import *
material('bronce_t', 'metal', (.075, .034, .012), (.27, .128, .044)); material('oro_t', 'metal', (.44, .21, .040), (.86, .49, .135)); material('acero_t', 'metal', (.30, .30, .31), (.62, .62, .63))
material('azul_t', 'tela', (.008, .010, .085), (.026, .034, .27)); material('azul_g', 'tela', (.012, .015, .11), (.026, .034, .25), limpio=True); material('hilo_t', 'tela', (.36, .175, .045), (.68, .38, .12), limpio=True)
material('bota_t', 'cuero', (.022, .009, .005), (.092, .040, .021)); material('puno_t', 'cuero', (.050, .016, .009), (.17, .058, .030)); material('vaina_t', 'cuero', (.026, .009, .007), (.090, .032, .022)); material('pelo_t', 'pelo', (.030, .013, .007), (.085, .038, .019))
ACABADO['piel'] = dict(valor=.70, sat=.74, tinte=(1., .77, .56), labios=(.36, .115, .080)); ACABADO['cejas'] = (.12, .07, .05); ACABADO['ojos'] = (.95, .70, .50); ACABADO['detalle'] = 2.3, ('azul_g', 'hilo_t'); random.seed(5)
B_, O_, A_ = 'bronce_t', 'oro_t', 'azul_t'; PX = ZO / 1346; YC = -.030; hx = H['upperarm_l'].x
def zv(y): return (1490 - y) * PX  # altura de un píxel de las vistas: los ojos en y=144 y el suelo en 1490
g_ = lambda x, m, a: math.exp(-((x - m) / a) ** 2)

# --- túnica: manga corta y ahuecada con la greca en el puño
prenda('tunica', A_, zv(470), ZN + .02, .008, .46, (.115, .16), 6, lambda c, n: .005 * paso(-.1, .15, por_brazo(c)) + .0035 * math.sin(34 * math.atan2(c.y - H['upperarm_l'].y, c.z - ZH)) * paso(0, .3, por_brazo(c)))
for l in 'lr':
    w = lambda p, l=l: {'upperarm_' + l: 1}; S = cana(l, 'upperarm', 'lowerarm', .24, .60, .017, lambda t: .012 * t, 48, 16)
    greca('puno_g' + l, lambda u, S=S: (S(u, .40), S(u, 1.) - S(u, .40)), 1, 9, w, True, 'azul_g', 'hilo_t')
    pesar(rejilla('manga', lambda u, v, S=S: S(u, .40 * v, .004 * math.sin(2 * math.pi * 7 * u) * (1 - v) - .004 * (1 - v) ** 2), 72, 6, A_, True), w); pesar(tubo('puno_r', [S(i / 48, 1) for i in range(48)], .0036, 'hilo_t', True, 6), w)

# --- coraza de bronce: el pecho en una sola curva y las molduras que separan las launas
def ancho_en(z):  # contorno del torso a esa altura, sin el hueco entre los pechos
    P = [cen(2 * math.pi * i / 90, max(.05, k[0]and (k[0] - V((0, YC, z))).length or .1), z, YC) for i in range(90) for k in [arbT.ray_cast(V((0, YC, z)) + cen(2 * math.pi * i / 90, .6, 0), -cen(2 * math.pi * i / 90, 1, 0))]]
    r = []
    for i in range(90):  # lo que alcanza la cuerda entre dos puntos cualesquiera de alrededor
        d = cen(2 * math.pi * i / 90, 1, 0); m = (P[i] - V((0, YC, z))).length
        for a in range(1, 12):
            for b in range(1, 12):
                p, q = P[i - a], P[(i + b) % 90]; e = q - p; den = d.x * e.y - d.y * e.x
                if abs(den) > 1e-6: m = max(m, min(m + .03, ((p.x) * e.y - (p.y - YC) * e.x) / den))
        r.append(m)
    return r
ZS = [mezcla(zv(700), zv(330), j / 36) for j in range(37)]; AN = [ancho_en(z) for z in ZS]
for _ in range(3): AN = [[(AN[max(0, j - 1)][i] + AN[min(36, j + 1)][i] + AN[j][i - 1] + AN[j][(i + 1) % 90] + 2 * AN[j][i]) / 6 for i in range(90)] for j in range(37)]
def hueco(a, z): x = a / (2 * math.pi) * 90 % 90; i = int(x); f = [mezcla(l[i], l[(i + 1) % 90], x - i) for l in AN]; return tramo(f, (z - ZS[0]) / (ZS[-1] - ZS[0]))
prenda('coraza', B_, zv(668), ZN + .02, .015, -.035, (.100, .145), 6); o = bpy.data.objects['coraza']; bm = bmesh.new(); bm.from_mesh(o.data)
for v in bm.verts:
    if v.co.z < zv(345):
        a = math.atan2(v.co.x, -(v.co.y - YC)); r = math.hypot(v.co.x, v.co.y - YC); m = hueco(a, v.co.z) + .014 + .004 * paso(zv(450), zv(425), v.co.z) * paso(.2, -.2, v.co.y / .1)
        if m > r: v.co += (cen(a, m, v.co.z, YC) - v.co) * paso(zv(330), zv(352), v.co.z)
for _ in range(3): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
cortar(bm, lambda c: abs(c.x) - .152 if c.z > zv(425) else -.01); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002); bm.to_mesh(o.data); LZ = bordes(bm); bm.free(); pesar(o, rigido); CO = superficie('coraza')
for l in LZ:
    if max(p.z for p in l) > zv(400): pesar(tubo('ribete', suave(l, 4, True), .0058, O_, True, 8), rigido)
def en_c(a, z, s=.002):  # punto de la coraza en el ángulo a, en grados con 0 al frente
    d = cen(math.radians(a), 1, 0); k = CO[0].ray_cast(V((0, YC, z)) + d * .5, -d); return V((0, YC, z)) + d * ((.5 - k[3] if k[0] else .13) + s)
fr = lambda x, y, s=.002, cara=-1: ante(CO[0], x * PX, zv(y), s, cara)
def moldura(pts, r=.0052, cara=-1, w=rigido):
    P = [fr(*[tramo([p[k] for p in pts], i / 40) for k in (0, 1)], .001, cara) for i in range(41)]; pesar(tubo('moldura', suave(P, 4), r, O_, False, 8), w)
def vueltas(delante, detras, r=.0052):  # moldura que da la vuelta entera; las alturas van por ángulo
    f = lambda t, g: interpola(t, abs(g))[0]; P = [en_c(g, zv(f(delante, g) if abs(g) < 90 else f(detras, 180 - abs(g))), .001) for g in range(-180, 180, 3)]; pesar(tubo('moldura', P, r, O_, True, 8), rigido)
moldura([(x, y) for x, y in ((-124, 392), (-112, 418), (-88, 440), (-60, 449), (-32, 445), (0, 436), (32, 445), (60, 449), (88, 440), (112, 418), (124, 392))])
for s in (1, -1): P = [en_c(s * tramo([a for a, _ in L_], i / 40), zv(tramo([y for _, y in L_], i / 40)), .001) for L_ in [((104, 528), (92, 500), (74, 481), (55, 471), (38, 473), (25, 487), (18, 506), (20, 530))] for i in range(41)]; pesar(tubo('moldura', suave(P, 4), .0046, O_, False, 8), rigido)
vueltas([(0, 511), (12, 514), (24, 536), (45, 530), (90, 531)], [(0, 552), (14, 540), (32, 526), (90, 531)]); vueltas([(0, 564), (12, 568), (24, 582), (45, 573), (90, 570)], [(0, 594), (14, 583), (34, 571), (90, 570)])
moldura([(-122, 468), (-80, 462), (-45, 468), (0, 492), (45, 468), (80, 462), (122, 468)], .0050, 1)
for s in (1, -1):  # tres cordones que suben por el tirante y bajan por la espalda
    for x0, x1, x2, y0 in ((114, 108, 114, 418), (99, 95, 107, 416), (84, 82, 99, 410)):
        P = [fr(s * x, y, .001) for x, y in ((x2, y0), (mezcla(x1, x2, .55), 395), (x1, 345), (x0, 312))]; Q = [fr(s * x, y, .001, 1) for x, y in ((x0, 315), (x1, 350), (mezcla(x1, x2, .55), 400), (x2, y0))]
        a, b = P[-1], Q[0]; C = [CO[0].ray_cast(V((s * x0 * PX, mezcla(a.y, b.y, t), ZN + .10)), V((0, 0, -1)))[0] or mezcla(a, b, t) for t in (.15, .3, .5, .7, .85)]; l = P + C + Q
        pesar(tubo('cordon', suave([V([tramo([p[k] for p in l], i / 48) for k in range(3)]) for i in range(49)], 2), .0048, O_, False, 6), rigido)

# --- el grifo del pecho, en relieve sobre el bronce. Los puntos van en píxeles de una ampliación de la vista (3,2 aumentos)
E2 = lambda x, y: ((x / 3.2 - 264), y / 3.2 + 230)
def bulto(contorno, alto, n=5):
    P = [E2(*p) for p in contorno]; cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); N = len(P)
    pesar(rejilla('grifo', lambda u, v: (lambda p, t: fr(mezcla(cx, p[0], t), mezcla(cy, p[1], t), .001 + alto * (1 - t ** 3) ** .6))(P[round(u * N) % N], max(.001, v)), N, n, O_, True), rigido)
def miembro(pts, radios, alto=.004): pesar(tubo('grifo', suave([fr(*E2(*[tramo([p[k] for p in pts], i / 14) for k in (0, 1)]), alto) for i in range(15)], 1), .005, O_, False, 7, [tramo(radios, i / 14) * PX / 3.2 for i in range(15)]), rigido)
bulto([(798, 575), (815, 548), (850, 532), (900, 530), (950, 536), (1000, 520), (1040, 530), (1052, 560), (1036, 590), (1000, 606), (950, 612), (900, 606), (860, 596), (825, 600)], .010)
miembro(((1015, 575), (1022, 530), (1008, 485), (1000, 450), (1012, 432)), (44, 40, 30, 27, 24), .005); bulto([(985, 440), (995, 418), (1020, 412), (1046, 424), (1074, 440), (1078, 462), (1060, 466), (1040, 462), (1018, 468), (998, 462)], .010)
miembro(((1000, 422), (990, 402), (976, 388)), (12, 11, 3)); miembro(((1062, 462), (1066, 474)), (7, 3), .006)
miembro(((1030, 585), (1062, 606), (1086, 622), (1080, 650), (1066, 654)), (26, 18, 14, 13, 8)); miembro(((985, 595), (1000, 618), (1030, 622), (1050, 640)), (24, 16, 11, 8))
miembro(((850, 570), (866, 604), (846, 626), (866, 640), (880, 636)), (34, 22, 14, 12, 7)); miembro(((820, 575), (815, 604), (784, 616), (762, 636), (782, 652)), (32, 22, 14, 12, 7)); miembro(((806, 556), (822, 540), (800, 546), (794, 574)), (7, 7, 6, 5))
for i, (x, y) in enumerate(((636, 346), (654, 390), (680, 432), (726, 466), (788, 494))): miembro(((960 - 6 * i, 500 + 5 * i), (mezcla(960, x, .4), mezcla(490 + 5 * i, y, .4) - 22 + 6 * i), (mezcla(960, x, .75), mezcla(490 + 5 * i, y, .75) - 10 + 3 * i), (x, y)), (13, 17, 16, 2), .003)
for i, (x, y) in enumerate(((798, 384), (822, 420), (846, 456), (872, 492), (904, 514))): miembro(((978, 514), (mezcla(978, x, .5) + 6, mezcla(514, y, .5) - 14 + 4 * i), (x, y)), (12, 16, 3), .007)
miembro(((800, 384), (872, 398), (922, 440), (960, 498), (984, 512)), (6, 12, 14, 13, 8), .009)

# --- cinto en uve, por delante y por detrás, con sus ramas de laurel
def cinto_(u, v, s=0):
    a = u * 360 - 180; d = min(1, min(abs(a), 180 - abs(a)) / 72); y = mezcla(mezcla(647, 598, d ** .85), mezcla(706, 655, d ** .85), v); r = (en_c(a, zv(min(y, 640)), 0) - V((0, YC, zv(min(y, 640))))).length; m = max(r, hueco(math.radians(a), zv(y)) + .016); return cen(math.radians(a), m + .005 + .012 * v + s, zv(y), YC)
CG = [[cinto_(i / 120, j / 6) for j in range(7)] for i in range(120)]
for _ in range(2): CG = [[(CG[i - 1][j] + CG[i][j] * 2 + CG[(i + 1) % 120][j]) / 4 if i not in (0, 60) else CG[i][j] for j in range(7)] for i in range(120)]
o = rejilla('cinto', lambda u, v: CG[round(u * 120) % 120][round(v * 6)], 120, 6, B_, True); grosor(o, .003); CI = superficie('cinto'); pesar(o, tronco); en_eje = lambda p: V((0, YC, p.z)); quitar(bpy.data.objects['coraza'], lambda p: p.z < zv(655))
for v in (0, 6): pesar(tubo('cinto_r', [CG[i][v] for i in range(120)], .0068, O_, False, 8), tronco); pesar(tubo('cinto_r', [CG[119][v], CG[0][v], CG[1][v]], .0068, O_, False, 8), tronco)
for c in (0, 60):
    for s in (1, -1): rama([CG[(c + s * k) % 120][3] for k in (27, 22, 17, 12, 7, 3)], 8, .036, .0088, CI, tronco, en_eje, 26, .0020, alto=.004, mat=O_)

# --- falda plisada hasta la rodilla, con la greca en su misma malla
NP, NF, ZF = 24, 384, zv(972); falda = falda_corta(ZF, NP); VS = [i / 11 * .80 for i in range(12)] + [mezcla(.80, .965, i / 9) for i in range(1, 10)] + [1.]
o = rejilla('falda', lambda u, v: falda(u, VS[round(v * (len(VS) - 1))], 0, 1.8), NF, len(VS) - 1, A_, True); [o.data.materials.append(sastre.MATS[m]) for m in ('azul_g', 'hilo_t')]; assert len(o.data.polygons) == NF * (len(VS) - 1)
for c in o.data.polygons: f = c.index % (len(VS) - 1) - 11; c.material_index = 1 + llave(c.index // (len(VS) - 1), f) if 0 <= f < 9 else 0
quitar(o, lambda p: p.z > zv(666 if abs(p.x) < .05 else 652)); pesar(o, tronco)

# --- brazales que se abren hacia el codo, con una rama de laurel
for l, s in (('l', 1), ('r', -1)):
    w = lambda p, l=l: {'lowerarm_' + l: 1}; h, m = H['lowerarm_' + l], H['hand_' + l]; d = (m - h).normalized(); L = (m - h).length; S = cana(l, 'lowerarm', 'hand', .26, .95, .009, lambda t: .013 * (1 - t) ** 1.5); chapa('brazal', S, B_, w, 40, 12)
    for v in (.03, .97): relieve('brazal_r', S, vuelta(v, 40), .013, O_, w, .008, True)
    BR = superficie('brazal'); BR = [BVHTree.FromPolygons([v.co.copy() for v in piezas[-3].data.vertices], [tuple(p.vertices) for p in piezas[-3].data.polygons])]; eje = lambda p, h=h, d=d: h + d * (p - h).dot(d)
    fu = V((s * .62, -.45, .62)); fu = (fu - d * fu.dot(d)).normalized(); rama([h + d * L * t + fu * .06 for t in (.88, .74, .58, .42)], 5, .034, .0085, BR, w, eje, 34, .0022, alto=.004, mat=O_)

# --- botas de media caña, arrugadas en el tobillo, con suela y tacón
for l, s in (('l', 1), ('r', -1)):
    k, t = H['calf_' + l], H['foot_' + l]; t0 = (k.z - zv(1200)) / (k.z - t.z); S = cana(l, 'calf', 'foot', t0, 1.06, .011, lambda v: .006 * (1 - v) - .013 * paso(.86, 1, v), 40, 26); wb = lambda p, l=l, t=t: {'calf_' + l: (q := paso(t.z - .01, t.z + .05, p.z)), 'foot_' + l: 1 - q}
    arruga = lambda u, v: .0046 * (.35 + .65 * math.sin(math.pi * u * 2 + 5 * v) ** 2) * paso(.35, .60, v) * paso(1.02, .88, v) * math.sin(v * 38 + 2.6 * math.sin(2 * math.pi * u + 1) + .8 * math.sin(4 * math.pi * u)) + .002 * math.sin(v * 17 + 5 * u) * paso(.1, .3, v)
    o = rejilla('cana_' + l, lambda u, v: S(u, v, arruga(u, v)), 40, 30, 'bota_t', True); pesar(o, wb); relieve('cana_r', S, vuelta(.012, 40), .013, O_, wb, .007, True)
    escarpe(l, 'bota_t', 0); vs = bpy.data.objects['escarpe_' + l].data.vertices; ya = min(v.co.y for v in vs)
    for v in vs: k = math.sin(math.pi * min(1, max(0, (v.co.y - ya) / .13))) ** .7; v.co.x += (v.co.x - t.x - s * .012) * .16 * k; v.co.z *= 1 + .22 * k  # puntera redonda y con cuerpo
    pie = [v.co for v in bpy.data.objects['escarpe_' + l].data.vertices if v.co.z < .05]; ys = [p.y for p in pie]; y0, y1 = min(ys), max(ys)
    lados = []
    for i in range(29):
        y = mezcla(y0 + .004, y1 - .004, i / 28); xs = [p.x for p in pie if abs(p.y - y) < .010]; lados.append((y, min(xs) - .004, max(xs) + .004))
    C = [V((a, y, 0)) for y, a, _ in lados] + [V((b, y, 0)) for y, _, b in lados[::-1]]; C = suave(C, 3, True); m = sum(C, V()) / len(C); n = len(C); fuera = lambda i, e: C[i % n] + (C[i % n] - m).normalized() * e
    wp = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}
    tacon = y1 - .075; PS = ((-1, .010), (.0045, .010), (.0045, .002), (.003, -.004), (-1, -.004))
    pesar(rejilla('suela', lambda u, v: (lambda i, q: V((*(m.lerp(fuera(i, 0), 0) if q[0] == -1 else fuera(i, q[0])).to_2d(), q[1])))(round(u * n), PS[round(v * 4)]), n, 4, 'bota_t', True), wp); pesar(tubo('suela_r', [fuera(i, .005) + V((0, 0, .008)) for i in range(n)], .0034, O_, True, 6), wp)
    T_ = [p for p in C if p.y > tacon]; mt = sum(T_, V()) / len(T_); T_ = [p + (p - mt) * .06 for p in T_]; pesar(rejilla('tacon', lambda u, v: (lambda p, q: V((*(mt if q[0] == 0 else p).to_2d(), q[1])))(T_[round(u * len(T_)) % len(T_)], ((1, .004), (1, -.014), (0, -.014))[round(v * 2)]), len(T_), 2, 'bota_t', True), wp)

# --- capa azul: cae a plomo por la espalda, con laurel y greca en el bajo, y se recoge en los hombros
capa([arbol, *CO], lambda a: talle(a, ZC) + .045, ZH - 1.53, 1.36, .015, A_, 5, zv(1126) - ZH + 1.53); o = bpy.data.objects['capa']; NC, NV = 90, 34; VC = [v.co.copy() for v in o.data.vertices]; assert len(VC) == (NC + 1) * (NV + 1)
S0 = lisa([[VC[i * (NV + 1) + j] for j in range(NV + 1)] for i in range(NC + 1)], lambda p: V((0, 1, 0)), False); SC = lambda u, v, mas=0: S0(u, v, mas + .017 * paso(.15, .9, v) * math.sin(2 * math.pi * 7.5 * u + .8 * math.sin(5 * u))) - V((0, .022 * (1 - paso(.04, .22, v)), 0)); kc = KDTree(len(VC)); [kc.insert(p, i) for i, p in enumerate(VC)]; kc.balance(); gc = [g.name for g in o.vertex_groups]; WC = [{gc[g.group]: g.weight for g in v.groups} for v in o.data.vertices]
def peso_capa(p):
    r = {}
    for _, i, d in kc.find_n(p, 4):
        for k, x in WC[i].items(): r[k] = r.get(k, 0) + x / (d + .002)
    return r
VB = 1 - 2 / NV; bpy.data.objects.remove(piezas.pop()); o = rejilla('capa', lambda u, v: SC(u, v * VB), NC, NV - 2, A_); pesar(o, peso_capa); CAPA = superficie('capa'); KG = 38
o = rejilla('capa_g', lambda u, v: SC(u, mezcla(VB, 1, v)), KG * 8, 9, 'azul_g'); o.data.materials.append(sastre.MATS['hilo_t'])
for c in o.data.polygons: c.material_index = int(llave(c.index // 9, c.index % 9))
pesar(o, peso_capa)
for i in range(36):  # laurel bordado: parejas de hojas que corren hacia el centro
    u = (i + .5) / 36; s = 1 if u < .5 else -1; p = SC(u, VB - .045); q = SC(u + s * .01, VB - .045)
    for a in (1, -1): hoja(p, Matrix.Rotation(math.radians(30 * a), 3, (SC(u, VB - .045, .01) - p).normalized()) @ (q - p), .034, .0070, CAPA, peso_capa, lambda p: p - V((0, 1, 0)), .0022, 'laurel', 'hilo_t')
for u in (0, 1): pesar(tubo('capa_r', [SC(u, i / 40) for i in range(5, 41)], .0032, 'hilo_t', False, 5), peso_capa)
CP = superficie('coraza', 'capa', 'tunica'); bx, by = .112, fr(90, 303, .014).y
lado = [((.100, by, zv(292)), (.118, by, zv(316))), ((.112, -.070, zv(284)), (hx + .030, -.115, zv(392))), ((.104, -.015, ZH + .036), (hx + .092, -.020, zv(432))), ((.086, .048, ZH + .042), (hx + .045, .125, zv(420)))]
esp = lambda k: [tuple((x * k, y, z) for x, y, z in f) for f in lado]
SE = manto_hombros([*esp(-1), ((0, .078, ZH + .040), (0, .175, zv(470))), *esp(1)[::-1]], CP)
def embozo(u, v):  # pliegues que se juntan en los broches y se vencen en la espalda; el canto de fuera va liso, para el laurel
    b = min(1, 7 * v, 7 * (1 - v)) * paso(mezcla(.72, 1, d := paso(.30, .45, v) * paso(.70, .55, v)), mezcla(.40, .80, d), u); x = 4.6 * u + .30 * math.sin(2 * math.pi * v + 1) + .10 * math.sin(9 * v); f = .5 + .5 * math.sin(2 * math.pi * x); g = .5 + .5 * math.sin(2 * math.pi * x * .37 + 5 * v); return SE(u, v, .004 + b * (.014 * f ** 1.3 + .008 * g))
o = rejilla('embozo', embozo, 48, 120, A_); grosor(o, .004); EM = superficie('embozo'); pesar(o, peso_hombros)
pesar(tubo('embozo_r', [embozo(1, i / 120) for i in range(121)], .0036, 'hilo_t', False, 6), peso_hombros)
for s in (0, 1): pesar(tubo('embozo_r', [embozo(.80, abs(s - .27 * i / 34)) for i in range(35)], .0026, 'hilo_t', False, 6), peso_hombros)
for i in range(22):  # el mismo laurel en el canto, del broche hacia el brazo
    for s in (1, -1):
        c = .015 + .30 * i / 22; v = c if s > 0 else 1 - c; p = SE(.90, v, .012); q = SE(.90, v + s * .01, .012)
        for a in (1, -1): hoja(p, Matrix.Rotation(math.radians(30 * a), 3, (SE(.9, v, .02) - SE(.9, v)).normalized()) @ (p - q), .019, .0048, EM, peso_hombros, lambda p: V((0, .010, ZH - .16)), .0022, 'laurel', 'hilo_t')
def cuello_c(u, v):  # el paño que cuelga de broche a broche
    x = (2 * u - 1) * bx; e = 1 - (x / bx) ** 2; z = zv(mezcla(300, 312, v)) - PX * e * mezcla(6, 36, v); y = min(h[0].y for t in (arbol, *CP[:1]) if (h := t.ray_cast(V((x, -.6, z)), V((0, 1, 0))))[0]); return V((x, y - .014 - .011 * abs(math.sin(math.pi * 2.6 * v + .4)) * (.35 + .65 * e) - .004 * e, z))
o = rejilla('cuello_c', cuello_c, 28, 18, A_); grosor(o, .004); pesar(o, rigido)
def roseta(q, r, w, n=12, cerco=True):
    pesar(torno('roseta', [(0, .10 * r), (r * .80, .10 * r), (r * .84, .30 * r), (r * .93, .36 * r), (r, .22 * r), (r, -.20 * r), (0, -.20 * r)], 30, O_, q), w); teñir(piezas[-1], B_, lambda p: (q.inverted() @ p).to_2d().length < r * .78)
    for i in range(n):
        a = 2 * math.pi * i / n; d = V((math.cos(a), math.sin(a), 0)); lat = V((-d.y, d.x, 0)); pesar(rejilla('petalo', lambda u, v: q @ (d * r * mezcla(.18, .78, v) + lat * (2 * u - 1) * r * .19 * math.sin(math.pi * min(1, .12 + .80 * v)) ** .7 + V((0, 0, r * (.10 + .20 * (1 - (2 * u - 1) ** 2))))), 4, 5, O_), w)
    esfera('boton', q @ V((0, 0, .14 * r)), .20 * r, O_, w)
for s in (1, -1): p = V((s * bx, min(k[0].y for t in (*EM, *superficie('cuello_c'), *CO) if (k := t.ray_cast(V((s * bx, -.6, zv(303))), V((0, 1, 0))))[0]) - .006, zv(303))); roseta(mira(p, (s * .25, -1, .30)), .029, lambda p, s=s: {'spine_03': .8, 'clavicle_' + ('l' if s > 0 else 'r'): .2})

# --- recogido: ondas que salen de la raya, dos coronas de trenza y los rizos sueltos
PELO = (.066, .028, .013); yo = CR.y + .012  # la oreja
concha('casquete', 'pelo_t', lambda g: ZO + mezcla(mezcla(.066, .022, paso(12, 52, abs(g))), mezcla(-.010, -.068, paso(95, 130, abs(g))), paso(52, 95, abs(g))), .007)
def hebra(l, r, veta=.45, tono=1., punta=False, w=cabeza, lados=9):
    n = len(l); o = tubo('crin_trenza', l, r, 'crin', False, lados, [r * (math.sin(math.pi * mezcla(.12, .88, i / (n - 1))) ** .5 if not punta else (1 - i / (n - 1)) ** .6 + .05) for i in range(n)]); pesar(o, w); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); tono *= random.uniform(.85, 1.12)
    for i, c in enumerate(ca.data): c.color = (*(x * tono * (1 - veta * (i % 2)) * (.72 + .28 * math.sin(math.pi * (i // lados) / n)) for x in PELO), 1)
def trenza_en(C, fuera, W, r, vueltas):
    """Trenza de tres cabos a lo largo de C. Cada paso de un cabo es una hebra abombada, como en la vista."""
    n = 96; P = [V([tramo([p[k] for p in C], i / n) for k in range(3)]) for i in range(n + 1)]; P = suave(P, 6)
    def cabo(k, t): i = min(n - 1, int(t * n)); p = P[i].lerp(P[i + 1], t * n - i); d = (P[min(n, i + 2)] - P[max(0, i - 2)]).normalized(); m = fuera(p); m = (m - d * m.dot(d)).normalized(); lat = d.cross(m); a = 2 * math.pi * (t * vueltas + k / 3); e = .55 + .45 * math.sin(math.pi * mezcla(.10, .90, t)); return p + lat * W * e * math.sin(a) + m * r * .75 * math.sin(2 * a)
    for k in range(3):
        m = vueltas * 2
        for j in range(m): l = [cabo(k, min(1, max(0, (j + q) / m))) for q in [-.12 + 1.24 * i / 9 for i in range(10)]]; hebra(l, r)
def corona_t(top, lado, baja, abre=150, n=25):  # media vuelta por encima de la cabeza, de un lado de la nuca al otro: (y, z) arriba, (x, y, z) al lado y abajo
    r = []
    for i in range(n):
        f = mezcla(-1, 1, i / (n - 1)); a = abs(f) * abre / 90; s = math.copysign(1, f)
        if a <= 1: k = a * math.pi / 2; r.append(V((s * lado[0] * math.sin(k), mezcla(top[0], lado[1], 1 - math.cos(k)), ZO + lado[2] + (top[1] - lado[2]) * math.cos(k))))
        else: k = (a - 1) / (abre / 90 - 1) * math.pi / 2; r.append(V((s * mezcla(lado[0], baja[0], 1 - math.cos(k)), mezcla(lado[1], baja[1], math.sin(k)), ZO + mezcla(lado[2], baja[2], math.sin(k)))))
    return r
cen_t = lambda p: p - V((0, yo + .010, ZO + .030))
trenza_en(corona_t((yo - .028, .124), (CX + .020, yo + .030, .040), (.014, yo + .106, -.048)), cen_t, .0195, .0165, 4)
trenza_en(corona_t((yo + .034, .130), (CX + .012, yo + .072, .034), (.014, yo + .120, -.024)), cen_t, .0195, .0165, 4)
for s in (1, -1):
    for i in range(9):  # ondas de la frente a la trenza, por encima de la sien
        t = i / 8; g0 = math.radians(mezcla(4, 10, t)); f = mezcla(.98, .28, t); l = []
        for k in range(15):
            q = k / 14; a = math.radians(mezcla(3 + 3 * t, mezcla(122, 80, t), q ** .9)); z = mezcla(mezcla(.066, .108, t), mezcla(-.042, .066, t), paso(0, 1, q) ** 1.3) + .009 * math.sin(math.pi * q * 2.4 + .5 * i) * paso(0, .2, q); e = math.sqrt(max(.05, 1 - (max(0, ZO + z - CR.z) / (CZ + .02)) ** 2)); sal = .003 + .016 * math.sin(math.pi * q) * (1 - .5 * t) + .012 * q
            l.append(V((s * (CX * e + sal) * math.sin(a) + s * .002, CR.y - (CY * e + sal * .8) * math.cos(a), ZO + z)))
        hebra(suave(l, 1), .0120 + .0025 * (i % 2))
    for i in range(5):  # rollos que cubren la oreja por arriba y van a la nuca
        z0 = mezcla(.030, -.018, i / 4); l = [V((s * (CX + .010 + .012 * math.sin(math.pi * q)) * math.cos(math.radians(86 * q ** 1.7)), mezcla(yo - .040 + .012 * i, yo + .088, q), ZO + z0 - .046 * q ** 1.2 - .010 * math.sin(math.pi * q * 1.5))) for q in [k / 12 for k in range(13)]]; hebra(l, .0145)
    for x, y, z0, L, r, fase in ((CX + .010, yo - .030, -.020, .110, .0050, 0), (CX + .006, yo - .012, -.050, .085, .0040, 2), (.042, yo + .098, -.070, .075, .0045, 1)):  # rizos sueltos
        hebra([V((s * (x + .007 * math.sin(11 * q + fase) + .006 * q), y + .007 * math.cos(11 * q + fase), ZO + z0 - L * q)) for q in [k / 20 for k in range(21)]], r, punta=True, w=cuello_, lados=5)
for s in (1, -1):  # el centro de atrás, peinado de la raya hacia los lados
    for i in range(11): z = mezcla(.124, -.004, i / 10); hebra([V((s * (.003 + .066 * math.sin(math.pi / 2 * q)), yo + .066 + .038 * math.sin(math.pi * mezcla(.12, .72, i / 10)) - .014 * q * q, ZO + z - mezcla(.095, .036, i / 10) * q ** 1.2)) for q in [k / 9 for k in range(10)]], .0160)
for i in range(15): x = mezcla(-.056, .056, i / 14); hebra([V((x * (.8 + .4 * q), CR.y + CY + mezcla(-.006, .026, q) - 5 * x * x, ZO - .080 + .045 * q)) for q in [k / 8 for k in range(9)]], .0085)

# --- diadema con laurel y roseta, y pendientes de gota
def diadema(u, v, s=0): a = math.radians(mezcla(-98, 98, u)); c = math.cos(a); return V(((CX + .036 + s) * math.sin(a), mezcla(yo + .012, CR.y - CY - .019 - s, max(0, c) ** .8) if c > 0 else yo + .012 - .06 * c, ZO + mezcla(.032, .088, max(0, c) ** .9) + (v - .5) * mezcla(.018, .029, max(0, c))))
chapa('diadema', diadema, B_, cabeza, 64, 4, .002, 0, 1, False, .004); DI = [BVHTree.FromPolygons([v.co.copy() for v in piezas[-1].data.vertices], [tuple(p.vertices) for p in piezas[-1].data.polygons])]
for v in (0, 1): pesar(tubo('diadema_r', [diadema(i / 64, v, .003) for i in range(65)], .0030, O_, False, 6), cabeza)
for s in (1, -1): rama([diadema(.5 + s * x, .5, .002) for x in (.42, .33, .25, .18, .10)], 6, .0185, .0050, DI, cabeza, lambda p: V((0, CR.y, p.z)), 30, .0013, alto=.0025, mat=O_)
roseta(mira(diadema(.5, .5, .005), (0, -1, .22)), .0255, cabeza)
for s in (1, -1):
    c = max((v.co for v in base.vertices if v.co.x * s > 0 and -.045 < v.co.z - ZO < -.028 and abs(v.co.y - yo) < .04), key=lambda p: abs(p.x)); c = V((c.x + s * .003, c.y - .004, ZO - .040)); q = mira(c, (s, -.55, 0)); esfera('arete', c, .0052, O_, cabeza)
    pesar(tubo('arete_a', [c + V((0, .0045 * math.sin(a), -.0095 + .0045 * math.cos(a))) for a in [2 * math.pi * i / 10 for i in range(10)]], .0014, O_, True, 5), cabeza); lat = V((1, .45 * s, 0)).normalized() * .0115; n = V((.45 * s, -1, 0)).normalized(); an = lambda v: math.sin(math.pi * v ** .72) ** .85
    G = lambda u, v, h=0: c + V((0, 0, -.015 - .044 * v)) + lat * (2 * u - 1) * an(v) + n * h; o = rejilla('gota', lambda u, v: G(u, v, .0015 + .0022 * (1 - (2 * u - 1) ** 2) * an(v)), 6, 12, O_); pesar(o, cabeza); pesar(rejilla('gota', lambda u, v: G(u, v, -.0025), 6, 12, O_), cabeza)
    pesar(tubo('gota_r', [G(0, i / 12) for i in range(13)] + [G(1, 1 - i / 12) for i in range(1, 12)], .0024, O_, True, 5), cabeza)
    for i, k in ((i, k) for i in range(4) for k in (-.28, .28)): pesar(tubo('gota_h', [G(.5, .28 + .16 * i, .004), G(.5 + k, .18 + .16 * i, .0040)], .0014, B_, False, 4), cabeza)

# --- espada: pomo gallonado, guarda ovalada con laurel y hoja recta de nervio alto
q = agarre('r'); mano = lambda p: {'hand_r': 1}; tallo(q, 'puno', [(0, -.076), (.0145, -.074), (.0165, -.050), (.0145, -.020), (.0165, .010), (.0145, .035), (.0155, .052), (0, .054)], 'puno_t', 'r', 14)
for z in (-.052, -.028, -.004, .020, .042): tallo(q, 'puno_a', [(.0150, z - .002), (.0172, z), (.0150, z + .002)], 'vaina_t', 'r', 14)
tallo(q, 'cuello_p', [(.013, -.082), (.0205, -.081), (.0205, -.074), (.013, -.073)], O_, 'r', 18)
pesar(rejilla('pomo', lambda u, v: q @ (lambda a, f: V((.0262 * math.sin(f) * (1 - .10 * abs(math.cos(4 * a)) ** 6) * math.cos(a), .0262 * math.sin(f) * (1 - .10 * abs(math.cos(4 * a)) ** 6) * math.sin(a), -.103 - .0225 * math.cos(f))))(2 * math.pi * u, math.pi * v), 48, 10, O_, True), mano); esfera('pomo_b', q @ V((0, 0, -.127)), .0062, O_, mano)
ovalo = lambda a, k=1: V((.046 * k * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), .0205 * k * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)), 0)); PG = ((0, .054), (.92, .054), (1, .058), (.94, .062), (.94, .074), (1, .078), (.92, .082), (0, .082))
pesar(rejilla('guarda', lambda u, v: q @ (ovalo(2 * math.pi * u, PG[round(v * 7)][0]) + V((0, 0, PG[round(v * 7)][1]))), 40, 7, O_, True), mano)
for c in (1, -1):
    roseta(q @ Matrix.Translation((0, c * .0200, .068)) @ Matrix.Rotation(-c * math.pi / 2, 4, 'X'), .0105, mano, 8)
    for s in (1, -1):
        for i in range(3): pesar(tubo('guarda_h', [q @ V((s * (.014 + .009 * i), c * .0205, .068)), q @ V((s * (.022 + .009 * i), c * (.0200 - .003 * i), .068 + .005 * (-1) ** i))], .0016, B_, False, 4), mano)
SH = ((1, 0), (.80, .30), (.34, .22), (.14, .95), (0, 1), (-.14, .95), (-.34, .22), (-.80, .30)); FI = 14
def acero(u, v): k = round(u * 16) % 16; x, y = SH[k] if k < 8 else (lambda p: (-p[0], -p[1]))(SH[k - 8]); an = mezcla(.0310, .0235, v / .78) if v < .78 else .0235 * ((1 - v) / .22) ** .85; return q @ V((an * x + .0002 * x, (.0062 * (1 - .55 * v)) * y * (1 if v < .99 else .2), mezcla(.080, .640, v)))
pesar(rejilla('hoja_e', acero, 16, 18, 'acero_t', True), mano)

# --- vaina pegada a la cadera derecha, de plano y con la punta hacia atrás, con brocal y contera de oro; `envaina` lleva la espada de la mano a su sitio dentro de ella
G0 = V((-.222, -.11, .952)); ab = V((-.09, .36, -.93)).normalized(); xv = V((.15, -1, 0)); xv = (xv - ab * xv.dot(ab)).normalized(); F = Matrix.Translation(G0) @ Matrix((xv, ab.cross(xv), ab)).transposed().to_4x4()
sc['envaina'] = [x for f in F @ q.inverted() for x in f]; sc['vaina'] = [*(F @ V((0, 0, .09))), *ab]; vn = lambda p: {'vaina': 1}
def funda(perfil, mat, nu=28): n = len(perfil) - 1; return pesar(rejilla('funda', lambda u, v: (lambda r, z: F @ V((r * math.cos(2 * math.pi * u), .56 * r * math.sin(2 * math.pi * u), z)))(*perfil[round(v * n)]), nu, n, mat, True), vn)
funda([(.030, .100), (.0395, .086), (.0425, .087), (.0425, .098), (.0390, .101), (.0375, .150), (.0395, .153), (.0395, .160), (.0370, .163), (.0370, .180), (.0395, .183), (.0395, .190), (.034, .192)], O_); teñir(piezas[-1], B_, lambda p: .101 < (F.inverted() @ p).z < .150)
funda([(.0345, .188), (.0335, .300), (.0300, .450), (.0265, .570)], 'vaina_t'); funda([(.0265, .560), (.0300, .562), (.0300, .574), (.0275, .577), (.0220, .630), (.0110, .686), (.0045, .698), (0, .700)], O_); esfera('contera', F @ V((0, 0, .706)), .0088, O_, vn)
for c in (1, -1):  # palmeta del brocal y hojas de la contera
    cara = lambda x, z, r, h=.0015: F @ V((x, c * (.56 * r * math.sqrt(max(0, 1 - (x / r) ** 2)) + h), z))
    for a in (-66, -40, -18, 0, 18, 40, 66): L = .036 - .00016 * abs(a) * 1.4; pesar(tubo('palmeta', [cara(L * t * math.sin(math.radians(a)) * (1 + .25 * t), .146 - L * t * math.cos(math.radians(a)), .0385, .001 + .0015 * math.sin(math.pi * t)) for t in (.1, .4, .7, 1)], .003, O_, False, 6, [.0012, .0026, .0040, .0022]), vn)
    for i in range(4):
        for s in (1, -1): pesar(tubo('hoja_v', [cara(0, .650 - .018 * i, .020), cara(s * .009, .634 - .018 * i, .022)], .002, B_, False, 5, [.0012, .0024]), vn)
    for i in range(4): x = -.027 + .018 * i; pesar(tubo('hoja_v', [cara(x - .006, .1665, .039), cara(x + .006, .1765, .039)], .002, B_, False, 5, [.0010, .0024]), vn)

quitar(cuerpo, lambda p: zv(955) < p.z < zv(420) and por_brazo(p) < -.02 or zv(430) < p.z < zv(345) and por_brazo(p) < -.10 and abs(p.x) < .13 or p.z < zv(1235) or p.z > ZO + .075 and p.y > CR.y - CY + .02)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
