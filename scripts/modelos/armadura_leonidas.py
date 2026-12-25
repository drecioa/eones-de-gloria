# Viste a Leónidas: casco corintio con cresta roja de lado a lado, coraza de bronce, capa carmesí, lanza y escudo con la lambda.
from ropero import *
ACABADO['pelo'] = (.32, .22, .15); ACABADO['piel'] = dict(valor=.78)
faldon('falda', 'rojo', ZT, ZR + .13, .07, 18, .014, .012); musculada('cobre', 'laton'); pteruges('cuero_c', 'laton', .21, .036, None); lazo_cinto('cuero_n', 'laton'); capote('rojo', ('coraza',), 1.05, .05); broches('laton', .12, -.02, .030, superficie('coraza')[0])
brazales('cobre', 'laton'); grebas('cobre', 'laton')
casco('cobre', .024, -.115, -.120, 24, .022, 'laton'); pesar(tubo('nasal', [V((0, CR.y - CY - .024 - .004 * t, ZO + .040 - .070 * t)) for t in [i / 6 for i in range(7)]], .010, 'cobre', False, 8, [.013, .012, .010, .009, .009, .010, .008]), cabeza); penacho((.42, .022, .018), .135, .024, -70, 70, 'laton', True, 2000)
barba((.09, .05, .03), lambda p: .040 + .7 * max(0, ZO - .085 - p.z), 5, .007)
lanza('r', 1.02, .98, (.32, .036)); rodela(.44, 'cobre', 'laton', None, .095, lambda x, y: abs(abs(x) - (.50 - y) * .47) < .085 and -.50 < y < .52, 'laca_r')
fin(.1, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
