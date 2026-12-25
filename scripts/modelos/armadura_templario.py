# Viste al Templario: gran yelmo con cruz, túnica blanca con la cruz roja, malla, capa blanca, escudo y mandoble.
from ropero import *
CR_ = lambda x, z, zc, r: math.hypot(x, z - zc) < r and (abs(x) < .018 + .35 * abs(z - zc) ** 1.3 * 2 or abs(z - zc) < .018 + .35 * abs(x) ** 1.3 * 2)
prenda('cota', 'malla', .10, ZN + .01, .008, 1.97, (.064, .045), 4); o = prenda('sayo', 'blanco', ZT - .03, ZN - .03, .018, .20, (.090, .10), 10); teñir(o, 'rojo', lambda p: p.y < 0 and CR_(p.x, p.z, ZH - .16, .095)); o = faldon('tabardo', 'blanco', ZT, ZR - .16, .085, 14, .016, .018, (0, 9))
lazo_cinto('cuero_c', 'hierro', 0, .036, .032); sup = superficie('sayo')[0]; capote('blanco', ('sayo',), 1.06, .05); teñir(bpy.data.objects['capa'], 'rojo', lambda p: CR_(p.x, p.z, ZH - .42, .17)); broches('hierro', .115, -.03, .026, sup)
for l in 'lr': aro('greba', l, 'calf', 'foot', .06, .97, .014, 'placa'); escarpe(l, 'placa'); aro('guante', l, 'lowerarm', 'hand', .45, 1.0, .016, 'cuero_c', None, .020); cupula('rodillera_' + l, H['calf_' + l] + V((0, -.020, 0)), V((0, -1, 0)), (.058, .068, .052), 1.4, 'placa', rodilla(l))
def yelmo(u, v):  # cilindro que se ensancha a media altura y baja en punta por delante
    a = 2 * math.pi * u; z = mezcla(ZO + .150, ZO - .165 - .020 * math.cos(a), v); r = .030 + .008 * math.sin(math.pi * v); return V(((CX + r) * math.sin(a), CR.y - (CY + r + .010 * max(0, math.cos(a)) ** 6) * math.cos(a), z))
o = rejilla('yelmo', yelmo, 64, 20, 'placa', True); inv = lambda p: abs(p.z - ZO - .012) < .0085 and p.y < CR.y - .04 and abs(p.x) > .010; teñir(o, 'obsidiana', inv); grosor(o, .004); pesar(o, cabeza)
pesar(torno('tapa', [(0, .010), (CX * .9, .006), (CX + .026, -.004)], 32, 'placa', Matrix.Translation(V((0, CR.y, ZO + .152))) @ Matrix.Diagonal((1, (CY + .03) / (CX + .03), 1, 1))), cabeza)
cara_ = lambda x, z: V((x, CR.y - (CY + .046) * math.sqrt(max(0, 1 - (x / (CX + .036)) ** 2)) - .003, z))
pesar(tubo('cruz_v', [cara_(0, ZO + .145 - .30 * t) for t in [i / 10 for i in range(11)]], .008, 'laton', False, 6), cabeza); pesar(tubo('cruz_h', [cara_(-.09 + .18 * t, ZO + .034) for t in [i / 12 for i in range(13)]], .008, 'laton', False, 6), cabeza)
for s in (1, -1):
    for i in range(6): esfera('respiro', cara_(s * (.024 + .018 * (i % 3)), ZO - .050 - .022 * (i // 3)), .0045, 'obsidiana', cabeza, (1, .4, 1))
espada('r', 1.0, .030, 0, ('hierro', .22), 'cuero_c', 'laton', de=-.12); adarga('marfil', 'hierro', .25, .82, lambda x, y: abs(x) < .15 and y > .06 or abs(y - .34) < .075, 'laca_r')
fin(1.9, True, tapa=lambda p: p.z > ZO - .02 and p.y > CR.y - .03 or p.z > ZO + .03, extras=('Eyes', 'Eyelashes'))
