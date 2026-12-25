# Viste a Odín: parche, barba gris, yelmo alado de hierro, capa azul noche con pieles, cota y la lanza Gungnir.
from ropero import *
GRIS = (.46, .45, .43); material('runas', 'metal', (.16, .20, .28), (.40, .46, .56)); ACABADO['pelo'] = (1.35, 1.3, 1.25); ACABADO['cejas'] = (1.7, 1.65, 1.6); ACABADO['piel'] = dict(valor=.86)
prenda('cota', 'malla', ZC, ZN, .008, 1.0, (.075, .07), 4); prenda('pantalon', 'negro', .10, ZC + .05, .008); faldon('falda', 'marino', ZT, ZR - .10, .095, 16, .018, .016, (0, 14)); prenda('coraza', 'runas', ZT - .03, ZN - .05, .024, -.04, (.105, .12), 10, None, 'oro'); sup = superficie('coraza')[0]
for i in range(2): banda(f'launa{i}', 'runas', ZT + .005 - .04 * i, ZT - .045 - .04 * i, .034 + .01 * i, .006, 'oro')
escarcelas('cuero_n', 'oro', (45, -45, 105, -105), 3, .16, .050, 22, .06); lazo_cinto('cuero_c', 'oro', 0, .050, .046); medalla(ante(sup, 0, ZH - .16, .004), (0, -1, 0), .046, 'oro', rigido, 'laca_a')
capote('marino', ('coraza',), 1.10, .06); manto_piel((.20, .19, .185), .235, .080, 2300, [sup]); broches('oro', .12, -.075, .036, sup, 'laca_a'); brazales('runas', 'oro', .12); botas('cuero_n', .12, 'oro'); polainas('cuero_n', (.20, .19, .185))
casco('runas', .058, .010, -.040, 66, .026, 'oro'); cinta('aro_y', 'oro', ZO + .070, .020, .032)
for s in (1, -1):
    for i in range(7):
        t = i / 6; b = V((s * (CX + .032), CR.y - .040 + .060 * t, ZO + .074)); d = V((s * .30, .25 + .7 * t, 1.1 - .55 * t)).normalized(); lat = d.cross(V((s, 0, 0))).normalized(); L = mezcla(.21, .11, t)
        pesar(rejilla('ala_y', lambda u, v: b + d * L * v + V((s, 0, 0)) * .02 * v * v + lat * (u * 2 - 1) * .016 * (1 if v < .7 else math.sqrt(max(.001, 1 - ((v - .7) / .3) ** 2))), 2, 6, 'runas' if i % 2 else 'oro'), cabeza)
oj = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x > 0]; c = sum(oj, V()) / len(oj); esfera('parche', V((c.x, min(p.y for p in oj) - .001, c.z)), .024, 'cuero_n', cabeza, (1, .35, .85))
pesar(tubo('tira_p', [V(((CX + .006) * math.sin(a), CR.y - (CY + .010) * math.cos(a), ZO + .020 * math.sin(a - .6))) for a in [2 * math.pi * k / 36 for k in range(36)]], .0035, 'cuero_n'), cabeza); barba_larga((.50, .49, .47), .15, 6)
q = lanza('r', .98, .98, (.36, .046), 'runas', 'madera', 'oro')
for s in (1, -1): pesar(tubo('aleta', [q @ V((s * x, 0, z)) for x, z in ((0, .95), (.055, .97), (.085, 1.05))], .010, 'oro', False, 6, [.012, .009, .002]), en('hand_r'))
fin(.9, True)
