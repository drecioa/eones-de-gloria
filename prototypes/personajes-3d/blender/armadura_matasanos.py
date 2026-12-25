# Viste al Matasanos: delantal ensangrentado, pañuelo en la cabeza, chaleco, bolsa de instrumentos, frasco y sierra.
from ropero import *
pantalon('pardo', None, .30); prenda('camisa', 'lino', ZC, ZN - .01, .012, 1.25, (.066, .050), 7); mangas('lino', -.40, .025, None, .024, .20); prenda('chaleco', 'granate', ZT - .05, ZN - .04, .020, -.05, (.095, .12), 7, None, 'laton'); sup = superficie('chaleco')[0]; botones(sup, (.09, -.09), ZT + .05, ZH - .06, 5, 'laton')
faldon('faldones', 'granate', ZT, ZR + .16, .070, 8, .008, .020, (0, 40)); pesar(p_ := rejilla('peto_d', lambda u, v: ante(sup, (u - .5) * mezcla(.20, .27, v), mezcla(ZH - .07, ZT - .02, v), .007), 14, 14, 'cuero_b'), rigido); f = colgante('delantal', 'cuero_b', 0, 50, ZT - .01, ZR - .12, 1, .032, None, .110)
for s in (1, -1): pesar(tubo('tirante', [ante(sup, s * (.090 - .02 * t), mezcla(ZH - .07, ZH + .045, t), .008) for t in (0, .5, 1)], .009, 'cuero_c', False), rigido)
def sangre(x, z): return math.sin(x * 47 + 1.3) * math.sin(z * 31 + .4) + .55 * math.sin(x * 90 + z * 40) > .62
[divisa(o.name, 'laca_r', sangre, detalle=3) for o in list(piezas) if o.name.startswith(('delantal', 'rejilla', 'peto_d')) and o.name in bpy.data.objects]
lazo_cinto('cuero_c', 'hierro', 0, .050, .030); m = en('pelvis'); c = cen(math.radians(95), talle(1.65, ZT) + .10, ZT - .12); bloque('bolsa', 'cuero_c', Matrix.Translation(c) @ Matrix.Rotation(.15, 4, 'Z'), (.09, .17, .17), m, .02); correa('cuero_c', sup, -.12, ZH, .15, ZT, .035, .014)
for i in range(3): pesar(tubo('util', [c + V((0, -.05 + .045 * i, .06)), c + V((.01, -.055 + .05 * i, .16))], .007, 'hoja', False), m)
brazales('cuero_c', None, .55, .95, .014); botas('cuero_n', .30, None, .018); concha('panuelo', 'rojo', lambda g: ZO + (.060 if abs(g) < 70 else mezcla(.060, -.030, paso(70, 120, abs(g)))), .012); cinta('panuelo_b', 'rojo', ZO + .062, .022, .016)
for k in (-1, 1): pesar(rejilla('punta_p', lambda u, v, k=k: V(((u - .5) * .040 * (1 + v) + k * .03 * v - .02, CR.y + CY + .018 + .03 * v, ZO + .03 - .13 * v)), 3, 8, 'rojo'), cabeza)
bigotes((.055, .035, .025), .050, 90); barba((.055, .035, .025), lambda p: .012, 5, .004); q = empuñar('r', 'madera', None, -.07, .075, .018); m = en('hand_r')
def sierra(u, v): d = .006 * abs((v * 22) % 1 - .5) * 2 if u > .9 else 0; return q @ V((mezcla(-.028, .036 - .012 * v, u) + d, 0, .07 + .40 * v))
o = rejilla('sierra', sierra, 6, 66, 'hoja'); grosor(o, .005); pesar(o, m); pesar(tubo('lomo', [q @ V((-.030, 0, z_)) for z_ in (.05, .25, .47)], .008, 'laton', False), m)
c = palma('l', .045); m = en('hand_l'); pesar(torno('frasco', [(0, -.060), (.038, -.058), (.042, -.020), (.034, .025), (.014, .045), (.014, .080), (0, .08)], 20, 'laca_v', Matrix.Translation(c)), m); tallo(Matrix.Translation(c), 'corcho', [(0, .074), (.011, .075), (.012, .10), (0, .10)], 'madera', 'l'); fin(1.2, True, .065, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
