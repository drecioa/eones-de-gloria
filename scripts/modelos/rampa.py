# Anima la lancha de desembarco ya horneada: «rampa» la suelta de cerrada a caída. Los tirantes se estiran del poste a la rampa.
from taller import OBRA
import bpy, math
from mathutils import Matrix, Vector as V
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig = bpy.data.objects['Esqueleto']; R = {b.name: b.matrix_local.copy() for b in rig.data.bones}; act = bpy.data.actions.new('rampa'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
CIERRA = 109  # grados desde el suelo hasta cerrada, algo vencida hacia proa
# cae como un peso sobre su bisagra, golpea, rebota dos veces y se queda
CLAVES = [(0, 1), (2, .985), (4, .94), (6, .85), (8, .71), (10, .52), (12, .28), (14, 0), (16, .055), (18, .075), (20, .055), (22, 0), (24, .016), (26, 0)]
for f, k in CLAVES:
    G = Matrix.Translation(R['rampa'].translation) @ Matrix.Rotation(-math.radians(CIERRA) * k, 4, 'X') @ Matrix.Translation(-R['rampa'].translation)
    for n in ('rampa', 'tirante_l', 'tirante_r'):
        b = rig.pose.bones[n]; b.rotation_mode = 'QUATERNION'; W = R[n]
        if n == 'rampa': M = G @ W
        else:
            a, c = b.bone.head_local, b.bone.tail_local; d = G @ c - a; M = Matrix.Translation(a) @ ((c - a).rotation_difference(d).to_matrix() @ W.to_3x3()).to_4x4(); b.scale = (1, d.length / (c - a).length, 1); b.keyframe_insert('scale', frame=f)
        b.rotation_quaternion = (W.inverted() @ M).to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=f)
sc.frame_end = CLAVES[-1][0]
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='NONE')
