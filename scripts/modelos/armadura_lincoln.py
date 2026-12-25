# Viste a Abraham Lincoln: levita negra, chaleco, pajarita, chistera, sotabarba y hacha de leñador.
from ropero import *
ACABADO['pelo'] = (.30, .24, .20); ACABADO['cejas'] = (.4, .35, .3)
pantalon('negro', sep=.024); sup = chaqueta('negro', 'blanco', None, ZR - .02, .42, 'laca_n', (0,), 2, .070, 'gris', 'negro', .080); zapatos('cuero_n')
for s in (1, -1): esfera('pajarita', V((s * .026, -.092, ZN - .008)), .024, 'laca_n', en('neck_01', 'spine_03'), (1.1, .5, .75))
esfera('pajarita', V((0, -.096, ZN - .008)), .011, 'laca_n', en('neck_01', 'spine_03')); pesar(tubo('leontina', [ante(sup, x, ZT + .10 + 3 * x * x, .012) for x in [mezcla(-.07, .07, i / 14) for i in range(15)]], .004, 'oro', False), rigido)
tambor('chistera', [(.016, .0, 1), (.012, .06, 1), (.008, .12, 1), (.014, .180, 1), (.018, .188, 1), (.0, .190, 1), (0, .190, 0)], 'negro', .060, .05); ala('negro', .052, lambda a: .018 * abs(math.sin(a)) ** 2 - .004, None, .012, .058); cinta('toquilla', 'gris', ZO + .078, .024, .018)
barba((.060, .042, .032), lambda p: .030 + .4 * max(0, ZO - .110 - p.z) if p.z < ZO - .105 or abs(p.x) > .050 else .001, 5, .006); hacha('r', .52, .13, .16, 'hierro', 'madera', False, .34); fin(1.9, True, .085)
