# Viste al granadero prusiano de la escolta de Federico según las vistas de Diego: morrión de piel de oso con borla roja, casaca azul de vueltas rojas, correaje blanco cruzado, cartuchera, polainas abotonadas y su mosquete.
from prusia import *
material('oso', 'tela', (.012, .013, .017), (.040, .042, .052)); material('nogal_p', 'madera', (.105, .040, .016), (.30, .135, .058)); material('acero_p', 'metal', (.16, .165, .175), (.46, .47, .49))
B_ = 'laton_p'; PELO = (.060, .036, .022); random.seed(9); ACABADO['cejas'] = (.55, .45, .38)

KZ = calzon(524, 'lienzo_p'); CH = chaleco(KZ, B_, 'lienzo_p')
JA, JF, JT, BM = casaca('rojo_p', B_, interp((150, 14), (180, 14), (220, 9), (250, 11), (300, 19), (350, 31)), interp((150, 37), (180, 36), (230, 38), (300, 48), (350, 57)), 350, 477, 64, (12, 30), (0, 2, 0, 46, 322, .16), 1.0, 7)
corbatin(); cuello('rojo_p', 20, .95, .006)
for l in 'lr': S = cana(l, 'lowerarm', 'hand', .90, 1.02, .016); chapa('puno_c', S, 'lienzo_p', en('lowerarm_' + l), 36, 4, g=.004)
botas_altas(522, None, B_)

# --- correaje: dos bandas blancas cruzadas sobre el pecho y la espalda, tensas de una prenda a otra
def banda(s, ancho=.021, NB=72):
    P0, P1 = V((s * .150, .01, 0)), V((-s * .215, .02, alt(324))); P0.z = caer(P0.x, P0.y, .004, [JA]); C = (P0 + P1) / 2; d = (P0 - P1).normalized(); lat = V((d.z, 0, -d.x)); F = []
    for j in range(5):
        o = C + lat * mezcla(-ancho, ancho, j / 4); Q = []
        for i in range(NB):
            a = 2 * math.pi * i / NB; e = d * math.cos(a) + V((0, 1, 0)) * math.sin(a); r = max([(k[0] - o).dot(e) for t in (JA, CH) if (k := t.ray_cast(o + e * .6, -e))[0]], default=.1) + (.021 if e.y < -.3 else .016); Q.append(V((r * math.cos(a), r * math.sin(a))))
        R = []
        for i, q_ in enumerate(Q):  # la envolvente: el cuero salta los huecos
            u_ = q_.normalized(); R.append(max([q_.length] + [k for g in range(1, 14) for A, B in ((Q[(i - g) % NB], Q[(i + g) % NB]),) if abs(den := u_.x * (B.y - A.y) - u_.y * (B.x - A.x)) > 1e-6 and (k := (A.x * B.y - A.y * B.x) / den) < q_.length + .05]))
        F.append(suave(R, 2, True))
    F = [[(F[max(0, j - 1)][i] + F[j][i] * 2 + F[min(4, j + 1)][i]) / 4 for i in range(NB)] for j in range(5)]
    P = [[C + lat * mezcla(-ancho, ancho, j / 4) + (d * math.cos(a) + V((0, 1, 0)) * math.sin(a)) * F[j][i] for j in range(5)] for i in range(NB) for a in (2 * math.pi * i / NB,)]
    S = lisa(P, lambda p: p - C - d * (p - C).dot(d) * .4); chapa('banda', S, 'lienzo_p', lana, NB, 4, g=.005)
    for v in (.06, .94): relieve('banda_r', S, [(i / NB, v) for i in range(NB)], .0052, 'lienzo_p', lana, .0024, True)
    return S
S1, S2 = banda(-1), banda(1)
for S in (S1, S2):  # hebilla de latón en cada banda, sobre la espalda
    c, p = S(.36, .5, .006), S(.36, .5, .02); marco_h(c, p - c, S(.37, .5) - S(.35, .5), .017, .029, B_, lana, .0034)
# cartuchera negra en la cadera derecha, algo atrás
d = V((-1, .42, 0)).normalized(); z = alt(366); k = JA.ray_cast(d * .6 + V((0, 0, alt(340))), -d); r = .6 - k[3] + .020; f_ = V((0, 0, 1)).cross(d); M_ = Matrix((f_, d, V((0, 0, 1)))).transposed().to_4x4(); wc = fijo(d * r + V((0, 0, z)), tronco); en_ = lambda x, y, z_: Matrix.Translation(d * (r + .024 + y) + V((0, 0, z + z_)) + f_ * x) @ M_
bloque('cartuchera', 'bota_p', en_(0, 0, 0), (.118, .046, .100), wc, .008)
tapa = lambda u, v: en_((u - .5) * .130, (.027 + .003 * math.sin(math.pi * u)) if v > .34 else mezcla(-.024, .027, v / .34), .054 if v < .34 else .054 - .082 * ((v - .34) / .66) + .012 * abs(2 * u - 1) ** 3 * (v - .34) / .66).translation
o = rejilla('tapa', tapa, 12, 12, 'bota_p'); saca(o); grosor(o, .005); pesar(o, wc); linea('tapa_r', [tapa(i / 12, 1) for i in range(13)], 'bota_p', .003, wc)
pesar(torno('chapa_c', [(0, .006), (.012, .005), (.016, .002), (.016, -.004)], 18, B_, en_(0, .033, .006) @ Matrix.Rotation(-math.pi / 2, 4, 'X')), wc)

# --- morrión de piel de oso, algo vencido hacia atrás, con la borla roja
ALTO = .262
def oso(u, v, m=0):
    a = 2 * math.pi * u; k = interpola([(0, 1), (.25, 1.07), (.55, 1.0), (.82, .84), (.94, .62), (1, .12)], v)[0]; z = mezcla(ZO + .040 - .030 * paso(.6, -1, math.cos(a)), ZO + .040 + ALTO, v)
    return V(((CX + .020) * k * math.sin(a), CR.y + .040 * v - (CY + .018) * k * math.cos(a), z)) + V((math.sin(a), -math.cos(a), .3 * v)) * m
o = rejilla('morrion', lambda u, v: oso(u, v), 40, 18, 'oso', True); pesar(o, cabeza)
R_ = []
for i in range(1900):
    u, v = random.random(), random.random() ** .85 * .97; p = oso(u, v, -.003); n = V((math.sin(2 * math.pi * u), -math.cos(2 * math.pi * u), .15)); R_.append((p, n * .55 + V((random.uniform(-.35, .35), random.uniform(-.2, .2), random.uniform(-1.2, -.5)))))
pelaje('piel_oso', R_, (.030, .031, .040), .034, cabeza, .0062, .006, .35)
c = oso(0, 1); c = V((0, c.y + .006, c.z - .012)); Q_ = []
for i in range(420):
    a, b = random.uniform(0, 6.283), random.uniform(-.35, 1); d_ = V((math.cos(a) * math.sqrt(1 - b * b), math.sin(a) * math.sqrt(1 - b * b), b)); Q_.append((c + V((d_.x * .038, d_.y * .038, d_.z * .020)), d_ + V((0, 0, .35))))
esfera('borla', c, .040, 'rojo_p', cabeza, (1, 1, .55)); pelaje('borla_p', Q_, (.42, .020, .018), .040, cabeza, .0058, .008, .3)

# --- pelo castaño recogido en coleta con lazo, y bigote
m = tinte_pelo(PELO); concha('casquete', m, lambda g: ZO + interpola([(0, .078), (52, .070), (64, .010), (76, -.030), (92, -.022), (110, -.050), (140, -.085), (180, -.100)], abs(g))[0], .006, .01)
for i in range(110):
    s = 1 if i % 2 else -1; t0 = random.random(); g0 = mezcla(66, 180, t0); z0 = .055 - .03 * random.random(); P = []
    for j in range(10):
        t = j / 9; a = math.radians(mezcla(g0, 180, t ** 1.2)) * s; k = .009 + .005 * math.sin(math.pi * t) + .002 * (i % 3); z = ZO + mezcla(z0, -.106, t ** mezcla(1.4, .9, t0)); e = 1 - .50 * paso(-.045, -.110, z - ZO); P.append(V(((CX + k) * e * math.sin(a), CR.y - (CY + k) * mezcla(1, e, .5) * math.cos(a), z)))
    mechon('peinado', P, .0068 * random.uniform(.8, 1.15), cabeza, tuple(x * random.uniform(.75, 1.25) for x in PELO), .2, .75, 4)
L0 = V((0, CR.y + CY + .006, ZO - .108)); lazo(L0 + V((0, .010, 0)), 'seda_p', .046, .070)
for k in range(9):
    a0 = 2 * math.pi * k / 9; mechon('coleta', [L0 + V((math.cos(a0) * .012 * (1 + .5 * math.sin(3 * t)) + .006 * math.sin(k + 4 * t) * t, .008 + math.sin(a0) * .010 + .030 * t, -.135 * t * random.uniform(.96, 1.04))) for t in [i / 12 for i in range(13)]], .0082, cuello_, tuple(x * random.uniform(.75, 1.25) for x in PELO), .2, .8, 5)
bigotes((.075, .042, .024), .020, 46, -.60)

# --- mosquete: caja de nogal hasta cerca de la boca, llave de chispa, tres abrazaderas y baqueta. x a la derecha, y hacia abajo, z hacia la boca
q = agarre('r'); BOCA, CUL = .870, -.350; wa = en('arma'); e = lambda x, y, z: q @ V((x, y, z)); FIN = .770
CAJA = [(CUL, .060, .0190, .0560), (CUL + .012, .060, .0205, .0575), (-.200, .038, .0195, .0400), (-.100, .016, .0170, .0255), (-.030, .003, .0160, .0195), (.040, .002, .0195, .0225), (.110, .003, .0205, .0240), (.220, .006, .0190, .0215), (.400, .008, .0170, .0180), (.700, .007, .0150, .0155), (FIN, .006, .0145, .0145)]
sg = lambda x: math.copysign(abs(x) ** .72, x)
def caja(u, v): z = mezcla(CUL, FIN, v ** .9); c, w, h = interpola(CAJA, z); a = 2 * math.pi * u; return e(w * sg(math.cos(a)), c + h * sg(math.sin(a)), z)
pesar(rejilla('caja', caja, 18, 44, 'nogal_p', True), wa)
for z0, m_ in ((CUL, B_), (FIN, 'nogal_p')): c, w, h = interpola(CAJA, z0); pesar(rejilla('caja_t', lambda u, v: e(w * v * sg(math.cos(2 * math.pi * u)), c + h * v * sg(math.sin(2 * math.pi * u)), z0), 18, 2, m_, True), wa)
eje_ = lambda y: q @ Matrix.Translation((0, y, 0)); gira_ = lambda nombre, y, perfil, mat, seg=16: pesar(torno(nombre, perfil, seg, mat, eje_(y)), wa)
gira_('canon', -.017, [(0, .060), (.0160, .060), (.0165, .075), (.0150, .220), (.0132, .500), (.0122, BOCA - .003), (.0110, BOCA), (.0085, BOCA), (.0080, BOCA - .05), (0, BOCA - .05)], 'acero_p', 18)
for z0, L in ((.300, .020), (.520, .020), (.735, .042)):  # abrazaderas, con el anillo de la correa
    c, w, h = interpola(CAJA, z0); f = lambda u, v: (lambda a: e((w + .0032) * sg(math.cos(a)), mezcla(c - .010, c, .5) + (h + .0085) * sg(math.sin(a)), z0 + (v - .5) * L))(2 * math.pi * u); o = rejilla('abrazadera', f, 20, 4, B_, True); grosor(o, .0022); pesar(o, wa)
    for v in (0, 1): pesar(tubo('abrazadera_r', [f(i / 20, v) for i in range(20)], .0022, B_, True, 5), wa)
    if z0 < .7: pesar(tubo('anilla', [e(.010 * math.cos(a), c + h + .018 + .011 * math.sin(a), z0) for a in [2 * math.pi * i / 14 for i in range(14)]], .0024, B_, True, 5), wa)
gira_('baqueta', .026, [(0, .330), (.0036, .330), (.0036, BOCA - .025), (.0062, BOCA - .018), (.0062, BOCA - .004), (0, BOCA - .003)], 'acero_p', 8)
def platina(u, v): t = 2 * u - 1; h = .0165 * (1 - abs(t) ** 5) ** .5 + .0002; return e(.0200 + .0028 * (1 - abs(2 * v - 1) ** 4), .002 + .006 * t * t + h * (2 * v - 1), mezcla(-.010, .160, u))
o = rejilla('platina', platina, 22, 6, 'acero_p'); grosor(o, .003); pesar(o, wa)
pie = suave([e(.0290, *p) for p in ((.004, .050), (-.012, .046), (-.028, .040), (-.040, .046), (-.046, .058))], 1); pesar(tubo('pie_gato', pie, .0052, 'acero_p', False, 7), wa); pesar(tubo('quijada', [e(.0290, -.044, .052), e(.0290, -.040, .078)], .0075, 'acero_p', False, 7), wa); pesar(tubo('pedernal', [e(.0290, -.040, .074), e(.0290, -.037, .092)], .005, 'lienzo_p', False, 5), wa); pesar(tubo('cresta_g', [e(.0290, -.050, .056), e(.0290, -.066, .050), e(.0290, -.070, .042)], .0030, 'acero_p', False, 5), wa)
pesar(tubo('rastrillo', suave([e(.0285, *p) for p in ((-.050, .102), (-.034, .106), (-.022, .112), (-.018, .126))], 1), .0060, 'acero_p', False, 6), wa); pesar(tubo('cazoleta', [e(.0215, -.012, .108), e(.0355, -.012, .108)], .0080, B_, False, 9), wa); pesar(tubo('muelle', suave([e(.0265, *p) for p in ((-.006, .118), (-.002, .150), (.004, .118))], 1), .0026, 'acero_p', False, 5), wa)
pesar(tubo('guardamonte', suave([e(0, y, z) for y, z in ((.024, .120), (.030, .080), (.048, .060), (.052, .030), (.044, .006), (.028, -.012), (.026, -.050))], 1), .0044, B_, False, 8), wa); pesar(tubo('gatillo', [e(0, .020, .038), e(0, .034, .034), e(0, .042, .038)], .0028, 'acero_p', False, 6), wa)
gira_('cantonera', .060, [(0, CUL - .003), (.018, CUL - .003), (.020, CUL + .001)], B_, 14)

sin_piel(1.92); quitar(bpy.data.objects['chaleco'], lambda p: p.y > .02 or abs(p.x) > .135); quitar(bpy.data.objects['calzones'], lambda p: p.z > alt(440) and 50 < abs(math.degrees(math.atan2(p.x, -p.y))) < 150); quitar(cuerpo, lambda p: p.z > ZO + .062)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
