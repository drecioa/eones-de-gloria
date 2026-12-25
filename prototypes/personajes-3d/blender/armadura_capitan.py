# Viste al Gran Capitán: peto de acero con banda carmesí, calzas acuchilladas, gorra con pluma, capa corta y ropera.
from ropero import *
ACABADO['pelo'] = (.32, .22, .15)
coleto('negro', 'rojo'); prenda('peto', 'placa', ZT - .03, ZN - .025, .034, -.04, (.090, .10), 14, lambda c, n: .012 * math.exp(-(c.x / .05) ** 2) * (c.y < 0), 'oro'); sup = superficie('peto')[0]; correa('rojo', sup, .115, ZH - .01, -.135, ZT + .02, .075, .020); escarcelas('placa', 'oro', (36, -36), 4, .22, .060, 26, .050); lazo_cinto('cuero_n', 'oro', 0, .054, .030)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.25, .17, 3, .046, 'oro', .012); aro('brazal', l, 'lowerarm', 'hand', .14, .90, .018, 'placa', 'oro')
botas('cuero_c', .02, None, .016, 'cuero_c'); capote('rojo', ('peto',), .98, .06); gorguera('blanco', .105, -.002, .010); medalla(ante(sup, 0, ZH - .10, .008), (0, -1, 0), .024, 'oro', rigido)
sombrero('negro', ala_=.070, alza=lambda a: .035 * (1 + math.sin(a)), ribete='oro', toquilla='oro', sep=.022, z=.060); pelaje('pluma', [(V((-(CX + .030), CR.y - .02, ZO + .085)), V((-.25 + random.uniform(-.18, .18), .9, .75 + random.uniform(-.2, .2)))) for _ in range(150)], (.72, .69, .64), .26, cabeza, .010, .14); barba_corta((.085, .050, .030))
espada('r', .98, .0135, 0, ('oro', .20), 'cuero_n', 'oro', cazoleta='oro', forma=lambda v: 1 - .45 * v if v < .95 else .57 * (1 - v) / .05); fin(1.9, True, craneo_=.085)
