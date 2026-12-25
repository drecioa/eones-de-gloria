# Viste a la Dama de Elche: rodetes de oro a los lados de la cara, tiara, velo, tres collares, manto verde y pátera.
from ropero import *
material('labrado', 'metal', (.50, .27, .07), (.86, .58, .20), escamas=60)
largueza('lino', 'oro', .050, .13, 1.85); manto_abierto('rojo', 'lino', 'oro', .10, .16, 30, .8, .11); sup = superficie('manto_a')[0]; capote('verde', ('manto_a',), 1.0, .05); lazo_cinto('dorado', 'oro', 0, .050)
for i, (r0, r1) in enumerate(((.066, .100), (.108, .142), (.150, .190))):
    g, w_ = collar(f'collar{i}', 'oro', r0, r1, .034, .0, sobre=[sup], ancho=.10)
    for k in range(-5 - i, 6 + i): p = g((k / (26 + 4 * i)) % 1, 1); esfera('dije', p + V((0, -.004, -.010)), .013, 'oro' if k % 2 else 'laca_r', rigido, (.8, .6, 1.3))
concha('velo', 'rojo', lambda g: ZO + (.090 if abs(g) < 60 else mezcla(.090, -.20, paso(60, 80, abs(g)))), .030, .10); pesar(torno('peineta', [(.094, -.045), (.082, .010), (.064, .060), (.030, .085), (0, .090)], 24, 'rojo', Matrix.Translation(V((0, CR.y + .030, CR.z + CZ + .010)))), cabeza); cinta('tiara', 'labrado', ZO + .072, .034, .020, 'oro')
for s in (1, -1):  # rodetes
    c = V((s * (CX + .030), CR.y - .030, ZO - .012)); q = mira(c, (s, -.25, 0)); pesar(torno('rodete', [(0, .036), (.022, .034), (.030, .022), (.046, .028), (.058, .018), (.074, .026), (.088, .018), (.098, .010), (.098, -.022), (0, -.026)], 36, 'labrado', q), cabeza)
    for i in range(12): a = 2 * math.pi * i / 12; esfera('perla', q @ V((.082 * math.cos(a), .082 * math.sin(a), .024)), .0075, 'oro', cabeza)
    for i in range(3): p = c + V((-s * .012, -.030 + .022 * i, -.095)); pesar(tubo('colgajo', [p, p - V((0, 0, .06)), p - V((0, -.004, .115))], .005, 'oro', False), cabeza); esfera('bolita', p - V((0, -.004, .122)), .012, 'oro', cabeza)
cuenco('l'); fin(1.8, True, .085, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
