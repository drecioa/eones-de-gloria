# El Simurgh, el ave sabia de las miniaturas persas: cabeza dorada con penacho, cuello turquesa, pecho de fuego, alas de tres colores y una cola de plumas larguísimas con ocelos.
# Lo mueve aeronave.ts con el aleteo de aleteo.py. Avanza hacia -y, en metros. Rostam monta en la base del cuello: «puesto» está donde sus pies tocarían el suelo si montara a Rocinante.
from taller import OBRA
import bpy, bmesh, json, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(21)
from caballo import *
def tono(n, osc, cla): material(n, 'pelo', osc, cla, rugosidad=.50, hueco=[x * .7 for x in osc])  # bajo el ala se ve lo que otra pluma tapa por arriba: que no salga negro
tono('p_oro', (.42, .20, .030), (.84, .52, .12)); tono('p_fuego', (.40, .080, .012), (.80, .27, .040)); tono('p_rojo', (.19, .012, .014), (.46, .040, .030)); tono('p_turq', (.008, .110, .120), (.030, .36, .35)); tono('p_lapis', (.010, .028, .110), (.030, .095, .33)); tono('p_crema', (.50, .39, .22), (.84, .73, .50)); tono('p_verde', (.016, .10, .040), (.075, .30, .10))
material('pico', 'laca', (.20, .10, .025), (.62, .38, .10), rugosidad=.38); material('garra', 'cuero', (.30, .15, .035), (.62, .36, .10)); material('una', 'laca', (.018, .014, .012), (.075, .058, .048)); material('ojo_s', 'laca', (.005, .004, .003), (.030, .018, .008))
material('oro_c', 'metal', (.45, .25, .05), (.84, .56, .17)); material('esmalte', 'laca', (.008, .030, .12), (.020, .075, .30)); material('manta_s', 'tela', (.16, .010, .014), (.36, .028, .030)); material('cuero_s', 'cuero', (.050, .021, .010), (.150, .064, .030))

# --- huesos y a qué tramo sigue cada punto
H = dict(cuerpo=((0, .10, 0), None), cuello1=((0, -.78, .12), 'cuerpo'), cuello2=((0, -1.12, .46), 'cuello1'), cabeza=((0, -1.30, .92), 'cuello2'), cola1=((0, 1.05, .02), 'cuerpo'), cola2=((0, 1.75, -.02), 'cola1'), cola3=((0, 2.55, -.06), 'cola2'), cola4=((0, 3.35, -.10), 'cola3'), puesto=((0, -.62, -1.045), 'cuerpo'))
HOM, CODO, MUNE, PUNTA = V((.34, -.42, .22)), V((1.15, -.30, .34)), V((1.95, -.72, .36)), V((2.70, -.62, .32))
for l, s in (('l', 1), ('r', -1)):
    for k, p, pa in (('ala1', HOM, 'cuerpo'), ('ala2', CODO, 'ala1_' + l), ('ala3', MUNE, 'ala2_' + l)): H[f'{k}_{l}'] = ((p.x * s, p.y, p.z), pa)
T = [('cuerpo', (0, -.55, 0), (0, .90, 0), .42), ('cuello1', (0, -.86, .20), (0, -1.08, .42), .20), ('cuello2', (0, -1.16, .52), (0, -1.27, .82), .14), ('cabeza', (0, -1.34, 1.0), (0, -1.52, .96), .13)]
sigue = musculos(T); w = lambda p: sigue(p, 's'); hu = lambda k: lambda p: {'s_' + k: 1}; cab, cue = hu('cabeza'), hu('cuerpo')

# --- el cuerpo que va debajo de las plumas
def ave(P):
    Q = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); B = lambda c, r: bola(Q, c, r); Z = lambda a, b, ra, rb: huso(Q, a, b, ra, rb)
    d = une(B((0, .15, 0), (.43, .95, .38)), B((0, -.45, -.03), (.42, .55, .42)), .12); d = une(d, B((0, .85, .02), (.22, .45, .17)), .15)
    d = une(d, Z((0, -.70, .08), (0, -1.06, .42), .30, .185), .14); d = une(d, Z((0, -1.06, .42), (0, -1.27, .86), .185, .125), .08)
    d = une(d, Z((.16, .30, -.24), (.20, .62, -.40), .17, .075), .10)  # muslos recogidos
    c = une(B((0, -1.36, .98), (.140, .185, .145)), B((0, -1.47, .945), (.095, .12, .095)), .05); c = une(c, Z((.060, -1.40, 1.055), (.095, -1.50, 1.020), .030, .018), .03)  # arco de la ceja
    return une(d, resta(c, B((.112, -1.445, .990), (.028, .032, .028)), .012), .07)
o = esculpir('cuerpo', ave, (-.60, -1.75, -.62), (.60, 1.45, 1.22), .022, 'p_fuego'); pesar(o, w); arbol, fuera, anillo = ceñir(o)
o.data.materials.append(MATS['p_oro']); o.data.materials.append(MATS['p_turq'])
for c in o.data.polygons: c.material_index = 1 if c.center.z > .84 and c.center.y < -1.1 else 2 if c.center.z > .30 and c.center.y < -.8 else 0
for s in (1, -1): pesar(torno('ojo', [(.034 * sen(pi * i / 8), -.034 * cos(pi * i / 8)) for i in range(9)], 14, 'p_oro', Matrix.Translation((s * .108, -1.447, .990))), cab); pesar(torno('pupila', [(.021 * sen(pi * i / 8), -.021 * cos(pi * i / 8)) for i in range(9)], 12, 'ojo_s', Matrix.Translation((s * .125, -1.451, .990))), cab); pesar(tubo('cerco', [V((s * (.128 - .014 * abs(sen(a))), -1.447 + .040 * cos(a), .990 + .036 * sen(a))) for a in [2 * pi * i / 18 for i in range(18)]], .008, 'pico', True, 6), cab)

# --- pico corvo de rapaz
def pico(u, v, alto):
    a = 2 * pi * u; e = V((0, -1.530 - .185 * sen(v * 1.75), .965 - .130 * v ** 2 * (1.15 if alto else .25) - (0 if alto else .055))); r = (1 - v) ** .55 * (1 if alto else .62) + .004
    return e + V((.078 * r * cos(a), .035 * sen(a) * v, .088 * r * sen(a) * (1 if alto or sen(a) < 0 else .4)))
for alto in (1, 0): pesar(rejilla('pico', lambda u, v: pico(u, v * (1 if alto else .78), alto), 18, 14, 'pico', True), cab)

# --- plumas. Cada una es una lámina con su caña en relieve; de la punta en adelante puede cambiar de color
def al_derecho(o, n):  # una lámina suelta no tiene dentro ni fuera: su cara buena es la que mira hacia n
    if sum(c.normal.dot(n) * c.area for c in o.data.polygons) < 0: o.data.flip_normals()
def pluma(b, d, n, L, W, mat, k, punta=None, corte=.74, cae=.10, nu=4, nv=6, filo=.68, tuerce=0):
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); la = d.cross(n)
    def f(u, v):
        t = 2 * u - 1; an = min(1, .42 + 2.4 * v) * (1 if v < filo else max(0, 1 - ((v - filo) / (1 - filo)) ** 2) ** .5); return b + d * L * (v + .05 * (1 - abs(t)) * v) + la * (t * W * max(an, .03) + tuerce * L * v * v) + n * (.16 * W * (1 - abs(t)) - cae * L * v * v)
    o = rejilla('pluma', f, nu, nv, mat); al_derecho(o, n)
    if punta:
        o.data.materials.append(MATS[punta])
        for c in o.data.polygons: c.material_index = int((c.center - b).dot(d) > corte * L)
    pesar(o, k); return o
# plumón del cuerpo: de la cola a la cabeza, para que las de delante tapen a las de detrás
def vestir(n, paso_):
    pts = []; me = o_cuerpo.data; caras = [c for c in me.polygons]; pesos = [c.area for c in caras]
    for c in random.choices(caras, pesos, k=9000):
        p = c.center.copy()
        if p.y < -1.50 or (abs(p.x) < .30 and -.88 < p.y < -.28 and p.z > .15): continue  # ni en la cara ni bajo la silla
        r = paso_(p)
        if all((p - q).length > r for q, _ in pts): pts.append((p, c.normal.copy()))
        if len(pts) >= n: break
    return sorted(pts, key=lambda x: -x[0].y)
o_cuerpo = o
def corriente(p):  # hacia dónde caen las plumas: hacia atrás, y por el cuello hacia abajo
    return V((0, .35, -1)) if p.z > .86 and p.y > -1.3 else V((0, 1, -.15)) if p.z > .86 else V((0, .62, -.80)) if p.y < -.86 and p.z > .10 else V((0, 1, -.45 * paso(-.3, -.9, p.y)))
for p, n in vestir(1050, lambda p: .034 if p.z > .84 else .050 if p.y < -.85 and p.z > .15 else .078):
    cabeza, cuello = p.z > .84, p.y < -.85 and p.z > .12; arriba = n.z > .25
    if cabeza: L, W, m, q = .085, .026, 'p_oro', 'p_fuego'
    elif cuello: L, W, m, q = .135, .042, 'p_turq', 'p_oro' if p.z < .42 else 'p_verde'
    elif arriba: L, W, m, q = .21, .070, 'p_lapis', 'p_turq'
    else: L, W, m, q = .19, .064, 'p_fuego' if p.y < .25 else 'p_rojo', 'p_oro'
    base = w(p); d = corriente(p); d = (d - n * d.dot(n)).normalized(); pluma(p - n * .004, d + n * .17, n, L * random.uniform(.9, 1.15), W, m, lambda _, b=base: b, q, .66, .12, 2, 4)

# --- alas: brazo, tres filas de coberteras por encima y por debajo, secundarias y primarias
for l, s in (('l', 1), ('r', -1)):
    E = lambda v, s=s: V((v.x * s, v.y, v.z)); UP = V((0, 0, 1)); hw = lambda i, l=l: hu(f'ala{i}_{l}')
    def wa(p, l=l, s=s): x = p.x * s; a, b = paso(CODO.x - .16, CODO.x + .16, x), paso(MUNE.x - .14, MUNE.x + .14, x); c = paso(.44, .24, x); return {'s_cuerpo': c, f's_ala1_{l}': (1 - a) * (1 - c), f's_ala2_{l}': a * (1 - b), f's_ala3_{l}': b}
    J = [HOM, HOM.lerp(CODO, .5) + V((0, -.07, 0)), CODO + V((0, -.06, 0)), CODO.lerp(MUNE, .5) + V((0, -.04, 0)), MUNE, PUNTA]
    def eje(t): x = min(4.999, t * 5); i = int(x); a, b, c, d = J[max(0, i - 1)], J[i], J[i + 1], J[min(5, i + 2)]; q = x - i; return (b * 2 + (c - a) * q + (a * 2 - b * 5 + c * 4 - d) * q * q + (b * 3 - a - c * 3 + d) * q ** 3) / 2
    pesar(tubo('brazo', [E(eje(i / 30)) for i in range(31)], .1, 'p_lapis', False, 10, [mezcla(.135, .030, (i / 30) ** .8) for i in range(31)]), wa)
    for f in range(6):  # el borde de ataque, vestido de plumas menudas que corren hacia la punta
        for i in range(38):
            t = mezcla(.02, .97, (i + .5 * (f % 2)) / 38); c = eje(t); d = (eje(t + .01) - eje(t - .01)).normalized(); a = mezcla(-1.15, 1.35, f / 5); g = mezcla(.135, .030, t ** .8); n = V((0, -cos(a), sen(a))); n = (n - d * n.dot(d)).normalized()
            pluma(E(c + n * g * .97), E(d + n * .10 + V((0, .25, 0))), E(n), mezcla(.17, .10, t), mezcla(.050, .026, t), 'p_lapis', (lambda b_: lambda _: b_)(wa(E(c))), 'p_turq', .66, .10, 2, 3)
    # primarias en abanico, secundarias hacia atrás y terciarias junto al cuerpo
    for i in range(10): t = i / 9; an = mezcla(.10, 1.42, t ** .9); b = MUNE.lerp(PUNTA, 1 - t) + V((0, .03, -.012 - .004 * i)); pluma(E(b), E(V((cos(an), sen(an), -.02))), UP, mezcla(1.45, 1.12, t) * (.90 if i == 0 else 1), .122, 'p_fuego', hw(3), 'p_rojo', .60, .05, 4, 11, .86, -.06 * s)
    for i in range(13): t = i / 12; b = MUNE.lerp(CODO, t) + V((0, .03, -.045 - .002 * i)); pluma(E(b), E(V((mezcla(.14, -.06, t), 1, -.03))), UP, mezcla(1.10, .98, t), .105, 'p_fuego', (lambda b_: lambda _: b_)(wa(E(b))), 'p_lapis', .72, .06, 4, 7, .80)
    for i in range(8): t = i / 7; b = CODO.lerp(HOM, t * .92) + V((0, .03, -.05 - .003 * i)); pluma(E(b), E(V((mezcla(-.06, -.16, t), 1, -.05))), UP, mezcla(.98, .80, t), .110, 'p_oro', (lambda b_: lambda _: b_)(wa(E(b))), 'p_turq', .70, .08, 4, 7, .78)
    for lado in (1, -1):
        for fila, (n, L, W, ys, z, m, q) in enumerate(((26, .60, .080, .075, .012, 'p_turq', 'p_oro'), (30, .40, .066, .040, .050, 'p_lapis', 'p_turq'), (34, .24, .052, -.005, .085, 'p_verde' if lado > 0 else 'p_crema', 'p_oro'), (36, .15, .042, -.055, .100, 'p_oro', 'p_crema'))):
            if lado < 0 and fila in (1, 3): continue
            for i in range(n):
                t = mezcla(.04, .985, i / (n - 1)); c = eje(t); gr = mezcla(1, .30, t ** .8); an = pi / 2 - 1.15 * paso(.74, 1, t) + .10 * (1 - t); b = c + V((0, ys * gr, lado * z * gr * 1.25)); d = V((cos(an) if t > .7 else -.10 * (1 - t), sen(an), -.10 * lado))
                pluma(E(b), E(d) + UP * lado * .05, UP * lado, L * mezcla(1, .74, t) * random.uniform(.94, 1.06), W, m, (lambda b_: lambda _: b_)(wa(E(b))), q if lado > 0 else None, .70, .07, 2, 4)

# --- cola: timoneras cortas en abanico y siete plumas largas que ondean, cada una con su ocelo
def wc(p): y = p.y; a, b, c = paso(1.55, 1.95, y), paso(2.35, 2.75, y), paso(3.15, 3.55, y); z = paso(.75, 1.15, y); return {'s_cuerpo': 1 - z, 's_cola1': z * (1 - a), 's_cola2': z * a * (1 - b), 's_cola3': z * a * b * (1 - c), 's_cola4': z * a * b * c}
for i in range(13): t = (i - 6) / 6; pluma(V((.10 * t, 1.00, .05 - .03 * abs(t))), V((.62 * t, 1, .02)), V((0, 0, 1)), 1.05 - .22 * abs(t), .105, 'p_rojo', wc, 'p_oro', .70, .06, 4, 6, .8)
for i in range(11): t = (i - 5) / 5; pluma(V((.11 * t, .84, .11 - .03 * abs(t))), V((.42 * t, 1, .05)), V((0, 0, 1)), .62, .085, 'p_turq', wc, 'p_oro', .66, .10, 4, 5)
for i, (x, L, m, q) in enumerate(((0, 3.35, 'p_turq', 'p_oro'), (.32, 3.05, 'p_fuego', 'p_oro'), (-.32, 3.05, 'p_fuego', 'p_oro'), (.66, 2.55, 'p_lapis', 'p_turq'), (-.66, 2.55, 'p_lapis', 'p_turq'), (1.0, 1.95, 'p_verde', 'p_oro'), (-1.0, 1.95, 'p_verde', 'p_oro'))):
    b = V((.06 * x, .98, .03 + .008 * i)); ca = lambda v, x=x, L=L, b=b: b + V((x * (.95 * v ** 1.25) + .10 * sen(v * 7 + x * 3) * v, L * v, .10 * sen(v * 5.2 + abs(x) * 2) * v - .06 * v))
    an = lambda v: .034 + .070 * sen(pi * min(1, v * 1.02)) ** .8 * (1 if v < .8 else 1 - .5 * (v - .8) / .2); la = lambda v, ca=ca: (ca(min(1, v + .01)) - ca(max(0, v - .01))).normalized().cross(V((0, 0, 1))).normalized()
    pesar(tubo('cana', [ca(v / 26) for v in range(27)], .01, 'p_crema', False, 5, [mezcla(.017, .006, v / 26) for v in range(27)]), wc)
    for k in range(30):  # barbas sueltas a los dos lados
        v = mezcla(.06, .93, k / 29); t_ = (ca(v + .01) - ca(v - .01)).normalized()
        for s in (1, -1): pluma(ca(v), t_ + la(v) * s * .62, V((0, 0, 1)), an(v) * 2.3, .036, m if k % 5 else q, wc, q, .74, .10, 2, 3)
    c = ca(.985); t_ = (ca(1) - ca(.95)).normalized()
    for r, z, mm in ((.185, .000, q), (.140, .014, 'p_fuego' if m != 'p_fuego' else 'p_turq'), (.092, .026, 'p_lapis'), (.045, .036, 'p_oro')):
        for lado in (1, -1): M = Matrix.Translation(c + V((0, 0, z * lado))) @ t_.to_track_quat('Y', 'Z').to_matrix().to_4x4(); pesar(rejilla('ocelo', lambda u, v: M @ V((r * .74 * v * cos(2 * pi * u), r * 1.12 * v * sen(2 * pi * u) + .10 * r * v, lado * .012 * (1 - v * v))), 18, 3, mm, True), wc); al_derecho(piezas[-1], V((0, 0, lado)))

# --- penacho, orejas de pluma y garras recogidas
for i in range(7):
    t = (i - 3) / 3; b = V((.045 * t, -1.30 + .02 * abs(t), 1.105)); P_ = [b + V((.11 * t * v, .30 * v + .16 * v * v, .36 * v - .30 * v * v)) * (1.15 - .25 * abs(t)) for v in [k / 10 for k in range(11)]]
    pesar(tubo('penacho', P_, .008, 'p_crema', False, 5, [mezcla(.010, .005, k / 10) for k in range(11)]), cab); d = P_[-1] - P_[-2]; pluma(P_[-1] - d * .4, d, V((1, 0, .5 * t)), .20, .055, 'p_turq' if i % 2 else 'p_fuego', cab, 'p_oro', .6, .1)
for s in (1, -1):
    for i in range(6): pluma(V((s * .105, -1.36 + .025 * i, 1.03 - .018 * i)), V((s * .55, .9, .55 - .22 * i)), V((s * .6, -.2, .7)), .24 - .02 * i, .030, 'p_oro' if i % 2 else 'p_fuego', cab, 'p_rojo', .6, .05, 2, 4)
    for i in range(5): pluma(V((s * .035 * (i % 3), -1.46 + .03 * i, .865)), V((s * .15, .55, -.9)), V((0, -1, -.4)), .16, .026, 'p_rojo', cab, 'p_fuego', .6, .1, 2, 4)  # barba
    PA = [V((s * .20, .60, -.40)), V((s * .20, .86, -.42)), V((s * .19, 1.10, -.44))]; pesar(tubo('tarso', PA, .04, 'garra', False, 9, [.060, .045, .050]), cue)
    for i in range(7): a = i / 6; pesar(tubo('escama', [PA[0].lerp(PA[2], a) + V((.050 * cos(x), 0, .050 * sen(x))) for x in [2 * pi * k / 12 for k in range(12)]], .010, 'garra', True, 5), cue)
    for dx, dz, L in ((-.10, -.02, .24), (0, -.05, .28), (.10, -.02, .24), (.02, .07, .17)):
        a = PA[2]; b = a + V((dx * .8, L * .55, dz - .02)); c = a + V((dx, L, dz - .09)); pesar(tubo('dedo', [a, a.lerp(b, .5) + V((0, 0, .02)), b, c], .03, 'garra', False, 8, [.036, .036, .033, .027]), cue)
        pesar(tubo('una', [c, c + V((dx * .15, .055, -.030)), c + V((dx * .20, .085, -.085)), c + V((dx * .20, .080, -.145))], .02, 'una', False, 7, [.026, .021, .013, .002]), cue)

# --- arreos: collar de oro y esmalte, silla de manta con cincha
y = V((0, -.50, -.62)).normalized(); e = V((0, -.62, .50)).normalized(); CO = anillo(V((0, -.96, .30)), V((1, 0, 0)), y, e, .10, .050)
chapa('collar', CO, 'esmalte', w, 72, 4, .010, 0, 1, True, .012)
for v in (.04, .96): relieve('collar_o', CO, vuelta(v, 72), .026, 'oro_c', w, .020, True)
for i in range(18): p = CO(i / 18, .5, .010); disco(p, CO(i / 18, .5, .04) - p, .030, w)
NA, NY, Y0, Y1 = 40, 14, -.90, -.26; ang = lambda i: (i / NA * 2 - 1) * 1.75
LP = [[fuera(V((0, mezcla(Y0, Y1, j / NY), .02)), V((sen(ang(i)), 0, cos(ang(i)))), .035) for j in range(NY + 1)] for i in range(NA + 1)]
for _ in range(5): LP = [[(LP[max(0, i - 1)][j] + LP[min(NA, i + 1)][j] + LP[i][max(0, j - 1)] + LP[i][min(NY, j + 1)] + LP[i][j] * 2) / 6 if 0 < i < NA else LP[i][j] for j in range(NY + 1)] for i in range(NA + 1)]
LO = lisa(LP, lambda p: p - V((0, p.y, .02)), False); manta = lambda u, v, m=0: LO(u, v, .020 + m); o = rejilla('manta', manta, 46, 16, 'manta_s'); grosor(o, .012); pesar(o, cue)
for v in (.04, .96): relieve('greca', manta, [(i / 50, v) for i in range(51)], .028, 'oro_c', cue, .012)
for u in (.02, .98): relieve('greca', manta, [(u, i / 16) for i in range(17)], .028, 'oro_c', cue, .012)
for i in range(9):
    for u in (.10, .90): p = manta(u, mezcla(.14, .86, i / 8), .004); disco(p, manta(u, mezcla(.14, .86, i / 8), .03) - p, .020, cue)
def cojin(u, v): t, q = 2 * u - 1, 2 * v - 1; return manta(.5 + .20 * t, .5 + .34 * q, .004 + .055 * (1 - abs(t) ** 3) * (1 - abs(q) ** 4) + .05 * paso(.55, 1, abs(q)) * (1 - abs(t) ** 2))
o = rejilla('cojin', cojin, 18, 18, 'cuero_s'); grosor(o, .014); pesar(o, cue)

rig = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto')); sc.collection.objects.link(rig); activar(rig); bpy.ops.object.mode_set(mode='EDIT')
for k, (p, pa) in H.items():
    b = rig.data.edit_bones.new(k if k == 'puesto' else 's_' + k); b.head = p; b.tail = V(p) + V((0, 0, .12)); b.parent = rig.data.edit_bones['s_' + pa] if pa else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in piezas: o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
sc['acabado'] = json.dumps(ACABADO); sc['piezas'] = [o.name for o in piezas]; print('piezas', len(piezas), 'triangulos', sum(len(p.vertices) - 2 for o in piezas for p in o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OBRA + '/armado.blend')
