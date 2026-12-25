# Viste a Constantino: coraza de oro, capa púrpura, diadema de perlas y el lábaro con el crismón.
from ropero import *
ACABADO['pelo'] = (.55, .42, .32)
prenda('tunica', 'blanco', ZC, ZN - .02, .008, .60, (.080, .08), 7, None, 'oro'); faldon('falda', 'morado', ZT, ZR + .08, .070, 18, .014, .012); musculada('oro', 'laton'); sup = superficie('coraza')[0]; pteruges('morado', 'oro', .18, .036, 'oro'); lazo_cinto('morado', 'oro', 0, .042); capote('morado', ('coraza',), 1.05, .05); broches('oro', .12, -.02, .034, sup, 'laca_a'); brazales('oro', 'laton'); grebas('oro', 'laton', rodilleras=False)
def crismon(c, q, r, mat, peso, d):
    for a in (math.pi / 4, -math.pi / 4, 0): pesar(tubo('crismon', [q @ V((r * t * math.sin(a), r * t * math.cos(a), 0)) for t in (-1, 0, 1)], d, mat, False, 6), peso)
    pesar(tubo('crismon', [q @ V((r * .30 * math.sin(a) + .0, r * (.70 + .28 * math.cos(a)), 0)) for a in [math.pi * i / 10 for i in range(11)]], d, mat, False, 6), peso)
qp = Matrix.Translation(ante(sup, 0, ZH - .13, .012)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); crismon(0, qp, .050, 'laton', rigido, .006)
cinta('diadema', 'morado', ZO + .068, .022, .014, 'oro')
for i in range(22): a = 2 * math.pi * i / 22; esfera('perla', V(((CX + .020) * math.sin(a), CR.y - (CY + .020) * math.cos(a), ZO + .079)), .007, 'marfil', cabeza)
medalla(V((0, CR.y - CY - .024, ZO + .080)), (0, -1, 0), .020, 'oro', cabeza, 'laca_a')
q = lanza('r', 1.0, .95, (.20, .026), anillas='oro'); m = en('hand_r'); pesar(tubo('travesaño', [q @ V((x, 0, .88)) for x in (-.17, 0, .17)], .010, 'oro', False, 8), m); o = rejilla('labaro', lambda u, v: q @ V(((u - .5) * .32, .010 + .010 * math.sin(u * 9 + v * 3), .875 - .34 * v)), 14, 14, 'morado'); grosor(o, .005); pesar(o, m)
for cara in (1, -1): crismon(0, q @ Matrix.Translation((0, .010 + .014 * cara, .71)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), .10, 'oro', m, .007)
pelaje('fleco_l', [(q @ V(((random.random() - .5) * .32, .010, .54)), q.to_3x3() @ V((0, 0, -1))) for _ in range(160)], (.70, .46, .15), .040, m, .006, 0); fin(.4)
