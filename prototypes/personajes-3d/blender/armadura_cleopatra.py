# Viste a Cleopatra: vestido plisado, peluca con diadema, collar ancho, capa verde, cetro y daga. Todo es geometría propia.
from sastre import *
material('lino', 'tela', (.50, .46, .38), (.74, .70, .61)); material('verde', 'tela', (.006, .040, .022), (.016, .105, .055)); material('oro', 'metal', (.55, .30, .08), (.80, .52, .17))
material('usej', 'laca', (.008, .075, .040), (.015, .15, .085), franjas=('r', 24, (.72, .46, .13))); material('peluca', 'pelo', (.004, .003, .004), (.022, .017, .016)); material('gema', 'laca', (.004, .10, .04), (.01, .28, .11))
ACABADO['piel'] = dict(valor=.70, sat=1.15)

prenda('corpino', 'lino', ZC - .02, ZH + .03, .009, .06, (.115, .15), 12, ribete='oro')
faldon('vestido', 'lino', ZT + .01, .075, .115, 34, .010, .010)
colgante('panel', 'oro', 0, 8, ZT - .04, ZR - .10, 1, .026, None, .085); colgante('panel2', 'verde', 0, 5.5, ZT - .04, ZR - .085, 1, .031, None, .085)
banda('cinto', 'oro', ZT + .025, ZT - .045, .016, ribete='oro')
esfera('hebilla', cen(0, talle(0, ZT) + .026, ZT - .01), .030, 'gema', tronco, (1.1, .4, 1))
collar('usej', 'usej', .062, .160, .012, ribete='oro', sobre=superficie('corpino'))
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .42, .55, .005, 'usej', 'oro'); aro('muneca', l, 'lowerarm', 'hand', .55, .95, .006, 'oro', 'oro'); sandalia(l)
capa([arbol], lambda a: talle(a, ZC) + .02, ZH - 1.53, .84, .16, 'verde')

# --- peluca recta con flequillo, diadema y cobra
concha('peluca', 'peluca', lambda g: ZO + (.040 if abs(g) < 42 else mezcla(.040, -.205, paso(42, 50, abs(g)))), .022, .20, 120, 34)
for s in (1, -1):  # trenzas delanteras con canutillos de oro
    for i in range(3):
        x0 = s * (.075 + .008 * i); l = [V((x0 + s * .010 * t, CR.y - .070 + .025 * i - .030 * t, mezcla(ZO - .03, ZH - .10, t))) for t in [k / 14 for k in range(15)]]
        w = lambda p: {'head': (q_ := paso(ZN, ZO - .05, p.z)), 'spine_03': 1 - q_}
        pesar(tubo(f'trenza{s}{i}', l, .010, 'peluca', False), w)
        for k in (8, 11, 14): pesar(tubo(f'canuto{s}{i}{k}', [l[k] + V((0, 0, .012)), l[k], l[k] - V((0, 0, .012))], .0125, 'oro', False, 8), w)
cinta('diadema', 'oro', ZO + .066, .022, .027, 'oro')
pesar(tubo('cobra', [V((0, CR.y - CY - .030 - .030 * math.sin(t * 3.1), ZO + .060 + .095 * t)) for t in [k / 14 for k in range(15)]], .01, 'oro', False, 8, [.007 + .014 * math.exp(-((k / 14 - .72) / .16) ** 2) for k in range(15)]), cabeza)
esfera('gema', V((0, CR.y - CY - .034, ZO + .068)), .013, 'gema', cabeza, (1, .5, 1.2))
for s in (1, -1): cupula('pendiente', V((s * .083, CR.y - .045, ZO - .062)), V((0, 0, 1)), (.012, .012, .030), 1.5, 'oro', cabeza)

# --- daga curva y cetro
q = agarre('r')
tallo(q, 'puno', [(0, -.075), (.016, -.070), (.011, -.05), (.013, 0), (.011, .045), (0, .05)], 'oro', 'r'); tallo(q, 'guarda', [(0, .044), (.030, .048), (.030, .056), (0, .060)], 'oro', 'r'); filo(q, 'daga', 'acero', 'r', .056, .36, .019, .035, .005, lambda v: (1 - v) ** .5)
q = agarre('l')
tallo(q, 'cetro', [(0, -1.02), (.011, -1.02), (.0115, .42), (0, .42)], 'oro', 'l')
for z in (-1.0, -.12, .12, .38): tallo(q, 'anilla', [(.011, z - .016), (.018, z - .010), (.018, z + .010), (.011, z + .016)], 'oro', 'l')
tallo(q, 'loto', [(.011, .40), (.020, .43), (.030, .47), (.055, .52), (.050, .525), (.030, .49), (0, .485)], 'oro', 'l', 16); tallo(q, 'orbe', [(.036 * math.sin(math.pi * i / 8), .535 - .036 * math.cos(math.pi * i / 8)) for i in range(9)], 'gema', 'l', 16)

quitar(cuerpo, lambda p: p.z < ZH - .16 and por_brazo(p) < .02 and p.z > .13 or p.z > ZO + .075)
terminar(); ver_prueba()
