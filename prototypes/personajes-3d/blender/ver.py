# Imagen de prueba del modelo, para revisar cada paso.
import bpy, math
from mathutils import Vector
def render(nombre, pos, mira, ancho=600, alto=900, lente=50, muestras=24):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
    cam = bpy.data.objects.new('_vcam', bpy.data.cameras.new('_v')); sc.collection.objects.link(cam)
    cam.data.lens = lente; cam.location = pos
    cam.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    for p, e, s in [((-2, -3, 3), 220, 1), ((2.5, -1.5, 2), 70, 1.5), ((1, 3, 2.6), 200, 1)]:
        l = bpy.data.objects.new('_vluz', bpy.data.lights.new('_v', 'AREA')); l.data.energy = e; l.data.size = s
        l.location = p; l.rotation_euler = (Vector((0, 0, 1.2)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (0.25, 0.28, 0.35, 1); bg.inputs[1].default_value = 0.6
    sc.render.engine = 'CYCLES'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.filepath = nombre; bpy.ops.render.render(write_still=True)
