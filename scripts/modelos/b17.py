# La Fortaleza volante de Eisenhower: un B-17G en caricatura, corto y rechoncho, con morro de cristal, trece ametralladoras, cuatro motores de estrella, la gran aleta y sus estrellas.
# Lo mueve aeronave.ts. Avanza hacia -y, en metros. Eisenhower va de pie en «puesto», asomado por la escotilla de la cabina, y los disparos salen de «boca», la torreta de la barbilla.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(44)
from mathutils.bvhtree import BVHTree
from formas import *
sen, cos, pi = math.sin, math.cos, math.pi
OX = (.30, .30, .28)  # donde salta la pintura asoma el aluminio
def pintura(n, osc, cla, **k): material(n, 'cuero', osc, cla, **{**dict(rug=(.46, .68), oxido=OX), **k})
pintura('oliva_b', (.052, .055, .024), (.130, .132, .058)); pintura('gris_b', (.17, .185, .195), (.33, .35, .36)); pintura('oliva_c', (.075, .078, .036), (.175, .175, .082))
pintura('blanco_b', (.46, .45, .41), (.80, .78, .72)); pintura('azul_b', (.010, .024, .085), (.026, .060, .19)); pintura('ama_b', (.44, .24, .018), (.82, .50, .045)); pintura('rojo_b', (.20, .012, .010), (.46, .035, .026))
material('goma_b', 'cuero', (.022, .021, .020), (.062, .058, .054), rug=(.70, .88)); material('linea_b', 'cuero', (.030, .032, .016), (.070, .072, .034)); material('hierro_b', 'metal', (.050, .051, .054), (.18, .18, .19)); material('plata_b', 'metal', (.17, .17, .175), (.48, .48, .48))
material('cristal_b', 'laca', (.060, .100, .125), (.20, .30, .35), rugosidad=.10); material('hueco_b', 'cuero', (.050, .055, .040), (.110, .120, .085)); material('cuero_b', 'cuero', (.045, .018, .008), (.165, .070, .032))
AV = lambda p: {'avion': 1}
MOT = [(s * x, y, -.30 + .085 * x) for x, y in ((1.32, -1.98), (2.52, -1.62)) for s in (1, -1)]; RH = .57  # el eje de cada hélice y su radio
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, a, d in (('avion', V(), V((0, 0, .3))), ('puesto', V((0, -1.62, -.46)), V((0, 0, .3))), ('boca', V((0, -3.45, -.62)), V((0, -.3, 0))), *((f'helice{i}', V(c), V((0, -.3, 0))) for i, c in enumerate(MOT))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = a, a + d; h.parent = rig.data.edit_bones['avion'] if n != 'avion' else None
bpy.ops.object.mode_set(mode='OBJECT')
bvh = lambda o: BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
hilo = lambda P, r=.006, mat='linea_b', cierra=False: pesar(tubo('junta', P, r, mat, cierra, 5), AV)
EJ = Matrix((V((1, 0, 0)), V((0, 0, 1)), V((0, -1, 0)))).transposed().to_4x4()  # el torno avanza hacia proa
def ametralladora(p, d, L=.52, r=.026):
    p, d = V(p), V(d).normalized(); pesar(tubo('canon', [p, p + d * L * .72], r, 'hierro_b', False, 10), AV); pesar(tubo('canon', [p + d * L * .70, p + d * L], r * .62, 'hierro_b', False, 8), AV); pesar(tubo('apagallamas', [p + d * L * .97, p + d * L * 1.08], r * .85, 'hierro_b', False, 8), AV)
    for i in range(4): c = p + d * L * (.18 + .15 * i); pesar(torno('aro', [(r, -.012), (r * 1.22, -.008), (r * 1.22, .008), (r, .012)], 10, 'hierro_b', mira(c, d)), AV)

# --- fuselaje redondo: oliva por arriba, gris por la panza
FO = [(-2.98, .44, .31, -.52), (-2.55, .53, .43, -.60), (-2.0, .61, .60, -.64), (-1.2, .65, .66, -.66), (0, .64, .64, -.65), (1.0, .54, .57, -.55), (2.0, .38, .47, -.34), (3.0, .22, .37, -.10), (3.42, .17, .32, -.02)]  # y, media anchura, lomo y panza
def tr(y, k):
    i = max(0, min(len(FO) - 2, sum(y > f[0] for f in FO) - 1)); a, b, c, d = (FO[max(0, min(len(FO) - 1, j))] for j in (i - 1, i, i + 1, i + 2)); t = max(0, min(1, (y - b[0]) / (c[0] - b[0]))); return b[k] + (c[k] - b[k]) * (t * .6 + .4 * t * t * (3 - 2 * t))
def fus(u, v, m=0): y = mezcla(-2.98, 3.42, v); a = 2 * pi * u; w, t, b = tr(y, 1), tr(y, 2), tr(y, 3); return V((sen(a) * (w + m), y, (t + b) / 2 + cos(a) * ((t - b) / 2 + m)))
ESC, RE = V((0, -1.60, 0)), .37  # la escotilla
o = rejilla('fuselaje', fus, 56, 96, 'oliva_b', True); o.data.materials.append(MATS['gris_b']); FU = bvh(o)
for c in o.data.polygons: c.material_index = int(18 <= c.index // 96 < 38)
bm = bmesh.new(); bm.from_mesh(o.data)
for v in bm.verts:
    k = math.hypot(v.co.x, v.co.y - ESC.y) / RE
    if v.co.z > .2 and .86 < k < 1.14: v.co.x /= k; v.co.y = ESC.y + (v.co.y - ESC.y) / k
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (q := f.calc_center_median()).z > .2 and math.hypot(q.x, q.y - ESC.y) < RE], context='FACES'); bm.to_mesh(o.data); bm.free(); grosor(o, -.02); pesar(o, AV)
teja = lambda x, y, m=0.: (lambda k: V((x, y, (k[0].z if k[0] else .4) + m)))(FU.ray_cast(V((x, y, 3)), V((0, 0, -1)))); panza = lambda x, y, m=0.: V((x, y, FU.ray_cast(V((x, y, -3)), V((0, 0, 1)))[0].z - m))
costado = lambda s, y, z, m=0.: (lambda k: V(((k[0].x if k[0] else 0) + s * m, y, z)))(FU.ray_cast(V((s * 3, y, z)), V((-s, 0, 0))))
for y in (-2.62, -2.12, -1.02, -.45, .15, .75, 1.35, 1.95, 2.55, 3.05): hilo([fus(i / 56, (y + 2.98) / 6.40, .001) for i in range(56)], .0065, 'linea_b', True)
for u in (.14, .28, .40, .60, .72, .86): hilo([fus(u, i / 50, .001) for i in range(51)], .005)
for y in (-2.55, -1.95, -.92, .22, .85, 1.45, 2.05): [perno(fus(i / 40, (y + 2.98) / 6.40), fus(i / 40, (y + 2.98) / 6.40, 1) - fus(i / 40, (y + 2.98) / 6.40), AV, .010, 'oliva_c') for i in range(40) if i not in (0, 1, 39) or abs(y + 1.6) > .5]
aro = lambda r, m: [teja(r * sen(a), ESC.y - r * cos(a), m) for a in [2 * pi * i / 44 for i in range(44)]]
pesar(tubo('brocal', aro(RE, .014), .032, 'cuero_b', True, 10), AV); pesar(tubo('brocal_h', aro(RE + .05, .006), .016, 'hierro_b', True, 8), AV)
pesar(rejilla('pozo', lambda u, v: V((RE * .98 * sen(2 * pi * u), ESC.y - RE * .98 * cos(2 * pi * u), mezcla(-.46, teja(RE * .98 * sen(2 * pi * u), ESC.y - RE * .98 * cos(2 * pi * u)).z, v))), 32, 6, 'hueco_b', True), AV); grosor(piezas[-1], .01); pesar(torno('piso', [(0, 0), (RE, 0), (RE, -.03), (0, -.03)], 28, 'hueco_b', Matrix.Translation((0, ESC.y, -.47))), AV)

# --- morro de cristal con su armazón, y el parabrisas delante de la escotilla
def cupula(c, r, mat='cristal_b', nu=36, nv=12, v0=0):
    """Medio huevo que mira a proa. r: radios en x, y (hacia proa) y z."""
    S = lambda u, v, m=0: V(c) + V(((r[0] + m) * cos(2 * pi * u) * cos(v * pi / 2), -(r[1] + m) * sen(v * pi / 2), (r[2] + m) * sen(2 * pi * u) * cos(v * pi / 2))); pesar(rejilla('cupula', S, nu, nv, mat, True), AV); return S
MO = cupula((0, -2.97, -.105), (.425, .50, .400))
for i in range(8): hilo([MO(i / 8 + 1 / 16, j / 12 * .80, .002) for j in range(13)], .014, 'oliva_c')
for v, r in ((.0, .026), (.42, .013), (.80, .018)): hilo([MO(i / 36, v, .002) for i in range(36)], r, 'oliva_c', True)
def parab(u, v, m=0): a = mezcla(-1.25, 1.25, u); R = mezcla(.52, .40, v) + m; p = V((R * sen(a) * 1.02, ESC.y - R * cos(a) * 1.05 + .02, 0)); p.z = mezcla(teja(p.x, p.y).z - .02, teja(0, ESC.y - RE).z + .20 - .10 * (1 - cos(a)), v); return p
o = rejilla('parabrisas', parab, 24, 6, 'cristal_b'); grosor(o, .012); pesar(o, AV)
for i in range(7): hilo([parab(i / 6, j / 6, .008) for j in range(7)], .013, 'oliva_c')
for v in (0, 1): hilo([parab(i / 24, v, .006) for i in range(25)], .017, 'oliva_c')
for s in (1, -1):  # ventanas del navegante, del artillero lateral y de cola
    for y, z, a, h in ((-2.72, .02, .13, .10), (-2.34, .06, .10, .09), (.42, .16, .09, .09), (3.18, .19, .10, .06)):
        C = [(math.copysign(abs(cos(t)) ** .5, cos(t)) * a, math.copysign(abs(sen(t)) ** .5, sen(t)) * h) for t in [2 * pi * i / 24 for i in range(24)]]
        pesar(rejilla('ventana', lambda u, v: costado(s, y + C[round(u * 24) % 24][0] * v, z + C[round(u * 24) % 24][1] * v, .016), 24, 3, 'cristal_b', True), AV); hilo([costado(s, y + q, z + w, .006) for q, w in C], .013, 'oliva_c', True)
    y, z = 1.13, .12; C = [(-.26, -.16), (.26, -.16), (.26, .16), (-.26, .16)]; pesar(rejilla('ventanal', lambda u, v: costado(s, y + mezcla(-.26, .26, u), z + mezcla(-.16, .16, v), .014), 8, 6, 'hueco_b'), AV); [hilo([costado(s, y + mezcla(a[0], b[0], i / 6), z + mezcla(a[1], b[1], i / 6), .008) for i in range(7)], .016, 'oliva_c') for a, b in zip(C, C[1:] + C[:1])]
    ametralladora(costado(s, y - .02, z, -.06), (s, -.55, .06)); caja('escudo', mira(costado(s, y + .02, z, .06), V((s, -.55, .06))), (.17, .17, .022), 'oliva_c', AV, .006)
    ametralladora(costado(s, -2.80, -.10, -.05), (s * .55, -1, -.02), .46)

# --- torretas: barbilla, lomo, panza y cola, y la del operador de radio
def bola_(c, r, mat, z0=-1, z1=1): pesar(torno('bola', [(r[0] * cos(t), r[1] * sen(t)) for t in [mezcla(math.asin(z0), math.asin(z1), i / 14) for i in range(15)]], 32, mat, Matrix.Translation(c)), AV)
bola_((0, -2.70, -.60), (.25, .22), 'oliva_b'); hilo([V((.25 * sen(a), -2.70 + .25 * cos(a), -.60)) for a in [2 * pi * i / 32 for i in range(32)]], .012, 'linea_b', True)
for s in (1, -1): ametralladora((s * .10, -2.88, -.62), (0, -1, -.02), .55, .030); caja('ranura', Matrix.Translation((s * .10, -2.90, -.62)), (.085, .09, .11), 'hierro_b', AV, .012)
YT = -.72; zt = teja(0, YT).z; pesar(torno('corona', [(.33, -.08), (.345, -.02), (.345, .05), (.31, .075), (.0, .08)], 36, 'oliva_c', Matrix.Translation((0, YT, zt))), AV); CT = V((0, YT, zt + .06))
bola_(CT, (.285, .30), 'cristal_b', 0, 1)
for i in range(8): a = pi * i / 4 + pi / 8; hilo([CT + V((.288 * cos(t) * cos(a), .288 * cos(t) * sen(a), .303 * sen(t))) for t in [pi / 2 * j / 8 for j in range(9)]], .015, 'oliva_c')
hilo([CT + V((.288 * cos(.62) * cos(a), .288 * cos(.62) * sen(a), .303 * sen(.62))) for a in [2 * pi * i / 32 for i in range(32)]], .013, 'oliva_c', True); bola_(CT + V((0, 0, .02)), (.16, .295), 'oliva_c', .90, 1)
for s in (1, -1): ametralladora(CT + V((s * .125, -.18, .07)), (0, -1, .12), .58, .030)
YB = .72; zb = panza(0, YB).z; bola_((0, YB, zb - .10), (.30, .30), 'gris_b'); pesar(torno('anillo', [(.34, .10), (.36, .04), (.34, -.02), (.29, -.03)], 36, 'oliva_c', Matrix.Translation((0, YB, zb))), AV); pesar(torno('ojo_b', [(0, .015), (.10, .012), (.125, 0)], 24, 'cristal_b', mira(V((0, YB - .265, zb - .24)), V((0, -.88, -.47)))), AV)
for s in (1, -1): ametralladora((s * .19, YB - .16, zb - .16), (0, -1, -.16), .50, .028); hilo([V((s * .16, YB, zb - .10)) + V((0, .262 * cos(a), .262 * sen(a))) for a in [2 * pi * i / 28 for i in range(28)]], .010, 'linea_b', True)
S = lambda u, v: V((.20 * cos(2 * pi * u) * cos(v * pi / 2) * .85, 3.40 + .30 * sen(v * pi / 2), .15 + .19 * sen(2 * pi * u) * cos(v * pi / 2))); pesar(rejilla('cola_c', S, 24, 8, 'cristal_b', True), AV); [hilo([S(i / 6, j / 8) for j in range(9)], .012, 'oliva_c') for i in range(6)]
for s in (1, -1): ametralladora((s * .06, 3.60, .10), (0, 1, -.03), .42)
ametralladora(teja(0, .02, .0), (0, .75, .62), .42)

# --- alas: canto de ataque de goma, tela del alerón marcada y puntas redondas
L = 4.15; ALZA = lambda x: -.30 + .085 * abs(x)
def SA(x, a, m=0):
    """a: vuelta al perfil desde el canto de salida, por arriba."""
    t = abs(x) / L; q = max(0, (t - .84) / .16); corta = 1 - math.sqrt(max(0, 1 - q * q * .97)); A, B = mezcla(-1.42, -.78, t), mezcla(.62, .16, t); A, B = A + corta * (B - A) * .50, B - corta * (B - A) * .48; d = (1 + cos(a)) / 2; g = mezcla(.150, .050, t) * (1 - .6 * q)
    e = 5 * (.2969 * math.sqrt(d) - .126 * d - .3516 * d * d + .2843 * d ** 3 - .1036 * d ** 4)
    return V((x, mezcla(A, B, d), ALZA(x) + (e if sen(a) >= 0 else -e * .75) * g * 2 + (m if sen(a) >= 0 else -m)))
o = rejilla('ala', lambda u, v: SA(mezcla(-L, L, v), 2 * pi * u), 32, 120, 'oliva_b', True); o.data.materials.append(MATS['gris_b']); o.data.materials.append(MATS['goma_b']); AL = bvh(o)
for c in o.data.polygons: u, x = (c.index // 120 + .5) / 32, abs(c.center.x); c.material_index = 2 if 2.95 < x < L * .955 and .40 < u < .60 else int(u > .5)
pesar(o, AV)
cae = lambda x, y, arriba=True, m=0.: (lambda k: V((x, y, (k[0].z if k[0] else ALZA(x)) + (m if arriba else -m))))(AL.ray_cast(V((x, y, 3 if arriba else -3)), V((0, 0, -1 if arriba else 1))))
corte = lambda x, r=.0055: hilo([SA(x, 2 * pi * i / 32, .0015) for i in range(32)], r, 'linea_b', True)
for s in (1, -1):
    for x in (.80, 1.92, 3.05, 3.62): corte(s * x)
    for k in (1, -1):
        for f, x0, x1 in ((.40, .70, 3.9), (.74, .70, 3.75)): hilo([SA(s * mezcla(x0, x1, i / 30), k * math.acos(2 * f - 1), .0015) for i in range(31)], .0065)  # larguero y charnela de alerones y flaps
        for f in (.24, .56): [perno(SA(s * x, k * math.acos(2 * f - 1)), V((0, 0, k)), AV, .009, 'oliva_c' if k > 0 else 'gris_b') for x in [mezcla(.8, 3.7, i / 26) for i in range(27)]]
    luz = SA(s * L * .985, pi * .92); bola_(luz, (.045, .035), 'rojo_b' if s > 0 else 'azul_b')

# --- motores: góndola, capó con aletas, nueve cilindros, y la hélice de tres palas con la punta amarilla
for i, (x, y, z) in enumerate(MOT):
    w = (lambda n: lambda p: {n: 1})(f'helice{i}'); M = Matrix.Translation((x, y, z)) @ EJ; dentro = abs(x) < 2
    pesar(torno('capo', [(.30, -.62), (.345, -.50), (.375, -.40), (.385, -.22), (.372, -.13), (.335, -.085), (.300, -.095), (.290, -.14), (.295, -.38)], 44, 'oliva_b', M), AV); pesar(torno('fondo', [(.30, -.34), (0, -.34)], 28, 'hierro_b', M), AV)
    pesar(torno('boca_c', [(.334, -.084), (.318, -.076), (.300, -.090), (.312, -.100)], 44, 'oliva_c', M), AV)
    for j in range(14): a = 2 * pi * j / 14; pesar(rejilla('aleta', lambda u, v: M @ V((mezcla(.372, .405, v) * cos(a + (u - .5) * .40), mezcla(.372, .405, v) * sen(a + (u - .5) * .40), mezcla(-.40, -.53, v))), 4, 2, 'oliva_c'), AV); grosor(piezas[-1], .010)
    fin = (.55 if dentro else .35) - y
    def gon(u, v, m=0): a = 2 * pi * u; r = .335 * (1 - v ** 2.4) ** .62 + .004; return V((x + (r + m) * cos(a), mezcla(y + .46, y + fin, v), z - .02 + .05 * v + (r + m) * sen(a) * (1 - .15 * v)))
    o = rejilla('gondola', gon, 36, 18, 'oliva_b', True); o.data.materials.append(MATS['gris_b']); pesar(o, AV)
    for c in o.data.polygons: c.material_index = int(c.center.z < z - .10)
    hilo([gon(k / 36, .25, .001) for k in range(36)], .006, 'linea_b', True); pesar(tubo('escape', [V((x + .24, y + .42, z - .24)), V((x + .25, y + .70, z - .27)), V((x + .20, y + .95, z - .29))], .045, 'hierro_b', False, 9), AV)
    pesar(torno('carter', [(0, -.03), (.07, -.03), (.10, -.06), (.13, -.13), (.13, -.30)], 24, 'gris_b', M), AV)
    for j in range(9): a = 2 * pi * (j + .5) / 9; d = EJ.to_3x3() @ V((cos(a), sen(a), 0)); pesar(torno('cilindro', [(.045, 0), *[(.054 if k % 2 else .042, .02 + .014 * k) for k in range(9)], (.045, .155), (0, .17)], 10, 'hierro_b', mira(M @ V((0, 0, -.20)) + d * .115, d)), AV)
    pesar(torno('buje', [(0, .10), (.030, .095), (.050, .065), (.055, .03), (.055, -.04), (.035, -.05), (.035, -.10)], 20, 'plata_b', M), w)
    for j in range(3):
        a0 = 2 * pi * j / 3 + i * .5; r_ = V((cos(a0), 0, sen(a0))); t_ = V((-sen(a0), 0, cos(a0))); f_ = V((0, 1, 0))
        def pala(u, v): r = mezcla(.045, RH, v); an = .030 + .055 * paso(.05, .40, v) * math.sqrt(max(.003, 1 - max(0, (v - .72) / .28) ** 2.2)) - .022 * paso(.92, 1, v); g = mezcla(1.0, .35, v); b = 2 * pi * u; p, q = cos(b) * an, sen(b) * mezcla(.022, .005, v); return V((x, y - .01, z)) + r_ * r + t_ * (p * cos(g) + q * sen(g)) + f_ * (-p * sen(g) + q * cos(g))
        o = rejilla('pala', pala, 14, 24, 'goma_b', True); o.data.materials.append(MATS['ama_b']); pesar(o, w)
        for c in o.data.polygons: c.material_index = int(c.index % 24 >= 21)

# --- cola: la aleta enorme que nace a mitad del lomo, y los estabilizadores
def lamina(C, eje, g, mat, borde): extruye('lamina', C, eje @ Matrix.Translation((0, 0, -g / 2)), g, mat, AV, .014); hilo([eje @ V((p[0] * .997, p[1], 0)) for p in C], g * .56, borde, True)
def suave(P, n=6): P = [V((*p, 0)) for p in P]; N = len(P); return [((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)[:2] for i in range(N) for a, b, c, d in [[P[(i + k) % N] for k in (-1, 0, 1, 2)]] for t in [k / n for k in range(n)]]
RT = Matrix((V((0, 1, 0)), V((0, 0, 1)), V((1, 0, 0)))).transposed().to_4x4()
AT = suave([(1.15, .50), (1.85, .74), (2.28, 1.15), (2.52, 1.62), (2.80, 1.82), (3.12, 1.74), (3.34, 1.32), (3.42, .80), (3.36, .34), (2.4, .36)]); lamina(AT, RT, .085, 'oliva_b', 'oliva_b')
for s in (1, -1):
    m = .046 * s; hilo([V((m, 2.86 + .05 * t, mezcla(.42, 1.78, t))) for t in [i / 8 for i in range(9)]], .007); [hilo([V((m, y0, z)), V((m, (y0 + y1) / 2, z)), V((m, y1, z))], .0055) for z, y0, y1 in ((.72, 1.90, 3.38), (1.05, 2.26, 3.36), (1.38, 2.44, 3.28))]
    # la matrícula y el triángulo de su grupo de bombardeo
    pesar(rejilla('triangulo', lambda u, v: V((s * .049, 2.62 + (2 * u - 1) * .24 * (1 - v), 1.06 + .40 * v)), 6, 6, 'blanco_b'), AV); T3 = Matrix.Translation((s * .052, 2.62, 1.20)) @ Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
    [caja('letra', T3 @ Matrix.Translation((px, pz, 0)) @ Matrix.Rotation(gi, 4, 'Z'), (.030, al, .006), 'azul_b', AV, .001) for px, pz, gi, al in ((-.045, 0, 0, .18), (.045, 0, 0, .18), (0, 0, pi / 2, .08))]
    ES = Matrix.Translation((0, 2.45, .20)) @ Matrix.Rotation(-s * .03, 4, 'Y'); C = suave([(s * x, y) for x, y in ((.10, -.12), (.80, .06), (1.36, .24), (1.60, .46), (1.52, .72), (1.0, .84), (.10, .86))]); lamina(C if s > 0 else C[::-1], ES, .075, 'oliva_b', 'oliva_b')
    for k in (1, -1): hilo([ES @ V((s * x, .50, .041 * k)) for x in (.12, .8, 1.52)], .0065); [hilo([ES @ V((s * x, y, .041 * k)) for y in (.0 + x * .12, .4, .80)], .005) for x in (.45, .85, 1.22)]

# --- insignias: estrella blanca sobre disco azul, con sus barras
def insignia(f, R):
    """f(x, y, m) la lleva a su sitio, m metros por fuera."""
    afuera = f(0, 0, .1) - f(0, 0, 0)
    def pega(o):  # la cara, hacia fuera: del revés se hornearía negra
        if o.data.polygons[0].normal.dot(afuera) < 0: o.data.flip_normals()
        pesar(o, AV)
    P = [(k * sen(pi * i / 5), k * cos(pi * i / 5)) for i in range(10) for k in [1 if i % 2 == 0 else .382]]
    def en(mat, C, m, n=5): N = len(C); pega(rejilla('insignia', lambda u, v: f(C[round(u * N) % N][0] * v * R, C[round(u * N) % N][1] * v * R, m), N, n, mat, True))
    rect = lambda x0, x1, h: (lambda c: [(mezcla(c[i][0], c[(i + 1) % 4][0], t), mezcla(c[i][1], c[(i + 1) % 4][1], t)) for i in range(4) for t in (0, .25, .5, .75)])([(x0, -h), (x1, -h), (x1, h), (x0, h)])
    def barra(mat, x0, x1, h, m): pega(rejilla('barra', lambda u, v: f(mezcla(x0, x1, u) * R, mezcla(-h, h, v) * R, m), 8, 4, mat))
    for s in (1, -1): barra('azul_b', s * .85, s * 2.12, .36, .0035); barra('blanco_b', s * .95, s * 2.0, .25, .0060)
    en('azul_b', [(1.12 * sen(2 * pi * i / 40), 1.12 * cos(2 * pi * i / 40)) for i in range(40)], .0085); en('blanco_b', [(mezcla(P[i][0], P[(i + 1) % 10][0], t), mezcla(P[i][1], P[(i + 1) % 10][1], t)) for i in range(10) for t in (0, .5)], .0115)
for s in (1, -1): insignia(lambda x, y, m: costado(s, 1.80 + x, .10 + y, m), .135); insignia(lambda x, y, m: cae(s * 3.22 + x, -.33 - y, True, m), .27); insignia(lambda x, y, m: cae(s * 3.22 + x, -.33 - y, False, m), .27)
# en el morro, su mote y una bomba amarilla por cada misión
LET = {'I': [[(.5, 0), (.5, 1)]], 'K': [[(.1, 0), (.1, 1)], [(.9, 1), (.1, .45)], [(.35, .60), (.9, 0)]], 'E': [[(.85, 0), (.1, 0), (.1, 1), (.85, 1)], [(.1, .5), (.7, .5)]]}
for s in (1, -1):
    for i, l in enumerate('IKE'):
        for t in LET[l]: P = [V((*a, 0)).lerp(V((*b, 0)), k / 6) for a, b in zip(t, t[1:]) for k in range(7)]; relieve('letra', lambda u, v, mas=0, s=s: costado(s, u, v, .011 + mas), [(-2.10 + s * ((i - 1) * .17 + (p.x - .5) * .13), -.20 + p.y * .19) for p in P], .034, 'ama_b', AV, .005)
    for i in range(12):
        y, z = -1.62 + s * (i % 6 - 2.5) * .095, -.13 + .13 * (i // 6); q = lambda a, b: costado(s, y + a, z + b, .005); pesar(tubo('bomba', [q(0, .035), q(0, 0), q(0, -.030)], .013, 'ama_b', False, 6, [.012, .017, .006]), AV); hilo([q(-.014, .045), q(0, .040), q(.014, .045)], .006, 'ama_b')
for k in range(2): pesar(tubo('antena', [(teja(0, .30, .0), teja(0, .30, .22)) if k == 0 else (V((0, .30, teja(0, .30).z + .21)), V((0, 2.72, 1.80)))][0], .010 if k == 0 else .004, 'hierro_b', False, 5), AV)

for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
