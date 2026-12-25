# Viste a la Momia: vendas viejas por todo el cuerpo, jirones sueltos, collar funerario, máscara de oro partida y brazaletes.
from ropero import *
material('venda', 'tela', (.20, .155, .095), (.50, .42, .29), franjas=('z', 34, (.095, .068, .040))); ACABADO['piel'] = dict(valor=.42, sat=.7); ACABADO['ojos'] = (.5, 3, 2.2)
prenda('vendas', 'venda', .06, ZN + .03, .010, 1.94, (.056, .02), 5); prenda('vendas2', 'venda', ZC - .10, ZH - .04, .022, -.02, (.10, .12), 12)
for l in 'lr':
    for i in range(6): t = .06 + .15 * i; aro(f'vuelta{i}', l, 'upperarm', 'lowerarm', t, t + .11, .014 + .004 * (i % 2), 'venda'); aro(f'vuelta_b{i}', l, 'lowerarm', 'hand', t, t + .12, .013 + .005 * (i % 2), 'venda'); aro(f'vuelta_p{i}', l, 'calf', 'foot', t, t + .12, .014 + .005 * (i % 2), 'venda'); aro(f'vuelta_m{i}', l, 'thigh', 'calf', t + .10, t + .20, .013 + .005 * (i % 2), 'venda') if i < 5 else 0
    escarpe(l, 'venda', .03); h, c = H['lowerarm_' + l], H['hand_' + l]
    for k in range(3): b = h.lerp(c, .35 + .25 * k); pesar(rejilla('jiron', lambda u, v: b + V((.012 * math.sin(v * 7 + k), .045 + .010 * math.sin(v * 5), -.045 - (.20 + .05 * k) * v)) + V((0, 1, 0)) * (u - .5) * .030 * (1 - .5 * v), 2, 8, 'venda'), en('lowerarm_' + l))
for i, g in enumerate((20, 75, -40, -100, 150, 200)): colgante(f'jiron{g}', 'venda', g, 4.5, ZT - .06, ZR + .06 - .07 * (i % 3), 1, .034, None, .055)
for i in range(5): banda(f'ceñidor{i}', 'venda', ZT + .15 - .055 * i, ZT + .09 - .055 * i, .028 + .005 * (i % 2), .004)
lazo_cinto('laca_a', 'oro', -.05, .046, .042); collar('usej', 'laca_t', .066, .150, .026, ribete='oro', sobre=superficie('vendas2'), ancho=.08, anillos=('oro', 'laca_a', 'laca_r', 'oro', 'laca_t', 'laca_a', 'oro', 'laca_t'))
concha('vendas_c', 'venda', lambda g: ZO + (.022 if abs(g) < 60 else mezcla(.022, -.16, paso(60, 85, abs(g)))), .010, .0)
for i in range(4): z = ZO + .085 - .024 * i; pesar(tubo('giro_c', [V(((CX + .014) * math.sin(a), CR.y - (CY + .014) * math.cos(a), max(z, ZO + .035) + .016 * math.sin(a + i))) for a in [2 * math.pi * k / 40 for k in range(40)]], .008, 'venda'), cabeza)
bm = trozo(lambda c: ZO - .16 < c.z < ZO + .10 and c.y < CR.y - .01, [lambda c: -c.x + .004 * math.sin(c.z * 160), lambda c: ZO - .145 - c.z, lambda c: c.y - (CR.y - .010), lambda c: c.z - ZO - .070, lambda c: 1 - ((c.x - .031) / .019) ** 2 - ((c.z - ZO) / .011) ** 2], .008, 8); pesar(objeto('mascara', bm, 'oro'), cabeza)
brazales('oro', 'laca_a', .72, .98, .026)
fin(1.9, True, craneo_=.05, extras=('Eyes', 'Eyelashes'))
