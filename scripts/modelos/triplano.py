# El Fokker Dr.I del Barón Rojo, según las vistas de Diego: tela roja cosida a las costillas, capó redondo con el motor de estrella a la vista, hélice de listones, dos ametralladoras, cabina con ribete de cuero y timón blanco.
# No es de ningún personaje: triplano.ts lo saca cuando él ataca. Avanza hacia -y, con el origen en el eje de la hélice. El piloto que lleva dentro va en su hueso, para quitarlo cuando sube el Barón de verdad.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(17)
from mathutils import noise
from mathutils.bvhtree import BVHTree
from formas import *
TE, CH, CO, NE_, ME, BL = 'tela_t', 'chapa_t', 'costura_t', 'negro_t', 'hierro_t', 'blanco_t'
material(TE, 'cuero', (.140, .008, .006), (.330, .018, .014), rug=(.46, .68)); material(CH, 'cuero', (.150, .008, .006), (.355, .019, .014), rug=(.28, .46)); material(CO, 'cuero', (.21, .020, .015), (.50, .060, .045), rug=(.55, .75))
material(NE_, 'cuero', (.010, .010, .011), (.030, .030, .032), rug=(.55, .75)); material(BL, 'cuero', (.40, .38, .34), (.72, .70, .65), rug=(.55, .75)); material(ME, 'metal', (.040, .041, .044), (.150, .150, .156)); material('plata_t', 'metal', (.11, .11, .115), (.33, .33, .335))
material('madera_a', 'cuero', (.22, .100, .030), (.46, .245, .085), rug=(.26, .42)); material('madera_b', 'cuero', (.085, .030, .010), (.200, .080, .028), rug=(.26, .42)); material('goma_t', 'cuero', (.022, .021, .020), (.062, .058, .054), rug=(.70, .88))
material('cuero_t', 'cuero', (.045, .018, .008), (.165, .070, .032)); material('hueco_t', 'cuero', (.045, .028, .018), (.105, .066, .042)); material('piel_t', 'cuero', (.40, .22, .15), (.62, .38, .27)); material('cristal_t', 'laca', (.012, .014, .016), (.060, .068, .074), rugosidad=.12)
Yp = lambda x: (x - 500) / 267; Zp = lambda y: (535 - y) / 267  # de un píxel de la vista de perfil a metros: el morro a la izquierda y el eje de la hélice en la fila 535
Y_H, R_H = Yp(62), 1.17
PUESTO = V((0, .52, -.62))  # el suelo de quien pilota: sus pies

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig)
activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for n, a, d in (('avion', V((0, 0, 0)), V((0, 0, .3))), ('helice', V((0, Y_H, 0)), V((0, -.3, 0))), ('boca', V((0, -.88, .64)), V((0, -.3, 0))), ('puesto', PUESTO, V((0, 0, .3))), ('piloto', V((0, .50, .30)), V((0, 0, .3)))):
    h = rig.data.edit_bones.new(n); h.head, h.tail = a, a + d; h.parent = rig.data.edit_bones['avion'] if n != 'avion' else None
bpy.ops.object.mode_set(mode='OBJECT')
en = lambda n: (lambda p: {n: 1})
AV, HE, PI = en('avion'), en('helice'), en('piloto')
bvh = lambda o: BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
hilo = lambda nombre, P, r=.0045, mat=CO, cierra=False, w=AV: pesar(tubo(nombre, P, r, mat, cierra, 5), w)

# --- fuselaje: redondo tras el capó, cuadrado con el lomo curvo en la cabina y en cuña a popa
FO = [(-1.08, .56, .50, -.55), (-.60, .53, .46, -.55), (.05, .49, .43, -.55), (.80, .46, .42, -.53), (1.6, .33, .32, -.45), (2.4, .17, .20, -.34), (2.96, .035, .10, -.24)]  # y, media anchura, lomo y panza
def tr(y, k):
    for a, b in zip(FO, FO[1:]):
        if y <= b[0]: return mezcla(a[k], b[k], paso(a[0], b[0], y) * .35 + .65 * max(0, (y - a[0]) / (b[0] - a[0])))
    return FO[-1][k]
def fus(u, v, m=0):  # u: vuelta desde el lomo; v: de proa a popa
    y = mezcla(-1.08, 2.96, v); a = 2 * math.pi * u; s, c = math.sin(a), math.cos(a); e = mezcla(1, .62, paso(-.9, .3, y)) if c < .2 else mezcla(1, .80, paso(-.9, .3, y)); w, t, b = tr(y, 1), tr(y, 2), tr(y, 3); z0 = (t + b) / 2
    f = lambda x, e: math.copysign(abs(x) ** e, x); tela = .006 * noise.noise(V((s * 3, y * 3, c * 3))) * paso(-.7, -.3, y); return V((f(s, e) * (w + m + tela), y, z0 + f(c, e) * ((t - b) / 2 + m + tela)))
CAB = lambda p: ((p.y - .50) / .335) ** 2 + (p.x / .335) ** 2 < 1 and p.z > .1  # hueco de la cabina
o = rejilla('fuselaje', fus, 64, 72, TE, True); FU = bvh(o)
bm = bmesh.new(); bm.from_mesh(o.data)
for v in bm.verts:  # el ribete sigue una elipse limpia
    if v.co.z > .1: k = math.hypot((v.co.y - .50) / .335, v.co.x / .335); v.co = V((v.co.x / k, .50 + (v.co.y - .50) / k, v.co.z)) if .90 < k < 1.10 else v.co
bmesh.ops.delete(bm, geom=[f for f in bm.faces if CAB(f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free(); grosor(o, -.02); pesar(o, AV)
teja = lambda x, y, m=.0: (lambda k: V((x, y, (k[0].z if k[0] else .3) + m)))(FU.ray_cast(V((x, y, 2)), V((0, 0, -1))))
costado = lambda s, y, z, m=0.: (lambda k: V(((k[0].x if k[0] else 0) + s * m, y, z)))(FU.ray_cast(V((s * 2, y, z)), V((-s, 0, 0))))
pesar(tubo('ribete', [teja(.345 * math.sin(a), .50 - .345 * math.cos(a), .012) for a in [2 * math.pi * i / 48 for i in range(48)]], .034, 'cuero_t', True, 10), AV)
for i in range(24): a = 2 * math.pi * i / 24; perno(teja(.375 * math.sin(a), .50 - .375 * math.cos(a), .012), V((math.sin(a), -math.cos(a), .8)), AV, .009, ME)
pesar(rejilla('banera', lambda u, v: V((mezcla(-.36, .36, u), .50 + .36 * (2 * v - 1), -.10 + .25 * max(abs(2 * u - 1), abs(2 * v - 1)) ** 6)), 10, 10, 'hueco_t'), AV); caja('respaldo', Matrix.Translation((0, .80, .12)) @ Matrix.Rotation(-.14, 4, 'X'), (.46, .05, .46), 'cuero_t', AV, .02)
for y in (-.60, .06, .93, 2.22): hilo('junta', [fus(i / 64, (y + 1.08) / 4.04, .001) for i in range(64)], .0065, CO, True)
for s in (1, -1):
    hilo('larguero', [costado(s, y, mezcla(tr(y, 2), tr(y, 3), .30), .001) for y in [mezcla(-1.0, 2.8, i / 40) for i in range(41)]]); hilo('larguero', [costado(s, y, mezcla(tr(y, 2), tr(y, 3), .72), .001) for y in [mezcla(.10, 2.8, i / 40) for i in range(41)]])
    hilo('trampilla', [costado(s, -.90 + .14 * a, .12 + .20 * b, .002) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], .005, CO, True)
    for i in range(14): y = mezcla(-1.0, -.64, i / 13); perno(costado(s, y, -.38, .001), V((s, 0, 0)), AV, .008, CH)

# --- capó, motor de estrella y hélice
EJ = Matrix((V((1, 0, 0)), V((0, 0, 1)), V((0, -1, 0)))).transposed().to_4x4()  # el torno avanza hacia proa
pesar(torno('capo', [(.575, 1.02), (.600, 1.05), (.606, 1.12), (.606, 1.26), (.598, 1.33), (.570, 1.385), (.530, 1.405), (.490, 1.395), (.475, 1.36), (.480, 1.10)], 56, CH, EJ), AV); pesar(torno('mamparo', [(.50, 1.06), (.0, 1.06)], 32, NE_, EJ), AV)
hilo('capo_c', [EJ @ V((.6075 * math.cos(a), .6075 * math.sin(a), 1.07)) for a in [2 * math.pi * i / 56 for i in range(56)]], .010, CH, True)
for i in range(28): a = 2 * math.pi * i / 28; perno(EJ @ V((.606 * math.cos(a), .606 * math.sin(a), 1.115)), EJ.to_3x3() @ V((math.cos(a), math.sin(a), 0)), AV, .011, ME)
pesar(torno('carter', [(.0, 1.42), (.085, 1.42), (.115, 1.40), (.150, 1.36), (.170, 1.30), (.170, 1.16), (.150, 1.10), (.12, 1.05)], 28, 'plata_t', EJ), AV)
for i in range(9):
    a = 2 * math.pi * (i + .5) / 9; d = EJ.to_3x3() @ V((math.cos(a), math.sin(a), 0)); C = mira(EJ @ V((0, 0, 1.235)) + d * .15, d); aletas = [(.066 if k % 2 else .050, .035 + .0125 * k) for k in range(15)]
    pesar(torno('cilindro', [(.052, 0), (.052, .03), *aletas, (.056, .225), (.060, .245), (.050, .275), (0, .280)], 14, ME, C), AV); t = EJ.to_3x3() @ V((-math.sin(a), math.cos(a), 0)); f = V((0, -1, 0)); b = EJ @ V((0, 0, 1.235)) + d * .17
    pesar(tubo('empujador', [b + f * .11, b + f * .085 + d * .24], .0085, 'plata_t', False, 6), AV); pesar(tubo('balancin', [b + f * .095 + d * .235 + t * .02, b + f * .06 + d * .26, b - f * .02 + d * .265], .014, ME, False, 6), AV); pesar(tubo('admision', [b + f * .02 + t * .055, b - f * .01 + t * .070 + d * .12, b + f * .01 + t * .045 + d * .24], .014, 'plata_t', False, 7), AV)
pesar(torno('buje', [(0, .115), (.032, .115), (.040, .100), (.040, .070), (.092, .066), (.105, .055), (.105, -.055), (.092, -.066), (.05, -.07), (.05, -.24)], 28, 'plata_t', Matrix.Translation((0, Y_H, 0)) @ EJ), HE)
for i in range(8): a = i * math.pi / 4; perno(V((.072 * math.cos(a), Y_H - .066, .072 * math.sin(a))), V((0, -1, 0)), HE, .014, ME)
def pala(u, v, s):  # u: vuelta al perfil; v: del buje a la punta
    r = mezcla(.02, R_H, v); an = interpola_(((0, .070), (.12, .075), (.35, .125), (.62, .135), (.85, .105), (.96, .060), (1, .012)), v); gr = interpola_(((0, .050), (.15, .046), (.5, .026), (.9, .012), (1, .003)), v); g = mezcla(1.0, .28, min(1, v * 1.15)) if v > .08 else 1.0 * v / .08; a = 2 * math.pi * u
    x, y = math.cos(a) * an, math.sin(a) * gr; return V((s * (x * math.cos(g) + y * math.sin(g)), Y_H + (-x * math.sin(g) + y * math.cos(g)), s * r))
def interpola_(T, x):
    for (a, p), (b, q) in zip(T, T[1:]):
        if x <= b: return mezcla(p, q, paso(a, b, x) * .5 + .5 * (x - a) / (b - a))
    return T[-1][1]
for s in (1, -1):
    o = rejilla('pala', lambda u, v: pala(u, v, s), 20, 32, 'madera_a', True); o.data.materials.append(MATS['madera_b']); pesar(o, HE)
    for f in o.data.polygons: u = (f.index // 32 + .5) / 20; f.material_index = int((math.cos(2 * math.pi * u) + 1 + .5 * (f.index % 32) / 32) * 2.6) % 2

# --- alas: perfil grueso, la tela se hunde entre costillas y el canto de salida hace ondas
def ala(nombre, z, y0, y1, L, g=.075, n=9):
    paso_ = L / n
    def S(x, a, m=0):  # a: vuelta al perfil desde el canto de salida, por arriba
        t = abs(x) / L; q = max(0, (t - .86) / .14); corta = 1 - math.sqrt(max(0, 1 - q * q * .97)); ribs = abs(math.sin(math.pi * x / paso_)); A, B = y0 + corta * (y1 - y0) * .42, y1 - corta * (y1 - y0) * .50 - .030 * ribs * (1 - q)
        c = (1 + math.cos(a)) / 2; e = g * (1 - .55 * q) * (1 - .075 * ribs * math.sin(a) ** 2); arr = math.sin(a); perfil = math.sqrt(max(0, c)) * (1 - c) * 2.05 + .10 * (1 - c) * (c > 0)
        return V((x, A + (B - A) * c, z + (perfil * e * 1.25 if arr >= 0 else -perfil * e * .55) + .012 * math.sin(math.pi * c) + (m if arr >= 0 else -m)))
    N = n * 2 * 6; o = rejilla(nombre, lambda u, v: S(mezcla(-L, L, v), 2 * math.pi * u), 28, N, TE, True); pesar(o, AV)
    for k in range(-n + 1, n): hilo('costilla', [S(k * paso_, 2 * math.pi * i / 28, .0015) for i in range(28)], .0052, CO, True)
    hilo('larguero_a', [S(mezcla(-L * .9, L * .9, i / 54), math.radians(118), .001) for i in range(55)], .004); return S, bvh(o)
Z3, Z2, Z1 = 1.40, .43, -.43; SA, A3 = ala('ala_alta', Z3, -1.24, .06, 2.82, .100, 9); SB, A2 = ala('ala_media', Z2, -1.12, -.02, 2.72, .085, 9); SC_, A1 = ala('ala_baja', Z1, -1.04, .10, 2.55, .085, 8)
cae = lambda A, x, y, arriba=True, m=0.: (lambda k: V((x, y, k[0].z + (m if arriba else -m))) if k[0] else None)(A.ray_cast(V((x, y, 3 if arriba else -3)), V((0, 0, -1 if arriba else 1))))
def plano(a, b, ancho, g, mat=CH, eje=V((0, 1, 0))):  # montante de perfil fuselado
    d = (b - a).normalized(); e = (eje - d * eje.dot(d)).normalized(); f = d.cross(e); return pesar(rejilla('montante', lambda u, v: a.lerp(b, v) + e * math.cos(2 * math.pi * u) * ancho + f * math.sin(2 * math.pi * u) * g, 14, 6, mat, True), AV)
def herraje(p, n, w_=.12, l=.17): caja('herraje', Matrix.Translation(p), (w_, l, .022), CH, AV, .006); [perno(p + V((0, y, .010 * n)), V((0, 0, n)), AV, .013, ME) for y in (-.055, .055)]
for s in (1, -1):
    x = s * 2.05; ys = -.66; plano(V((x, ys, Z1)), V((x, ys, Z2)), .075, .024); plano(V((x, ys, Z2)), V((x, ys, Z3)), .075, .024)
    herraje(cae(A1, x, ys, True, .008), 1); herraje(cae(A2, x, ys, False, .008), -1); herraje(cae(A2, x, ys, True, .008), 1); herraje(cae(A3, x, ys, False, .008), -1)
    alto_ = cae(A3, s * .66, -.70, False, 0.); herraje(alto_, -1, .10, .15)
    for y in (-1.02, -.36): plano(teja(s * .34, y), alto_ + V((0, (y + .70) * .10, 0)), .026, .017); tapon(teja(s * .34, y), V((s * .5, 0, 1)), .032, .02, ME, AV, 12)

# --- tren de aterrizaje: patas, eje carenado, ruedas de disco y tirantes
YE, ZE, XR, RR = Yp(245), Zp(853), .84, .37
for s in (1, -1):
    for y in (-1.0, -.42): plano(V((s * .38, y, -.50)), V((s * .66, YE + (.03 if y > -.7 else -.03), ZE + .02)), .034, .018)
    c = V((s * XR, YE, ZE)); R_ = mira(c, V((s, 0, 0)))
    pesar(torno('cubierta', [(RR + .000, .0), (RR - .006, .030), (RR - .030, .050), (RR - .058, .046), (RR - .072, .024), (RR - .072, -.024), (RR - .058, -.046), (RR - .030, -.050), (RR - .006, -.030), (RR, 0)], 40, 'goma_t', R_), AV)
    for k in (1, -1): pesar(torno('disco', [(RR - .066, k * .022), (RR - .076, k * .040), (RR - .090, k * .036), (.075, k * .070), (.070, k * .080), (0, k * .080)], 40, CH, R_), AV)
    pesar(torno('cubo', [(.055, .078), (.055, .095), (.034, .120), (.018, .128), (0, .128)], 18, ME, R_), AV)
    for i in range(8): a = i * math.pi / 4; perno(R_ @ V((.066 * math.cos(a), .066 * math.sin(a), .080)), V((s, 0, 0)), AV, .008, ME)
    pesar(tubo('goma', [V((s * .66, YE, ZE + d)) for d in (-.045, .045)], .040, 'cuero_t', False, 10), AV)
    pesar(tubo('tirante', [V((s * .38, -.98, -.52)), V((-s * .64, YE, ZE + .04))], .0065, ME, False, 5), AV)
    pesar(tubo('estribo', [V((s * .43, .98, -.44)), V((s * .47, .98, -.62)), V((s * .56, .98, -.62))], .011, ME, False, 6), AV)
plano(V((-.68, YE, ZE)), V((.68, YE, ZE)), .10, .030); pesar(tubo('eje', [V((-XR - .02, YE, ZE)), V((XR + .02, YE, ZE))], .022, ME, False, 10), AV)

# --- cola: estabilizador en delta, timón redondo y patín de madera
def lamina(nombre, C, eje, g, mat):  # tela tensa sobre un aro: canto redondo
    extruye(nombre, C, eje @ Matrix.Translation((0, 0, -g / 2)), g, mat, AV, .012); hilo(nombre + '_c', [eje @ V((x * .985, y, 0)) for x, y in C], g * .62, mat, True)
def redondea(C, r=.10, n=5):
    S_ = []
    for i, p in enumerate(C): p, a, b = V((*p, 0)), V((*C[i - 1], 0)), V((*C[(i + 1) % len(C)], 0)); a, b = p + (a - p).normalized() * min(r, (a - p).length * .45), p + (b - p).normalized() * min(r, (b - p).length * .45); S_ += [(q.x, q.y) for q in [(a.lerp(p, t)).lerp(p.lerp(b, t), t) for t in [k / n for k in range(n + 1)]]]
    return S_
ES_ = Matrix.Translation((0, 2.05, .15)) @ Matrix.Rotation(-.115, 4, 'X')
for s in (1, -1):
    D = redondea([(s * x, y) for x, y in ((.02, -.10), (.16, 0), (1.16, .82), (1.30, 1.02), (1.20, 1.26), (.62, 1.26), (.16, .98), (.02, .98))], .13); lamina('estabilizador', D if s > 0 else D[::-1], ES_, .034, TE)
    hilo('bisagra', [ES_ @ V((s * x, .86, .020 * k)) for k, x in ((1, .10), (1, 1.16))], .006, CO)
    for x in (.30, .55, .80, 1.02):
        for k in (1, -1): hilo('nervio', [ES_ @ V((s * x, mezcla(max(.04, (x - .16) * .82 + .02), 1.235 if x > .62 else .98 + (x - .16) * .56, t), .0185 * k)) for t in (0, .5, 1)], .0050, CO)
    pesar(tubo('tornapunta', [ES_ @ V((s * .52, .55, -.01)), V((s * .05, 2.72, -.18))], .013, CH, False, 7), AV); pesar(tubo('mando', [teja(s * .15, 1.55, .01), teja(s * .12, 1.60, .03), V((s * .02, 2.78, .33))], .0050, ME, False, 5), AV)
RT = Matrix((V((0, 1, 0)), V((0, 0, 1)), V((1, 0, 0)))).transposed().to_4x4(); PT = [(Yp(x), Zp(y)) for x, y in ((1196, 488), (1220, 425), (1262, 366), (1310, 332), (1368, 319), (1420, 336), (1456, 384), (1470, 440), (1462, 500), (1430, 552), (1380, 582), (1288, 592), (1286, 500))]
lamina('timon', redondea(PT, .12, 3), RT, .042, BL)
for k in (1, -1): hilo('timon_h', [V((k * .0225, Yp(1284), Zp(y))) for y in (354, 440, 500)], .0045, BL); hilo('timon_h', [V((k * .0225, Yp(x), Zp(443))) for x in (1222, 1300, 1462)], .0045, BL)
pesar(tubo('patin', [V((0, y, z)) for y, z in ((2.70, -.22), (2.80, -.36), (2.92, -.48), (3.02, -.545), (3.12, -.54))], .030, 'madera_a', False, 9, [.030, .034, .034, .030, .018]), AV); pesar(tubo('patin_h', [V((0, 2.84, -.38)), V((0, 2.87, -.43))], .042, ME, False, 10), AV); pesar(tubo('patin_s', [V((0, 2.78, .02)), V((0, 2.72, -.24))], .020, 'cuero_t', False, 8), AV)

# --- cruces: negras con filo blanco, posadas sobre la tela
def cruz(f, R=.38):
    """f(x, y, m) lleva la cruz a su sitio, m metros por fuera."""
    for mat, r, a, b, m in ((BL, R, .235, .60, .0045), (NE_, R * .895, .150, .485, .0085)):
        w = lambda t: r * mezcla(a, b, t ** 1.7); k0 = r * a
        for i in range(4): c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; o = rejilla('cruz', lambda u, v: (lambda x, y: f(x * c - y * s, x * s + y * c, m))(mezcla(k0, r, v), (2 * u - 1) * w((mezcla(k0, r, v) - k0) / (r - k0))), 6, 8, mat); pesar(o, AV)
        pesar(rejilla('cruz_c', lambda u, v: f((2 * u - 1) * k0, (2 * v - 1) * k0, m), 3, 3, mat), AV)
for s in (1, -1):
    cruz(lambda x, y, m: cae(A3, s * 1.52 + x, -.62 + y, True, m), .40); cruz(lambda x, y, m: cae(A1, s * 1.52 + x, -.50 + y, False, m), .38)
    cruz(lambda x, y, m: costado(s, Yp(850) + x, -.09 + y, m), .315); cruz(lambda x, y, m: V((s * (.0245 + m), Yp(1376) + x, Zp(440) + y)), .27)

# --- ametralladoras, con la camisa agujereada, y sus cintas
for s in (1, -1):
    x = s * .135; z = .640; q = lambda y, d=0.: V((x, y, z + d)); pesar(tubo('canon', [q(-.88), q(-.40)], .032, ME, False, 12), AV); pesar(tubo('boca', [q(-.90), q(-.885), q(-.84), q(-.83)], .030, ME, False, 12, [.020, .040, .040, .026]), AV)
    for i in range(6):
        for j in range(6): a = j * math.pi / 3 + (i % 2) * math.pi / 6; d = V((math.cos(a), 0, math.sin(a))); pesar(torno('agujero', [(.0085, 0), (0, .0002)], 6, NE_, mira(q(-.79 + .066 * i) + d * .0325, d)), AV)
    caja('cajon', Matrix.Translation(q(-.23, -.008)), (.070, .36, .100), ME, AV, .008); caja('tapa', Matrix.Translation(q(-.25, .050)), (.060, .24, .022), ME, AV, .006); caja('culata', Matrix.Translation(q(-.02, -.005)), (.052, .08, .070), ME, AV, .008); pesar(tubo('manivela', [q(-.13) + V((s * .035, 0, 0)), q(-.13) + V((s * .062, 0, 0)), q(-.06, .035) + V((s * .062, 0, 0))], .009, ME, False, 6), AV)
    for y in (-.58, -.14): caja('soporte', Matrix.Translation(q(y, -.10)), (.050, .040, .16), ME, AV, .006)
    pesar(tubo('punto', [q(-.80, .03), q(-.80, .065)], .006, ME, False, 6), AV); pesar(tubo('cinta', [q(-.27) + V((-s * .03, 0, 0)), q(-.27, -.01) + V((-s * .08, 0, 0)), teja(x - s * .11, -.27, -.02)], .016, 'cuero_t', False, 6), AV)
pesar(rejilla('peana', lambda u, v: teja(mezcla(-.24, .24, u), mezcla(-.72, .10, v), .012 if 0 < u < 1 and 0 < v < 1 else -.004), 8, 8, ME), AV)

# --- quien lo pilota de lejos: cabeza con gorro y gafas, hombros y bufanda al viento
esf = lambda n, c, r, mat, e=(1, 1, 1): pesar(torno(n, [(r * math.sin(math.pi * i / 10), -r * math.cos(math.pi * i / 10)) for i in range(11)], 18, mat, Matrix.Translation(c) @ Matrix.Diagonal((*e, 1))), PI)
CP = V((0, .46, .74)); esf('gorro', CP + V((0, .012, .012)), .125, 'cuero_t', (.86, 1.02, 1.05)); esf('cara', CP + V((0, -.030, -.030)), .100, 'piel_t', (.84, 1.0, 1.12)); esf('hombros', V((0, .52, .40)), .26, 'cuero_t', (1.18, .72, .72)); esf('cuello', CP + V((0, .02, -.155)), .120, TE, (1.05, 1.05, .55))
for s in (1, -1):
    esf('orejera', CP + V((s * .102, .02, -.02)), .034, 'cuero_t', (.5, 1, 1)); L_ = mira(CP + V((s * .046, -.118, .012)), V((s * .25, -1, .05))); pesar(torno('lente', [(0, .012), (.030, .010), (.034, .004)], 14, 'cristal_t', L_), PI); pesar(tubo('aro', [L_ @ V((.036 * math.cos(a), .036 * math.sin(a), .004)) for a in [2 * math.pi * i / 16 for i in range(16)]], .008, 'plata_t', True, 6), PI)
    pesar(tubo('brazo', [V((s * .25, .52, .46)), V((s * .30, .36, .36)), V((s * .12, .22, .36))], .065, 'cuero_t', False, 10), PI)
    o = rejilla('cabo', lambda u, v: V((s * .05 + (u - .5) * .10, .58 + .62 * v, .58 + .10 * v + .035 * math.sin(7 * v + s) + .015 * math.sin(9 * u))), 5, 14, TE); grosor(o, .008); pesar(o, PI)

for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
