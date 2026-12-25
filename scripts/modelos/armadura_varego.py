# Viste al Varego: yelmo con anteojera y cota, lamelar, capa roja, barba rubia trenzada y gran hacha danesa.
from ropero import *
material('lamas', 'metal', (.13, .14, .16), (.34, .36, .39), filas=True); RUBIA = (.44, .27, .10); ACABADO['pelo'] = (2.0, 1.35, .68)
prenda('mono', 'pardo', .10, ZN + .01, .009, 1.95, (.066, .05), 6); faldon('loriga', 'malla', ZT, ZR + .06, .075, 14, .010, .012); prenda('cota', 'malla', ZT - .04, ZN - .005, .016, .95, (.072, .07), 5); f = lamelar('coraza', 'lamas', ZT - .02, ZH - .08, 7, .026, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'laton'), tronco); escarcelas('lamas', 'laton', (35, -35, 90, -90, 180), 4, .14, .036, 24, .070)
sup = superficie('cota')[0]; lazo_cinto('cuero_c', 'laton', 0, .052, .042); correa('cuero_c', superficie('coraza', 'cota')[1], .13, ZH, -.13, ZT + .06, .045, .030)
for l in 'lr': hombrera('hombrera', 'lamas', l, 1.2, .18, 4, .044, 'laton')
capote('rojo', ('cota',), 1.0, .05); manto_piel((.22, .16, .10), .205, .066, 1900, [sup]); brazales('cuero_c', 'laton', .20); botas('cuero_c', .40); polainas('cuero_c', (.22, .16, .10), 200); conico('hierro', 'laton', False, .060)
for s in (1, -1): q = mira(V((s * .032, CR.y - CY - .014, ZO + .004)), (s * .3, -1, 0)); pesar(tubo('anteojo', [q @ V((.029 * math.cos(a), .022 * math.sin(a), 0)) for a in [2 * math.pi * i / 22 for i in range(22)]], .0065, 'laton'), cabeza)
pesar(tubo('nasal', [V((0, CR.y - CY - .028 - .006 * t, ZO + .050 - .075 * t)) for t in (0, .5, 1)], .009, 'laton', False, 8), cabeza)
barba(RUBIA, lambda p: .055 + 1.1 * max(0, ZO - .080 - p.z) + .06 * math.exp(-(p.x / .04) ** 2) * (p.z < ZO - .09), 5, .008); bigotes(RUBIA, .055, 80, -.9)
for s in (1, -1): trenza('pelo_b', V((s * .024, CR.y - CY - .004, ZO - .150)), V((s * .034, CR.y - CY - .030, ZO - .290)), .014, (0, -.01, 0), 'laton', cabeza, 14)
hacha('r', .74, .20, .32, 'placa', 'madera', False, .72); fin(1.9, True)
