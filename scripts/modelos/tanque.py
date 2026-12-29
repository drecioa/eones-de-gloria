# El Sherman del «Tercer Ejército» de Patton, según las vistas de Diego: casco soldado, torreta de fundición con la escotilla abierta, cañón y cadenas.
# No es de ningún personaje: poderes.ts lo saca durante la habilidad. El origen está a ras de suelo, bajo el centro del casco, y avanza hacia -y.
# Se hornea una sola rueda, un solo bogie y un solo eslabón por lado; orugas.py pone las copias después, para que compartan textura.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(8)
from formas import *
from mathutils.bvhtree import BVHTree
from mathutils import noise
sen, cos, pi = math.sin, math.cos, math.pi
OXIDO = (.24, .085, .028)
material('oliva_t', 'cuero', (.050, .047, .020), (.108, .100, .045), rug=(.52, .74), oxido=OXIDO); material('fundicion', 'cuero', (.050, .047, .020), (.108, .100, .045), rug=(.52, .74), rugoso=1); material('chapa_t', 'cuero', (.052, .046, .021), (.110, .096, .045), rug=(.52, .74), oxido=OXIDO, mas=1)
material('cadena_t', 'metal', (.115, .098, .086), (.40, .36, .325)); material('goma', 'cuero', (.012, .012, .013), (.040, .039, .038)); material('estrella_t', 'cuero', (.46, .41, .31), (.78, .73, .60), rug=(.6, .8), oxido=(.30, .22, .12))
material('madera_t', 'madera', (.16, .075, .030), (.40, .215, .095)); material('hierro_t', 'metal', (.060, .055, .052), (.20, .19, .18)); material('vidrio_t', 'laca', (.010, .018, .028), (.030, .050, .072), rugosidad=.18); material('faro', 'laca', (.42, .43, .42), (.80, .82, .80), rugosidad=.2); material('piloto', 'laca', (.12, .004, .004), (.36, .012, .010), rugosidad=.25); material('hondo', 'laca', (.006, .006, .005), (.014, .014, .011), rugosidad=.9)
S = .0031  # metros por píxel de la vista de perfil: 1620 de largo son 5 m
P = lambda x, y, X=0: V((X, (x - 1000) * S, (850 - y) * S))  # píxel del perfil y separación del centro en metros
F = .856 * S  # y por píxel de la vista de frente

# --- huesos. Los de ruedas y torreta apuntan a su eje, para que el juego los gire sin más
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig)
XR = 385 * F; GIRO = P(930, 320); BOCA = P(85, 230); CUNA = P(700, 230); RUEDAS = [(445, 740), (653, 740), (822, 740), (1030, 740), (1203, 740), (1410, 740)]; PINON, LOCO = (270, 645), (1592, 638)
HU = {'tanque': (V((0, 0, 0)), V((0, 0, 1)), None), 'casco': (P(1000, 560), V((1, 0, 0)), 'tanque'), 'torreta': (GIRO, V((0, 0, 1)), 'casco'), 'canon': (CUNA, V((0, -1, 0)), 'torreta'), 'boca': (BOCA, V((0, -1, 0)), 'canon'), 'puesto': (P(1010, 95) - V((0, 0, 1.20)), V((0, 0, 1)), 'torreta')}
for l, s in (('l', 1), ('r', -1)):
    HU |= {f'{n}_{l}': (P(*c, s * XR), V((1, 0, 0)), 'tanque') for n, c in [*((f'rueda{i + 1}', c) for i, c in enumerate(RUEDAS)), ('pinon', PINON), ('loco', LOCO)]}
    HU |= {f'bogie{i + 1}_{l}': (P(550 + 377 * i, 620, s * XR), V((1, 0, 0)), 'tanque') for i in range(3)}
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, (c, d, pa) in HU.items(): b = rig.data.edit_bones.new(n); b.head = c; b.tail = c + d * .15; b.roll = 0; b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
en = lambda n: (lambda p: {n: 1})
CA, TO, CN = en('casco'), en('torreta'), en('canon')
def malla(nombre, vs, fs, mat, w, bisel=0, tramos=2, corta=0, liso=False):
    bm = bmesh.new(); v = [bm.verts.new(p) for p in vs]; [bm.faces.new([v[i] for i in f]) for f in fs]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bisel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .25], offset=bisel, segments=tramos, affect='EDGES')
    o = objeto(nombre, bm, mat, liso); pesar(o, w); return o
def caja(nombre, eje, medidas, mat, w, bisel=.006, tramos=1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*medidas, 1)))
    if bisel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=tramos, affect='EDGES')
    bm.transform(eje); return pesar(objeto(nombre, bm, mat, False), w)
def extruye(nombre, C, eje, g, mat, w, bisel=.004):
    """Contorno plano [(x, y)] con grueso g, en el plano de eje."""
    n = len(C); return malla(nombre, [eje @ V((x, y, h)) for h in (0, g) for x, y in C], [list(range(n)), list(range(n, 2 * n)), *[(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], mat, w, bisel, 1)
def tapon(p, n, r, h, mat, w, seg=16, canto=.006): return pesar(torno('tapon', [(0, h), (r - canto, h), (r, h - canto), (r, -.01)], seg, mat, mira(p, n)), w)
def perno(p, n, w, r=.012, mat='oliva_t'): return pesar(torno('perno', [(0, r * .7), (r * .7, r * .55), (r, 0)], 7, mat, mira(p, n)), w)
def asa(p, n, t, r, w, g=.0135, mat='oliva_t'):
    """Argolla de izar, soldada sobre su placa. t: hacia dónde se abre."""
    n = n.normalized(); t = (t - n * t.dot(n)).normalized(); pesar(tubo('asa', [p + t * r * math.sin(a) * 1.0 + n * (r * .75 - r * math.cos(a)) for a in [mezcla(.75, 2 * pi - .75, i / 14) for i in range(15)]], g, mat, False, 8), w); tapon(p, n, r * 1.25, .010, mat, w, 14)
def soldadura(pts, r=.011, w=CA, mat='oliva_t'):
    L = [pts[0]]
    for a, b in zip(pts, pts[1:]): k = max(2, round((b - a).length / .045)); L += [a.lerp(b, i / k) for i in range(1, k + 1)]
    pesar(tubo('soldadura', L, r, mat, False, 6, [r * (1 + .35 * (i % 2) + random.uniform(-.15, .2)) for i in range(len(L))]), w)
def estrella(cae, R, w, n=5):
    """Estrella pintada: cae(x, y) lleva un punto de su plano a la chapa."""
    bm = bmesh.new(); pt = lambda i: (lambda a, r: (r * sen(a), r * cos(a)))(i * pi / 5, R if i % 2 == 0 else R * .40)
    for i in range(10):
        a, b = pt(i), pt(i + 1); g = {(j, k): bm.verts.new(cae(*[(a[m] * (j - k) + b[m] * k) / n for m in (0, 1)])) for j in range(n + 1) for k in range(j + 1)}
        for j in range(n):
            for k in range(j + 1):
                bm.faces.new((g[j, k], g[j + 1, k], g[j + 1, k + 1]))
                if k < j: bm.faces.new((g[j, k], g[j + 1, k + 1], g[j, k + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); f = sum((f.normal for f in bm.faces), V()); c = sum((v.co for v in bm.verts), V()) / len(bm.verts) - P(930, 420)
    if f.dot(c) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return pesar(objeto('estrella', bm, 'estrella_t'), w)

# --- casco: chapas planas soldadas
HB, HT, HI = 442 * F, 386 * F, 262 * F  # media anchura abajo, arriba y de la panza entre cadenas
med = {'A1': (215, 490, HI), 'A2': (438, 490, HB), 'B1': (455, 324, HI * 1.02), 'B2': (600, 340, HT), 'C1': (1235, 322, HI), 'C2': (1010, 346, HT), 'D1': (1555, 332, HI), 'D2': (1290, 376, HT), 'E1': (1600, 386, HI), 'E2': (1625, 392, HT * .98), 'G1': (1690, 490, HI), 'G2': (1690, 490, HB)}
N_ = list(med); vs = [P(x, y, s * X) for s in (1, -1) for x, y, X in med.values()]; I = lambda n, s: N_.index(n) + (0 if s > 0 else len(N_)); fs = []
for a, b in (('A1', 'B1'), ('B1', 'C1'), ('C1', 'D1'), ('D1', 'E1'), ('E1', 'G1'), ('G1', 'A1')): fs.append((I(a, 1), I(b, 1), I(b, -1), I(a, -1)))
for s in (1, -1): fs += [[I(n, s) for n in q] for q in (('A1', 'A2', 'B2', 'B1'), ('A2', 'G2', 'E2', 'D2', 'C2', 'B2'), ('B1', 'B2', 'C2', 'C1'), ('C1', 'C2', 'D2', 'D1'), ('D1', 'D2', 'E2', 'E1'), ('E1', 'E2', 'G2', 'G1'), ('A1', 'G1', 'G2', 'A2'))]
o = malla('casco', vs, fs, 'oliva_t', CA, .014, 2)
m = o.modifiers.new('s', 'TRIANGULATE'); activar(o); bpy.ops.object.modifier_apply(modifier='s')
CC = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); v3 = lambda n, s=1: P(med[n][0], med[n][1], s * med[n][2])
for s in (1, -1): soldadura([v3('A2', s), v3('B2', s), v3('C2', s), v3('D2', s), v3('E2', s)]); soldadura([v3('E2', s), v3('G2', s)])
soldadura([v3('B1', 1), v3('B1', -1)], .008); soldadura([v3('E1', -1), v3('E1', 1)], .008); soldadura([P(207, 492, s * HI) for s in (-1, 1)], .013)
PAN = [(207, 484), (150, 512), (112, 556), (102, 610), (118, 665), (170, 712), (260, 742), (400, 750), (900, 750), (1450, 750), (1560, 730), (1630, 680), (1672, 600), (1692, 490)]
pesar(rejilla('panza', lambda u, v: (lambda q, w: P(q[0], q[1], HI * w))((lambda k, i: (mezcla(PAN[i][0], PAN[i + 1][0], k - i), mezcla(PAN[i][1], PAN[i + 1][1], k - i)))(k := min(.9999, u) * 13, int(k)), 2 * v - 1), 39, 6, 'fundicion'), CA)
for s in (1, -1): malla('costado', [P(x, y, s * HI) for x, y in PAN], [list(range(len(PAN)))], 'oliva_t', CA)
for s in (1, -1):  # guardabarros, con su faldilla y su borde
    G = [(150, 566), (172, 536), (212, 512), (270, 498), (350, 492), (440, 489)]
    g = lambda u, v, m=0: (lambda k, i: P(mezcla(G[i][0], G[i + 1][0], k - i), mezcla(G[i][1], G[i + 1][1], k - i) - m, s * mezcla(HI - .01, HB + .022, v)))(k := min(.9999, u) * 5, int(k))
    o = rejilla('guarda', g, 20, 4, 'chapa_t'); grosor(o, .010); pesar(o, CA); pesar(tubo('guarda_r', [g(0, i / 6) for i in range(7)] + [g(i / 16, 1) for i in range(1, 17)], .0085, 'chapa_t', False, 6), CA)
    caja('faldilla', Matrix.Translation(P(1072, 499, s * (HB + .008))), (.030, 1268 * S, .052), 'chapa_t', CA, .006); [perno(P(x, 499, s * (HB + .022)), V((s, 0, 0)), CA, .009) for x in range(480, 1700, 95)]
    T = [(1560, 496), (1690, 500), (1722, 524), (1738, 560)]; g2 = lambda u, v: (lambda k, i: P(mezcla(T[i][0], T[i + 1][0], k - i), mezcla(T[i][1], T[i + 1][1], k - i), s * mezcla(HI, HB + .022, v)))(k := min(.9999, u) * 3, int(k)); o = rejilla('guarda_t', g2, 9, 3, 'chapa_t'); grosor(o, .010); pesar(o, CA)

# faros con su jaula, ametralladora de proa, mirilla, escotillas y argollas
NG = (v3('B1') - v3('A1')).cross(V((1, 0, 0))).normalized(); NG = NG if NG.y < 0 else -NG; gla = lambda X, y, h=0: P(mezcla(215, 455, (490 - y) / 166), y, X) + NG * h  # punto del glacis
for s in (1, -1):
    c = P(285, 420, s * 330 * F); d = V((0, -1, 0)); pesar(torno('faro', [(0, -.085), (.030, -.080), (.062, -.040), (.076, 0), (.080, .012), (.074, .020)], 18, 'oliva_t', mira(c, d)), CA); pesar(torno('cristal', [(.075, .010), (.050, .022), (0, .028)], 18, 'faro', mira(c, d)), CA)
    pesar(tubo('pie', [c + V((0, .03, -.07)), P(300, 478, s * 330 * F)], .018, 'oliva_t', False, 8), CA)
    for dy in (-.055, .075): pesar(tubo('jaula', [c + V((-.095, dy, -.20)), c + V((-.095, dy, .02)), c + V((-.062, dy, .095)), c + V((0, dy, .118)), c + V((.062, dy, .095)), c + V((.095, dy, .02)), c + V((.095, dy, -.20))], .0095, 'oliva_t', False, 6), CA)
    for dx, dz in ((-.095, -.10), (.095, -.10), (0, .118)): pesar(tubo('jaula_b', [c + V((dx, -.055, dz)), c + V((dx, .075, dz))], .0085, 'oliva_t', False, 6), CA)
    caja('jaula_p', Matrix.Translation(c + V((0, .01, -.20))), (.26, .17, .016), 'chapa_t', CA, .004)
    asa(gla(s * 240 * F, 474), NG, V((0, 0, 1)), .036, CA, .011); asa(P(480, 326, s * 330 * F), V((0, 0, 1)), V((0, 1, 0)), .042, CA, .012)
    p = P(575, 324, s * 190 * F); extruye('escotilla', [(-.17, -.12), (-.10, -.17), (.10, -.17), (.17, -.12), (.17, .13), (.13, .17), (-.13, .17), (-.17, .13)], Matrix.Translation(p), .022, 'oliva_t', CA, .006); extruye('escotilla_t', [(-.12, -.09), (-.07, -.125), (.07, -.125), (.12, -.09), (.12, .10), (.09, .125), (-.09, .125), (-.12, .10)], Matrix.Translation(p + V((0, 0, .02))), .024, 'oliva_t', CA, .006)
    for x in (-.07, .07): caja('bisagra', Matrix.Translation(p + V((x, .135, .036))), (.036, .06, .024), 'oliva_t', CA, .004)
    # grillete delantero y trasero
    for x, y, d in ((104, 600, V((0, -1, 0))), (1688, 610, V((0, 1, 0)))):
        q = P(x, y, s * 165 * F); caja('oreja', Matrix.Translation(q + d * .02), (.034, .09, .10), 'oliva_t', CA, .006); pesar(tubo('grillete_p', [q + d * .045 + V((-.065, 0, 0)), q + d * .045 + V((.065, 0, 0))], .017, 'oliva_t', False, 10), CA)
        pesar(tubo('grillete', [q + d * (.050 + .012 * sen(pi * t)) + V((-.060 * cos(pi * t) * (1 + .45 * sen(pi * t) ** 2), 0, -.155 * sen(pi * t) ** .8)) for t in [i / 14 for i in range(15)]], .0155, 'oliva_t', False, 8), CA)
    # herramientas en el costado: pala y pico
    lat = lambda x, y, h=.03: P(x, y, s * (mezcla(HB, HT, (490 - y) / 150) + h)); pesar(tubo('mango', [lat(850, 449), lat(1140, 448)], .0125, 'madera_t', False, 8), CA); pesar(tubo('mango', [lat(840, 424), lat(1145, 408)], .0115, 'hierro_t', False, 8), CA)
    for x, a, b in ((886, 452, 416), (1078, 452, 408)): caja('grapa', Matrix.Translation((lat(x, (a + b) / 2, .022))), (.045, .030, .17), 'oliva_t', CA, .005)
    E = Matrix(((0, 0, s, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); extruye('hoja_p', [(-.10, -.055), (.06, -.080), (.085, -.02), (.085, .04), (.05, .080), (-.03, .080), (-.09, .045), (-.115, -.01)], Matrix.Translation(lat(822, 434, .018)) @ E, .012, 'hierro_t', CA, .003); caja('cabeza_p', Matrix.Translation(lat(1146, 415, .025)), (.028, .05, .13), 'hierro_t', CA, .008); caja('cabeza_p', Matrix.Translation(lat(1146, 450, .025)), (.028, .06, .07), 'hierro_t', CA, .008)
    soldadura([lat(1352, 378, 0), lat(1352, 488, 0)], .007); [perno(lat(x, y, .002), V((s, 0, .3)), CA, .010) for x, y in ((553, 440), (1350, 408), (1350, 440), (1500, 420))]
    # piloto rojo, argollas y tapas de popa
    q = P(1674, 440, s * 338 * F); tapon(q - V((0, .03, 0)), V((0, 1, .2)), .062, .055, 'oliva_t', CA, 16); pesar(torno('piloto', [(.044, .050), (.030, .064), (0, .068)], 14, 'piloto', mira(q - V((0, .03, 0)), V((0, 1, .2)))), CA); pesar(tubo('piloto_j', [q + V((-.066, .03, -.08)), q + V((-.066, .035, .03)), q + V((0, .03, .078)), q + V((.066, .035, .03)), q + V((.066, .03, -.08))], .0085, 'oliva_t', False, 6), CA)
    asa(P(1612, 366, s * 300 * F), V((0, .4, 1)), V((1, 0, 0)), .048, CA); asa(P(1240, 352, s * 345 * F), V((s * .2, 0, 1)), V((0, 1, 0)), .036, CA, .011); tapon(P(1180, 340, s * 330 * F), V((s * .15, 0, 1)), .060, .030, 'oliva_t', CA)
    pesar(rejilla('panel', lambda u, v: P(mezcla(1330, 1520, u), 338 + 12 * v, s * mezcla(215, 330, v) * F) + V((0, 0, .012 * min(1, 8 * min(u, 1 - u, v, 1 - v)))), 8, 6, 'oliva_t'), CA)
c = gla(-198 * F, 408); tapon(c, NG, .160, .018, 'fundicion', CA, 24); pesar(torno('rotula', [(.13, .012), (.115, .055), (.075, .095), (.040, .112), (.038, .150), (.022, .155)], 20, 'fundicion', mira(c, NG * .75 + V((0, -.5, 0)))), CA); d = V((0, -1, .02)); a = c + NG * .10; pesar(tubo('ametralladora', [a, a + d * .22], .014, 'hierro_t', False, 8), CA); pesar(tubo('ametralladora', [a, a + d * .13], .022, 'hierro_t', False, 8), CA)
MG = Matrix((V((1, 0, 0)), NG.cross(V((1, 0, 0))), NG)).transposed().to_4x4(); MG.translation = gla(178 * F, 398); caja('mirilla', MG, (.29, .15, .036), 'oliva_t', CA, .008); caja('mirilla_a', MG @ Matrix.Translation((0, .012, .030)), (.22, .095, .050), 'oliva_t', CA, .008); caja('mirilla_v', MG @ Matrix.Translation((0, .006, .036)), (.170, .058, .050), 'vidrio_t', CA, .003)
[perno(MG @ V((x, y, .018)), NG, CA, .009) for x in (-.13, .13) for y in (-.06, .06)]
estrella(lambda x, y: gla(0, 412) + V((1, 0, 0)) * x + (MG.to_3x3() @ V((0, 1, 0))) * y * (1 if (MG.to_3x3() @ V((0, 1, 0))).z > 0 else -1) + NG * .004, .285, CA)
# parrillas del motor, tapa y herramientas de popa
caja('marco_m', Matrix.Translation(P(1420, 329)), (1.02, .62, .030), 'oliva_t', CA, .008); caja('fondo_m', Matrix.Translation(P(1420, 326)), (.94, .54, .026), 'hondo', CA, 0)
for i in range(17): caja('lama', Matrix.Translation(P(1420, 325.5) + V((0, -.255 + .032 * i, .010))) @ Matrix.Rotation(.6, 4, 'X'), (.94, .020, .006), 'fundicion', CA, 0)
for x in (-.48, 0, .48): caja('larguero', Matrix.Translation(P(1420, 322, x)), (.030, .58, .026), 'oliva_t', CA, .005)
caja('respiradero', Matrix.Translation(P(1475, 312, -250 * F)), (.19, .19, .085), 'oliva_t', CA, .014)
zp = lambda X, y, h=.03: P(mezcla(1600, 1690, (y - 386) / 104) , y, X) + V((0, h, .01)); pesar(tubo('hacha_m', [zp(-.50, 425), zp(-.10, 425)], .0125, 'madera_t', False, 8), CA); pesar(tubo('pala_m', [zp(.12, 440), zp(.42, 440)], .0125, 'madera_t', False, 8), CA)
EP = lambda X, y: Matrix.Translation(zp(X, y, .022)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); extruye('hacha', [(-.03, .09), (.03, .09), (.035, -.02), (.06, -.13), (-.075, -.13), (-.035, -.02)], EP(-.50, 432), .014, 'hierro_t', CA, .003); extruye('pala', [(-.06, .075), (.06, .085), (.13, .05), (.155, 0), (.13, -.05), (.06, -.085), (-.06, -.075)], EP(.46, 440), .012, 'hierro_t', CA, .003)
for X, y in ((-.36, 425), (-.16, 425), (.16, 440), (.34, 440)): caja('grapa', Matrix.Translation(zp(X, y, .02)), (.026, .05, .14), 'oliva_t', CA, .005)
caja('enganche', Matrix.Translation(P(1694, 640)), (.24, .06, .15), 'oliva_t', CA, .010); pesar(tubo('gancho', [P(1700, 632), P(1735, 632), P(1742, 652), P(1728, 668)], .026, 'hierro_t', False, 8), CA); [perno(P(1704, y, x), V((0, 1, 0)), CA, .012) for x in (-.09, .09) for y in (624, 656)]
for i in range(-3, 4): perno(P(140, 520, i * .22) , V((0, -.8, .6)), CA, .012)

# --- torreta de fundición, redonda y con la frente plana
PT = [(0, 108), (.40, 108), (.60, 111), (.72, 120), (.82, 138), (.900, 172), (.950, 220), (.985, 280), (1, 320)]; RT = 290 * S
def torre(u, v, m=0):
    a = 2 * pi * u; k = v * (len(PT) - 1); i = min(len(PT) - 2, int(k)); r, y = mezcla(PT[i][0], PT[i + 1][0], k - i), mezcla(PT[i][1], PT[i + 1][1], k - i); d = V((sen(a), -cos(a), 0)); fr = max(0, cos(a)) ** 6
    r = r * RT * (1 + .035 * fr * paso(.6, 1, r)) + m; q = d * r; q.y = max(q.y, -RT * 1.0); return P(930, y) + q + d * .007 * noise.noise(V((d.x * 5, d.y * 5, y * .025)))
o = rejilla('torreta', torre, 64, 32, 'fundicion', True); pesar(o, TO); CT = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); pesar(torno('collar', [(RT * 1.0, -.03), (RT * 1.045, -.03), (RT * 1.045, .014), (RT * 1.03, .022), (RT * .98, .022)], 56, 'oliva_t', Matrix.Translation(P(930, 322))), CA)
def cae_t(a, y, h=0): d = V((sen(a), -cos(a), 0)); r = CT.ray_cast(P(930, y) + d * 2, -d); n = r[1] if r[1].dot(d) > 0 else -r[1]; return r[0] + n * h, n
for s in (1, -1): estrella(lambda x, y: cae_t(s * math.radians(101) + x / (RT * .95), 226 - y / S, .0045)[0], .235, TO)
# escudo del cañón
FR = lambda X, y, h: V((X, P(930, 0).y - RT * 1.0 - h, (850 - y) * S)); caja('placa_e', Matrix.Translation(FR(0, 226, -.02)), (.70, .10, .47), 'fundicion', TO, .035, 2); [perno(FR(x, y, .032), V((0, -1, 0)), TO, .013) for x in (-.31, .31) for y in (160, 226, 292)]
def mante(u, v):  # tambor que abraza la cuna, más hondo por el centro
    t = 2 * v - 1; X = 2 * u - 1; pr = .20 * (1 - abs(t) ** 2.6) * (1 - .30 * abs(X) ** 5) + .012; return FR(X * .315, 226 + t * 66, .02 + pr)
pesar(rejilla('mantelete', mante, 16, 14, 'fundicion'), CN)
for s in (1, -1): malla('mante_l', [mante((1 + s) / 2, i / 14) for i in range(15)] + [FR(s * .315, 292, -.03), FR(s * .315, 160, -.03)], [list(range(17))], 'fundicion', CN); perno(mante(.5 + s * .34, .28), V((0, -1, .4)), CN, .020)
eje = mira(P(700, 230), V((0, -1, 0))); L = lambda x: (700 - x) * S
pesar(torno('canon', [(.20, L(690)), (.185, L(640)), (.150, L(622)), (.128, L(612)), (.128, L(578)), (.112, L(566)), (.088, L(562)), (.079, L(540)), (.062, L(145)), (.062, L(134)), (.069, L(131)), (.069, L(90)), (.064, L(85)), (.044, L(85)), (.042, L(100)), (.042, L(150))], 28, 'fundicion', eje), CN); pesar(torno('anima', [(.043, L(125)), (0, L(126))], 16, 'hondo', eje), CN)
caja('visor', Matrix.Translation(P(722, 133)), (.075, .10, .085), 'oliva_t', TO, .010); caja('visor_v', Matrix.Translation(P(707, 131)), (.045, .012, .048), 'vidrio_t', TO, .002)
# escotilla abierta: brocal, tapa vuelta hacia atrás y mirillas alrededor
CE = P(1010, 104); pesar(torno('brocal', [(.335, -.10), (.335, .030), (.345, .040), (.375, .042), (.388, .034), (.392, .018), (.420, .012), (.436, .004), (.440, -.03)], 40, 'oliva_t', Matrix.Translation(CE)), TO); pesar(torno('pozo', [(.336, .02), (.336, -.30), (0, -.30)], 24, 'hondo', Matrix.Translation(CE)), TO); [perno(CE + V((.412 * sen(a), .412 * cos(a), .012)), V((0, 0, 1)), TO, .010) for a in [i * pi / 8 for i in range(16)]]
for a in (-1.15, -.55, .55, 1.15): d = V((sen(a), -cos(a), 0)); M = Matrix.Translation(CE + d * .435 + V((0, 0, .002))) @ Matrix.Rotation(a, 4, 'Z'); caja('mirilla_t', M, (.15, .060, .060), 'oliva_t', TO, .010); caja('mirilla_c', M @ Matrix.Translation((0, -.028, .004)), (.105, .010, .034), 'vidrio_t', TO, .002)
MT = Matrix.Translation(CE + V((0, .405, .05))) @ Matrix.Rotation(math.radians(-104), 4, 'X') @ Matrix.Translation((0, -.345, 0)); pesar(torno('tapa', [(0, -.055), (.10, -.050), (.24, -.030), (.325, -.004), (.342, .008), (.342, .020), (.318, .022), (.300, .006), (.285, -.004), (.10, -.018), (0, -.020)], 36, 'oliva_t', MT), TO); pesar(tubo('tapa_n', [MT @ V((.20 * cos(a), .20 * sen(a), -.008)) for a in [i * pi / 12 for i in range(24)]], .011, 'oliva_t', True, 6), TO)
pesar(tubo('tapa_a', [MT @ V((-.07, -.02, .00)), MT @ V((-.07, -.02, .045)), MT @ V((.07, -.02, .045)), MT @ V((.07, -.02, .00))], .012, 'oliva_t', False, 6), TO); [caja('tapa_b', MT @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, .27, .012)), (.05, .10, .022), 'oliva_t', TO, .005) for a in (.8, 2.4, 3.9, 5.5)]
for x in (-.10, .10): caja('gozne', Matrix.Translation(CE + V((x, .400, .030))), (.055, .10, .075), 'oliva_t', TO, .010)
c = P(800, 112, .42); tapon(c, V((.12, -.1, 1)), .15, .022, 'oliva_t', TO, 22); tapon(c + V((0, 0, .02)), V((.12, -.1, 1)), .115, .024, 'oliva_t', TO, 20); [caja('gozne', Matrix.Translation(c + V((0, y, .040))), (.055, .055, .024), 'oliva_t', TO, .005) for y in (-.125, .125)]
c = P(850, 112, -.40); tapon(c, V((-.1, 0, 1)), .072, .02, 'oliva_t', TO); tapon(c + V((0, 0, .015)), V((-.1, 0, 1)), .042, .042, 'oliva_t', TO, 12)
for a, y in ((38, 148), (-38, 148), (62, 116), (-62, 116), (142, 130), (-142, 130)): p, n = cae_t(math.radians(a), y); asa(p, V((n.x * .5, n.y * .5, 1)), V((sen(math.radians(a)), -cos(math.radians(a)), 0)), .052, TO)
YB = P(1212, 0).y; caja('trampilla_m', Matrix.Translation(V((0, YB - .045, (850 - 228) * S))), (.56, .13, .42), 'fundicion', TO, .040, 2); caja('trampilla', Matrix.Translation(V((0, YB + .045, (850 - 226) * S))), (.46, .14, .34), 'oliva_t', TO, .035, 2); [caja('trampilla_g', Matrix.Translation(V((s * .235, YB + .085, (850 - y) * S))), (.10, .05, .055), 'oliva_t', TO, .008) for s in (1, -1) for y in (226,)]
[perno(V((x, YB + .114, (850 - y) * S)), V((0, 1, 0)), TO, .013) for x in (-.17, .17) for y in (184, 270)]; caja('trampilla_c', Matrix.Translation(V((0, YB + .11, (850 - 276) * S))), (.06, .03, .06), 'oliva_t', TO, .006)

# --- tren de rodaje: una pieza de cada por lado
XE = .245  # medio ancho útil de la cadena
def rueda(c, R, w, s, llanta, radios=5):
    e = Matrix.Translation(c) @ Matrix.Rotation(s * pi / 2, 4, 'Y'); g = lambda n, pf, mat, seg=36: pesar(torno(n, pf, seg, mat, e), w); a = .105
    if llanta: g('goma', [(R * .84, -a), (R * .97, -a), (R, -a + .014), (R, a - .014), (R * .97, a), (R * .84, a)], 'goma')
    q = .845 if llanta else 1.; g('llanta', [(R * q, -a * .9), (R * q, a * 1.02), (R * q * .94, a * 1.02), (R * q * .90, a * .62), (R * q * .60, a * .46), (R * q * .38, a * .80), (R * .20, a * 1.0), (R * .17, a * 1.35), (R * .10, a * 1.42), (0, a * 1.42)], 'oliva_t')
    for i in range(radios): k = 2 * pi * i / radios; pesar(tubo('radio', [e @ V((R * r * cos(k), R * r * sen(k), a * h)) for r, h in ((.22, .84), (.42, .66), (.62, .52), (.80 * q / .845 * .97, .60))], .014, 'oliva_t', False, 6, [.022, .016, .013, .012]), w)
    for i in range(6): k = 2 * pi * i / 6 + .3; perno(e @ V((R * .285 * cos(k), R * .285 * sen(k), a * .93)), e.to_3x3() @ V((0, 0, 1)), w, .012)
copias = []
for l, s in (('l', 1), ('r', -1)):
    rueda(P(*RUEDAS[0], s * XR), 88 * S, en('rueda1_' + l), s, True); copias += [(f'rueda1_{l}', f'rueda{i + 1}_{l}', [*(P(*RUEDAS[i]) - P(*RUEDAS[0]))]) for i in range(1, 6)]
    rueda(P(*LOCO, s * XR), 88 * S, en('loco_' + l), s, False, 6)
    e = Matrix.Translation(P(*PINON, s * XR)) @ Matrix.Rotation(s * pi / 2, 4, 'Y'); w = en('pinon_' + l); RP = 97 * S; ND = 13  # rueda dentada
    for h in (-.13, .10): extruye('corona', [(RP * r * cos(a), RP * r * sen(a)) for i in range(ND) for r, a in [(k_, 2 * pi * (i + t) / ND) for t, k_ in ((-.30, .78), (-.12, .98), (.12, .98), (.30, .78))]], e @ Matrix.Translation((0, 0, h)), .030, 'oliva_t', w, .004)
    pesar(torno('cubo', [(RP * .74, -.12), (RP * .74, .12), (RP * .60, .125), (RP * .54, .100), (RP * .36, .100), (RP * .32, .150), (RP * .20, .160), (RP * .16, .140), (0, .140)], 30, 'oliva_t', e), w)
    for i in range(9): k = 2 * pi * i / 9; perno(e @ V((RP * .46 * cos(k), RP * .46 * sen(k), .100)), V((s, 0, 0)), w, .017); perno(e @ V((RP * .68 * cos(k + .3), RP * .68 * sen(k + .3), .128)), V((s, 0, 0)), w, .011)
    # bogie: cabezal, brazos en uve, muelle y rodillo de retorno
    w = en('bogie1_' + l); X = lambda h: s * (XR + h); H0 = .155
    malla('cabezal', [P(x, y, X(h)) for h in (-.06, H0) for x, y in ((475, 582), (497, 572), (610, 572), (628, 588), (590, 640), (578, 735), (522, 735), (510, 640))], [list(range(8)), list(range(8, 16)), *[(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]], 'fundicion', w, .012, 1)
    for x in (532, 550, 568): pesar(tubo('nervio', [P(x, 590, X(H0)), P(x, 690, X(H0))], .011, 'fundicion', False, 6), w)
    caja('base', Matrix.Translation(P(550, 712, X(H0))), (.040, 66 * S, 40 * S), 'oliva_t', w, .008); [perno(P(x, y, X(H0 + .02)), V((s, 0, 0)), w, .010) for x in (528, 572) for y in (700, 724)]
    for d in (1, -1):
        malla('brazo', [P(550 + d * x, y, X(h)) for h in (.112, .150) for x, y in ((14, 672), (40, 662), (110, 722), (122, 740), (108, 757), (88, 752), (26, 718))], [list(range(7)), list(range(7, 14)), *[(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)]], 'oliva_t', w, .007, 1); tapon(P(550 + d * 104, 738, X(.14)), V((s, 0, 0)), .052, .045, 'oliva_t', w, 14); tapon(P(550 + d * 104, 738, X(.18)), V((s, 0, 0)), .026, .020, 'oliva_t', w, 10)
    pesar(tubo('muelle', [P(498, mezcla(605, 668, t / 40), X(.06)) + V((.045 * cos(t * .95), .045 * sen(t * .95), 0)) for t in range(41)], .012, 'hierro_t', False, 6), w)
    malla('brazo_r', [P(x, y, X(h)) for h in (.08, .13) for x, y in ((600, 576), (650, 566), (656, 590), (612, 606))], [(0, 1, 2, 3), (4, 5, 6, 7), *[(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]], 'oliva_t', w, .006, 1); pesar(torno('rodillo', [(0, -.10), (.074, -.10), (.078, -.09), (.078, .15), (.070, .16), (.040, .16), (.036, .185), (0, .185)], 20, 'oliva_t', Matrix.Translation(P(645, 578, X(0))) @ Matrix.Rotation(s * pi / 2, 4, 'Y')), w)
    copias += [(f'bogie1_{l}', f'bogie{i + 1}_{l}', [0, 377 * i * S, 0]) for i in (1, 2)]

# --- cadena: el contorno que abraza las ruedas, repartido en eslabones iguales
from mathutils.geometry import convex_hull_2d
CI = [V(((x + r * cos(a)), (y + r * sen(a)))) for (x, y), r in ((PINON, 104), (LOCO, 99), (RUEDAS[0], 95), (RUEDAS[-1], 95)) for a in [2 * pi * k / 120 for k in range(120)]]; hull = [CI[i] for i in convex_hull_2d(CI)]
if sum(a.x * b.y - b.x * a.y for a, b in zip(hull, hull[1:] + hull[:1])) < 0: hull = hull[::-1]
tr = [(b - a).length for a, b in zip(hull, hull[1:] + hull[:1])]; LT = sum(tr); NE = 72; PASO = LT / NE
def sitio(d):
    d %= LT; i = 0
    while d > tr[i]: d -= tr[i]; i = (i + 1) % len(tr)
    return hull[i].lerp(hull[(i + 1) % len(hull)], d / tr[i])
def eslabon(k, s):
    """Marco del eslabón k: x a lo ancho, y a lo largo de la cadena, z hacia fuera."""
    a, b = sitio((k - .5) * PASO), sitio((k + .5) * PASO); a, b = P(a.x, a.y, s * XR), P(b.x, b.y, s * XR); y = (b - a).normalized(); x = V((1, 0, 0)); M = Matrix((x, y, x.cross(y))).transposed().to_4x4(); c = P(930, 690, s * XR); m = (a + b) / 2
    if M.to_3x3().col[2].dot(m - c) < 0: M = Matrix((-x, y, (-x).cross(y))).transposed().to_4x4()
    M.translation = m; return M
k0 = min(range(NE), key=lambda k: (eslabon(k, 1).translation - P(175, 700, XR)).length)  # se hornea uno de proa, bien a la vista
for l, s in (('l', 1), ('r', -1)):
    M = eslabon(k0, s); w = en(f'esl0_{l}'); a = PASO * S
    caja('taco', M @ Matrix.Translation((0, 0, .012)), (XE * 1.42, a * .80, .040), 'cadena_t', w, .009); caja('taco_b', M @ Matrix.Translation((0, 0, -.012)), (XE * 1.60, a * .46, .022), 'cadena_t', w, 0)
    for x in (-1, 1): caja('conector', M @ Matrix.Translation((x * XE * .88, a * .5, .004)), (.050, a * .74, .046), 'cadena_t', w, .008)
    malla('diente', [M @ V(p) for p in ((-.030, -.030, -.015), (.030, -.030, -.015), (.030, .030, -.015), (-.030, .030, -.015), (-.010, -.012, -.095), (.010, -.012, -.095), (.010, .012, -.095), (-.010, .012, -.095))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'cadena_t', w)
sc['cadena'] = json.dumps(dict(n=NE, k0=k0, paso=PASO * S, marcos={l: [[list(f) for f in eslabon(k + q / 4, s)] for k in range(NE) for q in range(4)] for l, s in (('l', 1), ('r', -1))}))  # cuatro posturas por eslabón, del suyo al siguiente
sc['copias'] = json.dumps(copias)
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons), 'paso', PASO * S)
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
