# Viste a Anne Bonny: camisa abierta, chaleco de cuero, faja roja, botas altas, sombrero de ala, melena roja, sable y pistola.
from ropero import *
MEL = (.42, .10, .025)
prenda('pantalon', 'negro', .10, ZC + .06, .006); prenda('camisa', 'blanco', ZC, ZN - .03, .010, 1.60, (.092, .13), 6); mangas('blanco', -.25, .055, None, .024, .85); prenda('chaleco', 'cuero_c', ZT - .05, ZH - .06, .022, -.12, (.110, .17), 9, None, 'laton'); sup = superficie('chaleco')[0]; faldon('faldones', 'granate', ZT + .01, ZR - .06, .130, 12, .018, .020, (0, 44))
for i in range(5): z = mezcla(ZT + .02, ZH - .20, i / 4); pesar(tubo('cordon', [ante(sup, x, z, .005) for x in [mezcla(-.032, .032, k / 6) for k in range(7)]], .004, 'negro', False), rigido)
banda('faja', 'rojo', ZT + .045, ZT - .045, .032, .010); lazo_cinto('cuero_n', 'laton', -.010, .046, .040); correa('cuero_n', sup, -.12, ZH - .03, .12, ZT + .03, .045, .014); colgante('faja_c', 'rojo', 62, 9, ZT - .02, ZR + .02, 1, .046, None, .06)
botas('cuero_n', .02, 'cuero_c', .016, 'cuero_c'); brazales('cuero_n', 'laton', .62); capote('granate', ('chaleco', 'camisa'), .86, .04)
melena(MEL, .42, 2700, .010, 56, .008, .14); sombrero('cuero_n', ala_=.115, alza=lambda a: .055 * max(0, math.sin(a)) ** 2 + .02 * abs(math.sin(a)), ribete='laton', toquilla='rojo', sep=.024, z=.062); pelaje('pluma', [(V((CX + .028, CR.y - .005, ZO + .090)), V((.25 + random.uniform(-.2, .2), .8, .8 + random.uniform(-.2, .2)))) for _ in range(120)], (.40, .03, .02), .24, cabeza, .010, .12); medalla(V((CX + .032, CR.y - .015, ZO + .090)), (1, -.3, 0), .022, 'laton', cabeza)
for s in (1, -1): pesar(tubo('arete', [V((s * (CX + .006), CR.y - .008 + .013 * math.sin(a), ZO - .062 + .013 * math.cos(a))) for a in [2 * math.pi * i / 14 for i in range(14)]], .0025, 'oro'), cabeza)
espada('r', .70, .026, -.090, None, 'cuero_n', 'laton', cazoleta='laton'); pistola('l', .24, .013, 1.30); fin(1.5, True, craneo_=.09, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
