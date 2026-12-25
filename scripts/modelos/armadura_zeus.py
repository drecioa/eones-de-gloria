# Viste a Zeus: himatión blanco con greca de oro sobre un hombro, corona de laurel, barba blanca y el rayo en la mano. Todo es geometría propia.
from sastre import *
CANAS = (.62, .60, .57)
material('lino', 'tela', (.50, .47, .42), (.80, .77, .70)); material('greca', 'tela', (.50, .29, .07), (.80, .54, .17)); material('noche', 'tela', (.42, .40, .38), (.72, .70, .66)); material('oro', 'metal', (.58, .33, .09), (.86, .58, .20))
material('chispa', 'laca', (1, .50, .06), (1, .78, .22))
ACABADO['piel'] = dict(valor=.92); ACABADO['pelo'] = (1.9, 1.85, 1.8); ACABADO['cejas'] = (2.2, 2.1, 2.0)

f = faldon('tunica', 'lino', ZT + .02, .16, .13, 20, .019, .016)
for v0, v1 in ((.90, .955),):  # greca del bajo
    o = rejilla('bajo', lambda u, v: (lambda p: p + V((p.x, p.y, 0)).normalized() * .004)(f(u, mezcla(v0, v1, v))), 150, 2, 'greca', True); pesar(o, tronco)
def himation(ancho, sep, mat, nombre):
    """Paño del hombro izquierdo a la cadera derecha, por delante y por detrás."""
    for cara in (-1, 1):
        def m(u, v):
            x = mezcla(.170, -.165, v); z = mezcla(ZH + .035, ZT - .01, v ** .9) + (u - .5) * mezcla(.10, ancho, v); k = arbT.ray_cast(V((max(-.15, min(.15, x)), cara * .6, z)), V((0, -cara, 0)))
            return V((x, (k[0].y if k[0] else cara * .06) + cara * (sep + .007 * math.sin(u * 21 + 2 * v)), z))
        P = [[m(i / 22, j / 26) for j in range(27)] for i in range(23)]
        for _ in range(3): P = [[(P[max(0, i - 1)][j] + P[min(22, i + 1)][j] + P[i][j] * 2 + P[i][max(0, j - 1)] + P[i][min(26, j + 1)]) / 6 for j in range(27)] for i in range(23)]
        o = rejilla(f'{nombre}{cara}', lambda u, v: P[round(u * 22)][round(v * 26)] + V((0, cara * .005 * math.sin(u * 21 + 2 * v), 0)), 22, 26, mat); grosor(o, .005); pesar(o, rigido)
        lazo = [P[22][j] + V((0, cara * .006, 0)) for j in range(27)]; pesar(tubo(f'{nombre}_g{cara}', lazo, .013, 'greca', False, 6), rigido)
himation(.30, .030, 'lino', 'himation')
banda('cinto', 'greca', ZT + .030, ZT - .030, .036, .010, 'oro')
esfera('broche', V((.135, -.125, ZH - .015)), .040, 'oro', rigido, (1, .5, 1))
capa([arbol, *superficie('himation1')], lambda a: talle(a, ZC) + .04, ZH - 1.53, .98, .015, 'noche')
for l in 'lr':
    aro('brazal', l, 'lowerarm', 'hand', .30, .95, .009, 'oro', 'oro'); aro('pulsera', l, 'upperarm', 'lowerarm', .50, .62, .007, 'oro', 'oro'); sandalia(l)

# --- corona de laurel y barba
cinta('corona', 'oro', ZO + .066, .008, .016)
for s in (1, -1):
    for i in range(13):
        a = math.radians(s * (8 + 11 * i)); b = V(((CX + .012) * math.sin(a), CR.y - (CY + .012) * math.cos(a), ZO + .068)); tg = V((-s * math.cos(a) * .9, -s * math.sin(a) * .9, 0))
        for k in (1, -1):
            d = (tg + V((math.sin(a) * .16, -math.cos(a) * .16, .55 * k + .22))).normalized(); lat = d.cross(V((math.sin(a), -math.cos(a), 0))).normalized()
            pesar(rejilla('hoja', lambda u, v, b=b, d=d, lat=lat: b + d * .050 * v + lat * (u * 2 - 1) * (.012 * math.sin(math.pi * min(1, v + .04)) + .0005), 2, 4, 'oro'), cabeza)
barba(CANAS, lambda p: .055 + 1.0 * max(0, ZO - .080 - p.z) + .10 * math.exp(-(p.x / .035) ** 2) * (p.z < ZO - .09), 5, .0085, .01)

# --- el rayo: dos puntas en zigzag alrededor del puño
q = agarre('r'); mano = lambda p: {'hand_r': 1}
ZIG = [(0, 0), (.030, .10), (-.045, .19), (.045, .27), (-.030, .40), (0, .62)]
for s in (1, -1):
    l = [q @ V((s * x, 0, s * z)) for x, z in ZIG]; pts = [l[i].lerp(l[i + 1], k / 4) for i in range(5) for k in range(4)] + [l[-1]]
    pesar(tubo('rayo', pts, .02, 'chispa', False, 5, [.026 * (1 - (i / 20) ** 2) + .002 for i in range(21)]), mano)
    for i, d in ((1, V((1, 0, .5))), (2, V((-1, 0, .6))), (3, V((1, 0, .7)))):
        p = V((s * ZIG[i][0], 0, s * ZIG[i][1])); pesar(tubo('chispazo', [q @ (p + V((d.x * s, 0, d.z * s)) * t) for t in (0, .05, .11)], .01, 'chispa', False, 4, [.013, .008, .001]), mano)

quitar(cuerpo, lambda p: .20 < p.z < ZC - .03 and abs(p.x) < .3)
terminar(); ver_prueba()
