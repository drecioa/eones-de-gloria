# Viste a Rostam: yelmo con cabeza de leopardo blanco, zamarra de tigre, capa roja, gran barba y maza de cabeza de toro.
from ropero import *
TIGRE = (.42, .19, .05); BLANCA = (.62, .59, .53); material('tigre', 'tela', (.30, .13, .030), (.56, .29, .080), franjas=('z', 17, (.030, .018, .012))); ACABADO['piel'] = dict(valor=.85)
prenda('cota', 'malla', .10, ZN + .01, .009, 1.95, (.066, .05), 5); faldon('falda', 'rojo', ZT, ZR + .02, .090, 16, .016, .016); prenda('zamarra', 'tigre', ZT - .06, ZN - .035, .026, -.02, (.10, .13), 8, None, 'oro'); sup = superficie('zamarra')[0]; faldon('zamarra_f', 'tigre', ZT - .03, ZR + .18, .085, 10, .008, .030, (0, 12))
lazo_cinto('cuero_n', 'oro', 0, .054, .048)
for l in 'lr': hombrera('hombrera', 'placa', l, 1.3, .20, 3, .046, 'oro')
brazales('placa', 'oro'); grebas('placa', 'oro', pie='cuero_c'); capote('rojo', ('zamarra',), 1.05, .06); manto_piel(BLANCA, .210, .070, 2000, [sup], 'lino')
casco('placa', .044, .010, -.05, 74, .024, 'oro'); r = []  # la cabeza del leopardo sobre el yelmo
C = V((0, CR.y - .010, ZO + .125)); esfera('leopardo', C, .1, 'lino', cabeza, (1.12, 1.30, .85)); esfera('morro', C + V((0, -.135, -.010)), .052, 'lino', cabeza, (1.05, 1, .72)); esfera('trufa', C + V((0, -.186, .008)), .015, 'laca_n', cabeza, (1.2, .8, .8))
for s in (1, -1):
    esfera('ojo_l', C + V((s * .046, -.108, .036)), .013, 'luz', cabeza); cupula('oreja_l', C + V((s * .078, .020, .062)), V((s * .5, -.3, 1)), (.032, .018, .042), 1.5, 'lino', cabeza)
    pesar(tubo('colmillo', [C + V((s * .030, -.160, -.028)), C + V((s * .031, -.166, -.050)), C + V((s * .030, -.160, -.076))], .007, 'marfil', False, 7, [.009, .007, .001]), cabeza)
for i in range(1300):
    a, b = random.uniform(0, 6.28), random.uniform(-.25, 1.45); n = V((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))); p = C + V((n.x * .112, n.y * .130, n.z * .085))
    if n.y > -.80: r.append((p, n * .5 + V((0, 1, -.15))))
pelaje('piel_l', r, BLANCA, .030, cabeza, .006, 0); pelaje('motas_l', [(p + d.normalized() * .006, d) for p, d in random.sample(r, 110)], (.03, .025, .022), .022, cabeza, .012, 0)
barba((.055, .032, .020), lambda p: .060 + 1.3 * max(0, ZO - .080 - p.z) + .12 * math.exp(-(p.x / .04) ** 2) * (p.z < ZO - .09), 5, .009); bigotes((.055, .032, .020), .055, 70)
q = agarre('r'); m = en('hand_r'); tallo(q, 'mango', [(0, -.22), (.020, -.215), (.016, 0), (.018, .52), (0, .52)], 'madera', 'r'); esfera('toro', q @ V((0, 0, .60)), .070, 'bronce_o', m, (1, 1, 1.15)); esfera('toro_m', q @ V((0, -.075, .585)), .042, 'bronce_o', m, (1, 1.1, .85)); tallo(q, 'anilla', [(.018, .46), (.028, .47), (.028, .52), (.018, .53)], 'oro', 'r')
for s in (1, -1): pesar(tubo('cuerno_t', [q @ V((s * (.055 + .10 * math.sin(t * 1.5)), -.02, .63 + .11 * t * t)) for t in [i / 10 for i in range(11)]], .012, 'marfil', False, 8, [.016 * (1 - i / 10) + .002 for i in range(11)]), m); esfera('ojo_t', q @ V((s * .036, -.062, .625)), .010, 'laca_r', m)
fin(1.9, True, .055, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
