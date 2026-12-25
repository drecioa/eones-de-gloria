# Viste a Ishtar: alas pardas y doradas, corona de cuernos con la estrella de ocho puntas, vestido vino, joyas y arco.
from ropero import *
material('pluma', 'tela', (.085, .028, .020), (.24, .080, .050), limpio=True); material('pluma2', 'tela', (.34, .19, .06), (.66, .42, .16), limpio=True); ACABADO['piel'] = dict(valor=.88, sat=1.1)
faldon('saya', 'granate', ZT + .01, .050, .160, 24, .018, .012, (0, 12)); prenda('corpino', 'granate', ZT - .03, ZH - .04, .012, -.1, (.115, .15), 10, None, 'oro'); sup = superficie('corpino')[0]; banda('cinto', 'oro', ZT + .030, ZT - .040, .022, .006, 'laca_r'); medalla(cen(0, talle(0, ZT) + .036, ZT), (0, -1, 0), .046, 'oro', tronco, 'laca_a')
for g in (-52, -30, 30, 52): colgante(f'dije{g}', 'oro', g, 6, ZT - .04, ZR + .12, 4, .030, None, .090, .006)
collar('collar', 'oro', .066, .155, .016, .0, 'laca_a', sobre=[sup], anillos=('oro', 'laca_a', 'oro', 'laca_r', 'oro', 'oro', 'laca_a', 'oro')); brazales('oro', 'laca_a', .40); pulseras('oro', 'laca_a')
for l in 'lr': hombrera('hombrera', 'oro', l, 1.0, .11, 2, .026, 'laca_r'); aro('greba', l, 'calf', 'foot', .50, .92, .008, 'oro', 'laca_r'); sandalia(l)
melena((.022, .015, .012), .44, 2700, .008, 52, .008, .12); cinta('diadema', 'oro', ZO + .070, .030, .018, 'laca_a'); cuernos('oro', .17, .07, .016, .082); q = mira(V((0, CR.y - CY - .022, ZO + .165)), (0, -1, .05))
for k in range(16): a = math.pi * k / 8 + math.pi / 2; pesar(tubo('estrella', [q @ V((r * math.cos(a), r * math.sin(a), 0)) for r in (.010, .030, .068 if k % 2 == 0 else .046)], .008, 'oro', False, 6, [.012, .009, .001]), cabeza)
esfera('estrella_c', q @ V((0, 0, .004)), .020, 'laca_a', cabeza, (1, .5, 1)); pesar(tubo('estrella_p', [q @ V((0, 0, 0)), V((0, CR.y - CY - .016, ZO + .085))], .008, 'oro', False), cabeza); pendientes('oro', 'laca_a', .05)
alas('pluma', 'pluma', 'pluma2'); arco('l', .66, 'oro', .16, .20, 'cuero_r'); fin(.1, True, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
