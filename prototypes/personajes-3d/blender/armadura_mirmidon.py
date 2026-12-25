# Viste al Mirmidón: coraza y casco ennegrecidos con filos de bronce, cresta blanca, capa marina, lanza y escudo negro.
from ropero import *
ACABADO['piel'] = dict(valor=.85)
faldon('falda', 'marino', ZT, ZR + .13, .07, 18, .014, .012); musculada('hierro', 'laton'); pteruges('cuero_n', 'laton', .21, .036, 'laton'); lazo_cinto('cuero_n', 'laton'); sup = superficie('coraza')[0]; medalla(ante(sup, 0, ZH - .13, .004), (0, -1, 0), .038, 'laton', rigido); capote('marino', ('coraza',), 1.02, .05); broches('laton', .12, -.02, .030, sup)
brazales('hierro', 'laton'); grebas('hierro', 'laton'); casco('hierro', .030, -.115, -.120, 26, .022, 'laton'); pesar(tubo('nasal', [V((0, CR.y - CY - .024 - .004 * t, ZO + .044 - .070 * t)) for t in [i / 6 for i in range(7)]], .010, 'hierro', False, 8, [.013, .012, .010, .009, .009, .010, .008]), cabeza); penacho((.70, .68, .64), .125, .024, -66, 125, 'laton')
lanza('r', 1.02, .98, (.30, .034), madera='cuero_n', anillas='laton'); rodela(.42, 'laca_n', 'laton', 'laton', .09, lambda x, y: .50 < math.hypot(x, y) < .60 or .86 < math.hypot(x, y) < .90, 'laton')
fin(.1, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
