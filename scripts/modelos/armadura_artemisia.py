# Viste a Artemisia: coraza de bronce, falda y capa marinas, diadema, melena oscura y espada.
from ropero import *
faldon('falda', 'marino', ZT, ZR - .12, .110, 18, .018, .014, (0, 16)); prenda('tunica', 'marino', ZC, ZN - .03, .008, .70, (.090, .10), 8, None, 'oro'); musculada('cobre', 'oro'); sup = superficie('coraza')[0]; pteruges('cuero_n', 'oro', .20, .036, 'cobre'); lazo_cinto('cuero_n', 'oro', 0, .042)
for s in (1, -1): pesar(tubo('ola', [ante(sup, s * (.030 + .055 * t), ZH - .13 - .020 * math.sin(t * 9), .005) for t in [i / 14 for i in range(15)]], .005, 'oro', False, 6), rigido)
medalla(ante(sup, 0, ZH - .13, .004), (0, -1, 0), .030, 'oro', rigido, 'laca_a'); capote('marino', ('coraza',), 1.0, .05); broches('oro', .12, -.02, .030, sup, 'laca_a'); brazales('cobre', 'oro'); pulseras('oro'); grebas('cobre', 'oro')
melena((.030, .018, .013), .34, 2500, .008, 50, .008, .10); aureola('oro', 6, .030, .020, .062, .018, 'laca_a'); pendientes('oro', 'laca_a'); espada('r', .74, .034, 0, ('oro', .13), 'cuero_n', 'oro', forma=lambda v: .80 + .35 * math.sin(v * 3) if v < .75 else 1.03 * ((1 - v) / .25) ** .7); fin(.1, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
