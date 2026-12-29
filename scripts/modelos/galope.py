# Mueve el carro de Ramsés: un galope que se repite, con las ruedas a la misma velocidad, y lo exporta.
from taller import OBRA
import bpy, math
from mathutils import Vector as V, Quaternion as Q
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig = bpy.data.objects['Esqueleto']; N = 16; PASOS = 9  # cuadros de una zancada, y sextos de vuelta que da la rueda en ella: 4,5 m
def curva(ps, f):
    """Valor en la fase f (0 a 1) de una curva cerrada y suave por los puntos (fase, valor)."""
    n = len(ps); i = max(k for k in range(n) if ps[k][0] <= f); g = lambda k: (ps[k % n][0] + k // n, ps[k % n][1]); (x0, a), (x1, b), (x2, c), (x3, d) = [g(i + k) for k in (-1, 0, 1, 2)]
    h = x2 - x1; t = (f - x1) / h; m1, m2 = (c - a) / (x2 - x0) * h, (d - b) / (x3 - x1) * h; return b * (2 * t ** 3 - 3 * t * t + 1) + m1 * (t ** 3 - 2 * t * t + t) + c * (3 * t * t - 2 * t ** 3) + m2 * (t ** 3 - t * t)
# grados de cada articulación: positivo lleva el casco hacia delante. El pie pisa de 0 a 0,28
MANO = dict(brazo=((0, 20), (.15, -2), (.28, -20), (.46, -10), (.64, 14), (.86, 30)), mano=((0, 14), (.15, 2), (.28, -10), (.46, 6), (.64, 40), (.86, 22)), canam=((0, 0), (.15, 0), (.28, -6), (.46, -80), (.64, -95), (.86, -18)), cascom=((0, 4), (.15, 26), (.28, -12), (.46, -58), (.64, -48), (.86, -6)))
PATA = dict(muslo=((0, 34), (.15, 8), (.28, -22), (.46, -16), (.64, 20), (.86, 42)), pata=((0, -4), (.15, 0), (.28, 8), (.46, -34), (.64, -46), (.86, -18)), canap=((0, 0), (.15, 4), (.28, -20), (.46, 40), (.64, 62), (.86, 18)), cascop=((0, 4), (.15, 24), (.28, -14), (.46, -56), (.64, -40), (.86, -4)))
FASE = dict(pr=0, pl=.10, mr=.38, ml=.50)  # galope: las dos patas, las dos manos y un momento en el aire
act = bpy.data.actions.new('galope'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; bpy.context.view_layer.objects.active = rig
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
gira = lambda n, g, eje=(1, 0, 0): rig.pose.bones[n].__setattr__('rotation_quaternion', (lambda r: r.inverted() @ Q(eje, math.radians(g)) @ r)(rig.data.bones[n].matrix_local.to_quaternion()))
mueve = lambda n, v: setattr(rig.pose.bones[n], 'location', rig.data.bones[n].matrix_local.to_3x3().inverted() @ V(v))
S = lambda f, d=0: math.sin(2 * math.pi * (f + d))
for i in range(N + 1):
    f0 = (i % N) / N
    for n, d in (('a', 0), ('b', .94)):  # el segundo va un poco adelantado, para que no parezcan una copia
        f = (f0 + d) % 1; gira(n + '_cuerpo', 3.2 * S(f, -.02)); gira(n + '_pecho', 2.5 * S(f, .10)); gira(n + '_grupa', 5 * S(f, .55)); gira(n + '_cuello', -9 + 5 * S(f, .45)); gira(n + '_nuca', -5 + 4 * S(f, .40)); gira(n + '_cabeza', 10 + 5 * S(f, .95))
        for k, a, x in (('cola1', -26, 6), ('cola2', -14, 9), ('cola3', -6, 12)): gira(f'{n}_{k}', a + x * S(f, {'1': 0, '2': -.12, '3': -.24}[k[-1]]))
        for p, F in FASE.items():
            for k, c in (MANO if p[0] == 'm' else PATA).items(): gira(f'{n}_{k}_{p[1]}', -curva(c, (f - F) % 1))
        mueve(n + '_cuerpo', (0, 0, 0)); bpy.context.view_layer.update()
        suelo = min((rig.pose.bones[f'{n}_casco{"m" if p[0] == "m" else "p"}_{p[1]}'].matrix @ V((0, 0, 0))).z for p in FASE) - .185
        mueve(n + '_cuerpo', (0, 0, -.03 + .045 * S(f, .02) - min(0, suelo - .03 + .045 * S(f, .02))))
    for l in 'lr': gira('rueda_' + l, i * PASOS * 60 / N)
    gira('carro', .7 * S(f0 * 2 % 1)); mueve('carro', (0, 0, .012 * S(f0 * 3 % 1))); gira('yugo', 1.5 * S(f0, .1)); mueve('yugo', (0, 0, .02 * S(f0, .1)))
    for b in rig.pose.bones:
        b.keyframe_insert('rotation_quaternion', frame=i); b.keyframe_insert('location', frame=i)
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='NONE')
