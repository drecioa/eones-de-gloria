# Viste el cuerpo: coraza, faldellín, grebas, brazales, sandalias, casco, capa, escudo y lanza. Todo es geometría propia.
from taller import TALLER
import bpy, bmesh, math, random, sys
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
random.seed(7)
bpy.ops.wm.open_mainfile(filepath=TALLER + '/w/cuerpo.blend')
sc = bpy.context.scene
for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
cuerpo, rig = bpy.data.objects['Cuerpo'], bpy.data.objects['Cuerpo.rig']
rig.name = 'Aquiles'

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
         'crin': (.33, .02, .015, 1), 'madera': (.23, .12, .055, 1), 'esmalte': (.27, .018, .016, 1)}
MATS = {}
for n, c in COLOR.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.use_backface_culling = False
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = c
    p.inputs['Metallic'].default_value = 1 if n in ('bronce', 'acero') else 0
    p.inputs['Roughness'].default_value = .32 if n in ('bronce', 'acero') else .75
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

# --- coraza musculada
def radio(a, z, sep, arb=arbol):
    d = V((math.sin(a), -math.cos(a), 0)); o = V((0, .0, z))
    h = arb.ray_cast(o + d * .6, -d); return ((h[0] - o).length if h[0] else .1) + sep
CAD = [max(radio(2 * math.pi * i / 72, z, 0) for z in (1.04, 1.0, .96, .92, .88)) for i in range(72)]
CAD = [sum(CAD[(i + k) % 72] for k in range(-3, 4)) / 7 for i in range(72)]
def cadera(a):
    x = (a / (2 * math.pi) * 72) % 72; i = int(x); return mezcla(CAD[i], CAD[(i + 1) % 72], x - i)
def musculo(c, n):
    falta = cadera(math.atan2(c.x, -c.y)) + .004 - math.hypot(c.x, c.y)  # el borde se abre hasta cubrir las caderas
    return relieve(c, n) + max(0, falta) * (1 - paso(1.05, 1.13, c.z))
def relieve(c, n):
    if n.y > .1: return .006 * math.exp(-((abs(c.x) - .09) / .05) ** 2) * paso(1.2, 1.4, c.z)
    f = -n.y; x = abs(c.x); g = lambda a, s: math.exp(-(a / s) ** 2)
    abd = paso(1.10, 1.13, c.z) * (1 - paso(1.33, 1.36, c.z)) * g(x, .10)
    r = .009 * abd * (1 - g(x, .011)) * (1 - .9 * max(g(c.z - z, .010) for z in (1.165, 1.225, 1.285)))
    r += .012 * g((x - .085) / 1.3, .065) * g(c.z - 1.415, .055)  # pectorales
    r -= .007 * g(c.z - (1.335 + .25 * x), .010) * g(x - .08, .08)  # pliegue bajo el pecho
    r -= .005 * g(x, .010) * paso(1.33, 1.38, c.z) * (1 - paso(1.48, 1.52, c.z))
    r -= .006 * g(x - (.115 - .25 * (1.2 - c.z)), .012) * paso(1.05, 1.09, c.z) * (1 - paso(1.28, 1.34, c.z))
    return r * f
cuello = lambda c: 1 - math.sqrt((c.x / .118) ** 2 + ((c.y + .035) / .125) ** 2 + ((c.z - 1.625) / .125) ** 2)
sisa = lambda c: (abs(c.x) - .186) + .10 * (c.z - 1.45) - .30 * max(0, 1.40 - c.z)
bajo = lambda c: (1.055 - .03 * math.exp(-(c.x / .10) ** 2)) - c.z
torso = lambda c: .9 < c.z < 1.66 and abs(c.x) < .30
bm = trozo(torso, [cuello, sisa, bajo], .014, 5, musculo)
lazos = bordes(bm)
coraza = objeto('coraza', bm, 'bronce'); pesar(coraza, rigido)
for i, l in enumerate(lazos): pesar(tubo(f'ribete{i}', l, .0065, 'bronce'), rigido)
arbC = BVHTree.FromPolygons([v.co.copy() for v in coraza.data.vertices], [tuple(p.vertices) for p in coraza.data.polygons])

# --- túnica y pteruges
baja = lambda z0, z1, k: (lambda c: (lambda s, d: {'pelvis': 1 - s, 'thigh_l': s * d, 'thigh_r': s * (1 - d)})(k * paso(0, 1, (z0 - c.z) / (z0 - z1)), .5 + .5 * math.tanh(c.x / .10)))
def falda(u, v):
    a = 2 * math.pi * u; z = mezcla(1.07, .70, v)
    r = cadera(a) + mezcla(-.012, .035, v) + v * .016 * math.sin(26 * a + 1.2 * math.sin(3 * a)) + v * .008 * math.sin(11 * a)
    return V((r * math.sin(a), -r * math.cos(a), z + .008 * math.sin(7 * a) * v))
o = rejilla('tunica', falda, 156, 14, 'tela', True); pesar(o, baja(1.05, .78, .92))
def tira(nombre, eje, ancho, largo, pt, mat='cuero'):
    """Tira de cuero con remate de bronce. pt(s, t): s a lo ancho (-1..1), t a lo largo (0..1)."""
    o = rejilla(nombre, lambda u, v: pt((u * 2 - 1), v), 2, 6, mat); grosor(o, .0045)
    c = pt(0, .90); n = (pt(1, .9) - pt(-1, .9)).cross(pt(0, 1) - pt(0, .8)).normalized()
    if n.dot(c - eje) < 0: n = -n
    q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = c + n * .004
    s = torno(nombre + 'r', [(0, .008), (.009, .006), (.015, 0)], 8, 'bronce', q)
    return o, s
for capa_, (n, largo, sep, fase) in enumerate([(22, .23, .050, 0), (22, .28, .036, .5)]):
    for i in range(n):
        a = 2 * math.pi * (i + fase) / n
        def pt(s, t, a=a):
            r = cadera(a) + mezcla(.004 if capa_ else .012, sep, paso(0, .5, t)) + .012 * t
            w = .031 * s * (1 if t < .95 else .8)
            return V((r * math.sin(a) + w * math.cos(a), -r * math.cos(a) + w * math.sin(a), mezcla(1.045, 1.045 - largo, t)))
        for o in tira(f'ptf{capa_}{i}', V((0, 0, .95)), .06, largo, pt): pesar(o, baja(1.05, .78, .92))

# --- hombros, brazales, grebas y sandalias
for l, s in (('l', 1), ('r', -1)):
    h, c = H['upperarm_' + l], H['lowerarm_' + l]; d = (c - h).normalized()
    fuera = V((s * .75, 0, .66)); fuera = (fuera - d * fuera.dot(d)).normalized(); lado = d.cross(fuera)
    for i in range(9):
        a = math.radians(-112 + 28 * i)
        def pt(w, t, a=a):
            q = h + d * mezcla(-.035, .115, t); r0 = fuera * math.cos(a) + lado * math.sin(a); tt = -fuera * math.sin(a) + lado * math.cos(a)
            k = arbol.ray_cast(q + r0 * .3, -r0); r = min(.115, (k[0] - q).length if k[0] else .07) + .012 + .012 * t
            return q + r0 * r + tt * w * .025
        for o in tira(f'pth{l}{i}', h, .05, .15, pt): pesar(o, lambda p, l=l, h=h, d=d: {'upperarm_' + l: .35 + .65 * paso(-.03, .06, (p - h).dot(d)), 'spine_03': .65 - .65 * paso(-.03, .06, (p - h).dot(d))})
    # brazal
    e, m = H['lowerarm_' + l], H['hand_' + l]; da = (m - e).normalized(); L = (m - e).length
    ta = lambda p, e=e, da=da: (p - e).dot(da)
    cerca = lambda p, e=e, da=da: ((p - e) - da * (p - e).dot(da)).length < .09 and -.02 < (p - e).dot(da) < L + .06
    bm = trozo(cerca, [lambda p: .07 - ta(p), lambda p: ta(p) - (L - .012)], .007, 3)
    lz = bordes(bm); o = objeto('brazal_' + l, bm, 'cuero'); pesar(o, pesos_cuerpo)
    for i, z in enumerate(lz): pesar(tubo(f'rb{l}{i}', z, .005, 'bronce'), pesos_cuerpo)
    # greba
    k, t = H['calf_' + l], H['foot_' + l]
    cerca = lambda p, s=s: p.x * s > 0 and .08 < p.z < .60
    sub = lambda p: p.z - (.505 + (.05 if p.y < k.y - .02 else .05 * paso(.03, -.02, p.y - k.y)))
    bm = trozo(cerca, [sub, lambda p: .118 - p.z], .009, 4, lambda c, n: .005 * max(0, -n.y) ** 3)
    lz = bordes(bm); o = objeto('greba_' + l, bm, 'bronce'); pesar(o, lambda p, l=l: {'calf_' + l: 1})
    for i, z in enumerate(lz): pesar(tubo(f'rg{l}{i}', z, .0055, 'bronce'), lambda p, l=l: {'calf_' + l: 1})
    # sandalia: tiras cortadas del propio pie y una suela con su contorno
    pie = lambda p, s=s: p.x * s > 0 and p.z < .14
    for i, (y0, y1) in enumerate([(-.155, -.130), (-.115, -.095), (-.080, -.058), (-.040, -.015)]):
        fy = lambda p: p.y + .35 * (p.z - .03)
        bm = trozo(pie, [lambda p, a=y0: a - fy(p), lambda p, a=y1: fy(p) - a, lambda p: .004 - p.z], .004, 1)
        o = objeto(f'tira{l}{i}', bm, 'cuero'); grosor(o, .003); pesar(o, pesos_cuerpo)
    planta = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .035]
    cx = sum(p.x for p in planta) / len(planta); cy = (min(p.y for p in planta) + max(p.y for p in planta)) / 2
    cont = []
    for i in range(40):
        a = 2 * math.pi * i / 40; dd = V((math.cos(a), math.sin(a)))
        cont.append(max((V((p.x - cx, p.y - cy)).length for p in planta if V((p.x - cx, p.y - cy)).length > .01 and V((p.x - cx, p.y - cy)).normalized().dot(dd) > .985), default=.05) + .006)
    cont = [(cont[i - 1] + 2 * cont[i] + cont[(i + 1) % 40]) / 4 for i in range(40)]
    niv = [(0, .004), (1, .004), (1, -.014), (0, -.014)]
    o = rejilla(f'suela_{l}', lambda u, v: V((cx + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.cos(2 * math.pi * u), cy + cont[round(u * 40) % 40] * niv[round(v * 3)][0] * math.sin(2 * math.pi * u), niv[round(v * 3)][1])), 40, 3, 'cuero', True)
    pesar(o, lambda p, l=l: ({'ball_' + l: 1} if p.y < -.15 else {'foot_' + l: 1}))

# --- casco ático con penacho
ojos = [v.co for v in bpy.data.objects['Eyes'].data.vertices]; ZO = sum(p.z for p in ojos) / len(ojos)
gi = cuerpo.vertex_groups['head'].index
cab = [v.co for v in base.vertices if v.co.z > ZO - .02 and any(g.group == gi and g.weight > .5 for g in v.groups)]
x1 = max(p.x for p in cab if p.z > ZO + .03); y0, y1 = min(p.y for p in cab if p.z > ZO + .03), max(p.y for p in cab); zt = max(p.z for p in cab)
C = V((0, (y0 + y1) / 2 + .002, ZO + .035)); RX, RY, RZ = x1 + .017, (y1 - y0) / 2 + .019, zt - C.z + .02
print('ojos', ZO, 'cabeza', x1, y0, y1, zt)
BORDE = [(0, .040), (20, .034), (34, .016), (40, -.030), (47, -.080), (56, -.098), (68, -.080), (80, -.040), (92, -.022), (106, -.045), (120, -.085), (150, -.100), (180, -.104)]
def borde(g):
    g = abs(g)
    for (a, za), (b, zb) in zip(BORDE, BORDE[1:]):
        if g <= b: return ZO + mezcla(za, zb, paso(a, b, g))
def casco(u, v, extra=0):
    g = u * 360 - 180; a = math.radians(g); zb = borde(g); hz = V((math.sin(a), -math.cos(a)))
    LIM = .62  # parte de v que ocupa la cúpula
    if v < LIM:
        f = v / LIM * math.pi / 2; k, z = math.sin(f), C.z + RZ * math.cos(f)
        if z < zb: z = zb
    else:
        t = (v - LIM) / (1 - LIM); z = mezcla(C.z, zb, t); k = 1; bj = max(0, C.z - z)
        atras = paso(100, 150, abs(g)); k -= (1 - atras) * 1.1 * bj * (1 if abs(g) > 30 else 0) + atras * (.9 * bj - 34 * bj * bj * paso(.07, .15, bj))
    # ceja en relieve y arista
    e = extra + .0045 * math.exp(-((z - (ZO + .062 + .018 * math.cos(2 * a) * (abs(g) < 90))) / .006) ** 2) * (abs(g) < 100)
    return V((C.x + (RX * k + e * k) * hz.x, C.y + (RY * k + e * k) * hz.y, z + (extra * (1 - k) if v < LIM else 0)))
o = rejilla('casco', casco, 112, 32, 'bronce', True)
bm = bmesh.new(); bm.from_mesh(o.data); lz = [l for l in bordes(bm)]; bm.free()
enc = lambda p: {'head': 1}
grosor(o, .0035); pesar(o, enc)
for l in lz: pesar(tubo('ribete_casco', l, .004, 'bronce', lados=6), enc)
def cresta(t, h):  # t: 0 frente, 1 nuca; sigue la línea media del casco
    f = mezcla(math.radians(-52), math.radians(126), t); r = V((0, math.sin(f), math.cos(f)))
    p = C + V((0, r.y * (RY + h), r.z * (RZ + h)))
    return p, r
riel = [cresta(i / 24, .006)[0] for i in range(25)]
pesar(tubo('riel', riel, .011, 'bronce', False, 8), enc)
alto = lambda t: .085 * (.55 + .45 * paso(0, .25, t)) * (1 - .25 * paso(.75, 1, t))
def nucleo(u, v):
    p, r = cresta(v, .012); a = (u - .5) * 2; h = alto(v) * .80 * (1 - a * a) ** .5 if abs(a) < 1 else 0
    return p + r * h + V((a * .012 * (1 if h else 1), 0, 0))
pesar(rejilla('crin_nucleo', nucleo, 8, 40, 'crin'), enc)
bm = bmesh.new()
for i in range(170):
    for k in range(5):
        t = (i + random.random()) / 170; p, r = cresta(t, .012); L = alto(t) * random.uniform(.9, 1.08); x = (k - 2) * .0055 + random.uniform(-.002, .002)
        tg = V((0, r.z, -r.y)); w = .005; q = random.uniform(-.25, .25); lat = V((x * 1.1 + random.uniform(-.004, .004), 0, 0)); ap = tg * .02 * random.uniform(.2, 1.4)
        b0 = p + V((x, 0, 0)); an = tg * w + V((w * q * 2, 0, 0))
        vs = [bm.verts.new(b0 + r * L * s + lat * s * s + ap * s * s + sg * an * (1 - .75 * s * s)) for s in (0, .55, 1) for sg in (-1, 1)]
        for j in (0, 2): bm.faces.new((vs[j], vs[j + 1], vs[j + 3], vs[j + 2]))
pesar(objeto('crin', bm, 'crin'), enc)

# --- capa con cadena de huesos propia
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
zc = [1.50, 1.24, .98, .72, .46]; inv = rig.matrix_world.inverted()
for i in range(4):
    b = rig.data.edit_bones.new(f'capa_{i+1}'); b.head = inv @ V((0, .16, zc[i])); b.tail = inv @ V((0, .16, zc[i + 1]))
    b.parent = rig.data.edit_bones['spine_03' if i == 0 else f'capa_{i}']; b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')
def espalda(x, z):
    h = [k[0].y for k in (a.ray_cast(V((x, .6, z)), V((0, -1, 0))) for a in (arbol, arbC)) if k[0] and k[0].y > -.12]
    return max(h) if h else -.02
def capa(u, v):
    a = u * 2 - 1; s = paso(0, .22, v)
    x = a * mezcla(.185, .27, v ** .8); z = mezcla(1.572 - .035 * abs(a) ** 2 - .05 * (1 - abs(a)) ** 2, .46, v)
    y = espalda(max(-.17, min(.17, x)), max(z, 1.06)) + .022
    y = mezcla(y, max(y, cadera(math.pi) + .085), paso(0, .40, v)) + .02 * v
    pl = mezcla(.004, .030, paso(0, .6, v)); f = a * 15 + .9 * math.sin(a * 4 + 1) + .5 * v
    return V((x + pl * .35 * math.cos(f), y + pl * math.sin(f) - .05 * abs(a) ** 3 * v, z + .010 * math.sin(a * 9) * v))
o = rejilla('capa', capa, 90, 34, 'capa')
for _ in range(2):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.4, use_axis_x=True, use_axis_y=True, use_axis_z=True); bm.to_mesh(o.data); bm.free()
def pc(p):
    if p.z > 1.46: return {'spine_03': 1}
    k = (1.46 - p.z) / .26; i = min(3, int(k)); f = paso(0, 1, min(1, k - i))
    return {('spine_03' if i == 0 else f'capa_{i}'): 1 - f, f'capa_{i+1}': f}
pesar(o, pc)
for s in (1, -1):
    p = V((s * .150, 0, 1.6)); h = arbC.ray_cast(p + V((0, -.03, .2)), V((0, 0, -1))); h2 = h[0] or V((s * .15, -.03, 1.58))
    q = Matrix.Translation(h2 + V((0, 0, .002))) @ V((0, -.3, 1)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(torno('broche', [(0, .016), (.010, .015), (.013, .009), (.021, .011), (.026, .006), (.027, 0)], 20, 'bronce', q), rigido)

# --- lanza y escudo, rígidos en su hueso
m = H['hand_r']; dr = (H['middle_01_r'] - m).normalized(); PM = mezcla(m, H['middle_01_r'], .85)
idx = (H['index_01_r'] - H['pinky_01_r']).normalized()
palma = dr.cross(idx).normalized()
if palma.z > 0: palma = -palma
centro = PM + palma * .034; ejeL = (idx - dr * idx.dot(dr) * .6).normalized()
q = Matrix.Translation(centro) @ ejeL.to_track_quat('Z', 'Y').to_matrix().to_4x4()
mano = lambda p: {'hand_r': 1}
pesar(torno('asta', [(0, -.92), (.0115, -.92), (.0125, -.4), (.0135, 0), (.0125, .6), (.010, 1.02), (0, 1.02)], 12, 'madera', q), mano)
pesar(torno('empunadura', [(.0138, -.10), (.0158, -.095), (.0158, .095), (.0138, .10)], 12, 'cuero', q), mano)
pesar(torno('regaton', [(0, -1.08), (.006, -1.03), (.011, -.99), (.016, -.97), (.014, -.90), (.0125, -.89)], 10, 'bronce', q), mano)
pesar(torno('cubo', [(.0112, .97), (.017, .975), (.017, .99), (.013, 1.0), (.011, 1.06), (.007, 1.10)], 12, 'bronce', q), mano)
def hoja(u, v):
    z = mezcla(1.07, 1.40, v); an = .034 * math.sin(math.pi * min(1, v * 1.02) ** .62) ** .9 if 0 < v < 1 else .001
    a = u * 2 * math.pi; x = an * math.copysign(abs(math.cos(a)) ** 1.3, math.cos(a)); y = .0065 * (1 - .7 * v) * math.copysign(abs(math.sin(a)) ** 2.2, math.sin(a))
    return q @ V((x, y, z))
pesar(rejilla('hoja', hoja, 12, 16, 'acero', True), mano)

e, m = H['lowerarm_l'], H['hand_l']; da = (m - e).normalized(); cen = mezcla(e, m, .55)
fu = V((.8, 0, .6)); fu = (fu - da * fu.dot(da)).normalized()
q = Matrix.Translation(cen + fu * .075) @ Matrix((da.cross(fu).normalized(), da, fu)).transposed().to_4x4()
if q.to_3x3().determinant() < 0: print('OJO espejo')
R = .43; prof = lambda r: .085 * (1 - (r / R) ** 2)
ant = lambda p: {'lowerarm_l': 1}
pesar(torno('escudo', [(r, prof(r)) for r in [0, .05, .1, .15, .2, .25, .3, .345]], 72, 'esmalte', q), ant)
pesar(torno('escudo_aro', [(.343, prof(.345) - .002), (.343, prof(.345) + .005), (.352, prof(.352) + .007), (.36, prof(.36) + .004), (.40, .017), (.425, .012), (.437, .004), (.434, -.006), (.42, -.008), (.35, prof(.35) - .012)], 72, 'bronce', q), ant)
dorso = torno('escudo_dorso', [(r, prof(r) - .012) for r in [0, .1, .2, .3, .35]], 72, 'cuero', q); dorso.data.flip_normals(); pesar(dorso, ant)  # mira hacia el brazo
pesar(torno('umbo', [(0, .118), (.02, .116), (.04, .108), (.055, .096), (.062, .088), (.075, .089), (.082, .080)], 40, 'bronce', q), ant)
bm = bmesh.new()  # estrella de dieciséis puntas repujada
N = 16; arr = []
for i in range(2 * N):
    a = math.pi * i / N; r = (.30 if i % 4 == 0 else .20) if i % 2 == 0 else .105
    arr.append((r, a))
def pp(r, a, h): return q @ V((r * math.cos(a), r * math.sin(a), prof(r) + h))
for i in range(0, 2 * N, 2):
    r, a = arr[i]; b = math.pi / N
    A, B, D = pp(.075, a - b, .001), pp(.105, a - b, .001), pp(r, a, .0015); E, F = pp(.105, a + b, .001), pp(.075, a + b, .001); G = pp(.08, a, .010); K = pp((r + .1) / 2, a, .008)
    vs = [bm.verts.new(x) for x in (A, B, D, E, F, G, K)]
    for c in ((0, 1, 6, 5), (1, 2, 6), (2, 3, 6), (3, 4, 5, 6)): bm.faces.new([vs[j] for j in c])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
pesar(objeto('estrella', bm, 'bronce', False), ant)

# --- quitar lo que la ropa tapa para que nada asome
def quitar(o, fuera):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[c for c in bm.faces if all(fuera(v.co) for v in c.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
def tapado(p):
    if abs(p.x) < .3 and .86 < p.z < 1.62 and max(cuello(p), sisa(p)) < (-.12 if cuello(p) > sisa(p) else -.02) and sisa(p) < -.02 and (p.z > 1.0 or abs(p.x) < .3) : return True
    return .14 < p.z < .50 and abs(p.x) < .35
quitar(cuerpo, tapado)
bm = bmesh.new(); bm.from_mesh(bpy.data.objects['Hair'].data)

for v in bm.verts:  # recoge la melena hacia la nuca para que salga por debajo del casco
    k = mezcla(1, .62, paso(ZO - .26, ZO - .07, v.co.z)); v.co.x *= k; v.co.y = mezcla(C.y + .055, v.co.y, k)
cortar(bm, lambda p: p.z - (ZO - .07)); cortar(bm, lambda p: (C.y + .02 + .25 * max(0, ZO - .10 - p.z)) - p.y); cortar(bm, lambda p: 1.44 - p.z)
bm.to_mesh(bpy.data.objects['Hair'].data); bm.free()
from collections import Counter
print(Counter({o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in piezas + [cuerpo, bpy.data.objects['Hair']]}).most_common(12))
print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
for o in [cuerpo] + [bpy.data.objects[n] for n in ('Eyes', 'Eyebrows', 'Eyelashes', 'Hair')] + piezas:
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
sc['piezas'] = [o.name for o in piezas]
bpy.ops.wm.save_as_mainfile(filepath=TALLER + '/w/armado.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(TALLER + '/w/a1.png', (.7, -2.6, 1.3), (0.0, 0, 1.2), 700, 800, 55, 12)
    ver.render(TALLER + '/w/a2.png', (.35, -1.1, 1.78), (0, 0, 1.62), 600, 600, 55, 12)
    ver.render(TALLER + '/w/a3.png', (-1.6, 3.6, 1.5), (0, 0, 1.2), 500, 600, 60, 12)
