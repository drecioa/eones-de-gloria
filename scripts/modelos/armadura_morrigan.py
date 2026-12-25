# Viste a la Morrigan: vestido negro, manto de plumas de cuervo, corona de pinchos, ojos pintados y garras.
from ropero import *
NEGRA = (.012, .012, .020); ACABADO['piel'] = dict(valor=1.12, sat=.45)
faldon('saya', 'negro', ZT + .01, .05, .170, 22, .020, .014, (0, 20)); prenda('vestido', 'negro', ZC, ZN - .03, .010, 1.30, (.092, .13), 8, None, 'plata'); prenda('corse', 'cuero_n', ZT - .03, ZH - .13, .018, -.1, (.10, .14), 9, None, 'plata'); sup = superficie('corse', 'vestido'); mangas('granate', .20, .135, 'plata', .018, .92)
for i in range(6): z = mezcla(ZT + .01, ZH - .18, i / 5); pesar(tubo('cordon', [ante(sup[0], x, z + .010 * math.cos(x * 40), .005) for x in [mezcla(-.045, .045, k / 8) for k in range(9)]], .004, 'plata', False), rigido)
banda('cinto_a', 'plata', ZT + .010, ZT - .025, .028, .004); colgante('delantera', 'granate', 0, 9, ZT - .02, .16, 1, .034, 'plata', .19); capote('negro', ('vestido',), 1.08, .05); g, w_ = manto_piel(NEGRA, .205, .085, 1200, list(sup), 'negro')
pelaje('plumas_h', [((p := g(random.random(), random.uniform(.6, 1))), V((p.x, p.y, 0)).normalized() * 1.0 + V((0, 0, .15 + .5 * abs(p.x) / .2))) for _ in range(420)], NEGRA, .15, w_, .018, .03, .3); r = []
for i in range(1100): x = random.uniform(-.21, .21); z = mezcla(ZH, .70, random.random() ** .8); r.append((ante(superficie('capa')[0], x, z, .004, 1), V((random.uniform(-.2, .2), .30, -1))))
pelaje('plumas_m', r, NEGRA, .12, en('spine_03'), .020, .004, .2); medalla(V((0, -.130, ZH - .045)), (0, -1, .3), .034, 'plata', rigido, 'laca_r')
melena((.014, .012, .017), .46, 2700, .008, 52, .008, .10); cinta('diadema', 'plata', ZO + .068, .012, .018)
for i in range(-5, 6): a = math.radians(i * 13); b = V(((CX + .020) * math.sin(a), CR.y - (CY + .020) * math.cos(a), ZO + .072)); pesar(tubo('pincho', [b, b + V((math.sin(a) * .01, -.012, .5 * (h := .15 - .018 * abs(i)))), b + V((math.sin(a) * .04, .006, h))], .006, 'plata', False, 6, [.009, .006, .001]), cabeza)
medalla(V((0, CR.y - CY - .022, ZO + .076)), (0, -1, 0), .020, 'plata', cabeza, 'laca_r')
for l in 'lr':
    aro('guante', l, 'lowerarm', 'hand', .35, 1.0, .008, 'cuero_n', 'plata')
    for d in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        a, b = H[f'{d}_02_{l}'], H[f'{d}_03_{l}']; v = (b - a).normalized(); pesar(tubo('garra', [b - v * .004, b + v * .025, b + v * .062 + V((0, 0, -.012))], .006, 'plata', False, 7, [.0095, .008, .001]), en(f'{d}_03_{l}'))
fin(1.2, tapa=lambda p: .12 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
