# Viste al general MacArthur según las vistas de Diego: camisa caqui abierta y remangada con tres estrellas en el cuello, pantalón de pinzas, cinturón de cuero, gorra bordada en oro, gafas de aviador y pipa de mazorca. La Colt es la de Eisenhower y también sale del bolsillo solo para disparar.
from oficial import *
CAMISA, PANT, CINTO, MADERA = 'camisa_m', 'pantalon_m', 'cinto_m', 'cerezo_m'
material(CAMISA, 'tela', (.180, .127, .065), (.336, .250, .140)); material(PANT, 'tela', (.156, .109, .055), (.299, .219, .120)); material('pantalon_n', 'tela', (.156, .109, .055), (.299, .219, .120), limpio=True)  # entrepierna, como la de Eisenhower
material('gorra_m', 'tela', (.147, .103, .051), (.277, .202, .110)); material('banda_m', 'tela', (.040, .022, .012), (.100, .058, .032)); material(CINTO, 'cuero', (.034, .014, .008), (.112, .046, .025), rug=(.30, .45)); material(CUERO, 'cuero', (.026, .012, .009), (.080, .036, .026), rug=(.28, .42)); material('hilo_e', 'tela', (.110, .078, .040), (.220, .162, .090)); material('raya_e', 'tela', (.120, .086, .045), (.235, .175, .100)); material('boton_e', 'laca', (.150, .100, .050), (.300, .215, .120))
material('cristal_m', 'laca', (.006, .016, .010), (.018, .042, .026)); material('mazorca_m', 'cuero', (.30, .16, .038), (.70, .47, .165), rug=(.45, .65)); material(MADERA, 'madera', (.20, .095, .035), (.44, .25, .11)); material('boquilla_m', 'laca', (.014, .012, .012), (.045, .038, .036)); material('ceniza_m', 'cuero', (.030, .018, .012), (.085, .052, .035))
ACABADO['piel'] = dict(valor=.86, sat=1.04, tinte=(1., .86, .75)); ACABADO['cejas'] = (6, 5.4, 4.8); ACABADO['ojos'] = (.55, .42, .30); random.seed(6)

# --- camisa: suelta, ahuecada sobre el cinturón, con el cuello abierto hasta el segundo botón y las mangas dobladas en el codo
def holgura(c, n):
    y = 705 - c.z / PX; b = por_brazo(c)
    if b < .15: return .004 + .026 * paso(195, 258, y) * (1 - paso(270, 286, y)) + .005 * noise.noise(V((c.x * 12, c.y * 12, c.z * 20))) * paso(165, 230, y) + .004 * math.sin(c.x * 95 + 3 * noise.noise(c * 9)) * paso(238, 268, y) - .004 * paso(278, 288, y)
    return .008 * paso(.05, .5, b) + .007 * noise.noise(V((c.x * 15, c.y * 9, c.z * 26))) * (1 + math.exp(-((b - .8) / .25) ** 2))
prenda('camisa', CAMISA, alt(292), ZN + .006, .013, 1.15, (.062, .050), 9, holgura)
def por_manga(p): l = 'l' if p.x > 0 else 'r'; h = H['upperarm_' + l]; d = H['lowerarm_' + l] - h; return (p - h).dot(d) / d.length_squared if abs(p.x) > abs(h.x) + .03 else 0
quitar(bpy.data.objects['camisa'], lambda p: por_manga(p) > .88); JA = vestir('camisa')
pesar(bpy.data.objects['camisa'], lambda p: lana(p) if por_manga(p) < .72 else {'upperarm_' + 'rl'[p.x > 0]: 1})  # la manga acaba dentro de su vuelta y se mueve con ella
AB = [(120, 32), (140, 28), (160, 21), (185, 5)]; abre = lambda z: interpola(AB, 705 - z / PX)[0] * PX if z > alt(185) else -1  # abertura del cuello: fila y media anchura; las solapas tapan el corte
quitar(bpy.data.objects['camisa'], lambda p: p.y < 0 and abs(p.x) < abre(p.z))
EN = [JA, arbol]
def en_c(x, y, sep=.004, sup=None): return V((ex(x), min((q[0].y - (.010 if t is arbol else 0) for t in EN if (q := t.ray_cast(V((ex(x), -.8, alt(y))), V((0, 1, 0))))[0]), default=-.05) - sep, alt(y)))  # lo primero que se encuentra: la camisa o el pecho
dos = lambda s, A, B: lambda u, v: (lambda a, b: (lado(s, mezcla(a[0], b[0], u)), mezcla(a[1], b[1], u)))(tramo2(A, v), tramo2(B, v))  # trozo entre dos quebradas
for s in (1, -1):
    f = dos(s, [(22, 142), (16, 158), (9, 173), (-1, 189)], [(33, 158), (31, 166), (18, 178), (2, 191)]); parche('solapa', f, CAMISA, 10, 22, .008, .10, donde=en_c); linea('solapa_h', [en_c(*f(.90, t / 24), .0078) for t in range(3, 23)])
cuello_vuelto_(CAMISA)
for s in (1, -1):
    f = dos(s, [(22, 128), (24, 145), (31, 160)], [(41, 137), (46, 154), (52, 175)]); parche('hoja', f, CAMISA, 10, 12, .018, .07, donde=en_c); linea('hoja_h', [en_c(*f(.92, t / 12), .0186) for t in range(2, 12)] + [en_c(*f(t / 10, .94), .0186) for t in range(9, 0, -1)])
    for i in range(3):  # las tres estrellas del cuello
        q = [en_c(*f(.52 + a, .38 + .21 * i + b), .019) for a, b in ((0, 0), (.2, 0), (0, .12))]; n = (q[1] - q[0]).cross(q[2] - q[0]); n = n if n.y < 0 else -n; estrella(q[0], n, .0155, PLATA, fijo(q[0], rigido), .42, V((0, 0, 1)))
    B = lambda u, v: (lado(s, mezcla(17, 62 - 3 * v, u)), mezcla(200, 252 - 6 * max(0, abs(2 * u - 1) - .7) / .3, v)); parche('bolsillo', B, CAMISA, 22, 14, .005, .07)
    T_ = lambda u, v: (lado(s, mezcla(16, 63, u)), mezcla(197 + 1.5 * u, 210 + 6 * max(0, 1 - abs(2 * u - 1) / .45) ** 1.2 + 2 * abs(2 * u - 1) ** 6, v)); parche('tapa', T_, CAMISA, 20, 6, .011, .08); linea('tapa_h', [en_f(*T_(mezcla(.05, .95, i / 20), .88), .0112) for i in range(21)])
    linea('bolsillo_h', [en_f(*B(a, b), .0055) for a, b in [(.05, .3 + .65 * i / 8) for i in range(9)] + [(.05 + .9 * i / 10, .95) for i in range(1, 10)] + [(.95, .95 - .65 * i / 8) for i in range(9)]])
    p = en_f(lado(s, 40), 210.5, .0115); boton(p, frente(p), .0080)
    linea('canesu', [en_t(259 + s * x, 163 - .04 * x, .001) for x in range(0, 74, 4)])
parche('tapeta', lambda u, v: (mezcla(252, 266, u), mezcla(187, 287, v)), CAMISA, 8, 24, .005, .10); [linea('tapeta_h', [en_f(x, y, .0046) for y in range(192, 284, 4)]) for x in (253.5, 264.5)]
for y in (196, 225, 254): p = en_f(259, y, .0048); boton(p, frente(p), .0075)
for l in 'lr':  # la vuelta de la manga, por encima del codo para que no se doble con él
    w = lambda p, l=l: {'upperarm_' + l: 1}; S = cana(l, 'upperarm', 'lowerarm', .74, .99, .019, lambda t: .004 + .005 * math.sin(math.pi * t)); chapa('vuelta_m', S, CAMISA, w, 40, 8, g=.010)
    for v in (.06, .52, .93): linea('vuelta_h', [S(i / 40, v + .02 * math.sin(i * .8), .0010) for i in range(40)], peso=w, cierra=True)

# --- pantalón holgado con pinzas, bragueta, bolsillos detrás y cinturón con trabillas
PA = pantalon_recto(PANT, 'pantalon_n', 1.07, 288); wpa = como(bpy.data.objects['pantalon']); pa = lambda x, y, cara=-1, sep=.001: ante(PA, ex(x) * -cara, alt(y), sep, cara)
linea('bragueta', suave([pa(268, y) for y in range(306, 362, 4)] + [pa(268 - k, 362 + 1.2 * k) for k in range(2, 10, 2)], 1), peso=wpa)
for s in (1, -1): pesar(tubo('bolsillo_t', [pa(259 + s * x, 318 - .04 * x, 1) for x in range(14, 47, 4)], .0024, PANT, False, 5), wpa); p = pa(259 + s * 30, 324, 1, .0005); boton(p, V((0, 1, 0)), .0065, fijo(p, wpa))
CI = cinturilla(285.5, 300); o = rejilla('cinto', CI, 96, 6, CINTO, True); grosor(o, .005); pesar(o, tronco)
for v in (.12, .88): linea('cinto_h', [CI(i / 96, v, .0056) for i in range(96)], peso=tronco, cierra=True)
for a in (.075, .19, .32, .44, .56, .68, .81, .925): pesar(saca(rejilla('trabilla', lambda u, v: CI(a + (u - .5) * .016, mezcla(-.28, 1.28, v), .006 + .004 * (0 < v < 1)), 3, 8, PANT)), tronco)
p = CI(0, .5, .010); marco_h(p, V((0, -1, 0)), V((1, 0, 0)), .025, .023, ORO, tronco, .0034)
for s in (1, -1):
    for x in (16, 30): pesar(tubo('pinza', [pa(259 + s * (x + .05 * (y - 300)), y, -1, .0005 - .0007 * i) for i, y in enumerate(range(301, 402, 10))], .006, PANT, False, 8, [.0062 * (1 - i / 11) + .0004 for i in range(11)]), wpa)  # el lomo de cada pinza, que se deshace hacia el muslo
zapatos_cordones()

# --- gorra: alta por delante y vencida hacia la nuca, con hojas de roble bordadas en la cinta y en la visera
ARO = [(243, 74.5, 34.5, 37, .347), (246, 61, 35.5, 37.5, .42), (251, 58, 41.5, 40, .57), (255, 54, 44.5, 41.5, .64), (255, 51, 43.6, 40.8, .64), (253, 45, 34, 32, .60), (250, 41, 19, 18, .54), (249, 40, .1, .1, .54)]
cinta_, visera_, GO = gorra(ARO, 'gorra_m', 'gorra_m'); LB = 68 / 360; ejg = lambda p: V((0, CR.y, p.z))
o = rejilla('banda_g', lambda u, v: cinta_(mezcla(-LB, LB, u), mezcla(.02, .98, v), .0045 + .0007 * (round(v * 16) % 2)), 60, 16, 'banda_m'); pesar(saca(o), cabeza); BA = superficie('banda_g'); VI = superficie('visera')
pesar(tubo('ribete_g', [cinta_(mezcla(-LB, LB, i / 60), .05, .006) for i in range(61)], .0032, CUERO, False, 6), cabeza)
for s in (1, -1):
    P = [cinta_(s * mezcla(LB * .90, .018, i / 30), .50 + .10 * math.sin(math.pi * i / 30), .005) for i in range(31)]; rama(P, 8, .0190, .0074, BA, cabeza, ejg, 32, .0022, .04, .0050, ORO)
    P = [visera_(.5 + s * mezcla(.40, .06, i / 30), .66, .004) for i in range(31)]; rama(P, 7, .0215, .0092, VI, cabeza, lambda p: p - V((0, 0, 1)), 32, .0022, .04, .0045, ORO)
    p = cinta_(s * (LB + .006), .30, .006); boton_gorra(p, cinta_(s * LB, .3, .03) - cinta_(s * LB, .3))
gran_sello(GO, 11)
canas([(0, .080), (48, .072), (60, .030), (70, .000), (80, -.030), (86, -.022), (94, .016), (106, .012), (118, -.040), (150, -.082), (180, -.086)]); quitar(piezas[-1], lambda p: p.z > ZO + .052)

# --- gafas de aviador: cristales verdes en forma de gota, montura y patillas doradas
GY = CR.y - CY - .016; GZ = ZO - .003; GOTA = [(0, .0195), (30, .0220), (60, .0268), (85, .0285), (110, .0282), (140, .0275), (165, .0268), (190, .0252), (220, .0232), (250, .0222), (280, .0232), (310, .0232), (335, .0205), (360, .0195)]  # radio según el ángulo: 0 arriba, 90 hacia la sien
def cristal(s, a, k, m=0): r = interpola(GOTA, math.degrees(a))[0] * k; x, z = r * math.sin(a), r * math.cos(a); return V((s * (.0340 + x), GY + 1.6 * (.0340 + x) ** 2 - .004 * (1 - k * k) - m, GZ + z))
for s in (1, -1):
    pesar(saca(rejilla('cristal', lambda u, v: cristal(s, 2 * math.pi * (u % 1), max(.01, v)), 32, 6, 'cristal_m', True)), cabeza); pesar(tubo('montura', [cristal(s, 2 * math.pi * i / 32, 1, .0005) for i in range(32)], .0016, ORO, True, 6), cabeza)
    b = cristal(s, math.radians(75), 1.02); oreja = V((s * (CX + .004), CR.y + .008, ZO + .004)); pesar(tubo('patilla', [b, V((s * (CX + .003), b.y + .022, b.z)), oreja, oreja + V((-s * .002, .016, -.014))], .0018, ORO, False, 6), cabeza)
for z, x in ((.0175, .020), (.0075, .011)): pesar(tubo('puente', [V((x * k, GY - .001 - .002 * (1 - k * k), GZ + z + .002 * (1 - k * k))) for k in (-1, -.5, 0, .5, 1)], .0016, ORO, False, 6), cabeza)

# --- pipa de mazorca, en la comisura derecha
b = en_c(259 - 5.5, 109.5, -.008); q = b + V((-.080, -.062, -.026)); d = (q - b).normalized(); L_ = (q - b).length; eP = Matrix.Translation(b) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
pesar(torno('boquilla', [(0, 0), (.0046, .001), (.0036, .006), (.0040, .020), (.0052, L_ * .46), (0, L_ * .46)], 14, 'boquilla_m', eP), cabeza); pesar(torno('cana_p', [(0, L_ * .45), (.0048, L_ * .45), (.0050, L_), (0, L_)], 14, MADERA, eP), cabeza)
o_ = q + d * .014 + V((0, 0, -.012)); PF = [(0, .0150), (.10, .0168), (.45, .0192), (.80, .0188), (1, .0172)]
def grano(u, v): a = 2 * math.pi * u; z = v * 11; r = interpola(PF, v)[0] + .0016 * (abs(math.sin(9 * a + .5 * math.pi * (int(z) % 2))) * abs(math.sin(math.pi * z))) ** .6; return o_ + V((r * math.sin(a), -r * math.cos(a), .058 * v))
o = rejilla('mazorca', grano, 108, 66, 'mazorca_m', True); pesar(o, cabeza)
pesar(torno('cazoleta', [(.0176, .057), (.0168, .0595), (.0135, .0595), (.0128, .056)], 24, 'mazorca_m', Matrix.Translation(o_)), cabeza); pesar(torno('ceniza', [(.0131, .058), (.0125, .046), (0, .044)], 20, 'ceniza_m', Matrix.Translation(o_)), cabeza); pesar(torno('fondo_p', [(.0152, .000), (.012, -.002), (0, -.002)][::-1], 20, 'mazorca_m', Matrix.Translation(o_)), cabeza)
colt()

quitar(cuerpo, lambda p: .02 < p.z < alt(200) and (por_brazo(p) < .76 or p.z < alt(400) and por_brazo(p) < 1.5) or p.z < .13 or .25 < por_brazo(p) < .76 or abs(p.x) > .10 and p.z < ZN - .04 and por_brazo(p) < .76 or p.y > 0 and p.z < ZN - .05 and por_brazo(p) < .76 or p.z > ZO + .052)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
