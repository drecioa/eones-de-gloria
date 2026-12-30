# La batería de «Los cañones de agosto» del Káiser, según las vistas de Diego: un cañón de asedio de hierro con cantos de latón sobre su explanada de piedra, y el parapeto de sacos terreros que lo rodea por delante y por los lados.
# No es de ningún personaje: bateria.ts la saca durante la habilidad. El origen está a ras de suelo, en el centro de la explanada, y apunta hacia -y.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(14)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
OXIDO = (.17, .062, .022); material('hierro_b', 'cuero', (.022, .020, .021), (.082, .076, .076), rug=(.42, .64), rugoso=1, oxido=OXIDO); material('laton_b', 'metal', (.24, .130, .034), (.62, .39, .125)); material('piedra_b', 'cuero', (.050, .043, .040), (.175, .155, .145), rug=(.72, .92), rugoso=1); material('hondo_b', 'laca', (.004, .004, .004), (.012, .011, .010), rugosidad=.9)
material('saco_a', 'tela', (.150, .098, .050), (.420, .300, .170)); material('saco_b', 'tela', (.090, .078, .036), (.265, .235, .125)); material('puntada', 'tela', (.20, .13, .06), (.52, .38, .22))
K = 2 / 583  # metros por píxel de la vista de perfil: la explanada mide dos metros
P = lambda x, y, X=0: V((X, (x - 486) * K, (1152 - y) * K)); ANG = math.atan2(120, 615); EJE = V((0, -cos(ANG), sen(ANG))); CULATA = P(700, 930)

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); LT = 630 * K
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, c, d, pa in (('bateria', V(), V((0, 0, 1)), None), ('tubo', CULATA + EJE * .5, EJE, 'bateria'), ('boca', CULATA + EJE * LT, EJE, 'tubo')): b = rig.data.edit_bones.new(n); b.head = c; b.tail = c + d * .15; b.roll = 0; b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
BA, TU = (lambda p: {'bateria': 1}), (lambda p: {'tubo': 1}); H_, L_, G_ = 'hierro_b', 'laton_b', 'piedra_b'
def bloque(x0, x1, y0, y1, z0, z1, mat, bisel=.008): return caja('bloque', Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat, BA, bisel, 2)
def tabla(C, x0, x1, mat, bisel=.006):  # contorno del perfil, en píxeles, entre dos distancias al centro
    bm = bmesh.new(); A, B = ([bm.verts.new(P(*c, x)) for c in C] for x in (x0, x1)); n = len(C); bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .3], offset=bisel, segments=2, affect='EDGES'); return pesar(objeto('tabla', bm, mat, False), BA)
clavo = lambda p, n, r=.017, mat=H_: pesar(torno('clavo', [(0, r * .85), (r * .5, r * .72), (r * .85, r * .35), (r, 0)], 10, mat, mira(p, n)), BA)

# --- explanada: sillares, su canto de latón y un pilar en cada esquina
W, Y0, Y1, ZP = .625, P(210, 0).y, P(764, 0).y, 67 * K
for s in (1, -1):
    for a, b in zip((262, 350, 428, 512, 602), (350, 428, 512, 602, 708)): bloque(s * W, s * (W - .22), P(a + .8, 0).y, P(b - .8, 0).y, 0, ZP - .015, G_, .010)
    for a, b in ((0, .24), (.24, .46)):
        for t, y in ((1, Y0), (-1, Y1)): bloque(s * a + s * .003, s * b, y, y + t * .22, 0, ZP - .015, G_, .010)
    bloque(s * (W + .014), s * (W - .035), Y0 - .01, Y1 + .01, ZP - .020, ZP + .014, L_, .006); y_ = Y0 if s > 0 else Y1; bloque(-W, W, y_ - s * .014, y_ + s * .035, ZP - .020, ZP + .014, L_, .006)
    for x in (229, 743):
        c = P(x, 0).y; m = .113; X = s * .60; bloque(X - m, X + m, c - m, c + m, 0, 82 * K, G_, .012); bloque(X - m - .008, X + m + .008, c - m - .008, c + m + .008, 80 * K, 95 * K, L_, .010); bloque(X - m + .012, X + m - .012, c - m + .012, c + m - .012, 92 * K, 100 * K, L_, .012); bloque(X - .072, X + .072, c - .072, c + .072, 98 * K, 105 * K, H_, .008)
        for g in (-.05, .05): clavo(V((s * (.60 + m), c + g, 66 * K)), (s, 0, 0), .012); clavo(V((s * (.60 + m + .008), c + g, 88 * K)), (s, 0, 0), .010, L_); clavo(V((X + g, c + (m if x > 486 else -m), 66 * K)), (0, 1 if x > 486 else -1, 0), .012); clavo(V((X + g, c + (m + .008 if x > 486 else -m - .008), 88 * K)), (0, 1 if x > 486 else -1, 0), .010, L_)
bloque(-W + .03, W - .03, Y0 + .03, Y1 - .03, .10, ZP + .004, H_)

# --- cureña: el zócalo, dos gualderas con el canto de latón, las chapas de los frentes y la palanca
bloque(-.41, .41, P(320, 0).y, P(728, 0).y, ZP, 106 * K, H_, .008); bloque(-.415, .415, P(319, 0).y, P(334, 0).y, 101 * K, 109 * K, L_, .004)
for i in range(5): clavo(V((-.33 + .165 * i, P(320, 0).y, 88 * K)), (0, -1, 0), .021)
for s in (1, -1):
    tabla([(541, 1080), (541, 1027), (729, 1027), (729, 1080)], s * .30, s * .465, L_); tabla([(549, 1082), (549, 1034), (721, 1034), (721, 1082)], s * .32, s * .474, H_); [clavo(P(x, 1052, s * .474), (s, 0, 0)) for x in (567, 694)]; clavo(P(373, 1064, s * .41), (s, 0, 0))
    tabla([(386, 1042), (448, 904), (607, 904), (630, 958), (719, 984), (723, 1042)], s * .222, s * .352, L_, .007); tabla([(399, 1044), (455, 913), (600, 913), (622, 966), (711, 992), (714, 1044)], s * .212, s * .362, H_, .005)
    for x, y in ((486, 931), (585, 933), (687, 1000), (433, 1022)): clavo(P(x, y, s * .362), (s, 0, 0), .024)
    q = P(392, 990, s * .295); d = V((0, 58, 106)).normalized(); n = d.cross(V((1, 0, 0))).normalized(); n = n if n.y < 0 else -n; M = Matrix((V((1, 0, 0)), d, V((1, 0, 0)).cross(d))).transposed().to_4x4(); M.translation = q
    caja('frente', M, (.135, 118 * K, .16), H_, BA, .008); M2 = M.copy(); M2.translation = q + n * .078; caja('frente_l', M2, (.142, 122 * K, .030), L_, BA, .008); M3 = M.copy(); M3.translation = q + n * .092; caja('frente_h', M3, (.104, 106 * K, .016), H_, BA, .005); [clavo(q + n * .100 + d * g, n, .019) for g in (-.12, 0, .12)]
    pesar(torno('palanca', [(r, (1152 - z) * K) for r, z in ((0, 1078), (.030, 1078), (.030, 1069), (.017, 1066), (.0145, 1060), (.0145, 985), (.018, 982), (.018, 978), (.0145, 975), (.0145, 957), (.020, 954), (.023, 949), (.018, 944), (0, 942))], 14, L_, Matrix.Translation((s * .400, P(506, 0).y, 0))), BA)
    caja('cruceta', Matrix.Translation(P(506, 968, s * .400)), (.045, .062, .046), L_, BA, .006); pesar(torno('brazo', [(0, -.078), (.013, -.076), (.013, .076), (0, .078)], 10, L_, Matrix.Translation(P(506, 968, s * .400)) @ Matrix.Rotation(pi / 2, 4, 'X')), BA)
bloque(-.215, .215, P(405, 0).y, P(700, 0).y, 104 * K, 132 * K, H_); bloque(-.050, .050, P(395, 0).y, P(420, 0).y, 104 * K, 172 * K, L_, .010); bloque(-.050, .050, P(676, 0).y, P(700, 0).y, 104 * K, 180 * K, L_, .010)

# --- tubo: por piezas de torno sobre su eje; d son metros desde la culata
QT = Matrix.Translation(CULATA) @ V((0, 0, 1)).rotation_difference(EJE).to_matrix().to_4x4()
def tramo(l, mat): return pesar(torno('tubo', [(r * K, d * K) for d, r in l], 40, mat, QT), TU)
tramo([(-8, 0), (-7, 14), (-3, 23), (4, 28), (14, 31), (22, 31), (24, 44), (30, 49), (52, 55), (120, 59), (185, 58), (252, 54), (400, 46), (560, 40), (596, 39.5)], H_)
def aro(d, an, r, h, mat): tramo([(d, r - 4), (d, r + h * .6), (d + 2, r + h), (d + an - 2, r + h), (d + an, r + h * .6), (d + an, r - 4)], mat)
aro(34, 14, 51, 5, H_); aro(56, 6, 55, 5, L_); aro(150, 15, 59, 6, H_); aro(168, 9, 58.5, 5, L_); aro(178, 9, 58, 6, H_); aro(236, 8, 55, 6, H_); aro(247, 13, 54, 8, H_); aro(263, 6, 53, 4, L_); aro(588, 9, 39.5, 5, H_)
tramo([(598, 38), (598, 46), (601, 48), (606, 48), (608, 46), (611, 47), (614, 49.5), (625, 49.5), (630, 47), (632, 43), (631, 31), (627, 29)], L_); tramo([(629, 30), (500, 29), (500, 0)], 'hondo_b')
caja('recamara', QT @ Matrix.Translation((0, 0, 0)) @ Matrix.Translation(((QT.to_3x3().transposed() @ V((0, 0, 1))).normalized() * 40 * K) + V((0, 0, 105 * K))), (.20, .20, 74 * K), H_, TU, .012)

# --- sacos: tela llena de tierra que cede por el medio, con las puntas aplastadas y la costura a la vista
AL = .172
def saco(c, giro, largo, mat, ancho=.40, alto=AL * 1.30):
    f = [random.uniform(-1, 1) for _ in range(8)]; R = Matrix.Translation(c + V((0, 0, alto * .48))) @ Matrix.Rotation(giro + f[0] * .035, 4, 'Z') @ Matrix.Rotation(f[1] * .022, 4, 'Y')
    def S(u, v, m=0):
        x = 2 * v - 1; a = 2 * pi * u; e = abs(x); h = max(0, 1 - e ** 5) ** .5; w = 1 - .10 * e ** 3 - .06 * (1 - e) + .05 * e ** 12; sg = lambda q, n: math.copysign(abs(q) ** n, q); y, z = sg(cos(a), .72) * ancho / 2 * w, sg(sen(a), .80) * (alto / 2 * h + .008 * (e < .999))
        bulto = 1 + .05 * sen(5 * x + f[2] * 6) * cos(2 * a + f[3]) + .035 * sen(9 * x + f[4] * 6 + a); return R @ V((x * largo / 2 * (1 - .035 * (1 - abs(cos(a))) * e ** 4) + .012 * f[5] * cos(a), y * bulto + .02 * f[6] * x * x, z * bulto - .014 * (1 - x * x) * (z > 0)))
    pesar(rejilla('saco', S, 20, 15, mat, True), BA); lado = lambda g: [S(g, i / 14) for i in range(15)]; pesar(tubo('costura', lado(0) + lado(.5)[::-1], .0052, 'puntada', True, 4), BA)
TELAS = ('saco_a', 'saco_a', 'saco_b'); color = lambda i, j: TELAS[(i * 2 + j) % 3]; FR, LA, FIN = -1.32, 1.12, .78
for h in range(4):
    z = AL * h; corre = .0 if h % 2 else 1
    if h < 2:  # el frente, bajo para que asome la boca
        n = 4; an = (2 * LA + .40) / n
        for i in range(n): saco(V((-LA - .20 + an * (i + .5) + (.0 if h else 0), FR, z)) if h % 2 == 0 else V((-LA + .20 + (2 * LA - .40) * (i + .5) / n, FR, z)), 0, (an if h % 2 == 0 else (2 * LA - .40) / n) + .03, color(i, h))
    y0 = FR + .20 if h % 2 == 0 and h < 2 else FR - .20; n = 4 if h % 2 else 3 + (h > 1); fin = FIN - .10 * (h == 3)
    for s in (1, -1):
        la = (fin - y0) / n
        for i in range(n): saco(V((s * LA, y0 + la * (i + .5), z)), pi / 2, la + .03, color(i + (s > 0), h + 1))
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
