# Viste a Marduk: tiara alta de cuernos, manto azul estrellado, barba en bucles, joyas de oro y maza estrellada.
from ropero import *
material('noche', 'tela', (.008, .016, .095), (.020, .045, .23), estrellas=(.80, .55, .18)); ACABADO['piel'] = dict(valor=.78, sat=1.1)
largueza('noche', 'oro', .050, .14, 1.0, paño=('dorado', 15)); sup = superficie('tunica')[0]; banda('faja', 'oro', ZT + .045, ZT - .045, .030, .006, 'laca_a'); medalla(cen(0, talle(0, ZT) + .046, ZT), (0, -1, 0), .054, 'oro', tronco, 'laca_a'); capote('noche', ('tunica',), 1.08, .05); dobladillo('dorado', .12)
for l in 'lr': hombrera('hombrera', 'oro', l, 1.3, .20, 4, .036, 'laca_a'); sandalia(l)
collar('collar', 'oro', .068, .185, .024, .0, 'laca_a', sobre=[sup, *superficie('capa')], anillos=('oro', 'laca_a', 'oro', 'laca_r', 'oro', 'laca_a', 'oro', 'oro')); brazales('oro', 'laca_a', .35); pulseras('oro', 'laca_a')
tirabuzones((.018, .013, .010), .00, 14, .019, 62, .0, .012); barba_rizada((.018, .013, .010), 9); tambor('tiara', [(.018, .0, 1), (.022, .050, 1), (.020, .110, 1), (.024, .170, 1), (.030, .180, 1), (.018, .180, 1), (0, .168, 0)], 'laca_a', .056, .06, ('oro', (0, 1, 3, 4)))
for j in range(3):
    for s in (1, -1): pesar(tubo('cuerno_o', [V((s * (CX + .030) * math.sin(a), CR.y - .06 * (.03 + .036 * j) - (CY + .032) * math.cos(a), ZO + .078 + .036 * j + .030 * paso(1.0, .10, a))) for a in [mezcla(2.0, .12, i / 16) for i in range(17)]], .008, 'oro', False, 8, [.011 - .009 * (i / 16) ** 2 for i in range(17)]), cabeza)
for i in range(20): a = 2 * math.pi * i / 20; pesar(tubo('pluma_o', [V(((CX + .026) * math.sin(a), CR.y - .010 - (CY + .026) * math.cos(a), ZO + .232 + z_)) for z_ in (0, .02, .042)], .007, 'oro', False, 6, [.010, .009, .002]), cabeza)
q = agarre('r'); m = en('hand_r'); tallo(q, 'mango', [(0, -.22), (.020, -.215), (.015, 0), (.017, .50), (0, .50)], 'laca_a', 'r'); esfera('bola', q @ V((0, 0, .57)), .060, 'oro', m)
for i in range(26): z_ = 1 - 2 * (i + .5) / 26; a = i * 2.4; d = V((math.sqrt(1 - z_ * z_) * math.cos(a), math.sqrt(1 - z_ * z_) * math.sin(a), z_)); pesar(tubo('punta', [q @ (V((0, 0, .57)) + d * k) for k in (.050, .078, .115)], .010, 'oro', False, 6, [.016, .010, .001]), m)
for z_ in (-.12, .12, .46): tallo(q, 'anilla', [(.016, z_ - .02), (.024, z_ - .012), (.024, z_ + .012), (.016, z_ + .02)], 'oro', 'r')
fin(.9, True, .10, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
