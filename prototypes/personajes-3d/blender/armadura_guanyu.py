# Viste a Guan Yu: túnica verde sobre armadura de escamas doradas, barba larguísima, tocado verde y guja del dragón.
from ropero import *
BARBA = (.018, .014, .013); material('escama', 'metal', (.40, .22, .06), (.72, .47, .17), escamas=54); ACABADO['piel'] = dict(valor=.72, sat=1.55, tinte=(1.12, .80, .72))
prenda('juban', 'negro', ZC, ZN + .015, .008, 1.90, (.056, .040), 6); prenda('tunica', 'verde', ZC, ZN - .005, .018, 1.05, (.072, .075), 8, None, 'oro'); sup = superficie('tunica')[0]; solapas('dorado', sup, ZT + .04, .012); mangas('verde', -.25, .120, 'oro', .034, .72); faldon('faldon', 'verde', ZT + .01, .16, .150, 20, .018, .016, (0, 26)); prenda('calzas', 'negro', .08, ZC, .010)
f = lamelar('coraza', 'escama', ZT + .01, ZH - .16, 2, .034, .008); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .008, 'oro'), tronco); medalla(ante(superficie('coraza')[0], 0, ZT + .14, .008), (0, -1, 0), .062, 'oro', rigido, 'laca_v'); escarcelas('escama', 'oro', (42, -42, 90, -90), 1, .06, .044, 26, .08); banda('faja', 'dorado', ZT + .030, ZT - .040, .048, .010); lazo_cinto('cuero_n', 'oro', 0, .060, .046)
for l in 'lr': hombrera('hombrera', 'escama', l, 1.25, .20, 2, .052, 'oro', .014)
brazales('laca_n', 'oro', .55); botas('cuero_n', .20, 'oro'); capote('verde', ('tunica',), 1.05, .05)
casco('verde', .048, -.030, -.080, 66, .022, 'oro'); pesar(torno('copete', [(.056, -.02), (.050, .03), (.058, .055), (.030, .068), (0, .070)], 22, 'verde', mira(V((0, CR.y + .030, CR.z + CZ + .012)), (0, .35, 1))), cabeza); medalla(V((0, CR.y - CY - .028, ZO + .074)), (0, -1, .1), .028, 'oro', cabeza, 'laca_r')
for s in (1, -1): pesar(rejilla('cola_t', lambda u, v: V((s * (.045 + .05 * v) + (u - .5) * .036, CR.y + CY + .032 + .05 * v, ZO + .04 - .32 * v)), 2, 10, 'verde'), cuello_)
barba_larga(BARBA, .26, 5); bigotes(BARBA, .11, 70, -1.3)
guja('r', .98, .95, .50, .062, -.12, 'hoja', 'laca_v', 'oro', (.40, .03, .02), 'oro'); q = agarre('r'); filo(q, 'garfio', 'hoja', 'r', 1.13, 1.27, .020, .16, .006, lambda v: (1 - v) ** .8); fin(1.9, True)
