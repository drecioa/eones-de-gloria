# Viste a Don Pelayo: cota de malla, manto de piel, capa granate, diadema con la cruz, espada y escudo redondo.
from ropero import *
ACABADO['pelo'] = (.8, .55, .38); PIEL = (.16, .11, .07)
sup = caballero('granate', 'granate', 'oro', 14, .06); manto_piel(PIEL, .200, .060, 1800, [sup]); lazo_cinto('cuero_c', 'oro', 0, .044, .040); medalla(ante(sup, 0, ZH - .14, .010), (0, -1, 0), .030, 'oro', rigido, 'laca_r'); polainas('cuero_c', PIEL, 200)
aureola('oro', 0, .0, .026, .062, .014, 'laca_a'); cruz_en(V((0, CR.y - CY - .020, ZO + .112)), .030, 'oro', cabeza, .006)
barba_corta((.13, .075, .04)); bigotes((.13, .075, .04), .036, 45); espada('r', .86, .034, 0, ('oro', .17), 'cuero_c', 'oro'); rodela(.38, 'madera', 'hierro', 'oro', .07, lambda x, y: abs(x) < .10 * (1 + abs(y)) and abs(y) < .80 or abs(y) < .10 * (1 + abs(x)) and abs(x) < .80, 'oro'); fin(1.9, True)
