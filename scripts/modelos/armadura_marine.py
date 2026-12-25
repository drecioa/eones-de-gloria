# Viste al Marine: casco con funda de camuflaje, uniforme verde, correajes, polainas, granadas y fusil.
from ropero import *
material('camo', 'tela', (.075, .070, .035), (.19, .17, .090), estrellas=(.05, .065, .025)); pantalon('verde_o', sep=.024); o = prenda('camisa', 'verde_o', ZC - .02, ZN + .010, .018, 1.90, (.068, .055), 8); sup = superficie('camisa')[0]; faldon('faldones', 'verde_o', ZT, ZC - .10, .040, 8, .006, .020, (0, 3)); botones(sup, (0,), ZT + .06, ZN - .06, 5, 'laton', .008); banda('cinto', 'caqui', ZT + .022, ZT - .028, .040, .004)
for g in (-75, -45, -20, 20, 45, 75, 130, -130): c = cen(math.radians(g), talle(math.radians(g), ZT) + .058, ZT - .010); bloque('cartuchera', 'caqui', mira(c, (c.x, c.y, 0)), (.055, .080, .032), tronco, .008)
for s in (1, -1): correa('caqui', sup, s * .105, ZH + .005, s * .085, ZT + .01, .034, .010)
for s, z_ in ((1, .14), (-1, .17)): c = ante(sup, s * .095, ZH - z_, .040); esfera('granada', c, .030, 'verde_o', rigido, (1, 1, 1.25)); pesar(tubo('espoleta', [c + V((0, 0, .032)), c + V((0, 0, .050)), c + V((s * .018, 0, .035))], .005, 'hierro', False), rigido)
m = en('spine_03'); bloque('macuto', 'caqui', Matrix.Translation(ante(sup, 0, ZH - .18, .065, 1)), (.24, .11, .28), m, .025); pesar(tubo('manta', [ante(sup, x, ZH - .010, .080, 1) for x in (-.15, 0, .15)], .042, 'verde_o', False, 12), m)
for l in 'lr': aro('polaina', l, 'calf', 'foot', .52, 1.0, .020, 'caqui'); aro('manga_r', l, 'lowerarm', 'hand', .60, .74, .026, 'verde_o')
zapatos('cuero_c'); casco_acero('camo'); fusil(largo_=.70, bayoneta=.24, oro='hierro', de=.50); fin(1.9, True, .06, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
