# Viste a Hércules: la piel del león de Nemea sobre la cabeza y los hombros, faldellín de cuero, muñequeras y clava.
from ropero import *
LEON, CRIN = (.62, .38, .14), (.30, .14, .045); material('leon', 'pelo', (.36, .19, .06), (.66, .42, .17))
ACABADO['pelo'] = (.40, .26, .17); ACABADO['piel'] = dict(valor=.80, sat=1.15)
faldon('faldellin', 'cuero_c', ZT - .02, ZR + .16, .07, 12, .012, .012); escarcelas('cuero_c', 'cobre', (0, 40, -40, 85, -85, 180), 1, .20, .030, 17, .06)
banda('cinto_a', 'cuero_n', ZT + .035, ZT - .055, .026, .006, 'cobre'); medalla(cen(0, talle(0, ZT) + .036, ZT - .01), (0, -1, 0), .056, 'oro', tronco)
capote('leon', (), 1.02, .035); g, w_ = manto_piel(CRIN, .215, .075, 2300, (), 'leon', .020)
for l in 'lr':  # las garras cruzadas en el pecho
    s = 1 if l == 'l' else -1; P = [ante(arbol, s * mezcla(.13, .015, t), mezcla(ZH - .04, ZH - .17, t), .022) for t in [i / 10 for i in range(11)]]; pesar(tubo('pata', P, .03, 'leon', False, 8, [.034 - .010 * i / 10 for i in range(11)]), rigido)
    for k in (-1, 0, 1): pesar(tubo('una', [P[-1] + V((k * .013, -.018, -.006)), P[-1] + V((k * .015, -.026, -.034))], .006, 'marfil', False, 6, [.007, .001]), rigido)
concha('cabeza_leon', 'leon', lambda a: ZO + (.060 if abs(a) < 52 else mezcla(.060, -.10, paso(52, 78, abs(a)))), .034, .06)
EST = [(.02, .125, .085, .050), (-.06, .120, .080, .050), (-.105, .108, .062, .042), (-.150, .098, .050, .036), (-.185, .090, .040, .026), (-.198, .088, .008, .006)]
def morro(u, v):
    t = v * 5; i = min(4, int(t)); y, z, a_, h = [mezcla(a, b, t - i) for a, b in zip(EST[i], EST[i + 1])]; a = 2 * math.pi * u; return V((a_ * math.cos(a), y, ZO + z + h * (math.sin(a) if math.sin(a) > 0 else .5 * math.sin(a))))
pesar(rejilla('morro', morro, 28, 24, 'leon', True), cabeza); esfera('nariz', V((0, -.196, ZO + .104)), .017, 'obsidiana', cabeza, (1.3, .7, .8))
for s in (1, -1):
    esfera('ojo', V((s * .046, -.120, ZO + .148)), .011, 'oro', cabeza); cupula('oreja', V((s * .086, .012, ZO + .165)), V((s * .7, -.2, 1)), (.026, .016, .030), 1.6, 'leon', cabeza)
    pesar(tubo('colmillo', [V((s * .032, -.168, ZO + .078)), V((s * .031, -.170, ZO + .030))], .008, 'marfil', False, 6, [.009, .001]), cabeza)
r = []
for i in range(2300):
    a = random.uniform(.95, 2 * math.pi - .95); f = random.uniform(.45, 1.7); k = math.sin(f); r.append((V((k * (CX + .036) * math.sin(a), CR.y - k * (CY + .036) * math.cos(a), max(ZO - .06, CR.z + (CZ + .034) * math.cos(f)))), V((math.sin(a) * .8, -math.cos(a) * .8 + .2, -.35))))
pelaje('melena_l', r, CRIN, .085, cabeza, .0075, .02); barba((.10, .055, .03), lambda p: .030 + .35 * max(0, ZO - .085 - p.z), 5, .006)
brazales('cuero_c', 'cobre', .35); grebas('cuero_c', 'cobre', .30, .92, .011, False)
q = agarre('r'); m = en('hand_r'); pesar(torno('clava', [(0, -.16), (.026, -.155), (.018, -.12), (.020, .05), (.034, .30), (.056, .55), (.066, .70), (.052, .80), (0, .83)], 16, 'madera', q), m)
for i in range(16): a = i * 2.4; z = .34 + .028 * i; esfera('nudo', q @ V((.050 * math.cos(a) * (.7 + .5 * (z - .3)), .050 * math.sin(a) * (.7 + .5 * (z - .3)), z)), .019, 'madera', m)
fin(-1, torso=False)
