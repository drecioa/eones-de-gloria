# Viste a Francis Drake: jubón negro acuchillado en oro, peto, gorguera, sombrero con pluma roja, capa y pistola.
from ropero import *
ACABADO['pelo'] = (1.3, .70, .36); coleto('negro', 'dorado', True, 'oro'); musculada('acero_a', 'oro', .02); sup = superficie('coraza')[0]; lazo_cinto('cuero_n', 'oro', 0, .050, .038); correa('rojo', sup, .13, ZH - .01, -.14, ZT + .03, .070, .012); medalla(ante(sup, -.030, ZH - .15, .020), (0, -1, 0), .030, 'oro', rigido, 'laca_r')
for z_ in (ZH - .08, ZH - .20): pesar(tubo('labor', [ante(sup, x, z_ + .012 * math.cos(x * 50), .004) for x in [mezcla(-.12, .12, i / 24) for i in range(25)]], .004, 'oro', False), rigido)
capote('rojo', ('coraza',), .95, .05); gorguera('blanco', .140, .012, .020); botas('cuero_n', -.02, None, .020, 'cuero_c')
sombrero('negro', ala_=.105, alza=lambda a: .050 * math.exp(-((a - 5.0) / .7) ** 2), ribete='oro', toquilla='oro', alto=.034); pelaje('pluma', [(V((CX + .040, CR.y - .02, ZO + .090)), V((.30 + random.uniform(-.25, .25), 1.1, .75 + random.uniform(-.25, .25)))) for _ in range(180)], (.50, .025, .022), .30, cabeza, .012, .12)
bigotes((.24, .10, .04), .034, 50, -.35); barba((.24, .10, .04), lambda p: .020 + .30 * max(0, ZO - .090 - p.z) + .045 * math.exp(-(p.x / .018) ** 2) * (p.z < ZO - .09), 5, .006); pistola('r', .40, .016, 1.6, .24, 'acero_a'); fin(1.9, True, .07)
