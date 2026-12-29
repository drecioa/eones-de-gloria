# Viste a la Momia según las vistas de Diego: vendada de pies a cabeza, con la boca abierta, nemes con la cobra, collar, cinturón y brazales de oro con esmeraldas, y faldellín de jirones. Todo es geometría propia.
from ropero import *
O_ = 'oro_c'; material('oro_c', 'metal', (.48, .25, .050), (.82, .52, .14)); material('esmalte', 'tela', (.004, .040, .050), (.012, .105, .125), limpio=True); material('gema', 'laca', (.004, .10, .035), (.012, .30, .10))
material('venda', 'tela', (.30, .225, .15), (.60, .495, .37)); material('venda_o', 'tela', (.24, .175, .115), (.50, .40, .29)); material('fondo', 'tela', (.17, .125, .080), (.36, .275, .19)); material('jiron', 'tela', (.28, .205, .135), (.58, .475, .35))
material('diente', 'laca', (.30, .20, .085), (.62, .50, .29)); material('ojo', 'laca', (.05, .75, .08), (.25, 1, .22))
ACABADO['piel'] = dict(valor=.52, sat=.62, tinte=(1.04, .93, .78), rug=(.66, .82), surcos=.85, labios=(.12, .045, .033))

# --- vendas: aros planos que ciñen la piel. Cada uno monta sobre el siguiente, con el canto de arriba más alto
def region(*grupos):  # la piel que sigue a esos huesos, para que un rayo al brazo no dé en el costado
    ids = {i for i, n in enumerate(base_grupos) if n.startswith(grupos)}; dentro = {v.index for v in base.vertices if sum(g.weight for g in v.groups if g.group in ids) > .35}
    return BVHTree.FromPolygons([v.co.copy() for v in base.vertices], [tuple(p.vertices) for p in base.polygons if all(i in dentro for i in p.vertices)])
def venda(c, n, ancho, arb, peso, sep=.004, mat=None, nu=36, lejos=.4, alto=.0045, tope=.4):
    """Aro alrededor de c, perpendicular a n. sep es lo que se levanta de la piel."""
    n = n.normalized(); x = n.orthogonal().normalized(); y = n.cross(x); F = (-.5, -.15, .2, .5); f1, f2 = random.uniform(0, 6), random.uniform(0, 6); R = []
    for v in F:
        r = []
        for i in range(nu):
            d = x * math.cos(2 * math.pi * i / nu) + y * math.sin(2 * math.pi * i / nu); o = c + n * ancho * v; h = arb.ray_cast(o + d * lejos, -d, lejos)[0]; r.append((h - o).length if h else None)
        if sum(q is not None for q in r) < nu * .4: return
        while None in r: r = [q if q is not None else (max([p for p in (r[i - 1], r[(i + 1) % nu]) if p is not None], default=None)) for i, q in enumerate(r)]
        for _ in range(3): r = [max(q, (r[i - 1] + r[(i + 1) % nu]) / 2) for i, q in enumerate(r)]  # tensa: salta los huecos
        R.append([min(tope, (r[i - 1] + 2 * q + r[(i + 1) % nu]) / 4) for i, q in enumerate(r)])
    PERFIL = ((-.5, 0, -.006), (-.485, 0, alto * .45), (-.15, 1, alto * .62), (.2, 2, alto * .85), (.485, 3, alto), (.5, 3, -.006))
    def g(u, v):
        i = round(u * nu) % nu; a = 2 * math.pi * i / nu; w, k, h = PERFIL[round(v * 5)]; canto = .06 * math.sin(3 * a + f1) + .05 * math.sin(7 * a + f2) * (abs(w) > .3); return c + n * ancho * (w * (1 + canto) + .10 * math.sin(2 * a + f2)) + (x * math.cos(a) + y * math.sin(a)) * (R[k][i] + sep + h)
    return pesar(rejilla('venda', g, nu, 5, mat or random.choice(('venda', 'venda', 'venda_o')), True), peso)
def vendar(a, b, n_, ancho, arb, peso, tilt=14, sep=.003, nu=30, frente=V((0, -1, 0)), **k):
    """Fila de vendas de a hacia b, ladeadas unas a un lado y otras al otro."""
    d = (b - a).normalized(); lado = d.cross(frente).normalized(); fr = lado.cross(d)
    for i in range(n_):
        s = 1 if i % 2 else -1; n = Matrix.Rotation(math.radians(s * tilt * random.uniform(.6, 1.3)), 3, fr) @ Matrix.Rotation(math.radians(random.uniform(-7, 7)), 3, lado) @ d; venda(a.lerp(b, (i + .5) / n_), -n, ancho * random.uniform(.85, 1.15), arb, peso, sep + .0030 * (i % 3 == 1), nu=nu, **k)

bm = trozo(lambda c: c.z < ZN + .05, [lambda c: c.z - ZN - .03], .001, 0, None, 0); pesar(objeto('fondo', bm, 'fondo'), pesos_cuerpo)
tor = arbT
for i in range(9): z = mezcla(ZT + .01, ZH - .10, i / 8); s = 1 if i % 2 else -1; venda(V((0, .0, z)), V((s * .30 * random.uniform(.6, 1.2), random.uniform(-.08, .08), 1)), .058, tor, pesos_cuerpo, .003 + .003 * (i % 3 == 0), nu=60)
for i, (z, t, q) in enumerate(((ZH - .115, .62, .10), (ZH - .095, -.66, .10), (ZH - .20, .52, 0), (ZH - .185, -.50, 0), (ZH - .045, .40, .05), (ZH - .030, -.42, .05))): venda(V((0, .01, z)), V((t, q, 1)), .062, tor, pesos_cuerpo, .006 + .003 * (i % 3), nu=64)
for l in 'lr':
    s = 1 if l == 'l' else -1; b_ = region('upperarm_' + l, 'lowerarm_' + l, 'clavicle_' + l); h, c, m = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]; d = (c - h).normalized()
    vendar(h + d * .03, c + d * .01, 8, .050, b_, pesos_cuerpo, 17); vendar(c, m, 8, .044, b_, pesos_cuerpo, 15)
    for i in range(3): venda(h + d * (.005 + .045 * i), Matrix.Rotation(math.radians((-24, 20, -14)[i]) * s, 3, V((0, 1, 0))) @ d, .060, b_, pesos_cuerpo, .006 + .002 * i, nu=40)
    p_ = region('hand_' + l, 'lowerarm_' + l); mc = H['middle_01_' + l]; vendar(m.lerp(mc, -.10), m.lerp(mc, .86), 4, .030, p_, pesos_cuerpo, 14, .002, 24, lejos=.12, tope=.056)
    for f in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        J = [H[f'{f}_0{k}_{l}'] for k in (1, 2, 3)] + [T[f'{f}_03_{l}']]; df = region(*[f'{f}_0{k}_{l}' for k in (1, 2, 3)])
        for k in range(1 if f == 'thumb' else 0, 3):
            for t in (.25, .75): venda(J[k].lerp(J[k + 1], t), J[k] - J[k + 1] + V((random.uniform(-.006, .006), random.uniform(-.006, .006), 0)), .015, df, pesos_cuerpo, .0008, nu=10, lejos=.02, alto=.0022, tope=.014 if f == 'thumb' else .0115)
    g_ = region('thigh_' + l, 'calf_' + l, 'foot_' + l); mu, ro, to = H['thigh_' + l], H['calf_' + l], H['foot_' + l]
    vendar(mu.lerp(ro, .42), ro + V((0, 0, .02)), 6, .056, g_, pesos_cuerpo, 13, nu=36, tope=.12); vendar(ro + V((0, 0, .02)), to + V((0, 0, .015)), 10, .056, g_, pesos_cuerpo, 17, nu=32, tope=.10)
    pf = region('foot_' + l, 'ball_' + l); bo = H['ball_' + l]; ta = V((to.x, to.y + .045, .040)); vendar(ta, V((bo.x, bo.y - .012, .022)), 6, .036, pf, pesos_cuerpo, 14, .002, 28, frente=V((0, 0, 1)), lejos=.14, tope=.075); venda(V((to.x, to.y + .01, .062)), V((0, -.75, 1)), .040, g_, pesos_cuerpo, .005, nu=30, lejos=.16, tope=.095)

# --- cabeza: la frente, el puente de la nariz y el mentón vendados. Los ojos y la boca quedan libres, y las vendas del mentón siguen a la mandíbula
cz = region('head', 'mandibula', 'neck'); O2 = V((0, CR.y - .01, ZO))
def banda_cara(z, rol, cabeceo, ancho, sep, **k): venda(O2 + V((0, 0, z)), Matrix.Rotation(math.radians(rol), 3, V((0, 1, 0))) @ Matrix.Rotation(math.radians(cabeceo), 3, V((1, 0, 0))) @ V((0, 0, 1)), ancho, cz, pesos_cuerpo, sep, nu=52, lejos=.25, tope=.14, alto=.0035, **k)
for z, rol, sep in ((.052, 7, .001), (.040, -9, .002), (.030, 4, .001)): banda_cara(z, rol, -4, .022, sep)
for rol, sep in ((27, .002), (-27, .004)): banda_cara(-.030, rol, 2, .020, sep)
for y, inc, x in ((-.052, .10, .12), (-.032, .28, -.14)): venda(V((0, CR.y + y, ZO - .03)), V((x, 1, inc)), .026, cz, pesos_cuerpo, .001, nu=52, lejos=.25, tope=.17, alto=.0035)  # de la mandíbula a las sienes
for z, rol, cab in ((-.103, 5, 30), (-.112, -6, 34)): banda_cara(z, rol, cab, .020, .001)
vendar(V((0, H['neck_01'].y - .01, ZN - .01)), V((0, H['neck_01'].y - .02, ZO - .185)), 4, .030, region('neck', 'spine_03'), pesos_cuerpo, 9, .002, 36, lejos=.16, tope=.085)

# --- ojos encendidos y dientes gastados: los de arriba en la cabeza y los de abajo en la mandíbula
ojos_ = [v.co for v in bpy.data.objects['Eyes'].data.vertices]
for s in (1, -1): q = [p for p in ojos_ if p.x * s > 0]; c = sum(q, V()) / len(q); esfera('ojo', c + V((0, .0015, 0)), sorted((p - c).length for p in q)[len(q) // 2] * .985, 'ojo', cabeza)
LAB = [(v.co, pesos_cuerpo(v.co).get('mandibula', 0)) for v in {i: base.vertices[i] for p in base.polygons if 'lips' in base.materials[p.material_index].name for i in p.vertices}.values()] if base.materials else []
arriba_, abajo_ = [p for p, w in LAB if w < .45], [p for p, w in LAB if w >= .45]; zs = min(p.z for p in arriba_ if abs(p.x) < .012); zi = max(p.z for p in abajo_ if abs(p.x) < .012); yl = min(p.y for p in arriba_ if abs(p.x) < .015); yb = min(p.y for p in abajo_ if abs(p.x) < .015); print('labios', zs - ZO, zi - ZO, yl, yb)
for filas, z, y, sube, hueso, W_ in ((9, zs, yl, 1, 'head', .024), (9, zi, yb, -1, 'mandibula', .021)):
    for i in range(filas):
        t = i / (filas - 1) * 2 - 1; col = abs(t) in (.5, .75) and sube > 0; an = 1.15 * t; p = V((W_ * math.sin(an) / math.sin(1.15), y + .010 + .024 * (1 - math.cos(an)), z + (.001 if sube > 0 else .0075) + random.uniform(-.001, .001))); L = (.020 if col else .0145) * random.uniform(.8, 1.1); w = .0046 * random.uniform(.85, 1.1)
        eje = Matrix.Translation(p) @ Matrix.Rotation(-an, 4, 'Z') @ Matrix.Rotation(random.uniform(-.12, .12), 4, 'Y'); f = lambda u, v: eje @ V((w * (1 - .35 * v - (.55 * v * v if col else 0)) * math.cos(2 * math.pi * u), .0026 * math.sin(2 * math.pi * u) * (1 - .4 * v), sube * (.006 - L * v))); pesar(rejilla('diente', f, 6, 3, 'diente', True), en(hueso)); esfera('diente_p', f(0, 1).lerp(f(.5, 1), .5), w * (.35 if col else .62), 'diente', en(hueso), (1, .6, .6))

# --- nemes verde azulado y oro: dos paños caen sobre el pecho y por la espalda baja una coleta anillada
usej_, hombros = usej_placas(O_, 'esmalte', .232, .058, 9)
nemes, cae, VF = nemes_real(O_, 'esmalte', 'gema', 1.1, .72)
su = superficie('usej')[0]
for s in (1, -1):
    def paño(u, v, mas=0, s=s):
        z = mezcla(ZH + .120, ZH - .060, v); x = s * (mezcla(.112, .076, paso(0, 1, v)) + (u - .5) * mezcla(.050, .062, v)); a = nemes(.004 if s > 0 else .996, mezcla(VF, 1, .72)); k = su.ray_cast(V((x, -.8, z)), V((0, 1, 0)))[0]; y = min(a.y + .030, (k.y if k else 9)) - .022 - .012 * math.cos(math.pi * (u - .5)); return V((x, y - mas, z))
    P_ = [[paño(i / 12, j / 24) for j in range(25)] for i in range(13)]
    for _ in range(4): P_ = [[(P_[i][max(0, j - 1)] + 2 * P_[i][j] + P_[i][min(24, j + 1)]) / 4 for j in range(25)] for i in range(13)]
    S = lisa(P_, lambda p: V((0, -1, 0)), False); chapa('pano', S, 'esmalte', cae, 14, 26, .001, 0, 1, False, .010)
    for v in (.46, .76): relieve('pano_f', S, [(i / 14, v) for i in range(15)], .024, O_, cae, .0045)
def coleta(t): a = nemes(.5, .985); return V((0, a.y + .008 + .010 * math.sin(math.pi * t), mezcla(a.z + .030, a.z - .150, t)))
pesar(tubo('coleta', [coleta(i / 14) for i in range(15)], .019, 'esmalte', False, 12, [.021 * min(1, (1.03 - i / 14) * 6) ** .5 for i in range(15)]), cae)
for t in (.03, .10, .20, .30, .40, .50, .60, .70): pesar(tubo('coleta_a', [coleta(t - .022), coleta(t), coleta(t + .022)], .0245, O_, False, 14, [.0225, .0250, .0225]), cae)

# --- faldellín: cinco capas de jirones deshilachados que bajan en diagonal del centro a los costados, por delante y por detrás
ZF_ = .735; falda = falda_corta(ZF_, 1); ZA, ZB_ = 1.160, 1.072
def deshilado(u, k): return .020 * abs((u * 60 + k * .37) % 1 * 2 - 1) + .018 * (math.sin(u * 211 + k) * .5 + .5) * (math.sin(u * 53 + 2 * k) > .1)
for k in range(5):
    def capa_(u, v, mas=0, k=k):
        g = abs(math.sin(2 * math.pi * u)); fin_ = min(1., .06 + .165 * k + .34 * g ** .9 + (.10 if math.cos(2 * math.pi * u) < 0 else 0)) + deshilado(u, k); ini = max(0, fin_ - .40) if k else 0; t = mezcla(ini, fin_, v)
        return falda(u, t, .005 + .0042 * (4 - k) + .015 * v ** 2 + .0030 * math.sin(u * 2 * math.pi * 19 + k * 2 + 3 * v) * v + mas, 0)
    chapa('jirones', capa_, 'jiron' if k % 2 else 'venda', tronco, 240, 7, 0, 0, 1, True, .004)
delantal = lambda u, v, mas=0: falda(((u - .5) * 2 * mezcla(.026, .036, v)) % 1, .06 + v * (.98 + .13 * (1 - abs(u * 2 - 1)) * paso(.82, 1, v)), .044 + .004 * v + mas, 0)
chapa('delantal', delantal, 'esmalte', tronco, 12, 28, .002, 0, 1, False, .007)
relieve('delantal_g', delantal, [(.08, i / 24) for i in range(25)] + [(.08 + .84 * i / 10, .985) for i in range(1, 10)] + [(.92, 1 - i / 24) for i in range(25)], .017, O_, tronco, .0075)

# --- cinturón de oro con la esmeralda, y brazales que se abren hacia el codo
cinto = lambda u, v, mas=0: cen(2 * math.pi * u, max(talle(2 * math.pi * u, z := mezcla(ZA, ZB_, v)), talle(2 * math.pi * u, ZA)) + .034 + mas, z); chapa('cinto', cinto, O_, tronco, 72, 6)
for v in (.08, .92): relieve('cinto_r', cinto, vuelta(v), .022, O_, tronco, .010, True)
hz = cinto(0, .5, .004); q = mira(hz, (0, -1, .05)); pesar(torno('hebilla', [(0, -.004), (.062, -.004), (.064, .006), (.059, .016), (.050, .017), (.044, .008), (0, .006)], 40, O_, q), tronco); esfera('hebilla_g', q @ V((0, 0, .006)), .044, 'gema', tronco, (1, .50, 1))
for l in 'lr':
    s = 1 if l == 'l' else -1; w = lambda p, l=l: {'lowerarm_' + l: 1}; S = cana(l, 'lowerarm', 'hand', .36, .97, .011, lambda t: .020 * (1 - t) ** 1.6); chapa('brazal', S, O_, w, 40, 14)
    for v, an in ((.05, .026), (.95, .026)): relieve('brazal_r', S, vuelta(v, 40), an, O_, w, .010, True)
    fu = V((s * .62, -.45, .62)); u0 = max(range(40), key=lambda i: (S(i / 40, .45, .01) - S(i / 40, .45)).normalized().dot(fu)) / 40; c = S(u0, .45, .001); n = (S(u0, .45, .02) - c).normalized(); d = (H['hand_' + l] - H['lowerarm_' + l]).normalized(); d = (d - n * d.dot(n)).normalized(); M = Matrix((n.cross(d), d, n)).transposed().to_4x4(); M.translation = c
    pesar(torno('brazal_o', [(0, -.006), (.030, -.006), (.031, .005), (.027, .012), (.022, .010), (.020, .004), (0, .003)], 28, O_, M @ Matrix.Diagonal((.92, 1.42, 1, 1))), w); pesar(torno('brazal_g', [(.0215 * math.sin(math.pi / 2 * i / 6), .003 + .013 * math.cos(math.pi / 2 * i / 6)) for i in range(7)], 24, 'gema', M @ Matrix.Diagonal((.90, 1.42, 1, 1))), w)

quitar(cuerpo, lambda p: p.z < ZN or p.z > ZO + .070)
terminar(()); ver_prueba()
