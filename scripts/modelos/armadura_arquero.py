# Viste al Arquero nubio: faldellín de lino, collar ancho, peluca corta con cinta, brazales, arco y carcaj.
from ropero import *
ACABADO['piel'] = dict(valor=.90, sat=1.1)
faldon('falda', 'blanco', ZT, ZR + .03, .065, 26, .012, .012); colgante('panel', 'cuero_c', 0, 13, ZT - .03, ZR + .06, 1, .034, 'oro', .070); colgante('panel2', 'laca_a', 0, 6, ZT - .03, ZR + .10, 1, .042, 'oro', .070); banda('cinto', 'oro', ZT + .030, ZT - .030, .026, .005, 'laca_a'); medalla(cen(0, talle(0, ZT) + .034, ZT), (0, -1, 0), .034, 'oro', tronco, 'laca_r')
collar('usej', 'oro', .064, .165, .014, ribete='oro', nv=8, ancho=.06, anillos=('oro', 'laca_a', 'oro', 'laca_r', 'oro', 'laca_t', 'oro', 'laca_a')); sup = superficie('usej')[0]; correa('cuero_c', arbol, .13, ZH - .02, -.13, ZT + .04, .042); capote('lino', (), .92, .05)
brazales('oro', 'laca_a', .40); pulseras('oro', 'laca_a')
for l in 'lr': aro('greba', l, 'calf', 'foot', .62, .92, .008, 'oro', 'laca_a'); sandalia(l)
concha('peluca', 'pelo_n', lambda g: ZO + (.040 if abs(g) < 42 else mezcla(.040, -.115, paso(42, 52, abs(g)))), .022, .05); cinta('cinta', 'oro', ZO + .066, .020, .030, 'laca_a'); medalla(V((0, CR.y - CY - .036, ZO + .072)), (0, -1, 0), .020, 'oro', cabeza, 'laca_r')
pelaje('pluma', [(V((-CX * .5, CR.y + .03, ZO + .11)), V((-.25 + random.uniform(-.12, .12), .35, 1))) for _ in range(60)], (.70, .66, .58), .17, cabeza, .010, .03)
arco('l', .66, 'cuero_c', .12, .20, 'cuero_r'); carcaj('cuero_c'); fin(.1, torso=False, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
