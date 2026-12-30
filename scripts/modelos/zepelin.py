# El globo del zepelín del Káiser: veinte metros de lona tensa sobre sus cuadernas, con la quilla, la cola en cruz, las cruces de hierro y los colores del Imperio. Lo mueve aeronave.ts; las góndolas y los motores son piezas aparte.
from kaiser import *
rig = huesos('globo', boca=((0, -9.6, -1.2), (0, -1, 0))); W = en('globo'); LG, RG, NG = 10.2, 3.3, 24  # medio largo, radio y paños
PF = [(0, 0), (.012, .20), (.04, .42), (.09, .645), (.17, .84), (.28, .96), (.42, 1.), (.60, .965), (.75, .84), (.87, .60), (.95, .345), (1, .10)]
def radio(t):
    t = max(0, min(.99999, t)); i = max(k for k in range(len(PF) - 1) if PF[k][0] <= t); (x0, a), (x1, b), (x2, c), (x3, d) = [PF[max(0, min(len(PF) - 1, i + k))] for k in (-1, 0, 1, 2)]
    h = x2 - x1; q = (t - x1) / h; m1, m2 = (c - a) / max(.001, x2 - x0) * h, (d - b) / max(.001, x3 - x1) * h; return RG * max(0, b * (2 * q ** 3 - 3 * q * q + 1) + m1 * (q ** 3 - 2 * q * q + q) + c * (3 * q * q - 2 * q ** 3) + m2 * (q ** 3 - q * q))
AN = [.04, .10, .17, .245, .32, .395, .47, .545, .62, .695, .77, .84, .905, .96]  # cuadernas
def S(u, v, m=0):  # entre costilla y costilla y entre cuaderna y cuaderna la lona se hunde
    a = 2 * pi * u; k = abs(sen(NG * a / 2)); j = next((i for i in range(len(AN) - 1) if AN[i] <= v < AN[i + 1]), None); q = sen(pi * (v - AN[j]) / (AN[j + 1] - AN[j])) if j is not None else 0; r = radio(v) * (1 - .016 * k * (.35 + .65 * q)); return V(((r + m) * sen(a), mezcla(-LG, LG, v), (r + m) * cos(a)))
FR = {'negro_z': (.845, .868), 'blanco_z': (.868, .891), 'rojo_z': (.891, .914)}; NV = 220
o = rejilla('lona', S, NG * 6, NV, 'tela_z', True)
for m in ('tela_o', *FR): o.data.materials.append(MATS[m])
for c in o.data.polygons:
    v = (c.index % NV + .5) / NV; g = (c.index // NV) // 6; c.material_index = next((2 + i for i, (a, b) in enumerate(FR.values()) if a <= v < b), int(v < .035 or 8 <= g < 16 and (g * 7 + int(v * 14)) % 5 == 0))  # remiendos en los paños de abajo
pesar(o, W)
for v in AN: pesar(tubo('cuaderna', [S(i / 96, v, .004) for i in range(96)], .034, 'tela_o', True, 6), W)
for i in range(NG): pesar(tubo('costilla', [S(i / NG, mezcla(.02, .99, k / 60), .002) for k in range(61)], .016, 'tela_o', False, 5), W)
pesar(torno('proa', [(0, .34), (.10, .33), (.22, .27), (.30, .16), (.34, .02), (.62, -.12), (.66, -.16), (.64, -.20)], 32, 'chapa_z', mira(V((0, -LG + .02, 0)), V((0, -1, 0)))), W); [pesar(torno('aro', [(r, z), (r + .03, z + .012), (r + .03, z + .035), (r, z + .05)], 32, 'laton_z', mira(V((0, -LG + .02, 0)), V((0, -1, 0)))), W) for r, z in ((.31, .10), (.63, -.17))]
pesar(tubo('amarre', [V((.12 * cos(a), -LG - .40 + .12 * sen(a), 0)) for a in [2 * pi * i / 18 for i in range(18)]], .028, 'hierro_z', True, 7), W)

# --- quilla: pasillo de chapa con portillas y celosía
def quilla(u, v, m=0):
    y = mezcla(-7.2, 6.0, v); t = (y + LG) / (2 * LG); r = radio(t); fin = paso(0, .06, v) * paso(1, .94, v); a = pi * (u - .5); x = .46 * sen(a); return V((x * (1 + m), y, -math.sqrt(max(.01, r * r - x * x)) + .06 - (.40 * fin * max(0, cos(a)) ** .6 + m)))
pega(rejilla('quilla', quilla, 14, 90, 'chapa_z'), V((0, 0, -1)), W); [pesar(tubo('quilla_c', [quilla(i / 14, v, .004) for i in range(15)], .022, 'chapa_o', False, 6), W) for v in [k / 22 for k in range(1, 22)]]
for u in (.12, .5, .88): pesar(tubo('larguero', [quilla(u, i / 60, .006) for i in range(61)], .020, 'laton_z' if u != .5 else 'chapa_o', False, 6), W)
for s in (.27, .73):
    for i in range(16): p = quilla(s, (i + 3) / 22.0 + .001, .006); pesar(torno('portilla', [(0, .012), (.062, .012), (.070, .030), (.092, .026), (.096, 0)], 16, 'laton_z', mira(p, V((math.copysign(1, s - .5), 0, -.8)))), W); pesar(torno('vidrio', [(0, .020), (.064, .018)], 14, 'cristal_z', mira(p, V((math.copysign(1, s - .5), 0, -.8)))), W)

# --- cola en cruz: cuatro planos con timón, tirantes y la cruz de hierro
def plano(giro):
    G = Matrix.Rotation(giro, 4, 'Y'); C = [(6.1, 1.9), (6.7, 2.7), (7.5, 3.35), (8.5, 3.65), (9.05, 3.62), (9.05, .9), (8.0, 1.2)]; M = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4(); w2 = lambda y, z, m=0: G @ V((m, y, z))
    extruye('plano', C, G @ M @ Matrix.Translation((0, 0, -.07)), .14, 'tela_z', W, .05); pesar(tubo('plano_c', [w2(*c) for c in C[:5]], .085, 'tela_o', False, 8), W); T = [(9.13, .85), (9.13, 3.62), (9.75, 3.40), (10.15, 2.75), (10.15, 1.45), (9.85, .85)]; extruye('timon', T, G @ M @ Matrix.Translation((0, 0, -.055)), .11, 'rojo_z' if abs(sen(giro)) < .5 else 'tela_o', W, .04)
    for s in (1, -1):
        for z in (1.75, 2.3, 2.85, 3.3): pesar(tubo('nervio', [w2(mezcla(6.1 + (z - 1.9) * .8 if z > 1.9 else 6.2, 9.0, k / 4), z, s * .074) for k in range(5)], .016, 'tela_o', False, 5), W); pesar(tubo('nervio', [w2(9.18, z, s * .058), w2(9.95, z, s * .058)], .014, 'tela_o', False, 5), W)
        cruz(lambda x, y, m, s=s: w2(8.12 + x, 2.55 + y, s * (.066 + m)), .62, W); barra(w2(8.6, 3.1, s * .06), G @ V((s * 1.55, 7.7, 1.30)), .018, 'hierro_z', W, 6)
        for z in (1.4, 2.6): pesar(torno('bisagra', [(0, .04), (.05, .03), (.06, -.05)], 10, 'laton_z', mira(w2(9.09, z, s * .06), G @ V((s, 0, 0)))), W)
for i in range(4): plano(i * pi / 2)

# --- cruces de los costados, el nombre de la nave y el puesto de tiro del lomo
vy = lambda y: (y + LG) / (2 * LG)
for s in (1, -1):
    def lado(x, z, m, s=s, y0=-1.0, z0=.35): y = y0 + s * x; r = radio(vy(y)); return S((.25 * s - s * math.asin((z0 + z) / r) / (2 * pi)), vy(y), m + .05)
    cruz(lado, 1.35, W)
    LET = {'L': [[(.1, 1), (.1, 0), (.8, 0)]], '1': [[(.2, .75), (.5, 1), (.5, 0)]], '8': [[(.5, .52), (.15, .75), (.5, 1), (.85, .75), (.5, .52), (.1, .25), (.5, 0), (.9, .25), (.5, .52)]]}
    for i, l in enumerate(('L', '1', '8')):
        for t in LET[l]: P = [V((*a, 0)).lerp(V((*b, 0)), k / 6) for a, b in zip(t, t[1:]) for k in range(7)]; relieve('letra', lambda u, v, mas=0: lado(u, v, mas, y0=-7.4, z0=-.3), [((-.95, .10, .85)[i] + p.x * .72, -.45 + p.y * 1.0) for p in P], .20, 'negro_z', W, .03)
base = S(0, .36); caja('puesto_t', Matrix.Translation(base + V((0, 0, .06))), (1.1, 1.5, .16), 'chapa_z', W, .03)
for x in (.5, -.5):
    for y in (-.7, 0, .7): barra(base + V((x, y, .1)), base + V((x, y, .62)), .020, 'laton_z', W, 6)
    barra(base + V((x, -.72, .62)), base + V((x, .72, .62)), .024, 'laton_z', W)
barra(base + V((-.5, .7, .62)), base + V((.5, .7, .62)), .024, 'laton_z', W); barra(base + V((0, -.45, .1)), base + V((0, -.45, .62)), .05, 'hierro_z', W); ametralladora(base + V((0, -.5, .72)), (0, -1, .18), W, 1.1)
terminar(rig)
