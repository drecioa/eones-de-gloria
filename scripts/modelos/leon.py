# El león de Ishtar, según las vistas de Diego. No es de ningún personaje: poderes.ts lo saca durante su encantamiento. Se modela de pie, mirando a -y, con el origen en el suelo bajo el lomo.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(9)
from escultura import *
from mathutils.bvhtree import BVHTree
sen, cos, pi = math.sin, math.cos, math.pi; S = .0037  # metros por píxel de las vistas
def P_(x, y, l=0): return (l, (x - 350) * S, (462 - y) * S)
CREMA = (.66, .50, .33)
patas = [(P_(*p, s * .155), a, b, (.44, .27, .125)) for s in (1, -1) for p, a, b in (((168, 452), .08, .20), ((520, 450), .07, .19))]
material('leon', 'pelo', (.185, .078, .022), (.36, .170, .054), rugosidad=.74, manchas=[*patas, *[(P_(x, y), .10, .22, (.46, .29, .145)) for x, y in ((300, 325), (350, 318), (400, 298), (445, 280))]])
material('leon_c', 'pelo', (.205, .088, .025), (.39, .190, .062), rugosidad=.72, manchas=[*[((s * .045, *P_(66, 143)[1:]), .030, .070, CREMA) for s in (1, -1)], *[((s * .100, *P_(103, 103)[1:]), .012, .040, (.60, .42, .24)) for s in (1, -1)], *[((s * .090, *P_(98, 95)[1:]), .022, .031, (.075, .034, .018)) for s in (1, -1)]])
material('menton', 'pelo', (.42, .30, .18), CREMA, rugosidad=.76); material('sotobosque', 'pelo', (.085, .028, .008), (.22, .080, .022), rugosidad=.8); material('trufa', 'cuero', (.060, .024, .018), (.145, .062, .046)); material('fauces', 'laca', (.10, .012, .012), (.24, .040, .034))
material('ambar', 'laca', (.30, .125, .012), (.66, .34, .045)); material('negro', 'laca', (.004, .003, .003), (.014, .010, .008)); material('marfil', 'laca', (.50, .40, .26), (.84, .76, .58)); material('borde', 'cuero', (.020, .010, .007), (.055, .026, .017))

OJO = (.090, *P_(98, 95)[1:])
def cuerpo_(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda x, y, l, r: bola(Q, P_(x, y, l), r); T = lambda a, b, ra, rb: huso(Q, P_(*a), P_(*b), ra, rb)
    d = une(B(270, 226, 0, (.225, .40, .290)), B(405, 212, 0, (.195, .42, .225)), .10); d = une(d, B(498, 216, 0, (.200, .29, .250)), .10)
    d = une(d, T((250, 158), (330, 180), .125, .105), .08); d = une(d, T((400, 190), (520, 185), .13, .12), .06)  # cruz y lomo
    d = une(d, B(212, 200, 0, (.300, .34, .385)), .10); d = une(d, B(158, 128, 0, (.265, .165, .300)), .10); d = une(d, B(205, 118, 0, (.250, .22, .290)), .10); d = une(d, B(165, 235, 0, (.200, .20, .270)), .08)  # el cuello con la mata de la melena
    d = une(d, B(222, 250, .165, (.085, .165, .200)), .05)  # hombro, brazo y mano
    d = une(d, T((192, 250, .180), (243, 290, .170), .115, .092), .05); m = une(T((236, 290, .165), (208, 408, .155), .108, .064), B(236, 312, .165, (.082, .110, .110)), .04); m = une(m, T((248, 300, .16), (222, 395, .150), .048, .030), .03)
    m = une(m, B(205, 416, .155, (.066, .072, .060)), .03); m = une(m, B(187, 443, .155, (.088, .112, .064)), .03)
    for k in (-1.5, -.5, .5, 1.5): f = abs(k) > 1; m = une(m, T((178 + 5 * f, 444, .155 + k * .040), (155 + 7 * f, 450, .155 + k * .050), .032, .031), .004)
    d = une(d, m, .045)
    d = une(d, B(520, 238, .130, (.115, .215, .255)), .06); d = une(d, T((520, 245, .150), (490, 306, .160), .165, .110), .08)  # anca, muslo y pata
    m = une(T((494, 300, .160), (562, 364, .155), .108, .054), T((536, 280, .150), (573, 362, .152), .075, .028), .04); m = une(m, B(568, 368, .154, (.050, .058, .056)), .025); m = une(m, T((566, 372, .154), (548, 436, .155), .050, .050), .03); m = une(m, B(536, 446, .155, (.078, .100, .056)), .03)
    for k in (-1.5, -.5, .5, 1.5): f = abs(k) > 1; m = une(m, T((526 + 5 * f, 447, .155 + k * .033), (505 + 7 * f, 452, .155 + k * .042), .028, .027), .004)
    d = une(d, m, .05)
    for a, b, r in (((275, 235, .27), (258, 300, .24), .030), ((468, 215, .26), (455, 275, .22), .032), ((222, 300, .245), (208, 380, .215), .014), ((520, 312, .245), (548, 350, .205), .014)): d = resta(d, T(a, b, r * .8, r * .5), .07)  # surcos entre músculos
    return np.maximum(d, -Q[..., 2] + .001)
CORTE = ((60, 158), (128, 143))  # la boca: de la punta del labio a la comisura
def sobre_boca(Q): (x0, y0), (x1, y1) = CORTE; y = Q[..., 1] / S + 350; z = 462 - Q[..., 2] / S; return ((y0 + (y1 - y0) * np.clip((y - x0) / (x1 - x0), -.5, 1)) - z) * S  # metros por encima del corte
def cabeza_(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda x, y, l, r: bola(Q, P_(x, y, l), r); T = lambda a, b, ra, rb: huso(Q, P_(*a), P_(*b), ra, rb)
    d = une(B(142, 98, 0, (.150, .165, .150)), B(134, 122, .080, (.088, .110, .098)), .05)
    d = une(d, T((116, 88, .030), (72, 122, .030), .066, .046), .045); d = une(d, B(82, 133, 0, (.086, .105, .066)), .035); d = une(d, B(67, 142, .041, (.052, .054, .056)), .018); d = une(d, T((74, 142, .048), (124, 134, .088), .044, .042), .025)  # caña y hocico
    d = une(d, T((108, 82, .055), (112, 84, .112), .034, .030), .03); d = une(d, B(116, 116, .086, (.044, .070, .034)), .05)  # cejas y pómulos
    d = resta(d, B(94, 97, .094, (.030, .030, .020)), .018); d = une(d, T((99, 87, .045), (108, 83, .118), .017, .020), .016); d = resta(d, T((62, 141, 0), (58, 153, 0), .008, .008), .012)
    return np.maximum(d, -sobre_boca(Q) + .003)
def quijada_(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda x, y, l, r: bola(Q, P_(x, y, l), r); T = lambda a, b, ra, rb: huso(Q, P_(*a), P_(*b), ra, rb)
    d = une(B(77, 163, 0, (.060, .060, .044)), T((88, 162, .026), (136, 146, .066), .042, .040), .04); return np.maximum(d, sobre_boca(Q) - .026)

# --- huesos
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc = bpy.context.scene; sc.collection.objects.link(rig)
HU = dict(cuerpo=(P_(400, 215), None), pecho=(P_(335, 200), 'cuerpo'), cuello=(P_(250, 190), 'pecho'), cabeza=(P_(172, 122), 'cuello'), mandibula=(P_(126, 136), 'cabeza'), grupa=(P_(445, 200), 'cuerpo'))
COLA = [(562, 190), (584, 236), (592, 290), (606, 345), (627, 388), (612, 440)]
for i, p in enumerate(COLA[:-1]): HU[f'cola{i + 1}'] = (P_(*p), f'cola{i}' if i else 'grupa')
for l, s in (('l', 1), ('r', -1)):
    for n, p, x, pa in (('brazo', (200, 240), .165, 'pecho'), ('antebrazo', (246, 290), .165, 'brazo'), ('mano', (203, 418), .155, 'antebrazo'), ('muslo', (525, 208), .140, 'grupa'), ('pierna', (480, 304), .160, 'muslo'), ('pie', (570, 369), .154, 'pierna'), ('dedos', (545, 442), .155, 'pie')): HU[f'{n}_{l}'] = (P_(*p, s * x), pa if pa in HU else f'{pa}_{l}')
    HU['parpado_' + l] = ((s * OJO[0], *OJO[1:]), 'cabeza')
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for k, (p, pa) in HU.items(): b = rig.data.edit_bones.new(k); b.head = p; b.tail = V(p) + V((0, -.10, 0)); b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
TRAMOS = [('cuerpo', (0, *P_(395, 205)[1:]), (0, *P_(430, 205)[1:]), .22), ('pecho', (0, *P_(265, 220)[1:]), (0, *P_(340, 210)[1:]), .27), ('grupa', (0, *P_(465, 205)[1:]), (0, *P_(520, 205)[1:]), .21), ('cuello', (0, *P_(185, 175)[1:]), (0, *P_(225, 200)[1:]), .30), ('cabeza', (0, *P_(100, 110)[1:]), (0, *P_(150, 115)[1:]), .22)]
for l, s in (('l', 1), ('r', -1)): TRAMOS += [(f'{k}_{l}', P_(*a, s * x), P_(*b, s * x), r) for k, a, b, x, r in (('brazo', (208, 250), (236, 284), .175, .10), ('antebrazo', (240, 304), (208, 405), .160, .06), ('mano', (200, 425), (165, 450), .155, .06), ('muslo', (520, 235), (490, 292), .150, .15), ('pierna', (488, 312), (560, 362), .158, .055), ('pie', (567, 380), (550, 432), .155, .040), ('dedos', (536, 446), (510, 452), .155, .050))]
A_, B_, R_ = np.array([t[1] for t in TRAMOS]), np.array([t[2] for t in TRAMOS]), np.array([t[3] for t in TRAMOS])
def carnes(p):  # cada punto sigue a los tramos que le quedan más cerca, siempre de su lado
    p = np.array(p); d = B_ - A_; t = np.clip(((p - A_) * d).sum(1) / (d * d).sum(1), 0, 1); e = np.linalg.norm(p - A_ - t[:, None] * d, axis=1) - R_; e = e + np.array([9. if n[-2:] == ('_r' if p[0] > .01 else '_l') else 0 for n, *_ in TRAMOS])
    w = np.exp(-(e - e.min()) / .040); w[w < w.max() * .04] = 0; i = np.argsort(-w)[:4]; return {TRAMOS[k][0]: float(w[k]) for k in i}
fijo = lambda n: lambda p: {n: 1}; cab, man = fijo('cabeza'), fijo('mandibula')
arbol_ = lambda o: BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])

piel = esculpir('leon', cuerpo_, (-.46, -1.05, -.02), (.46, 1.02, 1.72), .0130, 'leon'); piel.data.materials.append(MATS['sotobosque'])
cara = esculpir('cara', cabeza_, (-.24, -1.15, .95), (.24, -.60, 1.62), .0080, 'leon_c'); quij = esculpir('quijada', quijada_, (-.17, -1.12, .98), (.17, -.74, 1.28), .0080, 'menton'); TC = arbol_(cara)
# La melena: 0 sin ella y 1 en lo más poblado. Cubre del borde de la cara a la cruz y baja por el pecho hasta entre las manos
def poblada(p):
    x, y = p.y / S + 350, 462 - p.z / S; atras = 318 - .55 * max(0, y - 165) - 35 * (1 - paso(120, 160, y)); k = paso(atras + 14, atras - 30, x); codo = paso(.10, .16, abs(p.x)) * paso(248, 285, y); return k * paso(352, 318, y) * (1 - codo)
for c in piel.data.polygons: c.material_index = int(poblada(c.center) > .5)
pesar(piel, carnes); pesar(cara, cab); pesar(quij, man)

# --- cara: boca por dentro, colmillos, trufa, ojos con sus párpados y orejas
c0, c1 = V(P_(*CORTE[0])), V(P_(*CORTE[1]))
for n, w, z, m in (('paladar', cab, .002, 'fauces'), ('lengua', man, .014, 'fauces')): pesar(rejilla(n, lambda u, v, z=z: c0.lerp(c1, .14 + .80 * v) + V(((u - .5) * 2 * mezcla(.044, .070, v) * min(1, (v + .02) * 9) ** .5, 0, z)), 10, 10, m), w)
def curvo(pts, r0, mat, w, n=8): pesar(tubo('colmillo', [V(pts[0]).lerp(V(pts[1]), t).lerp(V(pts[1]).lerp(V(pts[2]), t), t) for t in [i / n for i in range(n + 1)]], r0, mat, False, 8, [r0 * (1 - (i / n) ** 1.8) + .0008 for i in range(n + 1)]), w)
for s in (1, -1):
    curvo((P_(72, 146, s * .042), P_(70, 160, s * .044), P_(75, 169, s * .040)), .0125, 'marfil', cab); curvo((P_(75, 157, s * .034), P_(71, 146, s * .037), P_(74, 138, s * .035)), .0105, 'marfil', man)
    for x in (.008, .022): curvo((P_(66, 148, s * x), P_(65, 152, s * x), P_(66, 157, s * x)), .0065, 'marfil', cab, 4)
def nariz(u, v): a, b = 2 * pi * u, pi * v; x, z = sen(b) * cos(a), cos(b); w = .72 + .55 * paso(-.8, .3, z); return V(P_(57, 124)) + V((x * .041 * w, -sen(b) * sen(a) * .022, z * .027 - .006 * abs(x) * (z < 0)))
pesar(rejilla('trufa', nariz, 20, 12, 'trufa', True), cab)
for s in (1, -1):
    pesar(torno('ollar', [(0, .003), (.0085, .002), (.0105, 0)], 10, 'negro', mira(V(P_(52.6, 126, s * .021)), (s * .55, -1, -.15))), cab)
    e = V((s * OJO[0], *OJO[1:])); n = V((s * .38, -1, .06)).normalized(); lat = n.cross(V((0, 0, 1))).normalized(); up = lat.cross(n); ME = Matrix((lat, up, n)).transposed().to_4x4(); ME.translation = e - n * .003
    bola_ = lambda r, a0, a1, c=8: [(r * sen(mezcla(a0, a1, i / c)), r * cos(mezcla(a0, a1, i / c))) for i in range(c + 1)]
    pesar(torno('ojo', bola_(.0220, 0, 1.7), 18, 'ambar', ME), cab); pesar(torno('pupila', bola_(.0226, 0, .46, 3), 14, 'negro', ME), cab)
    def tapa(u, v, ME=ME): a, b = pi * u, mezcla(.36, 2.7, v); q = V((cos(a), sen(a) * sen(b * 1.0), sen(a) * cos(b * 1.0))); return ME @ (q * .0245)
    pesar(rejilla('parpado', tapa, 12, 8, 'leon'), fijo('parpado_' + ('l' if s > 0 else 'r')))
    pesar(tubo('contorno', [ME @ V((cos(a) * .031, sen(a) * .0150 + cos(a) * s * .0060, .0165 - .011 * cos(a) ** 2)) for a in [2 * pi * i / 20 for i in range(20)]], .0032, 'borde', True, 6), cab)
    # oreja redonda y hueca, con el dorso negro
    ore = V(P_(158, 66, s * .190)); q_ = Matrix.Translation(ore) @ V((s * .62, -.80, .28)).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(rejilla('oreja', lambda u, v, q_=q_: q_ @ V((.070 * v * cos(2 * pi * u), .078 * v * sen(2 * pi * u), -.050 * (1 - v ** 2.4))), 22, 7, 'leon_c', True), cab); pesar(rejilla('dorso', lambda u, v, q_=q_: q_ @ V((.072 * v * cos(2 * pi * u), .080 * v * sen(2 * pi * u), -.060 * (1 - v ** 3) - .003)), 22, 6, 'sotobosque', True), cab)
    pesar(tubo('oreja_b', [q_ @ V((.071 * cos(a), .079 * sen(a), 0)) for a in [2 * pi * i / 22 for i in range(22)]], .0135, 'leon_c', True, 6), cab)

# --- cola y su borla
def curva_(ps, n=8):
    ps = [V(p) for p in ps]; r = []
    for i in range(len(ps) - 1):
        a, b, c, d = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]; r += [((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2 for t in [k / n for k in range(n)]]
    return r + [ps[-1]]
CO = curva_([P_(545, 178), *[P_(*p) for p in COLA]]); NC = len(CO); JC = [V(P_(*p)) for p in COLA]
def rabo(p):
    k = min(range(NC), key=lambda i: (CO[i] - p).length) / 8 - 1; return {'grupa': 1} if k <= -.5 else {'grupa': .5 - k, 'cola1': .5 + k} if k < .5 else (lambda i, f: {f'cola{i}': 1 - f, f'cola{min(5, i + 1)}': f})(min(5, int(k + .5)), paso(0, 1, (k + .5) % 1)) if k < 5.4 else {'cola5': 1}
co = tubo('cola', CO, .04, 'leon', False, 10, [mezcla(.050, .021, paso(0, .55, i / (NC - 1))) for i in range(NC)]); TT = arbol_(co); pesar(co, rabo)

# --- pelo: mechones sobre la mata, del marco de la cara hacia atrás y hacia abajo, y la borla de la cola
CLARO, OSCURO = (.44, .140, .024), (.115, .028, .006); tono = lambda t: [mezcla(a, b, t) for a, b in zip(CLARO, OSCURO)]; T_ = arbol_(piel)
def caida(p):
    x, y = p.y / S + 350, 462 - p.z / S; alto_ = paso(150, 60, y); lado = paso(.03, .20, abs(p.x)); frente = paso(190, 120, x)
    return V((p.x * (1.0 * frente + .25), mezcla(.55, 1.5, alto_) * (1 - .75 * frente * (1 - alto_)), -mezcla(1.25, .10, alto_) + .5 * frente * alto_)) + V((random.uniform(-.22, .22), random.uniform(-.12, .12), random.uniform(-.1, .1)))
ma = []
for p, n in siembra(piel, lambda c: .0245 if poblada(c) > .30 else 0):
    k = poblada(p); y = 462 - p.z / S; x = p.y / S + 350; ma.append((p, n, caida(p), mezcla(.16, .30, k) * mezcla(1, .72, paso(140, 100, x)), mezcla(.011, .0165, k), tono(max(0, min(1, .30 + .45 * paso(180, 300, x) + .25 * paso(200, 320, y) - .45 * paso(150, 105, x) + random.uniform(-.25, .25))))))
pesar(pelaje('melena', ma, T_, 3.4), carnes); ma = []
for p, n in siembra(cara, lambda c: .018 if c.y > P_(118, 0)[1] and V((abs(c.x) - .19, c.y - P_(158, 66)[1], c.z - P_(158, 66)[2])).length > .095 else 0):  # el marco de la cara
    y = 462 - p.z / S; d = V((p.x * 3.2, .55, .95 * paso(100, 60, y) - 1.0 * paso(75, 130, y))) + V((random.uniform(-.2, .2), 0, 0)); ma.append((p, n, d, random.uniform(.10, .19), .0095, tono(random.uniform(0, .45))))
pesar(pelaje('marco', ma, TC, 3), cab)
ma = []
for i in range(120):
    t = random.uniform(.80, 1); q = CO[min(NC - 1, int(t * (NC - 1)))]; d = (CO[-1] - CO[-5]).normalized(); a = random.uniform(0, 2 * pi); n = (d.orthogonal().normalized() * cos(a) + d.cross(d.orthogonal().normalized()) * sen(a)); ma.append((q + n * .018, n, d + n * .10, random.uniform(.10, .17), .013, [c * random.uniform(.7, 1.6) for c in (.050, .024, .014)]))
pesar(pelaje('borla', ma, TT, 3), fijo('cola5'))
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
