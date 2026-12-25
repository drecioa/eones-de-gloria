# Viste a Tomoe Gozen: armadura lacada en blanco y rojo, diadema de guerra, coleta larga y naginata.
from ropero import *
material('lama_b', 'laca', (.40, .37, .33), (.74, .70, .63), filas=True); ACABADO['pelo'] = (.12, .10, .10)
prenda('mono', 'granate', .10, ZN + .010, .009, 1.75, (.058, .035), 5); faldon('hakama', 'granate', ZT - .02, ZR - .12, .10, 18, .020, .014); f = lamelar('do', 'lama_b', ZT - .015, ZH - .115, 6, .021, .010); prenda('pechera', 'laca_r', ZH - .17, ZN - .015, .020, -.10, (.090, .11), 12, ribete='oro')
for v in (0, 1): pesar(tubo('do_r', [f(i / 64, v) for i in range(64)], .0055, 'oro'), tronco)
escarcelas('lama_b', 'laca_r', (0, 52, -52, 104, -104, 180), 5, .12, .034, 20, .080, .010); banda('obi', 'rojo', ZT + .020, ZT - .035, .036, .010); medalla(cen(0, talle(0, ZT) + .046, ZT - .008), (0, -1, 0), .026, 'oro', tronco)
for l in 'lr': hombrera('sode', 'lama_b', l, 1.0, .26, 5, .042, 'laca_r'); aro('kote', l, 'lowerarm', 'hand', .16, .95, .012, 'laca_r', 'oro'); aro('suneate', l, 'calf', 'foot', .06, .92, .014, 'laca_r', 'oro'); escarpe(l, 'negro', 0)
capote('blanco', ('pechera',), .82, .06); cinta('hachimaki', 'blanco', ZO + .064, .024, .013, 'rojo')
for s in (1, -1): pesar(rejilla('cola_h', lambda u, v: V((s * (.014 + .05 * v), CR.y + CY + .020 + .10 * v, ZO + .064 - .16 * v + (u - .5) * .022)), 2, 8, 'blanco'), cabeza)
pesar(tubo('maedate', [V((.075 * math.sin(a), CR.y - CY - .030, ZO + .075 + .075 * (1 - math.cos(a)))) for a in [math.radians(-105 + 210 * i / 20) for i in range(21)]], .006, 'oro', False, 8, [.002 + .007 * math.sin(math.pi * i / 20) for i in range(21)]), cabeza); medalla(V((0, CR.y - CY - .026, ZO + .066)), (0, -1, 0), .022, 'oro', cabeza)
guja('r', .92, .95, .44, .024, -.085, 'hoja', 'laca_n', 'oro', (.42, .03, .02), 'oro'); fin(1.7, True)
