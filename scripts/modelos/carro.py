# El carro de guerra de la carga de Ramsés, según las vistas de Diego: caja de lapislázuli y oro, dos ruedas, lanza, yugo y dos caballos.
# No es de ningún personaje: poderes.ts lo saca durante la habilidad. El origen es donde Ramsés pone los pies, a ras de suelo, y corre hacia -y.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5)
from caballo import *
material('oro_c', 'metal', (.55, .27, .050), (.90, .56, .145)); material('esmalte', 'laca', (.008, .022, .105), (.020, .055, .27)); material('lapis', 'laca', (.008, .022, .115), (.020, .052, .26), vetas=1)
material('roble', 'madera', (.085, .036, .014), (.25, .115, .048)); material('cuero_s', 'cuero', (.050, .021, .010), (.150, .064, .030))
material('casco_c', 'laca', (.030, .026, .024), (.095, .082, .072)); material('ojo_c', 'laca', (.004, .003, .003), (.016, .010, .007))
Y0, X0, SUELO = -2.62, .56, .52  # dónde van los caballos, cuánto se separan del centro y altura del piso de la caja
HOCICO = [((0, -1.43, 1.68), .10, .24, (.045, .036, .033)), *[((s * .040, -1.458, 1.715), .009, .017, (.004, .003, .003)) for s in (1, -1)]]
def capa_caballo(n, osc, cla, pata, mas=()):
    s = -1 if n == 'a' else 1; sitio = lambda p: (p[0] + s * X0, p[1] + Y0, p[2]); material('capa_' + n, 'pelo', osc, cla, rugosidad=.58, baja=(.50, .82, pata), manchas=[(sitio(p), a, b, c) for p, a, b, c in [*mas, *HOCICO]])
capa_caballo('a', (.36, .27, .19), (.62, .50, .38), (.052, .034, .026)); material('melena_a', 'pelo', (.022, .013, .010), (.085, .052, .038), rugosidad=.6)
capa_caballo('b', (.30, .165, .075), (.52, .315, .155), (.020, .016, .015), [((0, -1.17 - .06 * i, 2.06 - .075 * i), .018, .040, (.80, .74, .66)) for i in range(6)]); material('melena_b', 'pelo', (.050, .015, .009), (.175, .058, .030), rugosidad=.6)


# --- huesos: los de cada caballo llevan su letra delante
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); HU = {'carro': ((0, 0, SUELO), None), 'rueda_l': ((.80, .30, .475), 'carro'), 'rueda_r': ((-.80, .30, .475), 'carro'), 'yugo': ((0, Y0 - .24, 1.72), 'carro')}
for n, s in (('a', -1), ('b', 1)): HU |= {f'{n}_{k}': ((p[0] + s * X0, p[1] + Y0, p[2]), pa and f'{n}_{pa}') for k, (p, pa) in huesos().items()}
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for k, (p, pa) in HU.items(): b = rig.data.edit_bones.new(k); b.head = p; b.tail = V(p) + V((0, -.12, 0)); b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')

molde = esculpir('caballo', caballo, (-.40, -1.52, -.02), (.40, 1.02, 2.33), .0125, 'capa_a'); piezas.remove(molde)
arbol, fuera, anillo = ceñir(molde); musculos = musculos(tramos())
def hebilla(S, u, v, w, r=.030): p = S(u, v, .008); q = mira(p, S(u, v, .03) - p); pesar(tubo('hebilla', [q @ V((r * .85 * a, r * b, 0)) for a, b in ((1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))], .0075, 'oro_c', True, 6), w)
def aro(c, d, r, w, g=.007, mat='oro_c'): q = mira(c, d); pesar(tubo('aro', [q @ V((r * cos(a), r * sen(a), 0)) for a in [2 * pi * i / 18 for i in range(18)]], g, mat, True, 6), w)
EJ = V((1, 0, 0))
def arnes(n):
    w = lambda p: musculos(p, n); cab = lambda p: {n + '_cabeza': 1}
    # collar ancho del pecho a la cruz, con placas azules y el sol alado
    y = V((0, .62, .53)).normalized(); e = V((0, -.53, .62)).normalized(); C_ = V((0, -.52, 1.38)); COL = anillo(C_, EJ, y, e, .165, .012)
    chapa('collar', COL, 'esmalte', w, 96, 8, .004, 0, 1, True, .010)
    for v, an in ((.06, .024), (.94, .026), (.36, .008)): relieve('collar_o', COL, vuelta(v, 96), an, 'oro_c', w, .010, True)
    for i in range(34):
        if abs(i - 17) > 1: relieve('collar_p', COL, recta(((i + .0) / 34, .08), (i / 34, .92), 5), .016, 'oro_c', w, .008)
    sol_alado(lambda u, v, mas=0: COL(u, v, .008 + mas), (.5, .50), .105, -.62, .080, w, 2, 6, -.62)
    # petral y cinchas de cuero
    c1 = V((0, -.30, 1.28)); CI = anillo(c1, EJ, V((0, .10, 1)).normalized(), V((0, 1, -.10)).normalized(), .075, .006); c2 = V((0, .22, 1.28)); CJ = anillo(c2, EJ, V((0, 0, 1)), V((0, 1, 0)), .055, .006)
    for S, a in ((CI, .065), (CJ, .048)): relieve('cincha', S, vuelta(.5, 72), a, 'cuero_s', w, .012, True)
    for u in (.27, .73): hebilla(CI, u, .5, w, .040)
    for s_ in (1, -1): c3 = V((0, -.42, 1.16)); PE = anillo(c3, EJ, V((0, -1, 0)), V((0, 0, 1)), .06, .010); relieve('petral', PE, [(s_ * u / 60, .5) for u in range(6, 19)], .050, 'cuero_s', w, .012)
    # cabezada: todo va sobre una sola superficie que recorre la cara de la nuca al hocico
    o, f = V((0, -1.075, 2.075)), V((0, -1.385, 1.715)); L = f - o; e = L.normalized(); fr = V((0, -L.z, L.y)).normalized() * -1; fr = fr if fr.y < 0 else -fr; nv = 14
    G = [[fuera(o + L * j / nv, fr * cos(2 * pi * i / 40) + EJ * sen(2 * pi * i / 40), .006, .30) for j in range(nv + 1)] for i in range(40)]; CA = lisa(G, lambda p: p - o - e * (p - o).dot(e))
    relieve('muserola', CA, vuelta(.68, 40), .032, 'cuero_s', cab, .009, True); relieve('ahogadero', CA, [(mezcla(.33, .67, i / 22), .04 + .30 * sen(pi * i / 22)) for i in range(23)], .024, 'cuero_s', cab, .008)
    for s in (1, -1):
        u = .5 - s * .17; relieve('carrillera', CA, [(.5 - s * mezcla(.17, .25, i / 14), mezcla(.03, .92, i / 14)) for i in range(15)], .026, 'cuero_s', cab, .009)
        for u, v, r in ((u, .03, .034), (.5 - s * .225, .68, .024)): p = CA(u, v, .008); disco(p, CA(u, v, .03) - p, r, cab)
        p = CA(.5 - s * .25, .92, .014); aro(p + V((0, 0, -.012)), V((1, 0, 0)), .030, cab)
    chapa('frontalera', lambda u, v, mas=0: CA(mezcla(-.32, .32, u), mezcla(-.02, .09, v), .004 + mas), 'esmalte', cab, 26, 4, .004, 0, 1, False, .006)
    for v in (.0, .09): relieve('frontalera_o', CA, [(mezcla(-.32, .32, i / 26), v) for i in range(27)], .018, 'oro_c', cab, .013)
    p = CA(0, .05, .010); disco(p, CA(0, .05, .03) - p, .046, cab)
def mechones(n):
    mat = 'melena_' + n; w = lambda p: musculos(p, n); azar = random.Random(11 if n == 'a' else 12)
    def mechon(o, v0, v1, largo, r, peso):
        k = 9; p = [o]; 
        for i in range(k): p.append(p[-1] + v0.lerp(v1, min(1, i / 5)).normalized() * largo / k + V((azar.uniform(-1, 1), azar.uniform(-1, 1), 0)) * .006)
        pesar(tubo('mechon', p, r, mat, False, 5, [r * max(.10, sen(pi * (.24 + .76 * i / k)) ** .8) for i in range(k + 1)]), peso)
    cr = [V(p) for p in ((0, -1.045, 2.165), (0, -.92, 2.140), (0, -.76, 1.985), (0, -.60, 1.830), (0, -.45, 1.715), (0, -.32, 1.640))]
    for i in range(86):
        t = i / 85 * 4.999; j = int(t); c = cr[j].lerp(cr[j + 1], t - j); s = 1 if i % 2 else -1; q = arbol.ray_cast(c + V((0, 0, .3)), V((0, 0, -1)))[0] or c; k = musculos(q, n)
        mechon(q + V((s * azar.uniform(.0, .022), 0, -.012)), V((s * .55, .35, .95)), V((s * azar.uniform(.25, .55), azar.uniform(.55, 1.0), -.75)), azar.uniform(.26, .38), azar.uniform(.020, .030), lambda p, k=k, q=q, b=f'{n}_crin{1 + (t < 2.4)}_{"l" if s > 0 else "r"}': {**{h: x * (1 - f) for h, x in k.items()}, b: sum(k.values()) * f} if (f := paso(.03, .22, (p - q).length)) else k)  # la punta ondea
    for i in range(9): mechon(V((azar.uniform(-.03, .03), -1.055, 2.150)), V((0, -.8, .7)), V((azar.uniform(-.3, .3), -.45, -1)), azar.uniform(.09, .13), .017, lambda p: {n + '_cabeza': 1})
    def cola(p): h = 1.60 - p.z + max(0, p.y - .95) * .4; b = paso(.18, .38, h); c = paso(.45, .72, h); return {n + '_cola1': 1 - b, n + '_cola2': b * (1 - c), n + '_cola3': b * c}
    for i in range(46):
        a = azar.uniform(0, 2 * pi); r = azar.uniform(.2, 1) ** .5; o = V((.034 * r * cos(a), .845 + .02 * r * sen(a), 1.575 + .03 * r * sen(a))); mechon(o, V((.10 * cos(a), 1, .28)), V((.16 * cos(a) * r, .16 + .16 * sen(a), -1)), azar.uniform(.80, 1.12), azar.uniform(.026, .036), cola)
def montar(n, s):
    """Un caballo entero en su sitio del tiro."""
    ya = len(piezas); o = molde.copy(); o.data = molde.data.copy(); sc.collection.objects.link(o); piezas.append(o); o.data.materials.clear()
    for m in ('capa_' + n, 'casco_c'): o.data.materials.append(MATS[m])
    for c in o.data.polygons: q = c.center; c.material_index = int(q.z < .088)
    pesar(o, lambda p: musculos(p, n))
    for l in (1, -1): pesar(torno('ojo', [(.0245 * sen(pi * i / 8), -.0245 * cos(pi * i / 8)) for i in range(9)], 14, 'ojo_c', Matrix.Translation((l * (OJO[0] - .002), OJO[1], OJO[2]))), lambda p: {n + '_cabeza': 1})
    arnes(n); mechones(n)
    for o in piezas[ya:]: o.data.transform(Matrix.Translation((s * X0, Y0, 0)))
for n, s in (('a', -1), ('b', 1)): montar(n, s)

# --- la caja: piso de tablas, frente curvo de lapislázuli con cantos de oro y sol alado, y la baranda que baja hacia atrás
hu = lambda k: lambda p: {k: 1}; caja_ = hu('carro'); ZP = SUELO
planta = lambda a, w, f: V((w * math.copysign(abs(sen(a)) ** .72, sen(a)), -.06 - f * max(0, cos(a)) ** .80 + .34 * max(0, -cos(a)), 0))  # a: 0 al frente
def frente(u, v, mas=0):
    v_ = max(0, v); a = (u - .5) * 2 * mezcla(1.62, 1.98, v_); w, f = mezcla(.50, .60, v_), mezcla(.52, .62, v_); p = planta(a, w, f); d = planta(a + .01, w, f) - planta(a - .01, w, f); m = V((-d.y, d.x, 0)).normalized(); m = m if m.dot(V((p.x, p.y + .06, 0))) > 0 else -m
    return p + m * mas + V((0, 0, ZP - .05 + .66 * v))
chapa('frente', frente, 'lapis', caja_, 72, 14, .010, 0, 1, False, .022)
for m, k in ((0, .012), (-.0125, -.012)):  # cantos por fuera y por dentro
    S = lambda u, v, mas=0, m=m, s=math.copysign(1, k): frente(u, v, m + s * mas)
    for c, an in ((recta((0, .045), (1, .045), 70), .060), (recta((0, .965), (1, .965), 70), .060), (recta((.018, 0), (.018, 1), 16), .050), (recta((.982, 0), (.982, 1), 16), .050)): relieve('canto', lambda u, v, mas=0, S=S: S(u, v, mas + .010), c, an, 'oro_c', caja_, .014)
sol_alado(lambda u, v, mas=0: frente(1 - u, 1 - v, .010 + mas), (.5, .40), .27, .30, .098, caja_, 3, 8, .42)
def viga(a, b, w, h, mat, peso=caja_, arriba=V((0, 0, 1))):
    a, b = V(a), V(b); t = (b - a).normalized(); l = t.cross(arriba).normalized(); u = l.cross(t); k = .16; C4 = [(-1, -1 + k), (-1 + k, -1), (1 - k, -1), (1, -1 + k), (1, 1 - k), (1 - k, 1), (-1 + k, 1), (-1, 1 - k)]
    bm = bmesh.new(); A = [[bm.verts.new(p + l * x * w / 2 + u * z * h / 2) for x, z in C4] for p in (a, a.lerp(b, .5), b)]
    for R1, R2 in zip(A, A[1:]): [bm.faces.new((R1[i], R1[(i + 1) % 8], R2[(i + 1) % 8], R2[i])) for i in range(8)]
    bm.faces.new(A[0]); bm.faces.new(A[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return pesar(objeto('viga', bm, mat, False), peso)
for i in range(9):  # tablas
    x = (i - 4) * .108; y0 = min(planta(a, .49, .50).y for a in [k * .02 for k in range(-80, 81)] if abs(planta(a, .49, .50).x) >= abs(x) - .01 and cos(a) > 0); viga((x, y0 + .01, ZP - .018 - .002 * (i % 2)), (x, .74, ZP - .018 - .002 * (i % 2)), .103, .034, 'roble')
bajo_ = [planta(a, .515, .535) + V((0, 0, ZP - .072)) for a in [mezcla(-pi / 2, pi / 2, i / 30) for i in range(31)]]; pesar(tubo('bastidor', [V((-.515, .74, ZP - .072)), V((-.515, .35, ZP - .072)), *bajo_, V((.515, .35, ZP - .072)), V((.515, .74, ZP - .072))], .034, 'roble', False, 8), caja_)
viga((-.56, .755, ZP - .035), (.56, .755, ZP - .035), .050, .080, 'roble')
for s in (1, -1): viga((s * .50, .755, ZP - .035), (s * .575, .755, ZP - .035), .062, .092, 'oro_c')
def curva_(ps, n=12):
    ps = [V(p) for p in ps]; r = []
    for i in range(len(ps) - 1):
        a, b, c, d = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]
        r += [((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2 for t in [k / n for k in range(n)]]
    return r + [ps[-1]]
media = [(.0, -.705, 1.500), (.26, -.675, 1.497), (.49, -.52, 1.485), (.60, -.24, 1.450), (.605, .10, 1.350), (.585, .42, 1.110), (.555, .64, .790), (.535, .735, .540)]
bar = curva_([(-x, y, z) for x, y, z in media[:0:-1]] + media); pesar(tubo('baranda', bar, .030, 'oro_c', False, 10), caja_)
for s in (1, -1):
    viga((s * .30, -.615, 1.09), (s * .31, -.655, 1.48), .040, .040, 'roble'); viga((s * .515, -.13, ZP), (s * .605, .115, 1.335), .050, .058, 'roble'); viga((s * .578, .040, 1.12), (s * .597, .092, 1.255), .058, .066, 'oro_c')
    # eje y rueda de seis radios
    EJE = lambda x: Matrix.Translation((x, .30, .475)) @ Matrix.Rotation(s * pi / 2, 4, 'Y'); w = hu('rueda_l' if s > 0 else 'rueda_r')
    pesar(torno('eje', [(0, 0), (.038, 0), (.038, .17), (.052, .175), (.052, .215), (0, .215)], 14, 'oro_c', EJE(s * .54)), caja_)
    M = EJE(s * .80); T_ = [(.405, -.028), (.411, -.034), (.462, -.034), (.473, -.026), (.475, 0), (.473, .026), (.462, .034), (.411, .034), (.405, .028), (.402, 0), (.405, -.028)]; pesar(torno('llanta', T_, 60, 'oro_c', M), w)
    for r in (.425, .450): pesar(torno('filete', [(r - .004, .033), (r, .038), (r + .004, .033)], 60, 'oro_c', M), w)
    for i in range(6): a = i * pi / 3 + pi / 6; d = V((cos(a), sen(a), 0)); pesar(tubo('radio', [M @ (d * r) for r in (.05, .16, .30, .41)], .024, 'roble', False, 10, [.027, .024, .023, .027]), w); pesar(tubo('casquillo', [M @ (d * r) for r in (.378, .395, .410)], .030, 'oro_c', False, 10), w)
    pesar(torno('cubo', [(0, -.075), (.060, -.075), (.068, -.066), (.068, -.045), (.086, -.036), (.090, 0), (.086, .036), (.068, .046), (.066, .062), (.058, .072), (.052, .092), (.036, .110), (.016, .119), (0, .120)], 26, 'oro_c', M), w)
viga((-.52, .30, .475), (.52, .30, .475), .070, .070, 'roble')

# --- lanza, yugo y riendas
yugo = lambda y: (lambda k: {'carro': 1 - k, 'yugo': k})(paso(-1.0, Y0 - .1, y)); LZ = curva_([(0, -.50, .435), (0, -.95, .455), (0, -1.50, .72), (0, -2.10, 1.22), (0, -2.55, 1.56), (0, Y0 - .30, 1.70)]); wl = lambda p: yugo(p.y)
pesar(tubo('lanza', LZ, .040, 'roble', False, 12, [mezcla(.046, .036, i / (len(LZ) - 1)) for i in range(len(LZ))]), wl)
def funda(i, perfil, mat): p = LZ[i]; pesar(torno('funda', perfil, 18, mat, mira(p, LZ[min(len(LZ) - 1, i + 1)] - LZ[max(0, i - 1)])), wl)
for i in (16, 26, 34, 44): [funda(i, [(.036, z - .012), (.052, z - .010), (.052, z + .010), (.036, z + .012)], 'oro_c') for z in (-.016, .016)]
funda(6, [(.044, -.20), (.078, -.19), (.082, -.17), (.082, -.15), (.074, -.14), (.074, -.02), (.044, -.02)], 'oro_c'); funda(8, [(.044, -.13), (.070, -.13), (.056, .13), (.044, .13)], 'esmalte'); funda(9, [(.044, .02), (.062, .03), (.062, .06), (.044, .07)], 'oro_c')
wy = hu('yugo'); YY = Y0 - .30; alza = lambda x: 1.775 - .085 * math.exp(-((abs(x) - X0) / .17) ** 2); YU = [V((x, YY, alza(x))) for x in [-.92 + 1.84 * i / 48 for i in range(49)]]
pesar(tubo('yugo', YU, .042, 'roble', False, 12), wy)
for s in (1, -1):
    tr = [V((s * x, YY, alza(x))) for x in [mezcla(X0 - .19, X0 + .19, i / 16) for i in range(17)]]; m_ = [p + V((0, 0, .012)) for p in tr]; pesar(tubo('almohadilla', m_, .046, 'cuero_s', False, 12, [.046 * (.80 + .20 * paso(0, .2, i / 16) * paso(0, .2, 1 - i / 16)) for i in range(17)]), wy)
    for a, b, r, mat in ((.79, .80, .052, 'oro_c'), (.80, .825, .049, 'esmalte'), (.825, .835, .052, 'oro_c'), (.835, .86, .049, 'esmalte'), (.86, .925, .054, 'oro_c')): pesar(torno('contera', [(0, 0), (r * .9, 0), (r, .003), (r, b - a - .003), (r * .9, b - a), (0, b - a)], 18, mat, Matrix.Translation((s * a, YY, alza(.86))) @ Matrix.Rotation(s * pi / 2, 4, 'Y')), wy)
    c = V((s * X0, YY, 1.70))
    for l in (1, -1): viga(c + V((l * .16, 0, .01)), c + V((l * .235, .02, -.14)), .010, .045, 'cuero_s', wy)  # correas a la cincha
    p = V((s * X0, YY - .045, 1.69)); disco(p, V((0, -1, 0)), .032, wy)
CJ_ = lambda u, v, mas=0: V(((u - .5) * .30, YY, 1.785)) + V((0, cos((v - .25) * 2 * pi) * .070, sen((v - .25) * 2 * pi) * .066)).normalized() * (.072 + mas)
pesar(torno('caja_y', [(0, -.150), (.070, -.150), (.082, -.146), (.082, -.118), (.070, -.112), (.070, .112), (.082, .118), (.082, .146), (.070, .150), (0, .150)], 26, 'oro_c', Matrix.Translation((0, YY, 1.785)) @ Matrix.Rotation(pi / 2, 4, 'Y')), wy)
pesar(rejilla('placa_y', lambda u, v: CJ_(mezcla(.14, .86, u), mezcla(.62, .88, v), .002), 14, 6, 'esmalte'), wy); sol_alado(lambda u, v, mas=0: CJ_(u, 1 - v, .003 + mas), (.5, .25), .30, .12, .024, wy, 2, 5, .10)
pesar(tubo('asa', curva_([(-.042, YY, 1.85), (-.042, YY, 1.915), (0, YY, 1.945), (.042, YY, 1.915), (.042, YY, 1.85)], 6), .012, 'oro_c', False, 8), wy)
MANO = V((.10, -.44, SUELO + 1.05))  # donde la pose de animar.py deja el puño izquierdo
for n, s in (('a', -1), ('b', 1)):
    for l in (1, -1):
        b = V((s * X0 + l * .085, Y0 - 1.36, 1.735)); q = V((s * X0 + l * .20, Y0 - .42, 1.80)); lado = V((s * .012, .012 * l, 0)); R1 = curva_([b, b.lerp(q, .5) - V((l * -.03, 0, .035)), q, q.lerp(MANO, .4) + V((0, 0, .03)), MANO + lado], 9)
        pesar(tubo('rienda', R1, .0095, 'cuero_s', False, 6), lambda p, n=n: {n + '_cabeza': (k := 1 - paso(Y0 - 1.30, Y0 - .55, p.y)), n + '_pecho': (1 - k) * (j := 1 - paso(Y0 - .35, -.9, p.y)), 'carro': (1 - k) * (1 - j)})
        for d in (1,): pesar(tubo('cabo', curva_([MANO + lado, MANO + lado + V((.02, .05, -.10)), MANO + lado + V((.03 * l, .06, -.30))], 6), .0095, 'cuero_s', False, 6), caja_)

bpy.data.objects.remove(molde)
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
