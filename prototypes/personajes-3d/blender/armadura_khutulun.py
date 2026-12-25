# Viste a Khutulun: traje rojo de lucha mongol, gorro azul y oro, trenzas largas y los puños vendados.
from ropero import *
prenda('pantalon', 'granate', .10, ZC + .06, .014); faldon('caftan', 'rojo', ZT, ZR - .02, .110, 16, .018, .016, (0, 14)); prenda('tunica', 'rojo', ZT - .04, ZN + .004, .012, 1.75, (.068, .06), 8, None, 'oro'); sup = superficie('tunica')[0]; solapas('laca_a', sup, ZT + .08); banda('faja', 'azul', ZT + .045, ZT - .045, .030, .008, 'oro'); medalla(cen(0, talle(0, ZT) + .046, ZT), (0, -1, 0), .046, 'oro', tronco, 'laca_a')
colgante('panel', 'azul', 0, 12, ZT - .04, ZR, 1, .040, 'oro', .090)
for l in 'lr': hombrera('hombrera', 'cuero_c', l, 1.05, .13, 2, .030, 'oro')
brazales('cuero_c', 'oro', .18); botas('cuero_c', .10, 'oro'); medalla(ante(sup, 0, ZH - .10, .014), (0, -1, 0), .030, 'oro', rigido, 'laca_r')
for l in 'lr': aro('venda', l, 'lowerarm', 'hand', .90, 1.22, .008, 'blanco')
capote('azul', ('tunica',), .72, .04); concha('pelo', 'pelo_n', lambda g: ZO + (.050 if abs(g) < 42 else mezcla(.050, -.070, paso(42, 70, abs(g)))), .008); trenzas('pelo_n', .34, .019)
tambor('gorro', [(.022, .0, 1), (.024, .040, 1), (-.002, .075, 1), (-.040, .115, 1), (-.070, .175, 1), (0, .185, 0)], 'azul', .064, 0, ('oro', (0, 1, 3))); cinta('vuelta', 'laca_r', ZO + .074, .026, .030, 'oro'); esfera('remate', V((0, CR.y, ZO + .264)), .016, 'oro', cabeza); medalla(V((0, CR.y - CY - .036, ZO + .078)), (0, -1, 0), .022, 'oro', cabeza, 'laca_t'); pendientes('oro', 'laca_r', .05)
fin(1.75, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
