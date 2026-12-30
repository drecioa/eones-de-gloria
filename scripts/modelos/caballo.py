# Un caballo de buena planta, mirando a -y: el cuerpo, los huesos, a cuál sigue cada punto y cómo ceñirle los arreos. Lo usan los del carro de Ramsés y Sleipnir, que lleva el lomo más largo y ocho patas.
from escultura import *
from mathutils.bvhtree import BVHTree
sen, cos, pi = math.sin, math.cos, math.pi

# --- se esculpe una mitad y la otra es su espejo
OJO = (.080, -1.150, 2.005); PD, PT = .150, .150  # ancho de las manos y de las patas
CASCO = dict(m=((PD, -.612, .095), (PD, -.655, -.02)), p=((PT, .748, .095), (PT, .705, -.02)))
def mano(Q):
    B = lambda c, r: bola(Q, c, r); T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb)
    m = une(T((.168, -.585, .98), (PD, -.565, .62), .096, .054), B((PD, -.572, .575), (.055, .060, .070)), .03); m = une(m, B((.180, -.62, .90), (.055, .060, .120)), .03)
    m = une(m, T((PD, -.572, .53), (PD, -.560, .20), .040, .037), .025); m = une(m, T((PD, -.532, .50), (PD, -.532, .20), .017, .019), .012)
    m = une(m, B((PD, -.555, .185), (.046, .054, .050)), .02); m = une(m, T((PD, -.560, .165), (PD, -.612, .090), .038, .047), .02)
    return m
def pata(Q):
    B = lambda c, r: bola(Q, c, r); T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb)
    m = une(T((.172, .48, 1.03), (PT, .795, .68), .116, .054), B((PT, .815, .625), (.048, .066, .072)), .03); m = une(m, T((.165, .62, .92), (PT, .868, .69), .050, .021), .03)
    m = une(m, T((PT, .820, .58), (PT, .800, .20), .043, .038), .025); m = une(m, T((PT, .858, .56), (PT, .832, .20), .018, .019), .012)
    m = une(m, B((PT, .803, .185), (.047, .055, .050)), .02); m = une(m, T((PT, .800, .165), (PT, .748, .090), .038, .047), .02)
    return m
def caballo(P, largo=0, patas=(), grueso=0):
    """largo es lo que se le estira el lomo. patas añade pares a los cuatro remos de siempre: ('m' o 'p', cuánto van detrás de la mano o de la pata de un caballo corriente). grueso es lo que engordan los remos."""
    R = np.stack((np.abs(P[..., 0]), P[..., 1], P[..., 2]), -1); en = lambda y: R - np.array((0, y, 0)); Q = R.copy(); k = np.clip((R[..., 1] + .20) / (.60 + largo), 0, 1); Q[..., 1] -= largo * k * k * (3 - 2 * k); B = lambda c, r: bola(Q, c, r); T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb); fino = np.stack((Q[..., 0] / .60, Q[..., 1], Q[..., 2]), -1)
    d = une(B((0, -.02, 1.27), (.315, .66, .330)), B((0, -.46, 1.27), (.275, .40, .375)), .10)
    d = une(d, B((0, .50, 1.36), (.285, .43, .310)), .12); d = une(d, T((0, -.32, 1.52), (0, .10, 1.50), .100, .085), .10)  # cruz y lomo
    d = une(d, B((.080, -.700, 1.20), (.150, .150, .230)), .12)  # pechos
    d = une(d, huso(fino, (0, -.52, 1.40), (0, -.96, 1.93), .265, .165) * .75, .12); d = une(d, huso(fino, (0, -.62, 1.34), (0, -1.00, 1.84), .20, .135) * .75, .12)  # cuello
    d = une(d, huso(fino, (0, -.36, 1.62), (0, -.97, 2.09), .070, .055) * .75, .07)  # crinera
    # espaldillas, brazos y manos
    d = une(d, T((.165, -.40, 1.44), (.180, -.68, 1.17), .115, .118), .05); d = une(d, T((.185, -.68, 1.14), (.172, -.56, .97), .118, .100), .05)
    d = une(d, mano(R) - grueso, .055)
    # ancas, muslos y patas
    d = une(d, B((.140, .60, 1.29), (.165, .280, .300)), .07); d = une(d, T((.165, .58, 1.20), (.180, .455, 1.02), .165, .102), .06); d = une(d, B((.120, .80, 1.18), (.110, .115, .210)), .06)
    d = une(d, pata(en(largo)) - grueso, .06)
    for q, y in patas:  # un remo más, con su espaldilla o su muslo
        E = en(y); T = lambda a, b, ra, rb: huso(E, a, b, ra, rb)
        if q == 'm': d = une(d, une(une(T((.150, -.46, 1.40), (.172, -.66, 1.17), .100, .108), T((.178, -.67, 1.14), (.170, -.56, .97), .108, .094), .05), mano(E) - grueso, .055), .05)
        else: d = une(d, une(T((.160, .56, 1.20), (.178, .455, 1.02), .150, .100), pata(E) - grueso, .06), .06)
    T = lambda a, b, ra, rb: huso(Q, a, b, ra, rb)
    # cabeza
    c = une(B((0, -1.075, 2.045), (.092, .125, .115)), T((0, -1.13, 2.015), (0, -1.375, 1.735), .090, .066), .05); c = une(c, T((0, -1.10, 1.900), (0, -1.335, 1.675), .066, .042), .05); c = une(c, B((.046, -1.075, 1.935), (.052, .115, .120)), .05)  # quijada
    c = une(c, B((0, -1.395, 1.695), (.066, .072, .064)), .04); c = une(c, B((0, -1.345, 1.645), (.044, .050, .034)), .035); c = une(c, B((.034, -1.440, 1.715), (.024, .024, .030)), .012)  # hocico y belfo
    c = une(c, T((.052, -1.120, 2.060), (.078, -1.185, 2.030), .020, .015), .02); c = une(c, T((.058, -1.19, 1.945), (.044, -1.31, 1.80), .012, .008), .018)  # ceja y hueso de la cara
    c = resta(c, B(OJO, (.020, .024, .019)), .010); c = resta(c, B((.040, -1.462, 1.715), (.010, .014, .015)), .006)
    boca = np.abs((Q[..., 2] - 1.668) - .35 * (Q[..., 1] + 1.44)); c = c + .006 * np.exp(-(boca / .007) ** 2) * np.clip((-1.31 - Q[..., 1]) / .03, 0, 1)
    d = une(d, c, .045)
    # orejas, huecas por delante
    a, b = np.array((.050, -1.030, 2.115)), np.array((.066, -1.060, 2.300)); e = (b - a) / np.linalg.norm(b - a); t = np.clip((Q - a) @ e / np.linalg.norm(b - a), 0, 1); f = Q - a - t[..., None] * (b - a); w = .036 * np.sin(pi * (.22 + .78 * t)) ** .8 + .003
    o = (np.sqrt((f[..., 0] / w) ** 2 + (f[..., 1] / (w * .75)) ** 2 + (f[..., 2] / w) ** 2) - 1) * w * .75; o = resta(o, B((.062, -1.090, 2.195), (.017, .030, .070)), .006); d = une(d, o, .012)
    # surcos entre músculos, para que no quede de goma
    for a, b, r in (((.30, -.36, 1.40), (.27, -.52, 1.02), .016), ((.29, .30, 1.42), (.29, .36, 1.05), .018), ((.16, -.60, 1.52), (.11, -.92, 1.84), .010))[:2 if patas else 3]: d = resta(d, T(a, b, r * .8, r * .4), .07)
    cascos = [np.maximum(huso(en(y), *CASCO[q], .054 + grueso, .076 + grueso), -Q[..., 2]) for q, y in (('m', 0), ('p', largo), *patas)]; casco = cascos[0]
    for x in cascos[1:]: casco = une(casco, x, .001)
    return une(d, casco, .006)

# --- huesos y a qué tramo del cuerpo sigue cada punto. Los remos añadidos llevan un 2 detrás del lado
def huesos(largo=0, patas=()):
    atras = lambda p: (p[0], p[1] + (largo if p[1] > .1 else 0), p[2])
    H = dict(cuerpo=((0, 0, 1.35), None), pecho=((0, -.10, 1.32), 'cuerpo'), grupa=((0, .20, 1.36), 'cuerpo'), cuello=((0, -.46, 1.44), 'pecho'), nuca=((0, -.76, 1.74), 'cuello'), cabeza=((0, -1.02, 2.04), 'nuca'),
        **{f'crin{i}_{l}': ((s * .02, *p), pa) for i, p, pa in ((1, (-.56, 1.79), 'cuello'), (2, (-.92, 2.10), 'nuca')) for l, s in (('l', 1), ('r', -1))},
        cola1=((0, .86, 1.56), 'grupa'), cola2=((0, .99, 1.28), 'cola1'), cola3=((0, 1.02, .96), 'cola2'))
    for l, s in (('l', 1), ('r', -1)):
        H |= {f'brazo_{l}': ((s * .17, -.62, 1.24), 'pecho'), f'mano_{l}': ((s * .165, -.585, .97), f'brazo_{l}'), f'canam_{l}': ((s * PD, -.572, .575), f'mano_{l}'), f'cascom_{l}': ((s * PD, -.558, .185), f'canam_{l}'),
                  f'muslo_{l}': ((s * .15, .60, 1.34), 'grupa'), f'pata_{l}': ((s * .17, .47, 1.02), f'muslo_{l}'), f'canap_{l}': ((s * PT, .815, .625), f'pata_{l}'), f'cascop_{l}': ((s * PT, .803, .185), f'canap_{l}')}
    H = {k: (atras(p), pa) for k, (p, pa) in H.items()}
    for q, y in patas:
        for k, pa in (('brazo', 'pecho'), ('mano', 'brazo'), ('canam', 'mano'), ('cascom', 'canam')) if q == 'm' else (('muslo', 'grupa'), ('pata', 'muslo'), ('canap', 'pata'), ('cascop', 'canap')):
            for l in 'lr': p = H[f'{k}_{l}'][0]; H[f'{k}_{l}2'] = ((p[0], p[1] + y - (largo if q == 'p' else 0), p[2]), pa if pa in ('pecho', 'grupa') else f'{pa}_{l}2')
    return H
def tramos(largo=0, patas=()):
    T = [('pecho', (0, -.50, 1.30), (0, -.10, 1.30), .33), ('cuerpo', (0, -.06, 1.30), (0, .16, 1.30), .33), ('grupa', (0, .22, 1.34), (0, .72, 1.34), .29), ('cuello', (0, -.54, 1.46), (0, -.74, 1.70), .20), ('nuca', (0, -.80, 1.78), (0, -.96, 1.97), .13), ('cabeza', (0, -1.08, 2.04), (0, -1.40, 1.70), .085)]
    for l, s in (('l', 1), ('r', -1)): T += [(f'{k}_{l}', (s * a[0], *a[1:]), (s * b[0], *b[1:]), r) for k, a, b, r in (('brazo', (.18, -.64, 1.16), (.17, -.58, 1.00), .11), ('mano', (.167, -.585, .93), (PD, -.57, .62), .06), ('canam', (PD, -.57, .54), (PD, -.56, .22), .034), ('cascom', (PD, -.565, .16), (PD, -.64, .02), .045), ('muslo', (.17, .58, 1.22), (.178, .47, 1.05), .15), ('pata', (.17, .50, .98), (PT, .79, .69), .07), ('canap', (PT, .818, .59), (PT, .803, .22), .038), ('cascop', (PT, .795, .16), (PT, .72, .02), .045))]
    a = lambda p: (p[0], p[1] + (largo if p[1] > .1 else 0), p[2]); mas = lambda p, y: (p[0], p[1] + y, p[2]); D = 'brazo mano canam cascom'.split()
    return [(n, a(p), a(q), r) for n, p, q, r in T] + [(n + '2', mas(p, y), mas(q, y), r) for z, y in patas for n, p, q, r in T if '_' in n and (n.split('_')[0] in D) == (z == 'm')]
def musculos(T):
    A_, B_, R_ = np.array([t[1] for t in T]), np.array([t[2] for t in T]), np.array([t[3] for t in T])
    def w(p, n):  # cada punto sigue a los tramos que le quedan más cerca
        p = np.array(p); d = B_ - A_; t = np.clip(((p - A_) * d).sum(1) / (d * d).sum(1), 0, 1); e = np.linalg.norm(p - A_ - t[:, None] * d, axis=1) - R_; w = np.exp(-(e - e.min()) / .028); w[w < w.max() * .04] = 0; i = np.argsort(-w)[:4]; return {f'{n}_{T[k][0]}': float(w[k]) for k in i}
    return w
# --- lo que se le ciñe: todo se apoya en su piel
def ceñir(o):
    """Devuelve el árbol de su malla y dos funciones: fuera y anillo."""
    arbol = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    fuera = lambda o, d, sep, lejos=.9: (lambda k: (k if k else o) + d.normalized() * sep)(arbol.ray_cast(o + d.normalized() * lejos, -d.normalized())[0])  # lo más saliente en esa dirección
    def anillo(c, x, y, eje, ancho, sep, nu=72, nv=6):
        """Banda ceñida al caballo: gira alrededor de c en el plano de x e y, y crece a lo largo de eje. u=0 mira hacia y."""
        P = [[fuera(c + eje * (j / nv - .5) * ancho, y * cos(2 * pi * i / nu) + x * sen(2 * pi * i / nu), sep) for j in range(nv + 1)] for i in range(nu)]
        for _ in range(4): P = [[max(((P[i - 1][j] + P[i][j] * 2 + P[(i + 1) % nu][j]) / 4, P[i][j]), key=lambda p: (p - c).length) for j in range(nv + 1)] for i in range(nu)]
        return lisa(P, lambda p: p - c - eje * (p - c).dot(eje))
    return arbol, fuera, anillo
