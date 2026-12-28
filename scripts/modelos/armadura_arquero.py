# Viste al Arquero egipcio según las vistas de Diego: melena negra con diadema alada, collar ancho, banda de lino cruzada, faldellín plisado, arco de bandas de oro y carcaj a la espalda. Todo es geometría propia.
from ropero import *
O_ = 'oro_c'; material('oro_c', 'metal', (.55, .26, .048), (.90, .55, .145)); material('esmalte', 'laca', (.005, .011, .045), (.014, .032, .125)); material('lino', 'tela', (.42, .33, .25), (.68, .57, .45))
material('cuero_s', 'cuero', (.034, .015, .008), (.105, .046, .023)); material('cuero_q', 'cuero', (.050, .013, .007), (.15, .042, .021)); material('hilo', 'cuero', (.22, .12, .055), (.42, .25, .12)); material('puno', 'cuero', (.010, .010, .012), (.040, .038, .042))
material('astil', 'madera', (.060, .026, .013), (.17, .078, .040)); material('vane', 'tela', (.50, .43, .33), (.80, .73, .61)); material('bronce_f', 'metal', (.30, .17, .05), (.58, .37, .13))
ACABADO['piel'] = dict(valor=.56, sat=1.05, tinte=(.98, .78, .57), rug=(.50, .66), surcos=.5); ACABADO['cejas'] = (.10, .08, .07)
espalda = lambda p: {'spine_03': 1}

# --- banda de lino: del hombro izquierdo a la cadera derecha, por delante y por detrás. Cada fila da el canto de arriba y el de abajo
def tira(filas, sups, sep, nu, nv, vueltas=10):
    """Paño que ciñe el cuerpo entre dos cantos, dados con unos pocos puntos."""
    def linea(k, t): x = t * (len(filas) - 1); i = min(len(filas) - 2, int(x)); f = x - i; p = [V(filas[max(0, min(len(filas) - 1, i + j))][k]) for j in (-1, 0, 1, 2)]; return (p[1] * 2 + (p[2] - p[0]) * f + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * f * f + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * f ** 3) / 2
    P = [[linea(0, j / nv).lerp(linea(1, j / nv), i / nu) for j in range(nv + 1)] for i in range(nu + 1)]
    def fuera(p, pega=False):  # lo que más sobresalga ahí, piel u otra prenda
        q, n = arbol.find_nearest(p)[:2]; d = sep + max([0, *[(k[0] - q).dot(n) for t in sups if (k := t.ray_cast(q + n * .07, -n, .07))[0]]]); return q + n * (d if pega else max(d, (p - q).dot(n)))
    P = [[fuera(p, True) for p in f] for f in P]
    for _ in range(vueltas): P = [[fuera((P[i][max(0, j - 1)] + P[i][min(nv, j + 1)] + P[i][j]) / 3) for j in range(nv + 1)] for i in range(nu + 1)]
    for _ in range(3): P = [[(P[i][max(0, j - 1)] + P[i][j] * 2 + P[i][min(nv, j + 1)]) / 4 for j in range(nv + 1)] for i in range(nu + 1)]
    return lisa(P, lambda p: p - V((0, -.02, min(p.z, ZH - .10))), False)
AT = lambda x, z: (x, .16, z); DE = lambda x, z: (x, -.18, z); hz_ = ZH + .055
banda_ = tira([(AT(-.165, 1.165), AT(.015, 1.125)), (AT(-.080, 1.255), AT(.068, 1.235)), (AT(.014, 1.350), AT(.122, 1.335)), (AT(.078, 1.455), AT(.170, 1.440)), ((.112, .06, hz_), (.192, .06, hz_ - .01)), ((.118, -.05, hz_ + .01), (.200, -.05, hz_ - .01)),
               (DE(.100, 1.480), DE(.186, 1.470)), (DE(.046, 1.400), DE(.158, 1.385)), (DE(-.050, 1.275), DE(.105, 1.255)), (DE(-.163, 1.165), DE(.026, 1.125))], [], .006, 30, 72)
def pliegues(u, v, mas=0): return banda_(u, v, mas + (.0095 * abs(math.sin(math.pi * (u * 4.6 + .22 * math.sin(v * 9)))) ** .8 + .003) * (1 - .75 * math.exp(-((v - .5) / .17) ** 2)) * paso(0, .05, u) * paso(0, .05, 1 - u))
chapa('banda', pliegues, 'lino', lambda p: rigido(p) if p.z < ZH - .06 else pesos_cuerpo(p), 46, 90, .004, cierra=False, g=.005)

# --- fajín de lino con los pliegues a lo largo, cinturón de placas y faldellín plisado con el canto de oro
ZA, ZB_, ZF_ = 1.172, 1.098, .572
fajin = lambda u, v, mas=0: cen(2 * math.pi * u, talle(2 * math.pi * u, z := mezcla(ZA, ZB_ - .01, v)) + .019 + .006 * abs(math.sin(math.pi * (v * 3.6 + .35 * math.sin(2 * math.pi * u + .8)))) + mas, z + .006 * math.sin(2 * math.pi * u - .5)); chapa('fajin', fajin, 'lino', tronco, 72, 24)
cinto = lambda u, v, mas=0: cen(2 * math.pi * u, mezcla(talle(2 * math.pi * u, ZB_) + .030, talle(2 * math.pi * u, ZC) + .026, v) + mas, mezcla(ZB_ + .010, 1.020, v)); chapa('cinto', cinto, 'esmalte', tronco, 72, 5)
for v in (.10, .90): relieve('cinto_r', cinto, vuelta(v), .017, O_, tronco, .008, True)
for i in range(2, 23): relieve('cinto_t', cinto, recta((i / 24, .1), (i / 24, .9), 4), .010 if i % 2 else .026, O_, tronco, .0060)
disco = lambda p, d, r, w: pesar(torno('disco', [(0, .30 * r), (.35 * r, .27 * r), (.62 * r, .15 * r), (.72 * r, .06 * r), (.80 * r, .16 * r), (.93 * r, .15 * r), (r, .02 * r), (r, -.10 * r)], 30, O_, mira(p, d)), w)
disco(cinto(0, .5, .006), (0, -1, 0), .046, tronco)
NP = 27; NU = NP * 7; PIERNA = [[0.] * 72 for _ in range(12)]
for j in range(12):  # lo que sobresalen los muslos a cada altura, para que la tela caiga por fuera
    z = mezcla(1.03, ZF_, j / 11); r = [min(.235, radio(2 * math.pi * i / 72, z, 0)) for i in range(72)]; r = [max(r[(i + k) % 72] for k in (-1, 0, 1)) for i in range(72)]; PIERNA[j] = [max(PIERNA[j - 1][i] if j else 0, sum(r[(i + k) % 72] for k in range(-3, 4)) / 7) for i in range(72)]
def muslo(a, v): x, y = a / (2 * math.pi) * 72 % 72, max(0, min(.999, v)) * 11; i, j = int(x), int(y); f = lambda j: mezcla(PIERNA[j][i], PIERNA[j][(i + 1) % 72], x - i); return mezcla(f(j), f(j + 1), y - j)
def falda(u, v, mas=0):  # del cinturón cae a plomo hasta una elipse ancha; cada tabla monta sobre la siguiente
    a = 2 * math.pi * u; z = mezcla(1.062, ZF_, v); r0 = talle(a, ZC) + .012; r1 = 1 / math.hypot(math.sin(a) / .232, math.cos(a) / (.172 if math.cos(a) > 0 else .178)); r = max(mezcla(r0, max(r0 + .012, r1), v ** .85), (muslo(a, v) + .004) * paso(.25, .6, v))
    f = (u * NP + .55 * (1 - v) * math.exp(-((math.degrees(math.atan2(math.sin(a), math.cos(a))) + 45) / 38) ** 2)) % 1; return cen(a, r + (.004 + .016 * v ** .7) * ((f / .84 if f < .84 else (1 - f) / .16) - .45) + mas, z + .006 * math.sin(3 * a) * v)
chapa('faldellin', falda, 'lino', tronco, NU, 16, g=.005); chapa('bajo', falda, O_, tronco, NU, 1, .0035, .968, 1.002)

# --- collar ancho con el broche en el borde
usej_, hombros = usej_placas(O_, 'esmalte', .205, .086); disco(usej_(0, .84, .010), (usej_(0, .84, .02) - usej_(0, .84)) + V((0, -.012, 0)), .040, rigido)

# --- brazaletes, muñequeras y sandalias
for l in 'lr':
    w = lambda p, l=l: {'upperarm_' + l: 1}; S = cana(l, 'upperarm', 'lowerarm', .47, .72, .006); chapa('brazalete', S, 'esmalte', w, 40, 6)
    for v in (.10, .90): relieve('brazalete_r', S, vuelta(v, 40), .017, O_, w, .008, True)
    for i in range(6): relieve('brazalete_t', S, recta(((i + .5) / 6, .15), ((i + .5) / 6, .85), 3), .017, O_, w, .006)
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .42, .95, .003); chapa('muneca', S, 'esmalte', w, 40, 12); chapa('muneca_o', S, O_, w, 40, 5, .0045, .02, .42)
    for v, an in ((.03, .014), (.40, .013), (.80, .013), (.89, .020), (.97, .013)): relieve('muneca_r', S, vuelta(v, 40), an, O_, w, .009, True)
    relieve('muneca_l', S, recta((.5, .42), (.5, .80), 5), .006, O_, w, .005)
    sandalia(l, 'cuero_s', False); s = 1 if l == 'l' else -1; pie = empeine(l); w = pesos_cuerpo; F = H['foot_' + l]
    for a, b in ((.10, .44), (.16, .50)): relieve('correa_d', pie, [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)], .020, 'cuero_s', w, .007)
    relieve('correa_c', pie, recta((.5, .40), (.5, 1), 14), .015, 'cuero_s', w, .008); T_ = cana(l, 'calf', 'foot', .80, .885, .005); w = lambda p, l=l: {'calf_' + l: 1}
    relieve('correa_t', T_, vuelta(.5, 40), .026, 'cuero_s', w, .007, True); c0, c1 = T_(0, .5), pie(.5, .96); pesar(tubo('correa_u', [c0.lerp(c1, i / 4) + V((0, -.006 - .006 * math.sin(math.pi * i / 4), 0)) for i in range(5)], .0075, 'cuero_s', False, 6), w)
    disco(T_(0, .5, .008), (0, -1, .15), .019, w); disco(pie(.5, .46, .010), (0, -.45, 1), .018, pesos_cuerpo)
    bm = trozo(lambda c: c.x * s > 0 and c.z < .19, [lambda c: c.z - .150, lambda c: .004 - c.z, lambda c: F.y - .012 + .026 + .35 * (.09 - c.z) - c.y], .004, 1); o = objeto('talon', bm, 'cuero_s'); grosor(o, .003); pesar(o, pesos_cuerpo)

# --- melena recta a la altura de la nuca, con flequillo, y diadema con el disco alado
melena_lisa((.009, .008, .010), ZO - .118, .029, .0045, .003, (.84, 1.06), (.034, .014), cabeza, -.055); MEL = superficie('melena')[0]
def frente_(g, z, mas=0): c = V((0, CR.y, z)); d = V((math.sin(g), -math.cos(g), 0)); k = MEL.ray_cast(c + d * .4, -d); return c + d * (((k[0] - c).length if k[0] else .12) + mas)
Z_ = ZO + .070; RA = [[sum(((frente_(2 * math.pi * (i + k) / 72, Z_ + z) - V((0, CR.y, Z_ + z))).length for k in (-2, -1, 0, 1, 2))) / 5 for z in (.015, -.015)] for i in range(72)]
diad = lisa([[V((0, CR.y, mezcla(Z_ + .015, Z_ - .015, j / 3))) + V((math.sin(2 * math.pi * i / 72), -math.cos(2 * math.pi * i / 72), 0)) * (mezcla(*RA[i], j / 3) + .005) for j in range(4)] for i in range(72)], lambda p: V((p.x, p.y - CR.y, 0)))
chapa('diadema', diad, 'esmalte', cabeza, 72, 3)
for v in (.08, .92): relieve('diadema_r', diad, vuelta(v, 72), .0085, O_, cabeza, .006, True)
for i in range(12, 61): relieve('diadema_t', diad, recta((i / 72, .1), (i / 72, .9), 3), .0085 if i % 3 or 26 < i < 46 else .003, O_, cabeza, .0042)
for s in (1, -1):  # cada ala: hombro de oro y cuatro plumas de esmalte que se abren hacia la sien
    for k in range(4):
        cam = [(s * mezcla(.012, .148 - .022 * k, t) + (0 if s > 0 else 1), .02 + .26 * k - .62 * (1 - .28 * k) * t ** 1.4) for t in [i / 12 for i in range(13)]]; an = lambda t: 1 - .75 * paso(.78, 1, t)
        relieve('pluma_o', lambda u, v, mas=0, k=k: diad(u % 1, .5, .006 - .0008 * k + mas) + V((0, 0, .030 * (.5 - v))), cam, lambda t: .0135 * an(t), O_, cabeza, .004)
        if k: relieve('pluma_e', lambda u, v, mas=0, k=k: diad(u % 1, .5, .0092 - .0008 * k + mas) + V((0, 0, .030 * (.5 - v))), cam[1:-1], lambda t: .0080 * an(t), 'esmalte', cabeza, .003)
disco(diad(0, .5, .012) + V((0, 0, .012)), (0, -1, .08), .023, cabeza); pesar(tubo('disco_p', [diad(0, .5, .013) + V((0, 0, z)) for z in (-.004, -.024)], .008, O_, False, 8), cabeza)

# --- carcaj de cuero a la espalda, con la boca sobre el hombro derecho, y su correa
QB = ante(arbol, .105, 1.150, .062, 1); QA = ante(arbol, -.110, 1.42, .078, 1); d = (QA - QB).normalized(); QA = QB + d * ((1.600 - QB.z) / d.z); LQ = (QA - QB).length; Q_ = mira(QB, d); sc['carcaj'] = [*QA, *d]
tubo_ = lambda u, v, mas=0: Q_ @ V(((mezcla(.036, .056, v) + mas) * math.cos(2 * math.pi * u), (mezcla(.036, .056, v) + mas) * math.sin(2 * math.pi * u), LQ * v))
chapa('carcaj', tubo_, 'cuero_q', espalda, 28, 14, .004); chapa('carcaj_e', tubo_, 'esmalte', espalda, 28, 2, .008, .84, .985); chapa('carcaj_b', tubo_, O_, espalda, 28, 2, .008, -.01, .07)
pesar(torno('carcaj_f', [(0, -.030), (.020, -.028), (.034, -.016), (.043, 0), (.043, .012)], 28, O_, Q_), espalda); pesar(torno('carcaj_h', [(0, LQ * .80), (.052, LQ * .80), (.054, LQ * .99)], 28, 'cuero_s', Q_), espalda)
for v, an in ((.995, .017), (.955, .008), (.875, .008), (.845, .014), (.075, .012)): relieve('carcaj_r', tubo_, vuelta(v, 32), an, O_, espalda, .015, True)
for i in range(8):  # triángulos de oro
    relieve('carcaj_t', lambda u, v, mas=0, i=i: tubo_((i + .5 + (u - .5)) / 8, mezcla(.883, .948, v), .008 + mas), [(.5, j / 6) for j in range(7)], lambda t: .040 * (1 - t) + .001, O_, espalda, .004)
for c in (.12, .38, .62, .88): relieve('costura', tubo_, recta((c, .09), (c, .83), 14), .0028, 'hilo', espalda, .0058)
def flecha(M, w):
    """Flecha de las vistas: culatín de hueso, emplumado de hoja y astil oscuro. El origen es el culatín y va hacia -z."""
    pesar(torno('culatin', [(0, 0), (.0062, 0), (.0066, -.012), (.0050, -.016)], 8, 'vane', M), w); pesar(torno('astil', [(.0052, -.014), (.0052, -.66), (0, -.66)], 7, 'astil', M), w)
    for z in (-.020, -.158): pesar(torno('atado', [(.0052, z + .008), (.0078, z + .006), (.0078, z - .006), (.0052, z - .008)], 8, 'bronce_f', M), w)
    for a in (0, math.pi):
        r = V((math.cos(a), math.sin(a), 0)); t = V((-r.y, r.x, 0)); o = rejilla('pluma', lambda u, v: M @ (r * (.004 + u * .026 * math.sin(math.pi * (.06 + .90 * v)) ** .75) + V((0, 0, -.028 - .120 * v)) + t * .0012 * math.sin(v * 40)), 2, 10, 'vane'); grosor(o, .0018); pesar(o, w)
for i, (x, y) in enumerate(((.030, .004), (.016, .026), (-.012, .029), (-.031, .008), (-.024, -.020), (.004, -.030), (.028, -.017))): a, b = V((x * .3, y * .3, 0)), V((x * 1.9, y * 1.9, LQ + .165 + .018 * math.sin(i * 2.4))); M = Q_ @ mira(b, b - a) @ Matrix.Rotation(.5 * math.sin(i * 2), 4, 'Z'); flecha(M, espalda)
M = Q_ @ Matrix.Translation((0, 0, LQ + .185)); flecha(M, lambda p: {'flecha': 1})  # esta es la que saca, pone en la cuerda y dispara: va en su propio hueso
pesar(torno('punta', [(.0052, -.655), (.0085, -.660), (.0085, -.675), (.005, -.680)], 8, 'bronce_f', M), lambda p: {'flecha': 1}); o = rejilla('punta_h', lambda u, v: M @ V((.021 * (1 - v) ** .6 * min(1, .3 + v * 5) * math.cos(2 * math.pi * u), .0055 * (1 - v) ** .5 * math.sin(2 * math.pi * u), -.672 - .095 * v)), 8, 9, 'bronce_f', True); pesar(o, lambda p: {'flecha': 1}); sc['flecha'] = [*M.translation, *d]
sobre = superficie('banda', 'usej', 'usej_r', 'usej_r.001', 'usej_r.002')
cor = tira([((-.150, .13, 1.500), (-.200, .13, 1.470)), ((-.150, .05, hz_ + .01), (-.196, .05, hz_)), ((-.152, -.05, hz_ + .01), (-.198, -.05, hz_)), (DE(-.128, 1.500), DE(-.165, 1.462)), (DE(-.040, 1.392), DE(-.073, 1.360)), (DE(.062, 1.278), DE(.029, 1.246)), (DE(.163, 1.168), DE(.133, 1.142))], sobre, .007, 6, 66, 24)
chapa('correa', cor, 'cuero_s', lambda p: rigido(p) if p.z < ZH - .06 else pesos_cuerpo(p), 6, 66, .003, cierra=False, g=.005)
for u in (.10, .90): relieve('costura', cor, recta((u, .02), (u, .98), 60), .0026, 'hilo', rigido, .0046)
relieve('hebilla', cor, [(-.12, .56), (1.12, .56), (1.12, .63), (-.12, .63)], .009, O_, rigido, .013, True); relieve('hebilla_c', cor, recta((.5, .555), (.5, .60), 4), .006, O_, rigido, .012)

# --- arco: puño de cuero, casquillos y palas lacadas con una cinta de oro en espiral. Las palas y la cuerda llevan huesos propios para poder tensarlo
q = agarre('l'); ej = (q.to_3x3() @ V((0, 0, 1))).normalized(); fr = (H['middle_01_l'] - H['hand_l']).normalized(); fr = (fr - ej * fr.dot(ej)).normalized(); lat = ej.cross(fr); C0 = q.translation; ALTO = .70
def tabla(t, *ps): i = next((k for k in range(len(ps) - 2) if t <= ps[k + 1][0]), len(ps) - 2); (a, x), (b, y) = ps[i:i + 2]; k = max(0, min(1, (t - a) / (b - a))); return mezcla(x, y, k * k * (3 - 2 * k) * .35 + k * .65)
atras = lambda t: tabla(t, (0, 0), (.30, .004), (.55, .020), (.70, .044), (.82, .070), (.94, .109), (1, .143)); gordo = lambda t: tabla(t, (0, .0205), (.20, .0195), (.55, .0195), (.72, .0165), (.90, .0110), (1, .0075)); eje_ = lambda t, s: C0 + ej * s * ALTO * t - fr * atras(t)
def pala(t, a, s, mas=0): g = (eje_(min(1, t + .01), s) - eje_(max(0, t - .01), s)).normalized(); n = (fr - g * fr.dot(g)).normalized(); return eje_(t, s) + (n * math.cos(a) + lat * math.sin(a)) * (gordo(t) + mas)
mano = lambda p: {'hand_l': 1}; pesar(rejilla('puno', lambda u, v: (lambda t: pala(abs(t), 2 * math.pi * u, 1 if t > 0 else -1, .0015 + .0014 * abs(math.sin(9 * math.pi * v + 2 * math.pi * u))))(mezcla(-.142, .142, v)), 16, 34, 'puno', True), mano)
for s, h in ((1, 'arco_a'), (-1, 'arco_b')):
    w = lambda p, h=h: {h: 1}; pesar(rejilla('pala', lambda u, v: pala(mezcla(.16, .965, v), 2 * math.pi * u, s), 12, 40, 'esmalte', True), w)
    pesar(rejilla('espiral', lambda u, v: (lambda t: pala(t, 2 * math.pi * 2.6 * ((t - .50) / .47) ** .85 * s + (u - .5) * 2.9 * min(1, v * 7 + .02) + 1.2, s, .0026 * min(1, 6 * u, 6 - 6 * u) + .0002))(mezcla(.50, .975, v)), 8, 90, O_), w)
    pesar(rejilla('casquillo', lambda u, v: (lambda i: pala((.135, .135, .142, .165, .170, .182, .187, .208, .214, .214)[i], 2 * math.pi * u, s, (0, .005, .0085, .0085, .005, .005, .0085, .0085, .005, 0)[i]))(round(v * 9)), 20, 9, O_, True), mano)
    esfera('cabo', eje_(.985, s), .0135, O_, w, (1, 1, 1.35)); m_, e_ = C0 - fr * .143, eje_(.975, s) - fr * .008; g = (m_ - e_).normalized(); x = g.orthogonal().normalized(); y = g.cross(x)  # media cuerda: solo tiene vértices en las puntas, así siempre queda recta
    pesar(rejilla('cuerda', lambda u, v: (e_ if v < .5 else m_) + (x * math.cos(2 * math.pi * u) + y * math.sin(2 * math.pi * u)) * .0032, 6, 1, O_, True), lambda p, h=h: {'cuerda' if (p - m_).length < .02 else h: 1})
sc['arco'] = [*C0, *ej, *fr, ALTO, .143]

quitar(cuerpo, lambda p: ZF_ + .09 < p.z < 1.09 and por_brazo(p) < .02 or p.z > ZO + .085)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
