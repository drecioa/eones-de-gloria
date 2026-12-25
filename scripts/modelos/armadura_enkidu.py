# Viste a Enkidu: melena y barba salvajes, cuernos, pieles por todo el cuerpo y garrote.
from ropero import *
PIEL = (.13, .080, .045); PELO = (.10, .055, .028); ACABADO['piel'] = dict(valor=.70, sat=1.1)
faldon('falda', 'cuero_c', ZT, ZR + .10, .080, 10, .012, .014); r = []
for i in range(1500): a = random.uniform(0, 6.28); z = mezcla(ZR + .08, ZT, random.random()); h = superficie('falda')[0].ray_cast(V((.7 * math.sin(a), -.7 * math.cos(a), z)), V((-math.sin(a), math.cos(a), 0))); r += [(h[0], h[1] * .45 + V((0, 0, -1)))] if h[0] else []
pelaje('falda_p', r, PIEL, .075, tronco, .0085, .004); lazo_cinto('cuero_n', 'marfil', 0, .044, .036); correa('cuero_c', arbol, .13, ZH, -.13, ZT + .03, .055); manto_piel(PIEL, .230, .100, 2600, []); capote('pardo', (), .80, .05); brazales('cuero_c', 'cuero_n', .25); pulseras('cuero_c'); botas('cuero_c', .55); polainas('cuero_c', PIEL, 300, .080)
melena(PELO, .30, 3200, .014, 58, .010, .34); barba(PELO, lambda p: .065 + 1.0 * max(0, ZO - .080 - p.z) + .07 * math.exp(-(p.x / .04) ** 2) * (p.z < ZO - .09), 5, .009); bigotes(PELO, .045, 70); cuernos('marfil', .24, .12, .026, .070, False)
g = superficie('manto')[0]
for i in range(-4, 5): p = ante(g, .024 * i, ZH - .035 - .060 * math.cos(i * .35), .012); pesar(tubo('colmillo', [p, p + V((0, -.004, -.024)), p + V((0, 0, -.044))], .007, 'marfil', False, 6, [.007, .006, .001]), rigido)
q = agarre('r'); m = en('hand_r'); pesar(tubo('garrote', [q @ V((.010 * math.sin(z_ * 11), .010 * math.cos(z_ * 8), z_)) for z_ in [-.20 + .95 * i / 24 for i in range(25)]], .03, 'madera', False, 10, [.020 + .040 * paso(8, 22, i) + .004 * math.sin(i * 1.9) for i in range(25)]), m)
for i in range(10): a = i * 2.4; z_ = .46 + .026 * i; d = V((math.cos(a), math.sin(a), 0)); pesar(tubo('puas', [q @ (d * .045 + V((0, 0, z_))), q @ (d * .095 + V((0, 0, z_)))], .008, 'marfil', False, 6, [.011, .001]), m)
fin(.1, torso=False, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
