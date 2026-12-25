# Viste a Iliá Múromets: yelmo en punta, cota de malla con discos de acero, capa roja, barbaza parda y maza de púas.
from ropero import *
BARBA = (.15, .080, .038); pantalon('pardo', None, .10); faldon('loriga', 'malla', ZT, ZR + .04, .085, 14, .010, .012); prenda('cota', 'malla', ZC, ZN - .005, .014, 1.55, (.070, .06), 5); prenda('peto', 'cuero_c', ZT - .05, ZN - .06, .026, -.05, (.10, .13), 8, None, 'laton'); sup = superficie('peto')[0]
medalla(ante(sup, 0, ZH - .15, .006), (0, -1, 0), .085, 'placa', rigido, 'laca_r')
for s in (1, -1): medalla(ante(sup, s * .115, ZH - .19, .006), (s * .3, -1, 0), .045, 'placa', rigido); medalla(ante(sup, s * .095, ZT + .09, .006), (s * .3, -1, 0), .040, 'placa', rigido)
lazo_cinto('cuero_n', 'laton', 0, .058, .050); escarcelas('cuero_c', 'laton', (30, -30, 85, -85, 180), 2, .20, .040, 23, .060)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.35, .22, 4, .048, 'laton')
capote('rojo', ('peto',), 1.05, .06); manto_piel((.13, .085, .055), .215, .070, 2100, [sup]); brazales('placa', 'laton', .15); botas('cuero_r', .10, 'laton', .022); conico('placa', 'laton', True, .100, .058); almofar(); cinta('banda', 'laton', ZO + .070, .020, .028)
barba(BARBA, lambda p: .070 + 1.5 * max(0, ZO - .080 - p.z) + .13 * math.exp(-(p.x / .055) ** 2) * (p.z < ZO - .09), 5, .010); bigotes(BARBA, .065, 100); q = agarre('r'); m = en('hand_r'); tallo(q, 'mango', [(0, -.26), (.022, -.255), (.017, 0), (.022, .50), (0, .50)], 'madera', 'r'); esfera('bola', q @ V((0, 0, .60)), .088, 'hierro', m, (1, 1, 1.15)); tallo(q, 'anilla', [(.022, .46), (.034, .47), (.034, .52), (.022, .53)], 'laton', 'r')
for i in range(24): z_ = 1 - 2 * (i + .5) / 24; a = i * 2.4; d = V((math.sqrt(1 - z_ * z_) * math.cos(a), math.sqrt(1 - z_ * z_) * math.sin(a), z_ * 1.15)); pesar(tubo('punta', [q @ (V((0, 0, .60)) + d * k) for k in (.078, .100, .135)], .010, 'placa', False, 6, [.018, .012, .001]), m)
fin(1.9, True, .05, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
