# Viste a Cú Chulainn: pelo de punta, pintura azul de guerra, torque, capa roja, falda de cuero y la Gáe Bulg.
from ropero import *
faldon('falda', 'granate', ZT, ZR + .08, .070, 16, .014, .012); escarcelas('cuero_c', 'oro', (30, -30, 85, -85, 180), 2, .18, .030, 22, .060); lazo_cinto('cuero_n', 'oro', 0, .044, .044); correa('cuero_c', arbol, .13, ZH, -.13, ZT + .03, .050); correa('cuero_c', arbol, -.13, ZH, .13, ZT + .03, .050); medalla(ante(arbol, 0, ZH - .175, .020), (0, -1, 0), .034, 'oro', rigido, 'laca_a'); capote('rojo', (), 1.0, .05); broches('oro', .125, -.02, .032, None, 'laca_r')
pesar(tubo('torque', [V((.080 * math.sin(a), -.012 - .076 * math.cos(a), ZN - .012 - .018 * math.cos(a))) for a in [mezcla(.35, 2 * math.pi - .35, i / 30) for i in range(31)]], .012, 'oro', False, 8), en('neck_01', 'spine_03'))
for l in 'lr': hombrera('hombrera', 'cuero_c', l, 1.0, .10, 2, .024, 'oro')
brazales('cuero_c', 'oro', .30); pulseras('oro'); botas('cuero_c', .40, 'oro')
AZ = 'laca_a'  # pintura de guerra: finas tiras pegadas a la piel
def pinta(P, r): pesar(tubo('pintura', P, r, AZ, False, 5), pesos_cuerpo)
fr = lambda x, z: ante(arbol, x, z, .0004)
for s in (1, -1):
    pinta([fr(s * (.026 + .012 * t), ZO - .022 - .045 * t) for t in [i / 6 for i in range(7)]], .0045); pinta([fr(s * (.044 + .008 * t), ZO - .020 - .030 * t) for t in [i / 6 for i in range(7)]], .0035)
    for k in range(2): pinta([fr(s * (.060 + (.050 - .020 * k) * math.cos(a) * (1 - a / 14)), ZH - .13 + (.050 - .020 * k) * math.sin(a) * (1 - a / 14)) for a in [i / 4 for i in range(26)]], .0040)
    pinta([fr(s * (.030 + .030 * math.sin(t * 7)), ZT + .19 - .15 * t) for t in [i / 14 for i in range(15)]], .0040)
r = []
for i in range(1500): a, b = random.uniform(0, 6.28), random.uniform(-.1, 1.5); n = V((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))); p = V((n.x * (CX + .004), CR.y + n.y * (CY + .004), CR.z + n.z * (CZ + .004))); r += [(p, n + V((0, .45, .75)))] if p.z > ZO + (.055 if n.y < -.3 else -.05) else []
concha('casquete', 'pelo_n', lambda g: ZO + (.066 if abs(g) < 54 else mezcla(.066, -.085, paso(54, 82, abs(g)))), .006); pelaje('puas', r, (.030, .022, .020), .125, cabeza, .013, -.004, .25)
q = lanza('r', .98, .98, (.36, .034), 'hierro', 'cuero_n', 'laca_r'); m = en('hand_r')
for i in range(5):
    for s in (1, -1): z_ = 1.02 + .055 * i; pesar(tubo('barba_g', [q @ V((s * x, 0, z_ - z0)) for x, z0 in ((.012, 0), (.040, .020), (.058, .052))], .007, 'laca_r', False, 6, [.010, .007, .001]), m)
fin(.1, torso=False, extras=('Eyes', 'Eyebrows', 'Eyelashes'))
