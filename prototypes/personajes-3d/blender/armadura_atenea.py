# Viste a Atenea: peplo blanco, égida de escamas con la gorgona, casco corintio echado atrás con cresta azul, lanza y escudo del búho.
from ropero import *
material('escama', 'metal', (.42, .24, .07), (.78, .52, .18), escamas=70)
ACABADO['pelo'] = (1.0, .62, .36)
faldon('peplo', 'blanco', ZT + .02, .07, .13, 26, .016, .014); faldon('sobrepeplo', 'blanco', ZT + .06, ZC - .16, .075, 22, .014, .024)
prenda('corpino', 'blanco', ZC, ZN - .03, .010, .10, (.10, .12), 10, None, 'oro'); prenda('egida', 'escama', ZT + .05, ZN - .035, .024, -.02, (.098, .11), 12, None, 'oro')
sup = superficie('egida')[0]; medalla(ante(sup, 0, ZH - .16, .004), (0, -1, 0), .052, 'plata', rigido); lazo_cinto('dorado', 'oro', 0, .044)
for i in range(11):  # serpientes del borde de la égida
    p = ante(sup, -.14 + .028 * i, ZT + .06 + .018 * abs(i - 5) / 5, .006); pesar(tubo('sierpe', [p + V((.008 * math.sin(t * 6 + i), -.012 * t, -.045 * t)) for t in [k / 6 for k in range(7)]], .005, 'laton', False, 6), rigido)
capote('marino', ('egida',), .95, .06); broches('oro', .12, -.02, .026, sup); brazales('oro'); pulseras('oro')
for l in 'lr': sandalia(l)
casco('oro', .066, -.02, -.085, 78, .026, 'laton'); penacho((.025, .06, .26), .13, a=140)
for s in (1, -1): cupula('carrillera', V((s * (CX + .022), CR.y - .055, ZO + .078)), V((s, -.25, .15)), (.030, .040, .012), 1.5, 'oro', cabeza)
trenzas('pelo_c', .16, .014)
lanza('r', 1.0, .95, (.30, .034)); rodela(.40, 'laton', 'oro', None, .085, lambda x, y: math.hypot(abs(x) - .20, y - .22) < .15 and math.hypot(abs(x) - .20, y - .22) > .07 or abs(x) < .06 and -.12 < y < .16 or .62 < math.hypot(x, y) < .70 or (x / .42) ** 2 + ((y + .28) / .26) ** 2 < 1, 'laca_a')
fin(.1, tapa=lambda p: .10 < p.z < ZC and abs(p.x) < .3)
