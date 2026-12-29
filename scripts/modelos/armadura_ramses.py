# Viste a Ramsés II según las vistas de Diego: nemes de franjas con la cobra, collar ancho, manto azul de un hombro, faldellín plisado y brazales de oro. Lleva el arco de su retrato y la espada curva de la carga. Todo es geometría propia.
from ropero import *
O_ = 'oro_c'; material('oro_c', 'metal', (.55, .27, .050), (.90, .56, .145)); material('esmalte', 'laca', (.008, .022, .105), (.020, .055, .27)); material('lapis', 'tela', (.008, .020, .120), (.022, .055, .285)); material('galon', 'tela', (.46, .23, .045), (.82, .50, .13))
material('lino', 'tela', (.46, .39, .30), (.76, .69, .57)); material('cuero_s', 'cuero', (.034, .015, .008), (.105, .046, .023)); material('ebano', 'madera', (.018, .010, .007), (.060, .032, .020)); material('puno', 'cuero', (.040, .016, .008), (.13, .055, .026)); material('gema', 'laca', (.20, .008, .006), (.45, .02, .014))
material('astil', 'madera', (.060, .026, .013), (.17, .078, .040)); material('vane', 'tela', (.50, .43, .33), (.80, .73, .61)); material('bronce_f', 'metal', (.30, .17, .05), (.58, .37, .13))
ACABADO['piel'] = dict(valor=.64, sat=1.05, tinte=(1., .80, .60), rug=(.50, .66), surcos=.5); ACABADO['cejas'] = (.08, .06, .055)

# --- nemes: franjas azules y de oro que salen en abanico de las sienes por la coronilla y bajan rectas hasta los hombros
ZF, ZP_ = ZO + .058, ZH + .058; YC = CR.y + .004; RX, RY = CX + .017, CY + .024; ZT_ = CR.z + CZ + .018
NG, NB, NA_ = 96, 30, 40  # de lado a lado; filas bajo la frente; filas del abanico
def bajo_(g_, t):  # t: 0 en la frente y 1 en el hombro. g_: 0 y 1 son los dos cantos de la cara
    z = mezcla(ZF, ZP_, t); rx = mezcla(RX, .206, t ** 1.15); ry = mezcla(RY, .158, t); yc = YC + .016 * paso(.3, 1, t)
    g0 = mezcla(mezcla(66, 72, paso(0, .22, t)), math.degrees(math.asin(.094 / .206)), paso(.30, .80, t)); a = math.radians(mezcla(g0, 360 - g0, g_)); k = 1 / (abs(math.sin(a)) ** 2.6 + abs(math.cos(a)) ** 2.6) ** (1 / 2.6); k = mezcla(1, k, paso(.2, .8, t)); return V((rx * k * math.sin(a), yc - ry * k * math.cos(a), z))
YP = bajo_(0, 0).y
def abanico_(g_, f):  # f: 0 mira hacia atrás y 1 llega a la frente
    ph = math.radians(168) * f; a = math.radians(mezcla(90, -90, g_)); d = V((math.sin(a), math.cos(a) * math.cos(ph), math.cos(a) * math.sin(ph))); o = V((0, YP - YC, 0)); A, B, C_ = RX, RY, ZT_ - ZF
    e = lambda v: V((v.x / A, v.y / B, v.z / C_)); p, q = e(o), e(d); b = p.dot(q); c = p.dot(p) - 1; s = (-b + math.sqrt(max(0, b * b - q.dot(q) * c))) / q.dot(q); return V((0, YC, ZF)) + o + d * s
NEM = [[abanico_(i / NG, 1 - j / NA_) if j < NA_ else bajo_(i / NG, (j - NA_) / NB) for j in range(NA_ + NB + 1)] for i in range(NG + 1)]
for _ in range(4): NEM = [[(NEM[i][max(0, j - 1)] + NEM[i][j] * 2 + NEM[i][min(NA_ + NB, j + 1)]) / 4 for j in range(NA_ + NB + 1)] for i in range(NG + 1)]
nemes = lisa(NEM, lambda p: V((p.x, p.y - YC, max(0, p.z - ZF))), False); VF = NA_ / (NA_ + NB)
cae = lambda p: {'head': (k := paso(ZH + .05, ZO - .04, p.z)), 'spine_03': 1 - k}
chapa('nemes', nemes, 'esmalte', cae, 96, 70, 0, 0, 1, False, .006)
def franja(v0, v1): S = lambda u, v, mas=0: nemes(u, mezcla(v0, v1, v), mas + .0042 * min(1, 5 * v, 5 - 5 * v)); chapa('franja', S, O_, cae, 96, 5, .0006, 0, 1, False, .003)
for i in range(6): c = VF * (i + .62) / 6; franja(c - .026, c + .026)
for i in range(5): c = mezcla(VF, 1, (i + .60) / 5); franja(c - .020, min(1, c + .020))
for u in (.004, .996): relieve('nemes_b', nemes, [(u, mezcla(VF * .98, .998, i / 30)) for i in range(31)], .013, O_, cae, .010)
relieve('nemes_p', nemes, [(i / 72, .994) for i in range(73)], .014, O_, cae, .009)
def frente_(u, v, mas=0):  # diadema de oro de sien a sien
    a = (u - .5) * math.radians(150); z = ZF + .006 + (.5 - v) * .026; return V(((RX + .006 + mas) * math.sin(a), YC - (RY + .006 + mas) * math.cos(a), z))
chapa('frontal', frente_, O_, cabeza, 64, 4, .002, 0, 1, False, .006)
for v in (.05, .95): relieve('frontal_c', frente_, [(i / 64, v) for i in range(65)], .006, O_, cabeza, .006)
fr = frente_(.5, .3, .004)  # cobra erguida: cuello, capucha abierta y cabeza
CO = [fr + V(p) for p in ((0, .004, -.012), (0, -.010, .004), (0, -.020, .020), (0, -.019, .040), (0, -.014, .058), (0, -.018, .073), (0, -.034, .078), (0, -.050, .073))]
CO = [CO[i].lerp(CO[i + 1], t / 4) for i in range(7) for t in range(4)] + [CO[-1]]; pesar(tubo('cobra', CO, .008, O_, False, 10, [.0095 + .004 * math.exp(-((i - 24) / 3) ** 2) - .005 * paso(25, 28, i) for i in range(29)]), cabeza)
o = rejilla('capucha', lambda u, v: fr + V((.030 * math.sin(math.pi * v) ** .7 * (u * 2 - 1), -.022 + .010 * (u * 2 - 1) ** 2 + .006 * v, .008 + .060 * v)), 10, 12, O_); grosor(o, .005); pesar(o, cabeza)
for s in (1, -1): esfera('cobra_o', CO[26] + V((s * .0085, -.001, .004)), .0032, 'gema', cabeza)
pesar(tubo('cobra_c', [V((0, *p)) for p in ((fr.y + .004, ZF + .034), (fr.y + .022, ZF + .064), (fr.y + .050, ZT_ + .002), (fr.y + .085, ZT_ + .006))], .008, O_, False, 8, [.010, .009, .008, .004]), cabeza)

# --- manto azul: un paño cruza el pecho desde el hombro izquierdo y la capa cae por la espalda, algo corrida hacia ese lado
hz_ = ZH + .050
AT = lambda x, z: (x, .16, z); DE = lambda x, z: (x, -.19, z)
pano = tira([(AT(.060, 1.300), AT(.200, 1.290)), (AT(.074, 1.420), AT(.186, 1.400)), ((.100, .06, hz_), (.196, .06, hz_ - .015)), ((.104, -.05, hz_ + .004), (.202, -.05, hz_ - .018)), (DE(.092, 1.470), (.196, -.13, 1.440)), (DE(.066, 1.370), (.186, -.12, 1.345)), (DE(.040, 1.270), (.180, -.07, 1.255)), (DE(.020, 1.180), (.176, -.06, 1.165)), (DE(.012, 1.110), (.174, -.06, 1.110))], [], .006, 26, 64)
def pliegues(u, v, mas=0):
    if u < .01: q_, n_ = arbol.find_nearest(pano(.07, v, 0))[:2]; return q_ - n_ * .004  # el canto se remete hasta la piel: si no, se ve el hueco negro de debajo
    return pano(u, v, mas + (.008 * abs(math.sin(math.pi * (u * 3.6 + .3 * math.sin(v * 7)))) ** .8 + .003) * paso(.05, .20, u) * paso(0, .05, 1 - u))
chapa('pano', pliegues, 'lapis', lambda p: rigido(p) if p.z < ZH - .06 else pesos_cuerpo(p), 40, 80, .002, cierra=False, g=.005)
relieve('pano_g', pliegues, recta((.022, .01), (.022, .99), 70), .020, 'galon', lambda p: rigido(p) if p.z < ZH - .06 else pesos_cuerpo(p), .006)

# --- faldellín plisado, delantal azul en punta y, sobre la cadera izquierda, la vuelta del manto
ZF_ = .600; NP = 34; NU = NP * 6; PIERNA = [[0.] * 72 for _ in range(12)]
for j in range(12):  # lo que sobresalen los muslos a cada altura, para que la tela caiga por fuera
    z = mezcla(1.03, ZF_, j / 11); r = [min(.235, radio(2 * math.pi * i / 72, z, 0)) for i in range(72)]; r = [max(r[(i + k) % 72] for k in (-1, 0, 1)) for i in range(72)]; PIERNA[j] = [max(PIERNA[j - 1][i] if j else 0, sum(r[(i + k) % 72] for k in range(-3, 4)) / 7) for i in range(72)]
def muslo(a, v): x, y = a / (2 * math.pi) * 72 % 72, max(0, min(.999, v)) * 11; i, j = int(x), int(y); f = lambda j: mezcla(PIERNA[j][i], PIERNA[j][(i + 1) % 72], x - i); return mezcla(f(j), f(j + 1), y - j)
def falda(u, v, mas=0, pl=1):
    a = 2 * math.pi * u; z = mezcla(1.100, ZF_, v); r0 = talle(a, max(z, ZC)) + .012; r1 = 1 / math.hypot(math.sin(a) / .238, math.cos(a) / (.180 if math.cos(a) > 0 else .180)); r = max(mezcla(r0, max(r0 + .010, r1), v ** .85), (muslo(a, (1.03 - z) / (1.03 - ZF_)) + .004) * paso(.15, .5, v))
    f = (u * NP) % 1; return cen(a, r + pl * (.004 + .013 * v ** .7) * ((f / .80 if f < .80 else (1 - f) / .20) - .45) + (1 - pl) * .006 + mas, z)
chapa('faldellin', falda, 'lino', tronco, NU, 16, g=.005)
lisa_ = lambda u, v, mas=0: falda(u % 1, v, mas, 0)
def delantal(u, v, mas=0): w = mezcla(.030, .046, v); return lisa_((u - .5) * 2 * w, v * (1.10 + .10 * (1 - abs(u * 2 - 1)) * paso(.8, 1, v)), .016 + .006 * v + mas)
chapa('delantal', delantal, 'lapis', tronco, 12, 28, .004, 0, 1, False, .006)
relieve('delantal_g', delantal, [(.06, i / 24) for i in range(25)] + [(.06 + .88 * i / 10, .985) for i in range(1, 10)] + [(.94, 1 - i / 24) for i in range(25)], .015, 'galon', tronco, .0065)
corte = lambda g: .06 + .74 * paso(0, 1, g) ** .8  # la vuelta baja hacia atrás en diagonal
def vuelta_(u, v, mas=0): g = u; return lisa_(mezcla(.045, .36, g), corte(g) * v, .012 + .010 * abs(math.sin(math.pi * v * 3.2 + g * 2)) * min(1, v * 6) + mas)
chapa('vuelta', vuelta_, 'lapis', tronco, 50, 24, .004, 0, 1, False, .005); relieve('vuelta_g', vuelta_, [(i / 50, .97) for i in range(51)], .018, 'galon', tronco, .007)

# --- cinturón azul entre dos cantos de oro, con el sol alado por hebilla
ZA, ZB_ = 1.160, 1.068
cinto = lambda u, v, mas=0: cen(2 * math.pi * u, max(talle(2 * math.pi * u, z := mezcla(ZA, ZB_, v)), talle(2 * math.pi * u, ZA)) + .024 + .016 * paso(.55, .75, u) * 0 + mas, z); chapa('cinto', cinto, 'esmalte', tronco, 72, 6)
for v in (.10, .90): relieve('cinto_r', cinto, vuelta(v), .022, O_, tronco, .010, True)
hebilla = lambda u, v, mas=0: cinto(u, v, .010 + mas); sol_alado(hebilla, (0, .42), .062, .55, .030, tronco, 2, 5, 1.05)

# --- collar ancho, brazales acanalados y sandalias con tobillera
usej_, hombros = usej_placas(O_, 'esmalte', .222, .066)
for l in 'lr':
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .30, .95, .005, lambda t: .013 * (1 - t) ** 2); chapa('brazal', S, O_, w, 40, 14)
    for v, an in ((.04, .020), (.20, .010), (.80, .010), (.95, .022)): relieve('brazal_r', S, vuelta(v, 40), an, O_, w, .009, True)
    for i in range(16): relieve('brazal_n', S, recta((i / 16, .24), (i / 16, .76), 6), lambda t: .0085 - .002 * t, O_, w, .0045)
    sandalia(l, 'cuero_s', False); pie = empeine(l)
    for a, b in ((.08, .40), (.16, .52), (.55, .74)): relieve('correa_d', pie, [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)], .019, 'cuero_s' if a < .5 else O_, pesos_cuerpo, .007)
    relieve('correa_c', pie, recta((.5, .36), (.5, 1), 14), .014, 'cuero_s', pesos_cuerpo, .008); w = lambda p, l=l: {'calf_' + l: 1}; T_ = cana(l, 'calf', 'foot', .74, .93, .005); chapa('tobillera', T_, O_, w, 40, 6)
    for v in (.08, .5, .92): relieve('tobillera_r', T_, vuelta(v, 40), .013, O_, w, .008, True)

# --- capa por detrás, con orla de oro: deja libre el costado derecho
superficie_usej = superficie('usej')[0]; capa([arbol], lambda a: talle(a, ZC) + .04, ZH - 1.53, 1.0, .015, 'lapis', 3, .30)
man = bpy.data.objects['capa']; man.data.materials.append(sastre.MATS['galon'])
for i, p in enumerate(man.data.polygons): p.material_index = int(min(i // 34, 89 - i // 34) < 3 or i % 34 >= 33)
bm = bmesh.new(); bm.from_mesh(man.data); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len({f.material_index for f in e.link_faces}) > 1]); bm.to_mesh(man.data); bm.free()
for v in man.data.vertices:  # sale de debajo del collar, y arriba se mueve con los hombros
    k = paso(ZH - .12, ZH - .01, v.co.z); v.co.x += .030 * paso(ZH, ZT, v.co.z); v.co.z += .05 * k
    h = [(c[0].y, dz) for dz in (0, .02, .04, .06, .08) if (c := superficie_usej.ray_cast(V((v.co.x, .7, v.co.z + dz)), V((0, -1, 0))))[0] and c[0].y > 0]
    if h: v.co.y = min(v.co.y, *[y - .016 + dz * .35 for y, dz in h])
    if v.co.z > ZH - .25: v.co = fuera_piel(v.co, .015)
    if k:
        for b, w in {**{'spine_03': 0}, **pesos_cuerpo(v.co)}.items(): (man.vertex_groups.get(b) or man.vertex_groups.new(name=b)).add([v.index], w * k + (1 - k) * (b == 'spine_03'), 'REPLACE')

# --- arco de ébano y oro; el carcaj cuelga de la cadera derecha. Los dos tienen huesos propios: en la carga los guarda
arco_egipcio(O_, 'ebano', 'puno', 'arco')
cj = lambda p: {'carcaj': 1}; QB = V((-.215, .125, .720)); d = V((-.06, .10, 1)).normalized(); LQ = .42; Q_ = mira(QB, d); sc['carcaj'] = [*QB, *d]
tubo_ = lambda u, v, mas=0: Q_ @ V(((mezcla(.034, .048, v) + mas) * math.cos(2 * math.pi * u), (mezcla(.030, .042, v) + mas) * math.sin(2 * math.pi * u), LQ * v)); chapa('carcaj', tubo_, 'esmalte', cj, 28, 14, .004)
pesar(torno('carcaj_f', [(0, -.026), (.018, -.024), (.032, -.012), (.040, 0), (.040, .012)], 28, O_, Q_), cj); pesar(torno('carcaj_h', [(0, LQ * .80), (.043, LQ * .80), (.045, LQ * .99)], 28, 'cuero_s', Q_), cj)
for v, an in ((.99, .020), (.90, .010), (.55, .012), (.10, .020)): relieve('carcaj_r', tubo_, vuelta(v, 32), an, O_, cj, .012, True)
for i in range(6): relieve('carcaj_n', tubo_, recta((i / 6, .12), (i / 6, .54), 8), .007, O_, cj, .009)
for i, (x, y) in enumerate(((.024, .004), (.010, .022), (-.014, .020), (-.025, -.006), (.006, -.022))): a, b = V((x * .3, y * .3, 0)), V((x * 1.6, y * 1.6, LQ + .155 + .016 * math.sin(i * 2.4))); flecha_egipcia(Q_ @ mira(b, b - a) @ Matrix.Rotation(.5 * math.sin(i * 2), 4, 'Z') @ Matrix.Scale(.85, 4), cj)
fl = lambda p: {'flecha': 1}; M = Q_ @ Matrix.Translation((0, 0, LQ + .165)); flecha_egipcia(M, fl)
pesar(torno('punta', [(.0052, -.655), (.0085, -.660), (.0085, -.675), (.005, -.680)], 8, 'bronce_f', M), fl); o = rejilla('punta_h', lambda u, v: M @ V((.021 * (1 - v) ** .6 * min(1, .3 + v * 5) * math.cos(2 * math.pi * u), .0055 * (1 - v) ** .5 * math.sin(2 * math.pi * u), -.672 - .095 * v)), 8, 9, 'bronce_f', True); pesar(o, fl); sc['flecha'] = [*M.translation, *d]

# --- espada curva de la carga: puño de madera con pomo de oro y hoja que se arquea, ancha antes de la punta
q = agarre('r'); esp = lambda p: {'arma': 1}
pesar(torno('esp_m', [(0, -.075), (.0155, -.073), (.0165, -.02), (.0150, .03), (.0170, .072), (0, .074)], 14, 'astil', q), esp); pesar(torno('esp_p', [(0, -.122), (.017, -.118), (.026, -.100), (.022, -.082), (.0165, -.074), (0, -.072)], 18, O_, q), esp)
pesar(torno('esp_g', [(0, .066), (.021, .068), (.024, .078), (.018, .086), (.0165, .100), (0, .104)], 18, O_, q), esp); o = bloque('esp_c', O_, q @ Matrix.Translation((0, 0, .080)), (.100, .022, .018), esp, .006)
def eje_h(v): return V((-.050 * math.sin(math.pi * v * .9) + .235 * v ** 2.6, 0, .098 + .455 * v - .10 * v ** 3))
def hoja(u, v):
    t = (eje_h(min(1, v + .01)) - eje_h(max(0, v - .01))).normalized(); l = V((t.z, 0, -t.x)); w = (.021 + .022 * paso(.05, .58, v)) * (1 - paso(.60, 1, v) ** 1.6 * .97); a = 2 * math.pi * u; return q @ (eje_h(v) + l * w * math.cos(a) + V((0, .0062 * math.sin(a) * (1 - .5 * v), 0)))
pesar(rejilla('esp_h', hoja, 16, 44, O_, True), esp)
pesar(rejilla('esp_n', lambda u, v: q @ (eje_h(.03 + .80 * v) + V((.0035 * math.cos(2 * math.pi * u), .0085 * math.sin(2 * math.pi * u) * (1 - .4 * v), 0))), 8, 30, O_, True), esp)

quitar(cuerpo, lambda p: ZF_ + .09 < p.z < 1.09 and por_brazo(p) < .02 or p.z > ZO + .070)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
