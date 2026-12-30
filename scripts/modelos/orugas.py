# Reparte por las cadenas del Sherman las copias de la rueda, el bogie y el eslabón ya horneados, y las hace correr: «orugas» es lo que avanza un eslabón. Las ruedas, la torreta y el cañón los gira el juego, en tanque.ts.
from taller import OBRA
import bpy, bmesh, json
from mathutils import Matrix, Vector as V
bpy.ops.wm.open_mainfile(filepath=OBRA + '/horneado.blend'); sc = bpy.context.scene; sc.render.fps = 30
rig, o = bpy.data.objects['Esqueleto'], bpy.data.objects['Armadura']; cad = json.loads(sc['cadena']); n, k0 = cad['n'], cad['k0']
marco = lambda l, i: Matrix(cad['marcos'][l][i % (4 * n)])
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for l in 'lr':
    for k in range(n): b = rig.data.edit_bones.new(f'esl{k}_{l}'); b.head = (0, 0, 0); b.tail = (0, .05, 0); b.matrix = marco(l, 4 * k); b.parent = rig.data.edit_bones['tanque']
bpy.ops.object.mode_set(mode='OBJECT')
bm = bmesh.new(); bm.from_mesh(o.data); capa = bm.verts.layers.deform.verify(); g = lambda x: (o.vertex_groups.get(x) or o.vertex_groups.new(name=x)).index
def copia(de, a, M):
    vs = [v for v in bm.verts if de in v[capa]]; r = bmesh.ops.duplicate(bm, geom=[*vs, *{f for v in vs for f in v.link_faces}]); nuevos = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]
    for v in nuevos: v.co = M @ v.co; v[capa].clear(); v[capa][a] = 1
for de, a, d in json.loads(sc['copias']): copia(g(de), g(a), Matrix.Translation(d))
for l in 'lr':
    M0 = marco(l, 4 * k0).inverted(); base = g(f'esl0_{l}')
    if k0: # el horneado es el k0: pasa a llamarse así y el 0 es una copia más
        for v in bm.verts:
            if base in v[capa]: v[capa].clear(); v[capa][g(f'esl{k0}_{l}')] = 1
    for k in range(n):
        if k != k0: copia(g(f'esl{k0}_{l}'), g(f'esl{k}_{l}'), marco(l, 4 * k) @ M0)
bm.to_mesh(o.data); bm.free()
act = bpy.data.actions.new('orugas'); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act; W = {b.name: b.matrix_local for b in rig.data.bones}
for l in 'lr':
    for k in range(n):
        b = rig.pose.bones[f'esl{k}_{l}']; b.rotation_mode = 'QUATERNION'; previo = None
        for q in range(5):
            L = W[b.name].inverted() @ marco(l, 4 * k + q); p, r, _ = L.decompose(); previo and r.make_compatible(previo); previo = r.copy(); b.location, b.rotation_quaternion = p, r; b.keyframe_insert('location', frame=q * 2); b.keyframe_insert('rotation_quaternion', frame=q * 2)
sc.frame_end = 8; print('triangulos', sum(len(p.vertices) - 2 for p in o.data.polygons), 'paso', cad['paso'])
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_animation_mode='ACTIONS', export_yup=True, export_skins=True, export_morph=False, export_all_influences=False, export_optimize_animation_size=True, export_vertex_color='NONE')
