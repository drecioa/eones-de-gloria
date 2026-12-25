# Viste a Trajano: coraza musculada de oro, púrpura imperial, corona de laurel y gladio.
from ropero import *
ACABADO['pelo'] = (.75, .62, .52)
prenda('tunica', 'blanco', ZC, ZN - .02, .008, .55, (.080, .08), 7, None, 'oro'); faldon('falda', 'morado', ZT, ZR + .10, .070, 18, .014, .012); musculada('oro', 'laton'); sup = superficie('coraza')[0]; pteruges('cuero_b', 'oro', .19, .036, 'oro'); lazo_cinto('morado', 'oro', 0, .042)
medalla(ante(sup, 0, ZH - .15, .004), (0, -1, 0), .046, 'laton', rigido)
for s in (1, -1): pesar(tubo('ala_a', [ante(sup, s * (.045 + .075 * t), ZH - .150 + .045 * math.sin(t * 2.4), .006) for t in [i / 8 for i in range(9)]], .008, 'laton', False, 6, [.010 - .009 * i / 8 for i in range(9)]), rigido)
capote('morado', ('coraza',), 1.04, .05); broches('oro', .12, -.02, .030, sup, 'laca_r'); brazales('oro', 'laton'); grebas('oro', 'laton', rodilleras=False); laurel()
espada('r', .66, .032, 0, ('oro', .12), 'cuero_r', 'oro'); fin(.1)
