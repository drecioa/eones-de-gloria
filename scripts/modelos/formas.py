# Formas básicas para construir en Blender: mallas de rejilla, tubos y torno, con sus materiales provisionales. Las usan sastre.py y astillero.py.
import bpy, bmesh, math
from mathutils import Vector as V, Matrix
from nodos import activar
sc = bpy.context.scene

def mezcla(a, b, t): return a + (b - a) * t
def paso(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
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
