# Viste a Iván el Terrible: gorro de zar con cruz, abrigo de brocado rojo y oro con cuello de piel, barba y báculo.
from ropero import *
material('brocado', 'tela', (.22, .012, .012), (.46, .050, .030), escamas=15); PIEL = (.070, .042, .028); ACABADO['cejas'] = (.8, .8, .8)
largueza('dorado', 'oro', .045, .13, 1.85); manto_abierto('brocado', 'dorado', 'oro', .055, .19, 14, .9, .115); sup = superficie('manto_a')[0]; botones(superficie('tunica')[0], (0,), ZT + .06, ZN - .07, 6); banda('faja', 'verde', ZT + .025, ZT - .030, .040, .006, 'oro'); capote('rojo', ('manto_a',), 1.05, .05); manto_piel(PIEL, .220, .066, 2500, [sup]); g = superficie('manto')[0]
pesar(tubo('cadena', [ante(g, x, ZH - .165 + 5 * x * x, .040) for x in [mezcla(-.13, .13, i / 24) for i in range(25)]], .008, 'oro', False, 8), rigido); cruz_en(ante(g, 0, ZH - .215, .040), .042, 'oro', rigido, .009); zapatos('cuero_r'); gorro_piel(PIEL, 'oro', .080, 'oro', True)
for i in range(6): a = 2 * math.pi * i / 6; esfera('gema', V(((CX + .004) * math.sin(a), CR.y - (CY + .004) * math.cos(a), ZO + .134)), .013, 'laca_r' if i % 2 else 'laca_v', cabeza)
barba((.13, .10, .080), lambda p: .055 + 1.2 * max(0, ZO - .080 - p.z) + .13 * math.exp(-(p.x / .030) ** 2) * (p.z < ZO - .09), 5, .008); bigotes((.13, .10, .080), .055, 70, -1.0)
q = baculo('r', .55, .95, 'cuero_n', 'oro', 'laca_r'); filo(q, 'punta_b', 'hoja', 'r', -1.12, -.94, .012, forma=lambda v: v); fin(1.8, True, .07, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
