# Viste a Quetzalcóatl: serpiente emplumada, cuello y tocado de plumas verdes, máscara de jade y capa de plumas.
from ropero import *
ACABADO['piel'] = dict(valor=.72, tinte=(.50, .86, .74))
faldon('falda', 'verde', ZT, ZR + .04, .075, 14, .014, .012)
for g in range(-168, 192, 24): colgante(f'pl{g}', 'laca_t' if g % 48 else 'oro', g, 10.5, ZT - .04, ZR + .06, 3, .032, 'oro', .070)
banda('cinto_a', 'oro', ZT + .045, ZT - .040, .030, .006, 'laca_t'); medalla(cen(0, talle(0, ZT) + .044, ZT), (0, -1, 0), .052, 'oro', tronco, 'laca_r')
g, w_ = collar('pectoral', 'laca_t', .078, .165, .014, .0, 'oro', anillos=('laca_t', 'laca_t', 'oro', 'laca_t', 'laca_r', 'laca_t', 'oro', 'laca_t')); capote('verde', (), 1.10, .04)
def plumon(n, v0, v1, c, L, sube=0): pelaje('plumas_h', [((p := g(random.random(), random.uniform(v0, v1))), V((p.x, p.y, 0)).normalized() * 1.1 + V((0, 0, sube - .5))) for _ in range(n)], c, L, w_, .016, .006, .25)
plumon(500, .85, 1, (.02, .24, .13), .13); plumon(320, .55, .80, (.34, .03, .02), .075); r = []
for i in range(1300): x = random.uniform(-.21, .21); z = mezcla(ZH, .62, random.random() ** .8); r.append((ante(superficie('capa')[0], x, z, .004, 1), V((random.uniform(-.2, .2), .30, -1))))
pelaje('plumas_m', r, (.025, .22, .15), .13, en('spine_03'), .020, .004, .2)
brazales('laca_t', 'oro', .25); pulseras('oro', 'laca_t'); grebas('laca_t', 'oro', .12, .92, .012, False); casco('laca_t', .050, -.040, -.100, 58, .024, 'oro')
for s in (1, -1):  # la cabeza de serpiente que asoma sobre la frente
    esfera('ojo_s', V((s * .046, CR.y - CY - .024, ZO + .118)), .015, 'luz', cabeza); pesar(tubo('colmillo', [V((s * .030, CR.y - CY - .070, ZO + .070)), V((s * .030, CR.y - CY - .074, ZO + .045)), V((s * .030, CR.y - CY - .066, ZO + .020))], .006, 'marfil', False, 6, [.008, .006, .001]), cabeza)
pesar(tubo('hocico', [V((0, CR.y - CY + .02 - .125 * t, ZO + .100 - .018 * t)) for t in [i / 10 for i in range(11)]], .04, 'laca_t', False, 12, [.052 - .014 * (i / 10) ** 2 for i in range(11)]), cabeza); pesar(tubo('labio', [V((.050 * math.cos(math.pi * t), CR.y - CY - .010 - .100 * math.sin(math.pi * t), ZO + .076)) for t in [i / 16 for i in range(17)]], .008, 'oro', False), cabeza)
abanico([(30, (.02, .26, .14), .34, .026, CR.y + .035), (26, (.04, .32, .38), .19, .024, CR.y + .020), (22, (.60, .36, .08), .10, .020, CR.y + .008)], 100, .10, .42)
q = baculo('r', .55, .85, 'laca_t', 'oro', 'luz'); pesar(tubo('sierpe', [q @ V((.026 * math.cos(t * 9), .026 * math.sin(t * 9), .12 + .42 * t)) for t in [i / 48 for i in range(49)]], .010, 'oro', False, 7, [.005 + .008 * i / 48 for i in range(49)]), en('hand_r')); fin(.1)
