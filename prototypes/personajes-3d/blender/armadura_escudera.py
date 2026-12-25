# Viste a la Escudera: cota de escamas, túnica azul, casco con antifaz, trenza rubia, hacha barbada y escudo redondo pintado.
from ropero import *
material('escama', 'metal', (.15, .16, .18), (.40, .42, .45), escamas=66); ACABADO['pelo'] = (2.4, 1.65, .85); PIEL = (.44, .38, .31)
prenda('pantalon', 'cuero_c', .10, ZC + .05, .006); prenda('tunica', 'azul', ZC, ZN - .01, .009, 1.30, (.072, .07), 6); faldon('falda', 'azul', ZT, ZR + .04, .085, 16, .016, .014); prenda('cota', 'escama', ZT - .07, ZN - .04, .022, .05, (.092, .11), 12, None, 'laton'); sup = superficie('cota')[0]
escarcelas('escama', 'laton', (48, -48, 110, -110, 180), 1, .18, .034, 25, .06); lazo_cinto('cuero_c', 'laton', 0, .044, .036); correa('cuero_c', sup, .12, ZH - .02, -.12, ZT + .03, .036); capote('azul', ('cota',), .84, .04); manto_piel(PIEL, .170, .055, 1500, [sup]); broches('laton', .095, -.05, .024, sup)
brazales('cuero_c', 'laton', .20); botas('cuero_c', .22, 'laton'); casco('hierro', .040, .010, -.050, 70, .024, 'laton'); pesar(tubo('cresta', [V((0, CR.y - (CY + .028) * math.cos(a), max(ZO + .05, CR.z + (CZ + .028) * math.sin(a)))) for a in [math.pi * i / 20 for i in range(1, 18)]], .009, 'laton', False), cabeza)
oj = [v.co for v in bpy.data.objects['Eyes'].data.vertices if v.co.x > 0]; c = sum(oj, V()) / len(oj)
for s in (1, -1): pesar(tubo('antifaz', [V((s * (c.x + .025 * math.cos(a)), CR.y - CY - .014 + .022 * max(0, math.cos(a)), c.z + .023 * math.sin(a))) for a in [2 * math.pi * i / 24 for i in range(24)]], .0055, 'laton'), cabeza)
trenzas('pelo_b', .16, .016, 'laton'); hacha('r', .44, .14, .19, 'hierro', 'madera')
rodela(.41, 'laca_a', 'hierro', 'hierro', .05, lambda x, y: (math.floor((math.atan2(y, x) / math.pi + 1) * 4 + .8 * math.hypot(x, y)) % 2) == 0, 'marfil'); fin(1.2, True)
