# El ramo de la habilidad «Muérdago» de la Druida, según las vistas de Diego: hojas de paleta, racimos de bayas blancas y los tallos atados con cordel.
# No va en su modelo: poderes.ts se lo pone en la mano izquierda durante la habilidad, con muerdago.ts. El origen está en el cordel, donde cierra el puño, y las hojas miran hacia arriba.
from taller import OBRA
import bpy, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
material('hoja_v', 'laca', (.050, .105, .012), (.155, .275, .030), rugosidad=.42); material('tallo', 'laca', (.060, .105, .014), (.170, .260, .040), rugosidad=.55); material('corte', 'madera', (.16, .15, .05), (.36, .34, .15))
material('baya', 'laca', (.66, .60, .48), (.92, .88, .76), rugosidad=.24); material('ombligo', 'cuero', (.16, .09, .03), (.34, .21, .09)); material('cordel', 'tela', (.24, .150, .065), (.60, .43, .225))
K = .38 / 555  # metros por píxel de su vista: el ramo entero mide 38 cm
P = lambda x, y, h=0: V(((x - 317) * K, h * K, (448 - y) * K))  # h: píxeles hacia el fondo

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
b = rig.data.edit_bones.new('ramo'); b.head = V(); b.tail = V((0, 0, .15)); bpy.ops.object.mode_set(mode='OBJECT'); W = lambda p: {'ramo': 1}
def tallo(p1, h1, a, r=.0052):
    """Del corte, abajo, a p1: se junta en el cordel y se abre."""
    n = V((cos(a), sen(a), 0)); pie, nudo = P(317, 560) + n * .021 + V((0, 0, random.uniform(-.006, .006))), n * .0095
    c = [pie, nudo * 1.25 - V((0, 0, .030)), nudo, nudo * 1.15 + V((0, 0, .035)), (nudo * 1.1 + V((0, 0, .035))).lerp(p1, .55) + V((0, 0, .012)), p1]
    q = lambda t: (lambda i, u: .5 * (2 * c[i] + (c[min(i + 1, 5)] - c[max(i - 1, 0)]) * u + (2 * c[max(i - 1, 0)] - 5 * c[i] + 4 * c[min(i + 1, 5)] - c[min(i + 2, 5)]) * u * u + (3 * c[i] - c[max(i - 1, 0)] - 3 * c[min(i + 1, 5)] + c[min(i + 2, 5)]) * u ** 3))(min(4, int(t * 5)), t * 5 - min(4, int(t * 5)))
    l = [q(i / 15) for i in range(16)]; pesar(tubo('tallo', l, r, 'tallo', False, 7, [r * mezcla(1.15, .62, i / 15) for i in range(16)]), W); pesar(torno('corte', [(0, .0012), (r * .95, .0008), (r * 1.1, 0)], 9, 'corte', mira(l[0], l[0] - l[1])), W)
    return (l[-1] - l[-3]).normalized()
# pie y punta de cada hoja en la vista, a qué fondo quedan (píxeles, el pie y la punta), ancho y cuánto se vencen
HOJAS = [((308, 172), (250, 26), -8, -30, 46, .02), ((388, 170), (438, 40), 6, 30, 34, .03), ((400, 200), (530, 142), 30, 62, 31, .10), ((382, 278), (541, 250), -6, -60, 32, .12), ((346, 268), (430, 190), -34, -70, 28, .04), ((330, 170), (350, 88), 34, 66, 24, .02),
         ((305, 262), (278, 170), -40, -66, 26, .03), ((262, 196), (146, 146), 26, 58, 30, .10), ((250, 250), (186, 206), 44, 92, 25, .06), ((238, 268), (92, 300), -10, -44, 34, .16), ((262, 322), (164, 346), -44, -96, 29, .20), ((362, 345), (472, 312), 40, 90, 27, .12), ((372, 358), (466, 424), -34, -78, 30, .20), ((330, 250), (334, 150), 70, 110, 27, .05)]
for i, (a, b_, ha, hb, w, v) in enumerate(HOJAS):
    p, q = P(*a, ha), P(*b_, hb); d = q - p; n = (V((0, -1, .25)) if hb < 0 else V((0, 1, .25)) if abs(d.x) < .05 else V((0, -.35, 1))) + V((0, 0, .7)) * (abs(d.x) > .05); t = tallo(p, ha, 2 * pi * (i * 5 % 14) / 14)
    hoja_paleta(p - t * .004, d, n, d.length, w * K, W, nu=6, nv=11, vence=v)
RACIMOS = [((350, 158), -18, [(373, 126), (355, 155), (327, 176), (363, 180)]), ((272, 262), -46, [(243, 210), (251, 260), (291, 250), (281, 275)]), ((360, 306), -52, [(368, 288), (343, 313), (380, 314)]), ((428, 196), 0, [(438, 184)]), ((330, 210), 86, [(306, 190), (340, 196), (322, 222)]), ((388, 270), 74, [(396, 250), (404, 282)])]
for i, (c, h, L) in enumerate(RACIMOS):
    tallo(P(*c, h * .9), h, 2 * pi * (i + .5) / 6, .0042)
    for j, (x, y) in enumerate(L):
        c_ = P(x, y, h - (24 if h <= 0 else -24) + 9 * (j % 2)); r = .0128; f = V((random.uniform(-.7, .7), -1 if h <= 0 else 1, random.uniform(-.2, .8))).normalized()
        pesar(torno('baya', [(r * sen(pi * k / 10), -r * cos(pi * k / 10)) for k in range(11)], 16, 'baya', mira(c_, f)), W); pesar(torno('ombligo', [(0, .0006), (.0016, .0007), (.0024, 0)], 7, 'ombligo', mira(c_ + f * r * .995, f)), W); pesar(tubo('rabillo', [P(*c, h * .9), (P(*c, h * .9) + c_) / 2 - V((0, 0, .004)), c_], .0022, 'tallo', False, 5), W)
for i in range(4):  # cordel de dos cabos
    for g in (0, pi): pesar(tubo('cordel', [V(((.0182 + .0022 * cos(9 * a + g)) * cos(a), (.0182 + .0022 * cos(9 * a + g)) * sen(a), (i - 1.5) * .0074 + .0022 * sen(9 * a + g) + .0018 * sen(a + i))) for a in [2 * pi * k / 40 for k in range(40)]], .0026, 'cordel', True, 6), W)
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
