# Viste a Grace O'Malley: melena pelirroja, tricornio con pluma, corpiño de cuero, falda abierta, capa verde y espada.
from ropero import *
prenda('camisa', 'lino', ZC, ZN - .03, .010, 1.6, (.096, .12), 7); mangas('lino', -.30, .060, None, .026, .72); pantalon('cuero_c', None, -.05); faldon('saya', 'esmeralda', ZT + .01, ZR - .26, .160, 16, .020, .016, (0, 40)); prenda('corse', 'cuero_c', ZT - .05, ZH - .11, .022, -.1, (.10, .14), 8, None, 'laton'); sup = superficie('corse')[0]
for i in range(6): z = mezcla(ZT + .01, ZH - .16, i / 5); pesar(tubo('cordon', [ante(sup, x, z + .010 * math.cos(x * 40), .005) for x in [mezcla(-.045, .045, k / 8) for k in range(9)]], .004, 'cuero_b', False), rigido)
lazo_cinto('cuero_n', 'oro', 0, .052, .044); correa('cuero_n', sup, .13, ZH - .06, -.13, ZT + .03, .045); capote('verde', ('camisa',), 1.0, .05); manto_piel((.16, .10, .06), .175, .045, 1200, superficie('camisa'), 'verde'); broches('oro', .12, -.03, .030, superficie('manto')[0], 'laca_v')
for l in 'lr': hombrera('hombrera', 'cuero_c', l, 1.1, .13, 2, .034, 'laton')
brazales('cuero_c', 'laton', .72, .98, .016); botas('cuero_c', -.05, None, .020, 'cuero_n'); melena((.46, .13, .035), .40, 2900, .012, 54, .009, .20); tricornio('cuero_n', 'laton', .135, (.10, .32, .20)); pendientes('oro', None, .03)
espada('r', .82, .027, 0, None, 'cuero_n', 'oro', cazoleta='laton'); fin(1.2, True, .08, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
