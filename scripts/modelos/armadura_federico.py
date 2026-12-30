# Viste a Federico el Grande según las vistas de Diego: casaca azul de solapas rojas con vivos de plata, chorrera, la estrella del Águila Negra, peluca de bucles con coleta, tricornio galonado con escarapela y el bastón de puño dorado.
from prusia import *
material('oro_f', 'metal', (.44, .25, .045), (.90, .60, .17)); material('caoba', 'laca', (.050, .011, .009), (.155, .036, .026)); material('fieltro', 'tela', (.011, .010, .010), (.040, .037, .036)); material('perla', 'laca', (.46, .43, .38), (.76, .72, .65)); material('sable_f', 'metal', (.045, .038, .032), (.150, .125, .100)); material('naranja_f', 'laca', (.40, .10, .015), (.72, .24, .045))
ACABADO['piel'] = dict(valor=.95, sat=1.08, tinte=(1.02, .88, .82)); ACABADO['cejas'] = (.95, .86, .78); O_, P_ = 'oro_f', 'plata_p'; random.seed(5)
CANAS = (.60, .575, .54)

KZ = calzon(545); CH = chaleco(KZ, P_)
DEN, FUE_ = interp((150, 20), (180, 16), (215, 9), (250, 6), (280, 10), (320, 19), (362, 29)), interp((150, 40), (172, 41), (215, 33), (250, 29), (290, 33), (330, 42), (362, 50))
JA, JF, JT, BM = casaca(P_, P_, DEN, FUE_, 362, 515, 50, (2, 46), (17, 2, 26, 46, 316, .02), 1.08, 8); corbatin(); cuello(P_, 34, 1., .014)
# puntas del cuello, vueltas hacia fuera sobre las solapas
for s in (1, -1):
    def punta(u, v, s=s): x, y = mezcla(mezcla(17, 44, u), mezcla(20, 36, u), v), mezcla(mezcla(150, 147, u), mezcla(176, 168, u), v); p = JF(s * x, y, .017 - .004 * v); return p
    o = rejilla('punta_c', punta, 8, 8, 'rojo_p'); grosor(saca(o), .004); pesar(o, rigido); linea('punta_r', [punta(0, i / 8) for i in range(9)] + [punta(i / 8, 1) for i in range(1, 9)] + [punta(1, 1 - i / 8) for i in range(1, 9)], P_, .0030, rigido); p = JF(s * 28, 163, .020); boton(p, V((s * .2, -1, .1)), P_, fijo(p, rigido), .8)
# charreteras de plata
for s in (1, -1):
    wh = lambda p, s=s: {'spine_03': 1 - (q := .65 * paso(.10, .20, abs(p.x))), f"clavicle_{'l' if s > 0 else 'r'}": q}
    f = lambda u, v, m=0, s=s: (lambda x, y: V((x, y, caer(x, y, .009 + m, [JA]))))(s * mezcla(.098, .212, u), -.012 + (2 * v - 1) * mezcla(.016, .024, u)); R = lisa([[f(i / 14, j / 6) for j in range(7)] for i in range(15)], lambda p: V((0, 0, 1)), False); chapa('charretera', R, P_, wh, 14, 6, cierra=False, g=.006)
    for v in (.08, .36, .64, .92): relieve('charretera_c', R, [(i / 14, v) for i in range(15)], .0052, P_, wh, .0040)
    p = R(.10, .5, .003); boton(p, V((0, 0, 1)), P_, fijo(p, wh))
# puñetas de encaje y chorrera
for l in 'lr':
    S = cana(l, 'lowerarm', 'hand', .88, 1.10, .012, lambda t: .004 + .024 * t, 60, 8); o = rejilla('puneta', lambda u, v: S(u, v, .0075 * v * math.sin(2 * math.pi * 11 * u) + .003 * v * math.sin(2 * math.pi * 5 * u + 1)), 88, 8, 'lienzo_p', True); grosor(o, .0025); pesar(o, lambda p, l=l: {'lowerarm_' + l: 1 - (q := .5 * paso(-.01, .03, (p - H['hand_' + l]).dot((H['hand_' + l] - H['lowerarm_' + l]).normalized()))), 'hand_' + l: q})
SC = cara(CH)
def chorrera(y0, y1, a0, a1, h, n, fase):
    def f(u, v):
        x = (2 * u - 1) * mezcla(a0, a1, v ** .7); y = mezcla(y0, y1, v) + 3.4 * math.cos(2 * math.pi * n * u + fase) * v * v - 6 * abs(2 * u - 1) ** 2 * v; p = SC(x * .8, max(y, 166), 0); return V((x * PX, min(p.y, -.075) - h - .012 * v * (1 - abs(2 * u - 1)) - (.003 + .010 * v) * (1 + math.sin(2 * math.pi * n * u + fase)), alt(y)))
    o = rejilla('chorrera', f, 60, 12, 'lienzo_p'); grosor(saca(o), .003); pesar(o, rigido)
chorrera(152, 207, 5, 17, .016, 3, 0); chorrera(150, 191, 6, 19, .028, 4, 1.2); chorrera(149, 173, 7, 19, .040, 4, 2.2); p = V((0, SC(0, 166).y - .042, alt(150)))
pesar(rejilla('nudo', lambda u, v: p + V((.022 * math.sin(math.pi * v) ** .7 * math.cos(2 * math.pi * u), -.015 * math.sin(math.pi * v) ** .7 * math.sin(2 * math.pi * u), -.018 * math.cos(math.pi * v))) * (1 + .10 * math.sin(6 * math.pi * u + 5 * v)), 20, 10, 'lienzo_p', True), rigido)
# estrella del Águila Negra: ocho haces de rayos, disco naranja con el águila y su orla
c = JF(51, 215, .010); n_ = (JF(51, 215, .03) - c).normalized(); n_ = V((.22, -1, .04)).normalized(); q = mira(c, n_); wp = fijo(c, rigido)
for i in range(8):
    for d, L in ((0, .0560), (-.13, .0470), (.13, .0470), (-.26, .0385), (.26, .0385)):
        a = math.pi * i / 4 + math.pi / 8 * 0 + d; e_ = V((math.cos(a), math.sin(a), 0)); L *= 1 if i % 2 == 0 else .86; pesar(tubo('rayo', [q @ (e_ * .012 + V((0, 0, .004))), q @ (e_ * L * .7 + V((0, 0, .0045 - .008 * abs(d)))), q @ (e_ * L + V((0, 0, .001)))], .004, P_, False, 5, [.0052, .0036, .0010]), wp)
pesar(torno('estrella_d', [(0, .0092), (.0120, .0088), (.0136, .0074), (.0150, .0092), (.0172, .0092), (.0186, .0070), (.0186, -.002)], 26, P_, q), wp); pesar(torno('estrella_n', [(0, .0100), (.0118, .0094), (.0118, .006)], 22, 'naranja_f', q), wp)
def aguila(q, r, mat, w):
    """Águila explayada de radio r en el plano xy de q."""
    t = lambda P, R_: pesar(tubo('aguila', [q @ V((x * r, y * r, z * r)) for x, y, z in P], max(R_) * r, mat, False, 5, [k * r for k in R_]), w)
    t([(0, .42, .10), (0, .10, .14), (0, -.35, .10)], [.12, .20, .10]); t([(0, .38, .12), (.02, .62, .14), (-.12, .74, .12), (-.26, .68, .10)], [.10, .11, .10, .02])
    for s in (1, -1):
        t([(s * .08, .22, .10), (s * .40, .52, .11), (s * .66, .60, .09)], [.13, .10, .06])
        for i in range(5): k = i / 4; t([(s * mezcla(.16, .62, k), mezcla(.18, .56, k), .09), (s * mezcla(.24, .90, k), mezcla(-.34, .10, k), .07)], [.085, .030])
        t([(s * .08, -.28, .09), (s * .30, -.52, .09), (s * .42, -.50, .06)], [.07, .05, .02])
    for x in (-.16, 0, .16): t([(x * .4, -.30, .09), (x, -.78, .07)], [.08, .035])
aguila(q @ Matrix.Translation((0, 0, .0094)), .0112, 'sable_f', wp)

botas_altas(527, (524, 566))

# --- tricornio: el ala se alza por delante y por detrás y cae en pico a los lados
ZB_ = interp((0, .047), (40, .040), (90, .006), (140, -.008), (180, -.012)); BX, BY = CX + .024, CY + .024; g_ = lambda u: abs(((u * 360 + 180) % 360) - 180)
FUE = interp((0, .034), (25, .036), (50, .058), (75, .104), (96, .140), (112, .122), (135, .072), (158, .044), (180, .038)); SUB = interp((0, .110), (22, .112), (42, .100), (62, .062), (82, .020), (98, .000), (110, .012), (128, .070), (146, .122), (162, .142), (180, .148))
NA = 120; F_ = suave([FUE(g_(i / NA)) for i in range(NA)], 4, True); S_ = suave([SUB(g_(i / NA)) for i in range(NA)], 4, True)
def ala_t(u, v, m=0):
    a = 2 * math.pi * u; k = (u * NA) % NA; q = lambda l: mezcla(l[int(k) % NA], l[(int(k) + 1) % NA], k % 1); r = q(F_) * (1 - (1 - v) ** 2.2) + m * .6
    return V(((BX + r) * math.sin(a), CR.y + .004 - (BY + r) * math.cos(a), ZO + ZB_(g_(u)) + q(S_) * v ** 1.6 - .008 * math.sin(math.pi * v) - m * .3))
o = rejilla('ala', ala_t, NA, 12, 'fieltro', True); grosor(o, .006); pesar(o, cabeza); AL = lisa([[ala_t(i / NA, j / 12) for j in range(13)] for i in range(NA)], lambda p: V((p.x, p.y - CR.y, -.6 * math.hypot(p.x, p.y - CR.y))))
relieve('ala_g', lambda u, v, m=0: AL(u, v, m + .0065), [(i / NA, .925) for i in range(NA)], .020, O_, cabeza, .0045, True); pesar(tubo('ala_r', [ala_t(i / NA, 1) for i in range(NA)], .0066, O_, True, 8), cabeza)
pesar(tubo('galon_h', [AL(i / (2 * NA), .895 + .055 * (i % 2), .0105) for i in range(2 * NA)], .0030, O_, True, 4), cabeza)  # la hojarasca bordada del galón
def copa(u, v): a = 2 * math.pi * u; t = v * math.pi / 2; k = math.sin(t) ** .72; zb = ZO + ZB_(g_(u)) - .002; return V((k * (BX + .002) * math.sin(a), CR.y + .004 - k * (BY + .002) * math.cos(a), zb + (ZO + .142 - zb) * max(0, math.cos(t)) ** .80))
o = rejilla('copa', copa, 60, 14, 'fieltro', True); pesar(o, cabeza)
# escarapela plisada, blanca y negra, con su botón de nácar
UE = 26 / 360; c = AL(UE, .86, .012); n_ = (AL(UE, .86, .05) - c); n_ = V((n_.x, n_.y, n_.z * .2)).normalized(); q = mira(c, n_); NE = 48
for k in range(NE): 
    def gajo(u, v, k=k): a = 2 * math.pi * (k + u) / NE; r = mezcla(.012, .041, v); return q @ V((r * math.cos(a), r * math.sin(a), .010 - .006 * v + .0042 * v * (1 if (k + round(u)) % 2 else -1)))
    pesar(rejilla('gajo', gajo, 1, 3, 'lienzo_p' if (k // 4) % 3 == 0 else 'seda_p'), cabeza); grosor(piezas[-1], .002); pesar(piezas[-1], cabeza)
pesar(torno('nacar', [(0, .0205), (.0070, .0190), (.0110, .0145), (.0118, .010)], 18, 'perla', q), cabeza); pesar(torno('nacar_r', [(.0112, .0150), (.0140, .0165), (.0160, .0140), (.0160, .006)], 20, O_, q), cabeza)

# --- peluca empolvada: pelo peinado hacia atrás, tres bucles a cada lado y coleta con lazo
def cap(g): return ZO + interpola([(0, .078), (44, .066), (58, .040), (72, -.004), (96, -.036), (130, -.082), (180, -.104)], abs(g))[0]
m = tinte_pelo(CANAS); concha('casquete', m, cap, .010, .03)
for i in range(130):  # mechones finos: van de la sien a la nuca y se recogen en el lazo
    s = 1 if i % 2 else -1; t0 = random.random(); g0 = mezcla(54, 180, t0); z0 = .022 - .018 * random.random(); P = []
    for j in range(9):
        t = j / 8; g = mezcla(g0, 180, t ** 1.25); a = math.radians(g) * s; k = .009 + .015 * math.sin(math.pi * min(1, t * 1.15)) ** .7 + .003 * (i % 3); z = ZO + mezcla(z0, -.112, t ** mezcla(1.5, .9, t0)); e = math.sqrt(max(.35, 1 - (max(0, z - CR.z) / (CZ + .03)) ** 2)) * (1 - .55 * paso(-.045, -.115, z - ZO)); P.append(V(((CX + k) * e * math.sin(a), CR.y - (CY + k) * mezcla(1, e, .5) * math.cos(a), z)))
    mechon('peinado', P, .0092 * random.uniform(.8, 1.15), cabeza, tuple(x * random.uniform(.80, 1.06) for x in CANAS), .10, .75, 4)
for s in (1, -1):
    for b_, (z, x, r, L) in enumerate(((-.020, .019, .0245, .066), (-.060, .025, .0240, .074), (-.096, .014, .0195, .058))):
        c0 = V((s * (CX + x), CR.y - .020 + .010 * b_, ZO + z)); ej = V((s * .10, 1, -.10)).normalized(); lat = ej.orthogonal().normalized(); al = ej.cross(lat)
        f0 = random.uniform(0, 6.28); gira = lambda a, y, k: c0 + ej * y + (lat * math.cos(a) + al * math.sin(a)) * k; panza = lambda y: r * (1 - .22 * abs(2 * y / L) ** 2.5); tono = random.uniform(.88, 1.0)
        pesar(rejilla('bucle_b', lambda u, v: gira(2 * math.pi * u, (v - .5) * L, panza((v - .5) * L) - .003), 18, 6, m, True), cabeza)
        for k in range(11):  # el pelo peinado alrededor del rollo, en mechas casi hundidas
            y_ = (k / 10 - .5) * L * .97; P = [gira(f0 + .5 * math.sin(k) + s * 6.0 * j / 11, y_ + .0022 * math.sin(j * .9 + k), panza(y_) - .0044 + .0012 * math.sin(k * 2.4)) for j in range(12)]; mechon('bucle', P, .0060, cabeza, tuple(x_ * tono * random.uniform(.90, 1.06) for x_ in CANAS), .10, .4, 4)
        for e_ in (-1, 1):  # la espiral de cada punta
            for q_ in range(2): mechon('bucle_n', [gira(f0 + 3.1 * q_ + s * e_ * 7.5 * t, e_ * L * (.45 + .03 * t), panza(L / 2) * (.95 - .90 * t)) for t in [j / 10 for j in range(11)]], .0062, cabeza, tuple(x_ * tono * (.96 - .06 * q_) for x_ in CANAS), .10, .5, 4)
L0 = V((0, CR.y + CY + .010, ZO - .112)); lazo(L0 + V((0, .010, 0)), 'seda_p')
PC = [L0 + V((0, .006 + .034 * math.sin(math.pi * .62 * t), -.155 * t)) for t in [i / 20 for i in range(21)]]; TC = lambda t: PC[min(20, round(t * 20))]
for k in range(8): a0 = 2 * math.pi * k / 8; mechon('coleta', [p + V((math.cos(a0 + 2.2 * i / 20), math.sin(a0 + 2.2 * i / 20), 0)) * (.0105 * (.75 + .6 * math.sin(math.pi * min(1, .15 + i / 22)))) for i, p in enumerate(PC)], .0088, cuello_, tuple(x * random.uniform(.82, 1.05) for x in CANAS), .1, .8, 5)
pesar(tubo('coleta_n', PC, .010, m, False, 8, [.010 * (.8 + .5 * math.sin(math.pi * min(1, .15 + i / 24))) for i in range(21)]), cuello_)

# --- bastón: el centro del puño dorado queda en el de la mano; animar.py lo deja correr por ella. Va aparte, en su hueso
q = agarre('r'); wa = en('arma'); LB = .985
def vara(nombre, perfil, mat, seg=20): return pesar(torno(nombre, perfil, seg, mat, q), wa)
vara('vara', [(0, -LB + .05), (.0098, -LB + .05), (.0110, -.70), (.0128, -.30), (.0138, -.085), (0, -.085)], 'caoba', 14); vara('contera', [(0, -LB), (.0105, -LB), (.0122, -LB + .008), (.0112, -LB + .014), (.0118, -LB + .046), (.0136, -LB + .050), (.0136, -LB + .058), (.0100, -LB + .060)], O_)
vara('collarin', [(.013, -.106), (.0185, -.105), (.0195, -.100), (.0175, -.096), (.0175, -.074), (.0205, -.071), (.0215, -.066), (.0190, -.061), (.0220, -.056), (.0220, -.050), (.0185, -.046), (.0165, -.036), (0, -.036)], O_, 24)
RP = .041; vara('puno_b', [(RP * math.sin(math.pi * i / 16), -RP * math.cos(math.pi * i / 16)) for i in range(17)], O_, 28)
for y_ in (1, -1):  # el águila en una cara y el laurel que la rodea
    F = q @ Matrix.Translation((0, y_ * RP * .90, 0)) @ Matrix.Rotation(-math.pi / 2 * y_, 4, 'X')
    F = F @ Matrix.Rotation(0 if y_ > 0 else math.pi, 4, 'Z')
    if y_ < 0: aguila(F, .027, 'sable_f', wa)
for i in range(18):
    a = 2 * math.pi * i / 18
    for l_ in (1, -1): d = V((math.cos(a), .16 * l_ - .30, math.sin(a))).normalized(); d2 = V((math.cos(a + .32), .34 * l_ - .30, math.sin(a + .32))).normalized(); pesar(tubo('laurel_b', [q @ (d * (RP + .001)), q @ ((d + d2) * .5 * (RP + .0040)), q @ (d2 * (RP + .001))], .005, O_, False, 4, [.0024, .0056, .0014]), wa)
sin_piel(1.94); quitar(bpy.data.objects['chaleco'], lambda p: p.y > .02 or abs(p.x) > .135); quitar(bpy.data.objects['calzones'], lambda p: p.z > alt(430) and 65 < abs(math.degrees(math.atan2(p.x, -p.y))) < 150); quitar(cuerpo, lambda p: p.z > ZO + .070)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
