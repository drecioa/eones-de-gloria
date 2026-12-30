# Mueve los carros de Ramsés y Thor, a Rocinante y a Sleipnir: un galope que se repite, con las ruedas a la misma velocidad, y lo exporta.
from taller import OBRA, PERSONAJE
import bpy, math
from mathutils import Vector as V, Quaternion as Q
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig = bpy.data.objects['Esqueleto']; CARRO = PERSONAJE in ('carro', 'cabras'); N = 16; PASOS = 9; VECES = 2  # cuadros de una zancada, sextos de vuelta que da la rueda en ella (4,5 m) y zancadas antes de repetirse
def curva(ps, f):
    """Valor en la fase f (0 a 1) de una curva cerrada y suave por los puntos (fase, valor)."""
    n = len(ps); i = max(k for k in range(n) if ps[k][0] <= f); g = lambda k: (ps[k % n][0] + k // n, ps[k % n][1]); (x0, a), (x1, b), (x2, c), (x3, d) = [g(i + k) for k in (-1, 0, 1, 2)]
    h = x2 - x1; t = (f - x1) / h; m1, m2 = (c - a) / (x2 - x0) * h, (d - b) / (x3 - x1) * h; return b * (2 * t ** 3 - 3 * t * t + 1) + m1 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + m2 * (t ** 3 - t * t)
# grados de cada articulación: positivo lleva el casco hacia delante. El pie pisa de 0 a 0,28
MANO = dict(brazo=((0, 20), (.15, -2), (.28, -20), (.46, -10), (.64, 14), (.86, 30)), mano=((0, 14), (.15, 2), (.28, -10), (.46, 6), (.64, 40), (.86, 22)), canam=((0, 0), (.15, 0), (.28, -6), (.46, -80), (.64, -95), (.86, -18)), cascom=((0, 4), (.15, 26), (.28, -12), (.46, -58), (.64, -48), (.86, -6)))
PATA = dict(muslo=((0, 34), (.15, 8), (.28, -22), (.46, -16), (.64, 20), (.86, 42)), pata=((0, -4), (.15, 0), (.28, 8), (.46, -34), (.64, -46), (.86, -18)), canap=((0, 0), (.15, 4), (.28, -20), (.46, 40), (.64, 62), (.86, 18)), cascop=((0, 4), (.15, 24), (.28, -14), (.46, -56), (.64, -40), (.86, -4)))
FASE = dict(pr=0, pl=.10, mr=.38, ml=.50)  # galope: las dos patas, las dos manos y un momento en el aire
AIRE = 24 if PERSONAJE == 'sleipnir' else 0  # grados que se le levanta la cola: galopa por el cielo
if AIRE: FASE |= dict(pr2=.13, pl2=.23, mr2=.25, ml2=.37)  # el par de dentro acompaña al suyo
act = bpy.data.actions.new('galope'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; bpy.context.view_layer.objects.active = rig
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
def gira(n, x, y=0, z=0):
    r = rig.data.bones[n].matrix_local.to_quaternion(); q = Q((0, 0, 1), math.radians(z)) @ Q((0, 1, 0), math.radians(y)) @ Q((1, 0, 0), math.radians(x)); rig.pose.bones[n].rotation_quaternion = r.inverted() @ q @ r
def mueve(n, v): rig.pose.bones[n].location = rig.data.bones[n].matrix_local.to_3x3().inverted() @ V(v)
S = lambda f, d=0: math.sin(2 * math.pi * (f + d))
donde = lambda n: rig.pose.bones[n].matrix.translation - rig.data.bones[n].matrix_local.translation
for i in range(N * VECES + 1):
    u = (i % (N * VECES)) / N; f0 = u % 1; lento = u / VECES  # lento: una sola onda en todo el ciclo, para que las zancadas no sean iguales
    for n, d, g in (('a', 0, 1), ('b', .84, -1)) if CARRO else ((PERSONAJE[0], 0, 1),):  # el segundo va adelantado y se mece al revés, para que no parezcan una copia
        f = (f0 + d) % 1; F_ = 1 + .14 * g * S(lento)
        gira(n + '_cuerpo', 6.5 * F_ * S(f, -.02), 2.2 * S(f, .2) * g, 1.6 * S(lento, .1) * g); gira(n + '_pecho', 5 * S(f, .10)); gira(n + '_grupa', 11 * F_ * S(f, .55), 2 * S(f, .4) * g)  # el lomo se encoge y se estira
        gira(n + '_cuello', -2 + 11 * F_ * S(f, .45), 3 * S(lento, .3) * g, 4 * S(lento, .2) * g); gira(n + '_nuca', 1 + 8 * S(f, .40), 0, 5 * S(lento, .15) * g); gira(n + '_cabeza', 4 + 10 * F_ * S(f, .92), 4 * S(lento, .6) * g)
        for k, a, x, z, r in (('cola1', -44 - AIRE, 12, 7, 0), ('cola2', -8 - AIRE * .4, 16, 12, -.14), ('cola3', 4, 22, 16, -.28)): gira(f'{n}_{k}', a + x * S(f, r), 0, z * S(lento, r) + z * .5 * S(f, r + .2))
        for k, r in (('1', 0), ('2', .12)):
            for l, s in (('l', 1), ('r', -1)): gira(f'{n}_crin{k}_{l}', -16 + 14 * S(f, .30 + r), s * (-34 - 30 * S(f, .55 + r)))  # la crin salta con cada tranco
        for p, F in FASE.items():
            for k, c in (MANO if p[0] == 'm' else PATA).items(): gira(f'{n}_{k}_{p[1:]}', -curva(c, (f - F) % 1) * (1.18 if k in ('brazo', 'muslo') else 1.06) * (.8 if '2' in p else 1))
        mueve(n + '_cuerpo', (0, 0, 0)); bpy.context.view_layer.update()
        suelo = min(rig.pose.bones[f'{n}_casco{"m" if p[0] == "m" else "p"}_{p[1:]}'].matrix.translation.z for p in FASE) - .185; bote = -.02 + .085 * F_ * S(f, .02)
        mueve(n + '_cuerpo', (0, .05 * S(f, .3), max(bote, -suelo)))
    if CARRO:
        for l in 'lr': gira('rueda_' + l, i * PASOS * 60 / N)
        gira('carro', 1.6 * S(f0 * 2 % 1) + .8 * S(f0, .3), 2.2 * S(lento, .4) + 1.1 * S(f0 * 2 % 1, .3)); mueve('carro', (0, 0, .035 * abs(S(f0)) + .02 * abs(S(f0 * 2 % 1, .2))))
        bpy.context.view_layer.update(); a, b = donde('a_pecho').z, donde('b_pecho').z  # el yugo descansa en las dos cruces
        c = donde('yugo').z; gira('yugo', 0, -math.degrees(math.atan2(b - a, 1.12))); mueve('yugo', (0, 0, (a + b) / 2 - c + .01))
    for b in rig.pose.bones:
        b.keyframe_insert('rotation_quaternion', frame=i); b.keyframe_insert('location', frame=i)
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='NONE')
