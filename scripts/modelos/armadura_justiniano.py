# Viste a Justiniano: clámide púrpura con tablión de oro, broche, corona con pendientes, el código y cetro.
from ropero import *
largueza('blanco', 'oro', .10, .11, 1.8, paño=('morado', 14)); sup = superficie('tunica')[0]; banda('faja', 'oro', ZT + .030, ZT - .035, .028, .006, 'laca_r'); capote('morado', ('tunica',), 1.08, .05); g, w_ = collar('clamide', 'morado', .070, .235, .034, .0, 'oro', sobre=[sup, *superficie('capa')], anillos=('oro', 'laca_r', 'oro', 'laca_v', 'oro', 'morado', 'morado', 'morado'))
pesar(rejilla('tablion', lambda u, v: ante(superficie('clamide', 'tunica')[1], .02 + .13 * u, ZH - .17 - .13 * v, .040), 6, 8, 'dorado'), rigido); c = ante(superficie('clamide')[0], -.105, ZH - .055, .014); medalla(c, (-.2, -1, .3), .040, 'oro', rigido, 'laca_r')
for i in range(3): p = c + V((-.020 + .020 * i, -.004, -.040)); pesar(tubo('pinjante', [p, p - V((0, 0, .055))], .003, 'oro', False), rigido); esfera('perla', p - V((0, 0, .060)), .009, 'marfil', rigido)
brazales('oro', 'laca_v', .70, .96, .012); zapatos('cuero_r'); tambor('corona', [(.018, .0, 1), (.024, .050, 1), (.012, .056, 1), (-.02, .078, 1), (0, .092, 0)], 'oro', .060, 0, ('marfil', (0, 1)))
for i in range(12): a = 2 * math.pi * i / 12; esfera('gema', V(((CX + .024) * math.sin(a), CR.y - (CY + .024) * math.cos(a), ZO + .086)), .011, ('laca_r', 'laca_v', 'laca_a')[i % 3], cabeza)
cruz_en(V((0, CR.y - CY - .018, ZO + .142)), .024, 'oro', cabeza)
for s in (1, -1):
    for k in (0, 1): p = V((s * (CX + .018), CR.y - .030 + .024 * k, ZO + .062)); pesar(tubo('pendilia', [p, p - V((0, 0, .05)), p - V((0, 0, .105))], .004, 'marfil', False, 6, [.004, .006, .004]), cabeza); esfera('gota', p - V((0, 0, .112)), .010, 'laca_v', cabeza)
libro('l', 'cuero_r', 'oro', .16, .22, .05); baculo('r', .40, .45, 'oro', 'oro', 'laca_a'); fin(1.8, True)
