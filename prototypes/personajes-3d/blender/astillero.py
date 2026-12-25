# Astillero: cascos, palos, velas y adornos para construir un barco en unas pocas líneas (barcos.py), y su horneado. La proa mira a +X y el agua está en z = 0.
from taller import OBRA
import bpy, os, json, random
bpy.ops.wm.read_factory_settings(use_empty=True)
from formas import *
from nodos import N, C, hornear
from mathutils import Matrix
random.seed(5); os.makedirs(OBRA, exist_ok=True)
sen, cos, pi = math.sin, math.cos, math.pi

# --- materiales: tipo, color oscuro, color claro
MADERAS = dict(roble=((.105, .050, .022), (.27, .145, .068)), oscura=((.030, .017, .011), (.085, .048, .028)), clara=((.24, .135, .060), (.46, .29, .145)), cubierta=((.21, .135, .075), (.40, .285, .175)),
               roja=((.13, .016, .011), (.27, .042, .026)), dorada=((.36, .20, .060), (.62, .39, .135)), hueso=((.27, .255, .20), (.60, .57, .47)), teca=((.15, .060, .024), (.33, .150, .065)))
OTROS = dict(oro=('oro', (.50, .27, .070), (.86, .56, .17)), bronce=('oro', (.27, .135, .045), (.58, .34, .13)), hierro=('hierro', (.030, .030, .034), (.10, .10, .11)), negro=('pintura', (.010, .009, .010), (.030, .027, .028)),
             rojo=('pintura', (.20, .013, .010), (.40, .035, .022)), amarillo=('pintura', (.50, .27, .045), (.74, .46, .10)), blanco=('pintura', (.52, .49, .42), (.80, .77, .69)), verde=('pintura', (.012, .070, .032), (.035, .16, .075)),
             azul=('pintura', (.010, .040, .16), (.030, .11, .34)), turquesa=('pintura', (.015, .16, .19), (.04, .32, .36)), morado=('pintura', (.065, .014, .13), (.14, .035, .25)), cuerda=('cuerda', (.10, .065, .032), (.27, .19, .10)), vidrio=('vidrio', (1., .50, .10), (1., .80, .36)),
             fuego=('vidrio', (.10, .85, .20), (.45, 1., .45)), hoja=('pintura', (.09, .13, .025), (.24, .30, .07)), lana=('lana', (.48, .26, .055), (.84, .55, .15)), piel=('pintura', (.30, .15, .085), (.46, .25, .15)), craneo=('hueso', (.24, .22, .16), (.66, .62, .50)), oscuro=('pintura', (.004, .003, .003), (.008, .006, .005)))
RECETA = {**{k: ('tabla', *v) for k, v in MADERAS.items()}, **{'l_' + k: ('palo', *v) for k, v in MADERAS.items()}, **OTROS}
MATS.clear()
for n, r in RECETA.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.use_backface_culling = False; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*r[2], 1); MATS[n] = m
BANDAS = []  # franjas pintadas del casco: (desde, hasta, material), en metros por debajo de la borda
DIBUJO = {}  # otros motivos del casco: zigzag
DATOS = dict(remos=[], canones=[], faroles=[], palos=[], proa=[1.7, 0, .5])  # lo que el juego necesita saber; en ejes del juego (y arriba)
def anota(k, p, *mas): DATOS[k].append([round(x, 3) for x in (p.x, p.z, -p.y, *mas)])

def malla(nombre, f, nu, nv, mat, param=None, banda=None, us=None, lisa=True):
    """Rejilla con dos dibujos: `param`, por donde van las tablas, y `banda`, la distancia a la borda. f(u, v) da el punto."""
    us = us or [i / nu for i in range(nu + 1)]; vs = [j / nv for j in range(nv + 1)]; bm = bmesh.new()
    p, b = bm.loops.layers.uv.new('param'), bm.loops.layers.uv.new('banda'); g = [[bm.verts.new(f(u, v)) for v in vs] for u in us]
    for i in range(len(us) - 1):
        for j in range(nv):
            c = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            for l, (a, d) in zip(c.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                q = l.vert.co; l[p].uv = param(us[a], vs[d]) if param else (q.x, q.y); l[b].uv = banda(us[a], vs[d]) if banda else (0, 9)
    return objeto(nombre, bm, mat, lisa)

class Casco:
    """Casco trazado a partir de sus líneas. s va de popa (0) a proa (1), y v de la quilla (0) a la borda (1)."""
    def __init__(k, L=3.4, B=.80, T=.22, borda=lambda s: .45, proa=.35, popa=.12, lleno=2.4, fino=.75, popa_ancha=.62, cuerpo=.46, barriga=.12, quilla=.10, mat='roble', forma=.5, alza=0, base=None):
        k.__dict__.update(locals()); k.nudos = sorted({*[i / 72 for i in range(73)], .002, .006, .99, .996})
        k.H = borda(.5) + T; k.base = base or borda
        f = lambda u, v: k.p(u, abs(2 * v - 1), 1 if v > .5 else -1)
        k.o = malla('casco', f, 0, 48, mat, lambda u, v: (k.p(u, abs(2 * v - 1)).x, abs(2 * v - 1) * k.H), lambda u, v: (k.p(u, .5).x, k.base(u) - k.p(u, abs(2 * v - 1)).z), k.nudos)
        m = k.o.modifiers.new('g', 'SOLIDIFY'); m.thickness = .035; m.offset = -1 if k.o.data.polygons[40].normal.dot(k.o.data.polygons[40].center - V((0, 0, .2))) > 0 else 1
        activar(k.o); bpy.ops.object.modifier_apply(modifier='g')
        if popa_ancha > .05:  # espejo de popa
            malla('espejo', lambda u, v: mezcla(k.p(0, v, -1), k.p(0, v, 1), u) - V((.004, 0, 0)), 14, 20, mat, lambda u, v: (u * B, v * k.H), lambda u, v: (0, 9))
        # quilla, roda y codaste
        eje = [k.p(s, 0) for s in [i / 30 for i in range(31)]] + [k.p(1, i / 14) for i in range(1, 15)]
        tubo('quilla', eje, .026, 'l_oscura' if mat != 'hueso' else 'craneo', False, 6)
    def zq(k, s): return -k.T + k.quilla * abs(2 * s - 1) ** 4 + k.alza * abs(2 * s - 1) ** 8
    def ancho(k, s, v):
        m = k.cuerpo; w = k.popa_ancha * paso(-.25, .62, v)
        if s > m: t = (s - m) / (1 - m); a = max(0, 1 - t ** k.lleno) ** k.fino; e = t
        else: t = (m - s) / m; a = w + (1 - w) * max(0, 1 - t ** k.lleno) ** k.fino; e = t
        return k.B / 2 * a * sen(pi / 2 * min(1, v / .62)) ** mezcla(k.forma, 1.15, e ** 2) * (1 - k.barriga * paso(.55, 1, v)) + .012
    def p(k, s, v, lado=1):
        x0 = -k.L / 2 + k.popa * (1 - v) ** 1.3; x1 = k.L / 2 - k.proa * (1 - v) ** 1.8
        return V((mezcla(x0, x1, s), lado * k.ancho(s, v), mezcla(k.zq(s), k.borda(s), v)))
    def v_de(k, s, z): return max(0, min(1, (z - k.zq(s)) / (k.borda(s) - k.zq(s))))
    def en(k, s, z, lado=1, sep=0):
        """Punto del costado a la altura z, y su normal hacia fuera."""
        v = k.v_de(s, z); q = k.p(s, v, lado); n = (k.p(min(1, s + .01), v, lado) - k.p(max(0, s - .01), v, lado)).cross(k.p(s, min(1, v + .03), lado) - k.p(s, max(0, v - .03), lado)).normalized()
        n = n if n.y * lado > 0 else -n; return q + n * sep, n
    def s_de(k, x): return max(0, min(1, (x + k.L / 2) / k.L))
    def moldura(k, d, r, mat, s0=0., s1=1., sep=.006):
        """Listón que sigue la borda, d metros por debajo."""
        for l in (1, -1):
            ss = [mezcla(s0, s1, i / 60) for i in range(61)]; tubo('moldura', [k.en(s, k.base(s) - d, l, sep)[0] for s in ss], r, mat, False, 5)
    def cubierta(k, s0, s1, baja, mat='cubierta', z=None):
        """Cubierta entre dos puntos de la eslora, `baja` metros por debajo de la borda (o a la altura z)."""
        def f(u, v): s = mezcla(s0, s1, u); a = z if z is not None else k.borda(s) - baja; q = k.p(s, k.v_de(s, a)); return V((q.x, (2 * v - 1) * (q.y - .012), a + .012 * (1 - (2 * v - 1) ** 2)))
        malla('cubierta', f, 24, 8, mat, lambda u, v: (f(u, v).x, f(u, v).y + 3))
    def mamparo(k, s, z0, z1, mat='roble', puertas=2):
        q = k.p(s, k.v_de(s, z0)); malla('mamparo', lambda u, v: V((q.x, (2 * u - 1) * k.p(s, k.v_de(s, mezcla(z0, z1, v))).y, mezcla(z0, z1, v))), 8, 6, mat, lambda u, v: (v * (z1 - z0), u * k.B + 5))
        for i in range(puertas): caja('puerta', (q.x + .008, (i - (puertas - 1) / 2) * k.B * .36, z0 + .085), (.012, .085, .15), 'l_oscura'); caja('postigo', (q.x + .016, (i - (puertas - 1) / 2) * k.B * .36, z0 + .10), (.008, .04, .04), 'vidrio')
    def cañon(k, s, z, tapa='rojo', marco='l_oscura', t=.062):
        for l in (1, -1):
            q, n = k.en(s, z, l); e = Matrix.LocRotScale(q, V((0, 1, 0)).rotation_difference(V((n.x, n.y, 0)).normalized()), None)
            caja('porta', (0, .004, 0), (t, .012, t), 'oscuro', e); 
            for a, b in (((t / 2 + .006, 0), (.012, t + .024)), ((-t / 2 - .006, 0), (.012, t + .024)), ((0, t / 2 + .006), (t, .012)), ((0, -t / 2 - .006), (t, .012))): caja('marco', (a[0], .008, a[1]), (b[0], .020, b[1]), marco, e)
            caja('tapa', (0, t * .5, t / 2 + .020), (t + .012, t + .006, .010), tapa, e @ Matrix.Translation((0, .006, 0)) @ Matrix.Rotation(.22, 4, 'X')); anota('canones', q + n * .012, l)
    def escudos(k, s0, s1, n, colores, r=.062, sube=.0, centro='oro'):
        for i in range(n):
            for l in (1, -1):
                s = mezcla(s0, s1, i / (n - 1)); q, m = k.en(s, k.borda(s) - .05 + sube, l, .016); e = Matrix.LocRotScale(q, V((0, 0, 1)).rotation_difference(m), None)
                a, b = colores[i % len(colores)]; torno('escudo', [(0, .016), (r * .55, .013), (r * .55, .012)], 16, a, e); torno('escudo', [(r * .55, .012), (r * .92, .003)], 16, b, e); torno('escudo', [(r * .90, .008), (r, .006), (r, -.004)], 16, centro if centro != 'oro' else 'bronce', e); torno('umbo', [(0, .034), (r * .16, .030), (r * .26, .014)], 10, centro, e)
    def remos(k, s0, s1, n, baja=.10, filas=1, largo=.95, z=None):
        """Apunta dónde va cada remo; el juego los pone y los mueve."""
        for f in range(filas):
            for i in range(n):
                s = mezcla(s0, s1, (i + f / filas) / n)
                for l in (1, -1):
                    q, m = k.en(s, z if z is not None else k.borda(s) - baja - f * .062, l, .004); anota('remos', q, l, largo - f * .09); torno('chumacera', [(.026, 0), (.026, .012), (.014, .013)], 8, 'l_oscura', Matrix.LocRotScale(q, V((0, 0, 1)).rotation_difference(m), None))
    def ojo(k, s, z, r=.085, iris='azul'):
        for l in (1, -1):
            for a, b, m, h in ((1.9, 1.05, 'negro', .008), (1.65, .82, 'blanco', .014), (.72, .72, iris, .020), (.38, .38, 'negro', .026)):
                def f(u, v):
                    t = 2 * pi * u; pico = 1 + .35 * max(0, cos(t)) ** 6 if a > 1 else 1; dx, dz = cos(t) * r * a * v * pico, sen(t) * r * b * v; q = k.en(s, z, l)[0]; return k.en(k.s_de(q.x + dx) if s < .97 else s, z + dz, l, h)[0]
                rejilla('ojo', f, 26, 4, m, True)
def caja(nombre, c, t, mat, e=Matrix()):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.transform(bm, matrix=e @ Matrix.Translation(c) @ Matrix.Diagonal((*t, 1)), verts=bm.verts[:]); return objeto(nombre, bm, mat, False)
def bola(c, r, mat, seg=12): return torno('bola', [(r * sen(pi * i / 8), -r * cos(pi * i / 8)) for i in range(9)], seg, mat, Matrix.Translation(c))
def columna(a, b, r, mat, r2=None, lados=8): return tubo('barra', [a, b], r, mat, False, lados, [r, r2 or r])
def talla(bolas, mat, grano=.012, suave=4):
    """Escultura: funde bolas (centro, radio) o tramos (de, a, radio, radio) en una sola pieza."""
    bm = bmesh.new()
    for b in bolas:
        a, z, r0, r1 = (b[0], b[0], b[1], b[1]) if len(b) == 2 else b; a, z = V(a), V(z); n = max(1, int((z - a).length / (min(r0, r1) * .45)))
        for i in range(n + 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=mezcla(r0, r1, i / n), matrix=Matrix.Translation(a.lerp(z, i / n)))
    o = objeto('talla', bm, mat); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = grano; m.use_smooth_shade = True
    if suave: s = o.modifiers.new('s', 'SMOOTH'); s.iterations = suave; s.factor = .5
    activar(o); bpy.ops.object.convert(target='MESH'); return o
def curva(ps, n=24):
    """Curva suave que pasa por los puntos (Catmull-Rom)."""
    ps = [V(p) for p in ps]; q = [ps[0] * 2 - ps[1], *ps, ps[-1] * 2 - ps[-2]]; r = []
    for i in range(n + 1):
        t = i / n * (len(ps) - 1); j = min(int(t), len(ps) - 2); t -= j; a, b, c, d = q[j:j + 4]
        r.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return r
def cuerda(a, b, r=.0055, comba=0): a, b = V(a), V(b); tubo('cabo', [a.lerp(b, i / 6) - V((0, 0, comba * 4 * (i / 6) * (1 - i / 6))) for i in range(7)] if comba else [a, b], r, 'cuerda', False, 3)
def farol(p, r=.034, luz='vidrio', mat='oro'):
    p = V(p); torno('farol', [(r * .5, -r * 1.3), (r * .9, -r)], 8, mat, Matrix.Translation(p)); torno('luz', [(r * .8, -r), (r, r * .7)], 8, luz, Matrix.Translation(p)); torno('tejado', [(r * 1.2, r * .7), (r * .4, r * 1.5), (0, r * 2.1)], 8, mat, Matrix.Translation(p)); anota('faroles', p)
def marinero(p, ropa, gorro=None, giro=0., alto=.27, brazo=0.):
    p = V(p); k = alto / .27; e = lambda x, y, z: p + V((x * cos(giro) - y * sen(giro), x * sen(giro) + y * cos(giro), z)) * k
    for l in (1, -1): tubo('pierna', [e(0, l * .018, 0), e(0, l * .016, .115)], .015 * k, 'l_oscura', False, 5); tubo('brazo', [e(0, l * .040, .205), e(.030 + .03 * brazo, l * .050, .155 + .08 * brazo), e(.070, l * .034, .165 + .12 * brazo)], .0115 * k, ropa, False, 5)
    tubo('torso', [e(0, 0, .105), e(0, 0, .165), e(0, 0, .215)], .03, ropa, False, 7, [.030 * k, .035 * k, .024 * k]); bola(e(.004, 0, .246), .0235 * k, 'piel', 8)
    if gorro: torno('gorro', [(.030 * k, 0), (.024 * k, .012 * k), (.014 * k, .030 * k), (0, .032 * k)], 8, gorro, Matrix.Translation(e(0, 0, .252)))
def tripulacion(casco, sitios, ropas, gorro=None):
    """sitios: (s, y relativa al ancho, altura de la cubierta)."""
    for i, (s, y, z) in enumerate(sitios): q = casco.p(s, casco.v_de(s, z)); marinero((q.x, q.y * y, z), ropas[i % len(ropas)], gorro if i % 3 else None, random.uniform(-.7, .7), brazo=(i % 4 == 0) * 1.)

# --- arboladura. Las velas, sus vergas y las banderas van en otra malla: el juego las hincha, las orienta y las hace ondear
ATLAS = {}  # nombre: (u0, v0, u1, v1) de cada paño en la textura de las velas, que pinta velamen.py
velas = []
def paño(nombre, f, nu, nv, region, x, peso, mat='vela'):
    """f(u, v) con v = 0 arriba. x: palo sobre el que gira (None no gira). peso(u, v): cuánto se hincha (> 0) u ondea (< 0)."""
    u0, v0, u1, v1 = ATLAS[region]; bm = bmesh.new(); c, d = bm.loops.layers.uv.new('UVMap'), bm.loops.layers.uv.new('viento'); g = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            q = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            for l, (a, b) in zip(q.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[c].uv = (mezcla(u0, u1, a / nu), 1 - mezcla(v0, v1, b / nv)); l[d].uv = (-9 if x is None else x, peso(a / nu, b / nv))
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    for q in me.polygons: q.use_smooth = True
    velas.append(o); return o
def liston(a, b, r, x, region='madera'):
    """Verga o sable: un palo que gira con la vela."""
    d = (b - a).normalized(); n = d.orthogonal().normalized(); m = d.cross(n)
    paño('verga', lambda u, v: a.lerp(b, v) + (n * cos(2 * pi * u) + m * sen(2 * pi * u)) * r * (1 - .45 * abs(2 * v - 1) ** 2), 6, 8, region, x, lambda u, v: 0)
def cuadra(x, z1, z0, w1, w0, region='lisa', panza=.20, r=.016, sube=.10, sep=.05):
    """Vela cuadra: la verga a la altura z1 y los puños a z0. El borde de abajo hace un arco de `sube`."""
    def f(u, v): y = (u - .5) * mezcla(w1, w0, v ** 1.2) * (1 - .07 * sen(pi * v)); s = sen(pi * u) ** .8; return V((x + sep + panza * s * sen(pi * min(1, v * .80 + .08)) ** .9 - .02 * v, y, mezcla(z1, z0, v) + sube * s * v ** 2))
    paño('vela', f, 18, 14, region, x, lambda u, v: sen(pi * u) * sen(pi * min(1, v * .85 + .02))); liston(V((x + sep - .012, -w1 * .56, z1 + .012)), V((x + sep - .012, w1 * .56, z1 + .012)), r, x)
def junco(x, z1, z0, ancho, region='junco', sables=7, adelante=.28, inclina=.20):
    """Vela de junco, con sables de bambú: gira sobre el palo y casi no se hincha."""
    def f(u, v): a = ancho * mezcla(.62, 1., paso(0, .75, v)); y = (u - adelante) * a; return V((x + .035 + .055 * sen(pi * u) + .012 * sen(sables * pi * v) ** 2 * sen(pi * u), y, mezcla(z1, z0, v) + inclina * (u - adelante) * (1 - v) * 1.6 + .10 * u * (1 - v)))
    paño('vela', f, 14, sables * 4, region, x, lambda u, v: .35 * sen(pi * u))
    for i in range(sables + 1): v = i / sables; liston(f(0, v) + V((.012, 0, 0)), f(1, v) + V((.012, 0, 0)), .011, x, 'bambu')
def triangulo(a, b, c, region='lisa', panza=.09):
    a, b, c = V(a), V(b), V(c); n = (b - a).cross(c - a).normalized()
    paño('foque', lambda u, v: a.lerp(b.lerp(c, u), v) + n * panza * sen(pi * u) * sen(pi * v), 10, 12, region, None, lambda u, v: .5 * sen(pi * u) * sen(pi * v))
def bandera(p, w, h, region='bandera', cae=.16):
    p = V(p); paño('bandera', lambda u, v: p + V((-u * w, .035 * sen(u * 7.), -v * h * (1 - .12 * u) - cae * u * u)), 18, 6, region, None, lambda u, v: -u)
def gallardete(p, w=.42, h=.075, region='gallardete'):
    p = V(p); paño('gallardete', lambda u, v: p + V((-u * w, .05 * sen(u * 9), (.5 - v) * h * (1 - .85 * u) - .10 * u * u)), 18, 2, region, None, lambda u, v: -1.3 * u)
def palo(x, z0, z1, r=.030, mat='l_roble', cofas=(), bola_='oro', cae=0.):
    columna(V((x, 0, z0)), V((x - cae, 0, z1)), r, mat, r * .5, 9); DATOS['palos'].append([round(x, 3), round(z1, 3)])
    if bola_: bola(V((x - cae, 0, z1 + .012)), r * .75, bola_)
    for z in cofas: torno('cofa', [(r, -.06), (.10, 0), (.115, .012), (.115, .035), (.10, .035), (.10, .012), (r, .012)], 14, 'l_oscura', Matrix.Translation((x, 0, z)))
    for z in (mezcla(z0, z1, .2), mezcla(z0, z1, .33)): torno('zuncho', [(r * 1.0, -.012), (r * 1.18, -.008), (r * 1.18, .008), (r, .012)], 9, 'hierro', Matrix.Translation((x, 0, z)))
def obenques(casco, x, z, atras=.30, n=4, flechastes=5):
    for l in (1, -1):
        pies = [casco.en(casco.s_de(x + .04 - atras * i / (n - 1)), casco.borda(casco.s_de(x - atras * i / (n - 1))) - .015, l, .012)[0] for i in range(n)]; t = V((x, l * .02, z))
        for p in pies: cuerda(p, t)
        for j in range(1, flechastes + 1): k = j / (flechastes + 1.6); cuerda(pies[0].lerp(t, k), pies[-1].lerp(t, k), .0035)

# --- acabado
def receta(nombre, s):
    tipo, osc, cla = RECETA[nombre]; osc, cla = C(*osc), C(*cla); sucio = C(*(x * .22 for x in osc[:3])); ao = s.ao(.16); hueco = s.rampa(ao, .30, .85, 1, 0); gr = s.ruido(3.2, 6, .6); fino = s.ruido(46, 5, .6)
    z = s.n('SeparateXYZ', 2, i_0=s.obj); mojado = s.rampa(s.op('ADD', z, s.op('MULTIPLY', s.op('SUBTRACT', gr, .5), .10)), .10, .02)
    canto = s.rampa(s.ao(.010, True), .55, .9, 1, 0)
    if tipo in ('tabla', 'palo'):
        if tipo == 'tabla':
            uv = s.n('UVMap', 0, uv_map='param'); x, y = [s.n('SeparateXYZ', k, i_0=uv) for k in (0, 1)]
        else: x, y = [s.n('SeparateXYZ', k, i_0=s.obj) for k in (2, 0)]
        ALTO, LARGO = (.046, .62) if tipo == 'tabla' else (.09, 1.2)
        fila = s.op('FLOOR', s.op('DIVIDE', y, ALTO)); des = s.n('TexWhiteNoise', 0, noise_dimensions='1D', i_W=fila); xx = s.op('ADD', s.op('DIVIDE', x, LARGO), s.op('MULTIPLY', des, 7.)); col = s.op('FLOOR', xx)
        tinte = s.n('TexWhiteNoise', 0, noise_dimensions='2D', i_Vector=s.n('CombineXYZ', 0, i_0=fila, i_1=col)); fy, fx = s.op('FRACT', s.op('DIVIDE', y, ALTO)), s.op('FRACT', xx)
        junta = s.op('MAXIMUM', s.op('MAXIMUM', s.rampa(fy, .10, .0), s.rampa(fy, .90, 1.)), s.op('MAXIMUM', s.rampa(fx, .010, .0), s.rampa(fx, .990, 1.))) if tipo == 'tabla' else 0.
        veta = s.n('TexNoise', 0, i_Vector=s.n('CombineXYZ', 0, i_0=s.op('MULTIPLY', x, 3.), i_1=s.op('MULTIPLY', y, 75.), i_2=s.op('MULTIPLY', tinte, 40.)), i_Scale=1.6, i_Detail=5)
        c = s.mez(s.op('ADD', s.op('MULTIPLY', veta, .55), s.op('MULTIPLY', tinte, .50)), osc, cla); c = s.mez(s.rampa(gr, .50, .78, 0, .45), c, sucio); pint = 0.
        if tipo == 'tabla' and (BANDAS or DIBUJO):
            uv2 = s.n('UVMap', 0, uv_map='banda'); bx, d = [s.n('SeparateXYZ', k, i_0=uv2) for k in (0, 1)]; gasta = s.rampa(s.op('ADD', s.op('MULTIPLY', veta, .5), s.op('MULTIPLY', fino, .6)), .62, .74, 1, .12)
            for a, b, m in BANDAS:
                den = s.op('MULTIPLY', s.op('GREATER_THAN', d, a), s.op('LESS_THAN', d, b)); den = s.op('MULTIPLY', den, gasta); pint = s.op('MAXIMUM', pint, den)
                c = s.mez(den, c, s.mez(s.op('ADD', s.op('MULTIPLY', veta, .5), s.op('MULTIPLY', tinte, .4)), C(*RECETA[m][1]), C(*RECETA[m][2])))
            if 'zigzag' in DIBUJO:  # dientes pintados, como los de los galeones isabelinos
                a, b, paso_, ms = DIBUJO['zigzag']; t = s.op('DIVIDE', s.op('SUBTRACT', d, a), b - a); pico = s.op('ABSOLUTE', s.op('SUBTRACT', s.op('MULTIPLY', s.op('FRACT', s.op('DIVIDE', bx, paso_)), 2.), 1.)); den = s.op('MULTIPLY', s.op('GREATER_THAN', t, 0.), s.op('LESS_THAN', t, 1.))
                q = s.mez(s.op('GREATER_THAN', pico, t), C(*RECETA[ms[0]][2]), C(*RECETA[ms[1]][2])); q = s.mez(s.op('LESS_THAN', s.op('ABSOLUTE', s.op('SUBTRACT', pico, t)), .16), q, C(*RECETA[ms[2]][2])); c = s.mez(s.op('MULTIPLY', den, gasta), c, q)
        c = s.mez(s.op('MULTIPLY', junta, .85), c, sucio); c = s.mez(s.op('MULTIPLY', canto, .35), c, C(*(min(1, v * 1.5) for v in cla[:3])))
        c = s.mez(s.op('MULTIPLY', hueco, .80), c, sucio); c = s.mez(s.op('MULTIPLY', mojado, .72), c, C(.012, .018, .012))  # algas y agua en la línea de flotación
        ru = s.op('SUBTRACT', s.op('SUBTRACT', s.rampa(veta, .3, .7, .62, .82), s.op('MULTIPLY', pint, .16)), s.op('MULTIPLY', mojado, .38))
        return ao, c, ru, 0., s.op('ADD', s.op('MULTIPLY', veta, .35), s.op('MULTIPLY', junta, -1.6)), .005
    if tipo in ('oro', 'hierro'):
        suc = s.op('MAXIMUM', s.op('MULTIPLY', hueco, .85), s.rampa(gr, .58, .80, 0, .35)); c = s.mez(s.rampa(gr, .3, .7), osc, cla); c = s.mez(suc, c, sucio); c = s.mez(s.op('MULTIPLY', canto, .6), c, C(*(min(1, v * 1.3) for v in cla[:3])))
        return ao, c, s.op('ADD', s.rampa(fino, .3, .7, .24, .40), s.op('MULTIPLY', suc, .3)), s.op('SUBTRACT', .95 if tipo == 'oro' else .7, s.op('MULTIPLY', suc, .4)), fino, .0016
    if tipo == 'vidrio': return 1., s.mez(s.rampa(fino, .3, .7), osc, cla), .25, 0., 0., .001
    if tipo == 'cuerda': return ao, s.mez(fino, osc, cla), .92, 0., s.n('TexWave', 0, i_Vector=s.obj, i_Scale=60., i_Distortion=1.), .002
    if tipo == 'lana': r = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=52.); return ao, s.mez(s.op('MULTIPLY', hueco, .7), s.mez(s.rampa(r, .15, .6), cla, osc), sucio), .72, .25, s.op('MULTIPLY', r, -1.), .010
    if tipo == 'hueso':
        g = s.ruido(14, 8, .7); c = s.mez(s.rampa(g, .35, .65), osc, cla); return ao, s.mez(s.op('MULTIPLY', hueco, .95), s.mez(s.op('MULTIPLY', mojado, .6), c, C(.02, .05, .02)), C(.020, .035, .014)), .62, 0., g, .006
    c = s.mez(s.rampa(gr, .3, .7), osc, cla); c = s.mez(s.rampa(fino, .60, .75, 0, .4), c, sucio); return ao, s.mez(s.op('MULTIPLY', hueco, .75), c, sucio), .60, 0., fino, .0015

def botar(nombre):
    """Une las piezas, las hornea y exporta el barco."""
    activar(*piezas); bpy.ops.object.join(); casco = bpy.context.object; casco.name = 'Casco'
    d = casco.data; uv = d.uv_layers.new(name='UVMap'); d.uv_layers.active = uv; uv.active_render = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    print('triangulos', sum(len(p.vertices) - 2 for p in d.polygons), 'velas', sum(2 * len(o.data.polygons) for o in velas))
    if 'BOCETO' not in os.environ:
        hornear(casco, 'armadura', 2048, receta, (1024, 512))
        for n in ('param', 'banda'): d.uv_layers.remove(d.uv_layers[n])
    activar(*velas); bpy.ops.object.join(); v = bpy.context.object; v.name = 'Velas'
    m = bpy.data.materials.new('velas'); s = N(m); pr = s.t.nodes['Principled BSDF']; m.use_backface_culling = False; pr.inputs['Roughness'].default_value = .9
    t = s.t.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(OBRA + '/velas.png'); s.t.links.new(t.outputs[0], pr.inputs['Base Color']); s.t.links.new(s.op('GREATER_THAN', t.outputs[1], .5), pr.inputs['Alpha'])
    v.data.materials.clear(); v.data.materials.append(m)
    raiz = bpy.data.objects.new('Barco', None); sc.collection.objects.link(raiz); raiz['datos'] = json.dumps(DATOS)
    for o in (casco, v): o.parent = raiz
    bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/barco.blend')
    bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=85, export_yup=True, export_animations=False, export_extras=True, export_vertex_color='NONE')
