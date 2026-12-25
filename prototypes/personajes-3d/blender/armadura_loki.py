# Viste a Loki: túnica verde y cuero negro, capa, casco de cuernos largos, sonrisa torcida y puñal.
from ropero import *
ACABADO['pelo'] = (.14, .11, .10); ACABADO['piel'] = dict(valor=.98, sat=.85)
prenda('pantalon', 'cuero_n', .10, ZC + .05, .006); prenda('tunica', 'verde', ZC, ZN + .012, .009, 1.60, (.064, .045), 6); faldon('falda', 'verde', ZT, ZR - .12, .085, 14, .016, .014, (0, 20)); prenda('coraza', 'cuero_n', ZT - .04, ZN - .045, .022, -.04, (.09, .11), 10, None, 'oro'); sup = superficie('coraza')[0]
for s in (1, -1):
    for i in range(3): correa('oro', sup, s * .13, ZH - .05 - .05 * i, s * .010, ZH - .12 - .06 * i, .012, .006, False)
escarcelas('cuero_n', 'oro', (50, -50, 115, -115), 2, .12, .034, 20, .06); banda('faja', 'verde', ZT + .04, ZT - .04, .034, .008); lazo_cinto('cuero_n', 'oro', 0, .044, .040)
for l in 'lr': hombrera('hombrera', 'cuero_n', l, 1.15, .16, 3, .034, 'oro')
g, w_ = collar('esclavina', 'cuero_n', .080, .165, .032, .0, 'oro', sobre=[sup]); medalla(g(0, .8) + V((0, -.012, 0)), (0, -1, .3), .032, 'oro', rigido, 'laca_v'); capote('verde', ('coraza',), 1.0, .05)
brazales('cuero_n', 'oro', .16); botas('cuero_n', .10, 'oro')
casco('oro', .050, -.045, -.030, 50, .022, 'laton')
for s in (1, -1): pesar(tubo('cuerno', [V((s * (.046 + .050 * math.sin(t * 2.6)), CR.y - CY * .75 - .075 * math.sin(t * 2.2) + .30 * t * t, ZO + .110 + .30 * math.sin(t * 1.75))) for t in [i / 22 for i in range(23)]], .015, 'oro', False, 10, [.019 * (1 - (i / 22) ** 1.5) + .0015 for i in range(23)]), cabeza)
quitar(bpy.data.objects['Hair'], lambda p: p.z < ZH - .05); espada('r', .42, .024, .02, ('oro', .10), 'cuero_n', 'laca_v'); fin(.6, True)
