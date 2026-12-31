# El vuelo del Simurgh y el de Zmey Gorýnich: un aleteo lento que se repite, con la ola que recorre las alas y la cola, y lo exporta.
from taller import OBRA, PERSONAJE
import bpy, math
import numpy as np
from mathutils import Vector as V, Quaternion as Q
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig = bpy.data.objects['Esqueleto']; N = 72 if PERSONAJE == 'zmey' else 48  # los del Simurgh, los cuadros de «monta» de Rostam en animar.py
act = bpy.data.actions.new('aleteo'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; bpy.context.view_layer.objects.active = rig
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
def gira(n, x, y=0, z=0):
    r = rig.data.bones[n].matrix_local.to_quaternion(); q = Q((0, 0, 1), math.radians(z)) @ Q((0, 1, 0), math.radians(y)) @ Q((1, 0, 0), math.radians(x)); rig.pose.bones[n].rotation_quaternion = r.inverted() @ q @ r
def simurgh(S):
    gira('s_cuerpo', 2.5 * S(.30)); rig.pose.bones['s_cuerpo'].location = rig.data.bones['s_cuerpo'].matrix_local.to_3x3().inverted() @ V((0, 0, -.07 * S()))  # al bajar las alas, el cuerpo sube
    for l, s in (('l', -1), ('r', 1)):  # y positivo baja el ala derecha: cada tramo llega más tarde que el anterior
        gira('s_ala1_' + l, 0, s * (12 + 24 * S()), 0); gira('s_ala2_' + l, 0, s * (-6 + 13 * S(-.10)), s * -5 * S(-.05)); gira('s_ala3_' + l, 5 * S(-.10), s * (-4 + 20 * S(-.18)), s * -8 * S(-.10))
    gira('s_cuello1', -3 * S(.30)); gira('s_cuello2', 2.5 * S(.18), 0, 3 * S()); gira('s_cabeza', -2 * S(.25), 0, 5 * S(-.08))
    for k in range(4): gira(f's_cola{k + 1}', 2 + 6 * S(-.18 * k), 0, 3.5 * S(-.18 * k + .2))
def zmey(S):  # cada cuello se mece a su aire; el juego les añade el zarpazo de la dentellada
    gira('zmey', 1.5 * S(.30)); rig.pose.bones['zmey'].location = rig.data.bones['zmey'].matrix_local.to_3x3().inverted() @ V((0, 0, -.16 * S()))
    for l, s in (('l', -1), ('r', 1)): gira('ala1_' + l, 0, s * (4 + 13 * S())); gira('ala2_' + l, 0, s * (-2 + 9 * S(-.10)), s * -4 * S(-.05)); gira('ala3_' + l, 4 * S(-.10), s * (-2 + 13 * S(-.18)), s * -6 * S(-.10))
    for k in range(4): gira(f'cola{k + 1}', 4 * S(-.15 * k), 0, 6 * S(-.18 * k + .2))
    for k in (1, 2, 3):
        for i in range(4): gira(f'cuello{k}_{i + 1}', 2.5 * S(.33 * k - .12 * i), 0, 3 * S(.33 * k - .12 * i + .25))
        gira(f'cabeza{k}', -4 * S(.33 * k - .3), 0, -5 * S(.33 * k - .1))
for i in range(0, N + 1, 2):
    u = (i % N) / N; (zmey if PERSONAJE == 'zmey' else simurgh)(lambda d=0: math.sin(2 * math.pi * (u + d)))
    for b in rig.pose.bones: b.keyframe_insert('rotation_quaternion', frame=i); b.keyframe_insert('location', frame=i)
for im in [i for i in bpy.data.images if '_orm' in i.name]:  # como en animar.py: la sombra horneada entre pluma y pluma nunca baja del 55 %
    px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); px[0::4] = np.maximum(px[0::4], .55); im.pixels.foreach_set(px); im.update(); im.pack()
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='NONE')
