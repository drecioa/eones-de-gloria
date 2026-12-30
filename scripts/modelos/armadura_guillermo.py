# Viste al káiser Guillermo II según las vistas de Diego: guerrera azul noche de gala con charreteras de flecos, cordones, banda y cruces, calzón de montar con raya roja, botas altas, capa bordada con forro rojo, casco de cuero con el águila y sable en su vaina.
from oficial import *
TELA, ROJA, ORO, PLATA, CHAROL = 'marino_g', 'vivo_g', 'oro_g', 'plata_g', 'charol_g'
material(TELA, 'tela', (.0075, .0095, .024), (.024, .028, .058)); material('marino_i', 'tela', (.0075, .0095, .024), (.024, .028, .058), limpio=True); material(ROJA, 'tela', (.24, .012, .008), (.50, .032, .018), limpio=True); material('forro_g', 'tela', (.105, .004, .006), (.27, .013, .014))
material(ORO, 'metal', (.42, .20, .035), (.90, .53, .12)); material('hilo_g', 'tela', (.42, .215, .040), (.88, .54, .13)); material('hoja_g', 'tela', (.42, .215, .040), (.92, .57, .15), limpio=True); material('banda_g', 'tela', (.52, .45, .34), (.86, .79, .65), limpio=True); material(PLATA, 'metal', (.42, .43, .46), (.88, .88, .90)); material('blanco_g', 'tela', (.56, .54, .50), (.88, .86, .81), limpio=True)
material(CHAROL, 'cuero', (.007, .0066, .007), (.026, .024, .024), rug=(.16, .30)); material('laca_g', 'laca', (.006, .006, .007), (.020, .019, .021), rugosidad=.16); material('suela_e', 'cuero', (.010, .008, .007), (.036, .028, .024)); material('negro_g', 'laca', (.010, .010, .012), (.030, .030, .034), rugosidad=.42); material('azul_g', 'laca', (.035, .12, .27), (.09, .25, .46), rugosidad=.30); material('hoja_s', 'metal', (.36, .37, .39), (.74, .75, .78))
material('cana_e', 'pelo', (.034, .026, .021), (.150, .118, .098)); BIGOTE = (.105, .062, .036)
ACABADO['piel'] = dict(valor=.90, sat=1.08, tinte=(1., .86, .74)); ACABADO['cejas'] = (.085, .055, .038); ACABADO['ojos'] = (.36, .42, .46); random.seed(14)
PX = ZO / 596.5; alt = lambda y: (701 - y) * PX; ex = lambda x: (x - 260) * PX  # metros por píxel de la vista de frente sin equipo: ojos en la fila 104,5, suelas en la 701 y centro en la columna 260
JG = None
en_g = lambda x, y, sep=.004, sup=None: ante(sup or JG, ex(x), alt(y), sep)  # de un píxel de esa vista a un punto sobre la guerrera

# --- bordado de hojas en relieve sobre una superficie M(x, y, alto) medida en metros: un tallo que ondea y hojas a los dos lados, con su bellota
def trazo(M, P, ancho, mat, peso, alto=.0030, nombre='bordado'):
    n = len(P) - 1; PF = ((-.5, -.0012), (0, 1.), (.5, -.0012))
    def f(u, v):
        i = round(u * n); a, b = P[max(0, i - 1)], P[min(n, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; w, h = PF[round(v * 2)]; w *= ancho(i / n) if callable(ancho) else ancho; return M(P[i][0] - dy / L * w, P[i][1] + dx / L * w, h * alto if h > 0 else h)
    pesar(rejilla(nombre, f, n, 2, mat), peso)
gordo = lambda a: lambda t: a * (.18 + .82 * math.sin(math.pi * min(.97, .10 + .90 * t)) ** .75)
def hojita(M, x, y, g, L, W, mat, peso, alto):
    a = math.radians(g); trazo(M, [(x + math.cos(a + .35 * (t - .5)) * L * t, y + math.sin(a + .35 * (t - .5)) * L * t) for t in [i / 4 for i in range(5)]], gordo(W), mat, peso, alto)
def guirnalda(M, x0, x1, W, peso, mat='hoja_g', alto=.0034, paso_=.80):
    """W es el alto del bordado; crece de x0 a x1, que pueden ir al revés."""
    k = 1 if x1 > x0 else -1; n = max(1, round(abs(x1 - x0) / (paso_ * W))); T = abs(x1 - x0) / n; onda = lambda t: .10 * W * math.sin(math.pi * t)
    trazo(M, [(x0 + k * T * i / 3, onda(i / 3)) for i in range(3 * n + 1)], .11 * W, mat, peso, alto * .7)
    for i in range(n):
        for s, d in ((1, 0), (-1, .5)):
            t = i + d; x = x0 + k * T * t; g = 40 if i % 2 else 52; hojita(M, x, onda(t) + s * .03 * W, s * g if k > 0 else 180 - s * g, .60 * W, .40 * W, mat, peso, alto); hojita(M, x + k * .20 * W, onda(t), s * 12 if k > 0 else 180 - s * 12, .56 * W, .30 * W, mat, peso, alto * 1.15)

# --- guerrera ceñida, de hombros anchos, con las arrugas en los codos
def holgura(c, n):
    y = 701 - c.z / PX; b = por_brazo(c)
    if b < .15: return .005 + .010 * math.exp(-((y - 220) / 40) ** 2) * (c.y < 0) + .0025 * noise.noise(V((c.x * 12, c.y * 12, c.z * 22))) * paso(200, 250, y)
    return .008 * paso(.05, .5, b) + .006 * noise.noise(V((c.x * 15, c.y * 9, c.z * 26))) * (1 + 1.4 * math.exp(-((b - 1) / .3) ** 2))
prenda('guerrera', TELA, alt(322), ZN + .006, .015, 1.80, (.098, .066), 10, holgura); o = bpy.data.objects['guerrera']
pesar(o, lambda p: {k.replace('hand_', 'lowerarm_') if por_brazo(p) > 1.5 else k: v for k, v in lana(p).items()}); JA = JG = vestir('guerrera')
RT = [max(fuera_j(2 * math.pi * i / 72, alt(y), t) for y in (296, 302, 308, 314, 320) for t in (JA, arbT)) for i in range(72)]
for _ in range(5): RT = [(RT[i - 1] + 2 * RT[i] + RT[(i + 1) % 72]) / 4 for i in range(72)]
rt = lambda a: tramo(RT + RT[:1], (a / (2 * math.pi)) % 1)
def faldon_g(u, v, m=0): a = 2 * math.pi * u; y = mezcla(306, 393, v); vu = interpola([(0, .004), (.35, .020), (1, .052)], v)[0]; return cen(a, rt(a) + vu * (.55 + .60 * abs(math.sin(a))) + .0045 * v * math.sin(7 * a + 1) + m, alt(y))
o = rejilla('faldones', faldon_g, 110, 12, TELA, True); grosor(o, .004); pesar(o, tronco)
pesar(tubo('vivo', [faldon_g(0, i / 14, .0035) for i in range(15)], .0036, ROJA, False, 6), tronco); pesar(tubo('vivo', [faldon_g(i / 110, 1, .003) for i in range(110)], .0030, ROJA, True, 6), tronco)
pesar(tubo('vivo', [en_g(259, y, .002) for y in range(176, 304, 6)], .0034, ROJA, False, 6), lana)
for y in (252, 273, 292): p = en_g(268, y, .002); n = frente(p); pesar(torno('boton', [(0, .0080), (.0060, .0070), (.0092, .0038), (.0108, .0042), (.0122, .0020), (.0122, -.002)], 18, ORO, mira(p, n)), fijo(p))
CIN = lambda u, v, m=0: (lambda a: cen(a, rt(a) + .010 + m, alt(mezcla(299, 317, v))))(2 * math.pi * u)
o = rejilla('cinto', CIN, 90, 4, 'hilo_g', True); grosor(o, .004); pesar(o, tronco)
for v, r in ((.02, .0040), (.98, .0040), (.24, .0022), (.76, .0022)): pesar(tubo('cinto_r', [CIN(i / 90, v, .005) for i in range(90)], r, ORO, True, 6), tronco)
pesar(tubo('cinto_o', [CIN(i / 180, .5 + .13 * math.sin(2 * math.pi * i / 6), .0055) for i in range(180)], .0021, ORO, True, 4), tronco)

# --- cuello alto con su vivo rojo, el bordado de hojas y la tirilla blanca
NK = V((0, H['neck_01'].y, 0)); RC = [min(fuera_j(2 * math.pi * i / 72, alt(y), arbol) for y in (142, 148, 154)) for i in range(72)]
for _ in range(6): RC = [(RC[i - 1] + 2 * RC[i] + RC[(i + 1) % 72]) / 4 for i in range(72)]
AB = .030  # lo que se abre por delante, en vueltas
BAJA_C = [(0, 180), (.35, 170), (.7, 161), (1, 158)]; SUBE_C = [(0, 152), (.06, 149), (.4, 139), (1, 134)]
def cuello(u, v, m=0, sube=0):  # v = 0 es donde se ve nacer; por debajo sigue un poco, metido en la guerrera
    w = mezcla(AB * (.25 + .75 * v), 1 - AB * (.25 + .75 * v), u); a = 2 * math.pi * w; q = .5 - .5 * math.cos(a); z = mezcla(alt(interpola(BAJA_C, q)[0]), alt(interpola(SUBE_C, q)[0]), v) + sube; return cen(a, tramo(RC + RC[:1], w % 1) + mezcla(.036, .012, max(0, v)) + m, z)
wk = lambda p: {'neck_01': (k := .55 * paso(alt(168), alt(142), p.z)), 'spine_03': 1 - k}
o = rejilla('cuello', lambda u, v: cuello(u, mezcla(-.3, 1, v)), 64, 9, TELA); grosor(o, .004); pesar(o, wk)
o = rejilla('tirilla', lambda u, v: cuello(u, mezcla(.72, 1, v), -.004, .0085 * v), 64, 3, 'blanco_g'); grosor(o, .003); pesar(o, wk)
pesar(tubo('cuello_r', [cuello(.001, i / 6, .004) for i in range(7)] + [cuello(i / 64, 1, .004) for i in range(1, 64)] + [cuello(.999, 1 - i / 6, .004) for i in range(7)] + [cuello(1 - i / 64, .02, .004) for i in range(1, 64)], .0036, ROJA, True, 6), wk)
LC = sum((cuello((i + 1) / 64, .5) - cuello(i / 64, .5)).length for i in range(64)); AC = 24 * PX; MC_ = lambda x, y, m=0: cuello(max(0, min(1, x / LC)), .5 + y / AC, .0062 + m)
guirnalda(MC_, .034, LC / 2, .046, wk, alto=.0030); guirnalda(MC_, LC - .034, LC / 2, .046, wk, alto=.0030)

# --- bocamangas: vuelta con dos vivos rojos, la banda de hojas y el puño de la camisa
for l in 'lr':
    w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .40, .93, .017, lambda t: .006 * (1 - t)); chapa('bocamanga', S, TELA, w, 36, 8, g=.005)
    for v, r in ((.015, .0046), (.17, .0040), (.985, .0034)): pesar(tubo('vivo_m', [S(i / 40, v, .001) for i in range(40)], r, ROJA, True, 6), w)
    LM = sum((S((i + 1) / 40, .5) - S(i / 40, .5)).length for i in range(40)); HM = (S(0, 1) - S(0, 0)).length; guirnalda(lambda x, y, m=0: S(x / LM, .52 + y / HM, .001 + m), 0, LM, .056, w, alto=.0038)
    chapa('puno', cana(l, 'lowerarm', 'hand', .88, 1.005, .010), 'blanco_g', w, 32, 3, g=.004)

# --- calzón de montar, ancho en el muslo y ceñido en la rodilla, con doble raya roja
ANCHO = [(330, .0), (395, .110), (440, .114), (475, .101), (510, .080), (545, .066), (600, .060)]
def caida(c, n):
    y = 701 - c.z / PX; l = 'l' if c.x > 0 else 'r'; q = c - EJE[l](c.z); q.z = 0; a = math.atan2(q.x * (1 if c.x > 0 else -1), -q.y); k = paso(340, 420, y); fu = max(0, math.sin(a)) ** 1.2
    return max(0, interpola(ANCHO, y)[0] * (.86 + .14 * fu) - q.length - .010) * k * (.35 + .65 * paso(-1, .1, math.sin(a))) + .0055 * noise.noise(V((c.x * 9, c.y * 9, c.z * 16))) * k
prenda('pantalon', TELA, alt(539), alt(312), .010, -9, (.085, .10), 9, caida); o = bpy.data.objects['pantalon']; PA = superficie('pantalon')[0]; wpa = como(o); teñir(o, 'marino_i', lambda p: abs(p.x) < .075 and p.z > alt(505))
for l, s in (('l', 1), ('r', -1)):
    for dy in (-.0125, .0125):
        P = [k[0] for y in range(372, 536, 6) if (k := PA.ray_cast(V((s * .6, EJE[l](alt(y)).y + .004 + dy, alt(y))), V((-s, 0, 0))))[0]]; P = suave(P, 3); N = V((s, 0, 0))
        o = rejilla('raya', lambda u, v: P[round(u * (len(P) - 1))] + V((s * (.0035 if 0 < v < 1 else .0002), (v - .5) * .0185, 0)), len(P) - 1, 3, ROJA); pesar(saca(o), wpa)

# --- botas altas de charol: caña con las arrugas del tobillo, corte de la puntera, suela y tacón
for l, s in (('l', 1), ('r', -1)):
    RB = [(531, .0725), (560, .0720), (600, .0690), (630, .0610), (650, .0560), (668, .0560), (684, .0600)]
    def bota(u, v, m=0):
        y = mezcla(531, 682, v); a = 2 * math.pi * u; c = EJE[l](alt(y)); d = V((math.sin(a), -math.cos(a), 0)); k = arbol.ray_cast(V((c.x, c.y, alt(y))), d); r = max(interpola(RB, y)[0] * (1 + .05 * math.cos(2 * a)), min(.10, k[3] if k[0] else .04) + .007) if y < 668 else interpola(RB, y)[0] * (1 + .12 * max(0, -math.cos(a)) ** 2)
        arr = .0052 * math.exp(-((y - 648) / 17) ** 2) * math.sin(y * .62 + 1.6 * math.sin(a + s) + .8 * math.sin(2 * a)) + .0025 * noise.noise(V((d.x * 2, d.y * 2, y * .035 + s * 5))); return V((c.x, c.y, alt(y))) + d * (r + arr + m)
    R_ = [[bota(i / 40, j / 40) for j in range(41)] for i in range(40)]
    for _ in range(1): R_ = [[(R_[i - 1][j] + R_[i][j] * 2 + R_[(i + 1) % 40][j]) / 4 for j in range(41)] for i in range(40)]
    wb = lambda p, l=l: (lambda e: {'calf_' + l: 1 - e, 'foot_' + l: e})(paso(alt(652), alt(682), p.z)); o = rejilla('cana_b', lambda u, v: R_[round(u * 40) % 40][round(v * 40)], 40, 40, CHAROL, True); pesar(o, wb)
    pesar(tubo('cana_r', [R_[i][0] for i in range(40)], .0036, CHAROL, True, 6), wb)
    BO = superficie('cana_b')[-1]
    for sy in (0,): pesar(tubo('costura', [k[0] + V((s * .0004, 0, 0)) for y in range(536, 676, 5) if (k := BO.ray_cast(V((s * .7, EJE[l](alt(y)).y + .012, alt(y))), V((-s, 0, 0))))[0]], .0016, CHAROL, False, 4), wb)
    escarpe(l, CHAROL, 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI); pie_ = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)}
    for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.22, paso(-.13, -.21, v.co.y)), v.co.y * 1.05, v.co.z * mezcla(1.12, 1.36, paso(-.05, .02, v.co.y)) + .010))
    ES = superficie('escarpe_' + l)[0]; yt = max(v.co.y for v in PI); yp = min(v.co.y for v in PI); xc_ = sum(p.co.x for p in PI if p.co.y < -.12) / sum(p.co.y < -.12 for p in PI)
    sandalia(l, 'suela_e', False)
    for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.14, 1.20, paso(-.13, -.21, v.co.y)), v.co.y * 1.065 - .002, v.co.z + .010))
    bloque('tacon', 'suela_e', Matrix.Translation((H['foot_' + l].x, yt - .036, .006)), (.070, .072, .038), lambda p, l=l: {'foot_' + l: 1}, .006)
    cae = lambda x, y, h=.0010: (lambda k: k[0] + V((0, 0, h)) if k[0] else None)(ES.ray_cast(V((xc_ + x, y, .25)), V((0, 0, -1))))
    pesar(tubo('puntera', [q for x in range(-38, 39, 4) if (q := cae(x * .001, yp + .088 + .000012 * x * x))], .0024, CHAROL, False, 5), pie_); pesar(tubo('empeine', suave([q for x in range(-40, 41, 5) if (q := cae(x * .001, yp + .172 - .000020 * x * x))], 1), .0026, CHAROL, False, 5), pie_)

# --- banda, cordones, cruces, pasador y estrella
BA = [en_g(mezcla(196, 276, i / 24), mezcla(306, 224.5, i / 24), .002) for i in range(25)]
Q, N, lat = cincha('banda', BA, .070, 'banda_g', JG, .0050, hilos=False)
for s in (1, -1): cincha('banda_c', [Q[i] + lat[i] * s * .0275 + N[i] * .004 for i in range(25)], .0185, 'hilo_g', superficie('banda')[0], .0040, hilos=False); pesar(tubo('banda_h', [Q[i] + lat[i] * s * .0275 + N[i] * .0125 for i in range(25)], .0022, ORO, False, 4), lana)
def cruz_g(p, n, R, dentro, canto, peso, sube=V((0, 0, 1))):
    """Cruz patada: la chapa del canto y encima, algo menor, la del esmalte."""
    n = n.normalized(); s = (sube - n * sube.dot(n)).normalized(); E = Matrix((s.cross(n), s, n)).transposed().to_4x4(); E.translation = p
    def C(r, a, b): return [q for k in range(4) for q in (lambda c, z: [(x * c - y * z, x * z + y * c) for x, y in ((r, -b), (r, b), (a, a))])(math.cos(k * math.pi / 2), math.sin(k * math.pi / 2))]
    def pon(P, h0, h1, mat):
        m = len(P); bm = bmesh.new(); T_ = [bm.verts.new(E @ V((x, y, h1))) for x, y in P]; B = [bm.verts.new(E @ V((x, y, h0))) for x, y in P]; c = bm.verts.new(E @ V((0, 0, h1 * 1.05)))
        for i in range(m): bm.faces.new((T_[i], T_[(i + 1) % m], c)); bm.faces.new((B[i], B[(i + 1) % m], T_[(i + 1) % m], T_[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); pesar(objeto('cruz', bm, mat, False), peso)
    pon(C(R, .13 * R, .46 * R), -.002, .0035, canto); pon(C(R * .87, .085 * R, .345 * R), .002, .0052, dentro); esfera('cruz_c', p + n * .0055, .085 * R, canto, peso, (1, 1, 1))
def cuerda(P, r=.0052, vueltas=None):
    """Cordón trenzado: dos cabos que se enroscan."""
    L = sum((b - a).length for a, b in zip(P, P[1:])); m = max(12, round(L / .0065)); P = suave([V([tramo([p[k] for p in P], i / m) for k in range(3)]) for i in range(m + 1)], 3); g = 2 * math.pi * L / (vueltas or .034)
    for f in (0, math.pi): pesar(tubo('cordon', [P[i] + (lambda t, x: (x * math.cos(f + g * i / m) + t.cross(x) * math.sin(f + g * i / m)) * r * .62)(*(lambda t: (t, t.cross(V((0, -1, .01))).normalized()))((P[min(m, i + 1)] - P[max(0, i - 1)]).normalized())) for i in range(m + 1)], r * .72, 'hilo_g', False, 5), lana)
P_ = lambda l, h=.010: [en_g(x, y, h) for x, y in l]
roseta = en_g(210, 193, .012)
cuerda(P_([(212, 197), (222, 204), (234, 205), (246, 201), (254, 194)])); cuerda(P_([(210, 198), (202, 214), (196, 236), (191, 256), (190, 266), (195, 274), (202, 268), (208, 250), (212, 228), (214, 200)], .013), .0060)
cuerda(P_([(211, 205), (207, 222), (209, 236), (220, 240), (234, 232), (246, 219), (254, 207)], .011)); cuerda(P_([(205, 258), (216, 255), (230, 244), (244, 231), (256, 220)], .017), .0046)
wr = fijo(roseta); nr = frente(roseta); pesar(torno('roseta', [(0, .014), (.008, .013), (.015, .009), (.020, .002), (.020, -.008)], 20, 'hilo_g', mira(roseta, nr)), wr); [esfera('roseta_p', mira(roseta, nr) @ V((.014 * math.cos(a), .014 * math.sin(a), .008)), .0048, ORO, wr) for a in [2 * math.pi * i / 9 for i in range(9)]]; esfera('roseta_c', mira(roseta, nr) @ V((0, 0, .013)), .0058, ORO, wr)
p = en_g(260, 191, .009); cruz_g(p, frente(p) + V((0, 0, .12)), .040, 'negro_g', PLATA, fijo(p)); pesar(tubo('cruz_a', [en_g(260, 173, .006), en_g(260, 178, .010)], .0048, PLATA, False, 6), fijo(p))
def cinta_(x, w, y0, y1, cols, h=.008):
    for i, c in enumerate(cols): a, b = x + w * i / len(cols), x + w * (i + 1) / len(cols); pesar(saca(rejilla('cinta', lambda u, v: en_g(mezcla(a, b, u), mezcla(y0, y1, v), h + .0035 * (0 < v < 1)), 1, 4, c)), lana)
cinta_(260, 12, 206, 222, ('blanco_g', 'negro_g', 'negro_g', 'blanco_g'), .014)
for i in range(4): cinta_(274 + 8.4 * i, 7.8, 206 + .2 * i, 222 + .4 * i, (('blanco_g', ROJA, 'blanco_g'), (ROJA, 'blanco_g', ROJA), ('negro_g', 'blanco_g', ROJA), ('blanco_g', 'forro_g', 'blanco_g'))[i], .010)
for i in range(4): p = en_g(278 + 8.4 * i, 225.5 + .4 * i, .011); pesar(torno('medallita', [(0, .0030), (.0060, .0026), (.0082, .0038), (.0094, .001), (.0094, -.002)], 12, (PLATA, ORO, PLATA, ORO)[i], mira(p, frente(p))), fijo(p))
p = en_g(266, 231, .020); cruz_g(p, frente(p), .032, 'azul_g', PLATA, fijo(p))
p = en_g(300, 239, .006); n = frente(p); wp = fijo(p); q = mira(p, n)
for g, R, k, h in ((0, .0395, .52, .0052), (math.pi / 8, .0345, .56, .0038)):  # dos coronas de rayos de plata
    bm = bmesh.new(); c = bm.verts.new(q @ V((0, 0, h * 1.6))); A = [bm.verts.new(q @ V((r * math.cos(a), r * math.sin(a), h * (.7 if i % 2 else .25)))) for i in range(16) for r, a in [((R if i % 2 == 0 else R * k), g + math.pi * i / 8)]]; B = [bm.verts.new(v.co - n * .007) for v in A]
    for i in range(16): j = (i + 1) % 16; bm.faces.new((c, A[i], A[j])); bm.faces.new((A[i], B[i], B[j], A[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); pesar(objeto('placa', bm, PLATA, False), wp)
pesar(torno('placa_c', [(0, .0125), (.0085, .0115), (.0100, .0090), (.0118, .0118), (.0142, .0105), (.0142, .003)], 20, ORO, q), wp)

# --- capa: cae de los hombros por detrás y se abre a los lados, bordada en los cantos y en el bajo, con el forro rojo por dentro
DZ = ZH - 1.53; BAJO = alt(588); capa([arbol, JA], lambda a: rt(a) + .062, DZ, 1.24, .012, TELA, 5, BAJO - DZ); o = bpy.data.objects['capa']; NC, NV = 90, 34; VC = [v.co.copy() for v in o.data.vertices]; assert len(VC) == (NC + 1) * (NV + 1)
gc = [g.name for g in o.vertex_groups]; WC = [{gc[g.group]: g.weight for g in v.groups} for v in o.data.vertices]
def dobla(i, j):  # los costados avanzan hacia delante y en la espalda la tela cuelga de hombro a hombro en ondas
    a, v = 2 * i / NC - 1, j / NV; p = VC[i * (NV + 1) + j]; e = paso(.45, 1, abs(a)) ** 1.5 * paso(.10, .60, v); b = paso(.80, .30, abs(a)) * paso(.04, .16, v) * paso(.70, .35, v); q_ = [VC[max(0, min(NC, i + k)) * (NV + 1) + j].y for k in range(-9, 10)]; f = .5 + .5 * math.sin(2 * math.pi * (6.5 * v ** .9 + 1.6 * a * a))
    if v < .10: k = 1 - v / .10; z = p.z + .058 * k * (1 - abs(a)) ** .8; p = p.lerp(ante(JG, p.x, z, .012, 1), min(1, 1.6 * k))  # arriba nace pegada al cuello
    return p + V((a * .165 * v ** 1.1, -.165 * e + (sum(q_) / 19 - p.y) * b + .030 * b * (f ** 1.6 - .3), .070 * paso(.5, 1, abs(a)) * v ** 3))
PC = [[dobla(i, j) for j in range(NV + 1)] for i in range(NC + 1)]; SC = lisa(PC, lambda p: V((p.x * .9, .55, 0)), False); kd2 = KDTree(len(VC)); [kd2.insert(PC[i][j], i * (NV + 1) + j) for i in range(NC + 1) for j in range(NV + 1)]; kd2.balance()
def peso_capa(p):
    r = {}
    for _, i, d in kd2.find_n(p, 4):
        for k, x in WC[i].items(): r[k] = r.get(k, 0) + x / (d + .002)
    return r
def forrada(nombre, S, nu, nv, peso, g=.006):
    """Paño de dos caras: por fuera la tela y por dentro el forro."""
    for m, mat in ((0, 'forro_g'), (g, TELA)):
        o = rejilla(nombre + ('_f' if mat != TELA else ''), lambda u, v: S(u, v, m), nu, nv, mat); c = o.data.polygons[nu // 2 * nv + nv // 2]; u, v = (nu // 2 + .5) / nu, (nv // 2 + .5) / nv; fuera_ = S(u, v, .01) - S(u, v)
        if (c.normal.dot(fuera_) > 0) != (mat == TELA): o.data.flip_normals()
        pesar(o, peso)
    can = [S(i / 60, 1, g * .5) for i in range(61)]; pesar(tubo(nombre + '_c', [S(0, j / 40, g * .5) for j in range(41)] + can[1:] + [S(1, 1 - j / 40, g * .5) for j in range(1, 41)], g * .62, TELA, False, 5), peso)
bpy.data.objects.remove(piezas.pop(piezas.index(o))); forrada('capa', SC, NC, NV, peso_capa)
largo_ = lambda l: [0, *[sum((b - a).length for a, b in zip(l[:i + 1], l[1:i + 2])) for i in range(len(l) - 1)]]
LH, LL = largo_([PC[i][NV - 2] for i in range(NC + 1)]), {s: largo_([PC[4 if s < 0 else NC - 4][j] for j in range(NV + 1)]) for s in (1, -1)}
def en_l(L, x):  # de metros recorridos a fracción de la fila
    x = max(0, min(L[-1] - 1e-6, x)); i = next(i for i in range(len(L) - 1) if L[i + 1] >= x); return (i + (x - L[i]) / max(1e-6, L[i + 1] - L[i])) / (len(L) - 1)
def canto(s):  # x corre por el canto desde el hombro e y se mete hacia la espalda
    return lambda x, y, m=0: (lambda v: (lambda an: SC(*(((y + .042) / an, v) if s < 0 else (1 - (y + .042) / an, v)), .0062 + m))(sum((PC[i + 1][round(v * NV)] - PC[i][round(v * NV)]).length for i in range(0, NC, 1))))(en_l(LL[s], x))
HE = LL[1][-1]; hem = lambda x, y, m=0: SC(en_l(LH, x), 1 - (y + .046) / HE, .0062 + m)
for s in (1, -1):
    M = canto(s)
    for y, a in ((-.0325, .0070), (-.0230, .0030)): trazo(M, [(mezcla(.10 if s < 0 else HE * .19, HE - .012 if a > .005 else HE - .024, i / 44), y) for i in range(45)], a, 'hoja_g', peso_capa, .0030)
    guirnalda(M, HE - .075, .13 if s < 0 else HE * .21, .056, peso_capa, alto=.0042, paso_=.95)
for y, a in ((-.0325, .0070), (-.0230, .0030)): trazo(hem, [(mezcla(.012, LH[-1] - .012, i / 90), y) for i in range(91)], a, 'hoja_g', peso_capa, .0030)
guirnalda(hem, LH[-1] / 2 - .02, .075, .056, peso_capa, alto=.0042, paso_=.95); guirnalda(hem, LH[-1] / 2 + .02, LH[-1] - .075, .056, peso_capa, alto=.0042, paso_=.95); [hojita(hem, LH[-1] / 2, -.012, g, .040, .018, 'hoja_g', peso_capa, .0044) for g in (55, 90, 125)]

# --- embozo: la tela que pasa del cuello al broche, cubre el hombro izquierdo y va a morir a la espalda
CP = superficie('guerrera', 'capa', 'cuello'); ax = H['upperarm_l'].x; BR_ = en_g(317, 202, .016); bx, by = BR_.x, BR_.z; yb_ = BR_.y
j_ = round(NV * .20); FI_ = tuple(PC[NC][j_])  # donde el canto del embozo sigue en el de la capa
SE = manto_hombros([((bx - .030, yb_ + .004, by + .024), (bx + .006, yb_, by - .016)), ((.088, -.088, alt(171)), (ax + .015, -.115, alt(232))), ((.090, -.030, ZH + .050), (ax + .085, -.065, alt(248))), ((.088, .030, ZH + .052), (ax + .080, .062, alt(252))), ((.110, .085, ZH + .010), FI_)], CP, .15)
def embozo(u, v, m=0): b = min(1, 7 * v, 9 * (1 - v)) * (1 - .93 * paso(.70, .84, u)); x = 3.4 * u + .30 * math.sin(2 * math.pi * v + 1); f = .5 + .5 * math.sin(2 * math.pi * x); return SE(u, v, .004 + b * .012 * f ** 1.3 + m)
forrada('embozo', embozo, 30, 60, peso_hombros); EP = [embozo(.86, j / 120) for j in range(121)]; LE = largo_(EP); AE = sum((embozo((i + 1) / 20, .35) - embozo(i / 20, .35)).length for i in range(20))
ME = lambda x, y, m=0: embozo(min(1, 1 - (.040 - y) / AE), en_l(LE, x), .0064 + m)
for y, a in ((.0330, .0070), (.0240, .0030)): trazo(ME, [(LE[-1] * mezcla(.02, .97, i / 50), y) for i in range(51)], a, 'hoja_g', peso_hombros, .0030)
guirnalda(lambda x, y, m=0: ME(x, y - .012, m), LE[-1] * .06, LE[-1] * .93, .050, peso_hombros, alto=.0040, paso_=.95)
wq = {'spine_03': .7, 'clavicle_l': .3}; wq = (lambda k: lambda p: k)(wq); BR = mira(min((k[0] for t in superficie('embozo', 'guerrera') if (k := t.ray_cast(V((bx, -.8, by)), V((0, 1, 0))))[0]), key=lambda q: q.y) + V((0, -.022, 0)), (.05, -1, .15)); r = .031
pesar(torno('broche', [(0, .16 * r), (r * .30, .14 * r), (r * .34, .08 * r), (r * .66, .10 * r), (r * .72, .24 * r), (r * .80, .26 * r), (r * .84, .16 * r), (r * .92, .30 * r), (r, .18 * r), (r, -.30 * r)], 32, ORO, BR), wq); [esfera('broche_p', BR @ V((r * .50 * math.cos(a), r * .50 * math.sin(a), .10 * r)), r * .13, ORO, wq) for a in [2 * math.pi * i / 12 for i in range(12)]]; esfera('broche_c', BR @ V((0, 0, .18 * r)), .17 * r, ORO, wq)
pesar(tubo('cordon_r', [en_g(x, y, .010) for x, y in ((274, 189), (284, 194), (294, 198.5), (304, 201), (311, 202))], .0042, ROJA, False, 6), lana)

# --- charreteras: pala, plato con su cordón y una fila de canelones que cuelga alrededor
for s, l in ((1, 'l'), (-1, 'r')):
    TO = superficie('guerrera', *(('embozo',) if s > 0 else ())); en_h = lambda x, y: max((k[0].z for t in TO if (k := t.ray_cast(V((x, y, 3)), V((0, 0, -1))))[0]), default=ZH); cx = 68 * PX; a_, b_ = en_h(s * (cx - .035), -.010), en_h(s * (cx + .030), -.010)
    C0 = V((s * cx, -.008, (a_ + b_) / 2 + .020)); X = V((s * .065, 0, max(-.045, min(-.012, b_ - a_)))).normalized(); Y = V((0, -1, 0)); Z = X.cross(Y) * s; Z = Z if Z.z > 0 else -Z; pq = lambda a, r, h=0, k=1: C0 + X * (r * math.cos(a)) + Y * (r * .94 * math.sin(a)) + Z * h
    wc = lambda p, l=l: {'spine_03': .15, 'clavicle_' + l: .60, 'upperarm_' + l: .25}
    pesar(rejilla('plato_c', lambda u, v: (lambda f: pq(2 * math.pi * u, f[0], f[1]))(((0, .0115), (.022, .0110), (.036, .0065), (.050, .0060), (.066, .0040), (.070, -.012))[round(v * 5)]), 40, 5, 'hilo_g', True), wc)
    for r, h, g in ((.0665, .0045, .0066), (.0525, .0072, .0046), (.0365, .0080, .0040)): pesar(tubo('plato_r', [pq(2 * math.pi * i / 72, r + .0012 * (i % 2), h) for i in range(72)], g, ORO if r > .06 else 'hilo_g', True, 6), wc)
    def pala(u, v, h=0): x = mezcla(36 * PX, cx - .040, u); y = -.008 + (2 * v - 1) * mezcla(.021, .030, u); return V((s * x, y, mezcla(en_h(s * x, -.008) + .009, (C0 + X * -.045).z + .003, paso(.5, 1, u)) + h + .004 * (0 < v < 1)))
    o = rejilla('pala', pala, 8, 6, 'hilo_g'); grosor(o, .005); pesar(o, wc)
    for v in (.06, .36, .64, .94): pesar(tubo('pala_r', [pala(i / 8, v, .0070) for i in range(9)], .0036, ORO, False, 5), wc)
    pesar(tubo('pala_t', [pala(.80, v, .0085) for v in (0, .25, .5, .75, 1)], .0062, 'hilo_g', False, 6), wc); p = pala(.10, .5, .006); pesar(torno('pala_b', [(0, .008), (.006, .007), (.0095, .002), (.0095, -.004)], 14, ORO, mira(p, Z)), wc)
    n = 25
    for i in range(n):  # cada canelón nace bajo el cordón, se abre un poco y cae
        a = mezcla(-1.98, 1.98, i / (n - 1)); b = pq(a, .0655, -.002); d = (pq(a, 1, 0) - pq(a, 0, 0)).normalized(); L = .086 - .014 * abs(a / 1.98) ** 3; P = [b, b + d * .010 - V((0, 0, .012)), b + d * .019 - V((0, 0, L * .5)), b + d * .024 - V((0, 0, L))]; P = [V([tramo([q[k] for q in P], t / 8) for k in range(3)]) for t in range(9)]
        pesar(tubo('canelon', P, .0092, 'hilo_g', False, 6, [.0072, .0084, .0088, .0094, .0088, .0096, .0090, .0098, .0084]), wc)
    pesar(rejilla('canelon_f', lambda u, v: (lambda a: pq(a, mezcla(.055, .078, v), 0) - V((0, 0, .072 * v)))(mezcla(-1.98, 1.98, u)), 24, 3, 'hilo_g'), wc)

# --- cara: el bigote de guías vueltas hacia arriba y el pelo gris que asoma bajo el casco
cara = lambda x, z, h: (lambda k: V((x, (k[0].y if k[0] else CR.y - CY) - h, z)))(arbol.ray_cast(V((x, -.6, z)), V((0, 1, 0))))
for s in (1, -1):
    for i in range(6):
        dz = .0022 * (i - 2.5); l = [cara(s * x * PX, ZO + (104.5 - y) * PX + dz * (1 - t ** 2), h) for x, y, h, t in ((1.2, 119.5, .005, 0), (4, 120.5, .0085, .15), (7.5, 122.8, .0100, .35), (11, 125.6, .0095, .55), (14.5, 126.6, .0100, .72), (17.2, 124.8, .0130, .86), (18.8, 121.4, .0160, .95), (18.6, 118.2, .0175, 1))]
        l = suave([V([tramo([p[k] for p in l], j / 16) for k in range(3)]) for j in range(17)], 2); mechon('bigote', l, .0058, cabeza, BIGOTE, .20, .42)
canas([(0, .080), (44, .075), (58, .030), (70, -.030), (80, -.018), (88, .012), (100, .012), (114, -.045), (150, -.078), (180, -.084)])

# --- casco de cuero charolado: cúpula, visera y cubrenuca ribeteados, la banda de roble, las rosetas, el espinazo y el águila de Prusia
K = .000545; ZB = lambda a: ZO + .068 - .012 * (.5 - .5 * math.cos(a)); ZTC = max(CR.z + CZ + .020, ZO + .068 + 200 * K); RX, RY = CX + .021, CY + .023
def cup(a, h, m=0):  # a es el ángulo (0 al frente) y h la altura sobre la banda, de 0 a 1
    e = math.asin(max(0, min(1, h))); d = V((RX * math.cos(e) * math.sin(a), -RY * math.cos(e) * math.cos(a), 0)); n = V((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); zb = ZB(a); return V((0, CR.y, zb + (ZTC - zb) * math.sin(e))) + d + n * m
pesar(rejilla('casco', lambda u, v: cup(2 * math.pi * u, math.sin(math.pi / 2 * v)), 72, 20, 'laca_g', True), cabeza)
def ala_c(u, v, m=0):  # visera por delante y cubrenuca por detrás, que se unen en las rosetas
    a = 2 * math.pi * u; f = max(0, math.cos(a)); t = max(0, -math.cos(a)); f, t = f ** .75, t ** .70; p = cup(a, 0); d = V((math.sin(a) * .75, -math.cos(a), 0)).normalized(); return p + d * (.004 + (.030 * f + .030 * t) * v) + V((0, 0, .004 - v * (.004 + .042 * f + .038 * t) * (.72 + .28 * v) + m))
o = rejilla('ala_c', ala_c, 80, 8, 'laca_g', True); grosor(o, .0035); pesar(o, cabeza); pesar(tubo('ala_o', [ala_c(i / 80, 1) for i in range(80)], .0044, ORO, True, 7), cabeza)
ALTO = ZTC - ZO - .060; hb = 58 * K / ALTO; BN = lambda u, v, m=0: cup(2 * math.pi * u, hb * v, .0025 + m); pesar(rejilla('banda_c', BN, 72, 4, 'hilo_g', True), cabeza)
for v in (.03, .97): pesar(tubo('banda_o', [BN(i / 72, v, .0015) for i in range(72)], .0032, ORO, True, 6), cabeza)
LB = 2 * math.pi * (RX + RY) / 2; MB = lambda x, y, m=0: BN(x / LB, .5 + y / (58 * K), .0012 + m)
for a, b in ((.030, LB * .235), (LB * .485, LB * .265), (LB - .030, LB * .765), (LB * .515, LB * .735)): guirnalda(MB, a, b, .025, cabeza, ORO, .0032, .85)
for s in (1, -1):  # rosetas de las carrilleras
    q = mira(cup(s * math.pi / 2, hb * .42, .002), (s, 0, .05)); r = 52 * K; pesar(torno('roseta_c', [(0, .013), (.007, .012), (.0085, .007), (.020, .0085), (.0215, .012), (r - .002, .011), (r, .005), (r, -.006)], 28, ORO, q), cabeza); [pesar(tubo('roseta_h', [q @ V((x * math.cos(a), x * math.sin(a), h)) for x, h in ((.0085, .0085), (.0145, .0125), (.0200, .0085))], .0022, ORO, False, 5, [.0012, .0025, .0022]), cabeza) for a in [2 * math.pi * i / 14 for i in range(14)]]
ESP_ = lambda x, y, m=0: (lambda h: cup(math.pi + x / max(.02, RY * math.sqrt(max(.05, 1 - h * h))), h, .0025 + m))(max(0, min(.985, math.sin(y))))  # espinazo: y es el ángulo desde la banda
pesar(saca(rejilla('espinazo', lambda u, v: ESP_((2 * u - 1) * .0145, mezcla(-.0, 1.30, v), .0015), 3, 16, 'hilo_g')), cabeza)
for s in (1, -1): pesar(tubo('espinazo_r', [ESP_(s * .0145, 1.30 * i / 18, .002) for i in range(19)], .0024, ORO, False, 5), cabeza)
ME_ = lambda x, y, m=0: ESP_(y, x / .105, .0022 + m); guirnalda(ME_, .040, .128, .021, cabeza, ORO, .0032, .9)
for y in (.10, .27): pesar(torno('espinazo_b', [(0, .007), (.005, .006), (.008, .001), (.008, -.003)], 12, ORO, mira(ESP_(0, y, .002), ESP_(0, y, .02) - ESP_(0, y))), cabeza)
# delante: medallón con la corona, águila con su escudo y las dos ramas de roble
FR = lambda x, y, m=0: (lambda e: cup(x * K / (RX * max(.25, math.cos(e))), math.sin(e), .002 + m))((490 - y) * K / .098)  # píxeles de la vista del casco, con x desde el centro
oro_f = lambda P, a, h=.0040, n='aguila_f': trazo(FR, P, a, ORO, cabeza, h, n)
p = FR(0, 452); q = mira(p, FR(0, 452, .02) - p); r = 33 * K; pesar(torno('medallon', [(0, .0050), (r * .70, .0048), (r * .78, .0090), (r * .94, .0088), (r, .004), (r, -.004)], 26, ORO, q), cabeza)
for x in (-13, 0, 13): pesar(tubo('corona_m', [FR(x * .75, 466, .008), FR(x * 1.15, 452, .009), FR(x * .55, 440, .009)], .0016, ORO, False, 5), cabeza)
pesar(tubo('corona_m', [FR(x, 467, .009) for x in (-14, -5, 5, 14)], .0022, ORO, False, 5), cabeza); esfera('corona_o', FR(0, 436, .009), .0024, ORO, cabeza)
trz = lambda *P, n=8: [tuple(tramo([p[k] for p in P], i / n) for k in (0, 1)) for i in range(n + 1)]
oro_f(trz((0, 338), (0, 380), (0, 425)), lambda t: (24 + 16 * math.sin(math.pi * t)) * 1., .0075, 'cuerpo_a')
for s in (1, -1):
    for i in range(7): t = i / 6; oro_f(trz((s * (12 + 5 * t), 372 - 5 * i), (s * (34 + 15 * t), 384 - 11 * i), (s * (62 + 22 * t), 372 - 8.5 * i)), lambda k: 13 * (1 - .5 * k), .0050 + .0004 * i)
    oro_f(trz((s * 10, 392), (s * 26, 404), (s * 30, 420)), 7); oro_f(trz((s * 4, 420), (s * 12, 434)), 12)
    for x0, y0, x1, y1 in ((26, 418, 118, 372), (26, 422, 126, 404)):  # ramas
        oro_f(trz((s * x0, y0), (s * (x0 + x1) / 2, (y0 + y1) / 2 + 5), (s * x1, y1)), 5, .0026)
        for i in range(5):
            t = .28 + .17 * i; x, y = mezcla(x0, x1, t), mezcla(y0, y1, t) + 5 * math.sin(math.pi * t); g = math.atan2(y1 - y0, x1 - x0)
            for z in (-.75, .75): oro_f(trz((s * x, y), (s * (x + 11 * math.cos(g + z)), y + 11 * math.sin(g + z)), (s * (x + 20 * math.cos(g + z * .7)), y + 20 * math.sin(g + z * .7)), n=4), gordo(12), .0038)
        oro_f(trz((s * (x1 - 6), y1), (s * (x1 + 14), y1 - 4), n=4), gordo(12), .0040)
esfera('cabeza_a', FR(-2, 326, .006), .0062, ORO, cabeza, (1, .8, 1.1)); pesar(tubo('pico_a', [FR(-8, 325, .006), FR(-17, 330, .004)], .0024, ORO, False, 5, [.0028, .0008]), cabeza)
pesar(saca(rejilla('escudo_f', lambda u, v: FR((2 * u - 1) * 17 * (1 - .85 * paso(.62, 1, v)), mezcla(345, 388, v), .0085 + .002 * (1 - (2 * u - 1) ** 2)), 6, 8, PLATA)), cabeza); p = FR(0, 363, .0105); cruz_g(p, FR(0, 363, .03) - p, 13 * K, 'negro_g', 'negro_g', cabeza)
for x in (-9, 0, 9): esfera('corona_f', FR(x, 306, .006), .0044, 'vivo_g', cabeza)
pesar(tubo('corona_f', [FR(x, 313, .007) for x in (-15, -5, 5, 15)], .0024, ORO, False, 5), cabeza); [pesar(tubo('corona_f', [FR(x, 313, .008), FR(x * 1.1, 304, .0105), FR(x * .3, 297, .008)], .0014, ORO, False, 5), cabeza) for x in (-15, 0, 15)]; esfera('corona_f', FR(0, 294, .007), .0026, ORO, cabeza)
# remate: chapa de hojas, basa escalonada, bola y el águila que alza el vuelo con la cabeza vuelta a su izquierda
CT = Matrix.Translation((0, CR.y, ZTC)); ROS = lambda u, v: (lambda a, r: V((0, CR.y, 0)) + V((r * math.sin(a), -r * math.cos(a) * RY / RX, cup(a, math.sqrt(max(0, 1 - (r / RX) ** 2))).z + .0045 - .003 * v ** 4)))(2 * math.pi * u, .012 + (.058 + .010 * abs(math.cos(4 * 2 * math.pi * u / 2)) ** .6) * v)
pesar(rejilla('chapa_c', ROS, 64, 6, ORO, True), cabeza); pesar(tubo('chapa_o', [ROS(i / 64, 1) for i in range(64)], .0026, ORO, True, 5), cabeza)
for i in range(8): a = i / 8; pesar(tubo('chapa_h', [ROS(a, v) + V((0, 0, .001)) for v in (.45, .7, .95)], .0036, ORO, False, 5, [.002, .0046, .002]), cabeza)
pesar(torno('basa', [(55 * K, -.004), (55 * K, 4 * K), (50 * K, 9 * K), (40 * K, 14 * K), (33 * K, 28 * K), (36 * K, 32 * K), (36 * K, 38 * K), (22 * K, 42 * K), (21 * K, 55 * K), (24 * K, 58 * K), (0, 60 * K)], 26, ORO, CT), cabeza); zb_ = 88 * K; esfera('bola', CT @ V((0, 0, zb_)), 34 * K, ORO, cabeza)
AG = lambda x, y, z: CT @ V((x * K, (z) * K, (290 - y) * K))  # píxeles de la vista de frente del casco; z es hacia atrás
pesar(tubo('aguila', [AG(*p) for p in ((2, 205, 48), (2, 180, 30), (2, 150, 12), (4, 118, -4), (8, 88, -14), (14, 60, -20), (22, 38, -22), (30, 24, -22), (38, 20, -23))], .01, ORO, False, 12, [k * K for k in (10, 20, 27, 35, 36, 28, 21, 19, 10)]), cabeza)
pesar(tubo('pico', [AG(42, 18, -23), AG(56, 19, -24), AG(66, 26, -24), AG(67, 33, -24)], .004, ORO, False, 6, [k * K for k in (11, 9, 5, 1.5)]), cabeza)
for s in (1, -1): esfera('ojo_a', AG(34, 17, -22 + s * 15), 3.5 * K, 'negro_g', cabeza)
def pluma_a(b, d, L, W, n):  # pluma con su lomo
    d = d.normalized(); la = d.cross(n).normalized(); n = la.cross(d); o = rejilla('pluma', lambda u, v: b + d * L * v + n * (.10 * W * (1 - abs(2 * u - 1)) * 2 - .06 * L * v * v) + la * (2 * u - 1) * W * (1 if v < .7 else math.sqrt(max(.02, 1 - ((v - .7) / .3) ** 2))) * (.55 + .45 * min(1, v * 3)), 2, 5, ORO); grosor(o, 3.2 * K); pesar(o, cabeza)
for s in (1, -1):
    BO_ = [(14, 78, 0), (34, 48, 10), (62, 26, 24), (92, 26, 42), (118, 44, 60), (140, 66, 78)]; bo = lambda t: AG(*[tramo([p[k] for p in BO_], t) * (s if k == 0 else 1) + (6 if k == 0 else 0) for k in range(3)]); nw = V((s * .25, 1, .25)).normalized()
    pesar(tubo('ala', [bo(i / 10) for i in range(11)], .004, ORO, False, 7, [k * K for k in (20, 19, 18, 17, 15, 14, 12, 11, 9, 8, 6)]), cabeza)
    for i in range(13): t = i / 12; dr = V((s * mezcla(.10, .78, t ** .8), mezcla(.25, .55, t), -mezcla(1, .62, t))); pluma_a(bo(mezcla(.10, 1, t)) + nw * .0010 * (i % 2), dr, mezcla(70, 150, t ** .7) * K, mezcla(11, 9, t) * K, nw)
    for cara_ in (1, -1):
        for f_, (L, W) in enumerate(((52, 10), (32, 9))):
            for i in range(9): t = (i + .5 * f_) / 9; dr = V((s * mezcla(.10, .72, t), mezcla(.2, .5, t), -mezcla(1, .66, t))); pluma_a(bo(mezcla(.08, .92, t)) + nw * cara_ * (6 + 5 * f_) * K, dr, L * mezcla(.8, 1.2, t) * K, W * K, nw * cara_)
for i in range(5): pluma_a(AG(2, 165, 34), V(((i - 2) * .20, .62, -1)), 62 * K, 10 * K, V((0, 1, .6)))
for z, r_, nf in ((72, 30, 7), (92, 36, 9), (112, 35, 9), (132, 31, 8), (150, 26, 7)):  # plumón del pecho y del lomo
    for i in range(nf): a = 2 * math.pi * (i + .5 * (z // 20 % 2)) / nf; c = AG(mezcla(12, 2, (z - 60) / 90), z, mezcla(-18, 14, (z - 60) / 90)); d = V((math.sin(a), -math.cos(a), 0)); pluma_a(c + d * r_ * K * .92, d * .18 + V((0, .10, -1)), 27 * K, 10 * K, d)
for s in (1, -1): pesar(tubo('pata', [AG(2 + s * 15, 150, 6), AG(2 + s * 16, 172, 2), AG(2 + s * 14, 186, -6)], .003, ORO, False, 7, [k * K for k in (15, 11, 6)]), cabeza); [pesar(tubo('garra', [AG(2 + s * 14, 184, -4), AG(2 + s * (14 + 9 * g), 186, -22), AG(2 + s * (14 + 11 * g), 196, -30)], .002, ORO, False, 5, [k * K for k in (5, 5, 2)]), cabeza) for g in (-1, 0, 1)]
# barboquejo de charol pegado a la mandíbula: no sale en las vistas con el casco puesto, así que no se hace

# --- sable: empuñadura, guarda en D con su gavilán, hoja y, aparte, la vaina y el fiador. La vaina envuelve a la hoja en la mano; animar.py las separa
q = agarre('r'); ez = q.to_3x3() @ V((0, 0, 1)); dr = (H['middle_01_r'] - H['hand_r']).normalized(); xs = (dr - ez * dr.dot(ez)).normalized(); F = Matrix((xs, ez.cross(xs), ez)).transposed().to_4x4(); F.translation = q.translation  # x hacia los nudillos, z hacia la punta
KS = .00156; zs = lambda y: (y - 112) * KS; hoja_w, vaina_w, fiador_w = (lambda p: {'arma': 1}), (lambda p: {'vaina': 1}), (lambda p: {'fiador': 1}); sb = lambda n, P, m, k=20, w=hoja_w: pesar(torno(n, P, k, m, F), w)
sb('puno', [(0, zs(56)), *[(.0162 + .0016 * math.sin(math.pi * i / 2) - .0012 * abs(i / 14 - .5), zs(mezcla(57, 158, i / 28))) for i in range(29)], (0, zs(159))], 'negro_g', 16)
pesar(tubo('alambre', [F @ V((.0176 * math.cos(a), .0176 * math.sin(a), zs(mezcla(60, 155, a / (14 * math.pi))))) for a in [14 * math.pi * i / 130 for i in range(131)]], .0015, ORO, False, 4), hoja_w)
sb('pomo', [(0, zs(26)), (.007, zs(26.5)), (.012, zs(30)), (.020, zs(34)), (.0245, zs(41)), (.0235, zs(47)), (.0185, zs(51)), (.0185, zs(56)), (.0150, zs(59))], ORO); [esfera('pomo_g', F @ V((.0215 * math.cos(a), .0215 * math.sin(a), zs(38))), .0042, ORO, hoja_w) for a in [2 * math.pi * i / 10 for i in range(10)]]
GU = [(.014, 47), (.040, 48), (.062, 58), (.078, 78), (.086, 104), (.083, 132), (.068, 154), (.044, 167), (.015, 173), (-.014, 172), (-.044, 165), (-.066, 163), (-.080, 170), (-.083, 180), (-.074, 187), (-.064, 182), (-.066, 174)]; n = 48; G_ = suave([F @ V((tramo([a for a, _ in GU], i / n), 0, zs(tramo([b for _, b in GU], i / n)))) for i in range(n + 1)], 2)
pesar(tubo('guarda', G_, .0064, ORO, False, 9, [interpola([(0, .0045), (.35, .0074), (.55, .0082), (.75, .0062), (1, .0040)], i / n)[0] for i in range(n + 1)]), hoja_w)
for i in range(6, 26, 2):  # laurel de la guarda
    d = (G_[i + 1] - G_[i]).normalized()
    for s in (1, -1): y = F.to_3x3() @ V((0, s, 0)); pesar(tubo('laurel', [G_[i] + y * .0052, G_[i] + d * .006 + y * .0088, G_[i] + d * .013 + y * .0060], .002, ORO, False, 5, [.0010, .0026, .0008]), hoja_w)
pesar(rejilla('guarda_p', lambda u, v: F @ (lambda a, f: V((.030 * f[0] * math.cos(a), .018 * f[0] * math.sin(a), zs(f[1]))))(2 * math.pi * u, ((0, 158), (.72, 159), (1, 165), (1.05, 171), (.9, 177), (0, 178))[round(v * 5)]), 26, 5, ORO, True), hoja_w)
SH = ((1, 0), (.55, .55), (.2, .95), (-.55, 1), (-.8, .85), (-.8, -.85), (-.55, -1), (.2, -.95), (.55, -.55))  # filo hacia los nudillos y lomo detrás
def acero(u, v): x, y = SH[round(u * 9) % 9]; an = .0165 * (1 - .30 * v) if v < .90 else .0165 * .73 * (1 - ((v - .90) / .10) ** 1.7) + .0004; return F @ V((an * x + .0035 * paso(.85, 1, v), .0038 * (1 - .45 * v) * y, mezcla(zs(174), zs(684), v)))
pesar(rejilla('hoja', acero, 9, 22, 'hoja_s', True), hoja_w)
def funda(P, mat, nu=26): n = len(P) - 1; return pesar(rejilla('funda', lambda u, v: F @ (lambda a, f: V((f[0] * math.cos(a), .52 * f[0] * math.sin(a), zs(f[1]))))(2 * math.pi * u, P[round(v * n)]), nu, n, mat, True), vaina_w)
funda([(.021, 186), (.0285, 180), (.0320, 181), (.0320, 187), (.0290, 189)], ORO); funda([(.0285, 187), (.0285, 241), (.0300, 243), (.0300, 247), (.0265, 249)], ORO); funda([(.0268, 240), (.0262, 400), (.0240, 520), (.0215, 620)], 'laca_g'); funda([(.0262, 352), (.0300, 353), (.0300, 358), (.0282, 360), (.0282, 364), (.0300, 366), (.0300, 370), (.0262, 371)], ORO); funda([(.0215, 604), (.0250, 605), (.0250, 610), (.0232, 612), (.0190, 670), (.0140, 706), (.0165, 709), (.0165, 714), (.0095, 718)], ORO)
esfera('contera', F @ V((0, 0, zs(727))), .0135, ORO, vaina_w); pesar(tubo('argolla', [F @ V((-.042 + .0145 * math.cos(a), 0, zs(361) + .0145 * math.sin(a))) for a in [2 * math.pi * i / 18 for i in range(18)]], .0030, ORO, True, 6), vaina_w)
for c in (1, -1):
    CV = lambda x, y, m=0: F @ V((x, c * (.52 * .0288 * math.sqrt(max(.05, 1 - (x / .031) ** 2)) + .0006 + m), zs(y)))
    for x in range(-2, 3): trazo(CV, [(x * .0055, 247), (x * .0050, 254 + 3 * (2 - abs(x))), (x * .0040, 257 + 4 * (2 - abs(x)))], .0065, ORO, vaina_w, .0012)
    trazo(CV, [(0, 196), (0, 205), (0, 222), (0, 232)], lambda t: .0050 + .0065 * math.sin(math.pi * t), ORO, vaina_w, .0040)
    for s in (1, -1):
        for i in range(5): trazo(CV, [(s * .004, 206 + 2 * i), (s * (.010 + .0010 * i), 200 + 5.5 * i), (s * (.0175 - .0008 * i), 199 + 7.5 * i)], .0040, ORO, vaina_w, .0026)
    CH = lambda x, y, m=0: F @ V((x, c * (.52 * mezcla(.0230, .0170, paso(612, 700, y)) * math.sqrt(max(.05, 1 - (x / .025) ** 2)) + .0004 + m), zs(y)))
    for i in range(5):
        for s in (1, -1): trazo(CH, [(0, 694 - 15 * i), (s * .0070, 686 - 15 * i), (s * .0100 * (1 - .08 * (4 - i)), 676 - 15 * i)], lambda t: .0065 * math.sin(math.pi * min(.95, .2 + .8 * t)), ORO, vaina_w, .0024)
# fiador: cuelga de la guarda por su propio hueso, que siempre cae a plomo
f0 = F @ V((.040, 0, zs(168))); fz = ez; e = lambda x, z, y=0: f0 + xs * x + fz * z + F.to_3x3() @ V((0, y, 0))
for f in (0, math.pi): pesar(tubo('fiador', [e(.0055 * math.cos(f + 11 * t), .090 * t, .0055 * math.sin(f + 11 * t)) for t in [i / 20 for i in range(21)]], .0044, 'hilo_g', False, 5), fiador_w)
FI = F.copy(); FI.translation = f0; pesar(torno('borla', [(.004, .080), (.013, .086), (.0165, .098), (.013, .110), (.0145, .113), (.0145, .119), (.012, .121)], 16, 'hilo_g', FI), fiador_w)
for i in range(13): a = 2 * math.pi * i / 13; pesar(tubo('borla_f', [e(r_ * math.cos(a), z, r_ * math.sin(a)) for r_, z in ((.010, .118), (.0165, .140), (.0190, .175), (.0175, .206))], .0052, 'hilo_g', False, 5, [.0042, .0052, .0056, .0050]), fiador_w)
pesar(torno('borla_n', [(0, .200), (.014, .198), (.015, .130), (.008, .118)], 10, 'hilo_g', FI), fiador_w)
sc['sable'] = [*F.translation, *ez, *xs]; sc['fiador'] = [*f0, *ez]; sc['punta_v'] = zs(735)

quitar(cuerpo, lambda p: .02 < p.z < alt(190) and (por_brazo(p) < 1.75 or p.z < alt(400)) or p.z < .13 or .3 < por_brazo(p) < 1.80 or abs(p.x) > .12 and p.z < ZN - .03 and por_brazo(p) < 1.75 or p.z > ZO + .085)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
