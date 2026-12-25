# Viste a Pedro el Grande: casaca verde del regimiento con vueltas rojas, banda azul, tricornio, bigote fino y sable.
from ropero import *
ACABADO['pelo'] = (.28, .21, .18); pantalon('verde', None, .13); sup = chaqueta('verde', 'blanco', 'blanco', ZR - .05, .20, 'oro', (-.075, .075), 6, .115, 'rojo', 'rojo', .055, 'rojo'); correa('azul', sup, .125, ZH - .01, -.13, ZT + .04, .065, .012); medalla(ante(sup, .085, ZH - .16, .012), (0, -1, 0), .044, 'plata', rigido, 'laca_a'); lazo_cinto('cuero_c', 'oro', 0, .046, .040); botas('cuero_n', .12, None, .020); capote('verde', ('chaqueta',), .95, .06); dobladillo('rojo', .08)
tricornio('negro', 'oro', .145); bigotes((.035, .024, .018), .026, 34, -.10); espada('r', .86, .024, -.04, None, 'cuero_n', None, cazoleta='oro'); fin(1.9, True, .085)
