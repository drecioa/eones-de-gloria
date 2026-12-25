# Viste a Teodora: corona alta con sartas de perlas, manto púrpura bordado en oro, gran collar de joyas y cetro.
from ropero import *
material('bordado', 'tela', (.060, .012, .10), (.15, .036, .22), escamas=15)
largueza('blanco', 'oro', .045, .13, 1.85, paño=('dorado', 14)); manto_abierto('bordado', 'blanco', 'oro', .055, .19, 24, .9, .11); sup = superficie('manto_a')[0]; banda('faja', 'oro', ZT + .025, ZT - .030, .040, .005, 'laca_v'); capote('morado', ('manto_a',), 1.08, .05); dobladillo('dorado', .16); collar('maniakis', 'oro', .064, .185, .034, .0, 'marfil', sobre=[sup, *superficie('capa')], anillos=('oro', 'laca_v', 'oro', 'marfil', 'oro', 'laca_r', 'laca_v', 'oro')); g = superficie('maniakis')[0]
for i in range(-6, 7): p = ante(g, .020 * i, ZH - .015 - .07 * math.cos(i * .24), .008); esfera('gema', p, .011, ('laca_v', 'marfil', 'laca_r')[i % 3], rigido)
zapatos('cuero_r'); recogido(tinte_pelo((.028, .018, .013)), .014, False); tambor('corona', [(.020, .0, 1), (.026, .035, 1), (.018, .045, 1), (.034, .075, 1), (.040, .105, 1), (.022, .115, 1), (-.02, .118, 1), (0, .122, 0)], 'oro', .058, .10, ('marfil', (0, 1, 4)))
for i in range(14): a = 2 * math.pi * i / 14; esfera('gema', V(((CX + .032) * math.sin(a), CR.y - .008 - (CY + .032) * math.cos(a), ZO + .142)), .012, ('laca_v', 'laca_r')[i % 2], cabeza)
for i in range(5): p = V((.040 * (i - 2), CR.y - CY - .014 + 2.2 * (.04 * (i - 2)) ** 2, ZO + .166)); pesar(tubo('joya', [p, p + V((0, 0, .022))], .005, 'oro', False), cabeza); esfera('perla', p + V((0, 0, .030)), .011, 'marfil', cabeza)
for s in (1, -1):
    for k in range(3):
        for j in range(12): esfera('sarta', V((s * (CX + .022 + .006 * math.sin(j)), CR.y - .040 + .022 * k, ZO + .050 - .017 * j)), .0075, 'marfil', cabeza)
        esfera('gota', V((s * (CX + .022), CR.y - .040 + .022 * k, ZO - .160)), .011, 'laca_v', cabeza)
baculo('r', .45, .50, 'oro', 'oro', 'laca_v'); fin(1.8, True, .10, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
