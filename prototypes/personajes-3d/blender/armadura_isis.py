# Viste a Isis: vestido plisado, collar usej, alas de plumas en los brazos, tocado del trono con cuernos y disco solar, y báculo de loto.
from ropero import *
ACABADO['piel'] = dict(valor=.95, sat=1.05)
prenda('corpino', 'blanco', ZC - .02, ZH + .02, .009, .06, (.115, .15), 12, ribete='oro'); faldon('vestido', 'blanco', ZT + .01, .060, .10, 36, .010, .010)
colgante('panel', 'dorado', 0, 9, ZT - .04, ZR - .12, 1, .030, 'oro', .085); colgante('panel2', 'laca_t', 0, 5, ZT - .05, ZR - .10, 1, .036, None, .085); banda('cinto', 'oro', ZT + .025, ZT - .040, .016, ribete='oro')
collar('usej', 'laca_t', .062, .155, .013, ribete='oro', nv=9, sobre=superficie('corpino'), ancho=.08, anillos=('oro', 'laca_t', 'laca_r', 'oro', 'laca_a', 'laca_a', 'oro', 'laca_t', 'laca_r')); capote('celeste', ('corpino', 'usej'), .86, .02)
pulseras('laca_t', 'oro'); brazales('oro', 'oro', .50)
for l in 'lr': sandalia(l)
for l in 'lr':  # alas: tres filas de plumas que cuelgan del brazo
    s = 1 if l == 'l' else -1; h, c, m_ = H['upperarm_' + l], H['lowerarm_' + l], H['hand_' + l]
    for fila, (mat, L) in enumerate((('laca_a', .44), ('laca_t', .30), ('oro', .17))):
        for i in range(13):
            t = i / 12; b = h.lerp(c, t * 2) if t < .5 else c.lerp(m_, t * 2 - 1); hu = 'upperarm_' if t < .5 else 'lowerarm_'; d = V((s * .18 * t, .22, -1)).normalized(); lat = V((0, 1, .2)).cross(d).normalized()
            b = b + V((0, .052 + .006 * fila, 0)); pesar(rejilla('pluma', lambda u, v: b + d * L * (1 - .25 * t) * v + lat * (u * 2 - 1) * .020 * (1 if v < .75 else math.sqrt(max(.001, 1 - ((v - .75) / .25) ** 2))) + V((0, .010 * v * v, 0)), 2, 5, mat), en(hu + l))
concha('peluca', 'pelo_n', lambda g: ZO + (.040 if abs(g) < 40 else mezcla(.040, -.190, paso(40, 47, abs(g))) if abs(g) < 90 else mezcla(-.190, -.250, paso(90, 180, abs(g)))), .020, .10, 120, 34)
cinta('diadema', 'oro', ZO + .066, .022, .027, 'laca_t'); tallo_ = V((0, CR.y, CR.z + CZ)); pesar(torno('modio', [(.060, 0), (.066, .05), (.060, .055), (0, .055)], 24, 'oro', Matrix.Translation(tallo_ + V((0, 0, .010)))), cabeza)
for s in (1, -1): pesar(tubo('cuerno', [tallo_ + V((s * .105 * math.sin(t * 2.3), 0, .060 + .20 * t)) for t in [i / 16 for i in range(17)]], .011, 'marfil', False, 8, [.014 - .011 * i / 16 for i in range(17)]), cabeza)
pesar(torno('disco', [(0, .012), (.060, .010), (.070, 0), (.060, -.010), (0, -.012)], 32, 'laca_r', mira(tallo_ + V((0, 0, .150)), (0, -1, 0))), cabeza); pesar(torno('disco_r', [(.066, .012), (.076, .006), (.076, -.006), (.066, -.012)], 32, 'oro', mira(tallo_ + V((0, 0, .150)), (0, -1, 0))), cabeza)
baculo('r', .52, 1.0, 'oro', 'laca_t', 'laca_a')
fin(.02, craneo_=.075, tapa=lambda p: .13 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyelashes', 'Eyebrows'))
