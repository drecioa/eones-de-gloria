# Viste a Ramsés II: corona azul jepresh con cobra, collar usej, faldellín real, coraza de escamas y arco compuesto.
from ropero import *
material('escama', 'metal', (.34, .19, .06), (.72, .47, .17), escamas=64); material('jepresh', 'laca', (.012, .040, .22), (.028, .095, .44), escamas=46); ACABADO['piel'] = dict(valor=1.05, sat=1.05)
prenda('coraza', 'escama', ZT - .05, ZH - .03, .014, -.05, (.115, .14), 8, None, 'oro'); faldon('faldellin', 'blanco', ZT, ZR + .05, .10, 34, .010, .012); colgante('delantal', 'dorado', 0, 15, ZT - .03, ZR + .03, 1, .036, 'oro', .115)
for i, m_ in enumerate(('laca_a', 'laca_r', 'laca_t')): colgante(f'del{i}', m_, 0, 10 - 3 * i, ZT - .06, ZR + .05, 1, .042 + .004 * i, None, .115)
for g in (62, -62, 110, -110, 180): colgante(f'cinta{g}', 'dorado', g, 7, ZT - .03, ZR + .10, 1, .030, 'oro', .095)
lazo_cinto('dorado', 'oro', 0, .030); collar('usej', 'laca_t', .062, .165, .018, ribete='oro', sobre=superficie('coraza'), ancho=.1, anillos=('oro', 'laca_a', 'laca_a', 'oro', 'laca_r', 'laca_t', 'oro', 'laca_a')); capote('blanco', ('coraza', 'usej'), .96, .04)
pulseras('oro', 'laca_a'); brazales('oro', 'laca_a', .45)
for l in 'lr': sandalia(l)
concha('corona', 'jepresh', lambda g: ZO + (.050 if abs(g) < 62 else mezcla(.050, -.060, paso(62, 100, abs(g)))), .026)
def bulbo(u, v):  # la corona se abre y se alza hacia atrás
    a = 2 * math.pi * u; f = math.pi / 2 * (1 - v); k = math.cos(math.pi / 2 - f); r = 1 + .30 * math.sin(math.pi * v) * (.6 + .4 * abs(math.sin(a))); return V((k * (CX + .028) * r * math.sin(a), CR.y + .030 * v - k * (CY + .028) * r * math.cos(a), ZO + .070 + .175 * math.sin(math.pi / 2 * v)))
pesar(rejilla('bulbo', bulbo, 48, 12, 'jepresh', True), cabeza); cinta('banda_c', 'oro', ZO + .062, .018, .034)
pesar(tubo('cobra', [V((0, CR.y - CY - .040 - .028 * math.sin(t * 3.1), ZO + .060 + .095 * t)) for t in [k / 14 for k in range(15)]], .01, 'oro', False, 8, [.007 + .014 * math.exp(-((k / 14 - .72) / .16) ** 2) for k in range(15)]), cabeza)
pesar(torno('barba_p', [(0, -.075), (.013, -.072), (.012, 0), (0, .002)], 12, 'oro', mira(V((0, CR.y - CY + .006, ZO - .122)), (0, .2, 1))), cabeza)
arco('l', .66, 'laca_a', .16, .18, 'dorado'); carcaj('laca_a')
fin(-1, craneo_=.08)
