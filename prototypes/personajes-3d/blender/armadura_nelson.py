# Viste a Nelson: bicornio, casaca azul de almirante con charreteras y condecoraciones, calzón blanco y sable.
from ropero import *
ACABADO['pelo'] = (2.1, 2.0, 1.85); pantalon('blanco'); sup = chaqueta('marino', 'blanco', None, ZR - .02, .10, 'oro', (-.085, .085), 6, .090, 'blanco', 'blanco', .070, 'marino'); chorrera(sup, .08); charreteras(); correa('rojo', sup, .118, ZH - .01, -.13, ZT + .04, .058, .012)
for x, z_ in ((.095, .12), (.075, .19), (.120, .19), (.095, .26)): medalla(ante(sup, x, ZH - z_, .012), (0, -1, 0), .030, 'plata' if z_ != .19 else 'oro', rigido, 'laca_r')
medalla(V((0, -.095, ZH - .01)), (0, -1, .1), .022, 'oro', rigido, 'laca_a')
for l in 'lr': aro('media', l, 'calf', 'foot', .05, .97, .017, 'blanco')
zapatos('cuero_n', 'oro'); capote('marino', ('chaqueta',), .90, .06); bicornio('negro', 'oro', 'laca_a', .140, .205); espada('r', .82, .023, -.04, None, 'cuero_n', None, cazoleta='oro'); fin(1.9, True, .085)
