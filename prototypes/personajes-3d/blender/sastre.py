# Herramientas para vestir a cualquier personaje: recortan la armadura del propio cuerpo, la cosen y la pesan.
from taller import OBRA
import bpy, bmesh, math, random, sys
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
random.seed(7)
bpy.ops.wm.open_mainfile(filepath=OBRA + '/cuerpo.blend')
sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
cuerpo, rig = bpy.data.objects['Cuerpo'], bpy.data.objects['Cuerpo.rig']
rig.name = 'Esqueleto'

def mezcla(a, b, t): return a + (b - a) * t
def paso(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def activar(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

# --- cuerpo definitivo: sin ayudas, en coordenadas de mundo y con un solo material
activar(cuerpo)
for m in list(cuerpo.modifiers):
    if m.type == 'ARMATURE': cuerpo.modifiers.remove(m)
bpy.ops.object.convert(target='MESH')
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not cuerpo:
        for m in list(o.modifiers): o.modifiers.remove(m)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix()
HUESOS = [b.name for b in rig.data.bones]
for g in [g for g in cuerpo.vertex_groups if g.name not in HUESOS]: cuerpo.vertex_groups.remove(g)
H = {b.name: rig.matrix_world @ b.head_local for b in rig.data.bones}
T = {b.name: rig.matrix_world @ b.tail_local for b in rig.data.bones}
PEZON = []
for lado_ in (1, -1):
    ps = [p.center for p in cuerpo.data.polygons if 'nipple' in cuerpo.data.materials[p.material_index].name and p.center.x * lado_ > 0]
    PEZON.append(sum(ps, V()) / len(ps))
base = cuerpo.data.copy(); base_grupos = [g.name for g in cuerpo.vertex_groups]
arbol = BVHTree.FromPolygons([v.co.copy() for v in base.vertices], [tuple(p.vertices) for p in base.polygons])
kd = KDTree(len(base.vertices))
for v in base.vertices: kd.insert(v.co, v.index)
kd.balance()

# --- materiales provisionales; el horneado les da el detalle
COLOR = {'bronce': (.60, .36, .13, 1), 'acero': (.55, .56, .58, 1), 'cuero': (.13, .055, .028, 1), 'tela': (.30, .022, .02, 1), 'capa': (.24, .012, .016, 1),
         'crin': (.33, .02, .015, 1), 'madera': (.23, .12, .055, 1), 'esmalte': (.27, .018, .016, 1),
         'peto': (.55, .56, .58, 1), 'malla': (.16, .16, .18, 1), 'bandera': (.75, .72, .66, 1)}
MATS = {}
for n, c in COLOR.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.use_backface_culling = False
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = c
    p.inputs['Metallic'].default_value = 1 if n in ('bronce', 'acero', 'peto', 'malla') else 0
    p.inputs['Roughness'].default_value = .32 if n in ('bronce', 'acero', 'peto', 'malla') else .75
    MATS[n] = m
piezas = []
def objeto(nombre, bm, mat, liso=True):
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    me.materials.clear(); me.materials.append(MATS[mat])
    for p in me.polygons: p.use_smooth = liso; p.material_index = 0
    piezas.append(o); return o
def pesar(o, f):
    """f(punto) -> {hueso: peso}. Normaliza y sustituye los pesos que hubiera."""
    o.vertex_groups.clear()
    for v in o.data.vertices:
        w = {k: x for k, x in f(v.co).items() if x > .001}; s = sum(w.values())
        for k, x in w.items():
            (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([v.index], x / s, 'REPLACE')
def pesos_cuerpo(co):
    v = base.vertices[kd.find(co)[1]]
    return {base_grupos[g.group]: g.weight for g in v.groups}
def rigido(co):  # el torso de metal solo sigue a la columna
    w = {}
    for k, x in pesos_cuerpo(co).items():
        k = 'pelvis' if k.startswith('thigh') else 'spine_03' if k.split('_')[0] in ('clavicle', 'upperarm', 'neck', 'head') else k
        w[k] = w.get(k, 0) + x
    return w

def cortar(bm, f):
    """Quita la parte de la malla con f(punto) > 0 dejando un borde limpio."""
    d = {v: f(v.co) for v in bm.verts}
    for v in d: d[v] = -1e-5 if abs(d[v]) < 1e-5 else d[v]
    nuevos = set()
    for e in list(bm.edges):
        a, b = e.verts
        if d[a] * d[b] < 0:
            _, n = bmesh.utils.edge_split(e, a, d[a] / (d[a] - d[b])); nuevos.add(n); d[n] = 0
    for c in list(bm.faces):
        vs = [v for v in c.verts if v in nuevos]
        if len(vs) == 2 and not bm.edges.get(vs): bmesh.utils.face_split(c, vs[0], vs[1])
    bmesh.ops.delete(bm, geom=[c for c in bm.faces if sum(d[v] for v in c.verts) > 0], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
def trozo(quedar, cortes, sep, alisar=4, realce=None, subdiv=1):
    """Copia una zona del cuerpo, la separa de la piel y la recorta: así la armadura se ajusta sola."""
    bm = bmesh.new(); bm.from_mesh(base)
    bmesh.ops.delete(bm, geom=[c for c in bm.faces if not quedar(c.calc_center_median())], context='FACES')
    if subdiv: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=subdiv, use_grid_fill=True, smooth=.6)
    for _ in range(alisar): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    planos = [v for v in bm.verts if any((v.co - p).length < .035 for p in PEZON)]
    for _ in range(30): bmesh.ops.smooth_vert(bm, verts=planos, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) if planos else 0
    bm.normal_update()
    mov = [(v, v.co + v.normal * (sep + (realce(v.co, v.normal) if realce else 0))) for v in bm.verts]
    for v, c in mov: v.co = c
    for f in cortes: cortar(bm, f)
    # se queda solo con el trozo mas grande
    vistos, mejor = set(), []
    for v0 in bm.verts:
        if v0 in vistos: continue
        isla, pila = [], [v0]; vistos.add(v0)
        while pila:
            v = pila.pop(); isla.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in vistos: vistos.add(w); pila.append(w)
        if len(isla) > len(mejor): mejor = isla
    mejor = set(mejor)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in mejor], context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0045)  # funde las astillas que deja el corte
    bmesh.ops.triangulate(bm, faces=[c for c in bm.faces if len(c.verts) > 4])
    bm.normal_update(); return bm
def bordes(bm):
    es = {e for e in bm.edges if e.is_boundary}; lazos = []
    while es:
        e = es.pop(); l = [e.verts[0], e.verts[1]]
        while True:
            s = next((x for x in l[-1].link_edges if x in es), None)
            if not s: break
            es.discard(s); l.append(s.other_vert(l[-1]))
        if l[0] is l[-1]: l.pop()
        if len(l) > 8: lazos.append([v.co.copy() for v in l])
    return lazos
def tubo(nombre, lazo, r, mat, cerrado=True, lados=6, radios=None):
    for _ in range(3 if cerrado else 0): lazo = [(lazo[i - 1] + lazo[i] * 2 + lazo[(i + 1) % len(lazo)]) / 4 for i in range(len(lazo))]
    bm = bmesh.new(); n = len(lazo); aros = []; ref = None
    for i, c in enumerate(lazo):
        t = (lazo[(i + 1) % n] - lazo[i - 1]) if cerrado else (lazo[min(i + 1, n - 1)] - lazo[max(i - 1, 0)])
        t.normalize()
        ref = (ref - t * ref.dot(t)).normalized() if ref else t.orthogonal().normalized()
        s = t.cross(ref); rr = radios[i] if radios else r
        aros.append([bm.verts.new(c + (ref * math.cos(a) + s * math.sin(a)) * rr) for a in [2 * math.pi * k / lados for k in range(lados)]])
    for i in range(n if cerrado else n - 1):
        A, B = aros[i], aros[(i + 1) % n]
        if cerrado and i == n - 1:  # empareja el giro acumulado al cerrar
            k0 = min(range(lados), key=lambda k: (B[k].co - A[0].co).length); B = B[k0:] + B[:k0]
        for k in range(lados): bm.faces.new((A[k], A[(k + 1) % lados], B[(k + 1) % lados], B[k]))
    if not cerrado:
        bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return objeto(nombre, bm, mat)
def rejilla(nombre, fn, nu, nv, mat, cierra_u=False):
    bm = bmesh.new()
    g = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu if cierra_u else nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((g[i][j], g[(i + 1) % len(g)][j], g[(i + 1) % len(g)][j + 1], g[i][j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return objeto(nombre, bm, mat)
def grosor(o, g):
    m = o.modifiers.new('g', 'SOLIDIFY'); m.thickness = g; m.offset = 1; activar(o); bpy.ops.object.modifier_apply(modifier='g')
def torno(nombre, perfil, seg, mat, eje):
    """Revoluciona perfil [(radio, altura)] y lo lleva con la matriz eje (z = altura)."""
    n = len(perfil) - 1
    o = rejilla(nombre, lambda u, v: eje @ V((perfil[round(v * n)][0] * math.cos(2 * math.pi * u), perfil[round(v * n)][0] * math.sin(2 * math.pi * u), perfil[round(v * n)][1])), seg, n, mat, True)
    return o
def radio(a, z, sep, arb=arbol):
    d = V((math.sin(a), -math.cos(a), 0)); o = V((0, .0, z))
    h = arb.ray_cast(o + d * .6, -d); return ((h[0] - o).length if h[0] else .1) + sep
def contorno(alturas, arb=arbol):
    """Radio máximo del cuerpo en cada dirección entre varias alturas, suavizado."""
    r = [max(radio(2 * math.pi * i / 72, z, 0, arb) for z in alturas) for i in range(72)]
    r = [sum(r[(i + k) % 72] for k in range(-3, 4)) / 7 for i in range(72)]
    def en(a):
        x = (a / (2 * math.pi) * 72) % 72; i = int(x); return mezcla(r[i], r[(i + 1) % 72], x - i)
    return en
baja = lambda z0, z1, k: (lambda c: (lambda s, d: {'pelvis': 1 - s, 'thigh_l': s * d, 'thigh_r': s * (1 - d)})(k * paso(0, 1, (z0 - c.z) / (z0 - z1)), .5 + .5 * math.tanh(c.x / .10)))
def quitar(o, fuera):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[c for c in bm.faces if all(fuera(v.co) for v in c.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def cadena(nombre, puntos, padre):
    """Fila de huesos nueva, para telas que cuelgan."""
    activar(rig); bpy.ops.object.mode_set(mode='EDIT'); inv = rig.matrix_world.inverted()
    for i in range(len(puntos) - 1):
        b = rig.data.edit_bones.new(f'{nombre}_{i+1}'); b.head = inv @ puntos[i]; b.tail = inv @ puntos[i + 1]
        b.parent = rig.data.edit_bones[padre if i == 0 else f'{nombre}_{i}']; b.use_connect = i > 0
    bpy.ops.object.mode_set(mode='OBJECT')
def capa(arboles, cadera, dz=0, ex=1, vuelo=.085):
    """Capa plisada con huesos propios. dz baja los hombros y ex estrecha respecto a los de Aquiles."""
    cadena('capa', [V((0, .16, z + dz)) for z in (1.50, 1.24, .98, .72, .46)], 'spine_03')
    def espalda(x, z):
        h = [k[0].y for k in (a.ray_cast(V((x, .6, z)), V((0, -1, 0))) for a in arboles) if k[0] and k[0].y > -.12]
        return max(h) if h else -.02
    def tela(u, v):
        a = u * 2 - 1
        x = a * mezcla(.185, .27, v ** .8) * ex; z = mezcla(1.572 - .035 * abs(a) ** 2 - .05 * (1 - abs(a)) ** 2, .46, v)
        y = espalda(max(-.17, min(.17, x)), max(z, 1.06) + dz) + .022
        y = mezcla(y, max(y, cadera(math.pi) + vuelo), paso(0, .40, v)) + .02 * v
        pl = mezcla(.004, .030, paso(0, .6, v)); f = a * 15 + .9 * math.sin(a * 4 + 1) + .5 * v
        return V((x + pl * .35 * math.cos(f), y + pl * math.sin(f) - .05 * abs(a) ** 3 * v, z + dz + .010 * math.sin(a * 9) * v))
    o = rejilla('capa', tela, 90, 34, 'capa')
    for _ in range(2):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.4, use_axis_x=True, use_axis_y=True, use_axis_z=True); bm.to_mesh(o.data); bm.free()
    def pc(p):
        if p.z - dz > 1.46: return {'spine_03': 1}
        k = (1.46 + dz - p.z) / .26; i = min(3, int(k)); f = paso(0, 1, min(1, k - i))
        return {('spine_03' if i == 0 else f'capa_{i}'): 1 - f, f'capa_{i+1}': f}
    pesar(o, pc)
def agarre(l):
    """Centro del puño y eje del arma que sujeta, del meñique al índice."""
    m = H['hand_' + l]; dr = (H['middle_01_' + l] - m).normalized(); idx = (H['index_01_' + l] - H['pinky_01_' + l]).normalized()
    palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    q = Matrix.Translation(mezcla(m, H['middle_01_' + l], .85) + palma * .034) @ (idx - dr * idx.dot(dr) * .6).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return q
def terminar(extras):
    """Ata todo al esqueleto y guarda."""
    print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
    for o in [cuerpo] + [bpy.data.objects[n] for n in extras] + piezas:
        m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    sc['piezas'] = [o.name for o in piezas]
    bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
