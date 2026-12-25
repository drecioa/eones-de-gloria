# Viste a Ching Shih: túnica china roja y dorada, coraza corta, recogido con agujas, capa y sable dao.
from ropero import *
material('brocado', 'tela', (.22, .012, .012), (.44, .040, .032), escamas=18)
pantalon('negro'); faldon('tunica_f', 'brocado', ZT, ZR - .22, .130, 14, .018, .016, (0, 16)); prenda('tunica', 'brocado', ZT - .04, ZN + .008, .013, 1.8, (.068, .055), 8, None, 'oro'); sup = superficie('tunica')[0]; solapas('dorado', sup, ZT + .10); mangas('brocado', .05, .085, 'oro', .022, .86); banda('faja', 'negro', ZT + .055, ZT - .050, .030, .008, 'oro'); medalla(cen(0, talle(0, ZT) + .046, ZT), (0, -1, 0), .046, 'oro', tronco, 'laca_r'); colgante('panel', 'negro', 0, 11, ZT - .04, ZR - .10, 1, .042, 'oro', .120)
for l in 'lr': hombrera('hombrera', 'oro', l, 1.15, .16, 3, .034, 'laca_r')
capote('negro', ('tunica',), .95, .05); dobladillo('rojo', .12); collar('cuello_c', 'oro', .066, .115, .020, .0, 'laca_r', sobre=[sup, *superficie('capa')]); brazales('cuero_n', 'oro', .55, .98, .012); botas('cuero_n', .10, 'oro'); recogido('pelo_n', .010, False); moño('pelo_n', .035, .025, .056, 'oro', 'laca_r')
for s in (1, -1):
    for i in range(3): b = V((s * .040, CR.y + .020, CR.z + CZ + .030)); e = b + V((s * (.080 + .020 * i), -.005, .020 + .040 * i)); pesar(tubo('aguja', [b, e], .004, 'oro', False), cabeza); esfera('perla', e, .012, 'laca_r' if i % 2 else 'oro', cabeza)
    pesar(tubo('borla', [V((s * .115, CR.y + .015, CR.z + CZ + .02 - t)) for t in (0, .05, .10)], .004, 'laca_r', False), cabeza)
pendientes('oro', 'laca_r'); espada('r', .80, .032, -.09, None, 'cuero_r', 'oro', disco='oro', forma=lambda v: .72 + .42 * v if v < .78 else 1.05 * ((1 - v) / .22) ** .6); fin(1.7, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
