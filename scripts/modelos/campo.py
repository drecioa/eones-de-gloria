# Modela el decorado de un campo de batalla (PERSONAJE=campo-<campo>), lo hornea y lo exporta.
# Las medidas van en las del juego: x a lo ancho, z hacia el fondo (negativo, lejos de la cámara) y la altura. Lo que pasa de 3,7 m no se ve nunca.
import os, sys
CAMPO = os.environ.setdefault('PERSONAJE', 'campo-desierto').split('-')[1]
from taller import OBRA
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector as V, Matrix, noise
os.makedirs(OBRA, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from nodos import N, C, hornear, activar
sc = bpy.context.scene; random.seed(4)
az = random.uniform; TECHO = 3.7
# El sol del juego, visto desde el decorado, que está girado hacia la cámara (escenario.ts).
GIRO = math.atan2(-2.8, 12.6); SOL = Matrix.Rotation(-GIRO, 3, 'Z') @ V((-5, -6, 9)).normalized()
def H(h):
    """Un color de los de pantalla (#rrggbb), en lineal, que es como los quiere Blender."""
    return C(*(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)))

# ---- Piezas ----
piezas = []
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def pieza(nombre, bm, m, x=0., z=0., y=0., giro=0., liso=True, lista=piezas):
    """Guarda la malla en su sitio: (x, z) en el suelo del juego e `y` de altura."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(mat(m))
    for p in me.polygons: p.use_smooth = liso
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(giro, 4, 'Z'); lista.append(o); return o

def bloque(ancho, fondo, alto, m, x, z, y=0., giro=0., arriba=1., bisel=.035, roto=0.):
    """Sillar con los cantos matados. `arriba` estrecha la cara de arriba (muros en talud) y `roto` le come las esquinas."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.)
    for v in bm.verts:
        k = arriba if v.co.z > 0 else 1.
        v.co = V((v.co.x * ancho * k, v.co.y * fondo * k, (v.co.z + .5) * alto))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bisel, segments=2, affect='EDGES', profile=.6)
    if roto:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        for v in bm.verts:
            d = noise.noise(v.co * 2.3 + V((x, z, 0))); v.co *= 1 - roto * max(0, d) * (.4 + v.co.z / alto)
    return pieza('sillar', bm, m, x, z, y, giro, liso=bool(roto))
def anillos(bm, aros):
    """Cose una fila de aros de vértices y tapa los dos extremos."""
    n = len(aros[0])
    for a, b in zip(aros, aros[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for aro in (aros[0][::-1], aros[-1]): bm.faces.new(aro)
def torno(perfil, m, x, z, y=0., lados=28, nombre='torno', giro=0., tumbado=False, liso=True):
    """Gira un perfil de (radio, altura) alrededor del eje vertical. `tumbado` lo acuesta, con el eje hacia la cámara antes del giro."""
    bm = bmesh.new()
    anillos(bm, [[bm.verts.new((r * math.cos(a), r * math.sin(a), h)) for a in (2 * math.pi * i / lados for i in range(lados))] for r, h in perfil])
    o = pieza(nombre, bm, m, x, z, y, giro, liso)
    if tumbado: o.matrix_world = o.matrix_world @ Matrix.Rotation(math.pi / 2, 4, 'X')
    return o
def tubo(pts, radios, m, x=0., z=0., lados=7, nombre='tubo'):
    """Tubo que sigue unos puntos (dx, dz, altura) con un radio en cada uno: troncos, ramas, palos, cuerdas y alambres."""
    bm = bmesh.new(); pts = [V((p[0], -p[1], p[2])) for p in pts]; aros = []
    for i, (p, r) in enumerate(zip(pts, radios)):
        q = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized().to_track_quat('Z', 'Y')
        aros.append([bm.verts.new(p + q @ V((r * math.cos(a), r * math.sin(a), 0))) for a in (2 * math.pi * k / lados for k in range(lados))])
    anillos(bm, aros); return pieza(nombre, bm, m, x, z)
def palo(m, x, z, alto, r=.05, y=0., cae=(0., 0.)): return tubo([(0, 0, y), (cae[0], cae[1], y + alto)], [r, r * .8], m, x, z, 7, 'palo')
def bulto(nombre, r, m, x, z, y=0., chato=1., grano=.35, tam=1.2, finura=3, largo=1., giro=0.):
    """Bola deformada con ruido: rocas, cascotes, copas de árbol y sacos."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=finura, radius=1.); sem = V((x * 3.1, z * 1.7, r))
    for v in bm.verts:
        d = noise.fractal(v.co * tam + sem, 1., 2., 3); v.co *= r * (1 + grano * d); v.co.z *= chato; v.co.x *= largo
    return pieza(nombre, bm, m, x, z, y, giro)
def monticulo(x, z, rx, rz, alto, giro=0., m='tierra'):
    """Montón de arena, nieve o tierra que se funde con el suelo por los bordes."""
    bm = bmesh.new(); n = 18; g = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1; k = max(0, 1 - u * u - v * v)
            h = alto * k ** 1.6 * (1 + .5 * noise.noise(V((u * 1.5 + x, v * 1.5 + z, 0)))) + .012 * noise.noise(V((u * 9, v * 9, x)))
            g[i][j] = bm.verts.new((u * rx, v * rz, h - .02))
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    return pieza('monton', bm, m, x, z, 0, giro)
def lomas(m='tierra', alto=(.3, .8)):
    """Una fila de montones al fondo, que tapa la raya entre el suelo y el telón."""
    for i in range(12): monticulo(-22 + i * 4 + az(-1, 1), az(-15.2, -14.2), az(3, 4.6), az(1.4, 2.2), az(*alto), az(-.2, .2), m)
def rocas(n, m='piedra', r=(.12, .42), x=(-14, 14), z=(-14, -8.2)):
    for i in range(n): bulto('roca', az(*r), m, az(*x), az(*z), 0, az(.45, .75), .4, finura=2)
def hojas(n, largo, ancho, sube=(.2, 1.1), cae=1.9, bajas=0):
    """Penacho de hojas que salen de un punto hacia arriba y se vencen; las `bajas` últimas cuelgan."""
    bm = bmesh.new()
    for h in range(n):
        rumbo = Matrix.Rotation(h * 2.4 + az(-.2, .2), 3, 'Z'); s0 = az(*sube) if h < n - bajas else az(-.5, .1); L = largo * az(.75, 1.05); ant = None; pos = V((0, 0, 0))
        for i in range(15):
            t = i / 14; ang = s0 - cae * t * t
            if i: pos = pos + rumbo @ V((math.cos(ang), 0, math.sin(ang))) * L / 14
            lado = rumbo @ V((0, 1, 0)); w = ancho * math.sin(math.pi * min(1, t * 1.15 + .08)) ** .7 + .02
            abajo = rumbo @ V((math.cos(ang - 1.5), 0, math.sin(ang - 1.5))) * w * .45
            fila = [bm.verts.new(pos + lado * w + abajo), bm.verts.new(pos), bm.verts.new(pos - lado * w + abajo)]
            if ant: bm.faces.new((ant[0], ant[1], fila[1], fila[0])); bm.faces.new((ant[1], ant[2], fila[2], fila[1]))
            ant = fila
    return bm
def mata(x, z, t=.6, m='hoja', n=7, ancho=.2): return pieza('mata', hojas(n, t, t * ancho, (.5, 1.3), 1.7), m, x, z)
def matas(n, t=(.3, .6), m='hoja', ancho=.2, x=(-15, 15), z=(-14, -8.3)):
    for i in range(n): mata(az(*x), az(*z), az(*t), m, 6, ancho)
def palmera(x, z, alto, cae):
    """Datilera: tronco curvo de escamas y un penacho de hojas."""
    L, n = 10, 22; giro = az(0, 6); c, s = math.cos(giro), math.sin(giro)
    tubo([(c * cae * t * t * alto, -s * cae * t * t * alto, t * alto) for t in (i / n for i in range(n + 1))], [(.19 - .05 * i / n) * (1 + .09 * (i % 2)) + .12 * (1 - i / n) ** 6 for i in range(n + 1)], 'tronco', x, z, L, 'tronco')
    px, pz = x + c * cae * alto, z - s * cae * alto
    pieza('hojas', hojas(13, 2., .36, bajas=4), 'hoja', px, pz, alto - .05, giro); bulto('datiles', .2, 'tronco', px, pz, alto - .2, .8, .2)
def arbol(x, z, alto, m='corteza', r=.2, niveles=2, copa=None, t_copa=.7):
    """Árbol de tronco torcido que se abre en ramas; `copa` es el material de las masas de hoja o flor que lleva en las puntas."""
    def rama(p, d, largo, r, nivel):
        pts = [p]
        for i in range(5): d = (d + V((az(-.22, .22), az(-.22, .22), az(-.04, .12)))).normalized(); p = p + d * largo / 5; pts.append(p)
        tubo(pts, [r * (1 - .55 * i / 5) + (.5 * r * (1 - i / 5) ** 5 if nivel == niveles else 0) for i in range(6)], m, x, z, 8, 'rama')
        for k in range(2 if nivel else 0): rama(pts[random.randint(3, 5)], (d * .5 + V((az(-1, 1), az(-1, 1), az(.1, .7)))).normalized(), largo * .62, r * .5, nivel - 1)
        if copa and nivel < 2: bulto('copa', az(.75, 1.15) * t_copa, copa, x + p.x, z + p.y, p.z, .7, .3, 2.4, 4)
    rama(V((0, 0, 0)), V((az(-.1, .1), 0, 1)), alto, r, niveles)
def conifera(x, z, alto, m='aguja', r=.9, pisos=7):
    """Abeto: tronco y faldas de ramas una sobre otra. Un ciprés es lo mismo con un solo piso alto y estrecho."""
    palo('corteza', x, z, alto * .5, .1)
    for i in range(pisos):
        t = i / pisos; rr = r * (1 - .8 * t) * az(.85, 1.1); h = alto * (.18 + .82 * t) if pisos > 1 else .15; hh = (alto - h) if pisos == 1 else alto / pisos * 2.
        bm = bmesh.new(); L = 11; perfil = [(rr * .25, -.04), (rr, 0), (rr * .55, hh * .42), (.04, hh)] if pisos > 1 else [(rr * .5, 0), (rr, hh * .12), (rr * .9, hh * .5), (rr * .45, hh * .85), (.03, hh)]
        anillos(bm, [[bm.verts.new((q * math.cos(a) * (1 + .22 * noise.noise(V((a * 2, k, x + i)))), q * math.sin(a) * (1 + .22 * noise.noise(V((a * 2, k + 5, z + i)))), k)) for a in (2 * math.pi * j / L for j in range(L))] for q, k in perfil])
        pieza('fronda', bm, m, x, z, h, az(0, 6))
def pano(ancho, alto, m, x, z, y, giro=0., onda=.05):
    """Paño que cuelga de su borde de arriba, a la altura `y`, con algo de vuelo."""
    bm = bmesh.new(); n = 8; g = [[bm.verts.new(((i / n - .5) * ancho, onda * math.sin(i * 1.3 + j * .6) * j / n, -j / n * alto)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    return pieza('pano', bm, m, x, z, y, giro)
def estela(x, z, giro, m='granito', ancho=.42, alto=1.15, grueso=.22):
    """Losa hincada de cabeza redonda, sobre su peana."""
    bm = bmesh.new(); n = 12
    perfil = [(-ancho, 0), (ancho, 0)] + [(ancho * math.cos(a), alto + ancho * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))]
    cara = bm.faces.new([bm.verts.new((px, 0, pz)) for px, pz in perfil]); bmesh.ops.extrude_face_region(bm, geom=[cara])
    for v in bm.verts[len(perfil):]: v.co.y = grueso
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.02, segments=2, affect='EDGES')
    pieza('estela', bm, m, x, z, 0, giro, liso=False); bloque(ancho * 2.6, .5, .16, 'piedra', x, z - .1, 0, giro, bisel=.03)
def muro(x, z, giro, hiladas, m='piedra'):
    """Muro en ruinas, sillar a sillar: `hiladas` dice cuántos quedan en cada fila."""
    c, s = math.cos(giro), math.sin(giro)
    for f, n in enumerate(hiladas):
        for i in range(n):
            largo = az(.8, 1.05); d = (i + (f % 2) * .5) * .98 - len(hiladas) * .2
            bloque(largo, .62, .46, m, x + c * d, z - s * d, f * .47, giro + az(-.04, .04), bisel=.04, roto=az(.05, .25))
def paredon(x, z, giro, alturas, m, ancho=.9, grueso=.45):
    """Lienzo de muro desmochado: un tramo por cada altura."""
    c, s = math.cos(giro), math.sin(giro)
    for i, h in enumerate(alturas): bloque(ancho + .04, grueso, h, m, x + c * i * ancho, z - s * i * ancho, 0, giro, bisel=.03, roto=.22)
def vasija(x, z, t=1., m='barro'):
    torno([(r * t, h * t) for r, h in [(.1, 0), (.2, .05), (.3, .25), (.31, .42), (.24, .62), (.13, .74), (.12, .82), (.17, .88), (.15, .9)]], m, x, z, 0, 20, 'vasija')
def barril(x, z, t=1.):
    torno([(r * t, h * t) for r, h in [(.27, 0), (.33, .2), (.36, .45), (.33, .7), (.27, .9), (.24, .9), (.24, .86)]], 'madera', x, z, 0, 16, 'barril')
    for h in (.14, .76): torno([(.325 * t, h * t), (.325 * t, (h + .05) * t)], 'hierro', x, z, 0, 16, 'aro')
def rueda(x, z, r, giro, m='hierro'):
    """Rueda de radios, de pie en el suelo, con el buje de `m`."""
    c, s = math.cos(giro), math.sin(giro); aro = [(r * math.cos(a) * c, -r * math.cos(a) * s, r + .04 + r * math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(21))]
    tubo(aro, [.05] * 21, 'madera', x, z, 6, 'llanta')
    for p in aro[:20:2]: tubo([(0, 0, r + .04), p], [.032, .026], 'madera', x, z, 5, 'radio')
    torno([(.11, -.1), (.11, .1)], m, x, z, r + .04, 10, 'buje', giro, True)
def carro(x, z, giro):
    """Carro de dos ruedas, con la lanza apoyada en el suelo."""
    c, s = math.cos(giro), math.sin(giro)
    for k in (-1, 1): rueda(x - s * k * .75, z - c * k * .75, .5, giro)
    bloque(1.9, 1.3, .1, 'madera', x, z, .6, giro, bisel=.02)
    for k in (-1, 1): bloque(1.9, .06, .34, 'madera', x - s * k * .62, z - c * k * .62, .7, giro, bisel=.015)
    tubo([(c * .9, -s * .9, .62), (c * 2.5, -s * 2.5, .06)], [.05, .04], 'madera', x, z)
fuegos = []
def brasero(x, z):
    bloque(.5, .5, .62, 'piedra', x, z, arriba=.78, bisel=.03)
    torno([(.12, 0), (.16, .04), (.4, .2), (.43, .26), (.39, .26), (.3, .2)], 'bronce', x, z, .62, 20, 'cuenco')
    bulto('brasas', .27, 'brasa', x, z, .84, .35, .3, 3.)
    fuegos.append((x, z, 1.05))
def hoguera(x, z):
    for i in range(6): a = i * 1.05; palo('madera', x + .34 * math.cos(a), z + .34 * math.sin(a), .5, .055, .02, (-.3 * math.cos(a), -.3 * math.sin(a)))
    for i in range(8): a = i * .8; bulto('roca', .11, 'piedra', x + .55 * math.cos(a), z + .55 * math.sin(a), .03, .7, .3, finura=2)
    bulto('brasas', .24, 'brasa', x, z, .06, .4, .3, 3.); fuegos.append((x, z, .4))

# ---- Materiales ----
# Cada uno es una familia de receta y sus colores. Los campos añaden los suyos o cambian estos.
MATS = dict(
    bronce=('metal', dict(a=C(.20, .10, .035), b=C(.42, .25, .09), patina=C(.10, .22, .17), canto=C(.80, .55, .25))),
    hierro=('metal', dict(a=H('#2b2623'), b=H('#4d453d'), patina=H('#6a3a1e'), canto=H('#8d8880'), rug=(.5, .8))),
    madera=('madera', dict(a=H('#4a382a'), b=H('#8a7258'))),
    corteza=('madera', dict(a=H('#2e2620'), b=H('#6e5e4c'), bandas=True, esc=9., dist=6., eje='X', bulto=.03)),
    tronco=('madera', dict(a=C(.10, .065, .04), b=C(.34, .24, .15), bandas=True, esc=3.4, bulto=.02)),
    hoja=('hoja', dict(a=C(.045, .11, .028), b=C(.13, .22, .06), seca=C(.30, .25, .08))),
    barro=('barro', {}), brasa=('brasa', {}))
def material(nombre, familia, **p): MATS[nombre] = (familia, p)

def glifos(s, x, z, col=6.5, fila=9.):
    """Relieve hundido en registros: casillas de tamaño desigual con una figura distinta en cada una."""
    c = s.n('CombineXYZ', 0, i_0=s.op('MULTIPLY', x, col), i_1=s.op('MULTIPLY', z, fila))
    v = s.t.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; v.distance = 'CHEBYCHEV'; s.t.links.new(c, v.inputs['Vector']); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .55
    fig = s.n('TexNoise', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=c, i_1=v.outputs[1]), i_Scale=4.5, i_Detail=1.)
    return s.op('MULTIPLY', s.rampa(v.outputs[0], .36, .30), s.rampa(fig, .47, .53))
def grietas(s, esc, man, a, b):
    g = s.n('TexVoronoi', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='SCALE', i_0=s.n('TexNoise', 1, i_Vector=s.obj, i_Scale=esc * 1.6), i_Scale=.55)), i_Scale=esc, feature='DISTANCE_TO_EDGE')
    return s.op('MULTIPLY', s.rampa(g, .022, .006), s.rampa(man, a, b))
def receta(nombre, s):
    fam, p = MATS[nombre.split('.')[0]]; g = p.get  # hornear() copia los materiales compartidos y les cambia el nombre
    ao = s.ao(.6); hueco = s.rampa(ao, .45, .9, 1, 0); canto = s.rampa(s.ao(.025, True), .6, .92, 1, 0)
    man = s.ruido(1.6, 8, .6); fino = s.ruido(38, 6, .65); gr = s.ruido(.5, 4)
    x, y, z = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(3)]; cara = s.op('ADD', x, y)
    nz = s.n('SeparateXYZ', 2, i_0=s.n('NewGeometry', 1))
    # Lo que se posa (arena, nieve, musgo, polvo): en lo que mira hacia arriba y amontonado al pie.
    pc, p0, p1, pie = CONF['poso']
    posada = s.op('MAXIMUM', s.op('MULTIPLY', s.rampa(nz, .55, .95), s.rampa(man, p0, p1)), s.op('MULTIPLY', s.rampa(s.op('ADD', z, s.op('MULTIPLY', man, .5)), .55, .18), pie))
    def posar(c, k): return s.mez(s.op('MULTIPLY', posada, k), c, pc)
    if fam == 'tierra':
        c = s.mez(s.rampa(man, .3, .7), p['a'], p['b'])
        if g('onda'):
            al = s.n('TexWave', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Rotation=(0, 0, .5)), i_Scale=5., i_Distortion=3.5, i_Detail=2.); c = s.mez(s.op('MULTIPLY', s.rampa(al, .3, .7), .25), c, p['c'])
        else:
            al = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=g('grano', 7.)); c = s.mez(s.op('MULTIPLY', s.op('MAXIMUM', s.rampa(al, .5, .1), hueco), g('hueco', .5)), c, p['c'])
        if g('nevado'): c = s.mez(s.op('MULTIPLY', s.rampa(nz, .25, .6), s.rampa(s.ruido(3.5, 5, .65), .38, .52)), c, pc)
        return ao, c, g('rug', .93), 0., s.op('ADD', al, s.op('MULTIPLY', fino, .5)), g('bulto', .012)
    if fam == 'piedra':
        c = s.mez(s.rampa(man, .3, .72), p['a'], p['b']); c = s.mez(s.op('MULTIPLY', s.rampa(gr, .4, .7), .4), c, g('veta', p['a']))
        al = s.op('ADD', s.op('MULTIPLY', fino, .5), s.op('MULTIPLY', s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=55.), -.35))
        if g('mota'):  # granito
            mota = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=140.); c = s.mez(s.rampa(mota, .25, .12), c, C(.10, .08, .08)); c = s.mez(s.rampa(mota, .5, .7, 0, .4), c, g('mota'))
        if g('sillar'):  # hiladas pintadas: llagas hundidas y cada piedra de un tono
            lad = s.t.nodes.new('ShaderNodeTexBrick'); s.t.links.new(s.n('CombineXYZ', 0, i_0=cara, i_1=z), lad.inputs['Vector']); an, al_h = p['sillar']
            for k, v in dict(Scale=1., Mortar_Size=al_h * .026, Brick_Width=an, Row_Height=al_h, Mortar_Smooth=.25).items(): lad.inputs[k.replace('_', ' ')].default_value = v
            lad.inputs['Color1'].default_value = C(.82, .82, .82); lad.inputs['Color2'].default_value = C(1.12, 1.12, 1.12); lad.inputs['Mortar'].default_value = g('llaga', C(.45, .45, .45))
            c = s.n('VectorMath', 0, operation='MULTIPLY', i_0=c, i_1=lad.outputs[0]); al = s.op('ADD', al, s.op('MULTIPLY', lad.outputs[1], -2.5))
        if g('glifo'):
            col, fila, desde = p['glifo']; gl = s.op('MULTIPLY', glifos(s, cara, z, col, fila), s.rampa(z, desde - .05, desde + .05)); c = s.mez(s.op('MULTIPLY', gl, .55), c, g('sucio', C(.13, .085, .05))); al = s.op('ADD', al, s.op('MULTIPLY', gl, -2.2))
        if g('pintada'):
            # Registros de relieve entre cenefas, con la pintura que queda: azul egipcio, almagre y ocre.
            reg = s.op('FRACT', s.op('MULTIPLY', z, 1 / 1.1)); cenefa = s.op('LESS_THAN', reg, .14); gl = s.op('MULTIPLY', glifos(s, cara, z), s.op('GREATER_THAN', reg, .2))
            queda = s.rampa(s.ruido(2.6, 6, .7), .42, .62); raya = s.op('FRACT', s.op('MULTIPLY', cara, 2.4))
            tinte = s.mez(s.op('GREATER_THAN', raya, .66), s.mez(s.op('GREATER_THAN', raya, .33), C(.05, .22, .30), C(.42, .10, .05)), C(.62, .40, .10))
            c = s.mez(s.op('MULTIPLY', s.op('MULTIPLY', cenefa, queda), .8), c, tinte)
            c = s.mez(s.op('MULTIPLY', gl, .6), c, s.mez(queda, C(.24, .15, .09), C(.07, .20, .26))); al = s.op('ADD', al, s.op('MULTIPLY', gl, -2.))
        if g('k'): c = s.n('VectorMath', 0, operation='SCALE', i_0=c, i_Scale=p['k'])
        # Grietas finas, suciedad en los huecos, cantos comidos, verdín y lo que se posa.
        raja = grietas(s, 1.3, man, .45, .6); c = s.mez(raja, c, C(.10, .07, .05)); al = s.op('ADD', al, s.op('MULTIPLY', raja, -3.))
        c = s.mez(s.op('MULTIPLY', hueco, .75), c, g('sucio', C(.13, .085, .05))); c = s.mez(s.op('MULTIPLY', canto, .5), c, g('borde', p['b']))
        if g('verdin'): vc, v0, v1 = p['verdin']; c = s.mez(s.rampa(s.op('ADD', s.ruido(2.2, 5, .7), s.op('MULTIPLY', hueco, .35)), v0, v1, 0, .85), c, vc)
        lo, hi = g('rug', (.82, .95))
        return ao, posar(c, .85), s.op('ADD', s.rampa(fino, .3, .7, lo, hi), s.op('MULTIPLY', posada, .1)), 0., al, .012
    if fam == 'madera':
        veta = s.n('TexWave', 0, i_Vector=s.obj, i_Scale=g('esc', 30.), i_Distortion=g('dist', 1.5), bands_direction=g('eje', 'Z'))
        c = s.mez(s.rampa(veta, .2, .8) if g('bandas') else s.rampa(fino, .3, .7), p['a'], p['b'])
        if g('pintura'): pt, q0, q1 = p['pintura']; c = s.mez(s.op('MULTIPLY', s.rampa(s.ruido(3., 6, .7), q0, q1), s.rampa(canto, .2, .8, 1, .3)), c, pt)  # la laca salta primero en los cantos
        c = s.mez(s.op('MULTIPLY', hueco, .7), c, C(.04, .028, .02))
        return ao, posar(c, .5), g('rug', .85), 0., s.op('ADD', veta, s.op('MULTIPLY', fino, .6)), g('bulto', .008)
    if fam == 'hoja':
        nervio = s.n('TexWave', 0, i_Vector=s.obj, i_Scale=16., i_Distortion=.5)
        c = s.mez(s.rampa(s.ruido(1.2, 3), .35, .65), p['a'], p['b']); c = s.mez(s.op('MULTIPLY', s.rampa(fino, .5, .8), .6), c, p['seca'])  # puntas secas
        c = s.mez(s.op('MULTIPLY', s.rampa(nervio, .4, .6), .35), c, C(.02, .05, .015))
        return ao, c, .55, 0., nervio, .01
    if fam == 'tela':
        c = s.mez(s.rampa(man, .3, .7), p['a'], p['b'])
        if g('raya'): rc, rn = p['raya']; c = s.mez(s.op('GREATER_THAN', s.op('FRACT', s.op('MULTIPLY', z, rn)), .5), c, rc)
        c = s.mez(s.op('MULTIPLY', hueco, .6), c, C(.05, .04, .03))
        return ao, posar(c, .45), .9, 0., s.op('ADD', s.ruido(90, 2), s.op('MULTIPLY', man, 2.)), .006
    if fam == 'barro':
        c = s.mez(s.rampa(man, .3, .7), C(.36, .13, .06), C(.56, .26, .13)); banda = s.op('MULTIPLY', s.op('GREATER_THAN', z, .46), s.op('LESS_THAN', z, .56))
        c = s.mez(s.op('MULTIPLY', banda, .8), c, C(.10, .05, .03)); c = s.mez(s.op('MULTIPLY', hueco, .6), c, C(.10, .05, .03))
        return ao, posar(c, .6), s.rampa(fino, .3, .7, .6, .8), 0., fino, .004
    if fam == 'metal':
        c = s.mez(s.rampa(man, .35, .65), p['a'], p['b']); c = s.mez(s.op('MULTIPLY', s.rampa(s.op('MULTIPLY', hueco, gr), .2, .5), .7), c, p['patina'])
        c = s.mez(s.op('MULTIPLY', canto, .7), c, p['canto']); lo, hi = g('rug', (.35, .6)); return ao, c, s.rampa(fino, .3, .7, lo, hi), .9, fino, .003
    return ao, s.mez(s.rampa(fino, .4, .7), C(.03, .012, .008), C(.9, .25, .04)), .9, 0., fino, .01  # brasas

def coronas(ancho):
    """Coronas de adoquines de un ancho dado, del centro al borde del ruedo."""
    return [(0, ancho, 1)] + [(ancho * k, ancho * (k + 1), round(2 * math.pi * ancho * (k + .5) / (ancho * 1.25))) for k in range(1, int(5.7 / ancho))]
def losas(s, a, b, tono, junta=C(.09, .06, .04), pintura=None, cubre=(.6, .72), talla=True, relleno=None, filas=[(0, 1.25, 1), (1.25, 1.7, 16), (1.7, 3.1, 9), (3.1, 4.3, 14), (4.3, 4.85, 36), (4.85, 5.7, 22)]):
    """El ruedo enlosado: coronas de losas con un sol tallado en el centro, grietas y, en las juntas y a manchas, lo que se posa. `pintura` da color (centro, borde) a las coronas estrechas, y `relleno`, a las juntas si no es lo mismo que se posa."""
    x, y = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(2)]; r = s.op('SQRT', s.op('ADD', s.op('MULTIPLY', x, x), s.op('MULTIPLY', y, y))); an = s.op('ADD', s.op('DIVIDE', s.op('ARCTAN2', y, x), 2 * math.pi), .5)
    man = s.ruido(1.2, 8, .62); fino = s.ruido(34, 6, .65); gr = s.ruido(.4, 4)
    llaga, vario, pintada = 0., 0., 0.
    for i, (r0, r1, n) in enumerate(filas):
        en = s.op('MULTIPLY', s.op('GREATER_THAN', r, r0), s.op('LESS_THAN', r, r1)); cual = s.op('ADD', s.op('MULTIPLY', an, float(n)), i * .37); f = s.op('FRACT', cual)
        borde = s.op('MULTIPLY', s.op('MINIMUM', f, s.op('SUBTRACT', 1., f)), s.op('DIVIDE', s.op('MULTIPLY', r, 2 * math.pi), float(n)))  # metros hasta la llaga de al lado
        d = s.op('MINIMUM', s.op('MINIMUM', s.op('SUBTRACT', r, r0), s.op('SUBTRACT', r1, r)), borde if n > 1 else 9.)
        llaga = s.op('ADD', llaga, s.op('MULTIPLY', en, s.rampa(d, .035, .008)))
        vario = s.op('ADD', vario, s.op('MULTIPLY', en, s.n('TexWhiteNoise', 0, noise_dimensions='2D', i_Vector=s.n('CombineXYZ', 0, i_0=s.op('FLOOR', cual), i_1=float(i)))))
        if pintura and r1 - r0 < .6: pintada = s.op('ADD', pintada, s.op('MULTIPLY', en, s.op('GREATER_THAN', s.op('FRACT', s.op('MULTIPLY', s.op('FLOOR', cual), .5)), .25)))
    c = s.mez(s.rampa(man, .3, .7), a, b); c = s.mez(s.rampa(vario, 0., 1., 0., .45), c, tono)
    if pintura: c = s.mez(s.op('MULTIPLY', pintada, s.rampa(s.ruido(3., 6, .7), .4, .6, .1, .75)), c, s.mez(s.op('GREATER_THAN', r, 3.), pintura[1], pintura[0]))
    # El sol del centro: disco y rayos hundidos.
    rayo = s.op('MULTIPLY', s.rampa(s.op('ABSOLUTE', s.op('SUBTRACT', s.op('FRACT', s.op('MULTIPLY', an, 16.)), .5)), .22, .16), s.op('MULTIPLY', s.op('GREATER_THAN', r, .5), s.op('LESS_THAN', r, 1.08)))
    hundido = s.op('MULTIPLY', s.op('MAXIMUM', rayo, s.rampa(s.op('ABSOLUTE', s.op('SUBTRACT', r, .4)), .05, .03)), 1. if talla else 0.); c = s.mez(s.op('MULTIPLY', hundido, .5), c, junta)
    raja = grietas(s, .75, man, .42, .58)
    poso = s.op('MAXIMUM', s.op('MULTIPLY', llaga, s.rampa(man, .25, .5)), s.rampa(s.op('ADD', gr, s.op('MULTIPLY', fino, .12)), *cubre)); orilla = s.rampa(s.op('ADD', r, s.op('MULTIPLY', man, 1.6)), 5.6, 6.5)
    c = s.mez(s.op('MAXIMUM', llaga, raja), c, junta); c = s.mez(s.op('MULTIPLY', poso, .92), c, relleno or CONF['poso'][0]); c = s.mez(orilla, c, CONF['orilla']); poso = s.op('MAXIMUM', poso, orilla)
    al = s.op('ADD', s.op('MULTIPLY', fino, .35), s.op('ADD', s.op('MULTIPLY', s.op('MAXIMUM', llaga, raja), -3.), s.op('ADD', s.op('MULTIPLY', hundido, -1.6), s.op('MULTIPLY', vario, .8))))
    al = s.op('MULTIPLY', al, s.op('SUBTRACT', 1., poso))
    ao = s.op('SUBTRACT', 1., s.op('MULTIPLY', s.op('MAXIMUM', llaga, s.op('MAXIMUM', raja, hundido)), s.op('SUBTRACT', .6, s.op('MULTIPLY', poso, .6))))
    return ao, c, s.op('ADD', s.rampa(fino, .3, .7, .62, .85), s.op('MULTIPLY', poso, .1)), 0., al, .02
def claro(s, a, b, piedra, charco=None, grieta=0.):
    """El ruedo de tierra: un claro pisado, con guijarros, grietas si está seco y charcos o hielo (color, rugosidad, desde, hasta) si no."""
    x, y = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(2)]; r = s.op('SQRT', s.op('ADD', s.op('MULTIPLY', x, x), s.op('MULTIPLY', y, y)))
    man = s.ruido(1.2, 8, .62); fino = s.ruido(34, 6, .65); pisado = s.ruido(4.5, 4, .7)
    c = s.mez(s.rampa(man, .3, .7), a, b); c = s.mez(s.op('MULTIPLY', s.rampa(pisado, .45, .7), .5), c, a)
    canto = s.op('MULTIPLY', s.rampa(s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=11.), .13, .05), s.rampa(s.ruido(.9, 3), .5, .6)); c = s.mez(canto, c, piedra)
    raja = s.op('MULTIPLY', grietas(s, 1.1, man, .3, .5), grieta); c = s.mez(raja, c, C(.05, .04, .03))
    al = s.op('ADD', s.op('ADD', s.op('MULTIPLY', pisado, 1.2), s.op('MULTIPLY', fino, .35)), s.op('ADD', s.op('MULTIPLY', canto, 1.5), s.op('MULTIPLY', raja, -3.)))
    orilla = s.rampa(s.op('ADD', r, s.op('MULTIPLY', man, 2.)), 5., 6.5); rug = s.rampa(fino, .3, .7, .8, .95)
    if charco:
        cc, cr, c0, c1 = charco; k = s.op('MULTIPLY', s.rampa(s.op('ADD', s.ruido(.55, 3), s.op('MULTIPLY', pisado, .15)), c0, c1), s.op('SUBTRACT', 1., canto)); c = s.mez(k, c, cc); al = s.op('MULTIPLY', al, s.op('SUBTRACT', 1., k)); rug = s.op('ADD', rug, s.op('MULTIPLY', k, s.op('SUBTRACT', cr, rug)))
    return s.op('SUBTRACT', 1., s.op('MULTIPLY', raja, .5)), s.mez(orilla, c, CONF['orilla']), rug, 0., s.op('MULTIPLY', al, s.op('SUBTRACT', 1., s.op('MULTIPLY', orilla, .6))), .025

# ---- Los campos ----
# Cada uno coloca sus piezas y devuelve lo que se posa (color, desde, hasta, cuánto al pie), el color de la orilla del ruedo y la receta del ruedo.
def desierto():
    """La puerta de un templo medio enterrado en la arena."""
    ARENA = C(.56, .40, .215); cal = dict(a=C(.40, .28, .16), b=C(.66, .51, .33), veta=C(.52, .33, .19), borde=C(.78, .64, .45))
    material('tierra', 'tierra', a=C(.50, .345, .18), b=C(.62, .46, .26), c=C(.40, .27, .14), onda=True); material('piedra', 'piedra', **cal)
    material('pintada', 'piedra', sillar=(1.15, .47), pintada=True, **cal); material('sombra', 'piedra', k=.45, **cal)
    material('granito', 'piedra', a=C(.33, .16, .12), b=C(.50, .27, .21), veta=C(.30, .16, .13), mota=C(.72, .60, .55), glifo=(9., 5.5, 1.), borde=C(.78, .64, .45), rug=(.55, .7))
    material('cedro', 'madera', a=C(.16, .07, .03), b=C(.30, .15, .07))
    def pilono(x, z, ancho=5.2, fondo=2.5):
        """Torre de la puerta de un templo: muro en talud con su bocel en las esquinas y dos nichos para los mástiles."""
        bloque(ancho, fondo, TECHO, 'pintada', x, z, arriba=.86, bisel=.05)
        bloque(ancho + .5, fondo + .5, .45, 'piedra', x, z, bisel=.06)
        for sx in (-1, 1):
            for sz in (-1, 1): torno([(.09, 0), (.09, TECHO)], 'piedra', x + sx * (ancho / 2 - .16), z + sz * (fondo / 2 - .14), .45, 10)
            # El mástil de cedro en su nicho, con abrazaderas de bronce.
            px = x + sx * ancho * .22; pz = z + fondo / 2 - .03
            bloque(.5, .3, TECHO, 'sombra', px, pz, bisel=.02)
            torno([(.11, 0), (.1, TECHO)], 'cedro', px, pz + .16, .45, 12)
            for h in (.9, 2.3): torno([(.125, 0), (.125, .1)], 'bronce', px, pz + .16, h, 12)
    def obelisco(x, z):
        bloque(1.25, 1.25, .28, 'piedra', x, z, bisel=.04); bloque(.95, .95, .3, 'granito', x, z, .28, bisel=.04)
        bloque(.62, .62, TECHO, 'granito', x, z, .58, arriba=.72, bisel=.02)
    def columna(x, z, alto=3.05, rota=False):
        """Columna papiriforme: fuste abombado, ataduras y capitel abierto."""
        p = [(.6, 0), (.6, .1), (.52, .17), (.4, .2), (.46, .5), (.47, .9)]
        p += [(.3 + .1 * az(.2, 1), alto * .45 + .08 * i) for i in range(3)] if rota else [(.42, alto * .7), (.38, alto - .75), (.4, alto - .73), (.4, alto - .55), (.36, alto - .53), (.4, alto - .3), (.62, alto - .04), (.6, alto)]
        torno(p, 'pintada', x, z, 0, 32, 'columna')
        if not rota: bloque(.9, .9, .22, 'piedra', x, z, alto, bisel=.03)
    pilono(-10.6, -13.4); pilono(11.2, -13.4)
    obelisco(-5.4, -11.4); obelisco(6.4, -11.4)
    columna(-11.9, -10.3); columna(-9.7, -10., rota=True); columna(10.6, -10.); columna(12.9, -10.2)
    bloque(3.6, .95, .5, 'pintada', 11.75, -10.1, 3.27, bisel=.04)  # el arquitrabe que aún aguanta
    muro(-7.4, -11.6, .22, [5, 4, 2, 1]); muro(8.2, -12.4, -.12, [4, 3, 3, 1]); muro(.9, -13.4, .05, [3, 1])
    for x, z, giro in [(-8.6, -9.4, .7), (-6.2, -10.4, 2.1), (9.1, -11., .3), (2.6, -12.6, 1.2), (-1.2, -13, 2.6)]:  # sillares caídos
        bloque(az(.7, 1), .6, .46, 'piedra', x, z, -.08, giro, bisel=.04, roto=.3)
    for x, z, alto, cae in [(-7.9, -9.2, 2.4, .1), (-9., -11.2, 3., -.09), (8.3, -9.4, 2.6, -.1), (9.8, -11.8, 2.9, .08), (-14.6, -11., 2.6, .07), (15.4, -10.6, 2.7, -.06), (-18.5, -12.4, 2.8, .05), (19.2, -12.2, 2.6, -.05), (3.9, -14.2, 2.8, .05)]: palmera(x, z, alto, cae)
    for x, z, t in [(-3.5, -12.3, 1.), (-2.8, -12.7, .8), (-3.1, -11.9, .6), (6.9, -9.9, 1.), (7.5, -10.2, .75), (-5.9, -9.2, .9)]: vasija(x, z, t)
    bulto('vasija', .3, 'barro', 6.4, -9.5, .12, .5, .1)  # una, volcada
    brasero(-3.2, -9.3); brasero(4.1, -9.3)
    estela(-6.9, -8.6, .25); estela(9.6, -8.7, -.3); rocas(26)
    # La arena lo va tapando todo: contra los muros y a lo largo del fondo.
    for x, z, rx, rz, h in [(-10.6, -11.8, 4.2, 1.9, .55), (11.2, -11.8, 4.4, 1.8, .5), (-7.4, -10.9, 2.8, 1.2, .3), (8.2, -11.7, 2.6, 1.3, .32), (-5.4, -11, 1.5, 1.1, .2), (6.4, -11, 1.5, 1.1, .2),
                           (-11, -9.5, 2.6, 1.2, .25), (11.8, -9.4, 2.8, 1.2, .25), (0.6, -13.2, 3.2, 1.4, .35)]: monticulo(x, z, rx, rz, h, az(-.3, .3))
    lomas()
    return dict(poso=(ARENA, .35, .6, 1.), orilla=ARENA, ruedo=lambda s: losas(s, C(.36, .25, .145), C(.56, .43, .27), C(.30, .21, .13), pintura=(C(.05, .21, .28), C(.42, .11, .055))))

def templo():
    """Las ruinas de un santuario griego: columnas dóricas sobre su grada, un altar y cipreses."""
    POLVO = H('#9c9076'); mar = dict(a=H('#9a917e'), b=H('#d6cdb8'), veta=H('#857b68'), borde=H('#eee6d2'), sucio=H('#4a4034'), verdin=(H('#6f6a3a'), .62, .8))
    material('piedra', 'piedra', **mar); material('grada', 'piedra', sillar=(1.6, .25), **mar)
    material('tierra', 'tierra', a=H('#7a6c4c'), b=H('#a39468'), c=H('#5d6a34'), grano=9., hueco=.6); material('cipres', 'tierra', a=H('#1c3320'), b=H('#35512c'), c=H('#0c1a10'), grano=9., hueco=.75, bulto=.05)
    material('olivo', 'tierra', a=H('#55663f'), b=H('#8c9a6c'), c=H('#27331e'), grano=11., hueco=.7, bulto=.04)
    def dorica(x, z, y, alto=3.3, rota=0.):
        """Columna dórica de tambores, con sus estrías; `rota` dice a qué altura se partió."""
        h = rota or alto; n = max(1, round(h / .8))
        for i in range(n): torno([(.43 - .09 * (i * h / n) / alto, 0), (.43 - .09 * ((i + 1) * h / n) / alto, h / n - .012)], 'piedra', x + az(-.012, .012), z, y + i * h / n, 20, 'tambor', az(0, .3), liso=False)
        if not rota: torno([(.34, 0), (.5, .2), (.5, .24)], 'piedra', x, z, y + alto, 24, 'equino'); bloque(1.08, 1.08, .2, 'piedra', x, z, y + alto + .24, bisel=.03)
    for lado, x0, cols in ((-1, -9.9, [(-13.3, 0), (-11.2, 0), (-9.1, 0), (-7., 1.5), (-5.6, 0)]), (1, 10.1, [(5.9, 0), (7.2, .9), (9.3, 0), (11.4, 0), (13.5, 0)])):
        for i in range(3): bloque(10.4 - i * .7, 3.4 - i * .7, .25, 'grada', x0, -12.6, i * .25, bisel=.03)
        for x, rota in cols: dorica(x, -11.6, .75, rota=rota)
        bloque(4.2, 1.6, 2.6, 'grada', x0 + lado * 2.5, -13.4, .75, bisel=.04)  # lo que queda del muro de la cella
    for x, z, giro in [(-6.3, -10.3, .5), (-5.1, -9.5, 1.9), (7.1, -10.2, 2.3), (5.6, -9.6, .2), (1.8, -12.9, 1.)]: torno([(.4, -.38), (.38, .38)], 'piedra', x, z, .38, 20, 'tambor', giro, True, liso=False)  # tambores caídos
    bloque(2.4, .7, .5, 'piedra', -3.6, -12.2, -.06, .3, roto=.25); bloque(1.08, 1.08, .2, 'piedra', 6.6, -9.2, -.03, .7, roto=.2)
    # El altar, con su fuego, y dos trípodes.
    for i in range(2): bloque(2.6 - i * .5, 1.5 - i * .4, .22, 'grada', .5, -12., i * .22, bisel=.03)
    bloque(1.6, .9, .85, 'piedra', .5, -12., .44, bisel=.05); bloque(1.8, 1.05, .14, 'piedra', .5, -12., 1.29, bisel=.04); bulto('brasas', .3, 'brasa', .5, -12., 1.45, .35, .3, 3.); fuegos.append((.5, -12., 1.65))
    brasero(-3.4, -9.4); brasero(4.3, -9.4)
    for x, z, h in [(-16.5, -13.6, 4.2), (-8.6, -14.3, 4.4), (-5.2, -14., 3.9), (5.4, -14.2, 4.3), (16.8, -13.4, 4.), (-19.5, -12., 4.), (19.8, -12.2, 4.2)]: conifera(x, z, h, 'cipres', .5, 1)
    arbol(-8.4, -9.5, 1.5, r=.2, copa='olivo', t_copa=.85); arbol(9., -9.4, 1.4, r=.2, copa='olivo', t_copa=.8); arbol(3.2, -13.9, 1.6, r=.2, copa='olivo', t_copa=.9)
    for x, z, t in [(-2.2, -11.6, 1.), (-1.7, -12.1, .75), (2.9, -11.7, .9), (-6.9, -8.9, .8), (7.9, -9., 1.)]: vasija(x, z, t)
    muro(-3.2, -13.5, .04, [4, 2]); muro(2.6, -13.6, -.05, [3, 2, 1]); rocas(22); matas(26, (.25, .5), ancho=.1)
    for x, z, rx, rz, h in [(-9.9, -10.7, 5.4, 1., .2), (10.1, -10.7, 5.4, 1., .2), (.5, -13.2, 4., 1.4, .3)]: monticulo(x, z, rx, rz, h)
    lomas()
    return dict(poso=(POLVO, .5, .7, .6), orilla=H('#8f8772'), ruedo=lambda s: losas(s, H('#8f8674'), H('#c9c0aa'), H('#75705f'), junta=H('#2e2820'), pintura=(H('#2c4a6a'), H('#8a3a26'))))

def estepa():
    """Un campamento en la estepa: yurtas, estandartes de cola de caballo, hogueras y un carro."""
    material('piedra', 'piedra', a=H('#6a665c'), b=H('#a39d8e'), sucio=H('#33302a'), verdin=(H('#8a8a44'), .6, .8))
    material('tierra', 'tierra', a=H('#6e7440'), b=H('#a09a5a'), c=H('#434d26'), grano=14., hueco=.6, bulto=.03); material('hierba', 'hoja', a=H('#59652e'), b=H('#a39c58'), seca=H('#c9b878'))
    material('fieltro', 'tela', a=H('#b5ab94'), b=H('#ded6c0')); material('techo', 'tela', a=H('#8f8468'), b=H('#b8ad90'), raya=(H('#7a3324'), .9)); material('crin', 'madera', a=H('#17130f'), b=H('#4a4036'), bandas=True, esc=40., eje='Z', dist=4., bulto=.02)
    material('puerta', 'madera', a=H('#5a3a22'), b=H('#8a5a34'), pintura=(H('#a03a1c'), .35, .6)); material('rojo', 'tela', a=H('#7a1c14'), b=H('#b03a22')); material('cuero', 'tela', a=H('#4a3222'), b=H('#80603e'))
    def yurta(x, z, r):
        torno([(r, 0), (r, 1.3), (r + .05, 1.34)], 'fieltro', x, z, 0, 32, 'yurta'); torno([(r + .07, 1.3), (r * .62, 1.95), (.42, 2.3), (.4, 2.42), (.3, 2.42)], 'techo', x, z, 0, 32, 'cubierta')
        for h in (.45, .95, 1.27): torno([(r + .025, h), (r + .025, h + .05)], 'crin', x, z, 0, 32, 'soga')
        bloque(1., .16, 1.3, 'puerta', x + .5, z + r - .03, 0, -.22, bisel=.02); bloque(1.2, .2, .1, 'madera', x + .5, z + r - .02, 1.3, -.22, bisel=.02)
    yurta(-11., -12.4, 2.5); yurta(11.6, -12.8, 2.7); yurta(3.4, -14.8, 1.9); yurta(-19.5, -12.6, 2.2)
    for x, z in [(-6.6, -9.6), (7.2, -9.8), (-13.6, -9.3), (14.6, -9.5), (-1.5, -13.)]:  # estandartes de cola de caballo
        palo('madera', x, z, 3.1, .05); torno([(.03, 2.5), (.17, 2.62), (.14, 2.9), (.19, 3.08), (.05, 3.12)], 'crin', x, z, 0, 12, 'cola'); torno([(.2, 3.08), (.2, 3.13)], 'bronce', x, z, 0, 12)
    hoguera(-3.1, -10.1); hoguera(4.6, -10.5); carro(8.3, -11., .5)
    # El palenque de los caballos y los fardos.
    for x in (-8.6, -6.4): palo('madera', x, -11.3, 1.15, .06)
    tubo([(-8.9, 0, 1.05), (-6.1, 0, 1.08)], [.045, .045], 'madera', 0, -11.3); pano(1.3, .7, 'rojo', -7.5, -11.3, 1.08)
    for x, z, g in [(6.1, -9.3, .3), (6.7, -9.6, 1.2), (-9.6, -9.6, .8), (-4.6, -12.2, .2)]: bulto('fardo', .32, 'cuero', x, z, .2, .6, .3, 1.8, largo=1.4, giro=g); torno([(.29, -.03), (.29, .03)], 'crin', x, z, .16, 12, 'soga', g + math.pi / 2, True)
    for x, z, g in [(-5.2, -8.9, .2), (9.9, -8.8, -.3), (1.2, -13.6, .1)]: bloque(.42, .3, az(1., 1.4), 'piedra', x, z, 0, g, arriba=.7, bisel=.06, roto=.25)  # piedras hincadas
    rocas(18); matas(70, (.25, .6), 'hierba', .07)
    for x, z, rx, rz, h in [(-11, -10.4, 4.5, 1.2, .25), (11.6, -10.5, 4.6, 1.2, .25), (0, -13.4, 5., 1.5, .4), (-5, -12.6, 2.5, 1.2, .3), (6, -13., 2.6, 1.2, .3)]: monticulo(x, z, rx, rz, h)
    lomas(alto=(.4, 1.))
    return dict(poso=(H('#8a8052'), .5, .7, .7), orilla=H('#6f7440'), ruedo=lambda s: claro(s, H('#5e5138'), H('#9a8a62'), H('#a8a294'), grieta=.8))

def nieve():
    """Un poblado del norte en invierno: empalizada con escudos, piedras rúnicas y abetos cargados de nieve."""
    NIEVE = H('#dfe7f2')
    material('piedra', 'piedra', a=H('#4a4c52'), b=H('#868a92'), sucio=H('#23252a'), borde=H('#a6aab2'), verdin=(H('#6a7458'), .62, .8))
    material('runa', 'piedra', a=H('#4a4c52'), b=H('#7c8088'), sucio=H('#7a1c14'), glifo=(7., 7., .25), borde=H('#a6aab2'))
    material('tierra', 'tierra', a=H('#b9c8dc'), b=H('#f2f6fb'), c=H('#8fa2be'), grano=3., hueco=.4, rug=.7); material('aguja', 'tierra', a=H('#14301f'), b=H('#2c4c30'), c=H('#0a1810'), grano=12., hueco=.75, bulto=.05, nevado=True)
    material('madera', 'madera', a=H('#3a2c22'), b=H('#77624e')); material('hierro', 'metal', a=H('#22201f'), b=H('#454240'), patina=H('#5c3420'), canto=H('#8d8880'), rug=(.5, .8))
    for nombre, c in (('rojo', '#8a2018'), ('azul', '#24486a'), ('ocre', '#b58a2c')): material(nombre, 'madera', a=H('#4a3a2c'), b=H('#7a644e'), pintura=(H(c), .3, .5))
    material('bronce', *MATS['hierro'][:1], **MATS['hierro'][1])  # los braseros, de hierro
    def empalizada(x0, x1, z):
        n = int((x1 - x0) / .34)
        for i in range(n + 1):
            h = az(2.5, 3.); x = x0 + (x1 - x0) * i / n; torno([(.17, 0), (.165, h - .35), (.03, h)], 'madera', x, z + az(-.04, .04), 0, 8, 'tronco', az(0, 6))
            if i % 6 == 3:  # escudos redondos: la tabla pintada, el aro y el umbo de hierro
                y = az(1.5, 1.8)
                for perfil, m in (([(.4, 0), (.4, .05)], ('rojo', 'azul', 'ocre')[i // 6 % 3]), ([(.44, -.02), (.44, .07), (.39, .07), (.39, .04)], 'hierro'), ([(.13, .04), (.11, .1), (.05, .15)], 'hierro')): torno(perfil, m, x, z + .25, y, 22, 'escudo', 0, True, liso=False)
        for h in (.9, 2.): tubo([(x0, 0, h), (x1, 0, h)], [.06, .06], 'madera', 0, z + .17)
    empalizada(-19., -7.2, -12.6); empalizada(7.6, 19.5, -12.8)
    for x in (-6.6, 7.): torno([(.3, 0), (.28, 3.3), (.05, 3.7)], 'madera', x, -12.6, 0, 10, 'jamba')  # las jambas de la puerta, abierta
    for x, z, g, h in [(-6.2, -9.1, .3, 1.5), (8.1, -9.3, -.25, 1.3), (1., -12.8, .1, 1.7)]: estela(x, z, g, 'runa', .45, h, .26)
    for x, z, h in [(-9.4, -10.3, 3.4), (-13.2, -10.8, 4.), (9.8, -10.6, 3.6), (13.8, -10.4, 4.2), (-3.6, -14.2, 3.8), (4.4, -14.4, 4.), (-16.8, -9.8, 3.8), (17.4, -10., 3.6), (0.2, -14.9, 4.4)]: conifera(x, z, h, r=1.15)
    brasero(-3.3, -9.4); brasero(4.2, -9.4)
    # La leñera y un trineo.
    for i in range(9): tubo([(-.7, 0, 0), (.7, 0, 0)], [.11, .11], 'madera', -11. + az(-.05, .05), -9.4 - (i % 4) * .22 - (i // 4) * .11, 8).location.z = .11 + (i // 4) * .2
    for k in (-.35, .35): tubo([(-.9, k, .06), (.7, k, .06), (1., k, .3)], [.035, .035, .03], 'madera', 6.4, -10.)
    bloque(1.4, .8, .08, 'madera', 6.3, -10., .2, bisel=.02); bulto('fardo', .3, 'tierra', 6.3, -10., .38, .5, .15, 1., largo=1.6)
    rocas(20, r=(.2, .6))
    for x, z, rx, rz, h in [(-13, -11.9, 6.5, 1.3, .5), (13.5, -12.1, 6.5, 1.3, .5), (-9.4, -10., 2.4, 1.2, .3), (9.8, -10.2, 2.4, 1.2, .3), (0, -13.6, 5.5, 1.5, .45), (-6, -9.2, 1.4, .9, .2), (8, -9.4, 1.4, .9, .2), (-11, -9.3, 1.8, 1., .25)]: monticulo(x, z, rx, rz, h)
    lomas(alto=(.5, 1.1))
    return dict(poso=(NIEVE, .12, .3, 1.), orilla=H('#c4d0e0'), ruedo=lambda s: claro(s, H('#4f4a44'), H('#8f8c88'), H('#6e7078'), charco=(H('#a9c0d8'), .45, .54, .64)))

def castillo():
    """El patio de armas: una torre, el lienzo de muralla con sus almenas, el portón, el pozo y los pendones."""
    sil = dict(a=H('#5c564c'), b=H('#989080'), veta=H('#6a5a44'), sucio=H('#262220'), borde=H('#b4ac9c'), verdin=(H('#4f5a34'), .58, .78))
    material('piedra', 'piedra', **sil); material('sillar', 'piedra', sillar=(.7, .34), **sil); material('tierra', 'tierra', a=H('#4d4436'), b=H('#7a6c56'), c=H('#3c4a2a'), grano=10., hueco=.6)
    material('porton', 'madera', a=H('#33261c'), b=H('#6a5038'), bandas=True, esc=9., eje='X', dist=1.), material('paja', 'tierra', a=H('#9a7c34'), b=H('#d2b25c'), c=H('#5e4a20'), grano=30., hueco=.6, bulto=.02)
    material('rojo', 'tela', a=H('#6e1512'), b=H('#b02a20')); material('azul', 'tela', a=H('#1c3460'), b=H('#3a5c98'), raya=(H('#c9a53a'), 1.6)); material('teja', 'madera', a=H('#3a2a20'), b=H('#6a4a34'), bandas=True, esc=14., eje='Y')
    torno([(3.25, 0), (3.15, .5), (3.1, TECHO + .3)], 'sillar', -12.2, -13.8, 0, 40, 'torre'); bloque(1., .2, 2.2, 'porton', -10.6, -11.1, 0, -.5, bisel=.03)
    # El lienzo, con su adarve y sus almenas.
    bloque(6.4, 1.3, 2.75, 'sillar', -7.2, -13.6, bisel=.04); bloque(6.6, 1.5, .2, 'piedra', -7.2, -13.6, 2.75, bisel=.03)
    for i in range(5): bloque(.75, .5, .62, 'piedra', -9.9 + i * 1.35, -13.1, 2.95, bisel=.04)
    # La casa de la puerta: dos cubos, el arco y el portón de roble con sus herrajes.
    for x in (8.2, 14.2): bloque(2.9, 2.9, TECHO + .3, 'sillar', x, -13.2, bisel=.06); bloque(3.2, 3.2, .4, 'piedra', x, -13.2, bisel=.06)
    bloque(3.2, 1.6, .8, 'sillar', 11.2, -13.4, 3.05, bisel=.04); bloque(3.1, .25, 3.05, 'porton', 11.2, -12.9, bisel=.02)
    for h in (.7, 1.7, 2.6): bloque(3.1, .05, .12, 'hierro', 11.2, -12.76, h, bisel=.01)
    for x, z, y in [(9.75, -11.7, 2.1), (-10.4, -12.9, 2.), (-4.2, -12.9, 2.)]: tubo([(0, 0, y), (0, .28, y + .4)], [.035, .05], 'madera', x, z); bulto('brasas', .09, 'brasa', x, z + .3, y + .46, 1., .3, 3., 2); fuegos.append((x, z + .3, y + .62))
    for x, z, m, g in [(-7.8, -10.1, 'rojo', .15), (6.2, -10.3, 'azul', -.2), (-14.8, -10.2, 'azul', .1), (15.6, -10.4, 'rojo', -.1)]:  # pendones
        palo('madera', x, z, 3.5, .05); tubo([(-.55, 0, 3.2), (.55, 0, 3.2)], [.03, .03], 'madera', x, z); pano(1., 1.9, m, x, z + .04, 3.18, g, .07)
    # El pozo.
    torno([(.9, 0), (.9, .75), (.62, .78), (.62, .15)], 'sillar', -2.4, -11.8, 0, 22, 'brocal')
    for k in (-.78, .78): palo('madera', -2.4 + k, -11.8, 2.1, .07)
    tubo([(-.9, 0, 1.75), (.9, 0, 1.75)], [.06, .06], 'madera', -2.4, -11.8)
    for k, g in ((-.42, .6), (.42, -.6)): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.scale(bm, vec=(2.1, 1.05, .07), verts=bm.verts); bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(g, 3, 'X'), verts=bm.verts); pieza('tejado', bm, 'teja', -2.4, -11.8 + k, 2.35, liso=False)
    torno([(.12, 0), (.16, .28), (.15, .28)], 'madera', -1.4, -11.3, 0, 12, 'cubo')
    for x, z, t in [(4.6, -9.5, 1.), (5.3, -9.3, .85), (4.9, -10.1, 1.1), (-5.6, -9.3, 1.), (2.4, -12.6, 1.)]: barril(x, z, t)
    for x, z, t, g in [(-6.5, -9.6, .7, .3), (-6.3, -10.4, .55, 1.), (6.6, -11.2, .65, .2), (3.2, -12.9, .6, .7)]: bloque(t, t, t * .8, 'madera', x, z, 0, g, bisel=.02)
    for x, z, y, g in [(-9.3, -11.4, 0, .2), (-8.1, -11.6, 0, -.1), (-8.7, -11.5, .5, .1), (1., -13.2, 0, .5)]: bloque(1.1, .6, .5, 'paja', x, z, y, g, bisel=.07, roto=.12)  # balas de paja
    carro(7.6, -9.6, 2.7)
    # El astillero de las lanzas.
    for x in (-4.4, -3.2): palo('madera', x, -9.3, 1.1, .05)
    tubo([(-4.5, 0, 1.), (-3.1, 0, 1.)], [.04, .04], 'madera', 0, -9.3)
    for i in range(4): tubo([(0, .45, 0), (0, 0, 2.2)], [.025, .02], 'madera', -4.25 + i * .32, -9.3); torno([(.045, 2.15), (.0, 2.45)], 'hierro', -4.25 + i * .32, -9.3, 0, 6, 'punta')
    rocas(12, r=(.1, .25))
    for x, z, rx, rz, h in [(-8, -12.7, 5., .9, .2), (11, -11.5, 5., .9, .2), (0.5, -13.6, 4., 1.3, .3)]: monticulo(x, z, rx, rz, h)
    lomas()
    return dict(poso=(H('#6a6050'), .55, .72, .6), orilla=H('#6f675b'), ruedo=lambda s: losas(s, H('#5f584e'), H('#8f887a'), H('#4a443c'), junta=H('#1c1a18'), cubre=(.68, .8), talla=False, filas=coronas(.44)))

def selva():
    """Una ciudad perdida: el pie de una pirámide con su escalinata, estelas labradas y la selva comiéndoselo todo."""
    MUSGO = H('#4a6426'); pie = dict(a=H('#55564a'), b=H('#8e8c76'), veta=H('#4a4e3c'), sucio=H('#1c2016'), borde=H('#a4a28a'), verdin=(H('#3c5a22'), .5, .7))
    material('piedra', 'piedra', **pie); material('sillar', 'piedra', sillar=(.9, .33), **pie); material('labrada', 'piedra', glifo=(5., 5., .15), **pie)
    material('tierra', 'tierra', a=H('#33451f'), b=H('#5e7430'), c=H('#1c2814'), grano=12., hueco=.6, bulto=.03); material('corteza', 'madera', a=H('#262a1c'), b=H('#5e5a44'), bandas=True, esc=7., dist=6., eje='X', bulto=.04)
    material('hoja', 'hoja', a=H('#1c4a1c'), b=H('#4a8a2c'), seca=H('#8a8a2c')); material('liana', 'madera', a=H('#2a3a18'), b=H('#5a6a30'))
    # La pirámide, a la derecha, con la escalinata de frente.
    for i in range(3): bloque(9.6 - i * 1.5, 5.6 - i * 1.5, 1.32, 'sillar', 11.4, -14.4, i * 1.3, arriba=.93, bisel=.05)
    for i in range(14): bloque(2.5, .3, .28, 'piedra', 11.4, -11.45 - i * .27, i * .27, bisel=.02)
    for k in (-1.5, 1.5): bloque(.5, 4.2, .5, 'labrada', 11.4 + k, -11.6, 0, bisel=.04); bulto('cabeza', .42, 'labrada', 11.4 + k, -11., .34, .8, .22, 1.6)  # las alfardas y sus cabezas de serpiente
    # El templo de la izquierda: lo que queda del muro, con su puerta.
    paredon(-15.6, -12.8, 0, [3.4, 3.8, 3.1], 'sillar', 1.3, 1.1); paredon(-10.2, -12.8, 0, [3.8, 2.6, 1.5, .8], 'sillar', 1.3, 1.1); bloque(1.5, 1.1, .5, 'labrada', -11.6, -12.8, 2.5, bisel=.04)
    for x, z, g, h in [(-6.4, -9., .3, 1.6), (7., -9.1, -.3, 1.4), (-2., -12.6, .1, 1.9), (3.6, -12.9, -.1, 1.5)]: estela(x, z, g, 'labrada', .5, h, .3)
    brasero(-3.4, -9.4); brasero(4.3, -9.4)
    for x, z, r in [(-8.6, -10.6, .45), (-13.4, -9.8, .55), (6.2, -13.8, .5), (0.6, -14.6, .6), (15.6, -10.2, .5), (-18.5, -11.5, .6), (19., -11.8, .55)]:  # los árboles grandes, que se pierden por arriba
        arbol(x, z, 4.6, r=r, niveles=1)
        for a in range(5): tubo([(0, 0, 1.1), (.9 * r * math.cos(a * 1.3) * 3, .9 * r * math.sin(a * 1.3) * 3, 0)], [r * .35, r * .2], 'corteza', x, z, 6, 'raiz')
    for x0, x1, z in [(-13.4, -8.6, -10.2), (-8.6, 0.6, -12.6), (0.6, 6.2, -14.2), (6.2, 15.6, -12.)]:  # lianas
        tubo([(x0 + (x1 - x0) * t, z, 3.8 - 2.2 * math.sin(math.pi * t) + az(-.05, .05)) for t in (i / 10 for i in range(11))], [.035] * 11, 'liana', 0, 0, 5, 'liana')
    for x, z, h, c in [(-5., -11.6, 2.6, .1), (8.2, -10.4, 2.3, -.1), (-16.5, -10.6, 2.7, .06)]: palmera(x, z, h, c)
    matas(46, (.6, 1.25), ancho=.3); matas(20, (.9, 1.5), ancho=.36, z=(-14.5, -11)); rocas(18, r=(.15, .5))
    for x, z, rx, rz, h in [(-12, -11.6, 5., 1.2, .35), (11.4, -10.6, 4.8, .9, .15), (0, -13.6, 5., 1.5, .45), (-7, -9.6, 2., 1., .2), (7.4, -9.6, 1.8, 1., .2)]: monticulo(x, z, rx, rz, h)
    lomas(alto=(.5, 1.))
    return dict(poso=(MUSGO, .3, .55, .9), orilla=H('#5a6444'), ruedo=lambda s: losas(s, H('#55564a'), H('#8a8872'), H('#3f4236'), junta=H('#141810'), pintura=(H('#7a2a1c'), H('#2a5a52')), cubre=(.57, .7)))

def jardin():
    """Un jardín japonés: el torii, faroles de piedra, cerezos en flor, bambú y una valla."""
    PETALO = H('#e8b4c4')
    material('piedra', 'piedra', a=H('#5e5e58'), b=H('#9c9a90'), sucio=H('#2a2a26'), borde=H('#b8b6aa'), verdin=(H('#56683a'), .55, .75))
    material('tierra', 'tierra', a=H('#3e5a2a'), b=H('#6a8a3c'), c=H('#24361a'), grano=16., hueco=.5, bulto=.02); material('flor', 'tierra', a=H('#e39ab4'), b=H('#fbe0e8'), c=H('#b05a7c'), grano=13., hueco=.55, bulto=.05, rug=.8)
    material('laca', 'madera', a=H('#3a2a22'), b=H('#6a4a3a'), pintura=(H('#b3261a'), .22, .4), rug=.6); material('negra', 'madera', a=H('#161412'), b=H('#33302c'))
    material('corteza', 'madera', a=H('#241c1a'), b=H('#5a4a44'), bandas=True, esc=11., dist=5., eje='Z', bulto=.03); material('bambu', 'madera', a=H('#5a7030'), b=H('#a8b05c'), bandas=True, esc=5.5, dist=.2, eje='Z'); material('cana', 'madera', a=H('#8a7a48'), b=H('#c9b878'), bandas=True, esc=6., dist=.2, eje='Z')
    # El torii.
    for k in (-2.05, 2.05): torno([(.34, 0), (.34, .5)], 'negra', .4 + k, -12.6, 0, 14, 'basa'); torno([(.25, .5), (.21, 3.25)], 'laca', .4 + k, -12.6, 0, 16, 'poste')
    bloque(5.2, .22, .3, 'laca', .4, -12.6, 2.45, bisel=.02); bloque(5.7, .36, .26, 'laca', .4, -12.6, 3.05, bisel=.02); bloque(6.3, .5, .22, 'negra', .4, -12.6, 3.31, bisel=.03); bloque(.3, .26, .34, 'laca', .4, -12.6, 2.73, bisel=.02)
    def farol(x, z, t=1.):
        for perfil, lados, y in (([(.34, 0), (.34, .1), (.16, .18), (.13, .95), (.3, 1.05), (.3, 1.12)], 14, 0), ([(.5, 0), (.46, .06), (.14, .26), (.05, .3), (.09, .4), (.02, .48)], 6, 1.46)): torno([(r * t, h * t) for r, h in perfil], 'piedra', x, z, y * t, lados, 'farol', .5, liso=lados > 6)
        bloque(.4 * t, .4 * t, .34 * t, 'piedra', x, z, 1.12 * t, bisel=.03); bloque(.2 * t, .42 * t, .2 * t, 'brasa', x, z, 1.19 * t, bisel=.01)
    for x, z, t in [(-3.3, -9.4, 1.), (4.2, -9.4, 1.), (-2.6, -13.2, .85), (3.4, -13.2, .85), (-9.8, -9.2, 1.1), (10.6, -9.3, 1.1)]: farol(x, z, t)
    for x, z, h in [(-7.4, -10.6, 1.5), (-12.8, -11.4, 1.7), (7.9, -10.8, 1.5), (13.4, -11.2, 1.8), (-17.5, -10.4, 1.6), (18., -10.6, 1.6), (-4.6, -14.4, 1.7), (5.4, -14.6, 1.8)]: arbol(x, z, h, r=.17, copa='flor', t_copa=.95)
    # El bambú del fondo y la valla de cañas a los lados.
    for i in range(44):
        x = az(-1, 1) * 21; x += 2.6 * (1 if x > 0 else -1); h = az(3.4, 4.2); tubo([(0, 0, 0), (az(-.1, .1), 0, h * .5), (az(-.3, .3), 0, h)], [.055, .05, .04], 'bambu', x, az(-14.8, -13.4), 6, 'cana')
    for x0, x1 in ((-15.5, -8.2), (8.6, 16.)):
        for i in range(int((x1 - x0) / .21)): palo('cana', x0 + i * .21, -12.3, az(1.2, 1.32), .04)
        for h in (.35, 1.05): tubo([(x0, 0, h), (x1, 0, h)], [.03, .03], 'cana', 0, -12.24)
    for x, z, r in [(-10.6, -10.4, .7), (-9.5, -10.1, .4), (9.8, -10.2, .65), (11., -10.6, .45), (-5.2, -12., .5), (6.2, -11.8, .55), (-14.6, -9.4, .6), (15., -9.6, .55)]: bulto('roca', r, 'piedra', x, z, r * .2, .7, .3, 1.5)
    matas(30, (.25, .5), ancho=.12); rocas(10, r=(.1, .25))
    for x, z, rx, rz, h in [(-10.4, -10.4, 3.6, 1.5, .3), (10.2, -10.4, 3.6, 1.5, .3), (0.4, -13.6, 5., 1.4, .3), (-5, -12.3, 2., 1., .2), (6, -12., 2., 1., .2)]: monticulo(x, z, rx, rz, h)
    lomas()
    return dict(poso=(PETALO, .56, .68, .5), orilla=H('#a8a294'), ruedo=lambda s: losas(s, H('#6a6860'), H('#a29e92'), H('#55534c'), junta=H('#22221e'), cubre=(.64, .76), relleno=H('#56683a')))

def frente():
    """El frente del Oeste: ruinas de ladrillo, alambradas, parapetos de sacos, árboles quemados y un cañón."""
    BARRO = H('#4a3e30')
    material('piedra', 'piedra', a=H('#3e3832'), b=H('#77706a'), sucio=H('#161412'), borde=H('#8c8680'))
    material('ladrillo', 'piedra', a=H('#5a2c20'), b=H('#96503a'), veta=H('#3a2a26'), sillar=(.26, .085), llaga=C(.6, .6, .6), sucio=H('#14100e'), borde=H('#a8705a'), rug=(.85, .97))
    material('tierra', 'tierra', a=H('#3a3026'), b=H('#665846'), c=H('#1e1a16'), grano=6., hueco=.6, bulto=.03, rug=.8); material('saco', 'tela', a=H('#6e6248'), b=H('#a29472'))
    material('corteza', 'madera', a=H('#0e0c0b'), b=H('#33302c'), bandas=True, esc=12., dist=6., eje='X', bulto=.03); material('madera', 'madera', a=H('#33291f'), b=H('#6e5c48'))
    material('acero', 'metal', a=H('#2e3626'), b=H('#4f5a3c'), patina=H('#6a3a1e'), canto=H('#8d8a80'), rug=(.5, .75))
    paredon(-15.4, -12.9, .05, [3.5, 3.8, 2.9, 3.6, 1.6, 2.4, 1.], 'ladrillo'); paredon(-15.4, -12.7, 1.55, [3.2, 2.1, 1.2], 'ladrillo')
    paredon(8.8, -13.2, -.04, [.9, 2.2, 3.7, 3.4, 2.6, 3.8, 3.1], 'ladrillo'); paredon(15., -13.4, -1.5, [2.8, 1.7, .9], 'ladrillo'); paredon(-2.4, -14., 0, [.7, 1.3, .9, .5], 'ladrillo')
    for i in range(16): bloque(az(.3, .7), az(.25, .4), az(.15, .3), 'ladrillo', az(-1, 1) * 3.5 + (-12 if i % 2 else 12), az(-12.4, -11.2), -.04, az(0, 3), roto=.3)  # cascotes
    for x, z, h in [(-7.4, -10.4, 3.2), (-11.6, -10.2, 2.4), (6.6, -11.4, 3.6), (12.4, -10.6, 2.8), (-17.5, -10.6, 3.4), (17.8, -10.2, 3.), (1.4, -14.6, 3.6)]: arbol(x, z, h, r=.2, niveles=1)  # árboles quemados
    def alambrada(x0, x1, z):
        n = int(abs(x1 - x0) / 1.5); cab = []
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; d = az(-.12, .12); palo('madera', x, z + az(-.2, .2), 1.15, .045, 0, (d, az(-.1, .1))); cab.append(x + d * .8)
        for h in (.35, .65, .95):
            pts = [(x + (b - x) * t, z + az(-.07, .07), h + az(-.06, .06) - .1 * math.sin(math.pi * t) * (t > 0)) for x, b in zip(cab, cab[1:]) for t in (0, .33, .66)] + [(cab[-1], z, h)]
            tubo(pts, [.012] * len(pts), 'hierro', 0, 0, 4, 'alambre')
    alambrada(-15.5, -6.2, -9.1); alambrada(6.6, 16., -9.2); alambrada(-4., 4.6, -13.3)
    # Parapetos de sacos terreros.
    for x0, z0, n, filas in [(-6., -10., 6, 3), (2.4, -11.9, 5, 2), (9.4, -11.2, 5, 3)]:
        for f in range(filas):
            for i in range(n - f): bulto('saco', .3, 'saco', x0 + (i + f * .5) * .62, z0 + az(-.04, .04), .13 + f * .23, .42, .1, 1., 2, 1.15, az(-.1, .1))
    # El cañón de campaña.
    for k in (-.7, .7): rueda(4.9 + .3 * k, -10. - k, .6, -.3, 'acero')
    tubo([(-.5, .15, .78), (1.5, -.45, 1.12)], [.13, .09], 'acero', 4.9, -10., 12, 'tubo'); bloque(.1, 1.3, .8, 'acero', 5.2, -10.1, .55, -.3, bisel=.02); tubo([(-.3, .1, .6), (-2., .6, .05)], [.07, .06], 'acero', 4.9, -10.)
    for x, z, t, g in [(3.2, -9.4, .5, .4), (3.5, -9.9, .42, 1.1), (-9., -9.5, .55, .2)]: bloque(t * 1.5, t, t * .7, 'madera', x, z, 0, g, bisel=.02)  # cajas de munición
    for x, z, r in [(-3.2, -11.6, 1.3), (7.6, -13.6, 1.5), (-10.4, -11., 1.1), (13.6, -9.4, 1.)]: torno([(r * 1.25, -.03), (r, .2), (r * .82, .12), (r * .5, -.1)], 'tierra', x, z, 0, 16, 'crater')
    for x, z in [(13.2, -11.6), (-5., -12.6)]:  # vigas que aún arden
        for i in range(3): tubo([(-.6, az(-.3, .3), .05), (.6, az(-.3, .3), az(.1, .4))], [.07, .06], 'corteza', x, z)
        bulto('brasas', .2, 'brasa', x, z, .08, .4, .3, 3.); fuegos.append((x, z, .35))
    tubo([(0, 0, 0), (.5, 0, 3.6)], [.11, .09], 'madera', -13.2, -9.9); tubo([(-.5, 0, 2.85), (.6, 0, 3.05)], [.045, .045], 'madera', -12.8, -9.9)  # un poste de telégrafo, vencido
    rocas(20, r=(.1, .3))
    for x, z, rx, rz, h in [(-12, -11.8, 5., 1.1, .35), (12, -12., 5., 1.1, .35), (0, -13.8, 5., 1.4, .5), (-6, -10.3, 2.6, .8, .15), (10, -11.5, 2.4, .8, .15)]: monticulo(x, z, rx, rz, h)
    lomas(alto=(.5, 1.1))
    return dict(poso=(BARRO, .5, .68, .9), orilla=H('#4d4336'), ruedo=lambda s: claro(s, H('#33291f'), H('#665644'), H('#77706a'), charco=(H('#1e1a16'), .5, .6, .7)))

CONF = dict(desierto=desierto, templo=templo, estepa=estepa, nieve=nieve, castillo=castillo, selva=selva, jardin=jardin, frente=frente)[CAMPO]()
def estrado(nombre, s): return CONF['ruedo'](s)

# ---- Acabados ----
def desplegar(o):
    d = o.data; d.uv_layers.new(name='UVMap'); activar(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
activar(*piezas); bpy.ops.object.join(); atrezo = bpy.context.object; atrezo.name = 'Atrezo'
# Lo que queda bajo tierra no se ve ni debe gastar textura.
bm = bmesh.new(); bm.from_mesh(atrezo.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < -.015 for v in f.verts)], context='FACES'); bm.to_mesh(atrezo.data); bm.free()
desplegar(atrezo); print('triangulos', sum(len(p.vertices) - 2 for p in atrezo.data.polygons))

# Suelo que recoge las sombras del atrezo, y el estrado.
def plano(nombre, x0, x1, z0, z1, m, y=0.):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((x0, -z0, y), (x1, -z0, y), (x1, -z1, y), (x0, -z1, y))])
    o = pieza(nombre, bm, m, lista=[]); uv = o.data.uv_layers.new(name='UVMap')
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()  # un plano suelto no tiene «fuera»: se queda mirando arriba
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = ((c.x - x0) / (x1 - x0), (c.y + z0) / (z0 - z1))
    return o
suelo = plano('Sombra', -24, 24, -5.5, -17.5, 'suelo_sombra', .012)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=True, segments=64, radius=6.6); ruedo = pieza('Estrado', bm, 'estrado', lista=[], liso=False)
bm = bmesh.new(); bm.from_mesh(ruedo.data); capa = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for l in f.loops: l[capa].uv = (l.vert.co.x / 13.2 + .5, l.vert.co.y / 13.2 + .5)
bm.to_mesh(ruedo.data); bm.free(); ruedo.hide_render = True

BOCETO = 'BOCETO' in os.environ
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False
if not BOCETO:
    # Sombras del sol, horneadas: las del atrezo sobre sí mismo oscurecen su color, y las que caen al suelo van en un plano aparte.
    luz = bpy.data.objects.new('_sol', bpy.data.lights.new('_sol', 'SUN')); sc.collection.objects.link(luz); luz.data.energy = 3.; luz.data.angle = .05
    luz.rotation_euler = (-SOL).to_track_quat('-Z', 'Y').to_euler()
    def sombra(o, lado):
        img = bpy.data.images.new(o.name + '_sombra', lado, lado, alpha=False); img.colorspace_settings.name = 'Non-Color'
        for sl in o.material_slots:
            s = N(sl.material); ti = s.t.nodes.new('ShaderNodeTexImage'); ti.image = img; s.t.nodes.active = ti
        activar(o); sc.cycles.samples = 24; bpy.ops.object.bake(type='SHADOW'); return img
    v_atrezo = sombra(atrezo, 2048); v_suelo = sombra(suelo, 1024)
    px = np.empty(1024 * 1024 * 4, np.float32); v_suelo.pixels.foreach_get(px); px = px.reshape(1024, 1024, 4)
    if 'SOMBRAS' in os.environ: v_suelo.filepath_raw = OBRA + '/suelo_sombra.png'; v_suelo.file_format = 'PNG'; v_suelo.save(); v_atrezo.filepath_raw = OBRA + '/atrezo_sombra.png'; v_atrezo.file_format = 'PNG'; v_atrezo.save(); sys.exit()
    print('sombra del suelo: de', px[..., 0].min(), 'a', px[..., 0].max(), '· atrezo', np.asarray(v_atrezo.pixels[:4000:4]).mean())
    bpy.data.objects.remove(luz); v_atrezo.filepath_raw = OBRA + '/atrezo_sombra.png'; v_atrezo.file_format = 'PNG'; v_atrezo.save()
    CLARO = .7  # el sol del juego pega fuerte: con los colores tal cual, la piedra clara se quema
    def con_sombra(nombre, s):
        ao, c, ru, me, al, f = receta(nombre, s); v = s.n('TexImage', 0, image=v_atrezo, interpolation='Linear')
        return ao, s.n('VectorMath', 0, operation='SCALE', i_0=c, i_Scale=s.rampa(v, 0., 1., .3, CLARO)), ru, me, al, f
    hornear(atrezo, 'atrezo', 4096, con_sombra, (2048, 1024))
    ruedo.hide_render = False; hornear(ruedo, 'estrado', 2048, lambda n, s: (lambda ao, c, *r: (ao, s.n('VectorMath', 0, operation='SCALE', i_0=c, i_Scale=CLARO), *r))(*estrado(n, s)), (2048, 1024))
    # La orilla del ruedo se deshace sobre el suelo del juego: se vuelve transparente, a mordiscos, hacia el borde.
    from PIL import Image, ImageFilter
    col = Image.open(OBRA + '/estrado_color.png').convert('RGB'); n = col.width; yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot(xx - n / 2, yy - n / 2) / n * 13.2
    mella = np.asarray(Image.fromarray(np.random.default_rng(4).integers(0, 255, (28, 28), np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    col.putalpha(Image.fromarray((np.clip((6.35 - r - mella * 1.2) / .6, 0, 1) * 255).astype(np.uint8))); col.save(OBRA + '/estrado_color.png')
    t = ruedo.data.materials[0].node_tree; ti = next(n for n in t.nodes if n.type == 'TEX_IMAGE' and n.image.name.startswith('estrado_color')); ti.image = bpy.data.images.load(OBRA + '/estrado_color.png')
    t.links.new(ti.outputs['Alpha'], t.nodes['Principled BSDF'].inputs['Alpha'])
    # El plano de sombras sale negro, con la sombra en la transparencia, suavizada.
    Image.fromarray(((1 - np.clip(px[::-1, :, 0], 0, 1)) * 150).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(3)).save(OBRA + '/sombra_a.png')
    a = np.asarray(Image.open(OBRA + '/sombra_a.png'), np.float32)[::-1] / 255; rgba = np.zeros((1024, 1024, 4), np.float32); rgba[..., 3] = a
    img = bpy.data.images.new('sombra', 1024, 1024, alpha=True); img.pixels.foreach_set(rgba.ravel()); img.filepath_raw = OBRA + '/sombra.png'; img.file_format = 'PNG'; img.save()
    m = bpy.data.materials.new('sombra'); s = N(m); pr = s.t.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = C(0, 0, 0); pr.inputs['Roughness'].default_value = 1.
    s.t.links.new(s.n('TexImage', 1, image=img), pr.inputs['Alpha']); suelo.data.materials.clear(); suelo.data.materials.append(m)
atrezo.data.materials[0].use_backface_culling = False  # las hojas de palmera se ven por las dos caras
for i, (x, z, y) in enumerate(fuegos):
    e = bpy.data.objects.new(f'fuego{i}', None); e.location = (x, -z, y); sc.collection.objects.link(e)
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/campo.blend')
if '--ver' in sys.argv:
    import ver
    ver.render(OBRA + '/v1.png', (0, -12.9, 5.45), (0, 0, .75), 1280, 720, 37.8, 16)  # la cámara del juego
    for o in [o for o in bpy.data.objects if o.name.startswith('_v')]: bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=OBRA + '/crudo.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_animations=False, export_vertex_color='NONE')
