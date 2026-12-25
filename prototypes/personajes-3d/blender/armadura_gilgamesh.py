# Viste a Gilgamesh: rey de Uruk con tiara de cuernos, barba rizada en bucles, faldellín de flecos, chal y hacha de bronce.
from ropero import *
ACABADO['piel'] = dict(valor=.66, sat=1.2)
prenda('chaleco', 'granate', ZC, ZN - .03, .012, -.02, (.105, .14), 8, None, 'oro'); sup = superficie('chaleco')[0]; faldon('falda', 'granate', ZT, ZR - .10, .080, 16, .012, .014)
for i, z in enumerate((ZT - .05, ZT - .17, ZT - .29, ZT - .41)): pelaje(f'flecos{i}', [(cen(a, superior, z), V((math.sin(a) * .25, -math.cos(a) * .25, -1))) for a in [random.uniform(0, 2 * math.pi) for _ in range(330)] for superior in [(lambda k: (V((k[0].x, k[0].y)).length if k[0] else talle(a, ZT)) + .004)(superficie('falda')[0].ray_cast(V((math.sin(a) * .7, -math.cos(a) * .7, z)), V((-math.sin(a), math.cos(a), 0))))]], (.44, .30, .13), .125, tronco, .013, .004, .1)
banda('cinto_a', 'oro', ZT + .055, ZT - .045, .030, .008, 'laton'); medalla(cen(0, talle(0, ZT) + .046, ZT + .005), (0, -1, 0), .056, 'oro', tronco, 'laca_a'); correa('dorado', sup, .130, ZH, -.125, ZT + .05, .095, .010); collar('pectoral', 'oro', .080, .140, .020, .0, 'laca_a', sobre=[sup], anillos=('oro', 'oro', 'laca_a', 'oro', 'oro', 'laca_a', 'oro', 'oro')); capote('azul', ('chaleco',), 1.0, .05); broches('oro', .125, -.030, .036, sup, 'laca_a')
brazales('oro', 'laca_a', .30); pulseras('oro'); grebas('oro', 'laton', .12, .90, .012, False)
casco('oro', .052, .010, -.030, 72, .022, 'laton'); pesar(torno('tiara', [(.082, -.03), (.070, .030), (.044, .070), (.012, .090), (0, .092)], 26, 'oro', Matrix.Translation(V((0, CR.y, CR.z + CZ + .005)))), cabeza)
for k in range(3):
    for s in (1, -1): pesar(tubo('cuerno_t', [V((s * (CX + .030 - .012 * k) * math.sin(a), CR.y - (CY + .030 - .012 * k) * math.cos(a), ZO + .072 + .034 * k + .040 * (1 - a / 1.7) ** 2)) for a in [1.7 * (1 - i / 14) + .10 for i in range(15)]], .01, 'laton', False, 8, [.013 - .010 * i / 14 for i in range(15)]), cabeza)
melena((.022, .015, .011), .22, 1700, .008, 66, .010, .06)
for f in range(6):  # barba asiria: filas de bucles
    for i in range(9 - f // 2): x = (i / (8 - f // 2) - .5) * (.150 - .012 * f); esfera('bucle', V((x, CR.y - CY + .012 + 5.2 * x * x - .012 * min(f, 3) + .010, ZO - .092 - .026 * f - .55 * x * x)), .0145, 'pelo_n', cabeza, (1, 1, 1.15))
barba((.022, .015, .011), lambda p: .030, 5, .007); bigotes((.022, .015, .011), .045, 50)
hacha('r', .56, .17, .26, 'oro', 'madera', False, .36, .10); fin(.3, craneo_=.09, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
