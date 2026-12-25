# Viste a Adriano: coraza musculada de plata y oro, púrpura imperial, corona cívica, barba cuidada y espada.
from ropero import *
ACABADO['pelo'] = (.42, .30, .20)
prenda('tunica', 'morado', ZC, ZN - .02, .008, .62, (.090, .10), 6); faldon('falda', 'morado', ZT, ZR + .08, .075, 18, .014, .012); musculada('plata'); pteruges('cuero_b', 'oro', .19, lenguas='plata'); banda('cingulo', 'dorado', ZT + .055, ZT + .015, .030, .008)
sup = superficie('coraza')[0]; medalla(ante(sup, 0, ZH - .15, .004), (0, -1, 0), .050, 'oro', rigido)
for s in (1, -1): pesar(tubo('grifo', [ante(sup, s * (.055 + .050 * math.sin(t * 3)), ZH - .20 + .10 * t, .004) for t in [i / 12 for i in range(13)]], .006, 'oro', False, 6, [.004 + .006 * math.sin(math.pi * i / 12) for i in range(13)]), rigido)
capote('morado', ('coraza',), 1.04, .05); g, w_ = collar('esclavina', 'morado', .085, .185, .036, .0, 'oro', sobre=[sup]); medalla(g(.10, .7) + V((0, -.012, .004)), (.3, -1, .35), .036, 'oro', rigido, 'laca_r')
brazales('plata'); grebas('plata'); laurel(); barba_corta((.10, .062, .038)); espada('r', .74, .030, 0, ('oro', .10), mat='hoja')
fin(.1)
