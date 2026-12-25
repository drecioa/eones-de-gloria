# Viste al Almogávar: zamarra de piel, redecilla de cuero y hierro, polainas, azconas a la espalda y lanza corta.
from ropero import *
PIEL = (.24, .17, .10); ACABADO['piel'] = dict(valor=.88)
prenda('camisa', 'lino', ZC, ZN - .01, .009, 1.1, (.078, .075), 6); pantalon('pardo'); faldon('falda', 'pardo', ZT, ZR + .10, .070, 14, .014, .014); prenda('zamarra', 'cuero_c', ZT - .06, ZN - .04, .024, -.02, (.10, .13), 8); sup = superficie('zamarra')[0]; r = []
for i in range(1700): a = random.uniform(0, 6.28); z = mezcla(ZT - .05, ZH + .02, random.random()); h = sup.ray_cast(V((.5 * math.sin(a), -.5 * math.cos(a), z)), V((-math.sin(a), math.cos(a), 0))); r += [(h[0], h[1] * .5 + V((random.uniform(-.2, .2), 0, -1)))] if h[0] else []
pelaje('zamarra', r, PIEL, .050, rigido, .0075, .004); faldon('zamarra_f', 'cuero_c', ZT - .03, ZR + .20, .075, 10, .008, .028, (0, 10)); lazo_cinto('cuero_n', 'hierro', 0, .052, .034); correa('cuero_n', sup, .13, ZH, -.13, ZT + .03, .040, .036)
brazales('cuero_c', 'hierro', .30); botas('cuero_c', .55); polainas('cuero_c', PIEL, 200, .05)
concha('capacete', 'cuero_c', lambda g: ZO + (.055 if abs(g) < 55 else mezcla(.055, -.09, paso(55, 75, abs(g)))), .016); cinta('aro_c', 'hierro', ZO + .062, .016, .024)
for i in range(4): a0 = math.pi * i / 4; pesar(tubo('red', [V((math.sin(a0) * (CX + .024) * math.cos(t), CR.y - math.cos(a0) * (CY + .024) * math.cos(t), CR.z + .02 + (CZ + .004) * math.sin(t))) for t in [math.pi * k / 20 for k in range(21)]], .006, 'hierro', False, 6), cabeza)
melena((.07, .042, .025), .20, 1300, .004, 70, .008, .06); barba_larga((.08, .048, .028), .05); m = en('spine_03')
for i in range(3): d = V((-.40 + .10 * i, .04, 1)).normalized(); c = V((-.03 + .05 * i, .175, ZH - .15)); pesar(tubo('azcona', [c - d * .55, c, c + d * .55], .009, 'madera', False, 8), m); pesar(tubo('azcona_p', [c + d * .54, c + d * .60, c + d * .72], .01, 'hoja', False, 6, [.010, .018, .001]), m)
lanza('r', .72, .62, (.26, .032), anillas='hierro'); fin(1.0, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
