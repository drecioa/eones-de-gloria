# Lo que comparten las piezas del zepelín del Káiser (zepelin.py, gondola.py, bombas.py y motor.py): materiales, esqueleto, armazón, cruces y cierre.
# Todas avanzan hacia -y, en metros. +x es el costado que ve la cámara; el casco del globo queda hacia -x del motor y encima de las góndolas.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(18)
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
def pintura(n, osc, cla, **k): material(n, 'cuero', osc, cla, **{**dict(rug=(.45, .68)), **k})
OX = (.17, .070, .026)
pintura('tela_z', (.27, .245, .185), (.56, .52, .41), rug=(.55, .78)); pintura('tela_o', (.20, .18, .135), (.42, .385, .30), rug=(.55, .78)); pintura('chapa_z', (.060, .068, .078), (.165, .180, .200), oxido=OX); pintura('chapa_o', (.034, .038, .045), (.095, .104, .118), oxido=OX)
pintura('negro_z', (.012, .012, .013), (.040, .039, .040)); pintura('blanco_z', (.44, .42, .37), (.78, .75, .67)); pintura('rojo_z', (.18, .010, .010), (.42, .028, .022))
material('laton_z', 'metal', (.30, .17, .045), (.74, .49, .17)); material('hierro_z', 'metal', (.050, .050, .054), (.19, .19, .20)); material('madera_z', 'madera', (.085, .034, .012), (.28, .130, .050)); material('madera_c', 'madera', (.20, .095, .032), (.46, .26, .105))
material('cristal_z', 'laca', (.30, .22, .080), (.70, .56, .26), rugosidad=.12); material('cuerda_z', 'tela', (.16, .11, .060), (.40, .30, .175)); material('cuero_z', 'cuero', (.050, .020, .009), (.170, .072, .034))
def en(n): return lambda p: {n: 1}
def huesos(raiz, **otros):
    """El hueso raíz, en el origen, y los demás: nombre=(sitio, hacia dónde)."""
    rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, d) in {raiz: ((0, 0, 0), (0, 0, 1)), **otros}.items(): h = rig.data.edit_bones.new(n); h.head = V(a); h.tail = V(a) + V(d) * .3; h.parent = rig.data.edit_bones[raiz] if n != raiz else None
    bpy.ops.object.mode_set(mode='OBJECT'); return rig
def terminar(rig):
    for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
    sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons)); bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
def pega(o, afuera, w):
    """Una lámina suelta mira siempre hacia fuera: del revés se hornearía negra."""
    if sum(c.normal.dot(afuera) for c in o.data.polygons) < 0: o.data.flip_normals()
    pesar(o, w)
def cruz(f, R, w):
    """Cruz de hierro. f(x, y, m) la lleva a su sitio, m metros por fuera."""
    af = f(0, 0, .1) - f(0, 0, 0)
    for mat, r, a, b, m in (('blanco_z', R, .235, .60, .010), ('negro_z', R * .895, .150, .485, .022)):
        an = lambda t: r * mezcla(a, b, t ** 1.7); k0 = r * a
        for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)): pega(rejilla('cruz', lambda u, v: (lambda x, y: f(x * c - y * s, x * s + y * c, m))(mezcla(k0, r, v), (2 * u - 1) * an(v)), 6, 8, mat), af, w)
        pega(rejilla('cruz_c', lambda u, v: f((2 * u - 1) * k0, (2 * v - 1) * k0, m), 3, 3, mat), af, w)
def barra(a, b, r, mat, w, lados=8): return pesar(tubo('barra', [V(a), V(b)], r, mat, False, lados), w)
def celosia(a, b, g, w, mat='chapa_o', n=5):
    """Viga de duraluminio: tres largueros y el zigzag que los une."""
    a, b = V(a), V(b); q = mira(a, b - a).to_3x3(); E = [q @ V((cos(t), sen(t), 0)) * g for t in (pi / 2, pi / 2 + 2 * pi / 3, pi / 2 + 4 * pi / 3)]
    for i, e in enumerate(E): barra(a + e, b + e, g * .22, mat, w, 6); f = E[(i + 1) % 3]; pesar(tubo('zigzag', [a.lerp(b, k / n) + (e if k % 2 else f) for k in range(n + 1)], g * .13, mat, False, 5), w)
def ametralladora(p, d, w, L=.95):
    """Maxim, con su camisa de agua."""
    p, d = V(p), V(d).normalized(); M = mira(p, d); pesar(torno('camisa', [(0, .10), (.052, .10), (.060, .12), (.060, .66 * L), (.050, .69 * L), (.022, .70 * L), (.022, .92 * L), (.038, .93 * L), (.038, L), (0, L)], 16, 'hierro_z', M), w); caja('cajon', M @ Matrix.Translation((0, 0, -.06)), (.11, .16, .34), 'hierro_z', w, .012); [pesar(torno('aro', [(.060, z - .016), (.072, z - .010), (.072, z + .010), (.060, z + .016)], 16, 'laton_z', M), w) for z in (.18, .40, .60)]
def redondo(A, B, w_, h, f):
    """Casco de góndola entre las y A y B: S(u, v, m), con u la vuelta desde arriba y v de proa a popa. f(v) es cuánto se ensancha, de 0 a 1."""
    def S(u, v, m=0): a = 2 * pi * u; e = .62; q = f(v); g = lambda x: math.copysign(abs(x) ** e, x); return V((g(sen(a)) * (w_ * q + m), mezcla(A, B, v), g(cos(a)) * (h * mezcla(.45, 1, q) + m) - .10 * h * (1 - q)))
    return S
