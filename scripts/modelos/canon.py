# El cañón del «Cañonazo» de Agustina de Aragón, según las vistas de Diego: tubo de hierro con anillos de latón, cureña de roble y dos ruedas herradas; con él van la mecha encendida, las balas apiladas y la que dispara.
# No es de ningún personaje: poderes.ts lo saca durante la habilidad, con canon.ts. El origen está a ras de suelo, bajo el eje de las ruedas, y apunta hacia -y.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(8)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
OXIDO = (.17, .062, .022); material('hierro_c', 'cuero', (.020, .018, .018), (.072, .067, .065), rug=(.40, .60), oxido=OXIDO); material('laton_c', 'metal', (.26, .145, .040), (.66, .43, .145)); material('roble', 'madera', (.150, .060, .018), (.42, .205, .072)); material('llanta', 'cuero', (.034, .028, .025), (.115, .098, .088), rug=(.42, .62), oxido=OXIDO, mas=1); material('hondo', 'laca', (.004, .004, .004), (.012, .011, .010), rugosidad=.9)
material('soga', 'tela', (.20, .105, .035), (.56, .36, .165)); material('carbon', 'cuero', (.008, .007, .007), (.040, .036, .034)); material('bala_c', 'cuero', (.026, .025, .025), (.090, .087, .086), rug=(.44, .64), rugoso=1, oxido=OXIDO)
K = .70 / 320  # metros por píxel de la vista de perfil: la rueda mide 70 cm
P = lambda x, y, X=0: V((X, (x - 256) * K, (550 - y) * K))  # píxel del perfil y separación del centro en metros
EJE = P(256, 390); XR = .305; ZT = P(0, 246).z; MUN = P(290, 262)

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); MECHA = V((1, 0, .5))
HU = {'canon': (V(), V((0, 0, 1)), None), 'tubo': (MUN, V((0, -1, 0)), 'canon'), 'boca': (P(20, 246), V((0, -1, 0)), 'tubo'), 'oido': (P(452, 178), V((0, 0, 1)), 'tubo'), 'rueda_l': (EJE + V((XR, 0, 0)), V((1, 0, 0)), 'canon'), 'rueda_r': (EJE - V((XR, 0, 0)), V((1, 0, 0)), 'canon'), 'bola': (V((-1, 0, .5)), V((0, 0, 1)), None), 'pila': (V((.62, .38, 0)), V((0, 0, 1)), None), 'mecha': (MECHA, V((0, 0, 1)), None)}
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, (c, d, pa) in HU.items(): b = rig.data.edit_bones.new(n); b.head = c; b.tail = c + d * .15; b.roll = 0; b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
en = lambda n: (lambda p: {n: 1}); CA, TU = en('canon'), en('tubo')
def caja(nombre, eje, medidas, mat, w, bisel=.006, tramos=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*medidas, 1))); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=tramos, affect='EDGES'); bm.transform(eje); return pesar(objeto(nombre, bm, mat, False), w)
def tabla(nombre, C, x0, x1, mat, w, bisel=.007):
    """Contorno del perfil, en píxeles, con el grueso que va de x0 a x1; pueden ser funciones de la fila."""
    bm = bmesh.new(); f = lambda x, y: x(y) if callable(x) else x; A, B = ([bm.verts.new(P(*c, f(x, c[0]))) for c in C] for x in (x0, x1)); n = len(C); bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=bisel, segments=2, affect='EDGES'); return pesar(objeto(nombre, bm, mat, False), w)
def perno(p, n, w, r=.020, mat='llanta'): pesar(torno('perno', [(0, r * .85), (r * .45, r * .75), (r * .78, r * .40), (r * .82, r * .22), (r * 1.15, r * .20), (r * 1.2, 0)], 12, mat, mira(p, n)), w)

# --- tubo: hierro y, aparte, los anillos de latón
def tramo(nombre, l, mat): pesar(torno(nombre, [(r * K, x * K) for x, r in l], 40, mat, Matrix.Translation(P(0, 246)) @ Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(-pi / 2, 4, 'X')), TU)
tramo('tubo', [(50, 47), (70, 45.5), (88, 45), (170, 47.5), (245, 50), (300, 55), (380, 57), (433, 58.5), (460, 59), (468, 56), (476, 48), (482, 36), (486, 20), (490, 12)], 'hierro_c')
tramo('boca_l', [(60, 35), (24, 35), (21, 37), (20, 41), (20, 53), (22, 57), (27, 59), (40, 58), (44, 55), (49, 54), (53, 49), (54, 44)], 'laton_c'); tramo('anima', [(24, 35.2), (150, 34), (150, 0)], 'hondo')
def anillo(x0, x1, r, h): m = (x0 + x1) / 2; tramo('anillo', [(x0, r - 4), (x0, r + h * .6), (x0 + 2, r + h), (m - 2, r + h), (m, r + h * .55), (m + 2, r + h), (x1 - 2, r + h), (x1, r + h * .6), (x1, r - 4)], 'laton_c')
anillo(70, 89, 45, 5); anillo(245, 262, 50, 6); anillo(274, 300, 53, 7); anillo(432, 460, 58, 6)
tramo('cascabel', [(484, 24), (487, 26), (490, 24), (491, 14), (492, 12), (494, 16), (499, 18.5), (505, 18), (511, 14), (515, 7), (516, 0)], 'laton_c')
OI = P(452, 246 - 58); pesar(torno('oido', [(.026, -.012), (.026, .010), (.022, .016), (.013, .016), (.010, .008), (0, .008)], 18, 'llanta', Matrix.Translation(OI)), TU)
pesar(torno('munones', [(0, -.185), (.030, -.185), (.034, -.180), (.034, .180), (.030, .185), (0, .185)], 18, 'hierro_c', Matrix.Translation(MUN) @ Matrix.Rotation(pi / 2, 4, 'Y')), TU)

# --- cureña: dos gualderas con sus herrajes, los travesaños y la contera
for s in (1, -1):
    x0, x1 = s * .126, s * .200
    tabla('gualdera', [(196, 306), (408, 306), (408, 316), (468, 316), (468, 456), (408, 456), (372, 440), (196, 440)], x0, x1, 'roble', CA, .008); tabla('refuerzo', [(196, 440), (300, 440), (300, 462), (210, 462)], x0 - s * -.006, x1 - s * .006, 'roble', CA)
    tabla('herraje', [(188, 282), (262, 282), (262, 308), (188, 308)], x0 - s * .004, x1 + s * .006, 'llanta', CA, .006); tabla('herraje', [(318, 282), (412, 282), (412, 308), (318, 308)], x0 - s * .004, x1 + s * .006, 'llanta', CA, .006)
    pesar(tubo('sobremunonera', [P(290 + 34 * cos(a), 276 - 34 * sen(a), s * .163) for a in [pi * i / 10 for i in range(11)]], .012, 'llanta', False, 6), CA)
    for y in (343, 387, 430): perno(P(444, y, x1), (s, 0, 0), CA, .021)
    for x, y in ((215, 330), (215, 420)): perno(P(x, y, x1), (s, 0, 0), CA, .015)
    for y in (330, 414): perno(P(196, y, s * .163), (0, -1, 0), CA, .019)
    perno(P(468, 352, s * .163), (0, 1, 0), CA, .021)
tabla('travesano', [(204, 350), (240, 350), (240, 432), (204, 432)], -.13, .13, 'roble', CA); tabla('travesano', [(404, 336), (462, 336), (462, 400), (404, 400)], -.13, .13, 'roble', CA)
AN = lambda x: mezcla(.092, .072, paso(470, 610, x)); tabla('contera', [(380, 372), (452, 352), (478, 354), (500, 372), (540, 410), (572, 428), (612, 440), (646, 446), (646, 526), (642, 531), (582, 531), (566, 522), (548, 500), (520, 482), (470, 462), (380, 452)], AN, lambda x: -AN(x), 'roble', CA, .008)
for s in (1, -1): tabla('chapa', [(611, 450), (650, 450), (650, 525), (611, 525)], s * .0705, s * .077, 'llanta', CA, .003); [perno(P(629, y, s * .077), (s, 0, 0), CA, .014) for y in (468, 505)]
caja('chapa', Matrix.Translation(P(649, 487)), (.118, .008, .155), 'llanta', CA, .003); [perno(P(651, y), (0, 1, 0), CA, .019) for y in (466, 508)]
caja('eje', Matrix.Translation(EJE), (.44, .075, .085), 'roble', CA)

# --- ruedas: llanta de hierro, camas y doce radios de roble y el cubo
for l, s in (('l', 1), ('r', -1)):
    w = en('rueda_' + l); q = Matrix.Translation(EJE + V((s * XR, 0, 0))) @ Matrix.Rotation(s * pi / 2, 4, 'Y'); R = .350
    pesar(torno('llanta', [(R - .020, -.036), (R - .003, -.036), (R, -.032), (R, .032), (R - .003, .036), (R - .020, .036)], 56, 'llanta', q), w); pesar(torno('camas', [(R - .018, -.034), (R - .018, .034), (R - .076, .031), (R - .082, .025), (R - .082, -.025), (R - .076, -.031), (R - .018, -.034)], 56, 'roble', q), w)
    for i in range(12):
        a = 2 * pi * i / 12; pesar(tubo('radio', [q @ V((r * cos(a), r * sen(a), 0)) for r in (.06, .13, .20, R - .074)], .019, 'roble', False, 8, [.0215, .0185, .0165, .0200]), w)
        for g in (1, -1): b = a + pi / 12; perno(q @ V(((R - .048) * cos(b), (R - .048) * sen(b), g * .0325)), q.to_3x3() @ V((0, 0, g)), w, .0085)
    pesar(torno('cubo', [(.040, -.105), (.066, -.105), (.070, -.098), (.070, -.070), (.060, -.064), (.080, -.046), (.088, -.030), (.088, .030), (.082, .040), (.064, .046), (.060, .060), (.052, .066), (.036, .070), (.034, .086), (.026, .096), (0, .100)], 28, 'llanta', q), w)

# --- balas: la que dispara y las cuatro del suelo
def bala(c, w, r=.074): pesar(torno('bala', [(r * sen(pi * i / 14), -r * cos(pi * i / 14)) for i in range(15)], 24, 'bala_c', Matrix.Translation(c) @ Matrix.Rotation(random.uniform(0, 3), 4, V((1, random.random(), 0)).normalized())), w)
bala(HU['bola'][0], en('bola')); PI_ = V((.62, .38, 0))
for x, y, z in ((0, 0, .074), (.150, .006, .074), (.072, .134, .074), (.074, .047, .196)): bala(PI_ + V((x, y, z)), en('pila'))  # hueso propio: se quedan en el suelo cuando el cañón recula

# --- mecha: cuerda de tres cabos con la punta quemada; el hueso está en el puño y la mecha sube por z
def cuerda(t): return MECHA + V((-.034 * math.sin(pi * t), 0, mezcla(-.070, .235, t)))
for j in range(3):
    l = []
    for i in range(46): t = i / 45; c = cuerda(t); a = 2 * pi * (4.2 * t + j / 3); l.append(c + V((.0075 * cos(a), .0075 * sen(a), 0)))
    m = en('mecha'); pesar(tubo('cabo', l[:42], .0083, 'soga', False, 7, [.0083 * (.75 + .25 * min(1, i / 2)) for i in range(42)]), m); pesar(tubo('quemado', l[41:], .0085, 'carbon', False, 7, [.0085, .0100, .0105, .0095, .0060]), m)
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons)); print('huesos', {n: [round(x, 3) for x in c[0]] for n, c in HU.items()})
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
