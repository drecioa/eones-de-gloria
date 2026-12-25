# Viste a Gengis Kan: gorro de piel, armadura lamelar, capa, arco recurvo y carcaj. Todo es geometría propia.
from sastre import *
PIEL = (.22, .16, .11)
material('lamas', 'metal', (.10, .12, .16), (.24, .27, .34), filas=True); material('marino', 'tela', (.014, .020, .050), (.035, .048, .10)); material('granate', 'tela', (.085, .010, .014), (.18, .022, .028)); material('oro', 'metal', (.48, .26, .08), (.74, .47, .16))
material('cuero_g', 'cuero', (.050, .020, .012), (.17, .075, .036)); material('trenza', 'pelo', (.005, .004, .004), (.024, .019, .017))
ACABADO['piel'] = dict(valor=.72)

prenda('mono', 'marino', .10, ZN + .01, .012, 1.95, (.066, .05), 7)
faldon('casaca', 'marino', ZT, ZR - .02, .12, 16, .018, .016)
f = lamelar('coraza', 'lamas', ZT - .02, ZH - .06, 7, .024, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'oro'), tronco)
for g in (28, -28, 82, -82, 180): colgante(f'faldar{g}', 'lamas', g, 25 if abs(g) < 180 else 34, ZT - .03, ZR + .08, 6, .036, 'oro', .090, .008)
banda('faja', 'granate', ZT + .035, ZT - .045, .040, .010); banda('cinto', 'cuero_g', ZT + .012, ZT - .024, .052, .004, 'oro')
for z, r in ((ZT - .006, .044), (ZH - .15, .050)):
    pesar(torno('disco', [(0, .016), (.4 * r, .013), (.5 * r, .007), (.75 * r, .012), (.95 * r, .007), (r, 0)], 24, 'oro', Matrix.Translation(cen(0, talle(0, z) + (.058 if z < ZH - .2 else .036), z)) @ V((0, -1, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), tronco)
for l in 'lr':
    hombrera('hombrera', 'lamas', l, 1.15, .24, 4, .046, 'oro'); aro('brazal', l, 'lowerarm', 'hand', .30, .95, .013, 'cuero_g', 'oro')
    escarpe(l, 'cuero_g', 0); aro('bota', l, 'calf', 'foot', .16, 1.02, .018, 'cuero_g', 'oro')
capa([arbol, *superficie('mono')], lambda a: talle(a, ZC) + .04, ZH - 1.53, .98, .015, 'granate')
g, w = collar('manto', 'cuero_g', .080, .200, .036, .0, sobre=superficie('mono')); r = []
for i in range(2000):
    u, v = random.random(), random.random() ** .8; p = g(u, v); c = V((p.x, p.y + .018, 0)).normalized()
    r.append((p, c * .8 + V((random.uniform(-.3, .3), 0, -1.3 if v > .3 else -.4)), random.uniform(.045, .075)))
pesar(mechones('manto', r, PIEL, .0062, .012, .5), w)

# --- gorro: cúpula granate, vuelta de piel, remate y crin roja
concha('gorro', 'granate', lambda g: ZO + mezcla(.055, -.075, paso(75, 110, abs(g))), .026)
esfera('remate', V((0, CR.y, CR.z + CZ + .040)), .022, 'oro', cabeza, (1, 1, 1.5)); r = []
for i in range(1300):
    a = random.uniform(0, 2 * math.pi); h = random.uniform(-.5, .5); n = V((math.sin(a), -math.cos(a), 0))
    r.append((V((n.x * (CX + .024), CR.y + n.y * (CY + .024), ZO + .074 + .046 * h)), n * 1.0 + V((random.uniform(-.4, .4), random.uniform(-.4, .4), h * 1.3)), random.uniform(.036, .055)))
pesar(mechones('gorro', r, PIEL, .0065, .006, .5), cabeza)
r = [(V((0, CR.y, CR.z + CZ + .060)), V((random.uniform(-.25, .25), 1, random.uniform(.2, .7))), random.uniform(.16, .26)) for _ in range(120)]
pesar(mechones('crin_roja', r, (.36, .040, .018), .008, .12), cabeza)
for s in (1, -1):  # trenzas con anillas
    l = [V((s * (CX + .008 + .012 * t), CR.y - .035 - .045 * t, mezcla(ZO + .03, ZH - .10, t))) for t in [k / 22 for k in range(23)]]; ww = lambda p: {'head': (q_ := paso(ZN, ZO - .04, p.z)), 'spine_03': 1 - q_}
    pesar(tubo('trenza', l, .014, 'trenza', False, 8, [.016 + .0035 * math.sin(k * 2.1) for k in range(23)]), ww)
    for k in (13, 21): pesar(tubo('anilla', [l[k] + V((0, 0, .014)), l[k], l[k] - V((0, 0, .014))], .021, 'oro', False, 10), ww)
r = [(V((s * random.uniform(.006, .030), CR.y - CY + .004 + .008 * random.random(), ZO - .058)), V((s * .9, -.10, -.75)), .042) for s in (1, -1) for _ in range(45)]
r += [(V((random.uniform(-.014, .014), CR.y - CY + .010, ZO - .110)), V((random.uniform(-.2, .2), -.15, -1)), .055) for _ in range(60)]
pesar(mechones('bigote', r, (.018, .014, .012), .0045, .0), cabeza)

# --- arco recurvo en la izquierda, carcaj y sable a la cintura
q = agarre('l'); mano = lambda p: {'hand_l': 1}; ej = q.to_3x3() @ V((0, 0, 1)); fr = (H['middle_01_l'] - H['hand_l']).normalized(); fr = (fr - ej * fr.dot(ej)).normalized(); c0 = q.translation
arco = [c0 + ej * .62 * math.sin(t * 1.35) / math.sin(1.35) + fr * (-.20 * abs(t) ** 1.7 + .15 * max(0, abs(t) - .72) / .28) for t in [i / 24 - 1 for i in range(49)]]
pesar(tubo('arco', arco, .014, 'cuero_g', False, 8, [.017 - .009 * abs(i / 24 - 1) for i in range(49)]), mano)
pesar(tubo('empunadura', [c0 + ej * z for z in (-.06, 0, .06)], .020, 'granate', False, 10), mano)
for t in (6, 42): pesar(tubo('refuerzo', arco[t - 2:t + 3], .0165, 'oro', False, 8), mano)
pesar(tubo('cuerda', [arco[2], arco[46]], .0028, 'lamas', False, 4), mano)
cad = lambda p: {'pelvis': 1}
p0, p1 = cen(math.radians(-108), talle(-1.88, ZT) + .105, ZT + .10), cen(math.radians(-122), talle(-2.1, ZT) + .17, ZT - .30)
pesar(tubo('carcaj', [p1.lerp(p0, i / 6) for i in range(7)], .05, 'cuero_g', False, 12, [.040 + .012 * i / 6 for i in range(7)]), cad); pesar(tubo('carcaj_r', [p0 + V((.050 * math.cos(a), .050 * math.sin(a), 0)) for a in [2 * math.pi * i / 16 for i in range(16)]], .007, 'oro'), cad)
d = (p0 - p1).normalized(); r = []
for i in range(9):
    b = p0 + V((random.uniform(-.028, .028), random.uniform(-.028, .028), 0)); pesar(tubo('flecha', [b - d * .05, b + d * .16], .0035, 'madera', False, 5), cad)
    r += [(b + d * (.09 + .012 * k), V((math.cos(a), math.sin(a), 0)) * .5 + d, .040) for k in range(4) for a in (0, 2.1, 4.2)]
pesar(mechones('flechas', r, (.55, .50, .44), .006), cad)
p0, p1 = cen(math.radians(70), talle(1.2, ZT) + .09, ZT - .01), cen(math.radians(118), .52, ZT - .36)
pesar(tubo('sable', [p0.lerp(p1, i / 12) + V((0, 0, -.05 * math.sin(math.pi * i / 12))) for i in range(13)], .020, 'cuero_g', False, 10), cad); pesar(tubo('sable_p', [p0, p0 + (p0 - p1).normalized() * .07, p0 + (p0 - p1).normalized() * .13 + V((0, 0, -.015))], .013, 'oro', False, 8), cad)

quitar(cuerpo, lambda p: p.z < ZN - .02 and por_brazo(p) < 1.9 or p.z > ZO + .085)
terminar(); ver_prueba()
