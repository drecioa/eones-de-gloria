# La nube voladora de Sun Wukong: copos redondos con volutas a los lados, como las de los grabados chinos, y tres jirones que se deshacen atrás.
# La mueve aeronave.ts. Avanza hacia -y. Wukong va de pie en «puesto», y de los huesos «estela» salen jirones de nube.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(12)
from escultura import *
sen, cos, pi = math.sin, math.cos, math.pi
material('nube', 'laca', (.78, .58, .30), (.92, .85, .68), rugosidad=.88, hueco=(.44, .18, .035), baja=(-.72, -.16, (.72, .33, .075)))  # blanca arriba, dorada en los pliegues y por debajo
material('voluta', 'laca', (.66, .34, .070), (.88, .58, .19), rugosidad=.62, hueco=(.40, .15, .025))

# copos grandes, y sobre ellos otros pequeños repartidos por el contorno: (centro, radios), con la x en positivo, que la otra mitad es su espejo
GRANDES = [((0, -.05, -.36), (.62, 1.05, .30)), ((0, -1.00, -.34), (.40, .38, .32)), ((.44, -.62, -.34), (.40, .42, .36)), ((.62, .02, -.36), (.40, .46, .38)), ((.44, .62, -.33), (.36, .42, .32)), ((0, .92, -.30), (.34, .46, .28)), ((.28, .10, -.60), (.44, .70, .24))]
azar = random.Random(5); COPOS = []
for c, r in GRANDES[1:]:
    for _ in range(15):
        a, h = azar.uniform(0, 2 * pi), azar.uniform(-.75, .80); q = [c[i] + r[i] * .93 * x for i, x in enumerate((cos(a) * (1 - h * h) ** .5, sen(a) * (1 - h * h) ** .5, h))]
        if q[0] > -.02 and q[2] < -.14 - .10 * (abs(q[0]) < .3 and abs(q[1]) < .7): k = azar.uniform(.10, .19); COPOS.append((q, (k, k * 1.12, k * .92)))
JIRONES = [((0, 1.10, -.30), (0, 1.55, -.34), (.02, 1.95, -.22), (0, 2.35, -.02), .25, 11), ((.40, .90, -.40), (.58, 1.25, -.46), (.70, 1.60, -.42), (.74, 1.95, -.26), .19, 9)]
def bezier(a, b, c, d, t): a, b, c, d = map(np.array, (a, b, c, d)); s = 1 - t; return a * s ** 3 + b * 3 * s * s * t + c * 3 * s * t * t + d * t ** 3
for *J, g, n in JIRONES:  # se deshacen en copos cada vez menores
    for i in range(n): t = i / (n - 1); k = (g * (1 - t) ** .75 + .055) * azar.uniform(.85, 1.15); COPOS.append((bezier(*J, t) + np.array((azar.uniform(0, .05), 0, azar.uniform(-.05, .05))) * (1 - t), (k, k * 1.35, k * .9)))
def espiral(c, r, giro, inicio, n=34):
    """Voluta en el plano del costado: entra girando hacia su centro. Devuelve puntos y grosores."""
    return [(np.array((c[0], c[1] + q * cos(a), c[2] + q * sen(a))), g) for i in range(n + 1) for t in [i / n] for a, q, g in [(inicio + giro * t * 2 * pi * 1.6, r * (1 - t) ** .9 + .010, r * mezcla(.24, .15, t) * paso(-.04, .25, t))]]
LADOS = [((.90, -.34, -.38), .36, 1, 2.9), ((.86, .50, -.40), .29, 1, 2.9), ((.60, -.98, -.40), .24, 1, 2.9)]
def nube(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); d = bola(Q, *GRANDES[0])
    for c, r in GRANDES[1:]: d = une(d, bola(Q, c, r), .05)
    for c, r in COPOS: d = une(d, bola(Q, c, r), .022)
    for c, r, g, a in LADOS: d = une(d, bola(Q, (c[0] - .10, c[1], c[2]), (.17, r * 1.12, r * 1.12)), .03)  # el disco de cada voluta
    return une(d, bola(Q, (0, -.05, -.15), (.44, .80, .15)), .08)  # el lomo donde pisa
W = lambda p: {'nube': 1}
o = esculpir('nube', nube, (-1.25, -1.60, -1.00), (1.25, 2.55, .20), .0165, 'nube'); pesar(o, W)
from mathutils.bvhtree import BVHTree
arbol = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
for c, r, g, a in LADOS:
    for s in (1, -1):
        E = espiral(c, r, g, a); C = []
        for q, _ in E: k = arbol.ray_cast(V((s * 1.6, q[1], q[2])), V((-s, 0, 0)))[0]; C.append(k if k else V((s * (c[0] - .05), q[1], q[2])))
        for _ in range(3): C = [C[0]] + [(C[i - 1] + C[i] * 2 + C[i + 1]) / 4 for i in range(1, len(C) - 1)] + [C[-1]]
        pesar(tubo('voluta', C, .06, 'voluta', False, 10, [x for _, x in E]), W); f = C[-1]; pesar(torno('ojo_v', [(E[-1][1] * 1.25 * sen(pi * i / 8), -E[-1][1] * 1.25 * cos(pi * i / 8)) for i in range(9)], 14, 'voluta', Matrix.Translation(f)), W)

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, p in (('nube', V()), ('puesto', V((0, -.02, .0))), ('estela', V((0, 2.2, 0))), ('estela_l', V((.6, 1.8, -.15))), ('estela_r', V((-.6, 1.8, -.15)))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = p, p + V((0, 0, .3)); h.parent = rig.data.edit_bones['nube'] if n != 'nube' else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
