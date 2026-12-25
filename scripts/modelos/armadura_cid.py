# Viste al Cid: cota de malla larga, sobreveste blanca y granate, yelmo con nasal, barba atada, escudo de cometa y Tizona.
from ropero import *
prenda('cota', 'malla', .12, ZN + .01, .008, 1.95, (.064, .045), 4); faldon('loriga', 'malla', ZT, ZR + .02, .070, 14, .008, .012); faldon('sobreveste', 'granate', ZT - .01, ZR - .02, .085, 14, .016, .022, (0, 12)); prenda('sayo', 'granate', ZT - .03, ZN - .04, .018, -.02, (.095, .11), 10, None, 'oro')
sup = superficie('sayo')[0]; lazo_cinto('cuero_c', 'oro', 0, .036, .036); correa('cuero_c', sup, .13, ZH - .02, -.13, ZT + .03, .050); capote('blanco', ('sayo',), 1.03, .05); broches('oro', .12, -.03, .028, sup)
for l in 'lr': aro('greba', l, 'calf', 'foot', .10, .96, .014, 'placa', 'laton'); escarpe(l, 'malla', 0); aro('brazal', l, 'lowerarm', 'hand', .30, .95, .014, 'cuero_c', 'laton')
concha('almofar', 'malla', lambda g: ZO + (.050 if abs(g) < 42 else mezcla(.050, -.155, paso(42, 60, abs(g)))), .012, .02); casco('placa', .044, .030, .020, 80, .026, 'laton', nombre='yelmo')
pesar(torno('punta_y', [(.050, -.012), (.022, .016), (0, .046)], 16, 'placa', Matrix.Translation(V((0, CR.y, CR.z + CZ + .020)))), cabeza); bloque('nasal', 'placa', mira(V((0, CR.y - CY - .030, ZO + .012)), (0, -1, 0)), (.022, .085, .008), cabeza, .003)
barba((.16, .085, .045), lambda p: .050 + 1.1 * max(0, ZO - .080 - p.z) + .07 * math.exp(-(p.x / .03) ** 2), 5, .008)
espada('r', .92, .030, 0, ('oro', .19), 'cuero_c', 'oro'); adarga('laca_r', 'oro', .26, .95, lambda x, y: abs(x) < .10 and .06 < y < .80 or abs(y - .32) < .045 and abs(x) < .75 or abs(math.hypot(x * .9, (y - .32) * 3) - .42) < .06, 'oro', True, .07, 'oro')
fin(1.9, True)
