# El tratado de la habilidad «Hierro y sangre» de Bismarck, según las vistas de Diego: un pergamino plegado, con su cinta roja y el sello de lacre.
# No va en su modelo: lo mueve tratado.ts. El largo va hacia arriba, el origen está donde lo coge la mano y el sello mira a -y.
from taller import OBRA
import bpy, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7)
from formas import *
from mathutils import noise
material('pergamino', 'cuero', (.21, .118, .048), (.49, .335, .180), rug=(.60, .82)); material('cinta', 'tela', (.170, .006, .008), (.520, .030, .034)); material('lacre', 'laca', (.200, .006, .006), (.560, .024, .020), rugosidad=.30)
ACABADO['costuras'] = (1.5, .004)
L, A, F = .27, .056, .044; Z0 = .045  # largo, medio alto y medio fondo, en metros; la mano lo coge por debajo de la cinta
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
b = rig.data.edit_bones.new('tratado'); b.head = V(); b.tail = V((0, 0, .15)); bpy.ops.object.mode_set(mode='OBJECT'); W = lambda p: {'tratado': 1}
# el canto del pliego visto de lado: la solapa baja por delante, dobla tres veces por dentro y vuelve por debajo
C = [(-1.06, -.22), (-1.05, .30), (-.82, .80), (-.2, 1.0), (.5, .93), (.92, .62), (1.0, .28), (.80, .12), (.2, .30), (-.4, .42), (-.72, .28), (-.64, .09), (0, -.02), (.58, -.12), (.72, -.28), (.45, -.42), (-.2, -.38), (-.70, -.16), (-.86, -.30), (-.90, -.74), (-.72, -.97), (0, -1.0), (.75, -.98), (.98, -.70), (.98, -.12), (.90, .0)]
def canto(t):
    x = max(0, min(.9999, t)) * (len(C) - 1); i = int(x); f = x - i; q = [V((*C[max(0, min(len(C) - 1, i + j))], 0)) for j in (-1, 0, 1, 2)]
    return .5 * (2 * q[1] + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3)
def pliego(u, v):
    c = canto(u); z = (v - .5) * 2; k = 1 + .05 * abs(z) ** 5  # la cinta lo ciñe por el medio y los extremos se abren
    w = .0016 * noise.noise(V((c.x * 1.5, c.y * 1.5 + 7, z * 3))); l = L / 2 + .003 * noise.noise(V((c.x * 3, c.y * 3, 5 * (z > 0))))
    return V((c.y * A * k + w, c.x * F * k + w, z * l + Z0))
o = rejilla('pliego', pliego, 150, 26, 'pergamino'); grosor(o, .0046); pesar(o, W)
def aro(u, v, m=0):
    a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); r = (abs(c / (A + .0056 + m)) ** 4.5 + abs(s / (F + .0082 + m)) ** 4.5) ** (-1 / 4.5); return V((c * r, s * r, Z0 + (v - .5) * .040))
o = rejilla('cinta', aro, 60, 4, 'cinta', True); grosor(o, .0016); pesar(o, W)
for v in (0, 1): pesar(tubo('cinta_r', [aro(i / 60, v, .0012) for i in range(60)], .0011, 'cinta', True, 5), W)
SE = V((-.004, -F - .0095, Z0))
for s in (1, -1):  # los dos cabos, cortados en cola de golondrina
    def cabo(u, v, s=s): x = u - .5; l = .078 * v * (1 - .22 * (1 - 2 * abs(x)) * v ** 6); return SE + V((-.012 - l, .0035 - .010 * math.sin(math.pi * v) * .6 - .004 * v, s * (.004 + .20 * l) + x * .024))
    o = rejilla('cabo', cabo, 8, 14, 'cinta'); grosor(o, .0014); pesar(o, W)
R_ = lambda a: 1 + .055 * math.sin(7 * a + .6) + .03 * math.sin(3 * a)
PE = [(0, .0052), (.0165, .0052), (.0185, .0062), (.0200, .0100), (.0235, .0118), (.0275, .0105), (.0305, .0060), (.0312, 0)]
def sello(u, v):
    a = 2 * math.pi * u; i = min(len(PE) - 2, int(v * (len(PE) - 1))); f = v * (len(PE) - 1) - i; r, h = (mezcla(PE[i][k], PE[i + 1][k], f) for k in (0, 1)); r *= 1 + (R_(a) - 1) * paso(.45, .9, v); return SE + V((r * math.cos(a), -h, r * math.sin(a)))
o = rejilla('sello', sello, 56, 28, 'lacre', True); pesar(o, W)
pesar(tubo('sello_r', [SE + V((.0135 * math.cos(2 * math.pi * i / 40), -.0054, .0135 * math.sin(2 * math.pi * i / 40))) for i in range(40)], .0010, 'lacre', True, 5), W)
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
