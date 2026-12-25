# Viste a Belisario: lamelar de oro y acero, yelmo con cresta roja, capa roja, barba corta y espada.
from ropero import *
material('lamas', 'metal', (.34, .20, .07), (.68, .46, .18), filas=True)
prenda('mono', 'granate', .10, ZN + .01, .010, 1.95, (.066, .05), 6); faldon('falda', 'rojo', ZT, ZR + .04, .080, 16, .016, .014); prenda('peto', 'hierro', ZH - .16, ZN - .02, .020, -.06, (.095, .12), 8, None, 'oro'); f = lamelar('coraza', 'lamas', ZT - .02, ZH - .10, 7, .024, .009); pesar(tubo('coraza_r', [f(i / 64, 0) for i in range(64)], .007, 'laca_r'), tronco); pteruges('cuero_r', 'oro', .18, .036, None); escarcelas('lamas', 'laca_r', (0, 45, -45), 3, .24, .046, 20, .050); lazo_cinto('cuero_r', 'oro', 0, .050, .040)
for l in 'lr': hombrera('hombrera', 'lamas', l, 1.2, .18, 4, .044, 'laca_r')
sup = superficie('peto')[0]; capote('rojo', ('peto',), 1.04, .05); broches('oro', .12, -.02, .030, sup); brazales('hierro', 'oro'); grebas('hierro', 'oro', pie='cuero_c'); casco('hierro', .050, -.080, -.095, 48, .024, 'oro', cara=(72, -.10)); cinta('banda', 'oro', ZO + .072, .016, .027); penacho((.46, .026, .020), .115, .024, -52, 130, 'oro')
barba_corta((.075, .042, .025)); bigotes((.075, .042, .025), .030, 45); espada('r', .84, .030, 0, ('oro', .14), 'cuero_r', 'oro'); fin(1.9, True, .055, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
