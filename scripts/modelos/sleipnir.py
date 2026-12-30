# Sleipnir, el caballo de ocho patas de Odín: tordo oscuro, de crin y cernejas blancas, con testera de hierro, pretal de discos, manta azul noche, piel de lobo y silla.
# Lo mueve aeronave.ts con el galope de galope.py. Avanza hacia -y. Odín va en «puesto», que está donde sus pies tocarían el suelo si montara a Rocinante (la postura «monta» de animar.py).
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(8)
from caballo import *
LARGO, REMOS, TALLA = .32, (('m', .43), ('p', -.12)), 1.10  # lo que se le estira el lomo, dónde van los remos de más y lo grande que es
moteado = random.Random(4); motas = [((s * moteado.uniform(.20, .30), moteado.uniform(-.5, 1.15), moteado.uniform(1.10, 1.62)), .018, moteado.uniform(.045, .075), (.36, .385, .42)) for s in (1, -1) for _ in range(15)]
material('capa_s', 'pelo', (.085, .095, .115), (.235, .255, .290), rugosidad=.55, baja=(.52, .88, (.022, .024, .030)), manchas=[*motas, ((0, -1.43, 1.68), .10, .24, (.030, .030, .034)), *[((s * .040, -1.458, 1.715), .009, .017, (.004, .003, .003)) for s in (1, -1)]])
material('melena_s', 'pelo', (.30, .32, .35), (.74, .77, .80), rugosidad=.55); material('casco_c', 'laca', (.030, .028, .028), (.105, .098, .092)); material('ojo_c', 'laca', (.004, .007, .012), (.018, .050, .085))
material('hierro_s', 'metal', (.13, .15, .19), (.42, .46, .53)); material('oro_c', 'metal', (.40, .22, .05), (.80, .52, .16)); material('cuero_s', 'cuero', (.022, .013, .010), (.085, .046, .028)); material('silla_s', 'cuero', (.050, .021, .011), (.155, .066, .031))
material('lana_s', 'tela', (.009, .018, .055), (.026, .055, .150)); material('lobo', 'pelo', (.085, .080, .076), (.31, .29, .27), rugosidad=.8)

H = {'s_' + k: (V(p), pa and 's_' + pa) for k, (p, pa) in huesos(LARGO, REMOS).items()}
o = esculpir('caballo', lambda P: caballo(P, LARGO, REMOS, .012), (-.40, -1.52, -.02), (.40, 1.02 + LARGO, 2.33), .0125, 'capa_s'); o.data.materials.append(MATS['casco_c'])
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, .088), plane_no=(0, 0, 1)); bm.to_mesh(o.data); bm.free()  # el corte limpio de la corona del casco
for c in o.data.polygons: c.material_index = int(c.center.z < .088)
sigue = musculos(tramos(LARGO, REMOS)); w = lambda p: sigue(p, 's'); hu = lambda k: lambda p: {'s_' + k: 1}; cab, cue = hu('cabeza'), hu('cuerpo'); pesar(o, w); arbol, fuera, anillo = ceñir(o); EJ = V((1, 0, 0))
for l in (1, -1): pesar(torno('ojo', [(.0245 * sen(pi * i / 8), -.0245 * cos(pi * i / 8)) for i in range(9)], 14, 'ojo_c', Matrix.Translation((l * (OJO[0] - .002), OJO[1], OJO[2]))), cab)
aro = lambda c, d, r, k, g=.007: pesar(tubo('aro', [mira(c, d) @ V((r * cos(a), r * sen(a), 0)) for a in [2 * pi * i / 18 for i in range(18)]], g, 'hierro_s', True, 6), k)
def trenzado(S, u0, u1, v, alto, n, mat, k, ancho=.013, m=.006):
    """Lazo nórdico: dos cordones que se cruzan una y otra vez."""
    for f in (0, 1): relieve('lazo', lambda u, x, mas=0: S(u, x, mas + .006 + .003 * f), [(mezcla(u0, u1, i / (n * 8)), v + alto * cos(pi * (i / 8 + f))) for i in range(n * 8 + 1)], ancho, mat, k, m)

# --- manta de lana con greca de lazos, sobre el lomo, y encima la piel de lobo
NA, NY, Y0, Y1 = 48, 20, -.30, .66; ang = lambda i: (i / NA * 2 - 1) * 1.98
LP = [[fuera(V((0, mezcla(Y0, Y1, j / NY), 1.25)), V((sen(ang(i)), 0, cos(ang(i)))), .014) for j in range(NY + 1)] for i in range(NA + 1)]
for _ in range(6): LP = [[(LP[max(0, i - 1)][j] + LP[min(NA, i + 1)][j] + LP[i][max(0, j - 1)] + LP[i][min(NY, j + 1)] + LP[i][j] * 2) / 6 if 0 < i < NA else LP[i][j] for j in range(NY + 1)] for i in range(NA + 1)]
LP = [[p + (p - V((0, p.y, 1.25))).normalized() * .012 for p in f] for f in LP]; LO = lisa(LP, lambda p: p - V((0, p.y, 1.25)), False)
manta = lambda u, v, m=0: LO(u, v, .003 + .005 * sen(9 * v + 5 * u) * abs(2 * u - 1) ** 2 + .014 * abs(2 * u - 1) ** 5 + m); o = rejilla('manta', manta, 60, 24, 'lana_s'); grosor(o, .008); pesar(o, cue)
for v in (.022, .165, .835, .978): relieve('greca', manta, [(i / 60, v) for i in range(61)], .016, 'oro_c', cue, .008)
for u in (.012, .988): relieve('greca', manta, [(u, i / 24) for i in range(25)], .018, 'oro_c', cue, .008)
for v in (.093, .907):
    for a, b in ((.02, .40), (.60, .98)): trenzado(manta, a, b, v, .040, 9, 'oro_c', cue)
def piel(u, v, m=0):  # contorno irregular, con las patas del lobo colgando a los lados
    t = 2 * u - 1; k = .74 + .10 * sen(v * 7 + 1) + .20 * math.exp(-((v - .16) / .10) ** 2) + .20 * math.exp(-((v - .86) / .10) ** 2); return LO(.5 + t * k * .5, mezcla(.20, .80, v) + .02 * sen(9 * t), .024 + m)
o = rejilla('piel', piel, 34, 18, 'lobo'); grosor(o, .012); pesar(o, cue)
def pelo(p, d, L, r=.008): pesar(tubo('mecha', [p, p + d * L * .5, p + d * L + V((0, 0, -.25 * L))], r, 'lobo', False, 4, [r, r * .8, r * .15]), cue)
for i in range(620):
    u, v = random.random(), random.random(); borde = i < 250
    if borde: u, v = random.choice(((random.choice((.0, 1.)), v), (u, random.choice((.0, 1.)))))
    p = piel(u, v, .002)
    if -.02 < p.y < .50 and p.z > 1.14: continue  # bajo la silla no asoma
    n = (piel(u, v, .02) - p).normalized(); hacia = V((0, 1, -.15)) if not borde else (p - piel(.5, .5)).normalized() + V((0, .4, -.3)); pelo(p, (hacia.normalized() + n * .62).normalized(), random.uniform(.060, .105))
# --- silla: baja, con dos arzones altos de madera forrada y chapa de oro, y estribos de hierro
YS0, YS1, ZS = .02, .47, 1.655; S_ = lambda t, y: LO(.5 + t * .20, (y - Y0) / (Y1 - Y0), .030)
def asiento(u, v, m=0): t = 2 * u - 1; y = mezcla(YS0, YS1, v); p = S_(t, y); return p + V((0, 0, m + (.020 + .075 * paso(.30, 0, v) + .085 * paso(.68, 1, v)) * (1 - abs(t) ** 2.6)))
o = rejilla('asiento', asiento, 26, 22, 'silla_s'); grosor(o, .014); pesar(o, cue)
for v, alto in ((0, .115), (1, .135)):
    arz = lambda a, r, m=0, v=v: (lambda p: V((p.x * 1.02, p.y + (-.018 if v < .5 else .018) + m, p.z + r)))(asiento(a, v)); A = [i / 28 for i in range(29)]
    f = lambda u, q, v=v, alto=alto: arz(mezcla(.02, .98, u), alto * sen(pi * mezcla(.06, .94, u)) ** .7 * q - .03 * (1 - q)); o = rejilla('arzon', f, 28, 5, 'silla_s'); grosor(o, .026); pesar(o, cue)
    pesar(tubo('canto', [f(i / 28, 1) + V((0, .012 if v < .5 else -.012, 0)) for i in range(29)], .017, 'oro_c', False, 8), cue)
    p = f(.5, .5); disco(p + V((0, -.004 if v < .5 else .030, 0)), V((0, -1 if v < .5 else 1, 0)), .038, cue)
for s in (1, -1):
    lado = lambda y, z, m=0, s=s: LO(.5 + s * min(1.95, math.atan2(.36, z - 1.25)) / 3.96, (y - Y0) / (Y1 - Y0), m)
    def faldon(u, v, k=0): t = 2 * u - 1; r = .17 * (max(0, 1 - max(0, (v - .6) / .4) ** 2.4) ** .5 if v > .6 else 1); return lado(.22 + t * max(r, .004), mezcla(1.56, 1.13, v), .036 + k)
    o = rejilla('faldon', faldon, 18, 22, 'silla_s'); grosor(o, .008); pesar(o, cue); pesar(tubo('faldon_r', [faldon(0, i / 22, .008) for i in range(23)] + [faldon(1, 1 - i / 22, .008) for i in range(23)], .006, 'oro_c', False, 6), cue)
    ES = V((s * .425, -.03, 1.135)); ac = [lado(.12, 1.50, .046), lado(.08, 1.40, .048), lado(.04, 1.31, .046), V((s * .420, -.01, 1.22)), ES]
    def tramo(ps, t): x = max(0, min(.9999, t)) * (len(ps) - 1); return ps[int(x)].lerp(ps[int(x) + 1], x % 1)
    pesar(rejilla('accion', lambda u, v: tramo(ac, v) + V((0, (u - .5) * .036, 0)), 2, 14, 'cuero_s'), cue); grosor(piezas[-1], .007)
    pesar(tubo('estribo', [ES + V((0, y, z)) for y, z in ((0, .012), (-.022, 0), (-.045, -.04), (-.066, -.11), (-.070, -.150), (-.055, -.160), (0, -.160), (.055, -.160), (.070, -.150), (.066, -.11), (.045, -.04), (.022, 0))], .010, 'hierro_s', True, 8), cue)
    pesar(rejilla('piso', lambda u, v: ES + V(((v - .5) * .060, (u - .5) * .125, -.155)), 6, 3, 'hierro_s'), cue); grosor(piezas[-1], .009)

# --- pretal y baticola de cuero con discos de hierro, y la cincha
def correa(S, camino, ancho, k, discos=(), r=.04, cierra=False):
    relieve('correa', S, camino, ancho, 'cuero_s', k, .012, cierra)
    for u, v in discos: p = S(u, v, .012); disco(p, S(u, v, .04) - p, r, k, 'hierro_s'); pesar(torno('boton', [(0, .012), (.35 * r, .008), (.42 * r, 0)], 12, 'oro_c', mira(p + (S(u, v, .04) - p).normalized() * .26 * r, S(u, v, .04) - p)), k)
y = V((0, -.86, -.50)).normalized(); e = V((0, -.50, .86)).normalized(); PE = anillo(V((0, -.36, 1.36)), EJ, y, e, .13, .010)
correa(PE, [((i / 72) % 1, .5) for i in range(-24, 25)], .085, w, [(x % 1, .5) for x in (-.27, -.18, -.09, 0, .09, .18, .27)], .046)
for v in (.12, .88): relieve('correa_o', PE, [((i / 72) % 1, v) for i in range(-24, 25)], .012, 'oro_c', w, .012)
for i in range(-9, 10):  # colgantes del pretal
    p = PE((i / 40) % 1, .10, .014); pesar(torno('colgante', [(0, -.050), (.009, -.044), (.012, -.030), (.006, -.010), (.003, .004), (0, .005)], 8, 'hierro_s', Matrix.Translation(p + V((0, 0, -.018)))), w)
CI = anillo(V((0, .12, 1.25)), EJ, V((0, 0, 1)), V((0, 1, 0)), .07, .016); correa(CI, [(i / 72, .5) for i in range(20, 53)], .062, w)
y = V((0, .97, -.10)).normalized(); e = V((0, .10, .97)).normalized(); BA = anillo(V((0, LARGO + .42, 1.42)), EJ, y, e, .10, .010); correa(BA, [((i / 72) % 1, .5) for i in range(-25, 26)], .055, w, [(x % 1, .5) for x in (-.28, -.20, .20, .28)], .036)
# --- cabezada y testera: una sola superficie recorre la cara de la nuca al hocico
o_, f_ = V((0, -1.075, 2.075)), V((0, -1.385, 1.715)); L = f_ - o_; e_ = L.normalized(); fr = V((0, L.z, -L.y)).normalized(); fr = fr if fr.y < 0 else -fr; nv = 14
CA = lisa([[fuera(o_ + L * j / nv, fr * cos(2 * pi * i / 40) + EJ * sen(2 * pi * i / 40), .006, .30) for j in range(nv + 1)] for i in range(40)], lambda p: p - o_ - e_ * (p - o_).dot(e_))
relieve('muserola', CA, vuelta(.70, 40), .034, 'cuero_s', cab, .009, True); relieve('ahogadero', CA, [(mezcla(.33, .67, i / 22), .04 + .30 * sen(pi * i / 22)) for i in range(23)], .024, 'cuero_s', cab, .008)
def testera(u, v, m=0): t = 2 * u - 1; an = mezcla(.150, .085, paso(0, .55, v)) + .050 * math.exp(-((v - .10) / .10) ** 2); return CA(t * an * (1 - .55 * paso(.80, 1, v)), mezcla(-.02, .86, v), .010 + .012 * (1 - abs(t)) ** .8 + m)
o = rejilla('testera', testera, 16, 30, 'hierro_s'); grosor(o, .006); pesar(o, cab)
borde = [(0.02, i / 26) for i in range(27)] + [(x / 6, .985) for x in range(1, 6)] + [(.98, 1 - i / 26) for i in range(27)]; pesar(tubo('testera_o', [testera(u, v, .003) for u, v in borde], .0075, 'oro_c', False, 7), cab)
for r in ([(.5, .22), (.5, .74)], [(.5, .30), (.22, .40)], [(.5, .30), (.78, .40)], [(.5, .42), (.24, .52)], [(.5, .42), (.76, .52)]): relieve("runa", testera, r, .010, "oro_c", cab, .006)  # la runa de Odín
p = testera(.5, .10, .002); disco(p, testera(.5, .10, .03) - p, .044, cab)
BO = {}
for s in (1, -1):
    relieve('carrillera', CA, [(.5 - s * mezcla(.17, .25, i / 14), mezcla(.03, .92, i / 14)) for i in range(15)], .026, 'cuero_s', cab, .009)
    for u, v, r in ((.5 - s * .17, .03, .032), (.5 - s * .225, .70, .026)): p = CA(u, v, .008); disco(p, CA(u, v, .03) - p, r, cab, 'hierro_s')
    p = CA(.5 - s * .25, .92, .014); aro(p, EJ, .032, cab); BO[s] = p
# riendas: del bocado a la mano izquierda de Odín, que va sobre el arzón
MANO = V((.10, -.26, 1.90))
for s in (1, -1):
    R1 = [BO[s], V((s * .15, -1.12, 1.62)), V((s * .19, -.86, 1.66)), V((s * .16, -.55, 1.80)), MANO + V((s * .012, 0, 0))]
    def rn(t): x = t * 4; i = min(3, int(x)); a, b, c, d = R1[max(0, i - 1)], R1[i], R1[i + 1], R1[min(4, i + 2)]; q = x - i; return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
    pesar(tubo('rienda', [rn(i / 30) for i in range(31)], .010, 'cuero_s', False, 6), lambda p: (lambda k, j: {'s_cabeza': k, 's_nuca': (1 - k) * j, 's_cuerpo': (1 - k) * (1 - j)})(paso(-.98, -1.30, p.y), paso(-.35, -.85, p.y)))

# --- crin, flequillo, cola y cernejas
azar = random.Random(11)
def mechon(o, v0, v1, largo, r, peso, k=9, rizo=.010):
    p = [o]; fa = azar.uniform(0, 6.28)
    for i in range(k): p.append(p[-1] + v0.lerp(v1, min(1, i / 5)).normalized() * largo / k + V((sen(fa + i * 1.1), cos(fa * 1.7 + i * .9), .5 * sen(fa + i * 1.4))) * rizo)
    pesar(tubo('mechon', p, r, 'melena_s', False, 5, [r * max(.08, sen(pi * (.24 + .76 * i / k)) ** .8) for i in range(k + 1)]), peso)
cr = [V(p) for p in ((0, -1.045, 2.165), (0, -.92, 2.140), (0, -.76, 1.985), (0, -.60, 1.830), (0, -.45, 1.715), (0, -.34, 1.650))]
for i in range(110):
    t = i / 109 * 4.999; j = int(t); c = cr[j].lerp(cr[j + 1], t - j); s = 1 if i % 2 else -1; q = arbol.ray_cast(c + V((0, 0, .3)), V((0, 0, -1)))[0] or c; k = w(q)
    mechon(q + V((s * azar.uniform(0, .022), 0, -.012)), V((s * .55, .45, .95)), V((s * azar.uniform(.20, .50), azar.uniform(.8, 1.4), -.75)), azar.uniform(.36, .56), azar.uniform(.019, .029), lambda p, k=k, q=q, b=f's_crin{1 + (t < 2.4)}_{"l" if s > 0 else "r"}': {**{h: x * (1 - f) for h, x in k.items()}, b: sum(k.values()) * f} if (f := paso(.03, .22, (p - q).length)) else k)
for i in range(9): mechon(V((azar.uniform(-.03, .03), -1.055, 2.150)), V((0, -.5, .9)), V((azar.uniform(-.5, .5), .6, .1)), azar.uniform(.12, .18), .016, cab, 6, .006)  # el flequillo vuela hacia atrás y deja ver la testera
def cola(p): h = 1.60 - p.z + max(0, p.y - .95 - LARGO) * .4; b = paso(.18, .38, h); c = paso(.45, .72, h); return {'s_cola1': 1 - b, 's_cola2': b * (1 - c), 's_cola3': b * c}
for i in range(52):
    a = azar.uniform(0, 2 * pi); r = azar.uniform(.2, 1) ** .5; mechon(V((.036 * r * cos(a), .845 + LARGO + .02 * r * sen(a), 1.575 + .03 * r * sen(a))), V((.10 * cos(a), 1, .28)), V((.18 * cos(a) * r, .20 + .18 * sen(a), -1)), azar.uniform(.90, 1.25), azar.uniform(.026, .036), cola, 10, .014)
for n in [n for n in H if '_casco' in n]:  # cernejas: el pelo largo que tapa el menudillo
    c = H[n][0]
    for i in range(13): a = 2 * pi * i / 13 + azar.uniform(-.2, .2); d = V((sen(a), cos(a), 0)); mechon(c + d * .036 + V((0, 0, .055)), d * .35 + V((0, 0, -1)), d * .75 + V((0, .15, -1)), azar.uniform(.11, .17) * (1.15 if d.y > 0 else .85), .015, hu(n[2:]), 5, .004)

# --- todo a su talla, y los huesos
H['puesto'] = (V((0, .19, .12)), 's_cuerpo')
rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for k, (p, pa) in H.items(): b = rig.data.edit_bones.new(k); b.head = p * TALLA; b.tail = b.head + (V((0, 0, .12)) if k == 'puesto' else V((0, -.12, 0))); b.parent = rig.data.edit_bones[pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in piezas: o.data.transform(Matrix.Scale(TALLA, 4)); o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
