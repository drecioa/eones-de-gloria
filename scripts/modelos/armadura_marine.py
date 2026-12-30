# Viste al marine según las vistas de Diego: casco con funda de camuflaje, camisa remangada, correaje de lona con cartucheras y cantimplora, polainas, botas y el fusil Garand en su propio hueso.
from ropero import *
from mathutils import noise
VERDE, CAMI, LONA, FUNDA, BOTA, PAVON = 'verde_m', 'camiseta_m', 'lona_m', 'funda_m', 'bota_m', 'pavon_m'
material(VERDE, 'tela', (.060, .062, .022), (.135, .135, .052)); material('verde_i', 'tela', (.060, .062, .022), (.135, .135, .052), limpio=True)  # entrepierna: los muslos se tocan en reposo y el horneado la dejaría negra
material(CAMI, 'tela', (.13, .115, .045), (.27, .24, .105)); material(LONA, 'tela', (.22, .150, .058), (.45, .325, .145)); material('hilo_p', 'tela', (.13, .115, .045), (.26, .225, .10))
ACABADO['detalle'] = (1.7, [FUNDA]); material(FUNDA, 'tela', (.27, .175, .070), (.47, .325, .150), ranas=(20, (.125, .062, .026), (.070, .078, .030))); material('forro_m', 'tela', (.045, .048, .018), (.10, .10, .042))
material(BOTA, 'cuero', (.050, .022, .012), (.150, .070, .040), rug=(.50, .68)); material('suela_m', 'cuero', (.030, .018, .012), (.085, .052, .036), rug=(.72, .88)); material('cordon_m', 'tela', (.045, .022, .012), (.13, .070, .040))
material(PAVON, 'metal', (.070, .074, .082), (.20, .205, .22)); material('hebilla_m', 'metal', (.055, .052, .048), (.17, .165, .155)); material('nogal_m', 'cuero', (.070, .022, .011), (.215, .078, .036), rug=(.36, .52)); material('baquelita', 'laca', (.018, .017, .016), (.060, .058, .054), rugosidad=.50)
material('pelo_m', 'pelo', (.012, .007, .004), (.050, .028, .016))
ACABADO['piel'] = dict(valor=.92, sat=1.0, tinte=(1., .90, .80)); ACABADO['cejas'] = (3, 2, 1.5); ACABADO['ojos'] = (.34, .22, .13); random.seed(6)
PX = ZO / 1400  # metros por píxel de las vistas: ojos en la fila 107 y suelas en la 1507, con el centro en la columna 512
alt = lambda y: (1507 - y) * PX

# --- camisa: holgada, con la tela recogida sobre el cinturón y las mangas subidas por encima del codo
def holgura(c, n):
    y = 1507 - c.z / PX; b = por_brazo(c)
    if b < .15: return .020 * math.exp(-((y - 548) / 42) ** 2) + (.018 * noise.noise(V((c.x * 11, c.y * 11, c.z * 17 + 3))) + .005 * math.sin(c.z * 70 + 5 * c.x)) * paso(330, 500, y) + .004
    return .013 * paso(.05, .45, b) + (.016 * noise.noise(V((c.x * 13, c.y * 9, c.z * 21))) + .006 * math.sin(b * 26 + c.y * 22)) * paso(.25, .8, b)
prenda('camisa', VERDE, alt(592), ZN + .010, .015, .80, (.064, .055), 8, holgura); pesar(bpy.data.objects['camisa'], lana); CAM = superficie('camisa')[0]
AB = [(215, 60), (245, 50), (272, 33), (300, 14), (318, 2)]; abre = lambda z: interpola([(y, a) for y, a in AB], 1507 - z / PX)[0] * PX if z > alt(318) else -1  # abertura del cuello
divisa('camisa', CAMI, lambda x, z: z > alt(320) and abs(x) < abre(z) + .010)
for l in 'lr':  # la manga acaba dentro de su vuelta
    h, c = H['upperarm_' + l], H['lowerarm_' + l]; quitar(bpy.data.objects['camisa'], lambda p: p.x * h.x > 0 and abs(p.x) > .27 and (p - h).dot(c - h) / (c - h).length_squared > .74)
en_f = lambda x, y, sep=.004, sup=None: ante(sup or CAM, (x - 512) * PX, alt(y), sep)
en_t = lambda x, y, sep=.004, sup=None: ante(sup or CAM, (512 - x) * PX, alt(y), sep, 1)
def parche(nombre, f, mat, nu=14, nv=12, alto=.006, sup=None, canto=.10, g=None, peso=lana, en=None):
    """Trozo de tela cosido encima: f(u, v) da el píxel de la vista; los cantos bajan hasta la prenda."""
    def q(u, v): k = min(1, min(u, 1 - u, v, 1 - v) / canto); return (en or en_f)(*f(u, v), alto * k ** .5 + (g(u, v) if g else 0) - .001, sup)
    return pesar(saca(rejilla(nombre, q, nu, nv, mat)), peso)
def frente(p, sup=None): q, n = (sup or CAM).find_nearest(p)[:2]; return n if n.dot(V((p.x, p.y, 0))) > 0 else -n
def boton(p, n, r=.0105, w=None, mat='hebilla_m'): pesar(torno('boton', [(0, .0034), (r * .55, .0032), (r * .72, .0046), (r * .92, .0042), (r, .0020), (r, -.002)], 14, mat, mira(p, n)), w or fijo(p))
linea('camiseta', [en_f(512 + x, 263 - .010 * x * x, .0030) for x in range(-46, 47, 4)], CAMI, .0062)
for s in (1, -1):  # vuelta del escote y hoja del cuello
    den, fue = [(50, 236), (40, 262), (20, 292), (0, 320)], [(62, 252), (58, 273), (34, 300), (2, 325)]
    f = lambda u, v: (lambda a, b: (512 + s * mezcla(a[0], b[0], u), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v)); parche('solapa', f, VERDE, 8, 18, .010, None, .10); linea('solapa_h', [en_f(*f(.88, t / 20), .0105) for t in range(2, 20)])
    den, fue = [(68, 216), (60, 238), (50, 263)], [(94, 228), (104, 254), (100, 281)]; f = lambda u, v: (lambda a, b: (512 + s * mezcla(a[0], b[0], u), mezcla(a[1], b[1], u)))(tramo2(den, v), tramo2(fue, v))
    parche('hoja', f, VERDE, 10, 12, .018, None, .07); linea('hoja_h', [en_f(*f(.90, t / 12), .0187) for t in range(1, 12)] + [en_f(*f(t / 10, .93), .0187) for t in range(9, 0, -1)])
quitar(bpy.data.objects['camisa'], lambda p: p.y < 0 and abs(p.x) < abre(p.z) + .02 and p.z > alt(262 - .010 * (p.x / PX) ** 2))
NK = V((0, H['neck_01'].y, 0)); hombro_ = lambda x, y, sep=.010: V((x, y, caer(x, y, sep, [CAM])))
def cuello(u, v):  # se alza por la nuca y cae sobre los hombros
    a = math.radians(mezcla(60, 300, u)); q = abs(math.pi - a) / math.pi; d = V((math.sin(a), -math.cos(a), 0)); alza = mezcla(alt(190), alt(202), paso(.35, .66, q)); c = NK + V((0, 0, alza)); k = arbol.ray_cast(c, d); den = c + d * (min(.09, k[3] if k[0] else .06) + .015)
    fuera_ = hombro_(den.x + d.x * .038, den.y + d.y * .042); fuera_.z = max(fuera_.z, alza - .048); return den.lerp(fuera_, v) + V((d.x * .5, d.y * .5, .8)) * .010 * math.sin(math.pi * v)
o = rejilla('cuello', cuello, 60, 6, VERDE); grosor(o, .004); pesar(o, lambda p: {'spine_03': .8, 'neck_01': .2})
parche('tapeta', lambda u, v: (mezcla(501, 535, u), mezcla(322, 562, v)), VERDE, 8, 34, .005, None, .16)
for x in (506, 530): linea('tapeta_h', [en_f(x, y, .0052) for y in range(328, 560, 8)])
for y in (336, 420, 508): p = en_f(514, y, .0045); boton(p, frente(p), .0112)
for s in (1, -1):
    B = lambda u, v, s=s: (512 + s * mezcla(mezcla(37, 37, v), mezcla(130, 121, v), u) - s * 5 * max(0, v - .88) / .12 * (2 * u - 1), mezcla(362, 473, v) - 12 * max(0, abs(2 * u - 1) - .76) / .24 * v); parche('bolsillo', B, VERDE, 14, 14, .0065, None, .07)
    T_ = lambda u, v, s=s: (512 + s * mezcla(34, 143, u), mezcla(341, 366 + 20 * (1 - abs(2 * u - 1)) ** .9 + 6 * u, v)); parche('tapa', T_, VERDE, 18, 7, .013, None, .08); linea('tapa_h', [en_f(*T_(mezcla(.05, .95, i / 20), .87), .0137) for i in range(21)])
    linea('bolsillo_h', [en_f(*B(a, b), .0070) for a, b in [(.06, .3 + .63 * i / 8) for i in range(9)] + [(.06 + .88 * i / 10, .93) for i in range(1, 10)] + [(.94, .93 - .63 * i / 8) for i in range(9)]])
    p = en_f(512 + s * 91, 373, .013); boton(p, frente(p), .0100)
linea('canesu', [en_t(x, 296 - .00012 * (x - 512) ** 2, .003) for x in range(368, 660, 12)], r=.0018); linea('espalda', [en_t(512, y, .002) for y in range(300, 372, 8)], r=.0014)
for l in 'lr':  # vuelta gruesa de la manga
    s = 1 if l == 'l' else -1; S = cana(l, 'upperarm', 'lowerarm', .60, .84, .026, lambda t: .010 * t + .006 * math.sin(math.pi * t)); w = lambda p, l=l: {'upperarm_' + l: 1}
    chapa('vuelta', lambda u, v, mas=0: S(u, v, mas + .0035 * math.sin(4 * math.pi * u + 9 * v)), VERDE, w, 40, 8, g=.012); linea('vuelta_h', [S(i / 40, .86, .0035 * math.sin(4 * math.pi * i / 40 + 9 * .86) + .0008) for i in range(40)], VERDE, .0022, w, True)

# --- pantalón: bragueta, costuras, bolsillos de atrás y la tela abolsada sobre las polainas
def vuelo(c, n):
    y = 1507 - c.z / PX; s = 1 if c.x > 0 else -1; f = math.exp(-((y - 1172) / 46) ** 2)
    q = paso(960, 1090, y) * (1 - paso(1196, 1212, y)); a = c.x * (1 if c.x > 0 else -1)
    if y > 760 and n.x * s < -.05 and abs(c.x) < .075: return -.012 * paso(.05, .45, -n.x * s)  # por dentro los muslos casi se tocan: sin holgura, para que una pernera no se meta en la otra
    return .013 * paso(640, 820, y) * (1 - paso(1190, 1210, y)) * (.55 + .45 * abs(n.x)) + .024 * f + q * (.022 * noise.noise(V((c.x * 12, c.y * 12, c.z * 23))) + .009 * math.sin(c.z * 62 + 14 * c.y + 9 * a)) + .014 * noise.noise(V((c.x * 7, c.y * 7, c.z * 12))) * paso(640, 760, y) - .010 * paso(1192, 1212, y)
prenda('pantalon', VERDE, alt(1222), alt(585), .014, -9, (.085, .10), 7, vuelo); o = bpy.data.objects['pantalon']
for v in o.data.vertices:
    if v.co.z < H['thigh_l'].z - .16: g = {o.vertex_groups[x.group].name[-2:]: x.weight for x in v.groups}; s = 1 if g.get('_l', 0) > g.get('_r', 0) else -1; v.co.x = s * max(v.co.x * s, .004)
PA = superficie('pantalon')[0]; wpa = como(o); teñir(o, 'verde_i', lambda p: abs(p.x) < .06 and p.z > alt(1100))
linea('bragueta', [en_f(512 + (0 if y < 720 else 0), y, .002, PA) for y in range(625, 760, 9)], r=.0022, peso=wpa); linea('bragueta_h', [en_f(512 + 26 * min(1, (1 - max(0, (y - 690) / 55) ** 2)) ** .5 if y < 745 else 512, y, .002, PA) for y in range(625, 746, 8)], peso=wpa)
for l, s in (('l', 1), ('r', -1)):
    h, k, t_ = H['thigh_' + l], H['calf_' + l], H['foot_' + l]; eje = lambda z, h=h, k=k, t_=t_: h.lerp(k, (h.z - z) / (h.z - k.z)) if z > k.z else k.lerp(t_, min(1, (k.z - z) / (k.z - t_.z)))
    for d in (V((s, -.05, 0)),): linea('costura', [r[0] + d * .0016 for i in range(44) if (r := PA.ray_cast(eje(z := mezcla(alt(690), alt(1196), i / 43)), d))[0]], peso=wpa, r=.0017)
    G = lambda u, v, s=s: (512 + s * mezcla(mezcla(34, 36, v), mezcla(128, 126, v), u), mezcla(660, 762, v) - 12 * max(0, abs(2 * u - 1) - .76) / .24 * v); parche('trasero', G, VERDE, 14, 12, .0065, PA, .07, None, wpa, en_t)
    G2 = lambda u, v, s=s: (512 + s * mezcla(32, 131, u), mezcla(656, 684 + 20 * (1 - abs(2 * u - 1)), v)); parche('tapa_t', G2, VERDE, 16, 6, .0125, PA, .08, None, wpa, en_t); linea('tapa_th', [en_t(*G2(mezcla(.05, .95, i / 20), .87), .0132, PA) for i in range(21)], peso=wpa)
    p = en_t(512 + s * 82, 690, .0125, PA); boton(p, frente(p, PA), .010, wpa)
    # polainas de lona, abrochadas por fuera
    ZA, ZK = alt(1200), alt(1404); w = lambda p, l=l: {'calf_' + l: (q := paso(H['foot_' + l].z - .02, H['foot_' + l].z + .06, p.z)), 'foot_' + l: 1 - q}; G = []
    for i in range(40):
        a = 2 * math.pi * i / 40; d = V((math.sin(a), -math.cos(a), 0)); f_ = []
        for j in range(25):
            z = mezcla(ZA, ZK, j / 24); y = 1507 - z / PX; c = eje(z); r = arbol.ray_cast(c, d); r = min(.095, r[3] if r[0] else .06); q = paso(1290, 1330, y) * (1 - paso(1385, 1400, y))
            f_.append(c + d * (max(r + .012, interpola([(1200, .060), (1300, .049), (1370, .050), (1404, .060)], y)[0]) + q * (.0045 * math.sin(y * .16 + 1.6 * math.sin(a + 1) + s) + .003 * noise.noise(V((d.x * 2, d.y * 2, y * .07))))))
        G.append(f_)
    for _ in range(2): G = [[(G[i - 1][j] + G[(i + 1) % 40][j] + G[i][j] * 2) / 4 for j in range(25)] for i in range(40)]
    S = lisa(G, lambda p: p - eje(p.z)); chapa('polaina', S, LONA, w, 40, 24, g=.006)
    for v in (.035, .955): linea('polaina_h', [S(i / 40, v, .0008) for i in range(40)], LONA, .0022, w, True)
    uf = .25 if s > 0 else .75; u1, u2 = uf - s * .015, uf + s * .115  # borde de cierre, por fuera; las trabillas vienen de delante
    relieve('cierre', S, [(u1 + s * .012, .02 + .96 * i / 20) for i in range(21)], .011, LONA, w, .0040); linea('cierre_h', [S(uf - s * .105, .02 + .95 * i / 20, .001) for i in range(21)], LONA, .0024, w)
    for i, v in enumerate((.09, .30, .50, .64, .80, .93)):
        relieve('trabilla', S, [(uf - s * (.100 - .100 * t / 8), v) for t in range(9)], .0125, LONA, w, .0050); p = S(uf, v, .0035); boton(p, S(uf, v, .02) - p, .0098, w)
    # botas de cuero con puntera, cordones y suela gruesa
    escarpe(l, BOTA, 0); ES = piezas[-1]; PI = ES.data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
    for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.30, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.24, 1.36, paso(-.05, .02, v.co.y)) + .010))
    PI = [v.co for v in ES.data.vertices]; yt = max(p.y for p in PI); AE = superficie('escarpe_' + l)[0]; xc = sum(p.x for p in PI if p.y < -.12) / sum(p.y < -.12 for p in PI); pie_ = lambda p, l=l: {'foot_' + l: 1}
    baja = lambda x, y, h=.001: (lambda q: q[0] + V((0, 0, h)) if q[0] else None)(AE.ray_cast(V((x, y, .25)), V((0, 0, -1)))); yp = min(p.y for p in PI) + .078
    pesar(tubo('puntera', [q for x in range(-36, 37, 4) if (q := baja(xc + x * .001, yp + .000012 * x * x))], .0020, BOTA, False, 4), lambda p, l=l: {'ball_' + l: 1})
    for x in (.021, -.021): pesar(tubo('ojetera', [q for i in range(9) if (q := baja(xc * .45 + H['foot_' + l].x * .55 + x, yp + .030 + .062 * i / 8))], .0026, BOTA, False, 4), pie_)
    for i in range(4):
        y = yp + .040 + .0155 * i; x0 = xc * .45 + H['foot_' + l].x * .55
        for a in (1, -1):
            if (P := [q for t in range(7) if (q := baja(x0 + a * mezcla(-.017, .017, t / 6), y + .0155 * t / 6, .0028))]): pesar(tubo('cordon', P, .0021, 'cordon_m', False, 5), pie_); esfera('ojete', P[0], .0036, 'hebilla_m', pie_, (1, 1, .6))
    ya, NS = min(p.y for p in PI), 26; bajos = [p for p in PI if p.z < .06]; CO = []  # la suela sigue el contorno del zapato y sobresale un dedo
    for i in range(NS):
        y = mezcla(ya + .016, yt - .012, i / (NS - 1)); f = [p.x for p in bajos if abs(p.y - y) < .012]; CO.append((y, min(f), max(f)))
    for _ in range(3): CO = [tuple((CO[max(0, i - 1)][k] + 2 * CO[i][k] + CO[min(NS - 1, i + 1)][k]) / 4 for k in range(3)) for i in range(NS)]
    lazo = [V((b + .005, y, 0)) for y, _, b in CO] + [V((mezcla(CO[-1][2], CO[-1][1], t), yt + .004, 0)) for t in (.2, .5, .8)] + [V((a_ - .005, y, 0)) for y, a_, _ in CO[::-1]] + [V((mezcla(CO[0][1], CO[0][2], t), ya - .004 - .016 * math.sin(math.pi * t) ** .8, 0)) for t in (.15, .35, .5, .65, .85)]; cs = sum(lazo, V()) / len(lazo)
    corte_ = [(0, .034), (.95, .034), (1, .031), (1, .016), (.97, .014), (.985, .012), (.985, .001), (0, .001)]
    pesar(rejilla('suela', lambda u, v: (lambda c, p: cs + (p - cs) * c[0] + V((0, 0, c[1])))(corte_[round(v * 7)], lazo[round(u * len(lazo)) % len(lazo)]), len(lazo), 7, 'suela_m', True), lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - paso(b.y - .02, b.y + .03, p.y), 'foot_' + l: paso(b.y - .02, b.y + .03, p.y)})

# --- correaje de lona: cinturón con su enganche, tirantes en aspa, cartucheras, cantimplora y botiquín
def fuera_j(a, z):
    d = V((math.sin(a), -math.cos(a), 0)); return max([k[3] for t in (CAM, PA) if (k := t.ray_cast(V((0, 0, z)), d))[0]] or [.16])
ZB = alt(606); RB = [max(fuera_j(2 * math.pi * i / 72, ZB + dz) for dz in (-.028, -.014, 0, .014, .028)) for i in range(72)]
for _ in range(4): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1)
def cinto(u, v, m=0): a = 2 * math.pi * u; w = 2 * v - 1; return cen(a, rb(a) + .006 + .002 * (1 - w * w) + m, ZB + w * .0285)
o = rejilla('cinto', cinto, 96, 6, LONA, True); grosor(o, .006); pesar(o, tronco)
for v in (.10, .90): linea('cinto_h', [cinto(i / 96, v, .0062) for i in range(96)], peso=tronco, cierra=True)
wc = fijo(cinto(0, .5), tronco)
for s in (1, -1): marco_h(cinto(s * .0085, .5, .010), V((0, -1, 0)), V((1, 0, 0)), .0085, .037, 'hebilla_m', wc, .0042, False); [pesar(torno('remache', [(0, .003), (.004, .002), (.0048, -.001)], 10, 'hebilla_m', mira(cinto(s * .036, v, .006), V((0, -1, 0)))), wc) for v in (.22, .78)]
for a in (95, 108, 150, 165, -150, -165): [pesar(torno('ojal', [(0, .0004), (.0028, .0006), (.0040, .0014), (.0046, 0)], 10, 'hebilla_m', mira(cinto(a / 360, v, .006), cen(math.radians(a), 1, 0))), tronco) for v in (.22, .78)]
def bolsa(nombre, g, z, w, h, d, corte=.5, cae=.30):
    """Bolsa colgada del cinturón a g grados: caja mullida, costura central y tapa en pico con su broche."""
    a = math.radians(g); c = cen(a, rb(a) + .012 + d / 2, z); f = V((c.x, c.y, 0)); e = .012; n = (cen(a, 1, 0) - cen(a, 0, 0)).normalized(); t = (cinto(a / (2 * math.pi) + .01, .5) - cinto(a / (2 * math.pi) - .01, .5)); t = V((t.x, t.y, 0)).normalized(); n = V((t.y, -t.x, 0)); n = n if n.dot(f) > 0 else -n
    M = Matrix.Translation(c) @ Matrix((t, n, V((0, 0, 1)))).transposed().to_4x4(); wb = fijo(V((c.x * .7, c.y * .7, max(z, ZB - .01))), tronco); q = lambda x, y, z_: M @ V((x, y, z_)); pot = lambda t: math.copysign(abs(t) ** .42, t)
    def caja(u, v):  # cuerpo de lona con las aristas blandas y algo más lleno por abajo
        an = 2 * math.pi * u; j = 2 * v - 1; k = (1 - abs(j) ** 7) ** .30; return q(pot(math.cos(an)) * w / 2 * k * (1 + .03 * (1 - v)), pot(math.sin(an)) * d / 2 * k * (1 + .10 * math.sin(math.pi * (1 - v))) , j * h / 2)
    pesar(rejilla(nombre, caja, 32, 14, LONA, True), wb); L = lambda u: h * (cae + corte * .5 * (1 - abs(2 * u - 1)) ** 1.1)
    def tapa(u, v, m=0):  # sale de atrás, dobla por arriba y cae por delante
        x = (2 * u - 1) * (w / 2 + .003); s_ = v * (d + L(u)); y, z_ = (-d / 2 + s_, h / 2 + .002) if s_ < d - .008 else (d / 2 + .005, h / 2 - (s_ - d))
        b = 1 - abs(2 * u - 1) ** 6 * .35; return q(x, y + m * (s_ >= d - .008) - (1 - b) * .012, z_ + m * (s_ < d - .008) - (1 - b) * .010 * (s_ < d))
    o = rejilla(nombre + '_t', tapa, 16, 16, LONA); grosor(saca(o), .0045); pesar(o, wb); linea(nombre + '_h', [tapa(.07, .5 + .43 * i / 6, .0058) for i in range(7)] + [tapa(.07 + .86 * i / 16, .935, .0058) for i in range(1, 16)] + [tapa(.93, .93 - .43 * i / 6, .0058) for i in range(7)], peso=wb)
    linea(nombre + '_c', [q(0, d / 2 * 1.09, h * (-.44 + .5 * i / 6)) for i in range(7)], LONA, .0030, wb); p = q(0, d / 2 + .0085, h / 2 - L(.5) * .62); boton(p, n, .0115, wb)
for s in (1, -1): bolsa('cartuchera', s * 37, alt(622), .104, .112, .046)
bolsa('botiquin', 84, alt(668), .078, .116, .052, .3, .34)
def cantimplora(g, z, w, h, d):
    a = math.radians(g); c = cen(a, rb(a) + .016 + d / 2, z); t = cinto(g / 360 + .01, .5) - cinto(g / 360 - .01, .5); t = V((t.x, t.y, 0)).normalized(); n = V((t.y, -t.x, 0)); n = n if n.dot(V((c.x, c.y, 0))) > 0 else -n
    M = Matrix.Translation(c) @ Matrix((t, n, V((0, 0, 1)))).transposed().to_4x4(); q = lambda x, y, z_: M @ V((x, y, z_)); wb = fijo(V((c.x * .7, c.y * .7, ZB - .01)), tronco)
    P = [(0, 0), (.02, .55), (.07, .82), (.16, .95), (.34, 1), (.60, 1), (.76, .93), (.86, .78), (.94, .52), (1, .32)]; anc = lambda v: interpola(P, v)[0]; pot = lambda t: math.copysign(abs(t) ** .72, t)
    def cuerpo_(u, v, m=0): an = 2 * math.pi * u; k = anc(v); return q(pot(math.cos(an)) * (w / 2 * k + m), pot(math.sin(an)) * (d / 2 * k ** .7 + m), (v - .5) * h)
    pesar(rejilla('cantimplora', cuerpo_, 36, 26, LONA, True), wb)
    for u in (0, .5): linea('cantimplora_h', [cuerpo_(u, .04 + .80 * i / 20, .0012) for i in range(21)], LONA, .0026, wb)
    for s in (1, -1):  # las dos tapas que abrochan delante
        T = lambda u, v, s=s: cuerpo_(.25 - s * mezcla(.215, .012, u), mezcla(.93, .60 + .10 * (abs(2 * u - .9)) ** 2, v), .0035 + .0025 * min(1, 6 * min(u, 1 - u, v + .1, 1 - v)))
        o = saca(rejilla('oreja', T, 10, 10, LONA)); pesar(o, wb); linea('oreja_h', [T(.05 + .9 * i / 12, .92) + n * .001 for i in range(13)], peso=wb); p = T(.62, .72) + n * .002; boton(p, n, .0105, wb)
    E_ = Matrix.Translation(q(0, 0, h * .46)); pesar(torno('gollete', [(.021, -.012), (.021, .012), (.025, .014), (.025, .020), (.020, .022)], 20, 'hebilla_m', E_), wb); pesar(torno('tapon', [(.022, .018), (.0275, .020), (.0275, .044), (.024, .048), (0, .048)], 24, 'baquelita', E_), wb)
    for i in range(14): an = 2 * math.pi * i / 14; d_ = V((math.cos(an), math.sin(an), 0)); pesar(tubo('estria', [E_ @ (d_ * .0275 + V((0, 0, z_))) for z_ in (.022, .043)], .0022, 'baquelita', False, 5), wb)
cantimplora(-93, alt(660), .124, .165, .070)
ANC = .040
for s in (1, -1):  # tirante: del cinturón al hombro, y por la espalda hasta el otro costado
    xb = 512 + s * (104 if s > 0 else 128); P = [en_f(mezcla(xb, 512 + s * 104, (i / 20) ** .8), mezcla(588, 262, i / 20)) for i in range(21)]; Pt = [en_t(512 + s * mezcla(88, -92, i / 24), mezcla(262, 588, i / 24)) for i in range(25)]; y0, y1 = P[-1].y, Pt[0].y; xh = s * 104 * PX; xt = -Pt[0].x if Pt[0].x * s < 0 else Pt[0].x
    Pt = [V((-p.x, p.y, p.z)) if Pt[0].x * s < 0 else p for p in Pt]
    P += [hombro_(mezcla(xh, Pt[0].x, t), mezcla(y0, y1, t), .004) for t in (.12, .25, .38, .5, .62, .75, .88)] + Pt
    Q_, N_, L_ = cincha('tirante', P, ANC, LONA, CAM, .0060 + .002 * (s > 0))
    for i in (4, 9, 14, 45, 50): d = Q_[i + 1] - Q_[i - 1]; marco_h(Q_[i] + N_[i] * .0115, N_[i], d, .0125, .0235, 'hebilla_m', fijo(Q_[i]), .0032, False)
    for i, j in ((9, 14), (45, 50)): cincha('doble', [Q_[k] + N_[k] * .0075 for k in range(i, j + 1)], ANC * .86, LONA, CAM, .0035, hilos=False, pega=False)
    a0 = cinto((45 if s > 0 else -52) / 360, .5, .014)  # el cabo suelto, que cuelga por debajo del cinturón
    g = 62 if s > 0 else -56; ar = math.radians(g); cab = [cen(ar + .0012 * i * (1 if s > 0 else -1), rb(ar) + .020 + .003 * math.sin(i * .5), mezcla(alt(560), alt(735 if s < 0 else 712), i / 12)) for i in range(13)]; n = V((math.sin(ar), -math.cos(ar), 0)); la = V((math.cos(ar), math.sin(ar), 0)); wt = fijo(V((cab[4].x * .8, cab[4].y * .8, ZB)), tronco)
    o = rejilla('cabo', lambda u, v: cab[round(u * 12)] + la * (v - .5) * ANC * .92, 12, 4, LONA); grosor(saca(o), .005); pesar(o, wt); [linea('cabo_h', [p + la * k * ANC * .36 + n * .0056 for p in cab], peso=wt) for k in (1, -1)]
    for i in (3, 9): marco_h(cab[i] + n * .007, n, V((0, 0, 1)), .0115, .0225, 'hebilla_m', wt, .0032, False)
parche('rombo', lambda u, v: (512 + (2 * u - 1) * 30 * (1 - abs(2 * v - 1) * .75), mezcla(346, 408, v)), LONA, 8, 8, .017, None, .12, None, lana, en_t)

# --- casco de acero con la funda de camuflaje, el barbuquejo suelto y el pelo que asoma
TOPE = ZO + 100 * PX; RX, RY = CX + .032, CY + .030; ala_ = lambda g: ZO + interpola([(0, .040), (35, .034), (70, -.004), (105, -.034), (150, -.044), (180, -.046)], abs(g))[0]
def casco_(u, v, m=0):
    g = u * 360 - 180; a = math.radians(g); zb = ala_(g); t = min(1, v / .84) * math.pi / 2; k = math.sin(t) ** .90; z = zb + .012 + (TOPE - zb - .012) * math.cos(t) ** .92; f = max(0, (v - .84) / .16); k += f ** 1.4 * mezcla(.17, .10, abs(g) / 180); z -= .012 * f
    arruga = .0022 * noise.noise(V((math.sin(a) * 4, math.cos(a) * 4, v * 7))) * paso(.25, .6, v) + .0016 * math.sin(g * .42) * paso(.72, .86, v)
    return V((k * (RX + m + arruga) * math.sin(a), CR.y + .004 - k * (RY + m + arruga) * math.cos(a), z + m * math.cos(t)))
o = rejilla('casco', casco_, 84, 28, FUNDA, True); grosor(o, .004); pesar(o, cabeza)
pesar(tubo('casco_r', [casco_(i / 84, 1) + V((0, 0, .002)) for i in range(84)], .0062, FUNDA, True, 7), cabeza); pesar(tubo('casco_c', [casco_(i / 84, .80, .001) for i in range(84)], .0022, FUNDA, True, 5), cabeza)
pesar(tubo('casco_s', [casco_(.5, .80 - .80 * i / 20, .0005) for i in range(20)] + [casco_(0, .80 * i / 20, .0005) for i in range(21)], .0024, FUNDA, False, 5), cabeza)
pesar(rejilla('forro', lambda u, v: (lambda p: V((p.x * .90, CR.y + (p.y - CR.y) * .90, p.z - .002)))(casco_(u, mezcla(.70, .95, v))), 48, 4, 'forro_m', True), cabeza)
for g in (-92, 92, 180):  # presillas con su broche
    u = (g + 180) / 360 % 1; pesar(saca(rejilla('presilla', lambda a, b: casco_(u + (a - .5) * .034, mezcla(.76, 1, b), .0045 - .003 * (a in (0, 1))), 3, 6, LONA)), cabeza); p = casco_(u, .86, .006); boton(p, V((p.x, p.y - CR.y, .02)), .0085, cabeza)
for s in (1, -1):  # barbuquejo: cuelga por delante de la oreja
    x0 = CX + .016; y0 = CR.y - .030; zt = ZO + .020; P = [V((s * (x0 - .006 * math.sin(i / 10 * math.pi)), y0 - .010 * i / 10, mezcla(zt, ZO - .098, i / 10))) for i in range(11)]; wh = lambda p: {'head': 1}
    o = rejilla('barbuquejo', lambda u, v: P[round(u * 10)] + V((0, (v - .5) * .0185, 0)), 10, 2, LONA); grosor(o, .0035); pesar(o, wh); marco_h(P[8] + V((s * .002, 0, 0)), V((s, 0, 0)), V((0, 0, 1)), .0085, .0125, 'hebilla_m', wh, .0026, False); bloque('puntera_b', LONA, Matrix.Translation(P[10] - V((0, 0, .004))), (.010, .020, .016), wh, .003)
concha('pelo', 'pelo_m', lambda g: ZO + interpola([(0, .062), (46, .060), (58, .018), (72, -.006), (84, .012), (104, .010), (118, -.050), (150, -.078), (180, -.084)], abs(g))[0], .0060, -.03, 60, 16); quitar(piezas[-1], lambda p: p.z > ZO + .066)

# --- fusil M1 Garand, sacado de las vistas en que lo lleva: aquí, cogido por la garganta en el puño derecho
qd = agarre('r'); G_ = (qd.to_3x3() @ V((0, 0, 1))).normalized(); dr = (H['middle_01_r'] - H['hand_r']).normalized(); arr = -(dr - G_ * dr.dot(G_)).normalized(); C0 = qd.translation; TI = math.radians(14)  # la garganta sube 14 grados hacia el cañón
CA, UP = G_ * math.cos(TI) - arr * math.sin(TI), arr * math.cos(TI) + G_ * math.sin(TI); LD = CA.cross(UP); war = lambda p: {'arma': 1}
E = lambda s, h, x=0: C0 + CA * (s - .285) + UP * (h + .058) + LD * x  # s: metros desde la cantonera; h: altura sobre el eje del cañón; x: hacia su derecha
def cuerpo_f(nombre, T, mat, nu=20, nv=40, p=.62, tapas=True):  # T = [(s, arriba, abajo, medio ancho)]: sección redondeada a lo largo del fusil
    s0, s1 = T[0][0], T[-1][0]; pot = lambda t: math.copysign(abs(t) ** p, t)
    def f(u, v):
        v = (v * nv - 1) / (nv - 2) if tapas else v; k = 0 if tapas and (v < -1e-6 or v > 1 + 1e-6) else 1; s = mezcla(s0, s1, max(0, min(1, v))); a, b, w = interpola(T, s); an = 2 * math.pi * u; return E(s, (a + b) / 2 + (a - b) / 2 * pot(math.sin(an)) * k, w * pot(math.cos(an)) * k)
    return pesar(rejilla(nombre, f, nu, nv, mat, True), war)
ejec = lambda s, h: Matrix.Translation(E(s, h)) @ Matrix((LD, UP, -CA)).transposed().to_4x4() @ Matrix.Diagonal((1, 1, -1, 1))
vara = lambda n, P, r, mat=PAVON, l=12: pesar(tubo(n, [E(*p) for p in P], r, mat, False, l), war)
ladr = lambda n, s, h, x, L, a, w, mat=PAVON, b=.0025: bloque(n, mat, Matrix.Translation(E(s, h, x)) @ Matrix((CA, UP, LD)).transposed().to_4x4(), (L, a, w), war, b)
cuerpo_f('culata', [(.012, -.032, -.162, .0215), (.05, -.031, -.158, .0230), (.12, -.029, -.143, .0235), (.19, -.030, -.120, .0225), (.245, -.036, -.100, .0205), (.285, -.032, -.086, .0205), (.325, -.014, -.076, .0230), (.37, -.002, -.070, .0265), (.45, .002, -.066, .0275), (.60, .002, -.062, .0275), (.74, -.002, -.056, .0265), (.868, -.004, -.050, .0245)], 'nogal_m', 22, 52)
cuerpo_f('cantonera', [(-.002, -.034, -.158, .0205), (.004, -.031, -.163, .0222), (.0125, -.031, -.163, .0222)], PAVON, 22, 6)
cuerpo_f('guardamano', [(.655, .012, -.012, .0205), (.67, .020, -.012, .0225), (.76, .021, -.012, .0225), (.868, .018, -.012, .0210)], 'nogal_m', 20, 12)
cuerpo_f('recamara', [(.335, .004, -.030, .0170), (.350, .015, -.030, .0205), (.40, .019, -.030, .0225), (.50, .020, -.030, .0225), (.60, .021, -.030, .0230), (.645, .020, -.030, .0220)], PAVON, 20, 16, .50)
ladr('tolva', .545, .0215, 0, .085, .006, .026, 'baquelita', .002); ladr('cerrojo', .475, .022, .002, .085, .012, .024); ladr('puente', .435, .022, 0, .016, .014, .042)
ladr('alza', .390, .030, 0, .050, .016, .034); ladr('dioptra', .392, .043, 0, .010, .020, .013, PAVON, .003)
for x, r in ((-.027, .0115), (.027, .0105)): pesar(torno('tambor_a', [(0, -.006), (r * .9, -.006), (r, -.004), (r, .004), (r * .9, .006), (0, .006)], 14, PAVON, Matrix.Translation(E(.386, .032, x)) @ LD.to_track_quat('Z', 'Y').to_matrix().to_4x4()), war)
vara('biela', [(.47, .004, .0265), (.58, .004, .0275), (.66, -.006, .0275), (.72, -.014, .0245), (.88, -.020, .0140)], .0058, PAVON, 8); vara('maneta', [(.500, .006, .027), (.502, .010, .040), (.494, .012, .050)], .0058, PAVON, 8)
for s, L, m in ((.650, .016, 1.05), (.876, .034, 1.0)): cuerpo_f('fleje', [(s - L / 2, .0245 * m, -.0585 * m, .0265 * m), (s - L * .3, .0265 * m, -.0605 * m, .0290 * m), (s + L * .3, .0265 * m, -.0605 * m, .0290 * m), (s + L / 2, .0235 * m, -.0565 * m, .0260 * m)], PAVON, 20, 6)
pesar(torno('canon', [(0, .60), (.0135, .60), (.0135, .88), (.0118, .90), (.0112, 1.045), (.0105, 1.050), (.0105, 1.085), (.0125, 1.088), (.0125, 1.110), (.0105, 1.114), (.0062, 1.114), (.0062, 1.095), (0, 1.095)], 16, PAVON, ejec(0, 0)), war)
pesar(torno('gases', [(0, .885), (.0120, .885), (.0120, .97), (.0145, .975), (.0145, 1.055), (.0125, 1.062), (0, 1.062)], 14, PAVON, ejec(0, -.0265)), war)
cuerpo_f('abrazadera', [(1.012, .0150, -.0400, .0150), (1.018, .0170, -.0430, .0175), (1.048, .0170, -.0430, .0175), (1.054, .0150, -.0400, .0150)], PAVON, 18, 6)
ladr('punto', 1.033, .030, 0, .010, .026, .0040, PAVON, .0010); [vara('oreja_p', [(1.033, .018, s * .008), (1.033, .032, s * .0135), (1.033, .046, s * .0125)], .0036, PAVON, 6) for s in (1, -1)]
ladr('cajon', .425, -.071, 0, .150, .010, .034); vara('guardamonte', [(.345, -.076, 0), (.350, -.098, 0), (.372, -.112, 0), (.400, -.110, 0), (.418, -.094, 0), (.424, -.074, 0)], .0046, PAVON, 8); vara('gatillo', [(.392, -.072, 0), (.388, -.086, 0), (.376, -.099, 0)], .0040, PAVON, 6)
for s, h in ((.876, -.062), (.115, -.148)): vara('portafusil', [(s, h, 0), (s, h - .012, .010), (s, h - .024, .0105), (s, h - .026, 0), (s, h - .024, -.0105), (s, h - .012, -.010), (s, h, 0)], .0030, 'hebilla_m', 6)
K_ = [(mezcla(.876, .115, t), mezcla(-.087, -.173, t) - .070 * math.sin(math.pi * t) ** .8) for t in [i / 28 for i in range(29)]]  # portafusil de lona, flojo
o = rejilla('correa_f', lambda u, v: E(*K_[round(u * 28)], (v - .5) * .031), 28, 3, LONA); grosor(o, .0042); pesar(o, war)
for i in (3, 9): p, q = E(*K_[i - 1]), E(*K_[i + 1]); t = (q - p).normalized(); marco_h(E(*K_[i]) + t.cross(LD) * .001, t.cross(LD), t, .0090, .0190, 'hebilla_m', war, .0032, False)
sc['fusil'] = [*C0, *CA, *UP, 1.114 - .285, .058, TI]

quitar(cuerpo, lambda p: .02 < p.z < alt(330) and (por_brazo(p) < .75 or p.z < alt(900)) or p.z < .16 or p.z > ZO + .075 or .3 < por_brazo(p) < .75 or abs(p.x) > .12 and p.z < ZN - .03 and por_brazo(p) < .75)
terminar(('Eyes', 'Eyebrows', 'Eyelashes')); ver_prueba()
