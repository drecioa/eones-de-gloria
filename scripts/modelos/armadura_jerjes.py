# Viste a Jerjes: corona alta de oro, túnica roja y dorada, cadenas y joyas, barba larga en bucles y cetro.
from ropero import *
material('brocado', 'tela', (.42, .22, .04), (.76, .48, .13), escamas=20); ACABADO['piel'] = dict(valor=.72, sat=1.1)
largueza('rojo', 'oro', .050, .14, 1.6, paño=('brocado', 20)); sup = superficie('tunica')[0]; mangas('brocado', -.05, .130, 'oro', .022, .88); banda('faja', 'oro', ZT + .040, ZT - .045, .030, .006, 'laca_r'); medalla(cen(0, talle(0, ZT) + .046, ZT), (0, -1, 0), .052, 'oro', tronco, 'laca_r'); capote('rojo', ('tunica',), 1.06, .05); dobladillo('dorado', .14)
collar('cuello_o', 'oro', .068, .180, .022, .0, 'laca_r', sobre=[sup, *superficie('capa')], anillos=('oro', 'laca_t', 'oro', 'oro', 'laca_r', 'oro', 'laca_t', 'oro')); g = superficie('cuello_o', 'tunica')
for i in range(3): pesar(tubo('cadena', [ante(g[0] if abs(x) < .08 and i < 1 else sup, x, ZH - .08 - .055 * i + 4.5 * x * x, .026) for x in [mezcla(-.12, .12, k / 24) for k in range(25)]], .006, 'oro', False, 6), rigido)
brazales('oro', 'laca_r', .55, .98, .028); zapatos('cuero_r'); tirabuzones((.018, .013, .010), .00, 14, .018, 62, .0, .012)
f = tambor('corona', [(.020, .0, 1), (.022, .040, 1), (.030, .130, 1), (.034, .150, 1), (.024, .150, 1), (.0, .135, 1), (0, .135, 0)], 'oro', .056, .10, ('laca_r', (0, 1))); cinta('corona_b', 'laca_t', ZO + .076, .022, .026, 'oro')
for i in range(16): a = 2 * math.pi * i / 16; pesar(tubo('punta_o', [V(((CX + r) * math.sin(a), CR.y - .1 * h - (CY + r) * math.cos(a), ZO + .056 + h)) for r, h in ((.028, .10), (.036, .150), (.040, .190))], .008, 'oro', False, 6, [.011, .009, .002]), cabeza); esfera('gema', V(((CX + .030) * math.sin(a), CR.y - .008 - (CY + .030) * math.cos(a), ZO + .150)), .009, 'laca_r', cabeza)
barba_rizada((.018, .013, .010), 9); pendientes('oro', 'laca_r', .05); baculo('r', .50, .55, 'oro', 'oro', 'laca_r'); fin(1.6, True, .10, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
