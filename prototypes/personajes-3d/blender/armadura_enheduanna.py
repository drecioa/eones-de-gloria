# Viste a Enheduanna: vestido blanco de volantes, manto azul, banda de oro en el pelo, tablilla de arcilla y punzón.
from ropero import *
prenda('tunica', 'blanco', ZC, ZN - .02, .010, .9, (.090, .11), 8, None, 'oro'); sup = superficie('tunica')[0]
for i in range(6): faldon(f'volante{i}', 'blanco', ZT + .01 - .150 * i, max(.045, ZT - .175 - .150 * i), .040 + .028 * i, 44, .012, .012 + .006 * i)
banda('faja', 'dorado', ZT + .040, ZT - .030, .030, .006, 'oro'); medalla(cen(0, talle(0, ZT) + .042, ZT), (0, -1, 0), .034, 'oro', tronco, 'laca_a'); correa('azul', sup, .15, ZH, -.17, ZT + .03, .120, .016); capote('azul', ('tunica',), 1.0, .05)
collar('collar', 'oro', .068, .140, .026, .0, 'laca_a', sobre=[sup, *superficie('capa', 'correa')], anillos=('oro', 'laca_a', 'oro', 'laca_r', 'laca_a', 'oro', 'laca_a', 'oro')); brazales('oro', 'laca_a', .70, .95, .008); pulseras('oro')
melena((.030, .020, .015), .36, 2600, .010, 50, .009, .12); cinta('banda', 'dorado', ZO + .074, .040, .022, 'oro'); medalla(V((0, CR.y - CY - .032, ZO + .080)), (0, -1, 0), .022, 'oro', cabeza, 'laca_a'); concha('casquete', 'dorado', lambda g: ZO + .080, .016); pendientes('oro', 'laca_a', .05)
for l in 'lr': sandalia(l)
q = agarre('l'); m = en('hand_l'); bloque('tablilla', 'cuero_b', q @ Matrix.Translation((0, -.02, .02)), (.030, .17, .22), m, .012)
for i in range(8): bloque('signo', 'cuero_c', q @ Matrix.Translation((.016, -.02, .095 - .022 * i)), (.003, .13, .007), m, .001); bloque('signo', 'cuero_c', q @ Matrix.Translation((-.016, -.02, .095 - .022 * i)), (.003, .13, .007), m, .001)
q = agarre('r'); tallo(q, 'punzon', [(0, -.10), (.008, -.09), (.007, .10), (.001, .17), (0, .17)], 'marfil', 'r'); fin(.1, True, .09, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
