# Viste a Moctezuma: penacho de plumas de quetzal, manto turquesa, pectoral y joyas de oro, y cetro.
from ropero import *
ACABADO['piel'] = dict(valor=.62, sat=1.2)
o = faldon('falda', 'blanco', ZT, ZR + .02, .075, 14, .014, .012, None, ('laca_t', 16)); colgante('maxtlatl', 'laca_t', 0, 14, ZT - .03, ZR - .16, 1, .032, 'oro', .070); colgante('maxtlatl_b', 'laca_r', 0, 7, ZT - .03, ZR - .10, 1, .046, 'oro', .070)
banda('cinto_a', 'oro', ZT + .040, ZT - .035, .026, .006, 'laca_r'); medalla(cen(0, talle(0, ZT) + .038, ZT), (0, -1, 0), .048, 'oro', tronco, 'laca_t')
g, w_ = collar('pectoral', 'oro', .078, .185, .014, .0, 'laca_t', anillos=('oro', 'oro', 'laca_t', 'oro', 'oro', 'laca_r', 'oro', 'oro')); medalla(g(0, .72) + V((0, -.014, 0)), (0, -1, .2), .040, 'oro', rigido, 'laca_r')
for i in range(-9, 10): p = g((i / 36) % 1, 1); pesar(tubo('dije', [p, p - V((0, .002, .022)), p - V((0, .002, .040))], .007, 'oro', False, 6, [.004, .009, .002]), w_)
capote('verde', (), 1.05, .05)
for s in (1, -1): medalla(ante(arbol, s * .130, ZH - .010, .030), (0, -1, .4), .034, 'laca_t', rigido, 'oro')
brazales('oro', 'laca_t', .40); pulseras('oro', 'laca_t'); grebas('oro', 'laca_t', .30, .92, .012, False)
cinta('diadema', 'oro', ZO + .066, .034, .016, 'laca_t'); concha('pelo', 'pelo_n', lambda g: ZO + (.055 if abs(g) < 50 else mezcla(.055, -.110, paso(50, 74, abs(g)))), .010); medalla(V((0, CR.y - CY - .024, ZO + .092)), (0, -1, .1), .030, 'oro', cabeza, 'laca_t')
abanico([(34, (.02, .24, .13), .46, .024, CR.y + .030), (30, (.32, .025, .02), .20, .022, CR.y + .016), (26, (.05, .30, .36), .125, .020, CR.y + .004), (24, (.62, .40, .10), .070, .018, CR.y - .008)], 88, .25, .30)
for s in (1, -1): medalla(V((s * (CX + .012), CR.y - .005, ZO - .045)), (s, -.4, 0), .024, 'oro', cabeza, 'laca_t')
q = baculo('r', .40, .45, 'laca_t', 'oro', 'laca_r'); pesar(mechones('plumas_b', [(q @ V((.03 * math.cos(a), .03 * math.sin(a), .40)), q.to_3x3() @ V((math.cos(a) * .7, math.sin(a) * .7, -.6)), .13) for a in [random.uniform(0, 6.28) for _ in range(150)]], (.03, .26, .15), .013), en('hand_r')); fin(.1)
