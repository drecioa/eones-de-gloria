# Viste a la Druida: túnica verde, manto de musgo y piel, corona de astas y hojas, y hoz de oro.
from ropero import *
MUSGO = (.09, .13, .035)
faldon('saya', 'oliva', ZT + .01, .06, .160, 20, .018, .014); prenda('tunica', 'oliva', ZC, ZN - .005, .011, 1.70, (.082, .085), 7, None, 'dorado'); sup = superficie('tunica')[0]; mangas('oliva', -.02, .115, 'dorado', .022, .90); faldon('sobre', 'verde', ZT + .02, ZR - .04, .135, 14, .016, .022, (0, 40)); prenda('corpino', 'cuero_c', ZT - .01, ZH - .14, .020, -.1, (.10, .13), 8, None, 'laton')
banda('faja', 'cuero_c', ZT + .030, ZT - .030, .036, .006, 'laton'); lazo_cinto('cuero_c', 'oro', 0, .046)
for x, g in ((-.05, -20), (.06, 24)): pesar(tubo('bolsa', [cen(math.radians(g * 2), talle(0, ZT) + .060 + .03 * t, ZT - .03 - .11 * t) for t in (0, .3, .7, 1)], .03, 'cuero_c', False, 10, [.012, .028, .034, .016]), tronco)
capote('verde', ('tunica',), 1.0, .05); g, w_ = manto_piel(MUSGO, .195, .055, 1700, [sup], 'verde'); pelaje('hojas', [((p := g(random.random(), random.random())) + V((0, 0, .006)), V((p.x, p.y, 0)).normalized() + V((0, 0, -.4))) for _ in range(170)], (.18, .26, .05), .050, w_, .020, .01, .3); medalla(V((0, -.150, ZH - .035)), (0, -1, .3), .032, 'oro', rigido, 'laca_v')
melena((.20, .105, .050), .42, 2600, .008, 54, .008, .10); cinta('corona', 'madera', ZO + .068, .014, .018)
for s in (1, -1):  # astas de ciervo
    P = [V((s * (.060 + .16 * math.sin(t * 1.7)), CR.y + .010 + .05 * t, CR.z + CZ * .80 + .30 * t ** 1.2)) for t in [i / 14 for i in range(15)]]; pesar(tubo('asta_c', P, .01, 'marfil', False, 8, [.013 - .010 * i / 14 for i in range(15)]), cabeza)
    for k, d in ((4, (-.02, -.07, .075)), (7, (-.05, -.03, .10)), (10, (.07, -.02, .07))): pesar(tubo('punta_c', [P[k] + V((s * d[0], d[1], d[2])) * t for t in (0, .5, 1)], .008, 'marfil', False, 7, [.009, .006, .001]), cabeza)
pelaje('hojas_c', [(V(((CX + .020) * math.sin(a), CR.y - (CY + .020) * math.cos(a), ZO + .072)), V((math.sin(a) * .8, -math.cos(a) * .8, random.uniform(-.7, .9)))) for a in [random.uniform(0, 2 * math.pi) for _ in range(150)]], (.12, .24, .05), .042, cabeza, .018, .0, .3)
q = empuñar('r', 'cuero_c', 'oro', -.09, .10); o = rejilla('hoz', lambda u, v: q @ V((.13 - (.13 - .030 * (u - .5) * math.sin(math.pi * min(1, v + .05)) ** .5) * math.cos(v * 3.6), 0, .10 + (.13 - .030 * (u - .5) * math.sin(math.pi * min(1, v + .05)) ** .5) * math.sin(v * 3.6) + .06 * v)), 4, 30, 'oro'); grosor(o, .008); pesar(o, en('hand_r'))
fin(1.7, tapa=lambda p: .12 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
