# Viste a Solimán el Magnífico: gran turbante blanco con pluma roja, caftán de brocado rojo y oro con pieles, y cetro.
from ropero import *
material('brocado', 'tela', (.20, .012, .014), (.42, .040, .035), escamas=16); PIEL = (.075, .045, .030)
largueza('dorado', 'oro', .045, .13, 1.9); manto_abierto('brocado', 'dorado', 'oro', .060, .19, 20, .95, .115); sup = superficie('manto_a')[0]; botones(superficie('tunica')[0], (0,), ZT + .06, ZN - .06, 6); banda('faja', 'verde', ZT + .030, ZT - .035, .034, .006, 'oro'); medalla(cen(0, talle(0, ZT) + .046, ZT), (0, -1, 0), .040, 'oro', tronco, 'laca_v')
capote('rojo', ('manto_a',), 1.02, .05); manto_piel(PIEL, .185, .055, 2000, [sup]); zapatos('cuero_r'); turbante('blanco', 5, .040, 'rojo', 'laca_r', (.50, .03, .025), .058, z=.074, alto=.030)
barba((.11, .06, .038), lambda p: .045 + .7 * max(0, ZO - .080 - p.z), 5, .007); bigotes((.11, .06, .038), .050, 60); baculo('r', .40, .45, 'oro', 'oro', 'laca_v'); fin(1.9, True, .07, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
