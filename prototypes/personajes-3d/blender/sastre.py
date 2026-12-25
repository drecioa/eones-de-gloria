# Herramientas para vestir a cualquier personaje: recortan la armadura del propio cuerpo, la cosen y la pesan.
from taller import OBRA, PERSONAJE, TUNICA
import bpy, bmesh, math, random, sys, json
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
def capa(arboles, cadera, dz=0, ex=1, vuelo=.015, mat='capa'):
    """Capa plisada con huesos propios. dz baja los hombros y ex estrecha respecto a los de Aquiles."""
    def espalda(x, z):
        h = [k[0].y for k in (a.ray_cast(V((x, .6, z)), V((0, -1, 0))) for a in arboles) if k[0] and k[0].y > -.12]
        return max(h) if h else -.02
    # se ciñe a la espalda y desde lo que más sobresale por encima cae a plomo; solo se aparta para salvar la cadera
    faldas = superficie(*[o.name for o in piezas])  # descansa sobre las faldas que ya lleve puestas
    def falda(z): return max([k[0].y for t in faldas for x in (-.16, -.08, 0, .08, .16) if (k := t.ray_cast(V((x * ex, .7, z)), V((0, -1, 0))))[0]], default=-.05) + .02
    BAJ = [1.60 - .02 * i for i in range(60)]; PERFIL = []; tope = -.05
    for z in BAJ:
        aqui = max(espalda(x, max(z, 1.06) + dz) for x in (-.11, 0, .11)); baja_ = z + dz < ZH - .42; tope = max(tope, aqui, cadera(math.pi) + vuelo if baja_ else -.05, falda(z + dz) if baja_ else -.05); PERFIL.append(tope)
    for _ in range(6): PERFIL = [max(p, (PERFIL[max(0, i - 1)] + p + PERFIL[min(59, i + 1)]) / 3) for i, p in enumerate(PERFIL)]
    def caida(z): t = max(0, min(58.999, (1.60 - z) / .02)); i = int(t); return mezcla(PERFIL[i], PERFIL[i + 1], t - i)
    def tela(u, v):
        a = u * 2 - 1
        x = a * mezcla(.185, .27, v ** .8) * ex; z = mezcla(1.572 - .035 * abs(a) ** 2 - .05 * (1 - abs(a)) ** 2, .46, v)
        y = mezcla(espalda(max(-.17, min(.17, x)), max(z, 1.06) + dz), caida(z), paso(0, .10, v)) + .022
        pl = mezcla(.004, .030, paso(0, .6, v)); f = a * 15 + .9 * math.sin(a * 4 + 1) + .5 * v
        return V((x + pl * .35 * math.cos(f), y + pl * math.sin(f) - .05 * abs(a) ** 3 * v, z + dz + .010 * math.sin(a * 9) * v))
    # tres filas de huesos: la física de capa.ts las mueve en la página
    ZS = [1.50, 1.29, 1.08, .87, .66, .46]; col = lambda c, z: mezcla(.150, .215, (1.572 - z) / 1.112) * ex * (c - 2)
    for c in (1, 2, 3): cadena(f'capa{c}', [V((col(c, z), caida(z) + .022, z + dz)) for z in ZS], 'spine_03')
    o = rejilla('capa', tela, 90, 34, mat)
    for _ in range(2):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.4, use_axis_x=True, use_axis_y=True, use_axis_z=True); bm.to_mesh(o.data); bm.free()
    for v in o.data.vertices:  # y donde algo de lo que lleva puesto aún asome, la tela pasa por encima
        h = [k[0].y for t in faldas if (k := t.ray_cast(V((v.co.x, .7, v.co.z)), V((0, -1, 0))))[0]]
        if h: v.co.y = min(max(v.co.y, max(h) + .010), v.co.y + .06)
    def pc(p):
        if p.z - dz > 1.50: return {'spine_03': 1}
        k = (1.50 + dz - p.z) / .208; i = min(4, int(k)); f = paso(0, 1, min(1, k - i)); w = {}
        u = max(-1, min(1, p.x / col(3, p.z - dz)))
        for c, s in ((2, 1 - abs(u)), (3 if u > 0 else 1, abs(u))):
            for n, x in (('spine_03' if i == 0 else f'capa{c}_{i}', 1 - f), (f'capa{c}_{i+1}', f)): w[n] = w.get(n, 0) + s * x
        return w
    pesar(o, pc)
def agarre(l):
    """Centro del puño y eje del arma que sujeta, del meñique al índice."""
    m = H['hand_' + l]; dr = (H['middle_01_' + l] - m).normalized(); idx = (H['index_01_' + l] - H['pinky_01_' + l]).normalized()
    palma = dr.cross(idx).normalized(); palma = -palma if palma.z > 0 else palma
    q = Matrix.Translation(mezcla(m, H['middle_01_' + l], .85) + palma * .034) @ (idx - dr * idx.dot(dr) * .6).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return q
def sandalia(l, mat='cuero'):
    """Tiras cortadas del propio pie y una suela con su contorno."""
    s = 1 if l == 'l' else -1
    pie = lambda p, s=s: p.x * s > 0 and p.z < .14
    for i, (y0, y1) in enumerate([(-.155, -.130), (-.115, -.095), (-.080, -.058), (-.040, -.015)]):
        fy = lambda p: p.y + .35 * (p.z - .03)
        bm = trozo(pie, [lambda p, a=y0: a - fy(p), lambda p, a=y1: fy(p) - a, lambda p: .004 - p.z], .004, 1)
        o = objeto(f'tira{l}{i}', bm, mat); grosor(o, .003); pesar(o, pesos_cuerpo)
    planta = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .035]
    cx = sum(p.x for p in planta) / len(planta); cy = (min(p.y for p in planta) + max(p.y for p in planta)) / 2
    cont = []
    for i in range(40):
        a = 2 * math.pi * i / 40; dd = V((math.cos(a), math.sin(a)))
        cont.append(max((V((p.x - cx, p.y - cy)).length for p in planta if V((p.x - cx, p.y - cy)).length > .01 and V((p.x - cx, p.y - cy)).normalized().dot(dd) > .985), default=.05) + .006)
    cont = [(cont[i - 1] + 2 * cont[i] + cont[(i + 1) % 40]) / 4 for i in range(40)]
    niv = [(0, .004), (1, .004), (1, -.014), (0, -.014)]
    o = rejilla(f'suela_{l}', lambda u, v: V((cx + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.cos(2 * math.pi * u), cy + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.sin(2 * math.pi * u), niv[round(v * 3)][1])), 40, 3, mat, True)
    pesar(o, lambda p, l=l: ({'ball_' + l: 1} if p.y < -.15 else {'foot_' + l: 1}))
def cupula(nombre, c, eje, radios, tope, mat, peso):
    """Casquete elipsoidal: la punta mira hacia eje y se abre hasta el ángulo tope."""
    q = Matrix.Translation(c) @ eje.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    f = lambda u, v: q @ V((radios[0] * math.sin(tope * v) * math.cos(2 * math.pi * u), radios[1] * math.sin(tope * v) * math.sin(2 * math.pi * u), radios[2] * math.cos(tope * v)))
    o = rejilla(nombre, f, 24, 8, mat, True); pesar(o, peso); return [f(i / 24, 1) for i in range(24)]
def escarpe(l, mat='acero', launas=.05):
    """Zapato cerrado que envuelve el pie."""
    s = 1 if l == 'l' else -1
    pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .13]; ya, yb = min(p.y for p in pie) - .022, max(p.y for p in pie) + .010
    cor = []
    for i in range(25):
        yy = mezcla(ya + .02, yb - .02, i / 24); f = [p for p in pie if abs(p.y - yy) < .012]; b = [p for p in f if p.z < .05]
        cor.append((sum((min(p.x for p in b), max(p.x for p in b))) / 2, (max(p.x for p in b) - min(p.x for p in b)) / 2 + .008, min(max(.105, H['foot_' + l].z + .012), max(p.z for p in f) + .010)))
    for _ in range(3): cor = [tuple((cor[max(0, i - 1)][j] + 2 * cor[i][j] + cor[min(24, i + 1)][j]) / 4 for j in range(3)) for i in range(25)]
    def forma(u, v):
        cx, w, z = cor[round(v * 24)]; a = math.pi * (u * 1.24 - .12); cierre = min(1, (max(.0001, v) / .16)) ** .5 * min(1, ((1.0001 - v) / .10)) ** .5
        r = 1 + launas * (1 - (v * 11) % 1) * (v < .62)  # launas
        return V((cx + w * math.cos(a) * cierre * r, mezcla(ya, yb, v), max(.0, math.sin(a)) * z * mezcla(.45, 1, cierre) * r + .002))
    pesar(rejilla('escarpe_' + l, forma, 16, 24, mat), lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)})

# --- piezas para vestir personajes nuevos; las medidas salen de sus huesos
ACABADO = {'mats': {}, 'piel': {}}
def material(nombre, tipo, oscuro, claro, **op):
    """Material propio de un personaje. tipo: metal, tela, cuero, pelo, laca o piedra; hornear.py le da el detalle."""
    ACABADO['mats'][nombre] = dict(tipo=tipo, oscuro=oscuro, claro=claro, **op)
    m = MATS['acero' if tipo == 'metal' else 'tela'].copy(); m.name = nombre; MATS[nombre] = m
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*claro, 1)
ZH, ZC, ZR, ZN = H['upperarm_l'].z, H['thigh_l'].z, H['calf_l'].z, H['neck_01'].z  # hombro, cadera, rodilla y cuello
ZT = mezcla(ZC, H['spine_02'].z, .75)  # talle
arbT = BVHTree.FromPolygons([v.co.copy() for v in base.vertices], [tuple(p.vertices) for p in base.polygons if abs(p.center.x) < H['upperarm_l'].x + .02 and p.center.z > ZC - .04])
cen = lambda a, r, z, y=0: V((r * math.sin(a), y - r * math.cos(a), z))  # punto a ángulo a (0 = frente) y radio r
def silueta(z0, z1):
    """Radio del torso según ángulo y altura, suavizado entre z0 y z1."""
    zs = [mezcla(z0, z1, i / 8) for i in range(9)]; cs = [contorno((z - .015, z, z + .015), arbT) for z in zs]
    def r(a, z):
        t = max(0, min(7.999, (z - z0) / (z1 - z0) * 8)); i = int(t); return mezcla(cs[i](a), cs[i + 1](a), t - i)
    return r
talle = silueta(ZC - .02, ZH - .14)
def largo(p):
    """Peso de faldas y túnicas: de la pelvis a los muslos y, bajo la rodilla, a las pantorrillas."""
    s = (.62 if TUNICA else .92) * paso(0, 1, (ZC + .02 - p.z) / (ZC * .27)); d = .5 + .5 * math.tanh(p.x / (.17 if TUNICA else .10)); c = (.55 if TUNICA else .85) * paso(ZR + .06, ZR - .22, p.z)
    return {'pelvis': 1 - s, 'thigh_l': s * d * (1 - c), 'thigh_r': s * (1 - d) * (1 - c), 'calf_l': s * d * c, 'calf_r': s * (1 - d) * c}
tronco = lambda p: rigido(p) if p.z > ZC + .04 else largo(p)
cabeza = lambda p: {'head': 1}
def por_brazo(p):
    """0 en el hombro, 1 en el codo y 2 en la muñeca; negativo en el tronco y las piernas."""
    l = 'l' if p.x > 0 else 'r'; h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]
    dentro = 60 * (abs(p.x) - abs(h.x) - max(0, min(h.z - m.z, h.z - p.z)) * abs(m.x - h.x) / (h.z - m.z) + .085)  # hasta dónde llega el costado a esa altura
    t2 = (p - c).dot((m - c).normalized()) / (m - c).length
    return min(dentro, 1 + t2 if t2 > 0 else min(1, (p - h).dot((c - h).normalized()) / (c - h).length))
def prenda(nombre, mat, z0, z1, sep=.008, mangas=.0, escote=(.085, .10), alisar=6, realce=None, ribete=None):
    """Ropa ceñida cortada del cuerpo, entre dos alturas y hasta donde lleguen las mangas."""
    cu = lambda c: 1 - math.sqrt((c.x / escote[0]) ** 2 + ((c.y + .02) / .10) ** 2 + ((c.z - ZN) / escote[1]) ** 2)
    ma = lambda c: por_brazo(c) - mangas
    bm = trozo(lambda c: z0 - .04 < c.z < ZN + .06 and ma(c) < .25, [cu, ma, lambda c: z0 - c.z, lambda c: c.z - z1], sep, alisar, realce)
    lz = bordes(bm); o = objeto(nombre, bm, mat); pesar(o, pesos_cuerpo)
    if ribete:
        for i, l in enumerate(lz): pesar(tubo(f'{nombre}_r{i}', l, .005, ribete), pesos_cuerpo)
    return o
def faldon(nombre, mat, z0, z1, vuelo=.07, pliegues=20, amp=.015, sep=.012, abre=None, paño=None):
    """Falda o túnica larga. abre = (centro, semiancho) en grados deja una abertura; paño = (material, semiancho) tiñe una banda por delante."""
    ini, arco = (0, 2 * math.pi) if not abre else (math.radians(abre[0] + abre[1]), 2 * math.pi - 2 * math.radians(abre[1]))
    def f(u, v):
        a = ini + arco * u; z = mezcla(z0, z1, v)
        r = max(talle(a, max(z, ZC)), talle(a, ZC) * paso(z0 + .001, ZC, z)) + sep + vuelo * v + v ** .7 * amp * math.sin(pliegues * a + 1.2 * math.sin(3 * a)) + v * amp * .5 * math.sin(9 * a)
        return cen(a, r, z + .008 * math.sin(7 * a) * v)
    o = rejilla(nombre, f, 150, max(10, round((z0 - z1) / .045)), mat, not abre); pesar(o, tronco)
    if paño: teñir(o, paño[0], lambda p: p.y < 0 and abs(math.atan2(p.x, -p.y)) < math.radians(paño[1]))
    return f
def banda(nombre, mat, z0, z1, sep, panza=.006, ribete=None, peso=None):
    f = lambda u, v: cen(2 * math.pi * u, talle(2 * math.pi * u, mezcla(z0, z1, v)) + sep + panza * math.sin(math.pi * v), mezcla(z0, z1, v))
    o = rejilla(nombre, f, 64, 5, mat, True); grosor(o, .003); pesar(o, peso or tronco)
    if ribete:
        for v in (0, 1): pesar(tubo(f'{nombre}_r{v}', [f(i / 64, v) for i in range(64)], .0045, ribete), peso or tronco)
def aro(nombre, l, hueso, sig, t0, t1, sep, mat, ribete=None, abre=0):
    """Brazalete o caña de bota alrededor de un miembro. abre lo ensancha hacia t1."""
    h, c = H[f'{hueso}_{l}'], H[f'{sig}_{l}']; d = (c - h).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); L = (c - h).length
    def f(u, v):
        a = 2 * math.pi * u; q = h + d * L * mezcla(t0, t1, v); r = x * math.cos(a) + y * math.sin(a); k = arbol.ray_cast(q, r)
        return q + r * (min(.12, k[3] if k[0] else .05) + sep + abre * v)
    o = rejilla(f'{nombre}_{l}', f, 24, 5, mat, True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data); bm.free(); w = lambda p: {f'{hueso}_{l}': 1}; grosor(o, .003); pesar(o, w)
    if ribete:
        for v in (0, 1): pesar(tubo(f'{nombre}_{l}r{v}', [f(i / 24, v) for i in range(24)], .0045, ribete), w)
def caer(x, y, sep, arboles=None):
    """Altura a la que una prenda apoya sobre los hombros."""
    k = [h[0].z for h in (a.ray_cast(V((x, y, ZN + .03)), V((0, 0, -1))) for a in (arboles or [arbol])) if h[0]]
    return (max(k) if k else ZH - .3) + sep
def teñir(o, mat, dentro):
    """Da otro material a los polígonos cuyo centro cumple dentro(p): no añade otra capa que se enrede con la de debajo."""
    o.data.materials.append(MATS[mat]); k = len(o.data.materials) - 1
    for p in o.data.polygons:
        if dentro(p.center): p.material_index = k
def collar(nombre, mat, r0, r1, sep=.014, caida=.0, ribete=None, nv=8, sobre=(), anillos=(), ancho=.25):
    """Collar ancho o esclavina: disco que apoya en pecho, hombros y espalda. anillos da un material a cada fila; ancho lo estira hacia los hombros."""
    def f(u, v):
        a = 2 * math.pi * u; r = mezcla(r0, r1, v); x, y = r * math.sin(a) * (1 + ancho * v), -.018 - r * math.cos(a) * .92
        return V((x, y, max(ZH - .20, min(ZN + .035 - .02 * v, caer(x, y, sep, [arbol, *sobre]))) - caida * v * v))
    P = [[f(i / 64, j / nv) for j in range(nv + 1)] for i in range(64)]
    def aparta(p):  # que ni la piel ni la ropa de debajo asomen
        for a in (arbol, *sobre):
            q, n, _, d = a.find_nearest(p)
            if q and n.dot(q - V((0, 0, q.z))) > 0 and (p - q).dot(n) < sep and d < .12: p = q + n * sep
        return p
    for _ in range(6): P = [[aparta(p) for p in f_] for f_ in P]; P = [[(P[i - 1][j] + P[(i + 1) % 64][j] + P[i][j] * 2 + P[i][max(0, j - 1)] + P[i][min(nv, j + 1)]) / 6 for j in range(nv + 1)] for i in range(64)]
    P = [[aparta(p) for p in f_] for f_ in P]; g = lambda u, v: P[round(u * 64) % 64][round(v * nv)]
    w = lambda p: {'spine_03': 1 - (k := .6 * paso(H['upperarm_l'].x * .7, H['upperarm_l'].x * 1.15, abs(p.x))), ('clavicle_l' if p.x > 0 else 'clavicle_r'): k}
    o = rejilla(nombre, g, 64, nv, mat, True)
    for m in dict.fromkeys(anillos): o.data.materials.append(MATS[m])
    if anillos:
        k = KDTree(64 * nv)
        for i in range(64):
            for j in range(nv): k.insert((P[i][j] + P[(i + 1) % 64][j] + P[i][j + 1] + P[(i + 1) % 64][j + 1]) / 4, j)
        k.balance()
        for p in o.data.polygons: p.material_index = 1 + list(dict.fromkeys(anillos)).index(anillos[k.find(p.center)[1]])
    grosor(o, .004); pesar(o, w)
    if ribete:
        for v in (0, 1): pesar(tubo(f'{nombre}_r{v}', [g(i / 64, v) for i in range(64)], .006, ribete), w)
    return g, w
def mechones(nombre, raices, color, ancho=.006, caida=.0, var=.3):
    """Pelo, barba, piel o plumas: láminas finas [(raíz, dirección, largo)] con el color en los vértices."""
    bm = bmesh.new(); cs = []
    for p, d, L in raices:
        d = d.normalized(); lat = d.cross(V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.3, .3)))).normalized(); k = random.uniform(1 - var, 1 + var); L *= random.uniform(.85, 1.1)
        vs = [bm.verts.new(p + d * L * s - V((0, 0, 1)) * caida * s * s + lat * sg * ancho * (1 - .8 * s * s)) for s in (0, .5, 1) for sg in (-1, 1)]
        cs += [tuple(c * k * q for c in color) + (1,) for q in (.45, .45, .85, .85, 1.15, 1.15)]
        for j in (0, 2): bm.faces.new((vs[j], vs[j + 1], vs[j + 3], vs[j + 2]))
    o = objeto('crin_' + nombre, bm, 'crin'); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cs): ca.data[i].color = c
    return o
def lamelar(nombre, mat, z0, z1, filas, sep, salto=.010, abre=0):
    """Coraza de filas solapadas, de arriba (z1) abajo (z0)."""
    def f(u, v):
        a = 2 * math.pi * u; k = min(filas - 1, int(v * filas)); fr = v * filas - k; z = mezcla(z1, z0, v)
        return cen(a, talle(a, z) + sep + salto * fr + abre * v, z)
    pesar(rejilla(nombre, f, 64, filas * 4, mat, True), tronco)
    return f
def colgante(nombre, mat, g, an, z0, z1, filas, sep, ribete=None, abre=.05, salto=.010):
    """Escarcela: panel curvo de filas solapadas que cuelga de la cintura, centrado en g grados."""
    def f(u, v):
        w = u * 2 - 1; a = math.radians(g + w * an); k = min(filas - 1, int(v * filas)); fr = v * filas - k
        return cen(a, talle(a, ZC) + sep + abre * v + salto * fr + .010 * (1 - w * w), mezcla(z0, z1, v))
    o = rejilla(nombre, f, 10, filas * 4, mat); grosor(o, .004); pesar(o, largo)
    if ribete: pesar(tubo(nombre + 'r', [f(0, k / 12) for k in range(12)] + [f(k / 10, 1) for k in range(11)] + [f(1, 1 - k / 12) for k in range(1, 13)], .005, ribete, False), largo)
def hombrera(nombre, mat, l, ancho, alto, filas, sep=.03, ribete=None, salto=.010):
    """Panel de filas solapadas que cuelga del hombro."""
    s = 1 if l == 'l' else -1; h, c = H['upperarm_' + l], H['lowerarm_' + l]; d = (c - h).normalized()
    fuera = V((s * .75, 0, .66)); fuera = (fuera - d * fuera.dot(d)).normalized(); lado = d.cross(fuera)
    def f(u, v):
        w = u * 2 - 1; a = w * ancho; k = min(filas - 1, int(v * filas)); r = .062 + sep + salto * (v * filas - k) + .015 * v
        return h + d * (alto * v - .045) + fuera * (r * math.cos(a) - .012) + lado * r * math.sin(a) * 1.1
    pw = lambda p: {'upperarm_' + l: .45 + .55 * paso(-.02, .08, (p - h).dot(d)), 'clavicle_' + l: .55 - .55 * paso(-.02, .08, (p - h).dot(d))}
    o = rejilla(f'{nombre}_{l}', f, 14, filas * 4, mat); grosor(o, .004); pesar(o, pw)
    if ribete: pesar(tubo(f'{nombre}_{l}r', [f(0, k / 10) for k in range(11)] + [f(k / 14, 1) for k in range(1, 15)] + [f(1, 1 - k / 10) for k in range(1, 11)] + [f(1 - k / 14, 0) for k in range(1, 14)], .005, ribete), pw)
def craneo():
    """Elipsoide que envuelve la cabeza: centro, radios y altura de los ojos."""
    ojos = [v.co for v in bpy.data.objects['Eyes'].data.vertices]; zo = sum(p.z for p in ojos) / len(ojos); gi = base_grupos.index('head')
    cab = [v.co for v in base.vertices if v.co.z > zo - .02 and any(g.group == gi and g.weight > .5 for g in v.groups)]; alta = [p for p in cab if p.z > zo + .03]
    y0, y1 = min(p.y for p in alta), max(p.y for p in cab)
    return V((0, (y0 + y1) / 2 + .002, zo + .035)), max(p.x for p in alta), (y1 - y0) / 2, max(p.z for p in cab) - zo - .035, zo
CR, CX, CY, CZ, ZO = craneo()
def concha(nombre, mat, borde, sep=.015, abre=0, nu=96, nv=26, ceja=0, peso=cabeza):
    """Casco, gorro o peluca: cúpula sobre el cráneo que baja hasta borde(grados), con 0 al frente."""
    def f(u, v):
        g = u * 360 - 180; a = math.radians(g); zb = borde(g); L = .6
        if v < L:
            t = v / L * math.pi / 2; k, z = math.sin(t), max(zb, CR.z + (CZ + sep) * math.cos(t))
        else:
            t = (v - L) / (1 - L); z = mezcla(CR.z, zb, t) if zb < CR.z else zb; k = 1 + abre * t
        return V((k * (CX + sep) * math.sin(a), CR.y - k * (CY + sep) * math.cos(a), z))
    o = rejilla(nombre, f, nu, nv, mat, True); grosor(o, .004); pesar(o, peso); return f
def superficie(*nombres):
    """Mallas ya hechas, para apoyar otras encima."""
    return [BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in (bpy.data.objects[n] for n in nombres)]
def eje_escudo():
    e, m = H['lowerarm_l'], H['hand_l']; da = (m - e).normalized(); fu = V((.8, 0, .6)); fu = (fu - da * fu.dot(da)).normalized()
    return Matrix.Translation(mezcla(e, m, .55) + fu * .075) @ Matrix((da.cross(fu).normalized(), da, fu)).transposed().to_4x4()
def tallo(q, nombre, perfil, mat, mano, seg=12): return pesar(torno(nombre, perfil, seg, mat, q), lambda p: {'hand_' + mano: 1})
def cinta(nombre, mat, z, alto, sep, ribete=None):
    """Diadema alrededor de la cabeza."""
    f = lambda u, v: V(((CX + sep) * math.sin(2 * math.pi * u), CR.y - (CY + sep) * math.cos(2 * math.pi * u), z + alto * (v - .5)))
    o = rejilla(nombre, f, 48, 2, mat, True); grosor(o, .004); pesar(o, cabeza)
    if ribete:
        for v in (0, 1): pesar(tubo(f'{nombre}r{v}', [f(i / 48, v) for i in range(48)], .003, ribete), cabeza)
def barba(color, largo_, densidad=3, ancho=.006, caida=.0):
    """Barba y bigote que nacen de la cara. largo_(p) da el largo del mechón en cada punto."""
    r = []
    for p in base.polygons:
        c, n = p.center, p.normal; x, z = abs(c.x), c.z - ZO
        if n.y > .35 or c.y > CR.y or not -.135 < z < -.012 or x > .085: continue
        if z > (-.050 if x < .050 else -.018 - .6 * (.08 - x)) or (x < .026 and -.092 < z < -.066) or (x < .010 and z > -.056): continue
        for _ in range(densidad): r.append((c + V((random.uniform(-.004, .004), 0, random.uniform(-.004, .004))) - n * .003, n * .45 + V((c.x * 2, -.05, -1)), largo_(c)))
    pesar(mechones('barba', r, color, ancho, caida), cabeza)
def esfera(nombre, c, r, mat, peso, esc=(1, 1, 1)):
    pesar(torno(nombre, [(r * math.sin(math.pi * i / 8), -r * math.cos(math.pi * i / 8)) for i in range(9)], 14, mat, Matrix.Translation(c) @ Matrix.Diagonal((*esc, 1))), peso)
def filo(q, nombre, mat, mano, z0, z1, ancho, curva=0, grueso=.006, forma=lambda v: 1 if v < .85 else ((1 - v) / .15) ** .6):
    """Hoja de sección lenticular a lo largo del eje del arma."""
    def f(u, v):
        a = 2 * math.pi * u; w = ancho * forma(v) + .0004
        return q @ V((w * math.copysign(abs(math.cos(a)) ** 1.2, math.cos(a)) + curva * v * v, grueso * (1 - .6 * v) * math.copysign(abs(math.sin(a)) ** 1.6, math.sin(a)), mezcla(z0, z1, v)))
    pesar(rejilla(nombre, f, 12, 24, mat, True), lambda p: {'hand_' + mano: 1})
def bloque(nombre, mat, eje, medidas, peso, bisel=.008):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*medidas, 1)))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=2, affect='EDGES'); bm.transform(eje); pesar(objeto(nombre, bm, mat, False), peso)
def ver_prueba():
    if '--ver' in sys.argv:
        import ver
        z = ZH * .62
        ver.render(OBRA + '/a1.png', (-2.4, -3.6, ZH + .1), (0, 0, z), 520, 720, 50, 8)
        ver.render(OBRA + '/a2.png', (1.6, 3.8, ZH + .1), (0, 0, z), 520, 720, 50, 8)
        ver.render(OBRA + '/a3.png', (-.3, -.95, ZO + .06), (0, 0, ZO - .06), 520, 720, 50, 8)
def fuera_cabeza(*nombres):
    for n in nombres: bpy.data.objects.remove(bpy.data.objects[n])

def terminar(extras=('Eyes', 'Eyebrows', 'Eyelashes', 'Hair')):
    """Ata todo al esqueleto y guarda."""
    extras = [n for n in extras if n in bpy.data.objects]; sc['acabado'] = json.dumps(ACABADO)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o not in [cuerpo, *piezas] and o.name not in extras]: bpy.data.objects.remove(o)
    print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
    for o in [cuerpo] + [bpy.data.objects[n] for n in extras] + piezas:
        m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    sc['piezas'] = [o.name for o in piezas]
    bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
