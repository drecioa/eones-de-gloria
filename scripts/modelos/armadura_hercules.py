# Viste a Hércules según las vistas de Diego: la piel del león de Nemea con su cabeza por capucha, faldellín granate con greca, cinturón con el sol, brazales, sandalias de tiras y la clava de olivo.
from ropero import *
from mathutils import noise
material('leon', 'pelo', (.25, .118, .036), (.45, .235, .080)); material('grana_h', 'tela', (.055, .008, .012), (.135, .020, .028)); material('grana_l', 'tela', (.075, .011, .015), (.120, .018, .024), limpio=True); material('hilo_h', 'tela', (.42, .20, .045), (.72, .42, .12), limpio=True)
material('cuero_h', 'cuero', (.032, .015, .009), (.115, .056, .032)); material('bronce_h', 'metal', (.24, .135, .045), (.60, .39, .15)); material('olivo', 'madera', (.030, .015, .008), (.200, .108, .052)); material('olivo_c', 'madera', (.16, .085, .040), (.42, .26, .13)); material('venda', 'cuero', (.050, .010, .009), (.170, .034, .030))
ACABADO['piel'] = dict(valor=.55, sat=1.06, tinte=(1., .79, .60), surcos=.42, barba=ZO); ACABADO['cejas'] = (.12, .09, .08); ACABADO['ojos'] = (.62, .45, .32); ACABADO['detalle'] = 2.2, ('grana_l', 'hilo_h'); random.seed(7)
B_, C_, K_ = 'bronce_h', 'cuero_h', 'leon'; PX = ZO / 1268; YC = -.03; rad = math.radians  # metros por píxel de las vistas (a doble tamaño): los ojos en y=162 y el suelo en 1430
def zv(y): return (1430 - y) * PX
def onda(x, k=.8): return abs(math.sin(math.pi * x)) ** k

# --- radio del talle alisado, con los huecos rellenos
NA, NY = 72, 24
def hueco(a, y): k = arbT.ray_cast(V((0, YC, zv(y))) + cen(a, .6, 0), -cen(a, 1, 0)); return min(.30, .6 - k[3]) if k[0] else .06
TT = [[hueco(2 * math.pi * i / NA, mezcla(540, 900, j / NY)) for j in range(NY + 1)] for i in range(NA)]
TT = [[max(TT[(i + k) % NA][j] * math.cos(rad(5 * k)) for k in range(-3, 4)) for j in range(NY + 1)] for i in range(NA)]
for _ in range(4): TT = [[(TT[i - 1][j] + TT[(i + 1) % NA][j] + TT[i][max(0, j - 1)] + TT[i][min(NY, j + 1)] + TT[i][j] * 2) / 6 for j in range(NY + 1)] for i in range(NA)]
def r_cuerpo(a, y): x = a / (2 * math.pi) * NA % NA; i = int(x); t = (y - 540) / 360; return mezcla(tramo(TT[i % NA], t), tramo(TT[(i + 1) % NA], t), x - i)

# --- faldellín: el paño se recoge en un nudo de tablas bajo el broche y de ahí salen los pliegues hacia su costado derecho
BAJO = [(-180, 892), (-135, 872), (-90, 862), (-45, 846), (-10, 806), (12, 778), (30, 770), (46, 790), (66, 822), (90, 842), (135, 868), (180, 892)]
def bajo(g): return sum(interpola(BAJO, (g + d + 180) % 360 - 180)[0] for d in (-8, -4, 0, 4, 8)) / 5
def falda(u, v, mas=0):
    g = (u * 360 + 180) % 360 - 180; a = rad(g); y = mezcla(626, bajo(g), v); r0 = r_cuerpo(a, 630) + .010; r1 = 1 / math.hypot(math.sin(a) / .296, math.cos(a) / .206)
    r = max(mezcla(r0, r1, v ** .75), r_cuerpo(a, y) + .012); dx, dy = (20 - g) * 2.6, y - 612; n = math.degrees(math.atan2(dx, dy)); d = math.hypot(dx, dy)
    fr = paso(-105, -70, g) * (1 - paso(10, 22, g)); ta = paso(8, 18, g) * (1 - paso(48, 66, g)); at = 1 - fr - ta
    pl = fr * .030 * onda(n / 19 + .15, .6) * paso(20, 110, d) * (1 - .3 * v) + ta * .034 * onda((g - 10) / 14, .55) * paso(0, .25, v) + at * (.015 * onda(g / 24 + .2) * v)
    return cen(a, r + pl + mas, zv(y), YC)
def peso_f(p):
    if p.z > ZC + .05: return rigido(p)
    s = .94 * paso(ZC + .04, ZC - .17, p.z); d = .5 + .5 * math.tanh(p.x / .07); s *= 1 - .45 * math.exp(-(p.x / .08) ** 2) * (p.y < YC); return {'pelvis': 1 - s, 'thigh_l': s * d, 'thigh_r': s * (1 - d)}
def tela_f(nombre, a, b, nv, mat): pesar(rejilla(nombre, lambda u, v: falda(u, mezcla(a(u), b(u), v)), 220, nv, mat, True), peso_f)
def sube_f(y): return lambda u: 1 - y / (bajo((u * 360 + 180) % 360 - 180) - 626)  # y píxeles por encima del borde
tela_f('faldellin', lambda u: 0, sube_f(33), 20, 'grana_h'); tela_f('orla', sube_f(9), sube_f(0), 1, 'grana_l')  # paño, greca y orla van uno a continuación de otro: superpuestos, asomarían al aligerar la malla
def borde_g(u): p, q = falda(u, sube_f(33)(u)), falda(u, sube_f(9)(u)); return p, (q - p) / (24 * PX)
greca('greca', borde_g, 24 * PX, 46, peso_f, True, 'grana_l', 'hilo_h')
for y in (34, 8): pesar(tubo('greca_r', [falda(i / 220, sube_f(y)(i / 220)) for i in range(220)], .0026, 'hilo_h', True, 5), peso_f)

calzon = trozo(lambda c: por_brazo(c) < .3 and zv(900) < c.z < zv(560), [lambda c: c.z - zv(585), lambda c: zv(800) - .25 * abs(c.x) - c.z], .005, 3, None, 0); pesar(objeto('calzon', calzon, 'grana_l'), pesos_cuerpo)  # paño que se ve entre los muslos en las zancadas

# --- cinturón de cuero con cantos dobles, clavos en rombo y el broche del sol
CI = lisa([[cen(rad(5 * i), max(r_cuerpo(rad(5 * i), y_) for y_ in (560, 580, 600, 620, 640)) * (.985 + .03 * j / 6) + .014, zv(mezcla(564, 642, j / 6)), YC) for j in range(7)] for i in range(72)], lambda p: V((p.x, p.y - YC, 0)))
chapa('cinto', CI, C_, tronco, 72, 6)
for v, w, h in ((.05, .013, .007), (.95, .013, .007), (.19, .005, .0035), (.81, .005, .0035)): relieve('cinto_r', CI, vuelta(v, 72), w, C_, tronco, h, True)
for g in (32, 52, 72, 97, 122, 150, 180, -150, -122, -97, -72, -52, -32):
    p = CI(g / 360, .5); pesar(torno('clavo', [(0, .010), (.0075, .006), (.0105, .001), (.0105, -.004)], 4, B_, mira(p, CI(g / 360, .5, .01) - p)), tronco)
R = 49 * PX; q = Matrix.Translation(CI(0, .52, .004) + V((0, 0, 0))) @ V((0, -1, .02)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); gs = lambda x, c, a: math.exp(-((x - c) / a) ** 2)
def sol(x, y):  # altura del relieve en un disco de radio 1: canto, rayos y una cara serena
    r, t = math.hypot(x, y), math.atan2(y, x); e = (x / .40) ** 2 + ((y + .01) / .47) ** 2; h = .13 * gs(r, .93, .06) + .05 * gs(r, .52, .03) + .075 * paso(.50, .56, r) * (1 - paso(.80, .87, r)) * (max(0, math.cos(12 * t)) ** 2.5)
    if e < 1:
        h += .24 * (1 - e) ** .5; ax = abs(x); h += .085 * gs(x, 0, .045) * paso(-.13, -.08, y) * (1 - paso(.10, .20, y)) + .05 * gs(ax, .045, .035) * gs(y, -.10, .03); h += .055 * gs(y, .17 - .25 * (ax - .15) ** 2, .035) * paso(.03, .07, ax) * (1 - paso(.25, .31, ax)); h -= .055 * gs(ax, .14, .065) * gs(y, .085, .045)
        h += .045 * gs(ax, .14, .05) * gs(y, .08, .02); h += .05 * gs(y, -.205, .022) * (1 - paso(.08, .15, ax)) + .045 * gs(y, -.265, .025) * (1 - paso(.06, .12, ax)); h -= .035 * gs(y, -.235, .012) * (1 - paso(.08, .13, ax)); h += .03 * gs(ax, .20, .06) * gs(y, -.07, .07)
    return h
o = rejilla('broche', lambda u, v: q @ V((R * v * math.cos(2 * math.pi * u), R * v * math.sin(2 * math.pi * u), R * (.10 + .75 * sol(v * math.cos(2 * math.pi * u), v * math.sin(2 * math.pi * u))) if v < .999 else -.012)), 128, 46, B_, True); w = tronco(q.translation); pesar(o, lambda p: w)  # rígido: no se dobla con la cintura

def correa(nombre, puntos, ancho, peso, alto=.0045):
    """Tira plana de cuero que sigue la piel pasando por los puntos."""
    l = [tramo(puntos, i / 24) for i in range(25)]; l = suave(l, 6); l = [(k[0], k[1]) for k in (arbol.find_nearest(p) for p in l)]
    def f(u, v):
        i = round(u * 24); c, n = l[i]; t = l[min(24, i + 1)][0] - l[max(0, i - 1)][0]; la = t.cross(n).normalized(); x, h = ((-.5, -.002), (-.5, .6 * alto), (-.36, alto), (.36, alto), (.5, .6 * alto), (.5, -.002))[round(v * 5)]; return c + la * x * ancho + n * h
    pesar(rejilla(nombre, f, 24, 5, C_), peso)
# --- brazales de bronce con un sol, y sandalias de tiras cruzadas hasta media pierna
for l, s in (('l', 1), ('r', -1)):
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .52, .955, .007, lambda t: .004 * (1 - t)); chapa('brazal', S, B_, w, 40, 10); u0 = .75 if s > 0 else .25
    for v, g, h in ((.05, .014, .009), (.95, .014, .009), (.17, .005, .004), (.83, .005, .004)): relieve('brazal_r', S, vuelta(v, 40), g, B_, w, h, True)
    L = (H['hand_' + l] - H['lowerarm_' + l]).length * .435; per = sum((S(i / 40, .5) - S((i + 1) / 40, .5)).length for i in range(40)); p = S(u0, .5, .001); disco(p, S(u0, .5, .01) - p, .0135, w, B_)
    for i in range(16): t = 2 * math.pi * i / 16; a, b = .017, .034 if i % 2 else .043; relieve('rayo', S, [(u0 + math.cos(t) * mezcla(a, b, k / 4) / per, .5 + math.sin(t) * mezcla(a, b, k / 4) / L) for k in range(5)], lambda k: .0060 * (1 - .85 * k), B_, w, .004)
    sandalia(l, C_, False); pie = empeine(l); F = H['foot_' + l]; w = pesos_cuerpo
    for a, b, g in ((.06, .24, .0215), (.27, .47, .023), (.50, .74, .024)): relieve('tira', pie, [(i / 24, a + (b - a) * math.sin(math.pi * i / 24)) for i in range(25)], g + .004, C_, w, .0045)
    h_, f_ = H['calf_' + l], F; t_ = lambda y: (h_.z - zv(y)) / (h_.z - f_.z); T0, T1 = t_(1132), t_(1326); T_ = cana(l, 'calf', 'foot', T0, T1, .0032); wc = lambda p, l=l: (lambda k: {'calf_' + l: k, 'foot_' + l: 1 - k})(paso(zv(1345), zv(1300), p.z)); V_ = lambda y: (y - 1132) / 194
    for y in (1144, 1317): relieve('liga', T_, vuelta(V_(y), 40), .034 if y < 1200 else .029, C_, wc, .0058, True)
    for k in (1, -1): relieve('cruce', T_, [(.5 + k * (y - 1156) / 72, V_(y)) for y in [mezcla(1156, 1306, i / 60) for i in range(61)]], .0245, C_, wc, .0040 + .0018 * (k > 0))
    u1 = .75 if s > 0 else .25; c = T_(u1, V_(1144), .009); fu = (T_(u1, V_(1144), .02) - c).normalized(); lat = fu.cross(V((0, 0, 1))).normalized(); pesar(tubo('hebilla', [c + lat * x * .016 + V((0, 0, 1)) * z * .019 for x, z in ((-1, -1), (0, -1.05), (1, -1), (1.05, 0), (1, 1), (0, 1.05), (-1, 1), (-1.05, 0))], .0034, B_, True, 6), wc)
    for m_ in (1, -1):  # del empeine baja al remache del costado, y de ahí al talón y a la suela
        re = fuera_piel(arbol.find_nearest(V((F.x + m_ * .07, F.y + .006, .050)))[0], .001); at_ = [arbol.find_nearest(V((F.x + m_ * x, F.y + y, z)))[0] for x, y, z in ((.06, .035, .068), (.04, .070, .082), (0, .10, .088))]
        correa('tira', [pie(.5 + m_ * .02, .97), pie(.5 + m_ * .22, .95), re], .024, w); correa('tira', [re, *at_], .022, w); correa('tira', [re + V((0, 0, .006)), arbol.find_nearest(V((F.x + m_ * .07, F.y + .010, .010)))[0]], .022, w)
        n = arbol.find_nearest(re)[1]; pesar(torno('remache', [(0, .0085), (.005, .007), (.0075, .003), (.0075, -.004)], 10, B_, mira(re, n)), w)

# --- clava de olivo: puño vendado, tronco nudoso que engorda hacia la cabeza y dos aros de bronce con clavos. Alturas en píxeles de su vista, desde el pomo
q = agarre('r'); m = lambda p: {'hand_r': 1}; E = .0016; H0 = 150
PERFIL = [(246, 23), (262, 25), (320, 28), (380, 36), (430, 46), (480, 58), (515, 66), (570, 77), (620, 85), (655, 85), (680, 72), (696, 44), (704, 0)]
def clava(u, v, mas=0):
    a = 2 * math.pi * u; h = mezcla(246, 704, v); r = interpola(PERFIL, h)[0]; c = V((math.cos(a), math.sin(a), 0)); k = paso(640, 672, h); g = c * 2.6 + V((0, 0, h / 170)); w = 1.7 * noise.noise(g); b = abs(math.sin(7.5 * a + 3 * w + h / 90))
    r *= 1 + .06 * noise.noise(c * 1.1 + V((0, 0, h / 90))) - .075 * (1 - b) ** 2.2 * paso(250, 330, h) * (1 - .4 * k)
    bul = noise.voronoi(V((r * c.x, r * c.y, h * .9)) / 34 + V((3, 1, 7)))[0]; return q @ (V((r * c.x, r * c.y, h - H0)) * E + (V((c.x, c.y, 0)) * .7 + V((0, 0, k))) * (E * 17 * (.55 - min(1, bul[0])) * k + mas))
pesar(rejilla('clava', clava, 84, 120, 'olivo', True), m)
def venda(u, v): a = 2 * math.pi * u; h = mezcla(26, 250, v); k = (v * 13 + u) % 1; r = 20.5 + 3.0 * min(1, k * 5) * (1 - .45 * k); return q @ (V((r * math.cos(a), r * math.sin(a), h - H0)) * E)
pesar(rejilla('puno', venda, 18, 78, 'venda', True), m)
tallo(q, 'pomo', [(0, (0 - H0) * E), (.018, (2 - H0) * E), (.030, (8 - H0) * E), (.035, (16 - H0) * E), (.033, (22 - H0) * E), (.036, (26 - H0) * E), (.037, (31 - H0) * E), (.030, (36 - H0) * E), (0, (38 - H0) * E)], B_, 'r', 24)
for h0, inc in ((632, .05), (538, -.04)):
    def aro_(u, v, mas=0): a = 2 * math.pi * u; h = h0 + mezcla(-12, 12, v) + 85 * inc * math.cos(a); return q @ (V(((interpola(PERFIL, h)[0] + 1.5) * math.cos(a), (interpola(PERFIL, h)[0] + 1.5) * math.sin(a), h - H0)) * E + V((math.cos(a), math.sin(a), 0)) * (mas + .004 * math.sin(math.pi * min(1, max(0, v))) ** .4))
    chapa('aro', aro_, B_, m, 40, 4, .003)
    for i in range(9): p = aro_(i / 9 + .03, .5, .004); pesar(torno('remache', [(0, .0075), (.0055, .006), (.0085, .001), (.0085, -.004)], 10, B_, mira(p, aro_(i / 9 + .03, .5, .02) - p)), m)
for g, h, r, L in ((0, 578, 17, 24), (178, 588, 18, 26), (200, 482, 14, 18), (330, 462, 15, 18), (160, 384, 12, 13), (90, 500, 15, 5), (270, 520, 14, 5), (75, 372, 9, 6), (285, 408, 12, 14), (30, 340, 8, 7), (120, 440, 10, 12), (240, 350, 8, 6)):  # ramas cortadas y nudos
    a = rad(g); d = V((math.cos(a), math.sin(a), .22)).normalized(); b = V((math.cos(a), math.sin(a), 0)) * interpola(PERFIL, h)[0] * .80; ax = (q.to_3x3() @ d).normalized(); c = q @ ((b + V((0, 0, h - H0))) * E); L0 = interpola(PERFIL, h)[0] * .22 + L
    pesar(torno('rama', [(r * 1.75 * E, 0), (r * 1.3 * E, L0 * .45 * E), (r * E, L0 * .8 * E), (r * .98 * E, L0 * E)], 12, 'olivo', mira(c, ax)), m); pesar(torno('corte', [(r * .98 * E, L0 * E), (r * .85 * E, (L0 + 1.5) * E), (r * .5 * E, (L0 + .5) * E), (0, (L0 + 1.5) * E)], 12, 'olivo_c', mira(c, ax)), m)

# --- piel del león. La cabeza se saca de sus volúmenes en la vista (x de perfil, y): cráneo, hocico, cejas, carrillos y melena, fundidos y vistos desde dentro
import numpy as np
yn = min(v.co.y for v in base.vertices if abs(v.co.x) < .012 and -.06 < v.co.z - ZO < 0); PH = .68 * PX; Y = lambda x: yn + (x - 1562) * PH; Z = lambda y: zv(y * .68)
material('leon_c', 'pelo', (.23, .108, .032), (.40, .205, .068), manchas=[((s * .034, Y(1580), Z(125)), .026, .066, (.44, .29, .155)) for s in (1, -1)] + [((s * .064, Y(1650), Z(89)), .017, .032, (.10, .045, .018)) for s in (1, -1)] + [((0, Y(1650), Z(70)), .01, .05, (.36, .180, .055))]); material('leon_i', 'pelo', (.14, .065, .021), (.31, .155, .052)); material('forro_l', 'cuero', (.030, .012, .008), (.075, .030, .020)); material('labio', 'cuero', (.36, .24, .16), (.60, .43, .30)); material('trufa', 'cuero', (.022, .012, .010), (.062, .033, .027)); material('ambar', 'laca', (.50, .26, .03), (.80, .48, .08)); material('garra', 'laca', (.008, .007, .007), (.03, .026, .024)); material('rizo', 'pelo', (.007, .005, .005), (.022, .016, .014)); material('hueso_l', 'laca', (.50, .38, .22), (.82, .72, .52))
VOL = [((0, 1712, 122), (.110, .13, .076), .03), ((0, 1640, 112), (.066, .085, .044), .02), ((0, 1615, 86), (.032, .075, .022), .012), *[((s * .038, 1580, 124), (.045, .036, .031), .008) for s in (1, -1)], *[((s * .052, 1652, 74), (.036, .036, .016), .010) for s in (1, -1)], *[((s * .080, 1690, 150), (.050, .075, .055), .03) for s in (1, -1)],
    *[((s * .120, 1790, 225), (.066, .10, .15), .05) for s in (1, -1)], *[((s * .130, 1790, 370), (.070, .10, .12), .05) for s in (1, -1)], ((0, 1850, 200), (.165, .125, .165), .06), ((0, 1880, 360), (.215, .130, .26), .06)]
def campo_l(P):
    d = None
    for (x, y, z), r_, k in VOL:
        e = (np.linalg.norm((P - np.array((x, Y(y), Z(z)))) / np.array(r_), axis=-1) - 1) * min(r_)
        if d is None: d = e; continue
        h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d * (1 - h) + e * h - k * h * (1 - h)
    return d
CL = np.array((0, Y(1755), Z(170))); NU, NV = 150, 96
def rayos(menos=0):
    a = np.linspace(0, 2 * np.pi, NU, endpoint=False)[:, None]; e = np.linspace(np.pi / 2 - .01, -np.pi / 2 + .05, NV + 1)[None]; D = np.stack([np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e) + 0 * a], -1); R_ = np.linspace(.03, .48, 180); d = np.stack([campo_l(CL + D * r) for r in R_], -1) + menos
    k = 179 - np.argmax(d[..., ::-1] < 0, -1); k = np.minimum(k, 178); a0, a1 = np.take_along_axis(d, k[..., None], -1)[..., 0], np.take_along_axis(d, k[..., None] + 1, -1)[..., 0]; return CL + D * (R_[k] + (R_[1] - R_[0]) * np.clip(a0 / (a0 - a1), 0, 1))[..., None]
ABRE = [(0, -.05), (138, -.02), (143, .030), (150, .054), (170, .062), (195, .072), (215, .098), (240, .116), (300, .118), (400, .092), (470, .088)]
boca = lambda c: min(interpola(ABRE, (1430 - c.z / PX) / .68)[0] - abs(c.x), Y(1800) - c.y); bajo_l = lambda c: Z(455) - c.z
def peso_l(p): k = paso(Z(430), Z(300), p.z); return {'head': k, 'spine_03': 1 - k}
def casco_l(nombre, menos, mat):
    G = rayos(menos); o = rejilla(nombre, lambda u, v: V(G[round(u * NU) % NU, round(v * NV)]), NU, NV, mat, True); bm = bmesh.new(); bm.from_mesh(o.data); cortar(bm, boca); cortar(bm, bajo_l); bm.to_mesh(o.data); bm.free(); pesar(o, peso_l); return o
o = casco_l('cabeza_leon', 0, 'leon_c'); casco_l('forro_leon', .012, 'forro_l'); AL = superficie('cabeza_leon')[0]
bm = bmesh.new(); bm.from_mesh(o.data); bo = sorted([v.co.copy() for v in bm.verts if v.is_boundary and v.co.z > Z(212) and v.co.y < Y(1790)], key=lambda p: p.x); bm.free(); pesar(tubo('labio', suave(bo, 2), .0065, 'labio', False, 7), cabeza)
def cara_l(x, z): return AL.ray_cast(V((x, Y(1500), z)), V((0, 1, 0)))[:2]
c = V((0, Y(1563), Z(89)))
def trufa(u, v): a, b = 2 * math.pi * u, math.pi * v; x, z = math.sin(b) * math.cos(a), math.cos(b); w = .80 + .55 * paso(-.8, .3, z); return c + V((x * .0245 * w, -math.sin(b) * math.sin(a) * .013 - .003, z * .0150 - .004 * abs(x) * (z < 0)))
pesar(rejilla('trufa', trufa, 24, 14, 'trufa', True), cabeza); pesar(tubo('surco', [V((0, cara_l(0, z)[0].y - .0005, z)) for z in [mezcla(Z(101), Z(138), i / 6) for i in range(7)]], .0025, 'trufa', False, 5), cabeza)
for s in (1, -1):
    esfera('ollar', c + V((s * .0125, -.0125, -.001)), .0062, 'garra', cabeza, (1.2, .6, .8)); p, n = cara_l(s * .062, Z(88)); n = (n + V((0, -.6, 0))).normalized(); e_ = p - n * .007; esfera('ojo_l', e_, .0160, 'ambar', cabeza); esfera('pupila', e_ + n * .0126, .0048, 'garra', cabeza)
    lat = n.cross(V((0, 0, 1))).normalized(); up = lat.cross(n)
    for k, r_ in ((1, .0045), (-1, .0028)): pesar(tubo('parpado', [e_ + n * (.0140 - .007 * abs(x)) + lat * x * .021 + up * ((.0062 if k > 0 else -.0085) * (1 - x * x) + s * x * .005) for x in [i / 4 - 1 for i in range(9)]], r_, 'trufa', False, 6), cabeza)
    co = [V((s * .047, Y(1572), Z(142))), V((s * .047, Y(1569), Z(160))), V((s * .045, Y(1573), Z(176))), V((s * .043, Y(1580), Z(190)))]; pesar(tubo('colmillo', [tramo(co, i / 8) for i in range(9)], .010, 'hueso_l', False, 8, [.0105 * (1 - (i / 8) ** 1.7) + .0006 for i in range(9)]), cabeza)
    for x in (.006, .016, .026): pesar(tubo('incisivo', [V((s * x, Y(1572), Z(138))), V((s * x, Y(1571), Z(153)))], .005, 'hueso_l', False, 6, [.0050, .0022]), cabeza)
    o_ = V((s * .140, Y(1772), Z(106))); n = V((s * .55, -1, .12)).normalized(); q_ = Matrix.Translation(o_) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    pesar(rejilla('oreja', lambda u, v: q_ @ V((.037 * v * math.cos(2 * math.pi * u), .042 * v * math.sin(2 * math.pi * u) , -.030 * (1 - v ** 2.2))), 24, 8, 'leon_c', True), cabeza); pesar(tubo('oreja_b', [q_ @ V((.037 * math.cos(a), .042 * math.sin(a), 0)) for a in [2 * math.pi * i / 24 for i in range(24)]], .0065, 'leon_c', True, 6), cabeza)
def pelaje_(nombre, matas, peso, sobre):
    """Mechones de pelo tumbados sobre la piel, ondulados y en punta, que siguen la malla sobre la que nacen: [(raíz, normal, caída, largo, ancho, color)]."""
    bm = bmesh.new(); cs = []; T = superficie(sobre)[0]
    def pegado(m_): c_, n_ = T.find_nearest(m_)[:2]; return m_ - n_ * (m_ - c_).dot(n_)
    for p, n, d, L, w, col in matas:
        d = (d - n * d.dot(n)).normalized(); la = d.cross(n); L *= random.uniform(.75, 1.25); f, on, k = random.uniform(0, 6.28), random.uniform(.05, .11) * L, random.uniform(.72, 1.15); fs = []; alza = random.uniform(.6, 1.5)
        for t, an, h in ((0, .55, .001), (.25, 1, .007), (.52, .80, .011), (.78, .42, .009)): m_ = p + d * L * t + la * on * (math.sin(f + 5.2 * t) - math.sin(f)); m_ = pegado(m_); fs.append([bm.verts.new(m_ + la * w * an * x + n * (h * alza + (.45 * w * an if x == 0 else -.001))) for x in (-1, 0, 1)]); g = k * (.30 + .85 * t); cs += [tuple(c_ * g * y for c_ in col) + (1,) for y in (.70, 1.12, .82)]
        pu = bm.verts.new(pegado(p + d * L + la * on * (math.sin(f + 5.2) - math.sin(f))) + n * .003); cs.append(tuple(c_ * k * 1.25 for c_ in col) + (1,))
        for a, b in zip(fs, fs[1:]):
            for i in (0, 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        for i in (0, 1): bm.faces.new((fs[3][i], fs[3][i + 1], pu))
    o = objeto('crin_' + nombre, bm, 'crin'); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c_ in enumerate(cs): ca.data[i].color = c_
    pesar(o, peso); return o
def siembra(o, sep):
    """Raíces repartidas por la malla a una distancia mínima que depende del sitio (0: sin pelo)."""
    cs = [(p.center.copy(), p.normal.copy()) for p in o.data.polygons]; random.shuffle(cs); r_ = []
    for c_, n in cs:
        if (e := sep(c_)) and all((c_ - q_).length > e for q_, _ in r_): r_.append((c_, n))
    return r_
CLARO, MEDIO, OSCURO = (.50, .245, .070), (.36, .160, .042), (.215, .082, .020)
tono = lambda t: [mezcla(a, b, t) for a, b in zip(CLARO, OSCURO)]
def melena(c_):  # 0 en la cara, 1 en la melena
    return paso(1672, 1765, 1562 + (c_.y - yn) / PH + 80 * paso(150, 260, (1430 - c_.z / PX) / .68) + 75 * (1 - paso(45, 75, (1430 - c_.z / PX) / .68)))
R_ = siembra(o, lambda c_: mezcla(.0125, .0245, melena(c_)) if melena(c_) > .01 and (V((abs(c_.x), c_.y, c_.z)) - V((.128, Y(1772), Z(106)))).length > .034 else 0); ma = []
for p, n in R_:
    n = (p - V(CL)).normalized() if n.dot(p - V(CL)) < 0 else n; k = melena(p); yp = (1430 - p.z / PX) / .68; d = V((p.x * 1.5, .9 * (1 - paso(100, 240, yp)) + .12, -.25 - 1.6 * paso(60, 200, yp))) + V((random.uniform(-.25, .25), 0, 0)); ma.append((p, n, d, mezcla(.026, .165, k), mezcla(.0042, .0125, k), tono(k * random.uniform(.45, 1))))
pelaje_('melena', ma, peso_l, 'cabeza_leon')

# --- la piel por la espalda, con huesos de capa, y las patas delanteras por encima de los hombros
AT = [arbol, *superficie('faldellin', 'orla', 'cinto'), AL]
def atras(x, z): h = [k[0].y for t in AT if (k := t.ray_cast(V((x, .8, z)), V((0, -1, 0))))[0]]; return max(h) if h else -.02
def hombro(x): k = arbol.ray_cast(V((x, .015, ZH + .5)), V((0, 0, -1)))[0]; return k.z if k else ZH
ZA = ZH + .01; PE = []; tope = -.05; AT_ = AT[:3]
for i in range(60):
    z = mezcla(ZA, .50, i / 59); tope = max(tope, *[max([k[0].y for t in AT_ if (k := t.ray_cast(V((x, .8, z)), V((0, -1, 0))))[0]], default=-.05) for x in (-.14, -.07, 0, .07, .14)]); PE.append(tope)
PE = suave(PE, 8); cae = lambda z: tramo(PE, (ZA - z) / (ZA - .50)) + .030
def bajo_c(a): b = abs(a); return zv(interpola([(0, 1072), (.12, 1040), (.30, 985), (.45, 960), (.62, 955), (.80, 935), (1, 890)], b)[0])
def piel(u, v):
    a = 2 * u - 1; x = a * mezcla(.268, .300, paso(0, .35, v)); z0 = hombro(max(-.235, min(.235, x))) + .012; z = mezcla(z0, bajo_c(a), v); k = paso(0, .16, v); f = a * 9.5; pl = .020 * paso(.12, .6, v)
    return V((x + pl * .3 * math.cos(f), mezcla(.0, cae(z), k) + pl * math.sin(f + 1.57) - .085 * abs(a) ** 3 * paso(.05, .3, v), z))
ZS = [mezcla(ZH - .06, .60, i / 5) for i in range(6)]; COL = .19
for c_ in (1, 2, 3): cadena(f'capa{c_}', [V(((c_ - 2) * COL, cae(z), z)) for z in ZS], 'spine_03')
def pc(p):
    if p.z > ZS[0]: return {'spine_03': 1}
    k = (ZS[0] - p.z) / (ZS[0] - ZS[1]); i = min(4, int(k)); f = paso(0, 1, min(1, k - i)); x_ = max(0, min(2, p.x / COL + 1)); c0 = min(1, int(x_)); w = {}
    for c_, s in ((c0 + 1, 1 - x_ + c0), (c0 + 2, x_ - c0)):
        for n, x in (('spine_03' if i == 0 else f'capa{c_}_{i}', 1 - f), (f'capa{c_}_{i+1}', f)): w[n] = w.get(n, 0) + s * x
    return w
larga = lambda p: paso(zv(690), zv(560), p.z) * (1 - paso(.10, .20, abs(p.x) + .25 * max(0, zv(480) - p.z)))
ca_ = rejilla('capa', piel, 72, 60, 'leon_i'); pesar(ca_, pc); ma = []
for p, n in siembra(ca_, lambda c_: .024 if larga(c_) > .3 else .028):
    n = -n if n.y < 0 and p.z < ZH - .05 or n.z < 0 and p.z > ZH - .05 else n; c0 = mezcla(0, 1, paso(.16, .05, abs(p.x)) * .6 + .3 * noise.noise(p * 9)) if abs(p.x) < .16 else .3 * noise.noise(p * 9); ma.append((p, n, V((p.x * .25 + random.uniform(-.15, .15), .1, -1)), .150 + .05 * larga(p), .0145, tono(max(0, c0, larga(p) * random.uniform(.6, 1)))))
for i in range(84):  # el borde deshilachado
    u = (i + .5) / 84; p, p0 = piel(u, .985), piel(u, .93); ma.append((p, V((0, 1, 0)), p - p0 + V((random.uniform(-.01, .01), 0, 0)), .085 + .025 * (i % 3), .013, MEDIO if i % 2 else CLARO))
pelaje_('piel', ma, pc, 'capa')
def peso_p(p):  # sigue al hombro sin que el brazo alzado la descosa
    w = dict(pesos_cuerpo(p)); r_ = {}
    for n, x in w.items(): m_ = n.replace('upperarm', 'clavicle') if 'upperarm' in n else n; r_[n] = r_.get(n, 0) + x * (.35 if 'upperarm' in n else 1); r_[m_] = r_.get(m_, 0) + (x * .65 if 'upperarm' in n else 0)
    return dict(sorted(r_.items(), key=lambda t: -t[1])[:4])
for s in (1, -1):
    ru = [V((s * .235, .10, ZH - .10)), V((s * .225, .06, ZH + .02)), V((s * .205, .0, ZH + .08)), V((s * .175, -.08, ZH + .02)), V((s * .145, -.16, zv(330))), V((s * .118, -.20, zv(365)))]; l = suave([tramo(ru, i / 20) for i in range(21)], 5); rp = [mezcla(.056, .040, paso(.1, .75, i / 20)) + .010 * paso(.8, .95, i / 20) for i in range(21)]
    l = [(k := arbol.find_nearest(p))[0] + k[1] * r_ * .62 for p, r_ in zip(l, rp)]; l = suave(l, 2); pt = tubo('pata', l, .04, 'leon', False, 14, rp); pesar(pt, peso_p)
    fi = l[-1]; n = arbol.find_nearest(fi)[1]; ab = (V((-s * .05, 0, -1)) - n * V((-s * .05, 0, -1)).dot(n)).normalized(); la = ab.cross(n).normalized(); esfera('zarpa', fi + ab * .012 + n * .004, .045, 'leon', peso_p, (1.05, .72, .95))
    for k in (-1.5, -.5, .5, 1.5):
        b0 = fi + la * k * .021 + ab * (.030 - .004 * abs(k)) + n * .010; pesar(tubo('dedo', [b0, b0 + ab * .016 + n * .008, b0 + ab * .032 + n * .003, b0 + ab * .040 - n * .008], .015, 'leon', False, 8, [.013, .0165, .0155, .008]), peso_p); u0 = b0 + ab * .038 + n * .002; pesar(tubo('una', [u0, u0 + ab * .012 + n * .003, u0 + ab * .022 - n * .002, u0 + ab * .028 - n * .009], .005, 'garra', False, 6, [.0050, .0048, .0032, .0006]), peso_p)
    ma = []
    for p, nn in siembra(pt, lambda c_: .018):
        i = min(range(21), key=lambda j: (l[j] - p).length); nn = (p - l[i]).normalized()
        if i < 19 and nn.dot(arbol.find_nearest(p)[1]) > -.2: ma.append((p, nn, (l[i + 1] - l[max(0, i - 1)]) + V((s * .02, 0, -.01)) * random.uniform(-.3, 1), .060, .0085, CLARO if random.random() < .7 else MEDIO))
    pelaje_('pata', ma, peso_p, pt.name)

# --- rizos negros que asoman por la boca del león, y barba corta
ce = concha('casquete', 'rizo', lambda a: ZO + (.066 if abs(a) < 42 else mezcla(.066, .015, paso(42, 62, abs(a))) if abs(a) < 80 else mezcla(.015, -.09, paso(95, 125, abs(a)))), .006)
RZ = []
for i in range(3000):
    a = random.uniform(-2.3, 2.3); f = random.uniform(.55, 2.35); k = math.sin(min(f, 1.57)); p = V((k * (CX + .014) * math.sin(a), CR.y - k * (CY + .012) * math.cos(a), CR.z + (CZ + .012) * math.cos(f))); lim = .055 if abs(a) < .75 else mezcla(.055, .02, paso(.75, 1.05, abs(a))) if abs(a) < 1.35 else mezcla(.0, -.115, paso(1.40, 1.62, abs(a)))
    if p.z < ZO + lim or any((p - q_).length < .0215 for q_ in RZ): continue
    RZ.append(p); n = (p - CR).normalized(); t1 = n.cross(V((0, 0, 1))).normalized(); t2 = n.cross(t1); f0 = random.uniform(0, 6.28); g_ = random.choice((1, -1)); r0 = random.uniform(.0125, .0155)
    l = [p + n * (.002 + .014 * j / 11) + (t1 * math.cos(f0 + g_ * 7.2 * j / 11) + t2 * math.sin(f0 + g_ * 7.2 * j / 11)) * r0 * (1 - .55 * j / 11) for j in range(12)]; mechon('rizo', l, .0062, cabeza, (.018, .013, .011), .40, .75)
barba((.024, .017, .014), lambda p: .015 + .10 * max(0, ZO - .100 - p.z), 7, .0034)

bm = bmesh.new(); bm.from_mesh(cuerpo.data)  # con los pectorales tan marcados, el pezón se pliega sobre sí mismo y parece una herida
for _ in range(25): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if min((v.co - p).length for p in PEZON) < .016], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(cuerpo.data); bm.free()
quitar(cuerpo, lambda p: zv(760) < p.z < zv(585) and por_brazo(p) < .3 and not (p.z < zv(685) and p.y < 0))
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
