# Viste al Guerrero Jaguar: yelmo de jaguar con plumas, piel moteada, rodela y macuahuitl. Todo es geometría propia.
from sastre import *
material('jaguar', 'pelo', (.30, .13, .030), (.55, .29, .085), rosetas=34); material('rojo', 'tela', (.20, .016, .010), (.38, .045, .025)); material('oro', 'metal', (.55, .30, .08), (.80, .52, .17))
material('turquesa', 'laca', (.010, .11, .095), (.020, .24, .19), franjas=('z', 60, (.74, .46, .12))); material('collar_t', 'laca', (.010, .11, .095), (.020, .24, .19), franjas=('r', 26, (.62, .13, .04)))
material('crema', 'laca', (.50, .42, .28), (.72, .63, .45)); material('verde', 'laca', (.010, .060, .028), (.020, .13, .055)); material('rojo_l', 'laca', (.24, .02, .01), (.42, .05, .025)); material('obsidiana', 'laca', (.004, .004, .006), (.02, .02, .026)); material('boca', 'laca', (.08, .01, .01), (.16, .025, .02))
ACABADO['piel'] = dict(valor=.62, sat=1.15)

# --- yelmo: la cabeza del jaguar por encima de la cara
concha('yelmo', 'jaguar', lambda g: ZO + (.060 if abs(g) < 48 else mezcla(.060, -.110, paso(48, 72, abs(g))) if abs(g) < 72 else -.110 - .05 * paso(110, 160, abs(g))), .030, .10, 96, 30)
EST = [(.02, .120, .080, .050), (-.05, .118, .078, .050), (-.095, .108, .064, .043), (-.135, .098, .050, .034), (-.170, .092, .043, .028), (-.190, .090, .030, .020), (-.196, .090, .006, .005)]
def morro(u, v):
    t = v * (len(EST) - 1); i = min(len(EST) - 2, int(t)); y, z, w, h = [mezcla(a, b, t - i) for a, b in zip(EST[i], EST[i + 1])]; a = 2 * math.pi * u
    return V((w * math.cos(a), y, ZO + z + h * (math.sin(a) if math.sin(a) > 0 else .55 * math.sin(a))))
pesar(rejilla('morro', morro, 32, 30, 'jaguar', True), cabeza)
esfera('nariz', V((0, -.198, ZO + .104)), .015, 'obsidiana', cabeza, (1.3, .7, .8))
pesar(tubo('encia', [V((.044 * math.sin(a), -.140 - .048 * math.cos(a), ZO + .076)) for a in [math.radians(-100 + 200 * i / 20) for i in range(21)]], .009, 'boca', False), cabeza)
for s in (1, -1):
    esfera('ojo', V((s * .044, -.112, ZO + .142)), .012, 'oro', cabeza); esfera('pupila', V((s * .047, -.122, ZO + .143)), .006, 'obsidiana', cabeza)
    cupula('oreja', V((s * .078, .010, ZO + .165)), V((s * .5, -.2, 1)), (.030, .018, .040), 1.6, 'jaguar', cabeza)
    pesar(torno('orejera', [(0, .016), (.018, .014), (.026, .008), (.034, .010), (.036, 0)], 18, 'oro', Matrix.Translation(V((s * (CX + .046), CR.y - .030, ZO - .050))) @ V((s, -.25, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), cabeza)
    for x, y, L, r in ((.031, -.172, .052, .0085), (.020, -.185, .020, .005), (.040, -.150, .020, .005), (.043, -.128, .018, .005)):
        pesar(torno('colmillo', [(r, 0), (r * .8, .4 * L), (0, L)], 8, 'crema', Matrix.Translation(V((s * x, y, ZO + .076))) @ V((0, .12, -1)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), cabeza)
    pesar(torno('colmillo_b', [(.010, 0), (.008, .025), (0, .058)], 8, 'crema', Matrix.Translation(V((s * .066, CR.y - CY + .004, ZO - .115))) @ V((0, -.25, 1)).to_track_quat('Z', 'Y').to_matrix().to_4x4()), cabeza)
# --- abanico de plumas
def plumas(nombre, n, color, L, fase, ancho, y):
    r = []
    for i in range(n):
        a = math.radians(-78 + 156 * (i + fase) / n)
        for k in range(3): r.append((V((math.sin(a) * .07, y + .004 * k, CR.z + CZ * .35 + math.cos(a) * .075)), V((math.sin(a) + .03 * (k - 1), .42, math.cos(a) + .03 * (k - 1))), L * (1 - .25 * abs(math.sin(a)))))
    pesar(mechones(nombre, r, color, ancho, .02, .15), cabeza)
plumas('plumas1', 17, (.42, .030, .014), .40, .5, .019, .060); plumas('plumas2', 16, (.012, .16, .055), .31, .9, .018, .050); plumas('plumas3', 17, (.55, .36, .10), .21, .5, .016, .040)

# --- cuerpo
collar('collar', 'collar_t', .072, .150, .014, ribete='oro', anillos=('oro', 'verde', 'verde', 'rojo_l', 'oro', 'verde', 'verde', 'crema'))
capa([arbol], lambda a: talle(a, ZC) + .02, ZH - 1.53, .98, .015, 'jaguar')
r = []
g, w = collar('piel', 'jaguar', .125, .205, .020)
for i in range(420):
    p = g(random.random(), 1); r.append((p, V((p.x, p.y, 0)).normalized() * .6 + V((0, 0, -1)), .04))
pesar(mechones('piel', r, (.60, .50, .36), .007), w)
faldon('faldellin', 'jaguar', ZT - .03, ZR + .13, .075, 12, .012, .012)
colgante('panel', 'rojo', 0, 20, ZT - .03, ZR + .01, 1, .032, 'oro', .080); colgante('panel_t', 'turquesa', 0, 9, ZT - .05, ZR + .06, 1, .038, None, .080); colgante('panel_a', 'rojo', 180, 20, ZT - .03, ZR + .08, 1, .030, 'oro', .070)
banda('cinto', 'rojo', ZT + .015, ZT - .050, .028, .010, 'oro')
for l in 'lr':
    aro('brazalete', l, 'upperarm', 'lowerarm', .48, .70, .006, 'turquesa', 'oro'); aro('muneca', l, 'lowerarm', 'hand', .40, .95, .008, 'turquesa', 'oro')
    aro('espinillera', l, 'calf', 'foot', .28, .92, .010, 'jaguar', 'oro'); sandalia(l)

# --- rodela de plumas y macuahuitl
q = eje_escudo(); ant = lambda p: {'lowerarm_l': 1}; prof = lambda r: .05 * (1 - (r / .33) ** 2)
for i, (r0, r1, m) in enumerate([(0, .055, 'oro'), (.055, .115, 'verde'), (.115, .135, 'oro'), (.135, .215, 'rojo_l'), (.215, .235, 'crema'), (.235, .300, 'verde')]):
    pesar(torno(f'rodela{i}', [(r, prof(r) + (.004 if m == 'oro' else 0)) for r in [mezcla(r0, r1, k / 4) for k in range(5)]], 56, m, q), ant)
pesar(torno('rodela_aro', [(.296, prof(.3) - .002), (.300, prof(.3) + .010), (.320, .012), (.330, 0), (.318, -.010), (.296, -.004)], 56, 'oro', q), ant)
d = torno('rodela_dorso', [(r, prof(r) - .012) for r in (0, .1, .2, .3)], 56, 'cuero', q); d.data.flip_normals(); pesar(d, ant)
for i in range(8):
    a = math.pi * i / 4; pesar(rejilla('rayo', lambda u, v, a=a: q @ V(((.140 + .070 * v) * math.cos(a) - (u - .5) * .040 * (1 - v) * math.sin(a), (.140 + .070 * v) * math.sin(a) + (u - .5) * .040 * (1 - v) * math.cos(a), prof(.17) + .010)), 2, 3, 'crema'), ant)
r = [(q @ V((.32 * math.cos(a), .32 * math.sin(a), 0)), q.to_3x3() @ V((math.cos(a), math.sin(a), -.1)), .10) for a in [2 * math.pi * i / 90 for i in range(90)]]
pesar(mechones('fleco1', r[::2], (.42, .035, .015), .013, 0), ant); pesar(mechones('fleco2', r[1::2], (.02, .20, .10), .012, 0), ant)
q = agarre('r'); mano = lambda p: {'hand_r': 1}
tallo(q, 'mango', [(0, -.13), (.020, -.125), (.015, -.10), (.016, .10), (0, .11)], 'cuero', 'r')
bloque('pala', 'madera', q @ Matrix.Translation((0, 0, .40)), (.090, .030, .62), mano, .010)
for x in (1, -1):
    for i in range(8): bloque('filo', 'obsidiana', q @ Matrix.Translation((x * .054, 0, .145 + .073 * i)) @ Matrix.Rotation(.10 * x, 4, 'Y'), (.044, .010, .064), mano, .004)
for z in (.13, .40, .67): bloque('grabado', 'oro', q @ Matrix.Translation((0, 0, z)), (.060, .036, .018), mano, .003)

quitar(cuerpo, lambda p: ZR + .16 < p.z < ZC - .03 and abs(p.x) < .3 or p.z > ZO + .10)
terminar(); ver_prueba()
