# Viste a Ragnar: cuero y pieles, cabeza rapada a los lados con trenza, barba, tatuajes de pintura azul y hacha danesa.
from ropero import *
PIEL = (.17, .12, .08); BARBA = (.24, .13, .06)
prenda('pantalon', 'pardo', .10, ZC + .06, .009); prenda('camisa', 'gris', ZC, ZN - .01, .009, 1.05, (.074, .07), 6); faldon('falda', 'gris', ZT, ZR + .12, .070, 14, .014, .014); prenda('jubon', 'cuero_c', ZT - .05, ZN - .05, .022, -.03, (.10, .12), 8, None, 'hierro'); sup = superficie('jubon')[0]
escarcelas('cuero_n', 'hierro', (35, -35, 85, -85, 180), 2, .18, .032, 20, .055); lazo_cinto('cuero_n', 'hierro', 0, .044, .040); correa('cuero_n', sup, .13, ZH - .01, -.13, ZT + .03, .040); correa('cuero_n', sup, -.13, ZH - .01, .13, ZT + .03, .040); medalla(ante(sup, 0, ZH - .185, .022), (0, -1, 0), .034, 'hierro', rigido)
for s in (1, -1):
    for i in range(4): medalla(ante(sup, s * (.045 + .030 * i), ZH - .075 - .035 * (i % 2), .003), (0, -1, 0), .011, 'hierro', rigido)
capote('pardo', ('jubon',), 1.0, .04); manto_piel(PIEL, .220, .080, 2300, [sup]); brazales('cuero_n', 'hierro', .20); botas('cuero_c', .30); polainas('cuero_c', PIEL, 260, .06)

r = []
for i in range(900): f = random.uniform(-52, 130); x = random.uniform(-.040, .040); a = math.radians(f); r.append((V((x, CR.y + (CY + .002) * math.sin(a), CR.z + (CZ - .002) * math.cos(a))), V((-x * 4, math.cos(a) + .25, -math.sin(a) + .15))))
pelaje('copete', r, (.20, .11, .055), .070, cabeza, .006, .0, .3); trenza('pelo_c', V((0, CR.y + CY - .005, ZO + .020)), V((0, CR.y + CY + .075, ZH - .10)), .022, (0, .02, 0), 'hierro')
barba(BARBA, lambda p: .040 + .9 * max(0, ZO - .080 - p.z) + .05 * math.exp(-(p.x / .03) ** 2), 5, .007); trenza('pelo_c', V((0, CR.y - CY - .002, ZO - .155)), V((0, CR.y - CY - .040, ZO - .275)), .015, (0, -.01, 0), 'hierro', cabeza, 14)
hacha('r', .60, .19, .30, 'hierro', 'madera', False, .34); fin(.95, True)
