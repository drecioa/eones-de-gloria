# Viste a Sun Wukong: cara de mono con pelo dorado, diadema, plumas de faisán, armadura de láminas de oro, piel de tigre, cola y el bastón Ruyi Jingu Bang. Todo es geometría propia.
from sastre import *
PELO = (.66, .36, .085)
material('laminas', 'metal', (.46, .25, .06), (.84, .54, .16), filas=True); material('oro', 'metal', (.58, .33, .09), (.88, .60, .20)); material('rojo', 'tela', (.22, .010, .010), (.46, .030, .022)); material('tigre', 'pelo', (.44, .19, .030), (.74, .38, .085), franjas=('z', 21, (.030, .016, .010)))
material('pelaje', 'pelo', (.34, .16, .030), (.68, .38, .095)); material('cara', 'cuero', (.36, .17, .10), (.56, .31, .19)); material('negro', 'laca', (.010, .008, .010), (.035, .028, .030)); material('granate', 'tela', (.090, .012, .012), (.20, .028, .024))
ACABADO['piel'] = dict(valor=.80, tinte=(1, .78, .56)); ACABADO['ojos'] = (2.4, 1.7, .3); ACABADO['cejas'] = (1.4, .8, .2)

# --- cara: hocico corto, arco de las cejas y pelo por toda la cabeza menos la cara
fz = CR.y - CY
esfera('hocico', V((0, fz + .022, ZO - .066)), .046, 'cara', cabeza, (1.02, .88, .74)); esfera('napia', V((0, fz - .012, ZO - .038)), .016, 'cara', cabeza, (1.25, .8, .8))
pesar(tubo('boca', [V((.040 * math.sin(a), fz + .020 - .044 * math.cos(a), ZO - .072 + .010 * abs(math.sin(a)))) for a in [math.radians(-75 + 150 * i / 14) for i in range(15)]], .0026, 'negro', False, 5), cabeza)
pesar(tubo('arco_cejas', [V((.052 * math.sin(a), fz + .034 - .040 * math.cos(a), ZO + .024 - .004 * math.cos(3 * a))) for a in [math.radians(-85 + 170 * i / 14) for i in range(15)]], .010, 'cara', False, 8), cabeza)
for s in (1, -1): cupula('oreja', V((s * (CX + .004), CR.y - .008, ZO - .008)), V((s, -.35, .1)), (.034, .040, .016), 1.5, 'cara', cabeza)
r = []
for p in base.polygons:
    c, n = p.center, p.normal
    if c.z < ZN - .02 or abs(c.x) > .14: continue
    x, z = abs(c.x), c.z - ZO; frente = c.y < CR.y - .030
    if frente and x < .056 + .016 * (z > -.01) and -.100 < z < .052 - .4 * max(0, .012 - x): continue
    if c.z < ZO - .125 and c.y < 0 and p.index % 2: continue
    arriba = paso(.03, .13, z); L = .045 + .060 * arriba + .030 * (z < -.05)
    r.append((c - n * .003, n * mezcla(.45, .9, arriba) + V((c.x * 1.5, .35 + .4 * arriba, mezcla(-1, 1.1, arriba))), L))
pesar(mechones('pelo', r, PELO, .0095, 0, .35), lambda p: {'head': (q_ := paso(ZN - .02, ZN + .05, p.z)), 'neck_01': 1 - q_})
cinta('diadema', 'oro', ZO + .058, .024, .016, 'oro')
for s in (1, -1):
    pesar(tubo('voluta', [V((s * (.010 + .024 * math.sin(t * 4.4) * (1 - .5 * t)), fz - .022, ZO + .074 + .026 * t + .014 * math.cos(t * 4.4))) for t in [i / 16 for i in range(17)]], .0055, 'oro', False, 6), cabeza)
    l = [V((s * (.050 + .34 * t ** 1.2), CR.y - .02 + .60 * t ** 1.5, ZO + .10 + .62 * t - .62 * t ** 2.6)) for t in [i / 30 for i in range(31)]]; pesar(tubo('pluma_f', l, .008, 'rojo', False, 5, [.0085 - .006 * i / 30 for i in range(31)]), cabeza)
    r = [(l[i].lerp(l[i + 1], random.random()), (l[i + 1] - l[i]).normalized() + V((random.uniform(-.6, .6), random.uniform(-.3, .3), random.uniform(-.6, .6))), .052) for i in range(1, 30) for _ in range(5)]; pesar(mechones('faisan', r, (.52, .075, .022), .0065, 0, .5), cabeza)

# --- cuerpo
prenda('mono', 'granate', .12, ZN - .01, .009, 1.95, (.070, .06), 6)
faldon('falda', 'granate', ZT, ZR - .02, .085, 14, .016, .014)
f = lamelar('coraza', 'laminas', ZT - .015, ZH - .045, 7, .021, .010); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'oro'), tronco)
for g in (32, -32, 88, -88, 150, -150): colgante(f'tigre{g}', 'tigre', g, 28, ZT - .03, ZR + .10, 1, .042, 'oro' if abs(g) == 32 else None, .080)
colgante('panel', 'rojo', 0, 12, ZT - .03, ZR - .03, 1, .052, 'oro', .090)
banda('faja', 'rojo', ZT + .040, ZT - .045, .036, .012); banda('cinto', 'oro', ZT + .012, ZT - .018, .050, .004)
esfera('hebilla', cen(0, talle(0, ZT) + .058, ZT - .002), .040, 'oro', tronco, (1.15, .4, 1))
for l in 'lr':
    s = 1 if l == 'l' else -1
    hombrera('hombrera', 'laminas', l, 1.2, .18, 3, .040, 'oro', .013); cupula('leon_' + l, H['upperarm_' + l] + V((s * .010, 0, .020)), V((s * .7, 0, .75)), (.076, .080, .062), 1.4, 'oro', lambda p, l=l: {'upperarm_' + l: .6, 'clavicle_' + l: .4})
    aro('brazal', l, 'lowerarm', 'hand', .22, .92, .014, 'oro', 'oro', .004); aro('bota', l, 'calf', 'foot', .16, 1.02, .016, 'negro', 'oro'); escarpe(l, 'negro', 0)
    r = []
    for _ in range(110):
        t = random.uniform(.86, 1.04); q_ = H['lowerarm_' + l].lerp(H['hand_' + l], t); d = (H['hand_' + l] - H['lowerarm_' + l]).normalized(); a = random.uniform(0, 6.283); o_ = d.orthogonal().normalized(); e = o_ * math.cos(a) + d.cross(o_) * math.sin(a); r.append((q_ + e * .026, e * .5 + d, .045))
    pesar(mechones('muneca' + l, r, PELO, .006), lambda p, l=l: {'hand_' + l: .5, 'lowerarm_' + l: .5})
capa([arbol, *superficie('mono')], lambda a: talle(a, ZC) + .04, ZH - 1.53, .98, .015, 'rojo')
g, w = collar('panuelo', 'rojo', .070, .128, .034, .004, sobre=superficie('mono'))
k = g(0, .55); esfera('nudo', k + V((0, -.022, 0)), .030, 'rojo', rigido, (1.2, .8, .9))
for s in (1, -1): pesar(rejilla('cabo', lambda u, v, s=s: k + V((s * (.018 + .055 * v) + (u - .5) * .050 * (.6 + v), -.030 - .008 * math.sin(u * 7), -.015 - .150 * v)), 5, 8, 'rojo'), rigido)

# --- cola en S con cuatro huesos, que mueve animar.py
C = [V((0, .085, ZC + .01)), V((.02, .27, ZC - .10)), V((.05, .45, ZC - .04)), V((.06, .52, ZC + .16)), V((.03, .44, ZC + .33))]; cadena('cola', C, 'pelvis')
def cola(t): i = min(3, int(t * 4)); f_ = t * 4 - i; a, b, c, d = C[max(0, i - 1)], C[i], C[i + 1], C[min(4, i + 2)]; return (b * 2 + (c - a) * f_ + (a * 2 - b * 5 + c * 4 - d) * f_ ** 2 + (b * 3 - a - c * 3 + d) * f_ ** 3) / 2
def wc(p): t = min(range(41), key=lambda i: (cola(i / 40) - p).length) / 40 * 4 - .5; i = max(0, min(3, int(max(0, t)))); f_ = max(0, min(1, t - i)); return {f'cola_{i+1}': 1 - f_, f'cola_{min(4, i+2)}': f_} if i < 3 else {'cola_4': 1}
pesar(tubo('cola', [cola(i / 24) for i in range(25)], .02, 'pelaje', False, 8, [.024 - .008 * i / 24 for i in range(25)]), wc)
r = [(cola(t), (cola(min(1, t + .03)) - cola(max(0, t - .03))).normalized() * .9 + V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * .55, .055 + .05 * (t > .93)) for t in [random.uniform(.02, .99) for _ in range(330)]]
pesar(mechones('cola', r, PELO, .0075, 0, .35), wc)

# --- Ruyi Jingu Bang
q = agarre('r')
tallo(q, 'baston', [(0, -.86), (.0185, -.86), (.0185, .98), (0, .98)], 'negro', 'r')
for z0, z1 in ((-.90, -.66), (.78, 1.02)): tallo(q, 'casquillo', [(0, z0), (.022, z0 + .004), (.028, z0 + .020), (.024, z0 + .045), (.024, z1 - .045), (.028, z1 - .020), (.022, z1 - .004), (0, z1)], 'oro', 'r', 14)
for z in (-.30, .42): tallo(q, 'anilla', [(.018, z - .016), (.023, z - .010), (.023, z + .010), (.018, z + .016)], 'oro', 'r')

quitar(cuerpo, lambda p: p.z < ZN - .04 and por_brazo(p) < 1.85)
terminar(); ver_prueba()
