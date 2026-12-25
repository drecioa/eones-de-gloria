# Viste a Napoleón: casaca verde de cazador con chaleco blanco, capote gris, charreteras, bicornio y sable.
from ropero import *
pantalon('blanco', None, -.02); sup = chaqueta('verde', 'blanco', 'negro', ZR + .06, .06, 'oro', (-.075, .075), 4, .085, 'blanco', 'blanco', .075, 'rojo'); charreteras(); pasador(sup, x=.105); medalla(ante(sup, .105, ZH - .16, .010), (0, -1, 0), .032, 'plata', rigido, 'laca_r'); correa('rojo', sup, .115, ZH - .01, -.13, ZT + .04, .055, .012); botas('cuero_n', -.02, None, .020)
capote('gris', ('chaqueta',), 1.0, .06); bicornio('negro', 'negro', 'laca_r'); espada('r', .80, .024, -.05, None, 'cuero_n', None, cazoleta='oro'); fin(1.8, True)
