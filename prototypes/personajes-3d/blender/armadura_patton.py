# Viste a Patton: casco de acero con estrellas, guerrera con botones de latón, calzón de montar, botas altas y revólver de marfil.
from ropero import *
pantalon('caqui', None, -.02)
for l in 'lr': aro('breeches', l, 'thigh', 'calf', .15, .92, .036, 'caqui', None, -.016)
sup = chaqueta('verde_o', 'caqui', 'caqui', ZR + .19, .50, 'laton', (0,), 4, .060, None, None, .075); lazo_cinto('cuero_c', 'laton', 0, .050, .036); correa('cuero_c', sup, -.11, ZH + .005, .12, ZT + .03, .030, .012); pasador(sup, ('laca_r', 'laca_a', 'oro', 'laca_v'), .090, ZH - .10, 4); estrellas_h('plata', 4)
for s in (1, -1): esfera('estrella_c', ante(sup, s * .070, ZN - .055, .020), .011, 'plata', rigido, (1, .5, 1))
m = en('pelvis'); c = cen(math.radians(88), talle(1.53, ZT) + .10, ZT - .09); pesar(tubo('funda', [c + V((0, 0, .05)), c, c - V((0, .02, .15))], .03, 'cuero_c', False, 10, [.034, .034, .020]), m); pesar(tubo('culata_f', [c + V((0, .0, .04)), c + V((0, .05, .085))], .018, 'marfil', False, 10), m); botas('cuero_c', -.06, None, .022); casco_acero('verde_o', 4)
pistola('r', .30, .012, 1.0, .22, 'plata', 'marfil', 'plata', True); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
