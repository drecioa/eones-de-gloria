# Viste a don Quijote: armadura vieja y abollada, bacía de barbero, barba de chivo blanca, lanza larga y adarga.
from ropero import *
material('chapa', 'metal', (.13, .115, .095), (.36, .33, .28)); CANA = (.46, .44, .40)
coleto('pardo', 'ocre', True, 'cuero_c'); prenda('peto', 'chapa', ZT - .03, ZN - .025, .030, -.04, (.084, .095), 14, lambda c, n: .010 * math.exp(-(c.x / .04) ** 2) * (c.y < 0) - .010 * math.exp(-((c.x - .07) ** 2 + (c.z - ZH + .20) ** 2) / .0012), 'laton'); sup = superficie('peto')[0]; escarcelas('chapa', 'laton', (36, -36), 3, .20, .056, 26, .045); lazo_cinto('cuero_c', 'laton', 0, .052, .030)
for l in 'lr': hombrera('hombrera', 'chapa', l, 1.15, .15, 3, .042, 'laton', .012); aro('brazal', l, 'lowerarm', 'hand', .14, .92, .018, 'chapa', 'laton'); aro('codal', l, 'upperarm', 'lowerarm', .80, .98, .030, 'chapa', 'laton')
grebas('chapa', 'laton', .06, .92, .016, True, 'chapa'); capote('pardo', ('peto',), .84, .04); gorguera('blanco', .098, -.004, .010)
b = [(0, .062), (.050, .058), (.086, .034), (.100, .0), (.118, -.012), (.150, -.018), (.152, -.012), (.120, -.004)]; pesar(torno('bacia', b, 40, 'laton', mira(V((0, CR.y, ZO + .098)), (0, .10, 1))), cabeza); pesar(tubo('bacia_r', [V((.151 * math.sin(a), CR.y - .151 * math.cos(a) , ZO + .083 + .015 * math.cos(a))) for a in [2 * math.pi * i / 48 for i in range(48)]], .005, 'laton'), cabeza)
quitar(bpy.data.objects['Hair'], lambda p: p.z > ZO + .075); bigotes(CANA, .070, 70, -.55); perilla(CANA, .13, 130); barba(CANA, lambda p: .010, 2, .0045)
lanza('r', 1.25, .85, (.24, .030), 'hierro', 'madera', 'hierro'); q = agarre('r'); tallo(q, 'gocete', [(.014, .10), (.060, .13), (.070, .15), (.030, .22), (.014, .26)], 'hierro', 'r', 24)
rodela(.30, 'cuero_c', 'chapa', 'chapa', .05); fin(1.9, True, craneo_=.085)
