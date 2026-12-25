# Viste a Sun Tzu: túnica marina con cuello cruzado, coraza lamelar, moño con pasador, tiras de bambú y espada recta.
from ropero import *
material('lamas', 'laca', (.008, .010, .020), (.030, .040, .075), filas=True); ACABADO['cejas'] = (.6, .6, .6)
largueza('marino', 'oro', .10, .13, 1.75, (.075, .08)); sup = superficie('tunica')[0]; solapas('blanco', sup, ZT + .10); mangas('marino', -.05, .110, 'dorado', .022, .88); f = lamelar('coraza', 'lamas', ZT - .02, ZH - .13, 6, .026, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'oro'), tronco); escarcelas('lamas', 'oro', (40, -40, 95, -95, 180), 5, .10); colgante('panel', 'marino', 0, 11, ZT - .03, ZR - .16, 1, .056, 'oro', .110)
banda('faja', 'granate', ZT + .035, ZT - .040, .042, .008, 'oro'); medalla(cen(0, talle(0, ZT) + .056, ZT), (0, -1, 0), .038, 'oro', tronco, 'laca_v')
for l in 'lr': hombrera('hombrera', 'lamas', l, 1.15, .18, 4, .044, 'oro')
capote('marino', ('tunica',), 1.0, .05); zapatos('cuero_n'); concha('pelo', 'pelo_n', lambda g: ZO + (.066 if abs(g) < 46 else mezcla(.066, -.070, paso(46, 78, abs(g)))), .006); moño('pelo_n', .03, .02, .040, 'oro', 'oro'); bigotes((.03, .025, .022), .040); perilla((.03, .025, .022), .110, 130)
q = agarre('l'); m = en('hand_l')
for i in range(11): a = -.9 + 1.8 * i / 10; pesar(tubo('bambu', [q @ V((.040 * math.cos(a) - .02, .050 * math.sin(a), z_)) for z_ in (-.10, 0, .10)], .006, 'cuero_b', False, 6), m)
for z_ in (-.06, .06): pesar(tubo('cordel', [q @ V((.040 * math.cos(a) - .012, .050 * math.sin(a), z_)) for a in [-.9 + 1.8 * i / 10 for i in range(11)]], .004, 'laca_r', False, 5), m)
espada('r', .82, .021, 0, ('oro', .10), 'laca_n', 'oro'); fin(1.7, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
