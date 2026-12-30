# Nodos de material y horneado en texturas para el navegador. Los usan hornear.py y astillero.py, después de abrir su archivo.
from taller import OBRA
import bpy
sc = bpy.context.scene
def activar(*os):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active = os[0]
class N:
    """Atajo para montar nodos."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.m = m
    def n(s, tipo, salida=0, **kw):
        x = s.t.nodes.new('ShaderNode' + tipo)
        for k, v in kw.items():
            if k.startswith('i_'):
                k = k[2:]; k = int(k) if k.isdigit() else k.replace('_', ' ')
                if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
                else: x.inputs[k].default_value = v
            else: setattr(x, k, v)
        return x.outputs[salida]
    def ruido(s, esc, det=6, asp=.55, coord=None): return s.n('TexNoise', 0, i_Vector=coord or s.obj, i_Scale=esc, i_Detail=det, i_Roughness=asp)
    def rampa(s, x, a, b, c=0., d=1.): return s.n('MapRange', 0, i_0=x, i_1=a, i_2=b, i_3=c, i_4=d)
    def op(s, o, a, b=0., c=0.): return s.n('Math', 0, operation=o, i_0=a, i_1=b, i_2=c)
    def mez(s, f, a, b): 
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    @property
    def obj(s): return s.n('TexCoord', 3)
    def ao(s, dist, dentro=False): return s.n('AmbientOcclusion', 1, i_Distance=dist, inside=dentro, samples=8)
def C(r, g, b): return (r, g, b, 1)

sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin_type = 'EXTEND'; sc.render.bake.margin = 64; sc.render.bake.use_selected_to_active = False
def hornear(o, nombre, tam, f, reducido):
    """Pinta en texturas lo que devuelve f(material, nodos): color, rugosidad, metal y altura. reducido: lado final del color y del resto."""
    imgs = {k: bpy.data.images.new(f'{nombre}_{k}', tam, tam, alpha=False) for k in ('color', 'orm', 'normal')}
    for k in ('orm', 'normal'): imgs[k].colorspace_settings.name = 'Non-Color'
    sal = []
    for sl in o.material_slots:
        if sl.material.users > 1: sl.material = sl.material.copy()
        s = N(sl.material); img = next((n.image for n in s.t.nodes if n.type == 'TEX_IMAGE' and n.image), None)
        s.t.nodes.clear(); s.img = img
        ao, c, ru, me, al, fuerza = f(sl.material.name.split('.')[0] if nombre == 'armadura' else sl.material.name, s)
        orm = s.t.nodes.new('ShaderNodeCombineColor')
        for i, v in enumerate((ao, ru, me)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, orm.inputs[i])
            else: orm.inputs[i].default_value = v
        em = s.t.nodes.new('ShaderNodeEmission'); pr = s.t.nodes.new('ShaderNodeBsdfPrincipled'); out = s.t.nodes.new('ShaderNodeOutputMaterial')
        s.t.links.new(s.n('Bump', 0, i_Height=al, i_Distance=fuerza, i_Strength=.8), pr.inputs['Normal'])
        ti = s.t.nodes.new('ShaderNodeTexImage'); s.t.nodes.active = ti; sal.append((s.t, em, pr, out, ti, {'color': c, 'orm': orm.outputs[0]}))
    activar(o)
    for k in ('color', 'orm', 'normal'):
        for t, em, pr, out, ti, src in sal:
            ti.image = imgs[k]
            if k == 'normal': t.links.new(pr.outputs[0], out.inputs[0])
            else: t.links.new(src[k], em.inputs[0]); t.links.new(em.outputs[0], out.inputs[0])
        sc.cycles.samples = 4 if k != 'normal' else 2
        sc.view_settings.view_transform = 'Standard'
        bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT')
        lado = reducido[k != 'color']; imgs[k].scale(lado, lado)
        imgs[k].filepath_raw = f'{OBRA}/{nombre}_{k}.png'; imgs[k].file_format = 'PNG'; imgs[k].save()
    m = bpy.data.materials.new(nombre); s = N(m); pr = s.t.nodes['Principled BSDF']; m.use_backface_culling = nombre == 'cuerpo'
    s.t.links.new(s.n('TexImage', 0, image=imgs['color']), pr.inputs['Base Color'])
    sep = s.t.nodes.new('ShaderNodeSeparateColor'); s.t.links.new(s.n('TexImage', 0, image=imgs['orm']), sep.inputs[0])
    s.t.links.new(sep.outputs[1], pr.inputs['Roughness']); s.t.links.new(sep.outputs[2], pr.inputs['Metallic'])
    s.t.links.new(s.n('NormalMap', 0, i_Color=s.n('TexImage', 0, image=imgs['normal'])), pr.inputs['Normal'])
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = s.t.nodes.new('ShaderNodeGroup'); gn.node_tree = g; s.t.links.new(sep.outputs[0], gn.inputs[0])
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
