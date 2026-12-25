# Viste a Bismarck: coraza de acero sobre uniforme blanco de coracero, casco con pincho, gran bigote blanco y sable.
from ropero import *
ACABADO['cejas'] = (3, 3, 2.9); sup = guerrera('blanco', 'laca_a', 'oro', (0,), ZR + .12, .075, 'laca_a', None, 'blanco', None, -.06, 'laca_a'); prenda('coraza', 'placa', ZT - .03, ZN - .045, .040, -.07, (.105, .13), 5, lambda c, n: -.004 * math.exp(-(c.x / .02) ** 2) if c.y < 0 else 0, 'oro'); g = superficie('coraza')[0]; lazo_cinto('cuero_n', 'oro', 0, .062, .040)
medalla(ante(g, 0, ZH - .13, .004), (0, -1, 0), .044, 'oro', rigido, 'laca_n'); charreteras('plata', (.62, .63, .66)); capote('marino', ('guerrera', 'coraza'), 1.0, .06); medalla(V((0, -.092, ZN - .045)), (0, -1, .1), .024, 'laca_a', rigido, 'oro')
for l in 'lr': aro('guante', l, 'lowerarm', 'hand', .50, 1.05, .020, 'cuero_b', None, .025)
pickel('placa', 'oro'); bigotes((.72, .71, .68), .060, 160, -.65); espada('r', .88, .024, -.05, None, 'cuero_n', None, cazoleta='oro'); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
