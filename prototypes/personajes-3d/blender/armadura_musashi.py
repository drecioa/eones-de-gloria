# Viste a Musashi: quimono gastado azul y gris, hakama, pelo recogido y revuelto, barba rala y dos espadas.
from ropero import *
P = (.030, .024, .022); ACABADO['piel'] = dict(valor=.80)
prenda('juban', 'lino', ZC, ZN + .010, .008, .60, (.074, .055), 6); prenda('quimono', 'marino', ZC, ZN - .005, .018, 1.10, (.082, .085), 8); sup = superficie('quimono')[0]; solapas('negro', sup, ZT + .02, .013, .088); mangas('marino', -.30, .070, None, .034, .40)
faldon('hakama', 'gris', ZT + .01, .13, .135, 16, .022, .018); banda('obi', 'negro', ZT + .050, ZT - .025, .032, .008); colgante('parche', 'pardo', 40, 7, ZR + .02, ZR - .16, 1, .150, None, .01); prenda('calzas', 'negro', .06, ZR, .008)
for l in 'lr': sandalia(l); aro('kote', l, 'lowerarm', 'hand', .45, .95, .008, 'negro')
capote('negro', ('quimono',), .84, .04)
pesar(tubo('vaina1', [cen(math.radians(66), talle(1.1, ZT) + .06, ZT + .04).lerp(cen(math.radians(128), .60, ZT - .16), i / 12) + V((0, 0, .03 * math.sin(math.pi * i / 12))) for i in range(13)], .018, 'laca_n', False, 10), en('pelvis')); pesar(tubo('vaina2', [cen(math.radians(56), talle(1, ZT) + .07, ZT + .07).lerp(cen(math.radians(120), .44, ZT - .02), i / 12) for i in range(13)], .016, 'laca_r', False, 10), en('pelvis'))
r = []
for i in range(1700):
    a = random.uniform(0, 2 * math.pi); f = random.uniform(.05, 1.5); g = math.degrees(a) % 360
    if (g < 48 or g > 312) and f > 1.05: continue
    k = math.sin(f); r.append((V((k * (CX + .003) * math.sin(a), CR.y - k * (CY + .003) * math.cos(a), max(ZO - .02, CR.z + (CZ + .002) * math.cos(f)))), V((-math.sin(a) * k * .3, math.cos(a) * k + .55, .75 - .7 * k))))
pelaje('pelo', r, P, .060, cabeza, .006, .006, .5); concha('casquete', 'pelo_n', lambda g: ZO + (.062 if abs(g) < 45 else mezcla(.062, -.050, paso(45, 75, abs(g)))), .002); moño('pelo_n', .018, .045, .030, None, 'rojo')
pelaje('coleta', [(V((random.uniform(-.012, .012), CR.y + .055, CR.z + CZ + .025)), V((random.uniform(-.4, .4), .7, random.uniform(.0, .8)))) for _ in range(160)], P, .13, cabeza, .006, .05); bigotes(P, .030, 40, -.6); barba(P, lambda p: .016 + .10 * max(0, ZO - .095 - p.z), 2, .0045)
espada('r', .84, .0165, -.045, None, 'negro', None, disco='oro', de=-.17, forma=lambda v: 1 if v < .94 else ((1 - v) / .06) ** .7); espada('l', .58, .0155, -.030, None, 'negro', None, disco='oro', de=-.11, forma=lambda v: 1 if v < .93 else ((1 - v) / .07) ** .7); fin(1.0, tapa=lambda p: .15 < p.z < ZC and abs(p.x) < .3, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
