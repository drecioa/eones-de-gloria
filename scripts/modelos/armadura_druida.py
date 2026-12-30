# Viste a la Druida según sus vistas: túnica de lana cruda con cenefas de lazo celta, cinturón verde con la triqueta, manto con esclavina y capucha prendido con el trisquel, corona de muérdago, trenza rubia y hoz de oro. El ramo es de muerdago.py.
from ropero import *
from PIL import Image, ImageDraw
PX = ZO / 669  # metros por píxel de las vistas: la altura de los ojos manda
alt = lambda y: ZO - (y - 73) * PX  # altura de una fila de la vista de frente
pi, sen, cos = math.pi, math.sin, math.cos

# --- dibujos en blanco y negro que hornear.py tiñe: cintas que se cruzan por encima y por debajo, entre dos filetes; se repiten a lo largo
def lazos(nombre, h, cintas, w, filetes):
    im = Image.new('L', (512, h * 2)); d = ImageDraw.Draw(im); T = []
    for c, a, f0, vueltas in cintas:
        for i in range(-8, 136): x = i * 4; f = lambda x: 2 * pi * (vueltas * x / 512 + f0); y = lambda x: 2 * c + 2 * a * sen(f(x)); T.append((sen(2 * f(x)) + .3 * cos(f(x)) if len(cintas) > 2 else cos(f(x)), [(x - 5, y(x - 5)), (x + 9, y(x + 9))]))
    for _, l in sorted(T, key=lambda t: t[0]): d.line(l, fill=0, width=2 * w + 16); d.line(l, fill=255, width=2 * w)
    for a, b in filetes: d.rectangle((0, a * 2, 512, b * 2), fill=255)
    im.resize((256, h), Image.LANCZOS).convert('RGB').save(f'{OBRA}/{nombre}.png')
lazos('nudo', 128, [(64, 31, 0, 1), (64, 31, .5, 1)], 13, ((5, 12), (116, 123)))
lazos('cenefa', 256, [(128, 68, k / 4, 1) for k in range(4)], 19, ((10, 22), (234, 246)))

# --- materiales, con los colores de las vistas
LANA, VERDE, HILO = ((.34, .275, .205), (.64, .555, .450)), ((.034, .045, .009), (.088, .110, .024)), (.60, .49, .23)
material('lana_c', 'tela', *LANA); material('verde_c', 'tela', *VERDE); material('nudo_t', 'tela', *VERDE, dibujo='nudo', tinta=HILO, realce=1.8); material('cenefa_t', 'tela', *VERDE, dibujo='cenefa', tinta=HILO, realce=1.8)
material('oro_c', 'metal', (.36, .19, .045), (.84, .54, .15)); material('oro_h', 'metal', (.070, .040, .014), (.17, .098, .032)); material('hoz_n', 'metal', (.075, .036, .010), (.16, .080, .022), dibujo='nudo', tinta=(.95, .64, .21), realce=2.5); material('puno_n', 'metal', (.075, .036, .010), (.16, .080, .022), dibujo='cenefa', tinta=(.88, .57, .17), realce=3.)
material('hoja_v', 'laca', (.050, .105, .012), (.155, .275, .030), rugosidad=.42); material('baya', 'laca', (.66, .60, .48), (.92, .88, .76), rugosidad=.24); material('mimbre', 'madera', (.090, .048, .018), (.27, .155, .062)); material('zapato', 'cuero', (.060, .028, .015), (.185, .092, .052)); material('suela_t', 'cuero', (.020, .011, .008), (.065, .036, .023))
ACABADO['maciza'] = True; ACABADO['costuras'] = (1.5, .004)
ACABADO['detalle'] = (1.6, ['nudo_t', 'cenefa_t', 'hoz_n', 'puno_n'])
ACABADO['piel'] = dict(valor=.98, sat=1.14, tinte=(1., .88, .76), labios=(.52, .19, .145), cubre=.45); ACABADO['cejas'] = (1., .70, .42); ACABADO['ojos'] = (.72, .78, .64)
arbol_de = lambda P: BVHTree.FromPolygons([p for f in P for p in f], [(i * len(P[0]) + j, (i + 1) * len(P[0]) + j, (i + 1) * len(P[0]) + j + 1, i * len(P[0]) + j + 1) for i in range(len(P) - 1) for j in range(len(P[0]) - 1)])

# --- túnica: escote redondo con su cenefa, pliegues que nacen del broche y mangas largas
ZB = alt(290); BRO = V((39 * PX, 0, alt(163)))
prenda('tunica', 'lana_c', ZB - .02, ZN + .01, .009, .30, (.088, .058), 8); tun = bpy.data.objects['tunica']
s0 = superficie('tunica')[0]; NA_, NZ_ = 80, 44  # la lana no marca el pecho: un paño aparte pasa por encima, cae suelto hasta el cinturón y se pliega en abanico desde el broche
AZ = [(mezcla(BRO.z + .030, alt(263), j / NZ_), math.radians(mezcla(50, 74, paso(1.33, 1.22, mezcla(BRO.z + .030, alt(263), j / NZ_))))) for j in range(NZ_ + 1)]
def pega(a, z): d = V((sen(a), -cos(a), 0)); h = s0.ray_cast(V((0, 0, z)) + d * .5, -d)[0]; return V((h.x, h.y)).length if h else .10
R0 = [[pega(mezcla(-g, g, i / NA_), z) for z, g in AZ] for i in range(NA_ + 1)]; RS = [[max(R0[k][q] - .00012 * (k - i) ** 2 - .0014 * abs(q - j) for k in range(max(0, i - 14), min(NA_, i + 14) + 1) for q in range(max(0, j - 9), j + 1)) for j in range(NZ_ + 1)] for i in range(NA_ + 1)]
for _ in range(20): RS = [[max(R0[i][j] + .005, (RS[max(0, i - 1)][j] + RS[min(NA_, i + 1)][j] + RS[i][max(0, j - 1)] + RS[i][min(NZ_, j + 1)]) / 4) for j in range(NZ_ + 1)] for i in range(NA_ + 1)]
def pechera(i, j):
    z, g = AZ[j]; a = mezcla(-g, g, i / NA_); p = cen(a, RS[i][j], z); d = V((p.x - BRO.x, z - BRO.z)); f = math.atan2(d.x, -d.y); k = paso(0, .16, min(i, NA_ - i) / NA_) * paso(0, .2, j / NZ_)
    r = mezcla(R0[i][j] - .005, RS[i][j] + .008 + .026 * (abs(sen(4.4 * f + .4 + .5 * sen(9 * d.length))) ** .75 - .5) * paso(.02, .13, d.length), k); return cen(a, mezcla(r, min(r, talle(a, z) + .014), paso(alt(248), alt(260), z)), z)
pesar(rejilla('pechera', lambda u, v: pechera(round(u * NA_), round(v * NZ_)), NA_, NZ_, 'lana_c'), pesos_cuerpo)
pesar(tun, pesos_cuerpo); st, sp = superficie('tunica', 'pechera')
def cuello_c(u, v):
    a = 2 * pi * u; d = V((sen(a), -cos(a) * 1.0, 0)); r = mezcla(.076, .108, v); p = V((d.x * r * 1.12, -.016 + d.y * r, 0)); h = [k[0].z for t in (arbT, st) if (k := t.ray_cast(V((p.x, p.y, ZN + .05)), V((0, 0, -1))))[0]]; p.z = min(max(h) + .011 if h else ZH, mezcla(ZN + .012, ZN - .012, (1 + cos(a)) / 2) - .018 * v); return p
CC = [[cuello_c(i / 48, j / 4) for j in range(5)] for i in range(49)]
for _ in range(9): CC = [[(CC[(i - 1) % 48][j] + CC[(i + 1) % 48][j] + CC[i % 48][j] * 2) / 4 for j in range(5)] for i in range(49)]
pano('escote', CC, lambda i, j: ('nudo_t', lambda a, b: (a / 48 * 9, b / 4)), pesos_cuerpo, .003)
MAN = [(0, .008), (.15, .013), (.45, .017), (.60, .019), (.85, .020), (1, .024)]
for l, s in (('l', 1), ('r', -1)):
    e, S0, m_ = H['lowerarm_' + l], H['upperarm_' + l], H['hand_' + l]; A_ = cana(l, 'upperarm', 'lowerarm', -.06, .94, 0, nu=28, nv=12); B_ = cana(l, 'lowerarm', 'hand', .08, .94, 0, nu=28, nv=12); fa = 1.7 * (s > 0)
    def manga(u, v, A_=A_, B_=B_, fa=fa):
        k = interpola(MAN, v)[0]; a = 2 * pi * u; c = paso(.05, .2, v) * paso(.78, .70, v); k += c * (.0045 * sen(15 * v + 2 * sen(a + fa)) + .003 * sen(26 * v - 3 * cos(a) + fa)); t = v * 2.02
        return A_(u, min(.9999, t), k) if t < 1 else B_(u, max(0, t - 1.02), k)
    dd = (e - S0).normalized(); wm = lambda p, l=l, e=e, S0=S0, dd=dd: (lambda t, c: {'lowerarm_' + l: t, 'clavicle_' + l: c * (1 - t), 'upperarm_' + l: (1 - t) * (1 - c)})(paso(-.05, .05, (p - e).dot(((m_ - e).normalized() + dd).normalized())), .5 * paso(.03, -.03, (p - S0).dot(dd)))
    MF = [[manga(i / 28, v) for v in [k / 28 for k in range(23)] + [.80, .84, .88, .92, .96, 1]] for i in range(29)]
    pano('manga_' + l, MF, lambda i, j: ('nudo_t', lambda a, b: (a / 28 * 4, (b - 23) / 4)) if 23 <= j < 27 else ('lana_c', None), wm, .004)

# --- falda de vuelo con pliegues suaves, la tira de delante y la cenefa del bajo; encima, el paño cruzado que cae del cinturón por su derecha
def largo(p):
    """Como el de sastre.py, pero la falda acompaña más a cada pierna, para que el zapato no la atraviese al dar la zancada."""
    s = .84 * paso(0, 1, (ZC + .02 - p.z) / (ZC * .42)); d = .5 + .5 * math.tanh(p.x / .13); c = .72 * paso(ZR + .06, ZR - .22, p.z)
    return {'pelvis': 1 - s, 'thigh_l': s * d * (1 - c), 'thigh_r': s * (1 - d) * (1 - c), 'calf_l': s * d * c, 'calf_r': s * (1 - d) * c}
tronco = lambda p: rigido(p) if p.z > ZC + .04 else largo(p)
FILAS_F = [(y, *[k * PX for k in q]) for y, *q in ((280, 46, 44, 40), (310, 58, 54, 52), (350, 71, 63, 63), (420, 86, 73, 74), (520, 103, 82, 84), (620, 116, 89, 92), (706, 124, 93, 96))]; NP = 22; NU_ = NP * 10
def falda(a, y, sep=0, liso=False):
    W_, D_, B_ = interpola(FILAS_F, y); z = alt(y); c = cos(a); r = 1 / math.sqrt((sen(a) / W_) ** 2 + (c / (D_ if c > 0 else B_)) ** 2); r = max(r, talle(a, max(z, ZC)) + .016) if y < 400 else r
    v = (y - 280) / 426; u = a / 2 / pi; f = abs(sen(pi * u * NP + .9 * sen(3 * a) + .6 * sen(5 * a + 1))) ** .8; k = 0 if liso else paso(.045, .085, abs(sen(a)) * r if c > 0 else 1)
    return cen(a, r + sep + k * mezcla(.006, .038, v ** .8) * (f - .60) * (1 + .25 * sen(4 * a + 2)), z)
YF = [280, 292, 306, 325, 350, 385, 425, 470, 515, 560, 605, 640, 655, 669, 683, 697, 706]
pano('vestido', [[falda(2 * pi * i / NU_, y) for y in YF] for i in range(NU_ + 1)], lambda i, j: ('cenefa_t', lambda a, b: (a / NU_ * 21, (b - 12) / 3)) if 12 <= j < 15 else ('lana_c', None), tronco)
YD = [mezcla(280, 706, j / 34) for j in range(35)]; LD = largos([falda(0, y, 0, True) for y in YD]); AD = 14 * PX
pano('delantero', [[(lambda p: V((q * AD, p.y - h + .4 * (q * AD) ** 2, p.z)))(falda(0, y, 0, True)) for y in YD] for q, h in ((-1.04, .002), (-1, .013), (-.5, .014), (0, .014), (.5, .014), (1, .013), (1.04, .002))], lambda i, j: ('nudo_t', lambda a, b: (LD[b] / .115, (a - 1) / 4)) if 0 < i < 5 else ('verde_c', None), tronco)  # de una sola cara: con dos, al simplificar asomaba la de atrás, que es negra
CAI = [(-2.5, 640), (-2.0, 625), (-1.5, 565), (-1.1, 488), (-.75, 405), (-.45, 338), (-.20, 292)]  # hasta dónde baja el paño en cada ángulo
def panio(i, j): a = mezcla(-2.5, -.20, i / 60); y = mezcla(282, interpola(CAI, a)[0], j / 14); d = mezcla(282, 600, j / 14); return falda(a, y, .013 + .006 * (j / 14) + .0055 * sen(2 * pi * (4.5 * i / 60 + .9 * j / 14)) * paso(0, .3, j / 14))
pano('panio', [[panio(i, j) for j in range(15)] for i in range(61)], lambda i, j: ('lana_c', None), tronco, .004)

# --- cinturón de paño verde, plisado, con la cenefa delante y la hebilla de la triqueta
def cinto(u, v): a = 2 * pi * u; y = mezcla(252, 288, v); r = max(talle(a, alt(y)), talle(a, ZB) * .98) + .024; atras = paso(.9, 1.3, abs(math.remainder(a, 2 * pi))); return cen(a, r + .004 * sen(pi * v) + atras * .005 * abs(sen(pi * (3 * v + .5 * sen(a * 2)))), alt(y))
pano('cinto', [[cinto(i / 80, j / 12) for j in range(13)] for i in range(81)], lambda i, j: ('nudo_t', lambda a, b: (((a + 40) % 80 - 40) / 80 * 9 + 9, (b - 2) / 8)) if 2 <= j < 10 and (i < 13 or i >= 67) else ('verde_c', None), tronco, .004)
def disco_(c, d_, r, w, dibujo):
    """Broche redondo de fondo oscuro con el cerco y el dibujo de oro en relieve."""
    q = mira(c, d_); pesar(torno('broche_f', [(0, .004), (r * .86, .003), (r * .88, -.008), (0, -.008)], 36, 'oro_h', q), w); pesar(tubo('broche_c', [q @ V((r * .92 * cos(a), r * .92 * sen(a), .003)) for a in [2 * pi * i / 40 for i in range(40)]], r * .13, 'oro_c', True, 8), w)
    for l, k, cierra in dibujo: pesar(tubo('broche_d', [q @ V((x * r, y * r, .005 + z * r)) for x, y, z in l], r * k, 'oro_c', cierra, 7), w)
Y180 = lambda l: [(x, y, z) for x, y, z in l]
TRIQ = [(.30 * (sen(t) + 1.75 * sen(2 * t)) * .92, .30 * (cos(t) - 1.75 * cos(2 * t)) * .92 + .06, -.05 * sen(3 * t)) for t in [2 * pi * i / 72 for i in range(72)]]
def espiral(g):  # del centro sale un brazo que se enrosca sobre sí mismo
    c = V((cos(g), sen(g))) * .47; l = []
    for i in range(34): t = i / 33; a = g + pi - .55 - t * 3.3 * pi; r = .36 * (1 - .80 * t); l.append((c.x + r * cos(a), c.y + r * sen(a), .02))
    return [(0, 0, .02), *l]
bc = cinto(0, .45); disco_(bc + V((0, -.012, 0)), (0, -1, .06), 15.5 * PX, tronco, [(TRIQ, .075, True), ([(.42 * cos(a), .42 * sen(a), .0) for a in [2 * pi * i / 30 for i in range(30)]], .055, True)])

# --- zapatos de cuero con suela y tacón
for l, s in (('l', 1), ('r', -1)):
    escarpe(l, 'zapato', 0); k, t = H['calf_' + l], H['foot_' + l]; f_ = lambda z: (k.z - z) / (k.z - t.z); S = cana(l, 'calf', 'foot', f_(.17), f_(.055), .010); ww = lambda p, l=l, t=t: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(t.z + .10, t.z - .01, p.z))
    pesar(rejilla('cana_' + l, lambda u, v, S=S: S(u, v), 24, 8, 'zapato', True), ww); relieve('cana_r', S, vuelta(.03, 24), .010, 'zapato', ww, .004, True)
    pie = [v.co for v in base.vertices if v.co.x * s > 0 and v.co.z < .06]; yb = max(p.y for p in pie) + .012; tal = [p.x for p in pie if p.y > yb - .07]; cx = (min(tal) + max(tal)) / 2; an = (max(tal) - min(tal)) / 2 + .010
    pesar(torno('tacon', [(0, .030), (.90, .030), (1, .026), (1.04, .001), (0, .001)], 24, 'suela_t', Matrix.Translation((cx, yb - .046, 0)) @ Matrix.Diagonal((an, .050, 1, 1))), en('foot_' + l)); sandalia(l, 'suela_t', False); bpy.data.objects[f'suela_{l}'].data.transform(Matrix.Translation((0, 0, .012)))

# --- manto: abierto por delante, con el canto bordado que baja por detrás del brazo y se redondea; ex es el canto, W el costado, B la espalda y F lo que el canto se adelanta
FILAS_M = [(y, *[k * PX for k in q]) for y, *q in ((152, 38, 44, 30, 18), (166, 46, 74, 42, 24), (190, 66, 102, 54, 30), (220, 86, 116, 60, 26), (255, 102, 128, 66, 8), (300, 114, 136, 72, -8), (400, 122, 144, 84, -14), (500, 126, 150, 96, -20), (560, 132, 156, 103, -30), (606, 158, 168, 108, -66), (690, 150, 172, 118, -74))]
MU, MV = 128, 30
def manto_(u, y):
    ex, W_, B_, F_ = interpola(FILAS_M, y); a0 = math.asin(min(.98, ex / W_)); D = (B_ + F_) / (1 + cos(a0)); a = mezcla(-a0, a0 - 2 * pi, u); return V((W_ * sen(a), B_ - D - D * cos(a) - .005, alt(y)))
CANTO = 3  # columnas de la cenefa del canto, entre dos dobladillos
def reparte(y):
    l = [manto_(i / 200, y) for i in range(201)]; L = largos(l); t = L[-1]; e_ = min(1, t / .8); g = [0, .012, *[.012 + .034 * k / CANTO * (.5 + .5 * e_) for k in range(1, CANTO + 1)]]; g.append(g[-1] + .012); n = MU - 2 * len(g) + 2; s = g + [mezcla(g[-1], t - g[-1], k / n) for k in range(1, n)] + [t - x for x in reversed(g)]; r = []
    for x in s: k = next((k for k in range(200) if L[k + 1] >= x - 1e-9), 199); r.append((k + (x - L[k]) / max(1e-9, L[k + 1] - L[k])) / 200)
    return r
def fila(i, j): q = min(i, MU - i) / MU; return mezcla(152, mezcla(606, 690, paso(.0, .20, q)), j / MV)
MEMO = {y: reparte(y) for y in range(150, 692)}; M0 = [[manto_(MEMO[round(fila(i, j))][i], fila(i, j)) for j in range(MV + 1)] for i in range(MU + 1)]; ROPA = [arbT, st, sp]
def fuera_m(p, sep=.018):
    for t in ROPA:
        q, m, _, dd = t.find_nearest(p)
        if q and p.z > ZH - .05 and abs(p.x) < H['upperarm_l'].x + .05 and dd < .10 and (p - q).dot(m) < sep: p = p + m * (sep - (p - q).dot(m))
    return p
for _ in range(8):
    M0 = [[fuera_m(p) for p in f_] for f_ in M0]; M0 = [[(M0[max(0, i - 1)][j] + M0[min(MU, i + 1)][j] + M0[i][max(0, j - 1)] + M0[i][min(MV, j + 1)] + M0[i][j] * 4) / 8 if 0 < i < MU and j < 9 else M0[i][j] for j in range(MV + 1)] for i in range(MU + 1)]
def pliega(i, j):  # los pliegues nacen en el hombro y se abren hacia el bajo; el canto cae liso
    p = M0[i][j]; n = V((p.x, p.y - .10, 0)).normalized(); v = j / MV; q = min(i, MU - i); k = paso(6, 14, q) * paso(.12, .75, v); t = i / MU; return p + n * (.020 * k * (.55 + sen(2 * pi * 9.5 * t + .8 * sen(9 * t))) + .006 * k * sen(2 * pi * 23 * t + 1))
MA = [[pliega(i, j) for j in range(MV + 1)] for i in range(MU + 1)]; LARGO = [largos(f_) for f_ in MA]
def celda_m(i, j):
    q = min(i, MU - 1 - i); d_ = lambda a: MU - a if i >= MU / 2 else a
    return ('nudo_t', lambda a, b: (LARGO[a][b] / .105, (d_(a) - 1) / CANTO)) if 1 <= q <= CANTO and j > 4 else ('lana_c', None)
# los dos delanteros cuelgan de un hueso en el hombro, que animar.py abre al alzar el brazo; la espalda, de cinco filas de huesos que mueve capa.ts
for s, l in ((1, 'l'), (-1, 'r')): cadena('manto' + l, [V((s * .15, -.02, ZH + .03)), V((s * .17, -.05, ZH - .30))], 'spine_03')
COLS = (-112, -146, 180, 146, 112); ZS = [mezcla(ZH - .04, alt(690) + .01, i / 5) for i in range(6)]
def en_m(g, z): a = math.radians(g % 360); l = [min(f_, key=lambda p: abs(p.z - z)) for f_ in M0]; p = min(l, key=lambda p: abs((math.atan2(p.x, -(p.y - .05)) - a + pi) % (2 * pi) - pi)); return V((p.x, p.y, z))
for c, g in enumerate(COLS): cadena(f'capa{c + 1}', [en_m(g, z) for z in ZS], 'spine_03')
def w_manto(p):
    s, l = (1, 'l') if p.x > 0 else (-1, 'r'); g = math.degrees(abs(math.atan2(p.x, -(p.y - .05)))); arriba_ = paso(ZH - .09, ZH + .02, p.z); atras = paso(72, 112, g); w = {'spine_03': arriba_ * .8, 'clavicle_' + l: arriba_ * .2}
    def mas(h, x): w[h] = w.get(h, 0) + x * (1 - arriba_)
    m = .5 * paso(ZC, ZR, p.z); mas(f'manto{l}_1', (1 - atras) * (1 - m)); mas('pelvis', (1 - atras) * m)
    x = (1 - paso(112, 146, g)) if g < 146 else 0; y_ = paso(146, 180, g); c = {0: x, 1: (1 - x) if g < 146 else 1 - y_, 2: y_}; k = max(0, (ZS[0] - p.z) / (ZS[0] - ZS[5]) * 5); i = min(4, int(k)); f = paso(0, 1, min(1, k - i))
    for q, x in c.items():
        q = q + 1 if s < 0 else 5 - q
        for h, t in (('spine_03' if i == 0 else f'capa{q}_{i}', 1 - f), (f'capa{q}_{i + 1}', f)): mas(h, atras * x * t)
    return w
pano('manto', MA, celda_m, w_manto)

# --- esclavina: da la vuelta a los hombros desde el broche, en su izquierda, cruza el pecho y cae por la espalda, con su cenefa
EU, EV = 96, 14; G0 = 35; APOYO_E = [arbT, st, sp, arbol_de(MA)]
LE_ = [(-325, .070), (-310, .140), (-290, .215), (-270, .245), (-230, .265), (-180, .300), (-130, .265), (-90, .245), (-65, .205), (-40, .135), (-15, .078), (10, .062), (35, .062)]
def alto_e(x, y): return max((h[0].z for t in APOYO_E if (h := t.ray_cast(V((x, y, 3)), V((0, 0, -1))))[0] and h[0].z < ZN + .06), default=0)
def caida(i):
    """Columna de tela que avanza a pasos iguales desde el cuello: baja cuanto puede sin meterse en el hombro."""
    gr = mezcla(-325, 35, i / EU); g = math.radians(gr); d = V((sen(g), -cos(g), 0)); k = (1 + cos(g)) / 2; p = V((.100 * sen(g), -.012 - (.092 if cos(g) > 0 else .080) * cos(g), 0)); p.z = min(max(alto_e(p.x, p.y) + .016, ZN - .06), ZN + .02); L = interpola(LE_, gr)[0]; paso_, l = L / 48, [p]
    for _ in range(48):
        for e in range(80, -50, -6):
            r = math.radians(e); n = p + (d * cos(r) - V((0, 0, 1)) * sen(r)) * paso_
            if n.z >= alto_e(n.x, n.y) + .018: break
        p = n; l.append(p)
    return l
EL = [caida(i) for i in range(EU + 1)]
def corta(l):  # la cenefa mide siempre lo mismo, tenga la tela el largo que tenga
    L = largos(l); t = L[-1]; b = min(.036, t * .52); s = [mezcla(0, t - b - .012, k / (EV - 5)) for k in range(EV - 4)] + [t - b - .006 + b * k / 3 for k in range(0, 4)] + [t]; r = []
    for x in s: k = next((k for k in range(48) if L[k + 1] >= x - 1e-9), 47); r.append(l[k].lerp(l[k + 1], (x - L[k]) / max(1e-9, L[k + 1] - L[k])))
    return r
EM = [corta(l) for l in EL]; EV = len(EM[0]) - 1
for vez in range(24):
    EM = [[(EM[max(0, i - 1)][j] + EM[min(EU, i + 1)][j] + EM[i][max(0, j - 1)] + EM[i][min(EV, j + 1)] + EM[i][j] * 2) / 6 if 0 < i < EU and 0 < j < EV - 5 else (EM[max(0, i - 1)][j] + EM[i][j] * 2 + EM[min(EU, i + 1)][j]) / 4 if 0 < i < EU else EM[i][j] for j in range(EV + 1)] for i in range(EU + 1)]
    ALZA = [[h if vez < 21 and 0 < (h := alto_e(p.x, p.y) + .018 - p.z) < .10 else 0 for p in f_] for f_ in EM]
    EM = [[p + V((0, 0, max(ALZA[i][j], .7 * max(ALZA[max(0, i - 1)][j], ALZA[min(EU, i + 1)][j])))) for j, p in enumerate(f_)] for i, f_ in enumerate(EM)]
def arruga(i, j):  # pliegues que convergen en el broche, por delante, y caídas redondas por la espalda
    p = EM[i][j]; q = i / EU; v = j / EV; at = paso(.18, .32, q) * paso(.84, .70, q); n = V((p.x, p.y, .12)).normalized(); return p + n * ((1 - at) * .006 * sen(2 * pi * 2.6 * v + .6) * paso(1, .75, v) + at * .012 * paso(0, .3, v) * paso(1, .72, v) * (1 + sen(2 * pi * (2.2 * v - .6 * abs(2 * q - 1)))) * .5)
EM = [[arruga(i, j) for j in range(EV + 1)] for i in range(EU + 1)]; HE = largos([f_[EV - 2] for f_ in EM])
def peso_e(p): s = 'l' if p.x > 0 else 'r'; x = H['upperarm_l'].x; k = .75 * paso(x * .80, x * 1.35, abs(p.x)); c = .35 * paso(x * .5, x, abs(p.x)) * (1 - k); return {'spine_03': 1 - k - c, 'clavicle_' + s: c, 'upperarm_' + s: k}
pano('esclavina', EM, lambda i, j: ('nudo_t', lambda a, b: (HE[a] / .105, (b - EV + 4) / 3)) if EV - 4 <= j < EV - 1 else ('lana_c', None), peso_e, .005)
SE = [arbol_de(EM), sp, st, arbT]; brc = V((BRO.x, min(h[0].y for t in SE for x, z in ((0, 0), (.03, 0), (-.03, 0), (0, .03), (0, -.03)) if (h := t.ray_cast(V((BRO.x + x, -.7, BRO.z + z)), V((0, 1, 0))))[0]) - .010, BRO.z))
disco_(brc, (.30, -1, .30), 15.5 * PX, rigido, [(espiral(pi / 2 + 2 * pi * k / 3), .085, False) for k in range(3)])

# --- capucha: cúpula que se abre en arco sobre la frente, se ensancha en la mejilla y se recoge en el cuello, bajo la esclavina
CAP = [(y, *[k * PX for k in q], math.radians(g)) for y, *q, g in ((19, 2, -16, 20, 0), (20.2, 12, -6, 31, 0), (22.5, 20, 1, 40, 0), (27, 29, 12, 49, 8), (33, 36, 23, 55, 26), (40, 41, 31, 59, 42), (50, 46, 34, 62, 52), (73, 53, 26, 64, 64), (100, 60, 15, 67, 66), (123, 66, 12, 71, 62), (142, 68, 20, 76, 48), (155, 65, 30, 77, 38), (163, 58, 33, 71, 34), (168, 48, 33, 58, 32), (171, 38, 32, 44, 32))]
def capu(a, y, sep=0):
    W_, F_, B_, _ = interpola(CAP, y); D = (B_ + F_) / 2; return V(((W_ + sep) * sen(a), CR.y - .004 + (B_ - F_) / 2 - (D + sep) * cos(a), alt(y)))
YC_ = [19, 20.2, 22.5, 26, 32, 38, 44, 50, 58, 66, 74, 83, 92, 101, 110, 119, 128, 136, 143, 150, 157, 163, 168, 171]; CU, CV_ = 64, len(YC_) - 1
def capucha(i, j):
    y = YC_[j]; a0 = interpola(CAP, y)[3]; a = mezcla(-a0, a0 - 2 * pi, i / CU); q = 1 - abs(2 * i / CU - 1); p = capu(a, y); n = V((p.x, p.y - CR.y - .02, .3 * (73 - y) * PX)).normalized()
    k = paso(70, 125, y) * paso(160, 145, y) * paso(.12, .4, q); return p + n * (.010 * k * sen(2 * pi * (y - 80) / 34 + 2.5 * cos(a * 1.0)) + .004 * paso(30, 70, y) * sen(7 * a + .05 * y) * paso(.05, .25, q))
CP = [[capucha(i, j) for j in range(CV_ + 1)] for i in range(CU + 1)]; tE = arbol_de(EM)
for i, f_ in enumerate(CP):  # cae en bolsa sobre la esclavina, sin meterse en ella
    for j, p in enumerate(f_): h = tE.ray_cast(V((p.x, p.y, 3)), V((0, 0, -1)))[0]; p.z = max(p.z, h.z + (.007 if j < CV_ else -.004)) if h and h.z - p.z < .10 else p.z
pc = lambda p: {'head': (k := paso(ZH + .035, ZO - .10, p.z)), 'spine_03': 1 - k}
pano('capucha', CP, lambda i, j: ('lana_c', None), pc, .006)
for i in (0, CU): pesar(tubo('capucha_r', [CP[i][j] for j in range(3, CV_)], .0058, 'lana_c', False, 7), pc)

# --- pelo rubio con raya en medio: mechones ondulados que bajan por las sienes; los de su derecha entran en la trenza
PELO = (.62, .37, .135); melena_lisa(tuple(c * .8 for c in PELO), ZO - .02, .007, .0012, .003, (.80, 1.10), (.066, .003), pc, .02); random.seed(4)
def rizo(l, amp, vueltas, fase): n = len(l) - 1; return [p + V((sen(f) * .8, -cos(f) * .7, 0)) * amp * paso(.12, .4, i / n) for i, p in enumerate(l) for f in [2 * pi * vueltas * i / n + fase]]
def guia(P, n=22): l = [interpola([(k / (len(P) - 1), *p) for k, p in enumerate(P)], i / n) for i in range(n + 1)]; return suave([V(p) for p in l], 5)
for s in (1, -1):
    for i in range(14):
        q = i / 13; f = 1 - q  # q: 0 el mechón pegado a la cara y 1 el de más atrás
        P = [(s * .004, CR.y - CY * mezcla(1.0, .62, q), ZO + mezcla(.074, .096, q)), (s * mezcla(.034, .046, q), CR.y - CY * mezcla(.98, .56, q), ZO + mezcla(.062, .078, q)), (s * mezcla(.066, .080, q), CR.y - CY * mezcla(.76, .32, q), ZO + mezcla(.026, .034, q)), (s * mezcla(.079, .092, q), CR.y - CY * mezcla(.60, .22, q), ZO - .025), (s * mezcla(.078, .096, q), CR.y - CY * mezcla(.62, .26, q), ZO - .070)]
        P += [(s * mezcla(.070, .094, q), CR.y - .060 - .01 * f, ZO - .115), (s * mezcla(.064, .088, q), CR.y - .070, ZO - mezcla(.150, .175, random.random()))] if s > 0 else [(s * mezcla(.074, .092, q), CR.y - .060, ZO - .105), (s * mezcla(.072, .090, q), CR.y - .068, ZO - .135)]
        mechon('sien', [fuera_de(p, .005) for p in rizo(guia(P), .0085, 2.0 + .6 * random.random(), .9 * i)], random.uniform(.0068, .0088), pc, PELO, .20, .85 if s > 0 else .97)
for x, y, z, r in ((.056, -.080, .040, .0035), (-.058, -.078, .036, .0032), (.070, -.055, .01, .0038)): s = 1 if x > 0 else -1; mechon('suelto', [fuera_de(p, .004) for p in rizo(guia([(x * .5, CR.y - CY, ZO + .064), (x, CR.y + y, ZO + z), (x * 1.16, CR.y + y * .92, ZO - .03), (x * 1.10, CR.y + y, ZO - .085)]), .005, 1.6, 1)], r, pc, PELO, .2, .6)
SB = [arbol_de(EM), sp, st, arbT, *superficie('escote')]
def sobre(x, z, sep): h = [k[0].y for t in SB if (k := t.ray_cast(V((x, -.7, z)), V((0, 1, 0))))[0]]; return V((x, (min(h) if h else -.10) - sep, z))
EJ = [V((-.080, CR.y - .070, ZO - .100)), V((-.080, CR.y - .080, ZO - .135)), *[sobre(x * PX, alt(y), .021) for x, y in ((-33, 150), (-31, 162), (-29, 174), (-28, 186), (-28, 197))]]; EJ = suave([V(interpola([(k / 6, *p) for k, p in enumerate(EJ)], i / 80)) for i in range(81)], 14)
peso_t = lambda p: {'head': (k := paso(ZN - .03, ZO - .10, p.z)), 'spine_03': 1 - k}
for k in range(3):  # trenza gruesa de tres cabos, cada uno de dos mechones
    for m_ in (-1, 1):
        l = []
        for i, p in enumerate(EJ): f = 2 * pi * (2.6 * i / 80 + k / 3); e = mezcla(1, .74, i / 80); l.append(p + V((sen(f) * .0185 * e, -.011 * sen(2 * f) * e, 0)) + V((m_ * .0052 * cos(f), -.0035 * m_, m_ * .0052)) * e)
        o = tubo('crin_trenza', l, .01, 'crin', False, 7, [.0112 * mezcla(1, .74, i / 80) for i in range(81)]); pesar(o, peso_t); ca = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); t_ = random.uniform(.88, 1.06)
        for i, c in enumerate(ca.data): g = 2 * pi * (2.6 * (i // 7) / 80 + k / 3); c.color = (*(x * t_ * (.70 + .30 * cos(g) ** 2) * (.88 + .12 * (i % 2)) for x in PELO), 1)
AT = EJ[-3]; S_ = lambda a, z: AT + V((.0215 * cos(a), .0165 * sen(a), z)); pano('lazo', [[S_(2 * pi * i / 20, .016 - .032 * j / 4) for j in range(5)] for i in range(21)], lambda i, j: ('nudo_t', lambda a, b: (a / 20 * 2, b / 4)), peso_t, .003)
for z in (.017, -.017): pesar(tubo('lazo_r', [S_(2 * pi * i / 20, z) for i in range(20)], .0034, 'verde_c', True, 6), peso_t)
for i in range(11):
    a = 2 * pi * i / 11; b = EJ[-1] + V((.011 * cos(a), .008 * sen(a), .008)); P = [b, *[(lambda x, z: (x, min(b.y - .004, sobre(x, z, .012).y) + .009 * sen(a) - .006, z))(b.x + w * cos(a) + .008 * sen(k * 2.1 + i), b.z - d) for k, (d, w) in enumerate(((.030, .013), (.065, .012), (.10, .004), (.130 - .025 * (i % 3), -.004)))]]
    mechon('punta', rizo(guia([tuple(p) for p in P]), .003, 1.4, i), .0088, peso_t, PELO, .22, .55)

# --- corona de muérdago sobre la capucha: dos ramas trenzadas, hojas de paleta y bayas
def aro_(a, sep=.006): return capu(a, 57 - 20 * cos(a), sep)
for k in range(2): pesar(tubo('rama', [aro_(a, .007 + .005 * sen(9 * a + pi * k)) + V((0, 0, .006 * cos(9 * a + pi * k))) for a in [2 * pi * i / 90 for i in range(90)]], .0045, 'mimbre', True, 6), cabeza)
random.seed(9); NH = 13
for i in range(NH):
    a = 2 * pi * (i + .15) / NH; b = aro_(a, .010); fu = (aro_(a, .05) - aro_(a, .0)).normalized(); tg = (aro_(a + .05) - aro_(a - .05)).normalized(); up = tg.cross(fu); up = up if up.z > 0 else -up
    for s, e, L in ((1, .9, .044), (-1, .9, .040), (1, -.55, .036), (-1, -.5, .036)): hoja_paleta(b + tg * s * .006, tg * s * random.uniform(.55, .95) + up * e * random.uniform(.6, 1) + fu * random.uniform(.35, .75), fu + up * .2, L * random.uniform(.88, 1.12), .0098, cabeza)
    for k in range(3 if i % 2 == 0 else 2): esfera('baya', b + fu * .010 + tg * (k - .8) * .0135 + up * random.uniform(-.006, .006), .0076, 'baya', cabeza)

# --- hoz de oro en su propio hueso; x mira al filo, que es donde quedan los nudillos
q0 = agarre('r'); ez = (q0.to_3x3() @ V((0, 0, 1))).normalized(); ex = H['middle_01_r'] - H['hand_r']; ex = (ex - ez * ex.dot(ez)).normalized(); Q = Matrix.Translation(q0.translation) @ Matrix((ex, ez.cross(ex), ez)).transposed().to_4x4(); m = en('hand_r'); KH = .00122; PH = lambda x, y: ((x - 236) * KH, (345 - y) * KH)  # de los píxeles de su vista a metros desde el puño
def puno(u, v): a = 2 * pi * u; r = interpola([(0, .0220), (.1, .0205), (.5, .0180), (.9, .0205), (1, .0215)], v)[0]; return Q @ V((r * cos(a), r * sen(a), mezcla(PH(0, 280)[1], PH(0, 396)[1], v)))
pano('puno', [[puno(i / 20, j / 10) for j in range(11)] for i in range(21)], lambda i, j: ('puno_n', lambda a, b: (b / 10 * 2.2, a / 20 * 2)), m)
for a, b, r in ((264, 284, .0262), (394, 412, .0290)): z0, z1 = PH(0, b)[1], PH(0, a)[1]; pesar(torno('casquillo', [(0, z0), (r * .88, z0), (r, z0 + .004), (r, z1 - .004), (r * .88, z1), (0, z1)], 22, 'oro_c', Q), m)
FUERA = [(210, 266), (196, 247), (160, 222), (133, 188), (121, 150), (122, 112), (136, 76), (163, 46), (200, 27), (242, 20), (288, 25), (333, 42)]; DENTRO = [(262, 266), (266, 243), (240, 232), (212, 214), (190, 188), (177, 158), (175, 128), (184, 98), (204, 71), (234, 51), (276, 41), (333, 42.6)]
sua = lambda P, n=40: suave([V((*interpola([(k / (len(P) - 1), *p) for k, p in enumerate(P)], i / n), 0)) for i in range(n + 1)], 2); FU, DE = sua(FUERA), sua(DENTRO)
SEC = [(0, .0004), (.20, .0052), (.27, .0040), (.70, .0046), (.77, .0066), (1, .0042)]  # del filo al lomo: bisel, campo hundido con el lazo y lomo grueso
def hoz(i, k):
    s, (t, g) = (1, SEC[k]) if k < 6 else (-1, SEC[11 - k]) if k < 12 else (1, SEC[0]); p = DE[i].lerp(FU[i], t); x, z = PH(p.x, p.y); return Q @ V((x, s * g * (1 - .72 * paso(.70, 1, i / 40)) * (1 + .5 * paso(.14, 0, i / 40)), z))
LH = largos(FU); pano('hoz', [[hoz(i, k) for k in range(13)] for i in range(41)], lambda i, k: ('hoz_n', lambda a, b: (LH[a] / 95, (SEC[b if b < 6 else 11 - b][0] - .27) / .43)) if k in (2, 8) and 5 <= i < 37 else ('oro_c', None), m)
g0 = [(277, 226), (283, 231), (270, 247), (262, 258), (255, 262), (250, 246), (258, 236)]; extruye('gavilan', [PH(x, y) for x, y in ((292, 224), (268, 252), (258, 264), (240, 262), (240, 236), (262, 233))], Q @ Matrix.Translation((0, .006, 0)) @ Matrix.Rotation(pi / 2, 4, 'X'), .012, 'oro_c', m, .003)
for s in (1, -1):  # las dos volutas de la base
    for k in (-1, 1): c = PH(236 + 9 * k, 252); pesar(tubo('voluta', [Q @ V((c[0] + r * cos(a) * k, s * .0088, c[1] + r * sen(a))) for r, a in [(.0095 * (1 - .8 * t), 4 * pi * t - 1.2) for t in [i / 22 for i in range(23)]]], .0021, 'oro_c', False, 5), m)

# lo que el manto tapa sobra: al bajar los brazos, la túnica lo atravesaría
TP = arbol_de(EM); BO = [p for f in EM for p in (f[0], f[EV])] + EM[0] + EM[-1]
def tapado(p, borde=.03, cerca=.075): q, _, _, dd = TP.find_nearest(p); return dd is not None and dd < cerca and min((q - b).length for b in BO) > borde
for n in ('manga_l', 'manga_r'): quitar(bpy.data.objects[n], lambda p: tapado(p, .06, .05))
quitar(tun, lambda p: tapado(p, .08, .10)); quitar(bpy.data.objects['pechera'], lambda p: tapado(p, .08, .10))
quitar(cuerpo, lambda p: p.z < ZN - .02 and tapado(p, .022, .10) or p.z < ZB + .02 and abs(p.x) < .34 and por_brazo(p) < .5 or ZB - .05 < p.z < ZH - .06 and por_brazo(p) < .5 or .05 < por_brazo(p) < 1.78 and p.z < ZH + .02 or p.z > ZO + .080)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
