# Viste a Huitzilopochtli: piel azul, yelmo de colibrí con pico largo, sol de plumas, serpiente de fuego y capa roja.
from ropero import *
ACABADO['piel'] = dict(valor=.62, tinte=(.34, .66, 1.05)); ACABADO['ojos'] = (1, 1.6, 2)
faldon('falda', 'blanco', ZT, ZR + .04, .070, 14, .014, .012, None, ('laca_t', 16)); colgante('maxtlatl', 'laca_t', 0, 14, ZT - .03, ZR - .16, 1, .032, 'oro', .070); colgante('maxtlatl_b', 'laca_r', 0, 7, ZT - .03, ZR - .10, 1, .046, 'oro', .070); banda('cinto_a', 'oro', ZT + .040, ZT - .035, .026, .006, 'laca_r'); medalla(cen(0, talle(0, ZT) + .038, ZT), (0, -1, 0), .048, 'oro', tronco, 'laca_t')
g, w_ = collar('pectoral', 'oro', .078, .185, .014, .0, 'laca_t', anillos=('oro', 'aguamar', 'laca_t', 'oro', 'aguamar', 'laca_r', 'oro', 'oro')); medalla(g(0, .72) + V((0, -.014, 0)), (0, -1, .2), .044, 'oro', rigido, 'laca_r'); capote('rojo', (), 1.02, .05)
for l in 'lr': hombrera('hombrera', 'oro', l, 1.1, .13, 2, .030, 'laca_t')
brazales('oro', 'laca_t', .30); pulseras('oro', 'laca_t'); grebas('oro', 'laca_t', .20, .92, .012, True)
casco('aguamar', .040, -.090, -.110, 40, .024, 'oro', cara=None); pesar(tubo('pico', [V((0, CR.y - CY - .010 - .26 * t, ZO + .095 - .030 * t - .05 * t * t)) for t in [i / 16 for i in range(17)]], .03, 'obsidiana', False, 12, [.027 * (1 - i / 16) ** 1.2 + .0045 for i in range(17)]), cabeza)
for s in (1, -1): esfera('ojo_c', V((s * (CX * .72), CR.y - CY * .80, ZO + .100)), .017, 'luz', cabeza, (.6, 1, 1)); medalla(V((s * (CX + .026), CR.y - .005, ZO - .030)), (s, -.3, 0), .030, 'oro', cabeza, 'laca_r')
abanico([(34, (.02, .30, .32), .40, .024, CR.y + .034), (30, (.50, .08, .02), .28, .022, CR.y + .020), (26, (.70, .45, .08), .18, .020, CR.y + .008), (20, (.04, .42, .40), .10, .018, CR.y - .004)], 92, .25, .30)
q = agarre('r'); m = en('hand_r'); S = [q @ V((.030 * math.sin(t * 15) * (.3 + t), 0, -.55 + 1.35 * t)) for t in [i / 60 for i in range(61)]]; pesar(tubo('sierpe', S, .016, 'aguamar', False, 10, [.007 + .013 * min(1, i / 14) for i in range(61)]), m); esfera('sierpe_c', q @ V((.018, 0, .84)), .034, 'aguamar', m, (1, .8, 1.5))
pesar(mechones('fuego', [(S[i] + V((0, 0, 0)), q.to_3x3() @ V((math.cos(a), math.sin(a), 1.2)), random.uniform(.05, .11)) for i, a in [(random.randrange(20, 61), random.uniform(0, 6.28)) for _ in range(190)]], (.10, .75, .70), .012, .01), m); fin(.1, torso=False)
