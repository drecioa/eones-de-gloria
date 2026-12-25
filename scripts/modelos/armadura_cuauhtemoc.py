# Viste a Cuauhtémoc: guerrero águila con yelmo de pico abierto, peto acolchado, manto de plumas, escudo emplumado y macuahuitl.
from ropero import *
PLUMA = (.16, .10, .06); ACABADO['piel'] = dict(valor=.60, sat=1.25)
prenda('peto', 'blanco', ZC, ZN - .03, .016, .12, (.090, .11), 9, None, 'oro'); sup = superficie('peto')[0]; faldon('falda', 'blanco', ZT, ZR + .16, .060, 12, .014, .018)
for g in range(-165, 195, 30): colgante(f'pl{g}', 'laca_t' if g % 60 else 'laca_r', g, 13, ZT - .04, ZR + .12, 1, .034, 'oro', .07)
banda('cinto_a', 'laca_t', ZT + .045, ZT - .040, .030, .006, 'oro'); medalla(cen(0, talle(0, ZT) + .040, ZT), (0, -1, 0), .046, 'oro', tronco, 'laca_r')
collar('pectoral', 'oro', .080, .165, .030, .0, 'laca_t', sobre=[sup], anillos=('oro', 'oro', 'laca_t', 'oro', 'oro', 'laca_r', 'oro', 'oro')); capote('pardo', ('peto',), 1.0, .04)
r = []
for i in range(1500): x = random.uniform(-.20, .20); z = mezcla(ZH + .02, ZT - .05, random.random()); r.append((ante(superficie('capa')[0], x, z, .004, 1), V((random.uniform(-.15, .15), .35, -1))))
pelaje('plumas_m', r, PLUMA, .085, en('spine_03'), .016, .004, .2); brazales('laca_t', 'oro', .30); pulseras('oro'); grebas('cuero_c', 'oro', .10, .88, .013, False)
casco('pardo', .045, -.110, -.120, 62, .030); q = V((0, CR.y - CY - .026, ZO + .078))
for k, m in ((1, 'oro'), (-1, 'oro')): pesar(tubo('pico', [q + V((0, -.105 * t, (.026 * math.sin(t * 2.2) - .070 * t ** 2.4) if k > 0 else -.022)) for t in [i / 12 for i in range(13)]] if k > 0 else [V((.016 * math.cos(a), CR.y - CY + .004 - .060 * math.sin(a), ZO - .150)) for a in [math.pi * i / 12 for i in range(13)]], .03, m, False, 10, [mezcla(.034, .003, (i / 12) ** 1.4) for i in range(13)] if k > 0 else [.012] * 13), cabeza)
for s in (1, -1): esfera('ojo_a', V((s * .050, CR.y - CY - .010, ZO + .105)), .014, 'luz', cabeza); esfera('pupila', V((s * .052, CR.y - CY - .021, ZO + .105)), .007, 'obsidiana', cabeza)
r = []
for i in range(2200):
    a = random.uniform(0, 2 * math.pi); f = random.uniform(.08, 1.7); g = math.degrees(a) % 360; k = math.sin(f)
    if (g < 60 or g > 300) and f > 1.02: continue
    r.append((V((k * (CX + .030) * math.sin(a), CR.y - k * (CY + .030) * math.cos(a), CR.z + (CZ + .030) * math.cos(f))), V((math.sin(a) * k, -math.cos(a) * k + .8, .5 - k))))
pelaje('plumas_c', r, (.62, .56, .47), .050, cabeza, .012, .004, .25); pelaje('cresta', [(V((random.uniform(-.02, .02), CR.y + .02 + .07 * t, CR.z + CZ + .025 - .05 * t)), V((random.uniform(-.25, .25), .8, .9 - .7 * t))) for t in [random.random() for _ in range(260)]], (.03, .28, .16), .20, cabeza, .014, .05)
q = agarre('r'); m = en('hand_r'); tallo(q, 'puno', [(0, -.17), (.024, -.16), (.017, -.13), (.017, .10), (0, .10)], 'cuero_c', 'r'); bloque('pala', 'madera', q @ Matrix.Translation((0, 0, .37)), (.085, .026, .56), m, .008)
for s in (1, -1):
    for i in range(7): bloque('lasca', 'obsidiana', q @ Matrix.Translation((s * .056, 0, .13 + .080 * i)) @ Matrix.Rotation(math.pi / 4, 4, 'Y'), (.040, .010, .040), m, .003)
rodela(.31, 'laca_r', 'oro', 'oro', .05, lambda x, y: abs(x) + abs(y) < .55, 'laca_t'); e = eje_escudo(); pelaje('fleco', [(e @ V((x * .30, -math.sqrt(max(0, .09 - (x * .30) ** 2)), 0)), e.to_3x3() @ V((x * .25, -1, .1))) for x in [random.uniform(-.97, .97) for _ in range(300)]], (.04, .30, .18), .17, BRAZO, .014, .02)
fin(.3)
