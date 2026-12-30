# Viste al general Eisenhower según las vistas de Diego: la guerrera corta que lleva su nombre, camisa y corbata, pantalón de lana con raya, zapatos marrones y gorra de plato con el águila. La Colt 1908 sale del bolsillo solo para disparar.
from oficial import *
LANA, KAKI, PANT = 'lana_e', 'kaki_e', 'pantalon_e'
material(LANA, 'tela', (.052, .038, .015), (.118, .088, .036)); material(KAKI, 'tela', (.25, .175, .085), (.46, .345, .185)); material(PANT, 'tela', (.150, .108, .072), (.300, .225, .160)); material('pantalon_i', 'tela', (.150, .108, .072), (.300, .225, .160), limpio=True)  # entrepierna: los muslos se tocan en reposo y el horneado la dejaría negra
material('cinta_e', 'tela', (.040, .029, .011), (.090, .066, .027))
for n, c in dict(rojo_e=(.46, .020, .020), blanco_e=(.74, .72, .66), azul_e=(.020, .065, .36), amarillo_e=(.62, .36, .05), verde_e=(.05, .16, .05)).items(): material(n, 'tela', tuple(x * .55 for x in c), c)
ACABADO['piel'] = dict(valor=.88, sat=1.02, tinte=(1., .87, .77)); ACABADO['cejas'] = (9, 8.2, 7.4); ACABADO['ojos'] = (.62, .74, .92); random.seed(6)

# --- guerrera: corta, ahuecada sobre la pretina y con arrugas en los codos
def holgura(c, n):
    y = 705 - c.z / PX; b = por_brazo(c)
    if b < .15: return .008 + .040 * paso(195, 256, y) * (1 - paso(266, 284, y)) + .004 * noise.noise(V((c.x * 12, c.y * 12, c.z * 22))) * paso(170, 230, y) - .004 * paso(276, 284, y)
    return .006 * paso(.05, .5, b) - .003 * paso(1.6, 1.9, b) + .007 * noise.noise(V((c.x * 15, c.y * 9, c.z * 26))) * (1 + 1.4 * math.exp(-((b - 1) / .3) ** 2))
prenda('guerrera', LANA, alt(286), ZN + .006, .016, 1.90, (.062, .050), 9, holgura); pesar(bpy.data.objects['guerrera'], lambda p: {k.replace('hand_', 'lowerarm_') if por_brazo(p) > 1.5 else k: v for k, v in lana(p).items()} if por_brazo(p) < 1.7 else {'lowerarm_' + 'rl'[p.x > 0]: 1}); JA = vestir('guerrera')
AB = [(122, 23), (140, 21), (160, 13), (190, 1)]; abre = lambda z: interpola(AB, 705 - z / PX)[0] * PX if z > alt(190) else -1  # abertura del cuello: fila y media anchura
divisa('guerrera', KAKI, lambda x, z: z > alt(191) and abs(x) < abre(z) + .012)
# camisa, corbata y nudo
RC = [min(fuera_j(2 * math.pi * i / 72, z, arbol) for z in (ZN + .012, ZN + .022, ZN + .032)) for i in range(72)]
for _ in range(5): RC = [(RC[i - 1] + 2 * RC[i] + RC[(i + 1) % 72]) / 4 for i in range(72)]
def tirilla(u, v): a = 2 * math.pi * u; q = .5 - .5 * math.cos(a); z = mezcla(alt(150), interpola([(0, alt(140)), (.45, alt(125)), (1, alt(114))], q)[0], v); return cen(a, tramo(RC + RC[:1], u % 1) + .010 + .004 * (1 - v), z)
o = rejilla('tirilla', tirilla, 60, 6, KAKI, True); grosor(o, .004); pesar(o, en('neck_01', 'spine_03')); CA_ = [JA, superficie('tirilla')[0]]
def en_c(x, y, sep=.004, sup=None): return V((ex(x), min((q[0].y for t in CA_ if (q := t.ray_cast(V((ex(x), -.8, alt(y))), V((0, 1, 0))))[0]), default=-.05) - sep, alt(y)))  # lo primero que se encuentra: guerrera o cuello de la camisa
for s in (1, -1): parche('pico', lambda u, v: (lambda a, b: (lado(s, mezcla(a[0], b[0], u)), mezcla(a[1], b[1], u)))(tramo2([(2, 143), (11, 137), (19, 131)], v), tramo2([(11, 161), (18, 155), (22, 146)], v)), KAKI, 8, 10, .010, donde=en_c)
parche('corbata', lambda u, v: (259 + (2 * u - 1) * interpola([(0, 4.5), (.15, 5), (.55, 8.5), (1, 2)], v)[0], mezcla(151, 189, v)), KAKI, 10, 14, .012, .25, lambda u, v: -.003 * math.exp(-((u - .5) / .12) ** 2) * (1 - v))
pesar(saca(rejilla('nudo', lambda u, v: en_f(259 + (2 * u - 1) * mezcla(5.8, 3.6, v), mezcla(141, 154, v), .004 + .016 * math.sin(math.pi * u) ** .6 * (.75 + .25 * math.sin(math.pi * v))), 8, 6, KAKI)), lana)
# solapas y cuello
for s in (1, -1):
    den, fue = [(21, 143), (17, 156), (9, 173), (0, 190)], [(25, 160), (35, 166), (34, 169), (3, 191)]
    f = lambda u, v: (lambda a, b: (lado(s, mezcla(a[0], b[0], u)), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v)); parche('solapa', f, LANA, 10, 22, .010, .08); linea('solapa_h', [en_f(*f(.92, t / 24), .0095) for t in range(8, 24)])
cuello_vuelto_(LANA)
for s in (1, -1):
    den, fue = [(22, 126), (22, 142), (26, 159)], [(41, 137), (44, 150), (49, 168)]; f = lambda u, v: (lambda a, b: (lado(s, mezcla(a[0], b[0], u)), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v))
    parche('hoja', f, LANA, 10, 12, .018, .07, donde=en_c); linea('hoja_h', [en_c(*f(.92, t / 12), .0186) for t in range(2, 12)] + [en_c(*f(t / 10, .94), .0186) for t in range(9, 0, -1)])

# --- bolsillos de fuelle con su tapa, tapeta, costuras y pretina
for s in (1, -1):
    B = lambda u, v: (lado(s, mezcla(15, 66 - 4 * v, u)), mezcla(193, 252 - 5 * max(0, abs(2 * u - 1) - .7) / .3, v)); parche('bolsillo', B, LANA, 22, 14, .008, .07, lambda u, v: .006 * (abs(u - .5) < .15) * min(1, 6 * (1 - v)))
    T_ = lambda u, v: (lado(s, mezcla(13.5, 67.5, u)), mezcla(191 + 1.5 * u, 205 + 7 * max(0, 1 - abs(2 * u - 1) / .55) ** 1.2 + 2 * abs(2 * u - 1) ** 6, v)); parche('tapa', T_, LANA, 20, 6, .015, .08); linea('tapa_h', [en_f(*T_(mezcla(.05, .95, i / 20), .88), .0152) for i in range(21)])
    linea('bolsillo_h', [en_f(*B(a, b), .0085) for a, b in [(.05, .3 + .65 * i / 8) for i in range(9)] + [(.05 + .9 * i / 10, .95) for i in range(1, 10)] + [(.95, .95 - .65 * i / 8) for i in range(9)]])
    p = en_f(lado(s, 43), 206, .0155); boton(p, frente(p))
    linea('canesu', [en_t(259 + s * x, 163 - .04 * x, .001) for x in range(0, 74, 4)])
parche('tapeta', lambda u, v: (mezcla(253, 276, u), mezcla(190, 282, v)), LANA, 8, 24, .006, .10); linea('tapeta_h', [en_f(274, y, .0055) for y in range(196, 280, 4)])
PRE = cinturilla(280, 307)
o = rejilla('pretina', PRE, 96, 6, LANA, True); grosor(o, .006); pesar(o, tronco)
for v in (.10, .92): linea('pretina_h', [PRE(i / 96, v, .0066) for i in range(96)], peso=tronco, cierra=True)
def lengua(u0, u1, v0, v1, n):  # tirilla en punta, con su botón
    f = lambda u, v: PRE(mezcla(u0, u1, u), .5 + (v - .5) * (v1 - v0) * (1 if u < .72 else 1 - .62 * (u - .72) / .28), .0070 + .005 * min(1, min(u, 1 - u, v, 1 - v) / .12) ** .5); pesar(saca(rejilla(n, f, 14, 8, LANA)), tronco)
    linea(n + '_h', [f(i / 14, .12) + V((0, 0, 0)) for i in range(1, 14)] + [f(i / 14, .88) for i in range(13, 0, -1)], peso=tronco); p = f(.80, .5); boton(p, V((p.x, p.y, 0)), .0100, fijo(p, tronco))
lengua(.105, -.040, .06, .94, 'cierre')
for a in (.215, .285, .715, .785): lengua(a, a + (.050 if a in (.285, .785) else -.050), .16, .84, 'trabilla')

# --- charreteras con tres estrellas y pasadores
for s in (1, -1):
    ej = lambda x, dy, h=0: hombro_(s * x, -.010 + dy) + V((0, 0, h - .004)); X0, X1 = 41 * PX, 78 * PX; w = lambda p, s=s: {'spine_03': 1 - (k := .65 * paso(.10, .20, abs(p.x))), f"clavicle_{'l' if s > 0 else 'r'}": k}
    o = rejilla('charretera', lambda u, v: ej(mezcla(X0, X1, u), (2 * v - 1) * mezcla(.022, .031, u) * (1 if u > .06 else .7), .0055 if 0 < v < 1 else .001), 14, 6, LANA); grosor(o, .004); pesar(o, w)
    for v in (-.85, .85): linea('charretera_h', [ej(mezcla(X0, X1, i / 12), v * mezcla(.022, .031, i / 12), .0098) for i in range(1, 12)], peso=w)
    for i in range(3): x = mezcla(X0, X1, .24 + .28 * i); a, b, c = ej(x - .01, 0), ej(x + .01, 0), ej(x, -.012); n = (b - a).cross(c - a); n = n if n.z > 0 else -n; estrella(ej(x, 0, .0095), n, .0185, PLATA, w, .42, V((0, 1, 0)))
C_ = 'rojo_e blanco_e azul_e amarillo_e rojo_e verde_e blanco_e rojo_e azul_e blanco_e amarillo_e azul_e rojo_e blanco_e'.split()
for f_, (x0, x1, y) in enumerate(((298, 316, 176.5), (286, 322, 181.5), (286, 322, 186.5))):
    n = 24 if f_ else 12
    for j in range(n): a, b = mezcla(x0, x1, j / n), mezcla(x0, x1, (j + 1) / n); pesar(saca(rejilla('cinta', lambda u, v: en_f(mezcla(a, b, u), y - 2.1 + 4.2 * v, .0075 + .004 * (0 < v < 1)), 1, 3, C_[(j * 5 + f_ * 7) % 14])), lana)

pantalon_recto(PANT, 'pantalon_i'); zapatos_cordones()

# --- puños abotonados
for l in 'lr':
    S = cana(l, 'lowerarm', 'hand', .80, 1.0, .017, lambda t: .003 * t); w = lambda p, l=l: {'lowerarm_' + l: 1}; chapa('puno', S, LANA, w, 40, 6, g=.005)
    chapa('manga_p', cana(l, 'lowerarm', 'hand', .56, .92, .015), LANA, w, 32, 8, g=.003)  # la manga acaba al bies: esto tapa lo que falta hasta el puño
    for v in (.12, .88): linea('puno_h', [S(i / 40, v, .0010) for i in range(40)], peso=w, cierra=True)
    s = 1 if l == 'l' else -1; u = min(range(40), key=lambda i: S(i / 40, .5).y * -1 - S(i / 40, .5).x * s * .4) / 40; boton(S(u, .5, .001), S(u, .5, .02) - S(u, .5), .0090, w)

# --- gorra: barboquejo de cordón dorado con sus dos botones, y las hojas de roble encima
ARO = [(243, 74.5, 34.5, 37, .347), (247, 55, 36, 38, .44), (252, 51, 43.5, 41, .47), (255, 46, 46, 43.5, .52), (255, 42.5, 45.2, 42.8, .52), (253, 36, 36, 34, .50), (251, 31.5, 20, 19, .46), (250, 30, .1, .1, .46)]; cinta_, visera_, GO = gorra(ARO, LANA, 'cinta_e')
LB = 68 / 360
for h in (.10, .20, .30): pesar(tubo('barboquejo', [cinta_(mezcla(-LB, LB, i / 120), h, .0065 + .0008 * (i % 2)) for i in range(121)], .0030, ORO, False, 5), cabeza)
for s in (1, -1):
    pesar(rejilla('pasador', lambda u, v: cinta_(s * (LB * .80 + .012 * u), mezcla(.04, .36, v), .0105 - .004 * (v in (0, 1))), 2, 5, ORO), cabeza); p = cinta_(s * (LB + .006), .20, .006); boton_gorra(p, cinta_(s * LB, .2, .03) - cinta_(s * LB, .2))
    ejg = lambda p: V((0, CR.y, p.z)); P = [cinta_(s * mezcla(LB * .97, .012, i / 30), .62 + .10 * math.sin(math.pi * i / 30), .004) for i in range(31)]; rama(P, 9, .0185, .0068, GO, cabeza, ejg, 30, .0020, .04, .0050, ORO)
gran_sello(GO); canas([(0, .080), (48, .072), (60, .030), (74, .004), (84, .012), (100, .012), (116, -.040), (150, -.072), (180, -.078)])  # rapadas en la nuca y las sienes
colt()

quitar(cuerpo, lambda p: .02 < p.z < alt(190) and (por_brazo(p) < 1.75 or p.z < alt(400)) or p.z < .13 or .3 < por_brazo(p) < 1.75 or abs(p.x) > .12 and p.z < ZN - .03 and por_brazo(p) < 1.75 or p.z > ZO + .082)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
