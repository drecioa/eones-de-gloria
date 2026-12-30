# Viste a Rosie la Remachadora según las vistas de Diego: pañuelo de lunares sobre el peinado de rulos, mono vaquero remangado, cinturón con su bolsa, botas de trabajo y la remachadora neumática en su propio hueso.
from ropero import *
from mathutils import noise
from PIL import Image, ImageDraw
PX = ZO / 645  # metros por píxel de las vistas: ojos en la fila 75 y suelas en la 720, con el centro en la columna 259
alt = lambda y: (720 - y) * PX
VAQ, ROJO = ((.030, .041, .060), (.096, .122, .160)), ((.20, .016, .012), (.46, .048, .034))
im = Image.new('L', (256, 256)); d = ImageDraw.Draw(im); [d.ellipse((x - 29, y - 29, x + 29, y + 29), fill=255) for x, y in ((64, 64), (192, 192))]; im.convert('RGB').save(f'{OBRA}/lunares.png')
TIZNE = [((s * (.150 + .012 * k), -.13 + .02 * k, alt(405 + 28 * k)), .01, .075, (.125, .132, .140)) for s in (1, -1) for k in range(4)] + [((s * .150, -.10, alt(548)), .02, .09, (.040, .046, .055)) for s in (1, -1)]  # muslos gastados y rodillas sucias
material('vaquero', 'tela', *VAQ, manchas=TIZNE); material('vaquero_i', 'tela', *VAQ, limpio=True); material('vuelta_r', 'tela', (.20, .205, .21), (.43, .435, .43)); material('hilo_p', 'tela', (.30, .20, .11), (.60, .44, .26))
material('panuelo', 'tela', *ROJO); material('lunares', 'tela', *ROJO, dibujo='lunares', tinta=(.80, .76, .70), realce=.4); ACABADO['detalle'] = (1.6, ['lunares'])
material('cinto_r', 'cuero', (.050, .022, .013), (.150, .070, .042), rug=(.42, .62)); material('bolsa_r', 'cuero', (.15, .070, .025), (.40, .215, .090), rug=(.50, .70)); material('laton_r', 'metal', (.36, .22, .075), (.72, .50, .20))
material('bota_r', 'cuero', (.060, .030, .018), (.180, .092, .055), rug=(.52, .72)); material('puntera_r', 'cuero', (.100, .046, .022), (.270, .135, .070), rug=(.36, .55)); material('suela_r', 'cuero', (.026, .018, .014), (.090, .060, .044), rug=(.75, .90)); material('cordon_r', 'tela', (.15, .080, .040), (.34, .20, .11))
material('hierro_r', 'metal', (.150, .138, .128), (.400, .375, .350)); material('oscuro_r', 'metal', (.075, .073, .074), (.20, .195, .195)); material('punzon_r', 'metal', (.30, .30, .30), (.60, .60, .58)); material('goma_r', 'cuero', (.012, .012, .013), (.034, .034, .036), rug=(.55, .75), oxido=(.16, .145, .125), mas=.3)
ACABADO['piel'] = dict(valor=.98, sat=1.02, tinte=(1., .90, .81), labios=(.50, .030, .022), cubre=.72); ACABADO['cejas'] = (.075, .050, .038); ACABADO['ojos'] = (1.05, .85, .72); random.seed(9)

# --- mono vaquero de una pieza: ceñido en la cintura y de pernera ancha y recta
PIERNA = [(380, 0), (430, .092), (518, .087), (585, .084), (660, .078)]  # radio de la pernera en cada fila
def eje(z, s): h, k, t = (H[n + ('_l' if s > 0 else '_r')] for n in ('thigh', 'calf', 'foot')); return h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t, min(1, (k.z - z) / (k.z - t.z)))
def vuelo(c, n):
    y = 720 - c.z / PX; b = por_brazo(c); s = 1 if c.x > 0 else -1; ru = noise.noise(V((c.x * 12, c.y * 12, c.z * 19 + 5)))
    if b > .15: return .012 * paso(.05, .45, b) + (.014 * ru + .005 * math.sin(b * 26 + c.y * 22)) * paso(.25, .45, b) * (1 - .8 * paso(.48, .60, b))
    if y < 372: return .010 * math.exp(-((y - 258) / 10) ** 2) + (.013 * ru + .003 * math.sin(c.z * 70 + 5 * c.x)) * paso(195, 245, y) * (1 - .8 * paso(262, 275, y))
    q = c - eje(c.z, s); r = math.hypot(q.x, q.y); f = paso(372, 440, y); dentro = paso(.2, .8, -q.x * s / max(r, .01)) * (1 - paso(470, 600, y))
    return .010 * ru * (1 - f) + f * (max(-.008, interpola(PIERNA, y)[0] - r - .014) * (1 - dentro) + (.016 * noise.noise(V((c.x * 13, c.y * 13, c.z * 6 + 5))) + .008 * ru * paso(560, 625, y)) * (1 - .8 * dentro) * (1 - .5 * paso(620, 650, y)))
prenda('mono', 'vaquero', alt(646), ZN + .010, .013, .80, (.060, .018), 8, vuelo); o = MO = bpy.data.objects['mono']; pesar(o, lana)
for v in o.data.vertices:  # los muslos casi se tocan: que una pernera no se meta en la otra
    if v.co.z < H['thigh_l'].z - .12: g = {o.vertex_groups[x.group].name[-2:]: x.weight for x in v.groups}; s = 1 if g.get('_l', 0) > g.get('_r', 0) else -1; v.co.x = s * max(v.co.x * s, .004)
AB = [(122, 31), (133, 26), (140, 20), (150, 13), (160, 6), (168, 0)]; abre = lambda z: interpola(AB, 720 - z / PX)[0] * PX if z > alt(168) else -1  # escote
divisa('mono', 'vaquero_i', lambda x, z: z > alt(166) and abs(x) < abre(z) + .008)
TE = superficie('mono')[0]; wm = como(o); teñir(MO, 'vaquero_i', lambda p: abs(p.x) < .06 and p.z < alt(368))
def en_f(x, y, sep=.003):
    """Punto del mono, o de la piel si ahí ya no hay mono. x: píxeles desde el centro, hacia su izquierda."""
    while True:  # junto al cuello el rayo pasa de largo: se arrima al centro
        k = [q[0].y - m for t, m in ((TE, 0), (arbol, .013)) if (q := t.ray_cast(V((x * PX, -.7, alt(y))), V((0, 1, 0))))[0] and q[0].y < .01]
        if k: return V((x * PX, min(k) - sep, alt(y)))
        x *= .95
en_t = lambda x, y, sep=.003: ante(TE, x * PX, alt(y), sep, 1)
def parche(nombre, f, nu=14, nv=12, alto=.0055, canto=.09, en=None, mat='vaquero'):
    """Trozo de tela cosido encima: f(u, v) da el píxel de la vista; los cantos bajan hasta el mono."""
    return pesar(saca(rejilla(nombre, lambda u, v: (en or en_f)(*f(u, v), alto * min(1, min(u, 1 - u, v, 1 - v) / canto) ** .5 - .001), nu, nv, mat)), wm)
def pespunte(P, en=None, sep=.0025, r=.0017): linea('pespunte', [(en or en_f)(x, y, sep) for x, y in P], r=r, peso=wm)
def frente(p): q, n = TE.find_nearest(p)[:2]; return n if n.dot(V((p.x, p.y, 0))) > 0 else -n
def boton(p, n, r=.0105, w=None): pesar(torno('boton', [(0, .0052), (r * .45, .0048), (r * .70, .0034), (r * .92, .0040), (r, .0018), (r, -.002)], 14, 'laton_r', mira(p, n)), w or fijo(p, wm))
for s in (1, -1):  # vuelta del escote
    f = lambda u, v: (lambda a, b: (s * mezcla(a[0], b[0], u), mezcla(a[1], b[1], u)))(tramo2([(20, 138), (14, 150), (7, 160), (0, 169)], v), tramo2([(25, 143), (30, 156), (15, 164), (1, 172)], v)); parche('solapa', f, 10, 16, .009, .09); pespunte([f(.86, t / 16) for t in range(1, 15)], None, .0094, .0015)
NK = V((0, H['neck_01'].y, 0)); hombro_ = lambda x, y, sep=.010: V((x, y, caer(x, y, sep, [TE])))
def aro_c(g, v):  # la parte del cuello que se alza por la nuca y cae sobre los hombros
    a = math.radians(g); q = abs(math.pi - a) / math.pi; d = V((math.sin(a), -math.cos(a), 0)); alza = mezcla(alt(113), alt(125), paso(.25, .60, q)); c = NK + V((0, 0, alza)); k = arbol.ray_cast(c, d); den = c + d * (min(.09, k[3] if k[0] else .06) + .013)
    fue = hombro_(den.x + d.x * .040, den.y + d.y * .044); fue.z = max(fue.z, alza - mezcla(.062, .046, paso(.1, .4, q))); return den.lerp(fue, v)
def cuello(u, v, m=0):  # y por delante acaba en pico, sobre el pecho
    s = 1 if u < .5 else -1; t = max(0, 1 - min(u, 1 - u) / .22); g = mezcla(88, 272, (u - .22) / .56) if t == 0 else 88 if s > 0 else 272; p = aro_c(g, v)
    if t: p = p.lerp(en_f(s * 20, 145, .010).lerp(en_f(s * 43, 153, .011), v) + V((0, 0, .004)) * math.sin(math.pi * v), t); q, n = TE.find_nearest(p)[:2]; n = n if n.z > -.2 and n.dot(p - NK - V((0, 0, p.z))) > 0 else V((0, 0, 1)); p = p + n * max(0, .009 - (p - q).dot(n)) * (v > .3)
    a = V((p.x - NK.x, p.y - NK.y, 0)).normalized(); return p + (a * .6 + V((0, 0, .8))) * (.010 * math.sin(math.pi * v) * (1 - .6 * t) + m)
REJ = [[cuello(i / 80, j / 6) for j in range(7)] for i in range(81)]
for _ in range(9): REJ = [REJ[0]] + [[(REJ[i - 1][j] + REJ[i][j] * 2 + REJ[i + 1][j]) / 4 for j in range(7)] for i in range(1, 80)] + [REJ[80]]
S = lisa(REJ, lambda p: V((p.x, p.y - NK.y, .08)), False); chapa('cuello', S, 'vaquero', (wc := lambda p: {'spine_03': .8, 'neck_01': .2}), 80, 6, .004, 0, 1, False); linea('pespunte', [S(.02, i / 6, .0045) for i in range(1, 6)] + [S(i / 80, .87, .0045) for i in range(2, 79)] + [S(.98, 1 - i / 6, .0045) for i in range(1, 6)], peso=wc, r=.0016)
parche('tapeta', lambda u, v: (mezcla(-3, 11, u * (1 - .45 * paso(.93, 1, v))), mezcla(171, 352, v)), 8, 56, .0045, .14)
for x in (-1.6, 9): pespunte([(x if y < 340 else x * (1 - .45 * paso(338, 352, y)), y) for y in range(174, 351, 5)], None, .0045)
for s in (1, -1):
    B = lambda u, v: (s * (mezcla(15, 56, u) - 2.5 * paso(.8, 1, v) * (2 * u - 1)), mezcla(186, 228, v) - 5 * paso(.76, 1, abs(2 * u - 1)) * v); parche('bolsillo', B, 14, 14, .006, .07); U_ = [(.06, .3 + .64 * i / 8) for i in range(9)] + [(.06 + .88 * i / 10, .94) for i in range(1, 10)] + [(.94, .94 - .64 * i / 8) for i in range(9)]; pespunte([B(*q) for q in U_], None, .0062)
    for u in (.36, .62): pespunte([B(u, .3 + .60 * i / 8) for i in range(9)], None, .0058, .0014)
    T_ = lambda u, v: (s * mezcla(13, 59, u), mezcla(mezcla(176, 179, u), 188 + 6.5 * (1 - abs(2 * u - 1)) ** .8 + 3.5 * u, v)); parche('tapa', T_, 18, 7, .0115, .08); pespunte([T_(.06, .15 + .7 * i / 4) for i in range(5)] + [T_(mezcla(.08, .92, i / 18), .84) for i in range(19)] + [T_(.94, .85 - .7 * i / 4) for i in range(5)], None, .0120)
    p = en_f(s * 36, 186.5, .0118); boton(p, frente(p))
    pespunte([(s * x, y) for x, y in ((30, 231), (29, 240), (28, 250), (28, 260))]); pespunte([(s * (68 - 8 * math.sin(math.pi / 2 * min(1, (y - 147) / 45))), y) for y in range(147, 212, 5)]); pespunte([(s * (68 - 8 * math.sin(math.pi / 2 * min(1, (y - 147) / 45))), y) for y in range(147, 212, 5)], en_t)
    # bolsillos grandes, con la boca en diagonal
    x0 = lambda v: mezcla(26, 34, v); G = lambda u, v: (s * mezcla(x0(v), 65, u), mezcla(286 + 30 * paso(0, 1, (mezcla(26, 65, u) - 42) / 23) if u > .41 else 286, 374, v) - 8 * paso(.22, 0, u) * v ** 6); parche('bolsillo_g', G, 18, 18, .006, .06); pespunte([G(.06, i / 16) for i in range(1, 16)] + [G(i / 14, .95) for i in range(1, 15)], None, .0062); pespunte([G(i / 20, .05) for i in range(1, 20)], None, .0062, .0022)
    Q = lambda u, v: (s * mezcla(mezcla(14, 22, v), mezcla(59, 66, v), u), mezcla(308, 353 + 12 * (1 - abs(2 * u - 1) ** 1.2), v)); parche('trasero', Q, 14, 14, .006, .07, en_t); pespunte([Q(*q) for q in U_ + [(.94, .06)] + [(.94 - .88 * i / 10, .06) for i in range(1, 11)] + [(.06, .3)]], en_t, .0062)
    l = 'l' if s > 0 else 'r'; dl = V((s, .05, 0)); [linea('costura', [r[0] + dl * .0014 for i in range(44) if (r := TE.ray_cast(eje(z, s) if (z := mezcla(alt(330), alt(628), i / 43)) < alt(380) else V((0, .0, z)), dl))[0]], peso=wm, r=.0018)]
pespunte([(x, 165 + .0028 * x * x) for x in range(-60, 61, 5)], en_t, .003, .0021); pespunte([(1, y) for y in range(168, 350, 6)], en_t, .002, .0019)
for l, s in (('l', 1), ('r', -1)):
    # vueltas gruesas de las mangas y de los bajos, por el revés de la tela
    S = cana(l, 'upperarm', 'lowerarm', .56, .86, .022, lambda t: .013 * t + .007 * math.sin(math.pi * t)); w = lambda p, l=l: {'upperarm_' + l: 1}; chapa('vuelta', lambda u, v, mas=0: S(u, v, mas + .0032 * math.sin(4 * math.pi * u + 9 * v)), 'vuelta_r', w, 40, 8, g=.012); linea('pespunte', [S(i / 40, .88, .0032 * math.sin(4 * math.pi * i / 40 + 9 * .88) + .0008) for i in range(40)], 'vuelta_r', .0018, w, True)
    RB = [[(k[3] if (k := TE.ray_cast(eje(z := alt(mezcla(630, 642, j)), s), V((math.sin(a := 2 * math.pi * i / 40), -math.cos(a), 0))))[0] else .075) for i in range(40)] for j in (0, 1)]; RB = [max(RB[0][i], RB[1][i], .066) for i in range(40)]; RB = suave(RB, 4, True); w = lambda p, l=l: {'calf_' + l: 1}
    S = lisa([[eje(z := alt(mezcla(628, 657, j / 8)), s) + V((math.sin(a := 2 * math.pi * i / 40), -math.cos(a), 0)) * (RB[i] + .003 + .006 * math.sin(math.pi * j / 8) ** .5 + .002 * math.sin(3 * a + j * .5)) for j in range(9)] for i in range(40)], lambda p: p - eje(p.z, s)); chapa('bajo', S, 'vuelta_r', w, 40, 8, g=.010); linea('pespunte', [S(i / 40, .88, .0008) for i in range(40)], 'vuelta_r', .0018, w, True)
    # botas: la caña sube por dentro del pantalón
    xc, yp = bota_cordones(l, 'bota_r', 'suela_r', 'cordon_r', 'laton_r'); teñir(bpy.data.objects['escarpe_' + l], 'puntera_r', lambda p: p.z > .030 and p.y < yp + 12 * (p.x - xc) ** 2)
    w = lambda p, l=l: {'calf_' + l: (q := paso(H['foot_' + l].z - .02, H['foot_' + l].z + .05, p.z)), 'foot_' + l: 1 - q}; PC = []
    for i in range(36):
        a = 2 * math.pi * i / 36; d = V((math.sin(a), -math.cos(a), 0)); PC.append([(c := eje(z := mezcla(alt(630), alt(694), j / 14), s)) + d * (max(min(.080, r[3] if (r := arbol.ray_cast(c, d))[0] else .05) + .011, .044) + .0022 * math.sin(j * 1.3 + math.sin(a + 1)) * paso(5, 9, j)) for j in range(15)])
    for _ in range(2): PC = [[(PC[i - 1][j] + PC[(i + 1) % 36][j] + PC[i][j] * 2) / 4 for j in range(15)] for i in range(36)]
    S = lisa(PC, lambda p: p - eje(p.z, s)); chapa('cana', S, 'bota_r', w, 36, 14, g=.006)
    for k in (1, -1): relieve('ojetera', S, [(k * .052, .30 + .68 * i / 10) for i in range(11)], .016, 'bota_r', w, .0036)
    for i in range(4):
        v = .42 + .15 * i
        for k in (1, -1): pesar(tubo('cordon', [S(k * mezcla(-.056, .056, t / 6), v + .11 * t / 6, .0062) for t in range(7)], .0022, 'cordon_r', False, 5), w); esfera('ojete', S(k * .056, v, .0045), .0036, 'laton_r', w, (1, 1, .7))

# --- cinturón de cuero con su hebilla, trabillas y la bolsa de remaches en la cadera derecha
def fuera_j(a, z): k = TE.ray_cast(V((0, -.03, z)), V((math.sin(a), -math.cos(a), 0))); return k[3] if k[0] else .15
ZB = alt(274); RJ = [max(fuera_j(2 * math.pi * i / 72, ZB + dz) for dz in (-.022, -.011, 0, .011, .022)) for i in range(72)]; RJ = suave(RJ, 4, True)
rb = lambda a: tramo(RJ + RJ[:1], (a / (2 * math.pi)) % 1); polar = lambda a, r, z: V((r * math.sin(a), -.03 - r * math.cos(a), z))
def cinto(u, v, m=0): a = 2 * math.pi * u; w = 2 * v - 1; return polar(a, rb(a) + .005 + .002 * (1 - w * w) + m, ZB + w * .0225)
o = rejilla('cinto', cinto, 96, 6, 'cinto_r', True); grosor(o, .0055); pesar(o, tronco)
for v in (.10, .90): linea('cinto_h', [cinto(i / 96, v, .0057) for i in range(96)], peso=tronco, cierra=True, r=.0012)
wh = fijo(cinto(0, .5), tronco); marco_h(cinto(.004, .5, .009), V((0, -1, 0)), V((1, 0, 0)), .0245, .0275, 'laton_r', wh, .0048)
for a in (12, 19, 26, -20, -27): p = cinto(a / 360, .5, .0056); pesar(torno('ojal', [(0, .0002), (.0022, .0004), (.0036, .0010), (.0042, 0)], 8, 'cinto_r', mira(p, polar(math.radians(a), 1, 0) - polar(0, 0, 0))), tronco)
for a in (36, -36, 90, 145, -145): u = a / 360; o = rejilla('trabilla', lambda p, q: cinto(u + (p - .5) * .020, mezcla(1.28, -.30, q), .0075 - .009 * abs(2 * q - 1) ** 6), 4, 12, 'vaquero'); grosor(saca(o), .003); pesar(o, tronco); [linea('trabilla_h', [cinto(u + k * .0065, mezcla(1.15, -.15, i / 8), .0104 - .006 * abs(i / 4 - 1) ** 6) for i in range(9)], peso=tronco, r=.0011) for k in (1, -1)]
AN = math.radians(-58); W_, H_, D_ = .098, .150, .044; c = polar(AN, rb(AN) + .022 + D_ / 2, alt(322)); t = V((math.cos(AN), math.sin(AN), 0)); n = V((math.sin(AN), -math.cos(AN), 0)); M = Matrix.Translation(c) @ Matrix((t, n, V((0, 0, 1)))).transposed().to_4x4() @ Matrix.Rotation(math.radians(5), 4, 'Y'); wb = fijo(polar(AN, .13, ZB - .01), tronco); q_ = lambda x, y, z: M @ V((x, y, z)); pot = lambda t, e=.36: math.copysign(abs(t) ** e, t)
def caja(u, v): an = 2 * math.pi * u; j = 2 * v - 1; k = (1 - abs(j) ** 9) ** .30; return q_(pot(math.cos(an)) * W_ / 2 * k, pot(math.sin(an)) * D_ / 2 * k * (1 + .08 * math.sin(math.pi * (1 - v))), j * H_ / 2)
pesar(rejilla('bolsa', caja, 32, 14, 'bolsa_r', True), wb)
def tapa_b(u, v, m=0):  # sale de atrás, dobla por arriba y cae en pico
    x = (2 * u - 1) * (W_ / 2 + .003); L = H_ * (.32 + .16 * (1 - abs(2 * u - 1)) ** 1.1); s_ = v * (D_ + L); y, z = (-D_ / 2 + s_, H_ / 2 + .002 + m) if s_ < D_ - .006 else (D_ / 2 + .005 + m, H_ / 2 - (s_ - D_)); return q_(x * (1 - .06 * v), y, z)
o = rejilla('bolsa_t', tapa_b, 16, 18, 'bolsa_r'); grosor(saca(o), .0045); pesar(o, wb); linea('bolsa_h', [tapa_b(.06, .45 + .47 * i / 6, .0054) for i in range(7)] + [tapa_b(.06 + .88 * i / 16, .93, .0054) for i in range(1, 16)] + [tapa_b(.94, .92 - .47 * i / 6, .0054) for i in range(7)], peso=wb, r=.0012)
boton(q_(0, D_ / 2 + .0085, H_ * .15), n, .0110, wb); [boton(q_(k * W_ * .40, D_ / 2 * .98, -H_ * .42), n, .0065, wb) for k in (1, -1)]
for k in (1, -1):  # las dos tiras que la cuelgan del cinturón
    xk = k * W_ * .38; up = lambda z, m: (lambda a: polar(a, rb(a) + m, z))(AN + k * .24); P = [up(ZB - .030, .010), up(ZB - .020, .0135), up(ZB, .0145), up(ZB + .020, .0135), up(ZB + .028, .006)]; P = [q_(xk, -D_ / 2 + .006, H_ * .34), q_(xk, -D_ / 2 + .004, H_ * .50)] + P
    o = rejilla('tira_b', lambda u, v: P[round(u * 6)] + t * (v - .5) * .021, 6, 2, 'bolsa_r'); grosor(saca(o), .0045); pesar(o, wb); boton(up(ZB - .031, .0165), n, .0055, wb)

# --- peinado: pelo recogido hacia atrás, el rulo grande sobre la frente y otro menor a su derecha
PELO = (.060, .032, .021); melena_lisa(tuple(c * .8 for c in PELO), ZO - .02, .008, .0012, .003, (.95, 1.35), (.066, .003), cabeza, .02)
cara_ = lambda a, z: arbol.ray_cast(V((.3 * math.sin(a), CR.y - .3 * math.cos(a), z)), V((-math.sin(a), math.cos(a), 0)))[0]; CV = V((0, CR.y + .012, ZO + .018))
for s in (1, -1):  # nace en la frente y las sienes y corre hacia atrás, bajo el pañuelo
    for k0 in (.0, .004):
        for i in range(19):
            q = (i + random.uniform(0, .6)) / 19; a0 = mezcla(.03, 1.40, q); z0 = interpola([(0, .055), (.40, .056), (.70, .044), (.95, .012), (1.40, -.008)], a0)[0]; ini = cara_(s * a0, ZO + z0 + .004) or CV + V((s * .08, 0, z0)); d1 = V((s * mezcla(.05, .55, q), .85, mezcla(.62, .10, q))).normalized(); l = [ini + (ini - CV).normalized() * (.001 + k0 * .5)]
            for j in range(1, 10): t_ = j / 9; p = l[0] + d1 * mezcla(.085, .055, q) * t_ + V((0, 0, .022 * math.sin(math.pi * t_ * .7) * (1 - .5 * q))); qn, nn = arbol.find_nearest(p)[:2]; l.append(qn + nn * (.004 + k0 + .004 * math.sin(math.pi * t_)))
            mechon('peinado', l, .0066 * random.uniform(.85, 1.15), cabeza, PELO, .22, .90)
for k in range(6):  # la nuca, que asoma por debajo del pañuelo
    mechon('nuca', [cara_(math.radians(g), alt(101 + 2.3 * k + 5 * math.sin(math.radians(g - 90)))) * 1 + V((math.sin(math.radians(g)), -math.cos(math.radians(g)), 0)) * (.005 + .010 * math.sin(math.radians(g - 100) * 180 / 160) * math.sin(math.pi * (k + .7) / 6.4)) for g in [mezcla(112 + 5 * k, 248 - 5 * k, i / 16) for i in range(17)]], .0072, cabeza, PELO, .22, .90)
def rulo(P, R0, R1, n=20, vueltas=.9):
    """Rulo de mechones enroscados a lo largo de P, con la espiral a la vista en la punta."""
    m = len(P) - 1; T = [(P[min(m, i + 1)] - P[max(0, i - 1)]).normalized() for i in range(m + 1)]; A = V((0, 0, 1)); esfera('rulo_c', P[-1], R1 * .5, 'pelo_x', cabeza)
    base_ = [((A - t * A.dot(t)).normalized(), t) for t in T]; pt = lambda i, a, r: P[i] + (base_[i][0] * math.cos(a) + base_[i][1].cross(base_[i][0]) * math.sin(a)) * r
    pesar(tubo('rulo_a', P, R1 * .74, 'pelo_x', False, 12, [mezcla(R0, R1, i / m) * .74 for i in range(m + 1)]), cabeza)
    for k in range(n):
        a0 = 2 * math.pi * k / n; mechon('rulo', [pt(i, a0 + vueltas * i / m * 1.6, mezcla(R0, R1, (i / m) ** .8)) for i in range(m + 1)], R1 * .27 * random.uniform(.9, 1.15), cabeza, PELO, .22, .97)
    for k in range(3): mechon('espiral', [pt(m, 2 * math.pi * (k / 3 + 1.25 * i / 22), R1 * mezcla(1.02, .20, i / 22)) + T[-1] * (.004 + .002 * math.sin(i)) for i in range(23)], R1 * .20, cabeza, PELO, .22, .97)
curva = lambda a, b, c, n=14: [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in [i / n for i in range(n + 1)]]; fy = (cara_(0, alt(50)) or V((0, -.14, 0))).y
rulo(curva(V((-20 * PX, fy + .030, alt(42))), V((4 * PX, fy + .008, alt(40))), V((13 * PX, fy - .014, alt(39)))), .023, .0275)
rulo(curva(V((-4 * PX, fy + .055, alt(36))), V((-17 * PX, fy + .040, alt(36))), V((-22 * PX, fy + .018, alt(42)))), .016, .0190, 14)

# --- pañuelo rojo de lunares: recoge el pelo por detrás y se anuda en lo alto
E0, E1 = V((0, fy + .066, alt(30))), V((0, CR.y + .062, alt(107))); CE = (E0 + E1) / 2; TJ = (E1 - E0).normalized(); LJ = (E1 - E0).length / 2; NJ = V((0, -TJ.z, TJ.y)); FONDO = .118
def pan(u, v, m=0):  # u da la vuelta al borde desde el nudo; v va del borde al fondo
    a = 2 * math.pi * u; k = math.cos(v * math.pi / 2) ** .72; r = V((math.sin(a) * .090, 0, 0)) - TJ * math.cos(a) * LJ; p = CE + r * k + NJ * FONDO * math.sin(v * math.pi / 2) - V((0, 0, .010)) * math.sin(math.pi * v)
    qn, nn = arbol.find_nearest(p)[:2]; p = qn + nn * .017 if (p - qn).dot(nn) < .017 else p; d = p - E0; g = math.atan2(d.x, d.dot(TJ) * .8 + d.dot(NJ)); lej = d.length
    f = V((r.x, r.y, r.z)).normalized() * k + NJ * math.sin(v * math.pi / 2); return p + f.normalized() * (m + .0042 * math.sin(13 * g + .8) * paso(.015, .05, lej) * paso(.20, .10, lej) + .004 * noise.noise(p * 22) * paso(.05, .12, lej))
def tela(nombre, S, nu, nv, cierra, k, peso=cabeza):
    """Tela con lunares: su sitio en el dibujo sale de la posición, mirando la tela de frente."""
    o = rejilla(nombre, S, nu, nv, 'lunares', cierra); ca = o.data.color_attributes.new('dibujo', 'FLOAT_COLOR', 'CORNER')
    for c in o.data.polygons:
        i = max(range(3), key=lambda i: abs(c.normal[i]))
        for q in c.loop_indices: p = o.data.vertices[o.data.loops[q].vertex_index].co; ca.data[q].color = (*[(p[j] + .5) / .046 for j in range(3) if j != i], 0, 1)
    grosor(o, k); return pesar(o, peso)
tela('panuelo', pan, 72, 24, True, .003); pesar(tubo('panuelo_r', [pan(i / 72, 0, .0015) for i in range(72)], .0042, 'panuelo', True, 6), cabeza)
KN = E0 + V((0, -.004, .012)); esfera('nudo', KN, .0150, 'panuelo', cabeza, (1.15, 1, .95)); [pesar(tubo('nudo_p', [KN + V((k * .006 + .010 * math.cos(b), .0165 * math.sin(b), .0155 * math.cos(b))) for b in [math.pi * (i / 8 - .5) for i in range(9)]], .0030, 'panuelo', False, 5), cabeza) for k in (-1, 0, 1)]
def pico(P, W, tuerce):
    P = [KN + V(p) * PX for p in P]; m = len(P) - 1; pt = lambda t: (lambda x, i: P[i].lerp(P[i + 1], x - i))(k := max(0, min(.9999, t)) * m, int(k)); Q = suave([pt(i / 18) for i in range(19)], 3)
    def f(u, v):
        i = round(v * 18); t_ = (Q[min(18, i + 1)] - Q[max(0, i - 1)]).normalized(); an = math.radians(tuerce); s_ = t_.cross(V((0, 1, 0))).normalized(); lat = (s_ * math.cos(an) + V((0, 1, 0)) * math.sin(an)).normalized(); x = 2 * u - 1; w = interpola(W, v)[0] * PX; return Q[i] + lat * x * w + t_.cross(lat) * (.35 * w * math.cos(x * 4.2) + .002 * math.sin(v * 17))
    tela('pico', f, 10, 18, False, .0028)
pico([(2, 0, 0), (10, 2, 3), (21, 7, 4), (30, 13, 2), (39, 19, 0)], [(0, 3.5), (.25, 7), (.5, 8), (.75, 5.5), (1, .4)], 25)
pico([(-2, 0, 0), (-10, -1, 2), (-20, -2, -2), (-30, 1, -8), (-41, 5, -15)], [(0, 3.5), (.25, 7), (.5, 8), (.75, 5), (1, .4)], -20)
pico([(0, 2, 1), (-7, 5, 6), (-14, 6, 5), (-9, 3, 0)], [(0, 3), (.3, 5), (.7, 5), (1, 3)], 40)

# --- remachadora neumática, medida sobre su vista de perfil: en el puño derecho y en su propio hueso
Rm = .00060; m = H['hand_r']; qd = agarre('r'); up = (qd.to_3x3() @ V((0, 0, 1))).normalized(); dr = (H['middle_01_r'] - m).normalized(); dr = (dr - up * dr.dot(up)).normalized(); lt = dr.cross(up); C0 = qd.translation; war = lambda p: {'arma': 1}
e = lambda x, y, z=0: C0 + dr * ((612 - x) * Rm) + up * ((272 - y) * Rm) + lt * z
def cil(nombre, P, mat, seg=20): pesar(torno(nombre, [(r * Rm, (612 - x) * Rm) for x, r in P], seg, mat, Matrix.Translation(e(612, 116)) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4()), war)
cil('cilindro', [(545, 0), (545, 69), (516, 69), (514, 65), (512, 69), (478, 69), (474, 60), (308, 56), (303, 52), (303, 0)], 'hierro_r', 24); cil('cuello_r', [(305, 0), (305, 50), (296, 50), (294, 53), (256, 53), (252, 48), (235, 38), (152, 34), (148, 28), (148, 0)], 'oscuro_r'); cil('punzon', [(152, 0), (152, 29), (84, 29), (80, 25), (80, 0)], 'punzon_r')
MU = [e(mezcla(238, 166, i / 80), 116) + (up * math.cos(b) + lt * math.sin(b)) * 52 * Rm for i in range(81) for b in [2 * math.pi * 5 * i / 80]]; pesar(tubo('muelle', MU, 5.6 * Rm, 'oscuro_r', False, 6), war)
pesar(tubo('gancho', [e(200, 66), e(199, 48), e(194, 34), e(182, 29), e(171, 34), e(167, 48)], 5.2 * Rm, 'oscuro_r', False, 6), war)
PF = [(52, 542, 598, 58), (62, 540, 648, 62), (90, 540, 676, 66), (120, 540, 680, 66), (150, 540, 672, 64), (178, 530, 660, 56), (205, 527, 660, 47), (232, 545, 664, 45), (255, 556, 669, 45), (275, 553, 672, 46), (290, 555, 675, 46), (312, 570, 679, 46), (345, 573, 682, 47), (372, 567, 683, 48), (386, 572, 681, 47)]  # empuñadura: fila, frente, espalda y medio grueso
def mango(u, v):
    y = mezcla(48, 390, v); tapa_ = 1 if 0 < v < 1 else 0; a, b, w = interpola([(48, 556, 585, 40)] + PF + [(390, 580, 674, 40)], y); an = 2 * math.pi * u; po = lambda t: math.copysign(abs(t) ** .72, t); return e((a + b) / 2 + (b - a) / 2 * po(math.cos(an)) * tapa_, y, w * Rm * po(math.sin(an)) * tapa_)
pesar(rejilla('mango', mango, 28, 44, 'goma_r', True), war)
eb = Matrix.Translation(e(634, 388)) @ (-up).to_track_quat('Z', 'Y').to_matrix().to_4x4(); pesar(torno('racor_n', [(0, 0), (39 * Rm, 0), (39 * Rm, 9 * Rm), (0, 9 * Rm)], 18, 'oscuro_r', eb), war); pesar(torno('racor_t', [(r * Rm, h * Rm) for r, h in ((0, 9), (31, 9), (33, 13), (33, 32), (30, 36), (0, 36))], 6, 'laton_r', eb), war); pesar(torno('racor', [(r * Rm, h * Rm) for r, h in ((0, 34), (23, 34), (23, 60), (17, 64), (17, 72), (21, 74), (21, 80), (17, 82), (18, 95), (15, 98), (0, 98))], 16, 'laton_r', eb), war)
for s in (1, -1): p = e(560, 185, s * 47 * Rm); pesar(torno('tornillo', [(0, .0036), (.0065, .0030), (.0092, .0008), (.0092, -.002)], 12, 'hierro_r', mira(p, lt * s)), war); [bloque('ranura', 'oscuro_r', mira(p + lt * s * .0034, lt * s) @ Matrix.Rotation(b, 4, 'Z'), (.011, .0016, .0016), war, .0003, 1) for b in (.7, .7 + math.pi / 2)]
sc['fusil'] = [*C0, *dr, *up, (612 - 80) * Rm, (272 - 116) * Rm, math.pi / 2]  # la empuñadura, en ángulo recto con el cañón
# la anilla de cuero del cinturón en la que la cuelga, con el cañón hacia abajo
AR = V((-.212, .030, alt(274) - .075)); wa = fijo(V((AR.x * .6, AR.y, ZB - .01)), tronco); p = cinto((aa := math.atan2(AR.x, -(AR.y + .03))) / (2 * math.pi), .5, .006); nr = V((p.x, p.y + .03, 0)).normalized()
pesar(rejilla('anilla', lambda u, v: (lambda a, r: AR + V((r[0] * math.cos(a), r[0] * math.sin(a), r[1])))(2 * math.pi * u, ((.0385, -.011), (.0435, -.013), (.0455, 0), (.0435, .013), (.0385, .011), (.0370, 0), (.0385, -.011))[round(v * 6)]), 28, 6, 'cinto_r', True), wa)
P = [p + V((0, 0, .030)) - nr * .004, p + V((0, 0, .022)) + nr * .006, p + nr * .007, p + V((0, 0, -.030)) + nr * .006, AR - nr * .040 + V((0, 0, .012)), AR - nr * .040 - V((0, 0, .013))]; tl = nr.cross(V((0, 0, 1))); o = rejilla('anilla_t', lambda u, v: P[round(u * 5)] + tl * (v - .5) * .034, 5, 2, 'cinto_r'); grosor(saca(o), .0045); pesar(o, wa)
for k in (1, -1): boton(p + nr * .012 + tl * k * .009 - V((0, 0, .028)), nr, .0055, wa)

# el hueco del escote y las mangas por dentro de su vuelta, cuando ya no hace falta apoyar nada en el mono
bm = bmesh.new(); bm.from_mesh(MO.data); cortar(bm, lambda p: (abre(p.z) if p.z < alt(122) else 31 * PX) - abs(p.x) if p.y < .012 and p.z > alt(168) else -.05); bm.to_mesh(MO.data); bm.free(); pesar(MO, lana)
for l in 'lr': h, c = H['upperarm_' + l], H['lowerarm_' + l]; quitar(MO, lambda p: p.x * h.x > 0 and abs(p.x) > .26 and (p - h).dot(c - h) / (c - h).length_squared > .74)
quitar(cuerpo, lambda p: .02 < p.z < alt(178) and (por_brazo(p) < .75 or p.z < alt(380)) or p.z < .16 or .3 < por_brazo(p) < .74 or abs(p.x) > .11 and p.z < ZN - .03 and por_brazo(p) < .74 or p.z > ZO + .070)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
