# Viste al káiser Guillermo II: casco con águila, uniforme marino con charreteras y banda, bigote de puntas y sable.
from ropero import *
sup = guerrera('marino', 'rojo', 'oro', (0,), ZR + .10, .070, 'laca_r', 'cuero_n', 'blanco', None, -.02, 'laca_r'); correa('naranja', sup, .125, ZH - .01, -.13, ZT + .04, .065, .014); medalla(ante(sup, .080, ZH - .10, .012), (0, -1, 0), .032, 'oro', rigido, 'laca_a'); medalla(ante(sup, .078, ZH - .175, .012), (0, -1, 0), .022, 'plata', rigido); pasador(sup, x=-.085); banda('fajin', 'dorado', ZT + .030, ZT - .035, .040, .005)
pesar(tubo('cordones', [ante(sup, -.02 - .13 * t, ZH - .02 - .13 * math.sin(math.pi * t * .8) , .014) for t in [i / 14 for i in range(15)]], .007, 'oro', False), rigido); charreteras(); capote('marino', ('guerrera',), 1.0, .06); dobladillo('rojo', .10)
pickel('laca_n', 'oro', True); medalla(V((0, -.080, ZN - .035)), (0, -1, .1), .022, 'laca_a', rigido, 'oro')
for s in (1, -1): pelaje('bigote', [(V((s * random.uniform(.004, .036), CR.y - CY + .002 + .008 * random.random(), ZO - .060)), V((s * .9, -.12, .75 * t))) for t in [random.uniform(.2, 1.1) for _ in range(60)]], (.10, .065, .042), .040, cabeza, .0050, -.010, .2)
espada('r', .82, .023, -.05, None, 'cuero_n', None, cazoleta='oro'); fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
