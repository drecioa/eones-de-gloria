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
def pesar(o, f):
    """f(punto) -> {hueso: peso}. Normaliza y sustituye los pesos que hubiera."""
    o.vertex_groups.clear()
    for v in o.data.vertices:
        w = {k: x for k, x in f(v.co).items() if x > .001}; s = sum(w.values())
        for k, x in w.items():
            (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([v.index], x / s, 'REPLACE')
ACABADO = {'mats': {}, 'piel': {}}
def material(nombre, tipo, oscuro, claro, **op):
    """Material propio de un personaje. tipo: metal, tela, cuero, pelo, laca o piedra; hornear.py le da el detalle."""
    ACABADO['mats'][nombre] = dict(tipo=tipo, oscuro=oscuro, claro=claro, **op)
    m = MATS['acero' if tipo == 'metal' else 'tela'].copy(); m.name = nombre; MATS[nombre] = m
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*claro, 1)
def mira(p, d): return Matrix.Translation(p) @ V(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
# --- superficies: S(u, v, mas) da el punto de una pieza levantado mas metros, para poner encima chapas y cantos con relieve
def lisa(P, fuera, cierra=True):
    """Superficie que pasa por una malla de puntos P[u][v]. fuera(p) dice hacia dónde mira."""
    nu, nv = len(P), len(P[0]) - 1; pu = (lambda i: i % nu) if cierra else (lambda i: max(0, min(nu - 1, i))); N = []
    for i in range(nu):
        N.append([])
        for j in range(nv + 1): n = (P[pu(i + 1)][j] - P[pu(i - 1)][j]).cross(P[i][min(nv, j + 1)] - P[i][max(0, j - 1)]).normalized(); N[-1].append(n if n.dot(fuera(P[i][j])) > 0 else -n)
    def S(u, v, mas=0):
        x, y = u * (nu if cierra else nu - 1), max(0, min(.99999, v)) * nv; i, j = math.floor(x), int(y); a, b = x - i, y - j; q = lambda M: M[pu(i)][j].lerp(M[pu(i + 1)][j], a).lerp(M[pu(i)][j + 1].lerp(M[pu(i + 1)][j + 1], a), b); return q(P) + q(N).normalized() * mas
    return S
def chapa(nombre, S, mat, peso, nu, nv, mas=0, v0=0, v1=1, cierra=True, g=.004):
    o = rejilla(nombre, lambda u, v: S(u, mezcla(v0, v1, v), mas - g), nu, nv, mat, cierra); grosor(o, g); return pesar(o, peso)
def relieve(nombre, S, camino, ancho, mat, peso, alto=.005, cierra=False):
    """Listón biselado que recorre la superficie por los puntos (u, v) del camino. ancho puede ser función del recorrido, de 0 a 1."""
    n = len(camino); C = [S(*c) for c in camino]; an = ancho if callable(ancho) else lambda t: ancho; F = ((-.5, -.003), (-.5, alto * .55), (-.34, alto), (.34, alto), (.5, alto * .55), (.5, -.003), (-.5, -.003))
    def f(u, v):
        i = round(u * (n if cierra else n - 1)) % n; t = (C[(i + 1) % n] - C[i - 1]) if cierra else C[min(n - 1, i + 1)] - C[max(0, i - 1)]; m = (S(*camino[i], .01) - C[i]).normalized(); l = t.cross(m).normalized(); w, h = F[round(v * 6)]; return C[i] + l * w * an(i / max(1, n - 1)) + m * h
    return pesar(rejilla(nombre, f, n if cierra else n - 1, 6, mat, cierra), peso)
vuelta = lambda v, n=64: [(i / n, v) for i in range(n)]
def recta(a, b, n=8): return [(mezcla(a[0], b[0], i / n), mezcla(a[1], b[1], i / n)) for i in range(n + 1)]
def disco(p, d, r, w, oro='oro_c'): return pesar(torno('disco', [(0, .30 * r), (.35 * r, .27 * r), (.62 * r, .15 * r), (.72 * r, .06 * r), (.80 * r, .16 * r), (.93 * r, .15 * r), (r, .02 * r), (r, -.10 * r)], 30, oro, mira(p, d)), w)
def sol_alado(S, c, ancho, alto, r, peso, filas=3, plumas=7, cola=.8, oro='oro_c'):
    """Sol con dos alas desplegadas sobre la superficie S. c es su centro (u, v); ancho y alto van en unidades de u y v; r, en metros."""
    for s in (1, -1):
        for f in range(filas):
            for i in range(plumas):
                t = (i + .5) / plumas; an = mezcla(-.10, 1.15, t); L = (1 - .20 * f) * mezcla(1, .60, t); b = (c[0] + s * ancho * .10, c[1] - alto * .12)
                p = [(b[0] + s * ancho * L * q * math.cos(an), b[1] - alto * .55 * paso(0, .8, q) * (1 - t) * .5 + alto * 1.35 * L * q * math.sin(an)) for q in [k / 7 for k in range(1, 8)]]
                relieve('ala', lambda u, v, mas=0, f=f, i=i: S(u, v, mas + .003 * f + .0009 * (i % 2)), p, lambda q: r * .42 * (.75 + .25 * q) * (1 - .55 * paso(.86, 1, q)), oro, peso, .005 + .10 * r)
    for i in range(5): a = (i - 2) * .20; relieve('cola', S, [(c[0] + ancho * .30 * q * a, c[1] + alto * cola * q) for q in [k / 6 for k in range(1, 7)]], lambda q: r * .36 * (.7 + .5 * q), oro, peso, .005 + .10 * r)
    p = S(*c, .004); disco(p, S(*c, .02) - p, r, peso, oro)
# --- planchas y remaches de vehículos (tanque.py, lancha.py)
def malla(nombre, vs, fs, mat, w, bisel=0, tramos=2, corta=0, liso=False):
    bm = bmesh.new(); v = [bm.verts.new(p) for p in vs]; [bm.faces.new([v[i] for i in f]) for f in fs]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bisel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .25], offset=bisel, segments=tramos, affect='EDGES')
    o = objeto(nombre, bm, mat, liso); pesar(o, w); return o
def caja(nombre, eje, medidas, mat, w, bisel=.006, tramos=1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*medidas, 1)))
    if bisel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=tramos, affect='EDGES')
    bm.transform(eje); return pesar(objeto(nombre, bm, mat, False), w)
def extruye(nombre, C, eje, g, mat, w, bisel=.004):
    """Contorno plano [(x, y)] con grueso g, en el plano de eje."""
    n = len(C); return malla(nombre, [eje @ V((x, y, h)) for h in (0, g) for x, y in C], [list(range(n)), list(range(n, 2 * n)), *[(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], mat, w, bisel, 1)
def hoja_paleta(b, d_, n_, L, W_, peso, mat='hoja_v', nu=4, nv=7, vence=0):
    """Hoja de muérdago: estrecha en el pie, redonda en la punta, con el nervio hundido y algo vencida; `vence` la dobla más hacia su envés."""
    d_ = d_.normalized(); lat = d_.cross(n_).normalized(); no = lat.cross(d_)
    f = lambda u, v: b + d_ * L * v + lat * (2 * u - 1) * W_ * (.16 + .84 * math.sin(math.pi * min(1, .08 + .80 * v ** 1.15))) * (1 if v < .93 else .62) + no * (.10 * L * (4 * v * (1 - v)) * .6 + .16 * W_ * abs(2 * u - 1) ** 1.5 * 2 - vence * L * v * v)
    o = rejilla('hoja', f, nu, nv, mat); grosor(o, .0022); return pesar(o, peso)
def tapon(p, n, r, h, mat, w, seg=16, canto=.006): return pesar(torno('tapon', [(0, h), (r - canto, h), (r, h - canto), (r, -.01)], seg, mat, mira(p, n)), w)
def perno(p, n, w, r=.012, mat='oliva_t'): return pesar(torno('perno', [(0, r * .7), (r * .7, r * .55), (r, 0)], 7, mat, mira(p, n)), w)
