# Modela el decorado de un campo de batalla, lo hornea y lo exporta. De momento solo el desierto.
# Las medidas van en las del juego: x a lo ancho, z hacia el fondo (negativo, lejos de la cámara) y la altura. Lo que pasa de 3,7 m no se ve nunca.
import os, sys
os.environ.setdefault('PERSONAJE', 'campo-desierto')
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
def torno(perfil, m, x, z, y=0., lados=28, nombre='torno'):
    """Gira un perfil de (radio, altura) alrededor del eje vertical."""
    bm = bmesh.new(); aros = []
    for r, h in perfil: aros.append([bm.verts.new((r * math.cos(a), r * math.sin(a), h)) for a in (2 * math.pi * i / lados for i in range(lados))])
    for a, b in zip(aros, aros[1:]):
        for i in range(lados): bm.faces.new((a[i], a[(i + 1) % lados], b[(i + 1) % lados], b[i]))
    for aro in (aros[0][::-1], aros[-1]): bm.faces.new(aro)
    return pieza(nombre, bm, m, x, z, y)
def bulto(nombre, r, m, x, z, y=0., chato=1., grano=.35, tam=1.2, finura=3):
    """Bola deformada con ruido: rocas, cascotes y vasijas rotas."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=finura, radius=1.); sem = V((x * 3.1, z * 1.7, r))
    for v in bm.verts:
        d = noise.fractal(v.co * tam + sem, 1., 2., 3); v.co *= r * (1 + grano * d); v.co.z *= chato
    return pieza(nombre, bm, m, x, z, y)
def duna(x, z, rx, rz, alto, giro=0.):
    """Montón de arena que se funde con el suelo por los bordes."""
    bm = bmesh.new(); n = 18; g = [[None] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1; k = max(0, 1 - u * u - v * v)
            h = alto * k ** 1.6 * (1 + .5 * noise.noise(V((u * 1.5 + x, v * 1.5 + z, 0)))) + .012 * noise.noise(V((u * 9, v * 9, x)))
            g[i][j] = bm.verts.new((u * rx, v * rz, h - .02))
    for i in range(n):
        for j in range(n): bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    return pieza('duna', bm, 'arena', x, z, 0, giro)

def pilono(x, z, ancho=5.2, fondo=2.5):
    """Torre de la puerta de un templo: muro en talud con su bocel en las esquinas y dos nichos para los mástiles."""
    bloque(ancho, fondo, TECHO, 'pintada', x, z, arriba=.86, bisel=.05)
    bloque(ancho + .5, fondo + .5, .45, 'caliza', x, z, bisel=.06)
    for sx in (-1, 1):
        for sz in (-1, 1): torno([(.09, 0), (.09, TECHO)], 'caliza', x + sx * (ancho / 2 - .16), z + sz * (fondo / 2 - .14), .45, 10)
        # El mástil de cedro en su nicho, con abrazaderas de bronce.
        px = x + sx * ancho * .22; pz = z + fondo / 2 - .03
        bloque(.5, .3, TECHO, 'sombra', px, pz, bisel=.02)
        torno([(.11, 0), (.1, TECHO)], 'cedro', px, pz + .16, .45, 12)
        for h in (.9, 2.3): torno([(.125, 0), (.125, .1)], 'bronce', px, pz + .16, h, 12)
def obelisco(x, z):
    bloque(1.25, 1.25, .28, 'caliza', x, z, bisel=.04); bloque(.95, .95, .3, 'granito', x, z, .28, bisel=.04)
    bloque(.62, .62, TECHO, 'granito', x, z, .58, arriba=.72, bisel=.02)
def columna(x, z, alto=3.05, rota=False):
    """Columna papiriforme: fuste abombado, ataduras y capitel abierto."""
    p = [(.6, 0), (.6, .1), (.52, .17), (.4, .2), (.46, .5), (.47, .9)]
    p += [(.3 + .1 * az(.2, 1), alto * .45 + .08 * i) for i in range(3)] if rota else [(.42, alto * .7), (.38, alto - .75), (.4, alto - .73), (.4, alto - .55), (.36, alto - .53), (.4, alto - .3), (.62, alto - .04), (.6, alto)]
    torno(p, 'pintada', x, z, 0, 32, 'columna')
    if not rota: bloque(.9, .9, .22, 'caliza', x, z, alto, bisel=.03)
def muro(x, z, giro, hiladas):
    """Muro en ruinas, sillar a sillar: `hiladas` dice cuántos quedan en cada fila."""
    c, s = math.cos(giro), math.sin(giro)
    for f, n in enumerate(hiladas):
        for i in range(n):
            largo = az(.8, 1.05); d = (i + (f % 2) * .5) * .98 - len(hiladas) * .2
            bloque(largo, .62, .46, 'caliza', x + c * d, z - s * d, f * .47, giro + az(-.04, .04), bisel=.04, roto=az(.05, .25))
def palmera(x, z, alto, cae):
    """Datilera: tronco curvo de escamas y un penacho de hojas de foliolos."""
    bm = bmesh.new(); L, n = 10, 22; aros = []
    for i in range(n + 1):
        t = i / n; r = (.19 - .05 * t) * (1 + .09 * (i % 2)) + (.12 * (1 - t) ** 6); c = V((cae * t * t * alto, 0, t * alto))
        aros.append([bm.verts.new(c + V((r * math.cos(a), r * math.sin(a), 0))) for a in (2 * math.pi * k / L for k in range(L))])
    for a, b in zip(aros, aros[1:]):
        for k in range(L): bm.faces.new((a[k], a[(k + 1) % L], b[(k + 1) % L], b[k]))
    giro = az(0, 6); pieza('tronco', bm, 'tronco', x, z, 0, giro)
    copa = Matrix.Translation((x, -z, 0)) @ Matrix.Rotation(giro, 4, 'Z') @ Matrix.Translation((cae * alto, 0, alto - .05))
    bm = bmesh.new()
    for h in range(13):
        rumbo = Matrix.Rotation(h * 2.4 + az(-.2, .2), 3, 'Z'); sube = az(.2, 1.1) if h < 9 else az(-.5, .1); largo = az(1.5, 2.1); ant = None
        for i in range(15):
            t = i / 14; ang = sube - 1.9 * t * t  # la hoja sale hacia arriba y se vence
            if i: pos = pos + rumbo @ V((math.cos(ang), 0, math.sin(ang))) * largo / 14
            else: pos = V((0, 0, 0))
            lado = rumbo @ V((0, 1, 0)); w = .36 * math.sin(math.pi * min(1, t * 1.15 + .08)) ** .7 + .02
            abajo = rumbo @ V((math.cos(ang - 1.5), 0, math.sin(ang - 1.5))) * w * .45
            fila = [bm.verts.new(pos + lado * w + abajo), bm.verts.new(pos), bm.verts.new(pos - lado * w + abajo)]
            if ant: bm.faces.new((ant[0], ant[1], fila[1], fila[0])); bm.faces.new((ant[1], ant[2], fila[2], fila[1]))
            ant = fila
    o = pieza('hojas', bm, 'hoja', liso=True); o.matrix_world = copa
    bulto('datiles', .2, 'tronco', x + cae * alto * math.cos(giro), z - cae * alto * math.sin(giro), alto - .2, .8, .2)
def vasija(x, z, t=1.):
    torno([(r * t, h * t) for r, h in [(.1, 0), (.2, .05), (.3, .25), (.31, .42), (.24, .62), (.13, .74), (.12, .82), (.17, .88), (.15, .9)]], 'barro', x, z, 0, 20, 'vasija')
fuegos = []
def brasero(x, z):
    bloque(.5, .5, .62, 'caliza', x, z, arriba=.78, bisel=.03)
    torno([(.12, 0), (.16, .04), (.4, .2), (.43, .26), (.39, .26), (.3, .2)], 'bronce', x, z, .62, 20, 'cuenco')
    bulto('brasas', .27, 'brasa', x, z, .84, .35, .3, 3.)
    fuegos.append((x, z, 1.05))

# ---- El desierto: la puerta de un templo medio enterrado en la arena ----
pilono(-10.6, -13.4); pilono(11.2, -13.4)
obelisco(-5.4, -11.4); obelisco(6.4, -11.4)
columna(-11.9, -10.3); columna(-9.7, -10., rota=True); columna(10.6, -10.); columna(12.9, -10.2)
bloque(3.6, .95, .5, 'pintada', 11.75, -10.1, 3.27, bisel=.04)  # el arquitrabe que aún aguanta
muro(-7.4, -11.6, .22, [5, 4, 2, 1]); muro(8.2, -12.4, -.12, [4, 3, 3, 1]); muro(.9, -13.4, .05, [3, 1])
for x, z, giro in [(-8.6, -9.4, .7), (-6.2, -10.4, 2.1), (9.1, -11., .3), (2.6, -12.6, 1.2), (-1.2, -13, 2.6)]:  # sillares caídos
    bloque(az(.7, 1), .6, .46, 'caliza', x, z, -.08, giro, bisel=.04, roto=.3)
for x, z, alto, cae in [(-7.9, -9.2, 2.4, .1), (-9., -11.2, 3., -.09), (8.3, -9.4, 2.6, -.1), (9.8, -11.8, 2.9, .08), (-14.6, -11., 2.6, .07), (15.4, -10.6, 2.7, -.06), (-18.5, -12.4, 2.8, .05), (19.2, -12.2, 2.6, -.05), (3.9, -14.2, 2.8, .05)]: palmera(x, z, alto, cae)
for x, z, t in [(-3.5, -12.3, 1.), (-2.8, -12.7, .8), (-3.1, -11.9, .6), (6.9, -9.9, 1.), (7.5, -10.2, .75), (-5.9, -9.2, .9)]: vasija(x, z, t)
bulto('vasija', .3, 'barro', 6.4, -9.5, .12, .5, .1)  # una, volcada
brasero(-3.2, -9.3); brasero(4.1, -9.3)
# Estelas de cabeza redonda.
for x, z, giro in [(-6.9, -8.6, .25), (9.6, -8.7, -.3)]:
    bm = bmesh.new(); n = 12
    perfil = [(-.42, 0), (.42, 0)] + [(.42 * math.cos(a), 1.15 + .42 * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))]
    cara = bm.faces.new([bm.verts.new((px, 0, pz)) for px, pz in perfil]); bmesh.ops.extrude_face_region(bm, geom=[cara])
    for v in bm.verts[len(perfil):]: v.co.y = .22
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.02, segments=2, affect='EDGES')
    pieza('estela', bm, 'granito', x, z, 0, giro, liso=False); bloque(1.1, .5, .16, 'caliza', x, z - .1, 0, giro, bisel=.03)
for i in range(26): bulto('roca', az(.12, .42), 'caliza', az(-14, 14), az(-14, -8.2), 0, az(.45, .75), .4, finura=2)
# La arena lo va tapando todo: contra los muros y a lo largo del fondo.
for x, z, rx, rz, h in [(-10.6, -11.8, 4.2, 1.9, .55), (11.2, -11.8, 4.4, 1.8, .5), (-7.4, -10.9, 2.8, 1.2, .3), (8.2, -11.7, 2.6, 1.3, .32), (-5.4, -11, 1.5, 1.1, .2), (6.4, -11, 1.5, 1.1, .2),
                       (-11, -9.5, 2.6, 1.2, .25), (11.8, -9.4, 2.8, 1.2, .25), (0.6, -13.2, 3.2, 1.4, .35)]: duna(x, z, rx, rz, h, az(-.3, .3))
for i in range(12): duna(-22 + i * 4 + az(-1, 1), az(-15.2, -14.2), az(3, 4.6), az(1.4, 2.2), az(.3, .8), az(-.2, .2))

# ---- Acabados ----
def glifos(s, x, z, col=6.5, fila=9.):
    """Relieve hundido en registros: casillas de tamaño desigual con una figura distinta en cada una."""
    c = s.n('CombineXYZ', 0, i_0=s.op('MULTIPLY', x, col), i_1=s.op('MULTIPLY', z, fila))
    v = s.t.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; v.distance = 'CHEBYCHEV'; s.t.links.new(c, v.inputs['Vector']); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .55
    fig = s.n('TexNoise', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=c, i_1=v.outputs[1]), i_Scale=4.5, i_Detail=1.)
    return s.op('MULTIPLY', s.rampa(v.outputs[0], .36, .30), s.rampa(fig, .47, .53))
def receta(nombre, s):
    nombre = nombre.split('.')[0]  # hornear() copia los materiales compartidos y les cambia el nombre
    ao = s.ao(.6); hueco = s.rampa(ao, .45, .9, 1, 0); canto = s.rampa(s.ao(.025, True), .6, .92, 1, 0)
    man = s.ruido(1.6, 8, .6); fino = s.ruido(38, 6, .65); gr = s.ruido(.5, 4); poro = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=55.)
    x, y, z = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(3)]; cara = s.op('ADD', x, y)
    nz = s.n('SeparateXYZ', 2, i_0=s.n('NewGeometry', 1))
    ARENA = C(.56, .40, .215)
    # La arena se posa en lo que mira hacia arriba y se amontona al pie.
    posada = s.op('MAXIMUM', s.op('MULTIPLY', s.rampa(nz, .55, .95), s.rampa(man, .35, .6)), s.rampa(s.op('ADD', z, s.op('MULTIPLY', man, .5)), .55, .18))
    if nombre == 'arena':
        onda = s.n('TexWave', 0, i_Vector=s.n('Mapping', 0, i_Vector=s.obj, i_Rotation=(0, 0, .5)), i_Scale=5., i_Distortion=3.5, i_Detail=2.)
        c = s.mez(s.rampa(man, .3, .7), C(.50, .345, .18), C(.62, .46, .26)); c = s.mez(s.op('MULTIPLY', s.rampa(onda, .3, .7), .25), c, C(.40, .27, .14))
        return ao, c, .93, 0., s.op('ADD', onda, s.op('MULTIPLY', fino, .5)), .012
    if nombre in ('caliza', 'pintada', 'sombra', 'granito'):
        gra = nombre == 'granito'
        c = s.mez(s.rampa(man, .3, .72), *((C(.33, .16, .12), C(.50, .27, .21)) if gra else (C(.40, .28, .16), C(.66, .51, .33))))
        c = s.mez(s.op('MULTIPLY', s.rampa(gr, .4, .7), .4), c, C(.30, .16, .13) if gra else C(.52, .33, .19))  # vetas más rojizas
        al = s.op('ADD', s.op('MULTIPLY', fino, .5), s.op('MULTIPLY', poro, -.35))
        if gra:
            mota = s.n('TexVoronoi', 0, i_Vector=s.obj, i_Scale=140.); c = s.mez(s.rampa(mota, .25, .12), c, C(.10, .08, .08)); c = s.mez(s.rampa(mota, .5, .7, 0, .4), c, C(.72, .60, .55))
            g = s.op('MULTIPLY', glifos(s, cara, z, 9., 5.5), s.rampa(z, .95, 1.05)); c = s.mez(s.op('MULTIPLY', g, .55), c, C(.16, .08, .07)); al = s.op('ADD', al, s.op('MULTIPLY', g, -2.2))
        else:
            # Hiladas de sillares: llagas hundidas y cada piedra de un tono.
            lad = s.t.nodes.new('ShaderNodeTexBrick'); s.t.links.new(s.n('CombineXYZ', 0, i_0=cara, i_1=z), lad.inputs['Vector'])
            for k, v in dict(Scale=1., Mortar_Size=.012, Brick_Width=1.15, Row_Height=.47, Mortar_Smooth=.25).items(): lad.inputs[k.replace('_', ' ')].default_value = v
            lad.inputs['Color1'].default_value = C(.82, .82, .82); lad.inputs['Color2'].default_value = C(1.12, 1.12, 1.12); lad.inputs['Mortar'].default_value = C(.45, .45, .45)
            llaga = lad.outputs[1] if nombre == 'pintada' else 0.
            if nombre == 'pintada': c = s.n('VectorMath', 0, operation='MULTIPLY', i_0=c, i_1=lad.outputs[0]); al = s.op('ADD', al, s.op('MULTIPLY', llaga, -2.5))
        if nombre == 'pintada':
            # Registros de relieve entre cenefas, con la pintura que queda: azul egipcio, almagre y ocre.
            reg = s.op('FRACT', s.op('MULTIPLY', z, 1 / 1.1)); cenefa = s.op('LESS_THAN', reg, .14); g = s.op('MULTIPLY', glifos(s, cara, z), s.op('GREATER_THAN', reg, .2))
            queda = s.rampa(s.ruido(2.6, 6, .7), .42, .62); raya = s.op('FRACT', s.op('MULTIPLY', cara, 2.4))
            tinte = s.mez(s.op('GREATER_THAN', raya, .66), s.mez(s.op('GREATER_THAN', raya, .33), C(.05, .22, .30), C(.42, .10, .05)), C(.62, .40, .10))
            c = s.mez(s.op('MULTIPLY', s.op('MULTIPLY', cenefa, queda), .8), c, tinte)
            c = s.mez(s.op('MULTIPLY', g, .6), c, s.mez(queda, C(.24, .15, .09), C(.07, .20, .26))); al = s.op('ADD', al, s.op('MULTIPLY', g, -2.))
        if nombre == 'sombra': c = s.n('VectorMath', 0, operation='SCALE', i_0=c, i_Scale=.45)
        # Grietas finas, suciedad en los huecos, cantos comidos y arena posada.
        grieta = s.n('TexVoronoi', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='SCALE', i_0=s.n('TexNoise', 1, i_Vector=s.obj, i_Scale=2.), i_Scale=.5)), i_Scale=1.3, feature='DISTANCE_TO_EDGE')
        raja = s.op('MULTIPLY', s.rampa(grieta, .022, .006), s.rampa(man, .45, .6)); c = s.mez(raja, c, C(.10, .07, .05)); al = s.op('ADD', al, s.op('MULTIPLY', raja, -3.))
        c = s.mez(s.op('MULTIPLY', hueco, .75), c, C(.13, .085, .05)); c = s.mez(s.op('MULTIPLY', canto, .5), c, C(.78, .64, .45))
        c = s.mez(s.op('MULTIPLY', posada, .85), c, ARENA)
        return ao, c, s.op('ADD', s.rampa(fino, .3, .7, .55 if gra else .82, .7 if gra else .95), s.op('MULTIPLY', posada, .1)), 0., al, .012
    if nombre in ('tronco', 'cedro'):
        escama = s.n('TexWave', 0, i_Vector=s.obj, i_Scale=3.4 if nombre == 'tronco' else 30., i_Distortion=1.5, bands_direction='Z')
        c = s.mez(s.rampa(escama, .2, .8), C(.10, .065, .04), C(.34, .24, .15)) if nombre == 'tronco' else s.mez(s.rampa(fino, .3, .7), C(.16, .07, .03), C(.30, .15, .07))
        c = s.mez(s.op('MULTIPLY', hueco, .7), c, C(.04, .028, .02)); c = s.mez(s.op('MULTIPLY', posada, .5), c, ARENA)
        return ao, c, .85, 0., s.op('ADD', escama, s.op('MULTIPLY', fino, .6)), .02
    if nombre == 'hoja':
        r = s.op('SQRT', s.op('ADD', s.op('MULTIPLY', x, x), s.op('MULTIPLY', y, y))); nervio = s.n('TexWave', 0, i_Vector=s.obj, i_Scale=16., i_Distortion=.5)
        c = s.mez(s.rampa(s.ruido(1.2, 3), .35, .65), C(.045, .11, .028), C(.13, .22, .06)); c = s.mez(s.op('MULTIPLY', s.rampa(fino, .5, .8), .6), c, C(.30, .25, .08))  # puntas secas
        c = s.mez(s.op('MULTIPLY', s.rampa(nervio, .4, .6), .35), c, C(.02, .05, .015))
        return ao, c, .55, 0., nervio, .01
    if nombre == 'barro':
        c = s.mez(s.rampa(man, .3, .7), C(.36, .13, .06), C(.56, .26, .13)); banda = s.op('MULTIPLY', s.op('GREATER_THAN', z, .46), s.op('LESS_THAN', z, .56))
        c = s.mez(s.op('MULTIPLY', banda, .8), c, C(.10, .05, .03)); c = s.mez(s.op('MULTIPLY', hueco, .6), c, C(.10, .05, .03)); c = s.mez(s.op('MULTIPLY', posada, .6), c, ARENA)
        return ao, c, s.rampa(fino, .3, .7, .6, .8), 0., fino, .004
    if nombre == 'bronce':
        c = s.mez(s.rampa(man, .35, .65), C(.20, .10, .035), C(.42, .25, .09)); c = s.mez(s.op('MULTIPLY', s.rampa(s.op('MULTIPLY', hueco, gr), .2, .5), .7), c, C(.10, .22, .17))
        c = s.mez(s.op('MULTIPLY', canto, .7), c, C(.80, .55, .25)); return ao, c, s.rampa(fino, .3, .7, .35, .6), .9, fino, .003
    return ao, s.mez(s.rampa(fino, .4, .7), C(.03, .012, .008), C(.9, .25, .04)), .9, 0., fino, .01  # brasas

def estrado(nombre, s):
    """El ruedo: un estrado de losas en coronas, con un sol tallado en el centro, grietas y arena en las juntas."""
    x, y = [s.n('SeparateXYZ', k, i_0=s.obj) for k in range(2)]; r = s.op('SQRT', s.op('ADD', s.op('MULTIPLY', x, x), s.op('MULTIPLY', y, y))); a = s.op('ADD', s.op('DIVIDE', s.op('ARCTAN2', y, x), 2 * math.pi), .5)
    man = s.ruido(1.2, 8, .62); fino = s.ruido(34, 6, .65); gr = s.ruido(.4, 4)
    junta, tono, pintada = 0., 0., 0.
    CORONAS = [(0, 1.25, 1), (1.25, 1.7, 16), (1.7, 3.1, 9), (3.1, 4.3, 14), (4.3, 4.85, 36), (4.85, 5.7, 22)]
    for i, (r0, r1, n) in enumerate(CORONAS):
        en = s.op('MULTIPLY', s.op('GREATER_THAN', r, r0), s.op('LESS_THAN', r, r1)); f = s.op('FRACT', s.op('ADD', s.op('MULTIPLY', a, float(n)), i * .37))
        borde = s.op('MULTIPLY', s.op('MINIMUM', f, s.op('SUBTRACT', 1., f)), s.op('DIVIDE', s.op('MULTIPLY', r, 2 * math.pi), float(n)))  # metros hasta la llaga de al lado
        d = s.op('MINIMUM', s.op('MINIMUM', s.op('SUBTRACT', r, r0), s.op('SUBTRACT', r1, r)), borde if n > 1 else 9.)
        junta = s.op('ADD', junta, s.op('MULTIPLY', en, s.rampa(d, .035, .008)))
        losa = s.n('TexWhiteNoise', 0, noise_dimensions='2D', i_Vector=s.n('CombineXYZ', 0, i_0=s.op('FLOOR', s.op('ADD', s.op('MULTIPLY', a, float(n)), i * .37)), i_1=float(i)))
        tono = s.op('ADD', tono, s.op('MULTIPLY', en, losa))
        if n in (16, 36): pintada = s.op('ADD', pintada, s.op('MULTIPLY', en, s.op('GREATER_THAN', s.op('FRACT', s.op('MULTIPLY', s.op('FLOOR', s.op('ADD', s.op('MULTIPLY', a, float(n)), i * .37)), .5)), .25)))
    c = s.mez(s.rampa(man, .3, .7), C(.36, .25, .145), C(.56, .43, .27)); c = s.mez(s.rampa(tono, 0., 1., 0., .45), c, C(.30, .21, .13))
    c = s.mez(s.op('MULTIPLY', pintada, s.rampa(s.ruido(3., 6, .7), .4, .6, .1, .75)), c, s.mez(s.op('GREATER_THAN', r, 3.), C(.42, .11, .055), C(.05, .21, .28)))
    # El sol del centro: disco y rayos hundidos.
    rayo = s.op('MULTIPLY', s.rampa(s.op('ABSOLUTE', s.op('SUBTRACT', s.op('FRACT', s.op('MULTIPLY', a, 16.)), .5)), .22, .16), s.op('MULTIPLY', s.op('GREATER_THAN', r, .5), s.op('LESS_THAN', r, 1.08)))
    talla = s.op('MAXIMUM', rayo, s.op('MULTIPLY', s.rampa(s.op('ABSOLUTE', s.op('SUBTRACT', r, .4)), .05, .03), 1.)); c = s.mez(s.op('MULTIPLY', talla, .5), c, C(.15, .09, .05))
    grieta = s.n('TexVoronoi', 0, i_Vector=s.n('VectorMath', 0, operation='ADD', i_0=s.obj, i_1=s.n('VectorMath', 0, operation='SCALE', i_0=s.n('TexNoise', 1, i_Vector=s.obj, i_Scale=1.5), i_Scale=.6)), i_Scale=.75, feature='DISTANCE_TO_EDGE')
    raja = s.op('MULTIPLY', s.rampa(grieta, .02, .005), s.rampa(man, .42, .58))
    arena = s.op('MAXIMUM', s.op('MULTIPLY', junta, s.rampa(man, .25, .5)), s.op('MAXIMUM', s.rampa(s.op('ADD', gr, s.op('MULTIPLY', fino, .12)), .6, .72), s.rampa(s.op('ADD', r, s.op('MULTIPLY', man, 1.6)), 5.6, 6.5)))
    c = s.mez(s.op('MAXIMUM', junta, raja), c, C(.09, .06, .04)); c = s.mez(s.op('MULTIPLY', arena, .92), c, C(.56, .40, .215))
    al = s.op('ADD', s.op('MULTIPLY', fino, .35), s.op('ADD', s.op('MULTIPLY', s.op('MAXIMUM', junta, raja), -3.), s.op('ADD', s.op('MULTIPLY', talla, -1.6), s.op('MULTIPLY', tono, .8))))
    al = s.op('MULTIPLY', al, s.op('SUBTRACT', 1., arena))
    ao = s.op('SUBTRACT', 1., s.op('MULTIPLY', s.op('MAXIMUM', junta, s.op('MAXIMUM', raja, talla)), s.op('SUBTRACT', .6, s.op('MULTIPLY', arena, .6))))
    return ao, c, s.op('ADD', s.rampa(fino, .3, .7, .62, .85), s.op('MULTIPLY', arena, .1)), 0., al, .02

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
    # El plano de sombras sale negro, con la sombra en la transparencia, suavizada.
    from PIL import Image, ImageFilter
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
