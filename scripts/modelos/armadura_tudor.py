# Viste a Isabel I: vestido de oro cuajado de perlas, gran gorguera en abanico, rizos rojos, corona y cetro.
from ropero import *
material('brocado', 'tela', (.40, .24, .06), (.76, .54, .20), escamas=16); ACABADO['piel'] = dict(valor=1.14, sat=.55); faldon('saya', 'brocado', ZT + .01, .045, .300, 22, .020, .020); colgante('delantera', 'blanco', 0, 22, ZT - .02, .075, 1, .036, 'oro', .295); prenda('corpino', 'brocado', ZC, ZH + .020, .013, 1.90, (.105, .13), 12, None, 'oro'); sup = superficie('corpino')[0]
for l in 'lr': aro('manga_a', l, 'upperarm', 'lowerarm', .02, .92, .040, 'brocado', 'oro', -.012); aro('puno', l, 'lowerarm', 'hand', .84, 1.02, .014, 'blanco', None, .040)
banda('cinto', 'oro', ZT + .020, ZT - .014, .026, .004)
for i in range(5):
    for x in (-.060, -.030, 0, .030, .060): esfera('perla', ante(sup, x * (1 + .18 * i), ZT + .04 + .045 * i, .004), .0085, 'marfil' if (i + round(x / .03)) % 2 else 'laca_r', rigido)
capote('dorado', ('corpino',), 1.06, .05)
def lechu(u, v): a = mezcla(-2.45, 2.45, u); r = .075 + .175 * v; return V((r * math.sin(a), .030 + r * math.cos(a) * .72, ZN + .010 + .16 * v * (.35 + .65 * max(0, math.cos(a * .62))) + .010 * v * math.sin(a * 26)))
o = rejilla('lechuguilla', lechu, 160, 6, 'blanco'); grosor(o, .004); pesar(o, en('neck_01', 'spine_03')); pesar(tubo('lechu_r', [lechu(i / 160, 1) for i in range(161)], .005, 'marfil', False), en('neck_01', 'spine_03'))
R = tinte_pelo((.52, .17, .045)); concha('pelo', R, lambda g: ZO + (.080 if abs(g) < 46 else mezcla(.080, -.045, paso(46, 74, abs(g)))), .010)
for i in range(110): a, b = random.uniform(0, 6.28), random.uniform(.25, 1.5); n = V((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))); esfera('rizo', V((n.x * (CX + .024), CR.y + n.y * (CY + .014), CR.z + .015 + n.z * (CZ + .035))), .021, R, cabeza)
for i in range(11): a = -1.25 + .25 * i; esfera('perla', V(((CX + .046) * math.sin(a), CR.y - (CY + .034) * math.cos(a), ZO + .108 + .014 * math.cos(a * 2))), .010, 'marfil', cabeza)
def coronita(u, v): a = 2 * math.pi * u; k = abs(math.cos(4 * a)) ** 4; return V((.062 * math.sin(a), CR.y + .010 - .062 * math.cos(a), CR.z + CZ + .030 + v * (.026 + .036 * k)))
o = rejilla('corona', coronita, 64, 4, 'oro', True); grosor(o, .004); pesar(o, cabeza); esfera('forro', V((0, CR.y + .010, CR.z + CZ + .042)), .056, 'rojo', cabeza, (1, 1, .8)); cruz_en(V((0, CR.y + .010, CR.z + CZ + .115)), .022, 'oro', cabeza)
collar('collar', 'marfil', .060, .072, .008); pendientes('oro', 'marfil', .03); baculo('r', .36, .34, 'oro', 'oro', 'laca_r'); orbe('l', 'oro', .045, True, 'laca_r'); fin(.1, tapa=lambda p: .10 < p.z < ZC and abs(p.x) < .3 or .05 < por_brazo(p) < 1.8 and p.z < ZN - .04 and abs(p.x) > H['upperarm_l'].x, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
