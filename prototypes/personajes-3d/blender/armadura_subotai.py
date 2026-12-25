# Viste a Subotai: lamelar oscuro, yelmo puntiagudo con crin roja, pieles, capa, arco recurvo y carcaj.
from ropero import *
material('lamas', 'metal', (.060, .066, .075), (.17, .18, .20), filas=True); PIEL = (.13, .10, .075); ACABADO['piel'] = dict(valor=.88)
prenda('mono', 'pardo', .10, ZN + .01, .012, 1.95, (.066, .05), 7); faldon('casaca', 'pardo', ZT, ZR - .02, .110, 16, .018, .016); f = lamelar('coraza', 'lamas', ZT - .02, ZH - .06, 7, .024, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'laton'), tronco); escarcelas('lamas', 'laton', (28, -28, 82, -82, 180), 6, .06)
banda('faja', 'granate', ZT + .035, ZT - .045, .040, .010); lazo_cinto('cuero_n', 'laton', 0, .052)
for l in 'lr': hombrera('hombrera', 'lamas', l, 1.15, .24, 4, .046, 'laton')
brazales('cuero_n', 'laton'); botas('cuero_n', .16); capote('granate', ('mono',), .98, .05); manto_piel(PIEL, .205, .066, 2000, superficie('mono'))
conico('hierro', 'laton', False, .085); r = []
for i in range(7): g = math.radians(105 + 25 * i); pesar(rejilla('guardanuca', lambda u, v, g=g: V(((CX + .026 + .030 * v) * math.sin(g + (u - .5) * .46), CR.y - (CY + .026 + .030 * v) * math.cos(g + (u - .5) * .46), ZO + .02 - .15 * v)), 4, 6, 'lamas'), cabeza)
pesar(mechones('crin_roja', [(V((0, CR.y, CR.z + CZ + .098)), V((random.uniform(-.5, .5), random.uniform(.1, 1), random.uniform(.2, .9))), random.uniform(.13, .20)) for _ in range(150)], (.38, .030, .018), .008, .10), cabeza)
bigotes((.40, .38, .35), .050); perilla((.42, .40, .37), .10, 130); arco('l', .62, 'cuero_c', .15, .20, 'cuero_r'); carcaj('cuero_n', 'laton'); fin(1.9, True, .06, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
