# Lo que comparten Federico el Grande y su granadero, según las vistas de Diego: calzón, chaleco, casaca azul de solapas rojas con los faldones vueltos, bocamangas, cuello, corbatín y botas altas.
from ropero import *
from mathutils import noise
PX = ZO / 631; alt = lambda y: (716 - y) * PX  # metros por píxel de la vista de frente del rey: ojos en la fila 85 y suelas en la 716. Las filas y los anchos de los dos van en esa medida
interp = lambda *t: lambda y: interpola(t, y)[0]
material('pano_p', 'tela', (.0085, .0145, .046), (.023, .037, .105)); material('rojo_p', 'tela', (.215, .010, .010), (.43, .028, .024)); material('chaleco_p', 'tela', (.42, .36, .27), (.70, .62, .49)); material('calzon_p', 'tela', (.36, .31, .235), (.62, .54, .42)); material('lienzo_p', 'tela', (.52, .49, .44), (.84, .81, .75))
material('bota_p', 'cuero', (.016, .015, .015), (.066, .062, .060), rug=(.28, .46)); material('suela_p', 'cuero', (.013, .011, .010), (.045, .036, .030)); material('seda_p', 'tela', (.012, .011, .013), (.042, .040, .045)); material('plata_p', 'metal', (.40, .40, .42), (.82, .82, .84)); material('laton_p', 'metal', (.42, .24, .060), (.84, .56, .19))
BOTON = [(0, .0076), (.0070, .0062), (.0112, .0040), (.0125, -.003)]
def linea(nombre, P, mat, r=.0014, peso=lana, cierra=False): return pesar(tubo(nombre, P, r, mat, cierra, 5), peso)
def boton(p, n, metal, w, k=1.): pesar(torno('boton', [(r * k, h * k) for r, h in BOTON], 9, metal, mira(p, n)), w)
def cara(sup, signo=-1):
    """Una prenda vista de frente (o de espaldas): (x, y) en píxeles desde el centro."""
    return lambda x, y, mas=0: ante(sup, x * PX, alt(y), mas, signo)

def calzon(y0, mat='calzon_p'):
    def vuelo(c, n): y = 716 - c.z / PX; return .012 * math.exp(-((y - 500) / 26) ** 2) + (.0035 * math.sin((c.z + .35 * abs(c.x) * (1 if c.y < 0 else -1)) * 88 + 40 * c.y) + .010 * noise.noise(V((c.x * 9, c.y * 9, c.z * 24)))) * paso(430, 480, y) + .004 * noise.noise(c * 11)
    prenda('calzones', mat, alt(y0), alt(318), .012, -9, (.085, .10), 7, vuelo); return superficie('calzones')[0]
def chaleco(KZ, metal, mat='chaleco_p', brocado=None):
    prenda('chaleco', mat, alt(352), ZN - .012, .009, .04, (.070, .085), 8, lambda c, n: .0035 * noise.noise(V((c.x * 12, c.y * 12, c.z * 18)))); CH = superficie('chaleco')[0]; S = cara(CH)
    linea('cierre', [S(0, y, .0015) for y in range(212, 350, 6)], mat, .0022)
    for s in (1, -1):  # los dos picos, que caen sobre el calzón
        def pico(u, v, s=s): x = s * mezcla(40, 56, v) * u; y = mezcla(338, interpola([(0, 351), (.10, 357), (.50, 388), (.56, 388), (1, 364)], u)[0], v); r = KZ.ray_cast(V((x * PX, -.7, alt(y))), V((0, 1, 0))); return V((x * PX, (r[0].y if r[0] else -.08) - .014 - .008 * v, alt(y)))
        o = rejilla('pico', pico, 18, 8, mat); grosor(saca(o), .005); pesar(o, tronco); linea('pico_r', [pico(i / 24, 1) + V((0, -.004, 0)) for i in range(25)], mat, .0030, tronco)
    for y in range(222, 350, 21): p = S(3.5, y, .002); boton(p, V((0, -1, 0)), metal, fijo(p), .78)
    return CH

def casaca(ribete, metal, dentro, fuera, y_sol, y_bajo, abre, vueltas, atras, vuelo=1., botones=8, mangas=1.88):
    """La casaca abierta. dentro y fuera: a cuántos píxeles del centro empieza y acaba la solapa según la fila; y_sol, dónde acaba; y_bajo, el borde de los faldones; abre, dónde cae su canto de delante; vueltas y atras, los anchos (arriba, abajo) del forro vuelto por delante, y (inicio arriba, ancho arriba, inicio abajo, ancho abajo, fila en la que nace) por detrás."""
    YT = 345
    def arruga(c, n):
        b = por_brazo(c); y = 716 - c.z / PX
        if b < .15: return .004 * noise.noise(V((c.x * 12, c.y * 12, c.z * 20))) * paso(190, 250, y)
        return .004 * paso(.10, .5, b) + .006 * noise.noise(V((c.x * 16, c.y * 9, c.z * 30))) * (1 + 1.5 * math.exp(-((b - 1) / .28) ** 2))
    cu = lambda c: 1 - math.sqrt((c.x / (.086 + (k := .9 * max(0, c.z - ZN)))) ** 2 + ((c.y + .012) / (.105 + k)) ** 2 + ((max(0, ZN + .004 - c.z)) / .050) ** 2); ma = lambda c: por_brazo(c) - mangas
    bm = trozo(lambda c: alt(YT) - .04 < c.z < ZN + .06 and ma(c) < .25, [cu, ma, lambda c: alt(YT) - c.z, lambda c: (dentro(716 - c.z / PX) + 6) * PX - abs(c.x) if c.y < 0 else -1], .024, 7, arruga)
    o = objeto('casaca', bm, 'pano_p'); JA = superficie('casaca')[0]; grosor(o, .005); pesar(o, lana); JF, JT = cara(JA), cara(JA, 1)
    # --- solapas, con su vivo y sus botones
    for s in (1, -1):
        def sol(u, v, m=0, s=s): y = mezcla(170, y_sol, v); return JF(s * mezcla(dentro(y), fuera(y), u), y, .0085 + m)
        P = [[sol(i / 6, j / 34) for j in range(35)] for i in range(7)]
        for _ in range(3): P = [[(P[i][max(0, j - 1)] + P[i][j] * 2 + P[i][min(34, j + 1)]) / 4 for j in range(35)] for i in range(7)]
        S = lisa(P, lambda p: V((0, -1, 0)), False); o = chapa('solapa', S, 'rojo_p', lana, 6, 34, cierra=False, g=.006); can = [(1, i / 30) for i in range(1, 31)] + [(u, 1) for u in (.8, .6, .4, .2, 0)]
        relieve('solapa_r', S, [(.97, i / 30) for i in range(30)] + [(.97, .985), (.6, .985), (.3, .985), (.05, .985)], .0062, ribete, lana, .0038)
        if ribete == 'plata_p': relieve('solapa_r', S, [(.03, i / 30) for i in range(30)], .0062, ribete, lana, .0038)
        for i in range(botones): p = S(.50, (i + .55) / botones, .001); boton(p, S(.5, (i + .55) / botones, .02) - p, metal, fijo(p), .95)
    # --- faldones: dos paños del talle a los muslos, abiertos por delante y con raja detrás
    def fuera_j(a, z): d = V((math.sin(a), -math.cos(a), 0)); k = JA.ray_cast(d * .6 + V((0, 0, z)), -d); return .6 - k[3] if k[0] and k[3] < .55 else None
    RB = [max([r for y in (338, 342) if (r := fuera_j(2 * math.pi * i / 72, alt(y)))] or [0]) for i in range(72)]
    for _ in range(20): RB = [r or max(RB[i - 1], RB[(i + 1) % 72]) for i, r in enumerate(RB)]
    for _ in range(3): RB = [(RB[i - 1] + 2 * RB[i] + RB[(i + 1) % 72]) / 4 for i in range(72)]
    rb = lambda a: tramo(RB + RB[:1], (a / (2 * math.pi)) % 1)
    def r_f(a, v): c, s = math.cos(a), abs(math.sin(a)); return rb(a) + .001 + vuelo * ((mezcla(.075, .040, max(0, c)) if c > 0 else mezcla(.075, .085, -c)) * v ** .9 + .028 * s * v ** .9 + v * (.008 * math.sin(7 * abs(a) + 1.5) * (1 if c < .55 else .2) + .005 * noise.noise(V((c * 2.2, s * 2.2, v * 1.2)))))
    NU, NV = 60, 18
    def paño(s):
        L = []
        for j in range(NV + 1):
            v = j / NV; m = mezcla(fuera(y_sol) * .72, abre, v ** .9) * PX; a0 = .3
            for _ in range(10): a0 = math.asin(min(.98, m / r_f(a0, v)))
            a1 = math.pi - .02 - atras[5] * v; F = [cen(s * (a := mezcla(a0, a1, i / NU)), r_f(a, v) + .005 * (s > 0) * paso(.88, 1, i / NU), alt(mezcla(YT - 5, y_bajo, v))) for i in range(NU + 1)]; L.append(F)
        return lisa([[L[j][i] for j in range(NV + 1)] for i in range(NU + 1)], lambda p: V((p.x, p.y, 0)), False)
    def u_de(S, v, metros, detras=False):
        """La u que queda a esos metros del canto de delante, o del de detrás."""
        t = 0; n = 80; r = range(n)
        for i in r:
            a, b = ((n - i) / n, (n - i - 1) / n) if detras else (i / n, (i + 1) / n); d = (S(b, v) - S(a, v)).length
            if t + d >= metros: return mezcla(a, b, (metros - t) / d)
            t += d
        return .5
    for s in (1, -1):
        S = paño(s); o = rejilla('faldon', lambda u, v: S(u, v), NU, NV, 'pano_p'); saca(o); grosor(o, .006); pesar(o, tronco)
        K = [(u_de(S, v, 0 if vueltas[0] == 0 else .002), u_de(S, v, mezcla(vueltas[0], vueltas[1], v ** 1.1) * PX)) for v in [j / 18 for j in range(19)]]
        def forro(tabla, v0, nombre):
            q = lambda u, v, m=0: (lambda w: S(mezcla(tramo([k[0] for k in tabla], v), tramo([k[1] for k in tabla], v), u), w, .0075 + m))(mezcla(v0, .992, v))
            o = rejilla(nombre, lambda u, v: q(u, v), 8, 18, 'rojo_p'); saca(o); grosor(o, .004); pesar(o, tronco); return q
        q = forro(K, 0, 'vuelta_f')
        linea('vuelta_r', [q(1, i / 24, .003) for i in range(25)] + [q(1 - i / 6, 1, .003) for i in range(1, 7)] + [q(0, 1 - i / 24, .003) for i in range(1, 25)], ribete, .0030, tronco)
        x0, w0, x1, w1, yn, _ = atras; v0 = max(.02, (yn - YT + 5) / (y_bajo - YT + 5)); K = [(u_de(S, w, mezcla(x0, x1, v) * PX, True), u_de(S, w, mezcla(x0 + w0, x1 + w1, v) * PX, True)) for v in [j / 18 for j in range(19)] for w in (mezcla(v0, .992, v),)]
        q2 = forro(K, v0, 'vuelta_t'); linea('vuelta_r', [q2(0, i / 24, .003) for i in range(25)] + [q2(i / 6, 1, .003) for i in range(1, 7)] + [q2(1, 1 - i / 24, .003) for i in range(1, 25)], ribete, .0030, tronco)
        for v in (.90, .62): p = q2(.5, v, .003); boton(p, q2(.5, v, .02) - p, metal, fijo(p, tronco), .95)
        linea('canto', [S(i / 50, .995, .004) for i in range(51)], ribete, .0026, tronco)
        # cartera del bolsillo
        um = u_de(S, .10, 50 * PX); f = lambda u, v, m=0: S(um + (u - .5) * .20, .05 + .13 * v - .015 * math.cos(2 * math.pi * u) * v, .010 + m); o = rejilla('cartera', lambda u, v: f(u, v), 10, 5, 'pano_p'); saca(o); grosor(o, .005); pesar(o, tronco)
        linea('cartera_r', [f(0, i / 5, .004) for i in range(6)] + [f(i / 10, 1, .004) for i in range(1, 11)] + [f(1, 1 - i / 5, .004) for i in range(1, 6)], 'rojo_p', .0034, tronco)
        p = JT(s * 23, 312, .004); boton(p, V((0, 1, 0)), metal, fijo(p))
        linea('costura', suave([JT(s * mezcla(23, 58, (t := i / 20) ** 2.2), mezcla(330, 190, t), .0005) for i in range(21)], 2), 'pano_p', .0016)
    linea('costura', [JT(0, y, .0005) for y in range(166, 336, 6)], 'pano_p', .0016)
    # --- bocamangas
    for l in 'lr':
        S = cana(l, 'lowerarm', 'hand', .50, .94, .036, lambda t: .010 - .006 * t); wv = en('lowerarm_' + l); chapa('bocamanga', S, 'rojo_p', wv, 40, 12, g=.007); relieve('bocamanga_r', S, vuelta(.03, 40), .0085, ribete, wv, .0045, True); relieve('bocamanga_r', S, vuelta(.97, 40), .0060, ribete, wv, .0035, True)
        sg = 1 if l == 'l' else -1
        for g in (.06, .20, .34):
            for v in (.28, .72): p = S((sg * g) % 1, v, .001); boton(p, S((sg * g) % 1, v, .02) - p, metal, fijo(p, wv), .92)
    return JA, JF, JT, S

def corbatin():
    def f(u, v): a = 2 * math.pi * u; c = H['neck_01'].lerp(H['head'], mezcla(-.35, .40, v)); d = V((math.sin(a), -math.cos(a), 0)); r = arbol.ray_cast(c, d); return c - V((0, 0, .026 * math.cos(a) * (1 - v))) + d * (min(mezcla(.076, .070, v), r[3] if r[0] else .055) + .010 + .003 * abs(math.sin(math.pi * 3 * v)))
    o = rejilla('corbatin', f, 44, 9, 'seda_p', True); pesar(o, en('neck_01', 'spine_03')); linea('camisa_c', [f(i / 44, 1) + V((0, 0, .002)) for i in range(44)], 'lienzo_p', .0042, en('neck_01', 'spine_03'), True); return f
def cuello(ribete, hueco=30, alto=1., abre=.012):
    """Cuello rojo alzado, abierto por delante."""
    CUE = [min(.080, k[3]) if (k := arbol.ray_cast(V((0, H['neck_01'].y + .004, ZN - .005)), V((math.sin(a), -math.cos(a), 0))))[0] else .06 for a in [2 * math.pi * i / 72 for i in range(72)]]; CUE = suave(CUE, 6, True)
    def f(u, v):
        g = mezcla(hueco, 360 - hueco, u); a = math.radians(g); d = V((math.sin(a), -math.cos(a), 0)); return V((0, H['neck_01'].y + .004, mezcla(ZN - .058, ZN - .058 + alto * (.062 + .012 * max(0, -math.cos(a))), v) - .018 * max(0, math.cos(a)) * (1 - v))) + d * (tramo(CUE + CUE[:1], g / 360) + .028 + .012 * (1 - v) ** 2 + abre * v)
    wc = lambda p: {'spine_03': .8, 'neck_01': .2}; o = rejilla('cuello', f, 48, 6, 'rojo_p'); grosor(saca(o), .006); pesar(o, wc); L = lisa([[f(i / 48, j / 6) for j in range(7)] for i in range(49)], lambda p: V((p.x, p.y, 0)), False)
    relieve('cuello_r', L, [(.012, j / 6) for j in range(6)] + [(i / 48, .95) for i in range(1, 48)] + [(.988, 1 - j / 6) for j in range(1, 7)], .0065, ribete, wc, .008); return L

def botas_altas(y0, campana=None, botones=None):
    """Botas de montar con la vuelta de la caña (campana: filas) o polainas abrochadas por fuera (botones: el metal)."""
    for l in 'lr':
        s = 1 if l == 'l' else -1; k, t = H['calf_' + l], H['foot_' + l]; eje = lambda z: k.lerp(t, max(0, min(1., (k.z - z) / (k.z - t.z)))) if z < k.z else k.lerp(H['thigh_' + l], min(1, (z - k.z) / (H['thigh_' + l].z - k.z)))
        wb = lambda p, l=l, t=t: {'calf_' + l: (q := paso(t.z - .01, t.z + .07, p.z)), 'foot_' + l: 1 - q}
        def cano(a0, a1, sep, ancho, arruga=1, nu=40, nv=30):
            G = []
            for i in range(nu):
                a = 2 * math.pi * i / nu; d = V((math.sin(a), -math.cos(a), 0)); f = []
                for j in range(nv + 1):
                    y = mezcla(a0, a1, j / nv); c = eje(alt(y)); r = arbol.ray_cast(c, d); r = min(.095, r[3] if r[0] else .06); q = arruga * paso(585, 610, y) * (1 - paso(664, 674, y))
                    f.append(c + d * (max(r + sep, ancho(y)) + q * ((.0036 * math.sin(y * .255 + 1.6 * math.sin(a + 1 + s)) + .0045 * noise.noise(V((d.x * 2, d.y * 2, y * .13 + s)))))))
                G.append(f)
            for _ in range(2): G = [[(G[i - 1][j] + G[(i + 1) % nu][j] + G[i][j] * 2) / 4 for j in range(nv + 1)] for i in range(nu)]
            return lisa(G, lambda p: p - eje(p.z))
        recta_ = botones is not None; S = cano(y0, 690, .012, interp((525, .080 if botones else .074), (565, .068), (612, .057 if recta_ else .056), (655, .054), (690, .057)), .45 if recta_ else 1); chapa('bota', S, 'bota_p', wb, 40, 30, g=.008); linea('bota_r', [S(i / 40, 0) for i in range(40)], 'bota_p', .0042, wb, True)
        if campana: C = cano(*campana, .028, interp((campana[0], .088), (campana[1], .083)), 0, nv=8); chapa('campana', C, 'bota_p', wb, 40, 8, g=.006); [linea('campana_r', [C(i / 40, v) for i in range(40)], 'bota_p', r, wb, True) for v, r in ((0, .0042), (1, .0034))]
        if botones:
            u = .25 if s > 0 else .75; linea('abrocha', [S(u - s * .028, i / 24, .001) for i in range(24)], 'bota_p', .0022, wb)
            for i in range(9): p = S(u, .035 + .108 * i, .001); boton(p, S(u, .035 + .108 * i, .02) - p, botones, fijo(p, wb), .88)
        escarpe(l, 'bota_p', 0); PI = piezas[-1].data.vertices; xm = sum(v.co.x for v in PI) / len(PI)
        for v in PI: v.co = V((xm + (v.co.x - xm) * mezcla(1.10, 1.30, paso(-.13, -.21, v.co.y)), v.co.y * 1.04, v.co.z * mezcla(1.22, 1.35, paso(-.05, .02, v.co.y))))
        ES = superficie('escarpe_' + l)[0]; sandalia(l, 'suela_p', False)
        for v in piezas[-1].data.vertices: v.co = V((xm + (v.co.x - xm) * mezcla(1.05, 1.16, paso(-.13, -.21, v.co.y)), v.co.y * 1.05 - .002, v.co.z))
        bloque('tacon', 'suela_p', Matrix.Translation((t.x, max(v.co.y for v in PI) - .036, 0)), (.066, .070, .032), en('foot_' + l), .006)
        # la pala que cruza el empeine
        yp = min(v.co.y for v in PI); xc = sum(v.co.x for v in PI if v.co.y < yp + .06) / sum(v.co.y < yp + .06 for v in PI); cae = lambda x, y, h: (lambda q: q[0] + V((0, 0, h)) if q[0] else None)(ES.ray_cast(V((xc + x, y, .25)), V((0, 0, -1)))); pe = lambda p, l=l, b=H['ball_' + l]: {'ball_' + l: 1 - (q := paso(b.y - .02, b.y + .03, p.y)), 'foot_' + l: q}
        for y_, c_ in ((.092, 12), (.140, -10)): pesar(tubo('empeine', [q for x in range(-40, 41, 4) if (q := cae(x * .001, yp + y_ + c_ * 1e-6 * x * x, .0012))], .0030, 'bota_p', False, 5), pe)
def lazo(L0, mat, ancho=.052, cae=.085):
    """Lazo de seda de la coleta."""
    for s in (1, -1):
        f = lambda u, v, s=s: L0 + V((s * ancho * math.sin(math.pi * v) ** .7, .006 + .012 * math.sin(2 * math.pi * v) + .003 * math.sin(4 * math.pi * u) * math.sin(math.pi * v), (u - .5) * mezcla(.014, .044, math.sin(math.pi * v)) + .010 * math.sin(math.pi * v))); o = rejilla('lazo', f, 6, 18, mat); grosor(o, .003); pesar(o, cuello_)
        g = lambda u, v, s=s: L0 + V((s * (.005 + .026 * v) + (u - .5) * mezcla(.012, .026, v), .006 + .010 * v + .004 * math.sin(3 * math.pi * u + 2 * v), -cae * v - .012 * (s * (u - .5)) * v)); o = rejilla('lazo_c', g, 5, 12, mat); grosor(o, .003); pesar(o, cuello_)
    esfera('lazo_n', L0 + V((0, .008, 0)), .012, mat, cuello_, (1, .8, 1.1))
def sin_piel(brazos=1.86):
    quitar(cuerpo, lambda p: .02 < p.z < alt(195) and abs(p.x) < .20 or p.z < alt(330) or .1 < por_brazo(p) < brazos or abs(p.x) > .12 and p.z < ZN - .03 and por_brazo(p) < .5)
