# El molino de «Contra los gigantes», según las vistas de Diego: un decorado de teatro. Tablas encaladas y tejado de pizarra pintados por delante, madera vista y tornapuntas por detrás, y cuatro aspas de celosía con su lona.
# No es de ningún personaje: poderes.ts lo saca durante la habilidad, con molino.ts, que hace girar el hueso aspas. El origen está a ras de suelo, bajo la fachada, que mira hacia -y.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi; PINO = dict(oscuro=(.24, .115, .040), claro=(.54, .30, .125))
material('pino', 'madera', **PINO); material('cal', 'madera', **PINO, pintura=(.80, .76, .68)); material('pizarra', 'madera', (.20, .17, .14), (.42, .37, .32), pintura=(.060, .066, .076)); material('puerta', 'madera', (.17, .10, .05), (.42, .27, .13), pintura=(.055, .135, .30))
material('palo', 'madera', (.085, .045, .022), (.25, .145, .075)); material('lona', 'tela', (.46, .36, .235), (.80, .70, .53)); material('sillar', 'cuero', (.34, .27, .18), (.60, .50, .35), rug=(.7, .9)); material('clavo', 'cuero', (.022, .018, .016), (.085, .070, .060), rug=(.42, .62), oxido=(.17, .062, .022)); material('hueco_v', 'laca', (.012, .013, .016), (.030, .032, .038), rugosidad=.85)
W, AL, CU, BU = .94, 2.00, 3.10, V((0, -.300, 1.91)); LARGO = 1.62  # media fachada, alero, cumbre, buje y largo de un aspa
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, c in (('molino', V()), ('aspas', BU)): b = rig.data.edit_bones.new(n); b.head = c; b.tail = c + V((0, 0, .15)); b.roll = 0
rig.data.edit_bones['aspas'].parent = rig.data.edit_bones['molino']; bpy.ops.object.mode_set(mode='OBJECT')
MO, AS = (lambda p: {'molino': 1}), (lambda p: {'aspas': 1})
PL = lambda y: Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1)))  # contorno (x, z) que crece hacia el público desde y
techo = lambda x, w=W + .055: AL + (CU - AL) * (1 - abs(x) / w)
def viga(a, b, an, g, mat, w, lado=V((1, 0, 0)), bisel=.010):
    d = b - a; z = d.normalized(); x = (lado - z * lado.dot(z)).normalized(); m = Matrix((x, z.cross(x), z)).transposed().to_4x4(); m.translation = (a + b) / 2; return caja('viga', m, (an, g, d.length), mat, w, bisel, 2)
cl = lambda p, n=V((0, -1, 0)), w=MO, r=.013: perno(p, n, w, r, 'clavo')

# --- fachada: ocho tablas encaladas, el hastial de pizarra y, detrás, la madera sin pintar
N = 8; X = [-W + 2 * W * i / N for i in range(N + 1)]
for a, b in zip(X, X[1:]):
    g = .003; h = random.uniform(-.004, .004); corte = [(b - g, techo(b - g)), *([(0, CU)] if a < 0 < b else []), (a + g, techo(a + g))]
    extruye('tabla', [(a + g, .06), (b - g, .06), (b - g, AL), (a + g, AL)], PL(-.002 + h), .036, 'cal', MO, .005); extruye('trasera', [(a + g, .06), (b - g, .06), *corte], PL(.036 + h), .036, 'pino', MO, .005)
    m = (a + b) / 2; [cl(V((m, .036 + h, z)), V((0, 1, 0))) for z in (.95, 1.32)]
XT = [-(W + .055) + 2 * (W + .055) * i / N for i in range(N + 1)]
for i, (a, b) in enumerate(zip(XT, XT[1:])): g = .003; extruye('pizarra', [(a + g, AL - .015), (b - g, AL - .015), (b - g, max(AL + .005, techo(b - g))), (a + g, max(AL + .005, techo(a + g)))], PL(-.004 + random.uniform(-.004, .004)), .050, 'pizarra', MO, .005)
for s in (1, -1): viga(V((s * (W + .085), .006, AL - .035)), V((0, .006, CU + .03)), .100, .030, 'pino', MO, V((0, 1, 0)), .006); viga(V((s * W, .0, .06)), V((s * W, .0, AL)), .078, .020, 'pino', MO, V((0, 1, 0)), .005)
for z in (AL - .02, .50):
    caja('barrote', Matrix.Translation((0, .062, z)), (2 * W + .06, .055, .125), 'pino', MO, .010, 2)
    for i in range(N): [cl(V(((X[i] + X[i + 1]) / 2 + q * .05, .090, z)), V((0, 1, 0))) for q in (1, -1)]
# puerta azul con su marco de sillares, y dos ventanucos
for i in range(5): a = -.215 + .086 * i; caja('puerta', Matrix.Translation((a + .043, -.046, .47)), (.082, .030, .86), 'puerta', MO, .006, 2); [cl(V((a + .043, -.060, z)), r=.010) for z in (.14, .24, .70, .82)]
z = .06
for i in range(6): h = random.uniform(.125, .165) if i < 5 else .90 - z; [caja('sillar', Matrix.Translation((s * (.270 + random.uniform(-.006, .006)), -.052, z + h / 2)) @ Matrix.Rotation(random.uniform(-.02, .02), 4, 'Y'), (.100, .052, h - .006), 'sillar', MO, .014, 3) for s in (1, -1)]; z += h
for x, w in ((-.215, .21), (0, .20), (.215, .21)): caja('dintel', Matrix.Translation((x, -.054, .970)), (w, .058, .125), 'sillar', MO, .016, 3)
pesar(tubo('aldaba', [V((.115 + .050 * sen(a), -.075, .53 + .050 * cos(a))) for a in [2 * pi * i / 20 for i in range(20)]], .009, 'clavo', True, 6), MO); cl(V((.115, -.062, .585)), r=.022)
for s in (1, -1):
    c = V((s * .630, -.040, 1.80)); caja('ventana', Matrix.Translation(c), (.105, .012, .180), 'hueco_v', MO, .003)
    for a, b, l in ((.0, .098, .125), (.0, -.098, .125)): caja('marco', Matrix.Translation(c + V((a, -.004, b))), (l, .022, .016), 'palo', MO, .004)
    for a in (.058, -.058): caja('marco', Matrix.Translation(c + V((a, -.004, 0))), (.014, .022, .205), 'palo', MO, .004)
    # zapata y tornapuntas
    x = s * (W + .03); caja('zapata', Matrix.Translation((x, .38, .065)), (.150, 1.50, .130), 'pino', MO, .016, 2); viga(V((s * .60, .085, 1.42)), V((x, .98, .12)), .085, .060, 'pino', MO); viga(V((s * .78, .085, .80)), V((x, .60, .12)), .075, .055, 'pino', MO)
    cl(V((s * .605, .165, 1.36)), V((0, .7, .5)), r=.020); cl(V((x + s * .075, .0, .075)), V((s, 0, 0)), r=.022); cl(V((x + s * .075, .92, .075)), V((s, 0, 0)), r=.022)

# --- buje y aspas
eje = Matrix.Translation((0, .0, BU.z)) @ Matrix.Rotation(pi / 2, 4, 'X')  # crece hacia el público
pesar(torno('eje', [(0, .02), (.060, .02), (.060, .20), (0, .20)], 16, 'palo', eje), AS)
for a, b, r in ((.150, .235, .135), (.355, .435, .120)): pesar(torno('buje', [(0, a), (r - .012, a), (r, a + .012), (r, b - .012), (r - .012, b), (0, b)], 20, 'palo', eje), AS)
caja('dado', Matrix.Translation(BU) @ Matrix.Rotation(pi / 4, 4, 'Y'), (.19, .16, .19), 'palo', AS, .02, 2); pesar(torno('punta', [(.040, .430), (.040, .452), (.022, .456), (.022, .490), (0, .495)], 14, 'clavo', eje), AS)
for i in range(4): a = pi / 2 * i; cl(BU + V((.085 * cos(a), -.135, .085 * sen(a))), w=AS, r=.016)
for i in range(4):
    a = pi / 4 + pi / 2 * i; d = V((cos(a), 0, sen(a))); n = V((-sen(a), 0, cos(a))); f = V((0, -1, 0)); P = lambda r, x, y=0: BU + d * r + n * x + f * y  # x cruza el aspa
    palo = lambda p, q, r: pesar(tubo('palo', [p, p.lerp(q, .33) + V([random.uniform(-.003, .003)] * 3), p.lerp(q, .66) + V([random.uniform(-.003, .003)] * 3), q], r, 'palo', False, 6), AS)
    viga(P(.06, .012), P(LARGO, .012), .052, .046, 'palo', AS, n, .008); palo(P(.08, -.055), P(.42, -.055), .013); palo(P(.08, .078), P(.42, .078), .013)
    for x in (-.205, -.105, .125, .205): palo(P(.36, x, .020), P(LARGO + .02, x, .020), .0125)
    for j in range(14): r = mezcla(.385, LARGO, j / 13); palo(P(r, -.235, .034), P(r, .235, .034), .0110)
    def lona(u, v): r = mezcla(.40, LARGO - .13, v); x = (u - .5) * (.215 + .012 * sen(17 * v + i)) + .010; k = sen(pi * u); return P(r + .010 * sen(11 * u + 3 * i) * abs(2 * v - 1) ** 6, x, .050 + k * (.012 + .010 * sen(13 * v + 2 * i) + .006 * sen(31 * v + i)))
    o = rejilla('lona', lona, 10, 40, 'lona'); grosor(o, .005); pesar(o, AS)
    for v in (.02, .2, .4, .6, .8, .98): [cl(lona(u, v), f, AS, .008) for u in (.06, .94)]
    viga(P(LARGO * .55 + .1 * (i % 2), -.09, .062), P(LARGO * .55 + .1 * (i % 2) + .10, -.03, .066), .09, .003, 'lona', AS, n, 0)  # remiendo
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
