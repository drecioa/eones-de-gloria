# Viste a William T. Sherman: uniforme azul desabrochado de general, pelo y barba rojizos, capa corta y revólver.
from ropero import *
ACABADO['pelo'] = (1.9, .86, .36); ACABADO['cejas'] = (1.3, .7, .4); PELO = (.30, .13, .050)
sup = chaqueta('marino', 'blanco', 'negro', ZR + .10, .55, 'oro', (-.060, .060), 5, .075, 'marino', None, .070); banda('fajin', 'dorado', ZT + .016, ZT - .050, .036, .006); lazo_cinto('cuero_n', 'oro', 0, .046, .034); pantalon('celeste', None, .06); botas('cuero_n', .06, None, .020)
for s in (1, -1): bloque('galon_h', 'oro', mira(V((s * .135, -.005, caer(s * .135, -.005, .010, [sup]))), (s * .35, 0, 1)), (.060, .100, .008), rigido, .003)
estrellas_h('plata', 2); capote('marino', ('chaqueta',), .72, .05); dobladillo('dorado', .08)
barba(PELO, lambda p: .020 + .25 * max(0, ZO - .085 - p.z), 5, .005); bigotes(PELO, .026, 45); pistola('r', .30, .012, 1.0, .22, 'hierro', 'madera', 'laton', True); fin(1.9, True)
