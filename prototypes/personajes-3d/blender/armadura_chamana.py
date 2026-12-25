# Viste a la Chamana: túnica morada con cintas, tocado de plumas con flecos sobre los ojos, tambor y maza.
from ropero import *
largueza('morado', 'oro', .10, .15, 1.6); sup = superficie('tunica')[0]; solapas('laca_t', sup, ZT + .06); mangas('morado', -.02, .110, 'laca_t', .022, .88); banda('faja', 'cuero_c', ZT + .030, ZT - .035, .030, .006, 'oro')
for i, g in enumerate(range(-160, 180, 20)): colgante(f'cinta{g}', ('laca_t', 'laca_r', 'oro', 'laca_a')[i % 4], g, 3.2, ZT - .03, ZR - .05 - .06 * (i % 3), 1, .040, None, .110)
capote('morado', ('tunica',), .92, .05); manto_piel((.30, .25, .20), .200, .060, 1700, [sup]); medalla(ante(sup, 0, ZH - .13, .014), (0, -1, 0), .044, 'laton', rigido, 'laca_t')
for s in (1, -1): medalla(ante(sup, s * .075, ZH - .19, .012), (0, -1, 0), .028, 'laton', rigido)
melena((.56, .53, .49), .48, 2600, .008, 56, .008, .10); trenzas('pelo_g', .30, .014); cinta('diadema', 'cuero_c', ZO + .066, .036, .018, 'oro'); abanico([(22, (.10, .07, .06), .24, .022, CR.y + .020), (18, (.55, .50, .44), .16, .020, CR.y + .006), (14, (.10, .28, .32), .10, .016, CR.y - .006)], 70, .22, .25)
pesar(mechones('fleco', [(V(((CX + .022) * math.sin(a), CR.y - (CY + .022) * math.cos(a), ZO + .058)), V((math.sin(a) * .1, -.12, -1)), .044) for a in [random.uniform(-1.1, 1.1) for _ in range(110)]], (.03, .022, .020), .005, 0), cabeza)
for s in (1, -1): cuernos('marfil', .10, .06, .010, .080, False)
q = eje_escudo(); R = .22; o = torno('tambor', [(0, .050), (R - .012, .050), (R, .040), (R, -.030), (R - .012, -.034), (R - .016, .030), (0, .036)], 48, 'cuero_b', q); inv = q.inverted(); teñir(o, 'laca_r', lambda p: (lambda k: k.z > .02 and (abs(math.hypot(k.x, k.y) - .13) < .010 or math.hypot(k.x, k.y) < .11 and (abs(k.x) < .010 or abs(k.y) < .010)))(inv @ p)); pesar(o, BRAZO); pesar(torno('tambor_a', [(R - .004, .044), (R + .010, .036), (R + .010, -.026), (R - .004, -.034)], 48, 'madera', q), BRAZO)
q = agarre('r'); tallo(q, 'maza_t', [(0, -.10), (.010, -.10), (.009, .26), (0, .26)], 'madera', 'r'); esfera('maza_c', q @ V((0, 0, .28)), .036, 'cuero_b', en('hand_r'), (1, 1, 1.2))
fin(1.6, tapa=lambda p: .12 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
